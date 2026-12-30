"""The 8010's processor cabinet comes apart in the order of 600P84227, sections 3 and 4: covers, maintenance panel, wiring, floppy drive,
mains board, rigid disk, power supply, fans with filter and transformer, and the six boards of the card cage.

The outside and the frame come from unit.py, so the closed and the open machine are one. Places: layout.py;
units: drives.py; boards: cards.py; prints: inside_art.py. Sources: sources.md, "Inside".
"""

import math

import bits
import bpy
import geo
import openable as op
import pipeline as pl
from inside import cable, smooth
from machines import merge
from machines.star8010 import (
    cards as star8010_cards, drives as star8010_drives, floppy as star8010_floppy, model as star8010,
    unit as star8010_unit
)
from machines.star8010 import layout as lay

kc, dr, unit = star8010_cards, star8010_drives, star8010_unit
bar, facing, rod = kc.bar, kc.facing, kc.rod

STEPS = (
    "Turn the studs and pull off the front and rear covers",
    "Lift the side covers off their hooks",
    "Undo the six nuts and lift off the top cover",
    "Pull out the maintenance panel",
    "Unplug the wiring harness and take it out",
    "Remove the brackets and slide out the floppy drive",
    "Lift the mains board off its hooks",
    "Slide out the rigid disk and take off its cover",
    "Pull out the power supply",
    "Take out the fans, the line filter and the transformer",
    "Slide the six boards out of the card cage",
)


# --- what stays on the frame ----------------------------------------------------------------


def backplane(k):
    y0, y1 = lay.BACKPLANE
    x0, x1 = lay.slot(6) - 12, lay.slot(1) + 12
    z0, z1 = lay.CARD_Z, lay.CARD_Z + 268
    bar(k, x0, x1, y0, y1, z0, z1, "green_edge")
    facing(k, "f", x0, x1, z0, z1, y0 - 0.1, "bp_front")
    facing(k, "b", x0, x1, z0, z1, y1 + 0.1, "bp_rear")
    for n in range(1, 7):
        x = lay.slot(n)
        for a, b in ((z0 + 4, z0 + 129), (z0 + 143, z0 + 267)):
            for s in (-1, 1):
                bar(k, *sorted((x + s * 1.1, x + s * 4.6)), y0 - 10, y0, a, b, "socket")
            for q in ((a, a + 2.0), (b - 2.0, b)):
                bar(k, x - 4.6, x + 4.6, y0 - 9.5, y0, *q, "socket")
    # ring lugs and their leads down the right edge, 5 volts across the middle (figure 3-2)
    x = x1 - 5
    for z, c in (
        (260, "wgrey"),
        (235, "wviolet"),
        (200, "wviolet"),
        (172, "wviolet"),
        (112, "wviolet"),
        (74, "wviolet"),
        (31, "wwhite"),
        (13, "wyellow"),
    ):
        k.at(x, y1, z0 + z).tube([(4.6, 0), (4.6, 1), (3.2, 1), (3.2, 3.4)], "tinplate", "y", 6)
        cable(
            k.at(),
            [
                (x, y1 + 1.6, z0 + z),
                (x + 5, y1 + 3, z0 + z - 1),
                (x + 8.4, y1 + 5, z0 + z - 12),
                (x + 8.4, y1 + 5, z0 + z - 28),
            ],
            1.6,
            c,
            5,
            4,
        )
    cable(
        k.at(), [(x + 8.4, y1 + 6, z0 + 250), (x + 9, y1 + 6, z0 + 150), (x + 8, y1 + 6, z0 + 4)], 4.0, "wwhite", 8, 3
    )
    zz = z0 + 135
    cable(
        k.at(),
        [(x + 7, y1 + 5, zz), (x - 20, y1 + 5, zz + 1), (x0 + 30, y1 + 5, zz), (x0 + 20, y1 + 3, zz)],
        2.6,
        "worange",
        6,
        4,
    )
    for n in (2, 3, 5, 6):
        k.at(lay.slot(n) + 8, y1, zz).tube([(4.2, 0), (4.2, 3)], "tinplate", "y", 6)


