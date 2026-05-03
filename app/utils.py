"""Shared helpers for path safety and naming."""

from __future__ import annotations

import os
import re
import stat
import sys
from pathlib import Path


def project_root() -> Path:
    """Directory containing `app/` when running from source, or the exe folder when frozen."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


SYSTEM_SKIP_NAMES = frozenset(
    {
        "desktop.ini",
        "thumbs.db",
        ".ds_store",
    }
)

DEFAULT_CATEGORY_NAMES = frozenset(
    {
        "Images",
        "Videos",
        "Audio",
        "PDFs",
        "Documents",
        "Spreadsheets",
        "Presentations",
        "Archives",
        "Code",
        "Installers",
        "Others",
    }
)


def is_system_skip_file(path: Path) -> bool:
    name = path.name.lower()
    if name in SYSTEM_SKIP_NAMES:
        return True
    return False


def is_hidden(path: Path) -> bool:
    name = path.name
    if name.startswith("."):
        return True
    if os.name == "nt":
        try:
            st = os.stat(path)
            attr = getattr(st, "st_file_attributes", 0)
            return bool(attr & stat.FILE_ATTRIBUTE_HIDDEN)
        except OSError:
            return False
    return False


def unique_target_path(dest_dir: Path, filename: str) -> Path:
    """Return a path under dest_dir that does not exist (no overwrite)."""
    dest_dir = dest_dir.resolve()
    candidate = dest_dir / filename
    if not candidate.exists():
        return candidate

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    n = 1
    while True:
        alt = dest_dir / f"{stem} ({n}){suffix}"
        if not alt.exists():
            return alt
        n += 1


_ANSI_SAFE = re.compile(r"[^\w\- ().,\[\]{}+=%$#@!~'`]")


def sanitize_folder_name(name: str) -> str:
    name = name.strip()
    if not name:
        return "Custom"
    name = name.replace("/", "_").replace("\\", "_").replace("\x00", "")
    name = _ANSI_SAFE.sub("_", name)
    name = name.strip(" .")
    return name[:120] if name else "Custom"
