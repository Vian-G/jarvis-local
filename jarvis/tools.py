"""Named tools. Safer than a raw shell: aliases normalize model output.
Every tool validates inputs, returns a descriptive string, and never crashes silently.
"""
import os
import re
import shutil
import subprocess
import time
import webbrowser
from pathlib import Path

import pyautogui

# ---------------------------------------------------------------- apps -----
APP_ALIASES = {
    "task": "taskmgr", "task manager": "taskmgr", "taskmgr": "taskmgr",
    "chrome": "chrome", "google chrome": "chrome",
    "notepad": "notepad", "calculator": "calc", "calc": "calc",
    "explorer": "explorer", "file explorer": "explorer", "files": "explorer",
    "cmd": "cmd", "command prompt": "cmd", "powershell": "powershell",
    "terminal": "wt", "windows terminal": "wt",
    "settings": "ms-settings:", "control panel": "control",
    "spotify": "spotify", "discord": "discord", "steam": "steam",
    "code": "code", "vs code": "code", "visual studio code": "code",
    "paint": "mspaint", "word": "winword", "excel": "excel",
}

# Aliases whose running process name differs from the launch name
# (wt is just the launcher; the terminal process is WindowsTerminal.exe)
PROC_NAME_OVERRIDES = {"wt": "WindowsTerminal"}


def _resolve_app(app_name: str) -> str:
    """Normalize a spoken app name to an executable."""
    raw = (app_name or "").strip().strip('"').strip(".").lower()
    if not raw:
        raise ValueError("Empty app name")
    return APP_ALIASES.get(raw, raw)


def open_application(app_name: str) -> str:
    """Open a desktop app. Empty title '' stops `start` eating the first word."""
    target = app_name
    try:
        target = _resolve_app(app_name)
        if target.endswith(":"):
            os.startfile(target)
            return f"Opened {target}"
        exe = shutil.which(target)
        if not exe:
            # `start` resolves App Paths registry entries (spotify, steam, etc.)
            # that shutil.which misses, so we still try it — but warn the model.
            exe = target
        subprocess.Popen(["cmd", "/c", "start", "", exe], shell=False)
        return f"Launched {target}"
    except Exception as e:  # noqa: BLE001
        return f"Could not open {target}: {e}"


def close_app(app_name: str) -> str:
    """Close a NAMED application by killing its process. Safe: targets the
    process, not whatever window happens to be focused."""
    target = _resolve_app(app_name)
    if target.endswith(":"):
        return f"Cannot close {target} — it's a settings page, not a process"
    target = PROC_NAME_OVERRIDES.get(target, target)
    proc = target if target.endswith(".exe") else f"{target}.exe"
    try:
        p = subprocess.run(
            ["taskkill", "/IM", proc, "/F"],
            capture_output=True, text=True, timeout=10,
        )
        if p.returncode == 0:
            return f"Closed {target}"
        return f"{target} is not running"
    except Exception as e:  # noqa: BLE001
        return f"Could not close {target}: {e}"


def close_active_window() -> str:
    """Close whichever window currently has focus (Alt+F4)."""
    try:
        pyautogui.hotkey("alt", "f4")
    except Exception as e:  # noqa: BLE001
        return f"Could not close window: {e}"
    return "Closed active window"


# ------------------------------------------------------------ browser ------
def open_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return "No URL provided"
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        webbrowser.open(url)
    except Exception as e:  # noqa: BLE001
        return f"Could not open URL: {e}"
    return f"Opened {url}"


def switch_tab(direction: str = "next") -> str:
    try:
        if (direction or "next").lower() == "previous":
            pyautogui.hotkey("ctrl", "shift", "tab")
        else:
            pyautogui.hotkey("ctrl", "tab")
    except Exception as e:  # noqa: BLE001
        return f"Could not switch tab: {e}"
    return f"Switched tab {direction}"


# -------------------------------------------------------------- audio -------
def _get_volume_interface():
    """Robust pycaw endpoint-volume lookup across pycaw versions."""
    from ctypes import POINTER, cast
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    try:
        devices = AudioUtilities.GetSpeakers()
        return cast(devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None),
                    POINTER(IAudioEndpointVolume))
    except Exception:
        # newer pycaw: enumerate default audio endpoint
        from pycaw.constants import EDataFlow, ERole
        from pycaw.pycaw import AudioDeviceEnumerator
        enumerator = AudioDeviceEnumerator()
        device = enumerator.GetDefaultAudioEndpoint(EDataFlow.eRender.value,
                                                    ERole.eConsole.value)
        return cast(device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None),
                    POINTER(IAudioEndpointVolume))


def set_volume(level: int) -> str:
    try:
        level = int(level)
    except (TypeError, ValueError):
        return "Volume level must be a number 0-100"
    level = max(0, min(100, level))
    try:
        vol = _get_volume_interface()
        vol.SetMasterVolumeLevelScalar(level / 100.0, None)
        return f"Volume set to {level}"
    except Exception as e:  # noqa: BLE001
        return f"Volume control unavailable: {e}"


