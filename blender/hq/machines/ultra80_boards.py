"""Circuit boards inside the Sun Ultra 80, what stands on them, and what is shaped round them: processor modules with their cover
plates, shroud, air guide, memory riser, DC-to-DC converter. Places: ultra80_layout.py. Sources: ultra80.sources.md, "Inside"."""

import math

from machines import ultra80_frame as fr
from machines import ultra80_inart as inart
from machines import ultra80_layout as lay

MAIN = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # a to the front, h up, parts look to the open side
DOWN = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # a to the front, h to the open side, parts look down
UP = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # a to the rear, h to the open side, parts look up
MAIN_AT = (lay.FACE, lay.A0, lay.H0)
SHROUD = (-109.5, -9.0, 3.4, 195.0, 142.0, 328.0)  # x, y, z limits


def sheet(k, b, pts=None):
    """Board 1.6 mm thick, printed on both sides; component side at n = 0."""
    k.at()
    pts = pts or b.points or outline(b)
    for z, name in ((0.0, b.name), (-1.6, b.name + "_b")):
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (x / b.w if z == 0 else 1 - x / b.w), v0 + (v1 - v0) * y / b.h) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbd")


def outline(b):
    """Rectangle whose lower edge steps back beside the contacts."""
    if not b.edge:
        return [(0, 0), (b.w, 0), (b.w, b.h), (0, b.h)]
    pts = [(0, 10)]
    for x0, x1 in b.edge:
        pts += [(x0, 10), (x0, 0.8), (x0 + 0.8, 0), (x1 - 0.8, 0), (x1, 0.8), (x1, 10)]
    return [*pts, (b.w, 10), (b.w, b.h), (0, b.h)]


def stand(k, b):
    """Everything that rises from the board."""
    for i in b.items:
        kind, a, h, w, d, z = (i[q] for q in ("kind", "a", "h", "w", "d", "z"))
        k.at(a, h, 0)
        if kind == "box":
            name = f"ic:{b.name}:{i['text'][-1]}" if i["text"] else None
            k.box(w, d, z, i["col"], top=name, taper=0.25 if z < 4 else 0)
        elif kind == "lid":  # processor under the heat sink
            k.box(w + 8, d + 8, 2, "ivory")
            k.box(w, d, z - 2, i["col"], z=2)
        elif kind == "lidded":
            k.box(w, d, 0.8, i["col"], z=z - 0.8, top="lidded", taper=0.3)
        elif kind == "pin":
            for q in (0, 1.6):
                k.box(3.4, 0.5, 0.5, "pin", y=q / 2, z=1.5 + 3 * q)
        elif kind == "pci":
            k.box(w, d, z, i["col"], top="slot_" + i["col"])
        elif kind == "dimm":
            k.box(w - 14, d, z, "ivory", top="slot_dimm")
            for s in (-1, 1):  # ends with the ejectors
                k.box(7, d, z + 5, "ivory", x=s * (w / 2 - 3.5))
                k.box(4, 4.6, z + 13, "ivory", x=s * (w / 2 + 0.6))
        elif kind == "can":
            r = w / 2
            k.tube(
                [(r * 0.95, 0), (r, 0.8), (r * 0.94, 1.5), (r, 2.1), (r, z - 0.5), (r * 0.86, z, "captop")],
                i["col"],
                "z",
                14 if r > 4 else 10,
            )
        elif kind == "coil":
            for j in range(12):
                t = 2 * math.pi * j / 12
                k.at(a + w * 0.32 * math.cos(t), h + w * 0.32 * math.sin(t), 0.2, math.degrees(t)).box(
                    w * 0.34, 3.0, z, "copper", taper=0.9
                )
        elif kind == "power":
            n, p = i["n"], w / i["n"]
            k.box(w + 1.4, d, 1.6, i["col"])
            for s in (-1, 0, 1) if i["rows"] == 2 else (-1, 1):
                k.box(w + 1.4, 0.9, z, i["col"], y=s * (d - 0.9) / 2)
            for j in range(n + 1):
                k.box(0.9, d, z, i["col"], x=(j - n / 2) * p)
            for j in range(n):
                for s in (-1, 1) if i["rows"] == 2 else (0,):
                    k.box(1, 1, z - 3, "gold", x=(j - (n - 1) / 2) * p, y=s * d / 4)
        elif kind == "header":
            k.box(w, d, 2.4, "black")
            n = i["n"]
            for j in range(n):
                for s in (-1.27, 1.27):
                    t = (j - (n - 1) / 2) * 2.54
                    k.box(0.64, 0.64, z, "gold", **({"x": t, "y": s} if w > d else {"x": s, "y": t}))
        elif kind == "nvram":
            k.box(w, d, 6, "black")
            k.box(w - 4, d - 4, z - 6, "chip", z=6, top="nvram")
    k.at()
    for a, h, t, col in b.small:
        if col == "pad":
            continue
        k.box(*((1, 1.5) if t == 0 else (1.5, 1)), 0.7, col, x=a, y=h)  # its solder is in the board's picture


