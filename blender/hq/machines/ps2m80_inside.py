"""Inside of the IBM PS/2 Model 80: front frame, power supply, support of the diskette drives, loudspeaker with its battery.
Machine frame of ps2m80_layout.py. Depths and heights are SCALED from a photo square to the open side, places across the
machine (x) mostly ESTIMATE: ps2m80.sources.md, "Inside"."""

import math

import geo
import ports
from mathutils import Matrix, Vector

from machines import ps2m80_boards as pcb
from machines import ps2m80_layout as lay
from machines.ibm5160_boards import smooth
from machines.ps2m80_layout import SPLIT, block

TO_LEFT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # seen from the open side: right is the front, up is up
DOWN = ((1, 0, 0), (0, -1, 0), (0, 0, -1))
FRAME_Y = (16.2, 18.4)


class Kit(pcb.Kit):
    """Boxes between corners and pictures on the open side."""

    def span(self, x, y, z, col, taper=0.0):
        self.at((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0])
        self.box(x[1] - x[0], y[1] - y[0], z[1] - z[0], col, taper=taper, floor=True)

    def turned(self, x, y, z, axes=TO_LEFT):
        rows = [[axes[j][i] for j in range(3)] + [q] for i, q in enumerate((x, y, z))]
        if axes is TO_LEFT:
            rows = [[*r, q] for r, q in zip(TO_LEFT, (x, y, z), strict=True)]
        self.m = self.frame @ Matrix([*rows, [0, 0, 0, 1]])
        return self

    def picture(self, name, y, z, x):
        """Picture over the depths y and the heights z on a face that looks to the left at x."""
        self.turned(x, sum(y) / 2, sum(z) / 2).label(name, y[1] - y[0], z[1] - z[0])

    def twist(self, pts, cols, r=0.9, turns=10, per=9):
        """Leads twisted round one another along a way."""
        way = smooth(pts, per)
        n, wide = len(way), r * (1.15 if len(cols) < 3 else 1.6)
        self.at()
        for i, col in enumerate(cols):
            out = []
            for j, p in enumerate(way):
                d = (way[min(j + 1, n - 1)] - way[max(j - 1, 0)]).normalized()
                s = d.cross(Vector((0.31, 0.52, 0.79))).normalized()
                t = math.tau * (turns * j / (n - 1) + i / len(cols))
                out.append(p + (s * math.cos(t) + d.cross(s) * math.sin(t)) * wide)
            self.wire(out, r, col, 5)

    def head(self, x, y, z, r=3.4):
        """Screw whose head looks to the left."""
        self.turned(x, y, z).screw(r, 0, 2.0)


def plate_holes(y0, y1):
    """Openings of the front frame: switch block, both diskette drives, large bay."""
    out = [block("s", (0, SPLIT[0] + 0.9), (y0, y1), (492.4, 553.0), None)]
    out += [block("s", (29.6, 134.8), (y0, y1), (u[0] - 46.0, u[0] - 10.0), None) for u in lay.DRIVES]
    return [*out, block("s", (30, 134.8), (y0, y1), (206, 360), None)]


