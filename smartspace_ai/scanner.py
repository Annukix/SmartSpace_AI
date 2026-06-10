import os
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple
from .utils import safe_walk

@dataclass
class FileItem:
    path: str
    size: int
    modified: float
    ext: str

@dataclass
class ScanResult:
    root: str
    total_size: int
    file_count: int
    folder_count: int
    largest_files: List[FileItem]
    empty_folders: List[str]
    temp_files: List[FileItem]
    duplicates: List[List[FileItem]]

TEMP_EXTS = {".tmp", ".temp", ".log", ".bak", ".old", ".dmp"}
TEMP_NAMES = {"thumbs.db", "desktop.ini"}

def file_hash(path: str, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk_size)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def scan_path(root: str, min_duplicate_size: int = 1024 * 1024) -> ScanResult:
    root = str(Path(root))
    items: List[FileItem] = []
    empty_folders: List[str] = []
    folder_count = 0
    total_size = 0

    for current, dirs, files in safe_walk(root):
        folder_count += 1
        if not dirs and not files:
            empty_folders.append(current)

        for name in files:
            path = os.path.join(current, name)
            try:
                st = os.stat(path)
                ext = Path(name).suffix.lower()
                item = FileItem(path=path, size=st.st_size, modified=st.st_mtime, ext=ext)
                items.append(item)
                total_size += st.st_size
            except Exception:
                continue

    largest = sorted(items, key=lambda x: x.size, reverse=True)[:300]
    temp = [x for x in items if x.ext in TEMP_EXTS or Path(x.path).name.lower() in TEMP_NAMES]

    by_size: Dict[int, List[FileItem]] = {}
    for item in items:
        if item.size >= min_duplicate_size:
            by_size.setdefault(item.size, []).append(item)

    duplicates = []
    for size, same_size in by_size.items():
        if len(same_size) < 2:
            continue
        by_hash: Dict[str, List[FileItem]] = {}
        for item in same_size:
            try:
                by_hash.setdefault(file_hash(item.path), []).append(item)
            except Exception:
                continue
        for group in by_hash.values():
            if len(group) > 1:
                duplicates.append(group)

    duplicates.sort(key=lambda g: sum(x.size for x in g[1:]), reverse=True)

    return ScanResult(
        root=root,
        total_size=total_size,
        file_count=len(items),
        folder_count=folder_count,
        largest_files=largest,
        empty_folders=empty_folders[:500],
        temp_files=sorted(temp, key=lambda x: x.size, reverse=True)[:500],
        duplicates=duplicates[:200],
    )
