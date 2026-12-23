"""Insides of the IBM 3278 keyboard: casting, key assembly with its switches, logic card, cable plug, clicker.

Keyboard frame of ibm3033_keys.py; places from ibm3033_keyboard_layout.py.
"""

import math

import geo
from inside import plate, smooth
from machines import ibm3033_art as ka
from machines import ibm3033_keyboard_layout as lay
from machines import ibm3033_keys as kk
from machines.ibm3033_inside import kit, skin
from machines.vt100_case import round_off

C, S = math.cos(math.radians(kk.TILT)), math.sin(math.radians(kk.TILT))


def world(x, y, z):
    """Point on the slope -> keyboard frame."""
    return x, ka.ROW0 + y * C - z * S, kk.ztop(ka.ROW0) + y * S + z * C


def on_slope(k, x, y, z):
    return k.at(*world(x, y, z), rx=kk.TILT)


def bent(name, path, x0, x1, mat, t=lay.THICK, r=2.2):
    """Sheet metal bent along `path` [(y, z)] of its upper face, from x0 to x1."""
    n = len(path)
    low = []
    for i, p in enumerate(path):
        a = geo.Vector(path[max(i - 1, 0)]) if i else None
        p = geo.Vector(p)
        d1 = (p - a).normalized() if i else (geo.Vector(path[1]) - p).normalized()
        d2 = (geo.Vector(path[i + 1]) - p).normalized() if i < n - 1 else d1
        n1, n2 = geo.Vector((d1.y, -d1.x)), geo.Vector((d2.y, -d2.x))
        q = p + (n1 + n2) * (t / (1 + n1.dot(n2)))
        low.append((q.x, q.y))
    edge = lambda i: 0 if i in (0, n - 1) else r  # noqa: E731
    pts = [(y, z, edge(i)) for i, (y, z) in enumerate(path)] + [
        (low[i][0], low[i][1], edge(i)) for i in reversed(range(n))
    ]
    return geo.prism(name, round_off(pts, 3), "x", x0, x1, mat)


# --- base ------------------------------------------------------------------------------------


def casting(m, arts):
    """Walls, corner pads, bosses and posts of the grey base."""
    c, out = m["cast"], []

    def wall(x0, y0, x1, y1, z1, t=3.0):
        w, d = abs(x1 - x0) + t, abs(y1 - y0) + t
        out.append(geo.box("wall", (w, d, z1 - 8), ((x0 + x1) / 2, (y0 + y1) / 2, 8), c, 0.8, 1))

    for s in (-1, 1):
        out.append(geo.box("pad", (67, 24, 3), (s * 177.5, 21, 8), c, 0))
        wall(s * 209.5, 11, s * 209.5, 241, 20)
        wall(s * 145.5, 11, s * 145.5, 31, 13)
        wall(s * 145.5, 11, s * 209.5, 11, 18)
    wall(-145.5, 31, 145.5, 31, 13)
    wall(-209.5, 241, -136.5, 241, 20)
    wall(-111.5, 241, 209.5, 241, 20)
    out.append(
        geo.box("wall", (28, 6.4, 5.2), (kk.EXIT[0], 240.8, 15.4), c, 0.8, 1)
    )  # over the mouth of the cord channel
    for x, y, r in ((-150, 36, 4.5), (0, 36, 4.5), (150, 36, 4.5), (-168, 22, 5), (168, 22, 5), (-90, 237, 5), (-30, 237, 5), (40, 237, 5), (108, 237, 5), (188, 237, 5),
                    (-206, 178, 4.5), (206, 178, 4.5), (-206, 60, 4.5), (206, 60, 4.5)):  # fmt: skip
        out.append(geo.cylinder("boss", r, 9, 12.6 if y < 40 else 21, "z", c, (x, y), 16, 0.8))
    for s in (-1, 1):  # posts of the two end screws
        x, y, z = world(s * lay.SCREWS[0], lay.SCREWS[1], lay.TOP - lay.THICK)
        out.append(geo.cylinder("post", 4.4, 9, z - 0.6, "z", c, (x, y), 16))
    k = kit(arts)
    for s in (-1, 1):
        for y in (17, 234):
            k.at(s * 203, y, 11.05).tube([(3.2, 0), (3.2, 0.1)], "slot", "z", 14)
    # jacket of the cord, coming up through the floor behind the card
    k.at().wire(smooth([(kk.EXIT[0], 238, 11), (-131, 237, 12.5), (-137, 235.5, 14), lay.CORD], 4), 4.1, "rubber", 10)
    return [*out, k.make("bits_base", m["bits"])]


