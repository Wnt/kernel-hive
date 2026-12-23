"""ThinkPad X200: sockets, switches and symbols on both sides and in the front edge.

Built looking towards +Y with the panel at y = 147.5 and then turned to the side: `left` puts a part at a place
Y along the machine's left side, `right` along its right side. All places were read off squared-up side photos.
"""

import math

import geo
import ports as std
from parts import mark

HW = 147.5


def left(obs):
    return [geo.move(o, rot=(0, 0, 90)) for o in obs]


def right(obs):
    return [geo.move(o, rot=(0, 0, -90)) for o in obs]


def _cut(x, z, w, h, depth, up=1.0):
    return geo.box("c", (w, depth + up, h), (x, HW - depth / 2 + up / 2, z - h / 2), None, 0)


def _round(x, z, r, depth):
    return geo.cylinder("c", r, HW - depth, HW + 1, "y", None, (x, z), 24)


FAN = [(78.8, 10.6), (66.2, 10.4), (53.8, 10.4), (41.0, 10.0)]  # Y of the middle and width of the four grille fields


def holes(case, palm, m):
    void = m["void"]
    cuts = [
        _round(96.5, -10.5, 5.6, 3.6),
        _cut(25.2, -10, 13.5, 6.1, 13),
        _cut(-31.5, -11.7, 14.0, 11.0, 13),
        _cut(-51.5, -12.8, 13.5, 6.1, 13),
    ]
    cuts += [_cut(y, z, w, h, 3) for y, w in FAN for z, h in ((-7.35, 5.3), (-14.8, 5.0))]
    cuts += [geo.prism("c", std.at(std.dshape(18.6, 10.0, 2.4), -2, -12.5), "y", HW - 5, HW + 1, None)]
    cuts += [_round(-2 + s * 12.5, -12.5, 3.3, 3.5) for s in (-1, 1)]
    cuts += [_cut(-2, -5.0, 19, 3.6, 1.3), _cut(-68, -5.5, 53.6, 5.4, 1.0), _cut(-70, -12.0, 14.4, 5.0, 1.2)]
    geo.cut(case, left(cuts), void)
    cuts = [
        _cut(74, -8.9, 13.5, 6.1, 13),
        _round(59.5, -8.4, 3.35, 8),
        _round(46, -8.4, 3.35, 8),
        _cut(24, -7.7, 10.6, 9.0, 3.4),
        _cut(-82, -11, 3.2, 7.2, 5),
    ]
    geo.cut(case, right(cuts), void)
    # memory-card slot and the wireless-latch plate in the slope under the front edge
    tilt = {"rot": (-40, 0, 0), "about": (0, -99.9, -7.9)}
    geo.cut(case, [geo.move(geo.box("c", (25.4, 6, 2.7), (109, -99.9, -9.2), None, 0), **tilt)], void)


def hump_cuts():
    """The third, low row of the fan grille, in the chamfer under the side."""
    return [geo.box("c", (6.0, w - 1.0, 1.7), (-HW + 3.6, y, -20.9), None, 0) for y, w in FAN]


def hump_slots(m):
    return [geo.box("fill_low", (0.5, w - 1.2, 1.5), (-HW + 6.1, y, -20.8), m["copper"], 0, 1) for y, w in FAN]


def usb(m, x, z):
    o, i = (13.3, 5.9), (12.2, 4.9)

    def lp(s, y):
        return geo.xz(geo.rrect(*s, 0.5, 2, x, z), y)

    can = geo.loft("usb", [lp(o, HW - 9), lp(o, HW - 0.15), lp(i, HW - 0.15), lp(i, HW - 9)], m["metal"], False, False)
    out = [
        can,
        geo.box("usbt", (11.4, 8.6, 1.9), (x, HW - 5.6, z + 0.35), m["socket"], 0.2, 1),
        geo.box("usbb", (12.4, 0.6, 5), (x, HW - 9.2, z - 2.5), m["dark"], 0, 1),
    ]
    for k in range(4):
        out.append(geo.box("usbc", (1.1, 7.0, 0.2), (x + (k - 1.5) * 2.4, HW - 5.4, z + 0.2), m["gold"], 0, 1))
    return out


