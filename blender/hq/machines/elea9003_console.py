"""The console of the ELEA 9003: the L-shaped hood with the panel and the desk, the narrow body behind it, the feet, all round caps."""

import math

import geo
import pipeline as pl
from machines import elea9003_layout as lay
from machines import elea9003_live as live

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HW = lay.W / 2
TILT = math.degrees(lay.SLOPE)


def brush(ob, mm=512.0):
    """Give the picture layer the box projection that the aluminium tile needs, streaks upright."""
    me = ob.data
    uv = pl.layer(me, "art").data
    for p in me.polygons:
        n = [abs(c) for c in p.normal]
        ax = n.index(max(n))
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (co[a] / mm, co[b] / mm)
    return ob


def alu(m, name, size, at, r=1.0, seg=1):
    return brush(geo.box(name, size, at, m["alu"], r, seg))


def lay_down(ob):
    """From the flat plane z = 0, y = way along the desk, to the sloping desk top."""
    return geo.move(ob, (0, 0, lay.JOIN), (TILT, 0, 0))


def hood(m):
    """The black skin of the L as one bent sheet, 6 mm thick, between two light side sheets."""
    yf, zf = lay.DESK
    under = (lay.JOIN - 82 - (zf - lay.EDGE)) / (207 - yf - 7)
    path = [(lay.SEAM, lay.H - 2), (0, lay.H - 2), (0, lay.JOIN), (yf, zf), (yf + 7, zf - lay.EDGE), (207, lay.JOIN - 82), (lay.SEAM, lay.JOIN - 82)]
    t = 6
    inner = [(lay.SEAM, lay.H - 2 - t), (t, lay.H - 2 - t), (t, lay.JOIN - t), (yf + t, zf - t), (yf + 7 + t, zf - lay.EDGE + t), (207, lay.JOIN - 82 + t), (lay.SEAM, lay.JOIN - 82 + t)]
    skin = geo.prism("hood", path + inner[::-1], "x", -HW + 1.5, HW - 1.5, m["el_gloss"], 1.6, 2)
    w, z0, z1 = lay.DOOR
    geo.cut(skin, [geo.box("c", (2 * w + 2.4, 40, z1 - z0 + 2.4), (0, 0, z0 - 1.2), None, 0)], m["el_void"])
    s0, s1, k = lay.KB
    geo.cut(skin, [lay_down(geo.box("c", (2 * k + 2, s0 - s1 + 2, 40), (0, (s0 + s1) / 2, -20), None, 0))], m["el_void"])
    out = [skin]
    b = 9
    side = [(lay.SEAM, lay.H), (b, lay.H), (b, lay.JOIN - b), (yf + b, zf - b - 1), (yf + b + 6, zf - lay.EDGE), (207, zf - lay.EDGE + under * (207 - yf - 7)), (lay.SEAM, lay.JOIN - 82)]
    for s in (-1, 1):
        out.append(geo.prism("sheet", side, "x", s * (HW - 1.5), s * (HW + 0.5), m["el_white"], 0.7, 1))
    out.append(geo.box("hood_top", (lay.W - 2, lay.SEAM - b, 2.5), (0, (lay.SEAM + b) / 2, lay.H - 2), m["el_white"], 0.8, 1))
    out.append(lay_down(geo.box("wear", (lay.W - 6, 1.3, 0.5), (0, lay.DESK[0] / math.cos(lay.SLOPE) + 2.0, -0.1), m["el_worn"], 0)))  # paint worn off along the edge
    # the small plate at the top of the panel, with its letters
    out += [geo.box("badge", (37, 2, 16), (0, -1, 1573), m["el_dull"], 0.6, 1)]
    return out


def small_badge(m, arts):
    return geo.decal("badge_p", 34, 13, (0, -2.15, 1581), (1, 0, 0), (0, 0, 1), m["print"], arts["small"])


