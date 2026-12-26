"""Printed matter for the inside of the BeBox: both boards, chip tops, connector faces, labels. One opaque atlas, `be_inside.png`.
Boards are drawn from bebox_layout.py: pads, tracks and the white print, with the wording legible in the photos.
Serial numbers, bar codes and date codes of single machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import bebox_art as be
from machines import bebox_layout as lay
from machines.ibm5160_open_art import mix, pack, tracks

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK, TIN, MASK, COPPER = (206, 214, 204), (188, 191, 186), (20, 80, 52), (44, 116, 76)
COLOURS = {
    **PATCHES, "zinc": (166, 171, 173), "zincdark": (120, 125, 128), "lid": (186, 188, 188), "cast": (150, 153, 155), "pcbg": (22, 84, 56), "ceramic": (112, 100, 142),
    "plccsock": (112, 86, 70), "simmsock": (196, 196, 184), "pci": (226, 214, 184), "isa": (44, 40, 38), "holder": (222, 222, 216), "nylon": (226, 224, 212), "conngrey": (150, 152, 152),
    "wred": (196, 32, 34), "wyellow": (232, 184, 24), "wblack": (24, 24, 26), "worange": (222, 98, 34), "wblue": (34, 96, 176), "wwhite": (220, 218, 210), "sleeve": (238, 196, 12),
    "plugred": (190, 44, 30), "ribbonedge": (178, 34, 44), "cone": (38, 36, 34), "magnet": (196, 186, 150), "riser": (84, 58, 44), "smdside": (170, 160, 142), "sink": (22, 22, 24),
    "blackhole": (6, 6, 7), "lead": (150, 153, 150),
}  # fmt: skip


def text(im, x, y, s, px, ink=SILK, turn=0, spec="Nimbus Sans", anchor="m"):
    t = art.text(s, spec, px, ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    dx = {"m": 0.5, "l": 0.0, "r": 1.0}[anchor]
    im.paste(t, (round(x - t.width * dx), round(y - t.height / 2)), t)


def bemark(im, x, y, size, turn, ink=SILK):
    """The outlined Be over its bar, `size` pixels wide, turned."""
    w, h = round(size * 1.1), round(size * 0.82)
    m = Image.new("L", (w * 2, h * 2), 0)
    d = ImageDraw.Draw(m)
    for p in be.M_LINES:
        q = [
            ((a - 1628) / 275 * size * 2 + w, (b - 714) / 275 * size * 2 + h)
            for a, b in (be.smooth(p) if len(p) > 4 else p)
        ]
        d.line([*q, q[0], q[1]], fill=255, width=max(3, round(size * 0.02)), joint="curve")
    m = m.resize((w, h), Image.LANCZOS).rotate(turn, expand=True)
    im.paste(ink, (round(x - m.width / 2), round(y - m.height / 2)), m)


def lead_pads():
    """Solder pads of all parts of the main board: (a, h, half width, half height), and points for the tracks."""
    pads, pins = [], []

    def run(a, h, w, d, nx, ny, out=0.6):
        for i in range(nx):
            x = a + (i - (nx - 1) / 2) * w * 0.9 / max(1, nx - 1)
            for s in (-1, 1):
                pads.append((x, h + s * (d / 2 + out), min(0.45, 0.3 * w / nx), 0.9))
                pins.append((x, h + s * (d / 2 + out + 0.8)))
        for i in range(ny):
            y = h + (i - (ny - 1) / 2) * d * 0.9 / max(1, ny - 1)
            for s in (-1, 1):
                pads.append((a + s * (w / 2 + out), y, 0.9, min(0.45, 0.3 * d / ny)))
                pins.append((a + s * (w / 2 + out + 0.8), y))

    for a, h in lay.CPUS:
        run(a, h, 32, 32, 60, 60, 1.0)
    for a, h, w, d, nx, ny, _ in lay.QFP.values():
        run(a, h, w, d, nx, ny)
    run(*lay.EMPTY, 9, 9, 5, 5)
    run(lay.BRIDGE[0], lay.BRIDGE[1], 21, 25, 16, 20)
    run(*lay.SCSI_CTRL, 14, 20, 20, 30)
    for a, h, w, d, n, up in lay.SOIC:
        run(a, h, w, d, n if up else 0, 0 if up else n)
    for a, h in lay.ISA:
        for i in range(49):
            for s in (-1, 1):
                pins.append((a - 64 + 2.54 * i, h + s * 2.5))
    for a, h in lay.PCI:
        for i in range(60):
            for s in (-1, 1):
                pins.append((a - 38 + 1.27 * i, h + s * 3.4))
    for a, h in lay.SIMM:
        pins += [(a - 46 + 1.27 * i * 2, h - 3.5) for i in range(36)]
    for a, h, n in lay.HEADERS.values():
        pins += [(a + s * 1.27, h + (i - (n / 2 - 1) / 2) * 2.54) for i in range(n // 2) for s in (-1, 1)]
    return pads, pins


def mainboard(back=False):
    k = 3.4 if back else 6.6
    w, h = lay.A1 - lay.A0, lay.H1 - lay.H0
    im = Image.new("RGB", (round(w * k), round(h * k)), MASK)
    d, rng = ImageDraw.Draw(im), random.Random(603 + back)
    X, Y = lambda a: (a - lay.A0) * k, lambda v: (lay.H1 - v) * k
    pads, pins = lead_pads()
    # ground areas seen as lighter fields
    for poly in ([(120, 258), (238, 258), (238, 205), (190, 205), (170, 235), (120, 235)], [(84, 8), (138, 8), (138, 18), (100, 18), (84, 28)], [(110, 58), (140, 58), (166, 46), (140, 46), (118, 50)],
                 [(-24, 90), (-14, 90), (-10, 78), (-10, 0), (-24, 0)], [(60, 95), (160, 95), (160, 88), (60, 88)]):  # fmt: skip
        d.polygon([(X(a), Y(v)) for a, v in poly], fill=mix(MASK, COPPER, 0.55))
    moved = [(a - lay.A0, v - lay.H0) for a, v in pins]
    tracks(d, rng, moved, w, h, k, MASK, COPPER, 1100)
    for a, v in lay.ISA[:-1]:  # the bus runs on from one connector to the next
        for i in range(49):
            x = X(a - 64 + 2.54 * i)
            d.line((x, Y(v), x, Y(v - 20.3)), fill=mix(MASK, COPPER, 0.6), width=max(1, round(0.3 * k)))
    for a, v in lay.PCI[:-1]:
        for i in range(60):
            x = X(a - 38 + 1.27 * i)
            d.line((x, Y(v), x, Y(v - 20.3)), fill=mix(MASK, COPPER, 0.5), width=max(1, round(0.25 * k)))
    for _ in range(1500):  # plated holes
        x, y = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k
        d.ellipse((x - 0.35 * k, y - 0.35 * k, x + 0.35 * k, y + 0.35 * k), fill=(120, 142, 126))
    if back:
        for a, v in pins:
            d.ellipse((X(a) - 0.7 * k, Y(v) - 0.7 * k, X(a) + 0.7 * k, Y(v) + 0.7 * k), fill=TIN)
    else:
        for a, v, x, y in pads:
            d.rectangle((X(a - x), Y(v + y), X(a + x), Y(v - y)), fill=TIN)
        for kind, _wa, _wh, places in lay.SMALL:
            for a, v in places:
                u, q = _wa / 2 + 0.45, _wh / 2 + 0.45
                d.rectangle(
                    (X(a - u), Y(v + q), X(a + u), Y(v - q)),
                    outline=mix(MASK, SILK, 0.8 if kind != "rp" else 0.3),
                    width=1,
                )
        silk(im, d, X, Y, k)
    for a, v in lay.HOLES:
        for r, c in ((3.6, mix(MASK, COPPER, 0.8) if back else (150, 156, 148)), (1.9, (12, 14, 14))):
            d.ellipse((X(a - r), Y(v + r), X(a + r), Y(v - r)), fill=c)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def silk(im, d, X, Y, k):
    line = lambda *p: d.line([(X(a), Y(v)) for a, v in p], fill=SILK, width=2)  # noqa: E731

    def box(a, v, w, h):
        a0, a1, v0, v1 = a - w / 2, a + w / 2, v - h / 2, v + h / 2
        line((a0, v0), (a1, v0), (a1, v1), (a0, v1), (a0, v0))

    put = lambda a, v, s, mm, turn=0, anchor="m": text(im, X(a), Y(v), s, mm * k * 1.37, SILK, turn, anchor=anchor)  # noqa: E731
    for a, v in lay.CPUS:
        box(a, v, 36, 36)
    for a, v, w, h, *_ in lay.QFP.values():
        box(a, v, w + 4, h + 4)
    for a, v in lay.ISA:
        box(a, v, 139, 10.6)
    for a, v in lay.SIMM:
        line((62, v - 5), (178, v - 5))
    for a, v in lay.FUSES:
        box(a, v, 12.4, 26)
        put(a, v - 15.0, "2.0 AMP", 1.2, 180)
    for (a, v), s in ((lay.QFP["u28"][:2], "IBF"), (lay.EMPTY, "MBF")):
        line(
            (a - 7.6, v - 7.6),
            (a + 7.6, v - 7.6),
            (a + 7.6, v + 5),
            (a + 5, v + 7.6),
            (a - 7.6, v + 7.6),
            (a - 7.6, v - 7.6),
        )
        put(a - 5.2, v - 6.2, s, 1.2)
    for a, v, _n in lay.HEADERS.values():
        box(a, v, 12.0, _n * 1.27 + 11)
    a, v = lay.BATTERY
    d.ellipse((X(a - 12), Y(v + 12), X(a + 12), Y(v - 12)), outline=SILK, width=2)
    put(-11.2, 18.1, "www.be.com", 2.9, -90)
    bemark(im, X(33.4), Y(17), 20 * k, -90)
    for i, s in enumerate(("", "(C) Copyright", "All Rights Reserved", "Be, Inc.", "Menlo Park, CA  USA")):
        put(23.2 - 2.9 * i, 17, s, 1.5, -90)
    for (a, v), s in zip(lay.CPUS, ("CPU 0", "CPU 1"), strict=True):
        put(a - 22.6, v + 11, s, 3.0, -90)
    put(236.0, -12, "Logic Analyzer Port", 1.6, -90)
    put(234.5, -58, "SPEAKER", 1.7, -90)
    for i, s in enumerate(
        (
            "WARNING:  For continued protection against",
            "fire hazard replace fuses with",
            "same type 2.0 AMP FAST BLOW only.",
            "5 x 20mm",
        )
    ):
        put(33.5 - 2.6 * i, 112 - 2 * (i > 0), s, 1.5, -90)
    put(47.0, 171, "P8", 3.6, -90)
    put(47.0, 146, "P9", 3.6, -90)
    for i, s in enumerate(("6/7", "4/5", "2/3", "0/1")):
        put(60.2, 112.5 + 20.1 * i, f"SIMM BANK {s}", 1.5, -90)
    put(49, 88.5, "Serial No", 1.7, 180)
    a, v = 175.3, 250.0
    box(a, v, 5.4, 10.4)
    for i in range(4):
        for s in (-1, 1):
            d.rectangle(
                (X(a + s * 1.27 - 0.4), Y(v + 4.2 - 2.54 * i), X(a + s * 1.27 + 0.4), Y(v + 3.4 - 2.54 * i)),
                outline=SILK,
            )
    for i in range(22):
        line((a + 3.0, v + 5 - 0.48 * i), (a + 4.6, v + 5.6 - 0.48 * i))
    line((a + 9.6, v - 5), (a + 9.6, v + 5), (a + 5.4, v + 5), (a + 5.4, v - 5))
    put(a + 7.4, v + 1, "J1", 1.3)
    for i, s in enumerate(("POWER LED", "DRIVE LED", "INTERRUPT", "RESET")):
        put(a + 11.3, v + 4.2 - 2.6 * i, s, 1.7, 0, "l")
    for i, (a, v) in enumerate(lay.DIODES):
        put(a, v + 7.6, f"D{7 - 2 * i}", 1.3, 90)
        put(a, v - 7.6, f"D{8 - 2 * i}", 1.3, 90)
    put(-2, 197, "SCSI", 2.2)
    put(120.5, 246, "IDE", 1.5, -90)
    put(135.0, 257.0, "SCSI", 1.5, 0)
    n = 1
    for kind, wa, wh, places in lay.SMALL:  # the small designators
        for a, v in places:
            s = ("RP" if kind == "rp" else "R" if kind == "res" else "C") + str(n)
            n += 1
            if wh > wa:
                put(a, v - wh / 2 - 1.7, s, 0.95, -90)
            elif len(places) < 30:
                put(a + wa / 2 + 1.7, v, s, 0.95)


def io_board(back=False):
    k = 3.4 if back else 7.0
    w, h = lay.IO
    im = Image.new("RGB", (round(w * k), round(h * k)), (14, 82, 50))
    d, rng = ImageDraw.Draw(im), random.Random(830 + back)
    mask, copper = (14, 82, 50), (36, 116, 76)
    pins, joints = [], io_joints()
    pins += [(u, v) for u, v, _ in joints]
    for u, v, bw, bh, n, _ in lay.IO_SOIC:
        pins += [(u + (i - (n - 1) / 2) * 1.27, v + s * (bh / 2 + 1.4)) for i in range(n) for s in (-1, 1)]
    tracks(d, rng, pins, w, h, k, mask, copper, 420)
    for _ in range(420):
        x, y = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k
        d.ellipse((x - 0.4 * k, y - 0.4 * k, x + 0.4 * k, y + 0.4 * k), fill=(140, 164, 146))
    for u, v, r in joints:
        d.ellipse(((u - r) * k, (h - v - r) * k, (u + r) * k, (h - v + r) * k), fill=(202, 204, 200))
    if back:
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    for u, v, bw, bh, n, _ in lay.IO_SOIC:
        for i in range(n):
            x = u + (i - (n - 1) / 2) * 1.27
            for s in (-1, 1):
                y = v + s * (bh / 2 + 0.9)
                d.rectangle(((x - 0.35) * k, (h - y - 0.9) * k, (x + 0.35) * k, (h - y + 0.9) * k), fill=TIN)
    c = 20
    for _kind, (u0, v0), (du, dv), n, wa, wh in lay.IO_ROWS:
        for i in range(n):
            u, v = u0 + du * i, v0 + dv * i
            d.rectangle(
                (
                    (u - wa / 2 - 0.4) * k,
                    (h - v - wh / 2 - 0.4) * k,
                    (u + wa / 2 + 0.4) * k,
                    (h - v + wh / 2 + 0.4) * k,
                ),
                outline=SILK,
            )
            c += 1
            if wh > wa:
                text(im, u * k, (h - v - wh / 2 - 2.0) * k, f"C{c}", 1.35 * k, SILK, 90)
    for s, u, v, mm in (
        ("MICROPHONE", 3.0, 80, 2.4),
        ("ASSY 830 0002 - 08", 3.0, 45, 2.3),
        ("CD", 3.4, 10, 1.9),
        ("AUDIO", 6.2, 10, 1.9),
        ("HEADPHONES", 50, 96, 1.7),
    ):
        text(im, u * k, (h - v) * k, s, mm * k * 1.37, SILK, 90)
    bemark(im, 71.5 * k, (h - 11.5) * k, 20 * k, 90)
    return im


def io_joints():
    """(u, v, radius) of every solder joint of the connectors on the other side."""
    out = []
    for x, z, n in lay.IO_JOINTS:
        u, v = x - lay.IO_AT[0], z - lay.IO_AT[2]
        half = (n + 1) // 2
        for r, m in ((1, half), (-1, n - half)):
            out += [(u + (i - (m - 1) / 2) * 2.77, v + r * 1.42, 0.85) for i in range(m)]
        s = {9: 12.5, 15: 16.6, 37: 31.7}[n]
        out += [(u - s, v, 2.3), (u + s, v, 2.3)]
    return out + [(u, v, 2.4) for u, v in lay.IO_LUGS]


# --- tops of the chips ----------------------------------------------------------------------------


def chip(w, h, rows, k=9, body=(40, 40, 42), ink=(150, 151, 150), turn=0, dot=True, rim=None):
    """Top of a chip seen from above, `rows` = (text, height in mm, x, y as parts of the size[, face])."""
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    if rim:
        d.rectangle((0, 0, im.width - 1, im.height - 1), outline=rim, width=max(2, k // 3))
    if dot:
        d.ellipse((1.2 * k, 1.2 * k, 2.6 * k, 2.6 * k), fill=mix(body, (0, 0, 0), 0.4))
    for s, mm, x, y, *spec in rows:
        text(im, x * im.width, y * im.height, s, mm * k * 1.37, ink, turn, *(spec or ["Nimbus Sans"]))
    return im


def altera(size, part, big):
    return chip(
        size,
        size,
        [("ALTERA", big, 0.66, 0.5, "Nimbus Sans:bold"), (part, 1.7, 0.36, 0.5)],
        ink=(150, 158, 178),
        turn=-90,
        body=(46, 46, 52),
    )


def socket(size_w, size_h, cw, ch, inner):
    """PLCC in its socket from above: brown rim, gap, two rows of contacts, the chip."""
    k = 9
    im = Image.new("RGB", (round(size_w * k), round(size_h * k)), COLOURS["plccsock"])
    d = ImageDraw.Draw(im)
    x0, y0 = (size_w - cw) / 2, (size_h - ch) / 2
    d.rectangle(((x0 - 1.1) * k, (y0 - 1.1) * k, (x0 + cw + 1.1) * k, (y0 + ch + 1.1) * k), fill=(26, 22, 21))
    for along, across in ((cw, 0), (ch, 1)):
        n = round((along - 3.5) / 1.27)
        for i in range(n):
            p = (size_h if across else size_w) / 2 + (i - (n - 1) / 2) * 1.27
            for edge in (y0 - 0.55, y0 + ch + 0.55) if not across else (x0 - 0.55, x0 + cw + 0.55):
                q = (
                    (p - 0.36, edge - 0.5, p + 0.36, edge + 0.5)
                    if not across
                    else (edge - 0.5, p - 0.36, edge + 0.5, p + 0.36)
                )
                d.rectangle([v * k for v in q], fill=(214, 212, 204))
    for sx, sy in ((x0 - 1, y0 - 1), (x0 + cw + 1, y0 + ch + 1), (x0 + cw + 1, y0 - 1)):
        d.ellipse(((sx - 1) * k, (sy - 1) * k, (sx + 1) * k, (sy + 1) * k), fill=(20, 17, 16))
    im.paste(inner.resize((round(cw * k), round(ch * k)), Image.LANCZOS), (round(x0 * k), round(y0 * k)))
    return im


def cream(w, h, rows):
    k = 9
    im = Image.new("RGB", (round(w * k), round(h * k)), (44, 44, 48))
    d = ImageDraw.Draw(im)
    d.rectangle((0.12 * im.width, 0.1 * im.height, 0.88 * im.width, 0.9 * im.height), fill=(226, 214, 168))
    for i, s in enumerate(rows):
        text(im, im.width * (0.64 - 0.17 * i), im.height / 2, s, 0.1 * im.width * 1.3, (50, 46, 40), -90)
    return im


def pciset():
    im = chip(
        28,
        28,
        [("PCIset", 1.9, 0.5, 0.48), ("S82378ZB", 1.9, 0.5, 0.57), ("(C) '92", 1.7, 0.5, 0.8)],
        ink=(170, 172, 172),
    )
    text(im, im.width * 0.5, im.height * 0.29, "intel", 4.4 * 9 * 1.37, (184, 186, 186), spec="Nimbus Sans:bold")
    d = ImageDraw.Draw(im)
    d.rectangle((im.width * 0.2, im.height * 0.72, im.width * 0.235, im.height * 0.85), fill=(170, 172, 172))
    return im


def bridge():
    k = 9
    im = Image.new("RGB", (21 * k, 25 * k), COLOURS["ceramic"])
    d = ImageDraw.Draw(im)
    text(im, 4.2 * k, 11 * k, "MOTOROLA", 1.6 * k * 1.37, (168, 160, 190), -90)
    text(im, 9.5 * k, 3.2 * k, "MPC105", 1.5 * k * 1.37, (168, 160, 190))
    for x, y in ((4, 20), (17, 6), (17, 19)):
        d.ellipse(((x - 0.6) * k, (y - 0.6) * k, (x + 0.6) * k, (y + 0.6) * k), fill=(150, 140, 176))
    d.rounded_rectangle((6.3 * k, 8.4 * k, 14.7 * k, 16.8 * k), 6, fill=(38, 104, 172))
    return im


def pga():
    k, n = 11, 17
    s = 45.0
    im = Image.new("RGB", (round(s * k), round(s * k)), (58, 52, 50))
    d = ImageDraw.Draw(im)
    for i in range(n):
        for j in range(n):
            if 3 <= i < n - 3 and 3 <= j < n - 3:
                continue
            x, y = (s / 2 + (i - 8) * 2.54) * k, (s / 2 + (j - 8) * 2.54) * k
            for r, c in ((0.98, (116, 104, 98)), (0.72, (168, 152, 138)), (0.34, (40, 32, 28))):
                d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=c)
    return im


def isa():
    k = 8
    im = Image.new("RGB", (137 * k, 9 * k), COLOURS["isa"])
    d = ImageDraw.Draw(im)
    d.rectangle((3 * k, 3.1 * k, 134 * k, 5.9 * k), fill=(8, 8, 8))
    for i in range(49):
        x = (4.4 + 2.54 * i + (4.2 if i > 30 else 0)) * k
        for y0, y1 in ((1.8, 3.6), (5.4, 7.2)):
            d.rectangle((x - 0.8 * k, y0 * k, x + 0.8 * k, y1 * k), fill=(12, 11, 11))
            d.rectangle((x - 0.42 * k, y0 * k + 2, x + 0.42 * k, y1 * k - 2), fill=(176, 154, 134))
    d.rectangle((82.3 * k, 1.4 * k, 88 * k, 7.6 * k), fill=(26, 24, 23))
    return im


def pci():
    k = 9
    im = Image.new("RGB", (round(84.8 * k), 9 * k), COLOURS["pci"])
    d = ImageDraw.Draw(im)
    d.rectangle((2.6 * k, 3.6 * k, 82.2 * k, 5.4 * k), fill=(86, 68, 48))
    for i in range(62):
        if i in (49, 50):
            continue
        x = (3.6 + 1.27 * i) * k
        for y in (2.0, 5.9):
            d.rectangle((x - 0.3 * k, y * k, x + 0.3 * k, (y + 1.1) * k), fill=(70, 56, 40))
        d.line((x, 3.7 * k, x, 5.3 * k), fill=(150, 124, 84), width=2)
    d.rectangle((65.2 * k, 1.6 * k, 67.6 * k, 7.4 * k), fill=COLOURS["pci"])
    return im


def simm_socket():
    k = 8
    im = Image.new("RGB", (116 * k, 8 * k), COLOURS["simmsock"])
    d = ImageDraw.Draw(im)
    d.rectangle((9 * k, 3.0 * k, 107 * k, 4.6 * k), fill=(52, 52, 50))
    for i in range(72):
        x = (58 + (i - 35.5) * 1.27 + (3.0 if i > 35 else -3.0)) * k
        for y in (1.2, 5.0):
            d.rectangle((x - 0.36 * k, y * k, x + 0.36 * k, (y + 1.5) * k), fill=(150, 146, 128))
            d.rectangle((x - 0.16 * k, y * k + 2, x + 0.16 * k, (y + 1.5) * k - 2), fill=(236, 234, 224))
    for x in (4.4, 111.6):
        d.rectangle(((x - 2.6) * k, 1.4 * k, (x + 2.6) * k, 6.6 * k), fill=(84, 84, 80))
        d.line(
            [((x - 2) * k, 2 * k), ((x + 1) * k, 3 * k), ((x - 1) * k, 5 * k), ((x + 2) * k, 6 * k)],
            fill=(226, 226, 220),
            width=7,
        )
    return im


def simm():
    """A 72-pin module, contacts at the lower edge; memory chips are solid."""
    k, w, h = 6, 108.0, 25.4
    im = Image.new("RGB", (round(w * k), round(h * k)), (24, 88, 58))
    d, rng = ImageDraw.Draw(im), random.Random(72)
    for _ in range(170):
        x, y, n = rng.uniform(4, w - 20) * k, rng.uniform(2, h - 8) * k, rng.uniform(3, 14) * k
        d.line((x, y, x + n, y), fill=(44, 116, 78), width=2)
    for i in range(72):
        x = (w / 2 + (i - 35.5) * 1.27 + (3.0 if i > 35 else -3.0)) * k
        d.rectangle((x - 0.42 * k, (h - 3.4) * k, x + 0.42 * k, h * k), fill=(206, 200, 176))
    return im


def leads(n=60):
    """The slanting legs round a flat chip, seen from outside: n of them on a strip."""
    im = Image.new("RGB", (n * 10, 26), (14, 44, 32))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((i * 10 + 2, 0, i * 10 + 7, 25), fill=(186, 188, 184))
        d.line((i * 10 + 2, 0, i * 10 + 2, 25), fill=(226, 228, 224), width=1)
    return im


def small(kind):
    """A two-ended surface-mount part from above, 34 x 17 px, its ends left and right."""
    im = Image.new("RGB", (68, 34), (204, 206, 202))
    d = ImageDraw.Draw(im)
    if kind == "rp":
        im.paste((36, 36, 38), (0, 6, 68, 28))
        for i in range(4):
            d.rectangle((6 + 16 * i, 0, 14 + 16 * i, 7), fill=(212, 214, 210))
            d.rectangle((6 + 16 * i, 26, 14 + 16 * i, 33), fill=(212, 214, 210))
        return im
    c = {"cap": (174, 142, 108), "res": (34, 34, 36), "tan": (206, 142, 60)}[kind]
    d.rectangle((15, 0, 52, 33), fill=c)
    return im


def ribbon(n):
    im = Image.new("RGB", (16, n * 8), (176, 178, 178))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 16, i * 8), fill=(156, 158, 160), width=2)
        d.line((0, i * 8 + 5, 16, i * 8 + 5), fill=(186, 188, 188), width=2)
    d.rectangle((0, 0, 16, 8), fill=COLOURS["ribbonedge"])
    return im


def header(n):
    k = 9
    im = Image.new("RGB", (round(8.9 * k), round((n * 1.27 + 7.6) * k)), (40, 41, 44))
    d = ImageDraw.Draw(im)
    d.rectangle((1.2 * k, 1.2 * k, im.width - 1.2 * k, im.height - 1.2 * k), fill=(13, 13, 15))
    for i in range(n // 2):
        for s in (-1, 1):
            x, y = im.width / 2 + s * 1.27 * k, im.height / 2 + (i - (n / 2 - 1) / 2) * 2.54 * k
            d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(202, 176, 104))
    return im


def disk_label():
    """The maker's label: wording of the drive in the photo without its numbers and codes."""
    w, h, k = 74, 34, 9
    im = Image.new("RGB", (w * k, h * k), (228, 229, 226))
    d, ink = ImageDraw.Draw(im), (30, 30, 34)
    text(im, 20 * k, 6 * k, "Quantum", 5.4 * k * 1.3, ink, spec="Nimbus Sans:bold")
    text(im, 21 * k, 26 * k, "Quantum Fireball", 2.8 * k * 1.3, ink)
    text(im, 57 * k, 26 * k, "3.5 SERIES", 2.4 * k * 1.3, ink)
    text(im, 21 * k, 30.4 * k, "POWER REQ: 5/12V", 2.0 * k * 1.3, ink)
    for i in range(3):
        d.line((3 * k, (12 + 2.6 * i) * k, 71 * k, (12 + 2.6 * i) * k), fill=(120, 120, 122), width=2)
    d.rectangle((42 * k, 3 * k, 71 * k, 9 * k), outline=ink, width=2)
    return im


