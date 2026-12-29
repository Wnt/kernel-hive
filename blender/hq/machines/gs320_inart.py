"""Printed matter for the inside of the AlphaServer GS320 in one opaque atlas, `gs320_inside.png`: circuit boards, module labels, the
backplane. Drawn after photos of the same modules in a GS80 (gs320.sources.md); tracks and small parts are made up, and no part or
serial number is invented."""

import random

import art

from machines.gs320_art import PLAIN

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

K = 2.2  # pixels a millimetre of a board
W, H = 214, 238  # board: from the panel to the connectors, and along the panel
GREEN, DARK = (16, 74, 47), (52, 47, 36)
EXTRA = {
    "filler": "#a3a9ad",
    "dimm": "#1d7a4a",
    "chip": "#232326",
    "sink": "#b3b7ba",
    "sinkdark": "#7c8184",
    "cream": "#ddd0b0",
    "pins": "#b98f4a",
    "disc": "#29292d",
    "discedge": "#1b1b1e",
    "dark": "#342f24",
    "tan": "#b55b3a",
}
KINDS = {  # base colour, chips as (depth, along, w, h, look), density of small parts
    "cpu": (GREEN, [(120, 48, 16, 22, "metal"), (150, 48, 16, 22, "metal"), (150, 20, 14, 14, "chip"), (178, 18, 30, 12, "chip"), (182, 60, 16, 16, "chip"), (30, 175, 14, 12, "chip"), (92, 222, 12, 20, "chip"), (130, 222, 12, 20, "chip")], 300),
    "mem": (GREEN, [(62, 212, 26, 26, "gold"), (120, 214, 14, 14, "chip"), (100, 218, 12, 12, "chip")], 200),
    "dir": (DARK, [(134, 196, 24, 24, "white"), (80, 214, 12, 12, "chip")], 220),
    "psm": (GREEN, [(48, 192, 26, 20, "chip"), (80, 192, 22, 20, "chip"), (56, 128, 14, 14, "chip"), (70, 104, 14, 14, "chip"), (76, 124, 14, 14, "chip"), (150, 224, 14, 14, "orange"), (176, 24, 16, 16, "orange"), (96, 190, 9, 9, "white"), (112, 192, 9, 9, "white")], 520),
    "clock": (DARK, [(134, 128, 18, 26, "label"), (156, 190, 18, 38, "label"), (138, 78, 18, 38, "label"), (168, 136, 18, 38, "label"), (174, 78, 18, 38, "label"), (128, 34, 22, 12, "metal")], 520),
}  # fmt: skip


def small(d, x, y, rng, k):
    """A small part standing at x, y (pixels)."""
    w, h = rng.choice(((2.6, 1.3), (1.3, 2.6), (3.6, 1.8), (1.8, 3.6), (6, 4)))
    w, h = w * k, h * k
    d.rectangle((x, y, x + w, y + h), fill=(178, 182, 176))
    m = 0.5 * k
    if w > h:
        d.rectangle((x + m, y, x + w - m, y + h), fill=rng.choice(((30, 30, 32), (120, 96, 66), (38, 38, 40))))
    else:
        d.rectangle((x, y + m, x + w, y + h - m), fill=rng.choice(((30, 30, 32), (120, 96, 66), (38, 38, 40))))


def board(kind, back=False, k=K):
    """Component side (or solder side) with the panel edge at the left and `along` counted from the bottom."""
    base, chips, n = KINDS[kind]
    rng = random.Random(kind + str(back))
    im = Image.new("RGB", (round(W * k), round(H * k)), base)
    d = ImageDraw.Draw(im)
    line = tuple(min(255, round(c * 1.35 + 10)) for c in base)
    for _ in range(150):  # bundles of tracks
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        u, v = rng.uniform(12, 70), rng.uniform(-24, 24)
        for i in range(rng.choice((2, 4, 6))):
            o = i * 1.3
            d.line(
                [((x + a) * k, (y + b + o) * k) for a, b in ((0, 0), (abs(v), v), (abs(v) + u, v))], fill=line, width=1
            )
    for _ in range(1500):  # vias
        x, y = rng.uniform(2, W - 2) * k, rng.uniform(2, H - 2) * k
        d.point((x, y), fill=(150, 160, 130))
    for _ in range(n * (2 if not back else 1)):
        small(d, rng.uniform(4, W - 14) * k, rng.uniform(4, H - 8) * k, rng, k)
    red = {"cpu": 46, "mem": 14, "dir": 8, "psm": 7, "clock": 0}[kind]
    for _ in range(red):  # orange-red capacitors
        x, y = (
            (rng.uniform(10, W - 14), rng.uniform(6, H - 10))
            if not back
            else (rng.uniform(10, W - 40), rng.uniform(6, 90))
        )
        d.rectangle([v * k for v in (x, y, x + 5.5, y + 4)], fill=(206, 74, 44), outline=(190, 190, 184))
    if back:
        if kind == "cpu":  # contacts under the processor
            d.rectangle([v * k for v in (92, 104, 144, 160)], fill=(120, 150, 128))
            for i in range(9):
                d.rectangle([v * k for v in (102 + i * 3.6, 112, 104 + i * 3.6, 152)], fill=(214, 206, 170))
        d.rectangle([v * k for v in (W - 12, 20, W, H - 20)], fill=(96, 150, 104) if base == GREEN else (150, 150, 96))
        return im
    looks = {
        "chip": (30, 30, 33),
        "metal": (112, 108, 100),
        "gold": (108, 88, 60),
        "white": (216, 216, 208),
        "orange": (226, 150, 40),
        "label": (120, 122, 122),
    }
    for a, h, w, t, look in chips:
        x0, y0, x1, y1 = (v * k for v in (a - w / 2, H - h - t / 2, a + w / 2, H - h + t / 2))
        d.rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), fill=(168, 172, 166))
        d.rectangle((x0, y0, x1, y1), fill=looks[look])
        if look == "label":
            d.rectangle((x0 + 5, y0 + 6, x1 - 5, y1 - 6), fill=(226, 226, 220))
        elif look == "metal":
            d.rectangle((x0 + 4, y0 + 4, x1 - 4, y1 - 4), outline=(80, 78, 74))
    for a, h in ((4, 5), (4, H - 5), (W - 5, 5), (W - 5, H - 5)):
        d.ellipse([(a - 2.4) * k, (H - h - 2.4) * k, (a + 2.4) * k, (H - h + 2.4) * k], fill=(196, 198, 192))
    return im


