"""The KS10 card cage and its boards, and the BA11-K option drawer. All drawn into bits.Kit meshes that share one sheet.
Places: ks10_racks_layout.py. Sources: ks10_racks.sources.md, "Inside"."""

import math

import bits
from machines import ks10_racks_boards as data
from machines import ks10_racks_layout as lay

Z0, Z1 = lay.CARD_Z


def bar(k, x0, x1, y0, y1, z0, z1, col, floor=True):
    k.at().box(x1 - x0, y1 - y0, z1 - z0, col, x=(x0 + x1) / 2, y=(y0 + y1) / 2, z=z0, floor=floor)


def facing(k, way, a0, a1, z0, z1, at, rect):
    """Upright picture that faces front ("f"), rear ("b"), right ("r") or left ("l"); a = x or y."""
    p = {"f": [(a0, at, z0), (a1, at, z0), (a1, at, z1), (a0, at, z1)], "b": [(a1, at, z0), (a0, at, z0), (a0, at, z1), (a1, at, z1)],
         "r": [(at, a0, z0), (at, a1, z0), (at, a1, z1), (at, a0, z1)], "l": [(at, a1, z0), (at, a0, z0), (at, a0, z1), (at, a1, z1)]}[way]  # fmt: skip
    k.at().quad(p, rect)


def rod(k, r, axis, a, b, p, q, col, n=8):
    """Round bar from a to b along an axis; p, q are the two other coordinates in x, y, z order."""
    k.at(*{"x": (0, p, q), "y": (p, 0, q), "z": (p, q, 0)}[axis]).tube([(r, a), (r, b)], col, axis, n)


# --- boards -------------------------------------------------------------------


def lever(k, x, y, z, up):
    """Ejector: a flat bar that jogs sideways along the board's front edge."""
    s = 1 if up else -1
    pts = [(x + 4.6, y, z + s * 13), (x + 4.6, y, z - s * 20), (x + 0.6, y, z - s * 29), (x + 0.6, y, z - s * 51)]
    k.at().wire(pts, 1.7, "alu", 4)


def fingers(k, x, y, side=1):
    for row in range(6):
        z = Z0 + row * lay.ROW + 4
        k.at()
        for s in (-1, 1):
            bar(k, x + s * 0.85 - 0.06, x + s * 0.85 + 0.06, y - 9, y, z, z + 57, "finger", False)


def board(k, n, spec, length, col):
    """Full-height board on edge: laminate, metal stiffener, two ejectors, number plates, and the first two rows of parts
    behind the front edge, which is all the photos show of it."""
    x, y = lay.slot(n), lay.CARD_Y
    bar(k, x - 0.8, x + 0.8, y + 4, y + length, Z0, Z1, col)
    shell(k, n, spec)
    front_rows(k, x, y, spec[2])
    fingers(k, x, y + length)


def shell(k, n, spec):
    """Stiffener, ejectors and number plates along the front edge."""
    name, tabs, _ = spec
    x, y = lay.slot(n), lay.CARD_Y
    metal = "alu" if n in (5, 18, 16) else "alodine"
    bar(k, x - 2.4, x + 1.6, y - 1, y + 6, Z0 + 8, Z1 - 8, metal)
    for z, up in ((Z1 - 2, True), (Z0 + 2, False)):
        lever(k, x, y - 4, z, up)
        bar(k, x - 3.0, x + 2.6, y - 3, y + 9, *((z - 26, z - 5) if up else (z + 5, z + 26)), "alodine")
    for i, z in enumerate(lay.TABS):
        if tabs >> i & 1:
            bar(k, x - 2.6, x + 9.6, y - 6, y + 1, z - 2.4, z + 2.4, metal)
            if i in (0, 1) and (i == 1 or not tabs & 2):
                facing(k, "f", x - 2.4, x + 9.4, z - 2.2, z + 2.2, y - 6.05, "t_" + name)


def front_rows(k, x, y, tint):
    """The first two rows of parts as C2 shows them."""
    for i in range(29):
        z = Z0 + 18 + 12.95 * i
        if tint == "chip" or i < 23:
            bar(k, x + 0.8, x + 5.6, y + 12, y + 19, z, z + 7, tint, False)
        bar(k, x + 0.8, x + 5.0, y + 26, y + 46, z, z + 7.2, "chip", False)
        bar(k, x + 0.8, x + 2.2, y + 25.2, y + 46.8, z - 0.5, z + 7.7, "tin", False)


