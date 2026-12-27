"""Middle of the CM-2: backplanes with plugs and cables, breaker box, rails, supplies, and the fans of a base. After `icm-IMG_2792.jpg`
(oblique) and the maker's cross section; what stays an estimate is listed in cm2.sources.md, "Inside". The machine's own frame, mm."""

import math
import random

import bits
from machines import cm2_inside as ins
from machines import cm2_layout as lay

T = bits.Matrix.Translation
V = bits.Vector
FACE = ins.REAR + 24.8  # face of the backplane towards the middle of the machine
SEGMENTS = ((12, 150), (168, 306), (324, 462))  # connector rows of a backplane, from its top edge


def turned(k, x, y, z):
    """Frame of a thing on the backplane: x to the viewer's right, y up, z towards the viewer who looks from the middle of the machine."""
    k.m = bits.Matrix(((-1, 0, 0, x), (0, 0, 1, y), (0, 1, 0, z), (0, 0, 0, 1)))
    return k


def ring(k, r, inner, z0, z1, col, n=20):
    """Flat ring round z with its walls."""
    rows = []
    for q, z in ((inner, z0), (r, z0), (r, z1), (inner, z1)):
        rows.append(
            k._add([(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for i in range(n)])
        )
    for a, c in zip(rows, rows[1:] + rows[:1]):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, c + j, c + i], col)


def bolt(k, r=4.0, h=3.2, col="screw", washer=False):
    if washer:
        k.tube([(r * 1.5, 0), (r * 1.5, 0.8)], col, "z", 10)
    k.tube([(r, 0), (r * 0.9, h)], col, "z", 6)


def backplane(arts, x, cube):
    """Backplane in its black frame: three rows of connectors for each slot, stiffening bars, bus bars above and below."""
    k = ins.kit(arts)
    z = ins.MID + (0 if cube else ins.LIFT)
    cx = (ins.slot_x(0, 1) + ins.slot_x(19, 1)) / 2
    k.at(0, 0, z)
    k.box(452, 420, 500, "dark", cx, (ins.FRONT + ins.REAR) / 2 + 2, -250, floor=True)
    k.box(440, 5, 484, "pcbback", cx, ins.REAR + 22, -242, floor=True)
    ins.back_face(k, cx, FACE, 0, 440, 484, "backplane")
    for s in range(20):
        for a, c in SEGMENTS:
            turned(k, cx + 220 - 27 - 20.32 * s, FACE, z + 240 - (a + c) / 2)
            u0, v0, u1, v1 = k.rects["pins"][0]
            k.box(11, c - a, 5.5, "socket")
            q = (c - a) / 2 - 1
            k.quad([(-5, -q, 5.6), (5, -q, 5.6), (5, q, 5.6), (-5, q, 5.6)], (u0, v0, u1, v1))
    for y in (159, 315):  # dark bars between the rows
        turned(k, cx, FACE, z + 240 - y)
        k.box(446, 9, 9, "black")
        for i in range(6):
            turned(k, cx + 205 - 82 * i, FACE + 9, z + 240 - y)
            bolt(k, 2.6, 1.6, "pin")
    for s in (-1, 1):
        turned(k, cx + s * 230, ins.REAR + 20, z)
        k.box(18, 500, 14, "black")
        for i in range(8):
            turned(k, cx + s * 230, ins.REAR + 34, z - 224 + 64 * i)
            bolt(k, 3.4, 2, "pin")
        turned(k, cx, ins.REAR + 20, z + s * 247)
        k.box(442, 11, 12, "black")
        for i in range(4):  # tinned bus bars with their bolts and lugs
            turned(k, cx + 158 - 105 * i, ins.REAR + 32, z + s * 247)
            k.box(98, 13, 4, "tin", taper=0.4)
            for t in (-36, -12, 12, 36):
                turned(k, cx + 158 - 105 * i + t, ins.REAR + 36, z + s * 247)
                bolt(k, 3.2, 2.4, "pin")
            if i in (1, 2):
                turned(k, cx + 158 - 105 * i, ins.REAR + 36, z + s * 247)
                k.box(18, 9, 6, "red", taper=0.6)
    return k.make(f"bits_backplane_{cube}", x)


