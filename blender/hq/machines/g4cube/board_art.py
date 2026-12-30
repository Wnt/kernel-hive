"""The boards of the Power Mac G4 Cube drawn from the tables in `g4cube_layout`."""

from machines.indy import board_art as ib
from machines.indy.board_art import LEG, mix, Painter, SILK
from machines.g4cube import layout as lay
from machines.fuel.board_art import can
from machines.o2.board_art import Board

MAIN, CARD, CONV = (24, 66, 52), (52, 134, 66), (56, 108, 46)
OLIVE, IVORY = (116, 116, 44), (226, 218, 190)

ib.POINTS.update(lay.points())
for _n, _c in (("main", MAIN), ("mainb", MAIN), ("gfx", CARD), ("gfxb", CARD), ("dc", (40, 118, 70)), ("dcb", CONV), ("riser", (40, 104, 76)), ("dimm", (22, 84, 58)), ("modem", (32, 132, 92)), ("cpu", (30, 96, 66))):  # fmt: skip
    ib.MASK["g4cube_" + _n], ib.RIM["g4cube_" + _n] = _c, mix(_c, (180, 190, 90), 0.4)
for _n, _c in {"tin": (186, 160, 130), "iron": (54, 56, 62), "chip": ib.CHIP, "tant2": (226, 176, 78), "xtal": (196, 180, 142), "cream": IVORY}.items():  # fmt: skip
    ib.PLAIN.setdefault(_n, _c)

# wider olive copper, in pixels of the straightened photo
RUNS = [
    ([(640, 1328), (640, 1290), (870, 1322), (1200, 1322)], 1, 0, 1.4), ([(885, 995), (885, 1130), (905, 1160), (905, 1300)], 5, 9, 0.5), ([(1190, 560), (1215, 590), (1215, 740)], 2, 14, 1.4), ([(1100, 760), (1160, 730), (1160, 640)], 1, 0, 2.2),
    ([(1330, 830), (1360, 870), (1360, 1300)], 2, 12, 0.9), ([(1005, 960), (1005, 1300)], 2, 10, 0.5), ([(1140, 860), (1210, 860), (1210, 1000), (1130, 1000)], 1, 0, 1.0), ([(570, 1000), (600, 1010), (625, 1090), (625, 1160)], 8, 6, 0.28),
    ([(640, 560), (640, 540), (760, 540), (800, 600)], 8, 6, 0.28), ([(960, 620), (990, 600), (1000, 560)], 6, 6, 0.28), ([(560, 740), (600, 760), (610, 800)], 8, 6, 0.28), ([(430, 1290), (560, 1290), (580, 1325), (1300, 1325)], 2, 9, 0.6),
    ([(1240, 520), (1200, 560), (1120, 560)], 2, 10, 1.0), ([(560, 420), (560, 480), (610, 480)], 4, 7, 0.3), ([(1290, 860), (1290, 900), (1350, 960), (1350, 1160)], 3, 9, 0.6),
]  # fmt: skip


