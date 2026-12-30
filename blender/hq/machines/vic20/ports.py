"""Connectors of the two-pin 9 V VIC-20: right flank (control port, slide switch, 9 V inlet) and rear edge (memory
expansion, video, serial, cassette, user port). Case frame as in case.py; places and sources in sources.md.

`side` and `rear` cut the two shells and return (objects of the upper half, objects of the lower half, fill_ stand-ins).
"""

import math

from machines.c64 import desk as c64
import commodore as cbm
import geo

W, PART, REAR = c64.W, c64.PART, c64.REAR
cbm.DIN.setdefault(5, [(-6, -18), (-48, -48), (-90, -90), (-132, -132), (186, 198)])  # 227650700929/05, left socket

SIDE = (-18.3, 87.3, 8.4, 33.2)  # y and z of the black panel, kotelo-sivu-oikea-1.jpg at 6.41 px/mm
XF = 196.0  # face of the panel
VIDEO, SERIAL, CASSETTE, USER = 0.3, -28.2, -74.1, -147.9  # x of the middle of each socket
DINZ, FINGERS = 20.0, REAR - 5.0  # height of the round sockets; ends of the board's contact tongues
CART = (19.3, 161.2, 10.8)  # x0, x1, lower edge
SHROUD = (-190.4, -45.1)  # outer sides; the floor between them stands 2.2 mm lower than the case


def flank(z):
    """x of the outer surface at height z (c64.case leans both halves in)."""
    return W / 2 * (1 - (abs(z - PART) * (0.00036 if z > PART else 0.0006)))


def side(m, arts, up, low, lip):
    y0, y1, z0, z1 = SIDE
    cy, cz, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0

    def lp(depth, grow=0.0):
        """The mouth of the recess at `depth` under the surface: 2.3 mm wider all round at the surface."""
        g = max(0.0, 2.3 * (1 - max(depth, 0) / 4.2)) * 2 + grow
        return [geo.Vector((flank(z) - depth, y, z)) for y, z in geo.rrect(w + g, h + g, 4 + g / 2, 4, cy, cz)]

    geo.cut(lip, [geo.box("t", (20, w + 9, 30), (XF, cy, PART - 15), None, 0)], m["case"])  # clear of the recess
    for ob in (up, low):
        geo.cut(ob, [geo.loft("t", [lp(9), lp(4.2), lp(0), lp(-4)], None)], m["case"])
    rim = geo.loft("rim", [lp(2.3, 0.02), lp(4.2), lp(4.2, 3.2), lp(2.3, 3.2)], m["case"], closed=True)
    low_rim, top_rim = geo.halve(rim, "z", PART, 0.6)
    seams = []
    for s, y in ((-1, y0), (1, y1)):  # the parting line stays dark where it runs into the recess
        pts = [(W / 2 - 0.7, y + s * 2.6), (XF + 0.6, y + s * 0.45), (XF - 6, y + s * 0.45), (XF - 6, y + s * 6), (W / 2 - 0.7, y + s * 6)]
        seams.append(geo.prism("seam", pts, "z", PART - 0.42, PART + 0.42, m["groove"]))
    face = geo.box("panel", (1.6, w + 5, h + 5), (XF - 0.8, cy, z0 - 2.5), m["panel"], 0)
    geo.cut(face, [geo.box("t", (6, 20.2, 13.0), (XF, 65.8, 22.0 - 6.5), None, 0), geo.box("t", (6, 15.0, 8.0), (XF, -0.4, 14.0), None, 0)], m["void"])
    p = [low_rim, face, *seams]

    def put(s, y, z, hh):
        rect, asp = arts["p" + s]
        p.append(geo.decal("d", hh * asp * 1.1, hh, (XF + 0.06, y, z), (0, 1, 0), (0, 0, 1), m["decal"], rect))

    put("CONTROL", -0.4, 28.3, 2.75)
    put("PORT", -0.4, 25.2, 2.75)
    put("OFF", 25.0, 23.4, 2.75)
    put("ON", 39.7, 23.4, 2.75)
    put("9V", 48.4, 12.4, 2.75)
    put("AC", 83.0, 12.4, 2.75)
    p += control_port(m, arts, -0.4, 18.0) + switch(m, 32.2, 17.2) + inlet(m, 65.8, 22.0)
    return [top_rim], p


