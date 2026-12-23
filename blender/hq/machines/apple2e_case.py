"""Mouldings of the Apple IIe: upper shell, lift-off lid and the base plate.

Millimetres; x from the middle, y back from the front lip, z up from the desk. `desk` moves finished parts to
the common origin (middle of the footprint). Every size has a row in apple2e.sources.md.
"""

import math
from bisect import bisect

import commodore
import geo
import pipeline as pl
from machines import place

try:
    from mathutils import Vector
except ImportError:
    Vector = None

DEPTH, Y0 = 451.0, -225.0
WALL = 2.6
BEND = 65.0  # the base is flat behind this line and rises to the front lip before it
FLOOR = 2.5
LID = (142.6, 147.6, 149.0)  # front edge; half width at the front and at the rear
DECK = 0.2385  # slope of the keyboard deck
DECK_DEG = math.degrees(math.atan(DECK))
CUT = (-139.4, 139.4, 23.7, 116.5)  # keyboard opening
PANEL = 444.0  # rear face of the dark rear panel
SLOTS = [255.6 + 10.55 * i for i in range(18)]


def lerp(tab, y):
    ys = [p[0] for p in tab]
    i = min(max(bisect(ys, y), 1), len(ys) - 1)
    (a, u), (b, v) = tab[i - 1], tab[i]
    t = min(max((y - a) / (b - a), 0), 1)
    return u + (v - u) * t


def deck(y):
    return 55.6 + DECK * (y - 4.2)


# heights along the middle, of the crease between chamfer and flank, and of the lower edge
TOP = ((0, 47.7), (4.2, 55.6), (131, deck(131)), (142, 80.9), (161.7, 83.3), (166.3, 91.0), (240, 107.9), (441, 110.5), (450.4, 99.6))
FLANK = ((0, 47.7), (128, 77.6), (142, 80.9), (161.7, 83.2), (240, 99.9), (441, 102.6), (450.4, 99.6))
LOW = ((0, 41.5), (BEND, FLOOR), (DEPTH, FLOOR))


def arc(d, r):
    """How far a corner of radius r is drawn in at distance d from its start."""
    return r - math.sqrt(max(r * r - (r - d) ** 2, 0)) if d < r else 0.0


def section(y, i=0.0):
    """Half section at depth y: (bottom, crease, foot of the chamfer, top edge) as (x, z); i insets it for the inside."""
    out = 193.5 - arc(y, 12) - arc(DEPTH - 0.6 - y, 9)
    zb, zf, zt = lerp(LOW, y), lerp(FLANK, y), lerp(TOP, y)
    lean = 0.06 * max(zf - 45, 0)
    if y <= 131:
        xt = 185.6 - arc(max(y - 4.2, 0), 7) - arc(131 - y, 7) if y > 4.2 else 181.5 - (y / 4.2) * 2.9
    elif y < 142:
        xt = 178.6 - (y - 131) / 11 * 3.0
    elif y <= 161.7:
        xt = 175.6 - (y - 142) / 19.7 * 7.0
    elif y < 166.3:
        xt = 168.6 + (y - 161.7) / 4.6 * 1.4
    else:
        xt = 184.0 - arc(y - 166.3, 14) - arc(441 - y, 7) if y < 441 else 177.0 - (y - 441) * 0.3
    edge = out - lean
    if 125 < y <= 142:  # the chamfer turns the corner behind the deck and in front of the raised part
        xf = edge - 0.4 - arc(142 - y, 16)
    elif 142 < y < 184:
        xf = edge - 0.4 - arc(max(y - 161.7, 0), 22)
    else:
        xf = edge - 0.4
    xf = max(xf, xt + 0.1)
    if y < 0.1:
        xf = edge - 0.2
        xt = edge - 0.4
    top = max(zt, zf + 0.05)
    return (out - i, zb if not i else -20), (edge - i, zf - i * 0.6), (xf - i, zf + 0.02 - i * 0.6), (xt - i * 0.7, top - i)


