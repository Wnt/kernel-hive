"""Artwork for the inside of the SV-328: both sides of the main board, the back of the keyboard, and an atlas with chip faces, sleeves
and labels. All drawn from sv328_layout.py and the coordinates of sv328_copper.py; no photo is used."""

import math
import random

import art
import bits
from machines import sv328_copper as cu
from machines import sv328_layout as lay
from machines.zx81_art import face
from machines.zx81_inart import Sheet

SILK, PPM = (226, 234, 224), 11.0
MASK, TRACK = (10, 80, 57), (32, 128, 87)
UNDER_MASK, UNDER_TRACK = (12, 88, 60), (42, 138, 94)
TIN, TIN_HI, HOLE = (150, 154, 146), (208, 211, 204), (24, 40, 32)
GOLD = (176, 142, 84)
COLOURS = {
    **bits.PATCHES, "disc": (188, 104, 50), "green": (22, 92, 60), "choke": (44, 128, 206), "core": (52, 54, 60), "navy": (36, 38, 74), "resistor": (206, 172, 128), "pcbedge": (150, 164, 116),
    "coil": (172, 174, 164), "ferrite": (206, 160, 128), "crystalgrey": (156, 158, 156), "yellow": (226, 206, 36), "goldpin": (198, 160, 84), "steel": (182, 184, 180), "tinplate": (186, 184, 178),
    "white": (226, 226, 220), "glue": (166, 172, 112), "alu": (176, 174, 162), "sink": (40, 48, 52), "zinc": (126, 130, 128), "lacquer": (196, 34, 22), "darkred": (112, 18, 18), "tape": (24, 24, 27),
    "kbframe": (30, 31, 33), "stem": (196, 204, 192), "film": (206, 210, 210), "spring": (44, 58, 58), "phenol": (132, 72, 40), "void": (9, 9, 9), "contact": (190, 160, 92), "switchtin": (196, 192, 174), "redtape": (196, 62, 66),
    "steelgrey": (84, 88, 88), "kapton": (180, 148, 40),
}  # fmt: skip
BANDS = {"k": (28, 24, 22), "n": (112, 60, 32), "r": (192, 40, 34), "o": (218, 98, 34), "y": (224, 188, 40), "g": (52, 122, 60), "b": (112, 62, 34), "v": (116, 62, 140),
         "w": (226, 224, 214), "d": (178, 140, 66)}  # fmt: skip


def chip_pads(u, v, pins, wide, lying):
    n, half = pins // 2, 76.2 if wide else 38.1
    out = []
    for s in (-1, 1):
        for i in range(n):
            t = (i - (n - 1) / 2) * 25.4
            out.append((u + t, v + s * half) if lying else (u + s * half, v + t))
    return out


def pads():
    """Holes with a component's lead in them: they are filled with solder."""
    out = [p for c in lay.CHIPS for p in chip_pads(*c[2:7])]
    for table in (lay.AXIAL, lay.STANDING, lay.DISCS, lay.SMALL_DISCS, lay.GREEN, lay.DIODES):
        out += [p for q in table for p in (q[:2], q[2:4])]
    out += [*lay.SLOT_PINS, *lay.HEADER, *lay.JOY_PINS, *lay.SWITCH_LUGS]
    return out + [p for q in lay.LYING for p in q[5:7]]


def holes():
    return [tuple(map(int, t.split(","))) for t in cu.items("".join(cu.HOLES))]


def copper(s, areas, lines, mask, track):
    for t in cu.items("".join(areas)):
        p = cu.points(t[1:])
        if t[0] == "+" or not (
            1230 < sum(q[0] for q in p) / len(p) < 1900 and min(q[1] for q in p) > 1610
        ):  # there: lettering, drawn below
            s.poly(p, track if t[0] == "+" else mask)
    edge = tuple(round(c * 0.86) for c in mask)
    todo = [(int(w), cu.points(p)) for w, p in (t.split(":") for t in cu.items("".join(lines)))]
    for w, p in todo:
        s.line(p, max(w, 4) + 5, edge)
    for w, p in todo:
        s.line(p, max(w, 4), track)


