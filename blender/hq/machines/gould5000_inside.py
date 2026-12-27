"""What the cabinet of the Gould 5000 hides. No photo of the inside is known: every size and place here is an ESTIMATE.

The order along the paper follows figure 1 of Gould's toning patent US 4,198,923 (filed 1978): writing head, toner head, clean-off head, all
under the paper; a vacuum pump draws the toner through both from an open tank. The toner head follows its figures 2 to 4. The paper runs forward
over the heads with its written side down and turns round the drive roller, so that it comes out of the slot face up, first line ahead.
"""

import math

import geo
import pipeline as pl
from machines import gould5000_layout as lay
from machines.ibm5160_boards import Kit, chips, sheet, small

W = lay.PAPER / 2
HOLES = {
    lay.SHELF: [(90, 34, -245, 346), (44, 14, 260, 383)],
    lay.DECK: [(224, 330, -38, 165), (40, 24, 100, 335)],
}  # width, depth, x, y
LUG = 880.0  # upper face of the ledges that carry the heads


def metals(a):
    return {
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/g5_inside.png"),
        "zinc": pl.material("zinc", "#a4a6a4", 0.45, 0.55),
        "tank": pl.material("tank", "#d6d0bd", 0.42),
    }


def bar(k, prof, x0, x1, col, caps=True):
    """Solid bar along x from an outline (y, z), counter-clockwise seen from the right."""
    n = len(prof)
    a, b = (k._add([(x, y, z) for y, z in prof]) for x in (x0, x1))
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, b + i, b + j, a + j][::-1], col)
    if caps:
        k.poly([a + i for i in reversed(range(n))], col)
        k.poly([b + i for i in range(n)], col)


def arch(y, half, top, drop, low, n=10):
    """Outline of a head with a cylindrical upper face."""
    r = (half * half + drop * drop) / (2 * drop)
    pts = [(y - half, low), (y + half, low)]
    return pts + [
        (y + half * math.cos(math.pi * i / n), top - r + math.sqrt(r * r - (half * math.cos(math.pi * i / n)) ** 2))
        for i in range(n + 1)
    ]


def lugs(k, y, w=16.0):
    """Forked ends that stand on the ledges of the head plates, each with its screws."""
    for s in (-1, 1):
        k.at(s * 161.5, y, LUG).box(11, w, 7, "alu", taper=0.4)
        k.at(s * 161.5, y, LUG + 7).tube(
            [(3.2, 0), (3.2, 2.2), (2.4, 2.8)], "steelgrey" if "steelgrey" in k.uv else "plate", "z", 10
        )


def frame(m, arts):
    out = []
    for sx in (-1, 1):
        out += [geo.box("post", (25, 25, 872), (sx * 324.5, y, 92), m["zinc"], 1, 1) for y in (40.5, 420.5)]
        out += [
            geo.box("rail", (4, 355, 20), (sx * 314, 230.5, z), m["zinc"], 0.5, 1)
            for z in (lay.SHELF - 22.5, lay.DECK - 22.5)
        ]
        out.append(
            geo.prism(
                "headplate",
                [(30, lay.DECK), (426, lay.DECK), (426, 850), (400, 936), (30, 936)],
                "x",
                sx * 170 - 1.5,
                sx * 170 + 1.5,
                m["zinc"],
            )
        )
    out.append(geo.box("floor", (2 * lay.IN - 7, 404, 2), (0, 225, lay.Z0), m["zinc"], 0.4, 1))
    for z in (lay.SHELF, lay.DECK):
        out.append(geo.box("shelf", (622, 336, 2.5), (0, 224, z - 2.5), m["zinc"], 0.5, 1))
        for w, d, x, y in HOLES[z]:  # hoses and leads pass here
            geo.cut(out[-1], [geo.box("c", (w, d, 12), (x, y, z - 8), None, 0)])
        out.append(geo.box("shelflip", (622, 2.5, 18), (0, 57.25, z - 20.5), m["zinc"], 0.4, 1))
        if (
            z == lay.DECK
        ):  # the opening for the hoses runs out through the front, so that the tank can be drawn forward with them
            geo.cut(out[-1], [geo.box("c", (224, 12, 40), (-38, 57, z - 30), None, 0)])
    k = Kit(arts)
    for s in (-1, 1):
        for y, z, d in (
            (lay.WRITE, LUG, 22),
            (lay.TONER, LUG, 22),
            (lay.CLEAN, LUG, 20),
            (lay.GUIDES[0][0], lay.GUIDES[0][1] - 4, 16),
            (lay.GUIDES[1][0], lay.GUIDES[1][1] - 3, 14),
        ):
            k.at(s * 164, y, z - 4).box(9, d, 4, "alu", floor=True)
        for y in (60, 390):  # feet of the head plates
            k.at(s * 180, y, lay.DECK).box(16, 24, 2, "alu")
            k.at(s * 181, y, lay.DECK + 2).screw(2.8)
    out.append(k.make("bits_frame", m["bits"]))
    return out


