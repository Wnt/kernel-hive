"""The main board of the Dragon 32 with everything that stands on it, and the black cover over the cartridge connector.
Places come from dragon32_layout.py, in millimetres of the closed case (dragon32_case.py)."""

import math

import bits
import geo
import pipeline as pl
from machines import dragon32_layout as lay
from machines.dragon32_layout import THICK, ZB, X, Y

COL, RECTS = {}, {}  # colour patches and pictures of the atlas; filled by `open_kit`
SOCKETED = ("IC15", "IC17", "IC18")  # these three sit higher than the rest in the photos


def kit():
    return bits.Kit(COL, RECTS)


def ring(x, y, r, n=16):
    return [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)]


def slab(m, name, pts, holes, r, front, back, side):
    """Bare board; front, back: (material slot, function from x, y to uv); side: uv of its edge."""
    ob = geo.prism(name, pts, "z", ZB - THICK, ZB, m[0])
    geo.cut(ob, [geo.cylinder("t", r, ZB - 5, ZB + 5, "z", None, q, 14) for q in holes])
    for x in m[1:]:
        ob.data.materials.append(x)
    layer = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        up, down = f.normal.z > 0.5, f.normal.z < -0.5
        slot, uv = back if down else front
        f.material_index = slot
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            layer[li].uv = uv(c.x, c.y) if up or down else side
    return ob


def board(m):
    def uv(x, y):
        return (x - X(0)) / 0.1004 / lay.W, 1 - (Y(0) - y) / 0.0993 / lay.H

    pts = [(X(x), Y(y)) for x, y in reversed(lay.OUTLINE)]
    return slab(
        (m["board"], m["boardback"]),
        "bits_board",
        pts,
        [(X(x), Y(y)) for x, y in lay.HOLES],
        1.9,
        (0, uv),
        (1, uv),
        (2310 / lay.W, 1 - 700 / lay.H),
    )


def disc(k, dia, lean, col, th=2.6):
    """Ceramic capacitor on two leads along x, leaning over to the rear."""
    a, r = math.radians(lean), dia / 2
    for s in (-1, 1):
        k.wire(
            [(s * 2.5, 0, -0.2), (s * 2.1, 0.2, 1.4), (s * 1.9, 0.2 + 1.6 * math.sin(a), 1.4 + 1.6 * math.cos(a))], 0.3
        )
    k.m = (
        k.m
        @ bits.Matrix.Translation((0, 0.2, 1.4))
        @ bits.Matrix.Rotation(-a, 4, "X")
        @ bits.Matrix.Translation((0, 0, r + 0.3))
    )
    k.tube(
        [(r * 0.55, -th / 2), (r * 0.93, -th * 0.33), (r, 0), (r * 0.93, th * 0.33), (r * 0.55, th / 2)], col, "y", 14
    )


def lying(k, dia, ln, col, strip=None, n=16, ends="captop"):
    """Electrolytic capacitor along x on the board, its plus end with a groove at the left."""
    r = dia / 2
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((0, 0, r + 0.1))
    k.tube(
        [(r * 0.8, -ln / 2, ends), (r, -ln / 2 + 0.5), (r, ln / 2 - 0.5, ends), (r * 0.8, ln / 2, ends)],
        col,
        "x",
        n,
        strip,
    )
    k.m = keep


BODY = {"d": (4.2, 1.0), "g": (4.2, 1.0), "c": (8.4, 1.6), "w": (9.4, 0.4)}


