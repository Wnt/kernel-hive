"""The CM-2's boards with all their parts: the processor board that is drawn out, four of its parts that are lifted off, the sequencer.
Frame of a board: x along the lamps, y from the lamps to the backplane, z out of the component side. Layout: cm2_board_layout.py."""

import math

import bits
from machines import cm2_board_layout as b
from machines import cm2_layout as lay

T = bits.Matrix.Translation
HALF = b.W / 2
BOARD = 1.7  # top of the bare board
HEAD = 10.6  # underside of the bar over the lamps


def turn(deg, axis):
    return bits.Matrix.Rotation(math.radians(deg), 4, axis)


def kit(arts):
    return bits.Kit(arts["boards"]["flat"], {n: [r] for n, r in arts["boards"]["xt"].items()})


def put(k, base, x, y, z=BOARD, rz=0.0):
    k.m = base @ T((x, y, z)) @ (turn(rz, "Z") if rz else bits.Matrix.Identity(4))
    return k


def bare(k, print_, edge, back):
    """The board itself, with holes' rings on its rear."""
    k.box(b.W, b.D, 1.6, edge, 0, b.D / 2, 0, top=print_)
    n = k._add([(-HALF, 0, -0.1), (HALF, 0, -0.1), (HALF, b.D, -0.1), (-HALF, b.D, -0.1)])
    k.poly([n + 3, n + 2, n + 1, n], back)


def dip(k, label, length, wide=6.7, h=3.3, pins=None, simple=False):
    """Logic chip lying along x: tapered body and bent legs."""
    n = pins or max(4, round(length / 2.54))
    k.box(length, wide, h, "chip", 0, 0, 0.9, top=label, taper=0.35)
    for s in (-1, 1):
        a, c = s * (wide / 2 - 0.4), s * (wide / 2 + 0.75)
        for i in range(n):
            x = (i - (n - 1) / 2) * 2.54
            q = 0.62
            if simple:
                v = k._add([(x - q, a, 2.9), (x + q, a, 2.9), (x + 0.4, c, 0), (x - 0.4, c, 0)])
                idx = [v, v + 1, v + 2, v + 3]
                k.poly(idx[::-1] if s > 0 else idx, "pin")
                continue
            v = k._add(
                [(x - q, a, 2.7), (x + q, a, 2.7), (x + q, c, 2.7), (x - q, c, 2.7), (x + 0.3, c, 0), (x - 0.3, c, 0)]
            )
            for idx in ((0, 1, 2, 3), (3, 2, 4, 5)):
                idx = [v + j for j in idx]
                k.poly(idx[::-1] if s > 0 else idx, "pin")


def pack(k, length, h=5.0, thick=2.1):
    """Yellow resistor pack on edge."""
    k.box(length, thick, h, "pack", 0, 0, 0.6, taper=0.25)
    k.box(length - 1.5, 0.3, 0.7, "pin", 0, 0, 0)


def bead(k):
    k.box(2.0, 5.4, 2.6, "bead", 0, 0, 0.5, taper=0.5)


def axial(k, length, r=1.9):
    """Silver capacitor with its leads, along y."""
    k.m = k.m @ T((0, 0, r + 0.3))
    k.tube(
        [(r * 0.7, -length / 2), (r, -length / 2 + 0.6), (r, length / 2 - 0.6), (r * 0.7, length / 2)], "silver", "y", 8
    )
    for s in (-1, 1):
        k.wire(
            [(0, s * length / 2, 0), (0, s * (length / 2 + 1.8), 0), (0, s * (length / 2 + 2.2), -r - 0.3)],
            0.35,
            "pin",
            3,
        )


def screw(k, r=2.7, h=1.3):
    k.tube([(r, 0), (r, h * 0.6), (r * 0.75, h)], "screw", "z", 10)
    k.box(r * 1.5, 0.6, 0.06, "hole", 0, 0, h)


