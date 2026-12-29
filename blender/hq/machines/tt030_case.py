"""Case mouldings of the Atari TT030. Local frame: x right, y = depth from the front edge, z = height
above the desk (the feet take 3 mm). Sizes: tt030.sources.md, "Computer".

Three mouldings, as they come apart: the base (tray, rear panel, port panel on the left), the top
cover (skirt, step, side walls and the wide lid, one piece) and the accessory cover (the narrow lid).
"""

import math

import geo
from machines.atarist_case import block, quads, slab, soft

try:
    from mathutils import Vector
except ImportError:
    Vector = None

HW, D, SEAM = 245.5, 282.5, 18.8  # half width and depth of the base, height of the parting line
PW, P0, P1 = 235.4, 9.9, 281.0  # plinth
BW, BT, BF, BZ = 223.2, 219.9, 39.4, (43.8, 84.3)  # upper block: half width below and on top, front, heights
STEP = (219.5, 30.0, 33.3, 49.4)
LIDS = ((-202.0, 65.8), (88.7, 202.4))
LID_Y, LID_Z, DECK = (40.3, 261.7), 92.3, 50.0
GROOVES = [131.8 + 19.05 * i for i in range(7)]
REAR = D
NOTCH = [
    (-231.3, 3.0),
    (231.3, 3.0),
    (231.3, 33.0),
    (206.2, 33.6),
    (205.0, 61.0),
    (-205.0, 61.0),
    (-206.2, 33.6),
    (-231.3, 33.0),
]
PORTS = (62.3, 247.0, 30.3)  # the port panel on the left: y from, y to, top
CART = (89.6, 148.0, 24.6)  # gap for a cartridge in it


def shelf(y):
    """Height of the skirt's upper surface: a slope behind the front edge that rounds off into a level shelf."""
    pts = ((0, 24.6), (30, 33.4), (43, 36.3), (55, 38.2), (70, 39.4), (90, 40.0), (400, 40.0))
    for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
        if y <= b:
            return p + (q - p) * (max(y, 0) - a) / (b - a)
    return 40.0


def skirt(m):
    """The low rim round three sides, a hollow strip drawn along a U."""
    r, st = 3.2, []
    for y in (279.8, 250, 200, 150, 120, 90, 80, 70, 62, 55, 49, 43, 36, 30, 20, 10, r):
        st.append(((-HW, y), (-1, 0), (-STEP[0] + 0.5, max(34.5, 34.5 + (y - 43) * 1.036))))
    for a in (30, 60):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        st.append(((-HW + r - r * c, r - r * s), (-c, -s), (-STEP[0] + 0.5 + a / 60, 34.5)))
    st += [((x, 0), (0, -1), (x * 0.888, 34.5)) for x in (-HW + r, -160, -80, 0)]
    st += [((-a[0], a[1]), (-b[0], b[1]), (-c[0], c[1])) for a, b, c in st[-2::-1]]
    loops = []
    for (ox, oy), (nx, ny), (ix, iy) in st:
        at = lambda d, f, ox=ox, oy=oy, nx=nx, ny=ny: Vector(  # noqa: E731
            (ox - nx * d, oy - ny * d, f(oy - ny * d) if callable(f) else f)
        )
        lp = [
            at(0, SEAM + 0.45),
            at(0, lambda y: shelf(y) - 3.4),
            at(0.45, lambda y: shelf(y) - 1.7),
            at(1.7, lambda y: shelf(y) - 0.45),
            at(3.4, shelf),
        ]
        far = [Vector((ix, iy, shelf(iy))), Vector((ix, iy, shelf(iy) - 2.4))]
        lp += [
            (lp[-1] + far[0]) / 2,
            *far,
            at(3.2, lambda y: shelf(y) - 3.4),
            at(2.4, lambda y: shelf(y) - 5),
            at(2.4, SEAM + 0.45),
        ]
        lp[5].z = shelf(lp[5].y)
        loops.append(lp)
    ob = geo.loft("skirt", loops, m["case"])
    tilt = (33.4 - 24.6) / 30
    slope = lambda y, d: 24.6 + y * tilt + d  # noqa: E731
    # the long shallow recess on the front slope, inside a pad that stands out by a hair
    plan = lambda hw, y0, y1, d: [(x, y, slope(y, d)) for x, y in ((-hw, y0), (hw, y0), (hw, y1), (-hw, y1))]  # noqa: E731
    pad = geo.hull("pad", plan(212.6, 7.6, 29.9, -1), plan(212, 8.2, 29.9, 0.35), m["case"])
    for q in (ob, pad):
        geo.cut(q, [geo.hull("k", plan(203, 12.4, 25.2, -1.2), plan(204.6, 11.2, 26.0, 1.4), None)])
    mid, wide = (PORTS[0] + PORTS[1]) / 2, PORTS[1] - PORTS[0] + 0.7
    geo.cut(ob, [geo.prism("k", geo.rrect(wide, 40, 4.3, 4, mid, PORTS[2] + 0.35 - 20), "x", -250, -242, None)])
    return [ob, pad]


