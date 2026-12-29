"""Artwork for the inside of the Commodore CBM 720: both sides of the main board, and an atlas with chip faces, labels and small
prints. All drawn from cbm710_layout.py with the drawing tools of the CBM 610's inside; no photo is used."""

import random

import art
from machines import cbm610_inart as low
from machines import cbm710_layout as lay
from machines.plus4_inart import mos
from machines.zx81_art import face
from machines.zx81_inart import Sheet

SILK, PPM = low.SILK, 10.0
MASK, TRACK, POUR = (18, 84, 68), (34, 116, 92), (40, 146, 112)
UNDER = (low.UNDER_MASK, low.UNDER_TRACK)
PX, PY = 2.54 / lay.MX, 2.54 / lay.MY  # one pin's pitch
COLOURS = {
    **low.COLOURS, "purple": (94, 78, 108), "goldlid": (190, 168, 122), "copper": (190, 118, 84), "wire": (170, 92, 58), "zinc": (186, 164, 104), "zincdark": (150, 132, 92), "dag": (74, 76, 80), "flyback": (52, 56, 62),
    "anode": (214, 216, 218), "coolgrey": (150, 152, 152), "coolblack": (52, 50, 50), "brown": (176, 92, 46), "brownedge": (142, 76, 40), "glassneck": (150, 160, 162), "beige": (214, 190, 156), "perf": (150, 152, 152), "lead": (58, 42, 34),
    "greylid": (134, 134, 136), "hinge": (178, 148, 82), "chipgrey": (86, 84, 88), "polyester": (212, 120, 38), "plug": (58, 40, 32), "yokewhite": (224, 224, 218),
}  # fmt: skip


def chip_pads(u, v, pins, wide):
    n, half = pins // 2, (15.24 if wide else 7.62) / 2 / lay.MY
    return [(u + (i - (n - 1) / 2) * PX, v + s * half) for s in (-1, 1) for i in range(n)]


def disc_pads(u, v, lean):
    return [(u, v - 7.6), (u, v + 7.6)]


def pads():
    """Every hole with a lead in it."""
    out = [p for c in lay.CHIPS for p in chip_pads(*c[2:6])]
    out += [p for q in lay.AXIAL for p in (q[:2], q[2:4])] + [p for q in lay.DISCS for p in disc_pads(*q)]
    for u, v, n, rows, _ in lay.HEADERS:
        out += [(u + PX * i, v + (r - (rows - 1) / 2) * PY) for i in range(n) for r in range(rows)]
    for u, v, n in lay.NETS:
        out += [(u + (i - (n - 1) / 2) * PX, v) for i in range(n)]
    u, v, n = lay.SOCKET
    out += [(u + (i - (n - 1) / 2) * 7.9, v + r) for i in range(n) for r in (0, 12)]
    out += [(138 + (i - 6) * 8.5 + (4.2 if r else 0), 64 + r * 9) for r in (0, 1) for i in range(13 - r)]
    out += [(lay.KEYS[0] + (i - 6) * 8.5 + (4.2 if r else 0), 871 + r * 9) for r in (0, 1) for i in range(13 - r)]
    out += [(q[0] + s * 4, q[1]) for q in lay.CANS for s in (-1, 1)] + [
        (u + d, v) for u, v, _ in lay.TRANSISTORS for d in (-6, 0, 6)
    ]
    out += [(lay.POWER_IN[0] + s * 9, lay.POWER_IN[1] + i * 19) for s in (-1, 1) for i in (-1, 0, 1)]
    a, b, c, e, _ = lay.CAN  # parts of the clock under its tin box: places ESTIMATE
    out += [(a + 16 + 15 * i, c + 18 + 20 * j) for i in range(7) for j in range(5) if (i * 3 + j) % 4]
    return out


def vias():
    """Through holes in the free places, as thick as on the photograph; where each one goes was not traced."""
    q, out = random.Random(720), []
    taken = [(c[2], c[3], c[4] / 4 * PX + 5, (15.24 if c[5] else 7.62) / 2 / lay.MY + 6) for c in lay.CHIPS if c[5]]
    every = pads()
    while len(out) < 620:
        u, v = q.uniform(12, 1020), q.uniform(112, 905)
        if 755 < u < 1000 and 195 < v < 285:
            continue
        if any(abs(u - a) < w and abs(v - b) < h for a, b, w, h in taken):
            continue
        if min((u - a) ** 2 + (v - b) ** 2 for a, b in [*every, *out]) < 81:
            continue
        out.append((u, v))
    return out


