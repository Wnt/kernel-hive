"""Collect the halls' textures in <out>/tex: the room set from the SPA, plus a
few plain patterns painted here.    python3 blender/halls/make_textures.py <out>
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "spa/public/assets/textures"
rng = np.random.default_rng(1)


def ceiling():
    """1.2 m of mineral tile: four 60 cm tiles with metal runners."""
    n = 512
    base = np.full((n, n), 214.0) + rng.normal(0, 3, (n, n))
    image = Image.fromarray(np.clip(base, 0, 255).astype("u1"))
    draw = ImageDraw.Draw(image)
    for x, y in rng.integers(0, n, (2600, 2)):
        r = rng.integers(0, 2)
        draw.ellipse((x, y, x + r + 1, y + r), fill=int(rng.integers(120, 180)))
    image = image.filter(ImageFilter.GaussianBlur(0.6))
    draw = ImageDraw.Draw(image)
    for k in (0, n // 2):
        draw.rectangle((k, 0, k + 7, n), fill=236)
        draw.rectangle((0, k, n, k + 7), fill=236)
        draw.line((k + 8, 0, k + 8, n), fill=150)
        draw.line((0, k + 8, n, k + 8), fill=150)
    return image.convert("RGB")


def street():
    """An overexposed Dutch street, out of focus."""
    w, h = 768, 512
    image = Image.new("RGB", (w, h), "#eef4fa")
    draw = ImageDraw.Draw(image)
    x = -20
    while x < w:
        width = int(rng.integers(90, 170))
        top = int(rng.integers(60, 150))
        colour = ["#c98d76", "#d9c7ab", "#b77f6b", "#dcd6ca", "#c2a58c"][rng.integers(0, 5)]
        draw.rectangle((x, top, x + width, 400), fill=colour)
        for wx in range(x + 16, x + width - 24, 38):
            for wy in range(top + 24, 380, 64):
                draw.rectangle((wx, wy, wx + 22, wy + 38), fill="#eef3f6")
                draw.rectangle((wx + 3, wy + 3, wx + 19, wy + 35), fill="#8496a4")
        x += width
    draw.rectangle((0, 400, w, h), fill="#cfd0ce")
    draw.rounded_rectangle((120, 350, 330, 430), 26, fill="#7d95ab")
    draw.rounded_rectangle((470, 356, 650, 430), 26, fill="#b65f51")
    image = image.filter(ImageFilter.GaussianBlur(4))
    return Image.blend(image, Image.new("RGB", (w, h), "#ffffff"), 0.35)


def stripes():
    image = Image.new("RGB", (512, 512), "#f3ede2")
    draw = ImageDraw.Draw(image)
    colours = ["#cf8a55", "#74a0b8", "#c06a64", "#d2b665", "#87a37d", "#74a0b8", "#cf8a55", "#c06a64"]
    for i, x in enumerate(range(8, 512, 32)):
        draw.rectangle((x, 0, x + 4, 512), fill=colours[i % 8])
    return image


def check():
    image = Image.new("RGB", (512, 512), "#e8e3d6")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 255, 255), fill="#4a3b33")
    draw.rectangle((256, 256, 511, 511), fill="#4a3b33")
    noise = rng.normal(0, 4, (512, 512, 1))
    return Image.fromarray(np.clip(np.asarray(image) + noise, 0, 255).astype("u1"))


def brick():
    image = Image.new("RGB", (512, 512), "#cfc4b4")
    draw = ImageDraw.Draw(image)
    for row in range(8):
        for column in range(-1, 3):
            x = column * 256 + (128 if row % 2 else 0)
            tone = int(rng.integers(200, 256))
            draw.rectangle((x + 5, row * 64 + 5, x + 250, row * 64 + 58), fill=(tone, tone - 6, tone - 10))
    return image.filter(ImageFilter.GaussianBlur(0.7))


out = Path(sys.argv[1]) / "tex"
out.mkdir(parents=True, exist_ok=True)
for make in (ceiling, street, stripes, check, brick):
    make().save(out / f"{make.__name__}.jpg", quality=88)
for path in [*SOURCE.glob("room/*-albedo.jpg"), *SOURCE.glob("dressing/*.jpg")]:
    image = Image.open(path).convert("RGB")
    limit = 1024 if path.parent.name == "room" else 640
    image.thumbnail((limit, limit))
    image.save(out / path.name, quality=86)
print(sum(p.stat().st_size for p in out.iterdir()) // 1000, "KB of textures")
