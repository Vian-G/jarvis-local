"""Adds nvidia-cublas/cudnn pip DLLs to PATH before faster-whisper loads."""
import os
import sys
from pathlib import Path


def add_nvidia_dlls() -> None:
    if sys.platform != "win32":
        return  # pip CUDA wheels only matter on Windows
    site = Path(sys.prefix) / "Lib" / "site-packages" / "nvidia"
    for sub in ("cublas", "cudnn", "cuda_nvrtc", "cuda_runtime"):
        lib = site / sub / "bin"
        if not lib.exists():
            lib = site / sub / "lib"
        if lib.exists():
            os.add_dll_directory(str(lib))
            os.environ["PATH"] = str(lib) + os.pathsep + os.environ.get("PATH", "")
