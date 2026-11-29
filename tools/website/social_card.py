"""Draws docs/images/social-preview.png (1280x640, the site's og:image and GitHub's social
preview): VDM's logo, name and line, over the real main window from tools/shots (target/shots/
raw/light/main.png, made by `python tools/shots/make.py`).

    python -I tools/website/social_card.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "images" / "social-preview.png"
LOGO = ROOT / "art" / "Volt Download Manager.png"
SHOT = ROOT / "target" / "shots" / "raw" / "light" / "main.png"
W, H = 1280, 640


def font(names, size):
    for n in names:
        p = Path("C:/Windows/Fonts") / n
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


def main() -> None:
    card = Image.new("RGB", (W, H), (246, 248, 252))
    d = ImageDraw.Draw(card)
    # Soft brand wash in the corner
    wash = Image.new("L", (W, H), 0)
    ImageDraw.Draw(wash).ellipse((W - 700, -420, W + 380, 520), fill=60)
    wash = wash.filter(ImageFilter.GaussianBlur(90))
    card.paste(Image.new("RGB", (W, H), (60, 110, 245)), (0, 0), wash)

    logo = Image.open(LOGO).convert("RGBA").resize((128, 128), Image.LANCZOS)
    card.paste(logo, (64, 58), logo)
    bold = font(["segoeuib.ttf", "arialbd.ttf"], 66)
    reg = font(["segoeui.ttf", "arial.ttf"], 34)
    small = font(["segoeui.ttf", "arial.ttf"], 25)
    d.text((212, 64), "Volt Download Manager", font=bold, fill=(24, 28, 38))
    d.text((214, 146), "A fast, free download manager for Windows.", font=reg, fill=(40, 96, 220))
    d.text((66, 214), "Windows 10 and 11  ·  87 languages  ·  no ads, no trial, no sign-up",
           font=small, fill=(88, 96, 112))

    shot = Image.open(SHOT).convert("RGB")
    x, y = 500, 262
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rounded_rectangle((x - 6, y - 4, x + shot.width + 20, y + shot.height + 20),
                                             radius=14, fill=90)
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    card.paste(Image.new("RGB", (W, H), (20, 30, 60)), (0, 0), shadow)
    card.paste(shot, (x, y))
    card.save(OUT, optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
