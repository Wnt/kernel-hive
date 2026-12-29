"""Case of the ICL TeamServer Hi: side panels, top cover, lower front with its fading holes, perforated plinth, swept floor plate, rear.
Every sheet and moulding is an object of its own. Frame and measures: icl_layout.py."""

import math

import geo
from geo import Vector

from machines import icl_layout as lay
from machines.dl380g9_kit import block, disc, rect, sheet, turned

W2 = lay.W / 2


def grid(name, rows, mat, closed=False, smooth=35):
    """Skin of a net of points."""
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - (not closed)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return finish(name, bm, mat, smooth)


def finish(name, bm, mat, smooth=35):
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(smooth))
    return ob


# --- sides


def side_panel(m, s):
    """Folded sheet, 1.2 mm, with flanges in front and behind; s -1 the left one, whose fastener slots the photo shows."""
    y0, y1, z0 = lay.STRIP + 0.6, lay.D, lay.Z1 + 0.6
    z1 = lay.lid(s * W2) - 10.8
    x, t, r = s * W2, 1.2, 1.6

    def u(d, back):
        """Section in plan of the bent sheet, `d` in from its outer face."""
        q = max(r - d, 0.2)
        a = [
            (x - s * (d + 11), y0 + d),
            (x - s * (d + q), y0 + d),
            (x - s * (d + q * 0.3), y0 + d + q * 0.3),
            (x - s * d, y0 + d + q),
        ]
        b = [
            (x - s * d, y1 - d - q),
            (x - s * (d + q * 0.3), y1 - d - q * 0.3),
            (x - s * (d + q), y1 - d),
            (x - s * (d + 11), y1 - d),
        ]
        p = a + b
        return p[::-1] if back else p

    pts = u(0, False) + u(t, True)
    ob = geo.prism("sidepanel", pts, "z", z0, z1, m["body"])
    slots = lay.SLOTS
    geo.cut(ob, [geo.box("c", (6, 3.4, 6.5), (x, y, z - 3.2), None, 0) for y, z in slots], m["dark"])
    out = [ob]
    for y, z in slots:  # quarter-turn stud behind each slot
        out.append(block("stud", x - s * 1.3, x - s * 2.2, y - 3.4, y + 3.4, z - 5, z + 5, m["dark"]))
    return out


# --- lower front


def recess(z0, z1, low=False):
    """Outline of the door's recess between two heights; its lower edge sags in the middle."""
    x = lay.RX
    if not low:
        return [(-x, z0), (x, z0), (x, z1), (-x, z1)]
    sag = [(x * (i / 8 - 1), z0 - 6.5 * (1 - (i / 8 - 1) ** 2)) for i in range(17)]
    return [*sag, (x, z1), (-x, z1)]


def shell(name, z0, z1, mat, front):
    """Upright channel: front sheet with rounded edges and two sides, 2.5 mm thick. `front` False leaves only the sides."""
    r, t, y1 = 3.0, 2.5, lay.STRIP

    def u(d):
        q = r - d
        arc = [(W2 - r + q * math.sin(a), r - q * math.cos(a)) for a in (math.pi / 2 * i / 4 for i in range(5))]
        right = [*arc, (W2 - d, y1)]
        return [(-x, y) for x, y in reversed(right)] + right

    pts = u(0) + u(t)[::-1]
    return geo.prism(name, pts, "z", z0, z1, mat)


