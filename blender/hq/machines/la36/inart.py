"""Drawn insides of the LA36: two circuit boards, chip tops, the print that can be read in photographs, metal tiles.

Art stage, no Blender. Places: layout.py. `la36_boards.png` holds the boards, `la36_inside.png` chip tops, labels and
the flat colours of bits.Kit. The photographs were only looked at. No serial numbers."""

import math
import random

import art
from inside_art import PAD, SILK, Board, lines, mix, pack, sheet, tight, zinc
from machines.la36 import layout as lay
from machines.vt100.inside_art import chrome

K = 5.9
SIZE = (4096, 3072)
LOGIC, POWER = (88, 122, 88), (178, 169, 139)

EXTRA = {
    "nylon": (222, 214, 184), "berg": (38, 92, 178), "orangecap": (206, 112, 48), "amber": (196, 122, 40), "alu": (178, 178, 172), "can": (172, 170, 160),
    "black2": (34, 34, 36), "resist": (156, 104, 66), "resist2": (128, 82, 52), "metalfilm": (92, 124, 150), "diodeglass": (168, 92, 58), "wrap": (188, 124, 62), "core": (30, 30, 33),
    "chromate": (206, 184, 128), "steelgrey": (150, 152, 150), "bright": (196, 197, 194), "whitegear": (222, 220, 210), "gear": (28, 28, 30), "motor": (58, 60, 62),
    "caps": (206, 200, 180), "strap": (216, 204, 164), "wviolet": (100, 84, 140), "wblue2": (92, 128, 176), "wpink": (176, 146, 138), "cushion": (40, 40, 42), "yellowcap": (212, 192, 60),
    "ribbongrey": (176, 176, 174), "keywhite": (212, 210, 200), "boardgreen": (70, 112, 72), "carriage": (44, 45, 48), "headbody": (128, 130, 130), "goldlid": (206, 172, 92), "speaker": (22, 22, 24),
    "tocan": (146, 145, 140), "rectifier": (112, 122, 142),
}  # fmt: skip


