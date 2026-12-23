"""Picture tube of the IBM 3278 with its straps, yoke, cone shield, socket, and the high-voltage unit under them."""

import math

import geo
from inside import smooth
from machines import ibm3033_layout as lay
from machines.ibm3033_case import APEX, RADIUS
from machines.ibm3033_inside import kit, ribbon, skin

A = lay.AXIS


def loop(y, w, h, r, face=False):
    pts = geo.rrect_n(w, h, min(r, h / 2 - 0.05), 7, 6)
    return [geo.Vector((x, geo.tube_y(x, z, 0, APEX, RADIUS) + y if face else y, A + z)) for x, z in pts]


def surface(x, v, off=0.0):
    """Point on the bulb's upper or lower side: depth found for a place x, v (from the axis)."""
    a = b = lay.BULB[0]
    for a, b in zip(lay.BULB, lay.BULB[1:], strict=False):
        if inside(x, v, b) >= 0:
            break
    fa, fb = inside(x, v, a), inside(x, v, b)
    t = min(1.0, max(0.0, -fa / (fb - fa))) if fb != fa else 0.0
    return (x, a[0] + (b[0] - a[0]) * t + off, A + v)


def inside(x, v, q):
    """Distance outside (+) or inside (-) the rounded rectangle of one section."""
    _, w, h, r = q
    r = min(r, h / 2)
    dx, dy = abs(x) - (w / 2 - r), abs(v) - (h / 2 - r)
    return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - r


def crt(m, arts):
    cloth = m["cloth"]
    rows = [
        loop(2.0, 289, 226, 13, True),
        loop(9.0, 300, 238, 26, True),
        *(loop(y, w, h, r) for y, w, h, r in lay.BULB),
    ]
    neck = geo.cylinder("neck", 18.2, 256, 462, "y", m["tube"], (0, A), 24)
    out = skin(m, [geo.loft("bulb", rows, cloth, False, True)], "cloth", 60.0) + [neck]
    k = kit(arts)
    # rubbery bead where the coating meets the rim
    n = 72
    q = geo.rrect_n(329, 265, 44.5, 7, 6)
    step = max(1, len(q) // n)
    pts = [(x, 58 + 2.5 * math.sin(i * 1.7), A + z) for i, (x, z) in enumerate(q[::step])]
    k.at().wire([*pts, pts[0], pts[1]], 3.4, "rubber", 6)
    k.at(0, 0, A).tube([(45, 240), (46, 246), (41, 257), (30, 262), (18.4, 263)], "rubber", "y", 28)
    # reddish patch round the anode on the viewer's right flank
    k.m = flank(112, -22)[1]
    k.tube([(42, -0.5), (40, 0.7), (36, 0.9)], "pinkcoat", "z", 32)
    # straps: four tinned braids from the studs, drawn together by a coil spring over the neck
    k.at()
    sx, sv = lay.STUD
    for s in (-1, 1):
        for v in (-1, 1):
            way = [(s * sx, 88, A + v * sv), (s * (sx - 12), 98, A + v * (sv - 6))]
            for y, w, h, r in lay.BULB[4:9:2]:  # along the corner of the bulb
                r = min(r, h / 2)
                way.append((s * (w / 2 - r * 0.293 + 2.6), y, A + v * (h / 2 - r * 0.293 + 2.6)))
            way.append((s * 48, 249, A + v * 50))
            ribbon(k, way, lambda t, s=s, v=v: (s * 0.55, 0.0, -v * 0.8), 7.5, "braid", "braid", 4)
            k.at(s * sx, 0, A + v * sv).tube([(3.4, 85.5), (8.5, 85.6), (8.5, 87.2), (3.4, 87.3)], "tin", "y", 14)
            k.at()
        ribbon(
            k,
            [(s * 49, 249, A + 50), (s * 55, 249, A + 20), (s * 55, 249, A - 20), (s * 49, 249, A - 50)],
            lambda t: (0, 1, 0),
            7.5,
            "braid",
            "braid",
            4,
        )
    for v in (1,):  # the spring itself
        turns, pts = 24, []
        for i in range(turns * 8 + 1):
            a = 2 * math.pi * i / 8
            f = i / (turns * 8)
            pts.append(
                (-43 + 86 * f, 249 + 4 * math.cos(a), A + v * (51 + 2.5 * math.sin(math.pi * f)) + 4 * math.sin(a))
            )
        k.wire(pts, 0.8, "solder", 4)
    k.wire(smooth([(-43, 249, A - 50), (0, 249, A - 53), (43, 249, A - 50)], 4), 2.4, "tin", 6)
    # notices on the upper side, read from the front of the bench
    for name, x, w, h in (("tube", -28, 92, 24), ("tubesmall", 42, 24, 16)):
        u0, v0, u1, v1 = k.rects[name][0]
        for i in range(4):  # in strips, as the bulb bends
            q = []
            for t in (i / 4, (i + 1) / 4):
                p = surface(0, 126 - 5 - (h * 0.42) * t, 0)
                q.append((t, p[1] + 0.9, p[2] + 1.0))
            (t0, ya, za), (t1, yb, zb) = q
            n = k._add([(x + w / 2, yb, zb), (x - w / 2, yb, zb), (x - w / 2, ya, za), (x + w / 2, ya, za)])
            k.poly(
                [n, n + 1, n + 2, n + 3],
                [
                    (u0, v1 - (v1 - v0) * t1),
                    (u1, v1 - (v1 - v0) * t1),
                    (u1, v1 - (v1 - v0) * t0),
                    (u0, v1 - (v1 - v0) * t0),
                ],
            )
    return [*out, k.make("bits_crt", m["bits"], 50)]


def flank(y, v):
    """Middle of a patch on the viewer's right flank at depth y, and the frame that stands on it."""
    from bits import Matrix, Vector

    def wide(d):
        for a, b in zip(lay.BULB, lay.BULB[1:], strict=False):
            if a[0] <= d <= b[0]:
                return (a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0])) / 2
        return 40.0

    p, q = Vector((wide(y - 24), y - 24, 0)), Vector((wide(y + 24), y + 24, 0))
    d = (q - p).normalized()
    n = Vector((d.y, -d.x, 0))
    c = (p + q) / 2 + n * 1.6
    f = Matrix(((0, d.x, n.x), (0, d.y, n.y), (-1, 0, 0))).to_4x4()
    f.translation = Vector((c.x, c.y, A + v))
    return tuple(f.translation), f


