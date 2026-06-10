import os
import sys
from pathlib import Path

def human_size(num: int) -> str:
    step = 1024.0
    units = ["B", "KB", "MB", "GB", "TB"]
    n = float(num)
    for unit in units:
        if n < step:
            return f"{n:.1f} {unit}"
        n /= step
    return f"{n:.1f} PB"

def app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]

def model_paths():
    models = app_root() / "models"
    if not models.exists():
        return []
    return list(models.glob("*.gguf"))

def safe_walk(root: str):
    for current, dirs, files in os.walk(root, topdown=True):
        dirs[:] = [d for d in dirs if not d.startswith("$") and d not in {"System Volume Information", "WindowsApps"}]
        yield current, dirs, files


def is_protected_path(path: str) -> bool:
    """Return True for Windows/system/application locations that should not be cleaned automatically."""
    try:
        p = Path(path).resolve()
        text = str(p).lower()
    except Exception:
        text = str(path).lower()

    protected_parts = [
        "\\windows\\",
        "\\program files\\",
        "\\program files (x86)\\",
        "\\programdata\\microsoft\\",
        "\\appdata\\local\\microsoft\\windows\\",
        "\\appdata\\roaming\\microsoft\\windows\\",
        "\\system volume information\\",
        "\\$recycle.bin\\",
    ]
    return any(part in text for part in protected_parts)