STATIONS = [0, 0.6, 1.8, 4.2, 6, 8.4, 11.4, 14, 40, BEND, 100, 124, 127, 129.4, 131, 133, 137, 140, 142, 161.7, 162.6, 166.3, 167.6, 170, 174, 180.4, 184, 240, 340, 434, 437.5, 440, 441, 444.4, 447.6, 450.4]  # fmt: skip


def body(name, mat, i=0.0, stations=STATIONS):
    loops = []
    for y in stations:
        half = section(y, i)
        loops.append([Vector((x, y, z)) for x, z in (*half, *((-x, z) for x, z in half[::-1]))])
    return geo.loft(name, loops, mat)


def field(x, y, w=336.0, h=97.0, r=9.0, cy=70.4):
    """Distance from the outline of the sunken keyboard field, seen from above."""
    a, b = abs(x) - w / 2 + r, abs(y - cy) - h / 2 + r
    return math.hypot(max(a, 0), max(b, 0)) + min(max(a, b), 0) - r


def shade_slots(ob, mat, rect):
    """Spread the printed gradient over the slot walls, light at the outer skin and dark at the inner one."""
    me, (u0, v0, u1, v1) = ob.data, rect
    lay = pl.layer(me, "art").data
    for f in me.polygons:
        if me.materials[f.material_index] is not mat:
            continue
        for li in f.loop_indices:
            x, y, z = me.vertices[me.loops[li].vertex_index].co
            _, (xe, ze), (xf, zf), (xt, zt) = section(y)
            roof = zf + (zt - zf) * min(max((xf - abs(x)) / max(xf - xt, 0.1), 0), 1)  # skin above this point
            side = xe + (section(y)[0][0] - xe) * min(max((ze - z) / max(ze - FLOOR, 1), 0), 1)
            deep = min(side - abs(x), (roof - z) * 0.9)
            u = 0.04 + 0.92 * min(max(deep / WALL, 0), 1)
            lay[li].uv = (u0 + (u1 - u0) * u, (v0 + v1) / 2)


def crossbar(m):
    """Rear bar of the upper shell, under the lid and over the rear panel: a channel open below, eight slots in its top."""
    y0, y1, z0, z1, t = 428.4, 445.4, 84.9, 97.0, 2.0
    prof = [(y1, z0), (y1, z1 - 1.4), (y1 - 1.4, z1), (y0 + 1.4, z1), (y0, z1 - 1.4), (y0, z0), (y0 + t, z0), (y0 + t, z1 - t), (y1 - t, z1 - t), (y1 - t, z0)]
    bar = geo.prism("crossbar", prof, "x", -158, 158, m["case"])
    geo.cut(bar, [geo.prism("s", geo.rrect(31, 3.6, 0.8, 1, 35 * (i - 3.5), 436.2), "z", 90, 100, None) for i in range(8)], m["case"])
    ends = [geo.box("crossend", (3.5, 2.6, 11), (s * 156.2, y1 + 1.1, z0), m["case"], 0) for s in (-1, 1)]
    ends += [geo.box("crossend", (2.0, 11, 10.6), (s * 151.4, y0 + 5.5, z1 - 0.4), m["case"], 0) for s in (-1, 1)]
    return [bar, *ends]


