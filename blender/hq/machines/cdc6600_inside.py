"""Inside the wings of the CDC 6600: the chassis that hang like the leaves of a book, their walls of cordwood modules, one module in full,
and what the closed model leaves out behind the gauges and round the refrigeration unit. What each part was drawn from:
cdc6600.sources.md, "Inside".

A leaf has its own frame: x along it, 0 in the middle, the wiring looks to -y, the modules look to +y at y = THICK, z from the floor."""

import math
import random

import bits
import geo
import inside
from machines import cdc6600_bay as bay
from machines import cdc6600_inside_art as ina
from machines import cdc6600_wires_art as wires

HALF, THICK, LOW, HIGH = 453.0, 160.0, 150.0, 1930.0  # a chassis
COLS, ROWS, DX, DZ = 42, 18, 19.7, 85.5
ROW_A = 1778.75  # middle of row A, on both sides
FIELD = 414.0  # half width of the module field and of the wiring's opening
SHEET = 77.0  # depth of the drawn wiring: the modules need the rest
FACE = 158.0  # wall of the modules' face plates
BANDS = (0, 3)  # a leaf with supply modules has them over rows A-B and D-E
Z0, Z1 = 218.0, 1900.0  # opening on the wiring side


def col(i):
    return (i - (COLS - 1) / 2) * DX


def row(j):
    return ROW_A - DZ * j


def slab(k, x, y, z, c):
    k.box(x[1] - x[0], y[1] - y[0], z[1] - z[0], c, (x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0], floor=True)


def stud(k, x, y, z, prof, n=6):
    """Turned part along +y at (x, z); prof = (radius, distance from y[, colour])."""
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((x, y, z))
    k.tube([p[:2] for p in prof], prof[0][2], "y", n) if len({p[2] for p in prof}) == 1 else k.tube(
        prof, prof[0][2], "y", n
    )
    k.m = keep


def body(k, free):
    """The aluminium box of a chassis; `free` = side of the edge that swings, -1 or 1."""
    side = (FIELD, HALF)
    for s in (-1, 1):
        x = tuple(sorted((s * side[0], s * side[1])))
        slab(k, x, (0, 30), (LOW, HIGH), "frame")
        slab(
            k,
            tuple(sorted((s * (FIELD - 1), s * (HALF - 3)))),
            (30, THICK - 1),
            (LOW + 4, HIGH - 4),
            "alu" if s == free else "frame",
        )
        slab(k, x, (THICK - 1.5, THICK), (LOW, HIGH), "frame")
    for z in ((LOW, Z0), (Z1, HIGH)):
        slab(k, (-FIELD, FIELD), (0, 30), z, "frame")
        slab(k, (-FIELD, FIELD), (30, THICK - 6), (z[0] + 4, z[1] - 4), "ribdark")
    slab(k, (-FIELD, FIELD), (SHEET + 1, SHEET + 3), (Z0, Z1), "void")
    # ribbed bands over and under the modules
    for z0, z1 in ((LOW + 3, row(ROWS - 1) - DZ / 2 - 4), (row(0) + DZ / 2 + 4, HIGH - 3)):
        n = round((z1 - z0) / 15)
        h = (z1 - z0) / n
        for i in range(n):
            slab(k, (-FIELD, FIELD), (THICK - 8, THICK - 1), (z0 + h * i + 1.4, z0 + h * (i + 1) - 1.4), "rib")
    # the free edge: a riveted strip, a plain one with round-headed screws, a latch block at half height
    x = free * (HALF - 3)
    lo, hi = sorted((x, x + free * 2.2))
    slab(k, (lo, hi), (4, 72), (LOW + 2, HIGH - 2), "grey")
    keep = k.m
    turn = bits.Matrix.Rotation(math.radians(90 if free < 0 else -90), 4, "Z")
    for i in range(40):
        z = LOW + 24 + 44.5 * i
        if abs(z - 1040) > 110:
            k.m = keep @ bits.Matrix.Translation((x + free * 2, 18 if i % 2 else 50, z)) @ turn
            k.tube([(3.4, 0), (2.4, 1.6)], "rivet", "y", 5)
    for i in range(10):
        k.m = keep @ bits.Matrix.Translation((x, 84, LOW + 95 + 176 * i)) @ turn
        k.tube([(4.2, 0), (4.0, 1.6), (2.2, 3.0)], "tin", "y", 8)
    k.m = keep
    lo, hi = sorted((x, x + free * 3))
    slab(k, (lo, hi), (8, 62), (985, 1095), "iron")
    for z in (1004, 1076):
        k.m = keep @ bits.Matrix.Translation((x + free * 2.8, 35, z)) @ turn
        k.tube([(5, 0), (4, 2)], "tin", "y", 8)
    k.m = keep


