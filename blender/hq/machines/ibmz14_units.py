"""What stands in the two frames of the IBM z14: each function puts one kind of drawer on a sheet (ibmz14_shape.Sheet)."""

import geo

from machines import ibmz14_layout as lay

D = lay.RECESS


def battery(s, x, z, y=D):
    s.picture("battery", lay.BATTERY, x, z, y, [(186, 26, 212, 62, 24), (292, 50, 322, 76, 8), (119, 4, 134, 84, 5)])
    s.block(x + 1, x + lay.BATTERY[0] - 1, y + 0.5, y + 60, z + 1, z + lay.BATTERY[1] - 1, "zx_steel2")
    for hx in (9, 606):
        s.handle(x + hx, z + 18, z + 70, y)


def bpr(s, x, z, y=D, loose=False):
    w, h = lay.BPR
    s.picture(
        "bpr",
        lay.BPR,
        x,
        z,
        y,
        [(0, 2, w, 20, 5), (248, 24, 336, h - 6, 12), (363, 5, 380, 22, 16), (209, 5, 237, 17, 9)],
    )
    if not loose:
        s.block(x, x + w, y + 1, y + 50, z + h - 1.6, z + h, "zx_void")


def bulk(s, dz=0, y=D):
    """Bulk power enclosure: controller and distribution cards, the box beside them, its sleeve, the mains sockets."""
    w, h = lay.BPC
    x, z = lay.BPR_X, lay.BPC_Z
    s.m = s.m @ geo.Matrix.Translation((0, 0, dz))
    s.picture(
        "bpc",
        lay.BPC,
        x,
        z,
        y,
        [(42 + i * 42.5 - 15, b + 5, 42 + i * 42.5 + 15, b + 17, 7) for b in (2, 26, 50) for i in range(10)],
    )
    s.block(594, 663, y - 6, y + 60, 1362, 1790, "zx_steel")
    s.block(600, 657, y - 7, y - 5, 1700, 1764, "zx_white")
    s.block(664, 703, y - 30, y + 60, 1440, 1790, "zx_steel2")
    for z in (1470, 1580, 1690, 1770):
        s.rod(683, 0, z, 5, y - 34, y - 29, "zx_bright")
    s.block(97, 100, y - 6, y + 50, 1362, 1792, "zx_steel2")
    s.block(97, 663, y - 6, y + 50, 1789, 1793, "zx_steel2")
    s.picture("inlet", (59, 350), 38, 1423, y - 12)
    s.block(38, 97, y - 11.5, y + 50, 1423, 1773, "zx_black")
    for z in (1660, 1485):  # the mains plugs
        s.rod(68, 0, z, 25, y - 58, y - 12, "zx_black2", n=16)
        s.rod(68, 0, z, 28, y - 34, y - 26, "zx_grey", n=16)


def pcie(s, x, z, y=D, body=70, without=()):
    o = lay.PCIE_X
    w, h = lay.PCIE
    out = [(3, h - 56, 302, h - 2, 30), (312, h - 56, w - 3, h - 2, 30), (12, h - 82, w - 8, h - 60, 36)]
    back = y + 26
    for i, c in enumerate(lay.CARDS):
        if i in without:
            continue
        a = c - o
        if i in lay.FILLED:
            out.append((a, 34, a + 22, 194, 22))
        out += [(a + 1, 20, a + 21, 31, 31), (a + 1, 196, a + 21, 207, 31)]
    for q in lay.SWITCHES:
        out += [(q - o, 20, q - o + 53, 205, 20), (q - o + 8, 22, q - o + 45, 76, 27)]
    out.append((lay.FSP - o, 20, lay.FSP - o + 28, 205, 20))
    holes = [(lay.CARDS[i] - o, 18, lay.CARDS[i] - o + 22, 208) for i in without]
    s.picture("pcie", lay.PCIE, x, z, back, out, holes[0] if holes else None)
    for a, b, c, d in ((0, 4, 0, h), (w - 4, w, 0, h), (0, w, 0, 14), (0, w, h - 3, h)):
        s.block(x + a, x + b, y, y + body, z + c, z + d, "zx_steel2")


def hub(s, x, z, y=D - 14):
    out = []
    for q in (0, 312):
        out += [(q + 40, 8, q + 49, 34, 12), (q + 280, 8, q + 284, 34, 12)]
    s.picture("sch", lay.SCH, x, z, y, out)
    s.block(x, x + lay.SCH[0], y + 0.5, y + 60, z + 1, z + lay.SCH[1], "zx_black")


def server(s, x, z, n, y=D):
    """One of the two flat servers; n is its row in the picture, 0 the lower."""
    w, h = lay.SE
    q = 44 * n
    s.front(x, x + w, z, z + 43, y, s.bit("se", (w, h), (0, q, w, q + 43)))
    for a, b, c, d, e in ((536, 1, 610, 42, 5), (436, 5, 514, 38, 1.5)):
        s.proud(x + a, x + c, z + b, z + d, y - e, y, s.bit("se", (w, h), (a, q + b, c, q + d)))
    s.block(x, x + w, y + 0.5, y + 60, z, z + 43, "zx_black")


