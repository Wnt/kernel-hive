"""The Fuel's front, one assembly: red strip, red lower panel and door on a slate frame, light bar, perforated grille; and the CD-ROM drive.

Sizes: fuel.sources.md. The outlines were read from photos straightened with the solved cameras, `f` puts them in the machine's frame.
"""

import math

import geo

from machines.fuel_kit import BACK, D, H, W, at_z, chain, f, front, sheet, skin, smooth, top

try:
    from mathutils import Vector
except ImportError:
    Vector = None

S_RAW = [f(*p) for p in ((26.9, 483.5), (26.9, 478), (26.5, 457), (24.7, 431), (24, 403), (23.6, 367), (24.3, 323), (25.9, 276),
                                (29.2, 221), (33.8, 164), (39.5, 116), (46.2, 74), (49.4, 57))]  # fmt: skip
F_RAW = [f(*p) for p in ((49.9, 50.7), (45.9, 43), (39.5, 39.6), (29.7, 40.5), (3.6, 47.2))]
STRIP, FOOT = smooth(S_RAW), smooth(F_RAW)
ROUND = smooth(S_RAW + F_RAW, 2.4)  # both in one sweep
LEFT = [f(*p) for p in ((3.6, 47.2), (3.1, 67), (2.2, 170), (1.4, 270), (0.6, 400), (1.6, 474), (1.8, 483.5))]
RIGHT = [
    f(*p) for p in ((205.0, 59.5), (205.4, 67), (208.5, 170), (209.6, 270), (210.4, 400), (209.4, 474), (209.2, 483.5))
]
DOOR_L = smooth(
    [f(*p) for p in ((36.4, 483.5), (36.2, 478), (34, 431), (33, 400), (32.6, 364), (33, 345), (33.2, 340))]
)
SPLIT = smooth(
    [f(*p) for p in ((33, 341.6), (56, 339.7), (80, 338.9), (103, 339.3), (125, 341), (165, 346), (211, 355.2))]
)
PANEL_L = smooth([f(*p) for p in ((33.5, 341), (33.5, 337), (34, 323), (36.5, 295), (42.3, 258), (49.2, 227), (53, 211), (59.3, 191), (68, 166), (74.7, 148.7),
                                  (88.5, 119), (91.7, 112), (104.5, 85), (116, 66.5), (129, 55), (142, 48.5), (156.6, 46.9), (174, 51), (194, 59), (205, 63))])  # fmt: skip
ARM_Z = [f(0, z)[1] for z in (452, 369)]
HINGE = (103.5, 33.5)  # x and y of the door's hinge line at height 410; it leans back with the front
LEAN = (0.0, 0.111, 1.0)
OPEN = 8.4  # the frame lies this much behind the door's face
CD = (f(38, 0)[0], f(186, 0)[0], f(0, 426.5)[1], f(0, 468.5)[1])


def below(pts, z):
    return [p for p in pts if p[1] < z]


def above(pts, z):
    return [p for p in pts if p[1] > z]


def crown(x0, x1, n=12):
    return [(x0 + (x1 - x0) * i / n, top(x0 + (x1 - x0) * i / n)) for i in range(n + 1)]


def side(x, z):
    """Rear end of the red walls: the case is 213 wide and 483 high there."""
    if abs(x) > 95:
        edge = abs(at_z(LEFT if x < 0 else RIGHT, z))
        x = math.copysign(95 + (abs(x) - 95) * 11.5 / (edge - 95), x)
    if z > 470:
        z = 470 + (z - 470) * (H - 0.15 - 470) / (top(x) - 470)
    return x, z


def split(x, dz):
    s = sorted(SPLIT)
    for (x0, z0), (x1, z1) in zip(s, s[1:], strict=False):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0) + dz
    return (s[0] if x < s[0][0] else s[-1])[1] + dz


