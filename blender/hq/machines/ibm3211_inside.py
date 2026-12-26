"""What the covers of the IBM 3211 and 3811 hide. No picture of the inside was found: forms, sizes and places are ESTIMATE.

What is there follows IBM's own words in GA24-3543-0: a train cartridge with 432 characters, a hammer for each of 132 positions, the ribbon
and then the form between the type and a platen that moves by itself to suit the thickness of the form, tractors above and below the print line on a
mounting bar with a drive motor, a print unit that swings open with a release lever, a type cleaner with a vacuum bag, a power stacker with an
adjusting lever, and the electronics in the 3811. Order from front to rear: hammers, type, ribbon, form, platen.
"""

import math

from machines import ibm3211_layout as lay
from machines.ibm5160_boards import Kit

XM = (lay.PX0 + lay.PX1) / 2


def strip(k, path, x0, x1, front, back="form", t=0.15):
    """Sheet along a path of (y, z), painted on both sides; `front` may be a picture that runs down the path."""
    total, run, rows = lay.length(path), 0.0, []
    rect = k.rects[front][0] if front in k.rects else None
    for i, p in enumerate(path):
        run += math.dist(path[i - 1], p) if i else 0
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        ny, nz = -(b[1] - a[1]) / n * t, (b[0] - a[0]) / n * t
        rows.append(
            [k._add([(x0, p[0] + s * ny, p[1] + s * nz), (x1, p[0] + s * ny, p[1] + s * nz)]) for s in (1, -1)]
            + [run / total]
        )
    for (a, b, u), (c, d, w) in zip(rows, rows[1:], strict=False):
        if rect:
            u0, v0, u1, v1 = rect
            p, q = (v1 - (v1 - v0) * f for f in (u, w))
            k.poly([b, d, d + 1, b + 1], [(u0, p), (u0, q), (u1, q), (u1, p)])
        else:
            k.poly([b, d, d + 1, b + 1], front)
        k.poly([a, a + 1, c + 1, c], back)


def pile(k, y0, y1, z0, z1, top="form"):
    """Fan-folded forms lying in a heap."""
    k.at()
    c = [(lay.PX0, y0), (lay.PX1, y0), (lay.PX1, y1), (lay.PX0, y1)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        k.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "edge")
    n = k._add([(x, y, z1) for x, y in c])
    k.poly([n, n + 1, n + 2, n + 3], top)


def supply(m, arts):
    """Forms stand with the unprinted stack and the sheet that climbs from it."""
    k = Kit(arts)
    y0, y1, z0, z1 = lay.STACK
    k.at(XM, 159, z0 - 8).box(376, 270, 7, "panel", floor=True)
    for x in (lay.PX0 + 12, lay.PX1 - 12):
        k.at(x, 215, z0 - 24).box(12, 330, 16, "zincdark", floor=True)
    pile(k, y0, y1, z0, z1)
    strip(k, lay.SUPPLY, lay.PX0, lay.PX1, "forms")
    return [k.make("bits_supply", m["sheet"], 60)]


def web(m, arts):
    """The form on its way: up through the tractors, and from the hood down to the stacker."""
    k = Kit(arts)
    strip(k, lay.CLIMB, lay.PX0, lay.PX1, "form")
    strip(k, lay.WEB, lay.PX0, lay.PX1, "form")
    return [k.make("bits_web", m["sheet"], 60)]


