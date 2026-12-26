"""Rear of the ES40 system chassis, from the owner's guide: figure 1-8 (square-on view), 1-3, 1-4 and 5-6.

Places are read off figure 1-8 through X() and Z(), which stretch the drawing to the 447 x 352 mm of the
rack chassis (table 8-3); connectors have their standard sizes. Faces look to +Y.
"""


import geo
import ports as pt

from machines import es40_live as live

Y = 700.0
Z0 = 402.0


def X(px):
    return 223.5 - (px - 60) / 2.774


def Z(py):
    return Z0 + (942 - py) / 2.568


def holed(name, x0, x1, z0, z1, y, holes, mat, deep=1.2, inner=None, sign=1):
    """Flat sheet with square-cut holes (x0, x1, z0, z1); all holes must share rows or columns."""
    bm = geo.bmesh.new()
    xs = sorted({x0, x1, *(v for h in holes for v in h[:2])})
    zs = sorted({z0, z1, *(v for h in holes for v in h[2:])})
    vs = {}

    def v(x, z, d=0.0):
        k = (round(x, 3), round(z, 3), d)
        if k not in vs:
            vs[k] = bm.verts.new((x, y - sign * d, z))
        return vs[k]

    def quad(pts, slot=0):
        f = bm.faces.new(pts if sign > 0 else pts[::-1])
        f.material_index = slot

    boxes = {(round(h[0], 3), round(h[2], 3)) for h in holes}
    for i in range(len(xs) - 1):
        run = None
        for k in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
            solid = not any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in holes)
            if solid and run is None:
                run = zs[k]
            if run is not None and (not solid or k == len(zs) - 2):
                end = zs[k + 1] if solid else zs[k]
                quad((v(xs[i + 1], run), v(xs[i], run), v(xs[i], end), v(xs[i + 1], end)))
                run = None
    for a, b, c, d in holes:
        ring = [(a, c), (b, c), (b, d), (a, d)]
        for n in range(4):
            p, q = ring[n], ring[(n + 1) % 4]
            quad((v(*p), v(*q), v(*q, deep), v(*p, deep)), 1 if inner else 0)
    assert boxes or not holes
    bm.normal_update()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    if inner:
        me.materials.append(inner)
    geo.shade(ob)
    return ob


def slab(name, x0, x1, z0, z1, y0, y1, mat, r=0.4):
    return geo.box(name, (abs(x1 - x0), y1 - y0, abs(z1 - z0)), ((x0 + x1) / 2, (y0 + y1) / 2, min(z0, z1)), mat, r, 1)


def screws(m, arts, pts, y, r=2.9):
    out = []
    for px, py in pts:
        out += pt.screw(m, arts, X(px), Z(py), y, r, 1.6, n=12)
    return out


def d9(m, arts, px, py, y):
    """Nine-pin port, the four-pin row on top as drawn."""
    x, z = X(px), Z(py)
    return [geo.move(p, (0, 0, 0), (0, 180, 0), (x, y, z)) for p in pt.dsub(m, arts, 9, x, z, y, male=True)]


def mmj(m, x, z, y):
    """COM1: modified modular jack, the latch slot off centre, as in figure 1-4."""
    body = geo.box("mmj", (17.4, 12, 15.4), (x, y - 5.2, z - 7.7), m["black"], 0.4, 1)
    # viewer's left is +x: the latch step stands left of the middle
    o = [(6.0, -5.6), (-6.0, -5.6), (-6.0, 1.6), (-3.0, 1.6), (-3.0, 3.6), (-0.8, 3.6), (-0.8, 5.4), (3.4, 5.4), (3.4, 3.6), (4.6, 3.6), (4.6, 1.6), (6.0, 1.6)]
    geo.cut(body, [geo.prism("c", [(x + a, z + b) for a, b in o], "y", y - 10, y + 3, None)], m["dark"])
    pins = [geo.box("mmjc", (0.5, 7, 0.4), (x + (i - 2.5) * 1.05, y - 5.5, z - 4.9), m["gold"], 0) for i in range(6)]
    return [body, *pins]


def usb(m, x, z, y, up_):
    """Type A socket lying flat; the tongue is on the outer side of the pair."""
    s = 1 if up_ else -1
    shell = geo.box("usb", (14.4, 10, 6.6), (x, y - 4.2, z - 3.3), m["steel"], 0.4, 1)
    geo.cut(shell, [geo.box("c", (12.6, 14, 5.1), (x, y + 1.6, z - 2.55), None, 0)], m["dark"])
    tongue = geo.box("tongue", (11.2, 8, 1.8), (x, y - 4.4, z + s * 1.3 - 0.9), m["dark"], 0.2, 1)
    return [shell, tongue, *(geo.box("uc", (1.1, 6.5, 0.2), (x + (i - 1.5) * 2.4, y - 4.2, z + s * 0.35 - (0.1 if s > 0 else 0.1)), m["gold"], 0) for i in range(4))]


