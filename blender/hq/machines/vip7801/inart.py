"""Drawn pictures for the opened VIP7801: three circuit boards on one sheet, flat colours and chip tops on another."""

import random

import art
from inside_art import PAD, Board, mix, pack
from machines.vip7801 import art as vip7801_art
from machines.vip7801 import keys as vk
from machines.vip7801 import layout as lay

SHEET = (2048, 2048)
GREEN, COPPER = (46, 88, 62), (112, 146, 96)
MINT, SOLDER = (44, 136, 104), (196, 198, 192)
BEIGE, TEAL = (206, 184, 150), (60, 112, 104)
EXTRA = {"beige2": (206, 184, 150), "yoke": (150, 78, 44), "collar": (40, 42, 46), "phenolic": (150, 112, 70), "orangecap": (206, 88, 40), "ledred": (170, 20, 24),
         "ledgreen": (24, 128, 70), "wbrown": (104, 66, 40), "wwhite": (214, 212, 204), "worange2": (206, 110, 40), "seablue": (120, 134, 152), "edgegreen": (70, 100, 66)}  # fmt: skip


def pads(b, x, y, pins, wide):
    for s in (-1, 1):
        for i in range(pins // 2):
            b.dot(x + (i - (pins / 2 - 1) / 2) * 2.54, y + s * wide / 2, 0.85, PAD, (30, 34, 30))


def runs(b, table, lanes, seed):
    """Tracks that lead from pin to pin: long straight runs with one step, as on boards of the time."""
    r = random.Random(seed)
    ink = mix(b.mask, b.copper, 0.75)
    for _ in range(lanes):
        p, q = r.choice(table), r.choice(table)
        if p == q:
            continue
        a = [
            (t[0] + (r.randrange(t[2] // 2) - (t[2] / 2 - 1) / 2) * 2.54, t[1] + r.choice((-1, 1)) * t[3] / 2)
            for t in (p, q)
        ]
        lane = round((a[0][1] + a[1][1]) / 2 / 1.27) * 1.27
        pts = [b.px(*a[0]), b.px(a[0][0], lane), b.px(a[1][0], lane), b.px(*a[1])]
        b.d.line(pts, fill=ink, width=2)


def main_board():
    x0, x1, y0, y1, _ = lay.BRD
    k = 3.6
    b = Board(x1 - x0, y1 - y0, GREEN, lambda x, y: ((x - x0) * k, (y1 - y) * k), 5, COPPER, k)
    t = lay.chips()
    runs(b, t, 620, 3)
    for i in range(14):  # supply rails
        b.rect(-178 + i * 27.5, 255, 1.5, 340, fill=mix(GREEN, COPPER, 0.8))
    b.rect(0, 429, 372, 5, fill=mix(GREEN, (190, 192, 180), 0.8))
    for q in t:
        pads(b, *q)
    b.dot(*lay.HOLE, 14, mix(GREEN, (190, 192, 180), 0.7))
    r = random.Random(8)
    for _ in range(420):
        b.dot(r.uniform(-184, 184), r.uniform(82, 425), 0.6, mix(GREEN, PAD, 0.7))
    return b.im


def main_under():
    """Solder side of the logic board, as if seen through it: every pin as a bright dot, tracks between them.  ESTIMATE."""
    x0, x1, y0, y1, _ = lay.BRD
    k = 1.8
    b = Board(x1 - x0, y1 - y0, GREEN, lambda x, y: ((x - x0) * k, (y1 - y) * k), 15, COPPER, k)
    t = lay.chips()
    runs(b, t, 420, 23)
    for q in t:
        for s in (-1, 1):
            for i in range(q[2] // 2):
                b.dot(q[0] + (i - (q[2] / 2 - 1) / 2) * 2.54, q[1] + s * q[3] / 2, 0.8, SOLDER)
    for x in range(-150, -100, 3):  # pins of the sockets at the rear
        b.dot(x, 424, 0.8, SOLDER)
        b.dot(x + 53, 424, 0.8, SOLDER)
        b.dot(x + 104, 424, 0.8, SOLDER)
    for i in range(12):
        b.dot(lay.ROM[0], lay.ROM[1] + (i - 5.5) * 2.9, 0.9, SOLDER)
    return b.im


def key_middles():
    for x, r, w, _, _ in vip7801_art.layout():
        px, py = vk.spot(x, r)
        yield px + w * vk.U / 2, -(py + vk.U / 2), w


def key_under():
    """Solder side of the key board after the photos of a VIP7300 keyboard, as if seen through it, so its label is mirrored."""
    x0, x1, y0, y1, _ = lay.KBOARD
    k = 3.1
    b = Board(x1 - x0, y1 - y0, MINT, lambda x, y: ((x - x0) * k, (y1 - y) * k), 16, (30, 96, 78), k)
    r, dark, ring = random.Random(4), (30, 100, 80), (206, 200, 186)
    rows = {}
    for x, y, _ in key_middles():
        rows.setdefault(round(y, 1), []).append(x)
    for y, xs in rows.items():  # four tracks sag from key to key
        xs.sort()
        for dy, wide in ((6, 3), (2, 1), (-2, 1), (-6, 3)):
            for p, q in zip(xs, xs[1:], strict=False):
                sag = r.uniform(0.6, 3.2) * (1 if dy > 0 else -1)
                pts = [(p, y + dy), (p + (q - p) * 0.3, y + dy + sag), (p + (q - p) * 0.7, y + dy + sag), (q, y + dy)]
                b.d.line([b.px(*c) for c in pts], fill=dark, width=wide, joint="curve")
    for i in range(16):  # the wide bundle along the rear edge
        o = i * 1.7
        pts = [
            (-190 + o, 30),
            (-184 + o, 46 + o * 0.5),
            (-60, 48 + o * 0.9),
            (20, 44 + o),
            (100, 50 + o * 0.8),
            (128 - o, 26),
        ]
        b.d.line([b.px(*c) for c in pts], fill=dark, width=2, joint="curve")
    for i in range(6):  # and the one along the front
        b.d.line(
            [b.px(*c) for c in ((-190, -88 + i * 1.8), (60, -88 + i * 1.8), (90, -92 + i), (190, -92 + i))],
            fill=dark,
            width=2,
        )

    def pad(x, y):
        b.dot(x, y, 1.45, ring)
        b.dot(x, y, 0.95, SOLDER)
        b.dot(x + 0.2, y - 0.2, 0.35, (92, 94, 92))

    for y, xs in rows.items():
        for x in xs:
            b.rect(x, y, 3.0, 14.5, fill=ring)
            for i in range(4):
                b.dot(x, y + (i - 1.5) * 4, 1.0, SOLDER)
                b.dot(x + 0.2, y + (i - 1.5) * 4 - 0.2, 0.35, (92, 94, 92))
            pad(x - 6.4, y - r.choice((2.5, 3.5, 5.0)))
    for s in (-1, 1):  # the 40-pin chip, the ribbon connector
        cx, cy = lay.kphoto(640, 213)
        for i in range(20):
            pad(cx + (i - 9.5) * 2.54, cy + s * 7.62)
        cx, cy = lay.kphoto(1628, 172)
        for i in range(13):
            pad(cx + (i - 6) * 2.54, cy + s * 1.4)
    for _ in range(46):
        pad(r.uniform(-190, 188), r.uniform(48, 74))
    for x in (-188, -92, -20, 48, 118, 190):  # plastic pins that hold the board
        for y in (-90, 40):
            b.dot(x, y, 3.4, ring)
            b.rect(x, y, 5.4, 1.8, fill=(20, 20, 22))
    label = Board(48, 14, (18, 18, 20), lambda x, y: (x * k, (14 - y) * k), 1, COPPER, k)
    label.word(24, 9.4, "MICRO SWITCH", 3.8, 0, (228, 228, 224), "Helvetica:bold")
    label.word(24, 4.4, "FREEPORT, ILLINOIS, U.S.A.", 2.0, 0, (228, 228, 224))
    at = b.px(20, -70)
    b.im.paste(label.im.transpose(art.Image.Transpose.FLIP_LEFT_RIGHT), (round(at[0]), round(at[1])))
    return b.im


def key_board():
    """Component side as in the photos of a VIP7300 keyboard: bare beige laminate with dark print."""
    x0, x1, _, y1, _ = lay.KBOARD
    y0, k = 36.0, 4.6
    b = Board(x1 - x0, y1 - y0, BEIGE, lambda x, y: ((x - x0) * k, (y1 - y) * k), 6, TEAL, k)
    ink = (52, 44, 36)
    for i in range(9):  # faint red marks of the laminate maker
        b.rect(-180 + i * 46, 49 + 22 * (i % 2), 5, 1.2, fill=mix(BEIGE, (214, 120, 110), 0.5))
    for x, y, s, mm in ((1215, 250, "MICRO SWITCH", 3.6), (1215, 271, "FREEPORT, ILL. U.S.A.", 2.3)):
        b.word(*lay.kphoto(x, y), s, mm, 0, ink, "Helvetica:bold")
    return b.im


def monitor_board():
    _, y0, y1, z0, z1 = lay.MON
    k = 3.1
    b = Board(y1 - y0, z1 - z0, (58, 106, 68), lambda u, v: (u * k, (z1 - z0 - v) * k), 9, (120, 160, 110), k)
    b.fabric(60, 2.54, 0.12)
    return b.im


def open_art(a):
    im = art.Image.new("RGB", SHEET, (60, 90, 66))
    out = {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / SHEET[0], 1 - (y + pic.height) / SHEET[1], (x + pic.width) / SHEET[0], 1 - y / SHEET[1])

    put("main", main_board(), 0, 0)
    put("keys", key_board(), 0, 1850)
    put("mon", monitor_board(), 0, 1500)
    put("main_under", main_under(), 1366, 0)
    put("keys_under", key_under(), 640, 1300)
    d = art.ImageDraw.Draw(im)
    for n, x, c in (("green", 1980, (70, 108, 72)), ("tan", 2010, (190, 166, 130))):
        d.rectangle((x, 1000, x + 24, 1024), fill=c)
        out["edge_" + n] = ((x + 12) / SHEET[0], 1 - 1012 / SHEET[1])
    im.save(f"{a}/vip7801_boards.png")
    uv, rects = pack([], f"{a}/vip7801_inside.png", (512, 512), EXTRA)
    return {"in_boards": out, "in_uv": uv, "in_rects": rects}