def corner_screws(m, arts):
    k = kit(arts)
    for s in (-1, 1):
        for y in (17, 234):
            k.at(s * 203, y, 7.9, 0, 0, 180).screw(3.2)
    return [k.make("bits_screws", m["bits"])]


def cover_posts(m):
    """Corner posts inside the cover: the screws bite into them."""
    out = []
    for s in (-1, 1):
        for y, z in ((17, 27), (234, 42)):
            out.append(geo.cylinder("lidpost", 4.6, 11.6, z, "z", m["case"], (s * 203, y), 16))
    return out


# --- key assembly --------------------------------------------------------------------------------


def stems():
    white, dark, _ = ka.keys()
    spots = [(q.x + q.w / 2, -(q.y + q.h / 2)) for q in (*white, *dark)]
    return [*spots, *((x, -4 * kk.U) for x in lay.SPACE)]


def switch(k, cups, x, y):
    """Beam-spring switch: only its cup shows over the plate."""
    on_slope(cups, x, y, lay.TOP).tube(
        [(7.3, 1.6), (7.3, 3.2), (6.9, 3.4), (7.1, 5.4), (6.5, 6.3), (6.1, 6.0)], "cup", "z", 16
    )
    on_slope(k, x, y, lay.TOP)
    k.tube([(8.3, 0), (8.3, 1.5), (7.4, 1.7)], "black", "z", 14)
    k.tube(
        [
            (6.2, 5.5, "black"),
            (6.1, 6.05, "black"),
            (3.9, 5.75, "ceramic"),
            (3.6, 6.7, "ceramic"),
            (1.5, 6.7, "black"),
            (1.3, 6.2, "black"),
        ],
        "black",
        "z",
        14,
    )
    cups.box(1.2, 2.4, 5.6, "cup", y=2.0, z=5.6, taper=0.2)
    cups.box(1.2, 4.6, 0.7, "cup", y=-0.6, z=6.8)


def assembly(m, arts):
    g = m["gilt"]
    up = [
        world(0, y, z)[1:]
        for y, z in (
            (lay.FRONT, lay.FLOOR + 0.4),
            (lay.FRONT, lay.TOP),
            (lay.REAR, lay.TOP),
            (lay.REAR, lay.FLOOR + 0.4),
        )
    ]
    top = bent("topplate", up, -lay.HALF, lay.HALF, g)
    a, b = lay.RAIL
    y0, y1, z = lay.STRIP
    low = bent(
        "lowplate",
        [world(0, a, lay.FLOOR)[1:], world(0, b, lay.FLOOR)[1:], (y0, z), (y1, z)],
        -lay.BHALF,
        lay.BHALF,
        g,
        1.4,
        1.6,
    )
    x, _, _ = lay.COIL
    geo.cut(
        low,
        [
            geo.box("s", (39, 40, 40), (x, 233, 10), None, 3, 2),
            geo.box("s", (30, 30, 40), (lay.CORD[0], 242, 10), None, 3, 2),
        ],
        g,
    )
    sx, sy = lay.SCREWS
    slots = []
    for s in (-1, 1):
        px, py, pz = world(s * (sx + 3), sy, lay.TOP - 8)
        slots.append(geo.move(geo.box("s", (8, 5.4, 16), (0, 0, 0), None, 0), (px, py, pz), (kk.TILT, 0, 0)))
        for v in (-76, 4):
            px, py, pz = world(s * lay.HALF, v, lay.TOP - 5)
            slots.append(geo.move(geo.box("s", (7, 4.4, 12), (0, 0, 0), None, 0), (px, py, pz), (kk.TILT, 0, 0)))
    geo.cut(top, slots, g)
    out = skin(m, [top, low])
    k, cups = kit(arts), kit(arts)
    for q in stems():
        switch(k, cups, *q)
    # black housings of the switches, seen at the ends between the plates
    on_slope(k, 0, (lay.FRONT + lay.REAR) / 2, lay.FLOOR + 0.1).box(
        2 * lay.BHALF - 6, lay.REAR - lay.FRONT - 5, lay.TOP - lay.FLOOR - lay.THICK - 0.3, "black"
    )
    for x in lay.CLIPS:  # guides of the space bar
        on_slope(k, x, lay.FRONT - 2.1, lay.FLOOR + 1).box(7, 3.4, 17, "black", taper=0.4)
        k.box(7, 8, 2.2, "black", y=3, z=14.6)
    for x in (-186, -34, 115, 174):
        on_slope(k, x, lay.FRONT - 9, lay.FLOOR).tube([(2.4, 0), (2.4, 0.9), (1.4, 1.2)], "solder", "z", 12)
    for x in (-172, -60, 60, 146, 182):
        on_slope(k, x, lay.REAR + 3.4, lay.FLOOR).tube([(1.6, 0), (1.6, 2.2)], "solder", "z", 8)
    for s, name in ((-1, "cream_a"), (1, "cream_b")):  # on the folded front
        x, y, z = world(s * 160, lay.FRONT - 0.15, (lay.TOP + lay.FLOOR) / 2)
        k.at(x, y, z, rx=90 + kk.TILT).label(name, 30, 7)
    k.at(131, 180.8, lay.STRIP[2] + 0.15).label("strip", 118, 6.4)
    return [*out, k.make("bits_keys", m["bits"]), cups.make("bits_cups", m["steel"])]


