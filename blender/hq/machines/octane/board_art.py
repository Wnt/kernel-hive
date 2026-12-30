"""The boards of the SGI Octane drawn from the tables in `octane_layout`."""

import json
import os


from machines.indy import board_art as ib
from machines.indy.board_art import LEG, mix, Painter, SILK
from machines.octane import layout as lay
from machines.o2.board_art import Board

GREEN, SEA, DEEP = (24, 104, 72), (62, 112, 104), (18, 66, 52)
COPPER, PALE = (222, 158, 84), (214, 216, 212)

ib.POINTS.update(
    json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json"), encoding="utf-8"))
)
ib.MASK["oct_ip30"], ib.RIM["oct_ip30"] = GREEN, mix(GREEN, (180, 200, 140), 0.3)
ib.MASK["oct_gfx"], ib.RIM["oct_gfx"] = SEA, mix(SEA, (170, 190, 140), 0.3)
ib.MASK["oct_front"], ib.RIM["oct_front"] = DEEP, (150, 160, 90)
ib.MASK["oct_scsi"], ib.RIM["oct_scsi"] = (44, 122, 62), (120, 150, 90)
ib.PLAIN.setdefault("amber", (206, 142, 66))
ib.PLAIN.setdefault("taupe", (92, 84, 78))
ib.PLAIN.setdefault("pale", PALE)
ib.PLAIN.setdefault("chip", ib.CHIP)


def _shaded(p, t=0.5):
    """Shadow under every part that stands on the board."""
    for x, y in lay.EDGE:
        p.shadow(x, y, 24, 17, t)
    for x, y in lay.CAMS:
        p.shadow(x, y, 38, 24, t)


def system_board():
    p = Board(lay.IP30, "oct_ip30", 7.0, "oct_ip30", 41)
    p.ground()
    _shaded(p)
    tone = mix(GREEN, (110, 170, 120), 0.4)
    for x, y0, y1, n in (
        (203, 60, 176, 5),
        (243, 178, 200, 3),
        (134, 144, 176, 6),
        (178, 176, 184, 8),
        (58, 98, 34, 4),
    ):
        for i in range(n):
            p.line([(x + i * 0.8, y0), (x + i * 0.8, y1)], tone, 0.25)
    # copper frame round the two chips in the middle
    a, b, c, d = lay.GOLD
    for x in (a, b):
        p.rect(x, (c + d) / 2, 3.4, d - c - 6, COPPER, 0, 190)
    p.rect((a + b) / 2, c + 4, b - a, 3.6, COPPER, 0, 190)
    for x in (a, b):
        for y in (c + 4, d - 4):
            p.disc(x, y, 5, COPPER, 190)
            p.hole(x, y, 1.7)
    p.text(b - 0.2, 72, "TP1 TP2", 2.0, 90, (120, 74, 30))
    x, y, w, h, *_ = lay.SINK_1
    p.rect(x, y, w + 2, h + 2, (120, 100, 82))
    for x in lay.SOCKETS:
        p.shadow(x, sum(lay.SOCKET_Y) / 2, 11, 152, 0.75)
    p.shadow(*lay.PROM[:4], 0.4)
    p.smalls()
    for q in lay.PARTS:
        p.chip(q)
    for x, y, r in lay.ROUND:
        for sx in (-1, 1):
            for sy in (-1, 1):
                p.rect(x + sx * r * 0.8, y + sy * r * 0.8, 2, 2, LEG, 0.3, 190)
        p.disc(x, y, r, (34, 34, 36), 40)
    x, y, w, h, _ = lay.DALLAS
    p.rect(x, y, w, h, ib.CHIP, 0.3)
    for i in range(12):
        p.rect(x + (i - 5.5) * 2.54, y + h / 2 + 1.2, 1.1, 2.2, LEG, 0.1, 190)
    for i, (s, mm) in enumerate((("DALLAS", 2.7), ("DS1687-5", 1.7), ("REAL TIME", 1.7), ("9843B2", 1.7))):
        p.text(x + 2.4, y - 5 + i * 2.6, s, mm, 0, (170, 172, 168), i == 0)
    p.line([(x - 9 + 2.4 * c, y - 4 + 2.4 * s) for c, s in ((1, 0), (0.5, 0.87), (-0.5, 0.87), (-1, 0), (-0.5, -0.87), (0.5, -0.87), (1, 0))], (170, 172, 168), 0.6)  # fmt: skip
    # words and stickers
    p.rect(7.5, 22.5, 4.6, 23, (236, 164, 44), 1.4)
    for i in range(16):
        p.rect(6.7, 14 + i * 0.72, 2.4, p.rng.choice((0.25, 0.4)), (40, 30, 20))
    p.text(8.6, 28, "HXX567", 1.8, 90, (40, 30, 20))
    p.text(13.4, 24, "SiliconGraphics", 3.6, 90)
    p.text(17.2, 24, "Computer Systems", 1.9, 90)
    p.rect(300, 42, 3.8, 28, (222, 226, 226), 0.3)
    p.text(300, 42, "030-1467-001 REV.B", 2.0, 90, (40, 42, 46))
    p.text(301, 63, "IP30", 2.2, 90)
    p.text(53, 18, "BRIDGE J11", 1.7, 90)
    p.text(204, 18, "HEART J24", 1.7, 90)
    p.text(303.4, 150, "SILICON GRAPHICS COMPUTER SYSTEMS 1996", 1.6, 90)
    for x, y, s in ((62, 32, "FLASH ROM SELECT"), (45.5, 88, "J5"), (119, 47, "U20"), (136, 11, "J3"), (268, 20, "J26"), (190, 20, "J22"), (31, 21, "J8"), (296, 180, "C182"), (232, 188, "U38")):  # fmt: skip
        p.text(x, y, s, 1.3, 90, bold=False)
    # a wire added by hand at the factory
    p.line([(12, 34), (13, 20.5), (28, 20.6), (52, 25), (66, 32), (84, 33.4), (102, 32), (108, 34), (110, 38), (122, 38), (127, 36), (133, 38), (134, 48), (172, 47), (173, 34), (190, 33), (199, 42), (202, 60),
            (201.6, 170), (202.4, 180), (240, 180)], (30, 96, 168), 0.5)  # fmt: skip
    for x, y in (
        (4.4, 6.6),
        (72.8, 67),
        (134.6, 41.6),
        (124.5, 38),
        (165.6, 10.6),
        (195, 54),
        (186, 61),
        (201, 67),
        (183, 142),
        (174, 148),
        (204.8, 177),
        (128.7, 174),
        (297, 4),
    ):
        p.ring(x, y, 1.0, 0.5)
    p.ring(197, 188, 3.0, 1.6)
    return p.done()


