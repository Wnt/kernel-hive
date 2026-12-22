"""Picture tube of the VT100 terminal with everything that hangs on it: coil, neck socket, leads, flyback and edge plugs.

Machine frame of vt100_case.py.  Sizes and sources: vt100.sources.md, "Inside".
"""

import math

import bits
import geo
from inside import smooth
from machines import vt100_layout as lay
from machines.vt100_case import CV, CX, FRONT, RADIUS, SEAM, TOP, lean

X0, X1, Y0, Y1 = lay.CX0, lay.CX1, lay.CY0, lay.CY1
T = 1.2


# --- picture tube ----------------------------------------------------------------------


def tube_edge_rim(m):
    """Face glass outside the closed model's 264 x 172 mm: same curve, first the phosphor, then the black border."""

    def lp(w, h, r, square=False):
        pts = geo.rrect_n(w, h, 0.02 if square else r, 6, 8)
        return [geo.Vector((x, geo.tube_y(x, z, 0, 30.0, RADIUS), z)) for x, z in pts]

    rings = [
        (lp(264, 172, 0, True), lp(270, 203, 26), m["screen"]),
        (lp(270, 203, 26), lp(281, 222, 34), m["rimglass"]),
    ]
    out = []
    for a, b, mat in rings:
        half = [(p + q) / 2 for p, q in zip(a, b, strict=True)]
        for p in half:
            p.y = geo.tube_y(p.x, p.z, 0, 30.0, RADIUS)
        ob = geo.loft("tube_edge", [b, half, a], mat, False, False)
        nor = [geo.Vector((v.co.x / RADIUS, -1, v.co.z / RADIUS)).normalized() for v in ob.data.vertices]
        for f in ob.data.polygons:
            f.use_smooth = True
            if f.normal.y > 0:
                f.flip()
        ob.data.update()
        ob.data.normals_split_custom_set([nor[lp_.vertex_index] for lp_ in ob.data.loops])
        geo.move(ob, (CX, 0, CV))
        out.append(lean(ob))
    return out