def anode(m, arts):
    """Rubber cup of the high-voltage lead."""
    k = kit(arts)
    k.m = flank(112, -22)[1]
    k.tube([(23, 0.8), (22.5, 2.4), (14, 5.5), (12.5, 9), (10, 11), (3, 12)], "anode", "z", 28)
    return [k.make("bits_anode", m["bits"], 50)]


def nuts(m, arts):
    k = kit(arts)
    for s in (-1, 1):
        for v in (-1, 1):
            k.at(s * lay.STUD[0], 88.2, A + v * lay.STUD[1], 0, 0, -90)
            bolt_open(k)
    return [k.make("bits_nuts", m["bits"])]


def bolt_open(k):
    k.tube([(3.5, 0), (9, 0.1), (9, 1.4), (3.5, 1.5)], "solder", "z", 16)
    k.tube([(3.5, 1.4), (5.6, 1.5), (5.6, 5.6), (4.8, 6.2), (3.5, 6.2)], "solder", "z", 6)


def pipe_shell(name, prof, mat, n=48, side=1.0):
    """Turned shell round the tube's axis: closed profile of (radius, depth)."""
    ob = geo.loft(
        name,
        [
            [
                geo.Vector((r * math.cos(2 * math.pi * i / n), y, A + side * r * math.sin(2 * math.pi * i / n)))
                for i in range(n)
            ]
            for r, y in prof
        ],
        mat,
        closed=True,
    )
    geo.shade(ob, math.radians(40))
    return ob


