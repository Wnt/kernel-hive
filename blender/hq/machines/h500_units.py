"""Units of the H500 build that come out whole: liquid cooler, fans, power supply, leads, board of the top ports. Case frame of
h500_case.py. Sources and estimates: h500.sources.md, "Inside".
"""

import math

import geo

from machines import h500_layout as lay
from machines import h500_n7 as n7
from machines.h500_inside import disc, glow
from machines.ibm5160_boards import Kit, smooth

# --- fans -----------------------------------------------------------------------------------------------

INTO = ((1, 0, 0), (0, 0, -1), (0, 1, 0))  # lit face towards the front of the case
DOWN = ((1, 0, 0), (0, -1, 0), (0, 0, -1))  # lit face down
REAR_FAN, TOP_FAN = (-34.6, 183.0, 351.9), (0.4, 93.5, 431.0)
RAD_FANS = [(-6.0, -183.2, 205.0), (-6.0, -183.2, 325.0)]


def aer(m, arts, at, axes, light=None):
    """NZXT Aer RGB 120: a round frame with four corner blocks, a diffuser ring on the intake side, nine blades. The frame's own
    z = 0 is the lit face, the body reaches to -26."""
    k = Kit(arts, at, axes)
    n = 48
    k.at()

    def ring(r, z):
        return k._add([(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n)])

    def bands(rows, col):
        for a, b in zip(rows, rows[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                k.poly([a + i, a + j, b + j, b + i], col)

    bands([ring(55.6, -5.4), ring(55.6, -26), ring(59.6, -26), ring(59.6, -5.4)][::-1], "black")
    if not light:  # diffuser, unlit
        bands([ring(59.8, -5.4), ring(59.6, -0.6), ring(58.6, 0), ring(56.6, 0), ring(55.6, -5.4)], "whited")
    for q in range(4):  # corner blocks between the ring and the square of the screws
        t0 = math.pi / 4 + q * math.pi / 2
        c, s = math.cos(t0 - math.pi / 4), math.sin(t0 - math.pi / 4)
        out = [(59.8, 25.5), (59.8, 55), (58.2, 58.2), (55, 59.8), (25.5, 59.8)]
        arc = [(59.7 * math.cos(math.radians(d)), 59.7 * math.sin(math.radians(d))) for d in (62, 54, 45, 36, 28)]
        pts = [(x * c - y * s, x * s + y * c) for x, y in [*out, *arc]]
        k.at()
        lo, hi = k._add([(*p, -26) for p in pts]), k._add([(*p, -2.0) for p in pts])
        ln = len(pts)
        for i in range(ln):
            j = (i + 1) % ln
            k.poly([lo + i, lo + j, hi + j, hi + i], "plastic")
        k.poly([hi + i for i in range(ln)], "plastic")
        k.poly([lo + i for i in reversed(range(ln))], "plastic")
        x, y = 52.5 * c - 52.5 * s, 52.5 * s + 52.5 * c
        k.at(x, y, -1.96).tube([(3.4, 0), (3.4, 0.3), (2.2, 0.3, "hole")], "ink", "z", 12)
        k.at(x, y, -26.04, 0, 180).tube([(3.0, 0), (3.0, 0.2), (2.2, 0.2, "hole")], "ink", "z", 12)
    for i in range(9):
        a0, rows = math.tau * i / 9, []
        for j in range(5):
            t = j / 4
            r, half = 19.5 + 34.6 * t, 0.30 - 0.05 * t
            a = a0 + 0.34 * t * t
            rows.append(
                [
                    (
                        r * math.cos(a + s * half),
                        r * math.sin(a + s * half),
                        -11.6 + s * (7.4 - 2.6 * t) + 1.3 * (1 - s * s),
                    )
                    for s in (-1, 0, 1)
                ]
            )
        k.at()
        ids = [k._add([(p[0], p[1], p[2] + h) for h in (0.0, -1.0) for p in row]) for row in rows]
        for a, b in zip(ids, ids[1:], strict=False):
            for s in (0, 1):
                k.poly([a + s, b + s, b + s + 1, a + s + 1], "steelblack")
                k.poly([a + s + 4, b + s + 4, b + s + 3, a + s + 3], "steelblack")
            for s, e in ((0, 3), (5, 2)):
                k.poly([a + s, a + e, b + e, b + s], "steelblack")
        a = ids[-1]
        k.poly([a, a + 3, a + 4, a + 5, a + 2, a + 1], "steelblack")
    k.at().tube([(20.4, -23.2), (20.4, -3.4), (18.6, -2.2)], "steelblack", "z", 28)
    n7.round_print(k, "hub", 18.4, -2.15, 0.45)
    k.at().tube([(21.2, -25.9), (21.2, -23.4)], "ink", "z", 28)
    n7.round_print(k.at(0, 0, 0, 0, 180), "hublabel", 20.4, 25.96, 0.495)
    for q in range(4):  # curved arms behind the wheel
        a0 = q * math.pi / 2 + 0.5
        pts = [
            (r * math.cos(a0 + b), r * math.sin(a0 + b), -24.6)
            for r, b in ((20, 0), (32, 0.14), (45, 0.42), (56.8, 0.72))
        ]
        k.at().wire(smooth(pts, 3), 1.35, "ink", 6)
    out = [k.make("bits_aer", m["inside"])]
    if light:
        o, i = (
            [(r * math.cos(math.tau * j / 48), r * math.sin(math.tau * j / 48)) for j in range(48)]
            for r in (59.8, 55.6)
        )
        f = [(p[0] * 0.98, p[1] * 0.98) for p in o]
        g = geo.loft(
            "bits_ring",
            [
                geo.xy(o, -5.4),
                geo.xy(o, -0.8),
                geo.xy(f, 0),
                geo.xy([(p[0] * 1.02, p[1] * 1.02) for p in i], 0),
                geo.xy(i, -5.4),
            ],
            m["glow"],
            False,
            False,
        )
        glow(g, arts, light, lambda c: (math.atan2(c.y, c.x) / (2 * math.pi)) % 1.0)
        g.data.transform(k.frame)
        out.append(g)
    return out


# --- liquid cooler ---------------------------------------------------------------------------------------

RAD = (-67.0, 55.0, -157.0, -130.0, 127.0, 403.0)
ELBOWS = [(29.0, 37.0, 330.0), (29.0, 43.0, 308.6)]
HOSES = [
    [ELBOWS[0], (17, 36, 328), (5, 26, 313), (-3, 8, 290), (-9, -16, 269), (-14, -42, 264), (-19, -61, 283), (-22, -67, 325), (-22, -79, 368), (-18, -97, 392), (-12, -114, 386), (-12, -128, 385)],
    [ELBOWS[1], (16, 42, 306), (3, 31, 295), (-10, 10, 275), (-20, -14, 262.5), (-28, -42, 261), (-34, -65, 276), (-35, -76, 316), (-31, -88, 352), (-25, -103, 372), (-19, -117, 371), (-18, -128, 371)],
]  # fmt: skip


def cooler(m, arts):
    """Pump, two hoses and radiator of the Kraken X52: one closed loop that is never taken apart."""
    k = n7.frame(arts)
    n7.on(k, lay.CPU[0], lay.CPU[1])
    k.tube([(27, 8.4), (27, 10.6)], "copper", "z", 40)
    keep = k.m
    k.m = keep @ geo.Matrix.Translation((0, 0, 8.36)) @ geo.Matrix.Rotation(math.pi, 4, "Y")
    n7.round_print(k, "cold", 27, 0, 0.499, 40)
    k.m = keep
    k.tube(
        [
            (33, 9.6),
            (36.4, 11.4),
            (36.4, 24.6),
            (38.6, 25.4),
            (38.6, 28.4),
            (37.2, 28.6),
            (37.2, 30.0),
            (39.4, 30.2),
            (40.2, 31),
            (40.2, 46.6),
            (39.2, 48.8),
            (36, 48.8),
        ],
        "black",
        "z",
        44,
    )
    for i in range(16):  # teeth of the bayonet ring
        t = math.tau * i / 16
        k.m = keep @ geo.Matrix.Rotation(t, 4, "Z")
        k.box(3.0, 7.6, 3.2, "ink", x=36.6, z=9.6, floor=True)
    for a, b in lay.HOLES:  # ears of the mounting ring with their nuts
        dx, dy = a - lay.CPU[0], lay.CPU[1] - b
        k.m = keep @ geo.Matrix.Rotation(math.atan2(dy, dx), 4, "Z")
        r = math.hypot(dx, dy)
        k.box(r - 33, 12.4, 2.8, "plastic", x=(r + 33) / 2, z=10.8, floor=True)
        k.box(8, 26, 2.8, "plastic", x=36, z=10.8, floor=True)
        k.m = k.m @ geo.Matrix.Translation((r, 0, 0))
        k.tube([(6.8, 10.8), (6.8, 13.6)], "plastic", "z", 16)
        k.tube([(4.6, 13.7), (4.6, 22), (3.8, 23.4), (1.4, 23.4), (1.4, 21, "hole")], "steelblack", "z", 14)
    out = []
    c = n7.spot(*lay.CPU)
    out.append(disc(m, arts, "g_pump", 38.2, "x", c[0] - 48.95, c[1:], "glow", (-1, 0, 0), (0, -1, 0), (0, 0, 1), 39.0))
    # block with the two swivelling elbows
    k.m = geo.Matrix.Identity(4)

    def f(x0, x1, y0, y1, z0, z1, col):
        return k.at0((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, floor=True)

    def at0(x, y, z):
        k.m = geo.Matrix.Translation((x, y, z))
        return k

    k.at0 = at0
    f(43, 60, 44.6, 56, 300, 339, "black")
    for e in ELBOWS:
        at0(47.5, e[1], e[2]).tube([(4.4, 9 if e is ELBOWS[0] else 4), (4.4, -1)], "ink", "y", 12)
        at0(0, e[1], e[2]).tube([(4.6, 51.5), (4.6, 44)][::-1], "ink", "x", 12)
        at0(0, e[1], e[2]).tube([(7.6, 28), (8.2, 29), (8.2, 42.4), (7.0, 44)], "plastic", "x", 16)
    out += [geo.tube("hose", h, 6.0, m["cable"], 10, 4) for h in HOSES]
    x0, x1, y0, y1, z0, z1 = RAD
    for e in ((-12, 385), (-18, 371)):
        at0(e[0], 0, e[1]).tube([(8.0, -115.6), (8.0, -126.4), (5.0, -127), (5.0, -130)][::-1], "plastic", "y", 16)
    # radiator: a tank at each end, side plates with folded corners, the core between them
    f(x0 + 1.6, x1 - 1.6, y0 + 0.6, y1 - 0.6, z1 - 21, z1, "black")
    f(x0 + 1.6, x1 - 1.6, y0 + 0.6, y1 - 0.6, z0, z0 + 14, "black")
    for x in (x0, x1 - 1.6):
        f(x, x + 1.6, y0, y1, z0 + 9, z1 - 16, "black")
    ident = geo.Matrix.Identity(4)
    k.m = ident
    a, b, c_, d = x0 + 3, x1 - 3, z0 + 14, z1 - 21
    k.quad([(a, y0 + 1.2, c_), (b, y0 + 1.2, c_), (b, y0 + 1.2, d), (a, y0 + 1.2, d)], "core")
    k.quad([(b, y1 - 1.2, c_), (a, y1 - 1.2, c_), (a, y1 - 1.2, d), (b, y1 - 1.2, d)], "core")
    for y, s in ((y0, 1), (y1, -1)):  # flanges: straight at the long sides, wider at the corners and in the middle
        for sx, edge in ((1, x0), (-1, x1)):
            lo, hi = sorted((y, y + s * 1.2))
            f(*sorted((edge, edge + sx * 5)), lo, hi, z0 + 9, z1 - 16, "black")
            for za, zb in ((z0 + 9, z0 + 28), (z1 - 36, z1 - 16), (257, 277)):
                f(*sorted((edge, edge + sx * 12.6)), lo, hi, za, zb, "black")
            for z in (z0 + 18, z1 - 26, 263, 271):
                at0(edge + sx * 8, y, z).tube(
                    [(1.9, 0.06), (1.9, -0.06), (0.9, -0.06)] if s > 0 else [(1.9, -0.06), (1.9, 0.06), (0.9, 0.06)],
                    "tind",
                    "y",
                    10,
                )
    k.m = ident
    h = 275 / 2
    m0, m1 = 265 - h + 11, 265 + h - 18
    for x, s in ((x0 - 0.06, -1), (x1 + 0.06, 1)):  # the plates' prints, as on the closed model
        q = [(x, y1 - 0.4, m1), (x, y1 - 0.4, m0), (x, y0 + 0.4, m0), (x, y0 + 0.4, m1)]
        k.quad(q[::-1] if s > 0 else q, "radside") if s < 0 else k.quad(
            [(x, y0 + 0.4, m0), (x, y1 - 0.4, m0), (x, y1 - 0.4, m1), (x, y0 + 0.4, m1)],
            (*k.uv["black"], *k.uv["black"]),
        )
    return [k.make("bits_cooler", m["inside"]), *out]


# --- power supply ------------------------------------------------------------------------------------------

PSU = (-75.6, 74.4, 61.5, 211.5, 28.6, 114.6)


def supply(m, arts, rear):
    x0, x1, y0, y1, z0, z1 = PSU
    body = geo.box("supply", (150, 150, 86), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["black"], 1.0, 1)
    k = Kit(arts)
    k.at().quad([(x0, y0 - 0.06, z0), (x1, y0 - 0.06, z0), (x1, y0 - 0.06, z1), (x0, y0 - 0.06, z1)], "psusockets")
    k.quad([(x0, y1, z0 - 0.06), (x1, y1, z0 - 0.06), (x1, y0, z0 - 0.06), (x0, y0, z0 - 0.06)], "psufan")
    xm, ym, w, h, z = -0.6, 143, 129 / 2, 31, z1 + 0.06
    k.quad([(xm - w, ym - h, z), (xm + w, ym - h, z), (xm + w, ym + h, z), (xm - w, ym + h, z)], "psulabel")
    for x in (-64, 63):
        for y in (68, 205):
            k.at(x, y, z1).tube([(3.2, 0.05), (2.6, 0.8), (1.0, 0.8), (1.0, 0.4, "hole")], "steelblack", "z", 12)
    return [body, k.make("bits_psu", m["inside"]), *rear]


# --- leads -------------------------------------------------------------------------------------------------


def bundle(k, n, pts, r=1.15, pitch=2.5, per=3):
    """`n` black wires side by side through points."""
    side = max(1, round(math.sqrt(n * 1.6)))
    path = smooth(pts, per)
    last = len(path) - 1
    rows = [[] for _ in range(n)]
    u = None
    for j, p in enumerate(path):
        d = (path[min(j + 1, last)] - path[max(j - 1, 0)]).normalized()
        if u is None:
            u = d.cross(geo.Vector((0.2, 0.3, 1))).normalized()
        u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        for i in range(n):
            a, b = i % side - (side - 1) / 2, i // side - ((n - 1) // side) / 2
            w = 0.3 * math.sin(i * 2.4 + j * 0.9)
            rows[i].append(p + u * (a + w) * pitch + v * (b + w * 0.7) * pitch)
    for i, q in enumerate(rows):
        k.at().wire(q, r, "sleeveb" if i % 3 else "sleeve", 4)


def bx(k, x0, x1, y0, y1, z0, z1, col, top=None):
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, top=top, floor=True)


ENDS = {"atx": (88.0, -82.0, 258.0), "eps": (88.0, 170.0, 356.0), "gpu": (44.0, 26.0, 66.0)}


def loom(m, arts):
    """Leads of the power supply up to where they turn towards their plugs, with the plugs in the supply itself."""
    k = Kit(arts)
    for x0, x1, z in ((-47.6, 14.2, 84.7), (15.2, 50.0, 84.7), (15.2, 33.0, 56.7), (-47.4, -33.4, 56.7)):
        bx(k, x0 + 0.5, x1 - 0.5, 46, 61.2, z - 4.4, z + 4.4, "ink")
        bx(k, (x0 + x1) / 2 - 2.4, (x0 + x1) / 2 + 2.4, 50, 61, z + 4.4, z + 6.4, "ink")
    bundle(
        k,
        20,
        [
            (-17, 46, 84.7),
            (-12, 32, 80),
            (18, 12, 62),
            (62, -4, 58),
            (84, -20, 82),
            (88, -44, 130),
            (88, -66, 190),
            (88, -80, 232),
            ENDS["atx"],
        ],
    )
    bundle(
        k,
        8,
        [
            (33, 46, 84.7),
            (40, 34, 82),
            (62, 36, 74),
            (84, 44, 100),
            (88, 66, 150),
            (88, 112, 214),
            (88, 152, 276),
            (88, 168, 326),
            ENDS["eps"],
        ],
    )
    bundle(k, 14, [(24, 46, 56.7), (27, 38, 54), (36, 30, 56), ENDS["gpu"]])
    bundle(
        k, 4, [(-40, 46, 56.7), (-40, 30, 50), (-20, 10, 40), (30, 6, 36), (60, 12, 38)], r=1.3
    )  # spare drive string, tied back
    for at, r in (((88, -57, 162), 10), ((88, 90, 183), 7.5)):
        k.at(*at).box(r * 1.7, r * 1.9, 3.0, "ink", floor=True)
    x, y, z = ENDS["atx"]  # shrunk sleeves where the loose ends begin
    bx(k, x - 7, x + 6.4, y - 9.6, y + 9.6, z - 14, z + 2, "ink")
    x, y, z = ENDS["eps"]
    bx(k, x - 4.4, x + 4.4, y - 7.4, y + 7.4, z - 14, z + 2, "ink")
    x, y, z = ENDS["gpu"]
    k.at(x, y, z, 0, 40).box(17, 10, 12, "ink", z=-10, floor=True)
    return [k.make("bits_loom", m["inside"])]


def plug_atx(m, arts):
    k = n7.frame(arts)
    a, b = lay.ATX
    n7.on(k, a, b).box(9.4, 51.6, 15.0, "ink", z=12.8, floor=True)
    k.box(3.4, 7, 13, "ink", x=6.6, z=7.0, floor=True)
    for i in range(12):
        for s in (-1, 1):
            k.at(a + s * 2.1, lay.H - b + (i - 5.5) * 4.2, 27.8).box(3.2, 3.2, 1.2, "steelblack")
    return [k.make("bits_plugatx", m["inside"])]


def plug_eps(m, arts):
    k = n7.frame(arts)
    a, b = lay.ATX12
    n7.on(k, a, b).box(17.4, 8.4, 13.4, "ink", z=12.8, floor=True)
    k.box(5, 2.2, 10, "ink", y=-5.0, z=8.0, floor=True)
    for i in range(4):
        for s in (-1, 1):
            k.at(a + (i - 1.5) * 4.2, lay.H - b + s * 2.0, 26.2).box(3.2, 3.2, 1.2, "steelblack")
    return [k.make("bits_plugeps", m["inside"])]


def plug_gpu(m, arts):
    from machines import h500_gpu as gpu
    from machines import h500_gpuart as ga

    k = gpu.frame(arts)
    for px, py, n in ga.POWER:
        x, _ = ga.G(px, py)
        k.at(x, ga.HIGH - 9.4, 1.3).box(n * 4.2 + 0.6, 15.0, 8.6, "ink", floor=True)
        for i in range(n):
            for s in (-1, 1):
                k.at(x + (i - (n - 1) / 2) * 4.2, ga.HIGH - 1.3, 5.6 + s * 2.1).box(
                    3.0, 1.4, 3.0, "steelblack", z=-1.5, floor=True
                )
    return [k.make("bits_pluggpu", m["inside"])]


def plug_front(m, arts, i):
    a, b, n, pitch = lay.PLUGS[i]
    k = n7.frame(arts)
    w = n * pitch + (2.8 if i == 1 else 0.4)
    n7.on(k, a, b).box(w, 2 * pitch + 0.8, 11.4 if i != 1 else 9.0, "ink", z=9.0 if i == 1 else 3.4, floor=True)
    if i == 1:
        k.box(12, 6, 4, "plastic", z=18.0)
    return [k.make("bits_plugfront", m["inside"])]


FRONT_END, PORT_END = (76.0, -26.0, 92.0), (84.0, -176.0, 404.0)


def front_loom(m, arts):
    """The leads of the top ports, down behind the tray to the floor."""
    k = Kit(arts)
    path = [
        PORT_END,
        (88, -168, 380),
        (88.5, -158, 320),
        (88, -150, 240),
        (88, -136, 170),
        (87, -112, 118),
        (85, -72, 98),
        FRONT_END,
    ]
    for d, r in ((-4.0, 2.7), (1.4, 1.7), (5.2, 1.5)):
        k.at().lead(
            [(p[0], p[1] + d, p[2] + (d * 0.4 if p[2] < 110 else 0)) for p in path],
            r,
            "sleeveb" if d < 0 else "sleeve",
            7,
            4,
        )
    for z, y in ((300, -156), (150, -128)):
        k.at(88.4, y, z).box(8, 15, 3, "ink", floor=True)
    return [k.make("bits_front", m["inside"])]


def ports(m, arts, shells):
    """Board behind the top ports: printed board, housings under the closed model's shells, the power button's switch."""
    k = Kit(arts)
    x0, x1, y0, y1, z = -22.0, 79.0, -198.0, -175.0, 438.6
    bx(k, x0, x1, y0, y1, z - 1.6, z, "pcbk")
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    k.at().quad([(*p, z + 0.03) for p in c], "ports")
    k.quad([(c[i][0], c[i][1], z - 1.63) for i in (1, 0, 3, 2)], "ports_b")
    y = -186.5
    for v in (59, 75):
        bx(k, 105 - v - 3.6, 105 - v + 3.6, y - 7, y + 7, z, 452.0, "ink")
    for v in (89.5, 104.5):
        bx(k, 105 - v - 5, 105 - v + 5, y - 5.8, y + 5.8, z, 455.4, "ink")
    bx(k, 66.4 - 6, 66.4 + 6, y - 6, y + 6, z, z + 6, "ink")
    k.at(66.4, y, z).tube([(3.4, 6), (3.4, 12), (2.6, 13)], "whited", "z", 14)
    k.at(-12.5, y, z).tube([(1.2, 0), (1.2, 17.6)], "whited", "z", 8)
    for x in (62, 30, 0):
        bx(k, x - 6, x + 6, y - 4, y + 4, z - 5.6, z - 1.6, "ink")
    return [*shells, k.make("bits_ports", m["inside"])]
