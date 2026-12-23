"""The two tables beside the main frame, the Type 30 display on the larger one, its light pen, the cables on the floor."""

import math

import geo
from machines import pdp1_layout as lay
from machines import place

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None


def slab(m, t, r):
    (x, y), (w, d), z = t["at"], t["size"], t["top"]
    cx, cy = x + w / 2, y + d / 2
    out = [geo.prism("slab", geo.rrect(w, d, r, 5, cx, cy), "z", z - t["t"], z - 1.2, m["pd_edge"], 1.2, 1)]
    out.append(geo.prism("slabtop", geo.rrect(w - 1.6, d - 1.6, r, 5, cx, cy), "z", z - 1.6, z, m["pd_shelf"], 0.5, 1))
    return out


def typewriter_table(m):
    t = lay.TTABLE
    (x, y), (w, d), z = t["at"], t["size"], t["top"]
    out = slab(m, t, 24)
    q = 56.0
    for a in (x + 42, x + w - 42):
        for b in (y + 42, y + d - 42):
            out.append(geo.box("leg", (q, q, z - t["t"] - 40), (a, b, 40), m["pd_leg"], 3, 2))
            out.append(geo.box("legfoot", (q + 2, q + 2, 38), (a, b, 6), m["pd_foot"], 2, 1))
            out.append(geo.cylinder("glide", 14, 0, 8, "z", m["pd_rubber"], (a, b), 12))
        out.append(geo.box("apron", (24, d - 130, 50), (a, y + d / 2, z - t["t"] - 50), m["pd_leg"], 1.5, 1))
    out.append(geo.box("apron", (w - 130, 24, 50), (x + w / 2, y + d - 42, z - t["t"] - 50), m["pd_leg"], 1.5, 1))
    return out


CAB = (60.0, 170.0, 250.0)  # cabinet of the display table: from the sides, from the front, underside


def display_table(m, arts):
    """Grey top on thin square legs, the blue cabinet with the display's electronics hung under it."""
    t = lay.DTABLE
    (x, y), (w, d), z = t["at"], t["size"], t["top"]
    out = slab(m, t, 6)
    q = 34.0
    under = z - t["t"]
    for a in (x + 58, x + w - 58):
        for b in (y + 50, y + d - 40):
            out.append(geo.box("dleg", (q, q, under - 24), (a, b, 24), m["pd_frame"], 2, 2))
            out.append(geo.box("dfoot", (q + 1, q + 1, 25), (a, b, 0), m["pd_rubber"], 2, 1))
        out.append(geo.box("siderail", (26, d - 124, 26), (a, y + d / 2 + 5, 246), m["pd_frame"], 1.5, 1))
    out.append(geo.box("rearrail", (w - 150, 26, 26), (x + w / 2, y + d - 40, 246), m["pd_frame"], 1.5, 1))
    ins, y0, z0 = CAB
    y0 += y
    y1 = y + d - 62
    xa, xb = x + ins + 22, x + w - ins - 22
    s = 2.0
    for a in (xa, xb):
        out.append(
            geo.box("cabside", (s, y1 - y0 - 12, under - z0 - 1), (a, (y0 + y1) / 2 + 5, z0), m["pd_door2"], 0.6, 1)
        )
        for zz in (z0 + 24, z0 + 130, under - 36):
            k = -1 if a == xa else 1
            out.append(
                geo.cylinder(
                    "cscrew", 4, min(a, a + k * 2.4), max(a, a + k * 2.4), "x", m["pd_steel"], (y0 + 40, zz), 8
                )
            )
            out.append(
                geo.cylinder(
                    "cscrew", 4, min(a, a + k * 2.4), max(a, a + k * 2.4), "x", m["pd_steel"], (y1 - 30, zz), 8
                )
            )
    out.append(
        geo.box("cabfloor", (xb - xa, y1 - y0 - 14, s), ((xa + xb) / 2, (y0 + y1) / 2 + 5, z0), m["pd_door2"], 0)
    )
    mid = (xa + xb) / 2
    panels = {}
    for name, a, b in (("left", xa - 2, mid - 1.5), ("right", mid + 1.5, xb + 2)):
        parts = [geo.box("cabfront", (b - a, 14, under - z0 - 5), ((a + b) / 2, y0, z0), m["pd_door2"], 1.4, 2)]
        if name == "left":
            wx, wz = a + 190, under - 145
            parts.append(geo.prism("winframe", geo.rrect(158, 70, 9, 4, wx, wz), "y", y0 - 7.8, y0 - 6.6, m["pd_seam"]))
            parts.append(
                geo.decal("p_window", 150, 62, (wx, y0 - 8.1, wz), (1, 0, 0), (0, 0, 1), m["print"], arts["window"])
            )
        panels[f"panel_table_{name}"] = {
            "of": "desk",
            "parts": parts,
            "pivot": ((a + b) / 2, y0, z0),
            "move": (0, -160, 0),
            "order": 1,
        }
    rear = geo.box("cabrear", (xb - xa + 4, 12, under - z0 - 5), (mid, y1 + 2, z0), m["pd_door2"], 1.4, 1)
    panels["panel_table_rear"] = {
        "of": "desk",
        "parts": [rear],
        "pivot": (mid, y1, z0),
        "move": (0, 160, 0),
        "order": 1,
    }
    return out, panels