def band(k, pts, across, rect, thick=1.2, per=4, frac=(0.06, 0.94)):
    """Flat cable along `pts`; `across` gives half its width as a vector at every point. Both faces printed, edges closed."""
    p, a = ins.smooth(pts, per), ins.smooth(across, per)
    u0, v0, u1, v1 = k.rects[rect][0]
    du, dv = u1 - u0, v1 - v0
    u0, u1, v0, v1 = u0 + du * frac[0], u0 + du * frac[1], v0 + dv * 0.05, v1 - dv * 0.05
    rows = []
    for i, (q, w) in enumerate(zip(p, a)):
        along = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        n = along.cross(w).normalized() * thick / 2
        rows.append(k._add([q - w - n, q + w - n, q + w + n, q - w + n]))
    for i, (r, s) in enumerate(zip(rows, rows[1:])):
        lo, hi = (v0, v1) if i % 2 else (v1, v0)
        for c, uv in enumerate(
            (((u0, lo), (u1, lo), (u1, hi), (u0, hi)), None, ((u1, lo), (u0, lo), (u0, hi), (u1, hi)), None)
        ):
            d = (c + 1) % 4
            mid = (u0 if c == 3 else u1, (lo + hi) / 2)
            k.poly([r + c, r + d, s + d, s + c][::-1], list(uv)[::-1] if uv else [mid] * 4)


def round_cables(arts, x):
    """Grey round cables from the upper backplane to the lower one: black plugs, yellow marks, long hanging loops."""
    k = ins.kit(arts)
    rnd = random.Random(12)
    top, low = 1326, 640
    for i in range(16):
        slot, back = i // 2, i % 2
        a = ins.slot_x(19 - slot, 1) - 1
        z = top - 26 * back
        out = FACE + 5.6
        turned(k, a, out, z)
        k.box(9, 52 if not back else 24, 17, "black", 0, 14 if not back else 0, 0, taper=0.5)
        k.box(6, 14, 7, "black", 0, -4, 17)
        e = out + 24
        b = a - 14 - 3.0 * slot + 9 * back + rnd.uniform(-5, 5)
        deep = e + 30 + 24 * back + rnd.uniform(-6, 8)
        pts = [(a, e, z - 4), (a - 1, e + 13, z - 22), (a - 3, e + 20 + 8 * back, z - 70), ((a + b) / 2, deep - 6, 1130), (b, deep + 8, 930), (b + 5, deep + 4, 760), (b + 7, deep - 14, low - 8 - 5 * slot), (b + 7, e + 14, low - 42 - 4 * slot), (b + 6, e - 6, low - 26 - 4 * slot), (b + 6, out + 9, low - 18 - 4 * slot)]  # fmt: skip
        k.at(0, 0, 0)
        k.wire(ins.smooth(pts, 3), 4.3, "cable", 6)
        k.wire(
            [
                V(q)
                for q in (
                    (a, e + 3, z - 9),
                    (a - 1, e + 13, z - 22),
                    (a - 2, e + 17.5, z - 40),
                    (a - 2.6, e + 19 + 5 * back, z - 56),
                )
            ],
            5.6,
            "yellow" if i % 5 else "white",
            7,
        )
        turned(k, b + 6, out, low - 18 - 4 * slot)
        k.box(9, 40, 10, "black", 0, 0, 0, taper=0.5)
    return k.make("bits_round", x, 70)