def place(k, name, x, y, v, u, a, b, h, side, top=None):
    """Raised part on a board that stands in the cage: middle (v, u), a x b, h high. Its top shows the same piece of the board's
    picture, so that marks and notches stay in place."""
    u0, v0, u1, v1 = k.rects["f_" + name][0]
    yy, zz = (y + v - a / 2, y + v + a / 2), (Z0 + u - b / 2, Z0 + u + b / 2)
    low, high = x + 0.8, x + 0.8 + h
    ring = [(yy[0], zz[0]), (yy[1], zz[0]), (yy[1], zz[1]), (yy[0], zz[1])]
    k.at()
    n = k._add([(q, *p) for q in (low, high) for p in ring])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], side)
    uv = [(u0 + (u1 - u0) * (p - y) / data.DEEP, v0 + (v1 - v0) * (q - Z0) / (Z1 - Z0)) for p, q in ring]
    k.poly([n + 4, n + 5, n + 6, n + 7], top or uv)


def printed(k, name, x, y, v0, v1, u0=0.0, u1=Z1 - Z0, lift=0.02):
    """Piece of a board's picture on its component side."""
    a, b, c, d = k.rects["f_" + name][0]
    high = Z1 - Z0
    rect = (
        a + (c - a) * v0 / data.DEEP,
        b + (d - b) * u0 / high,
        a + (c - a) * v1 / data.DEEP,
        b + (d - b) * u1 / high,
    )
    facing(k, "r", y + v0, y + v1, Z0 + u0, Z0 + u1, x + 0.8 + lift, rect)


HEIGHT = {
    "dip": (3.6, "chip"),
    "wide": (4.0, "chip"),
    "delay": (6.4, "delay"),
    "can": (6.6, "can"),
    "can2": (6.0, "canend"),
    "conn": (8.6, "header"),
}


def full_board(k, n, whole):
    """Extended hex board: laminate, stiffener, ejectors, plates. The faces of M8616, M8620 and M8629 come from DEC's drawings;
    `whole` = every package stands out (a board that slides out), else only those at the front edge. The other boards show the front
    rows of the photos and behind them the M8620's picture: ESTIMATE."""
    name, _, tint = spec = lay.BOARDS[n]
    x, y = lay.slot(n), lay.CARD_Y + 0.4
    known = name in data.BOARDS
    shell(k, n, spec)
    bar(k, x - 0.8, x + 0.8, y, y + data.BODY, Z0, Z1, "board")
    for u in data.FINGERS:
        bar(k, x - 0.8, x + 0.8, y + data.BODY, y + data.DEEP, Z0 + u, Z0 + u + data.FINGER_W, "board")
        printed(k, name if known else "M8620", x, y, data.BODY, data.DEEP, u, u + data.FINGER_W)
    printed(k, name if known else "M8620", x, y, 6.5 if known else 48, data.BODY)
    if not known:
        front_rows(k, x, lay.CARD_Y, tint)
        return
    for kind, (high, side) in HEIGHT.items():
        for (v, a, b), us in data.BOARDS[name].get(kind, {}).items():
            if whole or v - a / 2 < 20:
                for u in us:
                    place(k, name, x, y, v, u, a, b, high, side)
    if name == "M8629":  # the first row of capacitors is what C2 shows of a memory board
        for (v, a, b), us in data.M8629["cap"].items():
            for u in us if v < 20 else ():
                if u < 300:
                    place(k, name, x, y, v, u, a, b, 5.0, tint, tint)


def grip(k, name, ox, oy, oz, way):
    """Plastic handle of a two-row board, 130 mm long: strip, two flared blocks, gap in the middle. `way` = "f": it stands along
    z and looks forward (card cage); "u": it lies along y and looks up (drawer). The origin is its middle."""

    def put(u0, u1, v0, v1, w0, w1, col, rect=None):
        """u across, v along, w outwards."""
        if way == "f":
            bar(k, ox + u0, ox + u1, oy - w1, oy - w0, oz + v0, oz + v1, col)
            if rect:
                facing(k, "f", ox + u0 + 0.3, ox + u1 - 0.3, oz + v0 + 9, oz + v0 + 19, oy - w1 - 0.05, rect)
        else:
            bar(k, ox + u0, ox + u1, oy + v0, oy + v1, oz + w0, oz + w1, col)
            if rect:
                k.at(ox + (u0 + u1) / 2, oy + (v0 + v1) / 2, oz + w1 + 0.05).label(rect, u1 - u0 - 0.6, 10)

    for a, b in ((-65, -8), (8, 62)):
        put(-2.0, 2.0, a, b, 0, 7, "magenta")
    for c, rect in ((34, "g_" + name), (-36, None)):
        put(-3.0, 9.4, c - 14, c + 14, 7, 11, "magenta", rect)
        put(-3.2, 9.6, c + 9, c + 14.4, 11, 14.5, "magdark" if way == "u" else "magenta")
        put(-3.2, 9.6, c - 14.4, c - 10, 11, 13.0, "magdark")