def end_screws(m, arts):
    k = kit(arts)
    for s in (-1, 1):
        on_slope(k, s * lay.SCREWS[0], lay.SCREWS[1], lay.TOP + 0.05)
        k.tube([(4.6, 0), (4.6, 0.7)], "gold", "z", 16)
        k.tube([(3.4, 0.7), (3.4, 2.6), (2.8, 3.0)], "solder", "z", 14)
        k.box(5.4, 0.8, 0.06, "slot", z=3.0)
    return [k.make("bits_ends", m["bits"])]


# --- card ----------------------------------------------------------------------------------------


def logic_card(m, arts):
    x0, y1, w, h = lay.CARD
    br = arts["in_boards"]
    ob = plate(m, br, "card", "card", x0, x0 + w, y1 - h, y1, lay.CARD_Z)
    k = kit(arts)
    at = lambda u, v, rz=0: k.at(*lay.card(u, v), rz)  # noqa: E731
    for u, v, pins in lay.DIP:
        at(u, v).dip(pins, 7.62, f"dip{pins}")
    at(*lay.PURPLE)
    k.box(51, 14.6, 2.6, "purple", z=1.0)
    k.box(14, 13.6, 0.7, "purplelid", z=3.6)
    for i in range(20):
        for s in (-1, 1):
            k.box(0.5, 0.3, 3.0, "gold", x=(i - 9.5) * 2.54, y=s * 7.5, z=0)
    for u, v, a, b, name in lay.MODULES:
        at(u, v).box(a, b, 5.0, "module", top=name, taper=0.3)
    for u, v in lay.TUBES:
        at(u, v).axial(11, 2.0, 15.2, "tubecap")
    for u, v, col in lay.RESISTORS:
        at(u, v).axial(6.4, 1.2, 15.2 if v > 3 else 11, col)
    for u, v in lay.DROPS:
        at(u, v).tube([(2.4, 0.4), (4.2, 1.2), (4.2, 3.4), (2.6, 4.4)], "drop", "z", 12)
    for u, v in lay.FASTENERS:
        at(u, v).screw(3.7, h=2.6)
    u, v = lay.JUMPERS
    for s in (-1, 1):
        at(u, v + s * 4.4).box(5.2, 7.6, 4.8, "jumper", taper=0.4)
    at(212, 15).wire([(-6, 0, 0), (-4.6, 0, 1.2), (4.6, 0, 1.2), (6, 0, 0)], 0.6, "yellow", 5)
    u, v, a, b = lay.EDGE
    at(u, v).box(a, b, 5.8, "black", taper=0.4)
    for i in range(30):
        k.box(1.5, 2.2, 0.06, "slot", x=(i - 14.5) * a / 31, y=-b / 2 + 2.2, z=5.8)
    k.label("connlabel", 27, 9, x=-4, y=0.6, z=5.95)
    u, v = lay.CLICK_PLUG
    for s in (-1, 1):
        at(u + s * 1.27, v).box(0.7, 0.7, 5, "gold")
    return [ob, k.make("bits_card", m["bits"])]


