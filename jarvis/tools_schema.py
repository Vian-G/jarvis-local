"""Ollama tool-calling schemas matching jarvis.tools."""
TOOLS = [
    {"type": "function", "function": {
        "name": "open_application",
        "description": "Open desktop apps. Use exe names: taskmgr, notepad, calc, chrome, explorer, code. Task Manager is always taskmgr.",
        "parameters": {"type": "object",
                       "properties": {"app_name": {"type": "string"}},
                       "required": ["app_name"]}}},
    {"type": "function", "function": {
        "name": "close_app",
        "description": "Close a named application by process name: chrome, code, notepad, spotify. Use this for 'close X' requests.",
        "parameters": {"type": "object",
                       "properties": {"app_name": {"type": "string"}},
                       "required": ["app_name"]}}},
    {"type": "function", "function": {
        "name": "close_active_window",
        "description": "Close the currently focused window (Alt+F4). Only for 'close this window'.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "open_url",
        "description": "Open a website like youtube.com or github.com",
        "parameters": {"type": "object",
                       "properties": {"url": {"type": "string"}},
                       "required": ["url"]}}},
    {"type": "function", "function": {
        "name": "switch_tab",
        "description": "Switch browser tab",
        "parameters": {"type": "object",
                       "properties": {"direction": {"type": "string", "enum": ["next", "previous"]}},
                       "required": ["direction"]}}},
    {"type": "function", "function": {
        "name": "set_volume",
        "description": "Set master volume 0-100",
        "parameters": {"type": "object",
                       "properties": {"level": {"type": "integer"}},
                       "required": ["level"]}}},
    {"type": "function", "function": {
        "name": "mute_volume",
        "description": "Mute or unmute system audio",
        "parameters": {"type": "object",
                       "properties": {"mute": {"type": "boolean"}},
                       "required": ["mute"]}}},
    {"type": "function", "function": {
        "name": "press_hotkey",
        "description": "Press keys like ctrl+s, alt+tab, win+d",
        "parameters": {"type": "object",
                       "properties": {"keys": {"type": "string"}},
                       "required": ["keys"]}}},
    {"type": "function", "function": {
        "name": "media_control",
        "description": "Media keys: playpause, next, previous, mute",
        "parameters": {"type": "object",
                       "properties": {"action": {"type": "string",
                                                   "enum": ["playpause", "next", "previous", "mute"]}},
                       "required": ["action"]}}},
    {"type": "function", "function": {
        "name": "focus_window",
        "description": "Bring a window to the front by title keyword, e.g. 'chrome', 'code'",
        "parameters": {"type": "object",
                       "properties": {"title": {"type": "string"}},
                       "required": ["title"]}}},
    {"type": "function", "function": {
        "name": "take_screenshot",
        "description": "Save a screenshot to the Desktop",
        "parameters": {"type": "object",
                       "properties": {"name": {"type": "string"}}}}},
    {"type": "function", "function": {
        "name": "run_command",
        "description": "Allowlisted read-only shell command (dir, tasklist, ipconfig, ping, explorer). No file redirection.",
        "parameters": {"type": "object",
                       "properties": {"command": {"type": "string"}},
                       "required": ["command"]}}},
]