def solder(s, seed):
    """Every hole: a tinned ring; the ones without a lead stay open."""
    full = {(round(u / 9), round(v / 9)) for u, v in pads()}
    near = {(a + i, b + j) for a, b in full for i in (-1, 0, 1) for j in (-1, 0, 1)}
    q = random.Random(seed)
    for u, v in holes():
        lead = (round(u / 9), round(v / 9)) in near
        s.dot(u, v, 8.6 if lead else 6.4, TIN)
        if lead:
            s.dot(u - 1.2, v - 1.4, 5.2, TIN_HI)
            s.dot(u + 1.0, v + 1.0, 2.2, (120, 122, 116))
        else:
            s.dot(u, v, 3.0, HOLE)
            if q.random() < 0.5:
                s.dot(u - 3.4, v - 3.4, 1.4, TIN_HI)


def bare(s, polys, base, seed):
    """Copper without solder resist, mottled."""
    q = random.Random(seed)
    for p in polys:
        s.poly(p, base)
        us, vs = [a[0] for a in p], [a[1] for a in p]
        for _ in range(round((max(us) - min(us)) * (max(vs) - min(vs)) / 90)):
            u, v = q.uniform(min(us) + 6, max(us) - 6), q.uniform(min(vs) + 6, max(vs) - 6)
            c = round(q.uniform(-13, 11))
            r = q.uniform(2, 6)
            s.dot(u, v, r, tuple(max(0, min(255, b + c)) for b in base))


def fingers(s, under):
    for i, u in enumerate(lay.FINGERS):
        s.box(u - 7.6, 0, u + 7.6, 126, GOLD if i % 7 else (164, 132, 78))
        s.line([(u - 3, 8), (u - 3, 70)], 1.4, (204, 172, 112))
    if under:
        for u in lay.TAPE_FINGERS:
            s.box(u - 11, 0, u + 11, 100, GOLD)


def frame(s, u0, v0, u1, v1, w=3.4):
    s.box(u0, v0, u1, v1, None, SILK, w)


def capsule(s, u0, v0, u1, v1, r=15):
    a, b, c, d = min(u0, u1) - r, min(v0, v1) - r, max(u0, u1) + r, max(v0, v1) + r
    s.d.rounded_rectangle([q * s.k for q in (a, b, c, d)], r * s.k, outline=SILK, width=round(3.2 * s.k))


def silk(s):
    for c in lay.CHIPS:
        u, v, pins, wide, lying = c[2:7]
        if c[0] in ("IC48", "IC49", "VDP"):
            continue
        a, b = pins / 4 * 25.4 + 12, 88 if wide else 52
        if lying:
            frame(s, u - a, v - b, u + a, v + b)
        else:
            frame(s, u - b, v - a, u + b, v + a)
            s.box(u - 12, v - a - 4, u + 12, v - a + 8, MASK)
            s.d.arc(
                [q * s.k for q in (u - 12, v - a - 11, u + 12, v - a + 12)], 0, 180, fill=SILK, width=round(3.2 * s.k)
            )
    for u0, v0, u1, v1, look in lay.AXIAL:
        for u, v in ((u0, v0), (u1, v1)):
            s.d.ellipse([q * s.k for q in (u - 12, v - 12, u + 12, v + 12)], outline=SILK, width=round(3 * s.k))
        if look == "diode" or u0 == u1 and 300 < v0:
            t = 8
            s.line([(u0 - t, v0 + 14), (u0 - t, v1 - 14)], 2.6, SILK)
            s.line([(u0 + t, v0 + 14), (u0 + t, v1 - 14)], 2.6, SILK)
    for q in lay.DISCS[:-3]:
        capsule(s, *q[:4])
    for d in lay.RAM_COLUMN:
        capsule(s, 273 + d, 1336, 327 + d, 1336)
        capsule(s, 271 + d, 1659, 326 + d, 1659)
    for u0, v0, u1, v1, _ in lay.GREEN:
        capsule(s, u0, v0, u1, v1)
    for u, v, dia, _, _ in lay.CANS[2:]:
        r = dia * 5 + 8
        s.d.ellipse([q * s.k for q in (u - r, v - r, u + r, v + r)], outline=SILK, width=round(3 * s.k))
    for u0, v0, u1, v1 in lay.DIODES:
        s.dot(u0, v0, 17, SILK)
        s.dot(u1, v1, 17, SILK)
    frame(s, 2890, 1540, 3520, 1612)
    frame(s, 3260, 660, 3410, 804)
    s.d.ellipse([q * s.k for q in (2985, 720, 3075, 810)], outline=SILK, width=round(3 * s.k))
    s.box(2600, 352, 2990, 374, tuple(round(c * 0.8) for c in MASK))


