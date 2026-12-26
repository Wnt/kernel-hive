"""Gateway 2000 Vivitron 1572 (made by Sony as CPD-15F13), 15 in Trinitron display. Local frame: x 0 in the middle, y 0 the
foremost point of the front, z 0 the desk. `Z(d)` turns a depth below the upper edge of the glass, which is how the
photographs were measured, into a height. The front is bowed sideways like the glass. Sources: gateway.sources.md.
"""

import math

import geo
import ports
from commodore import paint, plate

from machines.gateway_live import lens, mark

# --- the picture tube, everything in one place ---------------------------------------------------------------
GLASS = (284.6, 213.4)  # visible outline, square corners
RADIUS = 1200.0  # of the glass, sideways
VERT = 0.0  # a Trinitron: straight up and down
APEX = 8.0  # depth of the middle of the glass behind the front
PICTURE = (270.0, 206.0)  # lit area: width as in V 12m35s, height from its lower border (3 to 4 mm) taken on both sides
CORNER = 0.6  # the lit picture in V 12m35s has square corners
GLASS_MID = 106.5  # its middle, below the upper edge of the glass
# ------------------------------------------------------------------------------------------------------------

W, H, D = 368.0, 373.0, 384.5
BACK = 88.0  # rear of the front moulding
TOPD, LOWD, SIDED = -41.0, 281.0, 268.0  # top, bottom in the middle, bottom at the sides
CUTX = 12.35  # pitch of the slot columns


def Z(d):
    return 332.0 - d


def bow(x):
    return x * x / (2 * RADIUS)


def plan(inset=0.0, back=BACK):
    """Front moulding from above, counter-clockwise from the right rear; `inset` shrinks front and sides."""
    pts = [(182.5 - inset, back), (184 - inset, 70), (181 - inset, 36)]
    r, cx = 25.0, 155.5
    cy = bow(cx) + r
    for i in range(7):
        a = math.radians(4 - 90 * i / 6)
        pts.append((cx + (r - inset) * math.cos(a), cy + (r - inset) * math.sin(a)))
    pts += [(x, bow(x) + inset) for x in (132, 110, 88, 66, 44, 22)]
    return [*pts, (0, inset), *((-x, y) for x, y in reversed(pts))]


def lines(m, name, pts, w=0.7, lift=0.1, mat="dark"):
    """Fine joint line on the bowed front, through (x, d) points."""
    p = []
    for (x0, d0), (x1, d1) in zip(pts, pts[1:], strict=False):
        # bend where the facets of the front do (see plan), or the line would sink between them
        folds = sorted((q for q in range(-132, 133, 22) if min(x0, x1) < q < max(x0, x1)), reverse=x1 < x0)
        p += [(x0, d0), *((q, d0 + (d1 - d0) * (q - x0) / (x1 - x0)) for q in folds)]
    p.append(pts[-1])
    rows = []
    for i, (x, d) in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, len(p) - 1)]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        nx, nd = -(b[1] - a[1]) / n * w / 2, (b[0] - a[0]) / n * w / 2
        rows.append(
            [
                geo.Vector((x + s * nx, bow(x + s * nx) - k, Z(d + s * nd)))
                for s, k in ((-1, -0.6), (-1, lift), (1, lift), (1, -0.6))
            ]
        )
    return geo.loft(name, rows, m[mat], True, True)


def on(m, arts, name, w, x, d, lift=0.12, nu=6):
    """A print of width w on the bowed front, its middle at (x, d)."""
    rect, asp = arts[name]

    def at(u, v):
        q = x + u * w
        return geo.Vector((q, bow(q) - lift, Z(d) + v * w / asp))

    return geo.wrap_decal("d_" + name, at, m["decal"], rect, nu, 1)


# --- control door: it hangs on its lower edge and folds down to the front ------------------------------------
DOOR = (-131.8, 71.8, 254.7)  # its opening: left, right, upper edge as a depth; below it is open
THICK = 2.6
HINGE = (10.0, Z(281))  # y and z: behind the bowed door everywhere, so that nothing of it turns into the display
KEYX = (-83.5, -65.1, -46.7, -27.8, -8.7, 10.7, 30.1, 50.1)
KEYD, LEAN, FLOOR = 265.9, math.tan(math.radians(17)), 6.2  # middle of the keys, how they lean, depth of their panel


