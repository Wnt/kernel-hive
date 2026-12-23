"""Underside of the Dell Dimension XPS T500: the chassis foot, the air grille behind the bezel, the steel floor
with the tower's label. Local frame as in xpst_case.py: the rear is +Y, the removable cover's side -X.

Read off a T700r lying on its side (same case family) with the length of its side cover as the scale, and
checked against two looks under a T500 and Dell's drawing (xpst.sources.md). Seen from below, `t` runs from
0 at the cover's edge of the two windows to 1 at their other edge.
"""

import math

import geo
import ports
from commodore import paint, plate

XC, Y0, Y1 = 3.5, 50.0, 410.0
WX = 52.0  # half width of the windows
ZC = 16.0  # ceiling of the pockets


def tx(t):
    return XC - WX + 2 * WX * t


def half(y):
    """Half width of the foot at depth y: barrel-shaped, widest in the middle."""
    return 88.5 + 13.1 * (1 - (2 * (y - Y0) / (Y1 - Y0) - 1) ** 2)


# (y, t) round each window: the notch in the cover's side of both, the tab with a pad at the rear, the step in front
REAR = [
    (404, 0),
    (342, 0),
    (336, 0.125),
    (313, 0.125),
    (306, 0),
    (264, 0),
    (264, 1),
    (404, 1),
    (404, 0.66),
    (376, 0.56),
    (371, 0.40),
    (404, 0.31),
]
FRONT = [(228, 0), (183, 0), (178, 0.12), (157, 0.12), (152, 0), (88, 0), (88, 0.65), (180, 0.77), (182, 1), (228, 1)]
PADS = ((394, 0.535), (78, 0.545))


def grow(pts, d):
    """The outline moved outwards by d."""
    from machines.xpst_case import inset

    return inset(pts, -d)


def foot(m, arts):
    """Barrel-shaped base: a thin shell, open below, with ribs and two walled windows to the steel floor."""
    mat = m["beige"]

    def plan(d, n=14, r=5):
        ys = [Y0 + d + (Y1 - Y0 - 2 * d) * i / n for i in range(n + 1)]
        p = [(XC + half(y) - d, y) for y in ys] + [(XC - half(y) + d, y) for y in reversed(ys)]
        return ports.rounded(p, r, 1)

    lo = [
        geo.xy(plan(q), z) for q, z in ((0.8, 0), (0, 0.9), (0, 13), (1.2, 16.4), (4.5, 18.4), (9.5, 19.2), (12, 22.5))
    ]
    ob = geo.loft("foot", lo, mat)
    geo.cut(ob, [geo.prism("c", plan(3.0, r=2), "z", -5, ZC, None)], mat)
    wins = [ports.rounded([(tx(t), y) for y, t in w], 5, 2) for w in (REAR, FRONT)]
    geo.cut(ob, [geo.prism("c", grow(w, 0.8), "z", 5, 30, None) for w in wins], mat)
    paint(
        ob,
        m["inner"],
        lambda f: abs(f.normal.z) < 0.3 and f.center.z < ZC and f.normal.dot(f.center - geo.Vector((XC, 230, 0))) < 0,
    )
    geo.shade(ob, math.radians(35))
    out = [ob]
    for w in wins:
        o = grow(w, 2.4)
        rim = geo.loft(
            "rim", [geo.xy(w, 22.4), geo.xy(w, 0.3), geo.xy(o, 0.3), geo.xy(o, ZC + 0.4)], m["inner"], False, False
        )
        geo.shade(rim, math.radians(50))
        out.append(rim)
    for a, b in RIBS:
        out.append(rib(a, b, m["inner"]))
    for y in (382, 317, 262, 228, 194, 135, 76):
        for s, x in ((-1, tx(0) - 2.2), (1, tx(1) + 2.2)):
            out.append(rib((XC + s * (half(y) - 2.5), y), (x, y), m["inner"]))
    for x in (-40, -19, 2, 23, 44):  # the ladder between the windows
        out.append(rib((x, 230), (x, 262), m["inner"], 2.0))
    for y in (397, 281, 169, 60):  # slots for the hooks of the case; the far row is mirrored, no photo shows it
        for x in (-67, 74):
            q = [(x - 2, y - 6.5), (x + 2, y - 6.5), (x + 2, y + 6.5), (x - 2, y + 6.5)]
            out.append(geo.face("slot", geo.xy(q, ZC - 0.12), (0, 0, -1), m["void"]))
    for y, t in PADS:
        out.append(pad(tx(t), y, m["inner"]))  # `beige` would bake the desk's shade into the upright shaft
    out.append(geo.cylinder("hole", 1.9, ZC - 0.2, ZC + 0.1, "z", m["void"], (tx(0.52), 63), 10))
    return out


