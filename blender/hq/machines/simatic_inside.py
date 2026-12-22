"""Boards, drive and small parts inside the SIMATIC IPC427C.

Positions are read off the straight view from above on page 115 of the manual: `at` turns its pixels into case
millimetres. Heights are estimates from the oblique pictures (pages 64-77). Chips are blank: no maker's marks.
"""

import random

import bits
import geo

ZM, ZP = 25.0, 12.0  # tops of the main board and of the power supply's board


def at(px, py):
    return 262 - (px - 318) / 5.96, (py - 155) / 5.95


def span(x0, y0, x1, y1):
    (a, b), (c, d) = at(x1, y0), at(x0, y1)
    return (a + c) / 2, (b + d) / 2, abs(c - a), abs(d - b)


def main_board(k):
    k.at()
    k.box(171, 124, 1.6, "pcbedge", 165.5, 66, ZM - 1.6, top="main", floor=True)

    def part(px, h, col, top=None, z=ZM):
        x, y, w, d = span(*px)
        k.at().box(w, d, h, col, x, y, z, top)

    # the 208-pin bridge chip, its pins as four strips
    k.at().box(28, 28, 3.2, "chipgrey", 232.8, 59, ZM + 0.4, "bridge")
    for s in (-1, 1):
        k.box(26, 1.3, 0.5, "metal", 232.8, 59 + s * 14.6, ZM)
        k.box(1.3, 26, 0.5, "metal", 232.8 + s * 14.6, 59, ZM)
    for px in ((730, 320, 780, 375), (875, 315, 922, 360), (382, 345, 428, 395)):
        part(px, 1.6, "chipgrey", "chip_a")
        x, y, w, d = span(*px)
        for s in (-1, 1):
            k.box(w * 0.86, 0.9, 0.4, "metal", x, y + s * (d / 2 + 0.4), ZM)
            k.box(0.9, d * 0.86, 0.4, "metal", x + s * (w / 2 + 0.4), y, ZM)
    for px in ((740, 700, 775, 745), (770, 780, 810, 815)):
        part(px, 1.6, "chip", "chip_b")
    for px in ((818, 465, 843, 510), (853, 458, 897, 483), (848, 490, 873, 535), (1105, 318, 1147, 343), (1092, 430, 1135, 455), (1092, 458, 1135, 485),
               (1207, 438, 1250, 463), (1182, 468, 1225, 495), (1342, 480, 1387, 507), (1342, 510, 1387, 537), (1342, 540, 1387, 567), (670, 763, 697, 808),
               (717, 755, 743, 800), (863, 865, 888, 892), (893, 865, 918, 892)):  # fmt: skip
        x, y, w, d = span(*px)
        k.at().box(w, d, 2.9, "tantal", x, y, ZM + 0.1)
        long = w > d
        for s in (-1, 1):
            k.box(0.6 if long else d * 0.5, w * 0.5 if not long else 2.2, 1.6, "tantal_end", x + (s * w / 2 if long else 0), y + (0 if long else s * d / 2), ZM)
    for px in ((1265, 400, 1317, 458), (1252, 622, 1305, 690)):
        x, y, w, d = span(*px)
        k.at().box(w, d, 4.4, "chip", x, y, ZM + 0.2, "chip_b")
        k.box(2.2, d * 0.7, 2.4, "wire_red", x + w / 2, y, ZM + 0.8)
    part((618, 327, 700, 357), 4.6, "red_hdr")
    x, y, w, _ = span(618, 327, 700, 357)
    for i in range(10):
        k.at().box(0.5, 0.5, 5.6, "gold", x + (i % 5 - 2) * 2.54, y + (i // 5 - 0.5) * 2.2, ZM)
    # memory in its slanted socket
    k.at().box(70, 5.5, 4.6, "cream", 146, 100.2, ZM)
    for s in (-1, 1):
        k.box(1.5, 28, 3.4, "cream", 146 + s * 35, 86, ZM)
        k.box(0.5, 9, 5.0, "metal", 146 + s * 34, 74, ZM)
    k.at(146, 84.5, ZM + 2.6, rz=180, rx=-4).box(67.6, 30, 1.0, "green", top="sodimm", floor=True)
    # PC/104 stack-through connector: 4 rows of 30 as one block with its holes
    k.at().box(60, 8.6, 10, "cream", 140, 114, ZM)
    for r in range(4):
        for i in range(30):
            x, y, z = 140 + (i - 14.5) * 1.98, 114 + (r - 1.5) * 2.0, ZM + 10.02
            k.quad([(x + a * 0.5, y + b * 0.5, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (*k.uv["dark"], *k.uv["dark"]))
    for px, py in ((818, 345), (1285, 343), (835, 848), (1265, 850)):
        x, y = at(px, py)
        k.at(x, y, ZM).tube([(2.6, 0), (2.6, 10), (1.5, 10), (1.5, 6, "dark")], "metal", n=6)
    for px, py in ((1175, 440), (1350, 678)):
        x, y = at(px, py)
        k.at(x, y, ZM).tube([(2.2, 0), (2.2, 5.2), (2.9, 5.2), (2.9, 6.8), (2.2, 7.2)], "metal", n=12)
        for i in range(4):
            k.tube([(2.7, 0.6 + i * 1.2), (2.7, 1.2 + i * 1.2)], "bare", n=12)
    # CompactFlash socket with its ejector
    k.at().box(45, 9, 6.2, "black", 229, 98, ZM + 0.2)
    for s in (-1, 1):
        k.box(2.6, 30, 5.2, "black", 229 + s * 21.6, 113, ZM + 0.2)
    k.box(40, 1.2, 0.9, "black", 229, 126, ZM + 0.2)
    k.at().box(41, 5.5, 0.6, "metal", 230, 95.5, ZM + 7.4)
    k.box(24, 5.5, 0.6, "metal", 224, 90, ZM + 7.4)
    k.at(214, 90, ZM + 8.1, rz=-16).box(24, 5, 0.6, "metal")
    for x, y, w, d in ((238, 95.5, 5, 2.4), (229, 95.5, 3, 2.4), (221, 94.5, 4, 2.6), (228, 90, 4, 2), (219, 89.6, 5, 1.6)):
        k.at().box(w, d, 0.05, "dark", x, y, ZM + (8.0 if x > 222 else 8.72))
    k.box(5, 5, 7.8, "metal", 246, 93, ZM)
    for i in range(24):
        k.at().box(0.5, 2.0, 0.3, "gold", 229 + (i - 11.5) * 1.6, 92.6, ZM)
    # 12-way power inlet, plug and lead bundle
    k.at().box(5, 17, 8.8, "black", 85, 113, ZM)
    for i in range(6):
        for h in (2.6, 6.4):
            k.at().box(6, 0.7, 0.7, "bare", 90, 105.5 + i * 3, ZM + h)
    # below the board: what the port slots show between it and the heat sink
    k.at().box(34, 34, 6.2, "chipgrey", 131, 66, 18, floor=True)
    for x, y, w in ((122, 12, 6.5), (134.5, 14, 6.5), (146, 30, 6.5)):
        k.box(w, 4, 2.8, "tantal", x, y, ZM - 4.4, floor=True)
    r = random.Random(3)
    for _ in range(26):
        x, y = r.uniform(84, 176), r.uniform(8, 125)
        if not (112 < x < 150 and 48 < y < 84):
            k.box(r.uniform(2, 7), r.uniform(2, 7), 1.8, r.choice(("chip", "chipgrey", "metal", "chip")), x, y, ZM - 3.4, floor=True)
    # yellow test and blue port stickers on the connector cans, seen through the top slots
    k.at().quad([(186, 15.8, 36.95), (168.8, 15.8, 36.95), (168.8, 10.2, 36.95), (186, 10.2, 36.95)], "tested")
    k.quad([(205, 15, 36.95), (192, 15, 36.95), (192, 8.4, 36.95), (205, 8.4, 36.95)], "bluetag")
    k.quad([(124.8, 1.8, 40.9), (160, 1.8, 40.9), (160, 16, 40.9), (124.8, 16, 40.9)], "usbcan")


def toroid(k, x, y, z, big, small, axis, core, wire, turns):
    """Wound ring: a square-section core with its turns of wire as thin boxes round it."""
    import math

    n = 16
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        ln = 2 * big * math.tan(math.pi / n) + 0.3
        if axis == "z":
            k.at(x + big * math.cos(a), y + big * math.sin(a), z - small, rz=math.degrees(a)).box(2 * small, ln, 2 * small, core, floor=True)
        else:  # upright, its hole looking to the ports
            k.at(x + big * math.cos(a), y, z + big * math.sin(a), ry=-math.degrees(a)).box(2 * small, 2 * small, ln, core, z=-ln / 2, floor=True)
    for i in range(turns):
        a = 2 * math.pi * i / turns
        q = small + 0.35
        if axis == "z":
            k.at(x + big * math.cos(a), y + big * math.sin(a), z - q, rz=math.degrees(a)).box(2 * q, 0.8, 2 * q, wire, floor=True)
        else:
            k.at(x + big * math.cos(a), y, z + big * math.sin(a), ry=-math.degrees(a)).box(2 * q, 2 * q, 0.8, wire, z=-0.4, floor=True)


def supply(k):
    k.at().box(73, 122, 1.6, "pcbedge", 42.5, 66, ZP - 1.6, top="psub", floor=True)
    # behind the ports: varistors, wound chokes, the red film capacitor
    for x in (33.4, 39.4):
        k.at(x, 9, 25.5).tube([(6.5, -1.6), (8, -0.9), (8, 0.9), (6.5, 1.6)], "disc_blue", "x", 16)
    rings = [(3.1 + 0.9 * (i % 2), 1.0 + 0.62 * i, "wire_red" if i % 2 else "dark") for i in range(36)]
    k.at(50, 12.5, ZP).tube(rings, "wire_red", n=14)
    k.at().box(6.6, 9, 14, "box_red", 57.4, 15, ZP)
    toroid(k, 73, 13, 21, 5.6, 1.9, "y", "disc_blue", "copper", 14)
    for x, y in ((9.5, 9), (15.5, 11)):
        k.at(x, y, ZP).can(9, 21, "canbrown", z=0.4)
    k.at().box(8, 14, 8, "cangrey", 14.6, 10, 1.6 + 1.5)
    x, y = at(1460, 352)
    toroid(k, x, y, 31, 5.4, 2.0, "z", "dark", "copper", 22)
    x, y, w, d = span(1580, 315, 1655, 400)
    k.at().box(w, d, 13, "red", x, y, ZP)
    for i in range(5):
        k.box(w + 0.8, 1.3, 13.6, "wire_red" if i % 2 else "darkgreen", x, y + (i - 2) * 2.7, ZP)
    for py in (478, 583, 708):
        x, y = at(1463, py)
        k.at(x, y, ZP).can(15.4, 26, "canbrown", z=0.4)
        k.box(14, 0.3, 0.06, "slate", z=26.42)
        k.box(0.3, 14, 0.06, "slate", z=26.42)
    x, y, w, d = span(1565, 425, 1640, 550)
    k.at().box(w, d, 19, "chip", x, y, ZP)
    x, y, w, d = span(1545, 560, 1690, 760)
    k.at().box(w, d, 6, "black", x, y, ZP)
    k.box(w * 0.94, d * 0.3, 20, "black", x, y - d * 0.33, ZP)
    k.box(w * 0.94, d * 0.3, 20, "black", x, y + d * 0.33, ZP)
    k.box(w * 0.7, d * 0.62, 18, "tape", x, y, ZP, taper=1.6)
    for i, (px, py) in enumerate(((1560, 800), (1630, 830), (1700, 860), (1640, 445))):
        x, y = at(px, py)
        k.at(x, y, ZP).can((8, 8, 6.3, 5)[i], (13, 13, 11, 10)[i], ("teal", "canbrown", "black", "black")[i])
    # label on its raised plate over the outer edge, turned to read from the side
    x, y, w, d = span(1690, 312, 1808, 825)
    k.at().box(w, d, 1.2, "metal", x, y, 34.6, floor=True)
    for q in (-1, 1):
        k.box(w * 0.8, 1.4, 22.8, "metal", x, y + q * (d / 2 - 3), ZP)
    a, b, z = w / 2 - 0.6, d / 2 - 0.6, 35.86
    k.quad([(x + a, y + b, z), (x + a, y - b, z), (x - a, y - b, z), (x - a, y + b, z)][::-1], "psu")
    # loose leads from the supply to the board
    for i in range(12):
        y0 = 105 + (i % 6) * 3
        z0 = ZM + (2.6 if i < 6 else 6.4)
        k.at().wire([(83, y0, z0), (74, y0 + 1, z0 + 3), (62 - i * 0.7, 112 - i % 5, z0 + 5), (44 - i, 106 + (i % 4) * 2.5, 30 - i * 0.4),
                     (33 - i % 5, 108 + (i % 6) * 1.7, 22), (30 - i % 5, 110 + (i % 6) * 1.7, ZP)], 0.85, "black", 5)  # fmt: skip


def drive(m, uv, rects):
    """2.5 inch disk in its holder; it leaves through the rear once the panel is off."""
    k = bits.Kit(uv, rects)
    x, y = 222, 77
    k.at().box(70, 100, 6.4, "hddbody", x, y, 7.2, floor=True)
    k.box(68.6, 98.6, 0.9, "metal", x, y, 13.6)
    k.box(66, 95, 0.9, "bare", x, y, 14.5, taper=0.7)
    k.box(60, 86, 0.9, "metal", x, y - 1, 15.4, taper=0.9)
    k.quad([(x + 28, y - 40, 16.34), (x + 28, y + 36, 16.34), (x - 28, y + 36, 16.34), (x - 28, y - 40, 16.34)], "hdd")
    for sx in (-1, 1):
        for q in (-46.4, 0, 45.4):
            k.at(x + sx * 31.6, y + q, 15.4).tube([(1.5, 0), (1.5, 0.5), (0.7, 0.5), (0.7, 0.2, "star")], "bare", n=12)
    k.at()
    for s in (-1, 1):
        k.box(1.2, 104, 10, "black", x + s * 35.9, y, 4.6)
        k.box(12, 1.2, 7, "metal", x + s * 30, 128.6, 5)
    k.box(73, 104, 1.0, "black", x, y, 4.2, floor=True)
    k.box(73, 0.6, 12.8, "black", x, y - 51.6, 4.4)
    k.box(54, 0.8, 5.6, "label", x - 1, 127.6, 7.4)
    for i in range(16):
        if i % 7:
            k.box(1.2, 0.05, 3, "dark", x - 24 + 3 * i, 128.05, 8.6)
    return [k.make("drive", m["print"])]


def build(m, arts):
    k = bits.Kit(arts["swatch"], arts)
    main_board(k)
    supply(k)
    return [k.make("boards", m["print"])]


def shades(m):
    """Dark walls under the top frame. The real box is crowded there and its slots look black; without these, daylight
    from the opposite grille shines through the model."""
    v = m["void"]
    p = [geo.box("shade", (0.4, 120, 14.3), (x, 66.5, 26), v, 0) for x in (4.5, 257.5)]
    p.append(geo.box("shade", (0.4, 21, 22), (257.5, 13, 4.1), v, 0))
    for x0, x1, z0, z1 in ((5, 79, 3.1, 10.3), (5, 80, 12.1, 43.4), (80, 257, 25.1, 43.4), (79, 185, 16, 23.3), (185, 257, 17.3, 23.3)):
        p.append(geo.box("shade", (x1 - x0, 0.4, z1 - z0), ((x0 + x1) / 2, 25.2, z0), v, 0))
    return p


def rails(m):
    """Guides of the drive bay and the posts that carry the main board."""
    p = [geo.box("rail", (1.2, 100, 5), (x, 78, 3), m["steel"], 0.2, 1) for x in (184.6, 259.2 - 0.4)]
    for x, y in ((247, 8), (247, 126), (182.2, 126), (84, 10), (84, 126)):
        base = 3 if x > 183.2 else 18
        p.append(geo.cylinder("post", 2.4, base, ZM - 1.6, "z", m["screw"], (x, y), 6))
    for x, y in ((8, 8), (8, 125), (76, 125), (76, 20)):
        p.append(geo.cylinder("post", 2.2, 3, ZP - 1.6, "z", m["screw"], (x, y), 6))
    return p