def cover(m, arts):
    """Underside of the top cover: stiffeners, the bodies of the switches, hinge leaves."""
    k = Kit(arts)
    for s in (-1, 1):
        for x in (160, 320):
            k.at(s * x, 250, lay.LID - 3.6).box(8, 330, 4.3, "sheetblack", floor=True)
        k.at(s * 240, 434, lay.LID - 1).box(60, 18, 1.7, "plate", floor=True)
    for x in lay.ROCKERS:
        k.at(x, 61, lay.LID - 30).box(24, 40, 30.7, "black", floor=True)
        for y in (-13, 0, 13):
            k.at(x, 61 + y, lay.LID - 38).box(6, 1, 8, "brass", floor=True)
    return [k.make("bits_cover", m["bits"])]


def door(m, arts):
    """Rear of the front panel: two stiffeners and the catches."""
    k = Kit(arts)
    for x in (-235, 235):
        k.at(x, 24, 470, 0, 0, -90).box(34, 640, 6, "tray", taper=2)
    for x in (-300, 300):
        k.at(x, 24, 820, 0, 0, -90).box(24, 14, 3, "brass")
    return [k.make("bits_door", m["bits"])]


def hooks(m, arts):
    """(left, right): strips the side panels hang by."""
    out = []
    for s in (-1, 1):
        k = Kit(arts)
        for z in (220, 800):
            k.at(s * (lay.IN - 0.9), 223, z).box(1.8, 300, 24, "tray", floor=True)
        out.append(k.make("bits_hooks", m["bits"]))
    return out


