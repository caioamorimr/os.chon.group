#!/usr/bin/env python3
"""Render public/og-image.png (1200x630) from original artwork, the logo and the chon palette.

No third-party photos go in this image (see NOTICE.md): the board and the TV box are drawn here.

Setup (once):  npm ci && python3 -m pip install -r scripts/requirements.txt
Run:           python3 scripts/og-image.py

Fonts: Space Grotesk is read from node_modules (@fontsource-variable) and turned into static TTF instances
under .cache/fonts/. To use other TTF files set OG_FONT (bold) and OG_FONT_MED (semibold).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
CACHE = ROOT / ".cache" / "fonts"
WOFF2 = ROOT / "node_modules" / "@fontsource-variable" / "space-grotesk" / "files" / "space-grotesk-latin-wght-normal.woff2"


def ensure_font(weight: int) -> str:
    """Static TTF of Space Grotesk at `weight`, built once from the variable woff2 in node_modules."""
    out = CACHE / f"SpaceGrotesk-{weight}.ttf"
    if out.exists():
        return str(out)
    if not WOFF2.exists():
        sys.exit(f"{WOFF2} not found. Run `npm ci` first, or set OG_FONT / OG_FONT_MED to TTF files.")
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    CACHE.mkdir(parents=True, exist_ok=True)
    inst = instancer.instantiateVariableFont(TTFont(WOFF2), {"wght": weight})
    inst.flavor = None
    inst.save(out)
    return str(out)


FONT = os.environ.get("OG_FONT") or ensure_font(700)
FONT_MED = os.environ.get("OG_FONT_MED") or ensure_font(600)

W, H = 1200, 630
BG = (8, 12, 15)
CYAN = (47, 211, 230)
ICE = (124, 234, 244)
TX = (238, 246, 248)
TX2 = (195, 213, 220)
MU = (130, 150, 159)
EDGE = (44, 64, 73)
BODY = (17, 27, 32)
BODY_HI = (24, 40, 47)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def glow(size: tuple[int, int], center: tuple[float, float], radius: float, color: tuple[int, int, int], strength: float) -> Image.Image:
    w, h = size
    layer = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(layer)
    steps = 90
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(255 * strength * (1 - i / steps) ** 1.6)
        d.ellipse([center[0] - r, center[1] - r, center[0] + r, center[1] + r], fill=a)
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.06))
    solid = Image.new("RGB", (w, h), color)
    return Image.composite(solid, Image.new("RGB", (w, h), BG), layer)


def shade(im: Image.Image, angle: float) -> Image.Image:
    """Add a soft drop shadow to an RGBA drawing and rotate it."""
    shadow = Image.new("RGBA", (im.width + 120, im.height + 120), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: int(v * 0.55))
    black = Image.new("RGBA", im.size, (0, 0, 0, 255))
    black.putalpha(a)
    shadow.alpha_composite(black, (60, 74))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas = Image.new("RGBA", shadow.size, (0, 0, 0, 0))
    canvas.alpha_composite(shadow)
    canvas.alpha_composite(im, (60, 60))
    return canvas.rotate(angle, resample=Image.BICUBIC, expand=True)


def draw_board(w: int = 360, h: int = 240) -> Image.Image:
    """A generic single-board computer: PCB, SoC, RAM, GPIO header, ports."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=18, fill=BODY, outline=EDGE, width=3)
    for cx, cy in [(20, 20), (w - 20, 20), (20, h - 20), (w - 20, h - 20)]:
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=BG, outline=EDGE, width=2)
    d.rounded_rectangle([118, 70, 210, 162], radius=8, fill=BODY_HI, outline=CYAN, width=3)  # SoC
    d.rounded_rectangle([132, 84, 196, 148], radius=4, outline=EDGE, width=2)
    d.rounded_rectangle([226, 86, 262, 146], radius=5, fill=BODY_HI, outline=EDGE, width=2)  # RAM
    for x in range(40, w - 40, 12):  # GPIO header, two rows
        for y in (28, 44):
            d.rectangle([x, y, x + 6, y + 6], fill=EDGE)
    d.rounded_rectangle([w - 70, 90, w - 6, 130], radius=4, fill=EDGE)  # USB / ethernet block
    d.rounded_rectangle([w - 60, 98, w - 14, 122], radius=3, fill=BODY)
    d.rounded_rectangle([34, h - 12, 72, h - 3], radius=2, fill=EDGE)  # power
    d.rounded_rectangle([96, h - 12, 150, h - 3], radius=2, fill=EDGE)  # hdmi
    d.ellipse([w - 50, h - 40, w - 38, h - 28], fill=CYAN)  # activity LED
    for y in range(110, 130, 6):  # traces
        d.line([(88, y), (118, y)], fill=(30, 58, 66), width=2)
        d.line([(210, y), (226, y)], fill=(30, 58, 66), width=2)
    return im


