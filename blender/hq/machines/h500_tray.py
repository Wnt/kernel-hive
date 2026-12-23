"""The H500's own sheet-metal inside, seen when it is open: motherboard tray, hollow cable bar, drive sleds, glass-side rail.

Places on the tray are pixels of valk-lasi-irti-tyhja (glass side, straight on), scaled on the opening behind the processor, whose
size and place come from the squared-up photo: T_(px, py) gives the case frame's y and z on the tray.
"""

import math

import geo
from machines.h500_case import B, F, SHROUD, TOP, W, flat, frame, lathe, picture, rect, ring, tint

X0, X1 = 79.5, 80.9  # faces of the tray towards the glass and towards the right door
LEFT = (-1, 0, 0)


def T_(px, py):
    return 146 - (px - 804) * 0.4704, 392 - (py - 190) * 0.49


def _box(a, b, r=0.01, seg=3):
    (y0, z0), (y1, z1) = T_(*a), T_(*b)
    return rect(y0, z0, y1, z1, r, seg)


def _inset(pts, d):
    cy, cz = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
    return [(y - math.copysign(d, y - cy), z - math.copysign(d, z - cz)) for y, z in pts]


def tray(m, arts):
    k = m["black"]
    y0, y1, z0, z1 = F + 32, B - 8, SHROUD + 1.5, TOP - 14
    plate = geo.box("tray", (X1 - X0, y1 - y0, z1 - z0), ((X0 + X1) / 2, (y0 + y1) / 2, z0), k, 0)
    cuts = [
        rect(208 - 205, 268, 208 - 62, 392, 5, 3),
        rect(-100, 132, -65, 348, 1, 2),
    ]  # processor; behind the cable bar
    # openings for cables in the strip in front of the bar
    for px, py, w, h in (
        (1371, 255, 7, 15),
        (1395, 355, 10, 24),
        (1366, 453, 7, 16),
        (1390, 552, 10, 24),
        (1362, 648, 7, 16),
        (1402, 650, 6, 14),
    ):
        y, z = T_(px, py)
        cuts.append(rect(y - w / 2, z - h / 2, y + w / 2, z + h / 2, 1.2, 2))
    geo.cut(plate, [geo.prism("c", c, "x", 60, 100, k) for c in cuts])
    out = [plate]
    # pressed in from the right: the wide field with an upright plate on it, and the narrow one beside the opening
    field, upright, slot = (
        _box((797, 481), (1146, 645), 3, 3),
        _box((1022, 530), (1051, 600), 2.5, 3),
        _box((1128, 187), (1149, 448), 2, 3),
    )
    for name, pts, a, d in (("field", field, 0, 1.3), ("upright", upright, 1.3, 1.6)):
        lo, hi = geo.yz(pts, X0 - a + 0.05), geo.yz(_inset(pts, d * 0.9), X0 - a - d)
        out.append(geo.loft(name, [lo, hi], k, False, True))
        lo, hi = geo.yz(pts, X1 + a - 0.05), geo.yz(_inset(pts, d * 0.9), X1 + a + d * 0.6)
        out.append(geo.loft(name, [lo, hi], k, False, True))
    for x, s in ((X0, -1), (X1, 1)):
        loops = [(0, -0.05), (0.7, 1.3), (1.6, 1.3), (2.6, 0.1)]
        out.append(geo.loft("press", [geo.yz(_inset(slot, d), x + s * h) for d, h in loops], k, False, True))
    # edge of the opening turned over
    hole = rect(3, 268, 146, 392, 5, 3)
    out.append(frame("lip", _inset(hole, -2.4), hole, "x", X0, X0 - 1.2, k, 0.6))
    f = X0 - 1.3 - 0.06
    for px, py, tone in ((805, 500, "light"), (826, 510, "light"), (944, 501, "light"), (998, 502, "light"), (1020, 512, "mid"), (1138, 503, "light"),
                         (805, 617, "void"), (826, 607, "gold"), (944, 618, "gold"), (997, 619, "gold"), (1019, 608, "gold"), (1136, 617, "gold")):  # fmt: skip
        y, z = T_(px, py)
        out.append(tint(flat("tdot", ring(1.7, 8, y, z), "x", f, k, LEFT), m, arts, tone))
        out.append(tint(flat("tdot", ring(1.7, 8, y, z), "x", X1 + 0.86, k, (1, 0, 0)), m, arts, "mid"))
    for py in (546, 581):
        y, z = T_(1036, py)
        out.append(
            tint(flat("tdot", ring(1.5, 8, y, z), "x", X0 - 3.0, k, LEFT), m, arts, "light" if py < 560 else "copper")
        )
        out.append(tint(flat("tdot", ring(1.5, 8, y, z), "x", X1 + 2.35, k, (1, 0, 0)), m, arts, "light"))
    # round dimples with a socket screw, and the small standoffs of the board
    for px, py in (
        (1189, 382),
        (1217, 420),
        (1187, 485),
        (1187, 571),
        (1165, 607),
        (1208, 607),
        (781, 215),
        (781, 400),
        (912, 175),
        (1075, 176),
    ):
        y, z = T_(px, py)
        out.append(
            lathe("dimple", [(4.9, X0 + 0.1), (4.3, X0 - 0.9), (2.9, X0 - 0.9), (2.4, X0 - 2.2)], "x", k, (y, z), 14)
        )
        out.append(tint(flat("tdot", ring(1.3, 8, y, z), "x", X0 - 2.26, k, LEFT), m, arts, "void"))
    for px, py in (
        (798, 178),
        (1035, 179),
        (1168, 180),
        (756, 462),
        (1036, 464),
        (1102, 464),
        (1165, 464),
        (756, 684),
        (1034, 687),
        (1161, 687),
    ):
        y, z = T_(px, py)
        out.append(lathe("stand", [(2.4, X0 + 0.1), (2.4, X0 - 2.6), (1.9, X0 - 3)], "x", k, (y, z), 8))
        out.append(tint(flat("tdot", ring(1.2, 8, y, z), "x", X0 - 3.06, k, LEFT), m, arts, "mid"))
    y, z = T_(777, 585)  # two upright slits near the rear
    for d in (-1.6, 1.6):
        out += [
            tint(
                flat("tdot", rect(y + d - 0.8, z - 8, y + d + 0.8, z + 8, 0.7, 2), "x", x, k, (s, 0, 0)),
                m,
                arts,
                "light",
            )
            for x, s in ((X0 - 0.06, -1), (X1 + 0.06, 1))
        ]
    return out


