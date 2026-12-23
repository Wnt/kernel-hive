"""Printed matter for the inside of the AlphaServer ES40: circuit boards, chip tops, contacts, labels, in one opaque
atlas `es40_inside.png`. Boards are drawn from es40_layout.py: chequered copper, tracks, pads under every pin.
Labels are set anew; serial numbers of single machines are left out (their bar codes are plain stripes)."""

import math
import random

import art
from bits import PATCHES

from machines import es40_layout as lay
from machines.ibm5160_open_art import mix, pack, ribbon, words

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (206, 212, 200)
# mask between the copper, copper under the mask, pixels a millimetre
KEEP = {"cpu": 0.72, "mmb": 0.72, "system": 0.77, "plane": 0.6, "cage": 0.5, "cpu_b": 0.6, "mmb_b": 0.6, "system_b": 0.6, "plane_b": 0.6}  # fmt: skip
LOOK = {"mmb": ((16, 44, 35), (40, 124, 82), 6.0), "cpu": ((15, 34, 26), (74, 140, 72), 6.0),
        "system": ((28, 46, 29), (96, 106, 48), 4.0), "plane": ((17, 60, 46), (42, 108, 80), 4.0)}  # fmt: skip
COLOURS = {
    **PATCHES, "tant": (226, 158, 42), "redcap": (222, 66, 34), "ceramic": (176, 158, 130), "tin": (206, 206, 200), "ivory": (222, 212, 180),
    "lever": (62, 64, 70), "zinc": (133, 138, 135), "zincdark": (94, 98, 96), "alu": (190, 192, 193), "aludark": (150, 152, 152),
    "pcbg": (24, 104, 70), "baffle": (30, 30, 32), "blade": (36, 36, 39), "pci": (200, 188, 150), "clear": (188, 200, 190), "sinkblack": (34, 34, 42),
    "label": (236, 234, 224), "yellow": (232, 214, 60), "led": (150, 214, 60), "drivemetal": (150, 152, 152), "conngrey": (166, 168, 166),
    "orange": (206, 72, 34), "bgabody": (92, 86, 76), "lid": (188, 176, 156), "guard": (186, 188, 188),
    # plain colours of the closed model, folded into this atlas to save draws
    "dark": (23, 24, 26), "black": (34, 35, 38), "void": (10, 10, 11), "green": (47, 122, 60), "amber": (138, 101, 38), "lampoff": (59, 60, 64),
    "edge": (40, 35, 30), "ocpdark": (56, 60, 73), "shade": (70, 85, 100), "latch": (124, 44, 43), "teal": (47, 165, 138),
}  # fmt: skip


def bare(b, back, k):
    """Laminate with its chequered copper and tracks."""
    base, copper, _ = LOOK[b.name]
    if back:
        base = mix(base, (20, 70, 48), 0.5)
    w, h = round(b.w * k), round(b.h * k)
    im = Image.new("RGB", (w, h), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    p = 1.55 * k
    open_ = [(q[1], q[2], q[3] / 2 + 2, q[4] / 2 + 2) for q in b.parts if q[0] not in ("cap", "red") and not back]
    for j in range(int(h / p) + 1):
        for i in range(int(w / p) + 1):
            if (i + j) % 2:
                continue
            x, y = i * p, j * p
            u, v = x / k, b.h - y / k
            if any(abs(u - a) < q and abs(v - c) < r for a, c, q, r in open_):
                continue
            n = math.sin(u * 0.07 + len(b.name)) + math.sin(v * 0.11 + u * 0.03)
            if b.name == "cpu" and not back and n < 0.1:
                continue
            d.rectangle((x, y, x + p * 0.86, y + p * 0.72), fill=mix(base, copper, rng.uniform(0.62, 0.95)))
    track = mix(base, copper, 0.75)
    ends = [(q[1], q[2]) for q in b.parts if q[0] not in ("cap", "red", "tant")] or [(b.w / 2, b.h / 2)]
    for _ in range(int(b.w * b.h / 420)):  # bundles that leave the chips along, slanted, across
        x, y = rng.choice(ends)
        x += rng.uniform(-9, 9)
        dx, dy = rng.uniform(-60, 60), rng.uniform(-34, 34)
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        for i in range(rng.choice((2, 4, 6, 9))):
            o = i * 0.9
            pts = [(x, y + o), (x + dx - sx * c, y + o), (x + dx, y + o + sy * c), (x + dx, y + dy + sy * 6)]
            d.line([(u * k, (b.h - v) * k) for u, v in pts], fill=track, width=max(1, round(0.24 * k)))
    for _ in range(int(b.w * b.h / 38)):
        x, y = rng.uniform(2, b.w - 2) * k, rng.uniform(2, b.h - 8) * k
        r = 0.3 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(((150, 134, 92), (120, 128, 104), (84, 100, 80))))
    return im, d