RIBS = [
    ((tx(0.17), 62), (tx(0.17), 86)),
    ((tx(0.83), 62), (tx(0.83), 86)),
    ((tx(1) + 2, 88), (tx(1) + 2, 181)),
    ((tx(0.7), 140), (tx(1) + 2, 140)),
]
for _s in (-1, 1):  # slanted braces out to the corners
    RIBS += [
        ((XC + _s * 73, 380), (XC + _s * 53, 349)),
        ((XC + _s * 53, 107), (XC + _s * 73, 76)),
        ((XC + _s * 73, 76), (XC + _s * 54, 52)),
    ]


def rib(a, b, mat, w=1.6):
    """Upright wall between two places in the plan, open to the desk; its ends stand inside the walls it meets."""
    d = (geo.Vector(b) - geo.Vector(a)).normalized() * w / 2
    n = (-d.y, d.x)
    p = [(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])]
    bm = geo.bmesh.new()
    lo, hi = [[bm.verts.new((x, y, z)) for x, y in p] for z in (1.2, ZC + 0.2)]
    bm.faces.new(lo)
    for i in (0, 2):
        bm.faces.new((lo[i], lo[i + 1], hi[i + 1], hi[i]))
    ob = geo._link("rib", bm, mat)
    mid = geo.Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
    for f in ob.data.polygons:  # the open box has no inside to tell the normals by
        c = f.center - mid
        if f.normal.z > 0.5 or (abs(f.normal.z) < 0.5 and f.normal.x * c.x + f.normal.y * c.y < 0):
            f.flip()
    return ob


def pad(x, y, mat, n=16):
    """Round pad with a ring let into its face."""

    def ring(q, z):
        return [
            geo.Vector((x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), z))
            for i in range(n)
        ]

    ob = geo.loft(
        "pad",
        [
            ring(8.2, ZC + 0.5),
            ring(8.2, 0.5),
            ring(7.7, 0.0),
            ring(5.8, 0.0),
            ring(5.4, 0.9),
            ring(4.0, 0.9),
            ring(3.6, 0.1),
        ],
        mat,
        False,
        True,
    )
    geo.shade(ob, math.radians(40))
    return ob


def under(m, arts):
    """Steel floor of the chassis with its two pressed beads and the tower's own label, seen through the foot."""
    s = m["steel"]
    out = [geo.box("floor", (163, 352, 1.2), (4, 232, 26.6), s, 0)]
    for x in (-37, 60):
        out.append(geo.prism("press", [(x - 4, 26.7), (x - 2, 25.6), (x + 2, 25.6), (x + 4, 26.7)], "y", 60, 406, s))
    out.append(plate(m, arts, "rating_t", 74, 70, (9, 319, 26.5), (0, -1, 0), (-1, 0, 0)))
    return out


def grille():
    """Slanted air slots across the bottom of the case, between the bezel and the foot."""
    out = []
    for i in range(17):
        a = tx(0.03) + 5.5 * i
        out.append(geo.prism("c", [(a, 37), (a + 2.9, 37), (a + 7.9, 49.5), (a + 5.0, 49.5)], "z", 20, 28.6, None))
    return out


def intakes(yf):
    """Five air openings in the lower edge of the bezel."""
    out = []
    for i in range(5):
        x = -60 + 30 * i
        q = [
            (x - 12.4, 25.5),
            *[(x + 12.4 * k, yf(x + 12.4 * k) + 9.0) for k in (-1, -0.33, 0.33, 1)],
            (x + 12.4, 25.5),
        ]
        out.append(geo.prism("c", ports.rounded(q, 1.5, 1), "z", 20, 31, None))
    return out


__all__ = ["foot", "grille", "intakes", "under"]