def behind(x0, x1, y0, y1, d0, d1):
    """Cutter with the bow of the front: between depths y0 and y1 behind it, from d0 down to d1."""
    xs = [x0, *(q for q in range(-132, 133, 22) if x0 < q < x1), x1]
    pts = [(x, bow(x) + y0) for x in xs] + [(x, bow(x) + y1) for x in reversed(xs)]
    return geo.prism("s", pts, "z", Z(d1), Z(d0), None)


def facet(x):
    """Like bow, on the flat facets that `plan` and `behind` really have."""
    a = 22 * math.floor(x / 22)
    return bow(a) + (bow(a + 22) - bow(a)) * (x - a) / 22


def pill(x, grow=0.0, part=0):
    """Outline of a leaning key as (x, z): the whole (0), its upper half (1) or its lower one (-1)."""
    r, v = 3.5 + grow, 5.3
    arc = [(r * math.cos(math.pi * i / 6), v + r * math.sin(math.pi * i / 6)) for i in range(7)]
    if part:
        g = 0.12 - grow
        pts = [(p, part * q) for p, q in [(r, g), *arc, (-r, g)]]
    else:
        pts = arc + [(-p, -q) for p, q in arc]
    return [(x + p + q * LEAN, Z(KEYD) + q) for p, q in pts]


def door(m, ob):
    """Saw the control door out of the front `ob` and make what is behind it: [body parts], [door parts]."""
    x0, x1, d = DOOR
    _, lid = geo.part(ob, behind(x0 + 0.1, x1 - 0.1, -20, THICK, d + 0.1, 290))
    lid.name = "mlid"
    geo.cut(ob, [behind(x0, x1, -20, THICK + 0.1, d, 290)], m["monin"])
    geo.cut(ob, [behind(-124.5, 62.5, -20, FLOOR, 255.2, 279.2)], m["monin"])
    wells = [((-110, -96), (254.9, 260.2)), ((-130.6, -126), (268, 276.5)), ((64, 71.4), (255.2, 290))]
    geo.cut(
        ob,
        [geo.box("s", (b - a, 34, q - p), ((a + b) / 2, 19 + bow(a), Z(q)), None, 0) for (a, b), (p, q) in wells],
        m["void"],
    )
    # its back and its sawn edges, which the seams hide while it is shut
    paint(
        lid,
        m["monin"],
        lambda f: f.normal.y > 0.9 or abs(f.normal.x) > 0.99 or (f.normal.z > 0.99 and f.center.z > Z(d + 1)),
    )

    def loop(outline, up):
        return [geo.Vector((x, facet(x) + FLOOR - up, z)) for x, z in outline]

    body = []
    for x in KEYX:
        body.append(geo.loft("mkeyrim", [loop(pill(x, 0.4), -0.5), loop(pill(x, 0.4), 0.15)], m["seam"], False, True))
        for k in (1, -1):
            rings = [loop(pill(x, g, k), a) for g, a in ((0, 0), (0, 0.9), (-0.3, 1.2))]
            body.append(geo.loft("mkey", rings, m["monin"]))
    body.append(
        geo.cylinder("mpin", 1.3, bow(-110) + FLOOR - 0.15, bow(-110) + FLOOR + 1, "y", m["seam"], (-110, Z(269)), 8)
    )
    # catches at its free edge and the arm at the right end, each opposite its hole
    bits = (
        ((-106, 5, 257, 259.5), 6),
        ((-16.6, 6, 256, 258.6), 2.2),
        ((68, 5, 256.5, 262), 5),
        ((70, 1.8, 268, 280.5), 6),
    )
    tabs = [
        geo.box("mlatch", (w, deep, q - p), (x, bow(x) + THICK - 0.3 + deep / 2, Z(q)), m["monin"], 0)
        for (x, w, p, q), deep in bits
    ]
    return body, [lid, *tabs]


