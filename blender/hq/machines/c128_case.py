"""Case of the Commodore 128: upper and lower shell, grooves, key wells, vents, feet.

Case frame in mm: x across, y from the front edge -162 to the rear face 162, z from the desk.
Sizes in c128.sources.md; the profile comes from a camera fit of four photos to the published
432 x 324 x 56 mm and the 19.05 mm key pitch.
"""

import math

import commodore as cbm
import geo
from machines import c128_keys as ck
from parts import wide

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

W2, FRONT, REAR = 216.0, -162.0, 162.0
WALL = 2.5
BEND, PZ = -56.0, 35.3  # the parting line runs level at PZ from the rear, then drops to the front edge
RIDGE, FOOT = (-3.9, 56.0), (17.1, 45.5)  # top edge of the key slope, foot of the riser behind it
LIP = (-160.0, 11.7)
SLOPE = math.degrees(math.atan2(RIDGE[1] - LIP[1], RIDGE[0] - LIP[0]))
DECK = 45.5
GAP = 0.45  # half the parting line
PANEL = 205.4  # plane of the side connectors
GROOVES = [81.5 + 6.08 * i for i in range(9)]  # the ninth has no slots


def part_z(y):
    return PZ if y > BEND else PZ + (y - BEND) * (PZ - 4.1) / (BEND - FRONT)


def tilted(ob):
    ob.data.transform(Matrix.Translation(Vector((0, *RIDGE))) @ Matrix.Rotation(math.radians(SLOPE), 4, "X"))
    return ob


def on_slope(x, s, up=0.0):
    a = math.radians(SLOPE)
    return (x, RIDGE[0] - s * math.cos(a) - up * math.sin(a), RIDGE[1] - s * math.sin(a) + up * math.cos(a))


def upper_solid(w=0.0):
    """The upper half with room below the parting line; `w` shrinks it to the hollow of the shell."""
    c = math.cos(math.radians(SLOPE))
    drop = w / c
    if w:
        pts = [(FRONT + w + 2.2, -20), (FRONT + w + 2.2, LIP[1] - drop + 0.2), (RIDGE[0] + 0.4, RIDGE[1] - drop), (FOOT[0] - 1.6, DECK - w), (REAR - 5.9 - w * 0.8, DECK - w), (REAR - w, PZ - 6), (REAR - w, -20)]
        return geo.prism("in", pts, "x", -W2 + w, W2 - w, None)
    pts = [(FRONT, -8), (FRONT, 7.4), (FRONT + 0.5, 9.4), (FRONT + 1.8, 10.8), (FRONT + 3.8, LIP[1] + 0.6), RIDGE, FOOT, (REAR - 5.9, DECK), (REAR, PZ), (REAR, -8)]
    ob = geo.prism("upper", pts, "x", -W2, W2, None)
    for v in ob.data.vertices:  # a trace of draft on the flanks
        if v.co.z > PZ + 2:
            v.co.x *= 1 - 0.5 / W2
    geo.bevel(ob, 1.3, 3, 24)
    return ob


def lower_solid(w=0.0):
    """Lower half as sections from the rear to the front: upright to the break line, chamfered under it."""
    rows = []
    for y, zs, zb, xs, xb in ((REAR, 19.7, 4.1, 213.6, 205.0), (BEND, 19.7, 4.1, 213.6, 205.0), (-88.0, 19.7, 4.1, 213.8, 205.2), (-139.0, 5.6, 4.1, 215.4, 206.5),
                              (-156.5, 1.0, 0.7, 215.8, 214.6), (-160.6, 1.5, 1.3, 215.8, 214.6), (FRONT, 3.3, 3.1, 215.8, 214.8)):  # fmt: skip
        if w:
            if y < -150:
                continue
            y = min(y, REAR - w)
            zs, zb, xs, xb = zs + w * 0.8, zb + w, xs - w, xb - w - 0.4
        zp = part_z(y)
        x = W2 - w
        half = [(x, zp + 12), (x, zp), (xs, min(zs, zp - 0.3)), (xb, min(zb, zp - 0.5))]
        rows.append([Vector((a, y, b)) for a, b in [*half, *((-a, b) for a, b in reversed(half))]])
    if w:
        rows.append([v + Vector((0, -8, 0)) for v in rows[-1]])
        for v in rows[-1][1:7]:
            v.z = max(v.z, 5.2)
    ob = geo.loft("lower", rows, None)
    if not w:
        geo.bevel(ob, 1.0, 2, 22)
    return ob


