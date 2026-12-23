"""What shows through the glass: the builder's parts, all fill_ objects. ASUS Maximus VI Formula, Gelid Tranquillo Rev.3,
one red memory module, GeForce GTX 980 with its shroud, laid out as in the straight picture of the built case.

`d` is mm from the rear plane, z mm from the desk; the board lies on x = 80 and its parts rise towards the glass."""

import math

import geo
import pipeline as pl
from machines import c4000d_board as bd
from machines.c4000d_case import B, sw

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
# Its reach from the processor (x 71.6) to the pipe ends is 153.5 mm; stack, gap under it and fan height after a photo of the Rev.3 from behind.
STACK, FAN_X = (-77.9, 29.0), -20.0
PIPES = ((370, 183), (420, 182), (331, 220), (460, 219), (334, 468), (466, 465), (375, 505), (426, 502))


def fin_at(p):
    """Pixel of the enlarged photo -> (y, z)."""
    return B - (106 + (p[0] - 265) * 0.244), 401 - (p[1] - 85) * 0.246


def cooler(m, arts):
    q = fin_at
    pts = [q(p) for p in FIN]
    x0, x1 = STACK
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
        pts = [(q(p)[0] + 3 * math.cos(t * math.pi / 6), q(p)[1] + 3 * math.sin(t * math.pi / 6)) for t in range(12)]
        out.append(sw(geo.prism("pipe", pts, "x", x0 + 0.5, x0 - 2.4, m["in"], 0.8, 1), m, arts, "copper", "in"))
        a, z = q(p)
        out.append(sw(geo.cylinder("pipe", 3.0, x1, 62, "x", m["in"], (a, z), 6), m, arts, "copper", "in"))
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
    out.append(geo.decal("tranq", 57.2, 23.9, (x0 - 0.05, y, z), (0, 0, -1), (0, -1, 0), m["decal"], arts["tranq"][0]))
    out.append(sw(geo.box("cold", (18, 40, 40), (70, B - 139, 317), m["in"], 1, 1), m, arts, "steel", "in"))
    # its 120 mm fan with the anti-vibration posts
    x, zc = FAN_X, 337.0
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
    # moulded lip at the shroud's lower rear corner, and the small one under its front corner
    for d0, d1, z0, h in ((23.5, 36.1, 215.4, 3.0), (285.8, 290.2, 213.4, 6.0)):
        lip = geo.box("lug", (1.2, d1 - d0, h), (x0 - 0.1, B - (d0 + d1) / 2, z0), k, 0.5, 1)
        out.append(sw(lip, m, arts, "mid", "in"))
    return out