def guides(k):
    """Card guides on the floor of the cage and under the fans; hangers of the backplane."""
    z = lay.CARD_Z
    for n in range(1, 7):
        x = lay.slot(n)
        for s in (-1, 1):
            bar(k, *sorted((x + s * 1.2, x + s * 3.4)), 46, 388, 116, z + 3, "nylon")
        bar(k, x - 3.4, x + 3.4, 46, 388, z - 3, z - 0.4, "nylon")
    x0, x1 = lay.slot(6) - 14, lay.slot(1) + 14
    y1 = lay.BACKPLANE[1]
    for z in (117, 391):
        bar(k, x0, x1, 390, y1 + 1, z, z + 1.6, "frame")


def frame_bits(k):
    w = unit.FRAME
    # expanded metal at the top of the rear, castor strip along the sides
    for i in range(3):
        a, b = -46 + 58 * i, 12 + 58 * i
        facing(k, "f", a, b, 534, 580, unit.BACK - 0.6, "mesh")
        facing(k, "b", a, b, 534, 580, unit.BACK - 0.2, "mesh")
    for s in (-1, 1):
        for i in range(6):
            a = 92 + 64 * i
            facing(k, "r" if s > 0 else "l", a, a + 64, 88, 114, s * (w - 6), "mesh")
            facing(k, "l" if s > 0 else "r", a, a + 64, 88, 114, s * (w - 6.4), "mesh")
    # shelf for the transformer behind the card cage, with its opening (figure 4-4)
    x0, x1, y0, y1, z, _ = lay.TRANSFORMER
    for q in (
        (x0 - 14, x0 + 16, y0 - 14, y1 + 24),
        (x1 - 16, x1 + 8, y0 - 14, y1 + 24),
        (x0 + 16, x1 - 16, y0 - 14, y0 + 6),
        (x0 + 16, x1 - 16, y1 - 6, y1 + 24),
    ):
        bar(k, *q, z - 1.8, z - 0.2, "frame")
    bar(k, x0 - 14, x1 + 8, y1 + 22, y1 + 24, z - 1.8, z + 14, "frame")
    # brown foam strip at the upper rear, seen through the grille's end in the photo
    bar(k, -w + 4, -w + 12, 520, 562, 482, 578, "foamdark")
    dr.ac_hooks(k)


def bundle(k, line, cols, per, r=1.2, turn=0.55, fat=6):
    """Twisted loom round a middle line."""
    line = smooth(line, per)
    for i, c in enumerate(cols):
        a = math.tau * i / len(cols)
        pts = []
        for j, p in enumerate(line):
            d = (line[min(j + 1, len(line) - 1)] - line[max(j - 1, 0)]).normalized()
            s = d.cross(geo.Vector((1, 0, 0))).normalized()
            t = d.cross(s)
            b = a + j * turn
            pts.append(p + (s * math.cos(b) + t * math.sin(b)) * (fat if i % 2 else fat * 0.66))
        k.at().wire(pts, r, c, 4)


PAIRS = ("wred", "wyellow", "wgreen", "wblue", "worange", "wwhite", "wbrown", "wviolet", "wlblue", "wblack", "wwhite", "wred")  # fmt: skip


def twisted(k):
    """Bundle of twisted pairs along the shelf behind the mains board, over the power supply to the rear connectors."""
    for x, w, z in ((-99, 22, 362), (-122, 16, 300), (-76, 16, 300)):  # backs of the plugs on the connector plate
        bar(k, x - w, x + w, unit.PANEL - 12, unit.PANEL - 0.2, z - 6, z + 6, "matt")
    for x in (-122, -76):
        cable(
            k.at(),
            [
                (x, unit.PANEL - 11, 305),
                (x, unit.PANEL - 15, 322),
                (-99 + (x + 99) * 0.4, unit.PANEL - 14, 360),
                (-99, unit.PANEL - 15, 400),
            ],
            3,
            "wgrey",
            6,
            4,
        )
    bundle(
        k,
        [
            (60, 52, 396),
            (62, 110, 392),
            (60, 220, 394),
            (58, 330, 392),
            (50, 384, 400),
            (34, 400, 432),
            (10, 402, 480),
            (-10, 404, 530),
            (-24, 432, 552),
            (-60, 490, 552),
            (-94, 528, 500),
            (-99, 533, 430),
            (-99, 533, 374),
        ],
        PAIRS,
        8,
    )