def shell(m, arts):
    """(upper shell, lid): one hollow wedge, sawn along the lid's seams."""
    c, d = m["case"], m["void"]
    ob = body("shell", c)
    geo.bevel(ob, 1.2, 2, 16)
    inner = [WALL, 6, 8.4, 11.4, 14, 40, BEND, 100, 124, 131, 142, 161.7, 166.3, 170, 174, 180.4, 184, 240, 340, 434, 441, DEPTH - 3.4]
    # sunken field round the keyboard and the shallow one on top, both before the inside is taken out
    low, high = geo.rrect(333, 94, 7.5, 5, 0, 70.4), geo.rrect(339, 100, 10.5, 5, 0, 70.4)  # a sloping step, 3 mm wide
    geo.cut(ob, [geo.loft("s", [geo.xy(low, lambda x, y: deck(y) - 1.6), geo.xy(high, lambda x, y: deck(y) + 0.02), geo.xy(high, 130)], None)], c)

    def top(x, y):
        return lerp(TOP, y) - 1.3

    upper = geo.rrect(334, 167, 8, 5, 0, 341.5)
    geo.cut(ob, [geo.loft("s", [geo.xy(upper, top), geo.xy(upper, 140)], None)], c)
    commodore.paint(ob, m["step"], lambda q: abs(field(q.center.x, q.center.y)) < 0.8 and abs(q.center.z - deck(q.center.y) + 0.8) < 0.6)
    geo.cut(ob, [body("s", None, WALL, inner)], c)
    x0, x1, y0, y1 = CUT
    geo.cut(ob, [geo.prism("s", geo.rrect(x1 - x0, y1 - y0, 0.8, 2, 0, (y0 + y1) / 2), "z", 44, 140, None)], c)
    geo.cut(ob, [geo.prism("s", geo.rrect(17.6, 17.2, 0.8, 2, 152, 107.4), "z", 60, 140, None)], c)
    for s in (-1, 1):
        cutters = []
        for k, y in enumerate(SLOTS):
            low = 50 + 24 * k / 17
            cutters.append(geo.prism("s", geo.rrect(4.4, 130 - low, 2.1, 3, y, (130 + low) / 2), "x", s * 177.2, s * 205, None))
        geo.cut(ob, cutters, m["deep"])
    shade_slots(ob, m["deep"], arts["slotwall"][0])
    # the open rear: two corner posts and the lid's band stay
    geo.cut(ob, [geo.box("s", (303, 60, 110), (0, 460, -26.4), None, 0)], c)
    # lid: outside its seams, inside them
    lx, rx = LID[1], LID[2]
    y0 = LID[0]

    def plan(g):
        return [(-lx - g, y0 - g), (lx + g * 0.5, y0 - g), (rx + g * 0.5, 470), (-rx - g, 470)]

    lid = ob.copy()
    lid.data = ob.data.copy()
    ob.users_collection[0].objects.link(lid)
    lid.name = "lid"
    geo.cut(ob, [geo.prism("s", plan(0.9), "z", 60, 160, None)], c)
    _, lid = geo.part(lid, geo.prism("s", plan(-0.45), "z", 60, 160, None), c)
    import bpy

    bpy.data.objects.remove(_)
    slots = [geo.prism("s", geo.rrect(5, 9.4, (2.4, 2.4, 2.4, 2.4), 4, x, 94.4), "y", 440, 460, None) for x in (124, -126)]
    geo.cut(lid, slots, d)
    out = [lid]
    for a, b, inner in ((97.5, 151.0, 1), (-100.5, -153.0, -1)):  # the two lifting tabs
        lo, hi = min(a, b), max(a, b)
        prof = [(446, 82.6), (453.6, 82.6), (455.4, 84.2), (455.4, 87.8), (454, 89), (446, 89)]
        tab = geo.prism("tab", prof, "x", lo, hi, c, 0.5, 2)
        geo.cut(tab, [geo.box("s", (hi - lo - 9, 3, 1.3), ((lo + hi) / 2 + inner * 2, 456, 85.8), None, 0)], c)
        out.append(tab)
    under = [(143.5, 58), (143.5, 77), (163, 79), (168, 86), (240, 102), (430, 102), (430, 58)]
    fill = [geo.prism("fill_top", under, "x", -165, 165, d)]
    side = [(249, 12), (441.5, 12), (441.5, 84), (446.5, 84), (446.5, 102), (440.5, 109), (249, 106.6)]  # up to the roof and the rear wall
    fill += [geo.prism("fill_vent", side, "x", *sorted((s * 175.5, s * 176.5)), d) for s in (-1, 1)]
    post = [(176, 12), (191.6, 12), (191.6, 45), (188.9, 101.2), (183.5, 108.6), (176, 109.2)]  # closes the corner post behind the last slot
    fill += [geo.prism("fill_post", [(s * x, z) for x, z in post], "y", 439.4, 440.2, d) for s in (-1, 1)]
    return [ob, *crossbar(m)], out, fill