def seen(x, z, w, h, y):
    """Corners of an upright picture on the module side, which looks to +y."""
    return [(x + w / 2, y, z - h / 2), (x - w / 2, y, z - h / 2), (x - w / 2, y, z + h / 2), (x + w / 2, y, z + h / 2)]


def modules(k, fine, supply, seed, gaps=(), relief=()):
    """The wall of face plates. `gaps` = places left open for pulled modules, `relief` = those with
    real screws and points, which go to the kit `fine`."""
    rnd = random.Random(seed)
    blank = set()
    for j in range(6, 12) if supply else (2, 6):
        a = rnd.randint(4, 34)
        blank |= {(a + i, j) for i in range(rnd.randint(1, 7) if supply else 1)} | {
            (rnd.randint(2, 39), j) for _ in range(3 if supply else 1)
        }
    for j in range(ROWS):
        if supply and any(j - b in (0, 1) for b in BANDS):
            if j in BANDS:
                w = COLS * DX / 5
                for i in range(5):
                    k.quad(seen((i - 2) * w, (row(j) + row(j + 1)) / 2, w, 2 * DZ, FACE + 0.6), "supply")
            continue
        run = rnd.choice(ina.NAMES)
        for i in range(COLS):
            if rnd.random() < 0.4:
                run = rnd.choice(ina.NAMES)
            if (i, j) in gaps:
                socket(k, col(i), row(j))
                continue
            full = (i, j) in relief
            k.quad(seen(col(i), row(j), DX, DZ, FACE), "mod_blank" if (i, j) in blank else "mod_" + run)
            if full and (i, j) not in blank:
                studs(fine, col(i), row(j), FACE)


def turned(k, x, y, z, prof, n):
    """Like `stud`, without the face at its foot: hundreds of them stand on the walls. prof = (radius, distance, colour of the band after it)."""
    rings = []
    for r, d, _ in prof:
        rings.append(
            k._add(
                [
                    (x + r * math.sin(2 * math.pi * i / n), y + d, z + r * math.cos(2 * math.pi * i / n))
                    for i in range(n)
                ]
            )
        )
    for a, b, p in zip(rings, rings[1:], prof, strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], p[2])
    k.poly([rings[-1] + i for i in range(n)], prof[-1][2])


def studs(k, x, z, y, fine=False):
    """The screws and test points of a face plate."""
    n = 14 if fine else 7
    for u, r in ina.SCREWS:
        dome = (
            [(r, 0, "tin"), (r * 0.98, r * 0.22, "tin"), (r * 0.8, r * 0.5, "tin"), (r * 0.5, r * 0.66, "tin")]
            if fine
            else [(r, 0, "tin"), (r * 0.8, r * 0.5, "tin")]
        )
        turned(k, x, y, z + u, dome, n)
        if fine:
            for w, h in ((r * 0.95, 0.7), (0.7, r * 0.95)):
                slab(
                    k,
                    (x - w / 2, x + w / 2),
                    (y + r * 0.6, y + r * 0.66 + 0.1),
                    (z + u - h / 2, z + u + h / 2),
                    "block",
                )
    for u in ina.POINTS:
        turned(k, x, y, z + u, [(1.85, 0, "collar"), (1.85, 3.6, "teflon"), (0.6, 3.6, "gold")], n if fine else 5)


def socket(k, x, z):
    """The empty place of a module: a dark well with the two rows of its connector at the bottom."""
    y0, w, h = FACE - 74, DX / 2 - 0.5, DZ / 2 - 6
    for s in (-1, 1):
        slab(k, tuple(sorted((x + s * w, x + s * (w + 0.5)))), (y0, FACE), (z - DZ / 2, z + DZ / 2), "ribdark")
        slab(k, (x - w, x + w), (y0, FACE - 13), tuple(sorted((z + s * h, z + s * DZ / 2))), "alu")
    slab(k, (x - w, x + w), (y0 - 3, y0), (z - h, z + h), "block")
    for s in (-1, 1):
        slab(k, (x + s * 4.5 - 0.9, x + s * 4.5 + 0.9), (y0, y0 + 0.3), (z - 28, z + 28), "gold")