def main_board():
    p = Board(lay.MAIN, "g4cube_main", 8, "g4cube_main", 71)
    p.ground()
    at = lay.page
    for way, n, gap, mm in RUNS:
        for i in range(n):
            p.line([at(x + i * gap, y + i * gap * 0.4) for x, y in way], mix(MAIN, OLIVE, 0.8), mm)
    for x in lay.DIMMS:
        p.shadow(x - lay.ORG[0], 71.6, 9, 140, 0.7)
    p.shadow(lay.SLOT[0] - lay.ORG[0], 72.5, 11, 92, 0.6)
    p.shadow(lay.INLET[0] - lay.ORG[0], 28.6, 12, 60, 0.6)
    p.smalls()
    for x, y, w, h in lay.GOLD:
        p.rect(*at(x, y), w / 9, h / 9, (136, 134, 40))
        for i in range(round(w / 9 / 1.3)):
            for j in range(round(h / 9 / 1.3)):
                p.via(at(x - w / 2, 0)[0] + 0.7 + i * 1.3, at(0, y - h / 2)[1] + 0.7 + j * 1.3, 0.32)
    for x, y, w, h in lay.FIELDS:
        tall = h > w
        for i in range(round(max(w, h) / 9 / 0.8)):
            q = (x, y - h / 2 + 4 + i * 7.2, 2.4, 0.42) if tall else (x - w / 2 + 4 + i * 7.2, y, 0.42, 2.0)
            p.rect(*at(*q[:2]), *q[2:], (214, 196, 130), 0, 200)
    for x, y in lay.HOLES:
        p.hole(*at(x, y), 1.4)
    x, y, s, lid = lay.CHIP
    p.outline(x, y, 40.6, 40.6, 0, SILK, 0.3)
    p.rect(x, y, s, s, (28, 88, 66))
    for i in range(48):
        for e in (-1, 1):
            t = (i - 23.5) * 0.8
            p.rect(x + t, y + e * 18.6, 0.14, 2.2, (96, 136, 84))
            p.rect(x + e * 18.6, y + t, 2.2, 0.14, (96, 136, 84))
    p.d.polygon([(v[0] * p.k, v[1] * p.k) for v in ((x - 20, y - 20), (x - 18.4, y - 20), (x - 13, y - 14), (x - 14, y - 13), (x - 20, y - 18.4))], fill=(232, 214, 140))  # fmt: skip
    a, c = lid / 2, 3.4
    p.d.polygon([((x + u) * p.k, (y + v) * p.k) for u, v in ((-a + c, -a), (a - c, -a), (a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c))], fill=(62, 58, 56))  # fmt: skip
    for i, s in enumerate(("PHILIPS", "0026  ZAJS32Z4", "VY22099H", "343S0451-11", "© Apple 2000")):
        p.text(x - 6.6, y - 5 + i * 1.8 + (0.6 if i else -1.6), s, 1.1, 0, (166, 160, 152), False, centre=False)
    for q in lay.PARTS:
        p.chip(q)
    x, y = at(658, 437)
    p.disc(x, y, 4, (34, 34, 38), 40)
    p.text(x, y, "221", 1.8, 0, (120, 120, 126), False)
    x, y = at(1285, 640)
    p.disc(x, y, 5.6, (44, 46, 54), 40)
    p.text(x, y, "285", 2.6, 90, (150, 152, 158), False)
    for x, y in ((1180, 795), (1255, 953)):  # tabs and legs of the two regulators
        u, v = at(x, y)
        if x < 1200:
            p.rect(u - 5.2, v, 1.6, 10, (176, 176, 168), 0.2, 220)
        else:
            p.rect(u, v + 5.4, 10, 2, (176, 176, 168), 0.2, 220)
        for i in range(5):
            t = (i - 2) * 1.7
            p.rect(*((u + 6.4, v + t, 3.8, 0.8) if x < 1200 else (u + t, v - 6.4, 0.8, 3.8)), LEG, 0, 220)
    x, y = at(1150, 1290)
    p.disc(x, y, 1.5, (120, 110, 104))
    for x, y, c in lay.CANS:
        can(p, *at(x, y), c, False)
    for q in (*lay.RINGS, *lay.SPRINGS):
        p.ring(*at(*q), 4.2, 1.6)
    for i, s in enumerate(("© 2000", "820-1100-A", "APPLE COMPUTER, INC.")):
        p.text(*at(802, 1023 + i * 24), s, 1.9, 180, bold=False)
    full = [q[:4] for q in lay.PARTS] + [(*lay.CHIP[:2], 42, 42)] + [(*at(x, y), 2 * c, 2 * c) for x, y, c in lay.CANS]
    for _ in range(300):
        u, v = p.rng.uniform(46, 158), p.rng.uniform(6, 138)
        if any(abs(u - q[0]) < q[2] / 2 + 1.6 and abs(v - q[1]) < q[3] / 2 + 1.2 for q in full):
            continue
        p.text(u, v, f"{p.rng.choice('CCCRRRLD')}{p.rng.randint(1, 420)}", 0.9, p.rng.choice((0, 180, 90)), bold=False)
    return p.done()


