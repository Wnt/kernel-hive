"""Circuit boards inside the Sun Blade 1000 and what is shaped round them: processor modules, the violet shroud with its cover, audio
module, plugs and cables, the two drives with their fronts. Places: blade1000_layout.py. Sources: blade1000.sources.md, "Inside"."""

import math

import geo
from machines import blade1000_layout as lay
from machines import ultra80_boards as bd
from machines import ultra80_frame as fr
from machines import ultra80_inart as ui

MAIN_AT = (lay.FACE, lay.A0, lay.H0)
FACE_X = (-110.0, -107.5)  # face plate of the shroud's cover
TOP, LOW, MID = 302.0, 170.0, 232.5  # heights of its walls and of the wall between the modules
REAR, NOSE = 264.5, -58.0
SPLIT = -52.0  # the cover ends and the lower shroud goes on
# opening for one module: (along the module, down from its board); the front half is the mirror image
HOOKS = 7  # of the access panel
CURVE = [
    (5, -7),
    (5, -12.6),
    (-15, -12.6),
    (-20.5, -10.4),
    (-24, -6),
    (-25, -1),
    (-24, 5),
    (-20, 12),
    (-16, 19),
    (-14, 26),
    (-13, 33),
    (-11, 39),
    (-8, 43.5),
    (-4, 46),
]


def sheet(k, p, col, back, t=0.6):
    """Four corners as a thin sheet seen from both sides; with both faces in one plane the baked shade comes out checkered."""
    a, b, c = (geo.Vector(q) for q in p[:3])
    n = (b - a).cross(c - a).normalized() * t
    m = k._add([*p, *(tuple(geo.Vector(q) - n) for q in p)])
    k.poly([m, m + 1, m + 2, m + 3], col)
    k.poly([m + 7, m + 6, m + 5, m + 4], back)


def fins(k, a0, a1, h0, h1, z):
    """Black heat sink of thin plates that run along a."""
    k.bx(a0, a1, h0, h1, 1.5, 5, "sink")
    n = round((h1 - h0) / 3.3)
    for j in range(n):
        h = h0 + (h1 - h0 - 1.1) * j / (n - 1)
        k.bx(a0, a1, h, h + 1.1, 5, z, "sink", zn=None)


def own(k, b):
    """Kinds of parts that the Ultra 80's `stand` does not know."""
    for i in b.items:
        kind, a, h, w, d, z = (i[q] for q in ("kind", "a", "h", "w", "d", "z"))
        k.at()
        if kind == "dimmb":
            k.bx(a - 80, a + 80, h - d / 2, h + d / 2, 0, z, "black", zp="slot_black")
            for s in (-1, 1):  # posts, and the white ejectors at both ends
                x0, x1 = sorted((a + s * 80, a + s * 85))
                k.bx(x0, x1, h - 3.4, h + 3.4, 0, z + 9, "black")
                x0, x1 = sorted((a + s * 81.4, a + s * 89))
                k.bx(x0, x1, h - 2.2, h + 2.2, z + 9, z + 13, "white")
                x0, x1 = sorted((a + s * 85, a + s * 88))
                k.bx(x0, x1, h - 2.0, h + 2.0, 3, z + 9, "white")
        elif kind == "fins":
            fins(k, a - w / 2, a + w / 2, h - d / 2, h + d / 2, z)
        elif kind == "cell":
            k.at(a, h, 0).tube(
                [(w / 2 + 1, 0), (w / 2 + 1, 5, "steel"), (w / 2, 5.2), (w / 2, z - 0.6), (w / 2 - 0.8, z, "steel")],
                "black",
                "z",
                24,
            )
            k.at(a - w / 2 + 2, h, z).box(12, 5, 0.5, "alu")
        elif kind == "tagged":
            k.at(a, h, 0).box(w, d, z, i["col"], top="idlabel")
        elif kind == "boxed":  # shrouded header on its end
            c = i["col"]
            k.bx(a - w / 2, a + w / 2, h - d / 2, h + d / 2, 0, 2, c)
            for q in (a - w / 2, a + w / 2 - 1):
                k.bx(q, q + 1, h - d / 2, h + d / 2, 2, z, c)
            for q in (h - d / 2, h + d / 2 - 1.4):
                k.bx(a - w / 2 + 1, a + w / 2 - 1, q, q + 1.4, 2, z, c)
            for j in range(i["n"]):
                for s in (-1, 1):
                    k.at(a + s * 1.27, h + (j - (i["n"] - 1) / 2) * (d - 9) / i["n"], 2).box(0.6, 0.6, z - 3.5, "gold")
    k.at()


