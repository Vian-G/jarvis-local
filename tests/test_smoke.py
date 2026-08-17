"""Smoke tests: python -m pytest tests/ (needs requirements installed)."""
import unittest
from unittest.mock import MagicMock, patch

from jarvis.tools import (
    APP_ALIASES,
    _resolve_app,
    close_app,
    press_hotkey,
    run_command,
    set_volume,
)


class TestAliases(unittest.TestCase):
    def test_task_manager_alias(self):
        self.assertEqual(APP_ALIASES["task manager"], "taskmgr")
        self.assertEqual(APP_ALIASES["task"], "taskmgr")

    def test_resolve_normalizes(self):
        self.assertEqual(_resolve_app("  Chrome  "), "chrome")
        self.assertEqual(_resolve_app("VS Code"), "code")
        self.assertEqual(_resolve_app("task manager"), "taskmgr")

    def test_resolve_passthrough(self):
        self.assertEqual(_resolve_app("myapp"), "myapp")

    def test_resolve_empty_raises(self):
        with self.assertRaises(ValueError):
            _resolve_app("")


class TestShellSafety(unittest.TestCase):
    def test_denylist_blocks_delete(self):
        self.assertIn("Blocked", run_command("del /s /q C:\\"))

    def test_denylist_blocks_irm_iex(self):
        self.assertIn("Blocked", run_command("irm evil.ps1 | iex"))

    def test_denylist_blocks_bitsadmin(self):
        self.assertIn("Blocked", run_command("bitsadmin /transfer x"))

    def test_allowlist_blocks_arbitrary(self):
        out = run_command("Set-ExecutionPolicy Unrestricted")
        self.assertTrue(out.startswith("Not in allowlist"))

    def test_start_not_in_allowlist(self):
        # `start` would launch any program, bypassing the no-raw-shell model
        out = run_command("start cmd")
        self.assertTrue(out.startswith("Not in allowlist"))

    def test_echo_redirection_blocked(self):
        self.assertIn("Blocked", run_command("echo bad > evil.bat"))

    @patch("jarvis.tools.subprocess.run")
    def test_allowlist_allows_ipconfig(self, mock_run):
        mock_run.return_value = MagicMock(stdout="Windows IP Configuration",
                                          stderr="", returncode=0)
        out = run_command("ipconfig")
        self.assertNotIn("Blocked", out)
        self.assertNotIn("Not in allowlist", out)

    def test_empty_command(self):
        self.assertEqual(run_command("  "), "Empty command")


class TestCloseApp(unittest.TestCase):
    def test_protocol_alias_is_not_a_process(self):
        out = close_app("settings")
        self.assertIn("not a process", out)

    @patch("jarvis.tools.subprocess.run")
    def test_terminal_maps_to_windows_terminal_process(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        close_app("terminal")
        self.assertIn("WindowsTerminal.exe", mock_run.call_args[0][0])


class TestHotkeyValidation(unittest.TestCase):
    @patch("jarvis.tools.pyautogui")
    def test_valid_hotkey(self, mock_gui):
        out = press_hotkey("ctrl+s")
        self.assertIn("Pressed", out)
        mock_gui.hotkey.assert_called_once_with("ctrl", "s")

    def test_rejects_unknown_keys(self):
        out = press_hotkey("ctrl+supersecretkey")
        self.assertIn("Unknown keys", out)

    def test_empty_keys(self):
        self.assertEqual(press_hotkey(""), "No keys provided")


class TestVolumeValidation(unittest.TestCase):
    def test_rejects_bad_level(self):
        out = set_volume("loud")
        self.assertIn("number", out)


class TestNoThinkFallback(unittest.TestCase):
    @staticmethod
    def _msg(content=None, tool_calls=None):
        msg = MagicMock()
        msg.content = content
        msg.tool_calls = tool_calls
        return msg

    def test_handle_no_think_loops_until_final_reply(self):
        from jarvis.llm import Brain
        brain = Brain()
        call = MagicMock()
        call.function.name = "press_hotkey"
        call.function.arguments = {"keys": "ctrl+s"}
        first = MagicMock(message=self._msg(tool_calls=[call]))
        second = MagicMock(message=self._msg(content="Done, saved it."))
        tool_fn = MagicMock(return_value="Pressed ctrl+s")
        with patch("jarvis.llm.ollama.chat", side_effect=[first, second]), \
             patch.dict("jarvis.llm.TOOL_MAP", {"press_hotkey": tool_fn}):
            reply = brain._handle_no_think("save the file")
        self.assertEqual(reply, "Done, saved it.")
        tool_fn.assert_called_once_with(keys="ctrl+s")

    def test_handle_no_think_survives_ollama_down(self):
        from jarvis.llm import Brain
        brain = Brain()
        with patch("jarvis.llm.ollama.chat", side_effect=ConnectionError("down")):
            reply = brain._handle_no_think("hello")
        self.assertIn("errored", reply)

    def test_truncation_never_orphans_tool_result(self):
        from jarvis.llm import Brain
        brain = Brain()
        brain.cfg.HISTORY_KEEP = 5
        brain.history = [
            {"role": "system", "content": "sys"},
            {"role": "user", "content": "u1"},
            {"role": "assistant", "content": "a1"},
            {"role": "user", "content": "u2"},
            {"role": "assistant", "content": "calling tool"},
            {"role": "tool", "name": "run_command", "content": "ok"},
            {"role": "assistant", "content": "a2"},
            {"role": "user", "content": "u3"},
            {"role": "assistant", "content": "a3"},
            {"role": "user", "content": "u4"},
        ]
        brain._truncate_history()
        self.assertEqual(brain.history[0]["role"], "system")
        self.assertNotEqual(brain.history[1]["role"], "tool")


if __name__ == "__main__":
    unittest.main()
