"""Inside of the Xerox 6085 keyboard: shells, black key plate with its switches, amber circuit board, thumb wheels.

Frame of xdr6085_kbd, lying flat. Sources: xdr6085.sources.md, "Inside the keyboard"."""

import math

import bits
import geo
import pipeline as pl

from machines import xdr6085_kbd as kbd
from machines import xdr6085_keyboard_art as ka
from machines.xdr6085_keyboard_art import mm

FLOOR = 5.0  # top of the shell's floor
PLATE, BOARD = -3.4, -4.8  # upper faces, under the key plane
WHEELS = ((-207.8, 155.8), (210.7, 155.8))
CATCHES = ((-72.0, 122.6), (76.0, 122.6))
PLUG = (-139.0, 23.0)  # gap in the rear wall for the cord: middle and width
WX, WY = 460.6, (15.3, 176.5)  # clear space between the walls


def parting(y):
    """Height of the joint between the two shells."""
    return 9.5 + y * 14.5 / kbd.CD


def kit(arts):
    return bits.Kit(arts["kb_uv"], arts["kb_rects"])


def slab(profile, half):
    return geo.prism("s", profile, "x", -half, half, None)


def lower_shell(m):
    c, w = m["ivory"], kbd.CW / 2
    ob = kbd.solid(m)
    geo.cut(ob, [slab([(-20, parting(-20)), (210, parting(210)), (210, 70), (-20, 70)], w + 20)], c)
    geo.cut(ob, [slab([(3.5, parting(3.5) - 1.2), (183.5, parting(183.5) - 1.2), (183.5, 70), (3.5, 70)], w - 3.5)], c)
    geo.cut(ob, [geo.prism("s", geo.rrect(WX, WY[1] - WY[0], 3, 3, 0, sum(WY) / 2), "z", FLOOR, 70, None)], c)
    # the rear wall is open for the cord; at the mouse socket only the ledge stops, its inner wall runs on
    geo.cut(
        ob,
        [
            geo.box("s", (PLUG[1], 30, 60), (PLUG[0], 188, 10.5), None, 0),
            geo.box("s", (20.0, 20, 60), (1.2, 189.4, 10.5), None, 0),
        ],
        c,
    )
    # troughs along the rear ledge
    geo.cut(
        ob,
        [
            geo.box("s", (b - a, 4.6, 40), ((a + b) / 2, 181.4, 13), None, 0)
            for a, b in ((-201, -155), (-124, -12), (15, 125))
        ],
        c,
    )
    # slots in the front ledge, where the cover's catches are pressed in; not cut through, as the floor is that thin
    geo.cut(ob, [geo.box("s", (25, 3.6, 40), (x, 9.7, 6.2), None, 0) for x in (-211.7, -71.7, 75.9, 212.6)], c)
    geo.cut(ob, [geo.cylinder("s", 12.8, 0, 9, "z", None, p, 36) for p in WHEELS], c)
    out = [ob]

    def under(y):
        """Lower face of the board."""
        return kbd.ztop(y) - kbd.SINK + BOARD - 1.5

    for x in (-185.6, 188.9):  # partitions beside the wheels
        out.append(geo.box("rib", (1.5, 176.5 - 150, 13.5), (x, 163.2, FLOOR - 0.2), c, 0))
    for x in (-105, -8, 95):
        out.append(geo.box("rib", (1.5, 2.2, 12), (x, 175.6, FLOOR - 0.2), c, 0))
    for x, y in ((-161, 139), (171.6, 139), (-60, 139), (60, 139), (-161, 80), (0, 80), (134, 80)):
        out.append(geo.cylinder("post", 3.2, FLOOR - 0.2, under(y - 3.2) - 0.1, "z", c, (x, y), 14))
    for px, py in WHEELS:  # four clips hold each wheel down
        for i in range(4):
            t = 45 + 90 * i
            o = geo.box("clip", (2.4, 6.0, 9.6), (21.2, 0, FLOOR - 0.2), m["white"], 0)
            o2 = geo.box("clip", (4.6, 6.0, 1.2), (20.0, 0, 13.6), m["white"], 0)
            out += [geo.move(q, (px, py, 0), (0, 0, t)) for q in (o, o2)]
    return out + kbd.pads(m, 4.8)


