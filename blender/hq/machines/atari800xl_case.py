"""Atari 800XL: the mouldings of the case and the aluminium keys of the function strip.
Millimetres; x = 0 the middle, y = 0 the front face and 212 the rear corners, z = 0 the rim of the underside (the raised
field under it reaches to -4.2, the feet to -5.8). Sizes and their sources: atari800xl.sources.md."""

import math

import geo

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW, D, WALL = 190.2, 212.0, 2.5
DECK_Y = 132.0  # where the charcoal deck meets the cream field
Z0, Z1, Z2 = 28.5, 54.0, 54.0  # top of the deck in front, at the cream field, top of the case at the rear
TILT = math.degrees(math.atan2(Z1 - Z0, DECK_Y))
PANEL_Y = 207.0  # the sunk connector panel at the rear
SEAM = ((-9.0, 14.9), (4.0, 14.9), (76.0, 21.5), (230.0, 20.9))
PORTS = (77.4, 145.6, 23.7)  # controller panel on the right flank: y from, to, top
LIP = 185.8


def deck(y):
    return Z0 + (Z1 - Z0) * y / DECK_Y


def top(y):
    return deck(y) if y <= DECK_Y else Z1 + (Z2 - Z1) * (y - DECK_Y) / (205.5 - DECK_Y)


def planes(rear=D):
    """The outside of the closed case as planes (point, outward normal): it is convex."""
    def tri(a, b, c, out):
        a, b, c = Vector(a), Vector(b), Vector(c)
        n = (b - a).cross(c - a).normalized()
        return a, n if n.dot(Vector(out)) > 0 else -n

    p = [(Vector((0, 0, 0)), Vector((0, 0, -1))), (Vector((0, 0, 0)), Vector((0, -1, 0))), (Vector((0, rear, 0)), Vector((0, 1, 0)))]
    p.append(tri((0, 0, Z0), (1, 0, Z0), (0, DECK_Y, Z1), (0, 0, 1)))
    p.append(tri((0, DECK_Y, Z1), (1, DECK_Y, Z1), (0, 205.5, Z2), (0, 0, 1)))
    p.append(tri((0, 205.5, Z2), (1, 205.5, Z2), (0, D, 48.6), (0, 1, 1)))
    p.append(tri((0, 0, 8.4), (1, 0, 8.4), (0, 8.4, 0), (0, -1, -1)))
    p.append(tri((0, D, 5), (1, D, 5), (0, 205, 0), (0, 1, -1)))
    for s in (-1, 1):
        p.append((Vector((s * HW, 0, 0)), Vector((s, 0, 0))))
        p.append(tri((s * 184.8, 0, 0), (s * HW, 4, 0), (s * 184.8, 0, 9), (s, -1, 0)))
        p.append(tri((s * 183, D, 0), (s * HW, 206.5, 0), (s * 183, D, 9), (s, 1, 0)))
        p.append(tri((s * 184.7, 0, Z0), (s * 184.7, DECK_Y, Z1), (s * HW, DECK_Y, 48.6), (s, 0, 1)))
        p.append(tri((s * 184.7, DECK_Y, Z1), (s * 184.7, 205.5, Z2), (s * HW, DECK_Y, 48.6), (s, 0, 1)))
        p.append(tri((s * HW, 0, 18), (s * HW, 9, 18), (s * 187.0, 0, 5.5), (s, 0, -1)))
        p.append(tri((s * 187.0, 0, 5.5), (s * 187.0, 9, 5.5), (s * 180.8, 0, 0), (s, 0, -1)))
    return p


