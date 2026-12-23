"""The inside of the three bodies of the cabinet: coloured frames with their cards, the wiring side, the hinge bays; the card that is
shown by itself. Everything is drawn in the module frame of elea9003_inside_layout.py and then set into the body."""

import math
import random

import bits
import geo
from inside import smooth
from machines import elea9003_inside_layout as lay

H, D = lay.CARD
KINDS = "bbbbbbbbbbbbddddooooo" * 3 + "j"


def bar(k, u0, u1, w0, w1, z0, z1, col, skip=""):
    """Box between two corners; `skip` leaves out faces nobody sees: f front, b back, l left, r right, t top, d underside."""
    p = [(u0, w0, z0), (u1, w0, z0), (u1, w1, z0), (u0, w1, z0), (u0, w0, z1), (u1, w0, z1), (u1, w1, z1), (u0, w1, z1)]
    n = k._add(p)
    for way, q in (
        ("f", (0, 1, 5, 4)),
        ("r", (1, 2, 6, 5)),
        ("b", (2, 3, 7, 6)),
        ("l", (3, 0, 4, 7)),
        ("t", (4, 5, 6, 7)),
        ("d", (3, 2, 1, 0)),
    ):
        if way not in skip:
            k.poly([n + i for i in q], col)


def front(k, u0, u1, z0, z1, w, rect):
    k.quad([(u0, w, z0), (u1, w, z0), (u1, w, z1), (u0, w, z1)], rect)


def rear(k, u0, u1, z0, z1, w, rect):
    k.quad([(u1, w, z0), (u0, w, z0), (u0, w, z1), (u1, w, z1)], rect)


def stud(k, r, u, w, z, h, col, n=8):
    """Round thing that stands out by h from the plane w: h < 0 toward the card side."""
    pts = [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]
    a, b = (k._add([(u + x, q, z + y) for x, y in pts]) for q in (w, w + h))
    for i in range(n):
        j = (i + 1) % n
        q = [a + i, a + j, b + j, b + i]
        k.poly(q if h < 0 else q[::-1], col)
    q = [b + i for i in range(n)]
    k.poly(q if h < 0 else q[::-1], col)


# --- card side ----------------------------------------------------------------


def window(k, c, x0, xo, r):
    """One row of a coloured frame: a plate with an opening whose corners are cut, its rim, and the guide blocks above and below."""
    rect = "fr_" + c
    z0, z1 = lay.opening(r)
    top = lay.TOP - lay.ROW * r
    u0, v0, u1, v1 = k.rects[rect][0]
    q = 9.0 if c == "y" else 3.0
    a, b = xo, xo + lay.WIDE
    inner = [(a + q, z0), (b - q, z0), (b, z0 + q), (b, z1 - q), (b - q, z1), (a + q, z1), (a, z1 - q), (a, z0 + q)]
    lo = top - lay.ROW + 0.4
    outer = [
        (a + q, lo),
        (b - q, lo),
        (x0 + lay.PLATE, z0 + q),
        (x0 + lay.PLATE, z1 - q),
        (b - q, top),
        (a + q, top),
        (x0, z1 - q),
        (x0, z0 + q),
    ]
    corner = {1: (x0 + lay.PLATE, lo), 3: (x0 + lay.PLATE, top), 5: (x0, top), 7: (x0, lo)}

    def uv(p):
        return (u0 + (u1 - u0) * (p[0] - x0) / lay.PLATE, v0 + (v1 - v0) * (p[1] - top + lay.ROW) / lay.ROW)

    for i in range(8):
        j = (i + 1) % 8
        ring = [outer[i], *([corner[i]] if i in corner else []), outer[j], inner[j], inner[i]]
        n = k._add([(x, 0, z) for x, z in ring])
        k.poly(list(range(n, n + len(ring))), [uv(p) for p in ring])
        n = k._add(
            [
                (inner[i][0], 0, inner[i][1]),
                (inner[j][0], 0, inner[j][1]),
                (inner[j][0], 9, inner[j][1]),
                (inner[i][0], 9, inner[i][1]),
            ]
        )
        k.poly([n, n + 1, n + 2, n + 3], "yeldark" if c == "y" else "grndark")
    for x in (x0, x0 + lay.PLATE):  # edges of the plate
        n = k._add([(x, 0, lo), (x, 6, lo), (x, 6, top), (x, 0, top)])
        k.poly([n, n + 1, n + 2, n + 3], "yeldark" if c == "y" else "grndark")
    k.quad([(a, 9, z0), (b, 9, z0), (b, lay.BACK, z0), (a, lay.BACK, z0)], "sh_" + c)
    k.quad([(b, 9, z1), (a, 9, z1), (a, lay.BACK, z1), (b, lay.BACK, z1)], "sh_" + c)
    for x in (x0 + 7, x0 + lay.PLATE - 9):
        for z in (top - 38, top - lay.ROW + 38):
            stud(k, 5, x, 0, z, -3, "alu")
            t = math.radians(25 + 50 * ((r + round(x)) % 4))
            du, dz, e, f = 4.4 * math.cos(t), 4.4 * math.sin(t), 0.7 * math.sin(t), 0.7 * math.cos(t)
            n = k._add(
                [
                    (x - du + e, -3.1, z - dz - f),
                    (x + du + e, -3.1, z + dz - f),
                    (x + du - e, -3.1, z + dz + f),
                    (x - du - e, -3.1, z - dz + f),
                ]
            )
            k.poly([n, n + 1, n + 2, n + 3], "void")


