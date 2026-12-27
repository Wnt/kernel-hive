"""What one sees of the print unit under the open lid, the paper, and the wire basket with its pile."""

import math

import bits
import geo
from machines import acpu128_layout as lay

P0, P1 = lay.MID - lay.PAPER / 2, lay.MID + lay.PAPER / 2
U0, U1 = lay.UNIT


def smooth(pts, per=5):
    """Catmull-Rom curve through the points, for the thick leads."""
    p = [tuple(2 * a - b for a, b in zip(pts[0], pts[1], strict=True)), *pts, tuple(2 * a - b for a, b in zip(pts[-1], pts[-2], strict=True))]
    out = []
    for i in range(1, len(p) - 2):
        for s in range(per):
            t = s / per
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3) for a, b, c, d in zip(*p[i - 1 : i + 3], strict=True)))
    return [*out, pts[-1]]


def side_plates(m):
    pts = [(-262, 736), (-304, 736), (-304, 806), (-290, 812), (-290, 880), (-258, 960), (-198, 1052), (-112, 1096), (50, 1096), (92, 1040), (110, 736)]
    return [geo.prism("unit_side", pts, "x", a, b, m["grey"], 2, 2) for a, b in ((U0, U0 + 20), (U1 - 20, U1))]


def cover(m):
    """Faceted sheet over the drum and the ribbon, held by two black knobs."""
    pts = [(-272, 948), (-267, 970), (-208, 1064), (-118, 1107), (60, 1107), (60, 1104), (-117, 1104), (-205, 1061), (-264, 969), (-269, 948)]
    out = [geo.prism("unit_cover", pts, "x", U0 - 6, U1 + 6, m["grey"], 0.8, 1)]
    for x in (U0 + 24, U1 - 24):
        k = geo.cylinder("cover_knob", 9, 0, 13, "z", m["black"], (0, 0), 10, 2)
        out.append(geo.move(k, (x, -224.5, 1037), (58, 0, 0)))
    return out


DRUM = (-150, 1030, 50)
ROLL = (-196, 935, 52)
SPOOL = (-92, 1069, 13)


def rolls(m, arts):
    """Ribbon as wide as the page: the roll that shows under the cover, up between drum and paper, to a thin roll above. Only the front of the first roll is on the photo."""
    k = bits.Kit(arts["flat"])
    y, z, r = ROLL
    k.at(0, y, z)
    k.tube([(8, U0 + 21), (8, U0 + 24), (46, U0 + 24, "dull"), (46, P0 + 4), (r, P0 + 4, "ribbon"), (r, P1 - 4), (46, P1 - 4, "dull"), (46, U1 - 24), (8, U1 - 24), (8, U1 - 21)], "steel", "x", 28)
    y, z, r = SPOOL
    k.at(0, y, z).tube([(5, U0 + 21), (5, P0 + 4), (r, P0 + 4, "ribbon"), (r, P1 - 4), (5, P1 - 4), (5, U1 - 21)], "steel", "x", 14)
    k.at()
    pts = [(-144, 935), (-126, 975), (-99, 1012), (-98, 1040), (-103, 1062)]
    for a, b in zip(pts, pts[1:], strict=False):
        n = k._add([(P0 + 4, *b), (P1 - 4, *b), (P1 - 4, *a), (P0 + 4, *a)])
        k.poly([n, n + 1, n + 2, n + 3], "ribbon")
        k.poly([n + 3, n + 2, n + 1, n], "ribbon")
    return [k.make("bits_ribbon", m["flat"], 30)]


def drum(m, arts):
    """The type drum under the cover: 128 rings of characters. Place and diameter are an ESTIMATE."""
    y, z, r = DRUM
    x0 = lay.MID - 128 * 2.54 / 2
    k = bits.Kit(arts["flat"])
    k.at(0, y, z).tube([(9, U0 + 21), (9, U0 + 34), (r - 6, U0 + 36, "dull"), (r - 6, x0 - 3), (r, x0 - 2), (r, x0, "dull")], "steel", "x", 32)
    k.tube([(r, -x0 + 2 * lay.MID, "dull"), (r, -x0 + 2 * lay.MID + 2), (r - 6, -x0 + 2 * lay.MID + 3), (r - 6, U1 - 36, "dull"), (9, U1 - 34), (9, U1 - 21)], "steel", "x", 32)

    def at(u, v):
        t = -2 * math.pi * v
        return geo.Vector((lay.MID + u * 128 * 2.54, y - r * math.cos(t), z + r * math.sin(t)))

    return [k.make("bits_drum", m["flat"], 30), geo.wrap_decal("drum_face", at, m["flat"], arts["drum"][0], 1, 36)]