def lower_front(m):
    """One moulding from the plinth to the seam: perforated below, the door's recess above. A grip on its right edge."""
    k = m["body"]
    ob = shell("lowerfront", lay.Z1 + 0.8, lay.SEAM - 0.5, k, True)
    z0 = 434.0
    geo.cut(ob, [geo.prism("c", recess(z0, lay.SEAM + 5, True), "y", -5, lay.STRIP + 5, None)])
    h = lay.HOLE / 2
    top = [434.0 - 6.5 * (1 - (x / lay.RX) ** 2) - 1.0 for x, _ in lay.cells()]
    cut = [
        geo.prism("c", rect(x - h, x + h, z - h, min(z + h, t)), "y", -3, 5, None)
        for (x, z), t in zip(lay.cells(), top, strict=True)
        if t - z > -h + 0.8
    ]
    geo.cut(ob, cut)
    geo.shade(ob, math.radians(30))
    outer, y = recess(z0, lay.SEAM - 0.5, True), lay.RY
    tray = geo.loft(
        "recesslow",
        [geo.xz(outer, 0.6), geo.xz(outer, y), geo.xz([(a * 0.999, b) for a, b in outer], y)],
        k,
        False,
        True,
    )
    drop_top(tray, lay.SEAM - 0.6)
    look(tray, (0, -1, 0))
    dark = [
        (-W2 + 4, lay.Z1 + 2),
        (W2 - 4, lay.Z1 + 2),
        *[(a * 0.98, b) for a, b in reversed(recess(z0, 0, True)[:17])],
    ]
    back = sheet("liner", dark, [], y + 0.6, y + 1.6, m["void"], rim=False)
    return [ob, tray, grip(m), back]


