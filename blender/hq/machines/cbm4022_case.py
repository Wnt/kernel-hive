"""Case of the Commodore 4022: lower case with its rear sockets, upper case with the two rails, the sunken deck and the panel, and the
black paper cover with its smoky window. Measures: cbm4022_layout.py."""

import math

import bits
import geo
from machines import cbm4022_layout as lay
from machines import cbm8032_kit as kit
from machines.cbm8050 import receptacle


def slab(name, x, y, z, mat, r=0.0, seg=1):
    """Box between two limits on each axis."""
    return geo.box(name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]), mat, r, seg)


def ring(inset, back, z, r, seg=6):
    """Outline of the case in plan: `inset` on the sides and the front, `back` at the rear."""
    pts = geo.rrect(lay.W - 2 * inset, lay.D - inset - back, max(r - inset * 0.4, 1.5), seg, 0, (inset - back) / 2)
    return [(x, y, z(y) if callable(z) else z) for x, y in pts]


# --- lower case --------------------------------------------------------------------------------


def lower(m, arts):
    s = lay.SKIN

    def lip(d):
        return lambda y: lay.seam(y) + d

    rings = [
        ring(11.0, 2.4, lay.FOOT, 9), ring(9.4, 1.2, lay.FOOT + 1.2, 9), ring(0.3, 0.2, lip(-0.6), 7), ring(0.8, 0.7, lip(-0.1), 7),
        ring(s, s, lip(-0.1), 6), ring(9.4 + s, 1.2 + s, lay.FOOT + 3.4, 8),
    ]  # fmt: skip
    ob = geo.loft("low", rings, m["case"])
    geo.cut(ob, [rear_hole(lay.INLET[0], lay.INLET[1], 28.6, 21), rear_hole(*lay.SWITCH, 13.6, 25)])
    geo.cut(ob, [geo.cylinder("c", 6.6, 140, 180, "y", None, lay.FUSE, 20), rear_hole(*lay.IEEE, 40, 15)])
    out = [ob, *rear(m, arts)]
    k = bits.Kit(arts["flat"], arts)
    for x in (-158, 158):
        for y in (-128, 128):
            k.at(x, y).tube([(7.6, 0), (8.2, 0.6), (8.2, 2.6)], "rubber", "z", 16)
        for y in (-143, 146):  # the four screws that hold the upper case
            k.at(x + math.copysign(9, x), y, lay.FOOT).tube([(4.0, -0.06), (4.0, 0.2)], "void", "z", 12)
    k.at()
    for x0, y0, n, dx, dy, w, d in ((-110, 92, 9, 6, 0, 2.4, 40), (-46, 92, 9, 6, 0, 2.4, 40), (18, 92, 9, 6, 0, 2.4, 40), (104, 66, 9, 0, 6, 34, 2.4), (-110, -84, 5, 6, 0, 2.4, 34)):  # air slots, after the MX-80's
        for i in range(n):
            k.box(w, d, 0.1, "void", x=x0 + dx * i, y=y0 + dy * i, z=lay.FOOT - 0.07, floor=True)
    out.append(k.make("bits_foot", m["print"]))
    return out


def rear_hole(x, z, w, h):
    return geo.box("c", (w, 24, h), (x, 158, z - h / 2), None, 0)


