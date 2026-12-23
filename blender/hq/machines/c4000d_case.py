"""Corsair 4000D Airflow, black: front frame and pierced panel, roof, side panels, chassis, feet.

Case frame, mm: x right from the front (-115..115), y front -220.5 .. rear 220.5, z 0 on the desk .. 466. The punched steel
is a repeating picture with open holes on two sheets a plate's thickness apart, cut into columns along the ribs, so every
hole is whole and the dust filter and fans behind it move with the eye."""

import math

import geo
import pipeline as pl

W, F, B, TOP = 115.0, -220.5, 220.5, 466.0
S = F + 26.0  # where the plastic front ends and the steel begins
PITCH, COL = 12.0, 12.0 * math.sqrt(3) / 2
ZT, ZB = 441.9, 441.9 - 33 * 12.0
SHROUD = 127.0
BLACK = "#28282b"
TRAY = 87.0
PORTS = {"power": -30.5, "usb": -11.3, "usbc": 2.9, "jack": 16.8, "reset": 32.0}


def materials(a):
    """See-through sheets are drawn far to near by the middle of all that wears one material, so front and rear have their own."""
    ink, ink2 = f"{a}/c4_print.png", f"{a}/c4_in.png"
    m = {
        "black": pl.material("black", BLACK, 0.5, grain=a, normal=0.16),
        "print": pl.material("print", "#ffffff", 0.5, tex=ink),
        "in": pl.material("in", "#ffffff", 0.45, tex=ink2),
        "steel": pl.material("steel", "#b9babd", 0.3, 1.0),
        "net": pl.material("net", "#1a1a1c", 0.6, tex=f"{a}/c4_filter.png", blend=True),
        "lat": pl.material("lat", BLACK, 0.5, tex=f"{a}/c4_lattice.png", blend=True),
        "lat2": pl.material("lat2", BLACK, 0.5, tex=f"{a}/c4_lattice.png", blend=True),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/c4_decals.png", blend=True),
        "dec2": pl.material("dec2", "#ffffff", 0.5, tex=f"{a}/c4_decals.png", blend=True),
        "glass": pl.material("glass", "#090b0b", 0.04),
        "cable": pl.material("cable", "#141415", 0.72),
    }
    m["veil"] = pl.material(
        "veil", "#020202", 0.9, 1.0
    )  # the gloom inside: the viewer lets daylight fall through every hole
    for name, alpha in (("glass", 0.27), ("veil", 0.85)):
        m[name].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
        m[name].blend_method = "BLEND"
    m["bore"] = pl.material("bore", "#1c1c1e", 0.95)  # seen along the wall, where any gloss would shine white
    m["bore"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    m["veil"].use_backface_culling = True  # seen from outside only, not through the glass
    m["dark"], m["galv"] = m["black"], m["steel"]
    return m


def sw(ob, m, arts, name, mat="print"):
    """Paint an object with one swatch of a sheet."""
    u0, v0, u1, v1 = arts[("in_" if mat == "in" else "sw_") + name][0]
    ob.data.materials.clear()
    ob.data.materials.append(m[mat])
    for p in ob.data.polygons:
        p.material_index = 0
    lay = pl.layer(ob.data, "art").data
    lay.foreach_set("uv", [(u0 + u1) / 2, (v0 + v1) / 2] * len(lay))
    return ob


def tiled(ob, mat, fu, fv):
    """Give a face a repeating picture: fu, fv turn a point into tile units."""
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (fu(c), fv(c))
    return ob


def net(m, pts, axis, at, normal):
    place = {"x": geo.yz, "y": geo.xz, "z": geo.xy}[axis]
    ob = geo.face("net", place(pts, at), normal, m["net"])
    a, b = {"x": (1, 2), "y": (0, 2), "z": (1, 0)}[axis]
    return tiled(ob, m["net"], lambda c: c[a] / (2 * math.sqrt(3)), lambda c: c[b] / 2.0)


def zigzag(x0, col, zt, s, spans):
    """Outline round the holes. `spans`: a column's (first, last) period counted down from zt; line 1, 3, 5... carry corners."""

    def edge(i, line, k, low):
        off = 0 if line % 2 else (0.5 if not low else -0.5)
        return (x0 + line * col, zt - (k + off) * s)

    top, bot = [], []
    for i, (a, b) in enumerate(spans):
        for ln in (i, i + 1):
            top.append(edge(i, ln, a, False))
            bot.append(edge(i, ln, b, True))

    def thin(p):
        return [q for i, q in enumerate(p) if not i or math.dist(q, p[i - 1]) > 1e-6]

    return thin(top), thin(bot)


def columns(m, x0, col, zt, s, spans, y, face, mirror=1, mat="lat"):
    """The see-through sheet over those holes, one four-sided strip a column; a third value: its foot peaks."""
    out = []
    for i, (a, b, *peak) in enumerate(spans):
        q = []
        for ln, low in ((i, True), (i + 1, True), (i + 1, False), (i, False)):
            off = 0 if ln % 2 else (-0.5 if low and not peak else 0.5)
            q.append((mirror * (x0 + ln * col), y, zt - ((b if low else a) + off) * s))
        ob = geo.face("lat", q, (0, face, 0), m[mat])
        out.append(tiled(ob, m[mat], lambda c: (mirror * c.x - x0) / (2 * col), lambda c: (c.z - zt) / s))
    return out


def front(m, arts):
    """Plastic surround with its scooped cheeks, and the removable steel panel."""
    legs = [(-W, 1.5), (-94, 1.5), (-69, 16.2), (69, 16.2), (94, 1.5), (W, 1.5), (W, TOP), (-W, TOP)]
    fr = geo.prism("frame", legs, "y", F, S - 0.6, m["black"])
    for v in fr.data.vertices:
        if v.co.z > TOP - 1 and v.co.y < F + 1:
            v.co.z -= 1.5
    geo.bevel(fr, 0.7, 2)
    zc, half = (25.6 + 460.4) / 2, (460.4 - 25.6) / 2
    prof = [(110, F - 1), (110, F), (108.6, F + 5), (105.6, F + 10), (101, F + 14.5), (95.4, F + 17.6), (95.4, S + 2)]
    geo.cut(fr, [geo.loft("c", [geo.xz(geo.rrect(2 * x, 2 * half, 1.0, 2, 0, zc), y) for x, y in prof], None)])
    out = [fr, *(geo.box("pad", (18, 16, 1.6), (x, F + 13, 0), m["black"], 0.3, 1) for x in (-104, 104))]

    x0 = -7 * COL
    spans = [(0, 33)] * 14
    top, bot = zigzag(x0, COL, ZT, PITCH, spans)
    # the two columns over the badge stop two periods early
    k = 31
    bot = [p for p in bot if abs(p[0]) > COL * 1.01 or abs(abs(p[0]) - COL) < 1e-3]
    cut, n = [], len(bot)
    for i, p in enumerate(bot):
        if abs(p[0]) < 1e-3:
            continue
        cut.append(p)
        if abs(p[0] + COL) < 1e-3 and i < n:
            cut += [(-COL, ZT - (k + 0.5) * PITCH), (0, ZT - k * PITCH), (COL, ZT - (k + 0.5) * PITCH)]
    y = F + 2.0
    side = [(-89.5, 27.1), (89.5, 27.1), (89.5, 459.7), (-89.5, 459.7)]
    pan = geo.prism("sheet", side, "y", y, y + 1.2, m["black"])
    geo.cut(pan, [geo.prism("c", [*top, *reversed(cut)], "y", y - 5, y + 5, None)])
    spans = [(0, 33)] * 6 + [(0, k, True)] * 2 + [(0, 33)] * 6
    panel = [
        pan,
        *columns(m, x0, COL, ZT, PITCH, spans, y + 1.1, -1),
        *columns(m, x0, COL, ZT, PITCH, spans, y + 0.02, -1),
    ]
    for x in (-89.5, 88.3):
        panel.append(geo.box("fold", (1.2, 10, 388), (x + 0.6, y + 6.1, 49.4), m["black"], 0))
    for z in (27.1, 458.5):
        panel.append(geo.box("fold", (170, 10, 1.2), (0, y + 6.1, z), m["black"], 0))
    panel.append(geo.decal("sail", 13.7, 13.2, (0, y - 0.06, 58.9), (1, 0, 0), (0, 0, 1), m["decal"], arts["sail"][0]))
    out.append(net(m, geo.rrect(186, 430, 3, 2, 0, 243), "y", F + 13.5, (0, -1, 0)))
    out.append(geo.face("veil", geo.xz(geo.rrect(188, 432, 3, 2, 0, 243), F + 13.2), (0, -1, 0), m["veil"]))
    # two unseen scraps set the middles: the net's lies behind the veil's for whoever looks from the front
    out.append(geo.face("veil", geo.xz([(-3, 463), (3, 463), (3, 464), (-3, 464)], F + 3), (0, -1, 0), m["veil"]))
    out.append(net(m, [(-3, 460.2), (3, 460.2), (3, 461), (-3, 461)], "y", B - 2, (0, -1, 0)))
    return out, panel


def fan(m, arts, x, z, y0, y1, face, label="hub", name="fan"):
    """120 mm fan: frame, nine blades, hub. `face` is the side the blades show towards."""
    fr = geo.prism(name, geo.rrect(120, 120, 5, 2, x, z), "y", y0, y1, m["black"])
    geo.cut(fr, [geo.cylinder("c", 57.5, y0 - 1, y1 + 1, "y", None, (x, z), 36)], m["bore"])
    out = [fr]
    ym = (y0 + y1) / 2
    for i in range(9):
        t = 2 * math.pi * i / 9
        pts = []
        for r, da, dy in (
            (19, -0.30, -8),
            (38, -0.16, -8),
            (56, -0.10, -7),
            (56, 0.36, 7),
            (38, 0.34, 8),
            (19, 0.24, 8),
        ):
            pts.append((x + r * math.cos(t + da), ym + dy * 0.9, z + r * math.sin(t + da)))
        out.append(geo.face(name, pts, (0, face, 0), m["black"]))
    out.append(geo.cylinder(name, 20.5, y0 + 1, y1 - 1, "y", m["black"], (x, z), 24))
    y = y1 - 0.9 if face > 0 else y0 + 0.9
    u0, v0, u1, v1 = arts[label][0]
    disc = geo.face(
        name,
        geo.xz([(x + 19.6 * math.cos(t * math.pi / 14), z + 19.6 * math.sin(t * math.pi / 14)) for t in range(28)], y),
        (0, face, 0),
        m["print"],
    )
    out.append(
        tiled(
            disc,
            m["print"],
            lambda c: (u0 + u1) / 2 - face * (u1 - u0) * (c.x - x) / 40,
            lambda c: (v0 + v1) / 2 + (v1 - v0) * (c.z - z) / 40,
        )
    )
    for sx in (-52.5, 52.5):
        for sz in (-52.5, 52.5):
            out.append(
                sw(geo.cylinder(name, 2.4, y0 - 0.1, y1 + 0.1, "y", m["print"], (x + sx, z + sz), 8), m, arts, "deep")
            )
    for ob in out:
        ob.name = name
    return out


def roof(m, arts):
    """Steel roof with the filter's recess, and the row of ports."""
    r = geo.prism("roof", [(-W, S), (W, S), (W, B), (-W, B)], "z", 459.4, TOP, m["black"], 0.6, 2)
    cx, cy = -W + 114, S + 221.5
    geo.cut(r, [geo.prism("c", geo.rrect(206, 355, 8, 4, cx, cy), "z", 463.4, TOP + 1, None)])
    y = S + 20.5
    holes = [geo.prism("c", geo.rrect(w, h, q, 2, PORTS[n], y), "z", 461, TOP + 1, None)
             for n, w, h, q in (("power", 13.8, 13.8, 0.6), ("usb", 6.4, 13.4, 0.4), ("usbc", 3.6, 9.4, 1.7), ("reset", 7.1, 7.1, 0.5))]  # fmt: skip
    holes.append(geo.cylinder("c", 3.7, 461, TOP + 1, "z", None, (PORTS["jack"], y), 20))
    geo.cut(r, holes)
    out = [r]
    base = geo.face("roofp", geo.xy(geo.rrect(206, 355, 8, 4, cx, cy), 463.45), (0, 0, 1), m["print"])
    u0, v0, u1, v1 = arts["roof"][0]
    out.append(
        tiled(
            base,
            m["print"],
            lambda c: u0 + (u1 - u0) * (c.y - S - 44) / 355,
            lambda c: v1 - (v1 - v0) * (c.x + W - 11) / 206,
        )
    )
    # buttons and sockets
    out.append(
        geo.prism("btn", geo.rrect(13.2, 13.2, 0.5, 2, PORTS["power"], y), "z", 461.2, TOP - 0.3, m["print"], 0.3, 2)
    )
    sw(out[-1], m, arts, "dark")
    out.append(
        geo.prism("btn", geo.rrect(6.5, 6.5, 0.4, 2, PORTS["reset"], y), "z", 461.2, TOP - 0.3, m["print"], 0.25, 2)
    )
    sw(out[-1], m, arts, "dark")
    up, ri = (0, 1, 0), (1, 0, 0)
    out.append(geo.decal("power", 8, 8, (PORTS["power"], y, TOP - 0.24), ri, up, m["decal"], arts["power"][0]))
    out.append(geo.decal("usbtop", 5.4, 12.4, (PORTS["usb"], y, TOP - 3.0), ri, up, m["print"], arts["usbtop"][0]))
    ring = [
        geo.xy(geo.rrect(w, h, q, 2, PORTS["usb"], y), z)
        for w, h, q, z in ((6.3, 13.3, 0.4, TOP - 0.2), (5.5, 12.5, 0.2, TOP - 0.2), (5.5, 12.5, 0.2, TOP - 4))
    ]
    out.append(sw(geo.loft("ring", ring, m["print"], False, False), m, arts, "olive"))
    out.append(
        sw(
            geo.face("cwell", geo.xy(geo.rrect(3.6, 9.4, 1.7, 2, PORTS["usbc"], y), TOP - 3.5), (0, 0, 1), m["print"]),
            m,
            arts,
            "deep",
        )
    )
    ring = [
        geo.xy(geo.rrect(w, h, w / 2 - 0.05, 3, PORTS["usbc"], y), z)
        for w, h, z in ((3.5, 9.3, TOP - 0.3), (3.1, 8.9, TOP - 0.3), (3.1, 8.9, TOP - 0.8), (3.0, 8.8, TOP - 3.4))
    ]
    out.append(geo.loft("ring", ring[:3], m["steel"], False, False))
    out.append(sw(geo.loft("ring", ring[2:], m["print"], False, False), m, arts, "dark"))
    out.append(
        sw(
            geo.prism("tongue", geo.rrect(0.75, 6.7, 0.3, 1, PORTS["usbc"], y), "z", TOP - 3.4, TOP - 0.8, m["print"]),
            m,
            arts,
            "deep",
        )
    )
    c = (PORTS["jack"], y)
    circ = [geo.xy([(c[0] + q * math.cos(t * math.pi / 10), c[1] + q * math.sin(t * math.pi / 10)) for t in range(20)], z)
            for q, z in ((3.6, TOP - 0.1), (3.2, TOP + 0.1), (2.4, TOP - 0.1), (1.85, TOP - 0.5), (1.85, TOP - 1.4))]  # fmt: skip
    out.append(geo.loft("jack", circ, m["black"], False, False))
    out.append(sw(geo.face("jackw", circ[-1], (0, 0, 1), m["print"]), m, arts, "deep"))
    out.append(geo.decal("icons", 76, 6, (0, S + 8, TOP + 0.04), ri, up, m["decal"], arts["icons"][0]))
    # magnetic filter
    flt = [net(m, geo.rrect(204.6, 353.6, 7.4, 4, cx, cy), "z", TOP - 0.45, (0, 0, 1))]
    rim = [
        geo.xy(geo.rrect(w, h, q, 4, cx, cy), z)
        for w, h, q, z in (
            (205, 354, 7.6, TOP - 1.2),
            (205, 354, 7.6, TOP - 0.3),
            (202, 351, 6.2, TOP - 0.3),
            (202, 351, 6.2, TOP - 1.2),
        )
    ]
    flt.append(geo.loft("rim", rim, m["black"], False, False))
    tx = W - 173
    tab = geo.box("tab", (26, 11, 0.7), (tx, B - 1.5, TOP - 0.1), m["print"], 0)
    flt.append(sw(tab, m, arts, "lime"))
    flt.append(geo.decal("tabp", 26, 11, (tx, B - 1.5, TOP + 0.66), (-1, 0, 0), (0, -1, 0), m["print"], arts["tab"][0]))
    return out, flt


def side(m, x):
    """Glass or steel door, 30..459 high."""
    s = 1 if x > 0 else -1
    y0, y1, z0, z1 = S + 0.4, B - 0.4, 30.0, 459.0
    pts = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    if s > 0:
        p = geo.prism("door", pts, "x", x - 1.0, x, m["black"], 0.4, 1)
        folds = [geo.box("fold", (9, 1, z1 - z0 - 4), (x - 5, y, z0 + 2), m["black"], 0) for y in (y0 + 0.6, y1 - 0.6)]
        return [p, *folds]
    glass = geo.face("pane", geo.yz(pts, x), (-1, 0, 0), m["glass"])
    rim = [
        geo.yz([(y0 + d, z0 + d), (y1 - d, z0 + d), (y1 - d, z1 - d), (y0 + d, z1 - d)], x + e)
        for d, e in ((0, 3.6), (0, 0.5), (0.5, 0), (1.2, 0.05))
    ]
    edge = geo.loft("pane_edge", rim, m["black"], False, False)
    # steel strips glued to the inside, front and rear, that carry the hooks; only an open door shows them. ESTIMATE, after the steel door's
    strips = [
        geo.box("strip", (1.0, 17, z1 - z0 - 6), (x + 4.2, y, z0 + 3), m["black"], 0.3, 1) for y in (y0 + 10, y1 - 10)
    ]
    strips += [
        geo.box("hook", (4.5, 5, 11), (x + 6.8, y, z), m["black"], 0.4, 1)
        for y in (y0 + 3.6, y1 - 3.6)
        for z in (66, 190, 300, 412)
    ]
    return [edge, *strips, glass]


def chassis(m, arts):
    k = m["black"]
    out = []
    # front sheet with three round openings, and the one fan the case came with
    sheet = geo.prism("bulkhead", [(-113, 20), (113, 20), (113, 459.4), (-113, 459.4)], "y", S + 0.6, S + 1.8, k)
    geo.cut(sheet, [geo.cylinder("c", 58, S - 2, S + 4, "y", None, (0, z), 40) for z in (108, 232, 356)])
    out.append(sheet)
    out += fan(m, arts, 0, 232, S + 5, S + 30, -1)
    # floor: rib pressings, filter tray, rear feet
    floor = geo.prism("floor", [(-W + 1, S), (W - 1, S), (W - 1, B - 1), (-W + 1, B - 1)], "z", 29, 30.4, k)
    out.append(floor)
    for x in (-34, 0, 34):
        out.append(geo.box("rib", (9, 118, 1.6), (x, -88, 27.7), k, 0.7, 2))
    fy0, fy1 = 32, 196
    tray = geo.prism("tray", [(-66, fy0), (66, fy0), (66, fy1), (-66, fy1)], "z", 25.4, 29.2, k, 0.6, 1)
    cells = [
        geo.prism("c", geo.rrect(38, 73, 3, 2, x, y), "z", 20, 28.4, None) for x in (-42, 0, 42) for y in (74, 154)
    ]
    geo.cut(tray, cells)
    out.append(tray)
    out.append(net(m, [(-64, fy0 + 2), (64, fy0 + 2), (64, fy1 - 2), (-64, fy1 - 2)], "z", 26.8, (0, 0, -1)))
    out.append(geo.box("pull", (30, 28, 4.4), (-3, B - 2, 24.4), k, 0.8, 2))
    for s in (-1, 1):
        top = [(s * W, B - 35), (s * W, B), (s * 66, B), (s * 66, B - 35)]
        low = [(s * W, B - 33), (s * W, B - 3), (s * 80, B - 3), (s * 80, B - 33)]
        ft = geo.hull("foot", [(x, y, 1.4) for x, y in low], [(x, y, 29.2) for x, y in top], k, 0.9, 2)
        out += [ft, geo.box("pad", (15, 15, 1.6), (s * 99, B - 18, 0), k, 0.3, 1)]
    # side frames
    for s in (-1, 1):
        x = s * 111.4
        d = 3.0
        out += [
            geo.box("rail", (d, B - S - 2, 17.4), (x, (S + B) / 2, 442), k, 0.4, 1),
            geo.box("rail", (d, B - S - 2, 20), (x, (S + B) / 2, 30), k, 0.4, 1),
        ]
        out.append(geo.box("post", (d, 20, 392), (x, S + 11, 50), k, 0.4, 1))
        c = [
            (B - 1, 50),
            (B - 1, 442),
            (B - 19.5, 442),
            (B - 19.5, 295.5),
            (B - 10, 286),
            (B - 10, 141),
            (B - 19.5, 131.5),
            (B - 19.5, 50),
        ]
        out.append(geo.prism("post", c, "x", x - d / 2, x + d / 2, k, 0.3, 1))
        for y, z in ((S + 11, 451), (B - 11, 451), (S + 11, 40), (B - 11, 40)):
            out.append(sw(geo.cylinder("scr", 2.6, x - 1.9, x + 1.9, "x", m["print"], (y, z), 10), m, arts, "deep"))
    # shroud over the supply, motherboard tray, cable cover
    out.append(geo.box("shroud", (196, B - S - 6, 1.2), (-12, (S + B) / 2 + 1, SHROUD - 1.2), k, 0))
    out.append(geo.box("shroud", (1.2, B - S - 26, SHROUD - 32), (-108.6, (S + B) / 2, 31), k, 0))
    out.append(geo.decal("4000d", 5.2, 48, (-109.26, S + 28, 88), (0, -1, 0), (0, 0, 1), m["decal"], arts["4000d"][0]))
    out.append(geo.box("tray2", (1.4, B - S - 6, 459 - SHROUD), (TRAY + 0.8, (S + B) / 2 + 1, SHROUD), k, 0))
    y0, y1 = B - 309, B - 282
    prof = [(TRAY + 1, y1), (54, y1 - 1), (52, y1 - 4), (52, y0 + 4), (54, y0 + 1), (TRAY + 1, y0)]
    out.append(geo.prism("cover", prof, "z", SHROUD, 452, k, 0.8, 2))
    out.append(geo.box("cover2", (10, 40, 300), (TRAY - 4, B - 349, 141), k, 1, 2))
    out.append(
        geo.decal(
            "corsair", 4.6, 47.9, (51.94, (y0 + y1) / 2, 160), (0, -1, 0), (0, 0, 1), m["decal"], arts["corsair"][0]
        )
    )
    out.append(sw(geo.box("mark", (0.5, 2.6, 2.6), (51.9, (y0 + y1) / 2, 131), m["print"], 0), m, arts, "lime"))
    return out
