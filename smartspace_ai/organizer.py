import os
import shutil
from pathlib import Path

CATEGORIES = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".xls", ".xlsx", ".ppt", ".pptx"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff", ".svg"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Installers": {".exe", ".msi", ".dmg", ".pkg"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".cpp", ".c", ".cs", ".java", ".json", ".xml"},
}

def category_for(path: str) -> str:
    ext = Path(path).suffix.lower()
    for category, exts in CATEGORIES.items():
        if ext in exts:
            return category
    return "Other"

def unique_target(path: Path) -> Path:
    if not path.exists():
        return path
    stem, suffix = path.stem, path.suffix
    parent = path.parent
    i = 1
    while True:
        candidate = parent / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1

def organize_folder(folder: str) -> int:
    folder_path = Path(folder)
    target_root = folder_path / "_SmartSpace_Sorted"
    target_root.mkdir(exist_ok=True)
    moved = 0

    for item in folder_path.iterdir():
        if item.name == "_SmartSpace_Sorted":
            continue
        if item.is_file():
            cat = category_for(str(item))
            dest_dir = target_root / cat
            dest_dir.mkdir(exist_ok=True)
            dest = unique_target(dest_dir / item.name)
            try:
                shutil.move(str(item), str(dest))
                moved += 1
            except Exception:
                pass
    return moved