def cover(m, arts):
    """Top shell, open underneath, with everything that is fixed to it."""
    c, w = m["ivory"], kbd.CW / 2
    ob = kbd.solid(m)
    geo.cut(ob, [slab([(-20, -10), (210, -10), (210, parting(210)), (-20, parting(-20))], w + 20)], c)

    def hollow():
        return slab([(4, -10), (183, -10), (183, kbd.ztop(183) - 2.2), (4, kbd.ztop(4) - 2.2)], w - 4)

    geo.cut(ob, [hollow()], c)
    for well in kbd.wells(-30):
        geo.cut(ob, [well], c)
    mid = -12.4
    geo.cut(ob, [geo.box("s", (kbd.STRIP_W + 0.4, 12.6, 40), (mid, 140.7, 8), None, 0)], c)
    parts = kbd.cover_parts(m, arts)
    keys = [o for o in parts if o.name.startswith(("fkey", "frib"))]
    for o in parts:
        if o.name.startswith("fplate"):
            geo.cut(o, [hollow()], c)
        if o.name.startswith("fwell"):
            geo.bpy.data.objects.remove(o)
    return [ob, *[o for o in parts if alive(o) and o not in keys]], keys


def alive(o):
    try:
        return bool(o.name)
    except ReferenceError:
        return False


def key_plate(m):
    """Black steel sheet round the switches."""
    y = lambda v: v - kbd.KY  # noqa: E731
    out = [
        (-224.6, 17.9),
        (225.7, 17.9),
        (225.7, 135),
        (189.4, 135),
        (189.4, 148.8),
        (-187, 148.8),
        (-187, 135),
        (-224.6, 135),
    ]
    ob = geo.prism("bits_plate", [(a, y(b)) for a, b in out], "z", PLATE - 1.2, PLATE, m["socket"])
    geo.cut(ob, [geo.box("s", (12.6, 5.0, 9), (cx, y(cy), PLATE - 5), None, 0) for cx, cy in CATCHES], m["socket"])
    hx, hy = mm(3080, 840)
    geo.cut(ob, [geo.cylinder("s", 6.0, -9, 0, "z", None, (hx, y(hy)), 24)], m["socket"])
    geo.cut(ob, [geo.box("s", (9, 12, 9), (sx, y(96), PLATE - 5), None, 0) for sx in (-224.6, 225.7)], m["socket"])
    return kbd.seat(ob)


def circuit_board(m, br):
    """Two prisms side by side: the strip that shows has its picture, the rest lies under the key plate."""
    out = []
    ys = lambda v: v - kbd.KY  # noqa: E731
    for name, ya, yb in (("strip", ka.SPLIT, ka.Y1), ("rest", ka.Y0, ka.SPLIT)):
        pts = [(ka.X0, ya), (ka.X1, ya), (ka.X1, yb), (ka.X0, yb)]
        if name == "strip":  # the metal shell of the cord's socket sits in a notch
            a, b = PLUG[0] - 10.2, PLUG[0] + 10.2
            pts = [*pts[:3], (b, yb), (b, 155), (a, 155), (a, yb), pts[3]]
        ob = geo.prism("bits_board_" + name, [(x, ys(v)) for x, v in pts], "z", BOARD - 1.4, BOARD, m["kboard"])
        la = pl.layer(ob.data, "art").data
        for f in ob.data.polygons:
            for li in f.loop_indices:
                v = ob.data.vertices[ob.data.loops[li].vertex_index].co
                s, y = (v.x - ka.X0) / (ka.X1 - ka.X0), v.y + kbd.KY
                if f.normal.z < -0.5:
                    r, t = br["below"], (y - ka.Y0) / (ka.Y1 - ka.Y0)
                elif f.normal.z > 0.5 and name == "strip":
                    r, t = br["strip"], (y - ka.SPLIT) / (ka.Y1 - ka.SPLIT)
                else:
                    la[li].uv = br["plain" if f.normal.z > 0.5 else "edge"]
                    continue
                la[li].uv = (r[0] + (r[2] - r[0]) * s, r[1] + (r[3] - r[1]) * t)
        out.append(kbd.seat(ob))
    return out


BANDS = {"o": "orange", "r": "wred", "y": "wyellow", "k": "wblack", "w": "white"}