def pads(d, k, h, q):
    """Leads or solder balls' rim of one part, bright on the board around its body."""
    kind, a, c, w, dd, _, turn, _ = q
    tin, leg = (186, 188, 180), 1.4
    box = lambda x0, y0, x1, y1, f: d.rectangle((x0 * k, (h - y1) * k, x1 * k, (h - y0) * k), fill=f)  # noqa: E731
    if kind in ("cap", "red", "tant"):
        s = 0.7
        if turn:
            box(a - w / 2 + 0.2, c - dd / 2 - s, a + w / 2 - 0.2, c + dd / 2 + s, tin)
        else:
            box(a - w / 2 - s, c - dd / 2 + 0.2, a + w / 2 + s, c + dd / 2 - 0.2, tin)
        return
    if kind in ("bga", "sram", "lid"):
        box(a - w / 2 - 1.4, c - dd / 2 - 1.4, a + w / 2 + 1.4, c + dd / 2 + 1.4, (28, 92, 58))
        return
    if kind in ("plug", "jumper", "reg"):
        box(
            a - w / 2 - 1,
            c - dd / 2 - 1,
            a + w / 2 + 1,
            c + dd / 2 + 1,
            (150, 152, 146) if kind == "reg" else (20, 60, 42),
        )
        return
    pitch = {"tssop": 0.55, "qfp": 0.65}.get(kind, 1.27)
    for side in range(4):
        along, across = (w, dd) if side % 2 == 0 else (dd, w)
        if kind != "qfp" and kind != "plcc" and (side % 2 == 1) != bool(turn):
            continue
        n = int(along / pitch)
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            r0, r1 = across / 2, across / 2 + leg
            x0, x1, y0, y1 = t - pitch * 0.27, t + pitch * 0.27, r0, r1
            if side == 0:
                box(a + x0, c + y0, a + x1, c + y1, tin)
            elif side == 2:
                box(a + x0, c - y1, a + x1, c - y0, tin)
            elif side == 1:
                box(a + y0, c + x0, a + y1, c + x1, tin)
            else:
                box(a - y1, c + x0, a - y0, c + x1, tin)


def low(d, k, h, q):
    """Resistors and networks, too low to be more than a picture."""
    kind, a, c, w, dd, turn = q
    r = ((a - w / 2) * k, (h - c - dd / 2) * k, (a + w / 2) * k, (h - c + dd / 2) * k)
    if kind == "dots":
        d.ellipse(r, fill=(192, 196, 188))
        return
    d.rectangle(r, fill=(190, 192, 186))
    x0, y0, x1, y1 = r
    if kind == "rn":
        d.rectangle((x0, y0 + (y1 - y0) * 0.24, x1, y1 - (y1 - y0) * 0.24), fill=(38, 38, 40))
        for i in range(1, 4):
            x = x0 + (x1 - x0) * i / 4
            for y in (y0, y1):
                d.line(
                    (x, y - (y1 - y0) * 0.2, x, y + (y1 - y0) * 0.2), fill=(24, 60, 44), width=max(1, round(0.25 * k))
                )
    elif turn:
        d.rectangle((x0, y0 + (y1 - y0) * 0.22, x1, y1 - (y1 - y0) * 0.22), fill=(34, 34, 36))
    else:
        d.rectangle((x0 + (x1 - x0) * 0.22, y0, x1 - (x1 - x0) * 0.22, y1), fill=(34, 34, 36))