def off_board(s, col):
    """What lies outside the outline."""
    for a, b, h in (
        (-2, 1034, 1),
        (233, 270, 31),
        (307.5, 311.5, 29),
        (380.5, 384.5, 29),
        (422, 518, 31),
        (541.5, 545.5, 29),
        (594, 625, 37),
        (705, 942, 69),
    ):
        s.poly([(a, -2), (b, -2), (b, h), (a, h)], col)


def fingers(s):
    for q in lay.FINGERS:
        s.box(q[0] - 7, -2, q[-1] + 7, 34, (100, 118, 80))
        for u in q:
            s.box(u - 4.7, 2, u + 4.7, 31, (202, 154, 84))
            s.box(u + 1.4, 3, u + 2.6, 28, (228, 188, 122))


def holes(s, ring):
    for u, v in lay.SCREWS:
        s.dot(u, v, 13, ring)
        s.dot(u, v, 6.6, (10, 14, 13))
    for u, v in lay.HOLES:
        s.dot(u, v, 6.6, (10, 14, 13))


def tracks(s, table, mask, track, w=1.5):
    dark = tuple(round(c * 0.84) for c in mask)
    for n, a, b in table:
        for t in low.bundle(n, a, b):
            s.line(t, w * 2.2, dark)
            s.line(t, w, track)


def stubs(s, points, track, seed):
    q = random.Random(seed)
    for u, v in points:
        if q.random() < 0.6:
            d, up = q.choice((-1, 1)) * q.uniform(8, 24), q.choice((-6, 0, 0, 6))
            s.line([(u, v), (u + d * 0.4, v + up), (u + d, v + up)], 1.4, track)


def main_top(path, holes_at):
    s = Sheet(lay.W, lay.H, 2700 / lay.W, MASK)
    for p in lay.POUR:
        s.poly(p, POUR)
    tracks(s, lay.TOP, MASK, TRACK)
    stubs(s, holes_at, TRACK, 5)
    for u, v in holes_at:
        low.solder(s, u, v, 2.3)

    def frame(x0, y0, x1, y1, w=1.0):
        s.box(x0, y0, x1, y1, None, SILK, w)

    for u0, v0, u1, v1, look in lay.AXIAL:
        if look in "ybd":
            continue
        a, b, h = (u0 + u1) / 2, (v0 + v1) / 2, 4.6
        frame(a - 12, b - h, a + 12, b + h) if v0 == v1 else frame(a - h, b - 12, a + h, b + 12)
        s.line([(u0, v0), (u1, v1)], 1.0, SILK)
    for _, _, u, v, pins, wide, *_ in lay.CHIPS:
        ln, h = pins / 4 * PX + 2, 26 if wide else 14
        frame(u - ln, v - h, u + ln, v + h)
        s.line([(u - ln, v - 3), (u - ln + 4, v - 3), (u - ln + 4, v + 3), (u - ln, v + 3)], 1.0, SILK)
    for u, v, _ in lay.DISCS:
        s.d.rounded_rectangle(
            [q * s.k for q in (u - 5, v - 12, u + 5, v + 12)], 5 * s.k, outline=SILK, width=round(s.k)
        )
    for u, v, n in lay.NETS:
        frame(u - n * PX / 2 - 2, v - 5, u + n * PX / 2 + 2, v + 5)
    for u, v, r in [*((q[0], q[1], q[2] * 1.9) for q in lay.CANS), *((q[0], q[1], 9) for q in lay.TRANSISTORS)]:
        s.dot(u, v, r, SILK)
        s.dot(u, v, r - 1.1, MASK)
    for tri, col in ((((598, 190), (638, 190), (618, 152)), SILK), (((601, 188.4), (635, 188.4), (618, 155.5)), MASK)):
        s.poly(list(tri), col)
    s.word(618, 183, "EEC", 7, SILK)
    s.word(613, 262, "EEC-2V", 8, SILK)
    s.word(604, 252, "19", 7, SILK)
    s.word(626, 252, "83", 7, SILK)
    s.word(1008, 366, "commodore", 12, POUR, 90)
    s.word(1020, 372, "PCB ASSY NO 8256068", 7, SILK, 90)
    for u, v in pads():
        low.solder(s, u, v, 3.0)
    holes(s, low.PAD)
    fingers(s)
    off_board(s, (12, 16, 14))
    for t, u, v, h, turn in lay.SILK:
        s.word(u, v, t, h * 0.94, SILK, 90 * turn, spread=0.4, kind="med")
    for c in lay.CHIPS:
        if c[1]:
            s.word(c[2] - 4, c[3] - (32 if c[5] else 19), c[1], 6.2, SILK, spread=0.4, kind="med")
    s.save(path)