def convex(name, cutters, mat, inset=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=900)
    for co, no in cutters:
        r = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=co - no * inset, plane_no=no, clear_outer=True)
        edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            bmesh.ops.edgeloop_fill(bm, edges=edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    return geo._link(name, bm, mat)


def body(name, mat):
    ob = convex(name, planes(), mat)
    geo.bevel(ob, 0.7, 1, 20)
    return ob


def below(gap, x0=-300, x1=300, bump=False):
    """Everything under the parting line (minus `gap`), between two planes across."""
    s = [(y, z + gap) for y, z in SEAM]
    if bump:
        a, b, h = PORTS
        g = -gap  # the panel's slits are as wide as the seam
        at = lambda y: 21.5 + gap - (y - 76) * 0.6 / 154  # noqa: E731
        s = [*s[:3], (a + g, at(a)), (a + g, h + gap), (b - g, h + gap), (b - g, at(b)), s[3]]
    return geo.prism("t", [(230, -60), (-9, -60), *s], "x", x0, x1, None)


WELL = (-169.7, 126.5, 43.4, 119.8)
SPACE = (-112.0, 64.0, 24.6)
STRIP = (144.4, 166.3, 181.6, 131.4)  # function keys from, smoked strip from, to; rear end
SLOT = (-38.2, 38.2, 143.3, 168.0)
BADGE = (-166.1, -116.5, 142.6, 151.6)


def rear_slots():
    """(middle, blind) of the 46 slots in the rear edge."""
    return [((i - 22.5) * 7.57, i in (0, 45)) for i in range(46)]


def side_slots():
    return [(137.4 + 7.42 * i, i == 8) for i in range(9)]


def well():
    a, b, c, d = WELL
    e, f, g = SPACE
    return [(a, c), (e, c), (e, g), (f, g), (f, c), (b, c), (b, d), (a, d)]


def vents(ob, m):
    t = [geo.box("t", (3.7, 12, 12), (x, 203.9 + 6, 46.2), None, 0) for x, blind in rear_slots() if not blind]
    for s in (-1, 1):
        t += [geo.box("t", (12, 3.9, 12), (s * (182.9 + 6), y, 46.2), None, 0) for y, blind in side_slots() if not blind]
    geo.cut(ob, t)
    # the blind ones are only sunk into the chamfer
    lo, hi = 46.2, 55.5
    b = [geo.prism("t", [(213.0, lo), (213.0, hi), (201.8, hi), (210.7, 48.1), (210.7, lo)], "x", x - 1.85, x + 1.85, None) for x, blind in rear_slots() if blind]
    for s in (-1, 1):
        b += [geo.prism("t", [(s * 191.0, lo), (s * 191.0, hi), (s * 181.45, hi), (s * 188.95, 48.15), (s * 188.95, lo)], "y", y - 1.95, y + 1.95, None) for y, blind in side_slots() if blind]
    geo.cut(ob, b)


def upper(m):
    """(cream moulding, charcoal deck), both hollow."""
    ob = body("upper", m["case"])
    geo.cut(ob, [below(0.15, -300, 188.0)])
    geo.cut(ob, [below(0.15, 187.9, 300, True)])
    geo.cut(ob, [geo.box("t", (2 * LIP, 30, 60), (0, 216, -26), None, 0)])
    geo.cut(ob, [convex("in", planes(), None, WALL)])
    ledge = geo.box("ledge", (2 * LIP - 1, 5, 1.6), (0, 207.3, 34.02), m["case"], 0)
    # the charcoal moulding: deck, front face, sloping flanks
    line = [(-9, 13.0), (4.0, 13.0), (4.0, 24.4), (DECK_Y, 48.5), (DECK_Y, 80), (-9, 80)]
    ob, dk = geo.part(ob, geo.prism("t", line, "x", -300, 300, None))
    dk.name = "deck"
    dk.data.materials.clear()
    dk.data.materials.append(m["deck"])
    geo.cut(dk, [geo.box("t", (500, 0.5, 60), (0, DECK_Y, 30), None, 0)])  # hairline to the cream part
    geo.cut(dk, [geo.prism("t", well(), "z", 10, 80, None)])
    a, b, c, e = STRIP
    lid = lambda d0, d1, z0: [(-3, z0), (4, z0), (4, deck(4) - d0), (e, deck(e) - d0), (e, deck(e) + d1), (-3, deck(-3) + d1)]  # noqa: E731
    geo.cut(dk, [geo.prism("t", lid(5, 5, 21.2), "x", a, b, None)])
    geo.cut(dk, [geo.prism("t", [(-3, 21.8), (0.9, 21.8), (0.9, deck(0.9) - 0.9), (e, deck(e) - 0.9), (e, 80), (-3, 80)], "x", b - 0.1, c, None)])
    vents(ob, m)
    a, b, c, d = SLOT
    geo.cut(ob, [geo.prism("t", geo.rrect(b - a, d - c, 1.6, 3, 0, (c + d) / 2), "z", 40, 70, None)])
    a, b, c, d = BADGE
    k = geo.box("t", (b - a, d - c, 9), ((a + b) / 2, (c + d) / 2, top(147) - 0.7), None, 0)
    geo.cut(ob, [k])
    return [ob, ledge], [dk]


def lower(m):
    ob = body("lower", m["case"])
    geo.cut(ob, [geo.prism("t", [(LIP, 230), (LIP, D + 0.1), (184.7, D + 0.1), (179.3, PANEL_Y), (-179.3, PANEL_Y), (-184.7, D + 0.1), (-LIP, D + 0.1), (-LIP, 230)], "z", -20, 80, None)])
    # above the parting line, but for the connector panel at the rear and the one for the controllers
    front = 204.6
    line = [(y, z - 0.15) for y, z in SEAM[:3]] + [(front, 20.8)]
    geo.cut(ob, [geo.prism("t", [*line, (front, 90), (-9, 90)], "x", -300, 188.0, None)])
    a, b, h = PORTS
    bump = [*line[:3], (a + 0.15, 21.3), (a + 0.15, h - 0.15), (b - 0.15, h - 0.15), (b - 0.15, 21.0), line[3]]
    geo.cut(ob, [geo.prism("t", [*bump, (front, 90), (-9, 90)], "x", 187.9, 300, None)])
    geo.cut(ob, [geo.box("t", (500, 40, 60), (0, 215, 33.85), None, 0)])
    for s in (-1, 1):
        geo.cut(ob, [geo.box("t", (40, 30, 30), (s * (LIP - 0.15 + 20), 219, 20.8), None, 0)])
    room = [q for q in planes(204.5 + WALL)]
    geo.cut(ob, [convex("in", room, None, WALL)])
    geo.cut(ob, [geo.box("t", (30, b - a, 30), (183.2 + 15, (a + b) / 2, 1.2), None, 0)])  # room for the controller panel
    geo.cut(ob, [geo.box("t", (342.4, 181, 8), (0, 103, -2), None, 0)])  # the raised field takes the place of this floor
    geo.cut(ob, rear_bottom())
    return [ob, field(m), joypanel(m)]


def joypanel(m):
    """Upright panel of the controller ports: it runs down to the lower edge, clear of the slanting flank."""
    a, b, h = PORTS
    x = HW - 0.7
    s = [(x, h - 0.15), (x, 3.6), (186.4, 0.7), (183.3, 0.7), (183.3, 3.0), (x - WALL, 5.0), (x - WALL, h - 0.15)]
    ob = geo.prism("joypanel", s, "y", a + 0.18, b - 0.18, m["case"])
    geo.bevel(ob, 0.25, 1, 40)
    return ob


# --- underside -----------------------------------------------------------------------------

FIELD = (171.0, 12.8, 193.2)
LOW = -4.2
SCREWS = ((177.7, 197.6), (-177.7, 197.6), (178.6, 16.8), (-178.6, 16.8), (81.2, 12.4), (-81.2, 12.4))
FEET = ((154.2, 180.2), (-154.2, 180.2), (155.0, 24.5), (-155.0, 24.5))
COVER = (2.4, 95.8, 16.4)  # expansion connector: from, to, top
LABEL = (-39.8, 40.4, 82.8, 131.4)


def bottom_slots():
    """Cutters of the raised field: the slots go through it and run out as grooves over its sloping edge into the rim."""
    hi, lo = 6.0, LOW - 3
    out = [geo.box("t", (40.4, 3.9, hi - lo), (s * 125.6, 161.9 - 7.5 * i, lo), None, 0) for s in (-1, 1) for i in range(10)]
    g = LOW + 1.8  # floor of the grooves
    for s in (-1, 1):
        prof = [(s * 163.1, lo), (s * 175.4, lo), (s * 175.4, g), (s * 168.5, g), (s * 168.5, hi), (s * 163.1, hi)]
        out += [geo.prism("t", prof, "y", 161.9 - 7.37 * i - 1.75, 161.9 - 7.37 * i + 1.75, None) for i in range(17)]
    front = [(19.8, lo), (8.4, lo), (8.4, g), (13.4, g), (13.4, hi), (19.8, hi)]
    for x0, n, step, prof in ((142.5, 8, 7.55, front), (72.2, 20, 7.55, front), (-88.8, 7, 7.55, front)):
        out += [geo.prism("t", prof, "x", x0 - step * i - 1.8, x0 - step * i + 1.8, None) for i in range(n)]
    return out


def rear_bottom():
    """The long slots along the rear run right over the step, through the raised floor and the rim behind it."""
    return [geo.box("t", (3.7, 15.6, 30), (x, 194.2, -20), None, 0) for x in (*(133.2 - 7.5 * i for i in range(6)), *(2.4 - 7.46 * i for i in range(19)))]


def field(m):
    w, y0, y1 = FIELD
    lp = lambda i, z: geo.xy(geo.rrect(2 * (w - i), y1 - y0 - 2 * i, 0.8, 1, 0, (y0 + y1) / 2), z)  # noqa: E731
    ob = geo.loft("field", [lp(5.2, WALL), lp(-1.5, WALL), lp(-1.5, 0.3), lp(-4.2, 0.02), lp(-0.4, LOW + 0.5), lp(0.2, LOW)], m["case"], True, True)
    geo.cut(ob, [geo.box("t", (2 * w - 10.6, y1 - y0 - 10.6, 20), (0, (y0 + y1) / 2, LOW + WALL), None, 0)])
    geo.cut(ob, bottom_slots())
    geo.cut(ob, rear_bottom())
    a, b, c, d = LABEL
    geo.cut(ob, [geo.box("t", (b - a, d - c, 4), ((a + b) / 2, (c + d) / 2, LOW - 3.5), None, 0)])
    geo.cut(ob, [geo.cylinder("t", 5.6, LOW - 2, LOW + 1.0, "z", None, q, 20) for q in FEET] + [geo.cylinder("t", 3.4, LOW - 2, 6, "z", None, (-157.3, 49.3), 18)])
    return ob


def underside(m, low):
    p = []
    for ob in low[:2]:
        geo.cut(ob, [geo.cylinder("t", 3.7, -12, 1.7, "z", None, q, 18) for q in SCREWS])
    for x, y in SCREWS:
        p.append(geo.cylinder("screw", 3.0, 0.5, 2.6, "z", m["steel"], (x, y), 14))
        p += [geo.face("cross", [(x + a * u, y + b * v, 0.45 - e) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, -1), m["void"]) for u, v, e in ((1.7, 0.4, 0), (0.4, 1.7, 0.02))]
    for q in FEET:
        p.append(geo.cylinder("foot", 4.9, LOW - 1.6, LOW + 1.4, "z", m["rubber"], q, 18))
    p.append(geo.box("fill_dark", (341, 190, 0.4), (0, 108, 2.55), m["void"], 0))
    return p


# --- what is set into the upper half -------------------------------------------------------


def aluminium(m):
    """Six function keys, the two spring flaps of the cartridge slot and the room under them."""
    p = []
    x0, x1, _, _ = STRIP
    a, b = x0 + 2.2, x1 - 0.7
    rows = [(130.6, 119.9), *((118.4 - 18.5 * i, 118.4 - 18.5 * i - 17.3) for i in range(5))]
    for i, (y1, y0) in enumerate(rows):
        k = geo.prism("alu", [(y0, deck(y0) - 4), (y1, deck(y1) - 4), (y1, deck(y1) + 0.45), (y0, deck(y0) + 0.45)], "x", a, b, m["alu"])
        geo.bevel(k, 0.4, 1)
        p.append(k)
    k = geo.prism("alu", [(-0.5, 21.7), (4, 21.7), (24.1, deck(24.1) - 4), (24.1, deck(24.1) + 0.45), (-0.5, deck(-0.5) + 0.45)], "x", a, b, m["alu"])
    geo.bevel(k, 0.8, 2)
    p.append(k)
    x0, x1, y0, y1 = SLOT
    mid = 152.0
    for n, a, b, za, zb in (("flapfront", y0 - 1, mid - 0.15, 3.0, 3.4), ("flaprear", mid + 0.15, y1 + 1, 3.4, 3.0)):
        q = geo.hull(n, [(x0 - 1, a, top(a) - za - 0.8), (x1 + 1, a, top(a) - za - 0.8), (x1 + 1, b, top(b) - zb - 0.8), (x0 - 1, b, top(b) - zb - 0.8)],
                     [(x0 - 1, a, top(a) - za), (x1 + 1, a, top(a) - za), (x1 + 1, b, top(b) - zb), (x0 - 1, b, top(b) - zb)], m["alu"])  # fmt: skip
        p.append(q)
    return [*p, *cartridge_room(m)]


def cartridge_room(m):
    """Stand-in for the guide on the main board: a dark shaft and on its floor the block with the slot of the connector."""
    x, y0, y1, z0, z1 = 40.6, 141.6, 170.0, 24.6, 47.6
    r = lambda z: [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)]  # noqa: E731
    out = geo.loft("fill_shaft", [r(z1), r(z0)], m["void"], False, True)
    big = max(out.data.polygons, key=lambda f: f.area)  # its floor
    if big.normal.z < 0:
        out.data.flip_normals()
    block = geo.box("fill_lip", (54.6, 14.0, 4.0), (0, 156, z0), m["case"], 0.4, 1)
    geo.cut(block, [geo.box("t", (41.0, 2.4, 20), (0, 156, z0 + 1), None, 0)], m["void"])
    return [out, block]