def components(k):
    def at(x, y, rz=0.0):
        a, b = mm(x, y)
        return k.at(a, b - kbd.KY, BOARD, rz)

    for x, y, pins, wide, name, _ in ka.CHIPS:  # pins along x: the kit draws them along y
        at(x, y, 90).dip(pins, wide)
        long, across = pins / 2 * 2.54 + 0.3, wide - 2.0
        at(x, y).label(name, long, across, z=4.23)
    for x, y, along, cols in ka.RESISTORS:
        at(x, y, 0 if along else 90).axial(6.2, 1.15, 10, "rtan", n=8)
        for i, c in enumerate(cols):
            band(k, -1.6 + 1.3 * i, BANDS[c])
    for x, y, d in ka.CANS:
        at(x, y).can(d, 6.6)
    for x, y, d, along in ka.DISCS:
        r = d / 2 if d > 5 else 1.8
        at(x, y, 0 if along else 90)
        z = min(r, 3.4) + 0.4
        n = len(k.v)
        k.tube([(r * 0.6, -1.2), (r, -0.5), (r, 0.5), (r * 0.6, 1.2)], "ceram", "y", 14)
        lay_down(k, n, z, 58 if d > 5 else 20)
        for s in (-1, 1):
            k.wire([(s * min(2.5, r * 0.7), 0, -0.1), (s * min(2.5, r * 0.6), 0, z * 0.6)], 0.3)
    for x, y in ka.BLUES:
        at(x, y).box(6.8, 4.6, 5.6, "bluecap", z=0.4, taper=0.9)
    for x, y, ln, along in ka.LINKS:
        h = ln / 15.7
        at(x, y, 0 if along else 90).wire(
            [(-h, 0, -0.1), (-h + 0.6, 0, 0.8), (h - 0.6, 0, 0.8), (h, 0, -0.1)], 0.34, "tin"
        )
    at(*ka.SLAB).box(1.8, 11.6, 6.4, "bluecap", z=0.3, taper=0.2)
    at(*ka.SIP).box(22.6, 2.2, 5.0, "chip", z=0.3, taper=0.2)
    mouse_jack(k, *mm(*ka.JACK))
    cord_socket(k)


def band(k, x, col):
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((x, 0, 1.5))
    k.tube([(1.2, -0.3), (1.2, 0.3)], col, "x", 8)
    k.m = keep


def lay_down(k, first, z, lean):
    """Lean the vertices added since `first` back by `lean` degrees and stand them at z."""
    t = k.m @ bits.Matrix.Translation((0, 0, z)) @ bits.Matrix.Rotation(math.radians(-lean), 4, "X") @ k.m.inverted()
    for i in range(first, len(k.v)):
        k.v[i] = t @ k.v[i]


def mouse_jack(k, x, y):
    """Black modular socket for the mouse; its mouth looks to the rear."""
    k.at(x, y - kbd.KY, BOARD)
    h = 7.2
    k.box(20, 15, h, "black", y=-1.5, taper=0.2)
    for s in (-1, 1):
        k.box(3.2, 3.4, h, "black", x=s * 8.4, y=7.6)
    k.box(13.6, 3.4, 1.2, "black", y=7.6)
    k.tube([(2.1, h), (2.1, h + 0.12), (1.5, h + 0.12), (1.5, h - 0.1)], "chip", "z", 16)
    for i in range(4):
        k.box(0.9, 0.9, 0.15, "gold", x=(i - 1.5) * 2.4, y=1.8, z=h)
        k.box(0.9, 0.9, 0.15, "gold", x=(i - 1.9) * 2.4, y=-0.8, z=h)
    k.box(11, 3.6, 0.06, "chip", y=-5, z=h)


def cord_socket(k):
    """Tin-plated shell of the cord's socket, with its spring and two windows."""
    x = PLUG[0]
    ya, yb = 156.4 - kbd.KY, 182.4 - kbd.KY
    z0, z1, w = -14.8, -1.6, 17.4
    k.at(x, (ya + yb) / 2, z0)
    d, h = yb - ya, z1 - z0
    k.box(w, d, 0.6, "shell", floor=True)
    k.box(w, d, 0.6, "shell", z=h - 0.6, floor=True)
    for s in (-1, 1):
        k.box(0.6, d, h - 1.2, "shell", x=s * (w - 0.6) / 2, z=0.6)
    k.box(w - 1.2, 0.6, h - 1.2, "shell", y=-(d - 0.6) / 2, z=0.6)
    k.box(w - 1.4, 9, h - 1.6, "black", y=-d / 2 + 5.4, z=0.7)
    k.box(5.0, 14.6, 0.05, "black", y=4.6, z=h)
    k.box(3.2, 14.0, 0.5, "shell", y=4.6, z=h + 0.05, taper=0.2)
    for s in (-1, 1):
        k.box(2.4, 2.8, 0.05, "black", x=s * 5.6, y=6.6, z=h)
        k.box(1.4, 1.2, 0.3, "shell", x=s * 5.6, y=6.2, z=h + 0.04)