def graphics_board():
    p = Board(lay.GFX, "oct_gfx", 7.0, "oct_gfx", 42)
    p.ground()
    for a, b in lay.GFX_FINGERS:
        p.fingers(a, b, 2.6, 5.2, 1.27)
    p.smalls()
    for i in range(34):  # rows of small parts along the sink
        x = 25 + i * 3.3
        p.rect(x, 138.6, 2.2, 1.5, LEG, 0, 160)
        if i % 3 != 1:
            p.rect(x, 141.4, 2.0, 1.4, (40, 40, 42), 0, 40)
    for q in lay.GFX_PARTS:
        p.chip(q)
    for x, y, w, h in lay.STRIPS:
        a, b = (w, h) if w > h else (h, w)
        n = int(a / 0.8)
        for i in range(n):
            for s in (-1, 1):
                t = (i - (n - 1) / 2) * 0.8
                p.rect(x + (t if w > h else s * 2.2), y + (s * 2.2 if w > h else t), *((0.4, 1.6) if w > h else (1.6, 0.4)), LEG, 0, 190)  # fmt: skip
        p.rect(x, y, w, h, (32, 34, 40), 0.3)
    for q in lay.GFX_SCREWS:
        p.ring(*q, 3.8, 1.6)
    for x, y in (
        (35, 168),
        (43.6, 167),
        (6.6, 195),
        (71, 195),
        (79.6, 167.6),
        (106.4, 195),
        (10.4, 199),
        (39, 196.5),
        (145, 145.4),
        (21, 146.4),
        (46.6, 149.6),
        (59, 150.6),
        (100, 160.6),
    ):
        p.ring(x, y, 0.9, 0.4)
    p.rect(141.5, 167, 4.6, 23, (236, 206, 158), 1.6)
    for i in range(14):
        p.rect(140.8, 158 + i * 0.8, 2.2, p.rng.choice((0.25, 0.45)), (60, 48, 34))
    p.text(142.2, 173, "LMT018", 1.5, 90, (60, 48, 34))
    p.hole(1.8, 205, 1.6)
    p.text(111, 170, "030-1241-", 1.5, 90)
    p.text(98, 11, "SiliconGraphics", 1.8, 90)
    return p.done()


