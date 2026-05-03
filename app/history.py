"""Undo history: JSON-backed stack of move operations."""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.utils import project_root


@dataclass
class MoveRecord:
    source: str
    destination: str

    def to_dict(self) -> dict[str, str]:
        return {"source": self.source, "destination": self.destination}

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> MoveRecord:
        return cls(source=str(d["source"]), destination=str(d["destination"]))


@dataclass
class Operation:
    id: str
    timestamp: str
    root_folder: str
    moves: list[MoveRecord]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "root_folder": self.root_folder,
            "moves": [m.to_dict() for m in self.moves],
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Operation:
        moves = [MoveRecord.from_dict(x) for x in d.get("moves", [])]
        return cls(
            id=str(d["id"]),
            timestamp=str(d["timestamp"]),
            root_folder=str(d.get("root_folder", "")),
            moves=moves,
        )


def default_history_path() -> Path:
    return project_root() / "data" / "history.json"


class HistoryStore:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or default_history_path()
        self._operations: list[Operation] = []
        self.load()

    def load(self) -> None:
        self._operations = []
        if not self.path.exists():
            return
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return
            for op in data.get("operations", []):
                if isinstance(op, dict):
                    self._operations.append(Operation.from_dict(op))
        except (OSError, json.JSONDecodeError, KeyError, TypeError):
            self._operations = []

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"operations": [o.to_dict() for o in self._operations]}
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def push_operation(self, root_folder: Path, moves: list[MoveRecord]) -> Operation:
        op = Operation(
            id=str(uuid.uuid4()),
            timestamp=datetime.now(timezone.utc).isoformat(),
            root_folder=str(root_folder.resolve()),
            moves=list(moves),
        )
        self._operations.append(op)
        self.save()
        return op

    def peek_last(self) -> Operation | None:
        if not self._operations:
            return None
        return self._operations[-1]

    def pop_last(self) -> Operation | None:
        if not self._operations:
            return None
        op = self._operations.pop()
        self.save()
        return op