def front_frame(m, arts):
    """What stands behind the front panel: cream above and at the right edge, rust red round the drives, a grille below."""
    y0, y1 = FRAME_Y
    cream = block("frame", (19.7, 161.6), (y0, y1), (160, 581.4), m["pearl"], 0.4)
    geo.cut(cream, [block("s", (0, 143), (0, 40), (150, 499), None)], m["pearl"])
    geo.cut(cream, plate_holes(0, 40)[:1], m["pearl"])
    red = block("frame", (19.7, 143.2), (y0, y1), (160, 499.2), m["rust"])
    geo.cut(red, plate_holes(0, 40), m["rust"])
    grille = block("frame", (19.7, 161.6), (y0, y1), (3.2, 160.2), m["rust"])
    cells = [
        block("s", (25 + 22.6 * i, 43 + 22.6 * i), (0, 40), (12 + 24 * j, 31 + 24 * j), None)
        for i in range(6)
        for j in range(6)
    ]
    geo.cut(grille, cells, m["rust"])
    out = [cream, red, grille]
    # back of the finger recess in the right side
    out.append(block("frame", (149.4, 150.8), (39, 68), (226, 334), m["rust"]))
    # flanges that join it to the case
    out.append(block("frame", (160.0, 162.0), (y1 - 0.2, 25), (3.0, 566), m["rust"]))
    out.append(block("frame", (19.8, 162.0), (y1 - 0.2, 25), (3.0, 5.0), m["rust"]))
    out.append(block("frame", (19.8, 162.0), (y1 - 0.2, 25), (564, 566), m["rust"]))
    # holes and the screw beside the switch
    for x, z, r, mat in ((94.5, 528, 4.6, "void"), (122, 534, 3.8, "shell"), (90, 501.4, 3.6, "shell")):
        out.append(geo.prism("mark", ports.circle(r, 18, x, z), "y", y0 - 0.12, y0 + 0.4, m[mat]))
    out.append(geo.prism("mark", ports.circle(2.6, 6, 145, 511), "y", y0 - 0.12, y0 + 0.4, m["void"]))
    head = geo.prism("frontscrew", ports.circle(4.4, 20, 97.5, 561), "y", y0 - 1.6, y0 + 0.4, m["chrome"], 0.5, 1)
    geo.cut(head, [block("s", (96.8, 98.2), (0, y0 - 1.0), (550, 570), None)], m["dark"])
    return [*out, head]


def case_fittings(arts):
    """Foot pivots on the floor, the ridge that guides the front ends of the cards, foam beside the loudspeaker."""
    k = Kit(arts)
    for x, y in ((48, 128), (118, 354)):
        k.at(x, y, 3.0).tube([(18, 0), (18, 1.4), (6, 1.5)], "zincdark", "z", 28)
        k.tube([(6.2, 1.4), (6.2, 6.0)], "zinc", "z", 6)
    k.span((126, 161.5), (150, 153), (4, 196), "rustplate")
    for n in range(1, 9):
        z = pcb.lay.slot_h(n) + pcb.lay.LOW_Z
        k.span((120, 126.2), (150, 153), (z + 3, z + 15), "rustplate")
    k.span((152, 161.8), (25.2, 66), (24, 196), "foam")
    return k


def psu(m, arts):
    """The supply: block at the rear, lower box towards the front, perforated upper half, fan in its floor."""
    k = Kit(arts)
    k.span((26, 158), (196, 464.6), (445, 562), "psusteel")
    k.span((26, 158), (42, 196.2), (501, 562), "psusteel")
    k.picture("perf_a", (42.6, 464.2), (504.5, 561.4), 25.9)
    k.span((24.8, 26.2), (42, 464), (502.4, 504.0), "zinc")
    k.picture("danger", (389, 463), (450, 502), 25.8)
    k.picture("rating", (201, 334), (455, 499), 25.8)
    k.span((23.6, 26), (222, 339), (503.0, 507.4), "clip")
    for y, z in ((455, 507), (52, 553), (378, 450), (268, 450), (190, 507)):
        k.head(25.9, y, z)
    # ears that hold it at the front, and the box of the switch
    k.span((23.4, 80.6), (15.6, 60), (494.4, 551.4), "psudark")
    k.span((80, 104), (25, 26.4), (505, 545), "psusteel")
    k.span((80, 82), (25, 44), (505, 545), "psusteel")
    # sockets of the drives' power: P1 in use, P3 with a blank
    k.span((38, 64), (334, 364), (432, 445.2), "nylon")
    k.span((40, 60), (384, 404), (436, 445.2), "nylon")
    # fan: well, hub and wire guard
    fan = (92, 258, 444.9)
    k.turned(*fan, DOWN).label("fan", 118, 118)
    for r in (17, 27, 37, 47, 55):
        ring = [(r * math.cos(math.tau * i / 28), r * math.sin(math.tau * i / 28), 3.4) for i in range(29)]
        k.wire(ring, 0.9, "tin", 4)
    for i in range(4):
        c, s = math.cos(math.pi * (i + 0.5) / 2), math.sin(math.pi * (i + 0.5) / 2)
        k.wire([(17 * c, 17 * s, 3.0), (62 * c, 62 * s, 3.0), (64 * c, 64 * s, 0)], 1.0, "tin", 4)
    # leads and plug of the system board
    k.at()
    cols = ("wred", "wblack", "wyellow", "wwhite", "wred", "wblue", "wblack", "wred", "wyellow", "wblack")
    for i, col in enumerate(cols):
        a, b = i % 5, i // 5
        pts = [
            (92 + 7 * b, 456 - 3.4 * a, 446),
            (94 + 7 * b, 455 - 3.4 * a, 436),
            (98 + 8 * b, 436 - 4 * a, 424 + 2 * a),
            (106, 400 - 5 * a, 420 - 3 * b + a),
            (118, 388 - 6.4 * a, 418 - 7 * b),
            (129, 388 - 6.4 * a, 418 - 7 * b),
        ]
        k.lead(pts, 1.25, col, 5, 4)
    y, z = pcb.lay.REAR_Y - pcb.lay.POWER[0], pcb.lay.POWER[1] + pcb.lay.LOW_Z
    k.span((127, 142.4), (y - 17, y + 17), (z - 9, z + 9), "wwhite")
    return k


