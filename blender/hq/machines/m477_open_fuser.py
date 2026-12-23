"""Fuser of the M477fdw, duplex model RM2-6418: open paper trough on top, sheet over the heater in front, gears at the right.

Shape and order of the parts: four colour photos of the spare part and HP's grey ones; the fit into the printer comes
from HP's cross-section. The rollers inside cannot be seen and are left out. Sources: m477.sources.md, "Inside".
"""

import math

import geo
from machines.ibm5160_boards import Kit
from machines.m477_open_boards import ob, path
from machines.m477_open_units import bar, gear

L, B = -148.0, 92.0  # ends of the body; the gear side reaches out to x 138


def coil(k, a, b, r, turns, wire=0.6, col="bright", per=8):
    """Coil spring from a to b along z."""
    n = turns * per
    pts = [
        (a[0] + r * math.cos(math.tau * i / per), a[1] + r * math.sin(math.tau * i / per), a[2] + (b[2] - a[2]) * i / n)
        for i in range(n + 1)
    ]
    k.wire(pts, wire, col, 4)


def sheets(m):
    """Folded steel: front sheet, end plates, rail and foot at the gear side, rear plate, band over the rear guide."""
    st = m["steel"]
    front = [(122, 210), (123.2, 210), (127.4, 256), (147.6, 276.6), (146.8, 277.6), (126.3, 256.6)]
    face = geo.prism("fuserface", front, "x", L + 1.6, B - 1.6, st)
    geo.cut(face, [geo.box("c", (w, 6, 30), (x, 138, 252), None, 0) for x, w in ((-106, 38), (-28, 40), (52, 46))])
    out = [face]
    plate = [
        (120.6, 184),
        (124, 178),
        (204, 178),
        (206, 192),
        (206, 284),
        (200, 288),
        (150, 287),
        (126, 263),
        (120.6, 244),
    ]
    for x0, x1 in ((L, L + 1.4), (B - 1.4, B)):
        p = geo.prism("fuserside", plate, "x", x0, x1, st)
        holes = (
            ((134, 250), 3),
            ((132, 230), 2),
            ((146, 268), 4),
            ((192, 194), 3),
            ((198, 278), 2.4),
            ((132, 192), 2.4),
        )
        tools = [geo.cylinder("c", r, x0 - 1, x1 + 1, "x", None, q, 12) for q, r in holes]
        geo.cut(p, [*tools, geo.box("c", (6, 5, 16), (x0, 196, 236), None, 0)])
        out.append(p)
    out.append(geo.box("fuserflange", (13, 1.2, 62), (L - 6.5, 121.2, 184), st, 0.3, 1))
    out.append(geo.box("fuserflange", (14, 1.2, 70), (B + 7, 121.2, 180), st, 0.3, 1))
    rail = geo.box("fuserrail", (17, 84, 1.4), (B + 8.5, 163, 284), st, 0.4, 1)
    geo.cut(
        rail, [geo.cylinder("c", r, 280, 290, "z", None, q, 12) for q, r in (((B + 9, 126), 2.2), ((B + 9, 200), 2.2))]
    )
    out += [rail, geo.box("fuserrail", (6, 52, 1.0), (B + 9, 163, 285.2), st, 0.5, 2)]
    out.append(geo.box("fuserrail", (1.2, 84, 9), (B + 16.4, 163, 275.4), st, 0.3, 1))
    foot = geo.box("fuserfoot", (45, 72, 1.2), (B + 22.5, 160, 178), st, 0.3, 1)
    cuts = [
        geo.box("c", (w, d, 6), (B + x, y, 175), None, 0)
        for x, y, w, d in ((21, 166, 15, 38), (20, 136, 13, 14), (37, 158, 6, 16))
    ]
    cuts += [
        geo.cylinder("c", r, 170, 185, "z", None, (B + x, y), 12)
        for x, y, r in ((38, 130, 3), (38, 190, 3), (9, 190, 2.2))
    ]
    geo.cut(foot, cuts)
    out += [foot, geo.box("fuserfoot", (1.2, 72, 7), (B + 44.4, 160, 178), st, 0.3, 1)]
    back = geo.box("fuserback", (45, 1.2, 106), (B + 22.5, 206.2, 180), st, 0.3, 1)
    cuts = [geo.box("c", (17, 6, 30), (B + 8, 206, 175), None, 0)]
    cuts += [
        geo.box("c", (w, 6, h), (B + x, 206, z), None, 0)
        for x, z, w, h in ((30, 262, 7, 9), (12, 238, 5, 12), (34, 226, 10, 4), (24, 192, 8, 6))
    ]
    cuts += [
        geo.cylinder("c", r, 200, 212, "y", None, (B + x, z), 12)
        for x, z, r in ((38, 248, 2.4), (10, 274, 2.4), (16, 216, 4), (38, 208, 2.4))
    ]
    geo.cut(back, cuts)
    band = geo.box("fuserband", (B - L, 1.6, 11), ((L + B) / 2, 206.6, 258), st, 0.4, 1)
    geo.cut(band, [geo.cylinder("c", 2.4, 200, 212, "y", None, (x, 263.5), 12) for x in (-120, -64, -8, 40)])
    # solenoid that switches the way of the paper: steel frame at the rear right corner
    x = B - 14
    out += [geo.box("solenoid", (21, 17, 1.4), (x, 199, z), st, 0.2, 1) for z in (262, 284.6)]
    out.append(geo.box("solenoid", (1.4, 17, 22), (x - 9.8, 199, 263), st, 0.2, 1))
    return [*out, back, band]


