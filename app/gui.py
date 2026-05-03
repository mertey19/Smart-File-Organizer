"""CustomTkinter UI for Smart File Organizer."""

from __future__ import annotations

import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

import customtkinter as ctk

from app import i18n
from app.config import load_config, save_config
from app.history import HistoryStore
from app.monitor import FolderMonitor
from app.organizer import (
    execute_plan,
    iter_files_to_organize,
    organize_single_file,
    plan_moves,
    undo_last,
)
from app.rules import RulesEngine
from app.utils import project_root

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class SmartFileOrganizerApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title(i18n.APP_TITLE)
        self.geometry("1100x780")
        self.minsize(900, 640)

        self._config = load_config()
        self._history = HistoryStore()
        self._engine = RulesEngine(custom_rules=self._config.custom_rules)
        self._monitor = FolderMonitor()
        self._current_root: Path | None = None
        self._last_plan: list | None = None
        self._file_count = 0

        self._build_ui()
        self._load_settings_ui()
        self._apply_window_icon()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=i18n.APP_TITLE,
            font=ctk.CTkFont(size=22, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(16, 8), sticky="w")

        ctk.CTkLabel(
            self,
            text=i18n.APP_SUBTITLE,
            text_color="gray70",
        ).grid(row=1, column=0, padx=20, pady=(0, 12), sticky="w")

        top = ctk.CTkFrame(self)
        top.grid(row=2, column=0, padx=20, pady=8, sticky="ew")
        top.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(top, text=i18n.LBL_FOLDER).grid(row=0, column=0, padx=(8, 8), pady=8)
        self.folder_var = tk.StringVar(value=i18n.NO_FOLDER)
        ctk.CTkLabel(top, textvariable=self.folder_var, anchor="w").grid(
            row=0, column=1, sticky="ew", padx=4
        )
        ctk.CTkButton(top, text=i18n.BTN_CHOOSE_FOLDER, width=130, command=self._pick_folder).grid(
            row=0, column=2, padx=8
        )

        count_row = ctk.CTkFrame(top, fg_color="transparent")
        count_row.grid(row=1, column=0, columnspan=3, sticky="ew", padx=8, pady=(0, 8))
        self.count_var = tk.StringVar(value=i18n.COUNT_FILES.format(n=0))
        ctk.CTkLabel(count_row, textvariable=self.count_var).pack(side="left")

        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.grid(row=3, column=0, padx=20, pady=4, sticky="nw")
        ctk.CTkButton(btn_row, text=i18n.BTN_SCAN, width=100, command=self._scan).pack(
            side="left", padx=4
        )
        ctk.CTkButton(btn_row, text=i18n.BTN_DRY_RUN, width=100, command=self._dry_run).pack(
            side="left", padx=4
        )
        ctk.CTkButton(btn_row, text=i18n.BTN_ORGANIZE, width=110, command=self._organize).pack(
            side="left", padx=4
        )
        ctk.CTkButton(
            btn_row, text=i18n.BTN_UNDO, width=130, fg_color="gray35", command=self._undo
        ).pack(side="left", padx=12)

        body = ctk.CTkFrame(self)
        body.grid(row=4, column=0, padx=20, pady=8, sticky="nsew")
        self.grid_rowconfigure(4, weight=1)
        body.grid_rowconfigure(0, weight=2)
        body.grid_rowconfigure(1, weight=1)
        body.grid_columnconfigure(0, weight=2)
        body.grid_columnconfigure(1, weight=1)

        preview_frame = ctk.CTkFrame(body)
        preview_frame.grid(row=0, column=0, rowspan=2, padx=(0, 8), pady=0, sticky="nsew")
        preview_frame.grid_rowconfigure(1, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(preview_frame, text=i18n.LBL_PREVIEW).grid(
            row=0, column=0, sticky="w", padx=8, pady=6
        )

        tree_wrap = ctk.CTkFrame(preview_frame)
        tree_wrap.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        tree_wrap.grid_rowconfigure(0, weight=1)
        tree_wrap.grid_columnconfigure(0, weight=1)

        self._tree = ttk.Treeview(
            tree_wrap,
            columns=("name", "current", "target", "category"),
            show="headings",
            height=14,
        )
        self._tree.heading("name", text=i18n.COL_FILE)
        self._tree.heading("current", text=i18n.COL_CURRENT)
        self._tree.heading("target", text=i18n.COL_TARGET)
        self._tree.heading("category", text=i18n.COL_CATEGORY)
        self._tree.column("name", width=160)
        self._tree.column("current", width=200)
        self._tree.column("target", width=200)
        self._tree.column("category", width=100)
        ys = ttk.Scrollbar(tree_wrap, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=ys.set)
        self._tree.grid(row=0, column=0, sticky="nsew")
        ys.grid(row=0, column=1, sticky="ns")

        right_col = ctk.CTkFrame(body)
        right_col.grid(row=0, column=1, rowspan=2, sticky="nsew")
        right_col.grid_rowconfigure(4, weight=1)
        right_col.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(right_col, text=i18n.LBL_STATS).grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.stats_var = tk.StringVar(value=self._stats_text())
        ctk.CTkLabel(right_col, textvariable=self.stats_var, justify="left", anchor="w").grid(
            row=1, column=0, sticky="ew", padx=8
        )

        ctk.CTkLabel(right_col, text=i18n.LBL_SETTINGS).grid(
            row=2, column=0, sticky="w", padx=8, pady=(12, 4)
        )
        sw_frame = ctk.CTkFrame(right_col, fg_color="transparent")
        sw_frame.grid(row=3, column=0, sticky="ew", padx=8)
        self.sw_sub = ctk.CTkSwitch(sw_frame, text=i18n.SW_SUB)
        self.sw_sub.pack(anchor="w", pady=2)
        self.sw_hidden = ctk.CTkSwitch(sw_frame, text=i18n.SW_HIDDEN)
        self.sw_hidden.pack(anchor="w", pady=2)
        self.sw_auto = ctk.CTkSwitch(sw_frame, text=i18n.SW_AUTO)
        self.sw_auto.pack(anchor="w", pady=2)
        self.sw_mkdir = ctk.CTkSwitch(sw_frame, text=i18n.SW_MKDIR)
        self.sw_mkdir.pack(anchor="w", pady=2)
        self.sw_sub.configure(command=self._persist_settings)
        self.sw_hidden.configure(command=self._persist_settings)
        self.sw_auto.configure(command=self._on_auto_toggle)
        self.sw_mkdir.configure(command=self._persist_settings)

        ctk.CTkLabel(right_col, text=i18n.LBL_RULES).grid(
            row=4, column=0, sticky="nw", padx=8, pady=(12, 4)
        )
        rules_box = ctk.CTkScrollableFrame(right_col, height=120)
        rules_box.grid(row=5, column=0, sticky="ew", padx=8, pady=(0, 8))
        self._rules_frame = rules_box

        add_fr = ctk.CTkFrame(right_col, fg_color="transparent")
        add_fr.grid(row=6, column=0, sticky="ew", padx=8)
        self.rule_ext = ctk.CTkEntry(add_fr, placeholder_text=".psd", width=80)
        self.rule_ext.pack(side="left", padx=(0, 4))
        self.rule_cat = ctk.CTkEntry(
            add_fr, placeholder_text=i18n.PLACEHOLDER_RULE_CATEGORY, width=100
        )
        self.rule_cat.pack(side="left", padx=4)
        ctk.CTkButton(add_fr, text=i18n.BTN_ADD, width=60, command=self._add_rule).pack(
            side="left", padx=4
        )

        log_fr = ctk.CTkFrame(self)
        log_fr.grid(row=5, column=0, padx=20, pady=(0, 16), sticky="nsew")
        self.grid_rowconfigure(5, weight=1)
        log_fr.grid_rowconfigure(1, weight=1)
        log_fr.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(log_fr, text=i18n.LBL_LOG).grid(row=0, column=0, sticky="w", padx=8, pady=4)
        self.log_box = ctk.CTkTextbox(log_fr, height=140)
        self.log_box.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))

        self._refresh_rules_list()

    def _apply_window_icon(self) -> None:
        ico = project_root() / "assets" / "app_icon.ico"
        if not ico.is_file():
            return
        try:
            self.iconbitmap(str(ico))
        except tk.TclError:
            pass

    def _stats_text(self) -> str:
        c = self._config
        last = c.last_organized_iso or "-"
        lines = [
            i18n.STATS_TOTAL.format(n=c.total_organized),
            i18n.STATS_LAST.format(when=last),
            i18n.STATS_PER_CAT_HEADER,
        ]
        if not c.stats_files_per_category:
            lines.append(i18n.STATS_NONE_YET)
        else:
            for k, v in sorted(c.stats_files_per_category.items()):
                lines.append(f"  {k}: {v}")
        return "\n".join(lines)

    def _load_settings_ui(self) -> None:
        c = self._config
        if c.include_subfolders:
            self.sw_sub.select()
        else:
            self.sw_sub.deselect()
        if c.ignore_hidden:
            self.sw_hidden.select()
        else:
            self.sw_hidden.deselect()
        if c.auto_organize_new_files:
            self.sw_auto.select()
        else:
            self.sw_auto.deselect()
        if c.create_category_folders:
            self.sw_mkdir.select()
        else:
            self.sw_mkdir.deselect()
        if c.last_folder and Path(c.last_folder).is_dir():
            self._set_folder(Path(c.last_folder))

    def _persist_settings(self) -> None:
        self._config.include_subfolders = bool(self.sw_sub.get())
        self._config.ignore_hidden = bool(self.sw_hidden.get())
        self._config.auto_organize_new_files = bool(self.sw_auto.get())
        self._config.create_category_folders = bool(self.sw_mkdir.get())
        save_config(self._config)

    def _log(self, msg: str) -> None:
        def append() -> None:
            self.log_box.insert("end", msg + "\n")
            self.log_box.see("end")

        if threading.current_thread() is threading.main_thread():
            append()
        else:
            self.after(0, append)

    def _pick_folder(self) -> None:
        from tkinter import filedialog

        d = filedialog.askdirectory()
        if d:
            self._set_folder(Path(d))

    def _set_folder(self, path: Path) -> None:
        self._current_root = path.resolve()
        self.folder_var.set(str(self._current_root))
        self._config.last_folder = str(self._current_root)
        save_config(self._config)
        self._last_plan = None
        self._clear_preview()
        self._refresh_file_count()
        self._log(i18n.LOG_SELECTED_FOLDER.format(path=self._current_root))
        self._restart_monitor_if_needed()

    def _refresh_file_count(self) -> None:
        if not self._current_root:
            self._file_count = 0
            self.count_var.set(i18n.COUNT_FILES.format(n=0))
            return
        engine = RulesEngine(custom_rules=self._config.custom_rules)
        files = iter_files_to_organize(
            self._current_root,
            engine,
            include_subfolders=self._config.include_subfolders,
            ignore_hidden=self._config.ignore_hidden,
        )
        self._file_count = len(files)
        self.count_var.set(i18n.COUNT_FILES.format(n=self._file_count))

    def _clear_preview(self) -> None:
        for i in self._tree.get_children():
            self._tree.delete(i)

    def _fill_preview(self, plan: list) -> None:
        self._clear_preview()
        for item in plan:
            rel_cur = str(item.source)
            if self._current_root:
                try:
                    rel_cur = str(item.source.relative_to(self._current_root))
                except ValueError:
                    pass
            rel_cur = rel_cur.replace("\\", "/")
            parent_name = item.target_file.parent.name
            tgt = f"{parent_name}/{item.target_file.name}"
            self._tree.insert("", "end", values=(item.display_name, rel_cur, tgt, item.category))

    def _engine_current(self) -> RulesEngine:
        return RulesEngine(custom_rules=self._config.custom_rules)

    def _scan(self) -> None:
        if not self._current_root:
            messagebox.showwarning(i18n.DLG_FOLDER, i18n.WARN_CHOOSE_FOLDER)
            return
        engine = self._engine_current()
        plan = plan_moves(
            self._current_root,
            engine,
            include_subfolders=self._config.include_subfolders,
            ignore_hidden=self._config.ignore_hidden,
        )
        self._last_plan = plan
        self._fill_preview(plan)
        self._log(i18n.LOG_SCAN_SUMMARY.format(total=self._file_count, moves=len(plan)))
        self.stats_var.set(self._stats_text())

    def _dry_run(self) -> None:
        self._scan()
        self._log(i18n.LOG_DRY_RUN)

    def _organize(self) -> None:
        if not self._current_root:
            messagebox.showwarning(i18n.DLG_FOLDER, i18n.WARN_CHOOSE_FOLDER)
            return
        engine = self._engine_current()
        plan = self._last_plan
        if plan is None:
            plan = plan_moves(
                self._current_root,
                engine,
                include_subfolders=self._config.include_subfolders,
                ignore_hidden=self._config.ignore_hidden,
            )
            self._last_plan = plan
            self._fill_preview(plan)

        if not plan:
            messagebox.showinfo(i18n.DLG_ORGANIZE, i18n.INFO_NOTHING)
            return

        if not messagebox.askyesno(
            i18n.DLG_CONFIRM,
            i18n.CONFIRM_ORGANIZE.format(n=len(plan), path=self._current_root),
        ):
            return

        def upd_stats(per_cat: dict[str, int], n: int, ts: str | None) -> None:
            for k, v in per_cat.items():
                self._config.stats_files_per_category[k] = (
                    self._config.stats_files_per_category.get(k, 0) + v
                )
            self._config.total_organized += n
            self._config.last_organized_iso = ts
            save_config(self._config)
            self.stats_var.set(self._stats_text())

        executed, errors = execute_plan(
            self._current_root,
            plan,
            create_category_folders=self._config.create_category_folders,
            history=self._history,
            log=self._log,
            update_stats=upd_stats,
        )
        if errors:
            self._log(i18n.LOG_ERRORS_HEADER + "\n" + "\n".join(errors))
        self._log(i18n.LOG_ORGANIZE_DONE.format(n=len(executed)))
        self._last_plan = None
        self._clear_preview()
        self._refresh_file_count()

    def _undo(self) -> None:
        ok, msg = undo_last(self._history, log=self._log)
        if ok:
            messagebox.showinfo(i18n.DLG_UNDO, msg)
        else:
            messagebox.showwarning(i18n.DLG_UNDO, msg)
        self.stats_var.set(self._stats_text())
        self._refresh_file_count()

    def _add_rule(self) -> None:
        ext = self.rule_ext.get().strip()
        cat = self.rule_cat.get().strip()
        if not ext or not cat:
            messagebox.showwarning(i18n.DLG_RULES, i18n.WARN_RULE_FIELDS)
            return
        self._config.custom_rules[ext.lower().lstrip(".")] = cat
        self._save_rules_and_refresh()

    def _remove_rule(self, ext: str) -> None:
        key = ext.lower().lstrip(".")
        self._config.custom_rules.pop(key, None)
        self._save_rules_and_refresh()

    def _save_rules_and_refresh(self) -> None:
        save_config(self._config)
        self._engine = RulesEngine(custom_rules=self._config.custom_rules)
        self._refresh_rules_list()
        self._refresh_file_count()

    def _refresh_rules_list(self) -> None:
        for w in self._rules_frame.winfo_children():
            w.destroy()
        for ext, cat in sorted(self._config.custom_rules.items(), key=lambda x: x[0]):
            row = ctk.CTkFrame(self._rules_frame, fg_color="transparent")
            row.pack(fill="x", pady=1)
            ctk.CTkLabel(row, text=f".{ext} -> {cat}", anchor="w").pack(
                side="left", fill="x", expand=True
            )
            ctk.CTkButton(
                row,
                text=i18n.BTN_REMOVE,
                width=64,
                fg_color="gray40",
                command=lambda e=ext: self._remove_rule(e),
            ).pack(side="right")

    def _on_auto_toggle(self) -> None:
        self._persist_settings()
        self._restart_monitor_if_needed()

    def _monitor_should_run(self) -> bool:
        return bool(
            self._config.auto_organize_new_files
            and self._current_root
            and self._current_root.is_dir()
        )

    def _on_monitor_file(self, path: Path) -> None:
        self.after(0, lambda p=path.resolve(): self._run_monitor_organize(p))

    def _run_monitor_organize(self, path: Path) -> None:
        if not self._monitor_should_run() or not self._current_root:
            return

        def upd(per_cat: dict[str, int], n: int, ts: str | None) -> None:
            for k, v in per_cat.items():
                self._config.stats_files_per_category[k] = (
                    self._config.stats_files_per_category.get(k, 0) + v
                )
            self._config.total_organized += n
            self._config.last_organized_iso = ts
            save_config(self._config)
            self.stats_var.set(self._stats_text())

        ok, err = organize_single_file(
            self._current_root,
            path,
            self._engine_current(),
            ignore_hidden=self._config.ignore_hidden,
            create_category_folders=self._config.create_category_folders,
            history=self._history,
            log=self._log,
            update_stats=upd,
        )
        if not ok and err and not any(m in err for m in i18n.SKIP_MARKERS):
            self._log(i18n.LOG_AUTO_ERR.format(name=path.name, err=err))

    def _restart_monitor_if_needed(self) -> None:
        self._monitor.stop()
        if not self._monitor_should_run() or not self._current_root:
            return
        try:
            self._monitor.start(
                self._current_root,
                settle_seconds=self._config.monitor_settle_seconds,
                on_file_ready=self._on_monitor_file,
                log=self._log,
                should_run=self._monitor_should_run,
            )
        except OSError as e:
            self._log(i18n.LOG_MONITOR_ERR.format(err=e))

    def _on_close(self) -> None:
        self._monitor.stop()
        self.destroy()


def run_app() -> None:
    app = SmartFileOrganizerApp()
    app.mainloop()