def small(k, n, name, row, rows):
    """RH11 board of one to six rows with plastic handles, 8.5 in deep."""
    x, y = lay.slot(n), lay.CARD_Y
    z1 = Z1 - row * lay.ROW
    z0 = z1 - rows * lay.ROW + 1
    face = name == "M9300"
    bar(k, x - 0.8, x + 0.8, y + 6, y + lay.SHORT, z0, z1, "boardgrey" if face else "boardgreen")
    grip(k, name, x, y + 6, (z0 + z1) / 2, "f")
    if not face:
        return
    facing(k, "r", y + 7, y + 207, z0, z1, x + 0.86, "m9300")
    for v in (16, 48, 82, 112):  # small packages lying across, their legs along the front edge (K4)
        bar(k, x + 0.8, x + 4.6, y + 32, y + 52, z1 - v - 4, z1 - v + 3, "chip")
    k.at(x + 5, y + 11, (z0 + z1) / 2 + 1).tube([(2.4, -4), (2.6, 1), (1.7, 3), (0.2, 3.6)], "cred", "x", 10)


def boards(k):
    """The disk controller's boards at the left of the cage."""
    for n, spec in lay.REGULAR.items():
        board(k, n, spec, lay.SHORT, "boardgreen")
    for n, items in lay.SMALL.items():
        for q in items:
            small(k, n, *q)
    for n, (name, row) in lay.SINGLE.items():
        z1 = Z1 - row * lay.ROW
        deep = 60 if name == "G727" else 120  # G727 is a short grant card down at the backplane: both lengths ESTIMATE
        x, y1 = lay.slot(n), lay.CARD_Y + lay.SHORT
        bar(k, x - 0.8, x + 0.8, y1 - deep, y1, z1 - 63, z1 - 2, "boardgreen")
        bar(k, x - 2, x + 2, y1 - deep - 7, y1 - deep, z1 - 60, z1 - 5, "magenta")


def extended(k):
    """The computer's own boards but the three that slide out, and faces for the disk controller's: ESTIMATE, after the M8620."""
    for n in lay.BOARDS:
        if n not in lay.PULLED:
            full_board(k, n, False)
    y = lay.CARD_Y + 0.4
    for n in lay.REGULAR:
        printed(k, "M8620", lay.slot(n), y, 48, 205)
    for n, items in lay.SMALL.items():
        for name, row, rows in items:
            if name != "M9300":
                high = Z1 - Z0 - row * lay.ROW
                printed(k, "M8620", lay.slot(n), y, 22, 205, high - rows * lay.ROW + 3, high - 1)


# --- the cage -----------------------------------------------------------------


