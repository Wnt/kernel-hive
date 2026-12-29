"""Shell of the HP Workstation zx6000 as a deskside tower: the two bent metal sides that are also its feet, the black cover between
them, the cap over the front edge and the box of sheet metal inside. Machine frame: x = 0 in the middle, the user's left at -x, front
edge of the sides at y = F, rear at y = B, desk at z = 0, millimetres. Sources: zx6000.sources.md.
"""

import math

import geo

from machines import dc5800_mark as hp
from machines.dl380g9_kit import block, paint, sheet

F, B = -337.0, 337.0
REAR = B - 10.0  # outside of the rear wall
WALL = 48.7  # inside of the silver sides
OUT = 61.3
# the bent section of the right-hand side, read off HP's straight-on front picture: outside from the top down, then back up inside
OUTER = [(48.9, 487.4), (59.6, 480.4), (60.8, 478.6), (61.3, 476), (61.3, 93), (61.8, 88), (63.4, 83), (66, 78.6), (69.8, 74.8), (74.4, 72), (80, 70), (127, 54),
         (133, 51.6), (138.4, 48.3), (143, 43.6), (146.6, 37.4), (148.4, 30), (148, 22.6), (145.4, 15.6), (141, 9.8), (135.4, 5.2), (129.4, 2.4), (123.6, 1.2)]  # fmt: skip
TIP = [(50, 0.2), (46.6, 1.2), (44.4, 3.6), (43.8, 6.4), (44.8, 9.2), (47, 11.2), (50, 11.9)]
INNER = [
    (124, 13.8),
    (129, 15.4),
    (133, 18.8),
    (135.6, 23.6),
    (136, 29),
    (134, 34.4),
    (131, 38.6),
    (127, 41.2),
    (76, 59),
    (69, 61.8),
    (62.6, 66),
    (57, 71.6),
    (53, 78),
    (50, 85),
    (48.9, 92),
]
SLOTS = [-248 + 80.4 * i for i in range(7)]
NOTCHES = ((-190, -118), (138, 208))
CORNER = 25.0
MARK = (10.0, 299.5, 104.0)  # middle of the pressed mark and the diameter of its disc