def base(m, arts):
    """Grained dark sheet: flat, bent up to the front lip; slots, feet, screws and label as on the photographed one."""
    mat, f = m["pan"], FLOOR
    out = [(-190.6, BEND), (-190.6, 440)] + [(-190.6 + arc(t, 8), 440 + t) for t in (2, 4, 6, 7.6)] + [(-152.6, 448)]
    plan = out + [(-152.6, 442.6), (152.6, 442.6)] + [(-x, y) for x, y in out[::-1]]
    flat = geo.prism("base", plan, "z", f + 0.2, f + 1.3, mat)
    xs = [-94.6 + 7.95 * i for i in range(4)] + [-53.4 + 7.66 * i for i in range(25)]
    geo.cut(flat, [geo.prism("s", geo.rrect(3.2, 34.5, 1.5, 2, x + 1.6, 99.4), "z", -5, 12, None) for x in xs], mat)
    p = [flat]
    for w, y in ((190.6, BEND),):  # the middle points keep its centre low: the bake then lights it as an underside
        rise = [(-w, y, f + 0.2), (-60, y, f + 0.2), (60, y, f + 0.2), (w, y, f + 0.2), (188.6, 14, 33.4), (180, 3.4, 39.8), (-180, 3.4, 39.8), (-188.6, 14, 33.4)]
        p.append(geo.hull("bent", rise, [(a, b + 0.6, c + 1.1) for a, b, c in rise], mat))
    for x, y, t in ((-160.5, 82, 0), (150, 82, 0), (-157, 403, 12), (150.6, 403, 0)):  # soft square feet
        foot = geo.loft("foot", [geo.xy(geo.rrect(q, q, 1.5, 2), z) for q, z in ((21.6, f + 0.3), (21.6, 1.2), (19.6, 0))], m["rubber"])
        p.append(geo.move(foot, (x, y, 0), (0, 0, t)))

    def turned(name, rings, x, y, mat, n=10):
        return geo.loft(name, [geo.xy(geo.rrect(2 * r, 2 * r, r, n // 4, x, y), z) for r, z in rings], mat)

    z = f + 0.2
    for x, y, r in ((-56.5, 160.4, 3.2), (87.1, 200.9, 3.4), (148.7, 159, 3.2), (-32.1, 335.9, 4.6), (34, 327.6, 4.6), (94.1, 327.8, 4.6)):
        p.append(turned("dome", [(r, z + 0.1), (r * 0.85, z - 0.9), (r * 0.4, z - 1.5)], x, y, mat))
    for x, y in ((-53.4, 425), (8.9, 425), (68.1, 425), (150.4, 425)):
        ring = [Vector((x + 4 * math.cos(math.radians(a)), y + 4 * math.sin(math.radians(a)), 0)) for a in range(0, 360, 60)]
        p.append(geo.loft("hex", [[Vector((q.x, q.y, h)) for q in ring] for h in (z + 0.1, z - 1.2)], m["steel"]))
    screws = [(-143.3, 211.6), (-75.3, 211.6), (-76.8, 407.2), (-182.6, 259), (182.6, 259), (-184.4, 412.7), (184.4, 412.7), (-182.6, 125), (182.6, 125)]
    for x, y in screws:
        p.append(turned("screw", [(3.3, z + 0.1), (3.0, z - 0.9), (1.8, z - 1.5)], x, y, m["black"]))
        for w, h in ((3.4, 0.8), (0.8, 3.4)):
            p.append(geo.face("cross", [(x + a * w / 2, y + b * h / 2, z - 1.54) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, -1), m["void"]))
    from commodore import rounded

    p.append(rounded({"plate": m["sheet"]}, arts, "rating", 84, 76, 2.6, (17.6, 379.7, z - 0.08), (-1, 0, 0), (0, 1, 0)))
    p.append(geo.box("fill_slots", (260, 44, 0.5), (18, 99, 6.5), m["void"], 0))
    return p


def far(mat):
    """Silhouette: the outer skin at a few stations, open rear closed at the panel."""
    st = [0, 4.2, 11.4, BEND, 131, 142, 161.7, 166.3, 184, 240, 441, 450.4]
    ob = body("f", mat, 0, st)
    geo.cut(ob, [geo.box("s", (303, 10, 110), (0, PANEL + 5, -26.4), None, 0)], mat)
    return [ob]


def desk(obs):
    return place(obs, (0, Y0, 0), 0)