def ceramic(k, gold, legs=False):
    """Pin grid chip: floating point unit with a gold lid, or the black chip that joins it to the memory."""
    size = b.CERAMIC / b.PX
    k.box(size, size, 2.6, "purple" if gold else "ceramic", 0, 0, 1.6, floor=True, taper=0.15)
    if gold:
        k.box(size * 0.62, size * 0.62, 0.5, "gold", 0, 0, 4.2, top="weitek")
    else:
        k.box(size * 0.46, size * 0.46, 0.8, "ceramic", 0, 0, 4.2, top="sprint")
        for x in (-1, 1):
            for y in (-1, 1):
                k.box(0.9, 0.9, 0.05, "pin", x * size * 0.44, y * size * 0.44, 4.2)
    if legs:
        grid(k, 13, 7, 1.6)


def grid(k, n, open_, top, long=3.4):
    """Pins under a chip."""
    for i in range(n):
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < (n - open_) / 2:
                x, y = (i - (n - 1) / 2) * 2.54, (j - (n - 1) / 2) * 2.54
                k.tube([(0.28, top - long), (0.28, top)], "goldpin", "z", 3)
                for q in k.v[-6:]:
                    q += k.m.to_3x3() @ bits.Vector((x, y, 0))


def socket(k):
    """Plastic socket of a processor chip: four walls, contacts, a floor."""
    s = b.SOCKET / b.PX
    w = 2.6
    for q in (-1, 1):
        k.box(s, w, 4.2, "socket", 0, q * (s - w) / 2, 0)
        k.box(w, s - 2 * w, 4.2, "socket", q * (s - w) / 2, 0, 0)
    k.box(s - 2 * w, s - 2 * w, 0.8, "socket", 0, 0, 0)
    for i in range(21):
        x = (i - 10) * 1.02
        for q in (-1, 1):
            k.box(0.5, 0.5, 3, "pin", x, q * (s / 2 - w - 0.35), 0.8)
            k.box(0.5, 0.5, 3, "pin", q * (s / 2 - w - 0.35), x, 0.8)


def plcc(k):
    """Processor chip in its socket, seen from above in one picture."""
    s = b.SOCKET / b.PX
    k.box(s, s, 4.2, "socket", 0, 0, 0, top="plcc")
    k.box(s * 0.74, s * 0.74, 0.5, "chip", 0, 0, 4.2, taper=0.3)
    u0, v0, u1, v1 = k.rects["plcc"][0]
    e = 0.13
    r = (u0 + (u1 - u0) * e, v0 + (v1 - v0) * e, u1 - (u1 - u0) * e, v1 - (v1 - v0) * e)
    q = s * 0.36
    k.quad([(-q, -q, 4.75), (q, -q, 4.75), (q, q, 4.75), (-q, q, 4.75)], r)


def loose_plcc(k):
    """The same chip out of its socket, with its folded leads."""
    s = b.SOCKET / b.PX * 0.8
    k.box(s, s, 3.6, "chip", 0, 0, 0.6, floor=True)
    u0, v0, u1, v1 = k.rects["plcc"][0]
    e = 0.12
    r = (u0 + (u1 - u0) * e, v0 + (v1 - v0) * e, u1 - (u1 - u0) * e, v1 - (v1 - v0) * e)
    q = s / 2
    k.quad([(-q, -q, 4.25), (q, -q, 4.25), (q, q, 4.25), (-q, q, 4.25)], r)
    for i in range(17):
        x = (i - 8) * 1.27
        for t in (-1, 1):
            k.box(0.7, 0.5, 3.2, "pin", x, t * (q + 0.2), 0, floor=True)
            k.box(0.5, 0.7, 3.2, "pin", t * (q + 0.2), x, 0, floor=True)