def ribbons(arts, x):
    """Grey flat cables: on edge at the plug, a cream label at the fold, a wavy tie half way, fanned ends below."""
    k = ins.kit(arts)
    k.at(0, 0, 0)
    out = FACE + 5.6
    rnd = random.Random(5)
    for i in range(12):
        behind = i >= 9  # these hang behind the round cables
        a = ins.slot_x(7 - i if not behind else 12 + 2 * (i - 9), 1) - 1
        if i == 8:
            a = ins.slot_x(9, 1) - 1
        for z in (1318, 632):
            turned(k, a, out, z)
            k.box(8, 56, 12, "black", taper=0.5)
        k.at(0, 0, 0)
        e = out + 12
        lean = rnd.uniform(-0.25, 0.25)
        wide = 23.0
        for z0, s in ((1318, 1), (632, -1)):  # from the plug to the fold
            rect = "flag" if s > 0 else "ribbon"
            band(k, [(a, e - 1, z0), (a, e + 8, z0), (a - 0.6, e + 16, z0)], [(0, 0, 24)] * 3, rect, 1.4, 2)
        zig = 9 if i % 2 else -9
        deep = 16 if not behind else 4
        c = e + 25
        pts = [(a - 1.4, c, 1340), (a - 2, c + 1, 1262), (a - 8, c + deep, 1160), (a - 12, c + deep + 4, 1040), (a - 6, c + deep + zig, 930), (a - 6, c + deep - zig, 880), (a - 6, c + deep + zig, 830), (a - 4, c + deep, 740), (a - 2, c + 2, 670), (a - 1.4, c, 606)]  # fmt: skip
        turn = [
            (0, wide, 0),
            (0, wide, 0),
            (9, 21, 0),
            (15 + 8 * lean, 17, 0),
            (12, 19, 0),
            (12, 19, 0),
            (12, 19, 0),
            (9, 21, 0),
            (3, 22.6, 0),
            (0, wide, 0),
        ]
        band(k, pts, turn, "ribbon", 1.2, 3)
        band(
            k,
            [(a - 2.2, c, 1338), (a - 2.4, c, 1316), (a - 2.7, c + 0.4, 1290)],
            [(7, wide - 1.1, 0)] * 3,
            "flag",
            1.2,
            1,
        )
    for z in (912, 848):  # brown tie that winds between the cables
        pts = []
        for i in range(17):
            pts.append(
                (ins.slot_x(8, 1) - 4 - 10.16 * i, out + 68 + (10 if i % 2 else -10), z + (4 if i % 4 < 2 else -4))
            )
        k.wire([V(p) for p in ins.smooth(pts, 2)], 2.6, "brown", 5)
    return k.make("bits_ribbons", x, 50)