def wall(m, s):
    """One side of the upper block: outer wall, rounded top edge, inner wall and the floor of the gap by the lid. s = -1 left, 1 right."""
    prof = [
        (BW, BZ[0]),
        (BT, 82.2),
        (BT - 0.7, 83.7),
        (BT - 2.2, 84.3),
        (207.4, 84.3),
        (206.6, 83.5),
        (206.2, DECK),
        (199, DECK),
        (199, 48.4),
        (208, 48.4),
        (208.8, 81.9),
        (217.6, 81.9),
        (BW - 2.4, 45),
        (221.2, BZ[0] - 0.1),
    ]
    loops = [
        [
            Vector(
                (
                    s * (x if d == 0 else x - (0.7 if x > 215 else -0.2 if 206 < x < 209 else 0)),
                    y,
                    z - (d if z > 82 else 0),
                )
            )
            for x, z in prof
        ]
        for y, d in ((BF, 0.7), (BF + 0.7, 0), (280.2, 0))
    ]
    out = [geo.loft("wall", loops, m["case"])]
    end = [
        (BW - 0.7, BZ[0]),
        (BT - 0.7, 82),
        (BT - 1.4, 83.2),
        (BT - 2.4, 83.6),
        (207.5, 83.6),
        (206.8, 83.1),
        (206.4, DECK),
        (206.4, BZ[0]),
    ]
    out.append(geo.prism("wallend", [(s * x, z) for x, z in end], "y", BF - 0.02, BF + 2, m["case"]))
    # fine ribs stand in the shadow gap between block and shelf
    n, y0, y1, line = 85, 40.0, 281.6, []
    st = (y1 - y0) / n
    for i in range(n):
        for a, d in ((0.0, 0.0), (0.56, 0.0), (0.62, 0.55), (0.94, 0.55)):
            line.append((s * (221.0 - d), y0 + (i + a) * st))
    rib = geo.loft(
        "ribs",
        [[Vector((x, y, shelf(y) - 1.5)) for x, y in line], [Vector((x, y, 44.6)) for x, y in line]],
        m["case"],
        False,
        False,
    )
    inside = [
        p for p in rib.data.polygons if len(p.vertices) == 4 and p.area > 200
    ]  # the face that would close the loop
    if inside:
        bm = geo.bmesh.new()
        bm.from_mesh(rib.data)
        bm.faces.ensure_lookup_table()
        geo.bmesh.ops.delete(bm, geom=[bm.faces[p.index] for p in inside], context="FACES")
        bm.to_mesh(rib.data)
        bm.free()
    if sum(p.normal.x * p.area for p in rib.data.polygons) * s < 0:
        rib.data.flip_normals()
    geo.shade(rib, math.radians(20))
    return [*out, rib]


def lid_shell(name, x0, x1, m, thick=2.6):
    """A lid: rounded outside, hollow inside, open below, with seven grooves across."""
    w, h, cx, cy = x1 - x0, LID_Y[1] - LID_Y[0], (x0 + x1) / 2, sum(LID_Y) / 2
    lp = lambda d, z, r: geo.xy(geo.rrect(w - 2 * d, h - 2 * d, max(0.3, r - d), 4, cx, cy), z)  # noqa: E731
    z0 = DECK + 0.4
    loops = [lp(thick, 87.6, 3), lp(thick, z0, 3), lp(0, z0, 3)] + [
        lp(d, LID_Z - 2.6 + 2.6 * math.sin(a), 3)
        for d, a in ((2.6 * (1 - math.cos(t)), t) for t in (0, 0.52, 1.05, math.pi / 2))
    ]
    ob = geo.loft(name, loops, m["case"])
    ks = [
        geo.prism(
            "k",
            [
                (y - 2.35, 95),
                (y - 2.35, 90.2),
                (y - 1.6, 89.3),
                (y - 0.5, 89.0),
                (y + 0.5, 89.0),
                (y + 1.6, 89.3),
                (y + 2.35, 90.2),
                (y + 2.35, 95),
            ],
            "x",
            x0 - 5,
            x1 + 5,
            None,
        )
        for y in GROOVES
    ]
    geo.cut(ob, ks)
    return ob