def cable_plug(m, arts):
    """Connector on its own small board, twelve leads, and the bar that clamps them."""
    k = kit(arts)
    u, v, a, b = lay.PLUG
    cu, cv, ca, cb = lay.CLAMP
    k.at(*lay.card(cu, 7, 1.0)).box(ca + 1, 36, 1.2, "epoxy", floor=True)
    k.at(*lay.card(u, v, 0.1)).box(a, b, 4.2, "black", taper=0.3)
    k.box(a - 1.5, 3.2, 2.0, "black", y=3.6, z=4.2)
    for i in range(12):
        k.box(1.4, 1.5, 0.06, "gold", x=(i - 5.5) * 3.2, y=-3.6, z=4.2)
    k.at(*lay.card(cu, cv, 2.2)).box(ca, cb, 4.6, "black", taper=0.5)
    for s in (-1, 1):
        k.tube([(2.2, 4.6), (2.2, 5.1), (1.2, 5.2, "slot")], "brass", "z", 12) if s < 0 else None
        k.at(*lay.card(cu + s * (ca / 2 - 3.4), cv, 2.2)).tube(
            [(2.2, 4.6), (2.2, 5.1), (1.1, 5.2, "slot")], "brass", "z", 12
        )
    for i, col in enumerate(lay.WIRES):
        t = i - 5.5
        p = [
            lay.card(cu + t * 2.1, cv + 2.5, 4.0),
            lay.card(cu + t * 2.5 + (0.8 if i % 2 else -0.6), 6, 5.6 + (i % 3) * 0.5),
            lay.card(cu + t * 2.9, 15, 3.6),
            lay.card(cu + t * 2.9, 18, 2.1),
        ]
        k.at().wire(smooth(p, 4), 0.72, col, 5)
    return [k.make("bits_plug", m["bits"])]


# --- clicker -----------------------------------------------------------------------------------------


def clicker(m, arts):
    x, y, z = lay.COIL
    k = kit(arts)
    k.at(x, y, 9.6).box(34, 17, 1.4, "zincflat")
    for s in (-1, 1):
        k.box(1.4, 19, 23, "zincflat", x=s * 14.6, floor=True)
        k.box(1.0, 17, 20, "ivory", x=s * 13.4, z=1.6)
    k.at(x, y, z).tube([(8.6, -12.8), (8.9, -9), (8.6, -4), (9.0, 2), (8.7, 8), (8.6, 12.8)], "coil", "x", 20)
    k.tube([(3, -16.6), (3, 16.6)], "solder", "x", 12)
    return [k.make("bits_clicker", m["bits"])]


def lead_end():
    return world(lay.COIL[0] - 2, lay.REAR + 4.5, lay.FLOOR + 1.6)


def clicker_lead(m, arts):
    """Twisted pair along the rear rail, and its two-way plug on the card."""
    k = kit(arts)
    px, py, pz = lay.card(*lay.CLICK_PLUG, 0.4)
    k.at(px, py, pz).box(5.2, 3.0, 5.4, "black", taper=0.2)
    end = world(-162, lay.REAR + 4.5, lay.FLOOR + 1.8)
    n = 64
    for s, col in ((-1, "black"), (1, "wwhite")):
        pts = [(px + s * 1.2, py, pz + 5.2), (px + s * 1.6, py - 3, pz + 6.0), (px + 3 + s, py - 9, pz + 6.4)]
        for i in range(n + 1):
            f, w = i / n, i * 0.7 + (math.pi if s > 0 else 0)
            q = [a + (b - a) * f for a, b in zip(end, lead_end(), strict=True)]
            pts.append((q[0], q[1] + 0.9 * math.cos(w), q[2] + 0.9 * math.sin(w)))
        k.at().wire(pts, 0.72, col, 4)
    return [k.make("bits_lead", m["bits"])]
