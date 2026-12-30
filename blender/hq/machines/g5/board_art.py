"""The boards of the Power Mac G5 drawn from the tables in `g5_layout`."""

from machines.indy import board_art as ib
from machines.indy.board_art import GOLD, LEG, mix, Painter, SILK
from machines.g5 import layout as lay
from machines.fuel.board_art import can
from machines.o2.board_art import Board

BLUE, POUR, GREEN = (20, 42, 72), (30, 88, 128), (28, 82, 52)
TAN, YELLOW = (206, 176, 112), (214, 206, 122)

ib.POINTS.update(lay.points())
for _n, _c in (("g5_main", BLUE), ("g5_card", (92, 34, 38)), ("g5_cpu", GREEN), ("g5_dimm", (26, 88, 52))):
    ib.MASK[_n], ib.RIM[_n] = _c, mix(_c, (120, 150, 170) if _n == "g5_main" else (180, 190, 90), 0.4)
for _n, _c in {"tin": (186, 180, 160), "pale": (214, 216, 212), "iron": (62, 62, 66), "chip": ib.CHIP, "tant": (196, 150, 60)}.items():  # fmt: skip
    ib.PLAIN.setdefault(_n, _c)

# brighter copper areas, in pixels of the photo
POURS = [
    [(785, 428), (930, 434), (985, 450), (985, 486), (890, 482), (826, 470), (800, 450)], [(782, 470), (825, 470), (825, 510), (782, 510)], [(722, 575), (770, 580), (790, 610), (722, 625)],
    [(912, 736), (1003, 736), (1003, 880), (976, 905), (926, 878), (926, 760)], [(866, 940), (905, 925), (962, 922), (966, 990), (1004, 1022), (990, 1030), (957, 1000), (952, 930), (938, 932), (938, 1010), (924, 1010), (924, 940), (880, 945)],
    [(1246, 962), (1290, 962), (1322, 988), (1420, 1000), (1430, 1045), (1372, 1062), (1286, 1060), (1282, 998), (1246, 992)], [(1200, 742), (1218, 742), (1280, 806), (1306, 806), (1298, 814), (1272, 814)],
    [(1346, 826), (1392, 822), (1396, 842), (1342, 842)], [(1402, 740), (1440, 735), (1446, 760), (1400, 870), (1392, 850)], [(466, 830), (512, 826), (570, 860), (568, 870), (512, 892), (468, 892)],
    [(1448, 528), (1486, 528), (1486, 542), (1418, 540), (1420, 522)], [(1486, 430), (1514, 436), (1512, 460), (1486, 456)], [(570, 415), (640, 415), (640, 445), (570, 440)],
]  # fmt: skip
# bundles of parallel tracks: way in pixels, how many, how far apart
RUNS = [
    ([(560, 890), (640, 878), (700, 866), (830, 862)], 9, 2.6), ([(712, 900), (712, 882), (820, 880)], 4, 3), ([(792, 640), (792, 530), (826, 498), (920, 498), (960, 520)], 16, 2.6),
    ([(870, 520), (910, 520), (936, 550), (960, 620), (1000, 640)], 12, 2.6), ([(1010, 822), (1090, 826), (1160, 880), (1220, 884), (1330, 980), (1400, 985)], 10, 2.4), ([(1128, 800), (1128, 852)], 3, 5),
    ([(1146, 806), (1146, 852)], 4, 4), ([(1192, 800), (1194, 850), (1240, 890)], 5, 2.4), ([(1330, 760), (1306, 806), (1330, 880), (1392, 910), (1410, 925)], 5, 2.6), ([(1110, 1062), (1240, 1072), (1280, 1040)], 4, 3),
    ([(480, 780), (560, 790), (600, 775)], 8, 3), ([(700, 790), (760, 800), (830, 786)], 8, 3), ([(600, 935), (640, 945), (840, 942)], 10, 2.4), ([(1066, 470), (1066, 600), (1050, 640)], 5, 2.6),
]  # fmt: skip


def _points(p, x, y, s, rng):
    """What shows of a chip on the far side: a field of solder points and small capacitors round its middle."""
    n = int(s / 1.5)
    for i in range(n):
        for j in range(n):
            if rng.random() < 0.82:
                u, v = x + (i - n / 2) * 1.5, y + (j - n / 2) * 1.5
                if rng.random() < 0.45:
                    a = (1.5, 0.7) if rng.random() < 0.5 else (0.7, 1.5)
                    p.rect(u, v, *a, (190, 186, 168), 0, 150)
                    p.rect(u, v, a[0] * 0.5, a[1] * 0.5, (120, 96, 70))
                else:
                    p.via(u, v, 0.32)