def slant(x, w, z0=61.0, z1=66.2, dx=5.0, d=0.0):
    """The leaning slit of a lamp, counter-clockwise (x, z)."""
    return [(x - d, z0 - d), (x + w + d * 0.4, z0 - d), (x + w + dx + d, z1 + d), (x + dx - d * 0.4, z1 + d)]


LAMPS = {"power": (-194.5, 2.4), "fd0": (-26.0, 2.4), "hd": (106.4, 2.4)}
BADGE = [(-182.5, 60.3), (-91.6, 60.3), (-85.6, 66.9), (-176.5, 66.9)]
EJECT = [(31.2, 61.2), (45.2, 61.2), (50.2, 66.1), (36.0, 66.1)]


def bezel_line(d=0.0, r=1.6):
    """Cross-shaped outline of the drive's opening in the lid, d mm inside it."""
    x0, x1, a, b = -42.0 + d, 55.2 - d, -14.4 + d, 26.8 - d
    z0, z1, c, e = 59.5 + d, 83.5 - d, 69.0 + d, 79.0 - d
    pts = [(a, z0), (b, z0), (b, c), (x1, c), (x1, e), (b, e), (b, z1), (a, z1), (a, e), (x0, e), (x0, c), (a, c)]
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        u, v = Vector(pts[i - 1]) - Vector(p), Vector(pts[(i + 1) % n]) - Vector(p)
        turn = (Vector(p) - Vector(pts[i - 1])).cross(v)
        rr = max(0.3, r - d) if turn > 0 else r + d
        u, v = u.normalized() * rr, v.normalized() * rr
        c0 = Vector(p) + u + v
        for k in range(4):
            t = math.pi / 2 * k / 3
            q = c0 - v * math.cos(t) - u * math.sin(t)
            out.append((q.x, q.y))
    return out


def front_hole(pts, deep=6.0):
    return geo.prism("k", pts, "y", LID_Y[0] - 4, LID_Y[0] + deep, None)


def lid(m):
    """The wide lid, part of the top cover."""
    ob = lid_shell("lid", *LIDS[0], m)
    ks = [front_hole(slant(*LAMPS[k], d=0.25)) for k in ("power", "fd0")]
    geo.cut(
        ob,
        [
            *ks,
            front_hole(bezel_line()),
            front_hole(
                [
                    (x + dx, z + dz)
                    for (x, z), (dx, dz) in zip(
                        EJECT, ((-0.5, -0.35), (0.3, -0.35), (0.5, 0.35), (-0.3, 0.35)), strict=True
                    )
                ]
            ),
        ],
    )
    geo.cut(ob, [geo.prism("k", BADGE, "y", LID_Y[0] - 4, LID_Y[0] + 0.5, None)])
    return ob


