# Jarvis Local

Always-on, fully local voice assistant for Windows. VAD mic -> **faster-whisper** (GTX 1060 friendly) -> **Ollama** (Qwen 3.5 4B default) with tool calling -> spoken replies.

Tested on: GTX 1060 6GB, i7-6700K, 12GB RAM, Python 3.13, Windows.

## Stack

| Layer | Tool |
|---|---|
| STT | faster-whisper `small.en` (`int8_float32` on Pascal, not `float16`) |
| Brain | Ollama `qwen3.5:4b` (or `qwen2.5:7b`) with multi-step tool loop |
| Actions | Named tools + allowlisted shell (no raw shell) |
| TTS | pyttsx3 (swap Piper later) |

## Setup

```bash
git clone https://github.com/Vian-G/jarvis-local.git
cd jarvis-local
pip install -r requirements.txt -r requirements-gpu.txt
ollama pull qwen3.5:4b
python run.py
```

Debug the brain/tools without a mic:

```bash
python run.py --text "open notepad and go to youtube.com"
```

## Say things like

- "Open Chrome and go to YouTube, then switch tab."
- "Launch Task Manager."
- "Set volume to 30."
- "What is my IP?"
- "Stop" / "quit" to exit.

## Troubleshooting

| Error | Fix |
|---|---|
| `Requested float16 compute type... not supported` | Pascal GPUs (GTX 10xx) can't do FP16. Use `int8_float32` (default in config). |
| `Library cublas64_12.dll is not found` | `pip install -r requirements-gpu.txt`. `jarvis/bootstrap.py` auto-adds the DLL dirs. |
| Ollama: `PTX was compiled with an unsupported toolchain` | Update your NVIDIA driver, reboot. Ollama's bundled CUDA needs a newer driver. |
| "no app called Task" | Fixed: aliases map `task`/`Task Manager` -> `taskmgr`, and `start ""` is used correctly. |
| HF symlink warning | Suppressed in code; or enable Windows Developer Mode. |

## Why not raw shell access?

A 4B model + occasional STT mishears + `os.system(anything)` = one bad `del` away from regret. Tools are aliased (`task` -> `taskmgr`) and shell commands go through an allowlist + denylist (`tests/test_smoke.py` guards the safety layer).

## Config

Env vars: `JARVIS_LLM_MODEL`, `JARVIS_STT_MODEL`, `JARVIS_STT_DEVICE`, `JARVIS_MIC_THRESHOLD`, `JARVIS_SILENCE_SEC`.

## Tests

```bash
python -m pytest tests/
```

## Roadmap

- openWakeWord hotword
- Piper/Kokoro TTS
- Chrome DevTools Protocol tab control
