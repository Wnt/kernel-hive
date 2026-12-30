"""Flat cables of the KS10 cabinet: smooth ones that hang or wrap, and folded ones, creased like paper as in the photos.
`front` and `rear` in layout.py gave the places. Which wire goes where cannot be followed in the heap: only
the plugs' places and the look of the folds come from C2 and C6."""

import geo
from inside import cable, smooth
from machines.ks10_racks import layout as ks10_racks_layout, rear as ks10_rear
from machines.ks10_racks.cards import bar

lay = ks10_racks_layout
UP, SIDE = (0, 0, 1), (1, 0, 0)


def ribbon(k, pts, across, w=51.0, per=5, th=1.0, plain=None):
    """Flat cable along pts; `across` = its width direction at each point. Both faces carry the drawn wires."""
    path, wide = smooth(pts, per), smooth(across, per)
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    v0, v1 = v0 + (v1 - v0) * 0.08, v1 - (v1 - v0) * 0.08
    k.at()
    n = len(path)
    rings = []
    for i, (p, q) in enumerate(zip(path, wide, strict=True)):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        q = (q - d * q.dot(d)).normalized()
        o = q.cross(d) * th / 2
        rings.append(k._add([p - q * w / 2 + o, p + q * w / 2 + o, p + q * w / 2 - o, p - q * w / 2 - o]))
    for i, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
        if plain:
            for j in range(4):
                k.poly([a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j], plain)
            continue
        s, t = v0 + (v1 - v0) * (i % 2) * 0.5, v0 + (v1 - v0) * ((i % 2) * 0.5 + 0.5)
        k.poly([a, a + 1, b + 1, b], [(u0, s), (u1, s), (u1, t), (u0, t)])
        k.poly([a + 3, b + 3, b + 2, a + 2], [(u0, s), (u0, t), (u1, t), (u1, s)])
        k.poly([a, b, b + 3, a + 3], "ribbon")
        k.poly([a + 1, a + 2, b + 2, b + 1], "ribbon")


def folded(k, pts, y, w=51.0, step=-0.6, plain=None):
    """Flat cable lying in an upright plane near depth y, creased at every inner point (x, z) of pts: each crease mirrors the
    strip, so the red wire changes sides and the back shows. Returns how both ends lead on: (point, direction, width)."""
    p = [geo.Vector((a, 0, b)) for a, b in pts]
    d = [(b - a).normalized() for a, b in zip(p, p[1:], strict=False)]
    n = first = geo.Vector((-d[0].z, 0, d[0].x))
    ends = [(p[0] - n * w / 2, p[0] + n * w / 2)]
    for q, a, b in zip(p[1:-1], d, d[1:], strict=False):
        assert a.dot(b) < 0.5, "a crease needs a turn of 60 degrees or more"
        c = (a + b).normalized()
        t = c * (w / 2 / c.dot(n))
        ends.append((q - t, q + t))
        n = c * (2 * c.dot(n)) - n
    ends.append((p[-1] - n * w / 2, p[-1] + n * w / 2))
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    v0, v1 = v0 + (v1 - v0) * 0.08, v1 - (v1 - v0) * 0.08
    k.at()
    for i, ((a0, a1), (b0, b1)) in enumerate(zip(ends, ends[1:], strict=False)):
        rows = []
        for j in range(7):  # between two creases one edge bellies out more than the other: that catches the light
            t = j / 6
            deep, belly = y + step * (i + t), 4 * t * (1 - t)
            lift = (6.0, 1.0) if i % 2 else (1.0, 6.0)
            rows.append(
                k._add(
                    [
                        e + geo.Vector((0, deep - h * belly, 0))
                        for e, h in zip((a0.lerp(b0, t), a1.lerp(b1, t)), lift, strict=True)
                    ]
                )
            )
        for a, b in zip(rows, rows[1:], strict=False):
            for q in ([a, a + 1, b + 1, b], [a, b, b + 1, a + 1]):
                k.poly(q, plain or [(u0 if h % 2 == a % 2 else u1, v0 if h in (a, a + 1) else v1) for h in q])
    last = geo.Vector((p[-1].x, y + step * (len(p) - 1), p[-1].z))
    return (geo.Vector((p[0].x, y, p[0].z)), -d[0], first), (last, d[-1], n)


def lead_on(k, end, pts, across, **kw):
    """Carry a folded cable on from one of its ends."""
    e, d, n = end
    v = geo.Vector(across[0])
    n = n if n.dot(v) > 0 else -n
    ribbon(k, [e, e + d * 12, *pts], [n, n, *across], **kw)


def spot(px, py, y=48.0):
    """Pixel of the crop c2b (C2, lower half) -> x, z."""
    return lay.front(px, py + 1326.4, y)


LAYER = 5.0  # from one flat cable of the heap to the next one in front of it