def trough(k):
    """Open black trough: front wall, floor, raised flap at the rear, shaft with rubber rollers, three bright springs."""
    k.at()
    bar(k, [(147.6, 260), (150.4, 260), (152, 286.5), (149.6, 286.5)], L + 1.4, B - 1.4, "black")
    bar(k, [(150, 260), (184, 260), (184, 262), (150, 262)], L + 1.4, B - 1.4, "black")
    bar(k, [(183.4, 260), (186.2, 260), (197.4, 288), (194.8, 288)], L + 1.4, B - 26, "softblack")
    for i in range(16):  # ribs of the floor and of the flap
        x = L + 12 + i * 14.6
        bar(k, [(152, 262), (183, 262), (180, 265), (156, 267)], x - 0.7, x + 0.7, "black")
        if x < B - 28:
            bar(k, [(184.2, 262), (186, 262), (194.6, 285), (193.2, 285)], x + 5, x + 6.4, "black")
    k.at(0, 170, 273).tube([(2.5, L + 1), (2.5, B - 1)], "darkgrey", "x", 10)
    for x in (-124, -112, -66, -54, -4, 8, 54, 66):
        k.at(x, 170, 273).tube([(5.4, -4), (6, -3.4), (6, 3.4), (5.4, 4)], "rubber", "x", 18)
    for x in (-90, -30, 32):
        k.at(x, 170, 273).tube([(4.4, -5), (4.4, 5)], "black", "x", 12)
    for x, w in ((-104, 20), (-36, 18), (36, 28)):  # bright springs in their holders at the foot of the flap
        k.at(x, 183, 268).box(w + 4, 1.2, 9, "bright", 0, 3.4, 0)
        prof = [(3.0 if i % 2 else 2.2, -w / 2 + w * i / 20) for i in range(21)]
        k.at(x, 182.4, 272).tube(prof, "bright", "x", 10)
        for s in (-1, 1):
            k.at(x + s * (w / 2 + 1), 183, 267).box(1.2, 7, 10, "bright")
    k.at()


def gears(k):
    """Right end: two white gears one above the other, the wide cream one, long spring, holder, blue plug."""
    x = B + 11
    for y, z, r in ((176, 251, 20), (184, 213, 19.4)):
        gear(k, (y, z), r, x, x + 9, "frost", 34)
        for i in range(6):  # spokes in the web
            a = math.tau * i / 6 + 0.3
            k.at(0, y, z, 0, 0, math.degrees(a)).box(1.4, 1.6, r * 0.42, "white", x + 8.4, 0, r * 0.28)
        k.at(0, y, z).tube([(3.4, x - 10), (3.4, x + 11), (2.8, x + 12)], "bright", "x", 14)
    gear(k, (144, 199), 16.5, x + 3, x + 19, "cream", 26)
    k.at(0, 144, 199).tube([(17.4, x + 10), (17.4, x + 11.6)], "cream", "x", 30)
    k.at(0, 144, 199).tube([(3.2, x - 10), (3.2, x + 21), (2.6, x + 22)], "bright", "x", 14)
    gear(k, (196, 272), 8, x + 4, x + 12, "cream", 16)
    k.at()
    coil(k, (B + 30, 199, 206), (B + 30, 199, 262), 3.6, 17)
    k.at(B + 30, 199, 262).box(8, 7, 14, "black", taper=0.5)
    k.at(B + 30, 199, 198).box(7, 6, 7, "black", taper=0.4)
    k.at(B + 15, 138, 222).box(26, 26, 20, "black", taper=0.5)
    k.box(22, 20, 9, "cream", 0, 0, 20, taper=0.5)
    k.box(10, 11, 8, "darkgrey", 2, 0, 29, taper=0.4)
    k.at(B + 13, 132, 180).box(22, 16, 10, "black", taper=0.4)
    k.at()
    for i, c in enumerate(("wwhite", "wwhite", "wblue", "wblue")):
        o = i * 2.2
        k.wire(
            path(
                [
                    (B + 20 + o, 126, 230),
                    (B + 26 + o, 124.4, 218),
                    (B + 30 + o * 0.8, 125, 200),
                    (B + 30 + o, 128, 191),
                ],
                3,
            ),
            1.0,
            c,
            6,
        )
    k.at(B + 34, 129, 179.4).box(13, 11, 12, "sky", taper=0.3)
    for i in range(3):
        k.box(2.2, 0.3, 3.4, "black", -4 + i * 4, -5.5, 6)


