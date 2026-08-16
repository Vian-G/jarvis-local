# Jarvis Local

Always-on, fully local voice assistant for Windows. VAD mic -> **faster-whisper** (GTX 1060 friendly) -> **Ollama** (Qwen 3.5 4B default) with tool calling -> spoken replies.

Tested on: GTX 1060 6GB, i7-6700K, 12GB RAM, Python 3.13, Windows.

## Stack

| Layer | Tool |
|---|---|
| STT | faster-whisper `small.en` (`int8_float32` on Pascal, not `float16`) |
| Brain | Ollama `qwen3.5:4b` (or `qwen2.5:3b`) with multi-step tool loop, thinking disabled |
| Actions | 12 named tools + allowlisted shell (no raw shell) |
| TTS | pyttsx3 (swap Piper later) |

## Setup

```bash
git clone https://github.com/Vian-G/jarvis-local.git
cd jarvis-local
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-gpu.txt
ollama pull qwen3.5:4b
.\.venv\Scripts\python.exe run.py
```

Debug the brain/tools without a mic:

```bash
.\.venv\Scripts\python.exe run.py --text "open notepad and go to youtube.com"
```

## What Jarvis can do

- **Apps**: open/close by name (Task Manager, Chrome, VS Code, Spotify...)
- **Browser**: open URLs, switch tabs
- **Audio**: set volume 0-100, mute/unmute, media play/pause/skip
- **Windows**: close active window, focus a window by title, screenshot
- **Keyboard**: hotkeys (ctrl+s, alt+tab, win+d)
- **Shell**: allowlisted read-only commands (ipconfig, tasklist, dir, ping)
- **Chat**: general questions answered without tools

## Troubleshooting

| Error | Fix |
|---|---|
| `Requested float16 compute type... not supported` | Pascal GPUs (GTX 10xx) can't do FP16. Use `int8_float32` (default). |
| `Library cublas64_12.dll is not found` | `pip install -r requirements-gpu.txt`. `bootstrap.py` auto-adds DLL dirs. |
| Ollama: `PTX was compiled with an unsupported toolchain` | Update NVIDIA driver, reboot. |
| "no app called Task" | Fixed: aliases map `task`/`Task Manager` -> `taskmgr`. |
| Model very slow (<10 tok/s) | Restart PC (clears stuck CUDA state), ensure only ONE llama-server in nvidia-smi, keep VRAM <90%. |
| PowerShell blocks Activate.ps1 | Use `.\.venv\Scripts\python.exe` directly — no activation needed. |

## Why not raw shell access?

A 4B model + occasional STT mishears + `os.system(anything)` = one bad `del` away from regret. Tools are aliased (`task` -> `taskmgr`), "close Chrome" kills the chrome process (not your focused window), and shell commands go through an allowlist + denylist guarded by tests.

## Config

Env vars: `JARVIS_LLM_MODEL`, `JARVIS_STT_MODEL`, `JARVIS_STT_DEVICE`, `JARVIS_MIC_THRESHOLD`, `JARVIS_SILENCE_SEC`, `JARVIS_LLM_NUM_CTX`.

## Tests

```bash
.\.venv\Scripts\python.exe -m pytest tests/
```

## Roadmap

- openWakeWord hotword
- Piper/Kokoro TTS
- Chrome DevTools Protocol tab control
- Deep mode: route complex questions to a bigger model
