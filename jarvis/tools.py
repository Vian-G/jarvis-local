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

# These shells must never be launched by the model. Allowing one would bypass
# the named-tool safety model with an interactive command prompt.
_BLOCKED_APPS = {"cmd", "powershell", "pwsh", "wt", "windowsterminal"}


def _resolve_app(app_name: str) -> str:
    """Normalize a spoken app name to an executable."""
    raw = (app_name or "").strip().strip('"').strip(".").lower()
    if not raw:
        raise ValueError("Empty app name")
    return APP_ALIASES.get(raw, raw)


def open_application(app_name: str) -> str:
    """Open a desktop app, excluding interactive shell applications."""
    target = app_name
    try:
        target = _resolve_app(app_name)
        if target.lower().removesuffix(".exe") in _BLOCKED_APPS:
            return f"Blocked: opening shell application '{target}' is not allowed"
        if target.endswith(":"):
            os.startfile(target)
            return f"Opened {target}"
        exe = shutil.which(target) or target
        subprocess.Popen(["cmd", "/c", "start", "", exe], shell=False)
        return f"Launched {target}"
    except Exception as e:  # noqa: BLE001
        return f"Could not open {target}: {e}"


def close_app(app_name: str) -> str:
    """Close a NAMED application by killing its process."""
    target = _resolve_app(app_name)
    if target.endswith(":"):
        return f"Cannot close {target} — it's a settings page, not a process"
    proc_name = {"wt": "WindowsTerminal"}.get(target, target)
    proc = proc_name if proc_name.endswith(".exe") else f"{proc_name}.exe"
    try:
        p = subprocess.run(["taskkill", "/IM", proc, "/F"],
                           capture_output=True, text=True, timeout=10)
        return f"Closed {target}" if p.returncode == 0 else f"{target} is not running"
    except Exception as e:  # noqa: BLE001
        return f"Could not close {target}: {e}"


def close_active_window() -> str:
    try:
        pyautogui.hotkey("alt", "f4")
        return "Closed active window"
    except Exception as e:  # noqa: BLE001
        return f"Could not close window: {e}"


# ------------------------------------------------------------ browser ------
def open_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return "No URL provided"
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    try:
        webbrowser.open(url)
        return f"Opened {url}"
    except Exception as e:  # noqa: BLE001
        return f"Could not open URL: {e}"


def switch_tab(direction: str = "next") -> str:
    try:
        if (direction or "next").lower() == "previous":
            pyautogui.hotkey("ctrl", "shift", "tab")
        else:
            pyautogui.hotkey("ctrl", "tab")
        return f"Switched tab {direction}"
    except Exception as e:  # noqa: BLE001
        return f"Could not switch tab: {e}"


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
        from pycaw.constants import EDataFlow, ERole
        from pycaw.pycaw import AudioDeviceEnumerator
        enumerator = AudioDeviceEnumerator()
        device = enumerator.GetDefaultAudioEndpoint(EDataFlow.eRender.value,
                                                    ERole.eConsole.value)
        return cast(device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None),
                    POINTER(IAudioEndpointVolume))


def _set_volume_powershell(level: int) -> None:
    """Use Windows Core Audio directly when pycaw/comtypes is unavailable."""
    script = f'''Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioEndpointVolume {{
    int RegisterControlChangeNotify(IntPtr notify); int UnregisterControlChangeNotify(IntPtr notify);
    int GetChannelCount(out uint count); int SetMasterVolumeLevel(float level, Guid eventContext);
    int SetMasterVolumeLevelScalar(float level, Guid eventContext); int GetMasterVolumeLevel(out float level);
    int GetMasterVolumeLevelScalar(out float level); int SetChannelVolumeLevel(uint channel, float level, Guid eventContext);
    int SetChannelVolumeLevelScalar(uint channel, float level, Guid eventContext); int GetChannelVolumeLevel(uint channel, out float level);
    int GetChannelVolumeLevelScalar(uint channel, out float level); int SetMute(bool mute, Guid eventContext);
    int GetMute(out bool mute); int GetVolumeStepInfo(out uint step, out uint stepCount);
    int VolumeStepUp(Guid eventContext); int VolumeStepDown(Guid eventContext); int QueryHardwareSupport(out uint hardwareSupport);
    int GetVolumeRange(out float min, out float max, out float increment);
}}
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
class MMDeviceEnumeratorComObject {{}}
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDeviceEnumerator {{
    int NotImpl1(); int GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice device);
}}
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDevice {{
    int Activate(ref Guid iid, int clsCtx, IntPtr activationParams, out IAudioEndpointVolume volume);
}}
public class VolumeControl {{
    public static void Set(float level) {{
        var enumerator = (IMMDeviceEnumerator)new MMDeviceEnumeratorComObject();
        IMMDevice device; enumerator.GetDefaultAudioEndpoint(0, 0, out device);
        var iid = typeof(IAudioEndpointVolume).GUID; IAudioEndpointVolume volume;
        device.Activate(ref iid, 23, IntPtr.Zero, out volume);
        volume.SetMasterVolumeLevelScalar(level, Guid.Empty);
    }}
}}
'@
[VolumeControl]::Set({level / 100.0})'''
    p = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                       capture_output=True, text=True, timeout=10)
    if p.returncode != 0:
        raise RuntimeError((p.stderr or p.stdout or "PowerShell volume fallback failed").strip())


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
    except Exception as pycaw_error:  # noqa: BLE001
        try:
            _set_volume_powershell(level)
            return f"Volume set to {level} (Windows fallback)"
        except Exception as fallback_error:  # noqa: BLE001
            return f"Volume control unavailable: pycaw={pycaw_error}; fallback={fallback_error}"


