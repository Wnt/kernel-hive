"""Outside of the Symbolics 3600: doors, top, side covers, plinth, castors. Front after the square photo, corners and side after the brochure;
the rear door, the inside of the doors and the levelling feet's thread are estimates."""

import geo

from machines.symbolics3600 import layout as lay
from machines.symbolics3600.shape import lip, panhead, pressed, slab

W, F, B = lay.W, lay.FRONT, lay.BACK


def louvres(m, x0, x1, y, zs, n, mat="paint", sign=-1):
    """A column of `n` pressed louvres, each a small hood over a dark slit."""
    out = []
    pitch = (zs[1] - zs[0]) / n
    for i in range(n):
        z = zs[0] + pitch * i
        a, b = z + pitch * 0.55, z + pitch * 0.98  # lower edge of the hood, its root
        out.append(
            geo.face(
                "slit",
                [
                    (x0 + 1, y + sign * 0.08, z),
                    (x1 - 1, y + sign * 0.08, z),
                    (x1 - 1, y + sign * 0.08, a),
                    (x0 + 1, y + sign * 0.08, a),
                ],
                (0, sign, 0),
                m["void"],
            )
        )
        d = sign * 3.0
        p = [(x0, y, a - 0.6), (x0 + 3.4, y + d, a), (x1 - 3.4, y + d, a), (x1, y, a - 0.6)]
        q = [(x0, y, b), (x0 + 3.4, y + d * 0.25, b), (x1 - 3.4, y + d * 0.25, b), (x1, y, b)]
        bm = geo.bmesh.new()
        lo, hi = [bm.verts.new(v) for v in p], [bm.verts.new(v) for v in q]
        for k in range(3):
            bm.faces.new((lo[k], lo[k + 1], hi[k + 1], hi[k]))
        bm.faces.new(hi[::-1])
        bm.faces.new(lo)
        out.append(geo._link("hood", bm, m[mat]))
    return out


def grille(m, arts):
    """The louvred panel in the door, held by four screws."""
    x0, x1, z0, z1 = lay.GRILLE
    y = F + 5.0
    out = [slab("grille", x0 + 1.5, x1 - 1.5, y, y + 1.6, z0 + 1.5, z1 - 1.5, m["paint"])]
    for a, b in lay.LOUVRES:
        out += louvres(m, a, b, y, lay.LOUVRES_Z, 40)
        out.append(slab("filter", a - 3, b + 3, y + 1.8, y + 8.0, lay.LOUVRES_Z[0] - 3, lay.LOUVRES_Z[1] + 3, m["cap"]))
    return out + panhead(m, lay.SCREWS, y, 5.2, 3.0, -1, 12, 7.4, arts)


def front_door(m, arts):
    x0, x1, z0, z1 = lay.GRILLE
    door = pressed("door", -W, W, lay.SILL, lay.DOOR, F, lay.SKIN, m["paint"], corner=(26.0, 2.5, 2.5, 26.0), r=6.0)
    hole = geo.prism(
        "hole", geo.rrect(x1 - x0, z1 - z0, 5.0, 4, (x0 + x1) / 2, (z0 + z1) / 2), "y", F - 20, F + 14, None
    )
    geo.cut(door, [hole])
    out = [door, lip("grille_lip", lay.GRILLE, 9.0, 2.6, 10.0, F + 0.3, m["paint"], r=5.0)]
    for z in lay.LATCHES:  # the push latch sits flush in the right edge
        out.append(slab("latch", 275.0, 299.5, F - 1.0, F + 24, z - 5.5, z + 5.5, m["black"], 1.2, 2))
        out.append(slab("latch", 288.0, 300.0, F + 24, F + lay.SKIN + 9, z - 4, z + 4, m["black"], 1.0, 1))
    for x in (-150.0, 150.0):  # stiffeners, seen when the door stands open
        out.append(slab("door_rib", x - 18, x + 18, F + 2.0, F + 20, 860, 1440, m["paint"], 1.0, 1))
    return out


def hinge(m, line, z0, z1, side):
    """Piano hinge: the knuckle and the leaf on the side cover."""
    x, y = line
    s = -1 if side < 0 else 1
    out = [geo.cylinder("hinge_pin", 2.1, z0, z1, "z", m["steel"], (x, y), 10)]
    for k in range(1, 14):
        z = z0 + (z1 - z0) * k / 14
        out.append(geo.cylinder("hinge_joint", 2.2, z - 0.5, z + 0.5, "z", m["black"], (x, y), 10))
    a, b = sorted((x - s * 2.0, x - s * 31.0))
    out.append(slab("hinge_leaf", a, b, *sorted((y - side * 1.8, y - side * 3.0)), z0, z1, m["paint"]))
    return out