def hood_matrix():
    h = lay.HOOD
    return (
        Matrix.Translation(Vector(h["at"]))
        @ Matrix.Rotation(math.radians(h["rz"]), 4, "Z")
        @ Matrix.Rotation(math.radians(h["tilt"]), 4, "X").inverted()
    )


def at_hood(p):
    return tuple(hood_matrix() @ Vector(p))


def half_shell(m, up):
    """One of the two bent sheets of the hood, open at the front and at the rear."""
    a, b, h = lay.FRONT
    a2, b2, h2 = lay.REAR
    t, g = 4.0, lay.GAP
    deep = lay.DEEP_T if up else lay.DEEP_B

    def loop(a, b, h, y):
        n = math.hypot(b - a, h - g)
        ox, oz = (h - g) / n * t, (b - a) / n * t  # across the sloping side
        inner_x = a - (t * (1 - oz / t)) / (ox / t)  # where the inner lines meet
        pts = [
            (-b, g),
            (-a, h),
            (a, h),
            (b, g),
            (b - ox, g - 0.0),
            (inner_x, h - t),
            (-inner_x, h - t),
            (-b + ox, g - 0.0),
        ]
        return [Vector((x, y, z if up else -z)) for x, z in pts]

    ob = geo.loft("hood_up" if up else "hood_low", [loop(a, b, h, 0), loop(a2, b2, h2, deep)], m["hood"])
    geo.bevel(ob, 1.3, 2, 20)
    return ob


def hexagon(y, grow=0.0):
    f = y / lay.DEEP_B
    a, b, h = (p + (q - p) * f - grow for p, q in zip(lay.FRONT, lay.REAR, strict=True))
    return [(-b, 0), (-a, -h), (a, -h), (b, 0), (a, h), (-a, h)]


def display(m, arts):
    """Hood, blue face, tube; returns (fixed parts, glass, panels)."""
    out = []
    face = geo.prism("face", hexagon(lay.FACE, 5.0), "y", lay.FACE, lay.FACE + 4, m["face"])
    geo.cut(face, [geo.cylinder("c", lay.TUBE + 3, lay.FACE - 20, lay.FACE + 30, "y", None, (0, 0), 64)])
    out.append(face)
    n = 64

    def ring(r, y):
        turn = [2 * math.pi * i / n for i in range(n)]
        return [Vector((r * math.cos(t), y, r * math.sin(t))) for t in turn]

    F = lay.FACE
    bez = geo.loft(
        "bezel",
        [
            ring(lay.TUBE + 7, F - 0.2),
            ring(lay.TUBE + 6.4, F - 5.5),
            ring(lay.TUBE + 4, F - 7),
            ring(lay.TUBE + 1.4, F - 6),
            ring(lay.TUBE, F - 2),
            ring(lay.TUBE, F + 22),
        ],
        m["pd_alu"],
        False,
        False,
    )
    out.append(bez)
    screen, edge = geo.crt_face(2 * lay.TUBE + 8, 2 * lay.TUBE + 8, 1016, F + 2, 0, (235, 235), m["screen"], m["tube"])
    out.append(edge)
    # middle strip on both sides with its three screws
    a, b, h = lay.FRONT
    del a, h
    b2 = lay.REAR[1]
    for s in (-1, 1):
        y0, y1 = 14.0, lay.DEEP_B - 6
        f = lambda y: b + (b2 - b) * y / lay.DEEP_B  # noqa: E731
        q0 = [
            (s * (f(y0) - 9), y0, -13),
            (s * (f(y0) - 6), y0, -13),
            (s * (f(y0) - 6), y0, 13),
            (s * (f(y0) - 9), y0, 13),
        ]
        q1 = [
            (s * (f(y1) - 9), y1, -13),
            (s * (f(y1) - 6), y1, -13),
            (s * (f(y1) - 6), y1, 13),
            (s * (f(y1) - 9), y1, 13),
        ]
        out.append(geo.hull("midstrip", q0, q1, m["pd_alu2"]))
        for y in (90, 320, 545):
            x = s * (f(y) - 5)
            out.append(
                geo.cylinder("hscrew", 4.2, min(x, x - s * 3), max(x, x - s * 3), "x", m["pd_steel"], (y, 0), 10, 0.6)
            )
    rear = geo.prism("rearsheet", hexagon(lay.DEEP_B - 26, 6.0), "y", lay.DEEP_B - 26, lay.DEEP_B - 23, m["pd_door2"])
    plate = geo.box("plateback", (81, 2.2, 17), (146, F - 2.0, -182.5), m["pd_alu"], 0.6, 1)
    out += [plate, geo.decal("p_plate", 79, 15, (146, F - 3.3, -174), (1, 0, 0), (0, 0, 1), m["print"], arts["plate"])]
    up, low = half_shell(m, True), half_shell(m, False)
    M = hood_matrix()
    for o in (*out, screen, rear, up, low):
        o.data.transform(M)
    # turned foot on the table; the hood tips on it
    cx, cy, _ = at_hood((0, 300, 0))
    z = lay.DTABLE["top"]
    out.append(geo.cylinder("swivel", 118, z, z + 14, "z", m["pd_alu"], (cx, cy), 48, 2.5))
    out.append(geo.cylinder("swivel", 92, z + 13, z + 30, "z", m["pd_chrome"], (cx, cy), 48, 2.5))
    out.append(geo.box("yoke", (120, 170, 60), (cx, cy, z + 28), m["pd_kick"], 3, 1))
    n = M.to_3x3() @ Vector((0, 0, 1))
    k = M.to_3x3() @ Vector((0, 1, 0))
    panels = {
        "panel_hood": {
            "of": "display",
            "parts": [up],
            "pivot": at_hood((0, 300, 217)),
            "move": tuple(n * 260),
            "order": 1,
        },
        "panel_hood_rear": {
            "of": "display",
            "parts": [rear],
            "pivot": at_hood((0, 610, 0)),
            "move": tuple(k * 200),
            "order": 1,
        },
    }
    return [*out, low], screen, panels