def crt(m, uv, rects):
    """Bulb, coil and neck, built along the axis of the face and laid over with it."""
    n = (6, 8)

    def lp(w, h, r, y, face=False):
        return [
            geo.Vector((CX + x, geo.tube_y(x, z, 0, 30.0, RADIUS) + y if face else y, CV + z))
            for x, z in geo.rrect_n(w, h, r, *n)
        ]

    out = tube_edge_rim(m)
    out.append(
        geo.loft(
            "rim",
            [lp(281, 222, 34, 0, True), lp(282.5, 223.5, 35, 4, True), lp(282.5, 223.5, 35, 63)],
            m["rimglass"],
            False,
            False,
        )
    )
    out.append(
        geo.loft(
            "band",
            [lp(282.5, 223.5, 35, 59), lp(284.5, 225.5, 36, 59), lp(284.5, 225.5, 36, 77), lp(280, 221, 35, 77)],
            m["steel"],
            False,
            False,
        )
    )
    bulb = [
        lp(280, 221, 35, 76),
        lp(276, 217, 40, 86),
        lp(262, 205, 50, 101),
        lp(236, 186, 62, 118),
        lp(202, 164, 70, 134),
    ]
    cone = [bulb[-1], lp(162, 138, 64, 149), lp(122, 112, 54, 161), lp(90, 88, 43.9, 170), lp(66, 66, 32.9, 178)]
    out += [geo.loft("bulb", bulb, m["bulb"], False, False), geo.loft("cone", cone, m["coat"], False, True)]
    for sx in (-1, 1):  # black coating on both flanks, bare glass in the middle as on the photos
        q = [(0.50, 77.5), (0.49, 88), (0.46, 103), (0.415, 120), (0.355, 135)]
        rows = []
        for (f, y), (w, h) in zip(q, ((280, 221), (276, 217), (262, 205), (236, 186), (202, 164)), strict=True):
            r = {280: 35, 276: 40, 262: 50, 236: 62, 202: 70}[w]
            loop = [p for p in geo.rrect_n(w + 0.9, h + 0.9, r, *n)]
            some = sorted((p for p in loop if p[0] * sx > w * 0.24), key=lambda p: math.atan2(p[1], p[0] * sx))
            rows.append([geo.Vector((CX + x, y - 1.4, CV + v)) for x, v in some])
        k0 = min(len(r) for r in rows)
        out.append(skin("coat", [r[(len(r) - k0) // 2 :][:k0] for r in rows], m["coat"], sx))
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CV)
    k.tube([(40, 162), (41, 164), (40, 171), (33, 184), (27, 194), (26, 199)], "copper", "y", 32, "copperwind")
    k.tube(
        [(27, 197), (29, 198), (29, 203), (20, 204), (20, 212), (17, 213), (17, 218), (14.4, 218.4)], "collar", "y", 24
    )
    k.tube([(14.3, 200), (14.3, 251)], "glass", "y", 20)
    for y, r in ((221, 21), (225.4, 21.5), (230, 20)):  # centring rings
        k.tube([(14.5, y), (r, y), (r, y + 1.8), (14.5, y + 1.8)], "natural", "y", 24)
    for a, y in ((30, 221), (150, 225.4), (250, 230)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.at(CX + 24 * c, y, CV + 24 * s, 0, -a).box(9, 1.8, 6, "natural", z=-3)
    k.at(CX, 0, CV).tube([(14.6, 234), (17.6, 234.2), (17.6, 240), (14.6, 240.2)], "crystal", "y", 20)
    k.at(CX + 20, 237, CV + 4).box(9, 7, 8, "crystal", taper=0.6)
    k.tube([(2.4, -9), (2.4, 9)], "solder", "y", 8)
    k.at(CX + 37, 190, CV - 14).box(3, 19, 42, "wgrey", floor=True)  # card with the four tabs of the coil
    for i in range(4):
        k.at(CX + 39, 196, CV - 8 + i * 9).box(0.8, 9, 5.4, "tin", y=5, floor=True)
    k.at(CX, 98, CV + 101.6, 0, 0, -20)  # anode cup
    k.tube([(17, 0), (16, 1.8), (10, 3.6), (9, 7), (7.6, 9), (3, 10)], "anode", "z", 24)
    k.at(CX + 74, 113.6, CV + 90.5, 0, 12, -51).label("bolt", 25, 25, 0, 0, 1.4)
    k.at(CX - 96, 114, CV + 34, 90, 0, 0)
    for sx in (-1, 1):  # ears in the corners
        for sv in (-1, 1):
            k.at(CX + sx * 134, 65.6, CV + sv * 102.4).box(16, 1.4, 15, "rim", z=-7.5, floor=True)
    # bare earthing braid with its spring round the bulb
    pts = [(CX - 134, 72, CV + 98), (CX - 104, 126, CV + 62), (CX - 62, 172, CV + 16), (CX - 30, 197, CV - 20)]
    k.at().wire(smooth(pts, 6), 0.7, "wblack", 5)
    k.wire(smooth([pts[0], (CX - 126, 88, CV + 88), (CX - 118, 104, CV + 79)], 6), 2.2, "tin", 6)
    ob = k.make("bits_crt", m["bits"], 50)
    lab = label_on_bulb(m, rects)
    return [lean(o) if not o.name.startswith("tube_edge") else o for o in [*out, ob, lab]]


def skin(name, rows, mat, sx):
    """Open strip through rows of points."""
    v = [p for r in rows for p in r]
    n = len(rows[0])
    f = [
        (a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i)
        for a in range(len(rows) - 1)
        for i in range(n - 1)
    ]
    if sx > 0:
        f = [q[::-1] for q in f]
    me = bits.bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    ob = bits.bpy.data.objects.new(name, me)
    bits.bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(60))
    return ob


def label_on_bulb(m, rects):
    """White notice pasted on the bulb's flank, seen from the rear."""
    k = bits.Kit({}, rects)
    a = [(CX - 70, 137.5, CV + 38), (CX - 98, 122.5, CV + 38), (CX - 98, 122.5, CV - 24), (CX - 70, 137.5, CV - 24)]
    k.quad([a[3], a[2], a[1], a[0]], "tubelabel")
    return k.make("bits_notice", m["bits"])


def tube_screws(m, uv, rects):
    k = bits.Kit(uv, rects)
    for sx in (-1, 1):
        for sv in (-1, 1):
            k.at(CX + sx * 136.5, 0, CV + sv * 104)
            k.tube([(2.6, 60.2), (4.4, 60.4), (4.4, 63.6), (6.6, 63.8), (6.6, 65.2)], "solder", "y", 6)
            k.box(7.4, 0.06, 1.2, "black", y=60.15, z=-0.6)
            k.tube([(1.7, 65), (1.7, 72)], "solder", "y", 6)
    return [lean(k.make("bits_crtscrews", m["bits"]))]


# --- leads of the tube -----------------------------------------------------------------


def on_axis(d, x=0.0, v=0.0):
    """Machine point d mm behind the front plane on the tube's axis."""
    a = math.atan2(FRONT, TOP - SEAM)
    y, z = d, CV + v
    return (CX + x, y * math.cos(a) + z * math.sin(a), SEAM + z * math.cos(a) - y * math.sin(a))


def neck_socket(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CV)
    k.tube([(7, 249.5), (17.5, 250), (18, 251), (18, 254.6), (17, 255.4)], "sockettan", "y", 24)
    k.tube([(6, 255.4), (6, 261), (4.6, 262)], "natural", "y", 16)
    for i in range(7):
        a = 2 * math.pi * i / 8 + 0.4
        k.at(CX + 12.4 * math.cos(a), 0, CV + 12.4 * math.sin(a)).tube(
            [(1.9, 255.3), (1.9, 256.4), (1.0, 256.8)], "brass", "y", 8
        )
    return [lean(k.make("bits_neck", m["bits"]))]


def yoke_plugs(m, uv, rects):
    k = bits.Kit(uv, rects)
    for i, c in enumerate(("wyellow", "wred", "wblue", "wbrown")):
        k.at(CX + 39.2, 208, CV - 8 + i * 9).box(2.8, 11, 5.8, c, z=-0.1, y=1, taper=0.3, floor=True)
    return [lean(k.make("bits_yokeplugs", m["bits"]))]


JY = lay.MON_Y0 + 108  # flyback header of the monitor board
JZ = lay.MON_TOP - lay.MH + 39
JX = lay.MON_X - 9


def flyback_plug(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(JX - 2.5, JY, JZ, 0, 90).box(6.4, 28, 10, "beige", z=-9.5, taper=0.3, floor=True)
    return [k.make("bits_flyplug", m["bits"])]


FLY = (-158.0, 262.0, 292.0)


def flyback(m, uv, rects):
    k = bits.Kit(uv, rects)
    x, y, z = FLY
    k.at(X0 + T, y, z - 34, 0, 90)
    k.box(58, 34, 1.6, "ferrite", floor=True)  # foot on the wall; x of this frame points down
    for s in (-1, 1):
        k.at(X0 + T + 1.6, y + s * 12, z - 34, 0, 90).tube(
            [(3.6, 0), (3.6, 3.4), (1.8, 3.5), (1.8, 7)], "solder", "z", 6
        )
    k.at(x - 13, y, z - 24).box(62, 15, 11, "ferrite", floor=True)
    k.at(x, y, z).tube([(12, -13), (26, -13), (28, -10), (28, 10), (26, 13), (12, 13)], "collar", "y", 32)
    k.tube([(11.6, -22), (11.6, 22)], "tan", "y", 20)
    k.at(x - 34, y, z - 24).box(14, 15, 50, "ferrite", floor=True)
    k.at(x - 14, y, z + 26).box(54, 15, 10, "ferrite", floor=True, taper=0.4)
    k.at(x + 20, y - 8, z - 6).tube([(3, -24), (6, -23), (8.5, -20), (8.5, 14), (6, 15)], "collar", "y", 16)
    for i, c in enumerate(("wyellow", "wbrown", "wpurple", "wred", "wblack", "wgreen", "worange")):
        k.at().wire(
            smooth(
                [
                    (x - 20, y + 12, z - 6 + i * 3),
                    (x - 30, y + 26 + i % 3, z - 8 + i * 2),
                    (x - 24, y + 30, z - 26 - i),
                    (x - 6, y + 27, z - 38 - i * 2),
                ],
                4,
            ),
            1.1,
            c,
            5,
        )
    k.at(x - 8, y + 27, z - 45, 0, 0).box(1.6, 8, 17, "nylon", floor=True)
    return [k.make("bits_flyback", m["bits"], 50)]


def anode_cap(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(CX, 98, CV + 108.5, -28, 0, 0).tube([(4.0, -27), (4.6, -26), (4.6, -5), (3.4, -4)], "wred", "x", 12)
    return [lean(k.make("bits_anode", m["bits"]))]


def edge_plug(m, uv, rects):
    """J101 on the upper edge of the monitor board."""
    k = bits.Kit(uv, rects)
    y = lay.MON_Y0 + sum(lay.JAXIS) / 2 + 1.5
    k.at(lay.MON_X - 0.8, y, lay.MON_TOP - 6).box(11, 48, 5.8, "black", x=0, z=6.2, floor=True)
    for s in (-1, 1):
        k.box(4.6, 48, 9, "black", x=s * 3.4, z=0, floor=True)
        k.box(11, 2, 9, "black", y=s * 23)
    return [k.make("bits_j101", m["bits"])]


def main_plug(m, uv, rects):
    """22-way edge connector screwed to the front stop of the card frame."""
    k = bits.Kit(uv, rects)
    x = lay.FACE_X - 0.8
    for s in (-1, 1):
        k.at(x + s * 4.0, 70, 57).box(4.4, 19, 94, "black", floor=True)
        k.at(x, 63, 104 + s * 52).box(11, 6, 9, "black", z=-4.5, floor=True)
        k.tube([(3.2, -4), (3.2, -3), (0.9, -2.9)], "solder", "y", 8)
    k.at(x, 63.4, 57).box(5, 6, 94, "black", floor=True)
    for i in range(22):
        for s in (-1, 1):
            k.at(x + s * 2.2, 61.2, 62.5 + i * 3.96).box(0.6, 2.8, 1.6, "gold")
    return [k.make("bits_mainplug", m["bits"])]
