"""Draws VDM's app artwork (art/Volt Download Manager.png): a rounded square in an electric
blue-to-violet gradient, a lightning bolt whose lower point turns into a download arrow, and a
tray line under it. Pure Pillow, drawn at 4x and scaled down for smooth edges.

Run from the repository root: python -I tools/icon/draw_vdm_logo.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "art" / "Volt Download Manager.png"
S = 1024  # final size
K = 4  # supersampling
N = S * K


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def main() -> None:
    # Gradient background (top-left electric blue -> bottom-right violet)
    top, bottom = (24, 140, 255), (122, 52, 235)
    g = 256
    grad = Image.new("RGBA", (g, g))
    px = grad.load()
    for y in range(g):
        for x in range(g):
            px[x, y] = lerp(top, bottom, (x * 0.45 + y * 0.55) / g) + (255,)
    grad = grad.resize((N, N), Image.BILINEAR)

    # Rounded-square mask with a margin, like a modern app tile
    m = int(N * 0.06)
    mask = Image.new("L", (N, N), 0)
    ImageDraw.Draw(mask).rounded_rectangle((m, m, N - m, N - m), radius=int(N * 0.22), fill=255)

    tile = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    tile.paste(grad, (0, 0), mask)

    # Soft top highlight
    hl = Image.new("L", (N, N), 0)
    ImageDraw.Draw(hl).ellipse((-N * 0.2, -N * 0.75, N * 1.2, N * 0.42), fill=34)
    hl = hl.filter(ImageFilter.GaussianBlur(N * 0.04))
    hl = Image.composite(hl, Image.new("L", (N, N), 0), mask)
    tile = Image.alpha_composite(tile, Image.merge("RGBA", (
        Image.new("L", (N, N), 255),) * 3 + (hl,)))

    # Lightning bolt that ends in a download arrow head. Coordinates on a 0..1 grid.
    u = lambda x, y: (int(x * N), int(y * N))  # noqa: E731
    bolt = [
        u(0.575, 0.165),  # top right of upper stroke
        u(0.335, 0.525),  # left elbow
        u(0.480, 0.525),  # inner elbow
        u(0.440, 0.640),  # down to arrow shaft
        u(0.330, 0.640),  # arrow head left
        u(0.500, 0.800),  # arrow tip
        u(0.670, 0.640),  # arrow head right
        u(0.560, 0.640),  # shaft right
        u(0.640, 0.430),  # right elbow
        u(0.505, 0.430),  # inner right elbow
    ]

    # Drop shadow
    shadow = Image.new("L", (N, N), 0)
    ImageDraw.Draw(shadow).polygon([(x + int(N * 0.012), y + int(N * 0.02)) for x, y in bolt], fill=110)
    shadow = shadow.filter(ImageFilter.GaussianBlur(N * 0.018))
    tile = Image.alpha_composite(tile, Image.merge("RGBA", (Image.new("L", (N, N), 10),) * 3 + (
        Image.composite(shadow, Image.new("L", (N, N), 0), mask),)))

    # Bolt fill: warm yellow -> white
    bolt_mask = Image.new("L", (N, N), 0)
    ImageDraw.Draw(bolt_mask).polygon(bolt, fill=255)
    bolt_grad = Image.new("RGBA", (1, 256))
    for y in range(256):
        c = lerp((255, 236, 92), (255, 255, 255), min(1.0, max(0.0, (y / 256 - 0.15) / 0.65)))
        bolt_grad.putpixel((0, y), c + (255,))
    bolt_grad = bolt_grad.resize((N, N), Image.BILINEAR)
    tile.paste(bolt_grad, (0, 0), bolt_mask)

    # Tray line under the arrow
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((*u(0.300, 0.845), *u(0.700, 0.885)), radius=int(N * 0.02),
                        fill=(255, 255, 255, 235))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tile.resize((S, S), Image.LANCZOS).save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