def top(m):
    """Everything of the top cover but its rear wall."""
    c = m["case"]
    w, y, z0, z1 = STEP
    step = [
        (-w, z0 - 1.0),
        (w, z0 - 1.0),
        (w, z1 - 1.6),
        (w - 0.5, z1 - 0.5),
        (w - 1.6, z1),
        (-w + 1.6, z1),
        (-w + 0.5, z1 - 0.5),
        (-w, z1 - 1.6),
    ]
    inset = lambda d: [(x - math.copysign(d, x), z - (d if z > 40 else 0)) for x, z in step]  # noqa: E731
    inner = [(x - math.copysign(2.4, x), z - (2.2 if z > 40 else 0)) for x, z in step]
    out = [
        *skirt(m),
        geo.loft(
            "step",
            [geo.xz(inner, 60), geo.xz(inner, y + 2.4)][:0]
            + [geo.xz(inset(1.2), y), geo.xz(inset(0.35), y + 0.35), geo.xz(step, y + 1.2), geo.xz(step, 42)],
            c,
            True,
            False,
        ),
    ]
    shelf_at = lambda a, b, p, q: block("ledge", a, b, p, q, DECK - 1.6, DECK - 0.02, c)  # noqa: E731
    # top of the step runs on below the fronts of the lids; the wide lid is open below, the narrow one covers the disk bay
    out += [
        shelf_at(-w + 1, w - 1, 41, 44),
        shelf_at(-200, -198.8, 44, 262),
        shelf_at(62, 92, 44, 262),
        shelf_at(198.8, 200, 44, 262),
        shelf_at(-207, 207, 258, 262),
    ]
    for s in (-1, 1):
        out += wall(m, s)
    bar = [
        (69.6, DECK),
        (83.4, DECK),
        (83.4, 82.7),
        (82.9, 83.8),
        (81.8, 84.3),
        (71.2, 84.3),
        (70.1, 83.8),
        (69.6, 82.7),
    ]
    small = [(x + (0.7 if x < 76 else -0.7), z - (0.7 if z > 60 else 0)) for x, z in bar]
    out.append(geo.loft("bar", [geo.xz(small, BF), geo.xz(bar, BF + 0.7), geo.xz(bar, 264)], c))
    out.append(block("backrail", -207.6, 207.6, 262.9, 280.4, 81.9, 84.28, c))
    out.append(block("backwall", -207.6, 207.6, 262.9, 265.0, 48.4, 83, c))
    out.append(lid(m))
    return out


def rear_top(m):
    """Rear wall of the top cover: the stepped outline of the whole case less the notch the base's rear panel fills."""
    side = [
        (-HW, 36.6),
        (-HW + 0.45, 38.3),
        (-HW + 1.7, 39.55),
        (-HW + 3.4, 40),
        (-221, 40.6),
        (-221, 43.7),
        (-BW, BZ[0]),
        (-BT, 82.2),
        (-BT + 0.7, 83.7),
        (-BT + 2.2, 84.3),
    ]
    k = [(x + (0.35 if x > 0 else -0.35), z + (0.35 if z > 5 else 0)) for x, z in NOTCH]
    pts = [
        (-HW, SEAM + 0.45),
        *side,
        *[(-x, z) for x, z in side[::-1]],
        (HW, SEAM + 0.45),
        (k[1][0], SEAM + 0.45),
        *k[2:],
        (k[0][0], SEAM + 0.45),
    ]
    return geo.prism("rearwall", pts[::-1], "y", 279.9, D, m["case"])


def base(m):
    """The tray: plinth, outer rim and floor; hollow above."""
    x = lambda q: 2 * (HW - q)  # noqa: E731

    def ring(d, dr, z, r):
        """Outline d mm inside at the sides and the front, dr at the rear."""
        return geo.xy(geo.rrect(x(d), D - d - dr, (r, 1.2, 1.2, r), 3, 0, (D - d - dr) / 2 + d), z)

    inner = [ring(13, 4, 5.6, 2), ring(12.4, 3.6, 11.6, 2), ring(2.6, 2.6, 12.4, 2)]
    outer = [
        ring(2.6, 2.6, SEAM - 0.3, 2),
        ring(0.5, 0.4, SEAM - 0.3, 3),
        ring(0, 0, SEAM - 0.8, 3.2),
        ring(0, 0, 12.4, 3.2),
        ring(0.8, 0.3, 10.8, 3),
        ring(2.4, 0.6, 9.8, 3),
    ]
    foot = [ring(HW - PW, 0.7, 9.5, 2), ring(HW - PW, 0.7, 4.0, 2), ring(HW - PW + 1.0, 1.7, 3.0, 2)]
    ob = geo.loft("tray", [*inner, *outer, *foot], m["base"])
    ks = [slab(PW - 1.0, PW + 6, 60.5 + 3.92 * i, 62.5 + 3.92 * i, 7.0, 9.0) for i in range(33)]
    geo.cut(ob, ks, m["void"])
    geo.cut(ob, [slab(-231.7, 231.7, 277, 290, 5.6, 30)])  # the rear panel stands here
    geo.cut(ob, [slab(-250, -PW - 0.5 + 12, CART[0], CART[1], -5, 12.0)])
    geo.cut(ob, [slab(-250, -242.2, PORTS[0] - 0.3, PORTS[1] + 0.3, 0, 25)])
    geo.cut(ob, [geo.box("k", (7.6, 7.6, 9), (a, y, -4.0), None, 0) for a, y in SCREWS])
    # in the opening for a cartridge one sees the edge of the floor set back
    return ob


