"""Generate assets/app_icon.ico. Requires: pip install pillow"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT_ICO = ROOT / "assets" / "app_icon.ico"


def draw_icon(size: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (26, 28, 36, 255))
    d = ImageDraw.Draw(img)
    pad = max(2, size // 16)
    tab_w = size * 42 // 100
    tab_h = max(3, size // 8)
    body_top = pad + tab_h
    accent = (52, 152, 219, 255)
    dark = (44, 62, 80, 255)
    d.rectangle(
        [pad, body_top, size - pad, size - pad],
        fill=dark,
        outline=accent,
        width=max(1, size // 48),
    )
    d.rectangle([pad, pad + tab_h // 3, pad + tab_w, body_top], fill=accent)
    fx = size * 54 // 100
    fy = size * 40 // 100
    fw = max(2, size * 24 // 100)
    fh = max(3, size * 30 // 100)
    d.rectangle(
        [fx, fy, fx + fw, fy + fh],
        fill=(236, 240, 241, 255),
        outline=(189, 195, 199, 255),
    )
    return img


def main() -> None:
    OUT_ICO.parent.mkdir(parents=True, exist_ok=True)
    sizes = [16, 32, 48, 64, 128, 256]
    images = [draw_icon(s) for s in sizes]
    images[0].save(
        OUT_ICO,
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=images[1:],
    )
    print("Wrote", OUT_ICO)


if __name__ == "__main__":
    main()