def cage(k):
    x0, x1 = lay.CAGE
    yf, yb = lay.FACE + 6, lay.CAGE_BACK
    foot, blow, sill, top = lay.CAGE_Z
    c = "cage"
    for a, b in ((x0, x0 + 1.6), (x1 - 1.6, x1)):
        bar(k, a, b, yf, yb, foot, top, c)
    for a, b in ((x0, x0 + 13), (x1 - 13, x1)):  # front flanges; a gap where the guides end
        for z0, z1 in ((foot, 676), (706, top)):
            bar(k, a, b, yf - 2, yf, z0, z1, c)
        k.at((a + b) / 2, yf - 2, 648).tube([(2.2, -0.2), (2.2, 0.1)], "dkhole", "y", 8)
    bar(k, x0, x1, yf - 2, yf + 12, top - 9, top, c)
    bar(k, x0, x1, yf - 2, yf + 1, foot, foot + 5, c)
    bar(k, x0, x1, yf - 3, yf, blow - 14, blow, c)
    bar(k, x0 + 30, x1 - 34, yf - 5, yf - 3, blow - 2, blow + 5, c)
    bar(k, x0 + 13, x1 - 13, yf - 1, yf + 4, blow, sill, c)  # slotted bar under the boards
    for n in range(1, 30):
        x = lay.slot(n)
        bar(k, x - 1.6, x + 1.6, yf - 1.2, yf, sill - 6, sill + 0.1, "dkhole", False)
        deep = lay.BACK_LONG if n < 21 else lay.BACK_SHORT
        bar(k, x - 4.0, x + 4.0, lay.CARD_Y + 8, deep, sill - 5, sill, "guide", False)
        bar(k, x - 4.2, x - 2.8, lay.CARD_Y + 4, deep, Z1 + 2, Z1 + 21, "guide")  # upper guides: a web and a foot
        bar(k, x - 4.2, x + 4.2, lay.CARD_Y + 4, deep, Z1 + 1, Z1 + 2.4, "guide")
        bar(k, x - 4.6, x - 3.4, lay.CARD_Y + 1, lay.CARD_Y + 4, Z1 + 2, Z1 + 21, "clip")
        bar(k, x - 4.6, x + 3.6, lay.CARD_Y + 1, lay.CARD_Y + 4, Z1 + 0.6, Z1 + 3.0, "clip")
    for i in (0.3, 0.7):
        bar(k, x0 + 2, x1 - 2, lay.CARD_Y + lay.LONG * i, lay.CARD_Y + lay.LONG * i + 12, Z1 + 21, Z1 + 25, "guide")
    # backplanes: contacts look forward out of the empty slots, the wiring looks to the rear
    for a, b, y, rect in ((20.5, 0.5, lay.BACK_LONG, "wrap_cpu"), (29.5, 20.5, lay.BACK_SHORT, "wrap_rh")):
        xa, xb = lay.slot(a), lay.slot(b)
        bar(k, xa, xb, y, y + 3, Z0 - 4, Z1 + 3, "black")
        facing(k, "b", xa, xb, Z0 - 2, Z1, y + 3.1, rect)
        for z in (Z0 - 3, Z1 - 5):
            bar(k, xa + 2, xb - 2, y + 3, y + 5, z, z + 7, "goldrail")
        for n in range(math.ceil(b), math.floor(a) + 1):
            x = lay.slot(n)
            if n in lay.BOARDS or n in lay.REGULAR or n == 21:
                continue
            facing(k, "f", x - 5, x + 5, Z0, Z1, y - 0.1, "slot")
    bar(k, x0 + 1.6, x1 - 1.6, yb - 4, yb - 2, 676, top - 2, c)  # upper rear strip


def cage_screws(k):
    x0, x1 = lay.CAGE
    yf, sill = lay.FACE + 6, lay.CAGE_Z[2]
    # screws in the slotted bar
    for q in (0.14, 0.28, 0.63, 0.83):
        k.at(x0 + 13 + (x1 - x0 - 26) * q, yf - 1, sill - 16).tube([(3.6, 0), (3.6, -1.2), (2.4, -2.4)], "tin", "y", 10)
    for s in (0.35, 0.6, 0.85):  # screws through the left side, seen through the empty slots
        k.at(x0 + 1.6, yf + 60, Z0 + 398 * s).tube([(3, 0), (3, 4), (1.6, 9)], "tin", "x", 8)


def hooks(k):
    """Two plated rods across the cage's top with five prongs that carry the round cables (C2, K4)."""
    y, z = lay.FACE + 86, (707.0, 732.0)
    x0, x1 = lay.CAGE
    for q in z:
        rod(k, 2.4, "x", x0 + 1.6, x1 - 1.6, y, q, "tin")
    for x in lay.HOOKS:
        k.at().wire(
            [(x, y - 3, z[1] + 4), (x, y - 3, z[0] + 4), (x, y - 8, z[0] - 1), (x, y - 108, z[0] - 1)], 2.6, "tin", 6
        )
        k.at(x, y - 108, z[0] - 1).tube([(2.8, 0), (2.8, -4), (1.6, -5.4)], "clip", "y", 8)
    for x in (lay.HOOKS[2] + 48, lay.HOOKS[4] - 60):  # two black blocks, each with a round stud (C2)
        bar(k, x - 13, x + 13, y - 6, y + 8, 700, 744, "cage")
        k.at(x, y - 6, 712).tube([(5, 0), (5, -9), (3, -11)], "socket", "y", 10)


