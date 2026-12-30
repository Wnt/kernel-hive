"""Inside of the SGI Indy: every part its own object, in the frame of `sgi.system`.

MEASURED  everything on the boards, both faces (see `indy_layout`); 72-pin SIMM 108 x 25.4 mm
          and 3.5-inch disk 146 x 101.6 x 25.4 mm (their standards). Order of taking apart:
          chapter 8 of the Indy Owner's Guide (007-9804).
SCALED    sheet metal, supply, brackets, heat sinks and cables from overhead and slanted photos
          at archive.irixnet.org (sgistuff), Commons "SGI indy open.jpg" and video stills.
ESTIMATED heights above the chassis floor to about 2 mm, the ribbon's path, the lid's inside.
"""

import math

import geo
from machines.indy.boards import cheap_box, cpu, Face, graphics, loose, mainboard, materials, screw, simm, swatch
from machines.indy import inside_art as indy_inside_art
from machines.indy import layout as lay
from openable import Part, move
import sgi
import sgi_rear

F, B = -sgi.D / 2, sgi.D / 2
FRONT = B - 334.0  # the metal box is shorter than its skin
SPLIT = -94.6  # power supply | computer


def hexes(rows, pitch, rad, make):
    """Holes in staggered rows. rows = (first, last, height); make(along, height, rad)."""
    out = []
    for j, (a, b, h) in enumerate(rows):
        n = int((b - a - (j % 2) * pitch / 2) / pitch + 1e-6)
        out += [make(a + (j % 2) * pitch / 2 + i * pitch, h, rad) for i in range(n + 1)]
    return out


def along_y(x):
    return lambda y, h, r: geo.cylinder("s", r, x - 4, x + 4, "x", None, (y, h), 6)


def along_x(y):
    return lambda x, h, r: geo.cylinder("s", r, y - 4, y + 4, "y", None, (x, h), 8)


SIDE_ROWS = [(FRONT + 34, -6 if j > 1 else 118, 13 + j * 5.4) for j in range(8)]
SIDE_MORE = [(48, 84, 40 + j * 5.4) for j in range(3)]