def gpu_leads(m, arts):
    """Two plugs in the side of the card. The front one's leads sweep rearward outside the other's; all eight then hang as a ribbon."""
    out = []
    for d in (255.0, 270.5):
        out.append(sw(geo.box("plug", (11, 13, 10), (-41.5, B - d, 234), m["in"], 0.6, 1), m, arts, "wire", "in"))
        out.append(sw(geo.box("plug", (6, 5, 1.6), (-41, B - d, 244), m["in"], 0.3, 1), m, arts, "wire", "in"))
    # middle of the ribbon (x, d, z) and the direction of its width
    path = (((-51, 253, 222), (0, 1, 0)), ((-47.5, 264, 206), (0, 0.86, 0.51)), ((-40, 272, 187), (0, 0.92, 0.38)), ((-18, 284, 161), (0.1, 0.86, 0.5)),
            ((12, 302, 143.5), (0.5, 0.55, 0.66)), ((33, 328, 134.5), (0.83, 0.1, 0.55)), ((36, 350, 130.6), (1, 0, 0.12)), ((36, 358, 121), (1, 0, 0)),
            ((36, 361, 98), (1, 0, 0)), ((36, 361, 62), (1, 0, 0)))  # fmt: skip
    for i in range(8):
        e = (i - 3.5) * 2.6
        tail = []
        for n, (c, w) in enumerate(path):
            a, b = path[max(n - 1, 0)][0], path[min(n + 1, len(path) - 1)][0]
            run = geo.Vector(b) - geo.Vector(a)
            w = geo.Vector(w) - run * (geo.Vector(w).dot(run) / run.dot(run))  # square to the way it runs
            tail.append(tuple(geo.Vector(c) + w.normalized() * e))
        if i > 3:
            d = 250.9 + 2.75 * (i - 4)
            head = [(-46, d, 239), (-51, d + 0.5, 237.5), (-53.2, d + 1.2, 231)]
        else:
            j = 3 - i
            d, x = 266.4 + 2.75 * j, -58 - 2.7 * j
            z = 241.5 - 2.6 * j
            head = [(-46, d, 239), (-52 - 1.5 * j, d - 0.4 + 0.3 * j, 239.6 - 0.8 * j), (x, d - 7 - 2 * j, z), (x, 256 - 1.5 * j, z - 0.8),
                    (x + 1.5, 249.5 - 2.4 * j, z - 3.5), (-54.5 - 0.6 * j, 250.6 - 2.6 * j, 229)]  # fmt: skip
        out.append(geo.tube("gpu", [(x, B - d, z) for x, d, z in (*head, *tail)], 1.2, m["black"], 5, 2))
    return out


def wires(m, arts):
    c, out = m["black"], gpu_leads(m, arts)
    # the board's main lead: ten colours that run into a black sleeve, which goes in under the cable cover
    for i, col in enumerate(("orange", "yellow", "red", "violet", "orange", "yellow", "blue", "wire", "orange", "red")):
        z, b = 344 - i * 5.1, 5.8 - 2.9 * (i // 2)
        if i % 2:  # the socket's rear column: these pass over the others
            pts = [
                (68, 258.5, z),
                (57, 260, z),
                (52.5, 265, 0.5 * z + 0.5 * (303 + b)),
                (54.8, 272, 303 + b),
                (58.8, 280, 300 + b),
            ]
        else:
            pts = [
                (68, 265.5, z),
                (62, 266.2, z),
                (58.2, 268.5, 0.5 * z + 0.5 * (303 + b)),
                (58.8, 273, 303 + b),
                (62.6, 281, 300 + b),
            ]
        out.append(sw(geo.tube("lead", [(x, B - d, z) for x, d, z in pts], 1.1, m["in"], 5, 2), m, arts, col, "in"))
    pts = [(60.2, 276.5, 301), (65, 289, 293), (71, 303, 282), (84, 315, 270), (97, 320, 264)]
    out.append(geo.tube("sleeve", [(x, B - d, z) for x, d, z in pts], 7.6, c, 11, 3))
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
    pts = [(64, 270, 392), (60, 279, 380), (63, 290, 345), (72, 303, 318), (96, 316, 306)]
    out.append(geo.tube("frontlead", [(x, B - d, z) for x, d, z in pts], 1.6, c, 6, 4))
    pts = [(66, 44, 432), (60, 48, 446), (62, 76, 450), (74, 99, 447), (88, 112, 441.5), (96, 116, 440)]
    out.append(geo.tube("cpulead", [(x, B - d, z) for x, d, z in pts], 2.6, c, 6, 4))
    # what is under the shroud's holes: the supply's top, in the dark
    under = [(x, B - d, 119) for x, d in ((-90, 36), (50, 36), (50, 290), (-90, 290))]
    out.append(geo.face("dark", under, (0, 0, 1), m["bore"]))
    return out


def fitted(m, arts):
    out = [*board(m, arts), *cooler(m, arts), *card(m, arts), *wires(m, arts)]
    for ob in out:
        ob.name = "fill_" + ob.name
    return out


BAY = ((-107.0, B - 278, 128.0), (81.0, B - 30, 458.0))