def blower(k):
    """Torin blower under the boards: a drum on its axle's end with the outlet at the right."""
    x0, x1 = lay.CAGE
    cx, cy, r = (x0 + x1) / 2 - 32, lay.FACE + 172, 124
    k.at(cx, cy, 0).tube([(r * 0.9, 100), (r, 104), (r, 214), (r * 0.96, 220), (r * 0.6, 220)], "blower", "z", 36)
    bar(k, cx + 40, x1 - 14, cy - r, cy - r + 1.6, 102, 218, "blower")
    bar(k, cx + 40, x1 - 14, cy + 10, cy + 11.6, 102, 218, "blower")
    for z in (102, 216):
        bar(k, cx + 40, x1 - 14, cy - r, cy + 11.6, z, z + 1.6, "blower")
    for q in (22, 54):
        rod(k, 1.4, "z", 104, 216, cx + r + q, cy - r - 2, "tin", 6)
    facing(k, "f", cx - 62, cx + 58, 134, 198, cy - r - 1.6, "torin")


def blower_lead(k):
    """Its lead: black through the lower opening, a red and white connector on the cage's side, grey from there on."""
    x0, x1 = lay.CAGE
    y = lay.FACE + 14
    pts = [
        (x0 + 16, y + 10, 214),
        (x0 + 28, y + 2, 190),
        (x0 + 60, y, 163),
        (x0 + 110, y, 156),
        (x0 + 190, y, 160),
        (x0 + 270, y, 184),
        (x0 + 330, y, 204),
        (x1 - 22, y, 208),
    ]
    from inside import cable

    cable(k.at(), pts, 5.2, "cord", 8, 4)
    bar(k, x1 - 24, x1 + 2, y - 8, y + 8, 197, 217, "cred")
    bar(k, x1 + 2, x1 + 24, y - 8, y + 8, 197, 217, "nylon")
    for i, c in enumerate(("wblue", "wyellow", "tan", "wblue")):
        cable(
            k.at(),
            [(x1 + 24, y - 6 + 4 * i, 208), (x1 + 34, y - 6 + 3 * i, 210 - 3 * i), (x1 + 44, y, 196)],
            1.3,
            c,
            5,
            3,
        )
    cable(
        k.at(),
        [(x1 + 44, y, 196), (x1 + 62, y + 14, 160), (x1 + 72, y + 40, 112), (x1 + 74, y + 90, 98)],
        4.4,
        "grey",
        8,
        4,
    )
    bar(k, x1, x1 + 30, y - 12, y + 40, 258, 300, "tin")  # the small plated box on the right side


def distribution(k):
    """Power distribution board flat on top of the cage (M1 figure 5-6): three terminal strips, two latched headers, two small ones."""
    x0, x1 = lay.CAGE
    a, b, y0, y1, z = x0 + 24, x1 - 40, lay.FACE + 236, lay.FACE + 330, 700.0
    ln = b - a
    bar(k, a, b, y0, y1, z, z + 1.6, "boardgreen")
    for q in ((a + 8, y0 + 8), (b - 8, y0 + 8), (a + 8, y1 - 8), (b - 8, y1 - 8)):
        rod(k, 2.5, "z", 686, z, *q, "tin", 6)
    for u, w, v, n in ((0.27, 0.43, 0.82, 14), (0.73, 0.43, 0.82, 14), (0.56, 0.25, 0.2, 8)):
        x, y = a + u * ln, y0 + v * (y1 - y0)
        bar(k, x - w * ln / 2, x + w * ln / 2, y - 8, y + 8, z + 1.6, z + 12, "black")
        for i in range(n):
            k.at(x + (i - (n - 1) / 2) * w * ln / n, y, z + 12).tube([(3, 0), (3, 1.5)], "tin", "z", 6)
    for u, w in ((0.1, 0.11), (0.27, 0.18)):
        x = a + u * ln
        bar(k, x - w * ln / 2, x + w * ln / 2, y0 + 6, y0 + 24, z + 1.6, z + 12, "wblue")
    for u in (0.76, 0.81):
        bar(k, a + u * ln - 5, a + u * ln + 5, y0 + 6, y0 + 36, z + 1.6, z + 10, "nylon")


