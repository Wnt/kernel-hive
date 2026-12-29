"""Front bezel of the TDZ 2000: the frame, the lower panel with its waist and badge, the foot arch, the raised INTERGRAPH letters.
The door is in tdz2000_door.py, the skirt it ends in is in tdz2000_skirt.py. Tower frame of tdz2000_dim.py."""

import math

import geo

from machines import tdz2000_dim as dim
from machines import tdz2000_marks as marks
from machines import tdz2000_skirt as skirt
from machines.dim8100_live import tag
from machines.dl380g9_kit import rect, sheet
from machines.tdz2000_dim import (
    HALF,
    NOTCH,
    OPEN_X,
    OPEN_Z,
    SEAM,
    arch,
    door_top,
    grid,
    round_in,
    spread,
    swell,
    table,
    waist,
)

R = 7.0  # radius of the outer edges of the frame
FOOT = 20.0  # lower end of the posts, inside the skirt
GAP = 0.9
SLOTS = (
    (97.0, 119.5),
    (124.5, 217.5),
    (222.5, 318.5),
    (323.5, 419.5),
    (424.5, 513.0),
)  # vents in the sides of the frame
LAMPS = ((267.0, "power"), (252.8, "hd"))
SCOOP = 47.0  # half width of the finger recess under the door


def edge(s, inset, n=5):
    """Outer edge of one post from the foot to the notch, `inset` from the outside."""
    r, x = 5.0, HALF - inset
    top = arch(HALF) - inset
    out = [(s * x, FOOT), (s * x, 300.0), (s * x, top - r)]
    out += [
        (s * (x - r + r * math.cos(math.pi / 2 * i / n)), top - r + (r + 1.27) * math.sin(math.pi / 2 * i / n))
        for i in range(1, n + 1)
    ]
    return out + [(s * q, arch(q) - inset) for q in spread(x - r, NOTCH, 4)[1:]]


def wrap(name, pts, mat):
    """Rounded front edge and the way back to the seam, over a line of (inset -> points)."""
    rows = [[(x, y, z) for x, z in pts(q)] for q, y in geo.edge_arc(R, 4)]
    return rows, mat, name


def post(m, s):
    k = m["blue"]
    rows = [[(x, y, z) for x, z in edge(s, q)] for q, y in geo.edge_arc(R, 4)]
    out = [grid("post", rows, k, lambda p: (p.x, -40.0, p.z - 300 if p.z > 538 else 0))]
    side = edge(s, 0.0)
    top = [[(x, R, z) for x, z in side[2:]], [(x, SEAM, z) for x, z in side[2:]]]
    out.append(grid("post_top", top, k, lambda p: (p.x, 0, p.z - 480)))
    holes = [rect(9.0, 18.0, a, b, 1.5, 2) for a, b in SLOTS]
    out.append(sheet("post_side", rect(R, SEAM, FOOT, side[2][1]), holes, s * HALF, s * 89.5, k, "x", rim=False))
    out.append(sheet("vent", rect(8.0, 19.5, 95.0, 515.0), [], s * 90.0, s * 89.0, m["void"], "x", rim=False))
    face = [
        *edge(s, R),
        (s * NOTCH, OPEN_Z),
        (s * OPEN_X, OPEN_Z),
        (s * OPEN_X, FOOT),
    ]
    # seen once the top cover with its middle is off
    out.append(
        sheet(
            "post_end",
            rect(1.5, SEAM - 0.5, OPEN_Z, arch(NOTCH) - 1.6),
            [],
            s * (NOTCH + 0.3),
            s * (NOTCH + 1.0),
            k,
            "x",
            rim=False,
        )
    )
    out.append(sheet("post_face", face if s > 0 else face[::-1], [], 0.0, SEAM - 2, k))
    return out