def floor_loom(k):
    """Second loom of figure 4-9 (item 19): from the slot in the front sheet along the pan under the rigid disk to the rear plate."""
    bar(k, 24, 46, 27, 38, 149, 167, "nylon")
    bundle(
        k,
        [
            (35, 38, 158),
            (33, 44, 146),
            (24, 54, 126),
            (22, 110, 124),
            (22, 230, 124),
            (22, 350, 124),
            (14, 410, 124),
            (-24, 450, 125),
            (-60, 492, 134),
            (-90, 524, 178),
            (-97, 533, 236),
        ],
        PAIRS[1:9],
        3,
        1.2,
        0.6,
        4.4,
    )
    bar(k, -119, -75, unit.PANEL - 12, unit.PANEL - 0.2, 232, 244, "matt")
    for y in (130, 300):  # clips on the pan, seen in the drawing
        bar(k, 14, 30, y - 5, y + 5, 129.6, 131, "frame")
        for x in (14, 28.6):
            bar(k, x, x + 1.4, y - 5, y + 5, 116, 129.6, "frame")


def floor_tail(k):
    """Its front end, plugged on the options board."""
    x, y, z = lay.slot(2) + 6, lay.CARD_Y, lay.CARD_Z + 89
    bar(k, x - 3.5, x + 5.5, y - 8, y, z - 31, z + 31, "header")
    bundle(
        k,
        [(x + 1, y - 5, z - 30), (x + 8, y - 9, z - 40), (0, y - 9, 162), (24, 12, 157), (35, 23, 158)],
        PAIRS[1:9],
        3,
        1.1,
        0.6,
        3,
    )


# --- wiring that comes out -----------------------------------------------------------------------


def strands(k, line, cols, r=1.6, gap=1.05, n=5, per=5, lean=0.0):
    """Wires lying side by side round a middle line."""
    pts = smooth(line, per)
    m = len(cols)
    places = [(0, 0)] if m == 1 else []
    ringed = 0
    while len(places) < m:
        ringed += 1
        c = 6 * ringed
        places += [
            (
                ringed * 2 * r * gap * math.cos(math.tau * i / c + lean),
                ringed * 2 * r * gap * math.sin(math.tau * i / c + lean),
            )
            for i in range(c)
        ]
        if ringed == 1 and m > 6:
            places.insert(0, (0, 0))
    for (u, v), col in zip(places, cols, strict=False):
        run = []
        for j, p in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
            s = geo.Vector((1, 0, 0))
            s = (s - d * s.dot(d)).normalized()
            run.append(p + s * u + d.cross(s) * v)
        k.at().wire(run, r, col, n)


def tie(k, p, d, r):
    """Nylon tie round a loom at p; d = the loom's direction."""
    q = geo.Vector((1, 0, 0)).rotation_difference(geo.Vector(d).normalized()).to_matrix().to_4x4()
    k.m = bits.Matrix.Translation(p) @ q
    k.tube([(r, -1.6), (r + 0.7, -1.6), (r + 0.7, 1.6), (r, 1.6)], "tie", "x", 12)
    k.box(3.4, 3, 3, "tie", z=r)