def front(f_m, arts, picture, mat, free):
    """Drawn wiring and the letters round it; `picture` is a rect of the sheet of `mat`."""
    w, h = wires.X[1] - wires.X[0], wires.Y[1] - wires.Y[0]
    z = bay.sz(0, (wires.Y[0] + wires.Y[1]) / 2)[1]
    wiring = geo.decal("print", w * 1.25, h * 1.25, (0, SHEET, z), (1, 0, 0), (0, 0, 1), mat, picture)
    out = []

    def mark(n, x, z, y=-0.4, right=(1, 0, 0), up=(0, 0, 1)):
        out.append(geo.decal("print", *arts["size"][n], (x, y, z), right, up, f_m["print"], arts[n]))

    for i, c in enumerate("ABCDEFGHIJKLMNOPQR"):
        for x in (-434, 434):
            mark("s" + c, x, row(i))
        mark("s" + c, free * 434, row(i), THICK + 0.3, (0, 0, 1), (free, 0, 0))
    for i in range(6):
        for n, z in ((f"T{i + 1:02}", Z1 + 14), (f"T{12 - i:02}", Z0 - 16)):
            mark(n, 300 - 119 * i, z)
    return [wiring], out  # the letters lie on the frame and would shade it


def px(x):
    """Drawn units of the wiring as x of the leaf, unmirrored."""
    return (x - (wires.X[0] + wires.X[1]) / 2) * 1.25


def supply_boxes(k, y0, m0, m1):
    """White supply modules in relief on the wiring side, with their transistor, control and toggles."""
    for a, b in wires.MODULES:
        x0, x1, lo, hi = px(a), px(b), bay.sz(0, m1)[1], bay.sz(0, m0)[1]
        slab(k, (x0, x1), (y0 - 24, y0), (lo, hi), "white")
        c = (x0 + x1) / 2
        k.box(36, 3, 22, "gold", c, y0 - 25, hi - 30)
        for r, d, z in ((10, 12, hi - 19), (5.5, 9, hi - 44)):
            keep = k.m
            k.m = keep @ bits.Matrix.Translation((c, y0 - 24, z))
            k.tube([(r, -d), (r, 0)], "tin", "y", 10)
            k.m = keep
        for z in (hi - 28, hi - 60, hi - 104):
            slab(k, (x0 - 13, x0 - 8), (y0 - 30, y0), (z - 2, z + 2), "tin")


def looms(mat, rects, y0, share=1.0, seed=1965):
    """Real twisted pairs over the drawn ones, along the same paths."""
    rnd = random.Random(seed)
    out = []
    for name, path, n, wide in ina.runs():
        pair = "pair_yellow" if name == ina.YELLOW else "pair_" + name
        for _ in range(round(n * 0.42 * share)):
            m0, deep = rnd.gauss(0, wide * 0.9), rnd.uniform(8, 46)
            pts = []
            for i, (x, y) in enumerate(path):
                j = rnd.gauss(0, wide * (0.5 if i + 1 < len(path) else 2.6))
                e = 0.15 if i in (0, len(path) - 1) else 1
                pts.append(
                    (px(max(150, min(800, x + m0 + j * 0.7))), y0 - 3 - deep * e, bay.sz(0, y + j * 0.8 - m0 * 0.4)[1])
                )
            out.append(bay.strand("bits_w", pts, 2.1, mat, rects[pair][0]))
    for _ in range(round(60 * share)):  # leads that fall from row A, and loose loops
        x, y = rnd.choice(wires.PLUGS) + rnd.uniform(-5, 5), rnd.uniform(226, 292)
        e = max(156, min(796, x + rnd.uniform(-60, 60)))
        pts = [
            (px(x), y0 - 1, bay.sz(0, y)[1]),
            (px(x + (e - x) * 0.3), y0 - rnd.uniform(24, 44), bay.sz(0, y + 40)[1]),
            (px(e), y0 - 6, bay.sz(0, rnd.uniform(316, 366))[1]),
        ]
        out.append(
            bay.strand("bits_w", pts, 1.9, mat, rects["pair_" + rnd.choice(("black", "black", "orange", "yellow"))][0])
        )
    for _ in range(round(44 * share)):
        x, y = rnd.uniform(190, 700), rnd.uniform(520, 1330)
        e, k, fall = (
            max(156, min(798, x + rnd.choice((-1, 1)) * rnd.uniform(20, 150))),
            rnd.uniform(14, 40),
            rnd.uniform(20, 180),
        )
        q = (
            (x, y, 2),
            (x + (e - x) * 0.25, y + fall * 0.5 + 10, k),
            (x + (e - x) * 0.75, y + fall + 14, k),
            (e, min(1390, y + fall), 2),
        )
        out.append(
            bay.strand(
                "bits_w",
                [(px(a), y0 - d, bay.sz(0, b)[1]) for a, b, d in q],
                1.9,
                mat,
                rects["pair_" + rnd.choice(("black", "black", "orange", "purple", "red"))][0],
            )
        )
    return out