def door(m, arts):
    """The framed field of 40 x 31 tiles."""
    w, z0, z1 = lay.DOOR
    out = [geo.box("door", (2 * w, 12, z1 - z0), (0, 5.2, z0), m["el_black"], 1.2, 1)]
    x0, top, nc, nr = lay.PANEL
    W, H = nc * lay.T, nr * lay.T
    out.append(geo.box("field", (W + 1.6, 3, H + 1.6), (0, -1.8, top - H - 0.8), m["el_black"], 0.5, 1))
    out.append(geo.decal("tiles", W, H, (0, -3.42, top - H / 2), (1, 0, 0), (0, 0, 1), m["panel"], arts["panel"]))
    seam = x0 + 26 * lay.T
    out.append(geo.box("seam", (0.8, 0.4, z1 - z0 - 4), (seam, -0.9, z0 + 2), m["el_worn"], 0))
    for x in (-w + 1, w - 1):
        out.append(geo.box("line", (0.7, 0.4, z1 - z0 - 3), (x, -0.9, z0 + 1.5), m["el_seam"], 0))
    for z in (z0 + 1, z1 - 1.7):
        out.append(geo.box("line", (2 * w - 3, 0.4, 0.7), (0, -0.9, z), m["el_seam"], 0))
    out.append(geo.cylinder("latch", 4.5, -8, 0, "y", m["el_steel"], (0, 978), 14, 0.8))
    return out


def desk_keys(m, arts):
    s0, s1, k = lay.KB
    mid = (s0 + s1) / 2
    W, D = lay.KEYS[0] * lay.T, lay.KEYS[1] * lay.T
    out = [geo.box("tray", (2 * k, s0 - s1, 12), (0, mid, -11.6), m["el_gloss"], 1.4, 2)]
    for y in (s0 - 1, s1 + 1):
        out.append(geo.box("rim", (2 * k - 2, 0.8, 0.5), (0, y, 0.2), m["el_rim"], 0))
    for x in (-k + 1, k - 1):
        out.append(geo.box("rim", (0.8, s0 - s1 - 2, 0.5), (x, mid, 0.2), m["el_rim"], 0))
    out.append(geo.box("bed", (W + 1.6, D + 1.6, 1.4), (0, mid, 0), m["el_black"], 0.4, 1))
    out.append(geo.decal("keytiles", W, D, (0, mid, 1.6), (1, 0, 0), (0, 1, 0), m["print"], arts["keys"]))
    ring = geo.cylinder("lock", 6.5, 0, 1.8, "z", m["el_dull"], (-11, s1 + 10), 18, 0.5)
    out += [ring, geo.cylinder("hole", 4, 1.8, 2.0, "z", m["el_void"], (-11, s1 + 10), 14)]
    return [lay_down(o) for o in out]