def fingers(d, k, h, groups, two=True):
    gold = (208, 172, 82)
    for a0, a1 in groups:
        n = round((a1 - a0) / 1.27)
        p = (a1 - a0) / n
        for i in range(n):
            x = a0 + p * (i + 0.5)
            d.rectangle(((x - 0.44) * k, (h - 4.3) * k, (x + 0.44) * k, (h - 0.5) * k), fill=gold)
            if two:
                d.rectangle(
                    ((x - 0.7) * k, (h - 8.9) * k, (x + 0.18) * k, (h - 5.0) * k), fill=mix(gold, (150, 116, 50), 0.25)
                )


def sticker(d, im, k, h, a, c, w, dd, s="", bars=True):
    """Yellow label, upside down on the real boards: a bar code of plain stripes, with a word if it is no serial number."""
    d.rectangle(((a - w / 2) * k, (h - c - dd / 2) * k, (a + w / 2) * k, (h - c + dd / 2) * k), fill=(230, 214, 66))
    if bars:
        x, rng = a - w / 2 + 3, random.Random(s + str(a))
        while x < a + w / 2 - 3:
            t = rng.choice((0.3, 0.5))
            d.rectangle((x * k, (h - c) * k, (x + t) * k, (h - c + dd * 0.36) * k), fill=(40, 38, 24))
            x += t + rng.choice((0.35, 0.6))
    if s:
        words(im, k, h, a, c + dd * 0.24, s, dd * 0.27, (40, 38, 24), 180)