def hoses(k, x0, x1, y0, y1, seed, n=9):
    """Cables that hang in loops at the hinge."""
    rnd = random.Random(seed)
    for i in range(n):
        x, y, z = rnd.uniform(x0, x1), rnd.uniform(y0, y1), 1850 - rnd.uniform(0, 500)
        e = z - rnd.uniform(500, 1000)
        pts = [
            (x, y, z),
            (rnd.uniform(x0, x1), rnd.uniform(y0, y1), z * 0.65 + e * 0.35),
            (rnd.uniform(x0, x1), rnd.uniform(y0, y1), z * 0.3 + e * 0.7),
            (x, y, max(150, e)),
        ]
        inside.cable(k, pts, 6.5 if i % 4 else 5, "hose" if i % 4 else "lead", 8, 7)


# --- a cordwood module: z upright along the face plate, y = 0 at the front of the plate, the body toward -y ---


def block_and_boards(k, rects):
    """A module behind its face plate, without the parts between its boards: the two boards, the bracket, the connector."""
    w, h = ina.BOARD
    y0, y1 = -5.4, -5.4 - h  # boards
    out = [
        (y0, -w / 2),
        (y0, w / 2),
        (y1 + 6, w / 2),
        (y1 + 6, w / 2 - 3.2),
        (y1, w / 2 - 3.2),
        (y1, -w / 2 + 3.2),
        (y1 + 6, -w / 2 + 3.2),
        (y1 + 6, -w / 2),
    ]
    for s in (-1, 1):
        u0, v0, u1, v1 = rects["board0" if s < 0 else "board1"][0]
        a, b = s * 7.15, s * 6.15
        n = k._add([(a, y, z) for y, z in out] + [(b, y, z) for y, z in out])
        m = len(out)
        uv = [(u0 + (u1 - u0) * (0.5 + s * z / w), v1 - (v1 - v0) * (y0 - y) / h) for y, z in out]
        one, two = [n + i for i in range(m)], [n + m + i for i in range(m)]
        k.poly(one if s > 0 else one[::-1], uv if s > 0 else uv[::-1])
        k.poly(two[::-1] if s > 0 else two, "olive")
        for i in range(m):
            j = (i + 1) % m
            q = [n + i, n + j, n + m + j, n + m + i]
            k.poly(q[::-1] if s > 0 else q, "olivecut")
    slab(k, (-6.1, 6.1), (y1 + 0.4, y1 + 5.6), (-w / 2 + 3.4, w / 2 - 3.4), "block")
    for s in (-1, 1):
        for u in ina.PINS:
            slab(k, (s * 4.5 - 0.45, s * 4.5 + 0.45), (y1 - 5.5, y1 + 0.5), (u - 0.45, u + 0.45), "tin")
    # cast bracket under the plate
    for s in (-1, 1):  # two rails with bridges: one looks between the bridges at the parts
        slab(k, tuple(sorted((s * 6, s * 3.6))), (-7.4, -5.2), (-w / 2 + 1, w / 2 - 1), "cast")
    for z, q in ((-28.5, 3), (-14.5, 1.6), (0, 2.6), (14.5, 1.6), (28.5, 3)):
        slab(k, (-3.6, 3.6), (-7.2, -5.4), (z - q, z + q), "cast")
    for s in (-1, 1):
        slab(k, (-6, 6), (-10, -7.2), tuple(sorted((s * (w / 2 - 1), s * (w / 2 - 4)))), "cast")


BANDS_R = ("rred", "ryellow", "rblack", "rbrown", "rviolet", "rgreen", "rblue")