def door_line(gap):
    """Outline of the door, `gap` above the groove."""
    z = [p for p in DOOR_L if split(p[0], gap) + 2 < p[1] < top(p[0]) - 3]
    x0, x1 = at_z(DOOR_L, 345), at_z(RIGHT, 358)
    low = [(x0 + (x1 - x0) * i / 18, split(x0 + (x1 - x0) * i / 18, gap)) for i in range(19)]
    up = [p for p in RIGHT if low[-1][1] + 3 < p[1] < 477]
    xt, xl = at_z(RIGHT, 480), at_z(DOOR_L, 482)
    return chain(low, up, crown(xt, xl), z, r=3.0)


def hinge_y(z):
    return HINGE[1] + LEAN[1] * (z - 410)


def behind(x, z):
    return front(x, z) + OPEN


def ringed(name, stations, mat, x, z, n=24, cap=True):
    """Turned part whose rim follows the frame's surface: (radius, depth behind the surface)."""
    loops = []
    for r, dy in stations:
        ring = [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        loops.append([(a, behind(a, b) + dy, b) for a, b in ring])
    return geo.loft(name, loops, mat, False, cap)


def on_front(m, arts, name, w, h, x0, z1, lift=0.12):
    """Lettering on the curved front; (x0, z1) is its top left corner."""

    def at(u, v):
        x, z = x0 + (u + 0.5) * w, z1 - h + (v + 0.5) * h
        return (x, front(x, z) - lift, z)

    return geo.wrap_decal("d_" + name, at, m["decal"], arts[name][0], max(2, round(w / 10)), max(2, round(h / 6)))


def door(m, arts):
    out = [skin("door", door_line(0.15), front, m["red"], back=lambda x, z: front(x, z) + 7.8, r=1.6)]
    x, z = f(36.88, 373.08)
    out.append(on_front(m, arts, "word", 79.3, 10.03, x, z))
    low = []  # towards the hinges the door's rear lower edge is cut back: it passes over the rising edge of the panel below
    for x, up in ((10, 0.0), (30, 1.5), (70, 6.0), (101, 7.5)):
        y, z = front(x, split(x, 0)) + 2.2, split(x, 0.1)
        low.append([(x, y, z - 6), (x, y + 12, z - 6), (x, y + 12, z + up), (x, y, z + up)])
    geo.cut(out[0], [geo.loft("c", low, None)], m["red"])
    for zc in ARM_Z:
        hy = hinge_y(zc)
        # goose-neck hinge: an arc round the hinge line, stowed in the slot, and its root on the door
        loops = []
        for i in range(11):
            a = math.radians(96 + 10.4 * i)
            c, s = math.cos(a), math.sin(a)
            loops.append(
                [
                    (HINGE[0] + r * c, hy + r * s, zc + q)
                    for r, q in ((7.4, -5.8), (9.6, -5.8), (9.6, 5.8), (7.4, 5.8))
                ]
            )
        root = HINGE[0] - 9.0
        loops.append([(x, front(x, zc) + 7.6, zc + q) for x, q in ((root + 2.2, -5.8), (root, -5.8), (root, 5.8), (root + 2.2, 5.8))])
        out.append(geo.loft("arm", loops, m["red"]))
    return out


def lid_z(x, y):
    """Upper side of the frame at depth y."""
    y0 = behind(x, top(x)) + 2.2
    return top(x) + (H - 0.15 - top(x)) * min(1.0, max(0.0, (y - y0) / (BACK - y0)))


def frame(m, arts):
    """The moulding behind the door: finger scoop, drive opening, buttons, hinge slots."""
    ob = skin("frame", door_line(-0.9), behind, m["red"], side=side, r=2.2)
    x0, x1, z0, z1 = CD[0], CD[1], f(0, 384)[1], CD[3]
    parts = [ob]

    def rect(t):
        k = 1 - math.cos(math.pi / 2 * t)
        a, b, c, d = x0 - 0.4 * k, x1 + 14.0 * k, z0 - 14.6 * k, z1 + 1.6 * k
        return geo.rrect_n(b - a, d - c, 1.5 + 7.5 * k, 3, 5, (a + b) / 2, (c + d) / 2)

    tool = geo.prism("c", rect(1), "y", 0, 80, None)
    # scoop: a sloping cut behind the door's upper edge, dying out to the right both in depth and in width
    st = []
    for i in range(16):
        t = max(0.0, (i - 1) / 14)
        q = 0.02 + 0.98 * (1 + math.cos(math.pi * t)) / 2
        x = f(33.2, 0)[0] if i == 0 else f(50 + 50 * t, 0)[0]
        ya = behind(x, 480)
        yb = ya + 0.6 + q * (44.0 - ya - 0.6)
        zt = lid_z(x, yb)
        st.append(
            (x, ya, zt - 0.1 - 8.9 * q, yb, zt, 0.04 + 0.2 * min(1.0, 3 * q))
        )  # front lower end and rear upper end of the sloping floor
    scoop = geo.loft(
        "c",
        [
            [
                (x, 12, za - (zt - za) * (ya - 12) / (yb - ya) - c),
                (x, yb + 4, zt + 4 * (zt - za) / (yb - ya) - c),
                (x, yb + 4, 499),
                (x, 12, 499),
            ]
            for x, ya, za, yb, zt, c in st
        ],
        None,
    )
    xb, zb = f(49, 357)
    xr, zr = f(74, 357)
    xn, zn = f(87, 356.5)
    round_ = [
        geo.cylinder("c", r, 0, 80, "y", None, (x, z), 28) for x, z, r in ((xb, zb, 10.9), (xr, zr, 4.4), (xn, zn, 1.9))
    ]
    xs = HINGE[0] - 9.5
    slots = [geo.box("c", (13, 60, 13.4), (xs + 2.4, 30, z - 6.7), None, 0) for z in ARM_Z]
    geo.cut(ob, [tool, *round_])
    geo.cut(ob, [scoop])
    rows = []
    for (
        x,
        ya,
        za,
        yb,
        zt,
        c,
    ) in st:  # the floor lies just clear of the cut; its rear end slips under the edge of the moulding
        k = (zt - za) / (yb - ya)
        yf, ye = behind(x, za) + 0.1, yb + c / k + 0.15
        rows.append(
            [
                (x, yf, za + (yf - ya) * k),
                (x, (ya + yb) / 2, (za + zt) / 2),
                (x, yb, zt),
                (x, ye, lid_z(x, ye) + 0.04),
                (x, ye, zt - 1.2),
                (x, yf, za + (yf - ya) * k - 1.2),
            ]
        )
    parts.append(geo.loft("scoop", rows, m["red"]))
    loops = []
    for t in (0, 0.22, 0.44, 0.64, 0.82, 0.94, 1):  # close together at the rim, so that the roll runs into the face without a line
        loops.append([(x, 49.4 + (behind(x, z) + 0.03 - 49.4) * math.sin(math.pi / 2 * t), z) for x, z in rect(t)])
    outer = [
        [
            (x + math.copysign(1.4, x - (x0 + x1) / 2), y + 0.9, z + math.copysign(1.4, z - (z0 + z1) / 2))
            for x, y, z in lp
        ]
        for lp in loops
    ]
    reveal = geo.loft("reveal", [*loops, *outer[::-1]], m["red"], closed=True)
    geo.cut(reveal, [geo.box("c", (13, 60, 13.4), (xs + 2.4, 30, z - 6.7), None, 0) for z in ARM_Z])
    geo.cut(ob, slots)
    parts.append(reveal)
    parts.append(ringed("dish", [(10.95, 0), (10.2, 0.25), (9.2, 1.0), (8.4, 1.7), (8.32, 3.2)], m["red"], xb, zb, 28))
    parts.append(ringed("power", [(8.24, 3.1), (8.2, 0.7), (7.7, 0.2), (6.8, -0.05), (4, 0.05)], m["red"], xb, zb))
    parts.append(ringed("dish", [(4.45, 0), (3.9, 0.35), (3.2, 1.2), (2.85, 1.7), (2.8, 3.0)], m["red"], xr, zr, 28))
    parts.append(ringed("reset", [(2.75, 2.9), (2.7, 1.5), (2.2, 1.2)], m["red"], xr, zr, 16))
    parts.append(ringed("nmi", [(1.95, 0), (1.6, 0.4), (1.5, 1.7)], m["red"], xn, zn, 28))
    tilt = -math.degrees(2 * (zb - 195) / 3750)
    s = math.radians(tilt)
    parts.append(
        geo.decal(
            "d_power",
            7.6,
            7.6,
            (xb, behind(xb, zb) - 0.12, zb),
            (1, 2 * xb / 788, 0),
            (0, -math.sin(s), math.cos(s)),
            m["decal"],
            arts["power"][0],
        )
    )
    for z in ARM_Z:
        parts.append(geo.box("dark", (14.4, 0.6, 15), (xs + 2.4, 49.2, z - 7.5), m["void"], 0))
        near = behind(xs + 9, z + 7) + 1.2  # just under the surface of the frame
        for dx in (-6.5, 6.5):
            parts.append(geo.box("slotw", (0.8, 49.5 - near, 13.6), (xs + 2.4 + dx * 1.05, (49.5 + near) / 2, z - 6.8), m["red"], 0))
        for dz in (-7.4, 6.8):
            parts.append(geo.box("slotw", (13.4, 49.5 - near, 0.7), (xs + 2.4, (49.5 + near) / 2, z + dz), m["red"], 0))
    xl, zl = f(46.5, 471.4)
    parts.append(geo.box("latch", (12, 1.2, 2.0), (xl, behind(xl, zl) + 0.45, zl - 1), m["void"], 0))
    return parts


def strip(m, arts):
    left = [p for p in LEFT if 52 < p[1] < 477]
    xl, xr = at_z(LEFT, 480), at_z(STRIP, 482)
    poly = chain(
        crown(xl, xr, 3),
        [p for p in STRIP if 92 < p[1] < 480],
        [p for i, p in enumerate(ROUND) if p[1] < 90 and (p[1] < 56 and p[0] > -72 or i % 2 == 0)],
        left,
        r=3.0,
        step=10,
    )
    ob = skin("strip", poly, front, m["red"], side=lambda x, z: side(x, z) if x < -95 or z > 470 else (x, z), r=1.7)
    x, z = f(9.24, 73.16)
    return [ob, on_front(m, arts, "sgi", 28.98, 24.3, x, z)]


def lower(m):
    x1 = at_z(RIGHT, 356)
    x0 = at_z(DOOR_L, 345) + 0.4
    head = [(x1 + (x0 - x1) * i / 18, split(x1 + (x0 - x1) * i / 18, -0.15)) for i in range(19)]
    left = [p for p in PANEL_L if p[1] < head[-1][1] - 2 and p[0] < at_z(RIGHT, 62) - 2]
    right = [p for p in RIGHT if 64 < p[1] < head[0][1] - 3]
    return [
        skin(
            "lower",
            chain(head, left, [f(204.8, 62.6)], right, r=3.0),
            front,
            m["red"],
            side=lambda x, z: side(x, z) if x > 95 else (x, z),
            r=1.7,
        )
    ]


def lens(m, arts):
    """Light bar: a clear moulding over the lamp board, unlit. It runs up to the top edge; its left side lies in the flank of the red strip."""
    z0, n = f(0, 343.4)[1], 24
    zs = [z0 + (top(-72) + 0.5 - z0) * i / n for i in range(n + 1)]  # flush with the top edge
    a = [(at_z(STRIP, z) - 0.9, z) for z in zs]
    b = [(at_z(DOOR_L, z) - 0.45, z) for z in zs]
    poly = chain(a[::-1], b, r=1.6)
    ob = skin(
        "lens",
        poly,
        lambda x, z: front(x, z) + 0.7,
        m["lens"],
        back=lambda x, z: front(x, z) + 12,
        r=0.7,
        wall=0,
        seg=2,
    )

    def at(u, v):
        k = (v + 0.5) * n
        i = min(n - 1, int(k))
        t = k - i
        z = zs[i] + (zs[i + 1] - zs[i]) * t - 1.2 * max(0, v + 0.5 - 0.9) * 10
        xa, xb = (p[i][0] + (p[i + 1][0] - p[i][0]) * t for p in (a, b))
        x = xa + 0.3 + (xb - xa - 1.1) * (u + 0.5)
        return (x, front(x, z) + 0.62, z)

    xa, xb = at_z(STRIP, 480) - 0.6, at_z(DOOR_L, 480) + 0.6
    x = (xa + xb) / 2
    y, z = front(x, 480) + 11, top(x)
    plug = geo.prism(
        "lensback", [(y, 464), (BACK, 464), (BACK, H - 0.2), (y, z - 0.1)], "x", xa, xb, m["red"]
    )  # the red moulding goes on behind the bar
    glow = geo.wrap_decal("p_lens", at, m["lensart"], arts["lens"][0], 1, 24)
    glow["control"] = "lamp_power"  # the whole bar is lit
    return [ob, glow, plug]


ARRIS = ((-99.5, -102.0), (94.0, 96.5))  # x of the foot's front corners, low and high
SILL = 6.0  # underside of the slate foot


def foot_y(x):
    """Plan of the slate foot's face: 23 mm behind the foremost point in the middle (side photo), 36 at the corners (two front photos)."""
    return 23 + x * x / 760


def sill_z(x):
    """Upper edge of the foot where the grille ends on it, read from two photos."""
    return 34 + max(0.0, x + 35) ** 2 / 711


def foot_z(x):
    """Upper edge of the foot: the red mouldings' lower edge beside the grille, `sill_z` under it."""
    if x < -62:
        return at_x(FOOT, x) - 0.25
    if x < -55:
        return 34 + (at_x(FOOT, -62) - 34.25) * (-55 - x) / 7
    low = [p for p in PANEL_L if p[0] > f(120, 0)[0]]
    return (
        min(sill_z(x), at_x(low, x) - 0.25)
        if x > low[0][0] and x < 65
        else at_x(low, x) - 0.25
        if x >= 65
        else sill_z(x)
    )


def at_x(pts, x):
    return at_z([(b, a) for a, b in pts], x)


def grille(m, tile):
    """Bright perforated sheet close behind the red; low down it falls back to pass behind the foot's upper edge."""
    z1 = f(0, 344.6)[1]
    gap = 1.5  # the sheet ends inside the walls of the red mouldings
    a = [(at_z(STRIP, z) - gap, z) for z in [z1 + (62 - z1) * i / 18 for i in range(19)]]
    wing = [p for p in PANEL_L if p[0] < f(150, 0)[0] and p[1] > foot_z(p[0]) + 0.5 and p[1] < z1]
    b = [(x + gap, z + (gap if x > 0 else 0)) for x, z in wing]
    x0, x1 = a[-1][0], wing[-1][0] + 3
    low = [(x0 + (x1 - x0) * i / 8, sill_z(x0 + (x1 - x0) * i / 8) - 3) for i in range(9)]

    def y(x, z):
        t = max(0.0, min(1.0, (130 - z) / (130 - sill_z(x))))
        return front(x, z) + 3 + t * t * (foot_y(x) - front(x, z))

    return [sheet("grille", chain(a, low, b[::-1], r=0.5), y, m["mesh"], tile, 16.0)]


def base(m):
    """Slate frame: the ring between the red front and the case, 3 mm lower than both, and the foot under the front."""
    ring = [geo.xz(geo.rrect_n(w, h, r, 3, 4, 0, 241.7), y) for w, h, r, y in
            ((206, 475.2, 2, BACK - 0.3), (206, 475.2, 2, 58.4), (210.8, 476, 2, 58.4), (210.8, 476, 2, 59.5), (199, 468, 2, 59.5), (199, 468, 2, BACK - 0.3))]  # fmt: skip
    out = [geo.loft("ring", ring, m["slate"], closed=True)]
    xs = [-90 + 175 * i / 20 for i in range(21)]
    (la, lb), (ra, rb) = ARRIS

    def loop(t, off=0.0, z=None, wall=0.0):
        """Outline of the foot; t 0 at the bottom, 1 at the top."""
        k = 1 - wall / 105.6
        pts = [(q, foot_y(q)) for q in (la + (lb - la) * t, *xs, ra + (rb - ra) * t)]
        pts = [(-105.6, BACK + 0.2), *pts, (105.6, BACK + 0.2)]
        top_ = [foot_z(-100.5), *[foot_z(q) for q, _ in pts[1:-1]], foot_z(99)]
        return [
            Vector((x * k, y + (off + wall if 0 < i < len(pts) - 1 else 0), top_[i] if z is None else z))
            for i, (x, y) in enumerate(pts)
        ]

    # two pieces that meet at z 19: a straight lower band lies square in the shade map, so no steps show in its shading
    out.append(
        geo.loft(
            "foot", [loop(0, 0, SILL + 1, 2.5), loop(0, 0.6, SILL), loop(0, 0, SILL + 0.7), loop(0.4, z=19)], m["slate"]
        )
    )
    out.append(geo.loft("foot", [loop(0.4, z=19), loop(1), loop(1, wall=2.5), loop(0, 0, SILL + 1, 2.5)], m["slate"]))
    for s in (-1, 1):
        out.append(geo.box("cheek", (1.6, 9, 415), (s * 101.6, 54, 56), m["slate"], 0))
    return out


def blank(m):
    """Cover of the lower 5.25 inch bay, held in the bezel."""
    x0, x1, _, _ = CD
    z0, z1 = f(0, 384.3)[1], f(0, 426.2)[1]
    return [geo.box("blank", (x1 - x0 + 1, 3, z1 - z0), ((x0 + x1) / 2, 50.2, z0), m["blank"], 0.6, 2)]


def cdrom(m, arts):
    """CD-ROM drive front, ivory. It stays in the chassis; only the front is modelled."""
    x0, x1, z0, z1 = CD
    y, xc = 49.7, (x0 + x1) / 2
    body = geo.box("cd", (x1 - x0, 11.6, z1 - z0), (xc, y + 5.8, z0), m["ivory"], 0.7, 2)
    tz0, tz1 = z1 - 21.6, z1 - 4.4
    xv, zv = f(87, 0)[0], z1 - 32
    xj, zj = f(66, 0)[0], z1 - 33
    geo.cut(
        body,
        [
            geo.box("c", (135, 40, tz1 - tz0), (xc, y, tz0), None, 0),
            geo.box("c", (13.5, 6, 4.8), (xv, y, zv - 2.4), None, 0.4, 1),
        ],
        m["shade"],
    )
    out = [body, geo.box("tray", (134.2, 4, tz1 - tz0 - 0.8), (xc, y + 1.9, tz0 + 0.4), m["ivory"], 0.5, 2)]
    wheel = geo.cylinder("wheel", 7, xv - 5.4, xv + 5.4, "x", m["grey"], (y + 6.4, zv), 28)
    out.append(wheel)
    out.append(geo.box("eject", (12, 2.2, 6.2), (f(165, 0)[0], y - 0.2, z1 - 29.8 - 3.1), m["ivory"], 0.5, 2))
    out.append(geo.box("lamp", (3.2, 0.5, 2.2), (f(147.5, 0)[0], y + 0.05, z1 - 29.6 - 1.1), m["void"], 0))
    ring = [
        [(xj + r * math.cos(a), q, zj + r * math.sin(a)) for a in [2 * math.pi * i / 16 for i in range(16)]]
        for r, q in ((3.3, y + 0.2), (3.1, y - 0.5), (2.0, y - 0.5), (1.9, y + 0.5))
    ]
    out.append(geo.loft("jack", ring, m["void"], False, True))
    out.append(
        geo.decal(
            "d_disc",
            10.5,
            10.5 / arts["disc"][1],
            (f(74, 0)[0], y - 0.15, z1 - 12.5),
            (1, 0, 0),
            (0, 0, 1),
            m["decal"],
            arts["disc"][0],
        )
    )
    for ob in out:
        if name := {"tray": "tray_cd", "d_disc": "tray_cd", "eject": "button_cd", "lamp": "lamp_cd"}.get(ob.name.split(".")[0]):
            ob["control"] = name
    out.append(
        geo.decal(
            "d_phones", 4.6, 5.2, (f(74.6, 0)[0], y - 0.05, zj), (1, 0, 0), (0, 0, 1), m["decal"], arts["phones"][0]
        )
    )
    return out


__all__ = ["D", "H", "W"]
