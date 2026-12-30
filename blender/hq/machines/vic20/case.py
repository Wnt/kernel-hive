"""Case of the VIC-20 (two-pin 9 V unit) round its own origin: middle of the footprint, desk level, front -Y.

The mouldings are close kin of the 1982 Commodore 64, so the way of building a shell, the outline of the key wells and
the badge rims come from c64/desk.py. The VIC-20's own are here: the side profile (measured from its four side photos), closed
ribs, the slotted floor with its bosses and three screw wells, the rating plate and the feet. Sources: sources.md.
"""

import math

from machines.c64 import desk as c64
import commodore as cbm
import geo

try:
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = Matrix = Vector = None

U, W, PART, FRONT, REAR, GAP, WALL = c64.U, c64.W, c64.PART, c64.FRONT, c64.REAR, c64.GAP, c64.WALL
FLOOR = 3.0  # underside of the case above the desk
BREAK, HEIGHT, SLOPE, REARSLOPE = 43.0, 72.6, 8.1, 1.0  # flat top 60 mm deep, then the slope of the keys
KEYS = 1.7  # mm the main key block stands further right than on the C64; the function keys do not
TOP_ROW, BADGE = 18.5, 71.3  # y of the upper edge of the number row, of the middle of the badges
RIBS = (59.2, 4.0)  # y of the first groove, pitch

# underside, from 227650700929/02 (x mirrored, 3.03 px/mm): x of the slots' first and last, count, y range
SLOTS = ((152.6, 23.0, 21, 60.0, 89.8), (152.6, 35.6, 19, 0.0, 29.2), (153.0, 23.6, 21, -61.0, -31.6))
LONG = ((99.4, 170.0), (16.2, 86.0), (-85.0, -16.2), (-168.0, -98.0))
SCREWS = ((189.6, -89.0), (0.4, -89.0), (-186.6, -89.6))
FEET = ((169.4, 73.8), (-169.6, 71.0), (170.4, -67.0), (-169.6, -68.0))
KNOBS = ((187.6, 92.6), (-16.0, 78.2), (-107.0, 77.6), (-188.0, 77.0), (99.6, -16.0), (189.4, -73.0), (4.8, -73.4), (-187.0, -75.2))


def unbacked(ob, out):
    """Drop what faces away from `out`: the back and the hidden bevel of a part that sits on, or in, a wall."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(Vector(out)) < -0.1], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def ztop(y):
    if y > BREAK:
        return HEIGHT + (y - BREAK) * math.tan(math.radians(REARSLOPE))
    return HEIGHT + (y - BREAK) * math.tan(math.radians(SLOPE))


def tilted(ob):
    """From the keyboard's own plane (y = 0 at the upper edge of the number row) to its place in the case."""
    ob.data.transform(Matrix.Translation(Vector((0, TOP_ROW, ztop(TOP_ROW)))) @ Matrix.Rotation(math.radians(SLOPE), 4, "X"))
    return ob


def caps(m, arts):
    """The C64's keys, the main block moved to its place on the VIC-20."""
    out = [c64.keycaps(m, arts), c64.spacebar(m, arts["capblank"])]
    for ob in out:
        for v in ob.data.vertices:
            if v.co.x < 130:
                v.co.x += KEYS
    return [tilted(o) for o in out]


def upper_profile():
    r = 19.0
    y = FRONT + r
    z = ztop(y) - r / math.cos(math.radians(SLOPE))
    p = [(FRONT + 0.4, PART + GAP), (FRONT, 31), *c64.arc(y, z, r, 180, 90 + SLOPE, 9)]
    p += [(BREAK - 7, ztop(BREAK - 7)), (BREAK, ztop(BREAK) - 0.15), (BREAK + 7, ztop(BREAK + 7))]
    p += c64.arc(88.0, ztop(88.0) - 7.0, 7.0, 91, 11, 6)
    return [*p, (REAR - 0.4, PART + GAP)]


def lower_profile():
    """A tight curve at the rear, one of 16 mm at the front."""
    p = [(REAR - 0.4, PART - GAP), (REAR - 1.6, 12), *c64.arc(REAR - 9.6, 11.0, 8.0, -5, -90, 6)]
    p += c64.arc(FRONT + 16.7, FLOOR + 16.0, 16.0, -90, -176, 9)
    return [*p, (FRONT + 0.4, PART - GAP)]


def lean(z):
    """How far the flanks lean in, as a factor on x."""
    return 1 - (z - PART) * 0.00036 if z > PART else 1 - (PART - z) * 0.0006