def main_under(path, holes_at):
    """In the frame of the upper side. No photograph shows this side: pads and holes are those of the upper side, tracks ESTIMATE."""
    s = Sheet(lay.W, lay.H, 1300 / lay.W, UNDER[0])
    s.poly(
        [(4, 110), (12, 110), (12, 908), (1020, 908), (1020, 110), (1028, 110), (1028, 917), (4, 917)], low.UNDER_POUR
    )
    tracks(s, lay.UNDER, *UNDER, 1.8)
    stubs(s, holes_at, UNDER[1], 9)
    for u, v in holes_at:
        low.solder(s, u, v, 2.5)
    for u, v in pads():
        low.solder(s, u, v, 3.4)
    holes(s, low.PAD)
    fingers(s)
    off_board(s, (12, 16, 14))
    s.save(path)


def chip_face(w, h, lines, wide):
    """w x h mm with h along the pins; the lines read from the notch on."""
    if lines[0] not in ("gold", "label"):
        return low.chip_face(w, h, lines, wide)
    k = PPM
    im = art.Image.new("RGB", (round(h * k), round(w * k)), COLOURS["purple" if lines[0] == "gold" else "chip"])
    d, W, H = art.ImageDraw.Draw(im), im.width, im.height
    if lines[0] == "gold":  # ceramic body, metal lid, a gold stripe to the notch
        r = 1.4 * k
        d.ellipse((-r, H / 2 - r, r, H / 2 + r), fill=(60, 48, 70))
        d.rectangle((0, H * 0.60, W * 0.36, H * 0.63), fill=(206, 172, 82))
        d.rectangle((W * 0.37, H * 0.08, W * 0.62, H * 0.92), fill=(210, 196, 160), outline=(176, 150, 96), width=5)
        mos(d, W * 0.495, H * 0.34, 1.3 * k, (110, 100, 80))
        for i, t in enumerate(lines[1:]):
            d.text(
                (W * 0.495, H * (0.54 + 0.18 * i)), t, font=face("cond", 1.5 * k / 0.72), fill=(96, 88, 72), anchor="mm"
            )
        return im.rotate(-90, expand=True)
    d.ellipse((-13, H / 2 - 13, 13, H / 2 + 13), fill=(20, 20, 21))
    d.rounded_rectangle((W * 0.34, H * 0.12, W * 0.83, H * 0.88), k * 0.6, fill=(226, 206, 170))
    for i, t in enumerate(lines[1:]):
        d.text((W * 0.585, H * (0.29 + 0.22 * i)), t, font=face("med", 2.0 * k / 0.72), fill=(70, 60, 54), anchor="mm")
    return im.rotate(-90, expand=True)


def perforated(w, h, pitch=6.0, r=2.1, k=3):
    """Zinc sheet with round holes in offset rows, dark behind them."""
    im = low.sheet_metal(round(w * k), round(h * k), (176, 178, 176), 4, 200)
    d = art.ImageDraw.Draw(im)
    for j in range(int((h - 8) / (pitch * 0.866))):
        for i in range(int((w - 10) / pitch)):
            x, y = 8 + i * pitch + (pitch / 2 if j % 2 else 0), 6 + j * pitch * 0.866
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(30, 30, 31))
    return im