def band(m):
    """Middle of the frame over the door: it belongs to the top cover and comes off with it."""
    xs = spread(-NOTCH, NOTCH, 14)
    rows = [[(x, y, arch(x) - q) for x in xs] for q, y in geo.edge_arc(R, 4)]
    rows.append([(x, SEAM, arch(x)) for x in xs])
    out = [grid("band", rows, m["blue"], lambda p: (0, -30 if p.y < 4 else 0, 40))]
    low = [(x, door_top(x) + GAP) for x in xs]
    out.append(sheet("band_face", low + [(x, arch(x) - R) for x in xs[::-1]], [], 0.0, 9.0, m["blue"]))
    return out


# --- lower panel ----------------------------------------------------------------------------------------------


def foot(x):
    """Lower edge of the panel: one long arch."""
    return 59.5 + 30.0 * max(0.0, 1 - (x / 95.0) ** 2)


def head(x):
    """Upper edge: under the door line, dipping where the fingers go in."""
    return dim.DOOR_LINE - GAP - 9.0 * max(0.0, 1 - (x / SCOOP) ** 2)


def depth(x, z, w, lo, hi):
    """y of the panel at (x, z); w = its half width there, lo and hi the distances to its lower and upper edge."""
    f = swell(z) + 2.2 * (1 - (x / w) ** 2)
    k = round_in(w - abs(x), 3.5) * (0.35 + 0.65 * round_in(lo, 5.0)) * (0.8 + 0.2 * round_in(hi, 2.0))
    return -f * k


COLS = [1.0, 0.995, 0.985, 0.968, 0.93, 0.8, 0.62, 0.42, 0.2]
COLS = [-c for c in COLS] + [0.0] + COLS[::-1]
ROWS = [0.0, 0.004, 0.012, 0.022, 0.05, 0.1, 0.17, 0.25, 0.34, 0.45, 0.57, 0.7, 0.83, 0.94, 0.985, 0.995, 1.0]


def panel_point(c, t):
    z = 0.0
    x = c * 95.0
    for _ in range(4):  # the width depends on the height and the height on the place across
        z = foot(x) + (head(x) - foot(x)) * t
        x = c * waist(z)
    return x, z


def panel(m):
    rows = []
    for t in ROWS:
        line = [panel_point(c, t) for c in COLS]
        pts = [(x, depth(x, z, waist(z), z - foot(x), head(x) - z), z) for x, z in line]
        a, b = line[0], line[-1]
        rows.append([(a[0], 15.0, a[1]), *pts, (b[0], 15.0, b[1])])
    rows.insert(0, [(p[0], max(p[1], 9.0), p[2]) for p in rows[0]])
    rows.append([(p[0], max(p[1], 4.0), p[2]) for p in rows[-1]])
    out = [grid("lower", rows, m["blue"], lambda p: (p.x * 0.4 if abs(p.x) > 66 else 0, -30.0, 0), angle=40)]
    xs = spread(-70.0, 70.0, 18)
    shelf = [[(x, y, head(x) + up) for x in xs] for y, up in ((3.0, -1.2), (8.4, 0.2))]
    out.append(grid("scoop", shelf, m["blue"], (0, -1, 1)))
    for s in (-1, 1):  # what is seen in the long gap beside the panel
        q = rect(min(s * 60, s * 90), max(s * 60, s * 90), 30, 335)
        out.append(sheet("gap", q, [], 16.0, 17.0, m["void"], rim=False))
    out.append(sheet("sill_back", rect(-90, 90, 300, 322), [], 12.0, 13.0, m["void"], rim=False))
    return out


def lens(m):
    """Raised lid shape in the foot arch, and the hollow behind it."""
    xs = spread(-67.0, 67.0, 16)
    top = [(x, 65.0 + 14.5 * (1 - (x / 67.0) ** 2)) for x in xs]
    low = [(x, 62.0 - 2.5 * (1 - (x / 67.0) ** 2)) for x in xs[::-1]]
    slab = geo.prism("lens", low + top, "y", -16.5, 2.0, m["blue"], 1.8, 2)
    xs = spread(-94.0, 94.0, 16)
    back = [[(x, -19.0, 58.2) for x in xs], [(x, -8.0, 62.0) for x in xs], [(x, 3.0, 74.0) for x in xs]]
    back.append([(x, 9.0, 92.0) for x in xs])
    return [slab, grid("hollow", back, m["blue"], (0, -1, 1))]


