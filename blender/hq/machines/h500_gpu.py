"""Graphics card of the H500 build: an ASUS ROG Strix with three fans. The card with its bracket and back plate, and its cooler, which
comes off in one piece. Places come from h500_gpuart.py, scaled from one photo of the bare card. Sources: h500.sources.md, "Inside".
"""

import math

import geo

from machines import h500_gpuart as ga
from machines.h500_gpuart import G
from machines.h500_n7 import round_print
from machines.ibm5160_boards import Kit, smooth

BRACKET = 210.0  # y of the bracket's inner face
AT = (66.6, BRACKET, 248.6)  # contacts' tip, bracket, component side
AXES = (
    (0, -1, 0),
    (-1, 0, 0),
    (0, 0, -1),
)  # rows: along the card to the front, up from the contacts to the glass, height down
LOW, BODY = 41.0, 21.5  # the fans' side and the shroud's depth, from the component side
X_IN, X_OUT = 12.6, 130.4  # limits of the shroud, up from the contacts' tip
Y0, Y1 = 4.0, 299.0  # and along the card
FANS = [54.0, 150.0, 246.0]


def frame(arts):
    return Kit(arts, AT, AXES)


def card(m, arts, bracket):
    """Circuit board, chip, parts, back plate. `bracket` are the closed model's objects of the bracket with its sockets."""
    k = frame(arts)
    pts = ga.outline()
    u0, v0, u1, v1 = arts["xt"]["rects"]["gpuboard"][0]
    k.at()
    if sum(pts[i - 1][0] * q[1] - q[0] * pts[i - 1][1] for i, q in enumerate(pts)) < 0:
        pts = pts[::-1]
    n = k._add([(*p, 0) for p in pts])
    k.poly(list(range(n, n + len(pts))), [(u0 + (u1 - u0) * a / ga.LONG, v0 + (v1 - v0) * h / ga.HIGH) for a, h in pts])
    n = k._add([(*p, -1.6) for p in pts])
    k.poly(list(range(n + len(pts) - 1, n - 1, -1)), "pcbk")
    for i, p in enumerate(pts):
        q = pts[(i + 1) % len(pts)]
        n = k._add([(*p, -1.6), (*q, -1.6), (*q, 0), (*p, 0)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbk")
    for i in range(82):  # contacts on the other side too
        a = 306 + 4.86 * i
        if not 354 < a < 370:
            x, h = G(a, 1435)
            k.at(x + 0.36, h - 3.4, -1.62, 0, 180).box(0.72, 6.0, 0.02, "gold")
    for px, py, d, h in ga.CANS:
        k.at(*G(px, py)).box(d + 0.3, d + 0.3, 0.7, "ink")
        k.tube([(d / 2, 0.7), (d / 2, h - 0.4), (d * 0.44, h)], "tin", "z", 12)
        k.box(d * 0.3, d * 0.66, 0.04, "ink", x=-d * 0.24, z=h)
    for px, py, w, d in ga.CHOKES:
        k.at(*G(px, py)).box(w, d, 4.6, "ferrite", z=0.1, taper=0.4)
    for px, py, w, d in ga.FETS:
        k.at(*G(px, py)).box(w, d, 1.0, "chip", z=0.05)
    for px, py, w, d in ga.CHIPS:
        k.at(*G(px, py)).box(w, d, 1.2, "chip", z=0.05, taper=0.1)
    for px, py, w, d in ga.MEMORY:
        k.at(*G(px, py)).box(w, d, 1.2, "chip", z=0.05)
        k.box(w * 0.94, d * 0.8, 1.4, "pad", z=1.25)
    px, py, w, dw, dh = ga.GPU
    k.at(*G(px, py)).box(w, w, 1.2, "substrate", z=0.1)
    k.box(dw, dh, 0.9, "die", z=1.3)
    for a, b, c, d in ((-1, 0, 1.4, w - 3), (1, 0, 1.4, w - 3), (0, -1, w - 3, 1.4), (0, 1, w - 3, 1.4)):
        k.box(c, d, 0.5, "white", x=a * (w / 2 - 2.6), y=b * (w / 2 - 2.6), z=1.3)
    # bodies of the outputs behind the bracket: one row on the board, the DVI socket above them
    for up, w, h, z in (
        (85.2, 16, 6.2, 0.1),
        (63.6, 16, 6.2, 0.1),
        (42.6, 17.4, 6.2, 0.1),
        (22.1, 17.4, 6.2, 0.1),
        (31.1, 27, 21, 7.0),
    ):
        k.at(10.6, up).box(17, w, h, "alu", z=z)
    plate(k, [G(*p) for p in ga.PLATE], 2.6, 3.8, "nickel")  # stiffener over the memory
    for px, py in ((440, 900), (858, 960), (858, 1300), (755, 1375), (110, 975)):
        k.at(*G(px, py)).tube([(3.0, 3.8), (2.4, 5.0), (0.9, 5.0)], "tin", "z", 10)
    for px, py, n in ga.POWER:  # sockets of the power leads, open towards the glass
        x, _ = G(px, py)
        w = n * 4.2 + 1.6
        k.at(x, ga.HIGH - 17 - 8.0, 5.6).box(w, 16, 9.6, "greyplug", z=-4.8, floor=True)
        for i in range(n):
            for s in (-1, 1):
                k.at(x + (i - (n - 1) / 2) * 4.2, ga.HIGH - 16.96, 5.6 + s * 2.1, 0, 0, -90).box(3.3, 3.3, 0.04, "hole")
    for q in ((1165, 893), (1398, 985), (1422, 1382), (1093, 970), (1103, 1243), (286, 1372), (143, 1425)):
        k.at(*G(*q), -1.6, 0, 180).tube([(1.4, -0.4), (1.4, 0.6)], "tin", "z", 8)
    # back plate: 2.1 mm away from the solder side, held by posts
    x0, x1, h0, h1 = 5.0, 288.6, 12.4, 128.4
    k.at((x0 + x1) / 2, (h0 + h1) / 2, -2.9, 0, 180).box(x1 - x0, h1 - h0, 1.0, "steelblack", z=-1.2 + 1.1, floor=True)
    c = AT[2] + 2.9 + 1.0
    quad = [(AT[0] - h, BRACKET - x, c) for x, h in ((x0, h1), (x1, h1), (x1, h0), (x0, h0))]
    keep, k.m = k.m, geo.Matrix.Identity(4)
    # the picture has the bracket on the left and the contacts at its top
    k.quad(quad, "gpuback")
    k.m = keep
    return [k.make("bits_gpu", m["inside"]), *bracket]


def plate(k, pts, z0, z1, col):
    if sum(pts[i - 1][0] * q[1] - q[0] * pts[i - 1][1] for i, q in enumerate(pts)) < 0:
        pts = pts[::-1]
    k.at()
    lo, hi, n = k._add([(*p, z0) for p in pts]), k._add([(*p, z1) for p in pts]), len(pts)
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], col)
    k.poly([hi + i for i in range(n)], col)
    k.poly([lo + i for i in reversed(range(n))], col)


