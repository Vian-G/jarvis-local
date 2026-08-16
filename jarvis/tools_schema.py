"""Ollama tool-calling schemas matching jarvis.tools."""
TOOLS = [
    {"type": "function", "function": {
        "name": "open_application",
        "description": "Open desktop apps. Use exe names: taskmgr, notepad, calc, chrome, explorer. Task Manager is always taskmgr.",
        "parameters": {"type": "object",
                       "properties": {"app_name": {"type": "string"}},
                       "required": ["app_name"]}}},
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
        "name": "close_window",
        "description": "Close the focused window",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "set_volume",
        "description": "Set master volume 0-100",
        "parameters": {"type": "object",
                       "properties": {"level": {"type": "integer"}},
                       "required": ["level"]}}},
    {"type": "function", "function": {
        "name": "press_hotkey",
        "description": "Press keys like ctrl+s, alt+tab, win+d",
        "parameters": {"type": "object",
                       "properties": {"keys": {"type": "string"}},
                       "required": ["keys"]}}},
    {"type": "function", "function": {
        "name": "run_command",
        "description": "Allowlisted shell command (dir, tasklist, ipconfig, ping, start, explorer).",
        "parameters": {"type": "object",
                       "properties": {"command": {"type": "string"}},
                       "required": ["command"]}}},
]
