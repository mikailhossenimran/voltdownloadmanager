"""Draws the Chrome Web Store listing pictures into store/chrome-web-store/:
screenshot-1..4.png (1280x800) and promo-small.png (440x280), from the real windows
(website/assets/screens/, made by tools/shots) and a picture of the real popup (popup.png and
popup-switcher.png, passed in), VDM's logo and its colours.

    python -I tools/extension/store_assets.py <popup.png> <popup-switcher.png>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "store" / "chrome-web-store"
SCREENS = ROOT / "website" / "assets" / "screens"
LOGO = ROOT / "art" / "Volt Download Manager.png"
W, H = 1280, 800


def font(names, size):
    for n in names:
        p = Path("C:/Windows/Fonts") / n
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


BOLD = ["segoeuib.ttf", "arialbd.ttf"]
REG = ["segoeui.ttf", "arial.ttf"]


def canvas(w=W, h=H):
    g = Image.new("RGB", (2, 2))
    g.putpixel((0, 0), (24, 120, 245)); g.putpixel((1, 0), (60, 90, 240))
    g.putpixel((0, 1), (40, 80, 230)); g.putpixel((1, 1), (110, 52, 225))
    return g.resize((w, h), Image.BILINEAR)


def shadowed(base, img, x, y, radius=14):
    sh = Image.new("L", base.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x + 4, y + 10, x + img.width + 4, y + img.height + 14), radius=radius, fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    base.paste(Image.new("RGB", base.size, (10, 16, 50)), (0, 0), sh)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=8, fill=255)
    base.paste(img.convert("RGB"), (x, y), mask)


def header(base, title, sub):
    d = ImageDraw.Draw(base)
    logo = Image.open(LOGO).convert("RGBA").resize((64, 64), Image.LANCZOS)
    base.paste(logo, (64, 52), logo)
    d.text((146, 50), title, font=font(BOLD, 44), fill=(255, 255, 255))
    d.text((148, 108), sub, font=font(REG, 24), fill=(222, 232, 255))


def fit(img, max_w, max_h):
    s = min(max_w / img.width, max_h / img.height, 1.6)
    return img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)


def main(popup_path, switcher_path):
    OUT.mkdir(parents=True, exist_ok=True)
    popup = Image.open(popup_path).convert("RGB")
    switcher = Image.open(switcher_path).convert("RGB")
    main_win = Image.open(SCREENS / "main-light.webp").convert("RGB")
    progress = Image.open(SCREENS / "progress-light.webp").convert("RGB")
    video = Image.open(SCREENS / "video-light.webp").convert("RGB")
    torrent = Image.open(SCREENS / "torrent-light.webp").convert("RGB")

    # 1. The popup beside the app
    c = canvas(); header(c, "Volt Download Manager", "Every download from your browser, faster, in one place")
    m = fit(main_win, 860, 470); shadowed(c, m, 64, 200)
    p = fit(popup, 400, 548); shadowed(c, p, W - p.width - 64, 200)
    c.save(OUT / "screenshot-1.png")

    # 2. Video from a page
    c = canvas(); header(c, "Download videos from web pages", "Pick the quality, up to 4K, and where to save it")
    v = fit(video, 900, 560); shadowed(c, v, (W - v.width) // 2, 196)
    c.save(OUT / "screenshot-2.png")

    # 3. Every connection at work
    c = canvas(); header(c, "Every connection at once", "Downloads split into parts, resumed after any interruption")
    pr = fit(progress, 600, 560); shadowed(c, pr, 64, 196)
    t = fit(torrent, 520, 560); shadowed(c, t, W - t.width - 64, 196)
    c.save(OUT / "screenshot-3.png")

    # 4. The popup's MikailLab switcher
    c = canvas(); header(c, "Your downloads, one click away", "Search, filter and open them from the toolbar")
    s1 = fit(popup, 420, 560); shadowed(c, s1, 200, 200)
    s2 = fit(switcher, 420, 560); shadowed(c, s2, W - s2.width - 200, 200)
    c.save(OUT / "screenshot-4.png")

    # Small promo tile 440x280
    c = canvas(440, 280); d = ImageDraw.Draw(c)
    logo = Image.open(LOGO).convert("RGBA").resize((96, 96), Image.LANCZOS)
    c.paste(logo, (172, 34), logo)
    f1 = font(BOLD, 30); f2 = font(REG, 16)
    for text, f, y, col in (("Volt Download Manager", f1, 148, (255, 255, 255)),
                            ("Fast downloads from your browser", f2, 194, (225, 233, 255)),
                            ("by Mikail Hossain Imran", f2, 222, (200, 214, 255))):
        w = d.textlength(text, font=f)
        d.text(((440 - w) / 2, y), text, font=f, fill=col)
    c.save(OUT / "promo-small.png")
    print("wrote", ", ".join(p.name for p in sorted(OUT.glob("*.png"))))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