def fringe(m, x, z, w, h, up):
    """Bright spring fingers of a jack's shield round its opening."""
    out = []
    for s in (-1, 1):
        for dz in (-0.28, 0.12):
            out.append(
                geo.box(
                    "spring", (0.7, 1.4, h * 0.2), (x + s * (w / 2 - 0.2), HW - 0.75, z + dz * h), m["spring"], 0.2, 1
                )
            )
    if up:
        out.append(geo.box("spring", (w * 0.3, 1.2, 0.5), (x, HW - 0.75, z + h / 2 - 0.1), m["spring"], 0.2, 1))
    return out


def symbol(m, arts, name, x, z, h):
    return mark(m, arts, name, h, (x, HW + 0.07, z), (-1, 0, 0), (0, 0, 1))


def left_side(m, arts):
    out = []
    # power inlet: yellow ring, bore, centre pin
    c = [(q, y) for q, y in ((5.5, HW - 0.9), (5.4, HW - 0.1), (4.9, HW + 0.05), (4.0, HW - 0.3), (3.7, HW - 9))]
    out.append(std.turned("inlet", [(std.circle(q, 24, 96.5, -10.5), y) for q, y in c], m["yellow"]))
    out.append(geo.cylinder("inletpin", 0.5, HW - 11, HW - 1.5, "y", m["metal"], (96.5, -10.5), 8))
    out.append(std.plate("inletend", std.circle(3.7, 24), 96.5, -10.5, HW - 8.8, m["void"]))
    for y, w in FAN:  # copper fins of the cooler, seen through the grille
        n = int(w / 0.95)
        for i in range(n):
            out.append(
                geo.box(
                    "fill_fin", (0.42, 1.0, 12.8), (y - w / 2 + (i + 0.5) * w / n, HW - 2.2, -17.4), m["copper"], 0, 1
                )
            )
        out.append(geo.box("fill_back", (w, 0.3, 12.9), (y, HW - 2.85, -17.4), m["dark"], 0, 1))
    out += usb(m, 25.2, -10) + usb(m, -51.5, -12.8)
    out += std.dsub(m, arts, 15, -2, -12.5, HW - 5.3, "vgaface", posts=False, size=(16.6, 8.0, 25.0))
    for f in (-1, 1):  # round jack nuts
        s = [(3.0, -3), (3.0, -0.2), (2.7, 0.15), (1.7, 0.15), (1.5, -0.2), (1.5, -3)]
        out.append(std.turned("nut", [(std.circle(q, 20, -2 + f * 12.5, -12.5), HW + y) for q, y in s], m["metal"]))
        out.append(std.plate("nuthole", std.circle(1.5, 14), -2 + f * 12.5, -12.5, HW - 1.6, m["void"]))
    out += std.rj45(m, -31.5, -11.7, HW - 1.0, 13.6, 10.6, "socket", True) + fringe(m, -31.5, -11.9, 13.4, 10.0, False)
    for s, c in ((-1, "green"), (1, "yellow")):
        out.append(geo.box("led", (2.2, 1.0, 1.3), (-31.5 + s * 5.0, HW - 0.9, -7.9), m[c], 0.2, 1))
    # ExpressCard bay with its dummy, ribbed towards the front, and the eject button in the corner
    out.append(geo.box("dummy", (53.0, 1.2, 4.8), (-68, HW - 1.05, -7.9), m["black"], 0.3, 1))
    for i in range(6):
        out.append(geo.box("rib", (0.7, 0.5, 4.0), (-91.6 + i * 1.5, HW + 0.02, -7.5), m["black"], 0.15, 1))
    out.append(
        geo.move(geo.box("eject", (4.6, 4.0, 4.6), (0, 0, -7.4), m["silver"], 0.9, 2), (-96.4, HW - 1.7, 0), (0, 0, 32))
    )
    # radio switch with the green field it uncovers
    out.append(geo.box("slider", (8.0, 1.2, 3.4), (-71.4, HW - 0.75, -13.7), m["rubber"], 0.4, 2))
    for i in range(4):
        out.append(geo.box("rib", (0.5, 0.4, 2.6), (-73.4 + i * 1.3, HW - 0.1, -13.3), m["rubber"], 0, 1))
    out.append(geo.box("radio", (3.0, 0.3, 3.4), (-65.2, HW - 1.2, -13.7), m["green"], 0, 1))
    for n, x, z, h in (("polarity", 95.6, -3.3, 2.5), ("v20", 88.4, -17.0, 2.0), ("usb", 33.6, -5.0, 3.0), ("monitor", 13.4, -4.8, 2.8), ("net", -20.8, -5.2, 3.6), ("card", -38.8, -4.6, 3.4),
                       ("usb", -42.0, -9.8, 2.8), ("laptop", -60.4, -10.4, 2.8), ("wave", -83.6, -10.2, 2.8)):  # fmt: skip
        out.append(symbol(m, arts, n, x, z, h))
    return left(out)