def tractor(k, x, z, h, s):
    """One forms tractor: body, belt with pins, hinged cover in front of the form. s: which way its knob points."""
    y = lay.PLANE
    k.at(x, y + 22, z).box(26, 36, h, "cast2", taper=0.6)
    k.at(x, y + 2.6, z + 5).box(12, 3.0, h - 10, "belt2")
    k.at(x, y - 8, z + 2).box(24, 6, h - 4, "alu", taper=0.5)
    k.at(x + s * 15, y + 14, z + h / 2).tube([(6, -3), (6, 3)], "shaft", "x", 12)
    for i in range(int((h - 12) // 12.7) + 1):
        k.at(x, y - 1.6, z + 9 + 12.7 * i, rx=90).tube([(1.8, -3), (1.4, 1.5)], "shaft", "z", 6)


def carriage(m, arts):
    """Tractors on their bars and shafts, platen, drive motor, forms guide and the roller behind the window."""
    y, ln = lay.PLANE, lay.LINE
    k = Kit(arts)
    for x in (300, 1300):
        k.at(x, 268, 966).box(10, 150, 180, "cast2", taper=0.4, floor=True)
    for z in (992, 1068, 1136):
        k.at(800, y + 34, z).tube([(8, -506), (8, 506)], "shaft", "x", 16)
    for z in (975, 1122):  # mounting bars with the locating holes, 1/4 inch apart
        k.at(800, y + 50, z).box(990, 12, 14, "alu", floor=True)
    for x, s in ((lay.PX0 + 6.35, -1), (lay.PX1 - 6.35, 1)):
        tractor(k, x, 976, 70, s)
        tractor(k, x, 1124, 26, s)
    k.at(800, y + 10, ln - 13).box(980, 14, 26, "typesteel", taper=0.8, floor=True)  # platen
    k.at(800, y + 26, ln - 9).box(980, 18, 18, "cast2", floor=True)
    for x in (330, 1270):
        k.at(x, y + 46, ln - 14).box(30, 26, 28, "motor", taper=1, floor=True)
    k.at(1200, 300, 1040).tube([(44, -70), (50, -66), (50, 60), (44, 66), (12, 67), (12, 86)], "motor", "x", 28)
    k.tube([(26, 88), (26, 94), (22, 94.5)], "shaft", "x", 24)
    k.at(1200, 300, 1094).box(60, 40, 16, "panel")
    k.at(1291, 268, 1040).box(5, 56, 9, "belt2", floor=True)
    for i, z in enumerate((992, 1068, 1136)):  # hand knobs: advance forms, advance forms (fine), tighten forms
        k.at(278 - 4 * i, y + 34, z).tube([(16, -14), (17, -12), (17, 10), (12, 14)], "rubber", "x", 20)
    # what is seen through the window
    ry, rz, r = lay.ROLL
    for x in (452, 1012):
        k.at(x, 235, 1140).box(3, 150, 188, "bay", floor=True)
    k.at(732, ry, rz).tube([(8, -278), (8, -245), (r, -244), (r, 272), (8, 273), (8, 278)], "alu", "x", 36)
    k.at(732, 306, 1140).box(566, 4, 170, "bay", floor=True)  # dark shield under the sheet
    return [k.make("bits_carriage", m["sheet"])]


def gate(m, arts):
    """Print unit gate: cast frame on a hinge at the left, with the train motor, release lever and print density knob."""
    k = Kit(arts)
    z0, z1 = 968, 1140
    for x in (292, 1308):
        k.at(x, 84, z0).box(26, 88, z1 - z0, "cast2", taper=1, floor=True)
    for z, h in ((z0, 22), (z1 - 18, 18)):
        k.at(800, 60, z).box(1000, 36, h, "cast2", taper=0.6, floor=True)
    k.at(276, 60, z0 - 4).tube([(9, 0), (9, z1 - z0 + 8)], "shaft", "z", 14)
    k.at(1110, 66, 996).tube([(40, 0), (46, 4), (46, 96), (38, 100), (9, 101), (9, 112)], "motor", "z", 28)
    k.at(1240, 40, 1040).box(14, 12, 86, "zincdark", floor=True)
    k.at(1240, 26, 1112).tube([(9, -26), (10, -24), (10, 24), (9, 26)], "rubber", "x", 14)
    k.at(400, 32, 1100, rx=90).tube([(17, 0), (17, 12), (14, 15)], "rubber", "z", 22)
    return [k.make("bits_gate", m["sheet"])]


def hammers(m, arts):
    """Hammer unit: 132 hammers, 0.1 in apart, driven by magnets in staggered banks."""
    k = Kit(arts)
    a = XM - 66 * 2.54
    k.at(XM, 98, lay.LINE - 28).box(372, 34, 12, "alu", floor=True)
    for i in range(132):
        x = a + (i + 0.5) * 2.54
        k.at(x, 100, lay.LINE - 16).box(1.7, 26, 22 if i % 2 else 19, "typesteel" if i % 2 else "alu")
    for r in range(4):
        for i in range(33):
            k.at(a + (4 * i + r + 0.5) * 2.54, 34 + 13 * r, 996 + 17 * (r % 2)).box(
                8.2, 11, 46, "coil" if r % 2 else "lam"
            )
    k.at(XM, 54, 991).box(380, 60, 5, "phenolic", floor=True)
    return [k.make("bits_hammers", m["sheet"])]


def oval(cx, cy, half, r, n=10):
    pts = [(cx + half + r * math.sin(math.pi * i / n), cy - r * math.cos(math.pi * i / n)) for i in range(n + 1)]
    return pts + [(cx - half - r * math.sin(math.pi * i / n), cy + r * math.cos(math.pi * i / n)) for i in range(n + 1)]


def cartridge(m, arts):
    """3216 train cartridge: an endless train of type slugs in an oval track, with its drive gear and a handle at each end."""
    k = Kit(arts)
    z = lay.LINE
    for r, low, h, col in ((19, z - 16, 8, "cast2"), (17, z - 8, 16, "typesteel"), (19, z + 8, 5, "alu")):
        pts = oval(XM, 143, 236, r)
        n = len(pts)
        a = k._add([(x, y, low) for x, y in pts])
        k._add([(x, y, low + h) for x, y in pts])
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, a + n + j, a + n + i], col)
        k.poly([a + n + i for i in range(n)], col)
        k.poly([a + i for i in reversed(range(n))], col)
    for i, s in enumerate((-1, 1)):  # the type itself, towards the ribbon and towards the hammers
        for j in (-1, 1):
            k.at(XM + j * 118, 143 + s * 17.3, z, rz=180 if s > 0 else 0, rx=90).label("type", 236, 10)
    for x in range(-228, 229, 12):  # joints between the slugs
        k.at(XM + x, 143, z + 4.2).box(0.7, 34.8, 3.9, "seam")
    k.at(XM + 236, 143, z + 13).tube([(11, 0), (11, 5), (4, 5), (4, 9)], "shaft", "z", 18)
    for s in (-1, 1):
        k.at(XM + s * 210, 143, z + 13).box(34, 12, 12, "rubber", taper=1.5)
    return [k.make("bits_cartridge", m["sheet"])]


