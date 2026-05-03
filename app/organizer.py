"""Scan, plan, and execute file moves with safety guarantees."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from app import i18n
from app.history import HistoryStore, MoveRecord
from app.rules import RulesEngine
from app.utils import (
    DEFAULT_CATEGORY_NAMES,
    is_hidden,
    is_system_skip_file,
    sanitize_folder_name,
    unique_target_path,
)

LogFn = Callable[[str], None]


def _category_skip_names(engine: RulesEngine) -> set[str]:
    names = set(engine.all_category_names())
    names.update(DEFAULT_CATEGORY_NAMES)
    return names


def _should_prune_dir(dirname: str, skip_names: set[str]) -> bool:
    if os.name == "nt":
        lower = dirname.lower()
        return any(sn.lower() == lower for sn in skip_names)
    return dirname in skip_names


@dataclass
class PlannedMove:
    source: Path
    category: str
    target_file: Path
    display_name: str

    @property
    def will_rename(self) -> bool:
        return self.target_file.name != self.source.name


def iter_files_to_organize(
    root: Path,
    engine: RulesEngine,
    *,
    include_subfolders: bool,
    ignore_hidden: bool,
) -> list[Path]:
    root = root.resolve()
    if not root.is_dir():
        return []

    skip_dirs = _category_skip_names(engine)
    files: list[Path] = []

    def consider(p: Path) -> None:
        if not p.is_file():
            return
        if is_system_skip_file(p):
            return
        if ignore_hidden and is_hidden(p):
            return
        files.append(p)

    if not include_subfolders:
        for child in root.iterdir():
            if child.is_file():
                consider(child)
        return files

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not _should_prune_dir(d, skip_dirs)]
        dpath = Path(dirpath)
        for name in filenames:
            consider(dpath / name)

    return files


def plan_moves(
    root: Path,
    engine: RulesEngine,
    *,
    include_subfolders: bool,
    ignore_hidden: bool,
) -> list[PlannedMove]:
    root = root.resolve()
    paths = iter_files_to_organize(
        root,
        engine,
        include_subfolders=include_subfolders,
        ignore_hidden=ignore_hidden,
    )
    planned: list[PlannedMove] = []
    for src in paths:
        category = sanitize_folder_name(engine.category_for_path(src))
        cat_dir = root / category
        target = unique_target_path(cat_dir, src.name)
        planned.append(
            PlannedMove(
                source=src,
                category=category,
                target_file=target,
                display_name=src.name,
            )
        )
    return planned


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def execute_plan(
    root: Path,
    plan: list[PlannedMove],
    *,
    create_category_folders: bool,
    history: HistoryStore,
    log: LogFn | None = None,
    update_stats: Callable[[dict[str, int], int, str | None], None] | None = None,
) -> tuple[list[PlannedMove], list[str]]:
    root = root.resolve()
    records: list[MoveRecord] = []
    errors: list[str] = []
    per_cat: dict[str, int] = {}
    done = 0
    executed: list[PlannedMove] = []

    for item in plan:
        src = item.source.resolve()
        try:
            if not src.is_file():
                errors.append(f"Dosya bulunamad\u0131: {src}")
                continue

            category = item.category
            cat_dir = root / category
            dest = unique_target_path(cat_dir, src.name)

            if create_category_folders:
                ensure_parent(dest)
            else:
                if not dest.parent.exists():
                    errors.append(i18n.ERR_TARGET_MISSING.format(path=dest.parent))
                    continue

            if dest.exists():
                errors.append(i18n.ERR_NO_OVERWRITE.format(path=dest))
                continue

            prev_name = src.name
            shutil.move(str(src), str(dest))
            records.append(MoveRecord(source=str(src), destination=str(dest)))
            per_cat[category] = per_cat.get(category, 0) + 1
            done += 1
            executed.append(
                PlannedMove(
                    source=src,
                    category=category,
                    target_file=dest,
                    display_name=prev_name,
                )
            )
            if dest.name != prev_name and log:
                log(i18n.LOG_DUP_RENAMED.format(name=dest.name))
            if log:
                log(i18n.LOG_MOVED.format(name=prev_name, category=category))
        except OSError as e:
            errors.append(f"{src}: {e}")

    if records:
        history.push_operation(root, records)
        now = datetime.now(timezone.utc).isoformat()
        if update_stats:
            update_stats(per_cat, done, now)

    return executed, errors


def undo_last(
    history: HistoryStore,
    log: LogFn | None = None,
) -> tuple[bool, str]:
    op = history.peek_last()
    if op is None:
        return False, i18n.MSG_NO_UNDO

    moves = list(reversed(op.moves))
    failures: list[str] = []

    for rec in moves:
        src = Path(rec.destination)
        dst = Path(rec.source)
        try:
            if not src.is_file():
                failures.append(i18n.fmt_undo_missing_target(str(src)))
                continue
            dst_parent = dst.parent
            if not dst_parent.exists():
                failures.append(i18n.fmt_undo_missing_parent(str(dst_parent)))
                continue
            if dst.exists():
                new_dst = unique_target_path(dst_parent, dst.name)
                shutil.move(str(src), str(new_dst))
                if log:
                    log(i18n.LOG_UNDO_ALT_NAME.format(src=src.name, dst=new_dst.name))
            else:
                shutil.move(str(src), str(dst))
                if log:
                    log(i18n.LOG_UNDO_ORIGINAL.format(name=src.name))
        except OSError as e:
            failures.append(f"{src}: {e}")

    if failures:
        msg = i18n.MSG_UNDO_FAIL_HEADER + "\n".join(failures)
        if log:
            log(msg)
        return False, msg

    history.pop_last()
    if log:
        log(i18n.LOG_UNDO_OK)
    return True, i18n.MSG_UNDO_OK


def path_under_category_root(path: Path, root: Path, engine: RulesEngine) -> bool:
    root = root.resolve()
    path = path.resolve()
    try:
        path.relative_to(root)
    except ValueError:
        return False
    skip = _category_skip_names(engine)
    for part in path.relative_to(root).parts[:-1]:
        if _should_prune_dir(part, skip):
            return True
    return False


def organize_single_file(
    root: Path,
    file_path: Path,
    engine: RulesEngine,
    *,
    ignore_hidden: bool,
    create_category_folders: bool,
    history: HistoryStore,
    log: LogFn | None = None,
    update_stats: Callable[[dict[str, int], int, str | None], None] | None = None,
) -> tuple[bool, str]:
    root = root.resolve()
    file_path = file_path.resolve()
    if not root.is_dir() or not file_path.is_file():
        return False, i18n.ERR_INVALID_PATH

    try:
        file_path.relative_to(root)
    except ValueError:
        return False, i18n.ERR_OUTSIDE_ROOT

    if is_system_skip_file(file_path):
        return False, i18n.ERR_SYS_SKIP

    if ignore_hidden and is_hidden(file_path):
        return False, i18n.ERR_HIDDEN_SKIP

    if path_under_category_root(file_path, root, engine):
        return False, i18n.ERR_CAT_SKIP

    category = sanitize_folder_name(engine.category_for_path(file_path))
    cat_dir = root / category
    dest = unique_target_path(cat_dir, file_path.name)

    try:
        if create_category_folders:
            ensure_parent(dest)
        elif not dest.parent.exists():
            return False, i18n.ERR_TARGET_MISSING.format(path=dest.parent)

        if dest.exists():
            return False, i18n.ERR_NO_OVERWRITE.format(path=dest)

        src_s = str(file_path)
        shutil.move(src_s, str(dest))
        history.push_operation(root, [MoveRecord(source=src_s, destination=str(dest))])
        now = datetime.now(timezone.utc).isoformat()
        if update_stats:
            update_stats({category: 1}, 1, now)
        if log:
            if dest.name != file_path.name:
                log(i18n.LOG_AUTO_DUP.format(name=dest.name))
            log(i18n.LOG_AUTO_DONE.format(name=file_path.name, category=category))
        return True, "OK"
    except OSError as e:
        return False, str(e)
