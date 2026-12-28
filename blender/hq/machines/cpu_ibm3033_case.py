"""Covers of the IBM 3033 Processor: doors, end covers, top housings with their grids, frames of square tube, casters.

Order of the frames and the places of grids and raised grilles: installation book page INST 360. Look of the front: IBM's photo of the
design model behind the 3036 console.
"""

import geo
from machines import cpu_ibm3033_layout as lay
from machines.cpu_ibm3033_kit import K, box
from machines.cpu_ibm3033_layout import (
    BACK,
    BAND0,
    BAND1,
    BOT,
    END,
    FOOT,
    FRAMES,
    FRONT,
    GAP,
    IN,
    RAIL,
    SKIN,
    TOP,
    x,
    y,
)

G = GAP / 2
LATCH_Z = 930
SHEET = 9
PROUD = 2.5  # latch over the face of its cover


def skin(name, w, m, col="blue"):
    """Outer sheet of a cover, lying at the origin: x 0..w, y 0..SHEET, bent round at its edges."""
    return box(name, 0, w, 0, SHEET, BOT, TOP, m[col], 2.6, 2)


def door(m, arts, mat, name, plate=None, latch=True):
    """A front door as a folded pan with stiffeners, a liner, a latch and its hinge leaves; it stands in its shut place."""
    _, x0, x1, side = lay.DOORS[name]
    return leaf(m, arts, mat, name, x0 + G, x1 - G, FRONT, side, 1, plate, latch)


def leaf(m, arts, mat, name, x0, x1, y0, side, way=1, plate=None, latch=True, full=True):
    """`way` 1 faces the front, -1 the rear; `side` is the hinge as seen from the front of the machine."""
    y0, deep = y0 + PROUD * way, SKIN - PROUD  # latches and plates stay inside the plan's depth
    w = x1 - x0
    front = skin(f"{name}_skin", w, m)
    geo.move(front, (x0, y0, 0) if way > 0 else (x1, y0, 0), (0, 0, 0 if way > 0 else 180))
    k = K(arts, mat)

    def ys(a, b):
        return (y0 + a, y0 + b) if way > 0 else (y0 - b, y0 - a)

    if full:
        for a, b, c, d in (
            (x0 + 1, x0 + 17, BOT + 1, TOP - 1),
            (x1 - 17, x1 - 1, BOT + 1, TOP - 1),
            (x0 + 17, x1 - 17, BOT + 1, BOT + 17),
            (x0 + 17, x1 - 17, TOP - 17, TOP - 1),
        ):
            k.slab(a, b, *ys(SHEET - 1, deep), c, d, "blue")
        k.slab(x0 + 17, x1 - 17, *ys(SHEET - 1, SHEET + 6), BOT + 17, TOP - 17, "liner")
        n = 2 if w > 600 else 1
        for i in range(n):
            c = x0 + w * (i + 1) / (n + 1)
            k.slab(c - 24, c + 24, *ys(SHEET + 5, deep - 6), BOT + 17, TOP - 17, "blue")
        hx = x0 + 9 if side == "l" else x1 - 9
        for z in (BOT + 170, (BOT + TOP) / 2, TOP - 170):
            k.slab(hx - 7, hx + 7, *ys(deep, deep + 3), z - 45, z + 45, "steel")
        if latch:
            lx = x1 - 34 if side == "l" else x0 + 34
            k.slab(lx - 20, lx + 20, *ys(SHEET + 5, deep - 2), LATCH_Z - 60, LATCH_Z + 60, "steel")
            k.slab(lx - 5, lx + 5, *ys(deep - 2, deep + 4), LATCH_Z - 26, LATCH_Z + 26, "charcoal")
            k.slab(lx - 3, lx + 3, *ys(deep - 8, deep - 2), LATCH_Z + 60, TOP - 60, "steel")
            k.slab(lx - 3, lx + 3, *ys(deep - 8, deep - 2), BOT + 60, LATCH_Z - 60, "steel")
    if side == "l" and x1 - x0 > 500:  # black seal in the joint with the other door
        k.slab(x1 + 0.2, x1 + GAP - 0.2, *ys(12, 22), BOT + 1, TOP - 1, "joint")
    if latch:  # the round coin latch, as in the photo a light spot beside the joint
        lx = x1 - 27 if side == "l" else x0 + 27
        k.at(lx, y0, LATCH_Z)
        k.on((lx, y0, LATCH_Z), (way, 0, 0))
        k.tube([(10, -1), (10, 1.6), (8.6, 2.4)], "white", "z", 18)
        k.box(12, 2, 0.2, "charcoal", z=2.3)
        k.at()
    if plate:
        px = x0 + 77 if plate == "l" else x1 - 77
        k.block(px - 28, px + 28, y0 - 1.6, y0 + 1, 1572, 1628, "steel", "plate")
    return [front, k.out(f"{name}_inner")]