def rear_wires(k):
    """Leads over the backplane (C6): a white bundle down the joint between its halves, power leads with red lugs, a loom above."""
    from inside import cable

    xj, y = lay.slot(20.2), lay.BACK_LONG + 8
    for i in range(6):
        x = xj + (i - 2.5) * 3.2
        cable(
            k.at(),
            [
                (x + 26 - 6 * i, y + 4, 690),
                (x + 8, y + 2, 640),
                (x, y + (i % 3) * 2, 560),
                (x + 2, y, 420),
                (x - 2, y, 300),
                (x, y - 2, 268),
            ],
            1.5,
            ("wwhite", "wwhite", "wwhite", "wred", "wblue", "wblack")[i],
            5,
            4,
        )
    for z, c in ((590, "wred"), (456, "wblack"), (312, "wred")):
        for s, far in ((1, 104), (1, 214), (-1, 40)):
            x1, yy = xj + s * far, y if s > 0 else lay.BACK_SHORT + 20
            cable(
                k.at(),
                [
                    (xj + s * 5, y, z - 14),
                    (xj + s * 22, y + 3, z - 2),
                    (xj + s * (far - 24), yy + 2, z + 1),
                    (x1 - s * 12, yy - 2, z),
                ],
                1.6,
                c,
                5,
                3,
            )
            bar(k, *sorted((x1 - s * 14, x1)), yy - 5, yy + 1, z - 2.4, z + 2.4, "wpink")
    x0, x1 = lay.CAGE
    for i in range(12):
        c = (
            "wred",
            "wblack",
            "wred",
            "wyellow",
            "wblack",
            "wgreen",
            "wred",
            "wblue",
            "wwhite",
            "wred",
            "wblack",
            "orange",
        )[i]
        w = 5 * math.sin(i * 2.1)
        cable(k.at(), [(x1 - 40 - 9 * i, lay.FACE + 268, 716), (x1 - 90 - 10 * i, lay.FACE + 206 + w, 720 + w), ((x0 + x1) / 2 - 40, lay.FACE + 190 + 2 * w, 716 + w),
                       (x0 + 60, lay.FACE + 236 + 2 * w, 718 + w), (x0 + 16, lay.FACE + 330 + w, 722 + w)], 1.7, c, 4, 4)  # fmt: skip


# --- the option drawer --------------------------------------------------------


def option_boards(k):
    """Boards of the BA11-K, on edge, contacts down. Row F lies in front."""
    z0, z1 = lay.BAY_Z
    for n in lay.GRANT:  # row D, low at the backplane; height ESTIMATE
        x, y0 = lay.bay(n), lay.BAY_Y + 2 * lay.ROW
        bar(k, x - 0.8, x + 0.8, y0 + 2, y0 + 62, z0, z0 + 60, "boardgreen")
        bar(k, x - 2, x + 2, y0 + 5, y0 + 59, z0 + 60, z0 + 67, "magenta")
    for n, items in lay.OPTIONS.items():
        x = lay.bay(n)
        for name, row, rows in items:
            y0 = lay.BAY_Y + row * lay.ROW
            y1 = y0 + rows * lay.ROW - 1
            bar(k, x - 0.8, x + 0.8, y0, y1, z0, z1, "boardgrey" if name == "M9300" else "boardgreen")
            if name == "M9202":  # the jumper to the next backplane is two boards, in slots 11 and 9
                bar(k, x + 25.4 - 0.8, x + 25.4 + 0.8, y0, y1, z0, z1, "boardgrey")
            if rows == 1:
                bar(k, x - 2, x + 2, y0, y1, z1, z1 + 7, "magenta")
            for i in range(0, rows - 1, 2):
                grip(k, name, x, y0 + (i + 1) * lay.ROW, z1, "u")


def option_faces(k):
    """Component sides of the option boards, contacts down: ESTIMATE, a piece of the M8620's picture."""
    u0, v0, u1, v1 = k.rects["f_M8620"][0]

    def at(v, u):
        return u0 + (u1 - u0) * v / data.DEEP, v0 + (v1 - v0) * u / (Z1 - Z0)

    (z0, z1), low = lay.BAY_Z, 270.0
    top = low - (z1 - z0)
    for n, items in lay.OPTIONS.items():
        x, y = lay.bay(n) + 0.84, lay.BAY_Y
        for name, row, rows in items:
            if name not in ("M9300", "M9202"):
                a, b = row * lay.ROW + 1, (row + rows) * lay.ROW - 2
                m = k.at()._add([(x, y + a, z0), (x, y + b, z0), (x, y + b, z1), (x, y + a, z1)])
                k.poly([m, m + 1, m + 2, m + 3], [at(low, a), at(low, b), at(top, b), at(top, a)])