def scsi_blank(m, px0, px1, py0, py1, y):
    """Covered breakout for a 68-pin SCSI connector: rounded middle with an ear at each side."""
    x, z, w, h = X((px0 + px1) / 2), Z((py0 + py1) / 2), (px1 - px0) / 2.774, (py1 - py0) / 2.568
    a, b, c = w / 2, w / 2 - 6.0, h / 2
    o = [(a, -2.6), (a, 2.6), (b + 1, 2.6), (b - 1.5, c), (-b + 1.5, c), (-b - 1, 2.6), (-a, 2.6), (-a, -2.6), (-b - 1, -2.6), (-b + 1.5, -c), (b - 1.5, -c), (b + 1, -2.6)]
    pts = pt.rounded(o, 1.6, 2)
    big = [(p * (w + 1.4) / w, q * (h + 1.4) / h) for p, q in pts]
    return [geo.loft("scsigap", [geo.xz(pt.at(big, x, z), y - 0.4), geo.xz(pt.at(big, x, z), y + 0.06)], m["dark"]),
            geo.loft("scsi", [geo.xz(pt.at(pts, x, z), y - 0.4), geo.xz(pt.at(pts, x, z), y + 0.5)], m["zinc"])]  # fmt: skip


def io_sheet(m, x0, x1, z0, z1, y):
    """Sheet with an opening for every connector that lies behind it."""
    ob = geo.box("iosheet", (x1 - x0, 1.0, z1 - z0), ((x0 + x1) / 2, y - 0.5, z0), m["zinc"], 0)
    cut = [geo.prism("c", pt.circle(5.6, 20, X(282), Z(py)), "y", y - 5, y + 5, None) for py in (109, 160)]
    cut += [geo.box("c", (14.0, 10, 6.2), (X(401.5), y, z - 3.1), None, 0) for z in (Z(101) + 0.2, Z(123) + 0.6)]
    cut.append(geo.box("c", (17, 10, 15), (X(344), y, Z(109) - 7.5), None, 0))
    for c in cut:
        geo.cut(ob, [c])
    return ob


def io_panel(m, arts):
    """Seven ports in a sheet set 3 mm into its mitred flange."""
    y = Y - 3.0
    x0, x1, z0, z1 = X(503), X(148), Z(180), Z(73)
    out = [holed("ioflange", X(544.4), X(116), Z(180), Z(38), Y, [(x0, x1, z0 + 0.01, z1)], m["zinc"], 3.0),
           io_sheet(m, x0, x1, z0, z1, y)]  # fmt: skip
    out += d9(m, arts, 201, 101, y) + d9(m, arts, 201, 160, y)
    for py in (109, 160):
        out += pt.minidin(m, arts, X(282), Z(py), y)
    out += mmj(m, X(344), Z(109), y)
    out += usb(m, X(401.5), Z(101) + 0.2, y, True) + usb(m, X(401.5), Z(123) + 0.6, y, False)
    out += pt.dsub(m, arts, 25, X(410.5), Z(160), y, "db25")
    return out + screws(m, arts, [(177, 57), (325, 59), (471, 59), (132, 143)], Y)


def pci(m, arts):
    """Ten slots with their blank brackets, a latch slot pair beside each, and the SCSI breakouts."""
    out = [slab("scsibar", X(502.8), X(106), Z(214.4), Z(180.6), Y - 1, Y + 0.4, m["zinc"])]
    out += scsi_blank(m, 228, 393, 184, 210, Y + 0.4) + scsi_blank(m, 228, 393, 231, 256, Y)
    cz = [285.5 + 64.55 * i for i in range(10)]
    x0, x1 = X(473), X(174.5)
    slots = [(x0, x1, Z(c + 18.8), Z(c - 18.8)) for c in cz]
    out.append(holed("pcisheet", X(503), X(172), Z(904), Z(215), Y, slots, m["zinc"], 2.4))
    for a, b, c, d in slots:
        out.append(holed("bracket", a, b, c, d, Y - 2.4, [], m["plate"]))
    latch = [(X(157), X(123), Z(c + e + 8.4), Z(c + e - 8.4)) for c in cz for e in (-5.2, 14.2)]
    out.append(holed("latches", X(171.4), X(106), Z(904), Z(215), Y, latch, m["zinc"], 2.0))
    out.append(slab("pcifoot", X(543.8), X(106), Z(941), Z(905), Y - 1, Y + 0.6, m["zinc"]))
    out.append(holed("pcipost", X(544.4), X(503.5), Z(904), Z(180.6), Y, [], m["zinc"]))
    out.append(holed("edge", X(105.4), X(60), Z(942), Z(184), Y, [], m["zinc"]))
    out += screws(m, arts, [(522, v) for v in (125, 261, 446, 646, 851)] + [(82, v) for v in (246, 326, 569, 812, 893)], Y)
    return out + screws(m, arts, [(151, 923), (212, 923), (493, 923)], Y + 0.6)


