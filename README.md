# Jarvis Local

Always-on, fully local voice assistant for Windows. Wake-free VAD mic -> **faster-whisper** (GTX 1060 friendly) -> **Ollama** (Qwen 3.5 4B default) with tool calling -> spoken replies.

Tested on: GTX 1060 6GB, i7-6700K, 12GB RAM, Python 3.13, Windows.

## Stack

| Layer | Tool |
|---|---|
| STT | faster-whisper `small.en` (`int8_float32` on Pascal, not `float16`) |
| Brain | Ollama `qwen3.5:4b` (or `qwen2.5:7b`) with tool loop |
| Actions | Named tools + allowlisted shell (no raw shell) |
| TTS | pyttsx3 (swap Piper later) |

## Setup

```bash
git clone https://github.com/Vian-G/jarvis-local.git
cd jarvis-local
pip install -r requirements.txt
pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*" nvidia-cuda-nvrtc-cu12
ollama pull qwen3.5:4b
python run.py
```

## Say things like

- "Open Chrome and go to YouTube, then switch tab."
- "Launch Task Manager."
- "Set volume to 30."
- "What is my IP?"

## Why not raw shell access?

A 4B model + occasional STT mishears + `os.system(anything)` = one bad `del` away from regret. Tools are aliased (`task`/`Task Manager` -> `taskmgr`) and shell commands go through an allowlist.

## Config

Env vars: `JARVIS_LLM_MODEL`, `JARVIS_STT_MODEL`, `JARVIS_STT_DEVICE`, `JARVIS_MIC_THRESHOLD`, `JARVIS_SILENCE_SEC`.

## Roadmap

- openWakeWord hotword
- Piper/Kokoro TTS
- Chrome DevTools Protocol tab control