def board(s, b, origin, axes, name, more=None):
    k = s.kit(origin, axes)
    sheet(k, b)
    stand(k, b)
    if more:
        k.at()
        more(k)
    return fr.done(k, s, name)


def mainboard(s):
    return [board(s, lay.main(), MAIN_AT, MAIN, "main")]


def module(k):
    """200-pin memory module in its own frame: 152 long, 53 high, middle of the contact edge at the origin."""
    k.bx(-76, 76, 0, 53, -0.65, 0.65, "pcbg", zp="dimm_f", zn="dimm_r")
    for q, (a, b) in ((1, (0.65, 1.8)), (-1, (-1.8, -0.65))):
        for i in range(10):
            for h in (39, 19):
                if h == 19 and i in (4, 5):
                    continue
                x = (-64 + 14.2 * i) * q
                k.bx(x - 5.2, x + 5.2, h - 8, h + 8, a, b, "chip", **{"zn" if q > 0 else "zp": None})
    k.quad([(-73.5, 34, 1.9), (-55.5, 34, 1.9), (-55.5, 47, 1.9), (-73.5, 47, 1.9)], "dimmlabel")


def flat(k, pts, n0, n1, col):
    """Outline in (a, h) between two heights over the board."""
    n = len(pts)
    a, b = k._add([(x, y, n0) for x, y in pts]), k._add([(x, y, n1) for x, y in pts])
    k.poly([b + i for i in range(n)], col)
    k.poly([a + i for i in range(n)][::-1], col)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i], col)


def riser(s):
    b = lay.riser()

    def more(k):
        for a in (61, 168):  # plugs
            k.bx(a - 45, a + 45, -5, 3, -4.0, 2.0, "black")
        k.bx(24, 192, 46.4, 48.4, 0, 7, "alu")  # stiffening bar
        for a in (30, 82, 132, 188):
            k.at(a, 43.4, 0).tube([(3, 0), (3, 1.2), (1.8, 2)], "steel", "z", 10)
        k.at()
        for h in (67, 97):  # ties round the capacitors
            k.bx(195.6, 210.4, h - 14.6, h + 14.6, 22, 24, "nylon")
        k.bx(105.4, 111.4, 44, 113, -6.6, -1.6, "purple")  # strip on the solder side, resting on the shroud
        for q in (0, 1):  # green brackets with their captive screws
            k.at()
            f = lambda a, q=q: 228 - a if q else a  # noqa: E731
            pts = [(f(12), 104), (f(-18), 104), (f(-18), 96), (f(-1), 62), (f(12), 62)]
            flat(k, pts if not q else pts[::-1], 0, 7, "green")
            flat(k, pts if not q else pts[::-1], -7, -1.6, "green")
            for h in (68, 90):
                k.at(f(7), h, 7).tube([(1.9, 0), (1.9, 0.6)], "steel", "z", 8)
            k.at(f(-10), 104, 0, 0, 0, -90).tube(
                [(5.2, 0), (6.8, 0.4), (6.8, 9), (6.0, 10), (3.4, 10), (3.2, 9)], "aludark", "z", 16
            )
            k.at(f(-10), 70, 0, 0, 0, -90).tube([(2.4, 0), (2.4, 26)], "aludark", "z", 8)
        k.at()

    return [board(s, b, (-2, lay.RISER_Y, lay.RISER_Z), UP, "riser", more)]


