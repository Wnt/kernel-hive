"""Case of the Commodore Plus/4: upper half with the ribs and the name strip, lower tray. Machine frame (mm): x from the
middle, y = 0 at the front edge, z = 0 under the tray. Heights are lines through points scaled from the square side view."""

import math

import geo
from commodore import plate, rounded
from machines import plus4_keys as kb
from machines.plus4_keys import field

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

W, T = 167.2, 2.5
RIBS, PITCH, RX = 48, 6.22, 147.6
LEAN = 0.115  # the tray's rear wall
SLEAN = 0.14  # and its sides


def flat(m):
    """Prints without gloss, and one material fewer to draw."""
    return {**m, "plate": m["flat"], "decal": m["flat"]}


def part(y):
    return 11.8 + (y - 4.3) * 0.1238


def flank(y):
    return 20.1 + (y - 4.8) * 0.1396


def deck(y):
    return 49 + (y - 141) * 0.1455


def rib(y):
    return 54.8 + (y - 162) * 0.138


def union(ob, others):
    """`ob` and overlapping closed bodies (consumed) as one skin."""
    for o in others:
        m = ob.modifiers.new("u", "BOOLEAN")
        m.object, m.operation, m.solver = o, "UNION", "EXACT"
        geo.apply_mods(ob)
        bpy.data.objects.remove(o)
    geo.shade(ob)
    return ob


def plan(hw, y0, y1, r, z):
    return geo.xy(geo.rrect(2 * hw, y1 - y0, max(r, 0.4), 3, 0, (y0 + y1) / 2), z)


def body(t=0.0, over=0.0):
    """Upper half without its deck; `t` is the wall, for the hollow inside."""
    d = t * 1.1
    s = [
        plan(W - t, 4.2 + t, 201 - t, 2.5, lambda x, y: part(y) + 0.3 - over),
        plan(W - 0.2 - t, 4.6 + t, 200.6 - t, 2.5, lambda x, y: flank(y) - 1.6 - d),
        plan(W - 0.8 - t, 5.2 + t, 200 - t, 2.4, lambda x, y: flank(y) - 0.4 - d),
        plan(W - 2.2 - t, 6.6 + t, 198.8 - t, 2.2, lambda x, y: flank(y) - d),
        plan(160.2 - t, 15.5 + t, 196.5 - t, 2.0, lambda x, y: flank(y) + 0.2 - d),
        plan(157.2 - t, 20.6 + t, 194.5 - t, 1.6, lambda x, y: field(y) - d),
    ]
    return geo.loft("upper", s, None)


def deck_body(t=0.0):
    q = 0.0 if not t else t * 0.75

    def base(x, y):
        return 38.2 + (y - 127.5) * 0.108 - (6 if t else 0)

    e = 7.5 if t else 0  # the hollow goes down through the key field's underside
    return geo.loft("deck", [plan(160.4 - q - e * 0.3, 127.5 + q + e * 0.4, 199.7 - q - 2, 1.5, base), plan(149.5 - q, 141 + q, 193 - q, 1.2, lambda x, y: deck(y) - t)], None)


def notch(t=0.0, low=-20.0):
    """What is cut away for the ribs: a shallow bed on the deck and the rear wall behind them."""
    a, b, c = 156.0 - t, RX + t, 197.5 - t
    pts = [(a, 90), (a, rib(a) - 4.6 - t), (c, rib(c) - 4.6 - t), (c, low), (230, low), (230, 90)]
    return geo.prism("notch", pts, "x", -b, b, None)


def fin(m, x, prof, w=2.7):
    """One rib with a small radius on its long edges."""
    cy, cz = 178.0, 48.0

    def sec(i, x):
        return [Vector((x, y - i * (1 if y > cy else -1 if y < 160 else 0), z - i * (1 if z > cz else 0))) for y, z in prof]

    h = w / 2
    return geo.loft("fin", [sec(0.4, x - h), sec(0, x - h + 0.4), sec(0, x + h - 0.4), sec(0.4, x + h)], m)


def rib_x():
    return [(i - (RIBS - 1) / 2) * PITCH for i in range(RIBS)]


