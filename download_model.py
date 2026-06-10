import os
import sys
import urllib.request
from pathlib import Path

# Small-ish GGUF model. You can replace this URL with another GGUF model later.
MODEL_URL = "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf"
MODEL_NAME = "qwen2.5-0.5b-instruct-q4_k_m.gguf"

def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

def progress(block_num, block_size, total_size):
    if total_size <= 0:
        return
    downloaded = block_num * block_size
    percent = min(100, downloaded * 100 / total_size)
    mb_done = downloaded / (1024 * 1024)
    mb_total = total_size / (1024 * 1024)
    print(f"\rDownloading AI model: {percent:5.1f}% ({mb_done:.1f}/{mb_total:.1f} MB)", end="")

def main():
    models_dir = app_dir() / "models"
    models_dir.mkdir(exist_ok=True)
    target = models_dir / MODEL_NAME

    if target.exists() and target.stat().st_size > 10_000_000:
        print(f"Model already exists: {target}")
        return 0

    print("SmartSpace AI - Local AI model downloader")
    print(f"Target: {target}")
    print("This can take a while depending on your internet speed.")
    try:
        urllib.request.urlretrieve(MODEL_URL, target, progress)
        print("\nDownload complete.")
        return 0
    except Exception as exc:
        print(f"\nDownload failed: {exc}")
        if target.exists():
            try:
                target.unlink()
            except Exception:
                pass
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