# Plug (slot, height) or None, then the creases as pixels of C2, then where it goes round the cage's left side: how far
# out, how much it climbs there, and whether it lies on edge or flat. From the board outwards. Four broad folds, as C2 shows them.
HEAP = (
    (None, ((258, 404), (288, 626), (577, 596), (517, 800)), None),
    ((19, 588), ((745, 523), (669, 523), (707, 745), (290, 815)), (0, 60, "edge")),
    ((16, 588), ((821, 523), (739, 523), (769, 790), (421, 891), (294, 644)), (6, 70, "flat")),
    ((16, 446), ((821, 868), (577, 868), (625, 1029), (290, 945)), (12, 40, "edge")),
)


def cage_cables(k):
    """The heap of flat cables at the card cage's left side, folded over one another, and the round console lines (C2, K4)."""
    f, s = lay.FACE, lay.slot
    xl = lay.CAGE[0]
    for i, (plug, way, wrap) in enumerate(HEAP):
        pts = [spot(*q) for q in way]
        if plug:
            x, z = s(plug[0]) + 7, plug[1]
            bar(k, x - 4, x + 4, f - 9, f + 6, z - 29, z + 29, "plugblue")
            pts[0], pts[1] = (x, z), (pts[1][0], z)
        start, (e, d, n) = folded(k, pts, f - 2.5 - LAYER * i)
        if wrap:
            out, rise, how = wrap
            if how == "flat":  # goes on upwards and bends back over beside the cage
                way = [(e.x - 9, f + 6, e.z + 30), (e.x - 14, f + 70, e.z + rise), (e.x - 16, f + 190, e.z + rise * 1.6)]
                lead_on(k, (e, d, n), way, [n if n.x > 0 else -n, SIDE, SIDE])
                continue
            q = xl - 40 - out
            lead_on(
                k,
                (e, d, n),
                [(q + 4, f + 14, e.z), (q - 4, f + 90, e.z + rise), (q + 12, f + 190, e.z + rise * 2.2)],
                [UP] * 3,
            )
        else:  # comes down from the rear beside the cage
            x, _, z = start[0]
            lead_on(
                k, start, [(x - 1, f + 14, z + 60), (x - 4, f + 70, z + 104), (x - 6, f + 190, z + 128)], [SIDE] * 3
            )
    # the lowest one sweeps up from the first Unibus adapter's lower plug
    x, z, y = s(19) + 7, 338, f - 27
    bar(k, x - 4, x + 4, f - 9, f + 6, z - 29, z + 29, "plugblue")
    pts = [(x, f - 8, z), (x - 10, y + 6, z), (x - 52, y, z + 6), (xl + 48, y + 1, z + 48), (xl + 2, y + 5, z + 86)]
    ribbon(k, pts, [UP, UP, (-0.1, 0, 1), (0.5, 0, 1), (0.7, 0, 1)])
    x = s(18) + 6
    bar(k, x - 4, x + 4, f - 9, lay.CARD_Y + 22, 291, 352, "plugblue")
    top = 711
    pts = [(x, f - 8, 318), (x + 2, f - 22, 344), (x - 2, f - 30, 430), (x + 3, f - 30, 560), (x + 24, f - 24, 650), (x + 66, f - 10, 700), (x + 110, f - 4, top),
           (lay.HOOKS[4], f - 4, top), (lay.CAGE[1] + 14, f + 4, top + 1), (lay.CAGE[1] + 44, f + 60, top + 8)]  # fmt: skip
    cable(k.at(), pts, 4.0, "grey", 8, 5)
    # the second round line: along the boards' feet, up between slots 9 and 8, out at the right (C2)
    pts = [(x + 2, f - 9, 330), (x + 16, f - 20, 352), (x + 60, f - 26, 350), (x + 104, f - 30, 384), (x + 128, f - 30, 450), (x + 120, f - 30, 530),
           (x + 104, f - 26, 580), (x + 118, f - 24, 630), (x + 164, f - 14, 656), (x + 214, f - 6, 652), (lay.CAGE[1] + 16, f + 4, 650), (lay.CAGE[1] + 46, f + 50, 662)]  # fmt: skip
    cable(k.at(), pts, 3.6, "grey", 8, 5)
    # foam strips that ride on the heap
    for way, lean in (
        (((438, 948), (560, 905), (720, 800)), (0.42, 0, 1)),
        (((420, 1010), (520, 985), (625, 930)), (0.35, 0, 1)),
    ):
        ribbon(k, [(x, f - 29, z) for x, z in (spot(*q) for q in way)], [lean] * 3, 22, 4, 4.0, "foamdark")


