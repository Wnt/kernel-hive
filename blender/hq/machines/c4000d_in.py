"""What shows through the glass: the builder's parts, all fill_ objects. ASUS Maximus VI Formula, Gelid Tranquillo Rev.3,
one red memory module, GeForce GTX 980 with its shroud, laid out as in the straight picture of the built case.

`d` is mm from the rear plane, z mm from the desk; the board lies on x = 80 and its parts rise towards the glass."""

import geo
import pipeline as pl
from machines import c4000d_board as bd
from machines.c4000d_case import B, SHROUD, sw

X = 80.0
LEFT = (-1, 0, 0)


def dz(p):
    """Photo pixel -> (d, z)."""
    return 28 + (p[0] - bd.X0) / bd.PX, 435 - (p[1] - bd.Y0) / bd.PX


def lift(m, arts, name, pts, up, base=0.0, r=0.0):
    """Block standing on the board whose top wears the board's own picture; pts in (d, z)."""
    ob = geo.prism(name, [(B - d, z) for d, z in pts], "x", X - base, X - base - up, m["in"])
    if r:
        geo.bevel(ob, r, 1)
    u0, v0, u1, v1 = arts["board"][0]
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = (B - c.y - 28) / 244, (435 - c.z) / 305
        lay[lp.index].uv = (u0 + (u1 - u0) * min(max(a, 0.001), 0.999), v1 - (v1 - v0) * min(max(b, 0.001), 0.999))
    return ob


def of(f, pts):
    return [dz(f(*p)) for p in pts]