def plug_wires(k, name, end, cols):
    """Leads from every contact of a plug on the mains board to a point of the loom."""
    y, across, down = lay.AC_PLUGS[name]
    x, z = lay.AC[0] + 14, lay.AC_Z
    for i in range(across * down):
        a, b = i % across, i // across
        p = (x, y + (a - (across - 1) / 2) * 5.8, z + ((down - 1) / 2 - b) * 6.3)
        e = (end[0], end[1] + (a - across / 2) * 0.9, end[2] + (b - 1) * 1.6)
        mid = (x + 12, p[1] + (e[1] - p[1]) * 0.12, p[2] + 1)
        far = (x + 15, p[1] + (e[1] - p[1]) * 0.55, p[2] + (e[2] - p[2]) * 0.4)
        cable(k.at(), [p, (x + 5, p[1], p[2]), mid, far, e], 1.4, cols[i % len(cols)], 5, 2)


def lug(k, y, z, ang):
    """Yellow insulated ring lug at a 5 volt terminal, its lead leaving at ang degrees in the plane of the plate."""
    a = math.radians(ang)
    x = unit.FRAME + 1.6
    p = [(x, y + q * math.cos(a), z + q * math.sin(a)) for q in (4, 9, 24)]
    k.at().wire(p[:2], 2.6, "tinplate", 6)
    k.at().wire(p[1:], 2.6, "lug", 8)
    return p[2]


