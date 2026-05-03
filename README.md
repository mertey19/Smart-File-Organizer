# Smart File Organizer

Desktop utility that sorts folders (Downloads, Desktop, Documents, etc.) into categories with **safe moves only**: preview first, optional live monitoring, JSON-backed **undo**.

## Features

- Folder selection and file counts
- Categories: Images, Videos, Audio, PDFs, Documents, Spreadsheets, Presentations, Archives, Code, Installers, Others
- **Dry run** and preview table (file, current path, target, category)
- Duplicate-safe names: `file (1).pdf` — **never overwrites**
- **Undo last batch** via `data/history.json`
- Custom extension rules in `data/config.json`
- **Watchdog** monitoring with settle delay
- Activity log and statistics
- **Turkish UI** strings in `app/i18n.py` (ASCII + Unicode escapes)

## Tech stack

Python 3.11+, CustomTkinter, watchdog, pathlib/shutil, json, pytest, Pillow (icon script), PyInstaller (optional).

## Installation

```bash
cd smart-file-organizer
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts\create_icon.py
```

## Usage

```bash
python -m app.main
```

## Tests

```bash
python -m pytest
```

## Safety

No deletes; no silent overwrites; system files like `desktop.ini` skipped; category subfolders are not re-scanned by default; confirm before bulk organize.

## Build .exe

See **[build_exe.md](build_exe.md)**.

## Structure

```
smart-file-organizer/
  app/          # main, gui, organizer, rules, history, monitor, config, utils, i18n
  tests/
  scripts/      # create_icon.py
  assets/       # app_icon.ico (generated)
  data/         # config.json, history.json
```

## Screenshots

_Add screenshots after running the app._