def look(ob, way):
    w = Vector(way)
    if sum(p.area * p.normal.dot(w) for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def drop_top(ob, z):
    """Take out the faces that lie flat at height z or above it: the mouldings above and below meet there."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    gone = [f for f in bm.faces if abs(f.normal.z) > 0.9 and f.calc_center_median().z > z]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def grip(m):
    """Lens-shaped finger grip on the right edge of the lower front, 104 mm tall."""
    zm, h, n = 346.0, 52.0, 14
    rows = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        z, out = zm + h * t, 0.1 + 5.2 * (1 - t * t)
        rows.append(
            [
                Vector((W2 - 2.0, y0, z)) if e == 0 else Vector((W2 + out * e, y0, z))
                for y0, e in ((1.2, 0), (0.9, 0.55), (2.4, 1.0), (4.6, 1.0), (8.6, 0.35), (9.2, 0))
            ]
        )
    return grid("grip", rows, m["body"], False, 50)


# --- top


def lid_line(d, n=26):
    """Upper outline of the cover from left to right, `d` under its face, with rounded shoulders."""
    r = 3.0
    xs = [-W2 + r + (lay.W - 2 * r) * i / n for i in range(n + 1)]
    q = max(r - d, 0.3)
    left = [
        (-W2 + r - q * math.cos(a), lay.lid(-W2) - r + q * math.sin(a)) for a in (math.pi / 2 * i / 3 for i in range(3))
    ]
    right = [
        (W2 - r + q * math.cos(a), lay.lid(W2) - r + q * math.sin(a)) for a in (math.pi / 2 * i / 3 for i in range(3))
    ]
    return [*left, *[(x, lay.lid(x) - d) for x in xs], *reversed(right)]


def foot_z(x):
    """Lower edge of the cover: a slanting line from the left panel's top to the right one's."""
    a, b = lay.lid(-W2) - 10.2, lay.lid(W2) - 10.2
    return a + (b - a) * (x + W2) / lay.W


def cover(m):
    """Top cover in three pieces with narrow joints: hollow, 2 mm, closed in front and behind."""
    out, t = [], 2.0
    edges = [lay.COVER[0], lay.JOINTS[0], lay.JOINTS[1], lay.COVER[1]]
    o, i = lid_line(0), lid_line(t)
    ring = [
        (-W2, foot_z(-W2)),
        *o,
        (W2, foot_z(W2)),
        (W2 - t, foot_z(W2 - t)),
        *reversed(i),
        (-W2 + t, foot_z(-W2 + t)),
    ]
    for k, (a, b) in enumerate(zip(edges, edges[1:], strict=False)):
        out.append(geo.prism("cover", ring, "y", a + 0.6 * (k > 0), b - 0.6 * (k < 2), m["cream"]))
    face = [(-W2 + 1, foot_z(-W2)), *[(x * 0.993, z - 0.8) for x, z in o], (W2 - 1, foot_z(W2))]
    for y, y2 in ((edges[0] + 0.02, edges[0] + 2.0), (edges[3] - 0.02, edges[3] - 2.0)):
        out.append(geo.prism("coverend", face, "y", y, y2, m["cream"]))
    under = [(x * 0.985, z - t - 0.4) for x, z in o]
    for y in edges[1:3]:  # the ledge under a joint
        out.append(
            geo.prism(
                "coverledge", [*under, *[(x, z - 1.0) for x, z in reversed(under)]], "y", y - 5, y + 5, m["cream"]
            )
        )
    return out


# --- plinth and floor plate


def foot(y, d=0.0):
    return lay.ground(y) + d


def plinth(m):
    """Perforated steel foot on the floor plate: front, two sides that follow the plate's sweep, rear."""
    k, h, p = m["body"], 2.0, 6.85
    zs = [101.2 - 6.8 * i for i in range(12)]
    x0, x1, y0, y1, z1 = -lay.PW, lay.PW, lay.PY0, lay.PY1, lay.Z1 + 0.6
    holes = [rect(x - h, x + h, z - h, z + h) for z in zs for x in (-120.5 + p * i for i in range(36))]
    r = 2.0
    out = [sheet("plinthfront", rect(x0 + r, x1 - r, lay.BASE, z1), holes, y0, y0 + 1.2, k, rim=False)]
    ys = [31.0 + p * i for i in range(89)]
    side = [
        (y0 + r, lay.BASE),
        *[(y, foot(y)) for y, _ in lay.RISE if y0 + r < y < y1],
        (y1, foot(y1)),
        (y1, z1),
        (y0 + r, z1),
    ]
    holes = [rect(y - h, y + h, z - h, z + h) for z in zs for y in ys if z - h > foot(y) + 6 and y < y1 - 14]
    for x, s in ((x0, 1), (x1, -1)):
        out.append(sheet("plinthside", side, holes, x, x + s * 1.2, k, "x", rim=False, walls=False))
        q = [(x + s * (r - r * math.sin(a)), y0 + r - r * math.cos(a)) for a in (math.pi / 2 * i / 3 for i in range(4))]
        out.append(grid("plinthedge", [[Vector((a, b, z)) for a, b in q] for z in (lay.BASE, z1)], k))
        look(out[-1], (-s, -1, 0))
        liner = [(q, z + 1) if z < z1 else (q, z) for q, z in side]
        out.append(sheet("liner", liner, [], x + s * 9, x + s * 10, m["void"], "x", rim=False))
    out.append(block("liner", x0 + 9, x1 - 9, y0 + 8, y0 + 9, lay.BASE + 1, z1, m["void"]))
    out.append(block("plinthtop", x0 + 0.4, x1 - 0.4, y0 + 1, y1 - 0.4, z1 - 1.2, z1 - 0.1, k))
    x, z = lay.INLET
    out.append(
        sheet(
            "plinthrear",
            rect(x1 - 0.2, x0 + 0.2, foot(y1), z1),
            [rect(x - 24, x + 24, z - 14, z + 14, 1.5, 2), rect(x + 32, x + 46, z - 11, z + 11, 1, 1)],
            y1,
            y1 - 1.2,
            k,
        )
    )
    return out


def floor_plate(m, nx=14, fine=True):
    """Bowed plate, 10 mm: wider than the cabinet, swept up at the rear over two castors. `fine` False: fewer faces, for the far version."""
    ts = [0, 0.006, 0.02, 0.05, 0.2, 0.45, 0.6, 0.75, *[0.775 + 0.012 * i for i in range(13)], 0.94, 0.965, 0.992, 1]
    if not fine:
        ts = [0, 0.02, 0.45, 0.78, 0.8, 0.82, 0.84, 0.87, 0.91, 0.965, 1]

    def at(u, t, low):
        half = lay.line([(0, 240), (0.6, 252), (0.75, 248), (0.9, 234), (1, 226)], t) - {
            0: 11,
            0.006: 5.5,
            0.02: 1.2,
            0.992: 3,
            1: 7,
        }.get(t, 0)
        half -= 1.4 * low
        x = u * half
        bow = 1 - (x / 252.0) ** 2
        front, rear = -45.0 - 44.0 * bow + 1.2 * low, 655.0 + 46.0 * bow - 1.2 * low
        y = front + (rear - front) * t
        return Vector((x, y, lay.ground(y) - 10.0 * low))

    us = [-1 + 2 * i / nx for i in range(nx + 1)]
    bm = geo.bmesh.new()
    nets = [[[bm.verts.new(at(u, t, q)) for u in us] for t in ts] for q in (0, 1)]
    for net, turn in zip(nets, (1, -1), strict=True):
        for a, b in zip(net, net[1:], strict=False):
            for i in range(nx):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i])[::turn])
    rim = [[*n[0], *(r[-1] for r in n[1:]), *n[-1][-2::-1], *(r[0] for r in n[-2:0:-1])] for n in nets]
    for i in range(len(rim[0])):
        j = (i + 1) % len(rim[0])
        bm.faces.new((rim[0][i], rim[1][i], rim[1][j], rim[0][j]))
    ob = finish("floorplate", bm, m["cream"], 40)
    if fine:
        geo.bevel(ob, 1.8, 2, 45)
    geo.shade(ob, math.radians(40))
    out = [ob]
    x, y, r = lay.WHEEL
    n = 22 if fine else 12
    for s in (-1, 1):
        rows = [(r - 2, s * x - 9), (r, s * x - 7), (r, s * x + 7), (r - 2, s * x + 9)]
        out.append(
            geo.loft(
                "wheel",
                [
                    [
                        Vector((q, y + e * math.cos(a), r - lay.AT[2] + e * math.sin(a)))
                        for a in (2 * math.pi * i / n for i in range(n))
                    ]
                    for e, q in rows
                ],
                m["rubber"],
            )
        )
        geo.shade(out[-1], math.radians(40))
        out.append(block("fork", s * x - 12, s * x + 12, y - 14, y + 13, 22, lay.ground(y) - 9.4, m["black"], 2, 1))
        out.append(geo.cylinder("glide", 13, 0.6 - lay.AT[2], 10.6, "z", m["rubber"], (s * 170, 48), 16, 0))
    return out


