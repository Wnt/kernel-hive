"""The inside of the Atari 800XL: main board, the parts on it, the two shields and the expansion port's spring cover.
Places come from atari800xl_layout.py, in millimetres of the closed case (atari800xl_case.py)."""

import math

import bits
import geo
import pipeline as pl
from machines import atari800xl_layout as lay
from machines.atari800xl_layout import THICK, ZB, X, Y

COL = {}  # colour patches of the atlas; filled by `open_kit`
RECTS = {}
SH = 20.9  # underside of the pierced sheet
BODY = {
    "o": (5.0, 1.7),
    "r": (6.4, 1.2),
    "y": (6.4, 1.2),
    "p": (6.4, 1.2),
    "t": (7.4, 1.65),
    "b": (6.6, 1.6),
    "d": (4.4, 1.0),
    "w": (6.4, 1.2),
    "e": (11.0, 2.6),
    "s": (10.0, 2.4),
}


def kit():
    return bits.Kit(COL, RECTS)


def ring(x, y, r, n=16):
    return [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)]


def board(m):
    pts = [(X(x), Y(y)) for x, y in reversed(lay.OUTLINE)]
    ob = geo.prism("bits_board", pts, "z", ZB - THICK, ZB, m["board"])
    holes = [geo.cylinder("t", 4.2, ZB - 5, ZB + 5, "z", None, (X(x), Y(y)), 24) for x, y in lay.BOSS_HOLES]
    holes += [geo.cylinder("t", r * 0.1, ZB - 5, ZB + 5, "z", None, (X(x), Y(y)), 14) for x, y, r in lay.HOLES]
    holes += [
        geo.box("t", (X(c) - X(a), Y(b) - Y(d), 9), ((X(a) + X(c)) / 2, (Y(b) + Y(d)) / 2, ZB - 5), None, 0)
        for a, b, c, d in lay.SLOTS
    ]
    geo.cut(ob, holes)
    ob.data.materials.append(m["boardback"])
    layer = pl.layer(ob.data, "art").data
    x0, y0, x1, y1 = lay.PX
    for f in ob.data.polygons:
        f.material_index = int(f.normal.z < -0.5)
        flat = abs(f.normal.z) > 0.5
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            px, py = c.x / 0.1004 + 1950, (204.2 - c.y) / 0.0985 + 200
            layer[li].uv = ((px - x0) / (x1 - x0), 1 - (py - y0) / (y1 - y0)) if flat else (0.36, 1 - 0.12)
    return ob


def small(k):
    for i, (kind, x, y, turned) in enumerate(lay.SMALL):
        k.at(X(x), Y(y), ZB, 90 * turned)
        ln, r = BODY[kind]
        n = (x + 3 * y) // 7 % 6
        if kind == "e":
            k.axial(ln, r, 14.6, "navy", "e0", n=12)
        elif kind == "o":
            k.axial(ln, r, 13, "orange", n=7)
        elif kind == "b":
            k.axial(ln, r, 13, "bead")
        elif kind == "s":
            k.axial(ln, r, 13, "styrene", n=10)
        else:
            k.axial(ln, r, 13, "tan", {"r": f"r{int(n)}", "y": f"y{i % 2}"}.get(kind, kind + "0"), n=7)
    for x, y, dia in lay.CANS:
        k.at(X(x), Y(y), ZB).can(dia, 11.0 if dia < 9 else 17.0, "navy")
    for x, y, name in lay.CRYSTALS:
        k.at(X(x), Y(y), ZB).box(13.0, 9.6, 3.4, "crystalgrey", z=0.5, top=name, taper=0.4)
        for s in (-1, 1):
            k.wire([(6.4, s * 2.4, 2), (7.2, s * 2.4, 1.8), (7.2, s * 2.4, -0.2)], 0.3)
    for i, (x, y) in enumerate(lay.TRANSISTORS):
        k.at(X(x), Y(y), ZB, i * 60 % 180 - 90)
        k.tube([(2.2, 2.4), (2.3, 2.6), (2.3, 6.6), (2.1, 6.9)], "transistor", "z", 12)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 2.6), (q, 0, -0.2)], 0.25)
    for x, y in lay.PACKS:
        k.at(X(x), Y(y), ZB, 90).box(25.0, 2.1, 4.8, "sip", z=0.8, taper=0.3)
        for i in range(10):
            k.box(0.5, 0.3, 1.0, "pin", x=(i - 4.5) * 2.5, z=-0.1)
    x, y = lay.TRIMMER
    k.at(X(x), Y(y), ZB).tube(
        [(4.6, 0.8), (4.9, 1.2), (4.9, 3.0), (4.4, 3.5), (2.0, 3.5, "white"), (2.0, 3.0, "white")], "white", "z", 18
    )
    k.box(3.0, 0.7, 0.05, "black", z=3.05)