def rear(m, arts):
    y = lay.D / 2 - 0.7
    out = [*kit.inlet(m, lay.INLET[0], y, lay.INLET[1], m["black"], "steel2"), *kit.fuse(m, lay.FUSE[0], y, lay.FUSE[1], 20), *kit.rocker(m, lay.SWITCH[0], y, lay.SWITCH[1])]
    cx, cz = lay.IEEE
    pts = [(-28.2, -9.0), (28.2, -9.0), (28.2, 9.0), (-28.2, 9.0)]
    out.append(geo.prism("flange", [(cx + a, cz + b) for a, b in kit.round_poly(pts, [2] * 4, 3)], "y", y - 0.4, y + 1.6, m["steel2"], 0.3, 1))
    out += receptacle(m, cx, cz, y + 1.2, y + 9.4, m["black"])
    for s in (-1, 1):
        out.append(kit.lathe("post", [(4.6, y + 1), (4.6, y + 7), (4.2, y + 7.6), (2.6, y + 7.6), (2.4, y + 3)], cx + s * 23.5, cz, m["steel2"], 6))
    k = bits.Kit(arts["flat"], arts)
    x, z, w, h = lay.PLATE_AT
    q = lay.D / 2 - 0.55
    k.at().quad([(x + w / 2, q, z - h / 2), (x - w / 2, q, z - h / 2), (x - w / 2, q, z + h / 2), (x + w / 2, q, z + h / 2)], "plate")
    out.append(k.make("bits_rear", m["print"]))
    return out


# --- upper case --------------------------------------------------------------------------------


def vent(sx, x0, y0, y1, n):
    """Blind slots over the rail and down its side."""
    out, pitch = [], (y1 - y0) / (n - 0.5)
    e, top = 1.5, lay.H
    w = lay.W / 2 - lay.TOP
    r = lay.EDGE - e
    bow = [(w - e - r + r * math.cos(math.radians(a)), top - e - r + r * math.sin(math.radians(a))) for a in range(90, -1, -18)]
    low = lay.W / 2 - lay.TOP * (lay.VENT_LOW - 33) / (lay.H - 33) - e
    prof = [(abs(x0), top + 5), (abs(x0), top - e), *bow, (low, lay.VENT_LOW), (low + 9, lay.VENT_LOW), (low + 9, top + 5)]
    for i in range(n):
        y = y0 + i * pitch
        out.append(geo.prism("c", [(sx * x, z) for x, z in prof], "y", y, y + pitch * 0.46, None))
    return out


def upper(m, arts):
    s, t, e = lay.SKIN, lay.TOP, lay.EDGE

    def foot(y):
        return lay.seam(y) + 0.5

    outer = [ring(0.6, 0.6, foot, 7), ring(0, 0, lambda y: foot(y) + 0.6, 7)]
    outer += [ring(t + q, 1 + q, lay.H - e + e * math.sin(math.acos(1 - q / e)), 8) for q in (e * (1 - math.cos(math.radians(a))) for a in (0, 18, 36, 54, 72, 90))]
    ob = geo.loft("up", outer, m["case"])
    geo.cut(ob, [geo.loft("c", [ring(s, s, 20, 6), ring(s, s, 40, 6), ring(t + s, 1 + s, lay.H - e, 6), ring(t + s + 1.5, 2.5 + s, lay.H - s, 6)], None)])
    x0, x1, _, y1 = lay.OPEN
    z0 = lay.FRAME[0]
    notch = geo.rrect(x1 - x0 + 1.0, 60, [4.5, 0.01, 0.01, 4.5], 4, (x0 + x1) / 2, z0 + 30 - 0.5)
    geo.cut(ob, [geo.prism("c", notch, "y", -190, y1 + 0.6, None)])
    geo.cut(ob, [slab("c", lay.RAIL, (y1 - 1, 190), (lay.DECK - 2.6, 130), None)])
    geo.cut(ob, vent(1, *lay.VENT_R) + vent(-1, *lay.VENT_L))
    p0, p1, p2, p3 = lay.PANEL
    geo.cut(ob, [slab("c", (p0, p1), (p2, p3), (lay.H - 1.3, 120), None)])
    kx, ky, kw, kd = lay.KEY
    geo.cut(ob, [slab("c", (kx - kw / 2 - 0.4, kx + kw / 2 + 0.4), (ky - kd / 2 - 0.4, ky + kd / 2 + 0.4), (80, 120), None)])
    ky, kz = lay.SHAFT
    geo.cut(ob, [geo.cylinder("c", lay.KNOB[4] + 1.6, 180, 200, "x", None, (ky, kz), 24)])
    holes = [geo.cylinder("c", 2.0, 150, 175, "y", None, (x, lay.GRID), 10) for x in lay.REST]
    geo.cut(ob, holes)
    return [ob, *deck(m), *frame(m, arts), *panel(m, arts)]