def exhaust(m, arts):
    """Slotted sheet over the card cage: fifteen staggered columns of cut slots."""
    out = []
    z0, z1 = Z(434), Z(38)
    pitch, half = 42.35, 14.0
    edges = [545.0, *(569.0 + pitch * i for i in range(1, 15)), 1246.0]
    for i in range(15):
        c = 590.5 + pitch * i
        first = 126.0 + (10.7 if i % 2 else 0.0)
        holes = [(X(c + half), X(c - half), Z(first + 21.5 * k + 6.2), Z(first + 21.5 * k - 6.2)) for k in range(13)]
        out.append(holed("exhaust", X(edges[i + 1]), X(edges[i]), z0, z1, Y, holes, m["zinc"], 1.0))
    out.append(holed("exhaust", X(1300), X(1246), z0, Z(184), Y, [], m["zinc"]))
    return out + screws(m, arts, [(692, 76), (845, 72), (1031, 72)], Y)


def psu(m, arts, px, number):
    """Power supply 735 W: grille, two lamps, locking lever and inlet. px is its left edge in the figure, `number` the guide's."""
    y = Y - 1.0
    a, b = px, px + 243
    zt, zg = Z(490), Z(740)
    out = []
    cols = [a, a + 68, a + 125, a + 181, b]
    for i in range(4):
        c0 = a + 11 + 56.7 * i
        holes = [(X(c0 + 52), X(c0), Z(502 + 11.95 * k), Z(502 + 11.95 * k - 7.4)) for k in range(20)]
        out.append(holed("grille", X(cols[i + 1]), X(cols[i]), zg, zt, y, holes, m["zinc"], 1.0))
    face = geo.rrect(X(a) - X(b), Z(740) - Z(933), (4, 0.02, 0.02, 4), 4, (X(a) + X(b)) / 2, (Z(740) + Z(933)) / 2)
    f = geo.loft("psuface", [geo.xz(face, y - 1.2), geo.xz(face, y)], m["zinc"])
    ix, iz = X(px + 188), Z(872.5)
    well = [(-q, p) for p, q in pt.iec_outline(27.4, 19.6, 5.2)]
    geo.cut(f, [geo.prism("c", [(ix + p, iz + q) for p, q in well], "y", y - 5, y + 5, None)], m["black"])
    out.append(f)
    for py, what in ((790, f"lamp_supply_{number}"), (862, "lamp_mains")):  # POK, and +5 V Auxiliary below it
        x, z = X(px + 51), Z(py)
        s = [(8.8, 0.0), (8.8, 0.7), (8.2, 1.0), (5.8, 1.0), (5.4, 0.3), (4.2, 0.3)]
        out.append(geo.loft("lampring", [geo.xz(pt.circle(r, 20, x, z), y + d) for r, d in s], m["steel"], False, True))
        out += live.tag(what, geo.loft("lamp", [geo.xz(pt.circle(r, 14, x, z), y + d) for r, d in ((3.0, 0.2), (3.0, 0.9), (2.2, 1.5))], m["green"], False, True))
    # inlet
    rim = [geo.rrect(21.6, 29.8, 1.0, 2, ix, iz), geo.rrect(20.8, 29.0, 1.0, 2, ix, iz)]
    ring = geo.loft("inlet", [geo.xz(rim[0], y), geo.xz(rim[0], y + 2.2), geo.xz(rim[1], y + 2.8)], m["black"])
    geo.cut(ring, [geo.prism("c", [(ix + p, iz + q) for p, q in well], "y", y - 5, y + 6, None)], m["black"])
    pts = [(ix + p, iz + q) for p, q in well]
    out += [ring, geo.loft("well", [geo.xz(pts, y + 2.6), geo.xz(pts, y - 13)], m["black"], False, True)]
    for n, (dz, dx) in enumerate(((-7.0, -2.0), (7.0, -2.0), (0.0, 2.0))):
        out.append(geo.box("blade", (4.0, 15.0 + 2 * (n == 2), 2.0), (ix + dx, y - 6.0, iz + dz - 1.0), m["steel"], 0.4, 1))
    # lever: thumb block, stem, and the foot that frames the inlet
    xa, xb = X(px + 156), X(px + 83)
    out.append(geo.prism("lever", pt.rounded([(xa, Z(826)), (xb - 1.5, Z(826)), (xb, Z(818)), (xb, Z(779)), (xb - 2, Z(773)), (xa + 2, Z(773)), (xa, Z(779))], 1.0, 1), "y", y + 5.0, y + 7.0, m["black"], 0.4, 1))
    out.append(geo.box("stem", (12.2, 6.0, Z(778) - Z(915)), (X(px + 119), y + 7.0, Z(915)), m["black"], 0.8, 2))
    out.append(slab("web", xa + 1, xb - 1, Z(822), Z(778), y, y + 5.2, m["black"], 0.5))
    foot = geo.prism("foot", pt.rounded([(X(px + 222), Z(916)), (X(px + 99), Z(916)), (X(px + 99), Z(828)), (X(px + 216), Z(828)), (X(px + 222), Z(834))], 1.2, 1), "y", y + 2.9, y + 4.1, m["black"])
    geo.cut(foot, [geo.box("c", (23.4, 20, 31.4), (ix, y + 3, iz - 15.7), None, 0)])
    out.append(foot)
    for q in (112, 127):
        out.append(slab("tab", X(px + q + 5), X(px + q - 5), Z(931), Z(914), y, y + 3.4, m["black"], 0.3))
    # yellow label with two warning triangles between the inlet and the grille
    out.append(geo.decal("psulabel", 24, 12, (X(px + 196), y + 0.2, Z(789)), (-1, 0, 0), (0, 0, 1), m["print"], arts["warning"][0]))
    return out + pt.screw(m, arts, X(px + 120), Z(799), y + 10, 3.2, 1.6, n=14)