def above(dz):
    """Everything above the parting line moved by dz."""
    pts = [(REAR + 20, PZ + dz), (BEND, PZ + dz), (FRONT - 20, part_z(FRONT - 20) + dz), (FRONT - 20, 200), (REAR + 20, 200)]
    return geo.prism("above", pts, "x", -400, 400, None)


def below(dz):
    pts = [(REAR + 20, PZ + dz), (BEND, PZ + dz), (FRONT - 20, part_z(FRONT - 20) + dz), (FRONT - 20, -100), (REAR + 20, -100)]
    return geo.prism("below", pts, "x", -400, 400, None)


def shells(m):
    k = m["case"]
    up, low = upper_solid(), lower_solid()
    for ob, inner, side in ((up, upper_solid(WALL), below(GAP)), (low, lower_solid(WALL), above(-GAP))):
        ob.data.materials.clear()
        ob.data.materials.append(k)
        geo.cut(ob, [side], k)
        geo.cut(ob, [inner], k)
    # tongue that stands in the seam; the light stops at it
    lip = []
    for d, z0, z1 in ((1.5, -3.5, 1.8),):
        x, y = W2 - d, REAR - d
        path = [(y, PZ), (BEND, PZ), (FRONT + d, part_z(FRONT + d))]
        for s in (-1, 1):
            lip.append(geo.prism("lip", [(a, z + z0) for a, z in path] + [(a, z + z1) for a, z in reversed(path)], "x", s * x, s * (x - 1.2), m["seam"]))
        lip.append(geo.box("lip", (2 * x, 1.2, z1 - z0), (0, y - 0.6, PZ + z0), m["seam"], 0))
        lip.append(geo.box("lip", (2 * x, 1.2, z1 - z0 - 1.6), (0, FRONT + d + 0.6, part_z(FRONT) + z0 + 1.6), m["seam"], 0))
    return up, low, lip


def wells(up, m):
    """Six openings in the key slope and the shallow sunk field the four main rows stand in."""
    u, g, s1 = ck.U, 0.8, ck.S1
    x = ck.X
    field = [(-W2 + 7, 0), (-W2 + 17, -1.3), (W2 - 17, -1.3), (W2 - 7, 0)]
    a = [Vector((px, -(s1 - 1.0), pz)) for px, pz in [*field, (W2 - 7, 3), (-W2 + 7, 3)]]
    b = [Vector((px, -(s1 + 4 * u + 1), 0.0)) for px, pz in field] + [Vector((W2 - 7, -(s1 + 4 * u + 1), 3)), Vector((-W2 + 7, -(s1 + 4 * u + 1), 3))]
    geo.cut(up, [tilted(geo.loft("field", [a, b], None))], m["case"])
    main = (x["main"] - g, x["main"] + 16 * u + g)
    s4 = s1 + 4 * u
    holes = [[(main[0], -s1 + g), (main[1], -s1 + g), (main[1], -s4 - g), (ck.SPACE[1] + g, -s4 - g), (ck.SPACE[1] + g, -s4 - u - g), (ck.SPACE[0] - g, -s4 - u - g), (ck.SPACE[0] - g, -s4 - g), (main[0], -s4 - g)]]
    p = x["pad"]
    holes.append([(p - g, -s1 + g), (p + 4 * u + g, -s1 + g), (p + 4 * u + g, -s4 - g), (p - g, -s4 - g)])
    for n in ("esc", "help", "arrows", "f"):
        q = x[n]
        holes.append([(q - g, -ck.S0 + g), (q + 4 * u + g, -ck.S0 + g), (q + 4 * u + g, -ck.S0 - u - g), (q - g, -ck.S0 - u - g)])
    for h in holes:
        geo.cut(up, [tilted(geo.prism("well", h, "z", -9, 8, None))], m["case"])