def deck(m):
    """Sunken deck behind the cover with the walls of the rails, and the walls that close the rails at the cover."""
    c = m["case"]
    (a, b), (x0, x1, _, y1), z = lay.RAIL, lay.OPEN, lay.DECK
    y2 = lay.D / 2 - 1.3
    lip = [(y2, z - 2.4), (y2, z - 1.0), (y2 - 1.0, z), (y1 - 1, z), (y1 - 6, z - 1.0), (y1 - 9.6, z - 3.6), (y1 - 11, z - 5.6), (y1 - 9.0, z - 6.2), (y1 - 6.4, z - 4.0), (y1 - 2, z - 2.4)]
    out = [geo.prism("up_deck", lip, "x", a - 1.5, b + 1.5, c)]
    top = lay.H - 1.2
    for x, q in ((a, -1), (b, 1)):
        out.append(slab("up_wall", sorted((x, x + q * 2.0)), (y1 + 0.6, y2), (z - 2.4, top), c))
    for x, q in ((x0 - 0.5, -1), (x1 + 0.5, 1)):
        out.append(slab("up_wall", sorted((x, x + q * 2.0)), (-150, y1 + 2.4), (64, top), c))
    for x in ((x0 - 2.5, a), (b, x1 + 2.5)):  # the steps between
        out.append(slab("up_wall", x, (y1 + 0.6, y1 + 2.6), (z - 8, top), c))
    return out


def front_y(z):
    """Face of the front wall at height z."""
    return -lay.D / 2 + lay.TOP * (z - lay.SEAM[0] - 1) / (lay.H - lay.EDGE - lay.SEAM[0] - 1)


def frame(m, arts):
    """The light frame of the badge in the notch of the front, and the badge."""
    x0, x1 = lay.OPEN[:2]
    z0, z1 = lay.FRAME
    pts = geo.rrect(x1 - x0, z1 - z0, [4.0, 0.6, 0.6, 4.0], 4, (x0 + x1) / 2, (z0 + z1) / 2)

    def loop(d, inset, less=0.0):  # `less` lowers the upper edge: behind it the front of the cover dives in as it opens
        cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        return [(cx + (x - cx) * (1 - 2 * inset / (x1 - x0)), front_y(z) + d, cz + (z - cz) * (1 - 2 * inset / (z1 - z0)) - (less if z > cz else 0)) for x, z in pts]

    ob = geo.loft("up_frame", [loop(3.4, 0, 9.0), loop(1.2, 0, 3.6), loop(0.2, 0, 0.6), loop(-0.4, 0.6)], m["case"])
    b0, b1, c0, c1 = lay.BADGE
    f = front_y
    geo.cut(ob, [geo.hull("c", [(b0, f(c0) - 6, c0), (b1, f(c0) - 6, c0), (b1, f(c0) + 0.4, c0), (b0, f(c0) + 0.4, c0)], [(b0, f(c1) - 6, c1), (b1, f(c1) - 6, c1), (b1, f(c1) + 0.4, c1), (b0, f(c1) + 0.4, c1)], None)])
    k = bits.Kit(arts["flat"], arts)
    k.at().quad([(b0, f(c0) + 0.3, c0), (b1, f(c0) + 0.3, c0), (b1, f(c1) + 0.3, c1), (b0, f(c1) + 0.3, c1)], "strip")
    return [ob, k.make("bits_strip", m["print"])]