def holes(b, x, y, pins, wide, r=0.75):
    for i in range(pins // 2):
        for s in (-1, 1):
            b.dot(
                x + s * wide / 2,
                y + (i - (pins / 2 - 1) / 2) * 2.54,
                r,
                PAD,
                mix(b.mask, (0, 0, 0), 0.4) if r > 0.8 else None,
            )


def runs(b, pts, n, tint, seed, reach=70):
    """Tracks from pin to pin with cut corners."""
    r = random.Random(seed)
    for _ in range(n):
        x0, y0 = r.choice(pts)
        near = [p for p in pts if 6 < abs(p[0] - x0) + abs(p[1] - y0) < reach]
        if not near:
            continue
        x1, y1 = r.choice(near)
        mid, c = x0 + r.choice((-3.4, -2.6, -1.8, 1.8, 2.6, 3.4)), 1.2
        sx, sy = (1 if x1 > mid else -1), (1 if y1 > y0 else -1)
        if abs(y1 - y0) < 2 * c or abs(x1 - mid) < c:
            continue
        line = [
            (x0, y0),
            (mid - math.copysign(c, mid - x0), y0),
            (mid, y0 + sy * c),
            (mid, y1 - sy * c),
            (mid + sx * c, y1),
            (x1, y1),
        ]
        b.d.line([b.px(*p) for p in line], fill=tint, width=3, joint="curve")


def grid(xs, ys):
    return [(x, y) for x in xs for y in ys]


def logic():
    b = Board(lay.BW, lay.BH, LOGIC, lambda x, y: (x * K, y * K), 5, (150, 172, 110), K)
    lite = (158, 180, 136)
    pins = [
        (x + s * w / 2, y + (i - (p / 2 - 1) / 2) * 2.54)
        for _, x, y, p, w in lay.CHIPS
        for i in range(p // 2)
        for s in (-1, 1)
    ]
    ends = [(x, y + s * 5) for x, y in lay.RES for s in (-1, 1)] + [
        (x + s * 4, y) for x, y in lay.DISCS for s in (-1, 1)
    ]
    plugs = [(x0 + 5 + i * 2.6, 213) for _, x0, x1, _ in lay.PLUGS for i in range(int((x1 - x0 - 8) / 2.6))]
    # supply conductors between the chip rows
    for y in (44.6, 73.8, 113.5, 143.5, 172):
        b.rect(200, y, 372, 2.0, fill=mix(LOGIC, (176, 190, 140), 0.45))
    r = random.Random(6)
    for y, n in (
        (36, 3),
        (47, 7),
        (76, 8),
        (110, 7),
        (117, 6),
        (146, 9),
        (176, 9),
        (181, 4),
    ):  # long runs between the rows
        for i in range(n):
            x = r.uniform(12, 60)
            while x < 370:
                e = min(386, x + r.uniform(30, 150))
                q = [
                    b.px(x, y + i * 1.27 - 2.5),
                    b.px(x + 2, y + i * 1.27),
                    b.px(e - 2, y + i * 1.27),
                    b.px(e, y + i * 1.27 + 2.5),
                ]
                b.d.line(q, fill=lite, width=3, joint="curve")
                x = e + r.uniform(3, 30)
    runs(b, pins + ends + plugs, 1100, lite, 9)
    runs(b, pins, 260, mix(LOGIC, (40, 70, 40), 0.35), 4)
    for r, x, y, p, w in lay.CHIPS:
        holes(b, x, y, p, w, 0.95 if r in lay.EMPTY else 0.75)
        b.rect(x, y, w - 2.6, p * 1.27 + 0.6, outline=SILK, width=2)
    for x, y in ends + plugs:
        b.dot(x, y, 0.8, PAD)
    for x, y in grid([18 + 5.5 * i for i in range(66)], (4.0, 253.0)) + grid(
        (4.0, 394.0), [14 + 7 * i for i in range(34)]
    ):
        b.dot(x, y, 0.95, PAD, mix(LOGIC, (0, 0, 0), 0.5))  # test points round the edge
    for x, s in (
        (18, "E68"),
        (36, "E63"),
        (58, "E59"),
        (84, "E54"),
        (109, "E50"),
        (137, "E45"),
        (165, "E40"),
        (196, "E35"),
        (221, "E32"),
        (247, "E26"),
        (284, "E22"),
        (341, "E12"),
        (372, "E6"),
    ):
        b.word(x, 9.6, s, 3.4)
    b.word(12, 236, "SIDE1", 3.0, -90)
    for x, y in lay.SCREWS:
        b.dot(x, y, 4.2, PAD)
    return b.im


def power():
    b = Board(lay.BW, lay.BH, POWER, lambda x, y: (x * K, y * K), 7, (196, 194, 160), K)
    tin = (208, 202, 172)
    small = [(x + s * 5, y) for x, y in [*lay.P_RES, *lay.P_DIODE] for s in (-1, 1)]
    wide = [(q[0] + s * (q[2] / 2 + 4), q[1]) for q in [*lay.P_BIGR, *lay.P_ELCO] for s in (-1, 1)]
    legs = [(x + i * 2, y) for x, y in lay.P_TO92 for i in (-1, 0, 1)]
    foot = [(x0 + (i + 0.5) * (x1 - x0) / 8, lay.LOWER_Y - 3) for _, x0, x1 in lay.LOWER for i in range(8)]
    row = [(lay.J6[0] + 7 + i * 3.18, lay.J6[1] - 3) for i in range(18)]
    side = [(lay.J5[0] - 3, lay.J5[1] + (i + 0.5) * 5.1) for i in range(8)]
    r = random.Random(3)
    for _ in range(34):  # broad supply conductors
        x, y = r.choice(wide)
        w, h = r.choice(((26, 3.2), (4, 24), (18, 5), (3.4, 32)))
        b.rect(x, min(y + r.uniform(-8, 8), 246), w, h, fill=mix(POWER, tin, 0.7))
    runs(b, small + legs + row, 520, tin, 21, 90)
    runs(b, small + wide + foot + side, 180, mix(POWER, tin, 0.8), 8, 120)
    for x, y in small + wide + legs + foot + row + side:
        b.dot(x, y, 0.95, PAD)
    for x, y in ((8, 252), (392, 252), (8, 122), (392, 122)):
        b.dot(x, y, 4, PAD)
    for x, y, s in (
        (112, 134, "A2"),
        (152, 134, "A6"),
        (212, 122, "B3"),
        (300, 196, "A12"),
    ):  # as far as the photo can be read
        b.word(x, y, s, 2.2, ink=(226, 226, 210))
    return b.im


def solder(pts, mask, tint, seed, k=4):
    b = Board(lay.BW, lay.BH, mask, lambda x, y: (x * k, y * k), seed, tint, k)
    runs(b, pts, 700, tint, seed)
    for x, y in pts:
        b.dot(x, y, 0.9, (198, 200, 194))
    return b.im


def boards(path):
    im = art.Image.new("RGB", SIZE, (70, 80, 56))
    out = {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / SIZE[0], 1 - (y + pic.height) / SIZE[1], (x + pic.width) / SIZE[0], 1 - y / SIZE[1])

    put("logic", logic(), 0, 0)
    put("power", power(), 0, 1530)
    pins = [
        (x + s * w / 2, y + (i - (p / 2 - 1) / 2) * 2.54)
        for _, x, y, p, w in lay.CHIPS
        for i in range(p // 2)
        for s in (-1, 1)
    ]
    put("under_logic", solder(pins, LOGIC, (124, 152, 100), 13), 2360, 0)
    pts = [(x + s * 5, y) for x, y in [*lay.P_RES, *lay.P_DIODE] for s in (-1, 1)]
    put("under_power", solder(pts, POWER, (188, 186, 158), 14), 2360, 1530)
    im.save(path)
    out["edge"] = (2352 / SIZE[0], 1 - 1500 / SIZE[1])
    return out


def chip_top(pins, wide, rows, white):
    """Read along the pins, notch at the left; turned to stand as on the board."""
    k = 9
    w, h = round((pins / 2 * 2.54 + 0.6) * k), round((wide - 2) * k)
    bg = (214, 210, 200) if white else (42, 42, 45)
    im, d = sheet(w / k, h / k, k, bg)
    d.rectangle((0, 0, w - 1, h - 1), outline=mix(bg, (255, 255, 255) if not white else (90, 90, 80), 0.14), width=2)
    d.pieslice((-k, h / 2 - k, k, h / 2 + k), -90, 90, fill=mix(bg, (0, 0, 0), 0.5))
    if white:
        d.rectangle((w * 0.36, h * 0.08, w * 0.64, h * 0.92), fill=(206, 172, 92), outline=(168, 136, 66), width=3)
    ink = (64, 60, 52) if white else (188, 188, 182)
    px = min(h * 0.62 / len(rows), 2.5 * k)
    x = w * (0.05 if white else 0.16)
    lines(im, x, h / 2 - px * 0.62 * len(rows), rows, px, ink, w * (0.29 if white else 0.72), 1.2)
    return im.rotate(-90, expand=True)


def hazard():
    k = 14
    _, w, h = lay.HAZARD
    im, d = sheet(w, h, k, (206, 82, 46))
    y = 1.6
    for s in ("HAZARD", "HIGH TEMPERATURE", "TEMPERATURE", "DANGEREUSEMENT ELEVEE"):
        t = tight(s, 3.3 * k, (52, 20, 14), "Helvetica:bold", 52 * k)
        im.paste(t, (round((w * k - t.width) / 2), round(y * k)), t)
        y += 4.7
    return im


def capacitor():
    """Print on the big capacitors, as far as it can be read."""
    k = 4
    im, d = sheet(236, 105, k, (204, 200, 184))
    r = random.Random(2)
    for _ in range(1500):
        x, y = r.randrange(im.width), r.randrange(im.height)
        im.putpixel((x, y), mix((204, 200, 184), (120, 116, 100), r.uniform(0.1, 0.5)))
    lines(
        im,
        30 * k,
        40 * k,
        ["SANGAMO", "TYPE 500", "500-4250-02", "MADE IN U.S.A."],
        6 * k,
        (54, 78, 138),
        spec="Helvetica:bold",
    )
    return im


def transformer():
    k = 9
    im, d = sheet(100, 40, k, (30, 30, 33))
    lines(im, 6 * k, 6 * k, ["REV. B   60 HZ", "PEI 3101", "16-12522"], 8 * k, (206, 204, 190), 86 * k)
    return im


def flat_cable(n=40):
    im, d = sheet(50, 8, 20, (184, 184, 180))
    for i in range(n):
        x = (i + 0.5) * im.width / n
        d.line((x, 0, x, im.height), fill=(146, 146, 144), width=4)
    return im


def teeth():
    im, d = sheet(20, 10, 16, (26, 26, 28))
    for i in range(4):
        d.rectangle((i * 80, 0, i * 80 + 30, im.height), fill=(52, 52, 54))
    return im


def chip_id(ref):
    return f"c{lay.TYPE[ref]}"


def open_art(a):
    from machines.la36 import model as la36

    zinc(f"{a}/la36_zinc.png")
    chrome(f"{a}/la36_chrome.png")
    im = art.Image.open(
        f"{a}/la36_chrome.png"
    )  # the photographed plate is paler than the VT100's: less yellow, same tints
    gain = (1.0, 0.99, 1.18)
    art.Image.merge(
        "RGB", [c.point([min(255, round(v * g)) for v in range(256)]) for c, g in zip(im.split(), gain, strict=True)]
    ).save(f"{a}/la36_chrome.png")
    pics, seen = [], set()
    for ref, _, _, pins, wide in lay.CHIPS:
        if ref in lay.EMPTY or lay.TYPE[ref] in seen:
            continue
        t = lay.TYPE[ref]
        seen.add(t)
        rows = [t, lay.SECOND[t]] if t in lay.SECOND else [t]
        pics.append((f"c{t}", chip_top(pins, wide, rows, t in lay.WHITE)))
    pics += [
        ("hazard", hazard()),
        ("capacitor", capacitor()),
        ("transformer", transformer()),
        ("flat", flat_cable()),
        ("teeth", teeth()),
    ]
    uv, rects = pack(pics, f"{a}/la36_inside.png", (2048, 1024), EXTRA)
    return {**la36.art(a), "in_boards": boards(f"{a}/la36_boards.png"), "in_uv": uv, "in_rects": rects}