def yoke(m, arts):
    y0, y1, r = lay.YOKE
    tan = pipe_shell("shieldtan", [(r - 2.2, y0), (r, y0), (r, y1 - 9), (r - 2.2, y1 - 9)], m["paper"])
    for a in (35, 215):  # windows with a square nut behind
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        geo.cut(
            tan, [geo.move(geo.box("s", (30, 9, 7), (40, 0, -3.5), None, 1.5, 2), (0, 312, A), (0, a, 0))], m["dark"]
        )
        del c, s
    band = pipe_shell("band", [(r - 2.4, y1 - 9), (r + 0.4, y1 - 9), (r + 0.4, y1), (r - 2.4, y1)], m["steel"])
    k = kit(arts)
    k.at(0, 0, A)
    k.tube(
        [(19, 270), (38, 271), (38.5, 280), (30, 305), (27, 345), (30, 356), (19.5, 357)], "phenol", "y", 28
    )  # the coils
    k.at()
    strip = [(x, r + 0.35 - x * x / (2 * r)) for x in (-8, -4, 0, 4, 8)]
    for (a, za), (b, zb) in zip(strip, strip[1:], strict=False):  # bright strip along the top
        i = k._add([(a, y0, A + za), (b, y0, A + zb), (b, y1 - 9, A + zb), (a, y1 - 9, A + za)])
        k.poly([i, i + 1, i + 2, i + 3], "crystal")
    k.at(0, 272, A + r).tube([(8, 0), (8, 2), (5.5, 4), (3, 4.2)], "rubber", "z", 18)
    for i, c in enumerate(("wred", "wyellow", "wwhite", "worange", "wred")):
        k.at().wire(
            smooth(
                [
                    (0, 272, A + r + 3),
                    (12, 274 + i, A + r + 9),
                    (26, 280 + i * 2, A + 38),
                    (36, 290 + i * 2, A + 28 - i),
                ],
                4,
            ),
            0.95,
            c,
            5,
        )
    wrap(k, "danger_hv", r + 0.4, 284, 44, 58, 15)
    return [tan, band, k.make("bits_yoke", m["bits"], 45)]


def wrap(k, name, r, y, deg, w, h):
    """Label bent round the shield, upright as seen from the viewer's right; `deg` up from the horizontal."""
    u0, v0, u1, v1 = k.rects[name][0]
    n = 6
    half = math.degrees(w / 2 / r)
    for i in range(n):
        a, b = (math.radians(deg - half + 2 * half * j / n) for j in (i, i + 1))
        q = k._add(
            [(r * math.cos(t), y + e * h / 2, A + r * math.sin(t)) for t, e in ((a, 1), (a, -1), (b, -1), (b, 1))]
        )
        s0, s1 = (u0 + (u1 - u0) * j / n for j in (i, i + 1))
        k.poly([q, q + 1, q + 2, q + 3][::-1], [(s0, v0), (s0, v1), (s1, v1), (s1, v0)][::-1])


def cone(m, arts):
    y0, y1, r0, r1 = lay.CONE
    ob = pipe_shell(
        "cone",
        [(r0 - 1, y0), (r0 + 1, y0), (r0 + 1, y0 + 9), (r0 - 0.6, y0 + 10), (r1, y1), (r1 - 1, y1), (r0 - 2, y0 + 9)],
        m["steel"],
    )
    geo.cut(ob, [geo.prism("s", geo.rrect(9, 32, 4.4, 4, 0, y0 + 14), "z", A + 10, A + 60, None)], m["steel"])
    k = kit(arts)
    for a in (20, 110, 200, 290):
        k.at(0, y0 + 5, A, 0, a).box(9, 8, 1.6, "tin", z=r0 + 0.8)
    k.at(22, y0 - 2, A + 37, 0, 30).tube([(3.6, 0), (3.6, 26), (2, 27)], "tin", "y", 12)  # clamp screw
    k.at().wire(
        smooth([(22, y0 - 4, A + 40), (12, y0 - 22, A + 52), (-6, y0 - 8, A + 50), (-2, y0 + 16, A + 38)], 5),
        1.0,
        "wblack",
        5,
    )
    return [ob, k.make("bits_cone", m["bits"])]


