"""Tests for history store and undo."""

from pathlib import Path

import shutil

from app.history import HistoryStore
from app.organizer import execute_plan, plan_moves, undo_last
from app.rules import RulesEngine


def test_history_push_pop_undo_roundtrip(tmp_path: Path) -> None:
    root = tmp_path
    (root / "x.pdf").write_bytes(b"%PDF")
    hist_path = tmp_path / "hist.json"
    store = HistoryStore(path=hist_path)
    engine = RulesEngine()
    plan = plan_moves(
        root,
        engine,
        include_subfolders=False,
        ignore_hidden=True,
    )

    executed, errors = execute_plan(
        root,
        plan,
        create_category_folders=True,
        history=store,
    )
    assert not errors
    assert executed
    assert (root / "PDFs" / "x.pdf").is_file()

    ok, msg = undo_last(store)
    assert ok
    assert (root / "x.pdf").is_file()
    assert store.peek_last() is None


def test_undo_fails_when_original_parent_missing(tmp_path: Path) -> None:
    root = tmp_path
    sub = root / "orig"
    sub.mkdir()
    (sub / "f.txt").write_text("a", encoding="utf-8")
    engine = RulesEngine()
    plan = plan_moves(
        root,
        engine,
        include_subfolders=True,
        ignore_hidden=True,
    )
    store = HistoryStore(path=tmp_path / "h.json")
    execute_plan(root, plan, create_category_folders=True, history=store)

    shutil.rmtree(sub)

    ok, msg = undo_last(store)
    assert not ok
    assert "bulunamad" in msg.lower() or "geri" in msg.lower()