def parts(k, full):
    """Transistors with their feet on either board, resistors and diodes that stand across, one gold wire, a sleeve."""
    rnd = random.Random(66)
    keep = k.m
    n = 10 if full else 6

    def across(y, z, col_, r=0.32):
        slab(k, (-6.15, 6.15), (y - r, y + r), (z - r, z + r), col_)

    for s in (1, -1) if full else (1,):  # both open sides
        for i in range(6):  # transistors: lower row and upper row, as in the photo of the TQ module
            for b, off in ((-1, 0.0), (1, -1.0)):
                y, z = -14.6 - 6.6 * i + off, s * (28.2 - (0.8 if b > 0 else 0))
                k.m = keep @ bits.Matrix.Translation((b * 6.1, y, z))
                p = [(2.75, 0, "can"), (2.75, 0.45, "can"), (2.3, 0.55, "can"), (2.25, 2.6, "can"), (1.8, 3.1, "can")]
                k.tube(
                    [(r, -b * d) for r, d, _ in (p if b < 0 else p[::-1])]
                    if b < 0
                    else [(r, -d) for r, d, _ in p[::-1]],
                    "can",
                    "x",
                    n,
                )
                k.m = keep
                if b > 0 or full:
                    across(y + 0.9, z - s * 0.4, "tin", 0.22)
        rows = ((25.2, 9), (21.5, 9), (17.6, 8)) if full else ((25.0, 6),)
        for z, m in rows:
            for i in range(m):
                y = -12.5 - 46.0 * (i + rnd.uniform(0.1, 0.6)) / m
                across(y, s * z, "tin", 0.24)
                k.m = keep @ bits.Matrix.Translation((0, y, s * z))
                if rnd.random() < 0.26:
                    k.tube(
                        [(0.85, -5.9), (0.9, -5.5, "rgreen"), (0.9, -4.9), (0.9, -2.6), (0.6, -2.2)], "diode", "x", n
                    )
                elif not full:
                    k.tube([(1.1, -6.0), (1.1, 0.2)], "rbody", "x", 6)
                else:
                    c = [rnd.choice(BANDS_R) for _ in range(3)]
                    x = -5.9
                    prof = [(1.0, x), (1.15, x + 0.4)]
                    for q in ("rsilver", *c):
                        prof += [(1.15, prof[-1][1] + 0.45, q), (1.15, prof[-1][1] + 1.1)]
                    k.tube([*prof, (1.0, prof[-1][1] + 0.5)], "rbody", "x", 8)
                k.m = keep
    across(-59.8, 24.5, "gold", 0.35)
    if full:
        for s in (-1, 1):
            k.wire(
                [(6.1, -9.5, s * 22), (3, -9.6, s * 23), (0.4, -10.2, s * 24.5), (-0.6, -8.4, s * 25.5)],
                0.75,
                "sleeve",
                6,
            )


def plate_box(k, fine=False, rect="mod_TQ"):
    """The face plate with its screws and test points; its print is the wall's own tile."""
    slab(k, (-9.3, 9.3), (-4.2, -0.05), (-41, 41), "plate")
    u0, v0, u1, v1 = k.rects[rect][0]
    du, dv = (u1 - u0) * 0.2 / 19.7, (v1 - v0) * 1.75 / 85.5
    k.quad([(9.3, 0, -41), (-9.3, 0, -41), (-9.3, 0, 41), (9.3, 0, 41)], (u0 + du * 2, v0 + dv, u1 - du * 2, v1 - dv))
    studs(k, 0, 0, 0, fine)
    for u, r in ina.SCREWS:  # shanks: the long ones hold the module in the chassis, the short ones hold the bracket
        stud(k, 0, -4.2 - (7 if r > 3 else 3.0), u, [(r * 0.6, 0, "tin"), (r * 0.6, 7 if r > 3 else 3.0, "tin")], 6)
        if r > 3:
            stud(k, 0, -6.2, u, [(r * 0.95, 0, "cast"), (r * 0.95, 1.4, "cast")], 12 if fine else 6)


# --- the wing with the gauges and the refrigeration unit ---