def front(m, arts):
    mat = m["mon"]
    lps = [geo.xy(plan(i), Z(LOWD) + a) for i, a in geo.edge_arc(2.5, 3)]
    lps += [geo.xy(plan(i), Z(TOPD) - a) for i, a in reversed(geo.edge_arc(4.0, 3))]
    ob = geo.loft("mfront", lps, mat)
    # the lower corners are cut higher, with an S-shaped passage to the middle part
    for s in (-1, 1):
        pts = [
            (s * 200, Z(290)),
            (s * 200, Z(SIDED)),
            *((s * (158 - 30 * i / 14), Z(SIDED + 13.2 * (0.5 - 0.5 * math.cos(math.pi * i / 14)))) for i in range(15)),
            (s * 128, Z(290)),
        ]
        geo.cut(ob, [geo.prism("s", pts, "y", -20, BACK + 20, None)], mat)
    for d in (-14.0, 226.0):
        a, b = plan(-6, BACK - 13), plan(1.3, BACK - 13)
        ring = [*a, *reversed(b)]
        geo.cut(ob, [geo.loft("s", [geo.xy(ring, Z(d) - 1.0), geo.xy(ring, Z(d) + 1.0)], None)], mat)
    geo.cut(ob, [geo.box("s", (400, 0.8, 1.4), (0, 74, Z(TOPD) - 0.9), None, 0)], m["dark"])
    geo.cut(ob, [geo.box("s", (1.8, 0.8, 330), (s * 184, 74, Z(285)), None, 0) for s in (-1, 1)], m["dark"])

    inside, lid = door(m, ob)  # before the glass: that opening ends in a face no later cut keeps whole

    # opening: bevelled frame down to the glass, following its curve
    def op(w, h, r, y, d=GLASS_MID):
        return [geo.Vector((x, bow(x) + y, z)) for x, z in geo.rrect_n(w, h, r, 2, 12, 0, Z(d))]

    cut = [
        op(297, 224, 3, -12),
        op(297, 224, 3, -0.01),
        op(295, 222, 2.4, 0.5),
        op(286.4, 215.2, 1.6, 6.6),
        op(*GLASS, 1.2, 7.4),
        op(*GLASS, 1.2, 40),
    ]
    geo.cut(ob, [geo.loft("s", cut, None)], mat)
    for o in (ob, lid[0]):
        geo.shade(o, math.radians(30))
    out = [ob, *inside]
    # seams of the control door and the power panel
    out += [
        lines(m, "mdoor", [(-132, 281), (-132, 254.5), (72, 254.5), (72, 281)], 0.4, 0.05),
        lines(m, "mpanel", [(72.4, 254.5), (129, 254.5), (129, 280.6)], 0.45, 0.04),
    ]
    out.append(
        geo.move(
            geo.box("mpush", (20.8, 3, 13.8), (114, bow(114) + 1.42, Z(274.9)), m["dark"], 0.4, 1),
            (0, 0, 0),
            (0, 0, 5.4),
            (114, bow(114), 0),
        )
    )
    out.append(
        geo.move(
            geo.box("mbutton", (20.2, 4, 13.2), (114, bow(114) + 1.1, Z(274.6)), mat, 1.1, 2),
            (0, 0, 0),
            (0, 0, 5.4),
            (114, bow(114), 0),
        )
    )
    for x, name in ((90.8, "lamp_saving"), (98.9, "lamp_monitor")):
        out += mark(name, lens("mled", 1.6, x, Z(268), bow(x) - 0.25, m["led"], 2.2))
    out.append(lines(m, "mtick", [(101.2, 268), (102.8, 268)], 0.3, 0.05, "swivel"))
    for i in range(6):
        x, d = -103 + 4.6 * (i % 3), 260.6 + 4.6 * (i // 3)
        lid.append(geo.cylinder("mdot", 0.8, bow(x) - 0.45, bow(x) + 1, "y", mat, (x, Z(d)), 8))
    out += mark("flap_monitor", *lid)
    out += [
        on(m, arts, "gwgrey", 71, -112.5, 243.8),
        on(m, arts, "vivitron", 37.6, 128, 243, 0.12, 4),
        on(m, arts, "saving", 10.6, 91.6, 273.2, 0.08, 2),
    ]
    out.append(
        geo.move(
            geo.decal(
                "d_i_power",
                3.4,
                3.5,
                (114, bow(114) - 0.98, Z(268)),
                (1, 0, 0),
                (0, 0, 1),
                m["decal"],
                arts["i_power"][0],
            ),
            (0, 0, 0),
            (0, 0, 5.4),
            (114, bow(114), 0),
        )
    )
    return out


def tube(m):
    """The whole face of the tube: [screen, border], one curved surface."""
    return geo.crt_face(
        GLASS[0] + 5, GLASS[1] + 5, RADIUS, APEX, Z(GLASS_MID), PICTURE, m["screen"], m["tube"], 10, VERT, CORNER
    )


# --- housing: half width, top and bottom at depth y ----------------------------------------------------------
Y0, YR = 170.0, 384.5  # the slotted top is flat between these
SLOPE = (55.0 - 0.0) / (384.5 - 170.0)
PROFILE = [
    (86, 177.5, -37.5, 264),
    (92, 175, -36.5, 263),
    (99, 165, -33, 262),
    (110, 157, -27, 260),
    (124, 151.5, -20.5, 257),
    (146, 148, -9.5, 252),
    (Y0, 146.5, 0, 248),
    (250, 142, 80 * SLOPE, 236),
]


def top(y):
    """Depth d of the housing's top at y."""
    if y >= Y0:
        return (y - Y0) * SLOPE
    for a, b in zip(PROFILE, PROFILE[1:], strict=False):
        if a[0] <= y <= b[0]:
            return a[2] + (b[2] - a[2]) * (y - a[0]) / (b[0] - a[0])
    return PROFILE[0][2]


GROUPS = [(146.5, 192.5), (206.5, 252.5), (266.5, 312.5), (326.5, 372.5)]  # rows of ten square holes
COLUMNS = [(10 - i) * CUTX for i in range(21)]
HUMP = (-50.0, 62.0, 186.0)  # right and left end as seen from behind, rear end


def slab(x, w, y0, y1, up, down):
    """Cutter following the sloping flat of the top."""
    a = [
        (y0, Z(top(y0)) + up),
        (y1, Z((y1 - Y0) * SLOPE) + up),
        (y1, Z((y1 - Y0) * SLOPE) - down),
        (y0, Z(top(y0)) - down),
    ]
    return geo.prism("s", a, "x", x - w / 2, x + w / 2, None)


def housing(m, arts):
    mat = m["mon"]

    def lp(w, t, b, y, r=7.0):
        return geo.xz(geo.rrect(2 * w, Z(t) - Z(b), r, 3, 0, (Z(t) + Z(b)) / 2), y)

    e = [(131 - i, 55 + i - a * SLOPE, 217 - i, YR - a) for i, a in reversed(geo.edge_arc(2.4, 3))]
    ob = geo.loft("mshell", [lp(w, t, b, y) for y, w, t, b in PROFILE] + [lp(w, t, b, y) for w, t, b, y in e], mat)
    geo.shade(ob, math.radians(28))
    out = [ob]

    def under(x, y):
        return HUMP[0] - 3 < x < HUMP[1] + 3 and y < HUMP[2]

    geo.cut(ob, [slab(x, 0.9, HUMP[2] + 1 if under(x, 172) else Y0 + 1, YR + 3, 2, 0.7) for x in COLUMNS], m["groove"])
    for y0, y1 in GROUPS:
        cols = [x for x in COLUMNS if not under(x, y0)]
        if y0 == GROUPS[1][0]:
            cols += [COLUMNS[0] + CUTX, COLUMNS[-1] - CUTX]
        geo.cut(ob, [slab(x, 3.7, y0, y1, 3, 4.5) for x in cols], m["void"])
        for i in range(1, 10):  # the bars that part each slot into ten holes
            y = y0 + (y1 - y0) * i / 10
            hw = max(cols) + 3
            z = Z(top(y)) - 0.25
            a = [(y - 0.55, z - 1.2), (y + 0.55, z - 1.2), (y + 0.55, z), (y - 0.55, z)]
            spans = [(-hw, hw)] if not under(0, y0) else [(-hw, HUMP[0] - 4), (HUMP[1] + 4, hw)]
            out += [geo.prism("mbar", a, "x", s, t, mat) for s, t in spans]
    # joint lines of the slats where the top sweeps up to the front, and over the hump
    for x in [*COLUMNS, COLUMNS[0] + CUTX, COLUMNS[-1] - CUTX]:
        if under(x, 100):
            continue
        end = 146 if abs(x) < 125 else 112
        ys = [93, 99, 110, 124, end] if end > 124 else [93, 99, end]
        out.append(ribbon("mline", [(x, y, Z(top(y))) for y in ys], 0.8, m["groove"]))
    prof = [(BACK - 1, -38.4)] + [
        (BACK + 4 + 94 * math.sin(math.pi / 2 * i / 9), 26 - 64.4 * math.cos(math.pi / 2 * i / 9)) for i in range(10)
    ]
    ends = [
        [geo.Vector((x, y, Z(d))) for y, d in prof] + [geo.Vector((x, 186, Z(40))), geo.Vector((x, BACK - 1, Z(40)))]
        for x in (HUMP[0], HUMP[1])
    ]
    hump = geo.loft("hump", ends, mat)
    geo.bevel(hump, 2.0, 2, 50)
    geo.shade(hump, math.radians(28))
    out.append(hump)
    for x in COLUMNS:
        if HUMP[0] + 3 < x < HUMP[1] - 3:
            out.append(ribbon("mline", [(x, y, Z(d)) for y, d in prof[1:10] if d < top(y) + 1], 0.8, m["groove"]))
    r, u = (-1, 0, 0), (0, 0, 1)
    out.append(geo.box("mlabelbed", (150, 1, 80), (0, YR - 0.45, Z(205.5)), mat, 0.3, 1))
    out.append(plate(m, arts, "cpd", 147, 77, (0, YR + 0.1, Z(165.5)), r, u))
    return out


def ribbon(name, pts, w, mat):
    """Thin dark line along y on a surface that curves only along y."""
    rows = []
    for x, y, z in pts:
        rows.append(
            [
                geo.Vector((x - w / 2, y, z - 1)),
                geo.Vector((x - w / 2, y, z + 0.06)),
                geo.Vector((x + w / 2, y, z + 0.06)),
                geo.Vector((x + w / 2, y, z - 1)),
            ]
        )
    return geo.loft(name, rows, mat, True, True)


YB = 373.0  # face of the lower step at the rear
EXIT = (-39.8, YB + 1, Z(238))


def step(m, arts):
    """Lower step of the rear: mains inlet in its recess, captive video cable, bar code label."""
    mat = m["mon"]
    z0, z1 = Z(250), Z(214)
    a = geo.loft(
        "mstep",
        [
            geo.xz(geo.rrect(234 - 2 * i, z1 - z0, max(3 - i, 0.5), 2, 2, (z0 + z1) / 2), y)
            for i, y in ((0, BACK), (0, YB - 1.5), (1.5, YB))
        ],
        mat,
    )
    x, z = 70.0, Z(234.5)
    geo.cut(a, [geo.box("s", (33, 40, 25), (x, YB, z - 12.5), None, 1, 1)], m["socket"])
    pl = geo.box("minplate", (32.6, 18, 24.6), (x, YB - 17, z - 12.3), m["socket"], 0)
    geo.cut(
        pl,
        [geo.prism("s", [(x + px, z + pz) for px, pz in ports.iec_outline(24.6, 17.4, 5)], "y", YB - 24, YB + 5, None)],
        m["black"],
    )
    out = [a, pl, *ports.blades(m, x, z, YB - 7)]
    out.append(geo.cylinder("mboot", 6.4, YB - 5, YB + 5, "y", m["cable"], (EXIT[0], EXIT[2]), 14, 1))
    out.append(plate(m, arts, "bars", 57, 9.4, (-21.0, YB + 0.06, Z(222.5)), (-1, 0, 0), (0, 0, 1)))
    return out


def base(m):
    """Tilt and swivel foot. Its front is seen in photos; how far back it runs is an estimate."""

    def edge(w0, w1, y0, y1, sag):
        n = 12
        f = [(-w0 + 2 * w0 * i / n, y0 - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
        return [*f, (w1, y1), (-w1, y1)]

    a = geo.loft("mbase", [geo.xy(edge(110, 86, 28, 300, 26), 0.6), geo.xy(edge(111, 87, 27, 301, 26), 1.4), geo.xy(edge(111, 87, 27, 301, 26), 11.5),
                           geo.xy(edge(109, 85, 29.5, 299, 26), 13), geo.xy(edge(84, 66, 66, 270, 16), 23)], m["mon"])  # fmt: skip
    geo.shade(a, math.radians(20))
    rings = [(74, 20), (74, 30), (70, 40), (62, 56)]
    b = geo.loft(
        "mswivel",
        [
            [
                geo.Vector((r * math.cos(2 * math.pi * i / 32), 165 + r * math.sin(2 * math.pi * i / 32), z))
                for i in range(32)
            ]
            for r, z in rings
        ],
        m["mon"],
        False,
        True,
    )
    geo.shade(b, math.radians(35))
    belly = geo.box("mbelly", (250, 240, 20), (0, 200, Z(262)), m["mon"], 3, 2)
    return [a, b, belly]


def monitor(m, arts):
    glass, rim = tube(m)
    return [*front(m, arts), rim, *housing(m, arts), *step(m, arts), *base(m)], glass


def far(mat):
    p = plan()
    p = [p[i] for i in (0, 1, 3, 6, 9, 12, 15, 18, 21, 24, 27, 29, 30)] if len(p) == 31 else p[::2]
    f = geo.loft("f", [geo.xy(p, lambda x, y: Z(SIDED if abs(x) > 140 or y > 60 else LOWD)), geo.xy(p, Z(TOPD))], mat)

    def op(w, h, y):
        return [geo.Vector((x, bow(x) + y, z)) for x, z in geo.rrect_n(w, h, 0.5, 1, 4, 0, Z(GLASS_MID))]

    geo.cut(f, [geo.loft("s", [op(297, 224, -12), op(296, 223, 0.3), op(*GLASS, 7.2), op(*GLASS, 24)], None)], mat)

    def lp(w, t, b, y):
        return geo.xz(geo.rrect(2 * w, Z(t) - Z(b), 4, 1, 0, (Z(t) + Z(b)) / 2), y)

    s = geo.loft(
        "f", [lp(w, t, b, y) for y, w, t, b in (PROFILE[1], PROFILE[3], PROFILE[6])] + [lp(131, 55, 217, YR)], mat
    )
    prof = [(BACK - 1, Z(-38)), (BACK + 40, Z(-31)), (BACK + 75, Z(-14)), (185, Z(12)), (BACK - 1, Z(40))]
    foot = [(-110, 28), (-60, 10), (0, 2), (60, 10), (110, 28), (86, 300), (-86, 300)]
    neck = geo.loft(
        "f",
        [
            [geo.Vector((r * math.cos(math.pi * i / 6), 165 + r * math.sin(math.pi * i / 6), z)) for i in range(12)]
            for r, z in ((96, 13.9), (74, 21), (63, 84))
        ],
        mat,
    )
    return [f, s, neck, geo.prism("f", prof, "x", HUMP[0], HUMP[1], mat), geo.box("f", (234, YB - BACK, 36), (2, (YB + BACK) / 2, Z(250)), mat, 0),
            geo.prism("f", foot, "z", 0.6, 14, mat)]  # fmt: skip