def card(k, length=122.0, chips=10, h=13.0, sides=(-1, 1), foot=True):
    """Memory card that stands on the board along x, with chips on both faces, their pins up and down."""
    k.box(length, 1.2, h, "card", 0, 0, 0.4)
    if foot:
        k.box(length - 4, 2.6, 1.6, "socket", 0, 0, 0)
    p = (length - 6) / chips
    for s in sides:
        for i in range(chips):
            x = (i - (chips - 1) / 2) * p
            y = s * 2.3
            w, t = p - 1.6, 1.6
            a, c = y - s * 1.7, y + s * t / 2
            z0, z1 = 2.6, h - 0.8
            v = k._add([(x - w / 2, c, z0), (x + w / 2, c, z0), (x + w / 2, c, z1), (x - w / 2, c, z1)])
            u0, v0, u1, v1 = k.rects["memory"][0]
            uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            idx = [v, v + 1, v + 2, v + 3]
            k.poly(idx if s < 0 else idx[::-1], uv if s < 0 else uv[::-1])
            v = k._add([(x - w / 2, a, z1), (x + w / 2, a, z1), (x + w / 2, c, z1), (x - w / 2, c, z1)])
            idx = [v, v + 1, v + 2, v + 3]
            uv = [(u0, v0), (u1, v0), (u1, v0 + (v1 - v0) * 0.16), (u0, v0 + (v1 - v0) * 0.16)]
            k.poly(idx if s > 0 else idx[::-1], uv if s > 0 else uv[::-1])
            for e in (-1, 1):
                v = k._add(
                    [(x + e * w / 2, a, z0), (x + e * w / 2, c, z0), (x + e * w / 2, c, z1), (x + e * w / 2, a, z1)]
                )
                idx = [v, v + 1, v + 2, v + 3]
                k.poly(idx if e * s > 0 else idx[::-1], "chip")


def fittings(k, base, lamps, back="olive"):
    """What both boards share: rods with clamps, the bar at the front, three connectors to the backplane."""
    for px in b.RODS:
        x = (px - b.X0) / b.PX - HALF
        put(k, base, x, 0, BOARD + b.ROD_R + 1.2)
        k.tube([(b.ROD_R * 0.8, 3), (b.ROD_R, 4), (b.ROD_R, b.D - 4), (b.ROD_R * 0.8, b.D - 3)], "rod", "y", 10)
        out = -1 if x < 0 else 1
        for y in b.CLAMPS:
            y = (b.Y0 - y) / b.PX
            put(k, base, x + out * 2.2, y)
            k.box(15, 8.5, 8.6, "clamp", 0, 0, 0, taper=0.4)
            put(k, base, x + out * 6.2, y, BOARD + 8.6, 35)
            screw(k)
    for i, y in enumerate(b.EDGE_CAPS):
        for s, off in ((-1, 0), (1, 14)):
            put(k, base, s * (HALF - 10.2), (b.Y0 - y - off) / b.PX)
            axial(k, 11.0, 1.7)
    put(k, base, 0, 0, HEAD)
    k.box(415, 15, 2.6, "bar", 0, 10.5, 0, floor=True)
    k.box(415, 2.4, HEAD - BOARD, "bar", 0, 17, BOARD - HEAD)
    k.box(62, 9, 0.2, "paper", -168, 9.5, 2.6)
    if lamps:
        k.box(56, 9, 0.2, "paper", 164, 9.5, 2.6)
        for r in range(lay.ROWS):
            lamp(k, base, (r - 15.5) * lay.STEP)
    for c in b.CONNECTORS:
        put(k, base, c, b.D)
        k.box(145, 14, 11.5, "amp", 0, 8, -2.6, taper=0.5, floor=True)
        k.box(145, 4, 8, "amp", 0, -0.5, 0)
        k.box(138, 5, 0.3, "hole", 0, 12.4, 9)
        for i in range(b.PINS):
            x = (i - (b.PINS - 1) / 2) * 2.54
            for q, z, e in ((0, 7.4, -9.5), (1, 4.6, -7)):
                v = k._add(
                    [
                        (x - 0.7 + q * 1.2, -2, z),
                        (x + 0.6 + q * 1.2, -2, z),
                        (x + 0.6 + q * 1.2, e + 1, z),
                        (x - 0.7 + q * 1.2, e + 1, z),
                        (x + 0.6 + q * 1.2, e, 0),
                        (x - 0.7 + q * 1.2, e, 0),
                    ]
                )
                k.poly([v + 1, v, v + 3, v + 2], "pin")
                k.poly([v + 2, v + 3, v + 5, v + 4], "pin")


