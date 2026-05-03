# PyInstaller (Windows)

Prerequisites: `pip install -r requirements.txt pyinstaller`

From `smart-file-organizer`:

```bash
pyinstaller --noconfirm --windowed --name "SmartFileOrganizer" ^
  --paths . ^
  --add-data "data;data" ^
  --add-data "assets;assets" ^
  --icon "assets\app_icon.ico" ^
  --collect-all customtkinter ^
  app\main.py
```

Generate `assets\app_icon.ico` first: `python scripts\create_icon.py`

macOS/Linux: use `:` in `--add-data` (`data:data`, `assets:assets`) and `app/main.py`.

Output: `dist/SmartFileOrganizer/`. Run the `.exe` against a **test copy** of files first.