def board(b, back=False):
    k = LOOK[b.name][2] * (0.5 if back else 1.0)
    im, d = bare(b, back, k)
    groups = {"mmb": lay.MMB_FINGERS, "cpu": lay.CPU_FINGERS}.get(b.name)
    if back:
        for q in b.parts:  # solder side: capacitors under the big chips, plated holes under the sockets
            if q[0] in ("bga", "sram", "tssop"):
                for i in range(3):
                    for j in range(2):
                        low(d, k, b.h, ("rn", q[1] + 7 * (i - 1), q[2] + 7 * (j - 0.5), 3.6, 2.0, 0))
    else:
        for q in b.parts:
            pads(d, k, b.h, q)
        for q in b.prints:
            low(d, k, b.h, q)
    pins = []
    if b.name == "mmb":
        pins = [(lay.SOCKET_A, z, lay.SOCKET_L - 14, 2) for z in lay.SOCKETS]
    elif b.name == "system":
        pins = [
            (b.mm(x, y)[0], b.mm(x, y)[1], lay.SLOT_L - 6, 3)
            for x, ys in ((425, lay.MMB_SLOTS), (866, lay.CPU_SLOTS))
            for y in ys.values()
        ]
    elif b.name == "plane":
        pins = [(lay.PCI_A, z - lay.PLANE_Z, lay.PCI_L - 4, 3) for z in lay.SLOT_Z]
    if back:
        for a, c, ln, n in pins:
            for i in range(int(ln / 1.27)):
                for j in range(n):
                    x, y, r = (a - ln / 2 + 1.27 * i) * k, (b.h - c - (j - (n - 1) / 2) * 1.9) * k, 0.42 * k
                    d.ellipse((x - r, y - r, x + r, y + r), fill=(190, 194, 186))
    if groups:
        d.rectangle((0 if b.name == "mmb" else 80 * k, (b.h - 9.6) * k, b.w * k, b.h * k), fill=LOOK[b.name][0])
        if b.name == "cpu" and not back:
            fingers(d, k, b.h, ((79.9, 81.2),), False)
        fingers(d, k, b.h, groups)
    for a, c, r in b.holes:
        for q, f in ((r + 1.0, (150, 146, 112)), (r, (14, 16, 15))):
            d.ellipse(((a - q) * k, (b.h - c - q) * k, (a + q) * k, (b.h - c + q) * k), fill=f)
    if not back:
        marks(b, im, d, k)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def marks(b, im, d, k):
    say = lambda a, c, s, mm, turn=0: words(im, k, b.h, a, c, s, mm, SILK, turn)  # noqa: E731
    if b.name == "mmb":
        for i, z in enumerate(lay.SOCKETS):
            say(12.4, z, f"J{i + 1}", 2.6)
        for i, x in enumerate((336, 587, 835, 1085)):
            say(x * 0.13, 30.4, f"E{i + 1}", 1.7)
        for s, a, c in (("A1", 20.3, 6.4), ("P1", 20.3, 1.9), ("A130", 189.6, 6.4), ("P130", 189.6, 1.9)):
            say(a, c, s, 1.3, 90)
        for a, c, w, dd, s in (
            (69, 141.6, 32, 7, ""),
            (104.6, 142.2, 18, 6.4, ""),
            (136, 141.2, 34, 7.4, "54-25582-01"),
        ):
            sticker(d, im, k, b.h, a, c, w, dd, s)
    elif b.name == "cpu":
        say(248, 140, "COMPAQ", 2.2, 90)
        d.rectangle((1 * k, 1.5 * k, 26 * k, 6.5 * k), fill=(230, 229, 220))
        d.rectangle((40 * k, 1.4 * k, 60 * k, 7.4 * k), fill=(230, 229, 220))
        t = art.text("CE", "Nimbus Sans", 5 * k, (30, 30, 32), 1)
        im.paste(t, (round(30 * k), round(1.5 * k)), t)
        for x, y in ((1540, 830), (1557, 846)):
            d.rectangle((x * 0.16 * k, y * 0.16 * k, (x * 0.16 + 2.6) * k, (y * 0.16 + 2.6) * k), fill=(224, 226, 220))
    elif b.name == "system":
        for n, x, ys in (("MMB", 425, lay.MMB_SLOTS), ("CPU", 866, lay.CPU_SLOTS)):
            for i, y in ys.items():
                a, c = b.mm(x, y)
                say(a, c + 11.6, f"{n}{i}", 2.6)
                for j in range(int((lay.SLOT_L - 8) / 1.27)):  # the connectors' soldered tails
                    u = a - lay.SLOT_L / 2 + 4 + 1.27 * j
                    for e in (-7.0, 7.0):
                        d.rectangle(
                            ((u - 0.4) * k, (b.h - c - e - 1.5) * k, (u + 0.2) * k, (b.h - c - e + 1.5) * k),
                            fill=(196, 198, 190),
                        )
        for x, y, r, f in (
            (800, 1510, 9, (224, 200, 40)),
            (900, 1390, 6, (232, 232, 226)),
            (960, 1392, 6, (232, 232, 226)),
            (880, 1270, 5, (232, 232, 226)),
        ):
            a, c = b.mm(x, y)
            d.ellipse(((a - r) * k, (b.h - c - r) * k, (a + r) * k, (b.h - c + r) * k), fill=f)
    else:
        for i, z in enumerate(lay.SLOT_Z):
            say(lay.PCI_A - 71, z - lay.PLANE_Z, str(i + 1), 2.8)
        sticker(d, im, k, b.h, 118, 14, 40, 9)
        for x, y in ((130, 96), (142, 90), (136, 80)):
            d.ellipse(((x - 4) * k, (b.h - y - 4) * k, (x + 4) * k, (b.h - y + 4) * k), fill=(232, 234, 228))


# --- tops, connectors, modules ---------------------------------------------------------------------


def chip(w, h, col, k=9, dot=True, edge=0.0):
    im = Image.new("RGB", (round(w * k), round(h * k)), col)
    d = ImageDraw.Draw(im)
    if edge:
        d.rectangle((0, 0, im.width - 1, im.height - 1), outline=mix(col, (0, 0, 0), 0.35), width=round(edge * k))
    if dot:
        d.ellipse((1.0 * k, h * k - 1.9 * k, 1.9 * k, h * k - 1.0 * k), fill=mix(col, (0, 0, 0), 0.4))
    return im