def control_port(m, arts, y, z):
    """Nine pins, the row of five on top, in a black shell whose rim stands 1.3 mm proud."""
    pts = [(-8.2, 4.7), (8.2, 4.7), (9.2, 3.5), (7.8, -3.9), (6.6, -4.8), (-6.6, -4.8), (-7.8, -3.9), (-9.2, 3.5)]

    def dee(q):
        return [(y + a - math.copysign(q, a), z + b - math.copysign(q, b)) for a, b in pts]

    p = []
    for name, zz in (("pins15", z + 3.1), ("pins69", z - 3.1)):  # moulded numbers
        p.append(geo.decal("d", 13.4, 1.5, (XF - 0.55, y, zz), (0, 1, 0), (0, 0, 1), m["decal"], arts[name][0]))
    p.append(geo.loft("dsub", [geo.yz(dee(q), XF + d) for q, d in ((-0.5, -0.6), (-0.4, 1.0), (0.1, 1.3), (0.8, 1.3), (1.2, 0.9), (1.4, -4.2))], m["hood"]))
    for k in range(9):
        upper = k < 5
        yy = y + (k - 2 if upper else k - 6.5) * 2.77
        zz = z + (1.42 if upper else -1.42)
        rings = [geo.yz([(yy + q * math.cos(math.tau * i / 10), zz + q * math.sin(math.tau * i / 10)) for i in range(10)], XF + d)
                 for q, d in ((0.5, -4.2), (0.5, -0.1), (0.44, 0.04), (0.3, 0.1))]  # fmt: skip
        p.append(geo.loft("pin", rings, m["steel"], False))
    return p


def switch(m, y, z):
    """Slide switch behind a 14.6 x 7.8 slot in the panel, a thin metal edge round the slider; drawn switched on."""
    w, h = 14.6, 7.8
    p = [geo.box("swplate", (0.3, w, h), (XF + 0.02, y, z - h / 2), m["alu2"], 0), geo.box("swhole", (0.3, w - 1.2, h - 1.3), (XF + 0.1, y, z - h / 2 + 0.4), m["void"], 0)]
    a = y - 2.3  # the slider is 8.8 wide and stands at the ON end
    prof = [(a, XF), (a, XF + 1.2), (a + 0.3, XF + 1.5), (a + 4.0, XF + 2.5), (a + 4.6, XF + 2.5), (a + 8.5, XF + 1.0), (a + 8.8, XF + 0.8), (a + 8.8, XF)]
    b = geo.loft("slider", [[geo.Vector((x, yy, zz)) for yy, x in prof] for zz in (z - 3.0, z + 2.8)], m["black"])
    geo.bevel(b, 0.25, 1)
    dot = geo.cylinder("dot", 0.62, 0, 0.12, "x", m["dot"], (0, 0), 10)
    n = math.degrees(math.atan2(1.5, 3.9))
    return [*p, b, geo.move(dot, (XF + 1.76, a + 6.6, z - 0.6), (0, 0, n))]


def inlet(m, y, z):
    """9 V AC inlet: raised frame with round corners, two pockets with one round pin each."""
    def lp(w, h, r, d):
        return geo.yz(geo.rrect(w, h, r, 4, y, z), XF + d)

    frame = [lp(29.6, 19.8, 4, -0.4), lp(29.6, 19.8, 4, 0.9), lp(28.8, 19.0, 3.6, 1.4), lp(21.0, 13.8, 1.0, 1.4), lp(20.4, 13.2, 0.8, 0.9), lp(20.0, 12.8, 0.8, -10)]
    p = [geo.loft("inlet", frame, m["hood"], False, True), geo.box("divider", (10.4, 1.1, 13), (XF - 4.9, y, z - 6.5), m["hood"], 0)]
    for s in (-1, 1):
        yy = y + s * 5.1
        rings = [[(XF + d, yy + q * math.cos(math.tau * i / 12), z + 0.3 + q * math.sin(math.tau * i / 12)) for i in range(12)] for q, d in ((1.55, -10), (1.55, -1.6), (1.3, -0.8), (0.6, -0.3))]
        p.append(geo.loft("pin9v", [[geo.Vector(v) for v in r] for r in rings], m["steel"]))
    return p


