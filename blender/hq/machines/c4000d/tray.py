"""Inside sheet metal of the 4000D: shroud with its triangular holes, motherboard tray, cable cover, front plate, floor.

`d` is mm from the rear plane. The tray was scaled by its own standoffs, whose spacing the ATX standard gives
(157.48 + 69.85 mm across, 154.94 + 127 mm down): 2.44 photo pixels a mm on the white case, 2.30 on the black one."""

import math

import geo

W, F, B = 115.0, -220.5, 220.5
S = F + 26.0
SHROUD, TRAY = 127.0, 87.0
PITCH, ROW = 12.0, 12.0 * math.sqrt(3) / 2
ROWS, N = 11, 18  # rows of holes across, periods along
X0, D0 = -82.3, 51.0  # glass-side line and rear end of the field

ATX_D, ATX_Z = (35.0, 192.5, 262.3), (424.8, 269.9, 142.9)
WINDOW = (138.5, 340.0, 185.0, 120.0)  # middle d and z, width, height
DIMPLES = ((257, 410.5), (248.4, 324.4), (261.5, 311.3), (214.4, 263.8), (248.4, 263.8), (189.4, 220.7), (189.4, 200.6),
           (261, 197.4), (261, 132.6))  # fmt: skip
LOUVRES = ((71.5, 427), (157, 427), (249, 427), (48, 133.8), (129, 133.8), (221.5, 133.8))


def rect(d0, z0, d1, z1, r=0.6, seg=1):
    """Rounded rectangle on a sheet that stands along the case: (y, z)."""
    return geo.rrect(d1 - d0, z1 - z0, r, seg, B - (d0 + d1) / 2, (z0 + z1) / 2)


def lattice(m, z):
    """The web between the shroud's holes: three strips round each triangle."""
    bm = geo.bmesh.new()
    known = {}

    def vert(x, y):
        key = (round(x, 2), round(y, 2))
        if key not in known:
            known[key] = bm.verts.new((x, y, z))
        return known[key]

    inset = 0.95
    for i in range(ROWS):
        odd, even = (i, i + 1) if i % 2 else (i + 1, i)
        cells = [(odd, even, k + 0.5) for k in range(N)] + [(even, odd, k) for k in range(1, N)]
        for base, apex, k in cells:
            xb, xa, y = X0 + base * ROW, X0 + apex * ROW, B - D0 - k * PITCH
            out = [(xb, y - PITCH / 2), (xb, y + PITCH / 2), (xa, y)]
            c = (sum(p[0] for p in out) / 3, sum(p[1] for p in out) / 3)
            s = 1 - inset / (ROW / 3)
            a = [vert(*p) for p in out]
            q = [vert(c[0] + (p[0] - c[0]) * s, c[1] + (p[1] - c[1]) * s) for p in out]
            for j in range(3):
                f = bm.faces.new((a[j], a[(j + 1) % 3], q[(j + 1) % 3], q[j]))
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
    me = geo.bpy.data.meshes.new("lattice")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("lattice", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["black"])
    return ob


def shroud(m, arts, sw, zigzag):
    k = m["black"]
    y0, y1 = S + 4, B - 2
    top = geo.prism("shroud", [(-110, y0), (86, y0), (86, y1), (-110, y1)], "z", SHROUD - 1.2, SHROUD, k)
    a, b = zigzag(X0, ROW, B - D0, PITCH, [(0, N)] * ROWS)

    def hole(d0, d1, x0, x1, r):
        return geo.prism(
            "c", geo.rrect(x1 - x0, d1 - d0, r, 2, (x0 + x1) / 2, B - (d0 + d1) / 2), "z", SHROUD - 3, SHROUD + 1, None
        )

    geo.cut(
        top,
        [
            geo.prism("c", [*a, *reversed(b)], "z", SHROUD - 3, SHROUD + 1, None),
            hole(49, 136, 52, 92, 2),
            hole(181, 266, 52, 92, 2),
            hole(350, 420, -89, 92, 3),
        ],
    )
    out = [top, lattice(m, SHROUD - 0.02)]
    for d in (91, 223):  # heads of the screws that hold the supply's bracket
        out.append(geo.cylinder("dimple", 4.2, SHROUD - 0.2, SHROUD + 0.7, "z", k, (-92, B - d), 12))
        out.append(
            sw(geo.cylinder("dimple", 1.8, SHROUD, SHROUD + 0.75, "z", m["print"], (-92, B - d), 6), m, arts, "deep")
        )
    # its side towards the glass
    out.append(geo.box("shroud", (1.2, B - S - 26, SHROUD - 32), (-108.6, (S + B) / 2, 31), k, 0))
    out.append(geo.decal("4000d", 5.2, 48, (-109.26, S + 28, 88), (0, -1, 0), (0, 0, 1), m["decal"], arts["4000d"][0]))
    return out