def riser_memory(s):
    k = s.kit((0, 0, 0), MAIN)
    for x in lay.RISER_X:
        k.frame.translation = (x, 110, lay.RISER_Z + 3)
        k.at()
        module(k)
    return [fr.done(k, s, "ram_riser")]


def board_memory(s):
    k = s.kit((0, 0, 0), UP)
    for z in lay.DIMM_Z:
        k.frame.translation = (lay.FACE - 3, lay.A0 - lay.DIMM_A, z)
        k.at()
        module(k)
    return [fr.done(k, s, "ram_board")]


def slab(k, pts, h0, h1, col, side):
    """Outline in (a, n) between two heights h; its face at h1 looks to the open side."""
    n = len(pts)
    a, b = k._add([(x, h0, z) for x, z in pts]), k._add([(x, h1, z) for x, z in pts])
    k.poly([b + i for i in range(n)][::-1], col)
    k.poly([a + i for i in range(n)], side)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + j, a + i, b + i, b + j], side)


def processor(s, i):
    """UltraSPARC II module i: board, black heat sinks on both sides, cream cover with its two wedge-shaped slits, extraction levers."""

    def more(k):
        for h in (34, 70):  # two controllers under flat black heat sinks of four layers
            for j in range(4):
                k.bx(32, 64, h - 17, h + 17, 3.2 + 3.4 * j, 5.2 + 3.4 * j, "sink")
            k.bx(40, 56, h - 8, h + 8, 3, 14, "sink")
        k.bx(67, 144, 14, 94, 5.2, 8.6, "sink")
        for j in range(21):  # tall fins, every second one also over the wider half towards the controllers
            h = 14 + j * 3.94
            k.bx(94 if j % 2 else 67, 144, h, h + 1.2, 8.6, 27, "sink", zn=None)
        for a in (90, 134):
            for h in (32, 76):
                k.at(a, h, 0).tube([(4, 20), (4, 28.4), (3, 28.8)], "aludark", "z", 10)
        k.at()
        k.bx(67, 144, 14, 94, -3.4, -1.6, "sink")  # finned plate on the solder side
        for j in range(21):
            h = 14 + j * 3.94
            k.bx(67, 144, h, h + 1.6, -5.6, -3.4, "sink", zp=None)
        k.at()
        # plate: two wings and the tongue between them
        slab(k, [(97.5, -1), (154, -1), (154, 33.5), (92.8, 33.5), (92.8, 27)], 108.5, 111, "platecream", "plateedge")
        slab(k, [(-4, -1), (51.5, -1), (56.2, 27), (56.2, 33.5), (-4, 33.5)], 108.5, 111, "platecream", "plateedge")
        slab(k, [(56.2, 30), (92.8, 30), (92.8, 33.5), (56.2, 33.5)], 108.5, 111, "platecream", "plateedge")
        slab(k, [(57.5, -5), (91.5, -5), (91.5, 30), (57.5, 30)], 108.5, 111, "platecream", "plateedge")
        k.bx(-4, 154, 96, 108.5, 31.6, 33.5, "plateedge")  # roof of the cover, open at both ends for the air
        k.bx(2, 148, 11, 96, 30.6, 32.4, "plateedge")
        k.bx(2, 148, 11, 12.6, 9, 31.6, "plateedge")
        for a in (2, 146):
            k.bx(a, a + 2, 84, 108.5, 0, 33, "plateedge")
        for q in (-1, 1):  # levers, closed: they lie under the wings and hook into the shroud
            a0, a1 = sorted((75 + q * 26, 75 + q * 76))
            k.bx(a0, a1, 101, 110, -6.4, -2.2, "black")
            a0, a1 = sorted((75 + q * 58, 75 + q * 76))
            k.bx(a0, a1, 94, 110.4, -6.4, 0.6, "black")

    return [board(s, lay.cpu(), (3.0, 28, lay.CPU_Z[i]), UP, f"cpu{i}", more)]


