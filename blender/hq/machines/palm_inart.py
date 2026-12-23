"""Artwork for the inside of the PalmPilot Professional: both sides of the main board, the memory card, chip faces, the edge of the touch
glass, cells and moulded lettering, all in one atlas. Drawn from palm_layout.py; no photo is used. Millimetres, u to the right."""

import random

import art
import bits
from machines import palm_layout as lay
from machines.palm_art import Sheet

MASK, MASK_LO, TRACK, POUR = (14, 62, 48), (11, 50, 41), (46, 108, 78), (20, 76, 56)
SILK, TIN, GOLD = (206, 204, 62), (198, 200, 194), (196, 146, 58)
WHITE, GREY = (228, 230, 224), (150, 150, 152)
COLOURS = {
    **bits.PATCHES, "chip": (44, 42, 45), "cream": (228, 219, 192), "tantal": (222, 158, 48), "tantaldark": (52, 52, 58), "winding": (166, 84, 42), "coil": (74, 68, 68), "brown": (108, 74, 54),
    "res": (40, 38, 38), "ccap": (150, 118, 92), "zener": (150, 78, 62), "bead": (84, 70, 68), "amber": (176, 116, 20), "kapton": (196, 98, 14), "brass": (196, 172, 92), "piezo": (232, 226, 190),
    "pcbedge": (70, 104, 66), "flex": (228, 228, 224), "mat": (142, 156, 138), "lcdback": (146, 150, 148), "lcdside": (52, 56, 56), "cellblack": (26, 26, 28), "cellgreen": (76, 176, 48),
    "screwblack": (34, 34, 37), "glassedge": (128, 146, 130), "steel": (160, 160, 157), "silver": (158, 158, 154), "solder": (172, 173, 170), "knob": (204, 200, 194),
}  # fmt: skip
BOLD, PLAIN = "Nimbus Sans:bold", "Nimbus Sans"


def outline(s, pts, w, ink):
    s.line([*pts, pts[0]], w, ink)


def frame(s, u, z, w, h, ink=SILK, t=0.17):
    a, b = w / 2, h / 2
    outline(s, [(u - a, z - b), (u + a, z - b), (u + a, z + b), (u - a, z + b)], t, ink)


def ways(s, a, b, n, pa, pb, mid, w=0.16, ink=TRACK):
    """A bundle of n tracks from a to b, spaced pa and pb along u, bending at the height `mid`."""
    for i in range(n):
        k = i - (n - 1) / 2
        x0, x1 = a[0] + k * pa, b[0] + k * pb
        d, up = abs(x1 - x0) / 2, 1 if b[1] > a[1] else -1
        s.line([(x0, a[1]), (x0, mid - up * d), (x1, mid + up * d), (x1, b[1])], w, ink)


def small_pads(s):
    for u, z, ln, w, lying, _ in lay.SMALL:
        a, b = (ln + 1.0, w + 0.7) if lying else (w + 0.7, ln + 1.0)
        frame(s, u, z, a, b)