OUTLINE = [
    (lay.NOTCH[1], 0),
    (H - lay.NOTCH[1], 0),
    (H - lay.NOTCH[1], lay.NOTCH[0]),
    (H, lay.NOTCH[0]),
    (H, D),
    (0, D),
    (0, lay.NOTCH[0]),
    (lay.NOTCH[1], lay.NOTCH[0]),
]
SHOWN = [(25, 0), (H - 25, 0), (H - 25, 13.6), (H, 13.6), (H, D), (0, D), (0, 13.6), (25, 13.6)]


def card(k, u, z0, kind, w0=4.0, outline=OUTLINE, pics=None):
    """A card on edge: component side to the left. (a, b) as in the pictures: a down from the upper edge, b back from the front edge."""
    left, right = pics or ("c_" + kind, "s_" + kind)
    n = len(outline)
    at = [k._add([(u + s * 0.8, w0 + b, z0 + H - a) for a, b in outline]) for s in (-1, 1)]
    for base, name, flip in ((at[0], left, True), (at[1], right, False)):
        p, q, r, t = k.rects[name][0]
        order = list(range(n))[:: -1 if flip else 1]
        k.poly(
            [base + i for i in order],
            [(p + (r - p) * outline[i][0] / H, t - (t - q) * outline[i][1] / D) for i in order],
        )
    col = {"o": "edgeo", "d": "edged"}.get(kind, "edge")
    for i in (0, 1, 2, 6, 7):  # the edges that can be seen from the front
        j = (i + 1) % n
        k.poly([at[0] + i, at[1] + i, at[1] + j, at[0] + j], col)


def cards(k, m, skip, seed):
    """All frames and cards of a module. skip: rows (column, row) without a frame, and slots (column, row, n) without a card."""
    rnd = random.Random(seed)
    for c in "gy":
        x0, xo = m.column(c)
        for r in range(lay.ROWS):
            if (c, r) in skip:
                continue
            window(k, c, x0, xo, r)
            z0, _ = lay.opening(r)
            for s in (0.27, 0.73):  # two silver capacitors at the right end of a row
                z = z0 + 122 * s
                keep = k.m
                k.m = keep @ bits.Matrix.Translation((xo + lay.WIDE - 4.5, 16, z))
                k.tube([(3.6, -13), (3.6, 13)], "capsilver", "z", 6)
                k.m = keep
            if c == "g":
                front(k, xo - 9, xo - 1, z0 + 6, z0 + 116, -0.6, "label")
            for n in range(lay.SLOTS):
                kind = rnd.choice(KINDS)
                if (c, r, n) not in skip and (c, r, "all") not in skip:
                    card(k, lay.slot(xo, n), z0 + 0.5, kind)