def drawer_body(k):
    """Sheet box, card guides, backplanes below, supply section with its slotted rear panel."""
    x0, x1, y0, y1, z0, z1 = lay.DRAWER
    c = "cage"
    wall = lay.WALL  # the supply section begins behind the boards
    for a, b in ((x0, x0 + 1.6), (x1 - 1.6, x1)):
        bar(k, a, b, y0, y1, z0, z1, c)
    bar(k, x0, x1, wall, wall + 1.6, z0, z1, c)
    bar(k, x0, x1, wall, y1, z1 - 1.6, z1, c)  # top and bottom of the supply section
    bar(k, x0, x1, wall, y1, z0, z0 + 1.6, c)
    # inner frame with two rows of windows and the 24 coloured guides
    ya = lay.GUIDES_Y[0]
    a, b = x0 + 26, x1 - 47
    zs = (z0 + 52, 895, 963, 976, 1045, z1 - 26)
    bar(k, a - 6, b + 8, ya, ya + 1.6, z0 + 16, 895, c)
    bar(k, a - 6, b + 8, ya, ya + 1.6, 963, 976, c)
    bar(k, a - 6, b + 8, ya, ya + 1.6, 1045, zs[-1], c)
    for q in ((a - 6, a + 8), (b - 6, b + 8)):
        bar(k, *q, ya, ya + 1.6, 895, 1045, c)
    yr = lay.GUIDES_Y[1]  # its twin behind the boards
    bar(k, a - 6, b + 8, yr, yr + 1.6, 1045, zs[-1], c)
    bar(k, a - 6, b + 8, yr, yr + 1.6, z0 + 16, 895, c)
    for p, q in ((x0, x0 + lay.FLANGE[0]), (x1 - lay.FLANGE[1], x1)):
        bar(k, p, q, y0, wall, z1 - 1.6, z1, c)
    # backplanes and the plate round them
    p0, p1 = lay.BAY_Y - 10, lay.BAY_Y + 408
    g0, g1 = lay.bay(24) - 6.35, lay.bay(1) + 6.35
    bar(k, g0, g1, p0, p1, z0 + 34, z0 + 46, "black")
    k.at().quad([(g0, p1, z0 + 33.9), (g1, p1, z0 + 33.9), (g1, p0, z0 + 33.9), (g0, p0, z0 + 33.9)], "below")
    for a_, b_ in ((x0, g0), (g1, x1)):
        bar(k, a_, b_, y0 + 20, wall, z0 + 34, z0 + 36, c)
    bar(k, x0, x1, y0 + 20, p0, z0 + 34, z0 + 36, c)


def sized(draw, big):
    """`draw` with only its big faces, or only the narrow ones: long 1.6 mm edges spoil the layout of a shade map."""

    def part(k):
        n = len(k.f)
        draw(k)
        keep = []
        for i in range(n, len(k.f)):
            p = [k.v[j] for j in k.f[i]]
            if (min((a - b).length for a, b in zip(p, p[1:] + p[:1], strict=True)) > 6) == big:
                keep.append(i)
        k.f[n:], k.t[n:] = [k.f[i] for i in keep], [k.t[i] for i in keep]

    return part


