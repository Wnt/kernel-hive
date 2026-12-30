"""Alto display: portrait 15 in tube in a moulded case on a ball neck, and the wide base that straddles the keyboard.

Base frame: x to the viewer's right, y back from the tips of the arms, z up from the table.
Case frame: x right, y = depth behind the front edge, z = up the front from its middle; laid back by `lean`.
Sizes and their sources: sources.md.
"""

import math

import geo
from machines.alto.cabinet import dsub, screw, tint, turned
from parts import mark

W, D, H = 469.9, 431.8, 482.6
SHELF = 130.0  # y of the shelf's front edge
ARM = 18.0
TILT = 8.6
PIVOT = (0, 172.0, 112.0)
FRONT = (0, 92.0, 306.0)  # middle of the front edge before it is laid back

MW, MH = 290.0, 371.0  # outside of the front
RIM = (279.0, 360.0)  # inner edge of the pale rim
GLASS = (212.0, 272.0)  # visible glass, corner to corner
RADIUS, APEX = 700.0, 19.0
RASTER = (204.0, 270.0)
LOW = 6.0  # the base stands on four rubber feet


def half(y):
    """Half the width of the base: straight arms, then drawn in towards the rear."""
    pts = ((-60, 235), (0, 234.95), (60, 231.5), (130, 225.5), (200, 218.5), (280, 211), (350, 205), (432, 201), (520, 201))
    return _along(pts, y)


def top(y):
    return _along(((-60, 45), (0, 47), (60, 55.5), (130, 66.5), (200, 79), (280, 94), (350, 107), (432, 121), (520, 121)), y)


def _along(pts, y):
    for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
        if y <= b:
            return p + (q - p) * (y - a) / (b - a)
    return pts[-1][1]


def soft(y):
    """Radius of the base's top edge: crisp along the arms, soft towards the rear corners."""
    return _along(((-60, 2.5), (130, 2.5), (280, 4.5), (360, 9), (432, 11), (520, 11)), y)


def section(y, less, down, low, seg=4, r=None, high=None):
    r = r or soft(y)
    h, t = half(y) - less, (top(y) if high is None else high) - down
    pts = geo.rrect(2 * h, t - low, (0.3, r, r, 0.3), seg, 0, (t + low) / 2)
    return [geo.Vector((x, y, z)) for x, z in pts]


def base(m, arts):
    c = m["case"]
    ys = (0, 30, 60, 95, 130, 165, 200, 240, 280, 315, 350, 390, D)
    ob = geo.loft("base", [section(y, 0, 0, LOW) for y in ys], c)
    geo.bevel(ob, 1.8, 2, 45)
    inner = [section(y, ARM, 0, -20, 4, 5, 220) for y in (-30, 0, 65, SHELF)]
    inner += [section(y, ARM if y < 170 else 3.0 if y > 190 else 10, 3.0, -20, 4, 5) for y in (SHELF + 0.1, 170, 200, 280, 350, 418)]
    geo.cut(ob, [geo.loft("s", inner, None)], c)
    geo.cut(ob, [geo.loft("s", [section(y, 6.5, 7.0, -20, 4, 7) for y in (410, 460)], None)], c)
    lip = geo.box("shelflip", (2 * (half(SHELF) - ARM) + 1, 2.4, 9), (0, SHELF + 1.2, top(SHELF) - 11.2), c, 0.6, 1)
    parts = [ob, lip]  # open below: the cabinet's top shows under the shelf
    for s in (-1, 1):
        for y in (26, 400):
            parts += tint(m, arts, "rubber", geo.cylinder("foot", 9, 0, LOW + 4, "z", None, (s * (half(y) - 10.5), y), 14))
    # dark rear panel with its connectors, set back in the frame
    y = 421.0
    pan = geo.prism("rearpanel", geo.rrect(2 * (half(420) - 7.2), top(420) - 16, (0.5, 6, 6, 0.5), 4, 0, 8 + (top(420) - 16) / 2), "y", y - 2, y, m["black"])
    foot = geo.box("rearfoot", (2 * (half(420) - 7.2), 3, 2.6), (0, y - 0.5, LOW), m["alu"], 0.3, 1)
    parts += [pan, foot]
    for x, w, face, f in ((61.5, 26, "d15", 40), (14.5, 26, "d15", 40), (-47.5, 52.6, "d50b", 67)):
        parts += dsub(m, arts, x, 38, y, w, face, 8.4 if w < 40 else 10.4, f, True, "black")
    for x, z in ((137, 101), (134, 34), (93, 46), (-94, 44), (-108.8, 44), (178, 60)):
        parts += screw(m, arts, x, z, y, 3.4)
    # toggle switch with its nut, fuse holder, pilot screw
    nut = geo.cylinder("nut", 7.2, y, y + 2.4, "y", m["steel"], (-134, 86), 6, 0.4)
    bush = geo.cylinder("bush", 5.0, y + 2.4, y + 8, "y", m["steel"], (-134, 86), 16, 0.5)
    lever = turned("lever", [(2.2, 0), (2.7, 9), (3.3, 15), (2.4, 17.5), (0.6, 18)], (-134, y + 6, 86), m["steel"], 12, "y")
    geo.move(lever, rot=(-16, 0, 0), about=(-134, y + 6, 86))
    parts += [nut, bush, lever, *screw(m, arts, -131.4, 73.5, y, 2.6)]
    cap = turned("fuse", [(9.2, 0), (9.2, 2.6), (7.6, 3.4), (7.2, 13), (6.2, 14.2)], (-174.6, y, 85), m["black"], 24, "y")
    parts += [*tint(m, arts, "black", cap), mark(m, arts, "two", 6.5, (-172, y + 0.15, 70), (-1, 0, 0)), mark(m, arts, "slot", 8, (-174.6, y + 14.3, 85), (-1, 0, 0), (1, 0, 1))]
    parts += tint(m, arts, "yellow", geo.cylinder("dot", 2.6, y, y + 1.2, "y", m["steel"], (-179, 101), 12, 0.4))
    parts += inlet(m, arts, -154, 38, y)
    return parts