def said(im, rows, ink, mm, k=9):
    for i, s in enumerate(rows):
        t = art.text(s, "Nimbus Sans", mm * k * 1.37, ink, 1)
        y = im.height / 2 + (i - (len(rows) - 1) / 2) * mm * 1.5 * k
        im.paste(t, (round(im.width / 2 - t.width / 2), round(y - t.height / 2)), t)
    return im


def cap(col, ends):
    im = Image.new("RGB", (36, 22), ends)
    ImageDraw.Draw(im).rectangle((8, 0, 27, 22), fill=col)
    return im


def tant():
    im = Image.new("RGB", (64, 70), (228, 160, 44))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 59, 14), fill=(196, 96, 40))
    return said(im, ("337A",), (180, 118, 30), 1.6)


def slot(ln, wd, col, groove, gaps, k=5, pin=(150, 124, 72)):
    """Top of an edge connector: groove, contacts each side of it, bridges at the gaps (fractions of the length)."""
    im = Image.new("RGB", (round(ln * k), round(wd * k)), col)
    d, h = ImageDraw.Draw(im), wd * k
    d.rectangle((2.5 * k, h * 0.39, im.width - 2.5 * k, h * 0.61), fill=groove)
    x = 3.0
    while x < ln - 3:
        for s in (0.16, 0.66):
            d.rectangle((x * k, h * s, (x + 0.6) * k, h * (s + 0.18)), fill=pin)
        x += 1.27
    for g in gaps:
        d.rectangle(((g * ln - 1.4) * k, 0, (g * ln + 1.4) * k, h), fill=col)
    return im


def dimm(w=153.7, h=34.9, k=6):
    """200-pin DIMM: four and five memory chips, clock and register chips between them."""
    b = lay.Board("mmb", w, h, 1.0)
    for x in DIMM_CHIPS:
        b.put("tssop", [(x, 14.5)], 21.6, 9.6, 1.1, 1)
    b.put("qfp", [(74, 8.6)], 9, 9, 1.4)
    b.put("tssop", [(74, 22)], 11, 5.4, 1.1, 1)
    im, d = bare(b, False, k)
    for q in b.parts:
        pads(d, k, h, q)
    for x in range(12, 150, 8):
        low(d, k, h, ("res", x, 5.2, 2.0, 1.0, 0))
        low(d, k, h, ("res", x + 3.4, 5.2, 2.0, 1.0, 0))
        low(d, k, h, ("res", x, h - 1.6, 2.0, 1.0, 0))
    d.rectangle((0, (h - 3.6) * k, w * k, h * k), fill=LOOK["mmb"][0])
    for i in range(100):
        x = (7 + i * 1.27 + (6 if i > 24 else 0) + (6 if i > 74 else 0)) * k
        d.rectangle((x, (h - 3.2) * k, x + 0.9 * k, (h - 0.3) * k), fill=(208, 172, 82))
    return im


DIMM_CHIPS = (10, 24, 38, 52, 92, 105.5, 119, 132.5, 146)


def cage_board():
    """Backplane of the disk cage; the one blurred frame of it shows only that it is green and full of small parts."""
    b = lay.cage_board()
    im, d = bare(b, False, 4)
    for q in b.parts:
        pads(d, 4, b.h, q)
    for q in b.prints:
        low(d, 4, b.h, q)
    return im


def perforated(w=56, h=42, k=7, pitch=4.0, r=1.55):
    im = Image.new("RGB", (w * k, h * k), COLOURS["zinc"])
    d, y, odd = ImageDraw.Draw(im), pitch / 2, 0
    while y < h:
        x = pitch / 2 + odd * pitch / 2
        while x < w:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(36, 37, 38))
            x += pitch
        y, odd = y + pitch * 0.87, 1 - odd
    return im


def mesh(w=40, h=40, k=8, p=5.0):
    """Zinc sheet with square holes, between the PCI cards and the fans."""
    im = Image.new("RGB", (w * k, h * k), COLOURS["zinc"])
    d = ImageDraw.Draw(im)
    for i in range(int(w / p)):
        for j in range(int(h / p)):
            d.rectangle(
                ((i * p + 0.7) * k, (j * p + 0.7) * k, (i * p + p - 0.7) * k, (j * p + p - 0.7) * k), fill=(34, 35, 36)
            )
    return im