def audio(m, x, z, colour):
    s = [(3.25, -1), (3.25, 0.05), (3.0, 0.25), (2.2, 0.2), (1.95, -0.1), (1.95, -8)]
    out = [std.turned("audio", [(std.circle(q, 24, x, z), HW + y) for q, y in s], m[colour])]
    out.append(std.plate("ahole", std.circle(1.95, 16), x, z, HW - 6, m["void"]))
    return out


def right_side(m, arts):
    out = usb(m, 74, -8.9) + audio(m, 59.5, -8.4, "teal") + audio(m, 46, -8.4, "pink")
    # modem jack, notch up
    body = geo.box("rj11", (10.4, 2.9, 8.8), (24, HW - 2.2, -12.1), m["socket"], 0.3, 1)
    p = [
        (-4.0, -3.7),
        (4.0, -3.7),
        (4.0, 1.2),
        (2.9, 1.2),
        (2.9, 2.5),
        (1.7, 2.5),
        (1.7, 3.6),
        (-1.7, 3.6),
        (-1.7, 2.5),
        (-2.9, 2.5),
        (-2.9, 1.2),
        (-4.0, 1.2),
    ]
    geo.cut(body, [geo.prism("c", [(24 + a, -7.7 + b) for a, b in p], "y", HW - 3.2, HW + 2, None)], m["void"])
    out.append(body)
    out += fringe(m, 24, -8.2, 9.8, 7.4, True)
    for i in range(4):
        out.append(geo.box("rjc", (0.4, 2.2, 0.3), (24 + (i - 1.5) * 1.02, HW - 2.1, -11.0), m["gold"], 0, 1))
    # lock slot with its steel eye
    k = [
        geo.xz(geo.rrect(w, h, 0.7, 2, -82, -11), HW + y)
        for w, h, y in ((4.4, 8.4, -0.5), (4.4, 8.4, 0.06), (3.0, 7.0, 0.06), (3.0, 7.0, -3))
    ]
    out.append(geo.loft("lockeye", k, m["metal"], False, False))
    for n, x, z, h in (
        ("usb", 85.2, -4.7, 3.0),
        ("phones", 53.6, -5.2, 3.6),
        ("mic", 40.8, -5.0, 3.4),
        ("modem", 30.2, -4.8, 3.6),
        ("lock", -88.0, -6.0, 3.4),
    ):
        out.append(symbol(m, arts, n, x, z, h))
    return right(out)


def front_edge(m):
    """Lid release: a wide sliding bar in the slope under the front edge; card slot beside it."""
    out = []
    for size, at, mat, r in (
        ((22, 1.0, 3.4), (66.5, -0.35, -1.7), "black", 0.4),
        ((9, 0.9, 1.6), (66.5, -1.0, -0.8), "rubber", 0.4),
        ((24.6, 0.6, 2.2), (109, 1.6, -1.1), "socket", 0.2),
    ):
        b = geo.box("release", size, at, m[mat], r, 2)
        out.append(geo.move(b, (0, -99.75, -8.0), (-40 + 90 - 90, 0, 0), (0, 0, 0)))
    return out


__all__ = ["front_edge", "holes", "hump_slots", "left_side", "math", "right_side"]