def shroud(m):
    """Moulded cover with three round openings, chamfered ridges between them."""
    k = m["black"]
    y0, y1 = BRACKET - Y1, BRACKET - Y0
    x0, x1 = AT[0] - X_OUT, AT[0] - X_IN
    z0 = AT[2] - LOW
    c = 9.0
    out = [
        (x0 + c, y0),
        (x1 - c, y0),
        (x1, y0 + c),
        (x1, y1 - c),
        (x1 - c, y1),
        (x0 + c, y1),
        (x0, y1 - c),
        (x0, y0 + c),
    ]
    body = geo.prism("shroud", out, "z", z0, z0 + BODY, k, 1.8, 2)
    t = 1.8
    inn = [(x + math.copysign(t, (x0 + x1) / 2 - x), y + math.copysign(t, (y0 + y1) / 2 - y)) for x, y in out]
    geo.cut(body, [geo.prism("c", inn, "z", z0 + 2.4, z0 + BODY + 9, None)])
    mid = (x0 + x1) / 2
    geo.cut(body, [geo.cylinder("c", 45.6, z0 - 9, z0 + 9, "z", None, (mid, BRACKET - f), 48) for f in FANS])
    slits = []
    for f in (22, 28, 34, 266, 272, 278):
        slits.append(
            geo.prism(
                "c",
                [
                    (x0 - 9, BRACKET - f),
                    (x0 - 9, BRACKET - f - 2.6),
                    (x0 + 9, BRACKET - f - 2.6),
                    (x0 + 9, BRACKET - f),
                ],
                "z",
                z0 + 7,
                z0 + 16,
                None,
            )
        )
    geo.cut(body, slits)
    ob = [body]
    for f in (102, 198):  # raised arrows between the fans
        for s in (-1, 1):
            y, x = BRACKET - f, mid + s * 59
            tip = mid + s * 26
            pts = [(x, y - 24), (x, y + 24), ((x + tip) / 2, y + 8), (tip, y), ((x + tip) / 2, y - 8)]
            ob.append(geo.prism("ridge", pts, "z", z0 - 1.6, z0 + 0.6, k, 0.7, 1))
    for f in (6, 294):
        for s in (-1, 1):
            y, x = BRACKET - f, mid + s * 57
            q = 1 if f > 100 else -1
            pts = [(x, y - q * 4), (x, y + q * 34), (x - s * 14, y + q * 12), (x - s * 26, y - q * 1)]
            ob.append(geo.prism("ridge", pts, "z", z0 - 1.6, z0 + 0.6, k, 0.7, 1))
    return ob