def shroud(s, col="purple"):
    """Plastic frame round the four modules, screwed to the main board, with an opening for each."""
    x0, x1, y0, y1, z0, z1 = SHROUD
    k = s.kit()
    k.bx(x0, x1, y0 + 14, y1 - 12, z1 - 2.4, z1, col)
    oval = [(-95, -39, 66, 138, 27)]  # shelf and floor have an oval opening each
    out = [
        s.plate((x0, x1, y0 + 14, y1 - 12), "z", z0, z0 + 2.4, oval, col, "floor"),
        s.plate(
            (
                x0 + 2,
                x1,
                24,
                178,
            ),
            "z",
            235.6,
            237.8,
            oval,
            col,
            "shelf",
        ),
    ]
    for a, b in ((y0, 20.4), (182.4, y1 - 6)):  # uprights beside the modules
        k.bx(x0, x0 + 3, a, b, z0, z1, col)
        k.bx(x0 + 3, x1, *((a, a + 2.4) if a < 50 else (b - 2.4, b)), z0, z0 + 5, col)
        k.bx(x0 + 3, x1, *((a, a + 2.4) if a < 50 else (b - 2.4, b)), z1 - 5, z1, col)
        for z in lay.CPU_Z:  # guides for the boards' edges
            e = (17.6, 24.0) if a < 50 else (178.0, 184.8)
            k.bx(-92, x1, *e, z - 4.8, z - 2.2, col)
            k.bx(-92, x1, *e, z + 0.6, z + 3.2, col)
            k.bx(-92, x1, *((17.6, 19.2) if a < 50 else (183.2, 184.8)), z - 4.8, z + 3.2, col)
    for a, b in ((146, 178), (196, 232), (244, 278), (292, 328)):  # scalloped rear edge
        k.bx(x0, x0 + 3, y1 - 6, y1, a, b, col)
        k.bx(x0 + 3, x0 + 12, y1 - 1.6, y1, a, b, col)
    k.bx(x0 - 1, x0 + 2, y0, y1 - 6, 235.2, 238.2, col)  # edge of the shelf between the middle modules
    for z in (186.0, 281.4):
        k.bx(x0, x0 + 6, y0, y1 - 6, z, z + 2, col)
    for y in (12, 100, 186):  # ribs and screw posts
        for z in (z0, z1):
            c = (
                (z, z + 7) if z == z0 else (z - (3 if y == 100 else 7), z)
            )  # the fourth module slides out close under it
            k.bx(x0 + 1, x0 + 4, y - 4, y + 4, *c, "purplelight")
    for z in (z0 + 30, z0 + 92, z0 + 160):
        k.at(x0, 12, z, 0, -90).tube([(3.4, 0), (3.4, 1.2), (1.6, 1.6)], "steel", "z", 10)
    k.at()
    return [*out, fr.done(k, s, "shroud")]


