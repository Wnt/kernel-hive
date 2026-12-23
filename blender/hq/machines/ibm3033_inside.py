"""Frames of the IBM 3278 that opens: the lower tray, the upper pan with its wire rods, the casting behind the rim.

Machine frame of ibm3033_case.py; places from ibm3033_layout.py, their sources in ibm3033.sources.md, "Inside".
The other insides: ibm3033_tube.py, ibm3033_gate.py, ibm3033_power.py; steps and motions: ibm3033_open.py.
"""

import math

import bits
import geo
import pipeline as pl
from inside import plated, smooth
from machines import ibm3033_layout as lay
from machines.ibm3033_case import PC, barrel, materials, table
from parts import mark

T = 1.6


def metals(a):
    return {
        **materials(a),
        "boards": pl.material("boards", "#ffffff", 0.42, tex=f"{a}/ibm3033_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.45, tex=f"{a}/ibm3033_inside.png"),
        "gilt": pl.material("gilt", "#ffffff", 0.3, 0.86, tex=f"{a}/ibm3033_gilt.png"),
        "bright": pl.material("bright", "#d6d8d8", 0.32, 0.8, tex=f"{a}/ibm3033_zinc.png"),
        "cloth": pl.material("cloth", "#ffffff", 0.62, tex=f"{a}/ibm3033_cloth.png"),
        "paper": pl.material("paper", "#a08a68", 0.72, grain=a, normal=0.7),
        "ivory": pl.material("ivory", "#ddd6c2", 0.5),
        "ferro": pl.material("ferro", "#232325", 0.55, grain=a, normal=0.5),
        "raw": pl.material("raw", "#a3a4a4", 0.5, 0.5, grain=a, normal=0.7),
    }


def skin(m, obs, name="gilt", size=260.0):
    """Lay the plating's tile over sheet metal in true size."""
    return plated(obs, {"zinc": m[name]}, size)


def replate(m, obs):
    """The closed model's plain chromate becomes the drawn one."""
    for o in obs:
        for i, q in enumerate(o.data.materials):
            if q and q.name.split(".")[0] == "chrome":
                o.data.materials[i] = m["gilt"]
    return skin(m, obs)


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in_rects"])


def bolt(k, r=4.2, col="solder"):
    """Hexagon head on its washer, standing on z = 0."""
    k.tube([(r * 1.35, 0), (r * 1.35, 0.8)], col, "z", 14)
    k.tube([(r, 0.8), (r, 3.2), (r * 0.8, 3.8)], col, "z", 6)


def frame_ring(name, x, y, w, h, r, z0, z1, band, mat, seg=4):
    """Flat ring with a rounded back, lying in plan."""
    prof = [(0, z0), (0, z1 - 1.2), (1.2, z1), (band - 1.2, z1), (band, z1 - 1.2), (band, z0)]
    return geo.loft(
        name,
        [geo.xy(geo.rrect(w - 2 * d, h - 2 * d, max(r - d, 0.5), seg, x, y), z) for d, z in prof],
        mat,
        closed=True,
    )


# --- lower frame -----------------------------------------------------------------------------


def lower_frame(m, arts):
    g, out = m["gilt"], []
    for s in (-1, 1):
        # pressed rail along the floor, turning up at the rear
        rail = [(s * 186, 168, 26), (s * 186, 210, 25), (s * 186, 330, 26), (s * 186, 420, 27), (s * 186, 442, 33), (s * 186, 455, 48),
                (s * 186, 461, 72), (s * 186, 467, 104), (s * 186, 472, 134)]  # fmt: skip
        out.append(geo.tube("rail", rail, 6.0, g, 12, 3))
        out.append(geo.box("sidelip", (1.6, 280, 13), (s * 191, 312, 13), g, 0))
        post = geo.box("post", (9, 27, 116), (s * 188, 171.5, 20), g, 3, 2)
        out.append(post)
        out.append(
            geo.prism(
                "strap",
                [(158, 60), (157, 60), (155.4, 100), (155.4, 143), (157, 143), (157, 100)],
                "x",
                s * 188 - 4,
                s * 188 + 4,
                g,
            )
        )
        out.append(
            geo.prism(
                "hingeplate",
                [(455, 122), (477, 118), (482, 146), (474, 156), (458, 156)],
                "x",
                s * 192.5,
                s * 194.5,
                m["steel"],
                0.5,
                1,
            )
        )
    # rear wall: leans with the cover, two pressed windows closed by their own sheet
    lean = lambda z: 452 + (z - 20) * 0.145  # noqa: E731
    wall = geo.hull("rearwall", [(-184, lean(20), 20), (184, lean(20), 20), (184, lean(20) + T, 20), (-184, lean(20) + T, 20)],
                    [(-184, lean(138), 138), (184, lean(138), 138), (184, lean(138) + T, 138), (-184, lean(138) + T, 138)], g)  # fmt: skip
    geo.cut(wall, [geo.prism("s", geo.rrect(150, 78, 12, 5, s * 88, 80), "y", 440, 490, None) for s in (-1, 1)], g)
    out.append(wall)
    out.append(geo.box("beam", (372, 7, 9), (0, lean(138) + 1, 133), g, 2, 2))
    skin(m, out)
    k = kit(arts)
    for x, y, w in ((104, 392, 96), (104, 322, 96)):  # punched fields in the floor
        k.at(x, y, 15.4, 90 if w > 100 else 0).label("perf", w, 62)
    for s in (-1, 1):
        k.at(s * 194.5, 466, 138, 0, s * 90)
        bolt(k, 4.6)
        k.at(s * 194.5, 463, 126, 0, s * 90)
        bolt(k, 2.6)
        for y in (182, 440):
            k.at(s * 180, y, 15.3).screw(3.4)
    return [*out, k.make("bits_base", m["bits"])]


# --- upper frame --------------------------------------------------------------------------------


def height(x, y):
    """Upper face of the pan: raised edges at both sides, the deck between them."""
    hi, lo = (table([(q[0], q[i]) for q in lay.PAN], y) for i in (1, 2))
    return table([(lay.EDGE - 23, lo), (lay.EDGE - 18, (hi + lo) / 2), (lay.EDGE - 13, hi)], abs(x))


def upper_frame(m, arts):
    """The pan is cut while it is flat, then every point is lifted to its height."""
    g, e = m["gilt"], lay.EDGE
    y0, y1 = lay.PAN[0][0], lay.PAN[-1][0]
    pan = geo.box("pan", (2 * e, y1 - y0, T), (0, (y0 + y1) / 2, 0), g, 0)
    x0, x1 = lay.CONNECTORS
    cuts = [
        geo.prism("s", geo.rrect(b - a, d - c, 13, 5, (a + b) / 2, (c + d) / 2), "z", -9, 9, None)
        for a, b, c, d in lay.WINDOWS
    ]
    cuts += [
        geo.box("s", (x1 - x0, 56, 18), ((x0 + x1) / 2, 185, -9), None, 0),
        geo.prism("s", geo.rrect(84, 34, 7, 4, 0, 122), "z", -9, 9, None),
    ]
    geo.cut(pan, cuts, g)
    bm = geo.bmesh.new()
    bm.from_mesh(pan.data)
    lines = [((0, q[0], 0), (0, 1, 0)) for q in lay.PAN[1:-1]] + [
        ((s * (e - d), 0, 0), (1, 0, 0)) for s in (-1, 1) for d in (13, 18, 23)
    ]
    for co, no in lines:
        geo.bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co, plane_no=no, dist=0.01)
    geo.bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for v in bm.verts:
        v.co.z += height(v.co.x, v.co.y) - T
    bm.to_mesh(pan.data)
    bm.free()
    out = [pan]
    for s in (-1, 1):  # edges turned down
        lip = [
            [
                geo.Vector((s * x, q[0], q[1] - dz))
                for x, dz in ((e - 1, 0.1), (e + 1, 2), (e + 1, 13), (e - 0.6, 13), (e - 0.6, 2), (e - 1.6, 1.4))
            ]
            for q in lay.PAN
        ]
        out.append(geo.loft("panlip", lip, g))
    out.append(geo.box("panlip", (2 * e - 4, T, 13), (0, y1 - T / 2, 118), g, 0))
    for a, b, c, d in lay.WINDOWS:
        out.append(frame_ring("lip", (a + b) / 2, (c + d) / 2, b - a + 14, d - c + 14, 19, 128, 133.4, 7.5, g))
    out.append(frame_ring("lip", 0, 122, 98, 48, 13, 187, 191, 7.5, g))
    out += rods(m)
    skin(m, out)
    k = kit(arts)
    plates(k)
    for s in (-1, 1):
        for y in (300, 458):
            k.at(s * 181, y, 158).box(17, 25, 2.2, "gilt", taper=0.6)
            k.at(s * 181, y, 160).screw(4.4)
    k.at(-30, 466, 131).screw(3.6)
    flat_cable(k)
    looms(k)
    return [*out, k.make("bits_chassis", m["bits"])]