def ribbon(m, arts):
    """Ribbon on its separator frame: a wide sheet between two rolls, just in front of the form."""
    k = Kit(arts)
    x0, x1 = 452.0, 890.0
    xm = (x0 + x1) / 2
    for z in (1013, 1127):
        k.at(xm, 172, z).tube(
            [(6, -230), (6, -219.5), (11, -219), (11, 219), (6, 219.5), (6, 230)], "inkribbon", "x", 16
        )
    strip(k.at(), [(183, 1013), (184, 1060), (184, 1096), (183, 1127)], x0 + 2, x1 - 2, "inkribbon", "inkribbon")
    for x in (x0 - 12, x1 + 12):
        k.at(x, 176, 998).box(5, 20, 140, "zincdark", floor=True)
    return [k.make("bits_ribbon", m["sheet"])]


def stacker(m, arts):
    """Power stacker: driven rolls above, a shelf that sinks as the pile grows, the printed forms on it."""
    k = Kit(arts)
    y0, y1, z0, z1 = lay.PILE
    for x in (448, 894):
        k.at(x, 570, 590).box(4, 256, 540, "zincdark", floor=True)
    for y, z in ((562.5, 1096), (593.5, 1096), (562.5, 860), (593.5, 860)):
        k.at(XM, y, z).tube([(6, -221), (6, -186), (15, -185.5), (15, 185.5), (6, 186), (6, 221)], "rubber", "x", 20)
    k.at(XM, (y0 + y1) / 2, z0 - 7).box(410, y1 - y0 - 4, 6, "alu", floor=True)
    for x in (458, 884):
        k.at(x, 520, 600).tube([(6, 0), (6, 440)], "shaft", "z", 12)
        k.at(x, 520, z0 - 12).box(14, 30, 16, "cast2", floor=True)
    pile(k, y0, y1, z0, z1)
    strip(k, lay.FALL, lay.PX0, lay.PX1, "form")
    k.at(905, 640, 880).box(10, 14, 60, "zincdark", floor=True)  # stacker adjusting lever
    k.at(905, 640, 940).tube([(8, 0), (9, 2), (9, 16), (6, 20)], "rubber", "z", 14)
    return [k.make("bits_stacker", m["sheet"])]


def vacuum(m, arts):
    """Vacuum unit of the type cleaner with its bag."""
    k = Kit(arts)
    k.at(1146, 240, 98).box(168, 380, 6, "zincdark", floor=True)
    k.at(1146, 150, 104).box(150, 170, 300, "slate", taper=2)
    k.at(1146, 150, 404).box(156, 176, 14, "panel", taper=2)
    k.at(1146, 330, 110).tube([(56, 0), (62, 4), (62, 130), (50, 140), (20, 150)], "motor", "z", 28)
    k.at(1146, 330, 262).box(96, 110, 150, "bag", taper=16)
    k.at(1146, 330, 412).tube([(22, 0), (22, 26)], "panel", "z", 18)
    k.at(1146, 330, 438).wire(
        [(0, 0, 0), (0, 0, 40), (0, -30, 78), (0, -90, 84), (0, -150, 78), (0, -178, 50), (0, -180, -20)],
        15,
        "hose",
        12,
    )
    k.at(1146, 62, 300, rx=90).tube([(12, 0), (12, 6)], "orange", "z", 16)
    return [k.make("bits_vacuum", m["sheet"])]