def harness(k):
    white, multi = (
        ("wwhite",) * 12,
        ("wred", "wyellow", "wblue", "wviolet", "worange", "wwhite", "wgreen", "wblack", "wbrown", "wlblue"),
    )
    # white mains bundle: from P4 up over the shelf's edge and down beside the power supply
    plug_wires(k, "P4", (125, 236, 468), white)
    loom = [
        (125, 236, 468),
        (137, 260, 488),
        (140.6, 306, 494),
        (140, 356, 488),
        (136, 392, 466),
        (132, 405, 420),
        (131, 407, 350),
        (131, 406, 270),
        (130, 407, 200),
        (128, 411, 172),
        (112, 418, 154),
        (74, 422, 150),
        (30, 422, 148),
    ]
    strands(k, loom, white, 1.55)
    # black, blue and brown leads of P3 cross under it
    dark = ("wblack", "wblack", "wlblue", "wbrown", "wblack", "wbrown", "wlblue")
    plug_wires(k, "P3", (122, 206, 466), ("wblack", "wblack", "wbrown", "wlblue"))
    strands(
        k,
        [
            (122, 206, 466),
            (133, 230, 474),
            (136, 280, 478),
            (132, 330, 466),
            (122, 366, 430),
            (112, 392, 396),
            (110, 408, 352),
            (109, 407, 250),
            (107, 409, 180),
            (88, 411, 158),
            (40, 412, 160),
        ],
        dark,
        1.5,
    )
    plug_wires(k, "P5", (120, 292, 462), ("worange", "wviolet", "wviolet"))
    strands(
        k,
        [(120, 292, 462), (126, 312, 470), (124, 336, 452), (118, 360, 410), (112, 390, 384), (110, 402, 340)],
        ("wviolet", "worange", "wviolet"),
        1.4,
    )
    plug_wires(k, "P2", (112, 124, 452), ("wviolet", "wviolet"))
    strands(k, [(112, 124, 452), (108, 96, 450), (100, 84, 438), (92, 70, 428)], ("wviolet", "wviolet"), 1.3)
    plug_wires(k, "P1", (114, 90, 424), ("wblack",))
    strands(k, [(114, 90, 424), (108, 80, 424), (96, 70, 428)], ("wblack",) * 6, 1.8)
    bar(k, 78, 104, 61, 71, 414, 442, "matt")
    # low-voltage loom behind, from the two white plugs of the supply to the disk and the front
    x, z = lay.J23[0]
    y = lay.PSU[2] - 6
    for i, zz in enumerate((z, lay.J23[1][1])):
        bar(k, x - 8, x + 8, y - 11, y - 0.2, zz - 8, zz + 8, "nylon")
        strands(
            k,
            [
                (x, y - 10, zz),
                (x - 4, y - 18, zz + 4),
                (x - 12, y - 14, zz - 24 + 10 * i),
                (106, 404, 400),
                (102, 406, 340),
            ],
            ("wviolet", "wyellow", "wred", "wblack", "worange", "wwhite"),
            1.4,
        )
    strands(
        k,
        [(102, 406, 344), (98, 405, 280), (99, 407, 200), (90, 405, 172), (50, 408, 166), (10, 410, 166)],
        multi * 1,
        1.4,
        lean=0.3,
    )
    # nine white wires to J1
    b, c, d = lay.J1[1:]
    for i in range(9):
        zz = c + 10 + 6.2 * i
        cable(
            k.at(),
            [
                (unit.FRAME - 1.8, 428, zz),
                (unit.FRAME + 0.6, 422, zz - 1),
                (unit.FRAME - 3, 413, 318 + 1.4 * i),
                (136, 405, 314 + 1.4 * i),
                (131, 404, 296 + 2 * i),
            ],
            1.4,
            "wwhite",
            5,
            3,
        )
    # 5 volt leads: violet to the return, orange to +5 V, one orange pair round the bottom
    (ra, rb, rc, rd), (va, vb, vc, vd) = lay.TERMINALS
    r, v = ((ra + rb) / 2, (rc + rd) / 2), ((va + vb) / 2, (vc + vd) / 2)
    f = unit.FRAME + 1.6
    for ang, way, col, dy in ((178, ((f, 512, 396), (f, 470, 418), (f, 418, 422), (137, 409, 396)), "wviolet", 0), (222, ((f, 506, 334), (f, 474, 344), (f, 419, 380), (137, 409, 376)), "wviolet", 2),
                              (118, ((f, 520, 340), (f, 480, 380), (f, 418, 392), (137, 409, 366)), "worange", 0), (172, ((f, 510, 298), (f, 470, 340), (f, 419, 372), (137, 409, 352)), "worange", 2),
                              (250, ((f, 552, 236), (f, 546, 204), (f, 500, 184), (f - 4, 440, 206), (134, 412, 232)), "worange", 0)):  # fmt: skip
        e = lug(k, *(r if col == "wviolet" else v), ang)
        cable(k.at(), [e, *way, (131, 406 + dy, way[-1][2] - 12)], 2.1, col, 6, 4)
        at = way[0]
        mid = [(p + q) / 2 for p, q in zip(e, at, strict=True)]
        bar(k, mid[0] - 2.4, mid[0] + 2.4, mid[1] - 5, mid[1] + 5, mid[2] - 3.4, mid[2] + 3.4, "nylon")
    for p, d, q in (
        ((140.6, 306, 494), (0, 1, 0), 6.4),
        ((139, 262, 489), (0, 1, 0.5), 6.4),
        ((131.4, 407, 360), (0, 0, 1), 6.4),
        ((131, 406.5, 250), (0, 0, 1), 6.4),
        ((130, 407, 196), (0, 0, 1), 6.4),
        ((135, 262, 477), (0, 1, 0), 5.2),
    ):
        tie(k, p, d, q)