def hammers(m, arts):
    """The row of 128 hammers behind the paper with their magnets in two banks. ESTIMATE."""
    k = bits.Kit(arts["flat"])
    k.box(400, 60, 12, "dull", x=lay.MID, y=-44, z=988)
    k.box(430, 12, 70, "steel", x=lay.MID, y=-20, z=988)
    for i in range(64):
        x = lay.MID + (i - 31.5) * 5.08
        k.box(3.4, 36, 5, "bright", x=x, y=-70, z=1028)
        k.box(4.2, 26, 20, "tan" if i % 2 else "board", x=x, y=-42, z=1001 + 18 * (i % 2))
    for s in (-1, 1):
        k.box(12, 60, 60, "iron", x=lay.MID + s * 206, y=-44, z=988)
    k.wire([(lay.MID + 190, -16, 1000), (lay.MID + 200, 2, 1010), (lay.MID + 236, 2, 990), (lay.MID + 240, -20, 960)], 4, "lead", 6)
    return [k.make("bits_hammers", m["flat"], 30)]


def bar(m, arts):
    """Bright bar with two knurled sleeves over the paper."""
    k = bits.Kit(arts["flat"])
    y, z, r = lay.BAR
    k.at(0, y, z)
    k.tube([(9, U0 + 20.5), (26, U0 + 21, "dull"), (26, U0 + 25), (r, U0 + 25), (r, U1 - 25), (26, U1 - 25, "dull"), (26, U1 - 21), (9, U1 - 20.5)], "bright", "x", 28)
    for x in (P0 - 6, P1 - 104):
        k.tube([(r, x), (r + 1.6, x + 1, "steel"), (r + 1.6, x + 109), (r, x + 110)], "steel", "x", 28)
    return [k.make("bits_bar", m["flat"], 30)]


def feed(m, arts):
    """Shafts and blocks of the two tractors, the arms on the deck, the feet of the unit."""
    k = bits.Kit(arts["flat"])
    k.at(0, -258, 786).tube([(15, U0 + 21), (15, U1 - 21)], "steel", "x", 20)
    k.at(0, -288, 766).tube([(6, U0 + 21), (6, U1 - 21)], "bright", "x", 12)
    k.at()
    for x in (P0 + 8, P1 - 8):  # the blocks that carry the pins
        k.at(x, -282, 776, 0, 0, 0).box(34, 60, 12, "iron", z=-10)
        k.at()
    for s, x in ((-1, U0 + 50), (1, U1 - 44)):  # sprung arms beside the paper
        k.at(x, -316, lay.DECK)
        k.box(54, 40, 2, "dull")
        k.box(4, 26, 34, "steel", x=-s * 14)
        k.wire([(-s * 10, -4, 30), (s * 6, -14, 25), (s * 10, -8, 12), (s * 20, 0, 6)], 2.4, "bright", 6)
        k.wire([(-s * 18, -6, 33), (-s * 18, -8, 4)], 3, "dull", 8)
        k.at(x + 20 * s, -306, lay.DECK + 2).screw(4)
    k.at()
    for x in (U0 - 26, U1 + 24):  # the unit stands on bolted feet
        k.box(46, 120, 26, "paint", x=x, y=-240, z=lay.DECK)
        k.at(x, -262, lay.DECK + 26).tube([(17, 0), (17, 3), (15, 4)], "tan", "z", 18)
        k.at(x, -262, lay.DECK + 30).tube([(9, 0), (9, 8)], "bright", "z", 6)
        k.at()
    return [k.make("bits_feed", m["flat"], 30)]


def flaps(m):
    """Steel flap that holds the paper on the pins of a tractor: one at each edge, hinged on its outer side."""
    out = []
    a, b = (-262, 797), (-310, 768)
    t = math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))
    for x in (P0 + 8, P1 - 8):
        ob = geo.box("tractor_flap", (48, 50, 1.6), (0, 0, 0), m["steel"], 0.7, 1)
        geo.cut(ob, [geo.cylinder("c", 5, -5, 8, "z", None, (0, 10), 12)], m["dark"])
        out.append(geo.move(ob, (x, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 3.2), (t, 0, 0)))
    return out


def web():
    """The paper inside the machine, (y, z): up from the lower cabinet, over the hammers, down behind the drum, out between the rolls, over the tractors to the
    edge of the deck. From the bar on it is on the photo, the rest is an ESTIMATE."""
    up = [(8, 742), (8, 1070), (0, 1086), (-16, 1092), (-52, 1092), (-68, 1086), (-76, 1068), (-94, 1040), (-95, 1010), (-120, 958), (-133, 900), (-150, 877), (-190, 866), (-222, 858)]
    return [*up, (-238, 846), (-243, 832), (-246, 816), (-260, 800), (-285, 783), (-315, 763), (-336, 750), lay.SLOT]