def inlet(m, arts, x, z, y):
    """IEC 60320 C14 inlet in its flange: three blades in a hexagonal shell, two screws."""
    out = [(-13.5, 10.2), (13.5, 10.2), (13.5, -4), (8.2, -10.2), (-8.2, -10.2), (-13.5, -4)]
    fl = [(-26, 0), (-14.5, 14), (14.5, 14), (26, 0), (14.5, -14), (-14.5, -14)]
    flange = geo.prism("iecflange", [(x + a, z + b) for a, b in fl], "y", y, y + 3, m["black"])
    geo.bevel(flange, 0.8, 1)
    geo.cut(flange, [geo.prism("s", [(x + a * 0.98, z + b * 0.96) for a, b in out], "y", y + 0.6, y + 9, None)], m["black"])
    ring = geo.loft("iec", [[geo.Vector((x + a * k, d, z + b * k)) for a, b in out] for k, d in ((0.98, y + 0.7), (0.98, y + 5), (0.84, y + 5), (0.84, y + 0.8))], m["black"], closed=True)
    parts = [flange, ring]
    for a, b in ((0, 4), (-7, -1.6), (7, -1.6)):
        parts.append(geo.box("blade", (2, 4.4, 5), (x + a, y + 2.4, z + b - 2.5), m["steel"], 0.3, 1))
    for s in (-1, 1):
        parts += screw(m, arts, x + s * 20, z, y + 2.8, 3.0)
    return parts


def badge(m, arts):
    """XEROX plate on the right end of the shelf."""
    y, x = 151.0, 190.0
    sl = (top(170) - top(132)) / 38
    up = geo.Vector((0, 1, sl)).normalized()
    ob = geo.box("plate", (24, 8.2, 2.0), (0, 0, 0), m["alu"], 0.5, 2)
    geo.move(ob, (x, y, top(y) - 0.2), (math.degrees(math.atan(sl)), 0, 0))
    nrm = geo.Vector((0, -sl, 1)).normalized()
    p = geo.Vector((x, y, top(y) - 0.2)) + nrm * 2.12
    return [ob, mark(m, arts, "xerox", 6.0, tuple(p), (1, 0, 0), tuple(up))]


# --- the case ----------------------------------------------------------------------

# depth: half width, top, bottom, corner radius
BODY = ((50.0, 145, 185.5, -185.5, 5.5), (90, 144, 185, -185, 7.5), (140, 141, 181, -181.5, 11), (190, 136, 172, -174, 15), (240, 130, 157, -164, 19),
        (290, 122.5, 136, -150, 22), (325, 116.5, 118, -138, 22), (344, 113, 106, -130, 20), (352, 109, 101, -126, 17), (355, 104, 96, -121, 13))  # fmt: skip


def lean(ob):
    return geo.move(geo.move(ob, FRONT), rot=(-TILT, 0, 0), about=PIVOT)


