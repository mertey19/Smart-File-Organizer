"""Extension to category mapping and custom rules."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping


DEFAULT_EXTENSION_MAP: dict[str, str] = {
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".webp": "Images",
    ".svg": "Images",
    ".bmp": "Images",
    ".mp4": "Videos",
    ".mkv": "Videos",
    ".mov": "Videos",
    ".avi": "Videos",
    ".webm": "Videos",
    ".mp3": "Audio",
    ".wav": "Audio",
    ".flac": "Audio",
    ".m4a": "Audio",
    ".pdf": "PDFs",
    ".doc": "Documents",
    ".docx": "Documents",
    ".txt": "Documents",
    ".rtf": "Documents",
    ".md": "Documents",
    ".xls": "Spreadsheets",
    ".xlsx": "Spreadsheets",
    ".csv": "Spreadsheets",
    ".ppt": "Presentations",
    ".pptx": "Presentations",
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".py": "Code",
    ".java": "Code",
    ".js": "Code",
    ".ts": "Code",
    ".html": "Code",
    ".css": "Code",
    ".cpp": "Code",
    ".c": "Code",
    ".cs": "Code",
    ".json": "Code",
    ".xml": "Code",
    ".sql": "Code",
    ".exe": "Installers",
    ".msi": "Installers",
    ".dmg": "Installers",
    ".apk": "Installers",
}


@dataclass
class RulesEngine:
    custom_rules: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self._normalized: dict[str, str] = {}
        for ext, cat in self.custom_rules.items():
            e = ext.strip().lower()
            if not e.startswith("."):
                e = "." + e
            self._normalized[e] = cat.strip() or "Others"

    def category_for_path(self, path: Path | str) -> str:
        if not isinstance(path, Path):
            path = Path(path)
        ext = path.suffix.lower()
        if ext in self._normalized:
            return self._normalized[ext]
        if ext in DEFAULT_EXTENSION_MAP:
            return DEFAULT_EXTENSION_MAP[ext]
        return "Others"

    def all_category_names(self) -> set[str]:
        names = set(DEFAULT_EXTENSION_MAP.values())
        names.update(self._normalized.values())
        return names