def lamp(k, base, x):
    """Red lamp in its black holder, close behind the front edge."""
    put(k, base, x, 12)
    k.box(11.2, 6.5, 8.2, "socket", 0, 0, 0)
    n = k._add([(-5.6, -3.3, 0), (5.6, -3.3, 0), (5.6, -3.3, 8.2), (-5.6, -3.3, 8.2)])
    u0, v0, u1, v1 = k.rects["holder"][0]
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    k.m = k.m @ T((0, -3.3, 4.6)) @ turn(90, "X")
    k.tube([(2.5, 0), (2.5, 2.2), (1.9, 3.6), (0.8, 4.4)], "lens", "z", 8)


def lifted():
    """Places of the four parts that are lifted off, in the board's frame: name -> (x, y)."""
    col, top, vlsi, cards = b.GROUPS[b.LIFTED]
    out = {}
    for name, x, y, s in (
        ("chip_fpu", b.COLS[col] + 2 * b.CERAMIC_STEP, top, b.CERAMIC),
        ("chip_link", b.COLS[col] + 3 * b.CERAMIC_STEP, top, b.CERAMIC),
        ("chip_cm", b.COLS[col] + 6 + 2 * b.SOCKET_STEP, vlsi, b.SOCKET),
    ):
        cx, cy, *_ = b.place(x, y, s, s)
        out[name] = (cx - HALF, cy)
    cx, cy, *_ = b.place(b.COLS[col] + 14, cards, 252, 15)
    out["memory_card"] = (cx - HALF, cy)
    return out


def loose(arts, x, base):
    """The four parts, still in their places: {name: mesh}."""
    out = {}
    for name, (px, py) in lifted().items():
        k = put(kit(arts), base, px, py)
        if name == "memory_card":
            card(k)
        elif name == "chip_cm":
            k.m = k.m @ T((0, 0, 1.0))
            loose_plcc(k)
        else:
            ceramic(k, name == "chip_fpu", legs=True)
        out[name] = k.make(f"bits_{name}", x)
    return out