def round_caps(name, spots, rad, n, mats, sides, uv, bare=""):
    """All round caps of a field in one mesh. spots: (x, v, kind, height); the printed face lies in the plane (x, v) of the tiles,
    `uv` gives its place on the sheet, `sides` the plain colour of the side. The top edge has a small chamfer in the colour of the rim.
    Caps of the kinds in `bare` get no face: theirs is a part of its own."""
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("art")
    ring = [(math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    for x, v, kind, h in spots:
        low = [bm.verts.new((x + rad * c, v + rad * s, 0)) for c, s in ring]
        top = [bm.verts.new((x + (rad - 0.25) * c, v + (rad - 0.25) * s, h)) for c, s in ring]
        which, plain = sides[kind]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((low[i], low[j], top[j], top[i]))
            f.material_index = 1
            for lp in f.loops:
                lp[layer].uv = plain
        if kind in bare:
            continue
        f = bm.faces.new(top)
        f.material_index = which
        for lp, (c, s) in zip(f.loops, ring, strict=True):
            lp[layer].uv = uv(x + rad * c, v + rad * s)
    ob = geo._link(name, bm, None)
    for mat in mats:
        ob.data.materials.append(mat)
    return ob


def panel_caps(m, arts):
    """The caps, and {name: lens} of the lamps among them."""
    flat = arts["flat"]
    side = {"k": (0, flat["el_cap"]), "d": (0, flat["el_cap"]), "y": (0, flat["el_capo"]), "w": (0, flat["el_capw"])}
    u0, v0, u1, v1 = arts["panel"]
    x0, top, nc, nr = lay.PANEL
    W, H = nc * lay.T, nr * lay.T
    uv = lambda x, z: (u0 + (u1 - u0) * (x - x0) / W, v1 - (v1 - v0) * (top - z) / H)  # noqa: E731
    spots = [(*lay.tile(c, r), kind, live.CAP[kind]) for (c, r), (_, kind) in lay.buttons().items()]
    ob = round_caps("caps_panel", spots, live.FACE, live.CORNERS, (m["panel"], m["print"]), side, uv, bare="kdy")
    lamps = live.lenses(m, uv)
    for o in (ob, *lamps.values()):
        geo.move(o, (0, -3.4, 0), (90, 0, 0))
    return ob, lamps


def desk_caps(m, arts):
    flat = arts["flat"]
    side = {"o": (0, flat["el_capo"]), "g": (0, flat["el_cap"]), "w": (0, flat["el_capw"])}
    u0, v0, u1, v1 = arts["keys"]
    W, D = lay.KEYS[0] * lay.T, lay.KEYS[1] * lay.T
    y0 = (lay.KB[0] + lay.KB[1]) / 2 - D / 2
    uv = lambda x, y: (u0 + (u1 - u0) * (x + W / 2) / W, v0 + (v1 - v0) * (y - y0) / D)  # noqa: E731
    spots = [(*lay.key(c, r), kind, 9.0 if kind == "w" else 10.0) for (c, r), (_, kind) in lay.key_buttons().items()]
    ob = round_caps("caps_desk", spots, lay.DESK_CAP, 14, (m["print"], m["print"]), side, uv)
    geo.move(ob, (0, 0, 1.6))
    return lay_down(ob)


def feet(m, y0, y1, half, name="foot"):
    """A pair of black feet: upright outside, sloping at 45 degrees inside."""
    out = []
    for s in (-1, 1):
        p = [(s * half, 0), (s * (half - 65), 0), (s * (half - 277), lay.FOOT - 38), (s * (half - 277), lay.FOOT), (s * half, lay.FOOT)]
        out.append(geo.prism(name, p if s < 0 else p[::-1], "y", y0, y1, m["el_foot"], 1.5, 1))
    return out


def body(m, arts):
    y0, y1, z0 = lay.SEAM + 1.5, lay.BACK, lay.FOOT
    d = y1 - y0
    out = []
    for s in (-1, 1):
        p = [(212, z0), (y1, z0), (y1, lay.H), (y0, lay.H), (y0, lay.JOIN - 85), (212, lay.JOIN - 85)]
        out.append(geo.prism("body_side", p, "x", *sorted((s * (HW - 2), s * (HW + 0.5))), m["el_white"], 0.7, 1))
    out.append(geo.box("body_rear", (lay.W - 6, 2.5, lay.H - z0 - 10), (0, y1 - 1.5, z0), m["el_black"], 0.6, 1))
    out.append(geo.box("body_floor", (lay.W - 6, y1 - 214, 4), (0, (y1 + 214) / 2, z0), m["el_black"], 0.6, 1))
    top = geo.box("body_top", (lay.W - 6, d - 1, 3), (0, (y0 + y1) / 2, lay.H - 14), m["el_black"], 0.6, 1)
    out.append(top)
    for i in range(16):  # ribs of the vent in the top
        out.append(geo.box("rib", (780, 5, 6), (0, y0 + 60 + 11 * i, lay.H - 11), m["el_foot"], 0))
    out.append(geo.box("strip", (820, 26, 10), (0, y1 - 40, lay.H - 11), m["el_foot"], 2, 2))
    out.append(geo.box("dark", (lay.W - 10, 2, 60), (0, 216, lay.JOIN - 92), m["el_void"], 0))  # behind the gap over the lower sheet
    out += feet(m, 214, y1, HW - 4)
    g = 2 * (HW - 70)
    out.append(geo.box("grille", (g, 3, 205), (0, 330, 42), m["el_foot"], 0))
    out.append(geo.decal("grille_p", g - 6, 190, (0, 328.2, 146), (1, 0, 0), (0, 0, 1), m["print"], arts["grille"]))
    return out


def lower(m):
    """The light sheet under the desk with its two pairs of small screws."""
    out = [alu(m, "lower", (lay.W - 14, 2.5, lay.JOIN - 84 - lay.FOOT), (0, 210, lay.FOOT + 1), 0.8)]
    for x in (-235, -219, 219, 235):
        out.append(geo.cylinder("screw", 3.4, 207.6, 209, "y", m["el_void"], (x, 408), 10))
    return out