def plain(m, arts, mat, name, x0, x1, y0, way, side="l"):
    """A cover that stays shut in the closed machine; only its outer sheet and the latch."""
    return leaf(m, arts, mat, name, x0, x1, y0, side, way, full=False)


def side_cover(m, name, y0, y1, x0, way, col="blue"):
    """Cover that looks to the left (way -1) or to the right (1); x0 is its outer face."""
    a, b = (x0, x0 + SHEET + 9) if way < 0 else (x0 - SHEET - 9, x0)
    return box(name, a, b, y0, y1, BOT, TOP, m[col], 2.6, 2)


def ends(m, arts, mat):
    """The four white end covers: {name: [objects]}."""
    out = {}
    t = END * IN
    for n, a, y0, y1 in (
        ("end_04", x(-END), y(0), y(20.75)),
        ("end_02", x(216.5), y(0), y(20.75)),
        ("end_07", x(120 - END), y(84.75), y(116.75)),
        ("end_05", x(210.5), y(84.75), y(116.75)),
    ):
        o = box(n, a, a + t - 1, y0 + 1, y1 - 1, BOT, BAND0 - 3, m["offwhite"], 5, 3)
        obs = [o]
        if n == "end_05":  # the opening drawn in the upper part of this cover
            geo.cut(
                o,
                [box("c", a + t - 30, a + t + 20, (y0 + y1) / 2 - 95, (y0 + y1) / 2 + 95, 1400, 1660, m["joint"])],
                m["joint"],
            )
        out[n] = obs
    return out


def rim(k, x0, x1, y0, y1, w, cols):
    """White rim with dark grids sunk in it, `cols` side by side."""
    z = BAND1 - 7
    n = len(cols)
    g = (x1 - x0 - 2 * w - 14 * (n - 1)) / n
    for i in range(n):
        a = x0 + w + (g + 14) * i
        k.tiled("top", "grid", a, a + g, y0 + w, y1 - w, z, (100, 100))
        if i:
            k.slab(a - 14, a, y0 + w, y1 - w, z - 2, BAND1 - 2, "offwhite")


def housing(m, arts, mat, n):
    """Top housing of a frame: [objects]."""
    x0, x1, y0, y1 = FRAMES[n]
    if n in ("04", "07"):
        x0 -= END * IN
    if n in ("02", "05"):
        x1 += END * IN
    if n == "08":
        pass
    g = 2.5
    k = K(arts, mat)
    a, b, c, d = x0 + g, x1 - g, y0 + (0 if n not in ("01",) else g), y1 - (g if n == "01" else 0)
    grids = {"04": 3, "08": 1, "07": 1, "05": 3}.get(n)
    w = 34
    if grids:
        obs = [
            box(f"rim_{n}", a, b, c, c + w, BAND0, BAND1, m["offwhite"], 5, 2), box(f"rim_{n}", a, b, d - w, d, BAND0, BAND1, m["offwhite"], 5, 2),
            box(f"rim_{n}", a, a + w, c + w - 6, d - w + 6, BAND0, BAND1 - 0.3, m["offwhite"], 5, 2), box(f"rim_{n}", b - w, b, c + w - 6, d - w + 6, BAND0, BAND1 - 0.3, m["offwhite"], 5, 2),
        ]  # fmt: skip
        rim(k, a, b, c, d, w, range(grids))
    else:
        obs = [box(f"top_{n}", a, b, c, d, BAND0, BAND1, m["offwhite"], 6, 3)]
        long = n == "01"
        s0, s1, mid = (c, d, (a + b) / 2) if long else (x0, x1, (c + d) / 2)
        # along the frame, measured in IBM's photo for 03 and 02; for 01 from the drawing on INST 360
        spans = {"03": [(0.16, 0.95)], "02": [(0.095, 0.47), (0.51, 0.905)], "01": [(0.1, 0.45), (0.55, 0.9)]}[n]
        for p, q in spans:
            hood(k, s0 + (s1 - s0) * p, s0 + (s1 - s0) * q, mid, long)
    if k.f:
        obs.append(k.out(f"grille_{n}"))
    return obs


