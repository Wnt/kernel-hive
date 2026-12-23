"""Artwork for the inside of the Panasonic FS-A1GT: both sides of the main board, the drive's underside, and an atlas with chip
faces and small prints. All drawn from fsa1gt_layout.py; no photo is used."""

import random

import art
import bits
from machines import fsa1gt_layout as lay
from machines.fsa1gt_art import face as jp
from machines.fsa1gt_vias import VIAS
from machines.zx81_art import face
from machines.zx81_inart import Sheet, bundle

SILK = (226, 232, 224)
MASK, TRACK, POUR = (17, 74, 56), (30, 100, 76), (24, 88, 66)
UNDER_MASK, UNDER_TRACK = (20, 84, 62), (34, 112, 82)
PAD, PAD_HI, HOLE = (164, 170, 160), (224, 226, 218), (12, 18, 15)
CHIP, INK = (46, 45, 48), (186, 188, 188)
COLOURS = {
    **bits.PATCHES, "chip": CHIP, "bigcan": (24, 24, 27), "navy": (34, 34, 84), "capdark": (58, 56, 60), "sky": (92, 138, 182), "captop": (208, 214, 220), "pink": (196, 44, 88), "ivory": (222, 218, 206), "blackbead": (34, 34, 36),
    "ferrite": (150, 82, 52), "ferritesmd": (214, 176, 148), "redcap": (196, 30, 52), "cyancap": (24, 146, 186), "limecap": (132, 172, 92), "brown": (110, 62, 40), "bluecap": (50, 92, 150), "choke": (104, 134, 62), "chokedark": (66, 84, 44),
    "copper": (166, 84, 46), "core": (44, 42, 42), "cream": (222, 214, 190), "creamin": (206, 150, 96), "smd": (182, 172, 150), "ledpcb": (66, 116, 60), "slotplate": (206, 198, 190), "smddark": (44, 42, 44), "slotrim": (206, 206, 198), "tincard": (168, 164, 158), "screwred": (118, 44, 42),
    "pcbedge": (92, 120, 84), "steel": (186, 188, 190), "zinc": (176, 178, 184), "drivetop": (170, 172, 184), "cast": (152, 153, 159), "foam": (38, 38, 40), "void": (8, 8, 9), "black": (28, 28, 30), "grey": (104, 108, 112),
    "lamination": (142, 138, 122), "lamedge": (110, 104, 90), "bobbin": (222, 146, 40), "bobbindark": (176, 100, 26), "tape": (206, 172, 70), "brass": (190, 160, 92), "w_yellow": (232, 184, 28), "w_white": (228, 224, 212), "w_blue": (40, 92, 176),
    "w_red": (196, 32, 44), "w_black": (24, 24, 26), "w_orange": (206, 108, 40), "nylon": (226, 224, 212), "gold": (196, 160, 92), "flat": (206, 210, 216), "flatblue": (44, 96, 168), "cell": (30, 34, 36), "cellgreen": (44, 122, 74),
    "cellend": (198, 198, 192), "wheel": (32, 32, 34), "belt": (46, 47, 50), "white": (228, 228, 222), "brownflex": (178, 104, 44), "keyplate": (30, 31, 34), "crystalpink": (222, 214, 208), "tray": (95, 100, 104),
}  # fmt: skip
TW, TH = lay.W / lay.KU, (lay.H + lay.TONGUE) / lay.KV  # the board's picture in mm
KB = 3072 / TW


def at(u, v):
    """Units of the table -> mm in the board's picture."""
    return u / lay.KU, (v + lay.TONGUE) / lay.KV


def dip_pads(u, v, pins, wide, pitch, turn):
    """Middles of the pins, in table units."""
    n = pins // 2
    out = []
    for s in (-1, 1):
        for i in range(n):
            a, b = (i - (n - 1) / 2) * pitch, s * wide / 2
            x, y = (b, a) if turn else (a, b)
            out.append((u + x * lay.KU, v + y * lay.KV))
    return out