def upper(m, arts):
    k = m["case"]
    ob = union(body(), [deck_body()])
    ob.data.materials.clear()
    ob.data.materials.append(k)
    geo.cut(ob, [notch()], None)
    gap = union(body(T, 6.0), [deck_body(T)])
    geo.cut(gap, [notch(T)])
    geo.cut(ob, [gap], k)
    # keys, arrows, light
    geo.cut(ob, [geo.prism("k", kb.openings(), "z", 0, 80, None)], k)
    geo.cut(ob, [geo.prism("a", p, "z", 0, 80, None) for p in kb.arrows(0.7)], k)
    geo.cut(ob, [geo.box("led", (6.6, 2.3, 30), (-134.6, 27.2, 10), None, 0)], k)
    lean = math.degrees(math.atan2(8.8, 11))
    y, z = kb.bevel_frame(0.32)
    tools = [geo.move(geo.box("f", (x1 - x0 + 1.4, kb.FH + 1.2, 16), (0, 0, -8), None, 0), ((x0 + x1) / 2, y, z), (lean, 0, 0)) for _, x0, x1 in kb.FKEYS]
    geo.cut(ob, tools, k)
    # hairline round the key panel, and the bed of the name strip
    y0, y1 = 22.4, 124.4
    line = [geo.xy(geo.rrect(2 * hx, b - a, 1.2, 3, 0, (a + b) / 2), lambda x, y, d=d: field(y) + d)
            for hx, a, b, d in ((155.6, y0, y1, 2), (155.6, y0, y1, -0.7), (155.05, y0 + 0.55, y1 - 0.55, -0.7), (155.05, y0 + 0.55, y1 - 0.55, 2))]  # fmt: skip
    geo.cut(ob, [geo.loft("line", line, None, closed=True)], m["seam"])
    bx, by, tilt = (-128.3 + 16.8) / 2, 147.5, math.degrees(math.atan(0.1455))
    geo.cut(ob, [geo.move(geo.box("bed", (146, 11.4, 5), (0, 0, -0.7), None, 0), (bx, by, deck(by)), (tilt, 0, 0))], k)
    # two rows of slots in the bed between the ribs
    tools = []
    for a, b in ((159.5, 175.8), (178.6, 194)):
        tools += [geo.box("s", (3.3, b - a, 16), (x + PITCH / 2, (a + b) / 2, 42), None, 0) for x in rib_x()[:-1]]
    geo.cut(ob, tools, k)
    geo.shade(ob, math.radians(30))
    out = [ob]
    prof = [(156, 50.6), (162, 54.9), (199.1, 60), (200.9, 58.8), (201.8, 56), (201.8, part(201.8) + 0.3), (196.6, part(196.6) + 0.3), (196.6, 53)]
    for x in rib_x():
        out.append(fin(k, x, prof))
    out.append(geo.move(plate(flat(m), arts, "badge4", 145, 11, (0, 0, -0.55), (1, 0, 0), (0, 1, 0)), (bx, by, deck(by)), (tilt, 0, 0)))
    out.append(geo.move(geo.box("fill_vent", (292, 38, 1), (0, 177, 0), m["black"], 0), (0, 0, 40.5)))
    lamp = geo.box("lamp", (6.3, 2.0, 5), (-134.6, 27.2, field(27.2) - 5.7), m["lamp4"], 0)
    out.append(lamp)
    for sx in (-1, 1):  # two hooks on the front seam
        out.append(geo.box("hook", (10, 1.6, 2.2), (sx * 48.5, 3.9, part(4) + 6.6), k, 0.3, 1))
    return out


def tray_body(t=0.0):
    lift = T if t else 0.0
    s = [plan(W - t, 4.2 + t, 201 - t, 2.5, lambda x, y: part(y) - 0.3 + (6 if t else 0))]
    if t:
        s.append(plan(W - t, 4.2 + t, 201 - t, 2.5, lambda x, y: part(y) - 0.3))
    s += [
        plan(W - 0.2 - t, 4.4 + t, 200.8 - t, 2.5, lambda x, y: part(y) - 4.9 + lift * 0.4),
        plan(145.3 - t, 17.4 + t, 195 - t, 2.0, lambda x, y: part(y) - 9.2 + lift * 0.7 if not t else max(part(y) - 9.2 + lift * 0.7, 3.0)),
        plan(145.4 - t, 21.4 + t, 192.0 - t, 2.0, 0.9 + lift * 0.7),
        plan(144.6 - t, 22.2 + t, 191.2 - t, 1.8, lift),
    ]
    for p in s[-3]:  # the sides lean evenly, so their upper edge runs outwards to the rear
        p.x += math.copysign(0.17 * p.z, p.x)
    return geo.loft("tray", s, None)