def pen(m):
    """Light pen: its lead comes from under the lower right corner of the hood and lies on the table."""
    z = lay.DTABLE["top"]
    p = at_hood((190, 26, -208))
    out = [
        geo.tube(
            "penlead",
            [
                p,
                (p[0] + 2, p[1] - 20, p[2] - 30),
                (p[0] - 18, p[1] - 70, z + 34),
                (p[0] - 62, p[1] - 128, z + 4),
                (p[0] - 130, p[1] - 158, z + 3.2),
                (p[0] - 196, p[1] - 132, z + 3.2),
                (p[0] - 226, p[1] - 72, z + 3.2),
                (p[0] - 176, p[1] - 22, z + 3.2),
                (p[0] - 100, p[1] - 14, z + 3.4),
                (p[0] - 62, p[1] - 44, z + 6),
                (p[0] - 104, p[1] - 76, z + 15),
            ],
            3.0,
            m["pd_rubber"],
            6,
            3,
        )
    ]
    body = [
        geo.cylinder("pen", 8.6, 0, 54, "x", m["pd_alu"], (0, 0), 20, 0.6),
        geo.cylinder("pen", 10.2, 53, 122, "x", m["pd_alu"], (0, 0), 20, 0.8),
        geo.cylinder("penband", 9.0, 18, 33, "x", m["pd_black"], (0, 0), 20, 0.3),
        geo.cylinder("pentip", 8.0, -5, 1, "x", m["pd_black"], (0, 0), 20, 0.6),
        geo.cylinder("pentip", 6.6, -11, -4, "x", m["pd_black"], (0, 0), 16, 0.6),
        geo.cylinder("penend", 6.4, 121, 156, "x", m["pd_black"], (0, 0), 16, 1.5),
    ]
    return out, place(body, (p[0] - 252, p[1] - 118, z + 15.0), 16)


def cables(m):
    """Leads from the display table and the typewriter to the main frame. Their course on the floor is an ESTIMATE."""
    d, t = lay.DTABLE, lay.TTABLE
    x, y = d["at"][0] + 300, d["at"][1] + d["size"][1] - 90
    out = [
        geo.tube(
            "lead",
            [
                (x, y, 262),
                (x - 20, y + 20, 120),
                (x - 90, y + 40, 14),
                (x - 480, y + 60, 9.5),
                (x - 960, y + 30, 9.5),
                (lay.W + 40, 420, 9.5),
                (lay.W - 60, 400, 9.5),
                (lay.W - 120, 398, 30),
            ],
            9,
            m["pd_rubber"],
            8,
            4,
        )
    ]
    tx, ty = t["at"][0] + 420, t["at"][1] + t["size"][1]
    out.append(
        geo.tube(
            "lead",
            [
                (lay.TYPE["at"][0] - 60, lay.TYPE["at"][1] + 188, 686),
                (tx + 160, ty + 12, 672),
                (tx + 150, ty + 26, 560),
                (tx + 120, ty + 40, 120),
                (tx + 30, ty + 60, 10),
                (lay.W + 60, 300, 6.5),
                (lay.W - 60, 280, 6.5),
                (lay.W - 120, 278, 30),
            ],
            6,
            m["pd_rubber"],
            7,
            4,
        )
    )
    return out