def hollow(m, arts, mat):
    """The top housing of frame 02 as a folded tray, open below, with room for its two blowers."""
    x0, x1, y0, y1 = FRAMES["02"]
    a, b, c, d = x0 + 2.5, x1 + END * IN - 2.5, y0, y1
    t, w = 14, m["offwhite"]
    obs = [box("tray", a, b, *s, BAND0, BAND1, w, 6, 3) for s in ((c, c + t), (d - t, d))]
    obs += [box("tray", *s, c + 5, d - 5, BAND0, BAND1 - 0.2, w, 5, 2) for s in ((a, a + t), (b - t, b))]
    k = K(arts, mat)
    mid, wide = (c + d) / 2, 160
    k.slab(a + 5, b - 5, c + 6, mid - wide, BAND1 - 5, BAND1 - 0.2, "offwhite")
    k.slab(a + 5, b - 5, mid + wide, d - 6, BAND1 - 5, BAND1 - 0.2, "offwhite")
    xs = [x0 + (x1 - x0) * q for q in (0.095, 0.47, 0.51, 0.905)]
    for p, q in ((a + 5, xs[0] + 5), (xs[1] - 5, xs[2] + 5), (xs[3] - 5, b - 5)):
        k.slab(p, q, mid - wide, mid + wide, BAND1 - 5, BAND1 - 0.2, "offwhite")
    for p, q in ((xs[0], xs[1]), (xs[2], xs[3])):
        hood(k, p, q, mid, False)
        k.quad(
            [
                (p + 90, mid + 104, lay.H - 3),
                (q - 90, mid + 104, lay.H - 3),
                (q - 90, mid - 104, lay.H - 3),
                (p + 90, mid - 104, lay.H - 3),
            ],
            "louvre",
        )
    return [*obs, k.out("tray_top")]


def hood(k, s0, s1, mid, along_y):
    """Raised grille: sloping white sides, dark louvres on top."""
    z0, z1, w0, w1 = BAND1 - 1, lay.H, 165, 118

    def p(s, t, z):
        return (mid - t, s, z) if along_y else (s, mid + t, z)

    lo = [p(s0, -w0, z0), p(s1, -w0, z0), p(s1, w0, z0), p(s0, w0, z0)]
    e = z1 - z0
    hi = [p(s0 + e, -w1, z1), p(s1 - e, -w1, z1), p(s1 - e, w1, z1), p(s0 + e, w1, z1)]
    n = k._add([*lo, *hi])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], "offwhite")
    r = 12
    inn = [p(s0 + e + r, -w1 + r, z1), p(s1 - e - r, -w1 + r, z1), p(s1 - e - r, w1 - r, z1), p(s0 + e + r, w1 - r, z1)]
    q = k._add(inn)
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + 4 + i, n + 4 + j, q + j, q + i], "offwhite")
    L = s1 - s0 - 2 * e - 2 * r
    c = max(1, round(L / 200))
    for i in range(c):
        a, b = s0 + e + r + L * i / c, s0 + e + r + L * (i + 1) / c
        k.quad(
            [p(a, -w1 + r, z1 - 0.5), p(b, -w1 + r, z1 - 0.5), p(b, w1 - r, z1 - 0.5), p(a, w1 - r, z1 - 0.5)], "louvre"
        )


def skeleton(k, n):
    """Welded frame of square tube with its casters."""
    x0, x1, y0, y1 = FRAMES[n]
    e = SKIN + 3
    if n == "01":
        x0, x1 = x0 + e, x1 - e
    elif n == "08":
        x0, x1, y0, y1 = x0 + 1, x1 - 1, y0 + e, y1 - 3
    else:
        x0, x1, y0, y1 = x0 + 0.4, x1 - 0.4, y0 + e, y1 - e
    r = RAIL
    if n != "08":
        for a in (x0, x1 - r):
            for b in (y0, y1 - r):
                k.slab(a, a + r, b, b + r, FOOT, TOP, "frame")
    for z in (FOOT, TOP - r):
        for b in (y0, y1 - r):
            k.slab(x0 + r, x1 - r, b, b + r, z, z + r, "frame")
        for a in (x0, x1 - r):
            k.slab(a, a + r, y0 + r, y1 - r, z, z + r, "frame")
    k.slab(x0 + 4, x1 - 4, y0 + 4, y1 - 4, FOOT + 4, FOOT + 8, "void")
    for a, b, c, d in (
        (x0 - 1, x1 + 1, y0 + 14, y0 + 44),
        (x0 - 1, x1 + 1, y1 - 44, y1 - 14),
        (x0 - 1, x0 + 44, y0 + 44, y1 - 44),
        (x1 - 44, x1 + 1, y0 + 44, y1 - 44),
    ):
        k.slab(a, b, c, d, TOP - 6, BAND0 + 4, "joint")  # the dark joint under the housing
    if n == "08":
        for a in (x0, x1):
            k.slab(a - 6, a + 6, FRAMES[n][2] + SKIN + 4, FRAMES[n][2] + SKIN + 7, FOOT, TOP, "joint")
        return
    if n == "01":  # behind the joints of its side covers
        for q in (x0 - 2, x1 - 4):
            k.slab(q, q + 6, (y0 + y1) / 2 - 10, (y0 + y1) / 2 + 10, FOOT, TOP, "joint")
    s = 38 if n != "01" else 60
    for a in (x0 + 172, x1 - 172):
        for b in (y0 + s + 22, y1 - s - 22):
            k.slab(a - 40, a + 40, b - 34, b + 34, FOOT - 6, FOOT, "steel")
            k.at(a, b, 32)
            for q in (-31, 31):  # twin wheels, side by side in the photo
                k.at(a + q, b, 32).tube(
                    [(29, -13), (32, -9), (32, 9), (29, 13)],
                    "rubber",
                    "y",
                    18 if n in ("04", "03", "02") and b < BACK - 250 else 9,
                )
            k.at(a, b, 0).tube([(9, 30), (9, FOOT - 6)], "steel", "z", 8)
            k.at()