def arch(x, d, topz=30.0):
    """The U of a round socket, 19.2 mm wide, half a circle below; `d` widens it."""
    q = 9.6 + d
    return [(x + q, topz + d), (x - q, topz + d)] + c64.arc(x, 20.8, q, 180, 360, 14)


def housing(m, x):
    """Black face between the ring of the DIN socket and the U."""
    y, n = REAR - 3.0, 28
    ring, rim = [], []
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        c, s = math.cos(a), math.sin(a)
        ring.append(geo.Vector((x + 7.3 * c, y, DINZ + 7.3 * s)))
        t = 7.3
        while t < 20:  # out to the edge of the U
            px, pz = t * c, DINZ + t * s
            if abs(px) > 9.62 or pz > 29.8 or (pz < 20.8 and math.hypot(px, pz - 20.8) > 9.62):
                break
            t += 0.03
        rim.append(geo.Vector((x + t * c, y, DINZ + t * s)))
    return geo.loft("dinhouse", [ring, rim, [q + geo.Vector((0, -6, 0)) for q in rim]], m["socket"], False, True)


def rear(m, low, lip):
    """Rear edge at +y; seen from behind +x is on the left. All openings lie in the lower half, under the parting line."""
    b, p, fill = REAR, [], []

    def hole(x0, x1, z0, z1, depth, only=None):
        for ob in (only,) if only else (low, lip):
            geo.cut(ob, [geo.box("h", (x1 - x0, depth + 6, z1 - z0), ((x0 + x1) / 2, b + 6 - (depth + 6) / 2, z0), None, 0)], m["case"])

    hole(CART[0] - 2.5, CART[1] + 2.5, CART[2] - 2.5, 32, 12, only=lip)
    # memory expansion: the wall slopes in to the opening at both ends and a little below
    rings = [geo.xz([(CART[1] + d, 32), (CART[0] - d, 32), (CART[0] - d, CART[2] - d / 4), (CART[1] + d, CART[2] - d / 4)], y) for d, y in ((0, b - 12), (0, b - 3.0), (2.0, b - 0.7), (2.0, b + 6))]
    geo.cut(low, [geo.loft("h", rings, None)], m["case"])
    for x, n in ((VIDEO, 5), (SERIAL, 6)):
        for ob in (low, lip):
            geo.cut(ob, [geo.loft("h", [geo.xz(arch(x, d), y) for d, y in ((0, b - 10), (0, b - 2.8), (2.2, b - 0.2), (2.2, b + 6))], None)], m["case"])
        p.append(housing(m, x))
        p += cbm.din(m, (x, b - 3.0, DINZ), "y", n)
    # cassette and user port share one squared-off shroud, flush with the wall above and lower than the case floor
    s0, s1 = SHROUD
    holes = ((-186.1, -108.9), (-99.6, -49.1))
    prof = [(b - 18.5, 0.8), (b - 1.5, 0.8), (b - 1.5, 12), (b - 0.36, 27.7), (b - 2.4, 27.7), (b - 2.4, 20), (b - 9, 20), (b - 9, 3.7), (b - 18.5, 3.7)]
    shroud = geo.prism("shroud", prof, "x", s0, s1, m["case"])
    geo.cut(shroud, [geo.box("t", (x1 - x0, 14, 13), ((x0 + x1) / 2, b - 5, 3.7), None, 0) for x0, x1 in holes], m["case"])
    geo.shade(shroud, math.radians(28))
    p.append(shroud)
    p.append(geo.box("tab", (7.6, 3, 2.2), (-104.2, b - 0.8, 0.8), m["case"], 0.5, 1))
    for x0, x1 in holes:
        hole(x0, x1, 3.7, 16.7, 9)
    fill.append(geo.box("fill_dark", (150, 1, 26), (90, b - 42, 6), m["void"], 0))
    fill.append(geo.box("fill_dark", (150, 1, 26), (-118, b - 34, 6), m["void"], 0))
    fill.append(geo.box("fill_dark", (386, 184, 0.3), (0, -3, 5.8), m["void"], 0))  # over the floor: the closed machine is dark inside
    for x0, x1, z0, y0 in ((17.0, 163.5, 6.3, b - 3.1), (-189.0, -47.0, 6.3, b - 9.2)):  # dark room behind the openings
        room = [(x1, 27.6), (x0, 27.6), (x0, z0), (x1, z0)]
        fill.append(geo.loft("fill_room", [geo.xz(room, y0), geo.xz(room, b - 41)], m["void"], False, False))
    fill += cartridge(m) + tongues(m)
    return p, fill