def drape():
    """And outside: over the edge and down in front of the door to the pile."""
    y, z = lay.SLOT
    out = [(y, z), (y - 7, z - 5), (y - 11, z - 13), (y - 13, z - 24)]
    n = 22
    for i in range(1, n + 1):
        t = i / n
        bow = 26 * math.sin(math.pi * t) ** 1.2
        out.append((y - 13 - bow - 6 * t, z - 24 - (z - 24 - lay.STACK[0][1] - 9) * t))
    a = out[-1]
    out += [(a[0] - 6, a[1] - 6), (a[0] - 18, a[1] - 11.5), (a[0] - 34, a[1] - 17)]
    return out


def length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:], strict=False))


def paper(m):
    """The sheet for the printout. It hangs down, so the top of a page is at the slot: that is how the listing in the photo reads."""
    pts = drape()
    total = length(pts)

    def at(u, v):
        want, k = (0.5 - v) * total, 0
        while k < len(pts) - 2 and want > math.dist(pts[k], pts[k + 1]):
            want -= math.dist(pts[k], pts[k + 1])
            k += 1
        t = min(1, max(0, want / math.dist(pts[k], pts[k + 1])))
        return geo.Vector((lay.MID + u * lay.PAPER, *(p + (q - p) * t for p, q in zip(pts[k], pts[k + 1], strict=True))))

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, 44)


def inner_paper(m, arts):
    k = bits.Kit(arts["flat"])
    for a, b in zip(web(), web()[1:], strict=False):
        n = k._add([(P0, *b), (P1, *b), (P1, *a), (P0, *a)])
        k.poly([n, n + 1, n + 2, n + 3], "sheet")
        k.poly([n + 3, n + 2, n + 1, n], "sheet")
    return [k.make("web", m["sheet"], 60)]


def left_drive(m, arts):
    """Belt, pulleys and the toothed wheel with its pick-up at the left of the unit."""
    k = bits.Kit(arts["flat"])
    x = U0 - 22
    k.at(0, -150, 1048).tube([(10, x - 24), (44, x - 24), (44, x - 20, "iron"), (41, x - 20), (41, x - 6), (44, x - 6, "steel"), (44, x - 2), (24, x - 2, "steel"), (24, U0)], "steel", "x", 28)
    k.at(0, -238, 846).tube([(8, x - 26), (20, x - 22), (20, x - 4), (8, x - 4), (8, U0)], "iron", "x", 20)
    k.at()
    for (ya, za, yb, zb) in ((-191, 1057, -257, 852), (-109, 1036, -220, 838)):
        q = [(x - 19, ya, za), (x - 7, ya, za), (x - 7, yb, zb), (x - 19, yb, zb)]
        n = k._add(q)
        k.poly([n, n + 1, n + 2, n + 3], "rubber")
        k.poly([n + 3, n + 2, n + 1, n], "rubber")
        e = k._add([(x - 19, ya, za), (x - 19, ya + 4, za - 2), (x - 19, yb + 4, zb - 2), (x - 19, yb, zb)])
        k.poly([e, e + 1, e + 2, e + 3], "rubber")
    n = 48
    k.at(0, -196, 935)
    k.tube([(20, U0 - 14), (58, U0 - 14), (58, U0 - 5), (64, U0 - 5, "steel"), (64, U0 - 1)], "dull", "x", 36)
    k.at()
    for i in range(n):
        t = 2 * math.pi * i / n
        k.at(U0 - 9.5, -196, 935, 0, 0, math.degrees(t)).box(8, 3.6, 6, "steel", z=57)
    k.at(U0 - 10, -248, 958).box(18, 24, 9, "bright")
    k.at(U0 - 10, -232, 1010).box(18, 20, 9, "bright")
    k.box(10, 10, 12, "orange", z=-12)
    k.at()
    k.wire(smooth([(U0 - 10, -250, 966), (U0 - 14, -262, 986), (U0 - 8, -250, 1004), (U0 - 10, -236, 1012)], 3), 2, "lead", 6)
    k.wire([(U0 - 6, -240, 1022), (U0 - 4, -210, 1046), (U0 - 4, -150, 1080), (U0 - 4, -60, 1084)], 2, "red", 5)
    for y, z in ((-214, 1000), (-214, 868), (-150, 1000), (-150, 868)):
        k.at(U0 - 1, y, z, 0, -90).screw(4, 0, 3)
    return [k.make("bits_drive", m["flat"], 30)]


