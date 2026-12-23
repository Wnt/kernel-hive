"""Inside of the VIP7801: base with its slides, metal chassis, power supply, and the dark behind the slots.

Cabinet frame of vip7801_case.py.  Places: vip7801_layout.py; sources: vip7801.sources.md, "Inside".
"""

import bits
import geo
import pipeline as pl
from inside import smooth
from machines import vip7801_case as case
from machines import vip7801_layout as lay
from machines import vip7801_rear as rear

T = lay.SHEET
HARNESS = ("wred", "worange2", "wyellow", "wgreen", "wblue", "wbrown", "wblack", "wwhite")


def metals(m, a):
    """The closed model's paints and four more."""
    dark = pl.material("vip_shade", "#08080a", 0.95)
    dark.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    dark.use_backface_culling, dark.blend_method = True, "BLEND"
    return m | {
        "shade": dark,
        "zinc": pl.material("vip_zinc", "#b4b6b0", 0.44, 0.75, grain=a, normal=0.3),
        "bulb": pl.material("vip_bulb", "#2b2e2f", 0.22),
        "boards": pl.material("vip_boards", "#ffffff", 0.42, tex=f"{a}/vip7801_boards.png"),
        "bits": pl.material("vip_bits", "#ffffff", 0.46, tex=f"{a}/vip7801_inside.png"),
    }


def underside(ob, rect, x0, x1, y0, y1):
    """Lay a drawn solder side on the bottom of a board; the picture is drawn as if seen through the board."""
    u0, v0, u1, v1 = rect
    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        if f.normal.z < -0.5:
            for i in f.loop_indices:
                c = ob.data.vertices[ob.data.loops[i].vertex_index].co
                la[i].uv = (u0 + (u1 - u0) * (c.x - x0) / (x1 - x0), v0 + (v1 - v0) * (c.y - y0) / (y1 - y0))


def sheet(m, *polys):
    """Dark faces, one-sided: corners anticlockwise as seen from outside."""
    v = [p for q in polys for p in q]
    f, n = [], 0
    for q in polys:
        f.append(range(n, n + len(q)))
        n += len(q)
    me = bits.bpy.data.meshes.new("shade")
    me.from_pydata(v, [], f)
    me.materials.append(m["shade"])
    ob = bits.bpy.data.objects.new("bits_shade", me)
    bits.bpy.context.collection.objects.link(ob)
    return ob


def zpanel(x0, x1, z0, z1, y):
    """Upright rectangle that looks to the rear."""
    return [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]


# --- dark behind the openings --------------------------------------------------------------------


def seam_shade(m):
    """Behind the seam between front frame and hood."""
    a, b = (case.arch(t, case.WALL + 0.4, 12.0) for t in (-0.02, 0.03))
    return sheet(m, *([a[i], b[i], b[i + 1], a[i + 1]] for i in range(len(a) - 1)))


def foot_shade(m):
    """Between the base and the lower edge of the hood: seen from below, and past the rear corners."""
    out = []
    for s in (-1, 1):
        edge = [(s * (case.half(y, 0) - case.WALL - 0.4), y, 0.5) for y in (84, 150, 230, 310, 380, 431)]
        low = [(s * 204, 431, 0.5), (s * 204, 84, 0.5)]
        q = [*edge, *low]
        out.append(q if s < 0 else q[::-1])
        w = [case.half(431, z) - case.WALL - 0.4 for z in (0, 66)]
        r = [(s * 204, 431.4, 0), (s * w[0], 431.4, 0), (s * w[1], 431.4, 66), (s * 204, 431.4, 66)]
        out.append(r if s < 0 else r[::-1])
    return sheet(m, *out)


def hood_shade(m):
    """Under the air slots of the roof; belongs to the hood."""
    r = case.roof
    return sheet(
        m, [(-108, 143, r(143) - 5.5), (106, 143, r(143) - 5.5), (106, 180, r(180) - 5.5), (-108, 180, r(180) - 5.5)]
    )


def rear_shade(m):
    """Behind the slots of the rear panel and in the joint between panel and hood."""
    y = 422.6

    def w(z):
        return case.half(y, z) - case.WALL - 0.8

    x0, x1, z0, z1 = (q + d for q, d in zip(lay.BAY[:4], (-0.4, 0.4, 0, 0.4), strict=True))
    top = case.roof(y) - case.WALL - 1
    left = [(x0, y, 64), (-w(64), y, 64), (-w(top - 9), y, top - 9), (-w(top) + 9, y, top), (x0, y, top)]
    right = [(w(64), y, 64), (x1, y, 64), (x1, y, top), (w(top) - 9, y, top), (w(top - 9), y, top - 9)]
    e = x1 + 0.3  # past the edge of the supply, seen at a slant through the joint
    flank = [(e, y, 66), (e, 446.5, 67.9), (e, 437, 211), (e, y, 211)]
    return sheet(m, left, right, flank, zpanel(x0, x1, z1, top, y), zpanel(-178, 88, 146, 210, 434.4))