def card_under():
    p = Painter(lay.GFX, "g4cube_gfxb", 4, "g4cube_gfxb", 79)
    p.ground()
    for x, y in ((14, 80), (60, 80), (14, 100), (60, 100)):  # clips of the heat sink
        p.disc(x, 147 - y, 1.6, (30, 30, 32))
    p.smalls()
    return p.done()


def main_under():
    p = Painter(lay.MAIN, "g4cube_mainb", 3.2, "g4cube_mainb", 72)
    p.ground()
    p.smalls()
    return p.done()


def graphics_card():
    p = Board(lay.GFX, "g4cube_gfx", 9, "g4cube_gfx", 73)
    p.ground()

    def at(x, y):
        return x / 9 - 63.9, y / 9 - 8.0

    for x0, y0, x1, y1, n in ((770, 90, 880, 640, 14), (870, 330, 900, 640, 8), (700, 1070, 900, 1190, 14), (905, 1190, 1010, 1060, 10)):  # fmt: skip
        for i in range(n):
            p.line([at(x0 + i * 5, y0), at(x0 + i * 5, y0 + (y1 - y0) * 0.35), at(x1 + i * 5, y0 + (y1 - y0) * 0.6), at(x1 + i * 5, y1)], mix(CARD, (20, 60, 30), 0.5), 0.2)  # fmt: skip
    p.smalls()
    x, y, s = lay.GFX_SINK
    p.rect(x, y, s, s, (18, 18, 20))
    for q in lay.GFX_PARTS:
        if q[5].startswith("tsop"):
            p.outline(q[0], q[1], q[2] + (0.8 if q[2] > q[3] else 4), q[3] + (4 if q[2] > q[3] else 0.8))
        p.chip(q)
    x, y = at(1090, 335)
    p.rect(x, y, 9.6, 8.6, (238, 238, 234))
    p.text(x, y - 1, "R128P", 1.3, 0, (40, 40, 42), False)
    p.text(x, y + 1.2, "72701", 1.3, 0, (40, 40, 42), False)
    p.outline(*at(1246, 360), 5.2, 48)
    for i in range(18):
        for u in (1235, 1257):
            p.disc(*at(u, 156 + i * 24.2), 0.8, (192, 194, 190), 220)
            p.disc(*at(u, 156 + i * 24.2), 0.4, (96, 98, 96))
    p.rect(*at(882, 1145), 16, 10.8, (238, 240, 236))
    x, y = at(890, 1146)
    k = p.k
    p.d.polygon([((x + a) * k, (y + b) * k) for a, b in ((-6.6, 3.4), (-1, -3.4), (0.8, -3.4), (0.8, 3.4), (-1.2, 3.4), (-1.2, 0.4), (-3.8, 3.4))], fill=CARD)  # fmt: skip
    p.rect(x + 2.4, y + 0.2, 1.7, 6.4, CARD, 0.8)
    p.rect(x + 2.6, y - 1.6, 3.6, 1.5, CARD, 0.3)
    p.rect(x + 5.4, y + 1.2, 1.7, 4.4, CARD, 0.8)
    p.disc(x + 5.4, y - 3.4, 1.0, CARD)
    p.text(*at(1272, 800), "PN 109-72700-01", 1.7, 270, bold=False)
    p.text(*at(1247, 862), "© 2000 ATI TECHNOLOGIES INC.", 1.7, 270, bold=False)
    for s, x, y in (("U10", 790, 1183), ("U9", 722, 1183), ("U13", 1015, 1108), ("U12", 1188, 1343), ("U8", 935, 244), ("REG7", 1012, 626), ("REG4", 1178, 616), ("J2", 1290, 432), ("U18", 842, 268), ("REG6", 909, 512)):  # fmt: skip
        p.text(*at(x, y), s, 1.0, 0 if x in (790, 722, 935, 1012, 1178) else 270)
    p.ring(*at(1283, 1364), 3.4, 1.6)
    return p.done()