def mainboard(s):
    b = lay.main()

    def more(k):
        own(k, b)
        k.bx(76, 98, 399.6, 401.0, 17, 19, "white")  # tie round the large capacitors

    out = [bd.board(s, b, MAIN_AT, bd.MAIN, "main", more)]
    for h in (374.8, 312.6):  # the housings carry the sockets of the closed model
        z = h + lay.H0
        out.append(s.plate((-24.5, lay.FACE, z - 25, z + 25), "y", 275.8, 276.6, col="steel", name="housing"))
    return out


def memory(s):
    k = s.kit((0, 0, 0), bd.UP)
    for h in lay.FITTED:
        k.frame.translation = (lay.FACE - 3, lay.A0 - lay.DIMM_A, h + lay.H0)
        k.at()
        bd.module(k)
    return [fr.done(k, s, "ram")]


# --- processor modules ------------------------------------------------------------------------


def concave(n, deep=8.0, n0=4.0, n1=45.5):
    """How far the end of a module's cover is scooped out at depth n."""
    q = (n - n0) / (n1 - n0)
    return deep * math.sin(math.pi * q) if 0 < q < 1 else 0.0


def cover(k):
    """Violet cover: printed face, concave ends for the fingers, a lip along both long edges."""
    top, w = lay.CPU_H, lay.CPU_W
    rows = [4.0 + 41.5 * i / 12 for i in range(13)]
    r0 = k.rects["cover"][0]

    def uv(a, n):
        return r0[0] + (r0[2] - r0[0]) * a / w, r0[3] - (r0[3] - r0[1]) * n / 45.5

    ring = [(0, 0), (w, 0), *((w - concave(n), n) for n in rows), *((concave(n), n) for n in rows[::-1])]
    n = k._add([(a, top, q) for a, q in ring])
    k.poly(list(range(n, n + len(ring)))[::-1], [uv(a, q) for a, q in ring][::-1])
    n = k._add([(a, top - 2, q) for a, q in ring])
    k.poly(list(range(n, n + len(ring))), "purple")
    for sx in (0, 1):  # hollow ends: from the scooped edge of the face out to a straight edge below
        f = [(w - concave(q) if sx else concave(q), top, q) for q in rows]
        g = [(w - concave(q, 3.0) if sx else concave(q, 3.0), top - 9, q) for q in rows]
        e = [(w if sx else 0.0, 88.0, q) for q in rows]
        for lo, hi in ((f, g), (g, e)):
            a, b = k._add(lo), k._add(hi)
            for j in range(len(rows) - 1):
                q = [a + j, a + j + 1, b + j + 1, b + j]
                k.poly(q, "purplelight" if lo is f else "purple")
                m = k._add([k_v for k_v in (lo[j], lo[j + 1], hi[j + 1], hi[j])])
                k.poly([m + 3, m + 2, m + 1, m], "purple" if lo is f else "purpledark")
    k.bx(0, w, 88, top, 45.5, 46.6, "purple")  # long side away from the board
    k.bx(0, w, 104, top, -0.1, 1.2, "purple", yp=None)


