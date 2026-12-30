"""Liquid cooling of the Power Mac G5 dual 2.5 GHz (Delphi version, Apple 661-3165), its inlet frame and its cover.

Frame of `g5_layout`: looking into the open side, x from the front to the rear, y up, z towards the viewer. Places were read off
Apple's square photo of the unit in the service manual, whose radiator is as wide as the bay (178 mm): `spot` turns its pixels
into the machine's frame. Depths are ESTIMATED from the other photos of the same chapter.
"""

import geo
from machines.indy import boards as ib
from machines.fuel.units import _smooth
from machines.g5.boards import BASE, MIDDLE, TOP
from machines.g5.units import box, slab
from machines.o2.boards import picture

SCALE = 6.57  # pixels of the photo in a millimetre


def spot(u, v):
    return (v - 91) / SCALE, 200 + (u - 660) / SCALE


CORE = (-2.6, 22.4, 130.0, 270.0, -50.0, 76.0)  # radiator: x, y, z
DECK = BASE + 6  # upper face of the frame that carries both processors
PUMP = (112.0, 176.0)
COVER = (-13.0, 180.0, 111.0, 290.0)
LABEL = (136.0, 24.0)


def _radiator(k, m, out):
    x0, x1, y0, y1, z0, z1 = CORE
    k.box(x1 - x0 - 1, y1 - y0, z1 - z0, "chip", (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)
    w, h = y1 - y0, z1 - z0
    picture(k, "radiator", (x0 + 0.5, y1, z0), (0, -w, 0), (0, 0, h), 0.05)
    picture(k, "radiator", (x1 - 0.5, y0, z0), (0, w, 0), (0, 0, h), 0.05)
    a = m["alu"]
    box(out, a, x0, x1, y0, y1, z1, z1 + 2.4, 0.4, "radiator")
    box(out, a, x0, x1, y0, y1, z0 - 1.6, z0, 0, "radiator")
    lw, lh = LABEL
    picture(k, "lcs", (x1 - 0.6, 200 - lw / 2, z1 + 2.4), (0, lw, 0), (-lh, 0, 0), 0.04)
    # tanks at both ends, closed by a pressed lid
    for s in (-1, 1):
        a0, a1 = (y1 if s > 0 else y0), (289.0 if s > 0 else 111.0)
        pts = [(-7.4, a0), (27.0, a0), (27.0, a1 - s * 6), (21.0, a1), (-1.4, a1), (-7.4, a1 - s * 6)]
        out.append(geo.prism("radiator", pts, "z", z0 - 1.6, TOP - 1, a, 0.5, 1))
        ring = [(9.8 + (x - 9.8) * 0.8, (a0 + a1) / 2 + (y - (a0 + a1) / 2) * 0.72) for x, y in pts]
        out.append(geo.prism("radiator", ring, "z", TOP - 1, TOP - 0.2, m["fin"], 0.3, 1))


def hose(k, x0, x1, y, z, r=6.6):
    """Black hose along x with a spring clamp at each end."""
    k.at(x0, y, z, ry=90)
    k.tube([(r, 0), (r, x1 - x0)], "sleeve", n=16)
    k.tube([(r, x1 - x0), (0, x1 - x0)], "black", n=16)
    k.tube([(0, 0), (r, 0)], "black", n=16)
    for t in (3, x1 - x0 - 10):
        for e in (0, 4.4):
            k.tube([(r, t + e), (r + 0.9, t + e), (r + 0.9, t + e + 2.4), (r, t + e + 2.4)], "silver", n=16)
        k.box(5, 3, 7, "silver", 0, r + 1.4, t)
    k.at()


def _plumbing(k, m, out):
    # one cold plate over each processor: a dark round flange with four bolts, and a hose standing on its middle
    for y in (157.0, 243.0):
        k.at(57, y, DECK)
        k.tube([(35, 0), (35, 6), (33, 7.4), (24, 7.4), (22, 10), (11, 10)], "header", n=30)
        k.tube([(11, 10), (0, 10)], "header", n=30)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.at(57 + a * 20, y + b * 20, DECK + 7.4)
            k.tube([(4.6, 0), (4.6, 6), (3.6, 7), (0, 7)], "chip", n=12)
        k.at(57, y, DECK + 10)
        k.tube([(6.6, 0), (6.6, 46), (0, 46)], "sleeve", n=16)
        for t in (2, 36):
            k.tube([(6.6, t), (7.6, t), (7.6, t + 6), (6.6, t + 6)], "silver", n=16)
    k.at()
    z = 62.0
    left, right = 124.4, 264.0
    for y in (left, right):  # outlets of the tanks
        k.at(26, y, z, ry=90)
        k.tube([(7.6, 0), (7.6, 3), (5, 3.4), (5, 14)], "silver", n=16)
    k.at()
    hose(k, 32, 86, left, z)
    k.at(40, right, z, ry=90)
    k.tube([(5, 0), (5, 10)], "silver", n=16)
    k.at()
    hose(k, 48, 88, right, z, 5.6)
    top = DECK + 54
    pipe = 4.5
    ways = (
        [(84, left, z), (100, left + 0.4, z), (113, left + 5, z - 1), (117, left + 16, z - 3), (110, 152, z - 6), (92, 156, z - 7), (70, 157, z - 8), (59, 157, z - 14), (57, 157, top)],
        [(86, right, z), (108, right - 0.6, z - 1), (126, 258, z - 4), (132, 246, z - 8), (130, 224, z - 14), (124, 204, z - 22), (118, 190, z - 34), (116, 186, 12)],
        [(57, 243, top), (59, 244, z - 14), (72, 250, z - 9), (92, 254, z - 9), (106, 247, z - 12), (111, 232, z - 17), (110, 212, z - 25), (106, 196, z - 36), (104, 190, 12)],
        [(84, 176, -34), (74, 184, -34), (72, 200, -34), (71, 212, -34)],
    )  # fmt: skip
    for w in ways:
        k.wire(_smooth(w, 4), pipe, "silver", 10)
    # filling cap
    k.at(27, 277.4, z, ry=90)
    k.tube([(8.6, 0), (8.6, 7), (7, 7.4), (7, 9), (8.6, 9.4), (8.6, 16)], "silver", n=6)
    k.tube([(8.8, 16), (8.8, 34), (6.4, 34.4), (6.4, 37), (0, 37)], "black", n=20)
    # pump: a square black housing under a round ribbed lid
    k.at()
    x, y = PUMP
    ob = slab("pump", x - 31, x + 31, y - 31, y + 31, 9, DECK + 4, 4, m["print"], 4)
    ib.swatch(ob, k.rects["black"][0])
    out.append(ob)
    out.append(slab("pump", x - 28, x + 28, y - 28, y + 28, 9, DECK, DECK + 4, m["alu"], 3))
    k.at(x, y, 4)
    k.tube([(29, 0), (29, 3), (26, 4.4), (22, 4.4), (22, 2.6), (8, 2.6), (8, 6), (0, 6)], "header", n=32)
    for i in range(8):
        k.m = geo.Matrix.Translation((x, y, 4)) @ geo.Matrix.Rotation(i * 0.7854, 4, "Z")
        k.box(16, 1.4, 1.6, "header", 15, 0, 2.6)
    k.at()


def _boards(k, m, out):
    """Both processor boards under one machined frame."""
    pts = [(0, 113), (150, 113), (150, 130), (158, 130)]
    for y in MIDDLE:
        pts += [(158, y - 6), (146, y - 6), (146, y + 6), (158, y + 6)]
    pts += [(158, 270), (150, 270), (150, 287), (0, 287)]
    out.append(geo.prism("frame", pts, "z", BASE, DECK, m["alu"], 0.5, 1))
    for n, y in enumerate(MIDDLE):
        z = BASE - 7
        k.box(150, 86, 1.6, "g5green", 86, y, z, floor=True)
        picture(k, "cpu", (11, y + 43, z), (150, 0, 0), (0, -86, 0), 0.03)
        k.box(14, 37, 4.6, "contact", 20.6, y, z - 4.8, floor=True)
        for s in (-1, 1):
            for j in range(12):
                k.box(1.8, 9, 1.6, "tant", 63 + j * 3.6, y + s * 22.6, z - 1.6, floor=True)
            for x in (15, 57, 115, 157):
                k.at(x, y + s * 38, z)
                k.tube([(3.6, 0), (3.6, 7)], "silver", n=10)
            k.at()
            # plates on the regulators: one of the two sets is plain copper, the other tinned
            k.box(26, 34, 3, "silver" if n else "coppery", 132, y + s * 21, z - 3.2, floor=True)
        k.box(24, 10, 3.4, "silver" if n else "coppery", 132, y, z - 3.4, floor=True)
        # heat pipe from the plates to the sink of the regulators
        way = [(120, y, z - 5), (140, y, z - 5), (152, y, z - 4), (158, y, z + 1), (160, y, z + 10), (160, y, z + 30), (160, y, 16)]
        k.wire(_smooth(way, 4), 3.3, "coppery", 10)


def _sinks(k, m, out):
    """Two finned sinks of the regulators and the steel bridge over the whole unit."""
    for y in (161.4, 246.8):
        k.box(24, 74, 58, "chip", 160, y, 15, floor=True)
        for j in range(17):
            k.box(28, 79, 0.8, "finalu", 160, y, 14.6 + j * 3.55, floor=True)
    f = m["fin"]
    z = TOP - 2.2
    outline = [(462, 640), (462, 1010), (430, 1045), (145, 1045), (145, 1235), (1230, 1235), (1230, 1045), (945, 1045), (912, 1010), (912, 640)]  # fmt: skip
    plate = geo.prism("bridge", [spot(*q) for q in outline], "z", z, z + 1.2, f)
    x, y = spot(686, 1145)
    cuts = [geo.box("s", (22, 22.6, 8), (x, y, z - 4), None, 0)]
    x, y = spot(680, 735)
    cuts.append(geo.box("s", (17, 29, 8), (x, y, z - 4), None, 2, 2))
    for u in (378, 990):
        x, y = spot(u, 1140)
        cuts.append(geo.box("s", (14, 7.6, 8), (x, y, z - 4), None, 3.4, 3))
    out.append(geo.cut(plate, cuts, f) or plate)
    x, ya = spot(145, 1235)
    yb = spot(1230, 1235)[1]
    box(out, f, x - 1.2, x, ya, yb, 56, z, 0, "bridge")
    for y in (ya, yb - 1.2):
        box(out, f, x - 28.6, x - 1.2, y, y + 1.2, 60, z, 0, "bridge")
    # brushed plate over its front half, hooked under the radiator
    a = m["alu"]
    outline = [(462, 285), (470, 285), (470, 235), (555, 235), (555, 285), (565, 285), (565, 380), (575, 395), (780, 395), (790, 380), (790, 285), (800, 285), (800, 235), (875, 235), (875, 285), (912, 285), (912, 655), (462, 655)]  # fmt: skip
    plate = geo.prism("bridge", [spot(*q) for q in outline], "z", z + 1.2, z + 2.2, a)
    cuts = [geo.cylinder("s", 5.0, z - 3, z + 6, "z", None, spot(u, v), 20) for u in (628, 728) for v in (475, 575)]
    out.append(geo.cut(plate, cuts, a) or plate)
    x, y = spot(678, 520)
    k.box(36, 1.2, 0.5, "silver", x, y, z + 2.2)
    for u, v in ((513, 333), (835, 333), (513, 712), (843, 712)):
        x, y = spot(u, v)
        low = v < 500
        k.at(x, y, z + (2.2 if low else 1.2))
        k.tube([(3.9, 0), (3.9, 1.2), (2.2, 1.2), (2.2, 0.4)], "silver", n=16)
        k.tube([(2.2, 0.4), (0, 0.4)], "chip", n=6)
        k.at(x, y, DECK)
        k.tube([(3, 0), (3, z - DECK)], "silver", n=10)
    for u in (378, 990):
        x, y = spot(u, 1140)
        k.at(x, y, 72)
        k.tube([(2.7, 0), (2.7, 9.4), (1.8, 10.4), (0, 10.4)], "coppery", n=14)
    k.at()
    # bar codes without numbers, as strips
    for u, v0 in ((485, 400), (838, 400), (875, 400)):
        x, y = spot(u, v0 + 118)
        k.box(35, 4.2, 0.05, "white", x, y, z + 2.2)
        for i in range(30):
            k.box(0.4 + 0.3 * (i * 7 % 3), 2, 0.05, "chip", x - 15 + i, y + 0.6, z + 2.25)


def unit(m, arts):
    """Radiator, pump, two cold plates and both processors: one sealed unit that is never taken apart."""
    k = ib.loose(arts)
    out = []
    _radiator(k, m, out)
    _plumbing(k, m, out)
    _boards(k, m, out)
    _sinks(k, m, out)
    # lead of the pump and the sensors, with its plug
    lead = _smooth([(120, 206, 0), (128, 224, 14), (124, 262, 30), (112, 283, 36), (92, 285, 34), (80, 284, 26)], 4)
    for a, b in ((0, 0), (1.5, 0.6), (0.4, 1.7)):
        k.wire([(x, y + a, z + b) for x, y, z in lead], 0.8, "black", 6)
    k.box(9, 5, 8, "black", 76, 284.4, 23)
    return [*out, k.make("bits", m["print"])]


def inlet_frame(m, arts):
    """Moulded frame between the fans and the radiator."""
    g = m["fan"]
    x0, x1 = -14.2, -8.4
    ob = geo.prism("inlet", geo.rrect(178, 124, 3, 3, 200, 17), "x", x0, x1, g, 0.6, 1)
    geo.cut(ob, [geo.prism("s", geo.rrect(142, 98, 8, 5, 200, 20), "x", x0 - 3, x1 + 3, None)], g)
    out = [ob]
    box(out, g, x0, x1 + 1, 114, 286, -52, -44.6, 0.6, "inlet")  # its foot, on the board
    for y in (136, 200, 264):  # tongues that hook over the top of the radiator
        box(out, g, x1 - 0.4, 8, y - 6, y + 6, TOP - 0.9, TOP + 0.6, 0.3, "inlet")
    return out


def cover(m, arts):
    """The cover that carries the name twice, its front and rear edges rolled down."""
    k = ib.loose(arts)
    x0, x1, y0, y1 = COVER
    a = m["alu"]
    z = TOP + 6
    r = 5.0
    way = [(x0, z - 7)]
    for i in range(6):
        t = i / 5 * 1.5708
        way.append((x0 + r - r * geo.math.cos(t), z - r + r * geo.math.sin(t)))
    for i in range(6):
        t = i / 5 * 1.5708
        way.append((x1 - r + r * geo.math.sin(t), z - r + r * geo.math.cos(t)))
    way.append((x1, 58))
    back = [(x1 - 1.2, 58), (x1 - 1.2, z - r), (x1 - r, z - 1.2), (x0 + r, z - 1.2), (x0 + 1.2, z - r), (x0 + 1.2, z - 7)]
    out = [geo.prism("cap", [*way, *back], "y", y0, y1, a)]
    w, h = x1 - x0 - 2 * r - 1, y1 - y0 - 0.6
    picture(k, "cap", (x0 + r + 0.5, y0 + 0.3, z), (w, 0, 0), (0, h, 0), 0.04)
    k.at(150, y1 - 4, z)  # rivet that locks the cover to the divider
    k.tube([(3.4, 0), (3.4, 0.8), (0, 1.1)], "black", n=16)
    k.at()
    return [*out, k.make("bits", m["print"])]