def tray(m, arts, sw):
    k = m["black"]
    x0, x1 = TRAY + 0.1, TRAY + 1.5
    plate = geo.prism("tray2", rect(2, SHROUD, B - S - 4, 459, 0.1), "x", x0, x1, k)
    slots = [(d - 7.6, 148.5, d + 7.6, 156) for d in (67.2, 103.2, 146.2, 182.8)]
    field = [(45, 152), (49, 147.7), (199, 147.7), (203, 152), (203, 253.5), (198.5, 258.4), (178, 258.4), (174, 265.8), (154, 265.8), (150, 258.4), (98, 258.4), (94, 265.8),
             (74, 265.8), (70, 258.4), (49.5, 258.4), (45, 253.5)]  # fmt: skip
    pad = geo.prism("field", [(B - d, z) for d, z in field], "x", x0 - 1.1, x0 + 0.1, k, 0.9, 1)

    def cutter(q, r=0.6, seg=1):
        return geo.prism("c", rect(*q, r, seg), "x", x0 - 3, x1 + 3, None)

    geo.cut(pad, [cutter(q) for q in slots])
    d, z, w, h = WINDOW
    holes = [cutter((d - w / 2, z - h / 2, d + w / 2, z + h / 2), 12, 5), *(cutter(q) for q in slots)]
    holes += [cutter((99, 425, 135, 446), 3, 2), cutter((197, 425, 232, 446), 3, 2)]  # cable openings, upper edge
    holes += [cutter((302, 150, 334, 420), 3, 2)]  # behind the cable cover
    holes += [cutter((400, 301, 410, 331)), cutter((400, 185, 410, 215))]  # beside the front plate
    holes += [cutter((d - 7.4, z - 3.3, d + 7.4, z + 3.3), 1.2) for d, z in LOUVRES]
    geo.cut(plate, holes)
    out = [plate, pad]
    out += [geo.box("bridge", (1.6, 16, 2.2), (x0 - 0.3, B - d, z - 1.1), k, 0) for d, z in LOUVRES]

    def boss(d, z, x):
        out.append(geo.cylinder("dimple", 4.2, x - 0.9, x + 0.1, "x", k, (B - d, z), 9))
        out.append(sw(geo.cylinder("dimple", 1.6, x - 0.95, x, "x", m["print"], (B - d, z), 5), m, arts, "deep"))

    for d, z in DIMPLES:
        boss(d, z, x0 - 1.0 if d < 200 and z < 258 else x0)
    for d in (84, 164):
        boss(d, 258.4, x0 - 1.0)
    out.append(geo.prism("dimple", rect(238, 379, 247, 398, 2.2, 2), "x", x0 - 0.9, x0 + 0.1, k))
    out.append(sw(geo.cylinder("dimple", 1.4, x0 - 0.95, x0, "x", m["print"], (B - 242.5, 388.5), 6), m, arts, "deep"))
    for z in ATX_Z:
        for i, d in enumerate(ATX_D):
            d = 56.0 if not i and z > 400 else d
            out.append(geo.cylinder("standoff", 2.7, 81.7, x0 + 0.1, "x", k, (B - d, z), 6))
            out.append(sw(geo.cylinder("standoff", 1.3, 81.65, 82, "x", m["print"], (B - d, z), 6), m, arts, "mid"))
    for z in (311, 197.5):  # clips for the leads
        out.append(sw(geo.box("clip", (6, 8.5, 6), (x0 - 3, B - 285, z - 3), m["print"], 0.8, 1), m, arts, "deep"))
    return out


def cover(m, arts, sw):
    """Bent sheet that hides the leads; open towards the board, where they go in. In front of it the plate for a pump."""
    k = m["black"]
    out = [(58, 296), (54, 296), (52, 298), (52, 323.6), (53.4, 326.4), (82, 350)]
    ins = [(82, 348.4), (54.4, 325.6), (53.2, 323.2), (53.2, 298.6), (54.4, 297.2), (58, 297.2)]
    sheet = geo.prism("cover", [(x, B - d) for x, d in (*out, *ins)], "z", SHROUD, 452, k)
    geo.shade(sheet, math.radians(25))
    mid = B - 311
    res = [
        sheet,
        geo.decal("corsair", 4.6, 47.9, (51.94, mid, 160), (0, -1, 0), (0, 0, 1), m["decal"], arts["corsair"][0]),
        sw(geo.box("mark", (0.5, 2.6, 2.6), (51.9, mid, 131), m["print"], 0), m, arts, "lime"),
    ]
    plate = geo.prism("cover2", rect(350, SHROUD + 1, 398, 418, 1.5, 1), "x", 82, TRAY + 0.05, k, 0.8, 1)
    small = [(z, z + 8.6) for z in (393, 264, 131)]
    geo.cut(plate, [geo.prism("c", rect(367, a, 381, b, 0.4), "x", 80, 84.6, None) for a, b in small])
    res.append(plate)
    for a, _b in small:
        res.append(geo.box("bridge", (1.6, 14, 2.6), (83.0, B - 374, a + 3), k, 0))
    for a in (301, 185):
        res.append(geo.prism("knock", rect(367, a, 386, a + 30, 2.5, 2), "x", 81, 82.2, k, 0.5, 1))
    return res


def floor(m):
    """Floor with its pressed field, three ribs across and the slots for cable ties. The straight-on place is worked out from
    the oblique photo of the underside, with the feet as the four known points."""
    k = m["black"]
    plate = geo.prism("floor", [(-W + 1, S), (W - 1, S), (W - 1, B - 1), (-W + 1, B - 1)], "z", 29, 30.4, k)
    field = geo.prism("field", geo.rrect(161, 189, 4, 2, 2.5, -77), "z", 28.2, 29.1, k, 0.8, 1)

    def hole(x, y, w, d):
        return geo.prism("c", geo.rrect(w, d, 0.8, 1, x, y), "z", 25, 32, None)

    spots = [(96, y) for y in (183, 78, -29.5, -140)]
    geo.cut(plate, [hole(x, y, 8.4, 17) for x, y in spots])
    out = [plate, field]
    out += [geo.box("bridge", (2.8, 18, 1.6), (x, y, 28.8), k, 0) for x, y in spots]
    for y in (-47.5, -88, -129):
        rib = geo.prism("rib", geo.rrect(124, 15, 7.2, 4, -5, y), "z", 26.8, 28.3, k)
        geo.cut(rib, [geo.prism("c", geo.rrect(9, 9, 0.6, 1, x, y), "z", 25, 27.9, None) for x in (-46, 33)])
        out.append(rib)
    return out