def psu(m, arts):
    """Power supply: transformers, rows of large capacitors, rectifiers on a heat sink, circuit breakers."""
    k = Kit(arts)
    k.at(1330, 330, 98).box(158, 560, 6, "zincdark", floor=True)
    for x in (1242, 1402):
        for y in (60, 600):
            k.at(x, y, 104).box(10, 10, 420, "zincdark")
    for z in (300, 520):
        k.at(1330, 330, z).box(158, 560, 4, "zincdark", floor=True)
    for y in (130, 290, 450):
        k.at(1330, y, 104).box(120, 90, 110, "lam", taper=1)
        k.at(1330, y, 118).box(90, 128, 82, "coil", taper=8)
    for i in range(3):
        for j in range(8):
            k.at(1278 + 52 * i, 84 + 66 * j, 304).tube(
                [(23, 0), (23, 118), (21, 121), (20, 119)], "capblue" if j < 5 else "alu", "z", 14
            )
            for s in (-8, 8):
                k.at(1278 + 52 * i + s, 84 + 66 * j, 423).tube([(3, 0), (3, 7)], "brass", "z", 6)
    for i in range(18):
        k.at(1330, 150 + 14 * i, 524).box(140, 3, 60, "alu")
    k.at(1330, 268, 524).box(150, 250, 14, "alu")
    for i in range(5):  # breakers, towards the front
        k.at(1270 + 30 * i, 66, 530).box(26, 40, 58, "panel")
        k.at(1270 + 30 * i, 45, 562, rx=90).box(9, 16, 9, "white")
    return [k.make("bits_psu", m["sheet"])]


def boards(m, arts):
    """Logic gate of the 3811: six boards full of small plugged cards, flat cables between them, the wiring at the back."""
    k = Kit(arts)
    x0, x1, z0, z1 = 1512, 2076, 170, 1100
    for x in (x0 - 8, x1 + 8):
        k.at(x, 200, z0 - 16).box(16, 120, z1 - z0 + 32, "zincdark", floor=True)
    for z in (z0 - 16, z1):
        k.at((x0 + x1) / 2, 200, z).box(x1 - x0, 120, 16, "zincdark", floor=True)
    dx, dz = (x1 - x0) / 2, (z1 - z0) / 3
    for c in range(2):
        for r in range(3):
            bx, bz = x0 + dx * (c + 0.5), z0 + dz * r
            k.at(bx, 208, bz + 14).box(dx - 14, 5, dz - 28, "pcbd", floor=True)
            for q in range(12):
                for s in range(4):
                    if (q * 5 + s * 3 + r + c) % 13 == 0:
                        continue  # an empty place
                    cx, cz = bx - (dx - 40) / 2 + (dx - 40) * q / 11, bz + 24 + (dz - 40) / 4 * s
                    k.at(cx, 176, cz).box(4, 58, (dz - 40) / 4 - 8, "pcbg")
                    k.at(cx, 143, cz + 2).box(11, 9, (dz - 40) / 4 - 12, "white" if (q + s) % 5 else "wblue", taper=0.8)
            for w in range(9):  # wires on the pin side
                a = bx - dx / 2 + 26 + (dx - 52) * w / 8
                k.at().wire(
                    [(a, 214, bz + 26), (a + 18 * (-1) ** w, 226, bz + dz / 2), (a - 9, 214, bz + dz - 26)],
                    2.2,
                    "yellowwire",
                    4,
                )
    for c in range(2):  # flat cables from board to board
        for r in range(2):
            bx, bz = x0 + dx * (c + 0.5), z0 + dz * (r + 1)
            for s in (-70, 70):
                k.at(bx + s, 141, bz - 40).box(52, 3, 80, "wwhite", floor=True)
    return [k.make("bits_boards", m["sheet"])]


def control_power(m, arts):
    """Supply at the foot of the 3811, behind the gate; it stays in the frame."""
    k = Kit(arts)
    k.at(1875, 520, lay.Z0).box(440, 300, 6, "zincdark")
    for i in range(3):
        k.at(1730 + 145 * i, 520, 98).box(110, 150, 130, "lam", taper=1)
        k.at(1730 + 145 * i, 520, 112).box(84, 190, 100, "coil", taper=8)
    for i in range(7):
        k.at(1684 + 64 * i, 410, 98).tube([(27, 0), (27, 150), (24, 154)], "capblue", "z", 14)
    return [k.make("bits_controlpower", m["sheet"])]