def supply(m, arts):
    y0, y1, z0, z1 = lay.STACK
    k = Kit(arts)
    ym, h = (y0 + y1) / 2, z1 - z0
    k.at(0, ym, lay.Z0 + 2.4).box(2 * W + 14, y1 - y0 + 6, 2, "tray", floor=True)
    for s in (-1, 1):
        k.at(s * (W + 6), ym, lay.Z0 + 4).box(1.5, y1 - y0 + 4, 60, "tray")
    k.at(0, y0 - 2.4, lay.Z0 + 4).box(2 * W + 14, 1.5, 26, "tray")
    k.at()
    c = [(-W, y0), (W, y0), (W, y1), (-W, y1)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        k.quad([(*a, lay.Z0 + 4.6), (*b, lay.Z0 + 4.6), (*b, z1), (*a, z1)], "edge")
    n = k._add([(x, y, z1) for x, y in c])
    k.poly([n, n + 1, n + 2, n + 3], "paper")
    k.at(0, 0, h * 0)
    return [k.make("bits_supply", m["bits"])]


def guides(m, arts):
    k = Kit(arts)
    for y, z, r in lay.GUIDES:
        k.at(0, y, z).tube([(r - 1, -148), (r, -147), (r, 147), (r - 1, 148)], "alu", "x", 32)
        q = 4 if r > 10 else 3
        k.tube([(q, -168), (q, 168)], "plate", "x", 12)
    return [k.make("bits_guides", m["bits"])]


def write_head(m, arts):
    y = lay.WRITE
    k = Kit(arts)
    bar(k.at(), arch(y, 20, 925.9, 4.0, 862), -156, 156, "groove")
    k.label("styli", lay.PAPER, 4, 0, y, 926.0)
    k.box(300, 30, 12, "alu", y=y, z=850, floor=True)
    lugs(k, y)
    k.at(0, y, 850, 0, 90, 90)
    k.at(0, y + 1, 768).box(290, 1.6, 82, "pcbg", floor=True)  # the driver board hangs under the head
    for i in range(14):
        k.at(-132 + 20.3 * i, y - 0.6, 826, 0, 0, 90).dip(14, 7.62, "ic::14:chip")
        k.at(-132 + 20.3 * i, y - 0.6, 800, 0, 0, 90).dip(14, 7.62, "ic::14:chip")
    k.at(0, y - 0.6, 776, 0, 0, 90).box(120, 8, 9, "nylon")
    return [k.make("bits_write", m["bits"])]


def toner_head(m, arts):
    y, half, top = lay.TONER, 30, 930.7
    r = (half * half + 2.1 * 2.1) / (2 * 2.1)

    def z(q):
        return top - r + math.sqrt(r * r - (q - y) ** 2)

    prof = [(y - half, 864), (y + half, 864), (y + half, z(y + half))]
    for c in (17, 0, -17):  # three toner channels between the wear rails
        prof += [(y + c + 5, z(y + c + 5)), (y + c + 5, 916), (y + c - 5, 916), (y + c - 5, z(y + c - 5))]
    prof.append((y - half, z(y - half)))
    k = Kit(arts)
    bar(k.at(), prof, -145, 145, "cast2")
    for s in (-1, 1):
        k.at()
        bar(k, arch(y, half, top - 0.2, 2.1, 860), s * 150.5 - 5.5, s * 150.5 + 5.5, "alu")
        for dy, dz in ((-20, 872), (20, 872), (0, 900)):
            k.at(s * 156, y + dy, dz).tube([(3.4, 0 if s > 0 else -2.4), (3.4, 2.4 if s > 0 else 0)], "plate", "x", 10)
    lugs(k, y)
    for x in (-60, 60):
        k.at(x, y, 836).tube(
            [(8, 0), (8, 3), (6, 3.2), (7, 8), (6, 8.2), (7, 13), (6, 13.2), (6, 28)], "brass", "z", 14
        )
    return [k.make("bits_toner", m["bits"])]


def clean_head(m, arts):
    y = lay.CLEAN
    k = Kit(arts)
    bar(k.at(), arch(y, 13, 925.8, 2.4, 868), -150, 150, "cast2")
    k.label("ic::16:chip", 284, 1.6, 0, y, 926.0)
    lugs(k, y, 14)
    k.at(0, y, 846).tube([(8, 0), (8, 3), (6, 3.2), (7, 8), (6, 8.2), (6, 22)], "brass", "z", 14)
    return [k.make("bits_clean", m["bits"])]


def drive(m, arts):
    y, z, r = lay.ROLL
    k = Kit(arts)
    k.at(0, y, z).tube([(r - 1.5, -148), (r - 0.1, -147), (r - 0.1, 147), (r - 1.5, 148)], "rubber", "x", 36)
    k.tube([(5, -186), (5, 180)], "plate", "x", 14)
    y2, z2, r2 = lay.PINCH
    k.at(0, y2, z2).tube([(r2 - 1, -146), (r2, -145), (r2, 145), (r2 - 1, 146)], "alu", "x", 24)
    k.tube([(3, -163), (3, 163)], "plate", "x", 10)
    for s in (-1, 1):
        k.at(s * 170, y, 936.2).box(13, 26, 19, "cast2", floor=True, taper=0.6)
        k.at(s * 161.5, y, 900).box(4, 16, 52, "alu", floor=True)
    my, mz = 92.0, 872.0
    k.at(-189, 0, 0)
    n = [(30, 938), (30, 958), (56, 958), (124, 915), (124, 836), (60, 836), (56, 936)]
    bar(k, n[::-1], -1.5, 1.5, "tray")
    k.at(-177.5, y, 938).box(23, 24, 3, "tray", floor=True)
    k.at(0, my, mz).tube([(26, -282), (31, -279), (31, -196), (27, -193), (27, -190.6)], "motor", "x", 28)
    k.tube([(3, -190), (3, -176)], "plate", "x", 10)
    for (cy, cz), q in (((y, z), 11.0), ((my, mz), 7.0)):
        k.at(0, cy, cz).tube(
            [(q + 2, -186), (q + 2, -185.2), (q, -185), (q, -179), (q + 2, -178.8), (q + 2, -178)], "alu", "x", 20
        )
    t = math.atan2(mz - z, my - y)
    d = math.dist((y, z), (my, mz))
    w = math.acos((11.0 - 7.0) / d)
    loop = [
        (
            y + 11.4 * math.cos(t + w + (2 * math.pi - 2 * w) * i / 14),
            z + 11.4 * math.sin(t + w + (2 * math.pi - 2 * w) * i / 14),
        )
        for i in range(15)
    ]
    loop += [(my + 7.4 * math.cos(t - w + 2 * w * i / 8), mz + 7.4 * math.sin(t - w + 2 * w * i / 8)) for i in range(9)]
    k.at()
    belt(k, loop, -184.6, -179.4)
    return [k.make("bits_drive", m["bits"])]


def belt(k, loop, x0, x1):
    rows = [k._add([(x0, *p), (x1, *p)]) for p in loop]
    for a, b in zip(rows, [*rows[1:], rows[0]], strict=True):
        k.poly([a, b, b + 1, a + 1], "belt")
        k.poly([a, a + 1, b + 1, b], "belt")


def tank(m, arts):
    z = lay.SHELF
    k = Kit(arts)
    k.at(-105, 205, z + 0.4).box(384, 212, 2, "tray", floor=True)
    for y in (-105, 105):
        k.at(-105, 205 + y, z + 2.4).box(384, 1.5, 16, "tray")
    k.at(-30, 205, z + 190).box(206, 176, 8, "capblack", taper=1.5)
    k.at(30, 160, z + 198).tube([(26, 0), (26, 12), (24, 14)], "capblack", "z", 28)
    for x, y in ((-90, 250), (-50, 250), (-90, 165)):
        k.at(x, y, z + 198).tube([(8, 0), (8, 4), (6, 4.2), (7, 9), (6, 9.2), (7, 14), (5.4, 14.4)], "brass", "z", 14)
    k.at(-235, 205, z + 2.6).tube(
        [(50, 0), (53, 3), (53, 150), (50, 160), (40, 171), (24, 180), (22, 186)], "amber", "z", 32
    )
    k.at(-235, 205, z + 188.6).tube([(26, 0), (26, 24), (24, 26)], "capblack", "z", 28)
    k.at(-235, 205, z + 45).tube([(53.4, 0), (53.4, 80)], "liner", "z", 32)
    return [geo.box("tank", (200, 170, 188), (-30, 205, z + 2.6), m["tank"], 8, 3), k.make("bits_tank", m["bits"])]


def pump(m, arts):
    z = lay.Z0 + 2.4
    k = Kit(arts)
    k.at(-245, 235, z).box(120, 230, 3, "tray", floor=True)
    for x in (-40, 40):
        for y in (-70, 20):
            k.at(-245 + x, 235 + y, z + 3).tube([(9, 0), (11, 6), (9, 12)], "rubber", "z", 14)
    k.at(-245, 210, z + 15).box(100, 130, 6, "cast2", floor=True)
    k.at(-245, 0, z + 74)
    k.tube([(44, 140), (52, 145), (52, 262), (44, 268), (20, 269)], "pumpgreen", "y", 32)
    for i in range(8):
        k.at(-245, 160 + 12 * i, z + 74).tube([(54, 0), (54, 3)], "pumpgreen", "y", 32)
    k.at(-245, 0, z + 74).tube([(20, 268), (20, 282)], "plate", "y", 16)
    k.tube([(42, 280), (46, 283), (46, 318), (42, 322)], "cast2", "y", 32)
    k.at(-245, 301, z + 21).box(60, 36, 16, "cast2", floor=True)
    for x in (-22, 22):
        k.at(-245 + x, 301, z + 112).tube(
            [(9, 0), (9, 8), (7, 8.2), (8, 14), (7, 14.2), (8, 20), (6, 20.4)], "brass", "z", 14
        )
    k.at(-245, 205, z + 124).box(46, 60, 26, "motor", taper=1)
    return [k.make("bits_pump", m["bits"])]


def psu(m, arts):
    z = lay.Z0 + 2.4
    k = Kit(arts)
    x, y = 235, 240
    k.at(x, y, z).box(140, 260, 2, "tray", floor=True)
    k.at(x + 69, y, z + 2).box(2, 260, 150, "tray")
    k.at(x - 10, y - 65, z + 2).box(84, 96, 78, "lam", taper=0.5)
    for s in (-1, 1):
        k.at(x - 10, y - 65 + s * 56, z + 12).box(54, 16, 58, "copper2", floor=True)
        k.quad(
            [(-26, 8.4 * s, 4), (26, 8.4 * s, 4), (26, 8.4 * s, 54), (-26, 8.4 * s, 54)][:: 1 if s < 0 else -1],
            "copper",
        )
    for i, (dx, dy) in enumerate(((-38, 30), (16, 30), (-38, 88), (16, 88))):
        k.at(x + dx, y + dy, z + 2).can(48 if i < 2 else 44, 112 if i < 2 else 92, "bluecan")
        for s in (-1, 1):
            k.at(x + dx + 9 * s, y + dy, z + (114 if i < 2 else 94)).tube([(3, 0), (3, 4)], "brass", "z", 8)
    k.at(x + 56, y, z + 30).box(22, 200, 90, "cast")
    k.quad([(-11, 100, 90.2), (-11, -100, 90.2), (11, -100, 90.2), (11, 100, 90.2)], "fins")
    k.at(x, y - 122, z + 2).box(110, 14, 14, "phenolic")
    for i in range(8):
        k.at(x - 45 + 13 * i, y - 122, z + 16).screw(3, 0, 2)
    return [k.make("bits_psu", m["bits"])]


def cards(m, arts):
    z = lay.SHELF + 1
    k = Kit(arts)
    x0, x1, y0, y1 = 112, 306, 88, 372
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for h in (0, 262):
        for y in (y0 + 8, ym, y1 - 14):
            k.at(xm, y, z + h).box(x1 - x0, 16, 3, "tray", floor=True)
        for x in lay.BOARDS:
            k.at(x + 1.4, ym, z + h + (3 if h == 0 else -3)).box(5, y1 - y0 - 10, 3, "nylon", floor=True)
    for x in (x0, x1):
        k.at(x, ym, z).box(2, y1 - y0, 265, "tray", floor=True)
    k.at(xm, y1 - 3, z + 4).box(x1 - x0 - 4, 2, 256, "pcbg", floor=True)
    out = [k.make("bits_cage", m["bits"])]
    k = None
    for i, x in enumerate(lay.BOARDS):
        b = lay.boards()[i % 2]
        q = Kit(arts, (x, y1 - 9, z + 7), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))
        sheet(q, b)
        chips(q, b)
        small(q, b)
        for a, h in ((244, 12), (244, 238)):
            q.at(a, h, 0).box(16, 9, 3, "wwhite", z=0.2)
        out.append(q.make("bits_card", m["bits"]))
    return out