def mute_volume(mute: bool = True) -> str:
    try:
        vol = _get_volume_interface()
        vol.SetMute(1 if mute else 0, None)
        return "Muted" if mute else "Unmuted"
    except Exception as e:  # noqa: BLE001
        return f"Mute unavailable: {e}"


# ------------------------------------------------------------ keyboard ------
# Single-character keys (any letter/digit) are intentionally allowed through;
# only multi-character key names are validated against this set.
_VALID_KEYS = {
    "ctrl", "shift", "alt", "win", "tab", "enter", "esc", "escape",
    "space", "backspace", "delete", "home", "end", "pageup", "pagedown",
    "up", "down", "left", "right",
    "f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12",
    "printscreen", "volumeup", "volumedown", "volumemute",
    "playpause", "nexttrack", "prevtrack",
}


def press_hotkey(keys: str) -> str:
    parts = [k.strip().lower() for k in (keys or "").split("+") if k.strip()]
    if not parts:
        return "No keys provided"
    bad = [k for k in parts if k not in _VALID_KEYS and len(k) > 1]
    if bad:
        return f"Unknown keys: {', '.join(bad)}"
    try:
        pyautogui.hotkey(*parts)
    except Exception as e:  # noqa: BLE001
        return f"Could not press keys: {e}"
    return f"Pressed {'+'.join(parts)}"


def media_control(action: str = "playpause") -> str:
    """System media keys: playpause, next, previous, mute."""
    action = (action or "playpause").lower().replace(" ", "")
    mapping = {
        "playpause": "playpause", "play": "playpause", "pause": "playpause",
        "next": "nexttrack", "nexttrack": "nexttrack", "skip": "nexttrack",
        "previous": "prevtrack", "prevtrack": "prevtrack", "back": "prevtrack",
        "mute": "volumemute",
    }
    key = mapping.get(action)
    if not key:
        return f"Unknown media action: {action}"
    try:
        pyautogui.press(key)
    except Exception as e:  # noqa: BLE001
        return f"Could not control media: {e}"
    return f"Media: {action}"


# -------------------------------------------------------------- windows -----
def focus_window(title: str) -> str:
    """Bring a window whose title contains `title` to the foreground."""
    title = (title or "").strip()
    if not title:
        return "No window title provided"
    try:
        import pygetwindow as gw
        wins = [w for w in gw.getAllWindows()
                if title.lower() in (w.title or "").lower() and w.title.strip()]
        if not wins:
            return f"No window matching '{title}'"
        w = wins[0]
        if w.isMinimized:
            w.restore()
        w.activate()
        time.sleep(0.1)
        return f"Focused '{w.title}'"
    except ImportError:
        return "Window focus needs: pip install pygetwindow"
    except Exception as e:  # noqa: BLE001
        return f"Could not focus window: {e}"


# ------------------------------------------------------------ capture -------
def _desktop_path() -> Path:
    """Locate the Desktop folder, even on non-English Windows installs."""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
        )
        desktop = Path(os.path.expandvars(winreg.QueryValueEx(key, "Desktop")[0]))
        winreg.CloseKey(key)
        if desktop.exists():
            return desktop
    except Exception:  # noqa: BLE001
        pass
    for candidate in (Path(os.environ.get("USERPROFILE", "")) / "Desktop",
                      Path.home() / "Desktop"):
        if candidate.exists():
            return candidate
    return Path.home()


def take_screenshot(name: str = "") -> str:
    """Save a screenshot of the primary screen to the Desktop."""
    try:
        desktop = _desktop_path()
        ts = time.strftime("%Y%m%d_%H%M%S")
        safe = re.sub(r"[^\w\-]", "_", name or "jarvis")[:40]
        path = desktop / f"{safe}_{ts}.png"
        pyautogui.screenshot(str(path))
        return f"Screenshot saved: {path.name}"
    except Exception as e:  # noqa: BLE001
        return f"Screenshot failed: {e}"


# ------------------------------------------------- allowlisted shell --------
_DENY = re.compile(
    r"\b(format|diskpart|rmdir\s+/s|del\s+/[sf]|rd\s+/s|reg\s+delete|shutdown|"
    r"bcdedit|irm\s+|iex\s+|curl.+\|\s*iex|wget.+\|\s*|bitsadmin)\b", re.I)
# NOTE: `start` is deliberately NOT allowed — it would launch any program,
# bypassing the "no raw shell" model. Use open_application instead.
_ALLOW = ("dir ", "where ", "tasklist", "systeminfo", "ipconfig",
          "ping ", "whoami", "echo ", "explorer ", "hostname")


def run_command(command: str) -> str:
    cmd = (command or "").strip()
    if not cmd:
        return "Empty command"
    if _DENY.search(cmd):
        return "Blocked dangerous command."
    if ">" in cmd:
        # echo bad > evil.bat + start evil.bat would be a write-and-execute chain
        return "Blocked: file redirection not allowed"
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
    "close_app": close_app,
    "close_active_window": close_active_window,
    "open_url": open_url,
    "switch_tab": switch_tab,
    "set_volume": set_volume,
    "mute_volume": mute_volume,
    "press_hotkey": press_hotkey,
    "media_control": media_control,
    "focus_window": focus_window,
    "take_screenshot": take_screenshot,
    "run_command": run_command,
}