def rest(m, arts, mat):
    """Covers of the closed machine that do not open there: {part: [objects]}."""
    e = 1.2
    out = {}
    for n in ("04", "03", "02"):
        a, b, _, d = FRAMES[n]
        c = (a + b) / 2
        out[f"rear_{n}"] = [
            *plain(m, arts, mat, f"rear_{n}_a", a + G, c - G, d, -1, "l"),
            *plain(m, arts, mat, f"rear_{n}_b", c + G, b - G, d, -1, "r"),
        ]
    a, b, c, d = FRAMES["01"]
    h = (c + d) / 2
    out["side_01"] = [
        side_cover(m, f"side_01_{i}", s0, s1, q, w)
        for i, (s0, s1, q, w) in enumerate(
            ((c + e, h - G, a, -1), (h + G, d - e, a, -1), (c + e, h - G, b, 1), (h + G, d - e, b, 1))
        )
    ]
    a5, b5, c5, d5 = FRAMES["05"]
    m5 = (a5 + b5) / 2
    out["front_05_left"] = plain(m, arts, mat, "front_05_a", b + G, m5 - G, c5, 1, "l")
    out["front_05_right"] = plain(m, arts, mat, "front_05_b", m5 + G, b5 - G, c5, 1, "r")
    out["rear_05_a"] = plain(m, arts, mat, "rear_05_a", a5 + G, m5 - G, d5, -1, "l")
    out["rear_05_b"] = plain(m, arts, mat, "rear_05_b", m5 + G, b5 - G, d5, -1, "r")
    a7, b7, c7, d7 = FRAMES["07"]
    out["cover_07"] = [
        *plain(m, arts, mat, "rear_07", a7 + G, b7 - G, d7, -1, "l"),
        box("front_07", a7 + G, a - G, c7, c7 + 18, BOT, TOP, m["blue"], 2.6, 2),
    ]
    return out


def far(m, c):
    """Outline for the distance: frames, white bands and ends."""
    out = []
    for n, (x0, x1, y0, y1) in FRAMES.items():
        out.append(box("f", x0, x1, y0, y1, FOOT, TOP, c))
        a = x0 - (END * IN if n in ("04", "07") else 0)
        b = x1 + (END * IN if n in ("02", "05") else 0)
        out.append(box("f", a, b, y0, y1, TOP, BAND1, c))
    t = END * IN
    for a, y0, y1 in (
        (x(-END), y(0), y(20.75)),
        (x(216.5), y(0), y(20.75)),
        (x(120 - END), y(84.75), y(116.75)),
        (x(210.5), y(84.75), y(116.75)),
    ):
        out.append(box("f", a, a + t, y0, y1, FOOT, TOP, c))
    k_spans = {"03": [(0.16, 0.95)], "02": [(0.095, 0.47), (0.51, 0.905)], "01": [(0.1, 0.45), (0.55, 0.9)]}
    for n, spans in k_spans.items():
        x0, x1, y0, y1 = FRAMES[n]
        for p, q in spans:
            s, r = (y0, y1) if n == "01" else (x0, x1)
            a, b = s + (r - s) * p, s + (r - s) * q
            mx, my, e = (x0 + x1) / 2, (y0 + y1) / 2, lay.H - BAND1
            lo, hi = (
                [
                    (mx + u, v, z) if n == "01" else (v, my + u, z)
                    for u, v in ((-w, a + g), (w, a + g), (w, b - g), (-w, b - g))
                ]
                for w, g, z in ((165, 0, BAND1), (118, e, lay.H))
            )
            if n != "01":  # the other way round, so that the faces look out
                lo, hi = lo[::-1], hi[::-1]
            out.append(geo.hull("f", lo, hi, c))
    for n in FRAMES:
        x0, x1, y0, y1 = FRAMES[n]
        if n != "08":
            for a in (x0 + 175, x1 - 175):
                for b in (y0 + 95, y1 - 95):
                    out.append(box("f", a - 60, a + 60, b - 13, b + 13, 0, FOOT, c))
    return out
