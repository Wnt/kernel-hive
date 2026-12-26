"""CBM 610: the brown connector panel with everything on it, and the leads. x as in cbm610_case: seen from behind +x is on the left."""

import math

import commodore
import geo
from machines import cbm610_art as prints
from machines import cbm610_case as case

try:
    from mathutils import Vector
except ImportError:
    Vector = None

Y = case.PANEL
LEFT = (-1, 0, 0)
DIN_AT, IEC_AT, RCA_AT = (109.3, 24.0), (-58.4, 42.2), (-50.9, 20.2)
CASS, CART, IEEE = (47.0, 94.0, 7.0, 19.6), (-26.8, 43.4, 9.8, 30.6), (-138.0, -63.4, 6.4, 20.6)  # x0, x1, z0, z1
commodore.DIN.setdefault(5, [(q, q) for q in (0, -45, -90, -135, 180)])


def disc(r, x, z, y, n=24):
    return geo.xz([(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)], y)


def turn(name, rings, x, z, mat, n=24, cap=True):
    """Rings of (radius, distance behind the panel)."""
    return geo.loft(name, [disc(r, x, z, Y + d, n) for r, d in rings], mat, False, cap)


def put(m, arts, name, h, x, z, d=0.12):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (x, Y + d, z), LEFT, (0, 0, 1), m["decal"], rect)


def panel(m, arts):
    sheet = geo.box("panel", (377, 1.2, 65.2), (0, Y - 0.6, -0.9), m["panel"], 0.0)
    lip = geo.box("panellip", (377, 14.4, 1.1), (0, Y - 7.3, -1.0), m["panel"], 0.0)
    holes = [geo.box("t", (x1 - x0, 6, z1 - z0), ((x0 + x1) / 2, Y - 0.6, z0), None, 0) for x0, x1, z0, z1 in (CASS, CART, IEEE)]
    holes.append(geo.box("t", (53.6, 6, 12.4), (147.6, Y - 0.6, 14.4), None, 0))
    holes.append(geo.prism("t", geo.rrect(28.4, 20.6, 3.4, 3, *IEC_AT), "y", Y - 4, Y + 4, None))
    geo.cut(sheet, holes)
    o = [sheet, lip]
    o += [geo.cylinder("hole", 1.5, Y - 0.3, Y + 0.06, "y", m["void"], (-37.4, 20.0), 14)]  # GND: a bare hole on the 610
    for t, size, w, x, z in prints.REAR:
        rect, asp = arts["t" + t]
        hh = w / asp
        flat = 2.3 if t in ("sI", "s0") else 0.12
        o.append(geo.decal("d_t", w, hh, (x, Y + flat, z), LEFT, (0, 0, 1), m["decal"], rect))
    o.append(commodore.rounded(m, arts, "label610", 58, 28.6, 2.2, (75.5, Y + 0.16, 43.3), LEFT, (0, 0, 1)))
    o.append(geo.decal("p_fuse", 62, 15.4, (-151.2, Y + 0.16, 54.6), LEFT, (0, 0, 1), m["plate"], arts["label_fuse"][0]))
    return [*o, *reset(m), *rs232(m), *video(m), *mains(m), *audio(m), *switch(m), *fuse(m)]


def reset(m, x=175.6, z=44.6):
    nut = geo.prism("nut", [(x + 5.7 * math.cos(math.tau * (i + 0.5) / 6), z + 5.7 * math.sin(math.tau * (i + 0.5) / 6)) for i in range(6)], "y", Y, Y + 2.4, m["steel"], 0.4, 1)
    return [nut, turn("thread", [(3.6, 2), (3.6, 5.4), (3.0, 5.6)], x, z, m["steel"], 18), turn("resetbtn", [(2.7, 5), (2.7, 10.2), (2.2, 10.9)], x, z, m["red"], 18)]


def rs232(m, x=147.6, z=20.4):
    """25 holes in a black shell between two ears, set into the opening."""
    o = [geo.box("dflange", (53.4, 2, 12.0), (x, Y - 1.4, z - 6.0), m["black"], 0.3, 1)]
    a, b, h = 19.9, 18.6, 4.4
    body = [(-a, h), (a, h), (b, -h), (-b, -h)]
    tight = lambda q, y: geo.xz([(x + p * (1 - q / 20), z + r * (1 - q / 4.4)) for p, r in body], y)  # noqa: E731
    o.append(geo.loft("dshell", [tight(0, Y - 0.6), tight(0, Y + 5.0), tight(0.5, Y + 5.5)], m["black"]))
    geo.bevel(o[-1], 0.7, 2, 40)
    o.append(geo.face("dface", tight(1.0, Y + 5.56), (0, 1, 0), m["dface"]))
    for n, zz in ((13, 1.42), (12, -1.42)):
        for i in range(n):
            px = x - (i - (n - 1) / 2) * 2.76
            o.append(geo.face("pin", disc(0.7, px, z + zz, Y + 5.62, 10), (0, 1, 0), m["void"]))
    for s in (-1, 1):
        o.append(turn("ear", [(2.5, -0.4), (2.5, 1.2), (1.6, 1.3), (1.6, 0.2)], x + s * 23.52, z, m["black"], 16, False))
        o.append(geo.face("earhole", disc(1.6, x + s * 23.52, z, Y + 0.4, 12), (0, 1, 0), m["void"]))
    return o