def dimm(k=3.0):
    """Memory module: chips in a row on both halves, the register between them."""
    im = Image.new("RGB", (round(133 * k), round(38 * k)), (20, 112, 66))
    d = ImageDraw.Draw(im)
    for i in range(10):
        x = 5 + i * 12.6 + (3 if i > 4 else 0)
        d.rectangle([v * k for v in (x, 6, x + 9.6, 28)], fill=(28, 28, 31))
        for y in range(8, 27, 2):
            d.line([(x - 0.9) * k, y * k, x * k, y * k], fill=(180, 182, 176))
            d.line([(x + 9.6) * k, y * k, (x + 10.5) * k, y * k], fill=(180, 182, 176))
    d.rectangle([v * k for v in (6, 9, 13, 24)], fill=(226, 226, 220))
    d.rectangle([v * k for v in (0, 34.5, 133, 38)], fill=(198, 164, 80))
    return im


LABELS = {"cpu": ("Central Processor", "B4125", "lblue"), "mem": ("Memory", "B4150", "grey"), "dir": ("Directory", "B4140", "white"), "clock": ("Clock Splitter", "", "teal"), "psm": ("PSM", "", "oran"),
          "main": ("Main Power", "H7508", "yellow"), "aux": ("Auxiliary Power", "H7509", "red"), "port": ("Global Port", "", "purp")}  # fmt: skip


def label(kind, k=7):
    """Grey label of a module: its name, and the colour of its slot at one end. Reads along the module, drawn upright here."""
    a, b, col = LABELS[kind]
    im = Image.new("RGB", (46 * k, 13 * k), (104, 107, 114))
    d = ImageDraw.Draw(im)
    d.rectangle((34 * k, 0, 46 * k, 13 * k), fill=tuple(bytes.fromhex(PLAIN[col][1:])))
    for i, t in enumerate(x for x in (a, b) if x):
        p = art.text(t, "Helvetica", round(3.1 * k), (236, 236, 236))
        p = p.crop(p.getbbox())
        if p.width > 31 * k:
            p = p.resize((31 * k, p.height))
        im.paste(p, (round(1.5 * k), round((3.0 + 4.4 * i) * k) if b else round(5 * k)), p)
    return im.transpose(Image.ROTATE_90)


def arrow(k=8):
    im = Image.new("RGB", (12 * k, 16 * k), (27, 28, 31))
    d = ImageDraw.Draw(im)
    d.polygon(
        [(x * k, y * k) for x, y in ((6, 2), (9.5, 7), (7.3, 7), (7.3, 14), (4.7, 14), (4.7, 7), (2.5, 7))],
        fill=(196, 150, 62),
    )
    return im


def pinfield(k=5):
    """Cream connector of the backplane, full of holes."""
    im = Image.new("RGB", (14 * k, 60 * k), (222, 208, 176))
    d = ImageDraw.Draw(im)
    for i in range(6):
        for j in range(30):
            d.rectangle(
                [v * k for v in (1.6 + i * 1.9, 1 + j * 1.95, 2.6 + i * 1.9, 1.9 + j * 1.95)], fill=(120, 96, 66)
            )
    return im


def plane(k=1.6):
    """Backplane between the connectors."""
    rng = random.Random("plane")
    im = Image.new("RGB", (round(500 * k), round(480 * k)), DARK)
    d = ImageDraw.Draw(im)
    for _ in range(9000):
        d.point((rng.uniform(0, im.width), rng.uniform(0, im.height)), fill=(128, 112, 74))
    for _ in range(1500):
        small(d, rng.uniform(4, 490) * k, rng.uniform(4, 470) * k, rng, k)
    for _ in range(170):
        x, y = rng.uniform(6, 490) * k, rng.uniform(6, 470) * k
        d.rectangle((x, y, x + 5 * k, y + 3.6 * k), fill=(206, 74, 44))
    return im


def artwork(a):
    at = art.Atlas(2048, 2048, bg=(30, 31, 34, 255), pad=6)
    out = {}

    pics = {"plane": plane(), "dimm": dimm(), "arrow": arrow(), "pinfield": pinfield()}
    pics |= (
        {kind: board(kind) for kind in KINDS}
        | {kind + "_back": board(kind, True, 1.5) for kind in KINDS}
        | {"l_" + kind: label(kind) for kind in LABELS}
    )
    for name, pic in sorted(pics.items(), key=lambda q: -q[1].height):  # the atlas fills in rows
        out[name] = at.add(pic.convert("RGBA"))
    out["patch"] = {}
    for name, col in (PLAIN | EXTRA).items():
        r = at.add(Image.new("RGBA", (12, 12), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][name] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/gs320_inside.png")
    return out