def case(m):
    """Upper half, lower half and the lip between them, with walls."""
    out = []
    for name, prof, z, over in (("upper", upper_profile(), PART + GAP, -6), ("lower", lower_profile(), PART - GAP, 6)):
        ob = c64.shell(name, prof, m["case"], z, c64.CORNER, lean)
        geo.cut(ob, [c64.shell("in", prof, None, z, 3.0, lean, WALL, over)], m["case"])
        out.append(ob)
    lip = [geo.xy(geo.rrect(W - 2 * WALL - d, REAR - FRONT - 1.2 - 2 * WALL - d, 3, 3), z)
           for d, z in ((0.4, PART - 4), (0.4, PART + 2.4), (3.2, PART + 2.4), (3.2, PART - 4))]  # fmt: skip
    lip = geo.loft("lip", lip, m["case"], closed=True)
    cbm.paint(lip, m["groove"], lambda f: abs(f.normal.z) < 0.5 and f.normal.dot(f.center) > 0)
    return [*out, lip]


def ribs(up, m):
    """Six shallow grooves over the full width, as wide as the ridges between them; each ends in a slot down the flank."""
    x, tools, ends = W / 2, [], []
    for i in range(6):
        y = RIBS[0] + i * RIBS[1]
        z = ztop(y)
        tools.append(geo.box("rib", (2 * x + 4, 2.1, 6), (0, y, z - 1.1), None, 0))
        for s in (-1, 1):
            ends.append(geo.box("ribend", (6, 2.2, 12), (s * (x - 1.9), y, z - 8.2), None, 0))
    geo.cut(up, tools, m["groove"])
    slots = [k.name for k in up.data.materials]
    for f in up.data.polygons:  # only the edges are in shade, the floors are as light as the ridges
        if slots[f.material_index] == m["groove"].name and f.normal.z > 0.9:
            f.material_index = slots.index(m["case"].name)
    geo.cut(up, ends, m["case"])


def outlines(g):
    """Plan of the opening for the main keys and of the one for the function keys, `g` wider than the keys all round."""
    r = [-i * U for i in range(6)]
    a0, b0, a1, b1 = c64.XA + KEYS - g, c64.XB + KEYS - g, c64.XA + KEYS + 16 * U + g, c64.XB + KEYS + 16 * U + g
    s0, s1 = -137.5 + KEYS - g, 33 + KEYS + g
    f0, f1 = 139.8 - g, 139.8 + 1.5 * U + g
    return ([(a0, r[0] + g), (a0, r[2] + g), (b0, r[2] + g), (b0, r[4] - g), (s0, r[4] - g), (s0, r[5] - g),
             (s1, r[5] - g), (s1, r[4] - g), (b1, r[4] - g), (b1, r[2] - g), (a1, r[2] - g), (a1, r[0] + g)],
            [(f0, r[0] + g), (f0, r[4] - g), (f1, r[4] - g), (f1, r[0] + g)])  # fmt: skip


def wells(up, m):
    """The stepped opening for the main keys, the slot for the function keys and the fine line round both."""
    for pts in outlines(0.9):
        geo.cut(up, [tilted(geo.prism("well", pts, "z", -13, 8, None))], m["dark"])
    y0, y1 = 10.0, -105.0
    ring = [geo.xy(geo.rrect(392 + d, y0 - y1 + d, 3 + d / 2, 4, 0, (y0 + y1) / 2), z) for d, z in ((0.45, -0.7), (0.45, 2), (-0.45, 2), (-0.45, -0.7))]
    geo.cut(up, [tilted(geo.loft("line", ring, None, closed=True))], m["groove"])


def pill(m, *a):
    """c64.pill, moved from its place on the C64 to the VIC-20's."""
    out = c64.pill(m, *a)
    y0, dz = 76.9, ztop(BADGE)
    turn = Matrix.Translation(Vector((0, BADGE, dz))) @ Matrix.Rotation(math.radians(REARSLOPE - c64.REARSLOPE), 4, "X")
    for o in out:
        o.data.transform(turn @ Matrix.Translation(Vector((0, -y0, -c64.ztop(y0)))))
    return out


def lamp(m):
    """Power light in its black clip."""
    x, y = 154.4, BADGE
    z = ztop(y)
    p = [unbacked(geo.cylinder("ledclip", 3.6, z - 1, z + 1.3, "z", m["black"], (x, y), 20, 0.5), (0, 0, 1))]
    dome = [geo.xy([(x + q * math.cos(math.tau * i / 16), y + q * math.sin(math.tau * i / 16)) for i in range(16)], z + 1.2 + e)
            for q, e in ((2.5, 0), (2.5, 0.7), (2.1, 1.8), (1.3, 2.5), (0.4, 2.8))]  # fmt: skip
    return [*p, geo.loft("led", dome, m["led"])]