def pads():
    out = [p for _, _, u, v, pins, wide, pitch, turn, _, _ in lay.DIP for p in dip_pads(u, v, pins, wide, pitch, turn)]
    out += [p for u, v, pins, wide, *_ in lay.EMPTY_DIP for p in dip_pads(u, v, pins, wide, 2.54, 0)]
    for u, v, n, turn, _ in lay.SIP:
        out += [
            (u + (i - (n - 1) / 2) * 24.1 * (not turn), v + (i - (n - 1) / 2) * 24.8 * bool(turn)) for i in range(n)
        ]
    for u, v in lay.KEY_PLUGS:
        out += dip_pads(u, v, 40, 5.4, 2.5, 1)
    u, v = lay.SLOT
    out += [(u + (i - 12) * 24.13, v + d) for i in range(25) for d in (-76, -60, 118, 134)]
    out += [(lay.FLEX[0] + (i - 12.5) * 11.9, lay.FLEX[1] + (24 if i % 2 else 42)) for i in range(26)]
    out += [(lay.EMPTY_FLEX[0] + (i - 11.5) * 12.1, lay.EMPTY_FLEX[1] + (3 if i % 2 else 27)) for i in range(24)]
    for u, v in lay.REGS:
        out += [(u + d * 24, v + 8) for d in (-1, 0, 1)]
    for u, v, turn, _ in lay.AXIAL:
        out += [(u + s * 48 * (turn != 90), v + s * 48 * (turn == 90)) for s in (-1, 1)]
    out += [(u + s * 105 + 20, v) for u, v in lay.DIODES for s in (-1, 1)] + [
        (lay.RESISTOR[0] + s * 150, lay.RESISTOR[1]) for s in (-0.6, 1)
    ]
    out += [(1373 + 23.6 * i, 40) for i in range(7)]
    out += (
        [(2120 + dx, v) for dx in (0, 58) for v in (30, 55, 80)]
        + [(2317 + dx, v) for dx in (0, 58) for v in (30, 55, 80)]
        + [(2480 + 22 * i, v) for i in range(12) for v in (18, 40)]
    )
    return out


def outline_mm():
    return [at(*q) for q in lay.OUTLINE]


def outside(s, col=(10, 14, 12)):
    """What the board does not cover."""
    s.box(-1, -1, 1355 / lay.KU, (lay.TONGUE - 0.0) / lay.KV, col)
    s.box(-1, -1, TW + 1, 4 / lay.KV, col)
    s.poly([at(2867, 847), at(2960, 847), at(3010, 780), at(3010, 1060), at(2867, 1060)], col)


def solder(s, x, y, r=0.62):
    s.dot(x, y, r, PAD)
    s.dot(x - 0.06, y - 0.07, r * 0.62, PAD_HI)


def copper(s, table, mask, track, seed, wide=0.2):
    dark = tuple(round(c * 0.88) for c in mask)
    q = random.Random(seed)
    for n, a, b in table:
        for t in bundle(n, [at(*p) for p in a], [at(*p) for p in b]):
            s.line(t, wide * 2.2, dark)
            s.line(t, wide, track)
    for u, v in VIAS:  # short ends at the through holes: where each one goes was not traced
        if q.random() < 0.6:
            x, y = at(u, v)
            d, up = q.choice((-1, 1)) * q.uniform(1.0, 4.4), q.choice((-0.9, 0, 0, 0.9))
            s.line([(x, y), (x + d * 0.4, y + up), (x + d, y + up)], wide, track)


def holes(s, silk):
    for u, v in lay.SCREWS:
        x, y = at(u, v)
        if (u, v) in lay.STARS:
            if silk:
                s.dot(x, y, 5.4, (66, 108, 78))
            for i in range(8):
                s.line(
                    [
                        (x, y),
                        (
                            x + 4.9 * (1, 0.71, 0, -0.71, -1, -0.71, 0, 0.71)[i],
                            y + 4.9 * (0, 0.71, 1, 0.71, 0, -0.71, -1, -0.71)[i],
                        ),
                    ],
                    0.95,
                    PAD_HI if silk else PAD,
                )
        else:
            s.dot(x, y, 5.6, (84, 158, 104) if silk else PAD)
        s.dot(x, y, 2.7, PAD)
        s.dot(x, y, 1.75, HOLE)
    for x, y in lay.CASE_HOLES:
        x, y = at(lay.U(x), lay.V(y))
        s.dot(x, y, 2.3, HOLE)
    x0, y0 = at(*lay.WINDOW[:2])
    x1, y1 = at(*lay.WINDOW[2:])
    s.box(x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8, (72, 150, 96))
    s.box(x0, y0, x1, y1, HOLE)