def socket(m, arts):
    y0, y1, r = lay.SOCKET
    body = pipe_shell(
        "socket",
        [(19, y0), (r - 1, y0), (r, y0 + 1.5), (r, y1 - 2), (r - 1.4, y1), (6, y1), (6, y1 - 4), (19, y1 - 5)],
        m["ivory"],
    )
    k = kit(arts)
    k.at(0, 0, A).tube([(5.8, y1 - 3), (5.8, y1 + 1.5), (4.8, y1 + 2.4), (0.6, y1 + 2.6)], "red", "y", 20)
    k.tube([(19, y0 - 5), (24, y0 - 4), (24, y0 + 1)], "rubber", "y", 24)
    k.at(-13, y1 + 0.25, A - 15, 0, 38)
    k.quad([(12, 0, -5), (-12, 0, -5), (-12, 0, 5), (12, 0, 5)], "apco")
    k.at(-r - 6, y0 + 8, A + 4).tube([(3, -3), (7, -2.4), (7.6, 0), (7, 2.4), (3, 3)], "bluecap", "y", 18)
    k.at().wire([(-r + 1, y0 + 7, A + 8), (-r - 6, y0 + 8, A + 5)], 0.5, "tin", 4)
    # wires round the drum
    for j, c in enumerate(("wyellow", "wbrown")):
        pts = [
            ((r + 1.4) * math.cos(math.radians(a)), y0 + 5 + j * 3.4, A + (r + 1.4) * math.sin(math.radians(a)))
            for a in range(10, 171, 20)
        ]
        k.wire(pts, 0.7, c, 5)
    # earth lead: over the shields to the spring; it comes away with the socket
    k.at().wire(
        smooth(
            [
                (-r + 3, y0 + 4, A + 8),
                (-34, 452, A + 32),
                (-18, 420, A + 58),
                (10, 360, A + 70),
                (34, 300, A + 66),
                (46, 256, A + 58),
            ],
            5,
        ),
        2.0,
        "rubber",
        6,
    )
    return [body, k.make("bits_socket", m["bits"], 45)]


# --- high-voltage unit ---------------------------------------------------------------------------------


def hv_support(m, arts):
    """Gilt box on the pan that shields the unit; open to the viewer's left."""
    x, y0, y1, _, z1 = lay.HV
    g, zb = m["gilt"], 132.0
    w, d, h = 58.0, y1 - y0 + 8, z1 - zb
    cx, cy = x + 5 + w / 2, (y0 + y1) / 2
    ob = geo.box("hvbox", (w, d, h), (cx, cy, zb), g, 5, 3)
    geo.cut(ob, [geo.box("s", (w + 6, d - 3.2, h - 3.2), (cx - 8, cy, zb + 1.6), None, 4, 2)], g)
    out = [ob]
    for z in (z1 - 56, z1 - 110):  # tabs with a square hole at the front
        tab = geo.box("tab", (2, 24, 23), (x + 8, y0 - 14, z), g, 0.6, 1)
        geo.cut(tab, [geo.box("s", (9, 9, 9), (x + 8, y0 - 15, z + 7), None, 0)], g)
        out.append(tab)
    skin(m, out)
    k = kit(arts)
    k.at(cx, cy + 10, zb + h).screw(3.6)
    k.at(cx + w / 2, cy, zb + 62, 0, 90).screw(3.6)
    return [*out, k.make("bits_hvsupport", m["bits"])]