BAR = (-113.0, -62.0, 52.0, 70.6)  # rear to front, depth of the upper and of the lower part


def bar(m, arts):
    """The white cable bar: a folded sheet, open at the back. The upper part with its long slot stands out from the tray; below a
    slanting step the bar lies close to it, and a foot runs over the shroud to the glass (valk-johtopalkki)."""
    w = m["white"]
    ya, yb, hi, lo = BAR
    yc, s, z0 = (ya + yb) / 2, 1.4, SHROUD + 0.2
    prof = [(79.2, 434), (hi, 434), (hi, 294), (lo, 274), (lo, z0 + 3.2), (-W + 9, z0 + 3.2), (-W + 9, z0), (79.2, z0)]
    ob = geo.prism("bar", prof, "y", ya, yb, w, 0.9, 2)
    back = [(120, 434 - s), (hi + s, 434 - s), (hi + s, 294.4), (lo + s, 274.4), (lo + s, z0 + 3.2), (120, z0 + 3.2)]
    geo.cut(ob, [geo.prism("c", back, "y", ya + s, yb - s, w)])
    geo.cut(ob, [geo.prism("c", rect(yc - 1.6, 303, yc + 1.6, 428, 1.5, 2), "x", hi - 9, hi + 9, w)])
    # the slot's whole length has the tray's black behind it
    dark = tint(flat("barslot", rect(yc - 6, 300, yc + 6, 431), "x", hi + s + 0.4, m["black"], LEFT), m, arts, "void")
    return [ob, dark, picture(m, arts, "emboss", 78.6, 21.6, (lo - 0.06, yc, 192), (0, 0, 1), (0, 1, 0), "decal")]


