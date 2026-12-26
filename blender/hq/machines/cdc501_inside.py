"""What doors and covers of the CONTROL DATA 501 hide.

The front of the mechanism follows figure 4 of the peripheral reference manual 60156100: two dark blocks with controls, between them the drum in its
bright housing with a long slot, tractors on long shafts, format tape reader, guide with rods. Behind that nothing is seen in any picture: places
and forms of hammer bank, supply, power supply and card chassis are ESTIMATE.
"""

import math

import geo
from machines import cdc501_layout as lay
from machines.cdc501_case import span
from machines.ibm3211_inside import strip
from machines.ibm5160_boards import Kit
from parts import wide

SLOPE = math.atan2(lay.CROWN[1] - lay.SHOULDER, lay.CROWN[0] - lay.FACE)
BX0, BX1 = lay.BLOCKS[0][1], lay.BLOCKS[1][0]
RY, RZ = math.sin(math.radians(lay.TILT)), -math.cos(math.radians(lay.TILT))  # from the drum towards the hammers


def forms(k, path, arts, front="forms"):
    """Unprinted forms at their true size on a path."""
    if front == "forms":
        (u0, v0, u1, v1), q = arts["xt"]["rects"]["forms"]
        k.rects = k.rects | {"cutform": [[u0, v1 - (v1 - v0) * min(1, lay.length(path) / arts["tall"]), u1, v1], q]}
        front = "cutform"
    strip(k.at(), path, lay.PX0, lay.PX1, front)