def woven(arts, x):
    """Woven cables of many thin wires, brown from afar, with wide black plugs: two come down from the top, meet at the foot and sweep
    over the breaker box."""
    k = ins.kit(arts)
    k.at(0, 0, 0)
    y = FACE + 6
    w = 21.0
    band(k, [(505, y + 12, 1478), (512, y + 60, 1400), (530, y + 118, 1240), (552, y + 138, 1080), (562, y + 132, 930), (566, y + 128, 760), (560, y + 134, 560), (536, y + 150, 380), (490, y + 158, 296), (425, y + 156, 266)],
         [(w, 4, 0), (w, 6, 3), (w, 8, 4), (w, 8, 3), (16, 12, 0), (15, 13, 0), (17, 10, -3), (17, 8, -8), (10, 8, -16), (0, 8, -19)], "braid", 4.5, 4)  # fmt: skip
    band(
        k,
        [(352, y + 12, 1478), (350, y + 40, 1430), (340, y + 62, 1360), (346, y + 58, 1290)],
        [(w, 0, 0), (w, 5, 2), (w, 3, 3), (w, 0, 0)],
        "braid",
        4.5,
        4,
    )
    band(
        k,
        [(330, y + 12, 1478), (328, y + 30, 1440), (322, y + 40, 1380), (334, y + 46, 1300)],
        [(16, 0, 0), (17, 6, 2), (17, 3, 3), (15, 0, 0)],
        "braid",
        4.0,
        4,
    )
    k.box(66, 16, 11, "black", 346, y + 57, 1276, floor=True)
    k.box(60, 12, 5, "socket", 346, y + 57, 1271, floor=True)
    band(k, [(346, y + 58, 1272), (350, y + 70, 1200), (366, y + 88, 1060), (384, y + 112, 950), (372, y + 96, 890), (386, y + 118, 830), (378, y + 126, 700), (358, y + 132, 500), (372, y + 146, 350), (425, y + 156, 266)],
         [(w, 0, 0), (17, 11, 0), (13, 16, 0), (15, 14, 5), (17, 9, 8), (15, 13, 4), (14, 15, 0), (18, 10, 0), (17, 8, 8), (0, 8, 19)], "braid", 4.5, 4)  # fmt: skip
    band(k, [(352, y + 60, 1270), (342, y + 66, 1160), (334, y + 78, 1020), (340, y + 100, 860), (338, y + 118, 640), (340, y + 122, 440), (366, y + 134, 316), (420, y + 147, 262)],
         [(9, 0, 0), (8, 8, 0), (9, 7, 0), (10, 6, 0), (15, 10, 0), (16, 9, 3), (14, 8, 10), (0, 8, 17)], "braid", 3.5, 4)  # fmt: skip
    rnd = random.Random(8)
    for i in range(7):  # loose thin wires between the bundles
        a = 398 + 3.2 * i
        k.wire(ins.smooth([(a, y + 14, 1352), (a - 2, y + 60, 1250), (a + 4 + rnd.uniform(-6, 6), y + 104, 1040), (a + 12, y + 116, 850), (a + 30, y + 112, 700), (a + 40 + 4 * i, y + 60, 560)], 3), 1.1, "rust", 4)  # fmt: skip
    turned(k, 402, y, 1356)
    k.box(26, 14, 14, "flagtan", taper=1)
    return k.make("bits_straps", x, 50)


def breaker(k, x, y, z, lever=1):
    """One small black breaker with its rocker, on the face of the box."""
    turned(k, x, y, z)
    k.box(15.4, 33, 7, "black", taper=0.5)
    k.box(9, 14, 2.6, "socket", 0, 0, 7)
    k.box(7.5, 6, 6, "black", 0, 3.4 * lever, 8, taper=0.6)
    k.box(9, 1.6, 0.3, "white", 0, -12, 7)


def power_box(arts, x):
    """Box of yellow chromated steel with breakers and fuses at the foot of the tower, on its shelf."""
    k = ins.kit(arts)
    k.at(0, 0, 0)
    y = -62.0
    k.box(350, 100, 84, "zinc", 392, -112, 146, floor=True, taper=1.2)
    k.box(480, 118, 3, "zinc", 342, -106, 143, floor=True)
    k.box(480, 3, 12, "zinc", 342, -48.5, 143, floor=True)
    for i in range(4):
        breaker(k, 545 - 16.4 * i, y, 178)
        turned(k, 540 - 20 * i, y, 213) if i < 3 else None
        if i < 3:
            k.tube([(5, 0), (5, 2), (2.6, 2), (2.2, 10), (2.8, 12)], "black", "z", 10)
    for i in range(11):
        breaker(k, 462 - (0 if i == 0 else 8) - 16.4 * i, y, 176, 1 if i != 7 else -1)
    for i in range(3):
        turned(k, 448 - 36 * i, y, 214)
        k.tube([(9, 0), (9, 3), (7.6, 4), (7.6, 13), (6.4, 14)], "black", "z", 14)
        k.box(9, 1.6, 0.3, "socket", 0, 0, 14)
    for px in (226, 558):
        for pz in (156, 222):
            turned(k, px, y, pz)
            bolt(k, 2.6, 1.8, "pin")
    k.at(470, -112, 230)
    k.box(70, 30, 0.4, "flag2", 0, 6, 0)
    k.at(0, 0, 0)
    k.tube([(20, 0), (20, 4), (17, 4), (17, 14), (13, 16)], "black", "x", 16)
    for q in k.v[-16 * 5 :]:
        q += V((567, -112, 190))
    k.box(26, 40, 22, "red", 196, -84, 146, taper=1.5)  # cover of terminals
    k.box(30, 46, 6, "black", 196, -84, 146)
    for i, end in enumerate(((80, -84, 262), (74, -74, 240), (82, -94, 214))):  # black leads behind the right end
        k.wire(
            ins.smooth(
                [(204 - 8 * i, -92, 162 + 4 * i), (176, -70 + 4 * i, 186 + 6 * i), (128, -78, 172 + 14 * i), end], 5
            ),
            4.2,
            "black",
            7,
        )
    # band of chromated plates between dark spacers under the shelf
    for i, (a, c) in enumerate(
        (
            (102, 160),
            (163, 178),
            (181, 236),
            (252, 296),
            (299, 314),
            (317, 372),
            (388, 432),
            (435, 450),
            (453, 508),
            (524, 574),
        )
    ):
        k.box(c - a, 3, 0.0 + 16, "zinc", (a + c) / 2, -36, 142, taper=0.2)
    return k.make("bits_power_box", x)