def rods(m):
    """Bent steel rods at the rear: they carry the gate, take the top cover's two catches and hold the cables."""
    out = []

    def rod(pts, r=4.0):
        out.append(geo.tube("rod", pts, r, m["gilt"], 8, 4))

    for s in (-1, 1):
        far, near = s * 174, s * 98
        rod([(s * 181, 398, 155), (s * 180, 440, 155), (s * 178, 463, 162), (far, 474, 214), (far, 482, 262), (far, 490, 300), (far - s * 8, 492, 309),
             (near + s * 10, 492, 309), (near, 490, 300), (near, 480, 250), (near, 466, 190), (near, 460, 134)])  # fmt: skip
        rod(
            [
                (s * 160, 460, 134),
                (s * 160, 472, 200),
                (s * 160, 489, 296),
                (s * 160, 496, 318),
                (s * 160, 487, 328),
                (s * 160, 484, 344),
            ]
        )
        rod(
            [
                (s * 172, 474, 222),
                (s * 150, 483, 226),
                (s * 104, 483, 226),
                (s * 98, 484, 219),
                (s * 104, 484, 212),
                (s * 172, 472, 210),
            ],
            2.6,
        )
        for z, y in ((246, 482), (282, 490)):
            out.append(
                geo.move(geo.box("keyplate", (30, 38, 1.6), (0, 0, 0), m["gilt"], 0.4, 1), (s * 129, y, z), (80, 0, 0))
            )
    rod([(-176, 482, 262), (0, 482, 262), (176, 482, 262)])
    return out