SCREWS = (
    (-65.5, 242),
    (75.4, 211),
    (223.7, 169.6),
    (-200.3, 152),
    (228.5, 38),
    (149, 40.6),
    (91, 27.3),
    (-68.9, 26.7),
    (-228.5, 38),
)  # under the case; the one at x = 149 holds the narrow lid, a tenth is under the label
FEET = ((212, 265), (-213, 265), (213, 24), (-213, 24))


def rear_panel(m):
    """The base's own rear wall, with every opening for what looks out of it."""
    ob = geo.prism("rearpanel", NOTCH, "y", 280.1, D - 0.05, m["base"])
    ks = [
        geo.prism("k", geo.rrect(b - a, 14.8, 0.8, 2, (a + b) / 2, 19.6), "y", 270, 290, None)
        for a, b in PLATES.values()
    ]
    ks += [
        geo.prism("k", [(VME[0], VME[2]), (VME[1], VME[2]), (VME[1], VME[3]), (VME[0], VME[3])], "y", 270, 290, None)
    ]
    ks += [geo.cylinder("k", 10.3, 270, 290, "y", None, (101, 24.5), 28)]
    ks += [geo.cylinder("k", 5.4, 270, 290, "y", None, (x, 19.7), 20) for x in (-197, -211)]
    ks += [geo.prism("k", geo.rrect(31.8, 22.8, 2.6, 3, -98, 41.2), "y", 270, 290, None)]
    geo.cut(ob, ks)
    geo.cut(ob, fan_slots(16.4, 60.9, 0))
    return ob


PLATES = {
    "scsi": (175.6, 227.4),
    "acsi": (41.0, 87.2),
    "printer": (-18.2, 36.6),
    "monitor": (-54.4, -21.6),
    "modem2": (-90.6, -58.4),
    "modem1": (-126.8, -94.6),
}
VME = (-51.6, 77.2, 30.1, 51.0)
SWITCH = (-111.6, -82.8, 60.5, 68.4)
FAN = {
    0: (-129.9, -187.5, 14.2),
    1: (-129.9, -187.5, 14.4),
    2: (-130.8, -186.6, 16.0),
    3: (-132.0, -185.2, 19.6),
    4: (-134.0, -183.0, 0),
    5: (-136.6, -180.0, 0),
    6: (-141.2, -175.6, 0),
    7: (-148.6, -168.4, 0),
}


def fan_slots(z0, z1, shut):
    """Slots of the round fan grille: fifteen rows 3.94 mm apart; the hub leaves the middle of the inner rows closed."""
    out = []
    for i in range(-7, 8):
        z = 43.9 + 3.94 * i
        if not z0 - 1 <= z <= z1 or (i == 7) != bool(shut):
            continue
        a, b, w = FAN[abs(i)]
        spans = [(a, a - w), (b + w, b)] if w else [(a, b)]
        out += [slab(q, p, 270, 290, z - 0.75, z + 0.75) for p, q in spans]
    return out


def rear_cuts(ob):
    """Openings of the top cover's rear wall: mains switch and the upper rows of the grille."""
    geo.cut(
        ob,
        [
            geo.prism(
                "k",
                geo.rrect(
                    SWITCH[1] - SWITCH[0],
                    SWITCH[3] - SWITCH[2],
                    0.5,
                    1,
                    (SWITCH[0] + SWITCH[1]) / 2,
                    (SWITCH[2] + SWITCH[3]) / 2,
                ),
                "y",
                270,
                290,
                None,
            ),
            *fan_slots(61.0, 72, 0),
        ],
    )
    return ob