# --- base ----------------------------------------------------------------------------------------


def base_inside(m, uv, rects):
    """Side walls with the two slides, the fixed connector at the front, posts for the tube."""
    c = m["rear"]
    out = []
    for s in (-1, 1):
        out.append(geo.box("wall", (2.4, 377, 64), (s * 204.4, 242.5, 2.4), c, 0))
        for z in (20.2, 30.0):
            out.append(geo.box("slide", (8.0, 350, 2.6), (s * 199.4, 254, z), c, 0.5, 1))
    k = bits.Kit(uv, rects)
    x0, x1, _ = lay.TONGUE
    cx, w = (x0 + x1) / 2, x1 - x0 + 12
    top = lay.BRD[4]
    k.at(cx, 61, 0).box(w, 14, 9, "chip", z=top + 0.5, taper=0.4, floor=True)
    k.box(w, 14, 8, "chip", z=top - lay.THICK - 8.5, taper=0.4, floor=True)
    for s in (-1, 1):
        k.box(4, 14, 3, "chip", x=s * (w / 2 - 2), z=top - 2)
        k.box(7, 10, 12, "chip", x=s * (w / 2 - 5), z=2.3)
    for i in range(20):
        k.box(1.8, 0.1, 1.4, "gold", x=(i - 9.5) * 4.2, y=7.05, z=top + 1.4)
    for sx in (-1, 1):  # posts behind the black panel that hold the tube by its ears
        for ss in (-1, 1):
            p, q = (
                geo.Vector((case.TUBE[0] + sx * 135, *case.on_front(case.TUBE[1] + ss * 104.5, d))) for d in (5.5, 63.4)
            )
            k.at().wire([p, q], 4.6, "black", 10)
            k.poly([len(k.v) - 10 + i for i in range(10)], "black")
    return [*out, k.make("bits_base", m["bits"])]


# --- chassis --------------------------------------------------------------------------------------


def chassis(m, uv, rects):
    """Sheet metal that carries the supply's rail and the rear panel, a side panel on either side of the tube, open at the front."""
    g = m["zinc"]
    x0, x1, z0, z1, _ = lay.BAY
    y0, y1 = lay.DECK_Y
    out = [geo.box("deck", (300, y1 - y0, T), (-50, (y0 + y1) / 2, lay.DECK), g, 0), geo.box("deck", (100, y1 - 121, T), (149, (y1 + 121) / 2, lay.DECK), g, 0),
           geo.box("wall", (T, y1 - 121, 134), (lay.WALL_X + T / 2, (y1 + 121) / 2, lay.DECK), g, 0),
           geo.box("lip", (9, y1 - 121, T), (lay.WALL_X + 5.6, (y1 + 121) / 2, lay.DECK + 133), g, 0),
           geo.box("lip", (300, T, 4.5), (-50, y0, lay.DECK - 4), g, 0),
           geo.prism("wall", [(y0, lay.DECK), (y1, lay.DECK), (y1, lay.SIDE_TOP), (168, lay.SIDE_TOP), (152, lay.SIDE_TOP - 30)], "x", -200.2, -199, g),
           geo.box("lip", (T, y1 - 121, 7), (198.6, (y1 + 121) / 2, lay.DECK), g, 0)]  # fmt: skip
    top = 206.0
    back = geo.prism(
        "back", [(-200, lay.DECK), (200, lay.DECK), (195, top + 6), (-195, top + 6)], "y", y1 - 0.8, y1 + 0.4, g
    )
    geo.cut(back, [geo.prism("s", [(x0 - 0.4, z0 - 2), (x1 + 0.4, z0 - 2), (x1 + 0.4, z1 + 0.4), (x0 - 0.4, z1 + 0.4)], "y", y1 - 5, y1 + 5, None),
                   geo.prism("s", geo.rrect(262, 60, 4, 3, -45, 180), "y", y1 - 5, y1 + 5, None)], g)  # fmt: skip
    out.append(back)
    for s in (-1, 1):
        for z in (90, 205):  # blocks that hold the moulded panel
            out.append(geo.box("block", (9, 9, 9), (s * 188 if z > 100 or s < 0 else 194, y1 + 4.6, z), m["rear"], 0))
    # rail for the supply: a T, as in fig. 2
    xr = lay.WALL_X + T
    out += [
        geo.box("rail", (1.6, 262, 5), (xr + 0.8, 288, 139.5), m["steel"], 0),
        geo.box("rail", (1.6, 262, 9), (xr + 2.3, 288, 137.5), m["steel"], 0),
    ]
    k = bits.Kit(uv, rects)
    zc, h = sum(lay.FINGERS) / 2, lay.FINGERS[1] - lay.FINGERS[0] + 10
    for x in (102.6, 112.6):  # upright connector that takes the supply's contact board
        k.at(x, 128, zc - h / 2).box(5.6, 16, h, "chip", floor=True)
    k.at(107.6, 122, zc - h / 2).box(5, 4, h, "chip", floor=True)
    for s in (-1, 1):
        k.at(107.6, 128, zc + s * (h / 2 - 2) - 2).box(5, 16, 4, "chip", floor=True)
    for i in range(20):
        for x in (105.5, 109.7):
            k.at(x, 136.05, zc + (i - 9.5) * 4.6 - 1).box(0.8, 0.1, 2, "gold", floor=True)
    for i, c in enumerate(HARNESS * 2):  # harness from there to the connector in the base
        z = zc + (i - 7.5) * 5.6
        o = (i % 4) * 2.1
        q = i // 4 * 2.0
        pts = [(107.6, 120, z), (107, 114 - o * 0.4, z - 2), (112 + q, 107 - o, 88), (112 + q, 80 - o, 72 + o * 0.4), (108 + q, 67 - o * 0.6, 58), (90, 58 - o * 0.5, 16 + q),
               (20, 56 - o * 0.5, 9 + q), (-70 - i * 2, 55, 10 + q), (-96 - i * 4, 53.8, 17)]  # fmt: skip
        k.at().wire(smooth(pts, 5), 0.95, c, 5)
    k.at(116, 74, 64).box(14, 12, 2.4, "wblack", floor=True)
    for y in (140, 230, 320, 405):
        for x in (128, 176):
            k.at(x, y, lay.DECK + T).screw(2.4, 0, 1.4)
    for x in (-160, -20, 60):
        k.at(x, 410, lay.DECK + T).screw(2.4, 0, 1.4)
    k.at(-120, 250, lay.DECK + T).tube([(8, 0), (8, 1.6), (5, 1.6), (5, 0.4)], "black", "z", 14)  # grommet
    return [*out, k.make("bits_chassis", m["bits"])]