def board_rear():
    s = Sheet(*lay.BOARD_BOX, ppm=18, bg=(*MASK, 255))
    d = random.Random(3)
    s.rect(-34, 77, 39, 117, 0, MASK_LO)
    for x0, y0, x1, y1 in (
        (-14, 20, -5, 19.2),
        (-31, 25.5, -16, 28),
        (16, 66, 26, 77),
        (-9.5, 53, -8.6, 73),
        (-20, 53, -9, 56),
        (-8, 18, 3, 19),
    ):
        s.rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), 0.5, POUR)
    cu, cz, side, _ = lay.CPU
    # the bus: processor to the memory socket, to the display's connector, to the lower edge of the machine
    ways(s, (cu, cz + 11), (0, 78.6), 34, 0.5, 0.64, 76.0)
    ways(s, (18.5, 66.5), (20, 78.6), 20, 0.42, 0.55, 72.0)
    for i in range(20):  # from the right-hand pins up
        z = 72 - 0.5 * i
        s.line([(14.5, z), (14.5 + 0.42 * i + 0.4, z), (14.5 + 0.42 * i + 0.4, 66.5 + 0.2 * i)], 0.14, TRACK)
    for i in range(14):
        z = 55 + 1.0 * i
        s.line([(-21.6, z), (-19.6 + 0.1 * i, z), (-18.6 + 0.1 * i, z + 0.8)], 0.15, TRACK)
    for i in range(24):
        z = 54 + 0.55 * i
        s.line([(-7.8, z), (-9.2 - 0.05 * i, z), (-10 - 0.05 * i, z + 1.2)], 0.14, TRACK)
    for i in range(20):  # vias
        s.disc(d.uniform(-10, 24), d.uniform(75.4, 77.2), 0.28, TIN)
    ways(s, (-24, 84), (-27, 114), 8, 0.7, 0.7, 98)
    ways(s, (12, 84), (4, 114), 26, 1.0, 1.0, 97)
    # contacts of the HotSync plug and their tracks
    for i in range(10):
        u = -9.65 + 1.985 * i
        s.rect(u - 0.78, 3.7, u + 0.78, 7.4, 0.1, GOLD)
        if i != 1:
            s.line(
                [
                    (u, 7.4),
                    (u, 10.6),
                    (-10.3 if i == 0 else -7.2 + 2.28 * (i - 1 if i else 0) - (0 if i < 2 else 1.1), 14),
                ],
                0.18,
                TRACK,
            )
    for u, z in ((-10.6, 48.9), (-9.9, 49.7)):
        s.disc(u, z, 0.5, TIN)
    # printed outlines
    small_pads(s)
    for u, z, ln, w, _, _ in lay.TANTALS:
        frame(s, u, z, ln + 1.6, w + 0.8)
    u, z, r, _ = lay.CAN
    s.arc(u, z, 6.1, 78, -78 + 0, 0.2, SILK)
    s.arc(u, z, 6.1, 102, 258, 0.2, SILK)
    for k in (-1, 1):
        s.line(
            [(u - 1.4, z + k * 5.9), (u - 1.4, z + k * 9.3), (u + 1.4, z + k * 9.3), (u + 1.4, z + k * 5.9)], 0.2, SILK
        )
        s.rect(u - 0.9, z + k * 7.4 - 1.5, u + 0.9, z + k * 7.4 + 1.5, 0.2, TIN)
    s.word("+", PLAIN, u + 2.6, z - 7.4, 1.2, SILK, middle=True)
    s.arc(-11.3, 49.3, 2.0, 0, 360, 0.2, SILK)
    for u, z, r, _ in lay.COILS:
        s.arc(u, z, r + 0.5, 20, 160, 0.18, SILK)
        s.arc(u, z, r + 0.5, 200, 340, 0.18, SILK)
    frame(s, lay.SWITCH[0], lay.SWITCH[1], 7.2, 8.6, t=0.2)
    frame(s, 28.8, 72.4, 2.6, 8.4, t=0.2)
    for u, z in lay.J1:
        s.rect(u - 0.8, z - 0.8, u + 0.8, z + 0.8, 0.2, TIN)
    frame(s, -27.3, 21.3, 6.0, 9.6)
    frame(s, -28.6, 12.2, 3.7, 4.4)
    frame(s, 31.8, 16.6, 4.0, 3.4)
    frame(s, 1.0, 16.6, 19.2, 5.0)
    s.line([(-29, 77.6), (-24.6, 77.6)], 0.2, SILK)
    s.line([(-8.6, 74.6), (-8.6, 72.8)], 0.25, SILK)
    s.arc(31.7, 57.7, 9.0, 60, 120, 0.2, SILK)
    # amber tape over the processor's lower pins and the socket's
    tint = art.Image.new("RGBA", s.im.size, (0, 0, 0, 0))
    q = art.ImageDraw.Draw(tint)
    for x0, z0, x1, z1 in ((-5.2, 46.8, 13.6, 52.6), (-5.0, 76.2, 28.0, 81.5)):
        q.rectangle((*s.p(x0, z1), *s.p(x1, z0)), fill=(176, 112, 10, 128))
    s.im.alpha_composite(tint)
    s.d = art.ImageDraw.Draw(s.im)
    for t, u, z, h, turn in lay.PRINT:
        s.word(t, PLAIN, u, z, h, SILK, turn=turn, middle=True, fat=5)
    # under the memory card
    for t, u, z, h, turn in (
        ("US ROBOTICS INC.", -8, 104, 2.2, 0),
        ("(C) 1997", -8, 100, 2.2, 0),
        ("REV:", -18, 109, 2.0, 0),
    ):
        s.word(t, PLAIN, u, z, h, SILK, turn=turn, middle=True, fat=5)
    s.rect(-12, 107.6, -6, 110.4, 0, SILK)
    for u, z, r in lay.HOLES:
        s.disc(u, z, r + 0.7, POUR)
    return s.done()