def arc_corner(y, z, r, sy, n=10):
    """Cutter outline that rounds the top corner of a side at y (sy: -1 front, +1 rear)."""
    cy, cz = y - sy * r, z - r
    pts = [(cy + sy * r * math.sin(math.pi / 2 * i / n), cz + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    return [(cy, z + 30), *pts, (y + sy * 30, cz), (y + sy * 30, z + 30)]


def section(longest=14.0):
    """The measured section with a point added in the middle of every short, bent step; and where the dark inner face begins."""
    p = OUTER + TIP + INNER
    out, first = [], 0
    for i, b in enumerate(p):
        if i == len(OUTER) + len(TIP) - 1:
            first = len(out)
        out.append(b)
        if not 4 <= i < len(p) - 2:
            continue
        a, c, d = p[i - 1], p[i + 1], p[i + 2]
        if math.dist(b, c) < longest:
            ends = [
                q if math.dist(q, r) < longest else tuple(2 * v - w for v, w in zip(r, t, strict=True))
                for q, r, t in ((a, b, c), (d, c, b))
            ]
            out.append(tuple((9 * (b[k] + c[k]) - ends[0][k] - ends[1][k]) / 16 for k in (0, 1)))
    return out, first


def side(m, s):
    """One side with its foot; s = +1 is the right one. Silver outside and on the edges, dark inside."""
    sec, first = section()
    ob = geo.loft("side", [geo.xz([(s * a, b) for a, b in sec], y) for y in (F, B)], m["silver"])
    ob.data.materials.append(m["black"])
    for i, p in enumerate(ob.data.polygons):
        if first <= i < len(sec):
            p.material_index = 1
    lo, hi = sorted((s * 40, s * 70))
    geo.cut(
        ob,
        [geo.prism("c", arc_corner(y, 487.6, CORNER, q), "x", lo, hi, None) for y, q in ((F, -1), (B, 1))],
        m["silver"],
    )
    for a, b in NOTCHES:
        geo.cut(
            ob,
            [
                geo.prism(
                    "c",
                    [(a, 500), (b, 500), (b - 1, 480), (b - 5, 476.4), (a + 5, 476.4), (a + 1, 480)],
                    "x",
                    lo,
                    hi,
                    None,
                )
            ],
            m["black"],
        )
    cut = []
    for y in SLOTS:  # square towards the front, round towards the rear
        r = 10.6
        end = [
            (y + 29 - r + r * math.cos(t), 30.2 + r * math.sin(t))
            for t in (math.pi * (i / 10 - 0.5) for i in range(11))
        ]
        front = [(y - 27.5, 40.8), (y - 29, 39.3), (y - 29, 21.1), (y - 27.5, 19.6)]
        cut.append(geo.prism("c", [*end, *front], "x", *sorted((s * 128, s * 160)), None))
    geo.cut(ob, cut, m["silver"])
    geo.bevel(ob, 0.9, 2, 50)
    geo.shade(ob, math.radians(32))
    return [ob, *pressed(m, s)]


def pressed(m, s):
    """HP's mark pressed 0.7 mm out of the side: the field round the disc, and the two letters. Upright on either side."""
    k, up, x = m["silver"], 0.7, OUT
    y0, z0, dia = MARK
    u = dia / (2 * hp.DISC[2])

    def at(p):
        return [(y0 + s * (a - hp.DISC[0]) * u, z0 - (b - hp.DISC[1]) * u) for a, b in p][::s]

    def press(pts, a, b, mat):
        return geo.prism("press", pts, "x", *sorted((s * a, s * b)), mat)

    half = hp.HIGH * u / 2
    ob = press(geo.rrect(164, 2 * half, 12, 6, y0 - s * 4, z0), x - 0.3, x + up, k)
    geo.cut(ob, [press(at(hp.disc(64)), x - 2, x + 5, None)], k)
    for band in ([(a, b + {hp.TOP: -9, hp.LOW: 9}.get(b, 0)) for a, b in q] for q in hp.BANDS):
        geo.cut(ob, [press(at(band), x - 2, x + 5, None)], k)
    out = [ob, press(at(hp.H), x - 0.3, x + up, k), press(at(hp.P), x - 0.3, x + up, k)]
    geo.cut(out[-1], [press(at(hp.EYE), x - 2, x + 5, None)], k)
    for p in out:
        geo.bevel(p, 0.5, 1, 40)
    return out


# --- the black cover between the sides ----------------------------------------------------------------------

TOP, DROP = 495.0, 6.6  # height in the middle, and how much lower it is at the sides
SEAM = F + 43.0


def crown(x):
    return DROP * (x / 48.0) ** 2


def strip(name, path, mat, half=48.2, n=16, thick=3.0):
    """A shell bent along `path` [(y, z, ny, nz)] whose outside sinks towards its two edges like the cover's arch."""
    loops = []
    for y, z, ny, nz in path:
        xs = [-half + 2 * half * i / n for i in range(n + 1)]
        top = [(x, y - ny * crown(x), z - nz * crown(x)) for x in xs]
        low = [(x, y - ny * (crown(x) + thick), z - nz * (crown(x) + thick)) for x in reversed(xs)]
        loops.append([geo.Vector(p) for p in top + low])
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(40))
    return ob


def bend(cy, cz, r, a0, a1, n):
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        yield cy + r * math.cos(a), cz + r * math.sin(a), math.cos(a), math.sin(a)


def cover(m):
    """Top cover from the seam to the rear, where it turns down as a band."""
    r = 9.0
    path = [(SEAM + 0.5, TOP, 0, 1), *bend(B - 0.5 - r, TOP - r, r, 90, 0, 6), (B - 0.5, 460.5, 1, 0)]
    ob = strip("cover", path, m["black"])
    # thumb dip in the front edge
    dip = geo.loft(
        "c",
        [
            geo.xy(
                [
                    (q * 21 * math.cos(t), SEAM - 2 + q * 15 * math.sin(t))
                    for t in (math.tau * i / 28 for i in range(28))
                ],
                z,
            )
            for q, z in ((1, TOP + 1), (0.8, TOP - 1.1), (0.5, TOP - 1.9))
        ],
        None,
    )
    geo.cut(ob, [dip], m["black"])
    return [ob]


def cap(m, arts):
    """The moulding over the front edge with HP's badge."""
    r = 27.0
    path = [(SEAM, TOP, 0, 1), *bend(F + 1.5 + r, TOP - r, r, 90, 180, 14)]
    path.append((F + 1.5, 466.4, -1, 0))
    ob = strip("cap", path, m["black"], n=20)
    # badge on the round of the cap, in the middle
    a = math.radians(147)
    cy, cz = F + 1.5 + r, TOP - r
    n = geo.Vector((0, math.cos(a), math.sin(a)))
    c = geo.Vector((0, cy, cz)) + n * (r + 0.2)
    up = geo.Vector((0, math.sin(a), -math.cos(a)))
    plate = geo.prism("badge", geo.rrect(18.6, 13.0, 1.2, 3), "y", -1.0, 1.0, m["steel"])
    geo.bevel(plate, 0.5, 2, 40)
    geo.move(plate, c, (-(180 - 147), 0, 0))
    return [ob, plate, geo.decal("d_badge", 17.6, 12.0, c + n * 1.05, (1, 0, 0), up, m["print"], arts["badge"][0])]


# --- the box inside -----------------------------------------------------------------------------------------

LO, HI = 34.0, 460.0  # bottom and top of the box


def box(m):
    """Sheet metal: right-hand wall, floor and roof; the rear wall is in zx6000_rear, the left is closed by the perforated cover."""
    z = m["galv"]
    y0 = F + 40
    return [
        block("wall", 42.4, 43.6, y0, REAR - 1, LO, HI, z),
        block("floor", -42, 42.4, y0, REAR - 1, LO, LO + 1.2, z),
        block("trim", 42.4, 48, REAR - 8, REAR - 0.6, LO, HI + 6, m["black"]),
        block("trim", -48, -42.6, REAR - 44, REAR - 40, LO, HI + 6, m["dark"]),
        block("roof", -42, 42.4, y0, REAR - 1, HI - 1.2, HI, z),
    ]


def cage(m):
    """The black frames that carry the sides: an upright beside the box, a bar over the foot. Shape seen from the front, places
    along the depth an ESTIMATE."""
    k = m["black"]
    out = []
    for s in (-1, 1):
        for y in (F + 74, 0, B - 62):
            o = [
                (44.2, 13),
                (122, 14.4),
                (131, 22),
                (131, 34),
                (124, 40.6),
                (104, 47.6),
                (76, 57.4),
                (58, 68),
                (52, 78),
                (48.2, 92),
                (44.2, 92),
            ]
            h = [(53, 19), (108, 19), (99, 44.5), (84, 50.5), (53, 50.5)]
            out.append(sheet("frame", [(s * a, b) for a, b in o], [[(s * a, b) for a, b in h]], y, y + 3, k, back=True))
        out.append(block("rail", s * 44, s * 52, F + 74, B - 60, 12.4, 14.6, k))
    # the block under the middle that takes the weight at the front, and the frame at the rear
    out.append(block("foot", -41.5, 17, F + 52, F + 150, 19, LO, k, 1.5, 2))
    a, b = B - 150, REAR + 1  # open channel under the rear, with a bright lip across its floor
    out += [block("chan", s * 30, s * 31.2, a, b, 0.6, LO, k) for s in (-1, 1)]
    out += [
        block("chan", -31, 31, a, b, 0.6, 1.8, k),
        block("chan", -31, 31, a, a + 1.2, 0.6, LO, k),
        block("chan", -46, 46, a, b, LO - 1.6, LO, k),
    ]
    out.append(block("chan", -30, 30, b - 3, b + 0.6, 0.7, 5.4, m["galv"], 0.6, 1))
    return out


def lid(m, arts):
    """The perforated black cover on the left of the box, under the silver side. Seen on the shut machine only from behind."""
    x = -48.0
    # outline seen from above, right to left: (x, y) of its rear edge follows the two steps of the photo
    p = [
        (-42.6, F + 98),
        (x + 0.6, F + 98),
        (x, F + 99),
        (x, REAR + 6),
        (x + 4.4, REAR + 6),
        (x + 4.4, REAR + 1),
        (-42.6, REAR + 1),
    ]
    ob = geo.prism("lid", p, "z", 30.5, 466, m["lid"])
    geo.cut(
        ob,
        [
            geo.prism(
                "c",
                [
                    (REAR - 60, 364),
                    (REAR - 54, 352),
                    (REAR + 20, 352),
                    (REAR + 20, 216),
                    (REAR - 54, 216),
                    (REAR - 60, 204),
                    (REAR - 134, 204),
                    (REAR - 134, 364),
                ],
                "x",
                x - 3,
                x + 3.4,
                None,
            )
        ],
        m["lid"],
    )
    geo.bevel(ob, 0.6, 1, 40)
    grip = paint(block("grip", -46.4, -42.8, REAR - 32, REAR - 3, 236, 328, None, 1.2, 2), m, arts, "grip")
    return [ob, grip]


def far(m):
    """Coarse shell for the distance."""
    keep = (0, 2, 4, 6, 10, 11, 13, 15, 17, 20, 22)
    sec = [OUTER[i] for i in keep] + [(46, 0.2), (46, 11.9)] + [INNER[i] for i in (0, 4, 7, 8, 14)]
    out = [geo.loft("f", [geo.xz([(s * a, b) for a, b in sec], y) for y in (F, B)], m["silver"]) for s in (-1, 1)]
    arch = [(q * 48.6, TOP - crown(q * 48)) for q in (1, 0.5, 0, -0.5, -1)]
    out.append(geo.prism("f", [*arch, (-48.6, 32), (48.6, 32)], "y", F + 2, B - 8, m["black"]))
    return out