def split_at(panel, term):
    """The rear panel, already on the desk, sawn along the joint of the supply: (what stays, moulded back of the supply)."""
    x0, x1, z0, z1, r = lay.BAY

    def tool(d):
        return geo.move(geo.prism("s", rear.rect(x0, x1, z0, z1, r, 4, d), "y", 420, 480, None), term)

    copy = panel.copy()
    copy.data = panel.data.copy()
    bits.bpy.context.collection.objects.link(copy)
    inner = panel.data.materials[0]
    fixed = geo.part(panel, tool(0.33), inner)
    mine = geo.part(copy, tool(0.38), inner)
    for o in (fixed[1], mine[0]):
        bits.bpy.data.objects.remove(o)
    return fixed[0], mine[1]


def supply(m, uv, rects):
    """Closed sheet-metal box behind the moulded back; its contact board sticks out in front."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    g = m["zinc"]
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    out = [geo.box("box", (x1 - x0, y1 - y0, z1 - z0), (cx, (y0 + y1) / 2, z0), g, 0.6, 1)]
    a, b = geo.rrect(x1 - x0, z1 - z0, 1, 1, cx, cz), geo.rrect(x1 - x0 - 4, z1 - z0 - 4, 1, 1, cx, cz)
    out.append(
        geo.loft("collar", [geo.xz(a, y1), geo.xz(a, 440), geo.xz(b, 440), geo.xz(b, y1)], m["rear"], closed=True)
    )
    for z in (135.2, 147.2):  # channel that runs on the rail
        out.append(geo.box("channel", (1.4, 236, 1.6), (x0 - 0.7, 290, z), m["steel"], 0))
    k = bits.Kit(uv, rects)
    f0, f1 = lay.FINGERS
    k.at(107.6, 142, f0).box(1.6, 26, f1 - f0, "edgegreen", floor=True)
    for i in range(20):
        for s in (-1, 1):
            k.at(107.6 + s * 0.82, 134.5, (f0 + f1) / 2 + (i - 9.5) * 4.6 - 1.4).box(0.1, 9, 2.8, "gold", floor=True)
    for y in (166, 246, 326, 406):  # screws and the folded edge of the box
        for x in (x0 + 7, x1 - 7):
            k.at(x, y, z1).screw(2.2, 0, 1.2)
        for z in (z0 + 8, z1 - 8):
            k.at(x1, y, z, 0, 90).screw(2.2, 0, 1.2)
    k.at(cx, 286, z1).box(x1 - x0 - 16, 262, 0.35, "plate")
    k.at(x1, 286, cz, 0, 90).box(z1 - z0 - 28, 262, 0.35, "plate")
    return [*out, k.make("bits_psu", m["bits"])]


def shift(obs, by):
    for o in obs:
        geo.move(o, by)
    return obs
