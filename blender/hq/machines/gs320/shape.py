"""Shapes and measures shared by the parts of the Compaq AlphaServer GS320. Desk frame: millimetres, front -Y, origin on the floor
under the middle of the row. `D(d)` turns a distance below the top of the machine, as read off the maker's front view, into a height."""

import math

import geo

TOP = 1700.0
Y0, Y1 = -450.0, 450.0  # the cabinets without their doors
EDGE, BOW = -479.0, 21.0  # face of a front door at its sides, and how much further the middle stands out
BACK = -453.0  # rear of a front door
LOUVRE = 50.0  # from one opening to the next
CABS = {"two": (-1000.0, -400.0), "one": (-400.0, 400.0), "power": (400.0, 1000.0)}
INSET = 25.0  # from the side of a cabinet to its door
BANDS = {
    "cap": (1623.0, 1692.0),
    "ocp": (1523.0, 1621.5),
    "upper": (1023.0, 1522.0),
    "mid": (922.5, 1021.5),
    "lower": (121.0, 921.0),
    "foot": (52.0, 119.5),
}


def D(d):
    return TOP - d


def half(cab):
    a, b = CABS[cab]
    return (a + b) / 2, (b - a) / 2 - INSET


def bow(x, h):
    """Face of a door `h` wide from its middle, x from there."""
    return EDGE - BOW * (1 - (x / h) ** 2)


def sheet(name, rows, mat, flip=False, skip=()):
    """Open surface through a grid of points: rows from the top down, each from left to right, seen from the front (-Y)."""
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for i in range(len(rows) - 1):
        if i in skip:
            continue
        for j in range(len(rows[0]) - 1):
            q = [vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]]
            f = bm.faces.new(q[::-1] if flip else q)
            if f.calc_area() < 1e-3:
                bm.faces.remove(f)
    loose = [v for v in bm.verts if not v.link_faces]
    geo.bmesh.ops.delete(bm, geom=loose, context="VERTS")
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob)
    return ob


def _spread(h, step):
    n = max(2, 2 * round(h / step))
    return [-h + 2 * h * i / n for i in range(n + 1)]


def _ends(cx, h, rows, mat, name):
    """The two narrow sides of a door section: from the face back to the rear."""
    out = []
    for s in (-1, 1):
        col = [r[0] if s < 0 else r[-1] for r in rows]
        front = [(p[0], p[1], p[2]) for p in col]
        rear = [(p[0], BACK, p[2]) for p in col]
        pair = [[b, a] if s < 0 else [a, b] for a, b in zip(front, rear, strict=True)]
        out.append(sheet(name, pair, mat))
    return out


def section(name, cab, z0, z1, mat, out=0.0, relief=None, step=62.0, nz=1, wide=0.0, r=1.5):
    """Closed part of a door between two joints: bowed face with small round edges, `relief(x from the middle, z)` pushed outwards."""
    cx, h = half(cab)
    h += wide
    xs = _spread(h, step)
    zs = [z1 - r * 0.3, *[z1 - r - (z1 - z0 - 2 * r) * i / nz for i in range(nz + 1)], z0 + r * 0.3]
    rows = []
    for i, z in enumerate(zs):
        dy = r * 0.8 if i in (0, len(zs) - 1) else 0.0
        rows.append([(cx + x, bow(x, h) - out + dy - (relief(x, z) if relief else 0.0), z) for x in xs])
    top, foot = [(p[0], BACK, z1) for p in rows[0]], [(p[0], BACK, z0) for p in rows[-1]]
    return [sheet(name, [top, *rows, foot], mat), *_ends(cx, h, rows, mat, name)]


def louvres(name, cab, z0, z1, mat, dark, step=62.0):
    """Section with crescent openings, 50 mm apart, the first right under the upper joint: level upper edge, lower edge bowed down,
    round ends, a floor that rises to the slit at the back."""
    cx, h = half(cab)
    n = round((z1 - z0) / LOUVRE)
    e = h - 10.0  # where the openings end
    k = [(0.0, 0.0), (3.0, 0.42), (10.0, 0.75), (20.0, 0.94), (31.0, 1.0)]
    inner = _spread(e - 31.0, step)
    xs = [-h, *[-e + a for a, _ in k[:-1]], *inner, *[e - a for a, _ in k[:-1][::-1]], h]
    deep = [0.0, *[b for _, b in k[:-1]], *[1.0] * len(inner), *[b for _, b in k[:-1][::-1]], 0.0]

    def tall(x):
        return 12.0 + 13.0 * max(0.0, 1 - (x / e) ** 2)

    def row(z, d=0.0):
        """Points at height z; d = 1 is the back of the openings."""
        return [
            (cx + x, bow(x, h) + d * q * (BACK - 9.0 - bow(x, h)), z(x) if callable(z) else z)
            for x, q in zip(xs, deep, strict=True)
        ]

    rows, backs = [], []
    for i in range(n):
        zt = z1 - (z1 - z0) / n * i
        rows += [row(zt), row(zt, 1), row(zt - 9.5, 1), row(lambda x, zt=zt: zt - tall(x))]
        backs.append(4 * i + 1)
    rows.append(row(z0))
    parts = [sheet(name, rows, mat, skip=backs)]
    for i in backs:  # dark slit, and the solid ends beside it
        parts += [
            sheet("slit", [r[1:-1] for r in rows[i : i + 2]], dark),
            sheet(name, [r[:2] for r in rows[i : i + 2]], mat),
            sheet(name, [r[-2:] for r in rows[i : i + 2]], mat),
        ]
    parts += _ends(cx, h, [row(z1), row(z0)], mat, name)
    parts.append(sheet(name, [[(p[0], p[1], z0) for p in row(z0)], [(p[0], BACK, z0) for p in row(z0)]], mat))
    return parts


def patch(name, at, nu, nv, mat, flip=False):
    """Surface at(u, v), u 0..1 to the right, v 0..1 downwards."""
    return sheet(name, [[at(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], mat, flip)


def arc_line(cx, cz, r, a0, a1, n):
    return [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]