def main_board():
    p = Board(lay.MAIN, "g5_main", 5.4, "g5_main", 61)
    p.ground()
    at, r = lay.page, p.rng
    for q in POURS:
        p.d.polygon([tuple(c * p.k for c in at(*v)) for v in q], fill=POUR)
    tone = mix(BLUE, (92, 140, 176), 0.42)
    for way, n, gap in RUNS:
        for i in range(n):
            p.line([at(x + i * gap * 0.4, y + i * gap) for x, y in way], tone, 0.26)
    for b in lay.BANKS:
        for y in b:
            p.shadow(*at(666.5, y), 146, 8.4, 0.7)
    for y in lay.PCI:
        p.shadow(*at(1271.5, y), 140, 10, 0.6)
    p.shadow(*at(1270, lay.AGP[2]), 118, 9, 0.7)
    for x, y, s in lay.PAD:
        _points(p, *at(x, y), s, r)
    x, y = at(*lay.PAD[0][:2])  # the one with a window of copper bars
    p.rect(x, y, 13, 13, BLUE)
    p.outline(x, y, 13, 13, 0, (150, 150, 140), 0.8)
    for i in range(6):
        p.rect(x + (i - 2.5) * 1.8, y, 1.0, 8.4, (158, 156, 140), 0, 120)
    p.smalls()
    for x, y in lay.HOLES:
        p.hole(*at(x, y), 1.7)
    for x, y in ((979, 921), (1291, 874), (1240, 942), (1135, 992)):  # crosses of five holes
        for a, b in ((0, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            p.hole(at(x, 0)[0] + a * 2.4, at(0, y)[1] + b * 2.4, 0.7)
    for q in lay.PARTS:
        p.chip(q)
    for x, y in ((615, 1066), (636, 1066)):  # empty places by the power button
        for i in range(12):
            p.rect(at(x, 0)[0], at(0, y)[1] + (i - 5.5) * 1.1, 2, 0.6, (190, 186, 168), 0, 180)
    x, y = at(*lay.CHOKE[:2])
    p.rect(x, y, 12.4, 12.4, (36, 36, 38), 1.4)
    p.disc(x, y, 5.4, (120, 116, 108), 60)
    for x, y, c in lay.CANS:
        can(p, *at(x, y), c, False)
        p.d.chord([v * p.k for v in (at(x, y)[0] - c * 0.94, at(x, y)[1] - c * 0.94, at(x, y)[0] + c * 0.94, at(x, y)[1] + c * 0.94)], 60, 170, fill=(150, 56, 48))  # fmt: skip
    for q in lay.POSTS:
        p.ring(*at(*q), 4.0, 1.8)
    x, y = at(740, 859.3)
    p.rect(x, y, 46, 5.4, (230, 230, 224), 0.8)
    for i in range(60):
        p.rect(x - 15 + i * 0.5, y - 0.8, r.choice((0.16, 0.3)), 2, (30, 30, 32))
    p.text(x, y + 1.6, "630-6592", 1.3, 0, (40, 40, 42), False)
    p.text(*at(1441, 884), "APPLE COMPUTER INC.", 1.6, bold=False)
    p.text(*at(1441, 890), "820-1592-A  © 2004", 1.6, bold=False)
    p.text(*at(488, 467), "UMT 2MV 94V-0", 2.0, bold=False)
    p.text(*at(692, 1075), "PMU RESET", 1.2, bold=False)
    for _ in range(420):
        u, v = r.uniform(12, 405), r.uniform(6, 260)
        p.text(u, v, f"{r.choice('CCCRRRLQ')}{r.randint(100, 1990)}", 0.85, r.choice((0, 0, 90)), bold=False)
    return p.done()


def graphics_card():
    p = Board(lay.CARD, "g5_card", 5.4, "g5_card", 62)
    p.ground()
    p.smalls()
    p.fingers(24, 64, 103, 5, 1.0)
    p.fingers(68, 108, 103, 5, 1.0)
    for q in lay.CARD_PARTS:
        p.chip(q)
    for x, y, c in lay.CARD_CANS:
        can(p, x, y, c, False)
    p.text(136, 84, "ATI", 5)
    p.text(136, 90, "109-A13400-00", 2)
    for q in ((4, 4), (164, 4), (164, 80)):
        p.ring(*q, 3, 1.5)
    return p.done()


def processor_board():
    """Under side of the processor board: the field of contacts, capacitors, two copper plates."""
    p = Board(lay.CPU, "g5_cpu", 5.4, "g5_cpu", 63)
    p.ground()
    p.smalls()
    p.rect(22, 44, 17, 43, (196, 200, 204), 1)
    p.rect(22, 44, 15, 39, (186, 146, 84), 0.4)
    for i in range(12):
        for j in range(31):
            p.disc(22 + (i - 5.5) * 1.2, 44 + (j - 15) * 1.24, 0.42, (232, 206, 140), 200)
    p.rect(35, 44, 4, 38, (232, 232, 228), 0.4)
    for i in range(46):
        p.rect(34.6, 27 + i * 0.72, 2, p.rng.choice((0.2, 0.4)), (30, 30, 32))
    _points(p, 74, 44, 24, p.rng)
    for s in (-1, 1):
        for i in range(12):
            for j in range(2):
                p.rect(52 + i * 3.6, 44 + s * (20 + j * 5.4), 1.8, 3.4, (150, 122, 92), 0, 60)
                p.rect(52 + i * 3.6, 44 + s * (20 + j * 5.4) - 1.6, 1.8, 0.6, (206, 204, 196), 0, 200)
    for i in range(18):
        for x in (98, 104):
            p.rect(x, 12 + i * 3.7, 3.4, 1.8, (150, 122, 92), 0, 60)
    for s in (-1, 1):
        p.rect(121, 44 + s * 21, 26, 34, (196, 118, 60), 1, 170)
        p.hole(121, 44 + s * 24, 1.4)
        p.text(142, 44 + s * 24, "SC" if s < 0 else "W 1A", 4, 90, SILK, False)
    p.rect(122, 44, 40, 6.6, (206, 208, 206), 1, 40)
    p.rect(122, 44, 34, 2.4, (190, 112, 60), 1, 100)
    for q in ((8, 6), (8, 82), (46, 6), (46, 82), (104, 5), (104, 83), (142, 6), (142, 82)):
        p.ring(*q, 4, 1.8)
    return p.done()


def dimm():
    class Size:
        size = lay.DIMM

    p = Painter(Size, "g5_dimm", 5.4, None, 64)
    p.ground()
    w, h = lay.DIMM
    fingers = Board.fingers.__get__(p)
    fingers(3, 68, h - 1.8, 3.2, 1.27)
    fingers(72, 131, h - 1.8, 3.2, 1.27)
    for i in range(8):
        x = 13 + i * 13.2 + (8 if i > 3 else 0)
        p.legs(x, 13, 10.2, 18, "v", 0.65, 1.1, 0.3)
        p.rect(x, 13, 10.2, 18, ib.CHIP, 0.2)
        for v in (-4, -1.6, 0.8):
            for j in range(6):
                p.rect(x + (j - 2.5) * 1.2, 13 + v, p.rng.uniform(0.5, 1.0), 0.9, (108, 110, 108))
        p.rect(x + 6.6, 18, 0.9, 1.7, LEG, 0, 160)
    p.rect(98, 8, 34, 10, (232, 232, 230), 0.6)
    for i in range(44):
        p.rect(84 + i * 0.64, 5.6, p.rng.choice((0.2, 0.36)), 3, (30, 30, 32))
    p.text(98, 10.6, "PC3200U-30330  256MB", 1.6, 0, (40, 40, 42), False)
    return p.done()


def modem():
    p = Painter(lay.MODEM, "g5_cpu", 5.4, None, 65)
    p.ground()
    p.rect(27, 15.5, 52, 29, (30, 30, 34), 0.6, 20)
    p.rect(25, 16, 44, 7, (232, 232, 228), 0.6)
    for i in range(54):
        p.rect(9 + i * 0.6, 14.6, p.rng.choice((0.2, 0.36)), 3, (30, 30, 32))
    p.text(25, 18.6, "630-6385", 1.5, 0, (40, 40, 42), False)
    for i in range(3):
        p.rect(49 + i * 2.4, 3, 1.6, 2.6, (206, 150, 60))
    return p.done()


def contacts():
    """Mating face of a board connector, 15 x 39 mm."""

    class Size:
        size = (15.4, 39.0)

    p = Painter(Size, "g5_cpu", 8, None, 66)
    p.rect(7.7, 19.5, 15.4, 39, TAN)
    for i in range(12):
        p.rect(7.7 + (i - 5.5) * 1.14, 19.5, 0.36, 35, (146, 116, 66))
        for j in range(28):
            p.rect(7.7 + (i - 5.5) * 1.14 + 0.5, 19.5 + (j - 13.5) * 1.25, 0.3, 0.5, GOLD, 0, 200)
    return p.done()
