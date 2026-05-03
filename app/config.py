"""Load and save application configuration."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from app.utils import project_root


@dataclass
class AppConfig:
    include_subfolders: bool = False
    ignore_hidden: bool = True
    auto_organize_new_files: bool = False
    create_category_folders: bool = True
    monitor_settle_seconds: float = 3.0
    last_folder: str = ""
    custom_rules: dict[str, str] = field(default_factory=dict)
    stats_files_per_category: dict[str, int] = field(default_factory=dict)
    total_organized: int = 0
    last_organized_iso: str | None = None

    def to_json_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_json_dict(cls, d: dict[str, Any]) -> AppConfig:
        return cls(
            include_subfolders=bool(d.get("include_subfolders", False)),
            ignore_hidden=bool(d.get("ignore_hidden", True)),
            auto_organize_new_files=bool(d.get("auto_organize_new_files", False)),
            create_category_folders=bool(d.get("create_category_folders", True)),
            monitor_settle_seconds=float(d.get("monitor_settle_seconds", 3.0)),
            last_folder=str(d.get("last_folder", "") or ""),
            custom_rules=dict(d.get("custom_rules", {}) or {}),
            stats_files_per_category=dict(d.get("stats_files_per_category", {}) or {}),
            total_organized=int(d.get("total_organized", 0)),
            last_organized_iso=d.get("last_organized_iso"),
        )


def default_config_path() -> Path:
    return project_root() / "data" / "config.json"


def load_config(path: Path | None = None) -> AppConfig:
    p = path or default_config_path()
    if not p.exists():
        return AppConfig()
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return AppConfig()
        return AppConfig.from_json_dict(data)
    except (OSError, json.JSONDecodeError):
        return AppConfig()


def save_config(cfg: AppConfig, path: Path | None = None) -> None:
    p = path or default_config_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(cfg.to_json_dict(), f, indent=2, ensure_ascii=False)