def small(k):
    for kind, x, y, turn, _ in lay.SMALL:
        k.at(X(x), Y(y), ZB, turn)
        ln, r = BODY.get(kind, (6.3, 1.2))
        if kind == "c":
            k.axial(ln, r, 11.8, "choke")
        else:
            k.axial(ln, r, 11.6, "resistor", f"s_{kind}", n=7)
    for x, y, turn, dia, col, lean in lay.DISCS:
        disc(k.at(X(x), Y(y), ZB, turn), dia, lean, col)
    for x, y, turn, _ in lay.FLAT:
        k.at(X(x), Y(y), ZB, turn).box(4.4, 2.2, 3.6, "ochre", z=0.4, taper=0.3)
        for s in (-1, 1):
            k.wire([(s * 2.3, 0, 1.4), (s * 2.5, 0, -0.2)], 0.3)
    for x, y, col in lay.BEADS:
        k.at(X(x), Y(y), ZB).tube(
            [(0.7, 1.4), (1.6, 2.2), (2.3, 3.8), (2.3, 5.2), (1.6, 6.6), (0.6, 7.2)], col, "z", 12
        )
        for s in (-1, 1):
            k.wire([(s * 1.3, -1.4, -0.2), (s * 0.7, 0, 2.2)], 0.3)
    for x, y, dia, h, col, _ in lay.CANS:
        k.at(X(x), Y(y), ZB).can(dia, h, col)
    for x, y, turn, dia, ln, col, _ in lay.LYING:
        lying(k.at(X(x), Y(y), ZB, turn), dia, ln, col)
        for s in (-1, 1):
            k.wire([(ln / 2 - 0.3, s * 1.2, dia / 2), (6.0, s * 1.3, dia / 2 - 0.6), (6.2, s * 1.3, -0.2)], 0.3)
    for i, (x, y) in enumerate(lay.TRANSISTORS):
        k.at(X(x), Y(y), ZB, (90, 90, 0, -90, 180)[i])
        n = k._add(
            [
                (r * math.cos(a), r * math.sin(a), z)
                for z, r in ((2.6, 2.3), (7.0, 2.3))
                for a in (math.radians(-40 + 32.5 * j) for j in range(9))
            ]
        )
        for j in range(9):
            j2 = (j + 1) % 9
            k.poly([n + j, n + j2, n + 9 + j2, n + 9 + j], "transistor")
        k.poly([n + 8 - j for j in range(9)], "transistor")
        k.poly([n + 9 + j for j in range(9)], "transistor")
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0.6, 2.8), (q, 0.6, -0.2)], 0.25)
    for name, x, y, turn, w, d, _ in lay.CRYSTALS:
        k.at(X(x), Y(y), ZB, turn).box(w, d, 3.6, "crystal", z=0.4, top=name.lower(), taper=0.5)
        if turn == 0:
            k.box(w + 0.8, 0.8, 4.0, "crystal", y=-d / 2, z=0.2)
        else:
            k.box(0.8, d + 0.8, 4.0, "crystal", x=-w / 2, z=0.2)
        for s in (-1, 1):
            k.wire(
                [(s * 2.4, -d / 2, 1.8), (s * 2.4, -d / 2 - 2.2, 1.6), (s * 2.4, -d / 2 - 2.6, -0.2)]
                if turn == 0
                else [(-w / 2, s * 2.4, 1.8), (-w / 2 - 2.2, s * 2.4, 1.6), (-w / 2 - 2.4, s * 2.4, -0.2)],
                0.3,
            )
    x, y = lay.GREEN_TRIMMER
    k.at(X(x), Y(y), ZB).tube([(3.4, 0.6), (3.8, 1.0), (3.8, 2.6), (3.5, 2.9)], "trimmer", "z", 18)
    k.tube([(1.3, 2.9), (1.3, 3.4)], "brass", "z", 10)
    k.box(2.0, 0.5, 0.05, "black", z=3.4)
    x, y = lay.POT
    k.at(X(x), Y(y), ZB).box(9.4, 8.6, 1.2, "black", z=3.6)
    k.tube(
        [(4.6, 4.8), (4.6, 6.2), (3.6, 6.2, "crystal"), (3.6, 6.6, "crystal"), (1.6, 6.9, "crystal")], "black", "z", 18
    )
    k.box(4.4, 0.8, 0.05, "black", z=6.92)
    for s in (-1, 0, 1):
        k.box(1.0, 0.5, 4.6, "pin", x=s * 2.5, y=-4.0, z=-0.2)
    x, y, w, d = lay.RELAY
    k.at(X(x), Y(y), ZB).box(w, d, 11.0, "relay", z=0.3, top="relay", taper=0.25)
    x, y = lay.FILM
    k.at(X(x), Y(y), ZB, 4).box(10.6, 5.4, 7.0, "yellow", z=0.2, top="film", taper=0.3)


def headers(k):
    """White nine-way header of the power cable and the row of sixteen pins for the keyboard."""
    x, y, n = lay.PL6
    k.at(X(x), Y(y), ZB).box(35.8, 5.6, 3.2, "white")
    k.box(35.8, 1.4, 6.4, "white", y=2.8)
    for i in range(n):
        k.box(1.1, 1.1, 14.4, "pin", x=(i - (n - 1) / 2) * 3.96, z=-0.2, taper=0.12)
    x, y, n = lay.PL1
    k.at(X(x), Y(y), ZB).box(n * 2.54, 2.5, 2.5, "socket")
    for i in range(n):
        k.box(0.64, 0.64, 9.0, "pin", x=(i - (n - 1) / 2) * 2.54, z=-0.2, taper=0.1)