def seal(rows, ink):
    im = Image.new("RGB", (150, 150), COLOURS["zinc"])
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, 148, 148), fill=(224, 230, 228))
    for i, s in enumerate(rows):
        text(im, 75, 75 + 32 * (i - (len(rows) - 1) / 2), s, 27, ink)
    return im


def red_label():
    im = Image.new("RGB", (23 * 9, 13 * 9), (226, 226, 220))
    text(im, 103, 38, "WARRANTY VOID", 24, (196, 52, 42), spec="Nimbus Sans:bold")
    text(im, 103, 78, "IF REMOVED", 24, (196, 52, 42), spec="Nimbus Sans:bold")
    return im


def led_back():
    """Rear of the LED board: tracks to the two rows of lamps; the photos show it only through the fan hole (ESTIMATE)."""
    k = 3.2
    im = Image.new("RGB", (round(150 * k), round(179 * k)), (38, 104, 66))
    d = ImageDraw.Draw(im)
    for s in (0, 1):
        for i in range(17):
            y = (30 + 8.3 * i) * k
            x = (6 + 138 * s) * k
            d.line((x, y, x + (1 - 2 * s) * (8 + 0.8 * i) * k, y), fill=(66, 140, 92), width=2)
            d.line(
                (x + (1 - 2 * s) * (8 + 0.8 * i) * k, y, (75 + (2 * s - 1) * (8 + i)) * k, 14 * k),
                fill=(66, 140, 92),
                width=2,
            )
    for i in range(13):
        for y in (4, 9):
            x = (62 + 2.1 * i) * k
            d.ellipse((x - 3, y * k - 3, x + 3, y * k + 3), fill=TIN)
    return im