def left_end(k):
    """Sensor holder, and the bundle of thin wires that runs down into its black clip."""
    x = L - 7
    k.at(x + 1, 186, 262).box(11, 18, 18, "black", taper=0.6)
    k.at(x + 1, 178, 280).box(8, 7, 7, "black", taper=0.4)
    k.at()
    cols = ("wwhite", "wpurple", "wwhite", "wyellow", "wgreen", "wpink", "wpurple", "wwhite", "wyellow", "wpink")
    for i, c in enumerate(cols):
        a, b = (i % 5 - 2) * 1.5, (i // 5) * 1.5
        k.wire(
            path(
                [
                    (x - b, 182 + a, 264),
                    (x - 2 - b, 176 + a, 250),
                    (x - 3 - b, 164 + a, 228),
                    (x - 2 - b, 152 + a, 206),
                    (x - b, 144 + a * 2.2, 192),
                    (x + 1 - b, 134 + a * 3, 184 + i % 3),
                ],
                3,
            ),
            0.65,
            c,
            5,
        )
    k.at(x - 1.6, 154, 203).box(9, 13, 8, "black", taper=0.5)
    k.at()


def fuser(m, arts):
    k = Kit(arts["in"])
    k.at()
    ends = (L + 1.4, B - 1.4)
    bar(k, [(124, 178), (150, 176), (154, 190), (146, 196), (146, 258), (128, 254), (125, 212)], *ends, "softblack")
    # paper entry along the lower front edge: separate teeth and a wider tongue in the middle
    bar(k, [(123.4, 204), (127, 204), (127, 209.5), (123.4, 209.5)], *ends, "black")
    for i in range(20):
        x = L + 8 + i * 11.8
        if not -44 < x < -14:
            bar(k, [(120.2, 187), (121.6, 183), (128, 181), (128, 205), (123.6, 205)], x - 0.9, x + 0.9, "black")
    bar(k, [(120.2, 184), (124, 180), (128, 180), (128, 188), (121, 187.4)], -44, -14, "black")
    for x in (-40, -29, -18):
        bar(k, [(120.4, 187), (124, 187), (124, 204), (122.6, 204)], x - 0.9, x + 0.9, "black")
    for x in (-68, 14):  # two screws in the strip with the slots
        k.at(x, 137.4, 267.6, 0, 0, 45).screw(3.4)
    trough(k)
    # curved outer guide with its ribs: the sheet turns round here for its second side
    guide = [
        (188, 184),
        (196, 186),
        (201.5, 200),
        (204, 220),
        (204, 240),
        (201, 254),
        (190, 256),
        (190, 250),
        (196, 240),
        (196, 215),
        (190, 196),
    ]
    bar(k.at(), guide, L + 4, B - 4, "softblack")
    rib = [(196, 180), (199, 180), (204.5, 198), (207, 220), (207, 242), (203, 256), (199, 256), (201, 240), (201, 215)]
    for i in range(14):
        x = L + 12 + i * 16.6
        bar(k, rib, x - 0.7, x + 0.7, "black")
    bar(k, [(196, 176), (206, 176), (206, 181), (196, 181)], *ends, "black")
    for i in range(20):  # comb at the lower edge
        k.at(L + 12 + i * 11.4, 160, 176).box(1.6, 26, 5, "black")
    for x in (-72, 14):
        k.at(x, 207, 236).box(14, 2.0, 9, "white", taper=0.4)
    k.at(B - 14, 199, 264).tube(
        [(7.4, 0), (7.4, 1.6, "black"), (6.8, 1.7, "copper"), (6.8, 18), (7.4, 18.1, "black"), (7.4, 20)],
        "black",
        "z",
        20,
    )
    gears(k)
    left_end(k)
    return [*sheets(m), ob(k, m, "fuser")]