def grey_block(k, m):
    """What stands in the first green row of the core at Bibbiena: a grey block at the right, loose red leads beside it."""
    _, xo = m.column("g")
    z0, z1 = lay.opening(0)
    bar(k, xo + 205, xo + 345, -14, 120, z0 + 4, z1 - 4, "block2")
    for i in range(12):
        bar(k, xo + 209 + 11.4 * i, xo + 211 + 11.4 * i, -14.8, -14, z0 + 10, z1 - 10, "aludark", "b")
    for i in range(4):
        p = [
            (xo + 212, 40, z0 + 62 + 9 * i),
            (xo + 160, -4 - 5 * i, z0 + 74 + 7 * i),
            (xo + 95 + 9 * i, 6, z0 + 50 + 13 * i),
            (xo + 20, 110, z0 + 56 + 10 * i),
        ]
        k.wire(smooth(p, 4), 4.2, "hose", 6)


# --- wiring side --------------------------------------------------------------


def back(k, m, skip):
    """The plane behind the cards."""
    for c in "gy":
        _, xo = m.column(c)
        for r in range(lay.ROWS):
            if (c, r) not in skip:
                z0, _ = lay.opening(r)
                rear(k, xo, xo + lay.WIDE, z0 + 2, z0 + 120, lay.BACK, "backs")
                bar(k, xo, xo + lay.WIDE, lay.BACK - 0.5, lay.BACK - 0.4, z0 + 2, z0 + 120, "void", "blrtd")


def wiring(k, m, skip, seed, loose):
    """Connectors, guide combs, bare wires and bundles of every row. `loose`: the bundle beside each connector is a body of its own."""
    rnd = random.Random(seed)
    for c in "gy":
        x0, xo = m.column(c)
        body, dark = ("grn", "grndark") if c == "g" else ("yel", "yeldark")
        for r in range(lay.ROWS):
            if (c, r) in skip:
                continue
            z0, z1 = lay.opening(r)
            for z, s in ((z0, -1), (z1, 1)):
                a, b = sorted((z, z + s * 19))
                bar(k, xo - 4, xo + lay.WIDE + 4, lay.BACK + 0.8, 198, a, b, dark, "f")
                for n in range(lay.SLOTS):
                    u = lay.slot(xo, n)
                    bar(k, u - 4, u + 4, 198, 222, a + 0.6, b - 0.6, body, "f")
                for q in (5, 14):  # bare supply wires threaded through the combs
                    bar(k, xo - 14, xo + lay.WIDE + 14, 209, 211, a + q - 1, a + q + 1, "tin", "lr")
            rear(k, xo - 8, xo + lay.WIDE + 8, z0 - 41 + 19.5, z0 - 19.5, 200, "run_" + c)
            for n in range(lay.SLOTS):
                u = lay.slot(xo, n)
                bar(k, u - 5.5, u + 5.5, lay.BACK + 0.8, 204, z0 + 2, z0 + 120, "bluedark", "fbtd")
                rear(k, u - 5.5, u + 5.5, z0 + 2, z0 + 120, 204, f"con{rnd.randint(1, 5)}")
                if not loose or rnd.random() < 0.12:
                    continue
                v = u - 8.4
                t = rnd.uniform(1.0, 2.1)
                lo, hi = z0 + rnd.choice((-16, 6, 20)), z0 + rnd.choice((136, 112, 100))
                k.wire(
                    [
                        (v + rnd.uniform(-1, 1), 206, lo),
                        (v, 209, lo + 30),
                        (v + rnd.uniform(-1, 1), 209, hi - 30),
                        (v + 1.5, 206, hi),
                    ],
                    t,
                    "wire",
                    3,
                )