def flat_cables(k):
    """Two grey flat cables of the rigid disk: from its board through the window of the front sheet to P42 and P43 of the HSIO board."""
    x0 = lay.DISK[0]
    xs, z, y = lay.slot(4) + 6, lay.CARD_Z, lay.CARD_Y
    for (za, zb), zd, w, o in (((149, 182), lay.DISK[4] + 121, 26, 0), ((67, 137), lay.DISK[4] + 69, 62, 3)):
        zc = z + (za + zb) / 2
        bar(k, xs - 3.5, xs + 5.5, y - 9, y, zc - (zb - za) / 2 + 3, zc + (zb - za) / 2 - 3, "header")
        xd = x0 + 3.2
        bar(k, xd - 3, xd + 0.6, 54, 66, zd - w / 2, zd + w / 2, "header")
        path = [
            (xs, y - 8, zc),
            (xs + 8, y - 11 - o, zc),
            (xs + 34, y - 9 - o, zc),
            (-8, 13 - o, (zc + zd) / 2),
            (14, 14 - o, zd + 4),
            (26 - o, 24, zd),
            (xd + 8, 34, zd),
            (xd, 46, zd),
            (xd - 1, 60, zd),
        ]
        pts = smooth(path, 5)
        k.at()
        rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            up = geo.Vector((0, 0, 1))
            up = (up - d * up.dot(d)).normalized()
            t = up.cross(d) * 0.45
            rings.append(k._add([p - up * w / 2 + t, p + up * w / 2 + t, p + up * w / 2 - t, p - up * w / 2 - t]))
        u0, v0, u1, v1 = k.rects["ribbon"][0]
        for a, b in zip(rings, rings[1:], strict=False):
            k.poly([a, a + 1, b + 1, b], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            k.poly([a + 3, b + 3, b + 2, a + 2], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
            k.poly([a, b, b + 3, a + 3], "wgrey")
            k.poly([a + 1, a + 2, b + 2, b + 1], "wgrey")


def panel_back(k):
    """Behind the maintenance panel: its board with the digits and buttons, the mains switch in its bracket (figure 4-2, items 1 and 2)."""
    y, z = unit.PANEL_IN + 13, unit.HINGE
    bar(k, -100, 48, y, y + 1.6, z + 3, z + 42, "green_edge")
    facing(k, "b", -100, 48, z + 3, z + 42, y + 1.7, "panelboard")
    bar(k, -92, -36, y - 3, y, z + 8, z + 30, "matt")
    for i in range(5):
        bar(k, -88 + 26 * i, -69 + 26 * i, y + 1.6, y + 6, z + 27, z + 33.5, "chip")
    bar(k, -30, -4, y + 1.6, y + 10, z + 6, z + 15, "nylon")
    bar(k, 56, 86, y - 2, y + 32, z + 17, z + 36, "matt")
    for q in (52, 89):
        bar(k, q, q + 1.4, y - 2, y + 14, z + 12, z + 40, "tinplate")
    for i in range(4):
        bar(k, 60 + 6 * i, 61 + 6 * i, y + 32, y + 40, z + 23, z + 29, "tinplate")


# --- everything ----------------------------------------------------------------------------------


def open_kit(a, arts):
    m = star8010.materials(a)
    uv, rects = arts["in_uv"], arts["in"]
    m["bits"] = pl.material("bits", "#ffffff", 0.62, tex=f"{a}/star8010_inside.png")
    m["metal"] = pl.material("metal", "#ffffff", 0.42, 0.5, tex=f"{a}/star8010_inside.png")
    m["clear"] = pl.material("clear", "#eef4f2", 0.08)
    m["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value, m["clear"].blend_method = 0.1, "BLEND"

    def kit(name, *draw):
        k = bits.Kit(uv, rects)
        for d in draw:
            d(k)
        return [k.make("bits_" + name, m["bits"])]

    def sheets(f, *more):
        return f(m, uv, rects, *more)

    P, move = op.Part, op.move
    surround, fill, *bezel = unit.bay_frame(m)
    back = unit.rear(m)
    for o in [
        fill,
        *(o for o in back if o.name.startswith("fill_")),
    ]:  # the closed model's dark fillings: gone, or they would shade the bake
        back = [q for q in back if q is not o]
        bpy.data.objects.remove(o)
    base = [*unit.chassis(m), surround]
    merge(base, [(m["dark"], m["rubber"])])
    covers = {
        "front": unit.front(m, arts),
        "rear": back,
        "left": unit.side(m, -1),
        "right": unit.side(m, 1),
        "top": unit.lid(m),
    }
    for x in (-112, 112):  # studs of the top cover's six nuts, through the deck
        for y in (80, 310, 540):
            covers["top"].append(geo.cylinder("stud", 2.5, 592, 633, "z", m["steel"], (x, y), 8))
    slot = unit.floppy(m)
    for o in [o for o in slot if o.name.startswith("fill_")]:  # the real drive stands there
        slot.remove(o)
        bpy.data.objects.remove(o)
    drive = [*(geo.move(o, (0, unit.IN + 1, 492)) for o in slot), *bezel]
    panel = [geo.move(o, (0, unit.PANEL_IN, unit.HINGE)) for o in unit.maintenance(m, arts)]

    away = (0.25, 1)
    parts = [
        P("base", "Cabinet frame", base, ao=(1536, 1536), note="Sheet steel, painted black. Shelves divide it: floppy drive on top, card cage at the lower left, rigid disk beside it, power supply at the rear."),
        P("frame_fittings", "Card guides, grille and shelf", kit("frame", guides, frame_bits), parent="base", note="The guides hold the edges of the six boards."),
        P("backplane", "Backplane", kit("backplane", backplane), parent="base", note="It joins the six boards. Slot 1 is the one nearest the rigid disk."),
        P("cable_pairs", "Looms to the rear connectors", kit("pairs", twisted, floor_loom), parent="base", note="Twisted pairs to the plugs at the rear. Their route behind the mains board is an estimate."),
        P("panel_front", "Front cover", covers["front"], [move(1, (0, 0, -6), (0, 0.06)), move(1, (0, -70, 0), (0.06, 0.3)), move(1, (-560, 0, 0), (0.3, 1))], ao=(512, 512), note="Two quarter-turn studs hold it at the foot."),
        P("panel_rear", "Rear cover", covers["rear"], [move(1, (0, 330, 0))], ao=(512, 512), note="The cables leave through the open foot of its deep lower half."),
        P("panel_left", "Left side cover", covers["left"], [move(2, (-640, 0, 0))], ao=(512, 512), note="It hangs on hooks and lifts off."),
        P("panel_right", "Right side cover", covers["right"], [move(2, (230, 0, 0), (0, 0.35)), move(2, (0, 760, 0), (0.35, 1))], ao=(512, 512), note="It hangs on hooks and lifts off."),
        P("panel_top", "Top cover", covers["top"], [move(3, (0, 0, 300))], ao=(512, 512), note="Six nuts under the deck hold it."),
        P("maintenance_panel", "Maintenance panel", panel, [move(4, (0, -135, 0), (0, 0.8)), move(4, (0, 0, -8), (0.75, 1))], note="Four red digits show how far a start has come. The flap hides them, two buttons and the mains switch."),
        P("maintenance_board", "Maintenance panel board and mains switch", kit("panel", panel_back), parent="maintenance_panel", note="Carries the digits and the buttons of the panel in front of it."),
        P("cable_harness", "Wiring harness", kit("harness", harness), [move(5, (14, 0, 0), (0, 0.2)), move(5, (330, 0, 0), (0.2, 0.6)), move(5, (0, 260, 0), (0.6, 1))],
          note="White: mains. Violet and orange: the 5 volts, 0 and +. An engineer only unplugs it and folds it aside; here it comes out whole."),
        P("bracket_left", "Floppy drive bracket, left", sheets(dr.bracket, -1) + kit("bracketl", lambda k: dr.bracket_bits(k, -1)), [move(6, (-230, 0, 0), (0, 0.4))], note="One of the two that hold the floppy drive."),
        P("bracket_right", "Floppy drive bracket, right", sheets(dr.bracket, 1) + kit("bracketr", lambda k: dr.bracket_bits(k, 1)), [move(6, (250, 0, 0), (0, 0.4)), move(6, (0, -330, 0), (0.4, 0.8))],
          note="The factory's modification label sits on it: each struck-out number stood for a change made."),
        P("floppy", "8-inch floppy disk drive", drive + kit("drive", star8010_floppy.body), [move(6, (0, -430, 0), (0.35, 0.75)), move(6, (0, 0, 95), (0.7, 0.9)), op.hinge(6, (0, 200, 536), (0, 1, 0), 90, (0.82, 1))], note="A Shugart SA850 type, turned on its side here: the disk rides on one face, the circuit board and the belt are on the other."),
        P("card_ac", "Mains distribution board", kit("ac", dr.ac_board), [move(7, (0, 0, 5), (0, 0.2)), move(7, (250, 0, 0), away)], note="Five fuses, F1 to F5. The slots at its top hang on three screws."),
        P("ac_shield", "Fuse shield", dr.ac_shield(m), parent="card_ac", note="Clear plastic over the live fuses."),
        P("ac_screws", "Mains board screws", kit("acs", dr.ac_screws), [move(7, (4, 0, 0), (0, 0.15))], "card_ac", note="The board hangs on these three."),
        P("cable_flat", "Front cables of the boards", kit("flat", flat_cables, floor_tail), [move(8, (10, 0, 0), (0.45, 0.55)), move(8, (0, -170, 0), (0.55, 0.7)), move(8, (320, 0, 0), (0.75, 1))], note="Two flat cables join the rigid disk to the board in slot 4. The loom beside them starts at slot 2."),
        P("disk", "10 MB rigid disk", kit("disk", dr.disk), [move(8, (215, 0, 0), (0, 0.45))], note="Eight-inch disks in a sealed casting, turned by a belt. The lever locks the spindle before the drive is moved."),
        P("disk_screws", "Rigid disk clip screws", kit("clips", dr.disk_clip_bits), parent="disk_cover", note="They sit on the two brackets of the disk cover."),
        P("disk_cover", "Rigid disk cover", sheets(dr.disk_cover) + sheets(dr.disk_clips) + kit("cover", dr.disk_cover_bits), [move(8, (215, 0, 0), (0.7, 1))], "disk", ao=(512, 512), note="Zinc-plated sheet with a window and a round hole over the drive."),
        P("psu", "Power supply", sheets(dr.supply_plate) + kit("psu", dr.supply), [move(9, (290, 0, 0))], note="Gives 5 and 12 volts. Wait two minutes after unplugging it, says the plate."),
        P("fans", "Card cage fans", kit("fans", dr.fans) + sheets(dr.fan_plate), [move(10, (-270, 0, 0), (0, 0.6))], note="They draw air up between the boards."),
        P("line_filter", "Line filter", kit("filter", dr.line_filter), [move(10, (0, 0, 26), (0, 0.15)), move(10, (230, 0, 0), (0.45, 1))], note="Keeps electrical noise out of the mains."),
        P("capacitor", "Motor capacitor", kit("capacitor", dr.capacitor), [move(10, (0, 0, 26), (0, 0.15)), move(10, (330, 0, 0), (0.15, 0.6))], note="Aluminium can with a black boot over its terminals."),
        P("transformer", "Transformer T1", kit("transformer", dr.transformer), [move(10, (0, 0, 6), (0.2, 0.35)), move(10, (-250, 0, 0), (0.35, 1))], note="No photo of it was found; its shape follows the service drawing."),
    ]  # fmt: skip
    notes = {
        "IOP": "An 8085 microprocessor runs the floppy drive, the keyboard and the printer port.",
        "OPT": "Fitted for the machine's options: Ethernet or other lines and the tape or large disk.",
        "CP": "The processor is built of four 4-bit AM2901 slices with writable microcode beside them.",
        "HSIO": "Drives the display, the Ethernet and the rigid disk.",
        "MCC": "Controls the main memory. No photo of its face was found, so it is shown plain.",
        "MSC": "Holds the memory chips. No photo of its face was found, so it is shown plain.",
    }
    for n, name in enumerate(lay.SLOTS, 1):
        goal = 118 - 92 * (n - 1)
        parts.append(P(f"card_{name.lower()}", f"{lay.FULL[name]} ({name})", kit(name, lambda k, n=n: kc.card(k, n)),
                       [move(11, (0, -440 - 45 * (n - 1), 0), (0.05 * (n - 1), 0.55 + 0.05 * (n - 1))), move(11, (goal - lay.slot(n), 0, 0), (0.8, 1))], note=f"Slot {n}. {notes[name]}"))  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["processor"], "at": star8010.UNIT}