def air_guide(s, col="purple"):
    """Funnel between the processors' fan and the shroud: square at the modules, round at the fan."""
    k = s.kit()
    x0, x1, _, _, z0, z1 = SHROUD
    x0, cx, cz, r, n = x0 + 0.6, fr.FAN_X, fr.FANS[0], 55.0, 40
    rows = []
    for q in range(9):
        t = q / 8
        e = t  # flat faces, as the photos show
        y = 1.6 - 59 * t
        ring = []
        for j in range(n):
            a = 2 * math.pi * (j + 0.5) / n
            c, d = math.cos(a), math.sin(a)
            m = max(abs(c), abs(d))
            sq = ((x0 + x1) / 2 + c / m * (x1 - x0) / 2, (z0 + z1) / 2 + d / m * (z1 - z0) / 2)
            ring.append((sq[0] + (cx + r * c - sq[0]) * e, y, sq[1] + (cz + r * d - sq[1]) * e))
        rows.append(ring)
    for lift in (0.0, 2.2):  # outer and inner face
        idx = [k._add([(x + (cx - x) * lift / 60, y, z + (cz - z) * lift / 90) for x, y, z in ring]) for ring in rows]
        for a, b in zip(idx, idx[1:], strict=False):
            for j in range(n):
                e = (j + 1) % n
                f = [a + j, b + j, b + e, a + e]
                k.poly(f if lift else f[::-1], col)

    for y, z in ((-5, 243), (-42, 243), (-5, 209), (-42, 209)):
        t = (1.6 - y) / 59
        x = x0 + (cx - r - x0) * t - 0.25
        k.at(x, y, z, 0, -90).tube([(2.4, -0.4), (2.4, 0.0)], "black", "z", 12)
    k.at()
    for z in (190, 262):  # tongues that sit in the shroud
        k.bx(x0 - 0.4, x0 + 1.8, -2, 9, z, z + 14, col)
    return [fr.done(k, s, "guide")]


def panel_lining(s, x):
    """Inside of the access panel at depth x: steel sheet, foam pads towards the modules, disks and cards, service label."""
    k = s.kit()
    y0, z1 = -236.0, 443.0
    w, h = inart.LINING

    def at(u, v):
        return y0 + u, z1 - v

    def sheet(u0, u1, v0, v1, d, name):  # front edge at the left when seen from inside
        (a, c), (b, e) = at(u0, v0), at(u1, v1)
        k.quad([(d, a, e), (d, b, e), (d, b, c), (d, a, c)], name)

    sheet(0, w, 0, h, x, "m_lining")
    sheet(105, 244, 36, 250, x + 0.4, "service")
    for u0, u1, v0, v1, d in (
        (38, 105, 36, 242, 0.5),
        (258, 398, 138, 292, 4.0),
        (22, 60, 246, 428, 6.0),
        (181, 210, 282, 428, 6.0),
    ):
        (a, c), (b, e) = at(u0, v0), at(u1, v1)
        k.bx(x, x + d, a, b, e, c, "foampad", xn=None)
    return [fr.done(k, s, "lining")]


def floor_label(s, z):
    k = s.kit()
    k.quad([(-98, 203, z), (-98, 103, z), (-48, 103, z), (-48, 203, z)], "floorlabel")
    return [fr.done(k, s, "floorlabel")]