# --- rear


def rear(m, arts):
    """Plain steel plate between the side panels: exhaust grille, opening for the leads. All ESTIMATE."""
    y, k = lay.REAR, m["body"]
    x0, x1, z0, z1 = lay.EXHAUST
    c = lay.CABLES
    p, h = 7.6, 2.4
    nx, nz = int((x1 - x0) / p), int((z1 - z0) / p)
    vents = [
        rect(a - h, a + h, b - h, b + h)
        for a in (x0 + p * (i + 0.5) for i in range(nx))
        for b in (z0 + p * (j + 0.5) for j in range(nz))
    ]
    edge = W2 - 2.0
    outline = [(-edge, lay.Z1 + 1), (edge, lay.Z1 + 1), (edge, foot_z(edge) + 0.4), (-edge, foot_z(-edge) + 0.4)]
    lead = rect(c[0], c[1], c[2], c[3], 4, 3)
    plate = sheet("rearplate", outline, [*vents, lead], y, y - 1.2, k, walls=False)
    out = [plate, sheet("fill_dark", rect(x0 - 4, x1 + 4, z0 - 4, z1 + 4), [], y - 8, y - 9, m["void"], rim=False)]
    # folded lip round the opening for the leads, and the bar that holds them
    ring = [rect(c[0] - d, c[1] + d, c[2] - d, c[3] + d, 4 + d, 3) for d in (0.0, 1.4)]
    out.append(
        geo.loft(
            "leadlip",
            [geo.xz(ring[1], y), geo.xz(ring[1], y + 1.2), geo.xz(ring[0], y + 1.6), geo.xz(ring[0], y - 9)],
            k,
            False,
            False,
        )
    )
    well = geo.box(
        "fill_well", (c[1] - c[0] + 6, 70, c[3] - c[2] + 6), ((c[0] + c[1]) / 2, y - 37.2, c[2] - 3), m["void"], 0
    )
    geo.cut(
        well,
        [geo.box("c", (c[1] - c[0] + 2, 80, c[3] - c[2] + 2), ((c[0] + c[1]) / 2, y - 30, c[2] - 1), None, 0)],
        m["void"],
    )
    out.append(well)
    for a in (-W2 + 13, W2 - 13):
        for b in (135, 330, 525, 690):
            out += head(m, arts, a, b, y)
    for a in (-60, 60):
        out += head(m, arts, a, 135, y)
    return out