def cartridge(m):
    """Memory expansion: a 44-contact 0.156 in edge socket 30 mm inside, blue-green, with two mounting holes."""
    x, y, z = 95.0, REAR - 30.0, 16.8
    p = [geo.box("fill_cart", (108, 10, 10.7), (x, y - 5, z - 5.35), m["edge"], 0.5, 1), geo.box("fill_slot", (91, 0.3, 2.6), (x, y, z - 1.3), m["void"], 0)]
    for s in (-1, 1):
        p.append(geo.cylinder("fill_hole", 1.9, y - 0.4, y + 0.16, "y", m["void"], (x + s * 51, z), 14))
    for i in range(22):
        q = x + (i - 10.5) * 3.96
        for s in (-1, 1):
            p.append(geo.decal("fill_cell", 2.5, 2.3, (q, y + 0.2, z + s * 2.35), (-1, 0, 0), (0, 0, 1), m["void"], (0, 0, 0, 0)))
            p.append(geo.decal("fill_contact", 0.8, 2.6, (q, y + 0.26, z + s * 1.9), (-1, 0, 0), (0, 0, 1), m["steel"], (0, 0, 0, 0)))
    p.append(geo.box("fill_board", (150, 26, 1.6), (90, REAR - 47, 9.0), m["pcb"], 0))
    return p


def tongues(m):
    """Edge of the main board with its two contact tongues: 6 and 12 contacts at 3.96 mm, with key ways."""
    z, p = 11.0, []
    p.append(geo.box("fill_board", (146, 18, 1.6), (-117.6, REAR - 24, z - 0.8), m["pcb"], 0))
    for cx, n, keys in ((CASSETTE, 6, (1,)), (USER, 12, (0, 9))):
        a, b = cx + n * 1.98 + 1.5, cx - n * 1.98 - 1.5
        cuts = [cx - (k + 1 - n / 2) * 3.96 for k in keys]
        edges = [a, *(q for c in cuts for q in (c + 0.55, c - 0.55)), b]
        for hi, lo in zip(edges[::2], edges[1::2], strict=True):  # the notches are 7 mm deep
            p.append(geo.box("fill_tongue", (hi - lo, 7, 1.6), ((hi + lo) / 2, FINGERS - 3.5, z - 0.8), m["pcb"], 0))
        p.append(geo.box("fill_tongue", (a - b, 6, 1.6), (cx, FINGERS - 10, z - 0.8), m["pcb"], 0))
        for i in range(n):
            x = cx - (i - (n - 1) / 2) * 3.96
            for s in (-1, 1):
                p.append(geo.decal("fill_finger", 2.6, 10, (x, FINGERS - 5.4, z + s * 0.86), (s, 0, 0), (0, 1, 0), m["gold"], (0, 0, 0, 0)))
    return p