def chassis(m, arts, panel):
    z, k = m["zinc"], loose(arts)
    top, x1, w = 66.5, 194.6, 1.0
    mid, cx = (B + FRONT) / 2, (x1 + SPLIT) / 2
    out = [cheap_box((x1 - SPLIT, 333, w), (cx, mid, 3.5), z), *panel]
    front = cheap_box((x1 - SPLIT, w, top - 3.5), (cx, FRONT + 0.5, 3.5), z)
    put = along_x(FRONT)
    geo.cut(front, hexes([(-8 + (1 if j in (0, 3) else 0) * 3.4, 38, 27 + 6 * j) for j in range(4)], 7.6, 2.9, put), z)
    geo.cut(front, [put(x, h, 2.9) for x, h in ((-40, 45), (-32, 45), (-40, 39), (-32, 39), (-40, 29))], z)
    geo.cut(front, [geo.box("s", (13, 8, 8), (100, FRONT, h), None, 0) for h in (18, 46)], z)
    geo.cut(front, [geo.cylinder("s", 4.6, FRONT - 4, FRONT + 4, "y", None, (142, h), 16) for h in (22, 50)], z)
    out.append(front)
    for h in (18, 46):  # the release springs and the arrows pressed beside them
        out.append(geo.box("btn", (11, 1.2, 6.4), (100.6, FRONT + 1.4, h + 0.8), z, 0.4, 1))
        out.append(geo.cylinder("btn", 3.6, FRONT + 0.6, FRONT + 1.8, "y", z, (142.8, h + 4), 16, 0.4))
        arrow = [(66, h + 4), (72, h + 7), (72, h + 5), (86, h + 5), (86, h + 3), (72, h + 3), (72, h + 1)]
        out.append(geo.prism("arrow", arrow, "y", FRONT - 0.35, FRONT + 0.5, z))
    # vented flank with the slit of the floppy drive
    side = cheap_box((w, 333, top - 3.5), (x1 - 0.5, mid, 3.5), z)
    fl = F + 63
    geo.cut(
        side,
        [
            geo.prism(
                "s",
                [
                    (fl - 48, 52),
                    (fl - 15, 52),
                    (fl - 15, 48.6),
                    (fl + 15, 48.6),
                    (fl + 15, 52),
                    (fl + 48, 52),
                    (fl + 48, 56.4),
                    (fl - 48, 56.4),
                ],
                "x",
                x1 - 4,
                x1 + 4,
                None,
            )
        ],
        z,
    )
    geo.cut(
        side,
        hexes([(22 + (12 if j in (0, 8) else 0), 160, 11.5 + j * 5.3) for j in range(9)], 6.2, 2.5, along_y(x1)),
        z,
    )
    geo.cut(side, [along_y(x1)(fl + 14 + a * 7, 18 + b * 6, 2.8) for a, b in ((0, 0), (1, 0), (2, 0), (3, 0), (0, 2), (1, 2), (2, 2), (1, 3), (2, 3), (4, 4))], z)  # fmt: skip
    out.append(side)
    # wall against the power supply, open where the loom comes through
    wall = cheap_box((w, 326, 58), (SPLIT + 0.8, B - 170, 3.5), z)
    geo.cut(wall, [geo.box("s", (8, 34, 40), (SPLIT, LOOM_Y - 4, 34), None, 0)], z)
    geo.cut(
        wall,
        hexes(SIDE_ROWS[2:], 6.4, 2.3, along_y(SPLIT + 0.8)) + hexes(SIDE_MORE, 6.4, 2.3, along_y(SPLIT + 0.8)),
        m["dark"],
    )
    out.append(wall)
    # folded rims, with the little lances that catch the cover
    out.append(cheap_box((x1 - SPLIT, 12, w), (cx, B - 6, top), z))
    out.append(cheap_box((x1 - SPLIT, 1, 5), (cx, B - 12, top - 4), z))
    out.append(cheap_box((160, 5, w), (SPLIT + 80, FRONT + 2.5, top), z))
    out.append(cheap_box((5, 320, w), (x1 - 2.5, B - 170, top), z))
    # the rim stops at the opening of the loom: the supply lifts straight out with its wires
    for y0, y1 in ((B - 328, LOOM_Y - 21), (LOOM_Y + 13, B - 12)):
        out.append(cheap_box((4, y1 - y0, w), (SPLIT + 2.6, (y0 + y1) / 2, 61.5), z))
    for x in (-50, 88):
        out.append(geo.prism("lance", [(x - 3, B - 8), (x + 3, B - 8), (x, B - 5)], "z", top + 1, top + 1.5, z))
    # inner brackets of the two option slots, lip at the foot
    for x, wd in ((56, 86), (145, 80)):
        out.append(cheap_box((wd, 0.9, 14), (x, B - 5.4, top - 14.5), z))
        out.append(cheap_box((wd, 5, 0.9), (x, B - 7.8, top - 14.5), z))
        k.at(x - wd / 2 + 6, B - 5.8, top - 7, rx=90)
        k.tube([(1.9, 0), (1.9, 4), (1.2, 5)], "silver", n=10)
        k.at()
    screw(k, SPLIT + 7, FRONT + 6, top + 1, 4)
    for x, y in ((-60, 6), (20, -40), (-86, -60)):
        screw(k, x, y, 4.5)
    # pressed floor: domes the boards and the disk stand on, long ribs
    for x, y in ((24, -118), (24, -62), (150, -36), (-60, -100), (4, -132), (110, -100)):
        out.append(geo.cylinder("dome", 7, 4.4, 6.2, "z", z, (x, y), 20, 1.4))
    for x, y in ((170, 145), (170, -140), (-80, 145), (-80, -140)):
        out.append(geo.cylinder("foot", 9, 0.4, 3.5, "z", m["dark"], (x, y), 16, 0.6))
    out.append(k.make("bits", m["print"]))
    return out


LOOM_Y = 20.0