def quad(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def board(m, arts):
    out = [lift(m, arts, "board", [(28, 130), (272, 130), (272, 435), (28, 435)], 1.6, -1.6)]

    def add(f, pts, up, r=0.0):
        out.append(lift(m, arts, "bpart", of(f, pts), up, 0, r))

    add(bd.one, [(35, 185), (110, 185), (165, 480), (165, 680), (190, 860), (190, 965), (35, 965)], 32, 0.8)
    add(
        bd.one,
        [
            (190, 300),
            (520, 25),
            (830, 40),
            (930, 75),
            (900, 160),
            (470, 160),
            (470, 760),
            (445, 878),
            (225, 878),
            (190, 800),
        ],
        26,
        0.8,
    )
    for x in (1105, 1162, 1218, 1280):
        add(bd.one, quad(x, 130, x + 44, 1035), 8)
    add(bd.one, quad(1395, 540, 1492, 888), 12)
    add(bd.one, quad(1376, 938, 1420, 1050), 9)
    for x0, x1 in ((100, 210), (280, 335), (360, 465)):
        add(bd.one, quad(x0, 32, x1, 100), 11)
    add(bd.two, quad(1324, 272, 1384, 520), 10)
    for v in (397, 601):
        add(bd.two, quad(363, v, 820, v + 40), 11)
        add(bd.two, quad(845, v - 18, 924, v + 58), 9)
    for v0, v1 in ((293, 335), (498, 540)):
        add(bd.two, quad(366, v0, 500, v1), 11)
    add(bd.two, [(960, 300), (1285, 300), (1285, 440), (1250, 478), (995, 478), (960, 440)], 6, 0.6)
    add(bd.two, quad(480, 658, 610, 720), 7)
    # the one memory module: board edge with its red ribbed spreader
    (d0, z1), (d1, z0) = dz(bd.one(1218, 135)), dz(bd.one(1262, 1000))
    c = (d0 + d1) / 2
    out.append(sw(geo.box("ram", (36, 1.4, z1 - z0 - 8), (X - 26, B - c, z0 + 4), m["in"], 0), m, arts, "pcb", "in"))
    out.append(
        sw(geo.box("ram", (30, 6.4, z1 - z0 - 14), (X - 28, B - c, z0 + 7), m["in"], 0.6, 1), m, arts, "red", "in")
    )
    for i in range(9):
        z = z0 + 14 + i * (z1 - z0 - 26) / 8.5
        out.append(
            sw(geo.box("ram", (0.8, 3.6, 4.6 if i % 4 else 9), (X - 43.4, B - c, z), m["in"], 0), m, arts, "dred", "in")
        )
    return out


# the cooler's top fin, traced from the enlarged photo (px of the 950 wide view), then its heat pipes
FIN = [(262, 92), (512, 82), (526, 100), (520, 120), (468, 150), (500, 178), (513, 250), (513, 420), (497, 470), (478, 512), (535, 555), (541, 605), (275, 602), (286, 580),
       (276, 480), (296, 420), (299, 300), (280, 220), (271, 205)]  # fmt: skip
PIPES = ((370, 183), (420, 182), (331, 220), (460, 219), (334, 468), (466, 465), (375, 505), (426, 502))


def fin_at(p):
    """Pixel of the enlarged photo -> (y, z)."""
    return B - (106 + (p[0] - 265) * 0.244), 401 - (p[1] - 85) * 0.246


def cooler(m, arts):
    q = fin_at
    pts = [q(p) for p in FIN]
    x0, x1 = -73.0, 10.0
    out = []
    body = geo.prism("fins", pts, "x", x1, x0 + 1.6, m["in"])
    u0, v0, u1, v1 = arts["fins"][0]
    lay = pl.layer(body.data, "art").data
    for p in body.data.polygons:
        flat = abs(p.normal.x) > 0.9
        for li in p.loop_indices:
            c = body.data.vertices[body.data.loops[li].vertex_index].co
            lay[li].uv = (
                (u0 + (u1 - u0) * 0.02, (v0 + v1) / 2)
                if flat
                else (u0 + (u1 - u0) * (0.01 + 0.98 * (c.x - x0) / (x1 - x0)), (v0 + v1) / 2)
            )
    geo.shade(body, 0.1)
    out.append(body)
    out.append(sw(geo.prism("topfin", pts, "x", x0, x0 + 0.8, m["in"]), m, arts, "white", "in"))
    for p in PIPES:
        out.append(
            sw(geo.cylinder("pipe", 3.0, x0 + 1, x0 - 2.4, "x", m["in"], q(p), 12, 0.8), m, arts, "copper", "in")
        )
        a, z = q(p)
        out.append(sw(geo.cylinder("pipe", 3.0, x1, 62, "x", m["in"], (a, z), 8), m, arts, "copper", "in"))
    for a, b, c in (((512, 92), (553, 156), (606, 100)), ((498, 596), (545, 514), (612, 552))):  # wire clips of the fan
        for u, v in ((a, b), (b, c)):
            (y0, z0), (y1, z1) = q(u), q(v)
            out.append(
                geo.tube(
                    "clip",
                    [(x0 - 1.5, y0, z0), (x0 - 3, (y0 + y1) / 2, (z0 + z1) / 2), (x0 - 1.5, y1, z1)],
                    0.6,
                    m["steel"],
                    5,
                    2,
                )
            )
    y, z = q((398, 340))
    out.append(geo.decal("tranq", 55, 16.5, (x0 - 0.05, y, z), (0, 0, -1), (0, -1, 0), m["decal"], arts["tranq"][0]))
    out.append(sw(geo.box("cold", (18, 40, 40), (70, B - 139, 317), m["in"], 1, 1), m, arts, "steel", "in"))
    # its 120 mm fan with the anti-vibration posts
    x, zc = -5.0, 337.0
    out += fan(m, arts, x, zc, B - 199, B - 174)
    return out


def fan(m, arts, x, z, y0, y1):
    from machines.c4000d_case import fan as f

    return f(m, arts, x, z, y0, y1, -1, "hub", "cfan")


def card(m, arts):
    """Reference GeForce GTX 980: backplate, board edge, shroud; its side towards the glass is the drawn picture."""
    y0, y1 = B - 290.5, B - 23.5
    x1, x0 = 73.0, -36.0
    k = m["in"]
    out = [
        sw(
            geo.box("back", (x1 - x0 - 1, y1 - y0, 2.0), ((x0 + x1) / 2, (y0 + y1) / 2, 253), k, 0.5, 1),
            m,
            arts,
            "black",
            "in",
        )
    ]
    out.append(
        sw(
            geo.box("shroud", (x1 - x0 - 6, y1 - y0 - 1, 37.5), ((x0 + x1) / 2 + 2, (y0 + y1) / 2, 215.4), k, 1, 1),
            m,
            arts,
            "grey",
            "in",
        )
    )
    out.append(geo.decal("side", y1 - y0, 40.7, (x0, (y0 + y1) / 2, 234.3), (0, -1, 0), (0, 0, 1), k, arts["card"][0]))
    # the under side: silver shroud with its window and the blower's mouth
    out.append(
        sw(
            geo.box("under", (x1 - x0 - 4, 120, 1.4), ((x0 + x1) / 2, y0 + 62, 214.2), k, 0.4, 1),
            m,
            arts,
            "silver",
            "in",
        )
    )
    out.append(sw(geo.cylinder("mouth", 33, 212.9, 214.4, "z", k, ((x0 + x1) / 2, y0 + 58), 28), m, arts, "deep", "in"))
    out.append(sw(geo.cylinder("hub", 16, 212.4, 214.4, "z", k, ((x0 + x1) / 2, y0 + 58), 20), m, arts, "black", "in"))
    # raised silver frames round the name
    for a, b in ((62, 130), (1252, 1480)):
        d0, d1 = 23.5 + (a - 62) / 5.4, 23.5 + (b - 62) / 5.4
        out.append(
            sw(
                geo.box("lug", (1.2, d1 - d0, 3), (x0 - 0.1, B - (d0 + d1) / 2, 215.4), k, 0.2, 1),
                m,
                arts,
                "silver",
                "in",
            )
        )
    return out


def wires(m, arts):
    c, out = m["black"], []
    d = 262.0
    for i, col in enumerate(("orange", "yellow", "red", "violet", "orange", "yellow", "blue", "wire", "orange", "red")):
        z = 372 - i * 4.6
        out.append(
            sw(
                geo.tube(
                    "lead",
                    [
                        (68, B - d, z),
                        (58, B - d - 3, z + 1),
                        (52, B - d - 12, z - 3),
                        (60, B - d - 20, 344 + (z - 350) * 0.35),
                        (80, B - d - 26, 338 + (z - 350) * 0.3),
                    ],
                    1.3,
                    m["in"],
                    5,
                    3,
                ),
                m,
                arts,
                col,
                "in",
            )
        )
    for i in range(6):
        e = i * 2.7
        out.append(
            geo.tube(
                "gpu",
                [
                    (-20 + e, B - 262 + e, 250),
                    (-22 + e, B - 264 + e, 262),
                    (-26 + e, B - 277 + e, 262),
                    (-28 + e / 2, B - 294 + e, 238),
                    (-22 + e / 2, B - 300 + e, 190),
                    (4 + e / 2, B - 318 + e, 150),
                    (24 + e, B - 340 + e, SHROUD - 3),
                ],
                1.35,
                c,
                5,
                4,
            )
        )
    out.append(sw(geo.box("plug", (18, 17, 9), (-13, B - 262, 248), m["in"], 0.6, 1), m, arts, "wire", "in"))
    out.append(
        geo.tube(
            "fanlead",
            [(-10, B - 182, 396), (-8, B - 184, 420), (10, B - 200, 436), (60, B - 215, 440), (79, B - 220, 432)],
            1.9,
            c,
            6,
            4,
        )
    )
    out.append(geo.tube("frontlead", [(64, B - 270, 392), (58, B - 278, 386), (78, B - 284, 360)], 1.6, c, 6, 4))
    out.append(
        geo.tube("cpulead", [(66, B - 44, 432), (60, B - 48, 446), (72, B - 70, 449), (86, B - 100, 446)], 2.6, c, 6, 4)
    )
    return out


def fitted(m, arts):
    out = [*board(m, arts), *cooler(m, arts), *card(m, arts), *wires(m, arts)]
    for ob in out:
        ob.name = "fill_" + ob.name
    return out


BAY = ((-107.0, B - 278, 128.0), (85.0, B - 30, 458.0))