def drawer_guides(k):
    """The drawer's small parts: too thin for a shade map."""
    x0, x1, _, _, z0, _ = lay.DRAWER
    ya, p0, wall = lay.GUIDES_Y[0], lay.BAY_Y - 10, lay.WALL
    _, _, y0, y1, _, z1 = lay.DRAWER
    k.at().quad([(x0, wall, z1 + 0.1), (x1, wall, z1 + 0.1), (x1, y1, z1 + 0.1), (x0, y1, z1 + 0.1)], "ba_top")
    for i in range(12):  # two rows of round holes in the sides; the drawing shows the right one
        y, z = y0 + (55.8 if i < 6 else 17.7) + 77 * (i % 6), z1 - (36.7 if i < 6 else 74.8)
        ring = [(y + 12.7 * math.cos(math.tau * q / 12), z + 12.7 * math.sin(math.tau * q / 12)) for q in range(12)]
        for x in (x0 - 0.1, x1 + 0.1):
            m = k.at()._add([(x, *p) for p in (ring if x > x0 else ring[::-1])])
            k.poly(list(range(m, m + 12)), "dkhole")
    for n in range(1, 25):
        x, col = lay.bay(n), "magenta" if n % 2 == 0 else "clip"
        bar(k, x - 2.2, x + 2.2, lay.GUIDES_Y[1] - 6, lay.GUIDES_Y[1], 973, 1048, col)
        for q0, q1 in ((892, 966), (973, 1048)):
            bar(k, x - 2.2, x + 2.2, ya + 2, ya + 6, q0, q1, col)
    for a_, b_ in lay.UNITS:  # pale ends of the connector blocks, seen under the inner frame (C2)
        bar(k, lay.bay(b_) - 5.5, lay.bay(a_) + 5.5, p0 - 3, p0, z0 + 37, z0 + 47, "nylon")
    for u in (0.1, 0.27, 0.72, 0.9):  # regulators behind the backplanes: adjustment and lamp (M1 figure 5-4)
        x = x0 + (x1 - x0) * u
        k.at(x, wall + 36, z0 - 0.6)
        k.box(52, 23, 0.7, "plate", floor=True)
        k.box(26, 21, 0.3, "black", x=-3, z=-0.3, floor=True)
        for yy, r in ((-5, 4.5), (6, 3)):
            k.at(x + 19, wall + 36 + yy, z0).tube([(r, -2.2), (r, -0.6)], "tin", "z", 10)
        k.at(x, wall + 88, z0 - 0.6).box(28, 20, 0.7, "dkhole", floor=True)


def drawer_rear(k):
    x0, x1, _, y1, z0, z1 = lay.DRAWER
    c, t = "cage", 1.6

    def r(u0, u1, za, zb):  # u: rear view, from the middle of the posts
        bar(k, lay.RX - u1, lay.RX - u0, y1 - t, y1, za, zb, c, False)

    half = (x1 - x0) / 2
    r(-half, half, z0, lay.VENT_Z[0][0])
    r(-half, half, lay.VENT_Z[2][1], z1)
    for (_, a), (b, _) in zip(lay.VENT_Z, lay.VENT_Z[1:], strict=False):
        r(-half, half, a, b)
    edges = [-half, *(q for v in lay.VENT_X for q in v), half]
    for za, zb in lay.VENT_Z:
        for a, b in zip(edges[::2], edges[1::2], strict=True):
            r(a, b, za, zb)
        for a, b in lay.VENT_X:  # fourteen slots a group: thirteen bars
            p = (b - a) / 14
            for i in range(1, 14):
                r(a + p * i - 0.95, a + p * i + 0.95, za, zb)
    bar(k, x0 + 8, x1 - 8, y1 - 46, y1 - 44, z0 + 128, z1 - 8, "zincdark")  # what glints behind the slots
    for u in (-108, 104):
        k.at(lay.RX - u, y1 - 40, 975).tube([(24, -40), (24, 20)], "plate", "y", 18)
    facing(k, "b", lay.RX - 88, lay.RX + 70, z0 + 12, z0 + 104, y1 + 0.3, "inlet")
    for u in (-28, 2):
        bar(k, lay.RX - u - 5, lay.RX - u + 5, y1, y1 + 9, z0 + 32, z0 + 56, "nylon")
        for i in range(3):
            k.at(lay.RX - u, y1 + 9, z0 + 37 + 7 * i).tube([(2, 0), (2, 0.2)], "black", "y", 8)
    facing(k, "b", lay.RX - 156, lay.RX - 116, z0 + 58, z0 + 65, y1 + 0.3, "batt")
    for u in (-194, -64, 70, 190):
        k.at(lay.RX - u, y1, z1 - 9).tube([(3.4, 0), (3.4, 1.2), (2.2, 2.2)], "tin", "y", 10)
    for u in (-194, -120, 150):
        k.at(lay.RX - u, y1, z0 + 112).tube([(3.4, 0), (3.4, 1.2), (2.2, 2.2)], "tin", "y", 10)


def kit_part(name, uv, rects, mat, *draw):
    k = bits.Kit(uv, rects)
    for f in draw:
        f(k)
    return k.make("bits_" + name, mat)
