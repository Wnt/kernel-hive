"""Where the parts of the Onyx2 boards stand. a = mm from the panel inwards, h = mm up from the foot of the board, then width along a,
height, and how far the part rises. Read off SGI's figures 3-19, 3-20, 3-38 and 3-44 (service manual 108-0155-003): SCALED on the
403 mm of a panel that the photos give; what no figure shows is marked ESTIMATED."""

from dataclasses import dataclass, field


@dataclass
class Board:
    w: float
    h: float
    parts: list = field(default_factory=list)
    plugs: list = field(default_factory=list)  # connectors at the midplane edge: height of the middle, length


DEPTH = 230.0  # figure 3-19: 305 of the 536 units that are 403 mm
H = 402.0


def _node():
    a = lambda px: (px - 1178) * 0.752  # noqa: E731
    h = lambda py: (648 - py) * 0.752  # noqa: E731
    p = []
    for x in (1202, 1216, 1230, 1244, 1272, 1286, 1300, 1314, 1343, 1357, 1371, 1385, 1413, 1427, 1441, 1455):
        p.append(("dimm", a(x), h(250), 7.4, 165, 9))
    for x in (1202, 1216, 1230, 1244, 1270, 1284, 1298, 1312):
        p.append(("dimm", a(x), h(448), 7.4, 85, 9))
    for x in (1258, 1328, 1399):
        p += [("chip", a(x), h(y), 7, 20, 2.4) for y in (212, 241, 272, 305, 338)]
    p += [("chip", a(1258), h(y), 6, 14, 2.4) for y in (412, 437, 462, 486)]
    p += [("fins", a(1379), h(448), 82, 85, 22), ("bar", 115, h(368), 222, 8, 14), ("bar", 115, h(520), 222, 6, 10)]
    p += [("can", a(x), h(534), 11, 11, 12) for x in (1210, 1226, 1242, 1275, 1296, 1313, 1331, 1350, 1368, 1387, 1406, 1424, 1443)]
    p += [("can", a(x), h(133), 12, 12, 13) for x in (1258, 1328, 1399)]
    return Board(DEPTH, H, p, [(h(452), 100)])


def _ge():
    p = []
    for i in range(4):  # finned heat sinks and bare packages change places from row to row
        h = 268 - 66 * i
        p += [("fins", 42 if i % 2 == 0 else 106, h, 50, 56, 20), ("pga", 106 if i % 2 == 0 else 42, h, 34, 34, 3)]
        p += [("sinkp", 170, 296 - 74 * i, 34, 34, 14)]
    p += [("chip", 22 + 26 * i, 326 + 14 * (i % 2), 15, 9, 2.4) for i in range(7)]
    p += [("chip", 204, 60 + 22 * i, 9, 15, 2.4) for i in range(12)]
    p += [("cap", 72 + 10 * i, 372 - 10 * j, 7, 7, 8) for i in range(4) for j in range(2)]
    p += [("chip", 166 + 15 * i, 36 + 10 * j, 11, 6, 2) for i in range(3) for j in range(4)]
    return Board(DEPTH, H, p, [(352, 80), (228, 90), (110, 90)])


def _rm():
    p = [("fins2", 36 + 47 * i, 338 - 26.5 * j, 42, 18, 12) for j in range(12) if j % 4 != 3 for i in range(4)]
    p += [("chip", 30 + 25 * i, 338 - 26.5 * j, 16, 12, 2.4) for j in (3, 7, 11) for i in range(7)]
    p += [("chip", 210, 30 + 19 * i, 8, 13, 2.2) for i in range(18)]
    p += [("cap", 134 + 10 * i, 378 - 9 * j, 7, 7, 8) for i in range(5) for j in range(2)]
    return Board(DEPTH, H, p, [(334, 90), (90, 120)])


def _dg():
    p = [("pga", 34, 360 - 50 * i, 36, 36, 3) for i in range(7)]
    p += [("chip", 82 + 21 * i, 370 - 21 * j, 14, 13, 2.4) for i in range(4) for j in range(9)]
    p += [("chip", 72 + 18 * i, 170 - 13 * j, 12, 7, 2) for i in range(6) for j in range(6)]
    p += [("pga", 184, 330 - 52 * i, 30, 30, 3) for i in range(3)] + [("cap", 150 + 11 * i, 60 - 11 * j, 8, 8, 9) for i in range(5) for j in range(3)]
    return Board(DEPTH, H, p, [(338, 86), (110, 110)])


def _ktown():
    p = [("chip", 150, 352, 22, 22, 3), ("chip", 150, 206, 22, 22, 3), ("bar", 115, 318, 222, 6, 8), ("bar", 115, 210 - 40, 222, 6, 8), ("bar", 115, 236, 222, 6, 8)]
    p += [("cap", 40 + 10 * (i % 2), 330 + 16 * i, 7, 7, 8) for i in range(3)] + [("cap", 128 + 12 * (i % 3), 268 + 9 * i, 7, 7, 8) for i in range(6)]
    p += [("cap", 128 + 12 * (i % 3), 66 + 11 * (i // 3), 7, 7, 8) for i in range(8)]
    return Board(DEPTH, H, p, [(352, 80), (206, 90)])


def _io6():  # ESTIMATED: no figure shows the component side of the BaseIO board
    p = [("sinkp", 150, 74, 36, 36, 14), ("chip", 70, 84, 24, 24, 3), ("chip", 104, 84, 24, 24, 3), ("chip", 70, 40, 20, 14, 3), ("chip", 104, 40, 28, 14, 3), ("chip", 146, 30, 20, 20, 3), ("cap", 190, 92, 8, 8, 9), ("cap", 190, 78, 8, 8, 9), ("chip", 188, 40, 12, 20, 2.4)]
    return Board(DEPTH, 112, p, [(56, 78)])


def _xtown():  # ESTIMATED like it
    p = [("chip", 160, 74, 26, 26, 3), ("cap", 110, 100, 7, 7, 8), ("cap", 110, 88, 7, 7, 8), ("cap", 110, 60, 7, 7, 8), ("chip", 60, 74, 14, 10, 2.4)]
    return Board(DEPTH, 148, p, [(74, 78)])


BOARDS = {"node": _node(), "ge": _ge(), "rm": _rm(), "dg": _dg(), "ktown": _ktown(), "io6": _io6(), "xtown": _xtown()}

# midplanes: x from the left edge as one looks at them from the rear, height of the middle above the foot, length of the connector
WIDE, GFX_H, CPU_H = 446.0, 416.0, 478.0
_g = lambda px: (px - 1910) * 446 / 430  # noqa: E731 figure 3-38, its trapezoid taken straight
GFX_PLUGS = [(_g(x), 416 * 0.80, 84) for x in (1973, 2020, 2045, 2158, 2204, 2250, 2296, 2322)]
GFX_PLUGS += [(_g(x), 416 * 0.55, 78) for x in (1933, 1956, 1980, 2002, 2024, 2110, 2133, 2156, 2179, 2202, 2222, 2270)]
GFX_PLUGS += [(_g(x), 416 * 0.29, 78) for x in (1940, 1962, 1984, 2006, 2028, 2048, 2111, 2134, 2157, 2178, 2199, 2220, 2242, 2264, 2284, 2310)]
_c = lambda px: (px - 125) * 0.582  # noqa: E731 the board slots of the photo
CPU_PLUGS = [(_c(x), 478 - 170, 100) for x in (214, 310, 404, 498)] + [(_c(x), 478 - 90, 78) for x in (560, 640, 696, 743, 790, 837)] + [(_c(x), 478 - 300, 78) for x in (572, 646, 696, 743, 790, 837)]