def video_card(back=False):
    """Display card. The print side shows tracks, pads and three white labels, as in the video; the labels stay without their numbers."""
    k, (w, h) = 6, lay.CARD
    im = Image.new("RGB", (round(w * k), round(h * k)), (24, 88, 58))
    d, rng = ImageDraw.Draw(im), random.Random(96 + back)
    spots = [(rng.uniform(4, w - 4), rng.uniform(14, h - 4)) for _ in range(330)]
    for x, y in spots:
        b = min((q for q in spots if q != (x, y)), key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
        s = min(abs(b[0] - x), abs(b[1] - y))
        m = (x + (s if b[0] > x else -s), y + (s if b[1] > y else -s))
        d.line([(p * k, (h - q) * k) for p, q in ((x, y), m, b)], fill=(48, 124, 82), width=3)
    for x, y in spots:
        d.ellipse((x * k - 3, (h - y) * k - 3, x * k + 3, (h - y) * k + 3), fill=TIN)
    for i in range(62):
        if i not in (49, 50):
            x = 45.8 + 1.27 * i
            d.rectangle(((x - 0.45) * k, (h - 7.5) * k, (x + 0.45) * k, h * k), fill=(204, 168, 88))
    if back:
        for x, y, a, b in ((14, 60, 32, 10), (54, 44, 40, 15), (24, 74, 34, 6)):
            d.rectangle((x * k, (h - y - b) * k, (x + a) * k, (h - y) * k), fill=(222, 220, 208))
            for j in range(2, round(b) - 1, 2):
                d.line(
                    ((x + 2) * k, (h - y - j) * k, (x + a * 0.8) * k, (h - y - j) * k), fill=(120, 120, 116), width=2
                )
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def artwork(a):
    pics = {"main": mainboard(), "main_b": mainboard(True), "io": io_board(), "io_b": io_board(True), "isa": isa(), "pci": pci(), "video": video_card(), "video_b": video_card(True), "simmsocket": simm_socket(), "simm": simm(), "leads": leads(), "pga": pga(),
            "pciset": pciset(), "bridge": bridge(), "disklabel": disk_label(), "ledback": led_back(), "redlabel": red_label(), "hipot": seal(("HI-POT", "TEST OK"), (90, 96, 98)), "qc": seal(("Q.C.22", "PASS"), (72, 156, 146))}  # fmt: skip
    pics["qfp100"] = chip(14, 20, [], body=(44, 43, 46))
    pics["scsictrl"] = chip(14, 20, [("53C810", 1.8, 0.5, 0.45)])
    pics["uart"] = chip(24.2, 24.2, [("TL16C554FN", 2.3, 0.46, 0.4), ("EA", 2.3, 0.42, 0.62)], ink=(172, 173, 170))
    pics["plcc"] = chip(16, 16, [])
    pics["cputop"] = chip(32, 32, [("M", 3.4, 0.36, 0.5, "Nimbus Sans:bold")], body=(58, 55, 56), ink=(96, 92, 92))
    pics["soic"] = chip(10, 5, [], k=8)
    for n, big, part in (
        ("epm84", 5.6, "EPM7096LC84-15"),
        ("epm68", 4.4, "EPM7064LC68-15"),
        ("epm44", 3.4, "EPM7032LC44"),
    ):
        a_, h_, w, h, cw, ch = lay.SOCKETS[n]
        pics[n] = socket(w, h, cw, ch, altera(cw, part, big))
    a_, h_, w, h, cw, ch = lay.SOCKETS["beinc"]
    pics["beinc"] = socket(w, h, cw, ch, cream(cw, ch, ("VER 70", "(C) BE INC")))
    a_, h_, w, h, cw, ch = lay.SOCKETS["flash"]
    pics["flash"] = socket(w, h, cw, ch, cream(cw, ch, ("BOOT ROM", "(C) BE INC")).rotate(90, expand=True))
    pics |= {"s:" + n: small(n) for n in ("cap", "res", "rp", "tan")}
    pics |= {f"ribbon{n}": ribbon(n) for n in (50, 34)} | {f"header{n}": header(n) for n in (50, 40, 34)}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3300, 4096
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
    im.save(f"{a}/be_inside.png")
    print("[hq] be_inside used", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