def display_board(under=False):
    """Paper board of the display, 256 x 112 mm, seen from above."""
    k = 3
    im = art.Image.new("RGB", (256 * k, 112 * k), (158, 84, 42) if under else COLOURS["brown"])
    d, q = art.ImageDraw.Draw(im), random.Random(31)
    if under:
        for _ in range(70):
            x, y = q.uniform(12, 220), q.uniform(6, 96)
            d.rounded_rectangle(
                (x * k, y * k, (x + q.uniform(8, 34)) * k, (y + q.uniform(3, 12)) * k), 6, fill=(172, 108, 52)
            )
    else:
        for _ in range(46):
            x, y, s = q.uniform(10, 236), q.uniform(6, 100), q.uniform(4, 10)
            d.rectangle((x * k, y * k, (x + s) * k, (y + 3) * k), outline=(232, 214, 190), width=2)
        d.text((14 * k, 100 * k), "Model No. 201W", font=face("med", 3.4 * k), fill=(236, 222, 202))
    for _ in range(320):
        x, y = q.uniform(5, 251) * k, q.uniform(5, 107) * k
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(196, 194, 184) if under else (120, 60, 30))
    return im


def tube_label():
    """Paper label on the cone; the lines of small print are only hinted, the serial number is left blank."""
    im = art.Image.new("RGB", (560, 340), (226, 216, 190))
    d = art.ImageDraw.Draw(im)
    f = lambda t: face("cond", t)  # noqa: E731
    for i in range(3):
        d.rectangle((14, 14 + 11 * i, 270 - 40 * (i == 2), 18 + 11 * i), fill=(120, 112, 100))
    for i, t in enumerate(
        (
            "AVIS - CE TUBE EST INTEGRALEMENT PROTEGE",
            "CONTRE LES RADIATIONS X ET IMPLOSION. NE LE",
            "REMPLACER QUE PAR UN TUBE DE MEME REFERENCE.",
        )
    ):
        d.text((14, 66 + i * 26), t, font=f(24), fill=(176, 50, 44))
    d.text((330, 176), "M31-336GZ/P", font=face("bold", 36), fill=(40, 38, 36))
    d.text((330, 222), "SERIAL NO.", font=f(22), fill=(60, 56, 52))
    for i in range(6):
        d.rectangle((14, 168 + 14 * i, 270 - 30 * (i % 3), 172 + 14 * i), fill=(130, 122, 108))
        d.rectangle((300, 262 + 10 * i, 540 - 24 * (i % 2), 265 + 10 * i), fill=(186, 84, 76))
    return im


def winding():
    im = art.Image.new("RGB", (120, 200), COLOURS["wire"])
    d, q = art.ImageDraw.Draw(im), random.Random(2)
    for x in range(0, 120, 3):
        c = q.randint(-22, 24)
        d.line((x, 0, x + q.randint(-3, 3), 200), fill=(182 + c, 102 + c, 68 + c), width=2)
    return im


def artwork(a):
    v = vias()
    main_top(f"{a}/cbm710_board.png", v)
    main_under(f"{a}/cbm710_under.png", v)
    at = art.Atlas(2048, 2048, bg=(40, 40, 42, 255), pad=4)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (14, 14), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {
        "canlid": low.can_lid().resize((200, 200)), "psutop": perforated(232, 94), "psuside": perforated(232, 58), "mon_top": display_board(), "mon_back": display_board(True), "tubelabel": tube_label().resize((336, 204), art.Image.LANCZOS), "winding": winding(),
        "kbback": low.keyboard_back().resize((1040, 340), art.Image.LANCZOS), "crystal": low.words(18.6, 15, ("1.843200", "M-TRON", "83-3-S"), COLOURS["crystalgrey"], (50, 50, 54), 2.1), "eec": low.words(42, 11, ("47-1125S-02-4338",), COLOURS["black"], (170, 170, 168), 2.4, 9), "amp": low.words(38, 11, ("8302",), COLOURS["black"], (150, 150, 146), 2.6, 9),
    }  # fmt: skip
    for c in lay.CHIPS:
        pics["f_" + "|".join(c[7])] = chip_face(13.2 if c[5] else 5.6, c[4] / 2 * 2.54 + 0.3, c[7], c[5])
    for look in {q[4] for q in lay.AXIAL} - {"b"}:
        pics["a_" + look] = low.strip(look[1:] if len(look) > 1 else look)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/cbm710_inside.png")
    return {"in_uv": uv, "in": rects}