def pile(k, y0, y1, z0, z1):
    """Fan-folded forms lying in a heap."""
    k.at()
    c = [(lay.PX0, y0), (lay.PX1, y0), (lay.PX1, y1), (lay.PX0, y1)]
    for a, b in zip(c, c[1:] + c[:1], strict=True):
        k.quad([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "edge")
    n = k._add([(x, y, z1) for x, y in c])
    k.poly([n, n + 1, n + 2, n + 3], "form")


def blocks(m, arts):
    """The dark blocks with their controls, shafts, lower panels and the lining behind the forms."""
    y1 = 420
    prof = [(lay.FACE, 812), (lay.FACE, lay.SHOULDER), lay.CROWN, (y1, lay.CROWN[1]), (y1, 812)]
    out = [geo.prism("block", prof, "x", a, b, m["dark"], 1.5, 2) for a, b in lay.BLOCKS]
    k = Kit(arts)
    for a, b in lay.BLOCKS:
        k.at((a + b) / 2, lay.FACE, lay.SHOULDER - 1.5).box(b - a - 2, 3, 3, "line", floor=True)
        k.at((a + b) / 2, 112, 90).box(b - a, 4, 718, "crackle", floor=True)
        k.at((a + b) / 2, lay.FACE - 0.4, 960).box(b - a - 4, 1, 1.6, "seam", floor=True)
    for x in (BX0 - 2, BX1 + 2):
        k.at(x, 268, 90).box(4, 308, 718, "crackle", floor=True)
    x, zs, r = lay.KNOBS
    for z in zs:
        k.at(x, lay.FACE, z, rx=90).tube([(r, 0), (r, 20), (r - 2, 23), (r - 14, 23), (r - 16, 21)], "rubber", "z", 28)
    f = lay.FACE - 0.4
    out.append(wide(m, arts, "tension", 118, (x, f, zs[1] + 3)))
    out.append(wide(m, arts, "position", 118, (x, f, zs[2] + 6)))
    s, c = math.sin(SLOPE), math.cos(SLOPE)
    out.append(
        wide(
            m,
            arts,
            "phasing",
            60,
            (x, lay.FACE + 13 * c - 0.4 * s, lay.SHOULDER + 13 * s + 0.4 * c),
            (1, 0, 0),
            (0, c, s),
        )
    )
    k.at(48, lay.FACE, 1136, rx=90).box(25, 104, 2, "plate", top="scale")
    k.at(43.5, lay.FACE - 2, 1106, rx=90).tube([(3, 0), (3, 9), (8, 10), (8, 20), (6, 22)], "rubber", "z", 14)
    out.append(wide(m, arts, "rewind", 40, (901, f, 1055)))
    k.at(901, lay.FACE, 1036, rx=90).tube([(5, 0), (5, 4), (4, 5)], "cap", "z", 12)
    for dx in (0, 14):
        k.at(1016 + dx, lay.FACE, 1150, rx=90).tube([(4, 0), (4, 2)], "cap", "z", 10)
    k.at(1032, lay.FACE, 857, rx=90).tube([(13, 0), (13, 12), (9, 13)], "shaft", "z", 16)  # crank of the hammer bank
    k.at(1006, lay.FACE - 12, 857, rx=90).box(84, 19, 6, "alu", taper=0.8)
    k.at(972, lay.FACE - 18, 857, rx=90).tube([(6, 0), (6, 5), (4, 6)], "shaft", "z", 12)
    for y, z in lay.SHAFTS:
        k.at((BX0 + BX1) / 2, y, z).tube([(6.5, BX0 - 532 - 1), (6.5, BX1 - 532 + 1)], "shaft", "x", 14)
    k.at((BX0 + BX1) / 2, 146, 976).box(BX1 - BX0, 3, 20, "alu", floor=True)  # graduated scale behind the form
    for i in range(41):
        k.at(BX0 + 18 + 15 * i, 144.3, 978).box(0.8, 0.6, 12 if i % 5 == 0 else 7, "black", floor=True)
    # drives at the sides, behind the lower panels
    k.at(950, 270, 300).tube([(62, -76), (68, -70), (68, 60), (60, 70), (14, 71), (14, 84)], "motor", "x", 26)
    k.at(1032, 270, 300).tube([(44, -6), (44, 6)], "alu", "x", 26)
    k.at(1040, 270, 332).box(5, 60, 900, "belt2", floor=True)
    k.at(950, 270, 180).box(120, 150, 52, "zincdark", floor=True)
    k.at(120, 270, 330).tube([(74, -60), (80, -54), (80, 40), (70, 50)], "slate", "x", 26)
    k.at(120, 270, 200).box(110, 130, 60, "zincdark", floor=True)
    out.append(k.make("bits_blocks", m["sheet"]))
    return out


def supply(m, arts):
    """Box of unprinted forms on a tray, the form that climbs from it, and the guide with its rods before it."""
    k = Kit(arts)
    y0, y1, z0, z1 = lay.STACK
    k.at(lay.XM, (y0 + y1) / 2, z0 + 1).box(410, 296, 4, "zinc", floor=True)
    for s in (-1, 1):
        k.at(lay.XM + s * 204, (y0 + y1) / 2, z0 + 5).box(3, 290, 60, "zinc", floor=True)
    pile(k, y0, y1, z0 + 5, z1)
    forms(k, lay.SUPPLY, arts)
    for z in (778, 716):
        k.at((BX0 + BX1) / 2, 103, z).tube([(4, BX0 - 526), (4, BX1 - 538)], "shaft", "x", 10)
    for i in range(11):
        k.at(BX0 + 14 + i * (BX1 - BX0 - 28) / 10, 103, 572).tube([(2.5, 0), (2.5, 210)], "shaft", "z", 6)
    return [k.make("bits_supply", m["sheet"], 60)]


def web(m, arts):
    """Unprinted form from the guide up to the print line."""
    i = lay.WEB.index(lay.LINE)
    k = Kit(arts)
    forms(k, [*lay.WEB[: i + 1], lay.SPLIT], arts)
    return [k.make("bits_web", m["sheet"], 60)]


def web_up(m, arts):
    """Printed form from the print line over the upper tractors to the slot in the rear."""
    i = lay.WEB.index(lay.LINE)
    k = Kit(arts)
    forms(k, [lay.SPLIT, *lay.WEB[i + 1 :]], arts, "form")
    return [k.make("bits_webup", m["sheet"], 60)]


def ribbon(m, arts, inner):
    """A roll with its piece of the ribbon, about as wide as the form."""
    k = Kit(arts)
    y, z, r = lay.RIBBON[inner]
    h = (lay.PX1 - lay.PX0) / 2
    k.at(lay.XM, y, z).tube(
        [(7, -h - 16), (7, -h), (r, -h + 0.5), (r, h - 0.5), (7, h), (7, h + 16)], "inkribbon", "x", 22
    )
    strip(k.at(), lay.INKED[inner], lay.PX0 + 2, lay.PX1 - 2, "inkribbon", "inkribbon")
    return [k.make("bits_ribbon", m["sheet"], 60)]


def drum(m, arts):
    """Type drum, 64 rows by 136 columns, in a bright housing with a slot towards the operator."""
    y, z, r, rh = lay.DRUM
    a, b = BX0 + 3, BX1 - 3
    ob = geo.cylinder("housing", rh, a, b, "x", m["metal"], (y, z), 40)
    geo.cut(ob, [geo.cylinder("c", rh - 4, a - 5, b + 5, "x", None, (y, z), 40)])
    wedge = [(y, z)] + [
        (y + 130 * math.sin(t), z - 130 * math.cos(t)) for t in (math.radians(lay.TILT + d) for d in (-40, 0, 40))
    ]
    geo.cut(ob, [geo.prism("c", wedge, "x", lay.PX0 - 14, lay.PX1 + 14, None)])
    s0, s1, zc, q = 336 + 19, 734 - 19, z - 4, 19
    slot = [(s1 + q * math.sin(t), zc - q * math.cos(t)) for t in (math.pi * i / 8 for i in range(9))]
    slot += [(s0 - q * math.sin(t), zc + q * math.cos(t)) for t in (math.pi * i / 8 for i in range(9))]
    geo.cut(ob, [geo.prism("c", slot, "y", y - rh - 20, y - 30, None)])
    k = Kit(arts)
    mid = lay.XM
    w = 136 * 2.54
    k.at(mid, y, z).tube([(14, a - mid), (14, -w / 2 - 6), (r, -w / 2 - 5.5), (r, -w / 2)], "typesteel", "x", 32)
    k.tube([(r, -w / 2), (r, w / 2)], "typesteel", "x", 32, strip="type")
    k.tube([(r, w / 2), (r, w / 2 + 5.5), (14, w / 2 + 6), (14, b - mid)], "typesteel", "x", 32)
    for x0, x1 in ((a, a + 62), (b - 62, b)):
        k.at((x0 + x1) / 2, y, z).tube([(20, -31), (rh + 3, -30), (rh + 3, 30), (20, 31)], "alu", "x", 40)
    return [ob, k.make("bits_drum", m["sheet"])]


def hammers(m, arts):
    """Hammer bank: 136 hammers, 0.1 in apart, magnets in four staggered rows; it presses form and ribbon against the drum."""
    k = Kit(
        arts,
        (0, *lay.LINE),
        ((1, 0, 0), (0, math.cos(math.radians(lay.TILT)), RY), (0, math.sin(math.radians(lay.TILT)), RZ)),
    )
    # frame: x along the line, y along the form, z away from the drum
    long_, w = lay.BANK
    x0 = lay.XM - 68 * 2.54
    for i in range(136):
        k.at(x0 + (i + 0.5) * 2.54, 0, 1.5).box(
            1.8, 12, 16 if i % 2 else 20, "typesteel" if i % 2 else "alu", floor=True
        )
    k.at(lay.XM, 0, 16).box(380, w * 0.6, 12, "cast2", floor=True)
    for r in range(2):
        for i in range(34):
            k.at(x0 + (2 * i + r + 1) * 5.08, 14 if r else -14, 28).box(
                8.4, 18, 34, "coil" if (i + r) % 2 else "lam", floor=True
            )
    k.at(lay.XM, 0, 62).box(392, w, long_ - 62, "cast2", floor=True)
    for s in (-1, 1):
        k.at(lay.XM + s * 200, 0, 20).box(10, w - 6, long_ - 22, "alu", floor=True)
    return [k.make("bits_hammers", m["sheet"])]


def tractors(m, arts, right):
    """Lower and upper tractor of one side, each a body with a pin belt behind the form and a pressure plate before it."""
    k = Kit(arts)
    s = 1 if right else -1
    x = (lay.PX1 if right else lay.PX0) - s * 6.35
    out_ = x + s * 13
    k.at(out_, 129, 946).box(38, 30, 72, "cast2", taper=1, floor=True)
    k.at(x, 113.2, 952).box(9, 1.6, 60, "belt2", floor=True)
    k.at(x + s * 2, 105, 950).box(22, 5, 64, "alu", taper=0.6, floor=True)
    k.at(out_ + s * 14, 109, 950).box(10, 10, 64, "cast2", floor=True)
    k.at(out_ + s * 22, 134, 983).tube([(8, -4), (8, 8), (6, 10)], "shaft", "x", 12)
    (ya, za), (yb, zb) = (348.0, 1229.6), (402.0, 1247.4)  # upper pair, below the form that slopes to the rear
    tilt = math.degrees(math.atan2(zb - za, yb - ya))
    k.at(out_, (ya + yb) / 2, (za + zb) / 2 - 1.2, rx=tilt)
    k.box(38, 60, 26, "cast2", z=-30, taper=0.8, floor=True)
    k.box(9, 54, 3.4, "belt2", x=-s * 13, z=-4)
    k.box(22, 56, 4, "alu", x=-s * 11, z=6, taper=0.6, floor=True)
    k.box(9, 56, 12, "cast2", x=s * 14, z=-5)
    return [k.make("bits_tractor", m["sheet"])]


def reader(m, arts):
    """Format tape reader after figure 6: lamp, lens and photocells over a sprocket, the punched loop on its guides, on a dark plate."""
    k = Kit(arts)
    x0, x1, y0, y1, z0, z1 = lay.READER
    k.at((x0 + x1) / 2, y1 - 3, z0).box(x1 - x0, 5, z1 - z0, "panel", floor=True)
    for x, z in ((x0 + 12, z0 + 12), (x1 - 12, z0 + 12), (x0 + 12, z1 - 12), (x1 - 12, z1 - 12)):
        k.at(x, y1 - 5, z, rx=90).tube([(5, 0), (5, 34), (3.5, 35)], "alu", "z", 10)
    cx, cz = x0 + 96, z1 - 36
    k.at(cx, y1 - 5, cz, rx=90).tube([(5, 0), (5, 30), (17, 30.5), (17, 58), (6, 58.5), (6, 64)], "alu", "z", 24)
    loop = [(cx + 17.8 * math.cos(t), cz + 17.8 * math.sin(t)) for t in (math.pi * i / 8 for i in range(9))]
    low = [(cx + 13 * math.cos(t), z0 + 22 + 13 * math.sin(t)) for t in (math.pi * (1 + i / 6) for i in range(7))]
    path = [*loop, *low, loop[0]]
    total, run = lay.length(path), 0.0
    u0, v0, u1, v1 = k.rects["tape"][0]
    a, b = y1 - 62, y1 - 36.5
    k.at()
    for p, q in zip(path, path[1:], strict=False):
        f, g = run / total, (run + math.dist(p, q)) / total
        run += math.dist(p, q)
        n = k._add([(p[0], a, p[1]), (p[0], b, p[1]), (q[0], b, q[1]), (q[0], a, q[1])])
        uv = [(u0, v0 + (v1 - v0) * f), (u1, v0 + (v1 - v0) * f), (u1, v0 + (v1 - v0) * g), (u0, v0 + (v1 - v0) * g)]
        k.poly([n, n + 1, n + 2, n + 3], uv)
        k._add([k.m.inverted() @ v for v in k.v[n : n + 4]])  # a face of its own for the back
        k.poly([n + 7, n + 6, n + 5, n + 4], uv[::-1])
    k.at(cx + 48, y1 - 50, cz - 12).box(26, 40, 26, "phenolic", floor=True)
    k.at(cx + 48, y1 - 50, cz + 16).tube([(9, -18), (9, 18)], "bezel", "y", 14)
    k.at(cx - 46, y1 - 48, cz - 10).box(24, 36, 22, "alu", floor=True)
    for i in range(8):
        k.at(cx - 32.5, y1 - 63 + 3.4 * i, cz - 2).box(3, 2, 6, "gold", floor=True)
    k.at(cx - 46, y1 - 48, cz + 12).box(28, 40, 3, "zinc", floor=True)
    k.at(cx, y1 - 5, z0 + 22, rx=90).tube([(5, 0), (5, 28), (11, 28.5), (11, 58), (8, 59)], "zinc", "z", 18)
    return [k.make("bits_reader", m["sheet"])]


def power(m, arts):
    """Power supply: transformers, large capacitors, rectifiers on a heat sink."""
    k = Kit(arts)
    x0, x1, y0, y1, z0, z1 = lay.POWER
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    k.at(xm, ym, z0).box(x1 - x0, y1 - y0, 5, "zincdark", floor=True)
    k.at(xm, ym, z0 + 170).box(x1 - x0, y1 - y0, 4, "zincdark", floor=True)
    for x in (x0 + 5, x1 - 5):
        for y in (y0 + 5, y1 - 5):
            k.at(x, y, z0 + 5).box(10, 10, z1 - z0 - 6, "zincdark", floor=True)
    for i in range(4):
        k.at(x0 + 86 + 142 * i, ym, z0 + 6).box(104, 90, 112, "lam", taper=1)
        k.at(x0 + 86 + 142 * i, ym, z0 + 20).box(78, 130, 84, "coil", taper=8)
    for i in range(8):
        for j in range(2):
            k.at(x0 + 46 + 44 * i, y0 + 46 + 64 * j, z0 + 175).tube(
                [(19, 0), (19, 112), (17, 115)], "capblue" if j else "alu", "z", 14
            )
            for s in (-6, 6):
                k.at(x0 + 46 + 44 * i + s, y0 + 46 + 64 * j, z0 + 290).tube([(2.5, 0), (2.5, 6)], "brass", "z", 6)
    for i in range(15):
        k.at(x1 - 206 + 13 * i, ym, z0 + 175).box(3, 150, 74, "alu")
    k.at(x1 - 115, ym, z0 + 175).box(196, 154, 12, "alu")
    return [k.make("bits_power", m["sheet"])]


def cards(m, arts):
    """Card chassis: two rows of plug-in modules of the kind Control Data used, parts standing between two small boards."""
    k = Kit(arts)
    x0, x1, y0, y1, z0, z1 = lay.CARDS
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    half = (z1 - z0) / 2
    for x in (x0 + 5, x1 - 5):
        k.at(x, ym, z0).box(10, y1 - y0, z1 - z0, "chassis", floor=True)
    for z in (z0, z0 + half - 4, z1 - 8):
        for y in (y0 + 24, y1 - 24):
            k.at(xm, y, z).box(x1 - x0 - 20, 34, 8, "chassis", floor=True)
    k.at(xm, y1 - 4, z0 + 8).box(x1 - x0 - 20, 4, z1 - z0 - 16, "phenolic", floor=True)
    n = 34
    pitch = (x1 - x0 - 44) / n
    for r in range(2):
        z = z0 + r * half + (8 if r == 0 else 4)
        h = half - 16
        for i in range(n):
            if (i * 7 + r * 5) % 19 == 0:
                continue  # an empty place
            x = x0 + 22 + (i + 0.5) * pitch
            for s in (-1, 1):
                k.at(x + s * 5.2, y0 + 72, z).box(1.4, 128, h, "card", floor=True)
            k.at(x, y0 + 5, z + 2).box(13, 6, h - 4, "bezel", taper=0.5)
            for j in range(5):
                k.at(x, y0 + 22, z + 14 + j * (h - 24) / 4).tube(
                    [(2.4, -4.4), (2.4, 4.4)], ("pellet", "pellet2", "resistor")[(i + j) % 3], "x", 6
                )
    for i in range(16):  # wiring behind the sockets
        a = x0 + 40 + 34 * i
        k.at().wire(
            [(a, y1 - 1, z0 + 30), (a + 14 * (-1) ** i, y1 + 8, z0 + half), (a - 8, y1 - 1, z1 - 30)],
            1.8,
            "yellowwire",
            4,
        )
    return [k.make("bits_cards", m["sheet"])]


def heap(m, arts):
    """Printed forms on the stacker, under the sheet that comes last."""
    k = Kit(arts)
    pile(k, *lay.PILE)
    k.at((lay.PX0 + lay.PX1) / 2, 840, lay.STACKER[3] - 0.3).box(396, 300, 3, "zincdark")
    return [k.make("bits_heap", m["sheet"], 60)]


def lining(m):
    """Stand-ins for what only the open machine shows; dropped there."""
    return [
        span("fill_back", BX0, BX1, 436, 440, 90, 1160, m["black"], 0),
        span("fill_floor", 40, 1040, 70, 640, 88, 91, m["black"], 0),
    ]