def converter(s):
    """DC-to-DC converter: steel bracket with two finger holes, its two boards, the fan behind the round opening of the rear leg."""
    lid = [(151.8, 410), (211, 410), (211, 353.5), (253, 353.5), (253, 435), (151.8, 435)]
    out = [
        s.plate(
            lid,
            "x",
            -112.2,
            -111,
            [(215.6, 236.4, 403.2, 424, 10.3), (215.6, 236.4, 361.6, 382.4, 10.3), (188.6, 193.4, 424.6, 429.4, 2.3)],
            "zinclight",
        )
    ]
    k = s.kit()
    k.bx(-111, -100, 252, 253, 353.5, 435, "zinclight")
    k.bx(-111, -92, 211, 253, 353.5, 354.5, "zinclight")
    k.bx(-111, -100, 151.8, 211, 409.6, 410.6, "zinclight")
    flip = lambda y0, y1, z0, z1, n: k.quad([(-112.3, y0, z1), (-112.3, y1, z1), (-112.3, y1, z0), (-112.3, y0, z0)], n)  # noqa: E731
    flip(154, 186, 412, 422.2, "convlabel")
    for y in (241.5, 249.5):  # two bar code strips running down the leg
        k.quad(
            [(-112.3, y + 3.3, 402), (-112.3, y + 3.3, 356), (-112.3, y - 3.3, 356), (-112.3, y - 3.3, 402)],
            "convstrip",
        )
    out.append(  # rear leg with the fan's opening
        s.plate(
            [(-111, 353.5), (-37, 353.5), (-37, 427), (-111, 427)],
            "y",
            252,
            253,
            [(-98, -44, 359, 413, 27)],
            "zinclight",
            "leg",
        )
    )
    for a, b, c, d in (
        (-101, -98.6, 356, 416),
        (-43.4, -41, 356, 416),
        (-98.6, -43.4, 356, 358.4),
        (-98.6, -43.4, 413.6, 416),
    ):
        k.bx(a, b, 228, 252, c, d, "fan")
    k.at(-71, 230, 386).tube([(12, 0), (12, 20)], "fanlight", "y", 18)
    for j in range(7):
        t = 2 * math.pi * j / 7
        c, q = math.cos(t), math.sin(t)
        k.at()
        p = [
            (-71 + 11 * c, 233, 386 + 11 * q),
            (-71 + 27 * c, 233, 386 + 27 * q),
            (-71 + 27 * math.cos(t + 0.7), 247, 386 + 27 * math.sin(t + 0.7)),
            (-71 + 11 * math.cos(t + 0.7), 247, 386 + 11 * math.sin(t + 0.7)),
        ]
        n = k._add(p + p)
        k.poly([n, n + 1, n + 2, n + 3], "fanlight")
        k.poly([n + 7, n + 6, n + 5, n + 4], "fanlight")
    b = lay.converter()

    def strip(k):  # heat spreader beside the upper board, black pin rows that carry it
        k.bx(80, 90, 34, 104, 9.4, 11, "alu")
        for h in (18, 98):
            k.bx(30, 74, h, h + 2.4, 0, 12.2, "black")

    # plugs down to the main board
    for y, n in ((lay.A0 - 58.8, 9), (lay.A0 - 102.4, 5)):
        k.bx(-16, -2.6, y - n * 2.45 - 0.6, y + n * 2.45 + 0.6, 417.4, 427.8, "nylon")
    return [
        *out,
        fr.done(k, s, "conv_metal"),
        board(s, b, (-6, 250, 429.4), DOWN, "conv", strip),
        board(s, lay.converter_top(), (-22, 226, 415.4), DOWN, "convtop"),
    ]


def graphics(s):
    """Elite3D: two boards with a white and a grey heat sink between them; it takes card slots 1 and 2."""
    e1, e2 = lay.elite(1), lay.elite(2)

    def more(k):
        k.bx(98, 147, 44, 94, 3.4, 6.0, "sinkwhite")
        for j in range(9):
            k.bx(98 + j * 5.75, 99.6 + j * 5.75 + 1.4, 44, 94, 6, 15.4, "sinkwhite", zn=None)
        k.bx(207, 283, 26, 92, 4.4, 7, "tile")
        k.bx(207, 283, 26, 92, 7, 16, "tile", yp="tiles", zn=None)
        for a in (193, 295):  # spacers
            for h in (20, 91):
                k.at(a, h, 0).tube([(2.8, 0), (2.8, 18.6)], "white", "z", 10)
        k.at(4, 94, 0).box(9, 6, 1.2, "steel")
        k.at()
        k.bx(40, 100, 12, 18, 0, 18.6, "black")  # plug between the two boards

    return [
        board(s, e1, (3.5, 265, lay.CARD_Z[1]), DOWN, "elite1", more),
        board(s, e2, (0, -53, lay.CARD_Z[2]), UP, "elite2"),
    ]


def audio(s):
    def more(k):
        k.bx(-10.5, 12, 24, 84, 0, 10.6, "black")  # the four sockets behind the bracket
        k.at(4, 94, 0).box(9, 6, 1.2, "steel")
        k.at()

    return [board(s, lay.audio(), (3.5, 265, lay.CARD_Z[0]), DOWN, "audio", more)]