def mute_volume(mute: bool = True) -> str:
    try:
        vol = _get_volume_interface()
        vol.SetMute(1 if mute else 0, None)
        return "Muted" if mute else "Unmuted"
    except Exception as e:  # noqa: BLE001
        return f"Mute unavailable: {e}"


# ------------------------------------------------------------ keyboard ------
_VALID_KEYS = {
    "ctrl", "shift", "alt", "win", "tab", "enter", "esc", "escape",
    "space", "backspace", "delete", "home", "end", "pageup", "pagedown",
    "up", "down", "left", "right", "f1", "f2", "f3", "f4", "f5", "f6",
    "f7", "f8", "f9", "f10", "f11", "f12", "printscreen", "volumeup",
    "volumedown", "volumemute", "playpause", "nexttrack", "prevtrack",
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
        return f"Pressed {'+'.join(parts)}"
    except Exception as e:  # noqa: BLE001
        return f"Could not press keys: {e}"


def media_control(action: str = "playpause") -> str:
    action = (action or "playpause").lower().replace(" ", "")
    mapping = {"playpause": "playpause", "play": "playpause", "pause": "playpause",
               "next": "nexttrack", "nexttrack": "nexttrack", "skip": "nexttrack",
               "previous": "prevtrack", "prevtrack": "prevtrack", "back": "prevtrack",
               "mute": "volumemute"}
    key = mapping.get(action)
    if not key:
        return f"Unknown media action: {action}"
    try:
        pyautogui.press(key)
        return f"Media: {action}"
    except Exception as e:  # noqa: BLE001
        return f"Could not control media: {e}"


# -------------------------------------------------------------- windows -----
def focus_window(title: str) -> str:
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


def take_screenshot(name: str = "") -> str:
    try:
        desktop = Path(os.environ.get("USERPROFILE", str(Path.home()))) / "Desktop"
        if not desktop.exists():
            desktop = Path.home()
        ts = time.strftime("%Y%m%d_%H%M%S")
        safe = re.sub(r"[^\w\-]", "_", name or "jarvis")[:40]
        path = desktop / f"{safe}_{ts}.png"
        pyautogui.screenshot(str(path))
        return f"Screenshot saved: {path.name}"
    except Exception as e:  # noqa: BLE001
        return f"Screenshot failed: {e}"


# ------------------------------------------------- allowlisted shell --------
_DENY = re.compile(r"\b(format|diskpart|rmdir\s+/s|del\s+/[sf]|rd\s+/s|reg\s+delete|shutdown|bcdedit|irm\s+|iex\s+|curl.+\|\s*iex|wget.+\|\s*|bitsadmin)\b", re.I)
_ALLOW = ("dir ", "where ", "tasklist", "systeminfo", "ipconfig", "ping ",
          "whoami", "echo ", "explorer ", "hostname")


def run_command(command: str) -> str:
    cmd = (command or "").strip()
    if not cmd:
        return "Empty command"
    if _DENY.search(cmd):
        return "Blocked dangerous command."
    if ">" in cmd:
        return "Blocked: file redirection not allowed"
    if not cmd.lower().startswith(_ALLOW):
        return f"Not in allowlist: {cmd}"
    try:
        p = subprocess.run(["cmd", "/c", cmd], capture_output=True, text=True, timeout=15)
        return ((p.stdout or p.stderr).strip() or "OK")[:1500]
    except Exception as e:  # noqa: BLE001
        return str(e)


TOOL_MAP = {
    "open_application": open_application, "close_app": close_app,
    "close_active_window": close_active_window, "open_url": open_url,
    "switch_tab": switch_tab, "set_volume": set_volume, "mute_volume": mute_volume,
    "press_hotkey": press_hotkey, "media_control": media_control,
    "focus_window": focus_window, "take_screenshot": take_screenshot,
    "run_command": run_command,
}
