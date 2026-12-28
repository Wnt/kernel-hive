"""Covers of the Symbolics XL1200: the moulded front with its sunken right half, the lid with louvres on three sides, the two side sheets
and the sloping plinth. Shapes and places SCALED from two photos (xl1200.sources.md)."""

import geo

from machines.xl1200_dim import (
    CARDS,
    WELL,
    BACK,
    BAND,
    BEVEL,
    CROWN,
    DECK,
    FOOT,
    FRONT,
    H,
    HALF,
    LIP,
    MID,
    OPENING,
    PITCH,
    POST,
    RIDGE,
    SEAM,
    SUNK,
    SWITCHES,
    Quads,
    grate,
    row,
    slab,
)

GAP = 0.35
T = 1.5
FRONT_SLOTS = row(-84.5, 103.0, 8.93)
SIDE_SLOTS = row(FRONT + 34, BACK - 21)
FOOT_SLOTS = row(FRONT + 18, BACK - 25)
REAR_SLOTS = row(-104.8, 104.8)


def plan(inset=0.0, back=None):
    """The front cover from above, anticlockwise. `inset` draws it in for the hollow behind it."""
    w, y0, y1 = HALF - inset, FRONT + inset, MID + inset
    c = BEVEL - inset * 0.4
    return [
        (-w, back), (-w, y0 + c), (-w + c, y0), (RIDGE - inset * 0.4, y0), (RIDGE + SUNK - inset * 0.4, y1), (POST + inset, y1),  # from here it comes forward to the corner without a step
        (w - c, y0), (w, y0 + c), (w, back),
    ]  # fmt: skip


def front(m):
    k = m["case"]
    z0 = DECK + 0.6
    ob = geo.prism("front", plan(0, SEAM - GAP), "z", z0, H - 0.4, k)
    top = [
        (FRONT - 9, H - CROWN),
        (FRONT, H - CROWN),
        (FRONT + CROWN, H),
        (FRONT + CROWN + 9, H + 9),
        (FRONT - 9, H + 9),
    ]
    geo.cut(ob, [geo.prism("c", top, "x", -HALF - 9, HALF + 9, None)], k)
    geo.bevel(ob, 0.7, 2, 25)
    hollow = plan(3.0, SEAM + 9)
    low = geo.prism("c", hollow, "z", z0 + 4, H - CROWN - 3.4, None)
    geo.cut(ob, [low], k)
    for x0, x1, a, b in (OPENING, SWITCHES):
        geo.cut(ob, [slab("c", x0, x1, FRONT - 9, SEAM + 9, a, b, None)], k)
    # the walls of the opening run back to the tape unit
    x0, x1, a, b = OPENING
    back = MID + 10.4
    tunnel = slab("tunnel", x0 - 1.6, x1 + 1.6, MID + 1.2, back, a - 1.6, b + 1.6, k)
    geo.cut(tunnel, [slab("c", x0, x1, MID - 9, back + 9, a, b, None)], k)
    wall = slab("tunnel", x0 - 1.6, x0, FRONT + 1, MID + 2, a, b, k)  # at the left it starts at the outer face
    return [ob, tunnel, wall]


def lid(m):
    """Top plate, its textured field, and the louvres under it on the left, on the right and at the rear."""
    k = m["case"]
    y0, z0, z1 = SEAM + GAP, BAND + GAP, H - 4.2
    out = [slab("lid", -HALF, HALF, y0, BACK, z1 + 0.5, H - 0.4, k, 1.2, 2)]
    out.append(slab("field", -HALF + 22, HALF - 22, y0 + 0.2, BACK - 14, H - 0.6, H + 1.0, m["field"], 0.8, 2))
    long, high = BACK - y0, z1 - z0
    span = (595.0 - z0, 632.5 - z0)
    box = [(0, 0), (long, 0), (long, high), (0, high)]
    out.append(
        grate("band_r", (HALF, y0, z0), (0, 1, 0), (0, 0, 1), box, [y - y0 for y in SIDE_SLOTS], 4.4, span, T, k)
    )
    out.append(
        grate(
            "band_l",
            (-HALF, BACK, z0),
            (0, -1, 0),
            (0, 0, 1),
            box,
            [BACK - y for y in reversed(SIDE_SLOTS)],
            4.4,
            span,
            T,
            k,
        )
    )
    wide = 2 * (HALF - T)
    box = [(0, 0), (wide, 0), (wide, high), (0, high)]
    out.append(
        grate(
            "band_b",
            (HALF - T, BACK, z0),
            (-1, 0, 0),
            (0, 0, 1),
            box,
            [HALF - T - x for x in reversed(REAR_SLOTS)],
            4.6,
            span,
            T,
            k,
        )
    )
    return out


def lid_dark(m):
    """What keeps the eye out of the empty shut machine behind the louvres."""
    k, z0, z1 = m["void"], BAND + 1, H - 5
    out = [
        slab("fill_band", s * (HALF - 7) - 0.4, s * (HALF - 7) + 0.4, SEAM + 1, BACK - 7, z0, z1, k) for s in (-1, 1)
    ]
    return [*out, slab("fill_band", -HALF + 7, HALF - 7, BACK - 7.4, BACK - 6.6, z0, z1, k)]


