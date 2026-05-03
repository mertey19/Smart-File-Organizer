"""Real-time folder monitoring with settle delay before organizing."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from pathlib import Path

from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer

from app import i18n

LogFn = Callable[[str], None]
ShouldRun = Callable[[], bool]
OrganizeOne = Callable[[Path], None]


class _Handler(FileSystemEventHandler):
    def __init__(
        self,
        root: Path,
        settle_seconds: float,
        on_file_ready: OrganizeOne,
        log: LogFn | None,
        should_run: ShouldRun,
    ) -> None:
        self._root = root.resolve()
        self._settle = max(0.5, float(settle_seconds))
        self._on_file_ready = on_file_ready
        self._log = log
        self._should_run = should_run
        self._timers: dict[str, threading.Timer] = {}
        self._lock = threading.Lock()

    def on_created(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        self._schedule(Path(event.src_path))

    def on_moved(self, event: FileSystemEvent) -> None:
        if event.is_directory:
            return
        self._schedule(Path(event.dest_path))

    def _schedule(self, path: Path) -> None:
        if not self._should_run():
            return
        key = str(path.resolve())
        with self._lock:
            if key in self._timers:
                self._timers[key].cancel()
                del self._timers[key]

            def fire() -> None:
                with self._lock:
                    self._timers.pop(key, None)
                if not self._should_run():
                    return
                p = Path(key)
                if not p.is_file():
                    return
                size0 = p.stat().st_size
                time.sleep(0.2)
                try:
                    if p.stat().st_size != size0:
                        self._schedule(p)
                        return
                except OSError:
                    return
                try:
                    p.relative_to(self._root)
                except ValueError:
                    return
                if self._log:
                    self._log(i18n.LOG_MONITOR_SETTLE.format(name=p.name))
                self._on_file_ready(p)

            t = threading.Timer(self._settle, fire)
            self._timers[key] = t
            t.daemon = True
            t.start()


class FolderMonitor:
    def __init__(self) -> None:
        self._observer: Observer | None = None
        self._handler: _Handler | None = None

    def start(
        self,
        root: Path,
        settle_seconds: float,
        on_file_ready: OrganizeOne,
        log: LogFn | None,
        should_run: ShouldRun,
    ) -> None:
        self.stop()
        root = root.resolve()
        if not root.is_dir():
            raise FileNotFoundError(str(root))

        self._handler = _Handler(root, settle_seconds, on_file_ready, log, should_run)
        self._observer = Observer()
        self._observer.schedule(self._handler, str(root), recursive=True)
        self._observer.start()
        if log:
            log(i18n.LOG_MONITOR_START.format(path=root))

    def stop(self) -> None:
        if self._observer:
            self._observer.stop()
            self._observer.join(timeout=5.0)
            self._observer = None
        self._handler = None