def drawer_cables(k):
    """Flat cables from the drawer's Massbus boards up over the clamp bar to the backs of the console plate's connectors (C2, C6)."""
    y0 = lay.BAY_Y + 3 * lay.ROW
    yp, zp = ks10_rear.PLATE_Y - 8, ks10_rear.PLATE_Z
    yc, zc = lay.CLAMP
    side = (1, 0, 0)
    for n, x1, lift, tilt in ((16, lay.RX - 112, 0, 0.0), (15, lay.RX - 52, 12, 0.25), (14, lay.RX + 48, 24, 0.45)):
        x = lay.bay(n)
        zt = lay.BAY_Z[1] + 12
        pts = [(x, y0, zt), (x, y0 - 4, zt + 22), (x + (x1 - x) * 0.4, y0 - 62, zt + 52 + lift / 2), (x + (x1 - x) * 0.8, y0 - 46 - lift, zc - 14 + lift / 2),
               (x1, y0 + 26, zc + 22 + lift / 2), (x1, yc - 40, zc + 19 + lift / 3), (x1, yc, zc + 16 + lift / 4), (x1, yp - 14, zc + 24 + lift / 4), (x1, yp - 3, zp - 14)]  # fmt: skip
        ribbon(k, pts, [side, side, (1, 0, -tilt), (1, 0, -tilt), side, side, side, side, side])
        bar(k, x - 27, x + 27, y0 - 5, y0 + 5, zt - 10, zt + 2, "plugblue")
        bar(k, x1 - 30, x1 + 30, yp - 6, yp + 2, zp - 24, zp - 8, "socket")
    # two more fall over the clamp bar, are folded away on top of the boards and climb back over it (C2)
    over = ((yc - 60, zc + 25), (yc, zc + 15), (yp - 6, zp - 14))
    for x, y, way in (
        (-87, 292, ((-100, 1136), (24, 1126), (62, 1206))),
        (40, 276, ((-22, 1140), (92, 1128), (122, 1206))),
    ):
        ribbon(k, [*((x, *q) for q in over[::-1]), (x, y + 24, zc + 21), (x, y + 1, zc)], [SIDE] * 5)
        end = folded(k, [(x, zc + 1), *way], y)[1]
        lead_on(k, end, [(way[-1][0] + 6, *q) for q in over], [SIDE] * 3)


def bay_cables(k):
    """Flat cables down the narrow bay at the right, from the clamp bar to the terminal panels: they stay (C2, C6)."""
    yc, zc = lay.CLAMP
    y, x0, x1 = lay.PANEL_Y[0] + 130, lay.RX + 204, lay.PANEL_X
    low, high = lay.PANELS[1][0] + 31, lay.PANELS[0][0] + 31
    ribbon(k, [(x0, yc, zc + 14), (x0 + 46, yc - 60, zc + 18), (x1 - 66, yc - 130, zc - 30), (x1 - 62, y + 40, zc - 96), (x1 - 40, y + 8, low + 8), (x1 - 9, y, low)],
           [SIDE, (0.8, 0, 0.6), (0.9, 0, 0.4), SIDE, (0.6, 0.8, 0), (0, 1, 0)])  # fmt: skip
    ribbon(k, [(x0, yc - 6, zc + 20), (x0 + 40, yc - 50, zc + 30), (x1 - 62, yc - 120, zc + 62), (x1 - 40, y + 14, high - 8), (x1 - 9, y, high)],
           [SIDE, (0.7, 0, -0.7), (0.8, 0.3, -0.4), (0.5, 0.8, 0), (0, 1, 0)])  # fmt: skip


def rear_cables(k):
    """Flat cables on the drawer's rear edge (C6): a pale blue one hangs over the slots, a grey one is rolled up on the top."""
    y, top = lay.DRAWER[3], lay.DRAWER[5]
    b = y + 12
    loop = [(114, y - 110, top + 6), (112, y - 6, top + 8), (104, b, top - 24), (74, b + 4, top - 92), (40, b + 12, top - 140), (4, b + 12, top - 122),
            (-22, b + 4, top - 66), (-70, b, top - 18), (-90, y - 6, top + 8), (-94, y - 110, top + 6)]  # fmt: skip
    out = [
        SIDE,
        SIDE,
        (1, 0, -0.2),
        (1, 0.3, -0.5),
        (0.1, 0.6, -1),
        (-0.8, 0.5, -0.8),
        (-1, 0.2, -0.3),
        (-0.8, 0, -0.6),
        (-1, 0, 0),
        (-1, 0, 0),
    ]
    ribbon(k, loop, out, 36, 5, 1.0, "ribbonblue")
    for i in range(4):
        rx, rz = 60 - 2.4 * i, 33 - 2.4 * i
        x, z = -84, top + 40
        turn = [
            (-rx, 0),
            (-0.7 * rx, -0.7 * rz),
            (0, -rz),
            (0.7 * rx, -0.7 * rz),
            (rx, 0),
            (0.7 * rx, 0.7 * rz),
            (0, rz),
            (-0.7 * rx, 0.7 * rz),
            (-rx, 1),
        ]
        ribbon(k, [(x + a, y - 22, z + b) for a, b in turn], [(0, -1, 0.45)] * 9, 51, 3)