def plates(k):
    """Keyhole plates that take the catches of the top cover."""
    for s in (-1, 1):
        for z, y in ((246, 482), (282, 490)):
            k.at(s * 129, y, z, 0, 0, 80).tube([(5, -0.3), (5, 1.9)], "slot", "z", 14)
            k.at(s * 122, y, z, 0, 0, 80).tube([(2.6, -0.3), (2.6, 1.9)], "slot", "z", 10)


def ribbon(k, pts, lie, w, col="flat", edge="flatedge", per=5):
    """Flat cable: `lie(i, n)` gives the direction across it at each point."""
    line = smooth(pts, per)
    n = len(line)
    a = []
    for i, p in enumerate(line):
        d = bits.Vector(lie(i / (n - 1))).normalized() * w / 2
        a.append((p - d, p + d))
    if col == "flat":  # leads side by side
        bands = [(i / 13, (i + 1) / 13, edge if i == 12 else (col, "flat2")[i % 2]) for i in range(13)]
    else:
        bands = [(0.0, 0.9, col), (0.9, 1.0, edge)]
    for (p, q), (r, s) in zip(a, a[1:], strict=False):
        for f, g, c in bands:
            i = k._add([p + (q - p) * f, p + (q - p) * g, r + (s - r) * g, r + (s - r) * f])
            k.poly([i, i + 1, i + 2, i + 3], c)
            k.poly([i + 3, i + 2, i + 1, i], c)