def board_front():
    """The side that faces the display. Only its lower strip shows in a frame; plain, ESTIMATE."""
    x0, z0, x1, z1 = lay.BOARD_BOX
    s = Sheet(-x1, z0, -x0, z1, ppm=9, bg=(*MASK, 255))
    d = random.Random(5)
    for i in range(16):
        z = 52 + 3.6 * i
        s.line([(-32, z), (d.uniform(-20, 0), z), (d.uniform(2, 20), z + 2), (30, z + 2)], 0.3, TRACK)
    for x in (-25.9, -12.1, 0.9, 14.0, 27.9):
        for k in (-1, 1):
            s.rect(x + k * 1.6 - 1.2, 12.2, x + k * 1.6 + 1.2, 16.2, 0.3, GOLD)
    return s.done()


def card():
    x0, z0, x1, z1 = lay.CARD
    s = Sheet(x0, z0, x1, z1, ppm=20, bg=(14, 56, 40, 255))
    for i in range(36):
        u = -19.6 + 1.27 * i
        s.rect(u - 0.45, 84, u + 0.45, 87.0, 0.1, GOLD)
    for i in range(13):
        k = 0.55 * i
        s.line(
            [(3.4, 113.6 - k * 1.7), (7 + 0.2 * k, 113.6 - k * 1.7), (12.5 - 0.2 * k, 108.6 - k), (15.4, 108.6 - k)],
            0.13,
            (120, 104, 44),
        )
    d = random.Random(8)
    for _ in range(26):
        u, z = d.uniform(5, 14), d.uniform(95, 102)
        k, up = d.choice((-1, 1)), d.choice((-1, 1))
        s.line([(u, z), (u + 1.9 * k, z), (u + 2.7 * k, z + 0.8 * up)], 0.15, (140, 92, 38))
        s.disc(u, z, 0.26, (176, 128, 64))
    for u, z, w, h in CARD_BOXES:
        frame(s, u, z, w, h, WHITE, 0.2)
    for t, u, z, h, w in (("C2 U5", -23.9, 90.2, 1.35, 6.2), ("J1A", -23.8, 88.2, 1.4, 3.8), ("C5 U1  C3 U2", -9.2, 90.2, 1.1, 9.6), ("R1C6", 2.4, 90.2, 1.1, 4.0), ("C4", 4.6, 91.0, 1.0, 1.4), ("170-0087-", 15.6, 91.0, 1.5, 10.4),
                          ("REV", 27.2, 91.0, 1.5, 3.7), ("U7", 30.8, 93.7, 1.4, 2.4), ("US ROBOTICS PALM COMPUTING DIV (C) 1997", 5.0, 88.0 - 0.1, 1.35, 49.6)):  # fmt: skip
        s.word(t, PLAIN, u - w / 2, z - h / 2, h, WHITE, w, fat=5)
    s.rect(21.2, 90.0, 25.0, 92.3, 0, WHITE)
    s.rect(29.4, 90.0, 32.1, 92.3, 0, WHITE)
    return s.done()


CARD_BOXES = [(-22.4, 92.4, 3.8, 1.9), (-17.4, 91.4, 5.2, 4.0), (-12.8, 92.4, 3.8, 1.9), (-7.8, 92.4, 3.8, 1.9), (-2.0, 92.5, 3.8, 1.7), (-2.0, 90.7, 3.8, 1.7), (2.0, 92.4, 3.6, 1.9),
              (7.4, 91.4, 4.0, 1.9)]  # fmt: skip


def chip(w, h, lines, ppm=30):
    """Face of a chip as it lies: lines of (text, u, z, height, turn[, width])."""
    s = Sheet(-w / 2, -h / 2, w / 2, h / 2, ppm, (*COLOURS["chip"], 255))
    for t, u, z, k, turn, *_ in lines:
        s.word(t, BOLD, u, z, k, GREY, turn=turn, middle=True)
    return s


def dragonball():
    s = chip(
        20,
        20,
        [
            ("XC68328PV16V", -2.3, 0, 1.15, -90),
            ("5G58E", -4.4, 0, 1.15, -90),
            ("JHLT9716", -6.5, 0, 1.15, -90),
            ("Dragon", 0.9, 3.05, 1.35, -90),
        ],
    )
    s.rect(-0.2, -5.0, 2.0, 0.1, 0.1, GREY)
    s.word("Ball", BOLD, 0.9, -2.45, 1.4, COLOURS["chip"], turn=-90, middle=True)
    s.arc(5.2, 0, 1.3, 0, 360, 0.16, GREY)
    for k in (-1, 1):  # Motorola's M, lying on its side like the text
        s.poly([(4.5, k * 0.95), (4.5, k * 0.55), (6.1, k * 0.35), (4.5, 0.0), (5.0, 0.0), (6.35, k * 0.42)], GREY)
    for u, z in ((7.7, 7.9), (-7.7, -7.9), (7.7, -7.9)):
        s.disc(u, z, 0.75, (32, 31, 33))
    s.disc(-8.6, 8.6, 0.3, (28, 27, 29))
    return s.done()