def panel(m, arts):
    """Black panel on the right rail, cut out round the button."""
    p0, p1, p2, p3 = lay.PANEL
    kx, ky, kw, kd = lay.KEY
    u0, v0, u1, v1 = arts["panel"][0]
    k = bits.Kit(arts["flat"], arts)
    k.at()
    xs, ys = [p0, kx - kw / 2 - 0.4, kx + kw / 2 + 0.4, p1], [p2, ky - kd / 2 - 0.4, ky + kd / 2 + 0.4, p3]
    z = lay.H - 1.15

    def uv(x, y):  # the sheet holds the panel turned a quarter to the left: its top lies to the left
        return (u0 + (u1 - u0) * (p3 - y) / (p3 - p2), v0 + (v1 - v0) * (x - p0) / (p1 - p0))

    for i in range(3):
        for j in range(3):
            if i == j == 1:
                continue
            q = [(xs[i], ys[j]), (xs[i + 1], ys[j]), (xs[i + 1], ys[j + 1]), (xs[i], ys[j + 1])]
            n = k._add([(x, y, z) for x, y in q])
            k.poly([n, n + 1, n + 2, n + 3], [uv(*p) for p in q])
    k.box(19, 19, 5, "black", x=kx, y=ky, z=84)
    return [k.make("bits_panel", m["print"])]


def key(m, arts):
    """The paper feed button: a light cap with a window for the lamp."""
    x, y, w, d = lay.KEY
    lx, ly, lw, ld = lay.LAMP
    ob = slab("key", (x - w / 2, x + w / 2), (y - d / 2, y + d / 2), (91, lay.H + 2.6), m["key"], 0.9, 2)
    geo.cut(ob, [slab("c", (lx - lw / 2, lx + lw / 2), (ly - ld / 2, ly + ld / 2), (lay.H + 1.4, 120), None)])
    return ob


def lamp(m):
    x, y, w, d = lay.LAMP
    return slab("lens", (x - w / 2 + 0.05, x + w / 2 - 0.05), (y - d / 2 + 0.05, y + d / 2 - 0.05), (lay.H + 1.45, lay.H + 2.3), m["lens"], 0.2, 1)


# --- paper cover -------------------------------------------------------------------------------


def cover(m):
    """Black cover that folds down over the front, with the smoky window that reaches its rear edge."""
    x0, x1, _, y1 = lay.OPEN
    e, s = lay.EDGE, 2.4
    yf = front_y(lay.H - e)
    zl = lay.FRAME[1] + 0.7
    bow = [(yf + e - e * math.cos(math.radians(a)), lay.H - e + e * math.sin(math.radians(a))) for a in range(0, 91, 15)]
    inn = [(yf + e - (e - s) * math.cos(math.radians(a)), lay.H - e + (e - s) * math.sin(math.radians(a))) for a in range(90, -1, -30)]
    f = front_y(zl)  # a skirt goes down behind the frame, so that the joint shows no light
    prof = [(f + 5.4, 84), (f + 5.4, 73.5), (f + 3.9, 73.5), (f + 3.9, zl), (f, zl), *bow, (y1, lay.H), (y1, lay.H - s), *inn]
    ob = geo.prism("cover", prof, "x", x0, x1, m["cover"], 0.5, 1)
    a, b, c = lay.PANE
    geo.cut(ob, [slab("c", (a, b), (c, y1 + 9), (90, 120), None)])
    out = [ob]
    for x, q in ((a, -1), (b, 1)):  # cheeks of the window
        out.append(slab("cover_rib", sorted((x, x + q * 1.8)), (c, y1), (lay.H - 5.6, lay.H - 0.3), m["cover"]))
    out.append(slab("cover_rib", (a, b), (c - 1.8, c), (lay.H - 4.4, lay.H - 0.3), m["cover"]))
    for x, q in ((x0 + 1, 1), (x1 - 1, -1)):  # hinge ears
        ear = [(lay.HINGE[0] - 5, lay.H - 1.5), (lay.HINGE[0] - 4, lay.HINGE[1] - 3), (lay.HINGE[0] + 4, lay.HINGE[1] - 3), (lay.HINGE[0] + 8, lay.H - 1.5)]
        out.append(geo.prism("cover_rib", ear, "x", *sorted((x, x + q * 2.4)), m["cover"]))
    z0, z1 = lay.PANE_Z
    k = bits.Kit({"smoke": (0.5, 0.5)})
    k.at()
    for d, flip in ((0.0, False), (-1.8, True)):
        n = k._add([(a, c, z0 + d), (b, c, z0 + d), (b, y1, z1 + d), (a, y1, z1 + d)])
        k.poly([n + 3, n + 2, n + 1, n] if flip else [n, n + 1, n + 2, n + 3], "smoke")
    n = k._add([(a, y1, z1 - 1.8), (b, y1, z1 - 1.8), (b, y1, z1), (a, y1, z1)])
    k.poly([n + 1, n, n + 3, n + 2], "smoke")
    out.append(k.make("cover_pane", m["smoke"], 25))
    return out