def processor(s, i):
    """UltraSPARC III module: teal board, black heat sink of long thin fins, capacitors, a second board behind the cover, green screws."""
    b = lay.cpu()

    def more(k):
        for a0, a1 in ((5.5, 113), (118, 224.5)):  # connector to the main board
            k.bx(a0 + 3, a1, 0.2, 8, 0, 7, "black", yn="slot_black")
            k.bx(a0 + 3, a1, 0.4, 6, -1.7, -1.6, "purpledark")
        k.bx(82, 190, 13, 93, 1.6, 5, "sink")
        for j in range(20):  # six blocks of fins
            h = 14 + j * 4.05
            for q in range(6):
                k.bx(84 + q * 17.6, 84 + q * 17.6 + 15.6, h, h + 1.4, 5, 43, "sink", zn=None)
        for a in (110, 164):
            for h in (34, 72):  # openings for the driver, down to the four screws
                k.at(a, h, 42.9).tube([(6.2, 0), (6.2, 0.4)], "hole", "z", 20)
        k.at()
        for j in range(5):  # loose tall fins at both ends
            h = 15 + j * 17.4
            k.bx(54, 80, h, h + 1.6, 1.6, 39, "sink")
            k.bx(193, 209, h, h + 1.6, 1.6, 34, "sink")
        k.bx(54, 80, 14, 92, 0, 2, "sink")
        k.bx(193, 209, 14, 92, 0, 2, "sink")
        for h in (30, 76):
            k.wire([(50, h, 2), (51, h, 30), (54, h, 36), (52, h, 40)], 0.9, "steel", 6)
        k.bx(8, 232, 96.8, 98.4, 1, 43, "pcbg")  # board behind the cover
        for n in (11, 23.5, 36):
            k.at(24, 90, n).tube([(5.6, 0), (6, 0.8), (6, 23), (5.4, 24, "captop")], "sleevebrown", "x", 14)
        k.at()
        for a, w in ((88, 14), (112, 18), (140, 14), (164, 20)):
            k.bx(a, a + w, 94.2, 96.8, 8, 20, "chip")
        # solder side: steel plate over the processor, two latched covers beside it
        k.bx(80, 157, 11, 77, -3.6, -1.6, "alu")
        for a in (110, 125):
            for h in (32, 45):
                k.at(a, h, -3.6, 0, 0, 180).tube([(3.6, 0), (3.6, 0.1)], "aludark", "z", 12)
        k.at()
        for a in (50, 169):
            k.bx(a, a + 14, 7, 80, -5.2, -1.6, "latch")
            k.wire([(a - 6, 72, -2.2), (a + 6, 78, -5.7), (a + 7, 14, -5.7), (a - 6, 10, -2.2)], 0.8, "steel", 6)
        cover(k)
        for a, q in ((-10.0, 1), (lay.CPU_W + 10.0, -1)):  # captive screws in their black holders
            x0, x1 = sorted((a - 6 * q, a + 16 * q))
            k.bx(x0, x1, 78, 86, -4.6, -1.6, "black")
            x0, x1 = sorted((a - 6 * q, a + 7 * q))
            k.bx(x0, x1, 78, 86, -1.6, 6.4, "black")
            k.at(a, 86, 0, 0, 0, -90).tube(
                [
                    (6.3, 0),
                    (6.3, 17, "green"),
                    (6.0, 18, "green"),
                    (5.6, 18.6, "green"),
                    (2.5, 18.7, "hole"),
                    (2.3, 18.75, "hole"),
                ],
                "aludark",
                "z",
                20,
            )
            k.at(a, 78, 0, 0, 0, 90).tube([(3.4, 0), (3.4, 9), (2.2, 9.4), (2.2, 18), (0.8, 21)], "steel", "z", 10)
            k.at()

    return [bd.board(s, b, (lay.CPU_X, lay.CPU_A0, lay.CPU_Z[i]), bd.DOWN, f"cpu{i}", more)]


# --- shroud -----------------------------------------------------------------------------------


def opening(i):
    """Outline (y, z) of the opening of the shroud's cover for module i."""
    half = [(a, v) for a, v in CURVE]
    ring = half + [(lay.CPU_W - a, v) for a, v in half[::-1]]
    return [(lay.CPU_A0 - a, lay.CPU_Z[i] - v) for a, v in ring]