def controls(top, at):
    """Power lamp and the two flaps; `at` is the place of the computer, whose group is called "system"."""
    from commodore_live import named

    of = lambda name, x, y, z: {"of": "system", "parts": named(top, name), "at": (at[0] + x, at[1] + y, at[2] + z)}  # noqa: E731
    _, _, y0, y1 = SLOT
    a, b = y0 - 1, y1 + 1
    return {
        "lamp_power": {**of("powerspot", 173.7, 25.4, deck(25.4) + 0.3), "on": "#ff2436"},
        "flap_cartridge": {**of("flapfront", 0, a, top_(a)), "name": "Front flap of the cartridge slot", "open": {"axis": (1, 0, 0), "deg": -86, "time": 0.3}},
        "flap_cartridge2": {**of("flaprear", 0, b, top_(b)), "name": "Rear flap of the cartridge slot", "open": {"axis": (1, 0, 0), "deg": 86, "time": 0.3}},
    }


def top_(y):
    """Height of the hinge of a flap, along its lower edge."""
    return top(y) - 3.8


def fittings(m, arts):
    """Smoked strip with its light, the floor of the function keys, dark behind the vents, the badge."""
    from parts import wide

    a, b, c, e = STRIP
    g = 0.6
    p = []
    lens = geo.prism("smoke", [(-0.25, 22.3), (0.85, 22.3), (0.85, deck(0.85) - 0.85), (e - 0.4, deck(e - 0.4) - 0.85), (e - 0.4, deck(e - 0.4) + 0.25), (-0.25, deck(-0.25) + 0.25)], "x", b + 1.1, c - g, m["smoke"])
    geo.bevel(lens, 0.4, 1)
    p.append(lens)
    up = (0, math.cos(math.radians(TILT)), math.sin(math.radians(TILT)))
    for s, y in (("RESET", 109.6), ("OPTION", 91.0), ("SELECT", 72.6), ("START", 54.4), ("HELP", 36.2), ("POWER", 15.3)):
        p.append(wide(m, arts, s, arts["w"][s], (174.4, y, deck(y) + 0.31), (1, 0, 0), up))
    spot = [Vector((173.7 + 2.3 * math.cos(math.radians(18 * i)), 25.4 + 2.3 * math.sin(math.radians(18 * i)), 0)) for i in range(20)]
    for v in spot:
        v.z = deck(v.y) + 0.3
    p.append(geo.face("powerspot", spot, (0, 0, 1), m["smoke"]))  # the lamp shines through the strip; dark, it does not show
    floor = [(2.6, 20.6), (3.4, 20.6), (3.4, deck(3.4) - 4.6), (e + 1, deck(e + 1) - 4.6), (e + 1, deck(e + 1) - 3.9), (2.6, deck(2.6) - 3.9)]
    p.append(geo.prism("fill_floor", floor, "x", a - 1, b + 1, m["void"]))
    p.append(geo.box("fill_shade", (372, 0.5, 14), (0, 201.6, 37.5), m["void"], 0))
    for s in (-1, 1):
        p.append(geo.box("fill_shade", (0.5, 66, 13), (s * 180.6, 168, 38.0), m["void"], 0))
    x0, x1, y0, y1 = BADGE
    p.append(geo.decal("p_badge", x1 - x0 - 0.3, y1 - y0 - 0.3, ((x0 + x1) / 2, (y0 + y1) / 2, top(147) - 0.55), (1, 0, 0), (0, 1, 0), m["plate"], arts["badge"][0]))
    return p