def flat_cable(k):
    """25 leads side by side from the keyboard connector along the pan, round the rear, towards the gate."""
    k.at()

    def lie(t):  # flat on the pan first, on edge round the rear
        u = min(1.0, max(0.0, (t - 0.42) / 0.16))
        return (1 - u, 0.25 * u, u * 1.0 + 0.001)

    pts = [(-86, 196, 172), (-74, 222, 141), (-67, 262, 133), (-64, 330, 133), (-70, 400, 134), (-84, 446, 146), (-88, 470, 172), (-70, 477, 196),
           (-20, 478, 206), (50, 477, 206), (90, 476, 206), (126, 475, 206)]  # fmt: skip
    ribbon(k, pts, lie, 31)
    for i in range(14):  # fanned out at the connector
        x = -92 + i * 1.0
        k.wire([(-101 + i * 2.2, 191, 176), (x - 2, 194, 175), (x, 198, 169)], 0.6, "flat", 4)
    for x in (-52, -30):  # wire clips on the long rod
        k.wire(smooth([(x, 485, 222), (x, 489, 240), (x, 484, 264), (x, 478, 240), (x, 474, 190)], 3), 1.4, "gold", 5)


def looms(k):
    """Black and brown leads tied together on the pan."""
    k.at()
    for i in range(9):
        a = 2 * math.pi * i / 9
        dx, dz = 5.2 * math.cos(a), 5.2 * math.sin(a)
        k.wire(smooth([(60 + dx, 236, 138 + dz), (56 + dx, 300, 139 + dz), (57 + dx, 380, 139 + dz), (64 + dx, 420, 140 + dz), (80, 440 + dx, 140 + dz), (100, 444 + dx, 142 + dz)], 4),
               2.4, "wblack" if i % 4 else "wbrown", 5)  # fmt: skip
    for y in (262, 330, 398):
        k.at(57, y, 139.5, 0, 0, 0).tube([(9.0, -1.5), (9.0, 1.5)], "nylon", "y", 12)
    k.at()
    k.wire(
        smooth([(-124, 214, 158), (-132, 236, 146), (-128, 262, 128), (-112, 268, 116)], 5), 6.5, "rubber", 10
    )  # sleeve to the capacitor


# --- casting ----------------------------------------------------------------------------------------