def mainboard(m):
    k = kit()
    small(k)
    headers(k)
    for c in lay.CHIPS:
        _, ref, x, y, n, _, turn, _ = c
        if ref not in SOCKETED:
            continue
        ln = n / 2 * 2.54
        k.at(X(x), Y(y), ZB, turn)
        for s in (-1, 1):
            k.box(3.2, ln + 0.8, 3.6, "socket", x=s * 7.62)
            k.box(12.2, 2.4, 3.0, "socket", y=s * (ln / 2 - 0.8))
            for i in range(n // 2):
                k.box(1.1, 1.3, 0.05, "gold", x=s * 7.62, y=-ln / 2 + 1.27 + i * 2.54, z=3.6)
    for c in (q for q in lay.CHIPS if q[0] == "mainboard"):
        _, ref, x, y, n, wide, turn, _ = c
        k.at(X(x), Y(y), ZB, turn).dip(n, 15.24 if wide else 7.62, ref)
    return [board(m), k.make("bits_small", m["bits"])]


def chips(m):
    out = {}
    for name, ref, x, y, n, wide, turn, _ in lay.CHIPS:
        if name == "mainboard":
            continue
        k = out.setdefault(name, kit())
        up = 3.6 if ref in SOCKETED else 0
        k.at(X(x), Y(y), ZB, turn).dip(n, 15.24 if wide else 7.62, "ram" if name == "ram" else ref, False, up)
        if ref == "IC18":  # round paper label
            k.at(X(x), Y(y) - 1.6, ZB + up + 4.23)
            r = 5.4
            i0 = k._add([(px, py, 0) for px, py in ring(0, 0, r, 24)])
            u0, v0, u1, v1 = RECTS["dot13"][0]
            k.poly(
                [i0 + i for i in range(24)],
                [
                    (u0 + (u1 - u0) * (0.5 + px / 11.2), v0 + (v1 - v0) * (0.5 + py / 11.2))
                    for px, py in ring(0, 0, r, 24)
                ],
            )
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def screws(m, name, at, z=ZB, length=8.0):
    k = kit()
    for x, y in at:
        k.at(x, y, z).screw(2.9, 0, 1.7)
        k.tube([(1.4, 0), (1.4, -length + 1), (0.4, -length)], "pin", "z", 8)
    return [k.make(f"bits_{name}", m["bits"])]


# --- connectors --------------------------------------------------------------------------------


def side_connectors(m):
    """Rear halves of the three DIN sockets, the reset switch, and the rear half of the printer header."""
    k = kit()
    for y in (204.8, 225.0, 245.2):
        k.at(-119.2, y, ZB)
        for s in (-1, 1):
            k.box(8.6, 1.6, 17.6, "socket", x=0.8, y=s * 9.2)
        k.box(5.0, 16.8, 15.4, "socket", x=-0.9)
        k.box(3.0, 9.0, 18.6, "socket", x=-1.6)
        for i, q in enumerate((-4.8, -2.4, 0, 2.4, 4.8)):
            k.wire(
                [
                    (1.4, q, 11 - abs(q) * 0.8),
                    (3.6 + (i % 2), q, 10 - abs(q) * 0.8),
                    (4.0 + (i % 2) * 1.6, q, 6),
                    (4.0 + (i % 2) * 1.6, q, -0.2),
                ],
                0.4,
                "tin",
            )
        k.box(12.0, 20.1, 19.3, "socket", x=-9.1)
    # push switch: blue foot, red body, white slider and a spring round it
    k.at(-112.0, 272.6, ZB)
    k.box(21.0, 7.6, 5.4, "switchblue", taper=0.1)
    k.box(20.0, 7.0, 5.4, "switchred", z=5.4, taper=0.6)
    k.box(15.0, 1.6, 0.9, "white", x=-4.0, z=10.8)
    for i in range(3):
        for s in (-1, 1):
            k.box(1.0, 0.6, 3.0, "brass", x=i * 2.6 + 1.0, y=s * 2.4, z=10.6)
    k.at(-122.4, 272.9, 14.2).tube([(2.1, -7.4), (2.1, 0)], "white", "x", 12)
    turn = [(-7.2 + i * 0.29, 2.7 * math.cos(i * math.pi / 3), 2.7 * math.sin(i * math.pi / 3)) for i in range(25)]
    k.wire(turn, 0.24, "tindark")
    # rear block of the printer header, its two nuts, and a narrow flange that fills its port
    y = 144.6
    k.at(-121.9, y, ZB + 0.05).box(7.6, 46.0, 8.3, "headerblue", taper=0.2)
    k.box(2.6, 38.0, 0.06, "headerdark", x=0.6, z=8.3)
    for s in (-1, 1):
        k.at(-122.6, y + s * 17.9, ZB + 8.3).tube([(3.3, 0), (3.3, 0.05)], "headerdark", "z", 6)
        k.tube([(2.9, 0.05), (2.9, 1.9), (1.4, 1.9), (1.4, 2.8), (0.9, 3.1)], "brass", "z", 6)
        k.at(-134.8, y + s * 22.6, 2.9).box(0.4, 1.6, 14.0, "headerblue")
    k.at(-133.2, 192.5, 7.4).box(0.4, 4.4, 10.0, "black")  # and at the end of the row of sockets
    for z, h in ((2.9, 1.3), (15.8, 1.1)):
        k.at(-134.8, y, z).box(0.4, 43.8, h, "headerblue", floor=True)
    return [k.make("bits_side", m["bits"])]


def cartridge_pins(m):
    """Two rows of bent pins from the edge socket into the board."""
    k = kit()
    x, y, n = lay.PL7
    for i in range(n):
        q = Y(y) + ((n - 1) / 2 - i) * 2.54
        for a, z in ((X(x - 29), 16.0), (X(x + 9), 10.6)):
            k.wire([(98.2, q, z), (a + 1.6, q, z - 0.3), (a, q, z - 1.8), (a, q, ZB - 0.2)], 0.38, "tin")
    k.at(97.2, 209.7, 15.4).box(
        0.6, 67.0, 6.2, "black"
    )  # ESTIMATE: closes the slit over the pins, black in the photos of the port
    return [k.make("bits_cartridge", m["bits"])]


def cover(m):
    """Black cover: it hides the edge socket from above and guides the cartridge. ESTIMATE: its walls."""
    p, mat = [], m["cover"]
    x0, x1, y0, y1 = 92.0, 137.0, 156.6, 267.6

    def box(a, b, c, d, e, f, r=0.0):
        p.append(geo.box("cover", (b - a, d - c, f - e), ((a + b) / 2, (c + d) / 2, e), mat, r, 2))

    lid = geo.prism(
        "cover",
        [
            (x0, y0 - 1.2),
            (137.2, y0 - 1.2),
            (137.2, y0 + 4),
            (146.4, y0 + 4),
            (146.4, y1 - 6),
            (137.2, y1 - 6),
            (137.2, y1 + 1.2),
            (x0, y1 + 1.2),
        ],
        "z",
        34.0,
        35.6,
        mat,
    )
    geo.cut(lid, [geo.cylinder("t", 8.6, 30, 40, "z", None, (122.0, 212.0), 28)])
    geo.bevel(lid, 0.6, 2, 40)
    p.append(lid)
    box(x0, x0 + 1.5, y0, y1, 16.6, 34.2)  # down to the pins of the connector
    for a, b in ((y0, 176.0), (243.4, y1)):
        box(x0, x0 + 1.5, a, b, ZB + 0.1, 19.4)
    for a in (y0, y1 - 1.5):
        box(x0, 110.4, a, a + 1.5, ZB + 0.1, 34.2)
        box(110.4, x1, a, a + 1.5, 4.4, 34.2)
    for y, a, b, w in ((153.1, 148.2, y0 + 0.4, 31.0), (270.4, y1 - 0.4, 274.2, 14.0)):
        foot = geo.box("cover", (w, b - a, 1.5), (x0 + w / 2 if w > 20 else 103.0, (a + b) / 2, ZB + 0.05), mat, 0)
        geo.cut(foot, [geo.cylinder("t", 1.8, ZB - 2, ZB + 5, "z", None, (103.4, y), 14)])
        p.append(foot)
    return p


__all__ = [
    "board",
    "cartridge_pins",
    "chips",
    "cover",
    "disc",
    "kit",
    "lying",
    "mainboard",
    "ring",
    "screws",
    "side_connectors",
    "slab",
]
