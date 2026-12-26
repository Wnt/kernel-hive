"""Artwork of the inside of the Cray T3E: plain colours for bits.Kit and pictures of circuit boards, all drawn here."""

import random

import art
from art import Image, ImageDraw

# name: colour, roughness, metalness
PATCHES = {
    "zinc": ("#a6a8a4", 0.42, 0.55), "dark": ("#222426", 0.6, 0.0), "black": ("#141516", 0.55, 0.0), "chip": ("#2a2a2c", 0.5, 0.0), "socket": ("#1b1b1d", 0.6, 0.0),
    "pin": ("#bdbdb6", 0.35, 0.7), "solder": ("#c9cbc8", 0.35, 0.7), "silver": ("#b9bcbb", 0.3, 0.6), "gold": ("#cfae62", 0.3, 0.7), "copper": ("#b9703f", 0.32, 0.8),
    "pcb": ("#26382f", 0.5, 0.0), "pcbedge": ("#5d6b49", 0.6, 0.0), "white": ("#dad8ce", 0.55, 0.0), "grey": ("#8d8f8c", 0.5, 0.0), "orange": ("#c8793e", 0.5, 0.0),
    "red": ("#a5202e", 0.42, 0.0), "blue": ("#1f7f96", 0.42, 0.0), "plate": ("#2c2e36", 0.38, 0.3), "captop": ("#c0c2c0", 0.35, 0.6), "cap": ("#23407a", 0.45, 0.0),
    "phenol": ("#5a3a2a", 0.55, 0.0), "clear": ("#8fa2a6", 0.15, 0.0), "disc": ("#96562f", 0.5, 0.0),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def traces(d, w, h, rnd, n, ink):
    """Bundles of straight tracks with one bend each."""
    for _ in range(n):
        x, y, s = rnd.randrange(w), rnd.randrange(h), rnd.choice((-1, 1))
        a, b = rnd.randrange(20, max(21, w // 3)), rnd.randrange(10, max(11, h // 6))
        for q in range(rnd.randrange(3, 9)):
            d.line([(x, y + 3 * q), (x + a, y + 3 * q), (x + a + b, y + 3 * q + s * b)], fill=ink)


def motherboard(k=1.6):
    """Face of a motherboard, 326 x 700 mm; `crayt3e_module.py` puts the chips on the pale squares."""
    from machines import crayt3e_module as mod

    w, h = round(mod.SIZE[0] * k), round(mod.SIZE[1] * k)
    im = Image.new("RGB", (w, h), (33, 40, 38))
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    traces(d, w, h, rnd, 260, (52, 60, 54))
    for _ in range(1500):
        x, y = rnd.randrange(w), rnd.randrange(h)
        d.point((x, y), fill=(150, 132, 84))
    for cx, cy in mod.elements():
        x, y = (cx + mod.SIZE[0] / 2) * k, h - (cy + mod.SIZE[1] / 2) * k
        d.rectangle((x - 74 * k, y - 126 * k, x + 74 * k, y + 126 * k), outline=(128, 88, 58), width=2)
        for n in range(36):
            p = x - 72 * k + n * 4 * k
            for q in (y - 122 * k, y + 120 * k):
                d.rectangle((p, q, p + 2 * k, q + 4 * k), fill=(176, 118, 74))
    return im


def control_board(seed, w=250, h=130, k=2):
    """A board of the cabinet's control system: rows of small chips and connectors, without wording."""
    im = Image.new("RGB", (w * k, h * k), (38, 92, 66))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    traces(d, w * k, h * k, rnd, 170, (54, 116, 82))
    for y in range(20, h - 30, 26):
        for x in range(12, w - 30, 28):
            if rnd.random() < 0.7:
                d.rectangle((x * k, y * k, (x + 18) * k, (y + 8) * k), fill=(26, 26, 28))
                for n in range(7):
                    d.rectangle(
                        ((x + 2 + n * 2.2) * k, (y - 1.4) * k, (x + 3 + n * 2.2) * k, y * k), fill=(196, 196, 190)
                    )
                    d.rectangle(
                        ((x + 2 + n * 2.2) * k, (y + 8) * k, (x + 3 + n * 2.2) * k, (y + 9.4) * k), fill=(196, 196, 190)
                    )
    for x in range(10, w - 40, 46):
        d.rectangle((x * k, (h - 12) * k, (x + 36) * k, (h - 4) * k), fill=(222, 220, 210))
    return im


def memory(k=3):
    """Memory card, 66 x 118 mm, seen from above."""
    im = Image.new("RGB", (66 * k, 118 * k), (34, 64, 48))
    d = ImageDraw.Draw(im)
    for r in range(9):
        for c in range(3):
            x, y = 5 + 20 * c, 5 + 12.4 * r
            d.rectangle((x * k, y * k, (x + 16) * k, (y + 8.6) * k), fill=(27, 27, 29))
            for n in range(6):
                for q in (y - 1.1, y + 8.6):
                    d.rectangle(
                        ((x + 1.4 + n * 2.4) * k, q * k, (x + 2.4 + n * 2.4) * k, (q + 1.1) * k), fill=(190, 190, 184)
                    )
    return im


def artwork(a):
    colour, shine = (art.Atlas(1600, 1600, (30, 30, 32, 255)) for _ in range(2))
    patch, xt = {}, {}
    for n, (c, rough, metal) in PATCHES.items():
        r = colour.add(Image.new("RGBA", (16, 16), (*rgb(c), 255)))
        shine.add(Image.new("RGBA", (16, 16), (255, round(rough * 255), round(metal * 255), 255)))
        patch[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for n, im in (
        ("mother", motherboard()),
        ("mms", control_board(5)),
        ("ccs", control_board(8)),
        ("inter", control_board(11, 150, 190)),
        ("memory", memory()),
    ):
        xt[n] = [colour.add(im.convert("RGBA"))]
        shine.add(Image.new("RGBA", im.size, (255, 135, 0, 255)))
    colour.im.convert("RGB").save(f"{a}/crayt3e_inside.png")
    shine.im.convert("RGB").save(f"{a}/crayt3e_inside_shine.png")
    return {"inside": {"patch": patch, "xt": xt}}
