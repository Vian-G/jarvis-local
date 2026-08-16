"""Named tools. Safer than a raw shell: aliases normalize model output."""
import os
import re
import shutil
import subprocess
import webbrowser

import pyautogui

APP_ALIASES = {
    "task": "taskmgr", "task manager": "taskmgr", "taskmgr": "taskmgr",
    "chrome": "chrome", "google chrome": "chrome",
    "notepad": "notepad", "calculator": "calc", "calc": "calc",
    "explorer": "explorer", "file explorer": "explorer",
    "cmd": "cmd", "powershell": "powershell",
    "settings": "ms-settings:",
    "spotify": "spotify", "discord": "discord", "steam": "steam",
}


def open_application(app_name: str) -> str:
    """Open a desktop app. Empty title '' stops `start` eating the first word."""
    raw = (app_name or "").strip().strip('"')
    target = APP_ALIASES.get(raw.lower(), raw)
    if target.endswith(":"):
        os.startfile(target)
        return f"Opened {target}"
    exe = shutil.which(target) or target
    subprocess.Popen(["cmd", "/c", "start", "", exe], shell=False)
    return f"Opened {target}"


def open_url(url: str) -> str:
    if not url.startswith("http"):
        url = "https://" + url
    webbrowser.open(url)
    return f"Opened {url}"


def switch_tab(direction: str = "next") -> str:
    if direction == "previous":
        pyautogui.hotkey("ctrl", "shift", "tab")
    else:
        pyautogui.hotkey("ctrl", "tab")
    return f"Switched tab {direction}"


def close_window() -> str:
    pyautogui.hotkey("alt", "f4")
    return "Closed active window"


def set_volume(level: int) -> str:
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    dev = AudioUtilities.GetSpeakers()
    vol = cast(dev.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None),
               POINTER(IAudioEndpointVolume))
    vol.SetMasterVolumeLevelScalar(max(0, min(100, level)) / 100.0, None)
    return f"Volume set to {level}"


def press_hotkey(keys: str) -> str:
    pyautogui.hotkey(*[k.strip() for k in keys.split("+")])
    return f"Pressed {keys}"


# --- allowlisted shell: long tail without a raw prompt ---------------------
_DENY = re.compile(
    r"\b(format|diskpart|rmdir\s+/s|del\s+/[sf]|rd\s+/s|reg\s+delete|shutdown|"
    r"bcdedit|irm\s+|iex\s+|curl.+\|\s*iex)\b", re.I)
_ALLOW = ("dir ", "where ", "tasklist", "systeminfo", "ipconfig",
          "ping ", "whoami", "echo ", "start ", "explorer ")


def run_command(command: str) -> str:
    cmd = command.strip()
    if _DENY.search(cmd):
        return "Blocked dangerous command."
    if not cmd.lower().startswith(_ALLOW):
        return f"Not in allowlist: {cmd}"
    try:
        # cmd /c, not powershell: in PowerShell `where` is aliased to Where-Object
        p = subprocess.run(["cmd", "/c", cmd],
                           capture_output=True, text=True, timeout=15)
        return ((p.stdout or p.stderr).strip() or "OK")[:1500]
    except Exception as e:  # noqa: BLE001
        return str(e)


TOOL_MAP = {
    "open_application": open_application,
    "open_url": open_url,
    "switch_tab": switch_tab,
    "close_window": close_window,
    "set_volume": set_volume,
    "press_hotkey": press_hotkey,
    "run_command": run_command,
}