def rear_door(m):
    """Plain cover over the rear above the I/O panel; its slots at the top let the blower's air out (ESTIMATE)."""
    door = pressed(
        "rear_door", -W, W, lay.WAIST, lay.DOOR, B, lay.SKIN, m["paint"], 1, corner=(3.0, 2.5, 2.5, 3.0), r=6.0
    )
    out = [door]
    for a, b in ((-226.0, -84.0), (-71.0, 71.0), (84.0, 226.0)):
        out += louvres(m, a, b, B + 0.05, (1290.0, 1426.0), 17, sign=1)
    for z in (1152.5, 640.0):
        out.append(slab("latch", -299.5, -275.0, B - 24, B + 1.0, z - 5.5, z + 5.5, m["black"], 1.2, 2))
        out.append(slab("latch", -300.0, -288.0, B - lay.SKIN - 9, B - 24, z - 4, z + 4, m["black"], 1.0, 1))
    return out


def side_cover(m, s):
    y0, y1 = F + lay.SKIN + 1.5, B - lay.SKIN - 1.5
    cover = pressed(
        "cover_side",
        y0,
        y1,
        lay.SILL,
        lay.DOOR,
        s * W,
        W - lay.BODY - 0.5,
        m["paint"],
        s,
        3.0,
        1.6,
        (3.0, 2.0, 2.0, 3.0),
        "x",
        3,
        3,
    )
    return [cover]


def top(m):
    """The top runs over the whole depth: one hollow moulding with the window of the front panel."""
    z0, z1 = lay.CROWN, lay.H
    loops = []
    for q, k in [*geo.edge_arc(14.0, 6)]:
        pts = geo.rrect(2 * (W - q), z1 - z0 - q, (0.6, 30.0 - q * 0.6, 30.0 - q * 0.6, 0.6), 8, 0, (z0 + z1 - q) / 2)
        loops.append(geo.xz(pts, F + k))
    back = []
    for q, k in reversed(geo.edge_arc(8.0, 4)):
        pts = geo.rrect(2 * (W - q), z1 - z0 - q, (0.6, 30.0 - q * 0.6, 30.0 - q * 0.6, 0.6), 8, 0, (z0 + z1 - q) / 2)
        back.append(geo.xz(pts, B - k))
    body = geo.loft("top", [*loops, *back], m["paint"])
    geo.cut(
        body,
        [
            geo.prism(
                "c",
                geo.rrect(2 * W - 8, z1 - z0 + 16, (0.5, 27.0, 27.0, 0.5), 6, 0, (z0 + z1) / 2 - 12),
                "y",
                F + 5,
                B - 5,
                None,
            )
        ],
    )
    x0, x1, a, b = lay.RECESS
    geo.cut(
        body, [geo.prism("c", geo.rrect(x1 - x0, b - a, 5.0, 4, (x0 + x1) / 2, (a + b) / 2), "y", F - 30, F + 30, None)]
    )
    return [body, lip("top_lip", lay.RECESS, 7.5, 2.4, lay.RECESS_Y - F, F + 0.3, m["paint"], r=5.0)]


def plinth(m):
    """The painted foot of the inner cabinet with its castors and levelling feet."""
    z0, z1, w = lay.PLINTH, 156.0, lay.BODY
    y0, y1 = lay.Y0, lay.Y1
    p = m["paint"]
    out = [slab("plinth", -w, w, y0, y0 + 2, z0, z1, p, 0.8, 1), slab("plinth", -w, w, y1 - 2, y1, z0, z1, p, 0.8, 1),
           slab("plinth", -w, -w + 2, y0 + 1, y1 - 1, z0, z1, p, 0.8, 1), slab("plinth", w - 2, w, y0 + 1, y1 - 1, z0, z1, p, 0.8, 1),
           slab("floor_plate", -w + 1, w - 1, y0 + 1, y1 - 1, z0 + 2, z0 + 5, m["zinc"])]  # fmt: skip
    for x in (-229.0, 229.0):
        for y in (y0 + 45, y1 - 45):
            out += castor(m, x, y, z0 + 2)
    for x in (-205.0, 205.0):
        for y in (y0 + 125, y1 - 125):
            out += [
                geo.cylinder("foot", 24, 9, 13, "z", m["rubber"], (x, y), 20, 1.0),
                geo.cylinder("foot", 20, 13, 17, "z", m["steel"], (x, y), 20, 1.0),
                geo.cylinder("foot", 6, 16, z0 + 4, "z", m["steel"], (x, y), 10),
            ]
    return out


def castor(m, x, y, top_z):
    r = 32.0
    out = [
        slab("castor", x - 28, x + 28, y - 28, y + 28, top_z - 3.5, top_z, m["steel"], 0.8, 1),
        geo.cylinder("castor", 22, top_z - 9, top_z - 3, "z", m["steel"], (x, y), 20, 1.0),
    ]
    yc = y + 10.0
    out.append(geo.cylinder("wheel", r, x - 12.5, x + 12.5, "x", m["rubber"], (yc, r), 28, 3.0))
    for s in (-1, 1):
        pts = [(y - 16, top_z - 8), (y + 20, top_z - 8), (yc + 11, r - 6), (yc - 9, r - 8)]
        out.append(geo.prism("fork", pts, "x", x + s * 14.0, x + s * 16.5, m["steel"]))
        out.append(geo.cylinder("axle", 6, *sorted((x + s * 16.0, x + s * 19.5)), "x", m["steel"], (yc, r), 10))
    return out