def skirts(m):
    """Walls that hang from the edges of the wells, so that the panel looks as deep as it is."""
    out = []
    u, g, t = ck.U, 0.8, 1.6
    x, s1, s4 = ck.X, ck.S1, ck.S1 + 4 * ck.U
    runs = [((x["main"] - g, s1 - g), (x["main"] - g, s4 + g)), ((x["main"] + 16 * u + g, s1 - g), (x["main"] + 16 * u + g, s4 + g)), ((x["pad"] - g, s1 - g), (x["pad"] - g, s4 + g)),
            ((x["pad"] + 4 * u + g, s1 - g), (x["pad"] + 4 * u + g, s4 + g)), ((ck.SPACE[0] - g, s4 + g), (ck.SPACE[0] - g, s4 + u + g)), ((ck.SPACE[1] + g, s4 + g), (ck.SPACE[1] + g, s4 + u + g))]  # fmt: skip
    out_side = (-1, 1, -1, 1, -1, 1)
    for (a, b), o in zip(runs, out_side, strict=True):
        out.append(geo.box("skirt", (t, b[1] - a[1], 5.0), (a[0] + o * t / 2, -(a[1] + b[1]) / 2, -6.6), m["case"], 0))
    rows = [(x["main"] - g, x["main"] + 16 * u + g, s1 - g, 1), (x["pad"] - g, x["pad"] + 4 * u + g, s1 - g, 1), (x["main"] - g, ck.SPACE[0] - g, s4 + g, -1), (ck.SPACE[1] + g, x["main"] + 16 * u + g, s4 + g, -1),
            (ck.SPACE[0] - g, ck.SPACE[1] + g, s4 + u + g, -1), (x["pad"] - g, x["pad"] + 4 * u + g, s4 + g, -1)]  # fmt: skip
    for n in ("esc", "help", "arrows", "f"):
        q = x[n]
        rows += [(q - g, q + 4 * u + g, ck.S0 - g, 1), (q - g, q + 4 * u + g, ck.S0 + u + g, -1)]
        for e, o in ((q - g, -1), (q + 4 * u + g, 1)):
            out.append(geo.box("skirt", (t, u + 2 * g, 5.0), (e + o * t / 2, -(ck.S0 + u / 2), -6.6), m["case"], 0))
    for a, b, s, o in rows:
        out.append(geo.box("skirt", (b - a, t, 5.0), ((a + b) / 2, -s + o * t / 2, -6.6), m["case"], 0))
    return [tilted(o) for o in out]


def grooves(up, m):
    """Nine cross grooves that run out through the flanks; slots in eight, fourteen to a groove."""
    tools = [geo.box("g", (2 * W2 + 10, 2.45, 8), (0, y, DECK - 1.5), None, 0) for y in GROOVES]
    geo.cut(up, tools, m["groove"])
    # the flank shows the ends of the grooves a little deeper
    for s in (-1, 1):
        geo.cut(up, [geo.box("g", (3.0, 2.45, 8), (s * (W2 + 0.3), y, DECK - 3.2), None, 0) for y in GROOVES], m["groove"])
    slots = []
    for y in GROOVES[:8]:
        for i in range(14):
            a, b = -208.6 + i * 29.8 + 1.5, -208.6 + (i + 1) * 29.8 - 1.5
            slots.append(geo.box("s", (b - a, 1.9, 9), ((a + b) / 2, y, DECK - 6), None, 0))
    geo.cut(up, slots, m["void"])


