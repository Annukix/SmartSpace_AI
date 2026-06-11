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


def main(progress_callback=None):
    """
    Download the AI model.
    progress_callback(percent: int, status: str) is optional for GUI integration.
    """
    models_dir = app_dir() / "models"
    models_dir.mkdir(exist_ok=True)
    target = models_dir / MODEL_NAME

    if target.exists() and target.stat().st_size > 10_000_000:
        msg = f"Model already exists: {target}"
        print(msg)
        if progress_callback:
            progress_callback(100, "Model already installed")
        return True

    print("SmartSpace AI - Local AI model downloader")
    print(f"Target: {target}")
    print("This can take a while depending on your internet speed.")

    if progress_callback:
        progress_callback(0, "Starting download...")

    def download_progress(block_num, block_size, total_size):
        if total_size <= 0:
            return
        downloaded = block_num * block_size
        percent = min(100, int(downloaded * 100 / total_size))
        mb_done = downloaded / (1024 * 1024)
        mb_total = total_size / (1024 * 1024)
        
        status = f"Downloading... ({mb_done:.1f}/{mb_total:.1f} MB)"
        
        if progress_callback:
            progress_callback(percent, status)
        else:
            print(f"\r{status} - {percent:5.1f}%", end="")

    try:
        urllib.request.urlretrieve(MODEL_URL, target, download_progress)
        
        final_msg = "Download complete! Model installed successfully."
        print(f"\n{final_msg}")
        
        if progress_callback:
            progress_callback(100, "Download complete!")
        
        return True

    except Exception as exc:
        error_msg = f"Download failed: {exc}"
        print(f"\n{error_msg}")
        
        if target.exists():
            try:
                target.unlink()
            except Exception:
                pass
                
        if progress_callback:
            progress_callback(0, f"Error: {exc}")
        
        return False


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)