def main_top(path):
    s = Sheet(lay.W, lay.H, 2944 / lay.W, MASK)
    copper(s, cu.TOP_AREAS, cu.TOP_LINES, MASK, TRACK)
    for t, u, v, h in lay.COPPER_TEXT:
        s.word(u, v, t, h, tuple(round((a + 2 * b) / 3) for a, b in zip(MASK, TRACK, strict=True)), spread=1.0)
    bare(s, lay.BARE[:4] + lay.BARE[5:6] + lay.BARE[8:], (158, 152, 122), 3)
    bare(s, [lay.BARE[4], lay.BARE[6], lay.BARE[7]], (172, 138, 80), 5)
    silk(s)
    solder(s, 28)
    for u, v in (
        (275, 34),
        (3560, 1330),
        (150, 1235),
        (1560, 1790),
        (2320, 1802),
        (2785, 1802),
        (3330, 1802),
        (40, 1270),
        (38, 730),
    ):  # tinned test pads
        s.dot(u, v, 24, (168, 146, 100))
        s.dot(u, v, 7, HOLE)
    for u, v in lay.BOARD_SCREWS:
        s.dot(u, v, 40, (170, 166, 150))
    fingers(s, False)
    s.box(560, 0, 880, 90, TRACK)
    s.box(710, 0, 730, 122, (20, 30, 24))
    for u, v, r in lay.LACQUER:
        q = random.Random(u)
        s.dot(u, v, r * 0.72, COLOURS["lacquer"])
        for i in range(9):
            a = i * 0.7
            s.dot(u + r * 0.42 * math.cos(a), v + r * 0.5 * math.sin(a), r * q.uniform(0.3, 0.5), COLOURS["lacquer"])
    for t, u, v, h, turn in lay.SILK:
        s.word(u, v, t, h, SILK, turn, spread=0.8, kind="med")
    s.save(path)


def main_under(path):
    """In the frame of the upper side, so the lettering in the copper is mirrored."""
    s = Sheet(lay.W, lay.H, 1728 / lay.W, UNDER_MASK)
    copper(s, cu.UNDER_AREAS, cu.UNDER_LINES, UNDER_MASK, UNDER_TRACK)
    s.box(3562, 1500, 3672, 1700, UNDER_TRACK)
    solder(s, 82)
    for u, v in lay.BOARD_SCREWS:
        s.dot(u, v, 40, (164, 160, 146))
    for q in lay.BARE[:4] + lay.BARE[5:6]:  # corners and the middle of the front, bare for the flaps of the shield
        s.poly(q, (168, 152, 106))
    for u, v in lay.SINK_HOLES:
        s.dot(u, v, 62, (176, 142, 84))
        s.dot(u, v, 44, (22, 26, 24))
    for u, v in lay.SOLDER_SPOTS:
        s.dot(u, v, 34, TIN)
        s.dot(u - 8, v - 8, 16, TIN_HI)
    for q in lay.TAPES:
        s.poly(q, COLOURS["tape"])
    fingers(s, True)
    s.word(980, 172, "328-01 VERSION 1-0", 16, UNDER_TRACK, 0, True, 1.0)
    s.save(path)