def shroud_cover(s, col="purple"):
    """Upper half of the shroud: face with an S-curved pocket at every screw, walls, ramps towards the fan."""
    x0, x1 = FACE_X
    face = [(271, LOW + 1), (271, TOP - 2), (269, TOP), (NOSE, TOP), (NOSE, LOW - 5), (-14, LOW)]
    plate = geo.prism("cover", face, "x", x0, x1, None)
    for i in (0, 1):
        geo.cut(plate, [geo.prism("c", opening(i), "x", x0 - 1, x1 + 1, None)])
    k = s.kit()
    for i in (0, 1):
        ring = opening(i)
        n = len(ring)
        for deep, half in ((-94.0, ring),):  # wall that goes down from the edge of the opening
            for j in range(n):
                (ya, za), (yb, zb) = half[j], half[(j + 1) % n]
                sheet(k, [(x1, ya, za), (x1, yb, zb), (deep, yb, zb), (deep, ya, za)], col, col)
        a0, z = lay.CPU_A0, lay.CPU_Z[i]
        for q in (0, 1):  # lower step between the curve and the end of the module
            pts = [(a, v) for a, v in CURVE if v >= 12] + [(-3.2, 46), (-3.2, 12)]
            pts = [(a0 - (lay.CPU_W - a if q else a), z - v) for a, v in pts]
            for x in (-97.0, -96.9):
                m = k._add([(x, y, h) for y, h in pts])
                idx = list(range(m, m + len(pts)))
                k.poly(idx if q == (x == -97.0) else idx[::-1], col)
        k.quad(
            [(x0 - 0.1, -40, z - 5), (x0 - 0.1, -46, z - 5), (x0 - 0.1, -46, z + 3), (x0 - 0.1, -40, z + 3)],
            f"digit{i}",
        )
    k.bx(x0 - 2.6, x0, 0, 223, TOP - 6.5, TOP - 0.5, col)  # raised bar along the upper edge
    k.bx(x0 - 1.2, x0, 0, 223, TOP - 8.4, TOP - 6.5, "purplelight")
    for y in (43, 209):  # the two tabs that let it go
        k.bx(x0 - 0.1, x0, y - 32, y, MID + 0.6, MID + 5.4, "purpledark")
        k.bx(x0 - 1.4, x0, y - 27, y - 5, MID + 1.8, MID + 4.4, "purplelight")
    k.bx(x1, SPLIT, NOSE, REAR, TOP - 1.6, TOP, col)
    k.bx(x1, SPLIT, -14, REAR, LOW, LOW + 1.6, col)
    k.bx(x1, SPLIT, -36, REAR, MID - 0.8, MID + 0.8, col)
    for q, y0 in ((LOW, NOSE), (LOW - 5, NOSE)):
        k.bx(x1, SPLIT, y0, -14, q, q + 1.2, col) if q < LOW else None
    for z0, z1 in ((LOW + 1.6, MID - 0.8), (MID + 0.8, TOP - 1.6)):  # ramps that turn the air down past the screws
        p = [(x1, NOSE + 1, z0), (x1, NOSE + 1, z1), (-72, -31, z1), (-72, -31, z0)]
        sheet(k, p, col, "purpledark")
    return [s.paint(plate, col), fr.done(k, s, "shroud_cover")]


def shroud(s, col="purple"):
    """Lower half, screwed to the main board: long windows in its walls, threaded posts for the modules, a duct over the main heat sink."""
    x0, x1, y0, y1 = SPLIT - 6, 3.0, -30.0, 250.0
    windows = [(x0 + 12, x1 - 12, 20, 118, 3), (x0 + 12, x1 - 12, 130, 228, 3)]
    a0, a1, _, _ = lay.SINK
    d0, d1 = lay.A0 - a1 - 14, lay.A0 - a0 + 16
    out = [
        s.plate((x0, x1, y0, y1), "z", TOP - 3.6, TOP - 2.0, windows, col, "wall"),
        s.plate((x0, x1, y0, y1), "z", LOW + 2.0, LOW + 3.6, [(x0 + 5, x1 + 5, d0 + 2, d1 - 2, 1)], col, "wall"),
        s.plate((x0 + 8, x1 - 1, y0 + 2, y1), "z", MID - 0.8, MID + 0.8, [], col, "wall"),
    ]
    k = s.kit()
    low = 140.0  # duct: its mouth widens towards the shroud
    top = [(x0 + 5, d0), (x0 + 5, d1), (x1, d1), (x1, d0)]
    bot = [(x0 + 11, d0 + 12), (x0 + 11, d1 - 12), (x1, d1 - 12), (x1, d0 + 12)]
    for j in range(4):
        if j == 2:
            continue  # open towards the board
        e = (j + 1) % 4
        p = [(*top[j], LOW + 2), (*top[e], LOW + 2), (*bot[e], low), (*bot[j], low)]
        sheet(k, p, col, col)
    k.bx(x0 + 11, x1, d0 + 12, d1 - 12, low - 1.4, low, col)
    for z in lay.CPU_Z:  # threaded posts for the captive screws
        for y in (lay.CPU_A0 + 10, lay.CPU_A0 - lay.CPU_W - 10):
            k.at(SPLIT - 6, y, z, 0, 90).tube([(6.6, 0), (6.6, 58)], col, "z", 14)
            k.at(SPLIT - 6, y, z, 0, -90).tube([(3.8, 0), (3.8, 0.3)], "steel", "z", 12)
            k.at()
            k.bx(x0 + 8, x1 - 1, y - 1, y + 1, z, z + (12.6 if z > 250 else 10), col)  # web to the wall above it
    for y in (y0, y1 - 9):  # end frames that hold the walls together
        for a, b in ((LOW + 3, MID - 0.8), (MID + 0.8, TOP - 3)):
            k.bx(x1 - 1.6, x1, y, y + 9, a, b, col)
    for y, z, q in [(y, z, q) for z, q, mid in ((TOP - 3.6, -1, 124), (LOW + 3.6, 1, 56)) for y in (-22, mid, 240)]:
        # six screws to the board, in ears on both long walls
        z0, z1 = sorted((z, z + q * 9))
        k.bx(-4, 3, y - 5, y + 5, z0, z1, col)
        k.at(-4, y, z + q * 4.6, 0, -90).tube([(2.9, 0), (2.9, 1.6), (1.8, 2.4)], "steel", "z", 10)
        k.at()
    return [*out, fr.done(k, s, "shroud")]