def rails(arts, x):
    """Black perforated uprights with slotted rails of gold colour, a clamp and the white terminal board."""
    k = ins.kit(arts)
    for px, side in ((lay.WALL_X + 20, -1), (lay.FRAME_X - 20, 1)):
        for z0, z1 in ((146, 795), (915, 1555)):
            k.at(0, 0, 0)
            k.box(34, 5, z1 - z0, "black", px, -lay.WALL_Y - 4, z0, floor=True)
            y = -lay.WALL_Y - 1.5
            m = (z0 + z1) / 2
            turned(k, px - side * 5, y, m)
            h = (z1 - z0) - 26
            for s in (-1, 1):
                k.box(7, h, 2.6, "tan", s * 6.5, 0, 0)
                k.box(6, 14, 2.6, "tan", 0, s * (h / 2 - 7), 0)
            k.box(6, h - 28, 0.4, "dark", 0, 0, 0)
            for s in (-1, 1):
                turned(k, px - side * 5, y + 2.6, m + s * (h / 2 - 7))
                k.tube([(3.6, 0), (3.6, 0.2)], "dark", "z", 10)
            for i in range(round((z1 - z0) / 16) - 1):
                turned(k, px + side * 11.5, y - 0.2, z0 + 16 + 16 * i)
                k.box(4.4, 4.4, 0.3, "dark")
            turned(k, px, y, z1 - 96)  # clamp across the rail
            k.box(33, 15, 5, "black", taper=0.5)
            turned(k, px - side * 5, y + 5, z1 - 96)
            bolt(k, 3.4, 2.4, "pin")
    turned(k, 98, FACE + 78, 905)  # white board with two rows of terminals and red wires
    k.box(84, 92, 3, "white", floor=True)
    for i in range(8):
        for s in (-1, 1):
            turned(k, 98 + 28 - 8 * i, FACE + 81, 905 + s * 28)
            k.box(6.6, 9, 6, "grey", taper=0.4)
            k.box(3.4, 3.4, 0.8, "pin", 0, 0, 6)
    k.at(0, 0, 0)
    for i in range(5):
        a = 98 + 28 - 8 * (i + 1)
        k.wire(
            ins.smooth(
                [(a, FACE + 88, 929), (a + 3, FACE + 100, 908), (a + 9, FACE + 98, 860), (a + 14, FACE + 70, 800)], 4
            ),
            1.1,
            "red",
            5,
        )
    k.box(5, 60, 8, "black", 98 - 36, FACE + 48, 901, floor=True)
    return k.make("bits_uprights", x)