def dimm():
    """Memory module of the Octane, 200 contacts on 150 mm."""

    class Size:
        size = lay.DIMM

    p = Painter(Size, "oct_front", 6, None, 43)
    p.ground()
    w, h = lay.DIMM
    p.fingers = Board.fingers.__get__(p)
    for a, b in ((4, 40), (44, 100), (104, 146)):
        p.fingers(a, b, h - 1.8, 3.2, 1.27)
    for i in range(9):
        x = 11 + i * 16
        p.legs(x, 15, 11, 19, "h", 0.8, 1.5, 0.36)
        p.rect(x, 15, 10.4, 19, ib.CHIP, 0.2)
        for v in (-1.8, 0.6):
            for j in range(8):
                p.rect(x + v, 15 + (j - 3.5) * 1.3, 0.9, p.rng.uniform(0.5, 1.0), (108, 110, 108))
        for y in (5, 24):
            p.rect(x + 8, y, 1.6, 1.0, LEG, 0, 160)
    for x in (2.6, w - 2.6):
        p.hole(x, 16, 1.6)
    return p.done()


def frontplane():
    """Board behind the front sheet, seen from the rear."""
    p = Board(lay.FRONT, "oct_front", 3.3, None, 44)
    p.ground()
    r = p.rng
    for _ in range(700):
        x, y = r.uniform(3, 240), r.uniform(3, 300)
        p.via(x, y, r.choice((0.3, 0.3, 0.45)))
    for _ in range(110):
        x, y = r.uniform(4, 238), r.uniform(150, 296)
        p.rect(x, y, *r.choice(((1.8, 0.9), (0.9, 1.8))), r.choice((LEG, (60, 48, 40))), 0, 90)
    x, y = 160, 216  # the crossbar chip sits on the other side: a field of gold points shows here
    p.rect(x, y, 36, 36, (196, 172, 96), 0, 60)
    for i in range(22):
        for j in range(22):
            p.disc(x + (i - 10.5) * 1.6, y + (j - 10.5) * 1.6, 0.42, (120, 98, 48), 60)
    p.outline(x, y, 46, 46, 0, mix(DEEP, SILK, 0.5))
    p.text(120, 300, "034-0881-003 REV C", 3.0)
    p.text(224, 190, "MADE IN U.S.A.", 2.6, 90)
    for q in ((6, 6), (238, 6), (6, 300), (238, 300), (98, 160), (98, 290), (230, 160)):
        p.ring(*q, 4, 1.8)
    return p.done()


def backplane():
    """Board at the end of the drive bay, seen from the front, 113 x 131 mm. Holes counted in a straight film frame."""

    class Size:
        size = (113, 131)

    p = Board(Size, "oct_scsi", 6.0, None, 45)
    p.ground()
    u = 4.45
    rows = [(0, 0, 7), (0, 1, 7), (0, 2, 7), (0, 3, 6), (0, 4, 5), (0, 5, 5), (0, 6, 4), (0, 7, 4), (0, 11.4, 8), (0, 12.4, 8), (0, 13.4, 8), (0, 14.4, 5), (0, 15.4, 5), (0, 16.4, 5), (0, 17.4, 5), (0, 18.4, 5),
            (0, 22.4, 8), (0, 23.4, 8), (0, 24.4, 8), (15.6, 0, 9), (16.6, 1, 8), (16.6, 2, 8), (17.6, 3, 7), (18.6, 4, 6), (19.6, 5, 5), (21.6, 6, 3), (15.6, 7, 9), (15.6, 8, 9), (15.6, 9, 9),
            (15.6, 14, 9), (15.6, 15, 9), (19.6, 16, 5), (15.6, 19, 9), (15.6, 20, 9), (15.6, 21, 9), (18.6, 25, 6)]  # fmt: skip
    for c, r, n in rows:
        for i in range(n):
            if 2.6 + (c + i) * u < 111:
                p.hole(2.6 + (c + i) * u, 2.8 + r * u, 1.55)
    for i, y in enumerate((13, 64.6, 111)):
        p.text(54, y, f"SCSI ID {3 - i}", 4, 0, bold=False)
    p.cube(35, 48, 8.6)
    p.text(57, 46.8, "SiliconGraphics", 4.0, fit=33)
    p.text(53, 51, "Computer Systems", 2.3, fit=25)
    for y in (27.5, 74.5, 121.5):
        p.shadow(55.5, y, 68, 5, 0.6)
    return p.done()