def ring(w, h, r, y, k, seg=5, n=8, cz=0.0):
    """Rounded outline whose four sides bow outward by k (side) and 1.2k (ends)."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        bx = x + math.copysign(k * (1 - (2 * z / h) ** 2), x) * min(1, abs(2 * x / w)) ** 8
        bz = z + math.copysign(1.2 * k * (1 - (2 * x / w) ** 2), z) * min(1, abs(2 * z / h)) ** 8
        out.append(geo.Vector((bx, y, cz + bz)))
    return out


def shell_ring(y, hw, t, b, r, less=0.0, k=2.6):
    k = k * max(0.0, 1 - (y - 50) / 260) if y > 50 else k
    return ring(2 * (hw - less), t - b - 2 * less, r, y, k, 5, 8, (t + b) / 2)


def front(m):
    """Front moulding, in the case frame before it is laid back."""
    c = m["case"]
    # front moulding: narrow pale rim, 48 mm of side wall
    edge = [ring(MW - 2 * i, MH - 2 * i, 5.5 - i, y, 2.6) for i, y in ((1.7, 0), (0.7, 0.4), (0.2, 1.0), (0, 2.0), (0, 48.4), (0.5, 49.0), (3.4, 49.0), (3.4, 12))]
    edge += [ring(RIM[0], RIM[1], 3, y, 2.4) for y in (12, 0.9)] + [ring(RIM[0] + 1.6, RIM[1] + 1.6, 3.6, 0, 2.4)]
    return geo.loft("bezelring", edge, c, closed=True)


def cover_parts(m, arts):
    """Rear cover with its vent recess and three screws: (dark joint, the rest)."""
    c = m["case"]
    loops = [shell_ring(50.4, 142.0, 182.5, -182.5, 3), shell_ring(50.4, 144.6, 185.1, -185.1, 5.2)] + [shell_ring(*b) for b in BODY]
    cover = geo.loft("cover", loops, c)
    inner = [shell_ring(40, 142, 182.5, -182.5, 3)] + [shell_ring(b[0] - 3, b[1] - 3, b[2] - 3, b[3] + 3, max(b[4] - 3, 2)) for b in BODY[1::2]]
    geo.cut(cover, [geo.loft("s", inner, None)], c)
    # the joint behind the front moulding is dark
    joint = geo.loft("joint", [ring(MW - 2, MH - 2, 4.6, y, 2.6) for y in (48.9, 50.8)], m["black"], cap0=False, cap1=False)
    # vent recess high on the back
    geo.cut(cover, [geo.box("s", (196, 120, 92), (0, 392, 24), None, 3, 2)], c)
    grille = mark(m, arts, "perf", 56, (0, 340.6, 52), (-1, 0, 0))
    plate = geo.box("grille", (198, 2, 58), (0, 339.4, 22), m["alu"], 0)
    roof = geo.prism("ventroof", [(338.3, 20), (340.4, 80), (316, 114), (290, 114), (290, 20)], "x", -107, 107, m["black"])
    ledge = geo.box("ventledge", (214, 14, 4), (0, 345, 19.5), m["black"], 0)
    ends = [geo.box("ventend", (8, 12, 72), (s * 103, 344.5, 20), m["black"], 0) for s in (-1, 1)]
    parts = [cover, plate, grille, roof, ledge, *ends]
    for x, z, y in ((92, -16, 355.4), (-92, -16, 355.4), (0, 64, 340.4)):
        parts += screw(m, arts, x, z, y, 4.4)
    return joint, parts


def mask(m):
    # dark channel inside the rim, a rolled lip all round, then the slope to the glass
    lip = ((-0.5, 9.5), (6.4, 9.5), (6.8, 4.6), (7.8, 2.9), (9.4, 2.2), (11.2, 2.9), (12.8, 5.2))
    fun = [ring(RIM[0] - 2 * o, RIM[1] - 2 * o, 4.5 if o > 6 else 3, y, 2.3) for o, y in lip]

    def back(dw, d):
        return [geo.Vector((p.x, geo.tube_y(p.x, p.z, 0, APEX, RADIUS) + d, p.z)) for p in ring(GLASS[0] + 2 * dw, GLASS[1] + 2 * dw, 5 + max(dw, 0), 0, 1.6)]

    fun += [back(1.6, -2.6), back(0.3, -1.4), back(0, 0.6), back(2.5, 1.5), back(8, 1.5)]
    fun.append(ring(RIM[0] + 1.0, RIM[1] + 1.0, 3, 46, 2.4))
    return geo.loft("funnel", fun, m["black"], cap0=False, cap1=False)


def case(m, arts):
    bezel, (joint, cover) = front(m), cover_parts(m, arts)
    return [lean(p) for p in (bezel, joint, *cover, mask(m))]


def tube(m):
    pair = geo.crt_face(GLASS[0] + 14, GLASS[1] + 14, RADIUS, APEX, 0, RASTER, m["screen"], m["tube"], 8, corner=2.0)
    return [lean(p) for p in pair]


def neck(m, arts, high=80):
    """Black turned foot on the shelf, ball socket up into the case."""
    y = PIVOT[1] + 16
    sl = math.degrees(math.atan((top(230) - top(150)) / 80))
    foot = turned("neckfoot", [(56, -3), (56, 2), (54, 4), (46, 6), (41, 11), (38.5, 20), (38, 32), (42, 42)], (0, y, top(y)), m["black"], 32)
    geo.move(foot, rot=(sl, 0, 0), about=(0, y, top(y)))
    ball = turned("ball", [(30, 20), (44, 30), (52, 42), (55, min(56, high - 1)), (55, high)], (0, y + 4, top(y)), m["black"], 32)
    return [foot, ball]


def display(m, arts):
    glass, edge = tube(m)
    return [*base(m, arts), *badge(m, arts), *neck(m, arts), *case(m, arts), edge], glass


# --- the version that comes apart: a unit of its own, `build.py -- alto_display <dir> --open` --------------------


def art(a):
    from machines.alto import art as alto_art

    return alto_art.artwork(a)


def open_art(a):
    from machines.alto import display_art as alto_display_art

    return alto_display_art.artwork(a)


def open_kit(a, arts):
    from machines.alto import display_open as alto_display_open

    return alto_display_open.kit(a, arts)