def terminal_strip(k, m):
    """The upright row of screw terminals between the two columns."""
    c = (m.green + lay.NEAR + lay.WIDE + m.yellow + lay.FAR) / 2
    bar(k, c - 38, c + 38, 190, 194, lay.TOP - 7 * lay.ROW, lay.TOP, "aludark", "f")
    bar(k, c - 20, c + 20, 194, 208, lay.TOP - 7 * lay.ROW, lay.TOP, "void", "fb")
    for r in range(lay.ROWS):
        z1 = lay.TOP - lay.ROW * r
        rear(k, c - 20, c + 20, z1 - lay.ROW, z1, 208, "term")
        for i in range(10):
            z = z1 - 19.6 - 13.7 * i
            for u in (c - 10, c + 10):
                stud(k, 3.4, u, 208, z, 3.4, "lug", 6)
            if i % 3 != 2:  # orange leads that come round from behind, at the side of the yellow frame
                k.wire([(c + 20, 202, z), (c + 31, 206, z + 1), (c + 37, 196, z + 4)], 2.0, "orangewire", 4)


def lacing(k, m):
    """White laced bundles beside the green frame, with a branch to every row that goes through a slot of the pale plate (brochure sheet 32)."""
    a, b = m.strip
    out = 1 if m.hinge == "r" else -1  # toward the hinge
    bar(k, a, b, 150, 154, 262, 1512, "alu", "f")
    u = (a + b) / 2 - out * 20
    z0, z1 = 380.0, 1480.0
    pts = [(u + 3 * math.sin(i * 1.7), 170, z0 + (z1 - z0) * i / 14) for i in range(15)]
    k.wire(pts, 10, "wire", 8)
    for i in range(38):
        z = z0 + 12 + i * (z1 - z0 - 20) / 37
        t = (z - z0) / (z1 - z0) * 14
        keep = k.m
        k.m = keep @ bits.Matrix.Translation((u + 3 * math.sin(t * 1.7), 170, z))
        for j in range(8):
            p, q = (math.tau * n / 8 for n in (j, j + 1))
            n = k._add(
                [(10.5 * math.cos(g), 10.5 * math.sin(g), h) for g, h in ((p, -0.7), (q, -0.7), (q, 0.7), (p, 0.7))]
            )
            k.poly([n, n + 1, n + 2, n + 3], "lace")
        k.m = keep
    for r in range(lay.ROWS):
        z = lay.opening(r)[0] + 60
        bar(k, u + out * 25 - 9, u + out * 25 + 9, 154, 155, z - 24, z + 24, "void", "f")
        for d in (-15, -5, 5, 15):
            k.wire(
                smooth(
                    [
                        (u, 172, z - 46),
                        (u + out * 9, 184, z - 22 + d / 2),
                        (u + out * 21, 176, z + d),
                        (u + out * 26, 150, z + d),
                    ],
                    3,
                ),
                4.4,
                "wire",
                6,
            )


# --- frame of the body, hinge bay ---------------------------------------------


def rails(k, m, uprights, open_at):
    """Bright metal round the module: rails above and below, the bar beside the hinge bay, the end posts. open_at: w of the opened side."""
    lo, hi = 8.0, lay.LONG - 8.0
    w0 = -lay.RECESS + 1.5
    for z0, z1, step in ((1512, 1588, 1), (262, 352, -1)):
        bar(k, lo, hi, w0, w0 + 14, *((z1 - 26, z1) if step > 0 else (z0, z0 + 26)), "alu")
        bar(k, lo, hi, w0 + 14, 2, *((z0 + 12, z1 - 8) if step > 0 else (z0 + 8, z1 - 12)), "aludark")
        bar(k, lo, hi, 2, open_at - 16, *((z0, z1 - 14) if step > 0 else (z0 + 14, z1)), "alu")
        bar(k, lo, hi, open_at - 16, open_at - 1.5, *((z1 - 26, z1) if step > 0 else (z0, z0 + 26)), "alu")
    bar(k, *m.rail, 1, 8, 352, 1512, "alu")
    a, b = m.bar
    bar(k, a, b, w0 + 6, 12, 352, 1512, "alu")
    bar(k, a + 8, b - 8, 12, open_at - 22, 262, 1512, "wall")
    bar(k, a, b, open_at - 22, open_at - 6, 352, 1512, "alu")
    s0, s1 = m.strip
    bar(k, s0, s1, 4, 8, 352, 1512, "aludark")
    f0, f1 = m.free
    bar(k, f0, f1, 3, 8, 352, 1512, "alu")
    if uprights:
        for u0, u1 in ((8, 34), (lay.LONG - 34, lay.LONG - 8)):
            bar(k, u0, u1, w0, 0, 262, 1588, "alu")
            bar(k, u0, u1, open_at - 24, open_at - 1.5, 262, 1588, "alu")