def supplies(arts, x):
    """Four power supplies. Place and number after the maker's section; terminals, bus bars, vents and leads are an ESTIMATE."""
    k = ins.kit(arts)
    face = -28.0
    for i in range(2):
        px = 155 + 285 * i
        for j in range(2):
            pz = 18 + 60 * j
            k.at(0, 0, 0)
            k.box(276, 118, 57, "steel", px, face - 59, pz, floor=True, taper=0.6)
            turned(k, px + 78, face, pz + 28)  # vent with bars before a dark hole
            k.box(92, 44, 0.4, "dark")
            for n in range(11):
                k.box(2.4, 44, 2.4, "steel", -42 + 8.4 * n, 0, 0.3)
            k.box(94, 2, 3, "steel", 0, 22, 0)
            k.box(94, 2, 3, "steel", 0, -22, 0)
            for s in (-1, 1):  # output studs on copper bars
                turned(k, px - 16 - 34 * (s > 0), face, pz + 28)
                k.box(26, 36, 4, "copper", taper=0.4)
                for t in (-1, 1):
                    turned(k, px - 16 - 34 * (s > 0), face + 4, pz + 28 + t * 10)
                    bolt(k, 4.6, 4.4, "pin", True)
            turned(k, px - 98, face, pz + 28)  # terminal strip
            k.box(50, 16, 6, "black", taper=0.4)
            for n in range(6):
                k.box(1.2, 16, 5, "black", -21 + 8.4 * n, 0, 6)
                turned(k, px - 98 - (-16.8 + 8.4 * n), face + 6, pz + 28)
                if n < 5:
                    k.tube([(2.6, 0), (2.6, 1.2)], "pin", "z", 8)
                turned(k, px - 98, face, pz + 28)
            for t in (-1, 1):
                for v in (-1, 1):
                    turned(k, px + t * 132, face, pz + 28 + v * 22)
                    bolt(k, 2.4, 1.4, "pin")
        for s in (0, 1):  # bars that join the upper and the lower supply, with leads that rise to the backplanes
            a = px - 16 - 34 * s
            turned(k, a, face + 9.5, 76)
            k.box(20, 116, 4, "copper", taper=0.4, floor=True)
            for n in (-46, 14):
                turned(k, a, face + 13.5, 76 + n)
                bolt(k, 4.2, 3.4, "pin")
    return k.make("bits_supplies", x)


