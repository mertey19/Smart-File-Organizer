"""Turkish UI and log strings (ASCII source + Unicode escapes)."""

from __future__ import annotations

APP_TITLE = "Ak\u0131ll\u0131 Dosya D\u00fczenleyici"
APP_SUBTITLE = (
    "\u0130ndirilenler ve di\u011fer klas\u00f6rleri g\u00fcvenle d\u00fczenleyin -- \u00f6nce \u00f6nizleme, "
    "istedi\u011finiz zaman geri al\u0131n."
)

LBL_FOLDER = "Klas\u00f6r:"
NO_FOLDER = "Klas\u00f6r se\u00e7ilmedi"
BTN_CHOOSE_FOLDER = "Klas\u00f6r Se\u00e7"
COUNT_FILES = "Tespit edilen dosya: {n}"

BTN_SCAN = "Tara"
BTN_DRY_RUN = "Deneme"
BTN_ORGANIZE = "D\u00fczenle"
BTN_UNDO = "Son \u0130\u015flemi Geri Al"

LBL_PREVIEW = "\u00d6nizleme"
LBL_STATS = "\u0130statistikler"
LBL_SETTINGS = "Ayarlar"
LBL_RULES = "\u00d6zel kurallar (uzant\u0131 \u2192 kategori)"
LBL_LOG = "Etkinlik g\u00fcnl\u00fc\u011f\u00fc"
BTN_ADD = "Ekle"
BTN_REMOVE = "Kald\u0131r"
PLACEHOLDER_RULE_CATEGORY = "Tasar\u0131m"

COL_FILE = "Dosya ad\u0131"
COL_CURRENT = "\u015eu anki konum"
COL_TARGET = "Hedef klas\u00f6r"
COL_CATEGORY = "Kategori"

SW_SUB = "Alt klas\u00f6rleri dahil et"
SW_HIDDEN = "Gizli dosyalar\u0131 yok say"
SW_AUTO = "Yeni dosyalar\u0131 otomatik d\u00fczenle"
SW_MKDIR = "Kategori klas\u00f6rlerini otomatik olu\u015ftur"

STATS_TOTAL = "Toplam d\u00fczenlenen (istatistik): {n}"
STATS_LAST = "Son d\u00fczenleme: {when}"
STATS_PER_CAT_HEADER = "Kategoriye g\u00f6re dosya say\u0131s\u0131:"
STATS_NONE_YET = "  (hen\u00fcz yok)"

DLG_FOLDER = "Klas\u00f6r"
DLG_RULES = "Kurallar"
DLG_ORGANIZE = "D\u00fczenle"
DLG_CONFIRM = "Onay"
DLG_UNDO = "Geri al"
WARN_CHOOSE_FOLDER = "\u00d6nce bir klas\u00f6r se\u00e7in."
INFO_NOTHING = "D\u00fczenlenecek dosya yok."
WARN_RULE_FIELDS = "Uzant\u0131 ve kategori girin."

CONFIRM_ORGANIZE = (
    "{n} dosyay\u0131 \u015fu konumdaki kategori klas\u00f6rlerine ta\u015f\u0131mak \u00fczeresiniz:\n{path}\n\n"
    "Bu i\u015flemi daha sonra bu bilgisayardan geri alabilirsiniz."
)

LOG_SELECTED_FOLDER = "Se\u00e7ilen klas\u00f6r: {path}"
LOG_SCAN_SUMMARY = "{total} dosya tarand\u0131; \u00f6nizlemede {moves} ta\u015f\u0131ma."
LOG_DRY_RUN = (
    "Deneme \u00e7al\u0131\u015ft\u0131rmas\u0131: yaln\u0131zca \u00f6nizleme \u2014 hi\u00e7bir dosya ta\u015f\u0131nmad\u0131."
)
LOG_ORGANIZE_DONE = "D\u00fczenleme bitti: {n} dosya ta\u015f\u0131nd\u0131."
LOG_ERRORS_HEADER = "Hatalar:"

LOG_DUP_RENAMED = "\u00c7ak\u0131\u015fma: yeni ad {name}"
LOG_MOVED = "{name} \u2192 {category}/"

LOG_UNDO_ALT_NAME = "Geri al: {src} \u2192 {dst} (\u00f6zg\u00fcn ad kullan\u0131mda)"
LOG_UNDO_ORIGINAL = "Geri al: {name} \u2192 \u00f6zg\u00fcn konum"
LOG_UNDO_OK = "Geri alma tamamland\u0131."

LOG_MONITOR_SETTLE = "\u0130zleme: {name} haz\u0131r, d\u00fczenleniyor..."
LOG_MONITOR_START = "\u0130zleme ba\u015flad\u0131: {path}"
LOG_MONITOR_ERR = "\u0130zleme hatas\u0131: {err}"

LOG_AUTO_ERR = "Otomatik: {name} \u2014 {err}"

MSG_NO_UNDO = "Geri al\u0131nacak i\u015flem yok."
MSG_UNDO_OK = "Geri alma tamamland\u0131."
MSG_UNDO_FAIL_HEADER = "Geri alma tamamlanamad\u0131:\n"

SKIP_MARKERS = ("Atland\u0131", "Skipped")

ERR_INVALID_PATH = "Ge\u00e7ersiz yol"
ERR_OUTSIDE_ROOT = "Dosya se\u00e7ilen klas\u00f6r\u00fcn d\u0131\u015f\u0131nda"
ERR_SYS_SKIP = "Atland\u0131: sistem dosyas\u0131"
ERR_HIDDEN_SKIP = "Atland\u0131: gizli dosya"
ERR_CAT_SKIP = "Atland\u0131: kategori klas\u00f6r\u00fc i\u00e7inde"
ERR_TARGET_MISSING = "Hedef klas\u00f6r yok: {path}"
ERR_NO_OVERWRITE = "\u00dczerine yazma reddedildi: {path}"

LOG_AUTO_DUP = "Otomatik: \u00e7ak\u0131\u015fma \u2014 yeni ad {name}"
LOG_AUTO_DONE = "Otomatik d\u00fczenlendi: {name} \u2192 {category}/"


def fmt_undo_missing_target(src: str) -> str:
    return f"Hedefte dosya yok, geri al\u0131nam\u0131yor: {src}"


def fmt_undo_missing_parent(path: str) -> str:
    return f"\u00d6zg\u00fcn klas\u00f6r bulunamad\u0131, geri al\u0131nam\u0131yor: {path}"