def edge():
    """Front of the touch glass: pale border with the silver conductors of the touch layer; the middle lies under the picture."""
    s = Sheet(-34.6, 21.5, 36.4, 112.8, 10, (186, 182, 142, 255))
    s.rect(-32.2, 22.9, 34.0, 111.4, 0.3, None, (120, 122, 100), 0.25)
    for i, z in enumerate((42, 62, 84)):  # stepped conductors on the left border
        s.rect(-34.6, z, -33.6 + 0.35 * i, 112.8, 0, (104, 138, 92))
    s.rect(-30.8, 23.2, 33.2, 110.8, 0.2, (74, 76, 62))
    return s.done()


def cell():
    """Sleeve of an AAA cell, along its axis from the minus end."""
    s = Sheet(0, 0, 43, 32, 12, (*COLOURS["cellblack"], 255))
    s.rect(35.6, 0, 43, 32, 0, COLOURS["cellgreen"])
    for z in (0, 16, 32):
        s.word("+", BOLD, 39, z, 2.6, (16, 16, 16), middle=True)
        s.word("SIZE AAA", BOLD, 27, z + 1.6, 1.7, WHITE, middle=True)
        s.word("R03  1.5V", BOLD, 27, z - 1.6, 1.7, WHITE, middle=True)
        s.word("-", BOLD, 3, z, 1.0, WHITE, middle=True)
    return s.done()


def flex():
    s = Sheet(0, 0, 21, 20, 10, (*COLOURS["flex"], 255))
    for i in range(5):
        s.word("^", BOLD, 3 + 3.8 * i, 11, 1.0, (96, 150, 200), middle=True)
    return s.done()


def moulded(rows, w, h, ring=None):
    """Lettering of a mould: a dark line with a light one beside it, see-through."""
    s = Sheet(0, 0, w, h, 12)
    for dx, ink in ((0.12, (26, 27, 30)), (0, (126, 129, 136))):
        for t, u, z, k in rows:
            s.word(t, PLAIN, u + dx, z - dx, k, ink, middle=True, fat=2)
        if ring:
            s.arc(ring[0] + dx, ring[1] - dx, ring[2], 0, 360, 0.2, (*ink, 255))
    return s.done()


def artwork(a):
    pics = {
        "board": board_rear(), "boardfront": board_front(), "card": card(), "f_cpu": dragonball(), "digitizer": edge(), "cell": cell(), "flex": flex(),
        "f_ram": chip(lay.RAM[1], lay.RAM[2], [("TOSHIBA", -1.9, -4.2, 1.2, 90), ("TC518512AFT-80V", 0.0, 0.0, 1.2, 90), ("JAPAN", 2.0, -5.2, 0.9, 90), ("9722HAK", 2.0, 4.6, 0.9, 90)]).done(),
        "f_rom": chip(lay.ROM[2], lay.ROM[3], [("SEC", -2.6, -5.0, 1.7, 90), ("0223-08", -2.7, 2.0, 0.85, 90), ("©1997", -1.4, 0.4, 0.85, 90), ("U.S.ROBOTICS,INC.", -0.1, 2.6, 0.85, 90), ("ALL RIGHTS", 1.2, 1.2, 0.85, 90),
                                               ("RESERVED 9723", 2.5, 2.0, 0.85, 90)]).done(),
        "f_serial": chip(7.4, 5.2, [("LT  9708", 0.3, 1.0, 0.95, 0), ("LTC1385CG", 0, -0.9, 0.95, 0)]).done(),
        "f_coil": chip(5.0, 5.0, [("220", 0, 0.8, 1.2, 180), ("F2", 0, -0.9, 1.2, 180)], 20).done(),
        "t_door": moulded([("C2156", 14, 19, 1.7), ("TREND", 14, 16, 2.0), (">PC-ABS<", 14, 13.4, 1.2), ("160-0055-02", 14, 10.6, 2.0), ("REV   A", 14, 4, 2.0)], 28, 21, (17.4, 4, 1.8)),
        "t_back": moulded([("TREND   C2156", 11, 10.6, 1.6), ("160-0052-02", 11, 7.6, 1.8), ("REV B  PC-ABS", 11, 4.6, 1.5)], 22, 14),
    }  # fmt: skip
    at = art.Atlas(3072, 3072, bg=(*MASK, 255), pad=5)
    uv, rects = {}, {}
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGBA", (18, 18), (*c, 255)))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/palm_inside.png")
    return {"in_uv": uv, "in": rects}