def bay(k, m, open_at, plates, level):
    """The hinge bay: a wall across it, sleeves for the red hoses, the plate with sockets at its head."""
    a, b = m.bay
    bar(k, a, b, 88, 92, 262, 1512, "wall")
    mid = (a + b) / 2
    for h in HOSES:
        for i in range(h[0]):
            z = h[level] + STEP * (i - (h[0] - 1) / 2)
            for way in (-1, 1) if level == 1 else (-1,):
                stud(k, 15, mid, 88 if way < 0 else 92, z, way * 10, "aludark", 10)
    if "f" in plates:
        front(k, mid - 60, mid + 60, 1436, 1506, 87.5, "sockets")
    if "b" in plates:
        rear(k, mid - 60, mid + 60, 1436, 1506, 92.5, "sockets")
    p = (a, a + 3) if m.hinge == "l" else (b - 3, b)
    bar(k, *p, -30, open_at - 30, 262, 1512, "wall")


# bundles of hoses between two hinge bays: (how many, height in the core, height in the wing, reach at both ends)
HOSES = ((4, 1300, 1190, 150), (3, 960, 900, 110), (4, 640, 520, 170))
STEP = 50


# --- the card by itself -------------------------------------------------------


def shown(k, u, z0):
    """The flip-flop card of the magazine picture, its parts standing on it (elea9003_inside_layout.PARTS)."""
    card(k, u, z0, "b", 4.0, SHOWN, ("show", "s_b"))
    home = k.m
    # board frame: x along the front edge (down), y toward the front, z off the component side (left)
    turn = bits.Matrix(((0, 0, -1, u - 0.8), (0, -1, 0, 4.0), (-1, 0, 0, z0 + H), (0, 0, 0, 1)))
    for kind, py in lay.PARTS:
        for i, px in enumerate(lay.TRANSISTORS if kind == "transistor" else lay.COLUMNS):
            a, b = lay.spot(px, py)
            here = home @ turn @ bits.Matrix.Translation((a, -b, 0))
            if i % 2 and kind not in ("transistor", "block"):
                here = here @ bits.Matrix.Rotation(math.pi, 4, "Z")
            k.m = here
            if kind == "transistor":
                k.tube([(5.0, 0.8), (5.0, 1.8), (4.2, 1.8), (4.2, 6.6), (3.6, 7.2)], "tubeblack", "z", 14)
            elif kind == "tube":
                k.axial(17, 2.7, 19, "tubeblack", n=10)
            elif kind == "block":
                k.box(16, 5.2, 5, "block", z=0.6, top="w300" if py < 750 else "w100", taper=0.3)
                for s in (-1, 1):
                    k.wire([(s * 8, 0, 2.5), (s * 9.4, 0, 2.5), (s * 9.4, 0, -0.2)], 0.4)
            elif kind == "diode":
                k.axial(6, 1.3, 19, "bluedark", n=6)
            else:
                k.axial(15, 3.2, 19, "red", strip=kind, n=12)
    k.m = home


# --- into the machine ---------------------------------------------------------


def make(name, arts, mat, at, rz, *draw):
    """Draw in the module frame, then turn and set the object into its body."""
    k = bits.Kit(arts["in_uv"], arts["in"])
    for f in draw:
        f(k)
    return geo.move(k.make("bits_" + name, mat), at, (0, 0, rz))