# --- cards, plugs, cables -----------------------------------------------------------------------


def audio(s):
    def more(k):
        k.bx(-10.5, 12, 24, 84, 0, 10.6, "black")  # the four sockets behind the bracket
        k.at(4, 94, 0).box(9, 6, 1.2, "steel")
        k.at()

    return [bd.board(s, lay.audio(), (3.5, 265, lay.CARD_Z[0]), bd.DOWN, "audio", more)]


def power_plug(s, name):
    """Plug of the supply's leads; the leads are drawn live. Returns its objects and where the leads end."""
    a, h, w, d = lay.PLUGS[name]
    z0, col = (12, "black") if name == "J3601" else (5, "nylon")
    k = s.kit(MAIN_AT, bd.MAIN)
    k.at(a, h, z0).box(w - 3, d - 2.4, 21 - z0, col)
    k.at(a, h, 21).box(w, d, 11, col)
    n = lay.PINS[name] // 2
    for j in range(n):
        for q in (-1, 1):
            k.at(a + (j - (n - 1) / 2) * w / n, h + q * d / 4, 32).box(w / n * 0.66, d / 3.4, 0.6, "chip")
    k.at()
    return [fr.done(k, s, name)], (lay.FACE - 32.5, lay.A0 - a, lay.H0 + h)


def disk_cable(s):
    """Fibre Channel cable from the main board to the board behind the disks. Its way and its look are an ESTIMATE."""
    k = s.kit()
    k.bx(-12, -1, 7.4, 13.6, 82.5, 108.5, "black")
    path = [
        ((-12, 9, 95.5), (0, 0, 1)),
        ((-19, 2, 95.5), (0, 0, 1)),
        ((-14, -22, 93), (0, 0, 1)),
        ((8, -50, 88), (0, 0, 1)),
        ((30, -82, 84), (0, 0, 1)),
        ((42, -105, 83), (0, 0, 1)),
    ]
    k.band(path, "f_ribbon", 24)
    k.bx(38, 48, -109, -104, 68, 98, "black")
    return [fr.done(k, s, "disk_cable")]