def knob(m):
    """Ribbed black knob on the shaft of the pin wheels."""
    x0, x1, x2, r, g = lay.KNOB
    y, z = lay.SHAFT
    n, pts = 48, []
    for i in range(n):
        for f, q in ((0.0, r - 0.9), (0.25, r), (0.55, r), (0.8, r - 0.9)):
            t = math.tau * (i + f) / n
            pts.append((y + q * math.cos(t), z + q * math.sin(t)))
    wheel = geo.prism("knob", pts, "x", x1, x2 - 0.8, m["knob"])
    return [wheel, geo.cylinder("knob", g, x0 - 5, x1 + 0.2, "x", m["knob"], (y, z), 24), geo.cylinder("knob", r - 2.0, x2 - 1, x2, "x", m["knob"], (y, z), 36, 0.4),
            geo.cylinder("knob", 3.0, x2 - 0.2, x2 + 0.6, "x", m["steel"], (y, z), 14)]  # fmt: skip


def rest(m):
    """Wire paper rest: six long wires welded to cross wires. Each leads from under the window over the bar, bends down behind the case and runs on as the flat part."""
    c, r = m["wire"], lay.WIRE
    y0, z0 = lay.BAR
    g, (g0, g1, g2), (uy, uz) = lay.GRID, lay.GRID_Y, lay.UP
    out = []
    for i, x in enumerate(lay.WIRES):
        path = [(x, 26, 80), (x, 38, 87.5), (x, 50, 90.2), (x, 110, 94.6), (x, y0 - 6, z0 - 2.6), (x, y0, z0 - 1.2), (x, y0 + 5, z0 - 8), (x, g0 - 5, g + 8), (x, g0, g + 0.6), (x, g0 + 8, g), (x, g2 - 8, g)]
        path += [(x, g2, g + 0.6), (x, g2 + 3.6, g + 6), (x, uy, uz - 8), (x, uy + 0.4, uz - (4.6 if i in (0, 5) else 0))] if i in (0, 2, 3, 5) else [(x, g2, g)]
        out.append(geo.tube("rest", path, r, c, 6, 3))
    a, b = lay.REST
    for y, z in ((y0, z0 - 3.4), (g1, g - 2.2), (g2, g - 2.2)):
        out.append(geo.cylinder("rest", r, a - 2, b + 2, "x", c, (y, z), 6))
    out.append(geo.cylinder("rest", r, a + 5, b - 5, "x", c, (uy + 0.4, uz), 6))
    for x, q in ((a, 1), (b, -1)):  # rounded corners of the upturned end
        out.append(geo.tube("rest", [(x, uy + 0.4, uz - 5), (x + q * 0.7, uy + 0.4, uz - 2.4), (x + q * 2.4, uy + 0.4, uz - 0.7), (x + q * 5.2, uy + 0.4, uz)], r, c, 6, 3))
    for x in (a, b):  # the two ends that stand in the holes of the case
        out.append(geo.cylinder("rest", r, 156, g0 + 2, "y", c, (x, g), 6))
    return out