def casting(m, arts):
    """Raw aluminium behind the cream rim, with an arm on each side down to the pan."""
    c, out = m["raw"], []
    n = (6, 6)
    o = lambda d, y: [geo.Vector((x, y, z)) for x, z in barrel(368 + 2 * d, 286 + 2 * d, 12, 0, PC, 5.0, 5.0, *n)]  # noqa: E731

    def i(d, y):
        return [geo.Vector((x, y, z)) for x, z in barrel(336 + 2 * d, 272 + 2 * d, 40, 0, lay.AXIS - 2, 1.0, 1.0, *n)]

    ring = geo.loft(
        "casting", [o(4.6, 14), o(4.6, 52), o(3, 56), i(5, 57), i(0, 54), i(0, 16), i(4, 14)], c, closed=True
    )
    cut = [geo.box("s", (30, 12, 9), (6, 44, 470), None, 0)]  # slot in the middle of the top
    cut += [geo.box("s", (30, 8, 22), (s * 190, 30, 214), None, 0) for s in (-1, 1)]
    for q in cut:
        geo.cut(ring, [q], m["void"])
    out.append(ring)
    prof = [
        (40, 452),
        (58, 452),
        (60, 392),
        (62, 330),
        (68, 288),
        (77, 260),
        (86, 236),
        (96, 216),
        (112, 204),
        (148, 202),
        (163, 199),
        (168, 193),
        (163, 189.5),
        (74, 189.5),
        (54, 183),
        (40, 181),
    ]
    for s in (-1, 1):
        out.append(geo.prism("arm", prof, "x", *sorted((s * 176, s * 184)), c, 1.2, 2))
        foot = [
            (100.5, 189.4),
            (163, 189.4),
            (168, 193),
            (163, 195.5),
            (100.5, 195.5),
        ]  # starts behind the ends of the studs
        out.append(geo.prism("lug", foot, "x", *sorted((s * 152, s * 178)), c, 1.0, 2))
        for z, y0 in ((228, 82), (268, 70)):  # ribs on the outer face
            out.append(
                geo.prism(
                    "rib", [(52, z), (y0, z), (y0 + 3, z + 5), (52, z + 7)], "x", *sorted((s * 183, s * 189)), c, 1.0, 1
                )
            )
        for v in (-1, 1):  # bosses of the corner studs
            out.append(
                geo.cylinder("boss", 13, 40, 64, "y", c, (s * lay.STUD[0], lay.AXIS + v * lay.STUD[1] * 0.985), 18, 1.5)
            )
    k = kit(arts)
    for s in (-1, 1):
        k.at(s * 165, 150, 195.5).tube([(7.5, 0), (7, 1.6), (4, 3.4), (0.5, 4)], "castgrey", "z", 16)
        for v in (-1, 1):
            k.at(s * lay.STUD[0], 0, lay.AXIS + v * lay.STUD[1])
            k.tube([(3.0, 60), (3.0, 97), (2.2, 98)], "solder", "y", 10)
            for y in range(84, 97, 2):
                k.tube([(3.0, y), (3.3, y + 0.8), (3.0, y + 1.6)], "solder", "y", 10)
    # spring clips of the covers: bent gilt strap at the top and on both sides
    for s in (-1, 1):
        q = [
            (s * 193.4, 33, 392),
            (s * 195.6, 38, 392),
            (s * 196.2, 50, 392),
            (s * 195, 62, 392),
            (s * 188, 68, 392),
            (s * 182, 62, 392),
        ]
        strap(k, q, (0, 0, 1), 17)
    strap(k, [(0, 33, 475.0), (0, 44, 475.8), (0, 60, 474), (0, 68, 468), (0, 62, 462)], (1, 0, 0), 17)
    k.at()
    # plates and notices
    for s in (-1, 1):
        x = s * 194.2

        def side(name, y, z, w, h, x=x, s=s):
            k.quad(
                [
                    (x, y - s * w / 2, z - h / 2),
                    (x, y + s * w / 2, z - h / 2),
                    (x, y + s * w / 2, z + h / 2),
                    (x, y - s * w / 2, z + h / 2),
                ],
                name,
            )

        if s > 0:
            side("plate_dark", 31, 326, 16, 48)
            side("plate_grey", 31, 240, 16, 40)
        else:
            side("hazard", 31, 298, 19, 104)
    zt = lambda x: PC + 143 + 4.6 + 5.0 * (1 - (abs(x) / 190) ** 2) + 0.5  # noqa: E731
    for name, x, w, h in (("xray", 96, 124, 22), ("implosion", -86, 78, 22)):  # read from the rear
        k.quad(
            [
                (x + w / 2, 48, zt(x + w / 2)),
                (x - w / 2, 48, zt(x - w / 2)),
                (x - w / 2, 48 - h, zt(x - w / 2)),
                (x + w / 2, 48 - h, zt(x + w / 2)),
            ],
            name,
        )
    controls_rear(k)
    return [*out, k.make("bits_casting", m["bits"], 50)]


def strap(k, pts, across, w):
    k.at()
    ribbon(k, pts, lambda t: across, w, "gold", "gold", 4)


def controls_rear(k):
    """Behind the black face: mains switch, card of the lights, the two mode switches and the two controls."""
    k.at(-175.8, 0, 291.5).box(12, 25, 38, "black", z=-19, y=18, taper=0.5, floor=True)
    for z in (-12, 0, 12):
        for dx in (-3, 3):
            k.box(1, 9, 4.8, "tin", x=dx, y=34, z=z - 2.4, floor=True)
    k.at(-176, 0, 360).box(11, 1.6, 34, "epoxy", y=16, floor=True)
    for z in (6, 18):
        k.box(6, 8, 6, "white", y=11, z=z, floor=True)
    k.box(8, 7, 10, "black", y=20, z=12, floor=True)
    k.at(169.6, 0, 304).box(12, 16, 50, "black", z=-25, y=13, taper=0.5, floor=True)
    for z in (-19, -10, 10, 19):
        k.box(1, 8, 4, "tin", y=24, z=z - 2, floor=True)
    for z in (243.6, 217):
        k.at(165, 0, z).tube([(8.5, 6), (8.5, 17), (7.5, 18), (3, 18.4), (3, 22)], "tin", "y", 16)
        for d in (-4, 0, 4):
            k.box(1.6, 1, 8, "tin", x=d, y=9, z=-15, floor=True)


__all__ = ["casting", "kit", "lower_frame", "mark", "metals", "replate", "skin", "upper_frame"]