def power_plug(s, which):
    """Plug of the supply's leads on J4107 (0) or J4106 (1); the leads are drawn live. Returns its objects and where the leads end."""
    k = s.kit((lay.FACE, lay.A0, lay.H0), MAIN)
    a, h, w, d, z0, col = ((180, 402.5, 78, 21, 12, "black"), (268, 367, 29, 9, 5, "nylon"))[which]
    k.at(a, h, z0).box(w - 3, d - 2.4, 21 - z0, col)
    k.at(a, h, 21).box(w, d, 11, col)
    for j in range(7):
        for q in (-1, 1):
            k.at(a + (j - 3) * w / 7, h + q * d / 4, 32).box(w / 11, d / 3.4, 0.6, "chip")
    k.at()
    return [fr.done(k, s, f"plug{which}")], (lay.FACE - 32.5, lay.A0 - a, lay.H0 + h)


def disk_cable(s):
    """SCSI cable in clear film from the main board to the board behind the disks. Its way round the sheets is an ESTIMATE."""
    k = s.kit()
    k.bx(-7, 6, -28, -16.6, 56, 110, "black")
    k.band(
        [
            ((0, -28, 83), (0, 0, 1)),
            ((3, -40, 83), (0, 0, 1)),
            ((14, -56, 83), (0, 0, 1)),
            ((22, -76, 83), (0, 0, 1)),
            ((34, -96, 83), (0, 0, 1)),
            ((42, -106, 83), (0, 0, 1)),
        ],
        "f_ribbon",
        44,
    )
    k.bx(38, 48, -109, -104, 60, 106, "black")
    return [fr.done(k, s, "disk_cable")]


def drive_cables(s):
    """SCSI cable in clear film from the CD-ROM drive to the board behind the disks, twisted on its way; power and lamp leads."""
    k = s.kit()
    k.bx(-34, 34, -110, -104, 383, 392, "black")
    k.band([((0, -103, 387.5), (1, 0, 0)), ((-2, -88, 372), (1, 0, 0)), ((-10, -90, 335), (0.8, -0.1, 0.6)), ((-12, -112, 300), (1, 0.05, 0.2)), ((-8, -117, 262), (1, 0.1, 0)),
            ((6, -148, 246), (0.8, 0.6, 0)), ((30, -186, 232), (0.5, 0.85, 0)), ((41, -201, 222), (0, 1, 0))], "f_ribbon", 50)  # fmt: skip
    k.bx(37, 43, -227, -175, 217, 227, "black")
    for j in range(4):
        k.lead([(XR + 2.2 * j, -108, 387) for XR in (36,)] + [(34 + 2.2 * j, -92, 372), (20 + 2.2 * j, -94, 330), (10 + 2.2 * j, -114, 292), (14 + 2.2 * j, -120, 262), (26 + 2.2 * j, -140, 238), (40, -152 - 4 * j, 209)], 0.9,
               ("wred", "wblack", "wblack", "wyellow")[j], 5, 5)  # fmt: skip
    k.bx(34, 45, -110, -104, 383, 392, "nylon")
    k.bx(37, 43, -167, -145, 204, 214, "nylon")
    for j in range(5):  # thin blue leads of the switch and the lamp, clipped to the shelf's rear edge
        k.lead(
            [
                (-58 + 2 * j, -64.5, 354),
                (-60 + 2 * j, -86, 344),
                (-66 + 3 * j, -100, 316),
                (-70 + 4 * j, -115, 290),
                (-72 + 4 * j, -124, 252),
                (-76 + 3 * j, -170 - 3 * j, 222 - 3 * j),
                (-80, -212 - 2 * j, 226),
                (-88 + j, -236, 256),
            ],
            0.75,
            "wblue",
            5,
            5,
        )
    k.bx(-92, -80, -240, -234, 253, 260, "white")
    k.bx(
        -60, -47, -76, -64, 349, 358, "nylon"
    )  # they really run on to the main board; here they end in a plug (ESTIMATE)
    return [fr.done(k, s, "drive_cables")]