def tray(m, arts):
    """Hollow lower half with its underside; the port openings are cut by plus4_rear."""
    k = m["case"]
    ob = tray_body()
    ob.data.materials.append(k)
    back = geo.box("n", (2 * RX, 20, 30), (0, 207.5, part(199) - 3.4), None, 0)
    geo.cut(ob, [back])
    gap = tray_body(T)
    geo.cut(gap, [geo.box("n", (2 * RX + 2 * T, 20, 40), (0, 207.5 - T, part(199) - 3.4 - T), None, 0)])
    geo.cut(ob, [gap], k)
    # vents: 17 at the side, 18 and 18 in front; feet sit in square recesses
    v = [geo.box("v", (23, 3.4, 8), (129.6, 154.5 - 6.13 * i, -4), None, 0) for i in range(17)]
    geo.cut(ob, v, k)
    for a in (115.6, -13.4):
        geo.cut(ob, [geo.box("v", (3.4, 19, 8), (a - 6.24 * i, 34.5, -4), None, 0) for i in range(18)], k)
    feet = ((135, 178), (-138.0, 175), (133.5, 34), (-133.5, 34))
    out = [ob]
    for x, y in feet:
        geo.cut(ob, [geo.box("r", (17.5 if y < 50 else 20.5, 20.5 if y > 50 else 19, 2), (min(max(x, -133), 133), y, -1.3), None, 0)], k)
        out.append(geo.cylinder("foot", 6.7, -3.6, 1, "z", m["rubber"], (min(max(x, -133), 133), y), 18, 0))
    out.append(rounded(flat(m), arts, "plate4", 50, 50, 0.6, (-3.3, 103.5, -0.06), (-1, 0, 0), (0, 1, 0)))
    # tongue inside the seam: closes the view through the gap
    hw, a, b = W - T - 0.3, 4.2 + T + 0.3, 194.4
    out.append(geo.loft("tongue", [plan(hw - d, a + d, b - d, 1.0, lambda x, y, h=h: part(y) + h) for d, h in ((0, -4), (0, 2.6), (1.2, 2.6), (1.2, -4))], m["seam"], closed=True))
    for s in (-1, 1):  # end plates of the ribs come down over the ledge
        out.append(geo.prism("cheek", [(195.6, 26.3), (199.6, 26.3), (201.8, 30), (201.8, 35.9), (195.6, 35.9)], "x", *sorted((s * 147.3, s * 150.2)), k))
        out.append(geo.cylinder("scr", 2.6, 2.7, 5.5, "z", m["steel"], (s * 141.5, 19.0), 12))
    # lip along the front, with the ribbed channel behind it
    out.append(geo.box("lip", (335, 3.8, 13.3), (0, 1.9, 6.5), k, 1.1, 2))
    geo.cut(ob, [geo.box("chan", (326, 5.2, 8), (0, 6.0, 1.4), None, 0)], k)
    out.append(geo.prism("sole", [(3, 9.3), (8.5, 9.3), (8.5, 6.2), (9.6, 6.2), (9.6, 10.8), (3, 10.8)], "x", -163.4, 163.4, k))
    for i in range(6):  # they end inside the channel
        out.append(geo.box("web", (1.4, 5.6, 2.8), ((i - 2.5) * 51.5, 6.0, 6.8), k, 0))
    for x in rib_x():  # the ribs run on below the seam
        a = part(201.8) - 0.3
        out.append(geo.box("stub", (2.7, 5.2, 3.6), (x, 199.2, a - 3.3), k, 0))
    for x in (136.5, -8.9, -138):
        out += [geo.cylinder("scr", 3.0, 28.1, 30.5, "z", m["steel"], (x, 197.6), 14, 0)]
        for a, b in ((3.6, 0.8), (0.8, 3.6)):
            out.append(geo.decal("cross", a, b, (x, 197.6, 28.05), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)))
    return out


def far_case(m):
    """Few faces: wedge, deck with a ribbed look left to the colour, tray."""
    k = m["case"]
    two = [(167, 4, 201, lambda x, y: part(y)), (166.5, 5, 200.5, lambda x, y: flank(y) - 1), (157.2, 20.6, 195, lambda x, y: field(y))]
    out = [geo.loft("f", [geo.xy([(-w, a), (w, a), (w, b), (-w, b)], z) for w, a, b, z in two], k)]
    d = [(158, 130, 199, lambda x, y: 40.2 + (y - 130) * 0.1), (149, 141, 199, lambda x, y: deck(y))]
    out.append(geo.loft("f", [geo.xy([(-w, a), (w, a), (w, b), (-w, b)], z) for w, a, b, z in d], k))
    for i in range(12):
        out.append(geo.prism("f", [(156, 50), (162, 55), (200, 60), (201.8, 56), (201.8, 36)], "x", (i - 6) * 24.6 + 1, (i - 6) * 24.6 + 16, k))
    t = [(167, 4, 201, lambda x, y: part(y)), (167, 4, 201, lambda x, y: part(y) - 5), (149, 18, 195, lambda x, y: part(y) - 9.2), (145, 22, 191.5, -3)]
    out.append(geo.loft("f", [geo.xy([(-w, a), (w, a), (w, b), (-w, b)], z) for w, a, b, z in t], k))
    out.append(geo.box("f", (335, 4, 13), (0, 2, 6.5), k, 0))
    return out
