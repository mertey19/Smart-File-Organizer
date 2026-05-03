"""Tests for organizer scan, plan, duplicate handling."""

from pathlib import Path

from app.history import HistoryStore
from app.organizer import (
    execute_plan,
    iter_files_to_organize,
    organize_single_file,
    plan_moves,
)
from app.rules import RulesEngine
from app.utils import unique_target_path


def test_unique_target_path_sequence(tmp_path: Path) -> None:
    d = tmp_path / "t"
    d.mkdir()
    (d / "a.pdf").write_text("x", encoding="utf-8")
    assert unique_target_path(d, "a.pdf") == d / "a (1).pdf"
    (d / "a (1).pdf").write_text("y", encoding="utf-8")
    assert unique_target_path(d, "a.pdf") == d / "a (2).pdf"


def test_plan_moves_flat_only(tmp_path: Path) -> None:
    root = tmp_path
    (root / "a.png").write_bytes(b"\x89PNG")
    (root / "b.unknown").write_text("", encoding="utf-8")
    engine = RulesEngine()
    plan = plan_moves(
        root,
        engine,
        include_subfolders=False,
        ignore_hidden=True,
    )
    cats = {p.display_name: p.category for p in plan}
    assert cats["a.png"] == "Images"
    assert cats["b.unknown"] == "Others"


def test_skip_category_subfolder_when_recursive(tmp_path: Path) -> None:
    root = tmp_path
    inner = root / "Images"
    inner.mkdir()
    (inner / "nested.png").write_bytes(b"x")
    (root / "root.pdf").write_bytes(b"%PDF")
    engine = RulesEngine()
    plan = plan_moves(
        root,
        engine,
        include_subfolders=True,
        ignore_hidden=True,
    )
    names = {p.source.name for p in plan}
    assert "nested.png" not in names
    assert "root.pdf" in names


def test_organize_single_file_moves(tmp_path: Path) -> None:
    root = tmp_path
    f = root / "hello.txt"
    f.write_text("hi", encoding="utf-8")
    hist = HistoryStore(path=tmp_path / "h.json")
    engine = RulesEngine()
    ok, msg = organize_single_file(
        root,
        f,
        engine,
        ignore_hidden=True,
        create_category_folders=True,
        history=hist,
    )
    assert ok
    assert not f.exists()
    assert (root / "Documents" / "hello.txt").is_file()


def test_iter_respects_ignore_hidden(tmp_path: Path) -> None:
    root = tmp_path
    (root / "visible.txt").write_text("a", encoding="utf-8")
    (root / ".hidden.txt").write_text("b", encoding="utf-8")
    engine = RulesEngine()
    files = iter_files_to_organize(
        root,
        engine,
        include_subfolders=False,
        ignore_hidden=True,
    )
    assert len(files) == 1


def test_execute_renames_duplicate_in_target(tmp_path: Path) -> None:
    root = tmp_path
    (root / "dup.pdf").write_bytes(b"%PDF-1")
    docs = root / "PDFs"
    docs.mkdir()
    (docs / "dup.pdf").write_bytes(b"%PDF-2")
    engine = RulesEngine()
    plan = plan_moves(
        root,
        engine,
        include_subfolders=False,
        ignore_hidden=True,
    )
    store = HistoryStore(path=tmp_path / "hist.json")
    executed, errors = execute_plan(
        root,
        plan,
        create_category_folders=True,
        history=store,
    )
    assert not errors
    assert len(executed) == 1
    assert (docs / "dup (1).pdf").is_file()
    assert not (root / "dup.pdf").exists()