def cage(m, arts):
    """Support of the two diskette drives, open to the front, with white snaps at its rear."""
    c = m["cage"]
    x0, x1, y0, y1, z0, z1 = 28.6, 142, 28, 168, 376.4, 494
    side = block("cage", (x0, x0 + 1.4), (y0, y1), (z0, z1), c)
    holes = [
        geo.prism("s", geo.rrect(b - a, q - p, 4, 3, (a + b) / 2, (p + q) / 2), "x", 0, 60, None)
        for a, b, p, q in ((101, 157, 456, 488), (39, 90, 439, 488), (100, 158, 396, 417), (38, 90, 381.5, 417))
    ]
    geo.cut(side, holes, c)
    top = block("cage", (x0, x1), (y0, y1), (z1 - 1.4, z1), c)
    geo.cut(
        top,
        [
            geo.prism("s", [(44, a), (126, a + 14), (126, a + 28), (44, a + 14)], "z", z1 - 9, z1 + 9, None)
            for a in (34, 66, 98, 128)
        ],
        c,
    )
    out = [side, top, block("cage", (x1 - 1.4, x1), (y0, y1), (z0, z1), c)]
    out += [block("cage", (x0, x1), (y0, y1), z, c) for z in ((z0, z0 + 1.4), (434, 435.4))]
    k = Kit(arts)
    for z in (386, 414, 446, 474):
        k.span((29, 44), (166, 175), (z - 5, z + 5), "clip", 0.8)
        k.span((26.4, 29), (152, 172), (z - 3.4, z + 3.4), "clip")
    for y, z in ((150, 480), (150, 424), (48, 431), (96, 431)):
        k.head(28.5, y, z, 3.0)
    return [*out, k.make("bits_cage", m["inside"])]


def speaker(m, arts):
    """Loudspeaker facing the front on a plastic arm, with the holder of the battery and its rust red plate."""
    k = Kit(arts)
    c = (60, 88)
    k.at(c[0], 0, c[1]).tube([(27, 40), (28, 41), (28, 43.4), (24, 46), (14, 53), (13, 60)], "brassring", "y", 32)
    k.tube([(25, 39.5), (8, 40.2)][::-1], "cone", "y", 28)
    k.span((42, 78), (58, 63.6), (74, 104), "wblack")
    k.span((36, 84), (64, 100), (56, 61), "wblack")
    k.span((80, 84), (64, 100), (56, 94), "wblack")
    k.span((36, 84), (95, 100), (56, 100), "wblack")
    k.span((30, 90), (100, 107), (52, 113), "rustplate", 0.8)
    k.span((40, 80), (92, 101), (104, 109), "wblack")
    way = [(44, 107, 66), (44, 118, 62), (70, 136, 74), (110, 158, 100), (126, 176, 118), (138, 184, 122)]
    k.twist(way, ("wyellow", "wblack"), 0.9, 9, 7)
    k.span((131, 144.4), (180.6, 187.4), (115, 129), "nylon")
    return k


def battery(arts):
    k = Kit(arts)
    k.span((40, 79), (64.6, 79), (61.6, 95), "wblack", 0.6)
    k.span((40, 79), (79, 94.4), (61.6, 95), "copper", 0.6)
    k.span((39.8, 79.2), (78.4, 79.8), (61.4, 95.2), "wblue")
    return k