def supplies(m, arts):
    out = []
    for i, px in enumerate((552, 798.5, 1045)):
        out += psu(m, arts, px, i)
    # the bracket that holds them: a shallow channel with three keyholes
    z0, z1 = Z(490), Z(434)
    x0, x1 = X(1300), X(546)
    out.append(geo.prism("bracket2", [(Y, z0), (Y + 9, z0), (Y + 9, z0 + 1.2), (Y + 1.4, z0 + 1.2), (Y + 1.4, z1 - 1.2), (Y + 9, z1 - 1.2), (Y + 9, z1), (Y, z1)], "x", x0, x1, m["zinc"]))
    for px in (671, 918, 1166):
        key = pt.circle(3.7, 16, X(px - 21), Z(462))
        out.append(geo.loft("key", [geo.xz(key, Y + 1.45)], m["dark"], True, False))
        out.append(geo.loft("key2", [geo.xz(geo.rrect(9, 3.6, 0.4, 1, X(px - 11), Z(462)), Y + 1.45)], m["dark"], True, False))
        out += pt.screw(m, arts, X(px), Z(462), Y + 1.5, 3.2, 1.6, n=14)
    x0, x1 = X(1300), X(545)
    out.append(holed("psusill", x0, x1, Z(942), Z(933.8), Y - 1, [], m["zinc"]))
    for px in (796.7, 1043.2):
        out.append(holed("psupost", X(px + 1.6), X(px - 1.0), Z(934), z0, Y - 1.5, [], m["dark"]))
    out.append(holed("psupost", X(1300), X(1288.5), Z(934), z0, Y - 1, [], m["zinc"]))
    out.append(holed("psupost", X(551.5), X(545), Z(934), z0, Y - 1, [], m["zinc"]))
    return out


def rear(m, arts):
    # the I/O flange and the bar below it leave the shoulder of the chassis open at the left: figure 1-8
    out = io_panel(m, arts) + pci(m, arts) + exhaust(m, arts) + supplies(m, arts)
    # close behind the slots, so that the bake of the far model finds black there and not the gap
    out.append(slab("fill_slots", X(1300), X(548), Z(745), Z(46), Y - 5, Y - 3.6, m["void"], 0))
    out.append(slab("fill_pci", X(503), X(106), Z(904), Z(218), Y - 5, Y - 3.6, m["void"], 0))
    out.append(slab("fill_back", -222, 222, Z0 + 1, Z0 + 294, Y - 25, Y - 22, m["void"], 0))
    out.append(slab("fill_back", -202, 202, Z0 + 293, Z0 + 350, Y - 25, Y - 22, m["void"], 0))
    return out