def keyboard_back(path):
    """The keyboard's board as one sees it from below, its front edge down."""
    w, h = lay.KB_PX
    s = Sheet(w, h, 0.9, (6, 112, 92))
    q = random.Random(11)
    for _ in range(46):  # the tracks of its other side shine through
        y = 40 + q.randrange(26) * 26
        x = q.uniform(30, w - 500)
        s.line([(x, y), (x + q.uniform(200, 900), y)], 11, (3, 103, 84))
    s.box(8, 8, w - 8, h - 8, None, (3, 100, 82), 26)
    x0, x1, n = lay.RIBBON
    for p in lay.KB_TRACKS:
        s.line(p, 7.5, (4, 96, 78))
        s.line(p, 4.4, (92, 190, 140))
    for p in lay.KB_TRACKS:
        for x, y in p:
            if (y < 590 or x > 482) and ((x, y) in (p[0], p[-1]) or q.random() < 0.18):
                s.dot(x, y, 10.5, (104, 200, 140))
                s.dot(x, y, 4.6, (6, 92, 72))
    for i in range(n):
        x = x0 + 8 + (x1 - x0 - 16) * i / (n - 1)
        s.box(x - 4, 592, x + 4, 648, (196, 200, 196))
    for t, y, z in (("328-03", 570, 16), ("KEYBOARD", 600, 16), ("VERSION 11", 629, 12)):
        s.word(569, y, t, z, (112, 200, 150), spread=2.0, kind="reg")
    for x, y in ((230, 355), (1920, 355)):
        s.dot(x, y, 7, (8, 24, 20))
    s.save(path)


def chip_face(w, h, lines, wide):
    """Face of a chip, w x h mm with h along its pins; the lines read from the notch on."""
    k = PPM
    im = art.Image.new("RGB", (round(h * k), round(w * k)), COLOURS["chip"])
    d = art.ImageDraw.Draw(im)
    ink, r = (150, 152, 152), (1.5 if wide else 0.9) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(20, 20, 21))
    if wide:
        for x in (0.14, 0.86):
            q = 1.3 * k
            d.ellipse(
                (x * im.width - q, im.height / 2 - q, x * im.width + q, im.height / 2 + q),
                fill=(34, 33, 36),
                outline=(54, 53, 56),
            )
    size = {2: 1.5, 3: 1.2 if not wide else 1.9}.get(len(lines), 1.5)
    if wide and len(lines) == 2:
        size = 2.2
    for i, t in enumerate(lines):
        y = im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.55 * k
        d.text((im.width / 2, y), t, font=face("cond", size * k / 0.72), fill=ink, anchor="mm")
    return im.rotate(-90, expand=True)


def film():
    """The keyboard's lead: clear film with round wires, across the lead."""
    im = art.Image.new("RGB", (460, 24), (190, 198, 196))
    d = art.ImageDraw.Draw(im)
    n = lay.RIBBON[2]
    for i in range(n):
        x = (i + 0.5) * 460 / n
        d.rectangle((x - 6, 0, x + 6, 24), fill=(214, 219, 218))
        d.rectangle((x - 2, 0, x + 1, 24), fill=(244, 246, 246))
        d.rectangle((x + 3, 0, x + 5, 24), fill=(150, 156, 156))
    return im


def strip(look):
    if look == "diode":
        im = art.Image.new("RGB", (72, 14), (150, 66, 40))
        art.ImageDraw.Draw(im).rectangle((50, 0, 58, 14), fill=(24, 22, 24))
        return im
    im = art.Image.new("RGB", (72, 14), COLOURS["resistor"])
    d = art.ImageDraw.Draw(im)
    for c, x in zip(look, (12, 24, 36, 54), strict=True):
        d.rectangle((x, 0, x + 5, 14), fill=BANDS[c])
    return im