def head(m, arts, x, z, y, r=3.6, mat="zinc"):
    """Cross-recessed screw that looks to the rear."""
    ob = turned("screw", [(r, y - 0.2), (r, y + 1.0), (r * 0.7, y + 1.9)], m[mat], x, z, 14)
    return [
        ob,
        geo.decal("d_cross", r * 1.25, r * 1.25, (x, y + 1.95, z), (-1, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0]),
    ]


def inlet(m, arts):
    """Mains socket and switch of the supply in the plinth's rear. ESTIMATE."""
    import ports

    x, z = lay.INLET
    y = lay.PY1
    out = [geo.box("inlet", (47.4, 22, 27.4), (x, y - 9.6, z - 13.7), m["black"], 1.4, 2)]
    geo.cut(
        out[0],
        [geo.prism("c", [(a + x, b + z) for a, b in ports.iec_outline(24.4, 16.6, 4)], "y", y - 16, y + 5, None)],
        m["black"],
    )
    out += ports.blades({"steel": m["zinc"]}, x, z, y + 1.0)
    out += [geo.box("mains", (13.6, 8, 21.6), (x + 39, y - 3.4, z - 10.8), m["black"], 0.8, 1), geo.hull("rocker", [(x + 34, y, z - 9), (x + 44, y, z - 9), (x + 44, y, z + 9), (x + 34, y, z + 9)], [(x + 34.4, y + 1.4, z - 8.6), (x + 43.6, y + 1.4, z - 8.6), (x + 43.6, y + 3.4, z + 8.6), (x + 34.4, y + 3.4, z + 8.6)], m["dark"])]  # fmt: skip
    for s in (-1, 1):
        out += head(m, arts, x + s * 20, z, y + 1.4, 2.6)
    return out


def far(m):
    """The case for the far version."""
    k, c = m["body"], m["cream"]
    out = [geo.box("f", (lay.W, lay.D, lay.Z2 - lay.Z1), (0, lay.D / 2, lay.Z1), k, 0)]
    pts = [(-W2, foot_z(-W2)), *lid_line(0, 6), (W2, foot_z(W2))]
    out.append(geo.prism("f", pts, "y", *lay.COVER, c))
    ys = [y for y, _ in lay.RISE if lay.PY0 < y < lay.PY1]
    side = [
        (lay.PY0, lay.BASE),
        *[(y, foot(y)) for y in ys],
        (lay.PY1, foot(lay.PY1)),
        (lay.PY1, lay.Z1),
        (lay.PY0, lay.Z1),
    ]
    out.append(geo.prism("f", side, "x", -lay.PW, lay.PW, k))
    plate = floor_plate(m, 6, False)
    out.append(plate[0])
    return out + [q for q in plate[1:] if q.name.startswith("wheel")]


__all__ = [
    "cover",
    "disc",
    "far",
    "floor_plate",
    "foot_z",
    "grid",
    "head",
    "inlet",
    "look",
    "lower_front",
    "plinth",
    "rear",
    "recess",
    "shell",
    "side_panel",
]