def cpc(s, x, z, y=D):
    o = lay.CPC_X
    w, h = lay.CPC
    out = [(j - o, 37, j - o + 37, 170, 12) for j in (49, 91)]
    for i, f in enumerate(lay.FANOUT):
        a = f - o
        out += [(a + 29, 40, a + 36, 167, 27), (a + 4, 144, a + 28, 158, 21)]
        if i < 8:
            out.append((a + 10, 101, a + 27, 136, 13))
    for f in lay.WIDE:
        a = f - o
        out += [(a, 10, a + 35, 138, 10), (a + 2, 14, a + 9, 134, 26)]
    out += [(q - o, 5, q - o + 79, 33, 14) for q in lay.SMP]
    s.picture("cpc", lay.CPC, x, z, y + 14, out)
    s.block(x + 507, x + w, y - 22, y + 14, z + 150, z + 152, "zx_zinc")
    for a, b in ((0, 2.5), (w - 2.5, w)):
        s.block(x + a, x + b, y, y + 60, z, z + h, "zx_steel2")
    s.block(x, x + w, y + 2, y + 60, z + h - 2, z + h, "zx_steel2")
    for a in (607, 641):  # the two water couplings
        s.rod(x + a - o, 0, z + 161, 9, y - 16, y + 14, "zx_black2", n=10)


def cheek(s, z, y=D):
    """Bracket at the right of each processor drawer, blue-edged, that carries its cooling hose."""
    s.block(705, 719, y - 30, y + 40, z + 6, z + 166, "zx_zinc")
    s.block(704, 722, y - 36, y - 30, z + 20, z + 34, "zx_blue")
    s.block(704, 722, y - 36, y - 30, z + 120, z + 134, "zx_blue")
    s.block(704, 708, y - 36, y - 30, z + 34, z + 120, "zx_blue")
    s.block(716, 722, y - 36, y - 30, z + 34, z + 120, "zx_blue")


def coupling(s, x, z, y, down=True):
    """Blue quick connector of a pump with its yellow ring; the hose starts behind it."""
    s.rod(x, 0, z, 30, y - 92, y + 6, "zx_blue", n=16)
    s.rod(x, 0, z, 33, y - 96, y - 88, "zx_blue2", n=16)
    s.rod(x, 0, z, 24, y - 112, y - 96, "zx_black2", n=14)
    return (x, y - 112, z)


def pump(s, i, y=D + 66):
    w, h = lay.RPU
    x = lay.PUMPS[i]
    s.picture(f"pump{i + 1}", lay.RPU, x, lay.RPU_Z, y, [(8, z, 26, z + 14, 8) for z in (350, 306, 284, 238)])
    s.block(x, x + w, y + 0.5, y + 60, lay.RPU_Z, lay.RPU_Z + h, "zx_steel2")


def pump_bay(s, y=D + 66):
    s.picture("nopump", (lay.BLANK[1], lay.RPU[1]), lay.BLANK[0], lay.RPU_Z, y + 8)
    s.block(27, 721, y - 100, y + 40, 108, 158, "zx_steel2")
    s.block(27, 721, y - 104, y - 100, 100, 146, "zx_black")
    s.block(40, 150, y + 6, y + 60, 160, 735, "zx_black")


def cooling(s, x, z, y=D):
    """A processor drawer from behind."""
    out = []
    for q in (4, 267):
        out += [(q, 4, q + 248, 72, 40), (q, 74, q + 248, 91, 30)]
    s.picture("cpc_rear", lay.CPCR, x, z, y + 14, out)
    for q in (4, 267):  # plug, latch and handle of each supply
        s.block(x + q + 13, x + q + 43, y - 50, y - 26, z + 12, z + 46, "zx_black2")
        s.block(x + q + 15, x + q + 41, y - 51, y - 50, z + 38, z + 44, "zx_red" if q < 100 else "zx_white")
        s.block(x + q + 208, x + q + 226, y - 40, y - 26, z + 10, z + 34, "zx_white")


def blower(s, i, y=D):
    """A radiator blower with its motor drive."""
    w, h = lay.MDA
    x, z = lay.MDAS[i]
    s.picture(
        "mda", lay.MDA, x, z, y + 10, [(176, 6, w - 6, h - 6, 36), (126, 96, 134, h - 20, 12), (142, 62, 170, 92, 2)]
    )
    s.block(x, x + w, y + 10.5, y + 60, z, z + h, "zx_steel2")


def blower_bay(s, y=D):
    s.block(360, 690, y + 20, y + 24, 190, 440, "zx_steel")
    for x, z in ((380, 210), (670, 210), (380, 420), (670, 420)):
        s.rod(x, 0, z, 4, y + 17, y + 20, "zx_blue")
    s.block(27, 721, y - 34, y + 50, 700, 716, "zx_black2")
    s.block(40, 710, y - 46, y - 2, 446, 452, "zx_steel")
    s.block(27, 721, y - 30, y + 50, 108, 180, "zx_steel2")