def ic_pads(s, frame):
    for _, _, u, v, w, d, nx, ny, _, _ in lay.QFP:
        x, y = at(u, v)
        a, b = w / 2 + 3.6, d / 2 + 3.6
        s.box(x - a, y - b, x + a, y + b, (58, 124, 80))
        s.box(x - a + 0.5, y - b + 0.5, x + a - 0.5, y + b - 0.5, (28, 92, 66))
        for p, q in ((-1, -1), (1, 1)):  # bare copper marks for the placing machine
            s.box(
                *sorted_box(x + p * (a - 0.4), y + q * (b - 0.4), x + p * (a - 3.4), y + q * (b - 3.0)), (186, 128, 70)
            )
        for i in range(nx):
            t = ((i + 0.5) / nx - 0.5) * w * 0.93
            for q in (-1, 1):
                s.box(x + t - 0.15, y + q * (d / 2 + 1.35) - 1.0, x + t + 0.15, y + q * (d / 2 + 1.35) + 1.0, PAD)
        for i in range(ny):
            t = ((i + 0.5) / ny - 0.5) * d * 0.93
            for q in (-1, 1):
                s.box(x + q * (w / 2 + 1.35) - 1.0, y + t - 0.15, x + q * (w / 2 + 1.35) + 1.0, y + t + 0.15, PAD)
    rows = [(u, v, w, d, n) for _, _, u, v, w, d, n, _, _ in lay.SOP] + [
        (u, v, 9.0, 4.6, n) for u, v, n in lay.EMPTY_SOP
    ]
    for u, v, w, d, n in rows:
        x, y = at(u, v)
        a, b = w / 2 + 0.8, d / 2 + 2.6
        s.box(x - a, y - b, x + a, y + b, (50, 116, 76))
        s.box(x - a + 0.4, y - b + 0.4, x + a - 0.4, y + b - 0.4, (24, 84, 62))
        for i in range(n // 2):
            t = ((i + 0.5) / (n // 2) - 0.5) * w * 0.95
            for q in (-1, 1):
                s.box(x + t - 0.3, y + q * (d / 2 + 1.1) - 0.95, x + t + 0.3, y + q * (d / 2 + 1.1) + 0.95, PAD_HI)


def sorted_box(a, b, c, d):
    return min(a, c), min(b, d), max(a, c), max(b, d)


def prints(s):
    """White frames and rings."""
    line = lambda *p, w=0.22: s.line([at(*q) for q in p], w, SILK)  # noqa: E731

    def frame(u0, v0, u1, v1, w=0.22):
        s.box(*at(u0, v0), *at(u1, v1), None, SILK, w)

    chips = [(u, v, p, w, q, t) for _, _, u, v, p, w, q, t, _, _ in lay.DIP] + [
        (u, v, p, w, 2.54, 0) for u, v, p, w, *_ in lay.EMPTY_DIP
    ]
    for u, v, pins, wide, pitch, turn in chips:
        a, b = pins / 4 * pitch + 0.5, wide / 2 + 1.5
        a, b = (b, a) if turn else (a, b)
        frame(u - a * lay.KU, v - b * lay.KV, u + a * lay.KU, v + b * lay.KV, 0.35)
    for q in (
        (330, 238, 1255, 258),
        (43, 135, 262, 250),
        (262, 180, 324, 262),
        (1380, 740, 1420, 766),
        (130, 838, 188, 885),
        (460, 598, 550, 630),
        (400, 455, 496, 497),
        (400, 370, 494, 398),
    ):
        frame(*q)
    frame(1243, 736, 1420, 770, 0.4)
    frame(1318, 1186, 1572, 1224, 0.4)
    frame(1232, 1642, 1462, 1677, 0.4)
    frame(2708, 118, 2754, 362)
    frame(2756, 118, 2836, 362)
    frame(2758, 1072, 2840, 1366, 0.35)
    for u, v in lay.KEY_PLUGS:
        line((u - 28, v - 260), (u - 28, v + 240), (u - 8, v + 240), w=0.35)
        line((u + 58, v - 260), (u + 82, v - 260), (u + 82, v + 20), (u + 58, v + 20), (u + 58, v - 260), w=0.35)
    frame(1130, 852, 1452, 906, 0.35)
    s.box(*at(1132, 853), *at(1450, 868), (226, 214, 210))
    u0, v0, u1, v1 = lay.LABEL
    s.box(*at(u0, v0), *at(u1, v1), (206, 196, 190))
    for i in range(4):
        s.dot(*at(u0 + 10, v0 + 38 + i * 10), 0.3, (90, 40, 40))
    for u, v, d, *_ in lay.CANS:
        x, y = at(u, v)
        r = d / 2 + 0.7
        s.dot(x, y, r, SILK)
        s.dot(x, y, r - 0.25, MASK)
    x, y = at(*lay.CHOKE[:2])
    s.dot(x, y, 9.0, SILK)
    s.dot(x, y, 8.65, MASK)
    x, y = at(120, 1137)  # place of a transistor that is not fitted
    s.dot(x, y, 4.6, SILK)
    s.dot(x, y, 4.3, MASK)
    for i in (-1, 0, 1):
        solder(s, x - 0.4, y + 2.54 * i)
    s.box(*at(1290, 1738), *at(1482, 1780), None, SILK, 0.4)  # revision field
    s.box(*at(1296, 1745), *at(1342, 1773), (20, 30, 26))
    s.box(*at(1356, 1742), *at(1412, 1776), SILK)
    s.word(*at(1384, 1759), "U 2", 2.2, MASK)
    for i in range(7):
        for j in range(3):
            s.box(*at(1419 + i * 8.6, 1746 + j * 10), *at(1425 + i * 8.6, 1753 + j * 10), SILK)
    x, y = at(1427, 1832)  # Matsushita's M
    s.d.rounded_rectangle(
        [q * s.k for q in (x - 2.6, y - 2.6, x + 2.6, y + 2.6)], 1.3 * s.k, outline=SILK, width=round(0.45 * s.k)
    )
    s.word(x, y, "M", 2.7, SILK)
    x, y = at(1890, 1817)  # sign with a circuit drawn in it
    s.d.rounded_rectangle([q * s.k for q in (x - 5.2, y - 5.1, x + 5.2, y + 5.1)], 0.9 * s.k, fill=SILK)
    for p in (
        ((-3.8, 3.4), (-1.0, 3.4)),
        ((-2.4, 3.4), (-2.4, -3.6), (1.6, -3.6), (1.6, 0.4), (3.8, 0.4)),
        ((-2.4, -1.2), (0.2, -1.2), (0.2, 2.4), (2.6, 2.4)),
        ((1.6, -2.0), (3.8, -2.0)),
    ):
        s.line([(x + a, y + b) for a, b in p], 0.3, (36, 60, 50))
    x, y = at(1690, 968)  # broad arrow: which way the board runs through the solder bath
    s.poly(
        [
            (x - 5.4, y),
            (x + 0.6, y - 4.6),
            (x + 0.6, y - 1.8),
            (x + 5.0, y - 1.8),
            (x + 5.0, y + 1.8),
            (x + 0.6, y + 1.8),
            (x + 0.6, y + 4.6),
        ],
        SILK,
    )
    for u, v, way in (
        (1527, 822, 1),
        (75, 1303, -1),
        (72, 1856, -1),
        (2820, 1853, 1),
        (2885, 1508, 1),
        (2950, 648, 0),
        (2823, 85, 1),
    ):  # small pointers at the screws
        x, y = at(u, v)
        s.poly(
            [(x, y - 1.3), (x, y + 1.3), (x + way * 3.0, y)] if way else [(x - 1.3, y), (x + 1.3, y), (x, y - 3)], SILK
        )


def small(s):
    for u, v, along, _ in lay.CHIPS_SMD:
        x, y = at(u, v)
        a, b = (1.9, 1.15) if along else (1.15, 1.9)
        s.box(x - a, y - b, x + a, y + b, None, SILK, 0.25)
        for q in (-1, 1):
            s.box(
                x + q * 1.05 * along - 0.55,
                y + q * 1.05 * (not along) - 0.55,
                x + q * 1.05 * along + 0.55,
                y + q * 1.05 * (not along) + 0.55,
                PAD,
            )
    for u, v, turn in lay.NETS:
        x, y = at(u, v)
        a, b = (1.6, 2.6) if turn else (2.6, 1.6)
        s.box(x - a - 0.6, y - b - 0.6, x + a + 0.6, y + b + 0.6, (36, 104, 72))
        s.box(x - a, y - b, x + a, y + b, None, SILK, 0.18)
    for u, v in lay.TEST:
        x, y = at(u, v)
        s.dot(x, y, 1.25, SILK)
        s.dot(x, y, 1.05, PAD_HI)
    for u, v, flat in lay.JUMPERS:
        x, y = at(u, v)
        s.dot(x, y, 1.6, SILK)
        s.dot(x, y, 1.3, (196, 120, 104))
        s.line([(x - 0.8 * flat, y - 0.8 * (not flat)), (x + 0.8 * flat, y + 0.8 * (not flat))], 0.35, (26, 40, 34))


def edge_dots(s):
    """Ground dots along the front edge."""
    for i in range(38):
        solder(s, *at(82 + i * 75.5, 1884 - 6 * (i % 2)), 0.6)
    for i in range(12):
        solder(s, *at(2948, 960 + i * 74) if i > 1 else at(2948, 510 + i * 60), 0.55)


def main_top(path):
    s = Sheet(TW, TH, KB, MASK)
    for u0, v0, u1, v1 in (
        (20, 1838, 2990, 1896),
        (330, 250, 620, 640),
        (1700, 1240, 2380, 1290),
        (2600, 900, 2860, 1040),
        (1800, 660, 2060, 860),
        (2000, 1700, 2380, 1890),
    ):
        s.box(*at(u0, v0), *at(u1, v1), POUR)
    copper(s, lay.TRACKS, MASK, TRACK, 5)
    ic_pads(s, True)
    prints(s)
    small(s)
    for u, v in VIAS:
        solder(s, *at(u, v), 0.52)
    edge_dots(s)
    for u, v in pads():
        solder(s, *at(u, v), 0.72)
    holes(s, True)
    for t, u, v, h, turn in lay.SILK:
        s.word(*at(u, v), t, h, SILK, 90 * turn, spread=0.1 if h > 3 else 0.03, kind="reg" if h > 3 else "med")
    outside(s)
    s.save(path)


def main_under(path):
    """Solder side, in the frame of the upper side. No photo shows it: pads and holes are those of the upper side, tracks ESTIMATE."""
    s = Sheet(TW, TH, 1500 / TW, UNDER_MASK)
    copper(
        s,
        [(n, [(u, 1890 - v * 0.96) for u, v in a], [(u, 1890 - v * 0.96) for u, v in b]) for n, a, b in lay.TRACKS],
        UNDER_MASK,
        UNDER_TRACK,
        11,
        0.3,
    )
    for u, v in VIAS:
        solder(s, *at(u, v), 0.6)
    edge_dots(s)
    for u, v in pads():
        solder(s, *at(u, v), 0.95)
    holes(s, False)
    outside(s)
    s.save(path)


# --- chip faces and labels ---------------------------------------------------------------------------


def has_kana(t):
    return any(ord(c) > 0x3000 for c in t)


def fuji(d, x, y, h, ink):
    """Fujitsu's mark of those years: an F with a bent stem, simplified."""
    w = max(1, round(h * 0.16))
    d.line([(x - h * 0.45, y - h * 0.5), (x + h * 0.45, y - h * 0.5)], fill=ink, width=w)
    d.line([(x - h * 0.4, y - h * 0.5), (x, y), (x + h * 0.4, y - h * 0.5)], fill=ink, width=w)
    d.line([(x, y), (x, y + h * 0.5)], fill=ink, width=w)
    d.line([(x - h * 0.35, y + h * 0.12), (x + h * 0.35, y + h * 0.12)], fill=ink, width=w)


def top(w, h, rows, k=14, turn=0, wide=False, notch=False):
    """Moulded top, w x h mm, print along w; turn 180 for a chip that stands upside down."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), CHIP)
    d = art.ImageDraw.Draw(im)
    W, H = im.size
    if notch:
        r = 1.0 * k
        d.ellipse((1.4 * k, H - 2.6 * k, 1.4 * k + r, H - 2.6 * k + r), fill=(26, 26, 28))
        if wide:
            for x in (0.22, 0.86):
                q = 1.4 * k
                d.ellipse((x * W - q, H / 2 - q, x * W + q, H / 2 + q), fill=(42, 41, 44), outline=(58, 57, 60))
    elif h > 12:
        r = 0.7 * k
        for x, y in ((0.12, 0.9), (0.9, 0.12)):
            d.ellipse((x * W - r, y * H - r, x * W + r, y * H + r), fill=(38, 37, 40))
    logo = rows and rows[0] == "ascii"
    mark = rows and rows[0] == lay.F
    if mark:
        rows = rows[1:]
    if rows:
        size = {1: 0.36, 2: 0.25, 3: 0.17, 4: 0.13}[len(rows)] * min(h, 17.0 if notch else 13.0)
        size = min(size, 2.0)
        gap, x0 = size * 1.62, w * (0.30 if wide else 0.15 if logo else 0.2 if not mark else 0.24)
        if len(rows) > 1 and not notch and not logo and w > 15:
            x0 = w * 0.26
        for i, t in enumerate(rows):
            y = (h / 2 + (i - (len(rows) - 1) / 2) * gap) * k
            if t == "ascii":
                f = jp("jp700", size * 1.25 * k)
                d.text((x0 * k, y), "アスキー", font=f, fill=INK, anchor="lm")
                bx = (x0 + size * 6.4) * k
                d.rectangle((bx, y - size * 0.62 * k, bx + size * 3.5 * k, y + size * 0.62 * k), fill=INK)
                d.text((bx + size * 1.75 * k, y), "MSX", font=face("wide", size * 1.1 * k), fill=CHIP, anchor="mm")
                continue
            f = jp("jp500", size * 1.25 * k) if has_kana(t) else face("reg", size * k / 0.72)
            room = (w * 0.97 - x0) * k
            if d.textlength(t, font=f) > room:
                q = size * room / d.textlength(t, font=f)
                f = jp("jp500", q * 1.25 * k) if has_kana(t) else face("reg", q * k / 0.72)
            d.text((x0 * k, y), t, font=f, fill=INK, anchor="lm")
        if mark:
            fuji(d, w * 0.12 * k, H / 2, min(h * 0.3, 1.9) * k, INK)
    return im.rotate(turn) if turn else im


def words(w, h, rows, bg, ink, size, k=12, kind="med"):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, t in enumerate(rows):
        d.text(
            (im.width / 2, im.height / 2 + (i - (len(rows) - 1) / 2) * size * 1.6 * k),
            t,
            font=face(kind, size * k / 0.72),
            fill=ink,
            anchor="mm",
        )
    return im


def brushed(w, h, base, seed, k=5, n=500):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), base)
    d, q = art.ImageDraw.Draw(im), random.Random(seed)
    for _ in range(n):
        x, y, c = q.uniform(-20, im.width), q.uniform(0, im.height), q.choice((-4, -2, 2, 4))
        d.line((x, y, x + q.uniform(20, im.width / 2), y), fill=tuple(b + c for b in base), width=1)
    return im


def drive_under(k=9.0):
    """Underside of the drive: cast frame and the two green boards, in the pixels of the photo named in the table."""
    x0, x1, y0, y1 = lay.DRIVE[:4]
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), COLOURS["cast"])
    d, q = art.ImageDraw.Draw(im), random.Random(4)
    P = lambda px, py: ((x1 - lay.DX(px)) * k, (y1 - lay.DY(py)) * k)  # noqa: E731  # left = disk slot, up = rear
    poly = lambda pts, col: d.polygon([P(*p) for p in pts], fill=col)  # noqa: E731
    for _ in range(900):
        x, y, c = q.uniform(0, im.width), q.uniform(0, im.height), q.choice((-7, -4, 4, 6))
        d.line((x, y, x + q.uniform(4, 40), y), fill=tuple(152 + c for _ in range(3)), width=1)
    line = lambda pts, col, w: d.line([P(*p) for p in pts], fill=col, width=w, joint="curve")  # noqa: E731
    for pts in (
        [(260, 230), (260, 640)],
        [(350, 595), (820, 595)],
        [(480, 330), (800, 560)],
        [(520, 470), (690, 640)],
        [(370, 500), (370, 640)],
        [(660, 600), (660, 655)],
    ):
        line(pts, (112, 112, 118), 14)
        line(pts, (186, 186, 192), 5)
    for px, py, r in ((298, 522, 14), (610, 530, 14), (300, 616, 26), (745, 490, 14), (702, 448, 12)):
        x, y = P(px, py)
        d.ellipse(
            (x - r * 1.35, y - r * 1.35, x + r * 1.35, y + r * 1.35),
            fill=(120, 120, 126),
            outline=(210, 210, 214),
            width=4,
        )
    green, light, ink = (20, 88, 40), (40, 124, 58), (226, 236, 224)
    for pts in (lay.DRIVE_BOARD, lay.DRIVE_SMALL):
        poly(pts, green)
        line([*pts, pts[0]], (120, 160, 84), 4)
    for i in range(16):  # tracks run to the processor from the left and on to the lead's socket
        line([(400 + i * 7, 180 + i * 9), (560 + i * 4, 230 + i * 7), (660, 262 + i * 4)], light, 3)
        line([(780, 300 + i * 3), (860, 330 + i * 10), (930, 430 + i * 13)], light, 3)
        line([(640 + i * 10, 330 + i * 2), (690 + i * 9, 420), (800 + i * 7, 560), (900, 640 - i * 3)], light, 2)
    for _ in range(150):
        px, py = q.uniform(520, 1005), q.uniform(90, 640)
        if py > 170 + max(0, (720 - px)) * 1.0 + 120 and px < 760:
            continue
        x, y = P(px, py)
        if im.getpixel((round(x), round(y)))[0] < 100:
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(150, 196, 140))
    for px, py in ((620, 235), (650, 192), (672, 190), (705, 172), (845, 308), (828, 148), (845, 200)):
        x, y = P(px, py)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(214, 218, 212), outline=(120, 150, 120), width=2)
    for i in range(13):
        for j in range(2):
            x, y = P(958 + j * 18, 444 + i * 15.6)
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(214, 216, 210), outline=(90, 120, 90), width=2)
    for t, px, py, h in (
        ("ME13PB", 742, 382, 13),
        ("120", 742, 398, 13),
        ("EAMX5", 762, 414, 13),
        ("94V-0", 778, 430, 13),
        ("EAMX5", 182, 614, 13),
        ("94V-0", 180, 631, 13),
        ("IC1", 768, 332, 11),
        ("IC2", 932, 133, 11),
        ("L1", 645, 103, 11),
        ("L2", 645, 129, 11),
        ("CN1", 780, 84, 10),
        ("CN3", 822, 84, 10),
        ("CN2", 746, 135, 10),
        ("JP102", 755, 152, 10),
        ("SW1", 548, 190, 10),
        ("XT1", 535, 255, 10),
        ("TP6", 634, 246, 10),
        ("TP5", 820, 310, 10),
        ("RB1", 930, 552, 10),
        ("J1", 1000, 610, 10),
        ("JP13", 640, 316, 9),
        ("JPD1", 912, 490, 9),
        ("SW2", 128, 634, 10),
    ):
        d.text(P(px, py), t, font=face("med", h * k / 6.65 / 0.72), fill=ink, anchor="mm")
    for px, py in ((690, 366), (138, 585), (800, 450)):
        x, y = P(px, py)
        d.rounded_rectangle((x - 9, y - 9, x + 9, y + 9), 4, outline=ink, width=2)
        d.text((x, y), "M", font=face("bold", 13), fill=ink, anchor="mm")
    for i in range(130):  # small parts of the board
        px, py = q.uniform(540, 990), q.uniform(100, 630)
        if (
            (660 < px < 790 and 210 < py < 345)
            or (890 < px < 1005 and (120 < py < 220 or py > 425))
            or py > 0.72 * (px - 357) + 190
        ):
            continue
        x, y = P(px, py)
        if im.getpixel((round(x), round(y)))[1] < 80 or im.getpixel((round(x), round(y)))[0] > 100:
            continue
        a, b = ((9, 5), (5, 9))[i % 2]
        d.rectangle((x - a - 4, y - b - 4, x + a + 4, y + b + 4), outline=(190, 214, 186), width=1)
        d.rectangle((x - a, y - b, x + a, y + b), fill=((206, 206, 200), (40, 40, 42), (170, 120, 74))[i % 3])
    return im


def cell_wrap():
    im = art.Image.new("RGB", (320, 96), COLOURS["cell"])
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 60, 96), fill=COLOURS["cellgreen"])
    d.rectangle((64, 0, 70, 96), fill=(214, 214, 206))
    for y in (26, 74):
        d.text((190, y), "R03  1.5V", font=face("med", 26), fill=(214, 214, 206), anchor="mm")
    return im


def lamination():
    """Edge of the stacked core plates."""
    im = art.Image.new("RGB", (128, 220), COLOURS["lamination"])
    d, q = art.ImageDraw.Draw(im), random.Random(2)
    for x in range(0, 128, 6):
        d.line((x, 0, x, 220), fill=(112, 106, 92), width=2)
    for _ in range(40):
        x, y = q.uniform(0, 128), q.uniform(0, 220)
        d.line((x, y, x, y + q.uniform(4, 20)), fill=(120, 90, 60), width=2)
    return im


def artwork(a):
    main_top(f"{a}/fsa1gt_board.png")
    main_under(f"{a}/fsa1gt_under.png")
    pics = {
        "laminations": lamination(),
        "cellwrap": cell_wrap(),
        "driveunder": drive_under(),
        "drivetop": brushed(139, 98, COLOURS["drivetop"], 3, 3),
    }
    for part, ref, u, v, w, d, *_, turn, rows in lay.QFP:
        pics[f"{ref}_{u}"] = top(w - 0.4, d - 0.4, rows, 16, turn)
    for part, ref, u, v, w, d, _, turn, rows in lay.SOP:
        pics[f"{ref}_{u}"] = top(w - 0.4, d - 0.4, rows, 15, turn)
    for part, ref, u, v, pins, wide, pitch, turn, _, rows in lay.DIP:
        pics[f"{ref}_{u}"] = top(pins / 2 * pitch + 0.6, wide - 2.0, rows, 13, 0, wide > 10, True)
    pics["osc"] = words(9.5, 4.4, (lay.OSC[2],), (92, 92, 96), (222, 222, 218), 1.3, 16)
    pics["crystal"] = words(9.4, 3.2, (lay.CRYSTAL[2],), COLOURS["crystalpink"], (90, 52, 60), 1.3, 16)
    pics["choke"] = words(15, 15, ("221K",), COLOURS["limecap"], (52, 66, 34), 3.0, 8, "cond").rotate(90)
    pics["canwhite"] = words(6, 6, ("",), COLOURS["captop"], (120, 130, 140), 1, 10)
    pics["ta7774"] = top(11.4, 6.0, ("T  9046K", "TA7774F"), 14)
    pics["drivecpu"] = top(11.2, 11.2, ("M50959", "0100.5", "MN01"), 12)
    pics["drivelabel"] = words(
        34.0,
        13.0,
        ("EME-213", "Matsushita Communication", "Industrial Co., Ltd.", "Made in Japan"),
        (218, 208, 168),
        (74, 66, 52),
        1.5,
        14,
    )
    pics["ledname"] = words(26, 3.4, ("DFUP0466ZAUc",), (74, 128, 74), (222, 226, 190), 1.9, 12, "reg")
    at_ = art.Atlas(3072, 1760, bg=(40, 40, 42, 255), pad=4)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at_.add(art.Image.new("RGB", (16, 16), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at_.add(im), im.width / im.height)
    print("[hq] fsa1gt inside atlas used to", at_.y + at_.shelf, "of", at_.im.height)
    at_.im.convert("RGB").save(f"{a}/fsa1gt_inside.png")
    return {"in_uv": uv, "in": rects}