def side(m, s):
    """Side sheet with its folded edges: the rear one is seen beside the rear sheet."""
    k = m["case"]
    x = s * HALF
    y0, y1, z0, z1 = SEAM + GAP, BACK, DECK + 0.4, BAND - GAP
    pts = [
        (x, y0),
        (x, y1),
        (x - s * 12, y1),
        (x - s * 12, y1 - T),
        (x - s * T, y1 - T),
        (x - s * T, y0 + T),
        (x - s * 9, y0 + T),
        (x - s * 9, y0),
    ]
    ob = geo.prism("side", pts if s > 0 else pts[::-1], "z", z0, z1, k)
    geo.bevel(ob, 0.6, 2, 40)
    return [ob]


def plinth(m):
    """Trapezoid in front and at the rear, slotted slopes at the sides, all standing on a low edge."""
    k = m["case"]
    f, b, t = FRONT + 1.0, BACK, 2.0
    out = []
    slope = geo.Vector((HALF - FOOT, 0, DECK - LIP))
    ln = slope.length
    inner = 10.5
    for s in (-1, 1):
        long = b - f
        box = [(0, 0), (long, 0), (long, ln), (0, ln)]
        at, u = ((FOOT, f, LIP), (0, 1, 0)) if s > 0 else ((-FOOT, b, LIP), (0, -1, 0))
        places = [y - f for y in FOOT_SLOTS] if s > 0 else [b - y for y in reversed(FOOT_SLOTS)]
        v = (slope.x * s, 0, slope.z)
        out.append(grate("slope", at, u, v, box, places, 4.6, (inner, ln - 14.5), t, k))
        pts = [
            (s * FOOT, LIP + 0.2),
            (s * (FOOT + 0.6), LIP - 2.4),
            (s * (FOOT + 0.6), 2.2),
            (s * (FOOT - 1.4), 0.6),
            (s * (FOOT - 40), 0.6),
            (s * (FOOT - 40), 3.0),
            (s * (FOOT - 5), 3.0),
            (s * (FOOT - 5), LIP - 0.4),
        ]
        out.append(geo.prism("edge", pts if s < 0 else pts[::-1], "y", f, b, k))
    q = Quads()  # deck round the foot of the body: only its rim shows
    out.append(slab("deck", -HALF, HALF, f + 2, b - 0.2, DECK - 1.6, DECK, k))
    trap = [(-FOOT, LIP), (FOOT, LIP), (HALF, DECK), (-HALF, DECK)]
    out.append(grate("foot_f", (0, f, 0), (1, 0, 0), (0, 0, 1), trap, FRONT_SLOTS, 4.3, (13.5, DECK - 1.2), t, k))
    q.add((-FOOT, f, 0.6), (FOOT, f, 0.6), (FOOT, f, LIP), (-FOOT, f, LIP))
    out.append(q.make("foot_f0", k))
    # the light ledge that shows in the lower half of the front slots, and the dark above it
    out.append(
        geo.prism("fill_ramp", [(f + 2.2, 12.6), (f + 2.2, 11.6), (f + 15, 11.6), (f + 15, 12.6)], "x", -116, 120, k)
    )
    out += [
        slab("fill_dark", -116, 117, f + 34, f + 35, 10, DECK - 2, m["void"]),
        slab("fill_dark", -116, 117, f + 15.2, f + 34, 11, 12, m["void"]),
    ]
    for s in (-1, 1):
        a, c = sorted((s * 60.0, s * (FOOT - 5.5)))
        out.append(slab("fill_dark", a, c, f + 35.5, b - 26, 4.6, 5.4, m["void"]))
    return out


def far(m):
    k = m["case"]
    around = [(-HALF, SEAM), (-HALF + 12, FRONT), (HALF - 12, FRONT), (HALF, SEAM), (HALF, BACK), (-HALF, BACK)]
    body = geo.prism("f", around, "z", DECK, H, k)
    top = [
        (FRONT - 9, H - CROWN - 9),
        (FRONT + CROWN + 9, H + 9),
        (FRONT - 9, H + 9),
    ]  # the same slope on, past the body
    geo.cut(body, [geo.prism("c", top, "x", -HALF - 9, HALF + 9, None)], k)
    x0, x1, z0, z1 = WELL  # the opening at the rear, as deep as the cards, so that the bake meets them
    geo.cut(body, [slab("c", x0, x1, CARDS - 0.3, BACK + 9, z0, z1, None)], k)
    pts = [(-FOOT, 0.6), (FOOT, 0.6), (FOOT, LIP), (HALF, DECK), (-HALF, DECK), (-FOOT, LIP)]
    out = [body, geo.prism("f", pts, "y", FRONT + 1, BACK, k)]
    out += [slab("f", x - 2.1, x + 2.1, FRONT + 0.4, FRONT + 2, 13.5, DECK - 1.2, m["void"]) for x in FRONT_SLOTS]
    return out


__all__ = ["PITCH", "far", "front", "lid", "lid_dark", "plinth", "side"]