def slots_side(w=120, h=50, k=4):
    """Side of a power supply: rows of short vent slots in bare zinc."""
    im = Image.new("RGB", (w * k, h * k), COLOURS["zinc"])
    d = ImageDraw.Draw(im)
    for j in range(7):
        for i in range(6):
            x, y = 6 + i * 19, 5 + j * 6.4
            d.rounded_rectangle((x * k, y * k, (x + 13) * k, (y + 2.4) * k), 4, fill=(40, 41, 42))
    return im


def fan_green(k=8):
    im = Image.new("RGB", (40 * k, 40 * k), (36, 36, 39))
    d = ImageDraw.Draw(im)
    d.ellipse((k, k, 39 * k, 39 * k), fill=(34, 132, 78))
    d.chord((k, k, 39 * k, 39 * k), 20, 160, fill=(226, 230, 224))
    for i in range(3):
        d.rectangle(((10 + 2 * i) * k, (12 + 4 * i) * k, (30 - 2 * i) * k, (13.4 + 4 * i) * k), fill=(214, 232, 220))
    return im


def fan_label(k=8):
    im = Image.new("RGB", (40 * k, 40 * k), (36, 36, 39))
    d = ImageDraw.Draw(im)
    d.ellipse((2 * k, 2 * k, 38 * k, 38 * k), fill=(58, 58, 62))
    d.ellipse((17 * k, 17 * k, 23 * k, 23 * k), fill=(60, 60, 64))
    for i, y in enumerate((9, 13, 27, 31)):
        d.rectangle(((12 + i) * k, y * k, (28 - i) * k, (y + 1) * k), fill=(90, 90, 94))
    return im


def artwork(a):
    pics = {}
    for n, b in lay.boards().items():
        pics[n], pics[n + "_b"] = board(b), board(b, True)
    grey = (150, 151, 150)
    pics |= {
        "sram": said(chip(14, 18.6, (176, 166, 146), edge=0.25), ("IBM", "SRAM"), (92, 84, 72), 1.6), "bga": chip(16, 16, (96, 90, 80), edge=0.4), "lid": chip(37, 37, (190, 178, 158), 5, False, 0.5), "mesh": mesh(), "cage": cage_board(),
        "qfp": chip(10, 10, (40, 40, 43)), "tssop": chip(12.6, 6.2, (52, 50, 50)), "so": chip(8.8, 4.2, (54, 48, 48)),
        "srom": said(chip(8.4, 8.4, (232, 222, 150), dot=False), ("SROM", "21264"), (70, 64, 40), 1.5),
        "cap": cap((178, 160, 130), (212, 212, 206)), "red": cap((224, 68, 36), (208, 206, 200)), "tant": tant(),
        "edge": slot(lay.SLOT_L, 11, (28, 28, 31), (6, 6, 7), (0.02, 0.44)), "pci": slot(lay.PCI_L, 9, (200, 188, 150), (46, 40, 30), (0.36, 0.5)),
        "sock": slot(lay.SOCKET_L - 8, 7.6, (32, 33, 40), (6, 6, 8), (0.21, 0.79), pin=(92, 78, 52)), "dimm": dimm(), "perf2": perforated(), "vents": slots_side(), "fan": fan_label(), "fangreen": fan_green(), "ribbon": ribbon(16),
        "sdram": said(chip(21.6, 9.6, (42, 42, 45)), ("SDRAM",), grey, 1.7), "ap": said(chip(60, 30, (206, 208, 208), 5, False), ("DC-DC",), (90, 92, 94), 3, 5),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    # the chequered copper weighs most of the file: drawn sharp, then kept only as large as a close look needs
    for n, f in KEEP.items():
        pics[n] = pics[n].resize((round(pics[n].width * f), round(pics[n].height * f)), Image.LANCZOS)
    w, h = 2800, 4600
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/es40_inside.png")
    print("[hq] es40_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