def switches(k):
    """One switch under every key. Only the ninth function key's shows in the photo, with its green stem."""
    for key in kbd.layout():
        x, y = kbd.stem(key)
        if key.tone == "dark" and not key.items and key.w < 13:
            continue  # shoulder of Return
        k.at(x, y - kbd.KY, PLATE)
        k.box(13.8, 13.8, 5.4, "chip", taper=0.9)
        k.box(6.6, 4.2, 3.4, "green", z=5.4, taper=0.1)
        k.box(4.2, 1.6, 0.05, "black", z=8.8)
        if key.w > 100:  # guides of the space bar
            for s in (-1, 1):
                k.at(x + s * 60, y - kbd.KY, PLATE).box(8, 8, 6.4, "chip", taper=0.8)
    x0 = -kbd.STRIP_W / 2 - 12.4
    for a, b in ((0, 4), (4, 8), (8, 10)):  # raised frames of the function keys, open space between the groups
        xa, xb = x0 + kbd.FXS[a] - 0.4, x0 + kbd.FXS[b - 1] + kbd.FP - 0.4
        k.at((xa + xb) / 2, 139.6 - kbd.KY, PLATE).box(xb - xa, 18.0, 3.0, "socket", taper=0.4)
    for f in kbd.FXS:
        k.at(x0 + f + kbd.FP / 2 - 0.4, 140.8 - kbd.KY, PLATE + 3.0)
        k.box(13.4, 9.6, 2.2, "chip", taper=0.5)
        k.box(8.0, 4.0, 2.2, "green", z=2.2, taper=0.1)
        k.box(4.4, 1.7, 0.05, "black", z=4.4)


def assembly(m, arts):
    k = kit(arts)
    switches(k)
    components(k)
    for x, y in CATCHES:  # a light catch with a spring in each of the two openings of the plate
        k.at(x, y - kbd.KY, BOARD).box(13.4, 5.8, 0.15, "black")
        k.box(3.4, 4.4, 1.2, "white", y=0.2, z=0.1, taper=0.3)
        k.box(4.6, 1.1, 0.9, "tin", y=-1.3, z=0.2)
    for x, y in ka.RIVETS:
        a, b = mm(x, y)
        k.at(a, b - kbd.KY, PLATE).tube([(1.9, 0), (1.9, 0.5), (1.3, 0.9)], "brass", "z", 12)
    return [key_plate(m), *circuit_board(m, arts["kb_board"]), kbd.seat(k.make("bits_kbd", m["kbits"]))]


def wheels(m, arts):
    """Clear thumb wheels; the foot underneath is one piece with each."""
    k = kit(arts)
    for x, y in WHEELS:
        k.at(x, y, 5.3)
        k.tube(
            [
                (11, 0),
                (19.0, 0),
                (19.4, 0.5),
                (19.4, 3.4),
                (18.8, 4.0, "cleardark"),
                (14.6, 4.0),
                (14.6, 6.6),
                (9.6, 7.2, "cleardark"),
                (8.4, 5.0),
                (3.4, 5.0),
                (3.4, 7.6),
                (2.6, 8.0),
            ],
            "clear",
            "z",
            36,
        )
        for i in range(36):
            t = 10 * i + 5
            k.at(x, y, 5.3, t).box(3.4, 0.9, 0.5, "clear", x=16.8, z=4.0)
        k.at(x, y, 5.3, 25)
        for w, d in ((6.0, 0.9), (0.9, 6.0)):
            k.box(w, d, 0.05, "cleardark", z=8.0)
    feet = [f for x, y in WHEELS for f in kbd.feet(m, (x,), y)]
    return [k.make("bits_wheels", m["kbits"]), *feet]


def plug_nose(m):
    """Front of the cord's plug, inside the metal shell while it is plugged in."""
    x = PLUG[0]
    return [geo.box("nose", (13.6, 15.5, 8.6), (x, kbd.CD - 5.4, kbd.HOOD_Z - 4.3), m["coil"], 0.5, 1)]