def front_frame(m):
    """Steel frame the radiator hangs on: two large openings through which the white front is seen, and long slots for its screws."""
    y0, y1 = F + 27.6, F + 28.8
    ob = geo.box("cfront", (175, y1 - y0, 408 - SHROUD), (-9.5, (y0 + y1) / 2, SHROUD), m["black"], 0)
    geo.cut(
        ob, [geo.prism("c", rect(-66, a, 54, b, 9, 3), "y", y0 - 5, y1 + 5, None) for a, b in ((138, 258), (272, 396))]
    )
    for x in (-78, 66):
        cuts = [rect(x - 1.8, z, x + 1.8, z + 34, 1.7, 2) for z in (146, 200, 282, 340)]
        geo.cut(ob, [geo.prism("c", c, "y", y0 - 5, y1 + 5, None) for c in cuts])
    return ob


def sleds(m, arts):
    """Two raised carriers for flat drives on the shroud's roof: punched floor, a wall along each side, the maker's mark on the lip."""
    k, out = m["black"], []
    z = SHROUD - 0.2
    for y in (112, 22):
        x0, x1, h = -72, 40, 39.0
        o, i = rect(x0, y - h, x1, y + h, 1.5, 2), rect(x0 + 1.2, y - h + 1.2, x1 - 1.2, y + h - 1.2, 1, 2)
        out.append(
            tint(
                geo.loft("sled", [geo.xy(o, z), geo.xy(o, z + 2.4), geo.xy(i, z + 3.4)], k, False, True),
                m,
                arts,
                "black",
            )
        )
        for j in (0, 1):
            out.append(picture(m, arts, "shroud", 47, 56, (x0 + 14 + 23.5 + 47 * j, y, z + 3.46), (1, 0, 0), (0, 1, 0)))
        for s in (-1, 1):
            out.append(
                tint(
                    geo.box("sledw", (x1 - x0 - 6, 2.2, 8.6), ((x0 + x1) / 2, y + s * (h - 1.2), z), k, 0.4, 1),
                    m,
                    arts,
                    "black",
                )
            )
        out.append(picture(m, arts, "emboss", 26, 7.1, (x0 + 7.5, y, z + 3.5), (0, -1, 0), (1, 0, 0), "decal"))
    return out


# shares of the rail's length from the rear, radius and look of what is on it
ON_RAIL = [(0.018, 3.0, "head"), (0.117, 2.0, "pale"), (0.142, 1.9, "void"), (0.168, 4.4, "stud"), (0.193, 1.9, "void"), (0.452, 2.0, "pale"),
           (0.788, 2.0, "pale"), (0.811, 1.9, "void"), (0.834, 4.4, "stud"), (0.858, 1.9, "void"), (0.914, 3.2, "head"), (0.95, 3.4, "head"),
           (0.985, 2.4, "pale")]  # fmt: skip


def rail(m, arts):
    """White rail above the glass that its studs clip into."""
    x, k = -W + 5.0, m["black"]
    out = [geo.box("rail", (1.2, B - F - 6, 19), (x + 0.6, 0, TOP - 1.2 - 19), m["white"], 0)]
    for t, r, look in ON_RAIL:
        c = (B - 3 - t * (B - F - 6), TOP - 11.5)
        if look == "head":
            out.append(
                tint(lathe("rail", [(r, x + 0.1), (r, x - 0.8), (r * 0.7, x - 1.3)], "x", k, c, 12), m, arts, "dark")
            )
            out.append(tint(flat("rail", ring(r * 0.35, 6, *c), "x", x - 1.36, k, LEFT), m, arts, "void"))
        elif look == "pale":
            out.append(
                tint(lathe("rail", [(r, x + 0.1), (r, x - 0.3), (r * 0.8, x - 0.5)], "x", k, c, 10), m, arts, "light")
            )
            out.append(tint(flat("rail", ring(r * 0.3, 6, *c), "x", x - 0.56, k, LEFT), m, arts, "grey"))
        else:
            out.append(tint(flat("rail", ring(r, 14, *c), "x", x - 0.05, k, LEFT), m, arts, "void"))
            if look == "stud":  # the spring clip in the hole
                out.append(
                    tint(
                        frame("rail", ring(r, 14, *c), ring(r - 0.8, 14, *c), "x", x, x - 0.35, k, 0.1), m, arts, "mid"
                    )
                )
                out.append(
                    tint(geo.box("rail", (0.2, r * 1.5, 1.0), (x - 0.1, c[0], c[1] - 0.5), k, 0), m, arts, "grey")
                )
    return out
