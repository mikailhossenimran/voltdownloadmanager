"""Refreshes website/assets/screens/ for VDM: the windows tools/shots takes again come from its
raw shots (target/shots/raw/<light|dark>/); the pictures it can't take (a browser's, the Arabic
window, the torrent's progress) get VDM's title-bar icon (and title) painted over upstream's.

    python tools/shots/make.py shoot      # first
    python -I tools/website/vdm_screens.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "target" / "shots" / "raw"
SCREENS = ROOT / "website" / "assets" / "screens"
ICON = ROOT / "crates" / "app" / "assets" / "icons" / "app" / "vdm-16.png"


def webp(img: Image.Image, dst: Path) -> None:
    img.save(dst, "WEBP", lossless=True, method=6)
    print(f"  {dst.relative_to(ROOT).as_posix()}  {img.size[0]}x{img.size[1]}")


def from_raw(raw: str, name: str) -> tuple[int, int]:
    size = (0, 0)
    for mode, suffix in (("light", "light"), ("dark", "dark")):
        img = Image.open(RAW / mode / f"{raw}.png").convert("RGB")
        webp(img, SCREENS / f"{name}-{suffix}.webp")
        size = img.size
    return size


def paint_icon(path: Path, box: tuple[int, int, int], title: str | None = None) -> None:
    """box: (x, y, size) of upstream's icon in the picture."""
    img = Image.open(path).convert("RGB")
    x, y, s = box
    bg = img.getpixel((x + s + 4, y + s // 2)) if not title else img.getpixel((x - 2 if x > 2 else x + s + 300, y))
    d = ImageDraw.Draw(img)
    d.rectangle((x - 2, y - 4, x + s + 1, y + s + 1), fill=bg)
    icon = Image.open(ICON).convert("RGBA").resize((s, s), Image.LANCZOS)
    img.paste(icon, (x, y), icon)
    if title:
        f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 12)
        tx = x + s + 6
        d.rectangle((tx - 1, y - 2, tx + 190, y + s + 1), fill=bg)
        d.text((tx, y - 1), title, font=f, fill=(32, 32, 32))
    webp(img, path)


def main() -> None:
    sizes = {}
    sizes["main"] = from_raw("main", "main")
    sizes["scheduler"] = from_raw("scheduler", "scheduler")
    sizes["options"] = from_raw("options-general", "options")
    sizes["progress"] = from_raw("progress", "progress")
    for mode in ("light", "dark"):
        paint_icon(SCREENS / f"torrent-{mode}.webp", (7, 8, 16))
        paint_icon(SCREENS / f"video-{mode}.webp", (5, 7, 13))
    paint_icon(SCREENS / "arabic-main.webp", (8, 7, 16), title="Volt Download Manager 1.0.0")
    for unused in ("main-linux-light", "main-linux-dark", "add-torrent-light", "add-torrent-dark"):
        p = SCREENS / f"{unused}.webp"
        if p.exists():
            p.unlink()
            print("  removed", p.name)
    print(sizes)


if __name__ == "__main__":
    main()