def top(m, arts, up):
    """All that lifts off with the upper half, except the keys."""
    ribs(up, m)
    p = pill(m, -176.5, -67.5, "bvic", arts, 109) + pill(m, 134.4, 160.4, "bpower", arts, 26) + lamp(m)
    wells(up, m)
    geo.shade(up, math.radians(28))
    return [up, *p]


def keyplate(m):
    """Black mounting plate behind the keys, so that no light falls through between the caps."""
    r = [-i * U for i in range(6)]
    p = [geo.box("keyplate", (16.4 * U, 4 * U + 4, 1.2), (-37.2 + KEYS, r[2], -7.4), m["dark"], 0), geo.box("keyplate", (174, U + 1, 1.2), (-52.2 + KEYS, r[4] - U / 2, -7.4), m["dark"], 0),
         geo.box("keyplate", (1.5 * U + 4, 4 * U + 4, 1.2), (139.8 + 0.75 * U, r[2], -7.4), m["dark"], 0)]  # fmt: skip
    for pts in outlines(1.3):  # dark walls from the plate up into the case, else its inside shows as a pale line
        p.append(geo.loft("keywall", [geo.xy(pts, z) for z in (-7.4, -0.9)], m["dark"], False, False))
    return [tilted(o) for o in p]


def underside(m, arts, low):
    """Slots, screw wells, plate, feet and moulding knobs of the lower half. Returns the extra parts."""
    p = []
    tools = [geo.box("s", (1.7, y1 - y0, 6), (a + (b - a) * i / (n - 1), (y0 + y1) / 2, 1), None, 0) for a, b, n, y0, y1 in SLOTS for i in range(n)]
    tools += [geo.box("s", (b - a, 1.7, 8), ((a + b) / 2, y, 1), None, 0) for a, b in LONG for y in (-82.0, -87.6, -93.2)]
    tools += [geo.prism("s", geo.rrect(8.6, 10.6, 4.2, 3, x, y), "z", 0, 7.4, None) for x, y in SCREWS]
    geo.cut(low, tools, m["groove"])
    geo.cut(low, [geo.box("s", (49, 38.6, 2), (-1.0, 1.9, FLOOR - 1), None, 0)], m["black"])
    p.append(cbm.rounded(m, arts, "ratingvic", 45, 35.4, 2.6, (-1.0, 1.7, FLOOR - 0.01), (-1, 0, 0), (0, 1, 0)))
    for x, y in SCREWS:
        p.append(geo.cylinder("boss", 6.0, 7.0, 16, "z", m["case"], (x, y), 14))
        head = [geo.xy([(x + q * math.cos(math.tau * i / 14), y + q * math.sin(math.tau * i / 14)) for i in range(14)], z)
                for q, z in ((2.9, 4.7), (3.25, 4.85), (3.4, 5.2), (3.4, 7.2))]  # fmt: skip
        p.append(geo.loft("screw", head, m["screw"]))  # its upper edge is out of sight: no bevel there
        for w, h in ((3.6, 0.8), (0.8, 3.6)):
            p.append(geo.decal("cross", w, h, (x, y, 4.66), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))
    for x, y in FEET:
        for q in (geo.cylinder("footring", 8.9, 1.1, FLOOR + 0.6, "z", m["case"], (x, y), 16), geo.cylinder("foot", 6.3, 0, 2.0, "z", m["dark"], (x, y), 16, 0.5)):
            p.append(unbacked(q, (0, 0, -1)))
    for x, y in KNOBS:
        rings = [geo.xy([(x + q * math.cos(math.tau * i / 10), y + q * math.sin(math.tau * i / 10)) for i in range(10)], z)
                 for q, z in ((2.7, FLOOR + 0.6), (2.7, FLOOR - 0.6), (1.9, FLOOR - 1.3))]  # fmt: skip
        p.append(geo.loft("knob", rings, m["case"], False))
    return p


def far(m):
    """Silhouette for the distant version."""
    f = FRONT
    side = [(f, 20), (f, 37), (f + 5.5, 48.5), (f + 17, ztop(f + 17)), (BREAK, HEIGHT), (93, 73.2), (REAR, 28), (98, 3), (f + 17, 3), (f + 5, 8)]
    out = [geo.prism("f", side, "x", -W / 2 + 1, W / 2 - 1, m["case"])]
    for x0, x1, r0, r1 in ((-189, 115, 0, 4), (-137, 33, 4, 5), (140, 168, 0, 4)):
        k = geo.box("f", (x1 - x0, (r1 - r0) * U - 1, 14), ((x0 + x1) / 2, -(r0 + r1) / 2 * U, c64.SKIRT), m["case"], 0)
        for v in k.data.vertices:
            if v.co.z > 0:
                v.co.y += 1 if v.co.y > -(r0 + r1) / 2 * U else 3
        out.append(tilted(k))
    return out