def right_wiring(m, arts):
    """Power parts between the unit and the right box: green wire-wound resistors, brass cans, thick pale leads."""
    k = bits.Kit(arts["flat"])
    a = lay.RIGHT[0]
    k.box(4, 250, 330, "dull", x=a + 90, y=-60, z=760)
    for i in range(6):
        for j in range(3):
            y, z = -160 + 62 * j, 1096 - 30 * i + (8 if j % 2 else 0)
            k.at(a + 44, y, z).tube([(3, -58), (5, -52, "steel"), (11, -50), (11, -10, "dull"), (11.4, -9), (11.4, -3, "resist"), (11, -2), (11, 34)], "resist", "x", 12)
            k.wire([(-52, 0, 6), (-60, -4, 18), (-52, 0, 24)], 1.2, "lead", 4)
    k.at()
    k.box(62, 70, 34, "dull", x=a + 40, y=-168, z=884)
    for z in (838, 790):
        k.box(78, 90, 26, "goldrod", x=a + 40, y=-172, z=z)
        k.at(a + 8, -190, z + 13).tube([(7, -14), (7, 0)], "bright", "x", 10)
        k.at()
        k.wire(smooth([(a + 2, -200, z + 12), (a - 14, -226, z + 2), (a + 6, -240, z - 14), (a + 40, -214, z - 26)]), 6, "blue", 8)
    k.wire(smooth([(U1 + 2, -190, 960), (U1 + 34, -214, 948), (U1 + 44, -222, 910), (U1 + 20, -214, 884), (U1 + 2, -190, 890)]), 7, "lead", 8)
    k.wire(smooth([(U1 + 4, -180, 868), (U1 + 40, -204, 852), (U1 + 46, -214, 806), (U1 + 30, -232, 772), (U1 + 58, -196, 764), (U1 + 58, -120, 780)]), 7, "lead", 8)
    k.at(0, -190, 846).tube([(20, U1), (24, U1 + 4), (24, U1 + 34), (18, U1 + 38)], "rubber", "x", 20)
    return [k.make("bits_power", m["flat"], 30)]


def basket(m, arts):
    """The gold wire basket on the door and the pile of listings in it."""
    out = []
    (y0, z0), (y1, z1) = lay.STACK
    d = 30  # the pile
    a, b = P0 - 22, P1 + 22
    wires = [[(x, lay.FRONT - 6, 706), (x, lay.FRONT - 10, 660), (x, lay.FRONT - 10, 440), (x, y0 - 4, z0 - d - 8), (x, y1 - 14, z1 - d - 10)] for x in (a, b)]
    out += [geo.tube("basket_side", p, 5.5, m["goldrod"], 8, 4) for p in wires]
    yf, zf = y1 - 14, z1 - d - 10
    out.append(geo.pipe("basket_rail", [(a, zf + 26), (a, zf + 78), (a + 150, zf + 118), (b - 150, zf + 118), (b, zf + 78), (b, zf + 26)], 6, yf, m["goldrod"], 8))
    k = bits.Kit(arts["flat"])
    k.at(0, yf, zf).tube([(5.5, a), (5.5, b)], "steel", "x", 10)
    k.at(0, y0 + 6, z0 - d - 6).tube([(4, a), (4, b)], "steel", "x", 10)
    for x in (a, b):
        k.at(x, yf, zf - 12).tube([(8.5, 0), (8.5, 50)], "bright", "z", 14)
        k.at(x, lay.FRONT - 3, 700).box(20, 10, 22, "bright")
    k.at()
    for i in range(1, 5):
        x = a + (b - a) * i / 5
        k.wire([(x, y0 + 6, z0 - d - 6), (x, yf, zf)], 3, "steel", 6)
    out.append(k.make("bits_basket", m["flat"], 40))
    t = math.degrees(math.atan2(z0 - z1, y0 - y1))
    n = math.hypot(y0 - y1, z0 - z1)
    pile = bits.Kit(arts["flat"], arts)
    for i, (dx, dy) in enumerate(((0, 0), (3, -3), (-2, 2), (2, 1))):
        pile.at(lay.MID + dx, (y0 + y1) / 2 + dy, (z0 + z1) / 2 - d + 7.4 * i, 0, 0, t).box(lay.PAPER, n - 6, 7.2, "edge" if i % 2 else "sheet", floor=True)
    pile.at(lay.MID + 2, (y0 + y1) / 2, (z0 + z1) / 2, 0, 0, t).label("listing", lay.PAPER, n - 8, z=0.6)
    out.append(pile.make("bits_pile", m["sheet"]))
    return out