def port_panel(m):
    """The base's wall on the left with its connectors; below, it closes the plinth down to the desk."""
    y0, y1, top = PORTS
    pts = [(y0, 3), (y1, 3), *geo.rrect(y1 - y0, top - 3, 4.0, 4, (y0 + y1) / 2, (top + 3) / 2)[5:15]]
    ob = geo.prism("portpanel", pts, "x", -HW + 0.25, -HW + 2.4, m["base"])
    ks = [
        geo.box("k", (20, 7.2, 7.2), (-HW, 226.6, 13.1), None, 0),
        geo.box("k", (20, 15.8, 16), (-HW, 74.8, 11.5), None, 0),
    ]
    ks += [
        geo.cylinder("k", r, -HW - 10, -HW + 10, "x", None, (y, z), 24)
        for y, z, r in ((211.6, 17.7, 6.7), (191.9, 21.1, 8.7), (170.9, 21.1, 8.7))
    ]
    ks.append(slab(-HW - 10, -HW + 10, CART[0], CART[1], -2, CART[2]))
    geo.cut(ob, ks)
    sole = block("sole", -HW + 1, -PW + 1, y0 + 0.2, y1 - 0.2, 3.02, 5.4, m["base"])
    ends = [
        block("sole", -HW + 1, -PW + 1, a, b, 3.02, 11.5, m["base"])
        for a, b in ((y0 + 0.2, y0 + 2.2), (y1 - 2.2, y1 - 0.2), (CART[0] - 2.2, CART[0]), (CART[1], CART[1] + 2.2))
    ]
    geo.cut(sole, [slab(-260, -200, CART[0], CART[1], -5, 20)])
    return [ob, sole, *ends]


def feet(m):
    out = []
    for x, y in FEET:
        ring = lambda q, z, x=x, y=y: [  # noqa: E731
            Vector((x + q * math.cos(i * math.tau / 24), y + q * math.sin(i * math.tau / 24), z)) for i in range(24)
        ]
        out.append(
            geo.loft("foot", [ring(6.9, 3.2), ring(6.9, 1.0), ring(6.3, 0.3), ring(5.2, 0)], m["rubber"], False, True)
        )
    return out


def seam(m):
    """What is dark in the joint between base and top cover."""
    lp = lambda d, z: geo.xy(geo.rrect(2 * (HW - d), D - 2 * d, 2.5, 3, 0, D / 2), z)  # noqa: E731
    ob = geo.loft("fill_seam", [lp(1.0, SEAM - 1.2), lp(1.0, SEAM + 1.2)], m["void"], False, False)
    geo.cut(ob, [slab(-260, -240, PORTS[0], PORTS[1], 0, 40)])
    return ob


def far(m):
    """The computer for the far version: outside only."""
    c, b = m["case"], m["base"]
    plan = lambda d, f: [  # noqa: E731
        Vector((x, y, f(y) if callable(f) else f))
        for x, y in (
            (-HW + d, d),
            (HW - d, d),
            (HW - d, 45),
            (HW - d, 90),
            (HW - d, D),
            (-HW + d, D),
            (-HW + d, 90),
            (-HW + d, 45),
        )
    ]
    out = [
        geo.loft(
            "f", [plan(10, 1), plan(10, 9.5), plan(0, 10.5), plan(0, lambda y: shelf(y) - 2.5), plan(2.5, shelf)], c
        )
    ]
    out.append(
        geo.loft(
            "f", [geo.xz([(-219.5, 20), (219.5, 20), (219.5, z), (-219.5, z)], y) for y, z in ((30, 49), (40, 49.4))], c
        )
    )
    for x0, x1, x2, x3 in ((-BW, -206.4, -BT, -206.8), (206.4, BW, 206.8, BT), (69.6, 83.4, 69.6, 83.4)):
        out.append(
            geo.hull(
                "f",
                [(x0, BF, 42), (x1, BF, 42), (x1, 264, 42), (x0, 264, 42)],
                [(x2, BF, 84.3), (x3, BF, 84.3), (x3, 264, 84.3), (x2, 264, 84.3)],
                c,
            )
        )
    out.append(
        geo.hull(
            "f",
            [(-BW, 263, 38), (BW, 263, 38), (BW, D, 38), (-BW, D, 38)],
            [(-BT, 263, 84.3), (BT, 263, 84.3), (BT, D, 84.3), (-BT, D, 84.3)],
            c,
        )
    )
    out.append(
        geo.face("f", [(-207, 40, DECK), (207, 40, DECK), (207, 263, DECK), (-207, 263, DECK)], (0, 0, 1), m["seam"])
    )
    for x0, x1 in LIDS:
        y0, y1 = LID_Y
        out.append(
            geo.loft(
                "f",
                [
                    [
                        Vector((x, y, z))
                        for x, y in ((x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d))
                    ]
                    for z, d in ((49, 0), (90.6, 0), (92.3, 1.7))
                ],
                c,
            )
        )
    del b
    return out


__all__ = ["block", "quads", "soft"]