def draw_box(w: int = 300, h: int = 150) -> Image.Image:
    """A generic TV box: slab with a status LED, a port row and a vent grille."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=22, fill=BODY, outline=EDGE, width=3)
    d.rounded_rectangle([10, 10, w - 11, 46], radius=14, fill=BODY_HI)
    d.ellipse([w - 44, 20, w - 32, 32], fill=CYAN)
    for i in range(5):  # vents
        x = 34 + i * 14
        d.rounded_rectangle([x, 72, x + 6, 118], radius=3, fill=EDGE)
    for i, pw in enumerate((26, 26, 46)):  # ports
        x = 138 + sum((26, 26, 46)[:i]) + i * 12
        d.rounded_rectangle([x, 94, x + pw, 114], radius=4, fill=BG, outline=EDGE, width=2)
    return im


def main() -> None:
    img = glow((W, H), (930, 300), 620, (12, 60, 72), 1.0)
    img = Image.composite(img, glow((W, H), (1010, 470), 420, (16, 44, 92), 1.0), Image.new("L", (W, H), 128))

    # vignette to keep the left side calm
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for x in range(W):
        md.line([(x, 0), (x, H)], fill=max(0, 255 - int(255 * min(1, (x / 760) ** 1.5))))
    img = Image.composite(Image.new("RGB", (W, H), BG), img, mask)
    img = img.convert("RGBA")

    # original artwork on the right
    img.alpha_composite(shade(draw_board(), -6), (700, 70))
    img.alpha_composite(shade(draw_box(), 5), (796, 330))

    draw = ImageDraw.Draw(img)

    # logo
    logo = Image.open(PUBLIC / "chon-logo.png").convert("RGBA")
    logo.thumbnail((84, 84), Image.LANCZOS)
    img.alpha_composite(logo, (72, 74))

    draw.text((176, 76), "chonOS", font=font(FONT, 78), fill=TX)
    draw.text((74, 206), "Images and install guides", font=font(FONT_MED, 34), fill=TX2)
    draw.text((74, 250), "for Raspberry Pi and TV boxes", font=font(FONT_MED, 34), fill=TX2)
    draw.rounded_rectangle([74, 320, 208, 340], radius=10, fill=CYAN)

    x = 74
    for label, accent in [("RC4", True), ("RASPBERRY PI", False), ("TV BOX", False)]:
        f = font(FONT_MED, 19)
        tw = draw.textlength(label, font=f)
        pad = 20
        box = [x, 368, x + tw + pad * 2, 410]
        if accent:
            draw.rounded_rectangle(box, radius=21, fill=CYAN)
            draw.text((x + pad, 379), label, font=f, fill=(3, 21, 26))
        else:
            draw.rounded_rectangle(box, radius=21, outline=EDGE, width=2)
            draw.text((x + pad, 379), label, font=f, fill=TX2)
        x = box[2] + 14

    draw.text((74, 452), "Official images · published checksums", font=font(FONT_MED, 22), fill=MU)
    draw.text((74, 540), "os.chon.group", font=font(FONT, 30), fill=TX)
    draw.rounded_rectangle([74, 584, 300, 590], radius=3, fill=CYAN)

    out = PUBLIC / "og-image.png"
    img.convert("RGB").save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