def fans(arts, x):
    """Tray with two axial fans that blow up. One propeller in the depth of a base is in the maker's section; the rest is an ESTIMATE."""
    k = ins.kit(arts)
    x0, x1, y0, y1, z0, z1 = -584.0, -10.0, -622.0, -238.0, 66.0, 130.0
    cy, r = (y0 + y1) / 2, 126.0
    n = 32
    k.at(0, 0, 0)
    for s, y in ((-1, y0), (1, y1)):
        k.box(x1 - x0, 2, z1 - z0, "tray", (x0 + x1) / 2, y - s, z0, floor=True)
    for s, q in ((-1, x0), (1, x1)):
        k.box(2, y1 - y0 - 4, z1 - z0, "tray", q - s, cy, z0, floor=True)
    for f in range(2):
        k.at(0, 0, 0)
        cx = x0 + (x1 - x0) * (0.25 + 0.5 * f)
        hx, hy = (x1 - x0) / 4, (y1 - y0) / 2
        for z, up in ((z1, 1), (z1 - 1.5, 0)):  # deck with a round opening
            sq, ci = [], []
            for i in range(n):
                a = 2 * math.pi * (i + 0.5) / n
                c, s = math.cos(a), math.sin(a)
                q = min(hx / max(abs(c), 1e-6), hy / max(abs(s), 1e-6))
                sq.append((cx + c * q, cy + s * q, z))
                ci.append((cx + c * r, cy + s * r, z))
            for sx in (-1, 1):
                for sy in (-1, 1):  # corners
                    p = (cx + sx * hx, cy + sy * hy, z)
                    near = sorted(range(n), key=lambda i: math.dist(sq[i], p))[:2]
                    v = k._add([p, sq[near[0]], sq[near[1]]])
                    cross = (V(sq[near[0]]) - V(p)).cross(V(sq[near[1]]) - V(p)).z
                    k.poly([v, v + 1, v + 2] if (cross > 0) == bool(up) else [v, v + 2, v + 1], "tray")
            a, c = k._add(sq), k._add(ci)
            for i in range(n):
                j = (i + 1) % n
                idx = [a + i, a + j, c + j, c + i]
                k.poly(idx if up else idx[::-1], "tray")
        k.at(cx, cy, 0)
        a = k._add([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z1) for i in range(n)])
        c = k._add([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z0 + 8) for i in range(n)])
        for i in range(n):  # wall of the opening, seen from inside
            j = (i + 1) % n
            k.poly([a + i, a + j, c + j, c + i], "fan")
        k.tube([(38, z0 + 12), (42, z0 + 16), (42, z1 - 22), (38, z1 - 16), (16, z1 - 15)], "fan", "z", 20)
        k.tube([(9, z1 - 15), (9, z1 - 12), (7, z1 - 11)], "tray", "z", 12)
        for q in range(5):
            blade(k, cx, cy, 72 * q + 11 * f, z0 + 20, z1 - 24, 41, r - 4)
        for q in range(4):  # arms that hold the motor
            k.at(cx, cy, 0, rz=45 + 90 * q)
            k.box(r - 40, 9, 4, "tray", 40 + (r - 40) / 2, 0, z0 + 8, floor=True)
        k.at(cx, cy, z1 + 3.4)
        for q in (30, 62, 94, 124):  # wire guard
            ring(k, q + 1, q - 1, -1, 1, "wireguard", 28)
        for q in range(8):
            k.at(cx, cy, z1 + 1.6, rz=45 * q + 22.5)
            k.box(110, 1.8, 1.8, "wireguard", 84, 0, 0)
        for q in range(4):
            k.at(cx, cy, z1, rz=45 + 90 * q)
            k.at(cx + 136 * math.cos(math.radians(45 + 90 * q)), cy + 136 * math.sin(math.radians(45 + 90 * q)), z1)
            bolt(k, 3.2, 2.4, "pin")
    k.at((x0 + x1) / 2, y0 + 34, z1)  # junction box with a lead and its plug
    k.box(44, 40, 11, "tray", taper=0.8)
    k.box(20, 12, 6, "black", 0, 0, 11)
    k.at(0, 0, 0)
    for s in (-1, 1):
        k.wire(
            ins.smooth(
                [
                    ((x0 + x1) / 2 + s * 20, y0 + 40, z1 + 8),
                    ((x0 + x1) / 2 + s * 34, y0 + 60, z1 + 6),
                    ((x0 + x1) / 2 + s * 14, y0 + 100, z1 + 3),
                    ((x0 + x1) / 2 + s * 24, y0 + 128, z1 - 8),
                ],
                4,
            ),
            2.6,
            "black",
            6,
        )
    return k.make("bits_fans", x, 50)


def blade(k, cx, cy, deg, z0, z1, r0, r1):
    """Broad twisted blade, both faces."""
    rows = []
    for i in range(5):
        q = i / 4
        r = r0 + (r1 - r0) * q
        half = math.radians(27 - 5 * q)
        lean = 1 - 0.45 * q
        mid = math.radians(deg + 14 * q)
        row = []
        for j in range(5):
            t = j / 4 * 2 - 1
            a = mid + half * t
            bow = 3.5 * (1 - t * t)
            row.append((cx + r * math.cos(a), cy + r * math.sin(a), (z0 + z1) / 2 + (z1 - z0) / 2 * t * lean + bow))
        rows.append(row)
    k.at(0, 0, 0)
    for lift, up in ((1.0, True), (-1.0, False)):
        v = k._add([(p[0], p[1], p[2] + lift) for row in rows for p in row])
        for i in range(4):
            for j in range(4):
                a = v + i * 5 + j
                idx = [a, a + 5, a + 6, a + 1]
                k.poly(idx if up else idx[::-1], "blade")