def wheel(k, at, hub, r=44.4, z0=-13.0):
    """Fan wheel with thirteen narrow blades, seen face on: its face at `at`, blades behind."""
    n = 13
    for i in range(n):
        a0 = math.tau * i / n
        rows = []
        for j in range(5):
            t = j / 4
            rad = 14 + (r - 14) * t
            a = a0 + 0.42 * t
            half = 0.17 + 0.03 * t
            rows.append(
                [((rad * math.cos(a + s * half)), rad * math.sin(a + s * half), -2.2 - 4.4 * (s + 1)) for s in (-1, 1)]
            )
        k.at(*at)
        for z, flip in ((0.0, False), (-0.8, True)):
            ids = [k._add([(p[0], p[1], p[2] + z) for p in q]) for q in rows]
            for a, b in zip(ids, ids[1:], strict=False):
                q = [a, b, b + 1, a + 1]
                k.poly(q[::-1] if flip else q, "steelblack")
    k.at(*at).tube([(15.4, z0), (15.4, -1.4), (14.4, 0)], "ink", "z", 24)
    round_print(k, hub, 14.4, 0.03, 0.49)


def cooler(m, arts):
    """Shroud with its fans, two blocks of fins, five heat pipes that lie bare on the chip."""
    k = frame(arts)
    mid = (X_IN + X_OUT) / 2
    fin0 = LOW - BODY + 1.6  # deepest edge of the fins
    pipe = 7.6
    gx, gy = G(*ga.GPU[:2])
    # fins are thin plates across the card; every one is modelled, with its pitch doubled
    # the front block leaves the corner with the power sockets free
    low, top = X_IN + 4.5, X_OUT - 4.5
    for a0, a1, near, high in ((26, 88, 14.4, top), (88, 146, 9.6, top), (172, 234, 8.8, top), (234, 292, 8.8, 95.0)):
        n = int((a1 - a0) / 3.0)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            k.at(a, (low + high) / 2).box(0.5, high - low, fin0 - near, "alu", z=near, floor=True)
        for s, y in ((-1, low), (1, high)):  # folded edges of the fins close the long sides
            u = arts["xt"]["rects"]["gpufins"][0]
            q = [(a0, y, near), (a1, y, near), (a1, y, fin0), (a0, y, fin0)]
            k.at().quad(q if s < 0 else q[::-1], u)
    # base over the chip: copper pipes pressed flat side by side in a bright block
    k.at(gx, gy).box(78, 46, 4.0, "alu", z=6.4, floor=True)
    for i in range(5):
        y = gy + (i - 2) * 8.2
        k.at(gx - 4, y).box(84, 7.8, 5.0, "copper", z=2.3, floor=True)
        side = mid + (i - 2) * 23.0
        pts = [
            (gx + 36, y, 5.0),
            (gx + 46, y, 6.0),
            (166 + 2 * i, side, pipe + 3.4),
            (186, side, pipe + 4.0),
            (228, side, pipe + 4.0),
            (232 if i == 4 else 291, side, pipe + 4.0),
        ]
        k.at().wire(smooth(pts, 5), 3.0, "nickel", 8)
        if i in (0, 4):  # the outer two also turn back into the rear block
            s = -1 if i == 0 else 1
            back = [
                (gx - 44, y, 5.0),
                (gx - 62, y + s * 2, 8),
                (gx - 70, y + s * 12, 12),
                (gx - 60, y + s * 24, 14),
                (gx - 20, y + s * 26, 14),
                (gx + 20, y + s * 26, 14),
            ]
            k.at().wire(smooth(back, 5), 3.0, "nickel", 8)
    k.at(gx, gy).box(ga.GPU[3], ga.GPU[4], 0.08, "paste", z=2.24, floor=True)
    k.at(G(1010, 0)[0], mid).box(20, 100, 2.2, "paste", z=6.4, floor=True)  # grey pad strip for the regulator
    for s in (-1, 1):
        k.at(gx, gy + s * 27).box(40, 6, 2.0, "tin", z=8.4, floor=True)
    metal = k.make("bits_gpufins", m["inmetal"])
    k = frame(arts)
    for f, hub in zip(FANS, ("hub_rog", "hub_asus", "hub_rog"), strict=True):
        wheel(k, (f, mid, LOW - 0.6), hub, z0=-17.6)
        for a in (30, 150, 270):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            k.at().wire([(f + 12 * c, mid + 12 * s, LOW - 17), (f + 47 * c, mid + 47 * s, LOW - 17)], 1.6, "ink", 4)
    # words on the long side towards the glass
    k.m = geo.Matrix.Identity(4)
    x, z = AT[0] - X_OUT - 0.05, AT[2] - LOW + 12
    y = BRACKET - 150
    k.quad([(x, y + 60, z - 5.5), (x, y - 60, z - 5.5), (x, y - 60, z + 5.5), (x, y + 60, z + 5.5)], "gpuword")
    return [metal, k.make("bits_gpufans", m["inside"]), *shroud(m)]
