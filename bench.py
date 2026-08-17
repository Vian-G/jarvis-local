"""Benchmark the Ollama brain: load / prompt-eval / generation tok/s.

Usage:
    python bench.py            # uses JARVIS_LLM_MODEL or qwen3.5:4b
    python bench.py qwen2.5:7b # benchmark a specific model

Reference for a GTX 1060 6GB:
    generation 15-25 tok/s -> full GPU, healthy
    generation  4-8  tok/s -> CPU offload (VRAM contention with Whisper)
    slow prompt eval only  -> normal; system prompt + tool schemas are re-read each call
"""
import os
import sys

import ollama

MODEL = sys.argv[1] if len(sys.argv) > 1 else os.getenv("JARVIS_LLM_MODEL", "qwen3.5:4b")


def bench(prompt: str, think, label: str) -> None:
    r = ollama.generate(
        model=MODEL,
        prompt=prompt,
        think=think,
        options={"num_ctx": 2048, "temperature": 0.2},
    )
    gen_tps = r["eval_count"] / (r["eval_duration"] / 1e9) if r["eval_duration"] else 0
    prompt_tps = (r["prompt_eval_count"] / (r["prompt_eval_duration"] / 1e9)
                  if r["prompt_eval_duration"] else 0)
    print(f"--- {label}")
    print(f"load:        {r['load_duration']/1e9:6.2f}s  (model load; only slow on first call)")
    print(f"prompt eval: {prompt_tps:6.1f} tok/s")
    print(f"generation:  {gen_tps:6.1f} tok/s")
    print(f"total:       {r['total_duration']/1e9:6.2f}s\n")


def main() -> None:
    print(f"Benchmarking {MODEL}...\n")
    try:
        bench("Explain how a transistor works in about 150 words.", None,
              "default settings")
    except Exception as e:
        print(f"Benchmark failed — is Ollama running? ({e})")
        return
    try:
        bench("Explain how a transistor works in about 150 words.", False,
              "think=False (no reasoning monologue)")
    except Exception as e:
        print(f"think=False not supported by this model/ollama: {e}\n")
    print("Tip: run `ollama ps` in another terminal to check PROCESSOR (want 100% GPU).")


if __name__ == "__main__":
    main()