def lamps(m):
    """Two lamps, each in a small dark oval: the upper one power, the lower one the disks."""
    out = []
    for z, name in LAMPS:
        y = -swell(z) - 2.2
        ring = [(math.cos(math.pi * i / 10), math.sin(math.pi * i / 10)) for i in range(20)]
        rows = [[(a * c, y + d, z + b * s) for c, s in ring] for a, b, d in ((5.4, 3.0, 1.0), (5.2, 2.8, -0.5), (4.6, 2.3, -0.5), (4.2, 1.9, 0.2), (0.001, 0.001, 0.2))]  # fmt: skip
        out.append(grid("lampseat", rows, m["ring"], (0, -1, 0), True))
        rows = [
            [(2.6 * k * c, y - d, z + 1.6 * k * s) for c, s in ring[::2]]
            for k, d in ((1, -0.4), (0.9, 0.35), (0.5, 0.7), (0.001, 0.8))
        ]
        out += tag(
            f"lamp_{name}", grid("lamp", rows, m["glass_power" if name == "power" else "glass_disk"], (0, -1, 0), True)
        )
    return out


def badge(m, arts):
    """Small oval on the lower panel. The press pictures are too small to read its word, so it carries none."""
    z, y = 289.5, -swell(289.5) - 1.6
    r = arts["swatch"]["ring"]
    out = [dim.oval("badge_ring", 0, z, 20.6, 9.0, y + 0.4, 0.8, m, (*r, *r), 0.0, 0.4, 32)]
    b = arts["swatch"]["badge"]
    return [*out, dim.oval("badge_low", 0, z, 19.4, 7.9, y, 1.5, m, (*b, *b), 0.5, 0.6, 32)]


def letters(m):
    """The strokes of INTERGRAPH stand half a millimetre out of the skirt's slope."""
    wide, x0, z0, k = 1.85, -67.5, 18.6, 135.0 / 1486
    out, h = [], 1.1
    for line in marks.letters():
        p = [geo.Vector((x0 + a * k, z0 + b * k)) for a, b in line]
        left, right = [], []
        for i, q in enumerate(p):
            a = (q - p[i - 1]).normalized() if i else None
            b = (p[i + 1] - q).normalized() if i + 1 < len(p) else None
            a, b = a or b, b or a
            na, nb = geo.Vector((-a.y, a.x)), geo.Vector((-b.y, b.x))
            n = (na + nb).normalized()
            n = n * (wide / 2 / max(n.dot(na), 0.6))
            left.append(q + n)
            right.append(q - n)

        def on(q, up):
            return (q.x, skirt.front_y(q.x, q.y) - up, q.y)

        rows = [
            [on(q, -0.4) for q in left],
            [on(q, h) for q in left],
            [on(q, h) for q in right],
            [on(q, -0.4) for q in right],
        ]
        out.append(grid("letter", rows, m["blue"], (0, -1, 0), angle=20))
        for i in (0, -1):
            cap = [on(left[i], -0.4), on(left[i], h), on(right[i], h), on(right[i], -0.4)]
            far = p[0] - p[1] if i == 0 else p[-1] - p[-2]
            out.append(geo.face("letter", cap, (far.x, 0, far.y), m["blue"]))
    return out


def bezel(m, arts):
    return [
        *post(m, 1), *post(m, -1), *panel(m), *lens(m), *lamps(m), *badge(m, arts), *skirt.front(m), *letters(m)
    ]  # fmt: skip


__all__ = ["band", "bezel", "table"]