def cartridge_socket(k):
    x, y, n = lay.CARTRIDGE
    ln = n * 2.54 + 8
    k.at(X(x), Y(y), ZB)
    for s in (-1, 1):
        k.box(ln, 3.4, 10.6, "socket", y=s * 3.05)
        k.box(4.0, 2.7, 10.6, "socket", x=s * (ln / 2 - 2))
        for i in range(n):
            k.box(1.2, 0.5, 6.0, "contact", x=(i - (n - 1) / 2) * 2.54, y=s * 1.2, z=4.0)
    k.box(ln - 4, 2.7, 3.0, "black")


def keyboard_header(k):
    x, y, n = lay.KEYS
    ln = n * 2.54 + 2.4
    k.at(X(x), Y(y), ZB)
    for s in (-1, 1):
        k.box(1.6, ln, 8.6, "socket", x=s * 1.7)
    k.box(1.8, ln, 7.6, "socket")
    for i in range(n + 1):
        k.box(1.8, 0.7, 1.0, "socket", y=(i - n / 2) * 2.54, z=7.6)


def mainboard(m):
    k = kit()
    small(k)
    cartridge_socket(k)
    keyboard_header(k)
    for c in lay.CHIPS:
        _, _, x, y, n, wide, socket, turned, *_ = c
        if not socket:
            continue
        ln = n / 2 * 2.54
        k.at(X(x), Y(y), ZB, 0 if turned else 90)
        for s in (-1, 1):
            k.box(3.2, ln + 0.8, 3.6, "socket", x=s * 7.62)
            k.box(12.2, 2.6, 3.0, "socket", y=s * (ln / 2 - 0.9))
            for i in range(n // 2):
                k.box(1.1, 1.3, 0.05, "contact", x=s * 7.62, y=-ln / 2 + 1.27 + i * 2.54, z=3.6)
    return [board(m), k.make("bits_small", m["bits"])]


def chips(m):
    out = {}
    for name, ref, x, y, n, wide, socket, turned, *_ in lay.CHIPS:
        k = out.setdefault(name, kit())
        k.at(X(x), Y(y), ZB, 0 if turned else 90).dip(n, 15.24 if wide else 7.62, ref, False, 3.6 if socket else 0)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def board_screws(m):
    k = kit()
    for i, (x, y) in enumerate(lay.SCREWS):
        z = ZB + (1.0 if i < 3 else 0)
        k.at(X(x), Y(y), z).screw(2.9, 0, 1.9)
        k.tube([(1.4, 0), (1.4, -8), (0.4, -9)], "pin", "z", 8)
    return [k.make("bits_screws_board", m["bits"])]


# --- connectors --------------------------------------------------------------------------------


def side_connectors(m):
    """Bodies of the two controller ports behind the nine-pin faces of the closed machine."""
    k = kit()
    for py in lay.PORTS:
        y = Y(py) - 0.6
        k.at(0, y, ZB)
        k.box(13.5, 19.4, 14.0, "socket", x=175.0, taper=0.3)
        k.box(3.2, 31.0, 13.4, "socket", x=181.2, taper=0.2)
        k.box(12.0, 29.0, 2.2, "socket", x=177.0)
        for i in range(9):
            q = (i - 4) * 1.38
            px = X(lay.CONTACTS + 26 * (i % 2))
            k.wire(
                [
                    (168.6, q, 8.6 - 3.0 * (i % 2)),
                    (px + 0.6, q, 8.6 - 3.0 * (i % 2)),
                    (px, q, 7.4 - 3.0 * (i % 2)),
                    (px, q, -0.6),
                ],
                0.42,
            )
    return [k.make("bits_ports_side", m["bits"])]


def rear_connectors(m):
    """Bodies of the peripheral, monitor and power sockets and of the power switch."""
    k = kit()
    x = X(lay.SIO[0]) + 0.6
    k.at(x, 0, ZB)
    k.box(46.0, 16.5, 2.6, "socket", y=192.6, taper=0.2)
    k.box(34.6, 10.6, 16.2, "socket", y=195.6, taper=0.5)
    for s in (-1, 1):
        k.at(x + s * 19.7, Y(275), ZB + 2.6).tube([(2.1, 0), (1.9, 0.7), (1.0, 1.1)], "plate", "z", 12)
    for i in range(lay.SIO[2]):
        q, low = (i - 6) * 1.76, i % 2 == 0
        z, y = (5.6, 188.2) if low else (9.6, 185.2)
        k.at(x + q, 0, ZB).wire([(0, 190.6, z), (0, y + 0.8, z), (0, y, z - 0.9), (0, y, -0.6)], 0.5)
    out = []
    for cx, white in ((-11.3, False), (-133.2, True)):
        k.at(cx, 0, ZB)
        k.box(16.4, 12.0, 17.6, "socket", y=193.0, taper=0.3)
        shell = geo.box("flange", (16.4, 3.8, 17.6), (cx, 200.8, ZB), m["socket"], 0)
        flange = geo.box(
            "flange", (21.6, 1.7, 19.4), (cx, 202.8, ZB + 0.1), m["socket"], 0
        )  # flat and square, close behind the wall
        for o in (shell, flange):
            geo.cut(o, [geo.cylinder("t", 7.4, 196, 208, "y", None, (cx, 16.6 if cx > -50 else 16.2), 24)])
            out.append(o)
        if white:
            k.box(17.0, 6.0, 8.6, "white", y=184.2, taper=0.8)
        for s in (-1, 1):
            k.box(4.4, 6.0, 14.4, "socket", x=s * 5.9, y=186.0, taper=0.4)
            k.wire([(s * 3.0, 186.8, 6), (s * 3.4, 183.2, 5), (s * 3.4, 182.4, -0.4)], 0.45)
        k.wire([(0, 186.8, 9), (0, 181.4, 8), (0, 180.8, -0.4)], 0.45)
        k.box(8.0, 0.5, 11.0, "black", y=186.9, z=2)
    k.at(-163.8, 0, ZB)
    k.box(10.4, 9.0, 13.4, "red", y=197.0, taper=0.2)
    k.box(11.0, 1.2, 8.0, "plate", y=192.0)
    k.box(4.6, 3.6, 5.0, "red", y=203.0, z=6.5)
    for s in (-1, 1):
        for y in (191.8, 196):
            k.box(0.6, 1.6, 2.0, "pin", x=s * 3, y=y, z=-1.6)
    return [k.make("bits_ports_rear", m["bits"]), *out]


# --- sheet metal ---------------------------------------------------------------------------------


def modulator(m):
    a, b, c, d = lay.MODULATOR
    x0, x1, y1, y0 = X(a), X(c), 202.9, Y(d)
    cx, cy, w, h, top = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, SH - 2.0
    lp = lambda i, z: geo.xy(geo.rrect(w - 2 * i, h - 2 * i, max(0.2, 0.9 - i), 2, cx, cy), z)  # noqa: E731
    can = geo.loft("can", [lp(0.6, ZB + 0.3), lp(0, ZB + 0.3), lp(0, top - 0.9), lp(0.9, top)], m["modtin"], True, True)
    # crimped edge of the cover: a row of short tongues bent over each side
    rim = [geo.box("rim", (w + 0.4, h + 0.4, 1.2), (cx, cy, top - 1.9), m["modtin"], 0.2, 1)]
    for n, ln, side in ((7, h, 1), (4, w, 0)):
        for i in range(n):
            q, s2 = (i - (n - 1) / 2) * ln / n, ln / n - 1.8
            for s in (-1, 1):
                size = (0.7, s2, 4.6) if side else (s2, 0.7, 4.6)
                at = (cx + s * w / 2, cy + q, top - 5.0) if side else (cx + q, cy + s * h / 2, top - 5.0)
                rim.append(geo.box("tongue", size, at, m["modtin"], 0))
    k = kit()
    for px, py in ((1110, 490), (1260, 750)):
        k.at(X(px), Y(py), top).tube([(2.5, 0.02), (2.5, 0.05)], "black", "z", 16)
        k.tube([(1.3, 0.05), (1.3, 0.07)], "pin", "z", 10)
    k.at(X(1240), Y(400), top + 0.05).label("modlabel", 17, 31)
    for px in (1104, 1180, 1256, 1333):
        k.at(X(px), 0, 0).wire(
            [(0, y0 + 1, ZB + 3.4), (0, Y(960), ZB + 3.2), (0, Y(975), ZB + 2), (0, Y(975), ZB - 2.4)], 0.4
        )
    for s in (-1, 1):  # lugs that hold the can in the board
        k.at(cx + s * (w / 2 - 0.4), Y(580), 0).box(0.5, 5.0, 5.0, "plate", z=ZB - 3.2, floor=True)
    return [can, *rim, k.make("bits_modulator", m["bits"])]


def cartridge_guide(m):
    """Cream collar round the cartridge connector; it hooks into two slots of the board."""
    x, y = X(lay.CARTRIDGE[0]), Y(lay.CARTRIDGE[1])
    lp = lambda w, h, r, z, dy=0: geo.xy(geo.rrect(w, h, r, 3, x, y + 0.6 + dy), z)  # noqa: E731
    out = geo.loft(
        "guide",
        [
            lp(69.6, 30.6, 3.0, ZB + 0.3),
            lp(73.4, 34.0, 4.0, ZB + 0.3),
            lp(73.4, 34.0, 4.0, 45.4),
            lp(72.8, 33.4, 3.8, 45.9),
            lp(69.8, 30.6, 3.2, 45.9),
            lp(69.2, 30.0, 3.0, 24.6),
        ],
        m["case"],
        False,
        False,
    )
    floor = geo.prism("guidefloor", geo.rrect(69.6, 30.4, 3.0, 3, x, y + 0.6), "z", 22.6, 24.6, m["case"])
    geo.cut(floor, [geo.box("t", (43.0, 6.4, 9), (x, y, 19), None, 0)])
    block = geo.box("lip", (54.6, 14.0, 5.6), (x, y, 24.4), m["case"], 0.4, 1)  # raised block with one narrow slot
    geo.cut(block, [geo.box("t", (41.0, 2.4, 20), (x, y, 16), None, 0)])
    p = [out, floor, block]
    for s in (-1, 1):
        p.append(geo.box("rib", (6.4, 2.4, 1.4), (x + s * 23.8, y, 29.9), m["case"], 0.4, 1))
        for q in (-11.6, 12.8):
            p.append(geo.box("rib", (1.4, 5.0, 14.0), (x + s * 25.5, y + q, 24.4), m["case"], 0.2, 1))
    for a, b, c, d in lay.SLOTS:
        p.append(geo.box("hook", (2.4, 7.0, ZB + 0.6), ((X(a) + X(c)) / 2, (Y(b) + Y(d)) / 2, 3.0), m["case"], 0.3, 1))
    return p


def boxes(m, name, items):
    """Plain tin plates: (x0, x1, y0, y1, z0, z1)."""
    return [
        geo.box(name, (b - a, d - c, f - e), ((a + b) / 2, (c + d) / 2, e), m["tin"], 0) for a, b, c, d, e, f in items
    ]


def shield_top(m):
    """One pierced sheet over the board: nine rows of thirty holes, cut out for the cartridge guide and the modulator."""
    t, z = 0.6, SH
    prof = [
        (173.4, z),
        (173.4, z + t),
        (24.6, z + t),
        (23.4, 13.4),
        (16.4, 12.4),
        (15.8, 7.8),
        (8.2, 7.8),
        (8.2, 7.2),
        (16.4, 7.2),
        (17.0, 11.8),
        (24.0, 12.9),
        (25.2, z),
    ]
    sheet = geo.prism("sheet", prof, "x", -177.4, 132.6, m["tin"])
    geo.cut(sheet, [geo.box("t", (76.0, 60, 9), (1.1, 164.4, 17), None, 0)])
    cuts = [geo.box("t", (10.0, 16.0, 9), (X(1342), 148.6, 17), None, 0)]
    cuts += [geo.box("t", (8.6, 11.4, 9), (x, 148.2, 17), None, 0) for x in (-159.6, 108.6)]
    cuts += [geo.cylinder("t", 2.3, 17, 26, "z", None, (-161.0, 50.5), 14)]
    cuts += [geo.cylinder("t", 4.6, 4, 10.4, "z", None, (x, 12.4), 18) for x in (-81.2, 81.2)]
    cuts += [geo.box("t", (7.4, 4.2, 6), (x, 20.4, 10), None, 0) for x in (-81.2, 81.2)]
    geo.cut(sheet, cuts)
    geo.cut(
        sheet,
        [
            geo.cylinder("t", 1.75, 17, 26, "z", None, (-160.4 + 9.27 * i, 132.4 - 9.2 * j), 8)
            for i in range(30)
            for j in range(9)
        ],
    )
    p = [sheet]
    p += boxes(
        m,
        "skirt",
        [
            (-177.4, -176.8, 25, 173.4, 7.4, z),
            (132.0, 132.6, 25, 173.4, 7.4, z),
            (-177.4, -93.5, 172.8, 173.4, 7.4, z),
            (38.4, 132.6, 172.8, 173.4, 7.4, z),
        ],
    )
    tongue = geo.box("tongue", (35.0, 18.0, t), (X(1215), 181.6, z + 0.02), m["tin"], 0)
    geo.cut(tongue, [geo.box("t", (1.0, 13.0, 5), (X(1215) + dx, 187, z - 2), None, 0) for dx in (-8, 2, 9)])
    p.append(tongue)
    for x in (-159.6, 108.6):  # spring tabs in the cutouts near the corners
        p += boxes(
            m,
            "tab",
            [
                (x - 2.4, x - 1.2, 144.6, 153.6, z - 4.0, z + 0.3),
                (x + 1.2, x + 2.4, 144.6, 153.6, z - 4.0, z + 0.3),
                (x - 2.4, x + 2.4, 144.6, 146.0, z - 4.0, z - 3.4),
            ],
        )
    k = kit()
    k.at(-19.5, 91.5, z + t).box(107.0, 9.0, 12.4, "foam")
    k.at(-19.5, 46.0, z + t).box(107.0, 5.0, 3.0, "foam")
    k.at(X(1165), 180.4, z + t + 0.03).tube([(4.8, 0), (4.8, 0.05)], "white", "z", 20)
    return [*p, k.make("bits_foam", m["bits"])]


def shield_bottom(m):
    """ESTIMATE: shallow pan under the same ground frame; only its right edge and its bare metal show through the vents."""
    a, b, c, d = -177.4, 132.6, 8.4, 173.4
    # the well stands clear of the case's own well and bosses at the left and in front, where the board slides on its way out
    left, front = 4.2, 5.2

    def lp(i, z):
        k = i > 1
        w, h = b - a - 2 * i - left * k, d - c - 2 * i - front * k
        return geo.xy(geo.rrect(w, h, 1.5, 2, (a + b + left * k) / 2, (c + d + front * k) / 2), z)

    pan = geo.loft(
        "pan",
        [lp(0.0, 5.1), lp(0.0, 4.6), lp(9.4, 4.6), lp(12.6, -0.9), lp(13.0, -0.4), lp(10.0, 5.1)],
        m["tin"],
        False,
        False,
    )
    floor = geo.prism(
        "panfloor",
        geo.rrect(b - a - 25.2 - left, d - c - 25.2 - front, 1.5, 2, (a + b + left) / 2, (c + d + front) / 2),
        "z",
        -0.9,
        -0.4,
        m["tin"],
    )
    at = [(X(x), Y(y)) for x, y in lay.SCREWS[:3]]
    geo.cut(pan, [geo.cylinder("t", 4.6, 2, 8, "z", None, (x, 12.4), 18) for x in (-81.2, 81.2)])
    geo.cut(pan, [geo.cylinder("t", 1.8, 2, 8, "z", None, q, 12) for q in at])
    return [pan, floor]


def shield_bus(m):
    """Spring cover over the contacts of the expansion port, held by two screws."""
    x0, x1, z = 11.6, 86.6, 12.0
    t = 0.5
    prof = [
        (201.7, z),
        (201.7, z + t),
        (181.0, z + t),
        (175.6, ZB + 0.9),
        (173.9, ZB + 0.9),
        (173.9, ZB + 0.4),
        (175.9, ZB + 0.4),
        (181.3, z),
    ]
    hood = geo.prism("hood", prof, "x", x0, x1, m["tin"])
    geo.cut(hood, [geo.box("t", (1.3, 26.0, 20), (x0 + (x1 - x0) * i / 8, 186.0, 2), None, 0) for i in range(1, 8)])
    ears = boxes(
        m,
        "ear",
        [(1.2, x0 + 0.4, 173.9, 191.6, ZB + 0.05, ZB + 0.6), (x1 - 0.4, 97.0, 173.9, 191.6, ZB + 0.05, ZB + 0.6)],
    )
    ends = boxes(m, "end", [(x0, x0 + 0.5, 181.4, 201.7, ZB + 0.3, z), (x1 - 0.5, x1, 181.4, 201.7, ZB + 0.3, z)])
    k = kit()
    for px in (2010, 2868):
        k.at(X(px), Y(322), ZB + 0.6).screw(2.8, 0, 1.8)
    return [hood, *ears, *ends, k.make("bits_busscrews", m["bits"])]


__all__ = ["board_screws", "boxes", "cartridge_guide", "chips", "kit", "mainboard", "modulator", "rear_connectors", "ring", "shield_bottom",
           "shield_bus", "shield_top", "side_connectors"]  # fmt: skip