def sleeve(bg, ink, words, w=260, h=190, size=0.15):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, h * 0.04, w, h * 0.17), fill=tuple(min(255, round(c * 1.7)) for c in bg))
    for i, t in enumerate(words):
        d.text((w / 2, h * (0.4 + 0.15 * i)), t, font=face("bold", h * size), fill=ink, anchor="mm")
    return im


def label(w, h, lines, bg, ink, size, k=16, kind="cond"):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        y = im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.6 * k
        d.text((im.width / 2, y), t, font=face(kind, size * k / 0.72), fill=ink, anchor="mm")
    return im


def scratched(w, h, base, seed, n=420):
    """Tinplate or painted aluminium: fine marks all over."""
    im = art.Image.new("RGB", (w, h), base)
    d, q = art.ImageDraw.Draw(im), random.Random(seed)
    for _ in range(n):
        x, y, a, r = q.uniform(0, w), q.uniform(0, h), q.gauss(0, 0.5), q.uniform(3, 46)
        c = q.choice((-6, -4, -3, 3, 5, 9))
        d.line((x, y, x + r * math.sin(a), y + r * math.cos(a)), fill=tuple(b + c for b in base), width=1)
    return im


def bracket_top():
    """The bridge over the expansion connector: its zinc is worn off in blotches."""
    im = scratched(760, 100, (118, 122, 118), 5, 200)
    d, q = art.ImageDraw.Draw(im), random.Random(6)
    for _ in range(900):
        x, y = q.uniform(0, 760), q.gauss(50, 30)
        r, c = q.uniform(1, 7), q.uniform(126, 172)
        d.ellipse((x - r * 1.6, y - r, x + r * 1.6, y + r), fill=(round(c), round(c), round(c - 4)))
    return im


def artwork(a):
    main_top(f"{a}/sv328_board.png")
    main_under(f"{a}/sv328_under.png")
    keyboard_back(f"{a}/sv328_kbback.png")
    at = art.Atlas(2048, 1632, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    grey, dark = COLOURS["crystalgrey"], (50, 50, 52)
    pics = {
        "film": film(), "plate": scratched(760, 370, COLOURS["tinplate"], 12), "bridgetop": bracket_top(), "alu": scratched(150, 420, COLOURS["alu"], 9, 120), "sinkplate": scratched(620, 200, COLOURS["sink"], 4, 90),
        "l_big": sleeve(COLOURS["navy"], (208, 208, 216), ("2200µF", "25V"), 380, 380, 0.075), "l_navy": sleeve(COLOURS["navy"], (206, 206, 214), ("100µF", "16V")),
        "l_nichicon": sleeve(COLOURS["navy"], (206, 206, 214), ("nichicon", "470µF 35V"), 420, 420, 0.085), "l_black": sleeve((30, 30, 34), (190, 190, 190), ("10µF", "25V")),
        "xtal10": label(11.6, 8.8, ("KONY", "10.738", "MHz"), (196, 194, 180), dark, 1.5), "xtal443": label(10.4, 10.8, ("4.433618", "KDS"), grey, dark, 1.6), "xtal358": label(11.2, 9, ("3.579545", "MHz"), grey, dark, 1.7),
        "to3": label(14, 14, ("MC7805CK", "RQ8409"), (178, 180, 178), (92, 92, 88), 1.35), "l7812": label(10, 9, ("L7812CV", "SGS 84016"), COLOURS["transistor"], (170, 170, 168), 1.5),
        "qc": label(14, 9.6, ("Q.C.", "PASSED"), (34, 34, 35), (204, 204, 198), 2.0, 12, "bold"),
    }  # fmt: skip
    for c in lay.CHIPS:
        pics["f_" + "|".join(c[7])] = chip_face(13.2 if c[5] else 5.6, c[4] / 2 * 2.54 + 0.3, c[7], c[5])
    for look in {q[4] for q in lay.AXIAL}:
        pics["a_" + look] = strip(look)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/sv328_inside.png")
    return {"in_uv": uv, "in": rects}