def hv_unit(m, arts):
    x, y0, y1, z0, z1 = lay.HV
    k, br = kit(arts), arts["in_boards"]
    plate = geo.box("heatsink", (4, y1 - y0, z1 - z0), (x + 2, (y0 + y1) / 2, z0), m["raw"], 1.2, 2)
    k.at((x + 30), (y0 + y1) / 2, z0 + 6).box(46, y1 - y0 - 10, z1 - z0 - 16, "black", floor=True)  # potted transformer
    cols, rows = 8, 12
    for i in range(cols):
        for j in range(rows):
            y, z = y0 + 6 + i * 8.7 + (j % 2) * 2.2, z0 + 5 + j * 9.4
            if y > y1 - 3 or (3 <= i <= 4 and j in (2, 3, 4, 7)):
                continue
            low = z < z0 + 74  # behind the control board
            k.at(x, y, z, 0, -90).tube([(2.6, -0.5), (2.0, 8 if low else 15)], "alu", "z", 6 if low else 8)
    k.at(x, (y0 + y1) / 2 + 2, z1 - 14, 0, -90).tube([(5, 0), (5, 0.8)], "alu", "z", 16)
    k.screw(3.4)
    k.at(x - 0.3, y1 - 24, z1 - 32, 0, -90).box(12, 34, 0.4, "slot")
    # control board on its spacers; drawn upright with the rear at the picture's left
    bx, by, bz = lay.HV_AT
    v = [(bx, by, bz), (bx, by - lay.HVW, bz), (bx, by - lay.HVW, bz + lay.HVH), (bx, by, bz + lay.HVH)]
    board = geo.box("bits_hvboard", (1.6, lay.HVW, lay.HVH), (bx + 0.85, by - lay.HVW / 2, bz), m["boards"], 0)
    lay_ = board.data.uv_layers.new(name="art") if "art" not in board.data.uv_layers else board.data.uv_layers["art"]
    u0, v0, u1, v1 = br["hv"]
    for f in board.data.polygons:
        for li in f.loop_indices:
            c = board.data.vertices[board.data.loops[li].vertex_index].co
            lay_.data[li].uv = (
                (u0 + (u1 - u0) * (v[0][1] - c.y) / lay.HVW, v0 + (v1 - v0) * (c.z - bz) / lay.HVH)
                if f.normal.x < -0.5
                else br["under"]
            )
    from bits import Matrix

    def put(px, py, rot=0.0):
        """Frame on the board's face: x along the picture, y up it, z out of it."""
        f = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))).to_4x4()
        f.translation = (bx, by - px, bz + lay.HVH - py)
        k.m = f @ Matrix.Rotation(math.radians(rot), 4, "Z")

    for px, py, n, _ in lay.HV_DIP:
        put(px, py, -90)
        k.dip(16, 7.62, f"hv_{n}")
    for px, py, r, h in lay.HV_CAN:
        put(px, py)
        k.tube([(r * 1.12, 0.6), (r * 1.12, 1.2), (r, 1.4), (r, h - 0.8), (r * 0.88, h)], "crystal", "z", 18)
    for px, py, span, body, r, col in lay.HV_AXIAL:
        put(px, py)
        k.axial(body, r, span, col)
    put(16, 4.4)
    k.box(26, 5.6, 6, "black")
    for i in range(9):
        k.box(0.7, 7, 0.7, "gold", x=(i - 4.5) * 2.54, y=4.6, z=3)
    put(9, 69)
    k.box(9.6, 9.6, 6, "teal")
    k.tube([(2.6, 6), (2.6, 6.3)], "tin", "z", 14)
    put(62, 67)
    k.box(13, 9, 8, "white", taper=0.4)
    put(30, 67.5)
    k.box(26, 5.5, 5, "teal")  # nine-way plug of the leads from below
    for px, py in ((3.5, 31), (26.5, 40)):
        put(px, py, 8)
        k.box(8.5, 3, 6, "black")
    put(35.5, 36)
    k.box(9, 11, 0.8, "tin")
    k.screw(3.0, 0.8)
    put(13, -4)
    k.box(24, 13, 0.4, "ivory", z=3, top="mfg_hv")
    k.at()
    for i in range(8):
        k.wire(
            smooth(
                [
                    (bx - 4, by - 18 - i * 3, bz + 2),
                    (bx - 12, by - 22 - i * 3, bz - 6 - i % 3),
                    (bx - 8, by - 52, bz - 7 - i % 3 * 2),
                    (x + 6, y0 + 10, bz - 3 - i % 3),
                ],
                4,
            ),
            0.95,
            "wblack",
            5,
        )
    k.wire(
        smooth(
            [
                (x - 3, y1 - 30, z1 - 30),
                (x - 13, y1 - 40, z1 - 34),
                (x - 14, y1 - 22, z1 - 40),
                (x - 2, y1 - 16, z1 - 34),
            ],
            5,
        ),
        1.3,
        "wblack",
        6,
    )

    return [plate, board, k.make("bits_hv", m["bits"])]