def drive_cables(s):
    """Grey ribbon of the DVD drive, ribbon of the card reader, and their power leads with white plugs, through the partition's opening."""
    k = s.kit()
    y, z = lay.A0 - 247, 322 + lay.H0
    k.bx(-12, -1, y - 2.4, y + 2.4, z - 30, z + 30, "black")
    k.band([((-12, y, z), (0, 0, 1)), ((-24, y - 3, z), (0, 0, 1)), ((-42, -14, z + 6), (0, 0.1, 1)), ((-48, -46, 366), (0.3, 0, 1)), ((-34, -72, 384), (0.8, 0, 0.6)), ((-24, -92, 392), (1, 0, 0.1)), ((-22, -104, 389), (1, 0, 0))],
           "f_ribbon", 50)  # fmt: skip
    k.bx(-50, 8, -110, -104, 384, 394, "black")
    y, z = lay.A0 - 262, 312 + lay.H0
    k.bx(-12, -1, y - 2.0, y + 2.0, z - 23, z + 23, "grey")
    k.band([((-12, y, z), (0, 0, 1)), ((-20, y - 6, z), (0, 0, 1)), ((-30, -26, z - 4), (0, 0, 1)), ((-34, -56, 322), (0.3, 0, 1)), ((-26, -92, 312), (1, 0, 0.4)), ((-22, -136, 306), (1, 0, 0))], "f_ribbon", 34)  # fmt: skip
    k.bx(-42, -2, -144, -136, 302, 310, "black")
    k.bx(-62, -46, -4, 16, 400, 411, "nylon")  # plug in the leads, as it hangs in Sun's photo
    for j, c in enumerate(("wred", "wblack", "wblack", "wyellow", "wblue", "wblue")):
        k.lead([(-54 + 2 * (j % 3), -4, 403 + 5 * (j // 3)), (-58 + 2 * j, -30, 412 - j), (-50 + 3 * j, -66, 408 - 2 * j), (-10 + 5 * j, -84, 400), (30 + 2 * j, -94, 390), (30 + 2.6 * j, -104, 388)], 0.95, c, 5, 5)  # fmt: skip
    k.bx(28, 46, -110, -104, 383, 393, "nylon")
    for j, c in enumerate(("wred", "wblack", "wblue")):
        k.lead([(-58 + 2 * j, -4, 402), (-66 + 3 * j, -34, 392), (-70 + 3 * j, -66, 360), (-20 + 4 * j, -92, 326), (12 + 2.4 * j, -118, 312), (16 + 2.4 * j, -136, 306)], 0.85, c, 5, 5)  # fmt: skip
    k.bx(13, 24, -144, -136, 302, 310, "nylon")
    return [fr.done(k, s, "drive_cables")]


def optical_drive(s, front):
    """DVD drive behind its front of the closed model; `front`: y where that front ends."""
    k = s.kit()
    x0, x1 = fr.XC - 73, fr.XC + 73
    k.bx(x0, x1, front, -110, *fr.CD_Z, "lid", yp="f_cdrear")
    k.bx(x0 + 6, x1 - 6, front + 14, -122, fr.CD_Z[1], fr.CD_Z[1] + 0.4, "zinc")
    k.bx(x0 + 8, x1 - 8, front + 14, -122, fr.CD_Z[0] - 0.4, fr.CD_Z[0], "zinc")
    return [fr.done(k, s, "dvd")]


def card_reader(s, front):
    k = s.kit()
    x0, x1 = fr.XC - 50.8, fr.XC + 50.8
    k.bx(x0, x1, front, -146, *fr.FD_Z, "lid")
    k.bx(x0 + 8, x1 - 8, front + 14, -156, fr.FD_Z[1], fr.FD_Z[1] + 0.4, "zinc")
    k.bx(x0 + 4, x1 - 4, front + 20, -148, fr.FD_Z[0] - 0.3, fr.FD_Z[0], "pcbg")
    return [fr.done(k, s, "reader")]


def panel_lining(s, x):
    """Inside of the access panel at depth x: bare sheet and foam pads where the disks and cards are."""
    k = s.kit()
    y0, z1 = -236.0, 443.0
    w, h = ui.LINING
    k.quad([(x, y0, z1 - h), (x, y0 + w, z1 - h), (x, y0 + w, z1), (x, y0, z1)], "m_lining")
    for u0, u1, v0, v1, d in ((22, 60, 246, 428, 6.0), (181, 210, 282, 428, 6.0)):
        k.bx(x, x + d, y0 + u0, y0 + u1, z1 - v1, z1 - v0, "foampad", xn=None)
    for i in range(HOOKS):  # curled hooks at the lower edge, seven in the manual's figure 9-1
        y = hook_y(i)
        rim = [(x - 1.5, 17.0), (x + 2.4, 17.0), (x + 4.6, 15.6), (x + 5.2, 12.2)]
        for (xa, za), (xb, zb) in zip(rim, rim[1:], strict=False):
            sheet(k, [(xa, y - 5, za), (xb, y - 5, zb), (xb, y + 5, zb), (xa, y + 5, za)], "zinclight", "zinclight")
    return [fr.done(k, s, "lining")]


def hook_y(i):
    return -222 + 80 * i


def hook_slots(s, x, z):
    """Slots in the edge of the base that take the hooks of the access panel."""
    k = s.kit()
    for i in range(HOOKS):
        y = hook_y(i)
        k.bx(x - 1.6, x + 1.6, y - 6, y + 6, z - 0.1, z, "hole", zn=None)
    return [fr.done(k, s, "hookslots")]