def underside(low, m, arts):
    p = []
    for cx, cy, n in ((136.5, 105.5, 17), (-1.0, 105.5, 18), (-136.5, 105.5, 17), (136.5, -108, 17), (-1.0, -108, 18), (-136.5, -108, 17)):
        tools = []
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * 6.2
            slot = [(x + a, cy + b) for a, b in ((1.2, -16.4), (1.2, 16.4), (0, 17.25), (-1.2, 16.4), (-1.2, -16.4), (0, -17.25))]
            tools.append(geo.prism("v", slot, "z", 0, 9, None))
        geo.cut(low, tools, m["case"])
    # the board shuts off the light behind the vents
    p += [geo.box("fill_shade", (404, 42, 0.6), (0, y, 7.6), m["dark"], 0) for y in (105.5, -108)]
    p.append(geo.box("fill_shade", (422, 62, 0.6), (0, 105, 33.0), m["dark"], 0))
    geo.cut(low, [geo.cylinder("h", 6.4, 0, 9, "z", None, (11, 41), 24)], m["case"])
    for x, y in ((193.5, -147), (-2.0, -147.5), (-193.5, -147)):
        geo.cut(low, [geo.cylinder("h", 4.6, -4, 4.2, "z", None, (x, y), 18)], m["case"])
        p.append(geo.cylinder("screw", 3.6, 3.1, 4.3, "z", m["steelgrey"], (x, y), 14))
        for w, h in ((4.4, 0.9), (0.9, 4.4)):
            p.append(geo.decal("cross", w, h, (x, y, 3.05), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))
    for sx in (-1, 1):
        for y in (142, -138.5):
            p.append(geo.cylinder("cup", 10.2, 3.2, 4.3, "z", m["foot"], (sx * 178, y), 20))
            p.append(geo.cylinder("foot", 8.2, 0, 4.2, "z", m["foot"], (sx * 178, y), 20))
        geo.cut(low, [geo.prism("hook", [(149, 0), (152.6, 7.6), (157.4, 7.6), (158.4, 0)], "x", sx * 201.5, sx * 220, None)], m["case"])
    p.append(cbm.plate(m, arts, "label128", 50, 50, (-1.5, 6.5, 4.05), (-1, 0, 0), (0, 1, 0)))
    # centre post of the case screw; it stands in the room for the board
    p.append(geo.loft("fill_post", [geo.xy([(11 + r * math.cos(math.tau * i / 16), 41 + r * math.sin(math.tau * i / 16)) for i in range(16)], z) for r, z in ((6.4, 5), (6.4, 34), (3, 34), (3, 12))], m["case"], False, True))
    p.append(geo.cylinder("fill_postdark", 5.6, 11, 11.8, "z", m["void"], (11, 41), 16))
    for x, y in ((197, 146), (-197, 146)):
        p.append(geo.cylinder("post", 5.0, 6, 34, "z", m["case"], (x, y), 14))
    return p


def fittings(up, m, arts):
    """Badge, power lamp and its raised word."""
    p = []
    bx, by, bw, bh = 160.6, 34.0, 77.3, 11.8
    geo.cut(up, [geo.prism("b", geo.rrect(bw + 0.5, bh + 0.5, 1.5, 4, bx, by), "z", DECK - 0.1, DECK + 5, None)], m["groove"])
    p.append(cbm.rounded(m, arts, "badge128", bw, bh, 1.3, (bx, by, DECK + 0.12), (1, 0, 0), (0, 1, 0)))
    x0, x1, s0, s1 = -199.6, -183.8, 1.7, 4.3
    geo.cut(up, [tilted(geo.box("l", (x1 - x0, s1 - s0, 9), ((x0 + x1) / 2, -(s0 + s1) / 2, -4), None, 0))], m["case"])
    p.append(tilted(geo.box("lens", (x1 - x0 - 0.3, s1 - s0 - 0.2, 1.2), ((x0 + x1) / 2, -(s0 + s1) / 2, -1.7), m["ledred"], 0.2, 1)))
    a = math.radians(SLOPE)
    p.append(wide(m, arts, "ePOWER", 15.6, on_slope(-191.7, 8.0, 0.05), (1, 0, 0), (0, math.cos(a), math.sin(a))))
    return p