def video(m):
    x, z = DIN_AT
    o = [turn("dinwell", [(8.9, 0.05), (8.7, 0.9), (7.4, 1.0)], x, z, m["black"], 28, False)]
    return [*o, *commodore.din(m, (x, Y + 1.0, z), "y", 5)]


def audio(m):
    x, z = RCA_AT
    return [turn("rcaflange", [(5.9, 0), (5.9, 1.0), (5.3, 1.8), (4.4, 1.9), (4.2, 0.2)], x, z, m["black"], 24, False),
            turn("rcafloor", [(4.3, 0.2)] * 2, x, z, m["void"], 24), turn("rcatip", [(3.3, 0.2), (3.3, 4.6), (2.6, 5.0), (1.5, 5.0), (1.5, 1)], x, z, m["black"], 20, False),
            turn("rcain", [(1.55, 1.2)] * 2, x, z, m["void"], 12)]  # fmt: skip


def mains(m):
    """IEC C14 inlet, screwed to the panel by its two ears."""
    x, z = IEC_AT
    ears = []
    for q in (0, 180):  # two ears joined to the body by straight flanks
        for t in range(-50, 51, 20):
            a = math.radians(q + t)
            ears.append((x + math.copysign(20.2, math.cos(a)) + 5.6 * math.cos(a), z + 5.6 * math.sin(a)))
        s = 1 if q == 0 else -1
        ears += [(x + s * 12.5, z + s * 11.7), (x - s * 12.5, z + s * 11.7)]
    o = [geo.prism("iecears", ears, "y", Y, Y + 1.5, m["black"], 0.3, 1)]
    geo.cut(o[0], [geo.prism("t", geo.rrect(27.8, 19.8, 3, 3, x, z), "y", Y - 4, Y + 4, None)])
    lp = lambda w, h, r, d: geo.xz(geo.rrect(w, h, r, 4, x, z), Y + d)  # noqa: E731
    o.append(geo.loft("iecrim", [lp(30.4, 23, 4, 0.2), lp(30.4, 23, 4, 3.4), lp(29.6, 22.2, 3.6, 4.1), lp(26.6, 18.6, 2.6, 4.1), lp(25.6, 17.4, 2.2, -11)], m["black"], False, True))
    o.append(geo.face("iecback", lp(25.6, 17.4, 2.2, -10.9), (0, 1, 0), m["black"]))
    for s in (-1, 1):
        o.append(geo.prism("ieccorner", [(x + s * 13.2, z - 9), (x + s * 8.8, z - 9), (x + s * 13.2, z - 4.6)], "y", Y - 11, Y + 2.0, m["black"]))
    for dx, dz in ((-7, 1.8), (7, 1.8), (0, -2.4)):  # earth below, as in 168852198237/06
        o.append(geo.box("blade", (2, 11, 4.4), (x + dx, Y - 5.4, z + dz - 2.2), m["steel"], 0.3, 1))
    for s in (-1, 1):
        o += case.screw(m, (x + s * 20, Y + 1.5, z), "+y", 2.9)
    return o


def switch(m, x=-104.4, z=39.8):
    lp = lambda w, h, r, d: geo.xz(geo.rrect(w, h, r, 2, x, z), Y + d)  # noqa: E731
    o = [geo.loft("swbezel", [lp(29.4, 13.4, 0.8, 0), lp(29.4, 13.4, 0.8, 1.7), lp(28.6, 12.6, 0.6, 2.2), lp(19.6, 11.2, 0.5, 2.2), lp(19.6, 11.2, 0.5, -2)], m["black"], False, True)]
    # +x is the ON end, on the left from behind: the photo shows OFF pressed in (298/09) or ON standing proud (168/03)
    pts = [(x + 9.5, Y - 1.5), (x + 9.5, Y + 6.2), (x + 8.2, Y + 6.8), (x + 1.0, Y + 3.4), (x - 7.6, Y + 1.8), (x - 9.5, Y + 1.2), (x - 9.5, Y - 1.5)]
    o.append(geo.prism("rocker", pts, "z", z - 5.3, z + 5.3, m["black"], 0.4, 2))
    return o