def converter():
    p = Board(lay.DC, "g4cube_dc", 8, "g4cube_dc", 74)
    p.ground()
    p.smalls()
    for q in lay.DC_PARTS:
        p.chip(q)
    p.rect(25.6, 134, 10, 1.6, (176, 176, 168), 0, 220)
    for i in range(7):
        p.rect(25.6 + (i - 3) * 1.27, 120, 0.7, 3.6, LEG, 0, 220)
    for x, z in ((33.4, 139), (28, 138)):
        p.hole(x, z, 1.8)
    p.disc(18, 124, 2.4, (120, 190, 170))
    p.text(18, 124, "8", 2.6, 90, (24, 60, 50), False)
    p.text(12, 128, "CK9BB4V-0 0038", 1.6, 90, bold=False)
    return p.done()


def converter_under():
    """The side that shows: seen from +x, half a turn round."""
    p = Board(lay.DC, "g4cube_dcb", 8, "g4cube_dcb", 75)
    p.ground()
    p.smalls()
    for q in lay.DC_UNDER:
        p.chip(q)
    p.rect(8, 144 - 90.4, 6.2, 38, (238, 238, 232), 1)
    y = 144 - 106.0
    while y < 144 - 76:
        t = p.rng.choice((0.2, 0.2, 0.4))
        p.rect(8.6, y, 2.6, t, (30, 30, 32))
        y += t + p.rng.choice((0.25, 0.4, 0.6))
    p.rect(8, 144 - 62.6, 7.6, 7, (238, 238, 232), 0.6)
    for x, y in ((22, 38), (26, 34), (12, 32), (16, 32), (12, 27), (16, 27)):
        p.disc(x, y, 0.9, (206, 206, 198), 220)
    p.hole(23, 6.6, 1.8)
    return p.done()


def riser():
    """Riser of the graphics card, 141 x 39 mm; the long side stands upright in the machine."""

    class Size:
        size = (141.0, 39.0)

    p = Board(Size, "g4cube_riser", 5, "g4cube_riser", 76)
    p.ground()
    p.smalls()
    for i in range(60):  # points of the slot
        for j in range(4):
            p.disc(38 + i * 1.6, 24 + j * 1.8, 0.45, (206, 204, 190), 220)
    p.text(20, 6, "820-1101-A", 1.6, bold=False)
    return p.done()


def dimm():
    class Size:
        size = lay.DIMM

    p = Board(Size, "g4cube_dimm", 7, None, 77)
    p.ground()
    for a, b in ((3, 26.5), (30, 65.5), (69, 130.5)):
        p.fingers(a, b, 29.2, 3.2, 1.27)
    for i in range(8):
        x = 9.4 + i * 13 + (12 if i > 3 else 0)
        p.legs(x, 12.4, 10, 22, "h", 0.8, 0.9, 0.36)
        p.rect(x, 12.4, 10, 22, ib.CHIP, 0.2)
        for j, s in enumerate(("LGS", "GM72V66841CT7J", "9907  KOREA")):
            p.text(x + 1.6 - j * 1.8, 12.4, s, 1.2, 90, (150, 152, 150), False)
        for j in range(3):
            p.rect(x - 2.4 + j * 2.6, 25.4, 1.6, 0.9, p.rng.choice(((132, 98, 66), (40, 40, 42))), 0, 60)
    return p.done()


def processor():
    p = Painter(lay.CPU, "g4cube_cpu", 4, None, 78)
    p.ground()
    for i in range(46):
        for j in range(5):
            p.disc(26 + i, 100 + j * 1.6, 0.36, (214, 190, 120), 200)
    for _ in range(260):
        x, y = p.rng.uniform(4, 94), p.rng.uniform(4, 92)
        p.rect(x, y, 1.6, 0.8, p.rng.choice(((132, 98, 66), (40, 40, 42))), 0, 40)
    p.text(40, 94, "820-1109-A  © 2000 APPLE", 1.8, bold=False)
    return p.done()