def psu(m, arts, rear):
    x0, x1, y0, y1, h = -194.4, SPLIT - 0.4, FRONT, B - 5, 67.0
    z, cx, cy = m["zinc"], (x0 + x1) / 2, (y0 + y1) / 2
    box = geo.box("psu", (x1 - x0, y1 - y0, h - 3.5), (cx, cy, 3.5), z, 0.9, 2)
    put = along_x(y0)
    geo.cut(
        box,
        hexes([(cx - 26 + (4.6 if j in (0, 4) else 0) * 2, cx + 27, 15 + j * 7) for j in range(5)], 8.8, 3.3, put),
        m["dark"],
    )
    # catch of the cover: a long slot, wider at its front end
    cross = [(-142, 66), (-134, 66), (-134, 78), (-131, 78), (-131, 88), (-134, 88), (-134, 106), (-142, 106), (-142, 88), (-145, 88), (-145, 78), (-142, 78)]  # fmt: skip
    geo.cut(box, [geo.prism("s", cross, "z", h - 9, h + 2, None)], m["dark"])
    geo.cut(box, [geo.box("s", (10, 22, 40), (x1, LOOM_Y, 38), None, 0)], m["dark"])
    geo.cut(box, hexes(SIDE_ROWS, 6.4, 2.5, along_y(x1)) + hexes(SIDE_MORE, 6.4, 2.5, along_y(x1)), m["dark"])
    geo.cut(box, [geo.box("s", (5, 13, 2.4), (x0, y, h - 4.4), None, 0) for y in (-110, -30, 50, 120)], m["dark"])
    grille = [
        geo.box("s", (6.6, 6, 8), (x0 + 12 + i * 8.4, y1 - 12 - j * 7.6, 0), None, 0)
        for i in range(10)
        for j in range(8)
    ]
    geo.cut(box, grille, m["dark"])
    out = [box, *rear, cheap_box((x1 - x0, 5.2, 0.9), (cx, B - 2.4, h - 0.5), z)]
    out.append(cheap_box((x1 - x0, 1, 6), (cx, B - 5.6, h - 5.4), z))
    for y in (FRONT + 60, 60):
        out.append(geo.prism("bump", geo.rrect(13, 24, 6, 6, cx, y), "z", 2.7, 3.6, m["dark"]))
    # folded cover: its joint near the inner edge and the edge that laps over the side
    out.append(cheap_box((0.35, y1 - y0 - 4, 0.25), (x1 - 7, cy, h - 0.12), m["dark"]))
    out.append(cheap_box((6.4, y1 - y0 - 6, 0.7), (x1 - 3.4, cy, h), z))
    for name, w, d, x, y in (("warning", 54.4, 137.6, -160.5, -74), ("rating", 42, 99, -168, 62)):
        out.append(geo.decal(name, w, d, (x, y, h + 0.12), (1, 0, 0), (0, 1, 0), m["print"], arts[name]))
    # front-panel buttons and light, reached through the plastic
    for x, zz in ((-172.7, 58), (-121, 60), (-107, 60), (-172, 48)):
        out.append(geo.cylinder("btn", 2.6, y0 - 2.6, y0, "y", m["ivory"], (x, zz), 12, 0.6))
    for x, zz in ((-189, 58), (-189, 12), (-100, 12), (-100, 30), (-183, 40), (-108, 48)):
        out.append(geo.cylinder("scr", 2.6, y0 - 1.2, y0, "y", m["steel"], (x, zz), 12, 0.4))
    # loom: grommet, shrunk sleeve, then every wire on its own to the main board
    px, py = lay.MAIN.place(*lay.MAIN_POWER)
    pz = lay.MAIN.at[2]
    out.append(geo.box("grommet", (5, 19, 19), (x1 + 0.6, LOOM_Y, 40), m["black"], 2.4, 2))
    sleeve = [(x1 - 3, LOOM_Y, 49), (x1 + 8, LOOM_Y + 0.6, 50), (x1 + 21, LOOM_Y + 3, 52.5)]
    out.append(swatch(geo.tube("sleeve", sleeve, 7.2, m["print"], 14, 3), arts["sleeve"]))
    plug = geo.box("plug", (42.6, 9.2, 15), (px, py, pz + 5), m["print"], 0.6, 1)
    wells = [
        geo.box("s", (3.2, 3.4, 5), (px + (i - 4.5) * 4.2, py + s * 2.2, pz + 17), None, 0)
        for i in range(10)
        for s in (-1, 1)
    ]
    geo.cut(plug, wells, m["print"])
    out.append(swatch(plug, arts["white"]))
    colours = "bkgkkrkrkrkrrrrrwowp"
    V = geo.Vector
    for i, c in enumerate(colours):
        t, a = i / 19, i * 2.4
        r = 5.6 * math.sqrt((i + 0.5) / 20)
        lean, lift = r * math.cos(a), r * math.sin(a)
        ex, ey = px + (i // 2 - 4.5) * 4.2, py + (2.2 if i % 2 else -2.2)
        if i < 3:  # two run round the outside, in front of the others
            t += 0.55
        pts = [(x1 + 17, LOOM_Y + 2.4 + lean, 51.6 + lift), (x1 + 25, LOOM_Y + 5 + lean * 1.1, 53.6 + lift),
               (x1 + 33 + 9 * t, LOOM_Y + 8 + 6 * t + lean * 0.8, 55 + lift * 0.9), (x1 + 41 + 21 * t, LOOM_Y + 4 + 7 * t + lean * 0.5, 54 + lift * 0.8),
               (x1 + 41 + 24 * t, LOOM_Y - 7 + 3 * t, 46.5 + lift * 0.6), (ex + 3 + 4 * t, ey + 3, pz + 28), (ex, ey, pz + 22), (ex, ey, pz + 17)]  # fmt: skip
        out.append(swatch(geo.tube("wire", [V(p) for p in pts], 1.25, m["print"], 6, 4), arts[c + "wire"]))
    return out


def bracket(m, z0, tall):
    """One of the two stacked drive carriers: a plate, two walls, rims with three windows
    each, cut across the fold."""
    x0, x1, y0, y1 = 70.0, 191.0, -153.5, -47.5
    z, cx, cy = m["zinc"], (x0 + x1) / 2, (y0 + y1) / 2
    plate = cheap_box((x1 - x0, y1 - y0 - 1, 1), (cx, cy, z0), z)
    cuts = [
        geo.box("s", (22, 24, 8), (92, cy + 14, z0 - 3), None, 1, 1),
        geo.box("s", (13, 17, 8), (150, cy - 24, z0 - 3), None, 1, 1),
    ]
    cuts += [
        geo.cylinder("s", 2.2, z0 - 3, z0 + 5, "z", None, (x, y), 10)
        for x in (84, 126, 172)
        for y in (cy - 38, cy + 38)
    ]
    geo.cut(plate, cuts, z)
    out = [plate]
    for s in (-1, 1):
        y = cy + s * (y1 - y0) / 2
        wall = cheap_box((x1 - x0, 1, tall - 0.6), (cx, y - s * 0.5, z0), z)
        rim = cheap_box((x1 - x0, 18, 1), (cx, y - s * 9, z0 + tall - 1), z)
        for q in (wall, rim):
            geo.cut(q, [geo.box("s", (20, 22, 12), (x, y, z0 + tall - 6), None, 2.6, 2) for x in (92, 131, 170)], z)
        geo.cut(
            wall, [geo.cylinder("s", 2.2, y - 5, y + 5, "y", None, (x, z0 + tall * 0.4), 10) for x in (88, 130, 172)], z
        )
        out += [wall, rim]
        out.append(cheap_box((x1 - x0, 1, 3), (cx, y - s * 17.6, z0 + tall - 4), z))
    # tongue and catch at the vented end
    out.append(cheap_box((10, 26, 1), (x1 + 0.6, cy, z0), z))
    out.append(geo.box("catch", (9, 11, 2.4), (x1 - 8, cy + 34, z0 + 0.6), z, 0.9, 2))
    return out


def brackets(m, arts, z0, tall):
    k = loose(arts)
    for x in (84, 126, 172):  # the disk's screws, from below
        for y in (-138.5, -62.5):
            k.at(x, y, z0, rx=180)
            k.tube([(3, 0), (3, 1), (1.9, 1.9)], "silver", n=12)
    k.at()
    return [*bracket(m, z0, tall), k.make("bits", m["print"])]


def hdd(m, arts):
    x0, x1, y0, y1, z0 = 40.0, 186.0, -151.3, -49.7, 7.2
    cx, cy, k = (x0 + x1) / 2, (y0 + y1) / 2, loose(arts)
    base = geo.box("hda", (146, 101.6, 16), (cx, cy, z0 + 3), m["black"], 1.2, 2)
    for y in (y0, y1):
        geo.cut(
            base, [geo.cylinder("s", 1.7, y - 3, y + 3, "y", None, (x, z0 + 7), 10) for x in (56, 100, 158)], m["dark"]
        )
        geo.cut(base, [geo.box("s", (30, 3, 5), (x, y, z0 + 12), None, 0) for x in (78, 128)], m["black"])
    lid = geo.prism("cap", geo.rrect(145, 100.6, 4, 4, cx, cy), "z", z0 + 19.4, z0 + 24.8, m["black"], 0.9, 2)
    out = [base, lid]
    out.append(geo.decal("label", 143, 98.6, (cx, cy, z0 + 24.92), (1, 0, 0), (0, 1, 0), m["print"], arts["disk"]))
    b = lay.Board((140, 98), (cx - 70, cy + 49, z0 + 2.6), 1.4)
    f = Face(arts, b, "disk_board", True)
    out.append(f.plate(m, f))
    f.parts([(40, 30, 20, 20, 2.6, "qfp", 0, 0), (76, 34, 14, 14, 2.4, "qfp", 0, 0), (40, 66, 16, 16, 2.8, "plcc", 0, 0), (72, 70, 18, 7.4, 2.2, "so:v", 0, 0),
             (104, 26, 14, 20, 2.4, "qfp", 0, 0), (104, 64, 18, 7.4, 2.2, "so:v", 0, 0), (122, 80, 9, 4, 1.6, "so:v", 0, 0), (20, 84, 9, 4, 1.6, "so:v", 0, 0)])  # fmt: skip
    # connectors at the back: 50 pins and the power inlet
    k.box(3, 70, 0.8, "chip", x0 + 1, cy + 10, z0 + 4)
    k.box(3, 70, 0.8, "chip", x0 + 1, cy + 10, z0 + 11)
    k.box(8, 70, 7, "chip", x0 + 5, cy + 10, z0 + 4.4)
    for i in range(25):
        for h in (6.4, 8.9):
            k.box(6, 0.64, 0.64, "gold", x0 + 0.4, cy + 10 + (i - 12) * 2.54, z0 + h)
    k.box(11, 23, 10, "white", x0 + 5, cy - 38, z0 + 3.4)
    for x, y in ((-68, 45), (-68, -45), (68, 45), (68, -45)):
        screw(k, cx + x, cy + y, z0 + 24.8, 2.4, 0.7)
    return [*out, f.make(m), k.make("bits", m["print"])]


def scsi(m, arts):
    """Ribbon from the main board's header to the disk, its terminator, and the disk's power."""
    hx, hy = lay.MAIN.place(137.8, 205.8)
    hz, k = lay.MAIN.at[2], loose(arts)
    cy, w = -88.6, 63.0
    V = geo.Vector
    # centre and direction of the ribbon's width, header first
    keys = [((hx, hy, hz + 13), (1, 0, 0)), ((hx, hy, hz + 20), (1, 0, 0)), ((hx - 3, hy - 6, hz + 25.5), (1, -0.02, 0)), ((hx - 12, hy - 17, hz + 26), (1, 0.18, -0.12)),
            ((hx - 24, hy - 27, hz + 25), (0.86, 0.45, -0.25)), ((22, hy - 36, 34), (0.45, 0.8, -0.35)),
            ((15, -82, 33), (0.08, 1, -0.06)), ((11, cy, 25), (0, 1, 0)), ((13.5, cy, 16.6), (0, 1, 0)), ((22, cy, 14), (0, 1, 0)), ((28, cy, 14), (0, 1, 0))]  # fmt: skip
    pts = [V(q[0]) for q in keys]
    dirs = [V(q[1]).normalized() for q in keys]
    per, path = 5, []
    for i in range(len(keys) - 1):
        a, p, q, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for s in range(per + (i == len(keys) - 2)):
            t = s / per
            c = 0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - d) * t * t + (3 * p - a - 3 * q + d) * t**3)
            path.append((c, dirs[i].lerp(dirs[i + 1], t).normalized()))
    u0, v0, u1, v1 = arts["ribbon"]
    loops = []
    for i, (c, wd) in enumerate(path):
        run = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized()
        n = run.cross(wd).normalized() * 0.45
        loops.append([c + wd * w / 2 + n, c - wd * w / 2 + n, c - wd * w / 2 - n, c + wd * w / 2 - n])
    strip = geo.loft("ribbon", loops, m["print"])
    lay_ = strip.data.uv_layers.new(name="art")
    for lp in strip.data.loops:
        side = lp.vertex_index % 4 in (0, 3)
        lay_.data[lp.index].uv = (u0 if side else u1, v0 + (v1 - v0) * (0.2 + 0.6 * ((lp.vertex_index // 4) % 2)))
    out = [strip]
    # crimped plugs: body, clamp, keyed nose
    out.append(geo.box("idc", (68, 6, 9), (hx, hy, hz + 3), m["black"], 0.4, 1))
    out.append(geo.box("idc", (70, 7, 3.4), (hx, hy, hz + 12.4), m["black"], 0.7, 1))
    out.append(geo.box("idc", (9, 68, 6.4), (32.6, cy, 11.4), m["black"], 0.4, 1))
    out.append(geo.box("idc", (3.6, 71, 8), (26.4, cy, 10.4), m["black"], 0.7, 1))
    # active terminator: ivory case on a black connector, on the ribbon's last plug
    out.append(geo.box("idc", (7, 74, 24), (22.6, cy, 38), m["black"], 0.5, 1))
    out.append(swatch(geo.box("term", (12, 76, 27), (13, cy, 36), m["print"], 1.4, 2), arts["cream"]))
    for i in range(25):
        for q in (-1, 1):
            k.box(0.1, 1.1, 1.4, "gold", 26.2, cy + (i - 12) * 2.54, 49 + q * 3)
    sx, sy = lay.MAIN.place(*lay.MAIN_DISK_POWER)
    for i, c in enumerate("rkky"):
        d = (i - 1.5) * 4.4
        pts = [(sx + d, sy, hz + 15), (sx + d, sy, hz + 24), (sx - 14 + d * 0.5, sy - 10, hz + 30), (64, sy - 13 + d * 0.5, 45), (36, -62 + d * 0.3, 60 - i),
               (2 + i * 1.4, -74, 52 - i * 2), (-2 + i * 1.4, -108, 33 - i * 2), (8, -122 + d * 0.6, 17), (30, -139.4 + d, 14.6)]  # fmt: skip
        out.append(swatch(geo.tube("wire", [V(p) for p in pts], 1.2, m["print"], 6, 5), arts[c + "wire"]))
    out.append(swatch(geo.box("plug", (19.6, 7, 12), (sx, sy, hz + 4), m["print"], 0.6, 1), arts["white"]))
    y, h = -138.6, 10.6  # four-way plug, two corners cut so that it fits one way only
    pts = [(y - 10.5, h), (y + 10.5, h), (y + 10.5, h + 6), (y + 8.5, h + 8), (y - 8.5, h + 8), (y - 10.5, h + 6)]
    plug = geo.prism("plug", pts, "x", 22.5, 39.5, m["print"], 0.4, 1)
    wells = [
        geo.cylinder("s", 1.6, x, x + 5, "x", None, (y + (i - 1.5) * 5.08, h + 4), 10)
        for i in range(4)
        for x in (20, 37)
    ]
    geo.cut(plug, wells, m["print"])
    out.append(swatch(plug, arts["white"]))
    out.append(k.make("bits", m["print"]))
    return out


def lid_inside(m):
    """What the cover hides: ribs round the edge and the sheet-metal shield."""
    z = sgi.H - 3.0
    out = [cheap_box((372, 322, 0.5), (0, -4, z - 0.7), m["zinc"])]
    for s in (-1, 1):
        for i in range(17):
            out.append(cheap_box((5.4, 1.5, 9), (s * 192.6, -152 + i * 19, z - 9), m["bluein"]))
    for i in range(20):
        out.append(cheap_box((1.5, 4.4, 9), (-180 + i * 19, F + 5.4, z - 9), m["bluein"]))
        if i < 19:  # spring fingers of the shield
            out.append(cheap_box((9, 5, 0.6), (-171 + i * 19, 159, z - 2.4), m["zinc"]))
    for x in (-150, -50, 50, 150):
        for y in (-130, 120):
            out.append(geo.cylinder("boss", 3.4, z - 3.4, z - 0.6, "z", m["bluein"], (x, y), 14, 0.5))
    return out


# --- the set -----------------------------------------------------------------------

# name: Finnish, English, one sentence, moves (step, (x, y, z) in mm)
INFO = {
    "panel_lid": ("Plastic cover", "One moulding without screws; the latch at the rear releases it.",
                  [(1, (0, 0, 3)), (1, (0, -46, 0)), (2, (0, -22, 0)), (2, (0, 0, 330)), (2, (0, 212, 0))]),
    "drive_cage_top": ("Upper drive bracket", "Fitted even when empty, as it holds up the monitor that stands on the cover.",
                       [(3, (-3, 0, 0)), (3, (0, 0, 150)), (3, (190, 0, 0))]),
    "cable_scsi": ("SCSI cable", "The ribbon, its terminator and the disk's power lead.", [(4, (0, 0, 130)), (4, (70, -205, 0))]),
    "hdd": ("Hard disk", "The 3.5-inch SCSI disk that IRIX starts from.", [(5, (0, 0, 25)), (5, (0, 4, 0)), (5, (0, 0, 80)), (5, (190, -30, 0))]),
    "drive_cage": ("Lower drive bracket", "Holds the hard disk. The drives sit one above the other, each in its own bracket.", [(6, (-6, 6, 0)), (6, (0, 0, 70)), (6, (196, -36, 0)), (6, (0, 0, -48))]),
    "card_cpu": ("CPU module", "The MIPS processor sits under the pin heat sink. Two screws hold the module.",
                 [(7, (0, 0, 14)), (7, (0, 6, 0)), (7, (0, 0, 96)), (7, (-20, -205, 0))]),
    "ram": ("Memory modules", "Eight 72-pin modules, fitted in groups of four.", [(9, (0, 0, 120)), (9, (0, 205, 0))]),
    "card_graphics": ("Graphics board", "The Newport board, with its REX3 chip under the black heat sink.",
                      [(10, (0, -20, 0)), (10, (0, 0, 165)), (10, (225, 219, -75))]),
    "psu": ("Power supply", "Sony's 171 W supply, which also carries the front buttons.",
            [(8, (0, -9, 0)), (8, (0, 0, 80)), (8, (-150, 0, -40))]),
    "mainboard": ("Main board", "Memory controller MC, video chip VINO, audio chip HAL2 and every rear connector but the monitor's.",
                  [(11, (0, -24, 0)), (11, (0, 0, 74)), (11, (0, 225, 0))]),
    "base": ("Metal chassis", "The steel floor and walls of the case. Every other part hooks, slides or screws into it.", []),
}  # fmt: skip


def parts(a, arts):
    """name -> objects, everything in place."""
    m = materials(a)
    rear = sgi_rear.rear(m, arts, B, thin=True)
    out = {
        "panel_lid": [*sgi.cover(m, arts, 3.0), *lid_inside(m)],
        "base": chassis(m, arts, rear["panel"]),
        "psu": psu(m, arts, rear["psu"]),
        "mainboard": mainboard(m, arts, rear["board"]),
        "card_graphics": graphics(m, arts, rear["gfx"]),
        "card_cpu": cpu(m, arts),
        "hdd": hdd(m, arts),
        "drive_cage": brackets(m, arts, 5.2, 27),
        "drive_cage_top": brackets(m, arts, 35.5, 29),
        "cable_scsi": scsi(m, arts),
    }
    out["ram"] = [q for i in range(1, 9) for q in simm(m, arts, i)]
    return out


STEPS = (
    "Release the latch and slide the cover forward",
    "Lift the cover off",
    "Take out the upper drive bracket",
    "Unplug the SCSI and power cable",
    "Take out the hard disk",
    "Take out the lower drive bracket",
    "Unscrew the CPU module",
    "Lift out the power supply",
    "Pull the memory modules",
    "Lift off the graphics board",
    "Take out the main board",
)
BIG = ("panel_lid", "base", "psu", "mainboard", "card_graphics")


def motions(moves):
    """Moves of one step follow each other."""
    out = []
    for step in sorted({s for s, _ in moves}):
        run = [by for s, by in moves if s == step]
        far = [max(math.dist(by, (0, 0, 0)), 40) for by in run]
        t = 0.0
        for by, d in zip(run, far, strict=True):
            out.append(move(step, by, (round(t, 3), round(t + d / sum(far), 3))))
            t += d / sum(far)
    return out


def indy_open_art(a):
    return indy_inside_art.artwork(a)


def indy_open(a, arts):
    made = []
    for name, objs in parts(a, arts).items():
        label, note, moves = INFO[name]
        size = 2048 if name in BIG else 512 if name == "ram" else 1024
        made.append(Part(name, label, objs, motions(moves), ao=(size, size), note=note or ""))
    return {"parts": made, "steps": STEPS, "at": (-60, 95, 0),
            "replaces": ["system"]}  # fmt: skip