def fuse(m, x=-131.4, z=39.6):
    """A flat round cap with one screwdriver slot, in a wide collar."""
    cap = turn("fusecap", [(4.55, 3.4), (4.55, 5.2), (4.2, 5.5)], x, z, m["fusecap"], 26)
    tool = geo.box("t", (6.6, 3.0, 1.25), (0, 0, -0.62), None, 0)
    geo.cut(cap, [geo.move(tool, (x, Y + 5.9, z), (0, 38, 0))], m["void"])
    return [turn("fusebase", [(7.5, 0), (7.5, 4.3), (7.0, 4.9), (5.1, 4.9), (4.9, 3.6)], x, z, m["black"], 28), cap]


def contacts(m, x, z, n, y, w, up, gaps=()):
    """Edge of a circuit board with gold fingers on its upper side; x is the middle."""
    p = 3.96
    o = []
    x0 = x + n * p / 2
    cuts = [0, *gaps, n]
    for a, b in zip(cuts, cuts[1:], strict=False):  # key slots split the tongue
        o.append(geo.box("fill_tongue", ((b - a) * p - 0.9, 12, 1.6), (x0 - (a + b) / 2 * p, y - 6, z), m["pcb"], 0))
    for i in range(n):
        for dz in (1.62, -0.06):
            o.append(geo.box("fill_finger", (2.85, 9.4, 0.06), (x0 - (i + 0.5) * p, y - 4.8, z + dz), m["gold"], 0))
    return o


def behind(m):
    """What is seen through the openings: stand-ins, left out when the case opens."""
    o = [geo.box("fill_dark", (372, 1, 50), (0, Y - 44, 4), m["void"], 0), geo.box("fill_floor", (350, 42, 0.6), (0, Y - 23, 5.4), m["shield"], 0),
         geo.box("fill_board", (330, 26, 1.6), (0, Y - 26, 13.4), m["pcb"], 0)]
    o += contacts(m, 69.8, 13.4, 6, Y - 2.0, 0, 1, (2,)) + contacts(m, -99.4, 13.4, 12, Y - 2.0, 0, 1, (3, 9))
    # cartridge socket, 2 x 15, standing back from the panel
    x, z, y = 8.4, 23.2, Y - 9
    o.append(geo.box("fill_cartsocket", (42.5, 14, 8.6), (x, y - 7, z - 4.3), m["black"], 0.4, 1))
    o.append(geo.box("fill_cartslot", (39.4, 0.4, 1.9), (x, y + 0.1, z - 0.95), m["void"], 0))
    for i in range(15):
        for s in (-1, 1):
            o.append(geo.box("fill_spring", (1.1, 0.5, 1.7), (x + (i - 7) * 2.54, y + 0.15, z + s * 2.2 - 0.85), m["gold"], 0))
    return o


# --- leads -----------------------------------------------------------------------


def turned(name, rows, at, mat, n=16):
    """Rings of (radius, distance to the rear) round an axis along +y through `at`."""
    x, y, z = at
    return geo.loft(name, [geo.xz([(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)], y + d) for r, d in rows], mat)


def din_plug(m, at):
    """Straight moulded DIN plug with a ribbed grip: 257907692186/01 shows the lead that came with a B128."""
    x, y, z = at
    grip = [(8.0, 2.2), (8.6, 2.8)]
    for i in range(5):
        grip += [(8.6, 5 + i * 3), (8.1, 5.4 + i * 3), (8.1, 6.4 + i * 3), (8.6, 6.8 + i * 3)]
    grip += [(8.4, 23), (6.2, 25), (4.4, 26), (4.2, 34), (3.6, 34.4)]
    return [turned("sleeve", [(6.9, -3), (6.9, 3)], at, m["steel"]), turned("dinplug", grip, at, m["cable"])]


def phono(m, at):
    band = [(4.5, 1.2), (5.0, 1.6), (5.0, 12), (4.4, 13), (4.4, 15), (3.6, 17), (3.0, 24), (2.4, 24.4)]
    return [turned("phonoring", [(4.3, 0.2), (4.3, 5)], at, m["steel"]), turned("phono", band, at, m["cable"], 14), turned("phonoband", [(5.12, 9.4), (5.12, 11.4)], at, m["yellow"], 14)]


