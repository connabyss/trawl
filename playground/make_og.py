"""Paints playground/og.png, the picture shown when someone shares a link to the playground, in the Black sun look of
the connabyss profile: dark green grid, a black sun with a mint rim and magenta and cyan fringes, mint type.

    python playground/make_og.py

Drawn from seeded noise, so it comes out the same every time. Needs numpy and Pillow (not needed for Trawl itself).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1280, 640
BASE = np.array([12, 44, 31], np.float32)
GRID = np.array([62, 124, 100], np.float32)
MINT = (196, 238, 214)
MAG = (222, 40, 120)
CYA = (40, 214, 226)


def font(weight, size):
    return ImageFont.truetype(str(ROOT / "media" / "fonts" / f"JetBrainsMono-{weight}.ttf"), size)


def noise(w, h, cell, seed):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // cell), max(2, w // cell))).astype(np.float32)
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(img, np.float32) / 255.0


def paint():
    yy, xx = np.mgrid[0:H, 0:W]
    img = np.zeros((H, W, 3), np.float32) + BASE
    img *= (0.92 + 0.16 * noise(W, H, 60, 21))[..., None]
    major = ((xx % 48) < 2) | ((yy % 48) < 2)
    img[major] = img[major] * 0.62 + GRID * 0.38
    sx, sy, r = 1040, 300, 175
    halo = np.exp(-np.sqrt((xx - sx) ** 2 + ((yy - sy) * 1.1) ** 2) / 230)
    img += halo[..., None] * np.array([40, 90, 70])
    d = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) + (noise(W, H, 2, 9) - 0.5) * 2.2
    sun = d < r
    stripe = (np.arange(H) % 3 != 0)[:, None]
    for shift, col in ((-9, MAG), (9, CYA)):
        edge = np.roll(sun, shift, axis=1) & ~sun & stripe
        img[edge] = img[edge] * 0.25 + np.array(col) * 0.75
    rim = (np.asarray(Image.fromarray((sun * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0) & ~sun
    img[rim] = img[rim] * 0.2 + np.array(MINT) * 0.8
    img[sun] = (4, 10, 8)
    img[(yy % 3) == 0] *= 0.82
    rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    img *= np.clip(1.1 - 0.32 * rr ** 2, 0.5, 1.2)[..., None]
    base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    t, g = ImageDraw.Draw(top), ImageDraw.Draw(glow)
    x = 84
    t.text((x, 118), "TRAWL", font=font("Bold", 46), fill=(236, 255, 244, 255))
    g.text((x, 118), "TRAWL", font=font("Bold", 46), fill=(150, 240, 200, 120))
    t.text((x + 186, 134), "hunts patterns in whole numbers", font=font("Medium", 22), fill=(150, 214, 184, 255))
    t.text((x, 222), "The next number in an unsolved", font=font("Medium", 30), fill=(196, 238, 214, 255))
    t.text((x, 262), "Erdős problem:", font=font("Medium", 30), fill=(196, 238, 214, 255))
    num, fn = "1,490,709,825,264", font("Bold", 84)
    for dx, col in ((-3, MAG + (150,)), (3, CYA + (150,))):
        t.text((x + dx, 322), num, font=fn, fill=col)
    t.text((x, 322), num, font=fn, fill=(226, 255, 238, 255))
    g.text((x, 322), num, font=fn, fill=(150, 240, 200, 200))
    t.text((x, 452), "Nobody had computed it before. A Trawl search", font=font("Medium", 23), fill=(150, 214, 184, 255))
    t.text((x, 484), "finds it. Now in the OEIS.", font=font("Medium", 23), fill=(150, 214, 184, 255))
    t.text((x, 532), "github.com/connabyss/trawl", font=font("Medium", 23), fill=CYA + (255,))
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    base.alpha_composite(top)
    base.convert("RGB").save(ROOT / "playground" / "og.png", optimize=True)


if __name__ == "__main__":
    paint()
    print("wrote playground/og.png")