def processor(arts, x, base):
    k = kit(arts)
    k.m = base
    bare(k, "board", "olive", "olive_dark")
    fittings(k, base, True)
    for label, px, py, w, h in b.logic():
        cx, cy, bw, bh = b.place(px, py, w, h)
        put(k, base, cx - HALF, cy, BOARD, 0 if bw > bh else 90)
        dip(k, label.rstrip("v"), max(bw, bh))
    for label, px, py, w, h in b.WIDE:
        cx, cy, *_ = b.place(px, py, w, h)
        put(k, base, cx - HALF, cy)
        dip(k, label, 36.5, 13.6, 3.6, 14)
    cx, cy, bw, bh = b.place(*b.DELAY)
    put(k, base, cx - HALF, cy)
    dip(k, "delay", bw, bh, 5.0, 7)
    for px, py, w, h in b.packs():
        cx, cy, bw, _ = b.place(px, py, w, h)
        put(k, base, cx - HALF, cy)
        pack(k, bw)
    for px, py in b.beads():
        cx, cy, *_ = b.place(px, py, 0, 0)
        put(k, base, cx - HALF, cy)
        bead(k)
    for px, py in b.CANS:
        cx, cy, *_ = b.place(px, py, 0, 0)
        put(k, base, cx - HALF, cy)
        k.tube([(5.0, 0), (5.0, 7.6), (4.4, 8.4, "canlid"), (1.9, 8.4), (1.9, 9.6), (1.2, 10.0)], "can", "z", 14)
    for px, py, ln in b.AXIAL:
        cx, cy, *_ = b.place(px, py, 0, ln)
        put(k, base, cx - HALF, cy)
        axial(k, 12.5, 1.8)
    away = lifted()
    for g, (col, top, vlsi, cards) in enumerate(b.GROUPS):
        for c in range(4):
            cx, cy, *_ = b.place(b.COLS[col] + b.CERAMIC_STEP * c, top, b.CERAMIC, b.CERAMIC)
            if g != b.LIFTED or c < 2:
                put(k, base, cx - HALF, cy)
                ceramic(k, c % 2 == 0)
            cx, cy, *_ = b.place(b.COLS[col] + 6 + b.SOCKET_STEP * c, vlsi, b.SOCKET, b.SOCKET)
            put(k, base, cx - HALF, cy)
            (socket if (cx - HALF, cy) == away["chip_cm"] else plcc)(k)
        for r in range(2):
            cx, cy, *_ = b.place(b.COLS[col] + 14, cards + 22 * r, 252, 15)
            if (cx - HALF, cy) != away["memory_card"]:
                put(k, base, cx - HALF, cy)
                card(k)
    # a green wire that was added by hand, as in the photo
    pts = [(664, 101), (700, 99), (740, 101), (798, 101)]
    k.m = base
    k.wire(
        [((q - b.X0) / b.PX - HALF, (b.Y0 - y) / b.PX, 6.6 + 0.5 * (i % 2)) for i, (q, y) in enumerate(pts)],
        0.4,
        "wire",
        4,
    )
    return k.make("bits_board", x)


def sequencer(arts, x, base):
    """Green board: bar, resistor packs and the rows of standing memory cards are seen in photos, the rest is an ESTIMATE."""
    k = kit(arts)
    k.m = base
    bare(k, "uc", "green", "green_dark")
    fittings(k, base, False)
    first = -lay.ROWS * lay.STEP / 2
    for s in b.SEQ_PACKS:
        put(k, base, first + s + 12.5, 27)
        pack(k, 25)
    length, chips = b.SEQ_CARD
    for s in b.SEQ_CARDS:
        put(k, base, first + s + 5, 38 + length / 2, BOARD, 90)
        card(k, length, chips, 14.5)
    for px, py, label in b.sequencer_logic():
        put(k, base, px - HALF, py)
        dip(k, label, 30.6, simple=True)
        if (round(px) + round(py)) % 3 == 0:
            put(k, base, px - HALF + 17.6, py)
            bead(k)
    for px, py in b.SEQ_GRIDS:
        put(k, base, px - HALF, py)
        k.box(37, 37, 2.6, "ceramic", 0, 0, 1.6, taper=0.2)
        k.box(18, 18, 0.7, "canlid", 0, 0, 4.2, taper=0.3)
    return k.make("bits_uc", x)


def rough(k, base):
    """Large parts only, for a board in the cage that one sees from the side."""
    for col, top, vlsi, cards in b.GROUPS:
        for c in range(4):
            cx, cy, w, _ = b.place(b.COLS[col] + b.CERAMIC_STEP * c, top, b.CERAMIC, b.CERAMIC)
            put(k, base, cx - HALF, cy)
            ceramic(k, c % 2 == 0)
            cx, cy, *_ = b.place(b.COLS[col] + 6 + b.SOCKET_STEP * c, vlsi, b.SOCKET, b.SOCKET)
            put(k, base, cx - HALF, cy)
            plcc(k)
        for r in range(2):
            cx, cy, *_ = b.place(b.COLS[col] + 14, cards + 22 * r, 252, 15)
            put(k, base, cx - HALF, cy)
            card(k)
    for label, px, py, w, h in b.logic():
        cx, cy, bw, bh = b.place(px, py, w, h)
        put(k, base, cx - HALF, cy, BOARD, 0 if bw > bh else 90)
        k.box(max(bw, bh), 6.7, 3.8, "chip", 0, 0, 0, top=label.rstrip("v"))