def c13(m, at):
    """Cord connector seated in the inlet; the cord leaves 55 mm behind it."""
    x, y, z = at
    rows = [(25.0, 16.8, 2.6, -8), (25.0, 16.8, 2.6, 5), (27.4, 20.4, 3.4, 5.4), (27.4, 20.4, 3.4, 18), (25.6, 18.6, 5, 25), (17, 15, 6, 36), (12, 12, 5.6, 39)]
    for i in range(4):
        rows += [(12, 12, 5.8, 40 + i * 4), (12, 12, 5.8, 42.4 + i * 4), (9.4, 9.4, 4.6, 42.8 + i * 4), (9.4, 9.4, 4.6, 43.8 + i * 4)]
    return [geo.loft("c13", [geo.xz(geo.rrect(w, h, r, 3, x, z), y + d) for w, h, r, d in rows], m["cable"])]


def schuko(m, at, heading):
    """Straight CEE 7/7 plug lying on the desk, cord from -x, pins to +x."""
    x, y, z = at
    ring = lambda r, d, n=24: [Vector((d, r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n))) for i in range(n)]  # noqa: E731
    body = [(4.4, -38), (5.6, -37), (6.4, -20), (9, -16), (15, -11), (18.2, -5), (18.8, 2), (18.8, 11), (18.2, 12)]
    o = [geo.loft("schuko", [ring(r, d) for r, d in body], m["cable"])]
    for s in (-1, 1):
        o.append(geo.cylinder("pin", 2.4, 12, 31, "x", m["steel"], (s * 9.5, 0), 12, 0))
        o.append(geo.box("earth", (13, 4.2, 1.0), (5, 0, s * 18.6 - 0.5), m["steel"], 0.2, 1))
    for ob in o:
        geo.move(ob, at, (0, 0, heading))
    return o


def leads(m, pc, mon, video_in, cord_out):
    """pc, mon: where the origins stand on the desk; video_in and cord_out: points on the monitor's rear, its own frame."""
    o = []
    a = (pc[0] + DIN_AT[0], pc[1] + Y + 1.0, pc[2] + DIN_AT[1])
    b = tuple(p + q for p, q in zip(mon, video_in, strict=True))
    o += [*din_plug(m, a), *phono(m, b)]
    r = 2.6
    side = mon[0] + 196
    o.append(geo.tube("videolead", [(a[0], a[1] + 32, a[2]), (a[0] + 2, a[1] + 44, a[2] - 5), (a[0] + 15, a[1] + 60, 9), (a[0] + 44, a[1] + 70, r + 0.6),
                                    (side - 22, a[1] + 74, r + 0.4), (side, a[1] + 104, r + 0.4), (side + 2, a[1] + 220, r + 0.4), (side - 6, b[1] - 10, r + 0.4),
                                    (side - 36, b[1] + 42, r + 1), (b[0] + 34, b[1] + 58, 26), (b[0] + 4, b[1] + 48, b[2] - 14), (b[0], b[1] + 32, b[2] - 0.6), (b[0], b[1] + 23, b[2])], r, m["cable"], 8, 5))  # fmt: skip
    c = (pc[0] + IEC_AT[0], pc[1] + Y + 0.5, pc[2] + IEC_AT[1])
    o += c13(m, c)
    q, left = 3.6, mon[0] - 200
    end = (left - 40, mon[1] + 300)
    o.append(geo.tube("mainslead", [(c[0], c[1] + 50, c[2]), (c[0] - 3, c[1] + 62, c[2] - 7), (c[0] - 17, c[1] + 75, 17), (c[0] - 50, c[1] + 82, q + 0.6),
                                    (left + 40, c[1] + 86, q + 0.2), (left + 2, c[1] + 116, q + 0.2), (left - 6, mon[1] + 130, q + 0.2), (left - 24, mon[1] + 205, q + 0.4), (end[0] + 2, end[1] - 58, 5), (end[0], end[1] - 20, 15.5), (end[0], end[1], 18.9)],
                      q, m["cable"], 8, 5))  # fmt: skip
    o += schuko(m, (end[0], end[1] + 34, 18.9), 90)
    d = tuple(p + s for p, s in zip(mon, cord_out, strict=True))
    e = (left, mon[1] + 412)
    o.append(turned("grommet", [(5.6, -0.5), (5.6, 1.6), (4.6, 2.4), (4.4, 12), (3.4, 12.4)], d, m["cable"]))
    o.append(geo.tube("monlead", [(d[0], d[1] + 6, d[2]), (d[0], d[1] + 16, d[2] - 1), (d[0] - 6, d[1] + 32, d[2] - 22), (d[0] - 24, d[1] + 48, 9), (d[0] - 52, d[1] + 64, 3.6),
                                  (e[0] + 36, e[1] - 28, 5), (e[0] + 12, e[1] - 5, 15.5), (e[0] - 2, e[1] + 9, 18.9)], 3.2, m["cable"], 8, 5))  # fmt: skip
    o += schuko(m, (e[0] - 27, e[1] + 34, 18.9), 135)
    return o