def cave(f, m, back, wide_only=False):
    """Dark walls behind an opened wide door."""
    v = m["cd_void"]
    out = [f.box("back", (600, 1690), (back, back + 3), (76, 2002), v)]
    for s in ((597, 600), (1686, 1689.5)):
        out.append(f.box("side", s, (67, back), (76, 2002), v))
    out.append(f.box("floor", (600, 1686), (66, back), (76, 96), v))
    out.append(f.box("ceiling", (600, 1686), (66, back), (1996, 2002), v))
    return out


def gauge_backs(k, sign):
    """Behind the navy panel: cases of the five gauges with their capillary tubes, fuse holders, the lamps' wires tied to a loom. Stand-ins."""
    d = bay.PANEL_D + 3

    def at(px_, py):
        s, z = bay.sz(px_, py)
        return sign * s, z

    gauges_ = ((1097, 314), (1002, 458), (1199, 459), (1002, 602), (1199, 604))
    for x, z in (at(*g) for g in gauges_):
        stud(k, x, d, z, [(60, 0, "iron"), (60, 34, "iron"), (52, 40, "iron")], 20)
        stud(k, x, d + 40, z - 20, [(9, 0, "gold"), (9, 16, "gold")], 6)
        pts = [
            (x, d + 54, z - 20),
            (x, d + 70, z - 60),
            (sign * 316 + (x - sign * 316) * 0.4, d + 62, max(1200, z - 150)),
            (sign * 330, d + 50, 1172),
        ]
        inside.cable(k, pts, 2.2, "copper", 5, 5)
    loom = []
    for i in range(4):
        for px_, c in ((1040, "wred"), (1072, "wyellow"), (1119, "lead"), (1150, "lead"), (1181, "wred")):
            x, z = at(px_, 129 + 29.3 * i)
            r = 6 if px_ > 1100 else 4
            stud(k, x, d, z, [(r, 0, "block"), (r, 30 if r > 5 else 16, "block")], 8)
            loom.append((x, z, 30 if r > 5 else 16, c))
    bus = sign * bay.sz(1096, 0)[0]
    for i, (x, z, deep, c) in enumerate(loom):
        y = d + deep
        k.wire(
            [
                (x, y - 1, z),
                (x, y + 9, z - 3),
                ((x + bus) / 2, y + 14, z - 8),
                (bus + (i % 5 - 2) * 2.4, d + 38 + i % 4 * 2.4, z - 26),
                (bus + (i % 5 - 2) * 2.4, d + 38 + i % 4 * 2.4, 1690),
            ],
            1.1,
            c,
            4,
        )
    for z in (1870, 1800, 1730, 1695):
        slab(k, (bus - 8, bus + 8), (d + 35, d + 50), (z, z + 5), "white")


def cooler_more(k, sign):
    """The unit's rear frame, tray, lines and drain that the closed model does not show: drawn from the front photo's logic, no photo from behind."""

    def box(s, d, z, c):
        slab(k, tuple(sorted((sign * s[0], sign * s[1]))), d, z, c)

    for s in ((106, 126), (525, 545)):
        box(s, (400, 420), (214, 1026), "tan")
        for z in ((214, 232), (1008, 1026)):
            box(s, (122, 400), z, "tan")
    for z in ((214, 232), (1008, 1026)):
        box((126, 525), (402, 420), z, "tan")
    box((126, 525), (122, 400), (214, 217), "iron")
    # where the cut ends of the front picture lead: back along the side, then to the unions on the rear frame
    ends = (
        (795, 170, 6, "copper", 700),
        (757, 175, 10, "copper", 610),
        (676.5, 140, 6.5, "hose", 520),
        (610, 190, 9, "tan", 430),
        (380, 160, 12, "hose", 330),
    )
    for i, (z, d, r, c, foot) in enumerate(ends):
        s = 440 - 62 * i
        inside.cable(
            k,
            [
                (sign * 505.5, d, z),
                (sign * 512, d + 45, z),
                (sign * 508, 330, (z * 2 + foot) / 3),
                (sign * (s + 20), 378, foot),
                (sign * (s - 40), 384, foot),
            ],
            r,
            c,
            8,
            5,
        )
        stud(k, sign * (s - 40), 376, foot, [(r + 6, 0, "gold"), (r + 6, 24, "gold")], 6)
    for u, z in ((400, 960), (300, 975)):
        inside.cable(
            k,
            [(sign * u, 225, z), (sign * u, 320, z + 12), (sign * (u + 40), 390, z - 20), (sign * (u + 40), 392, 760)],
            8,
            "copper",
            8,
            5,
        )
