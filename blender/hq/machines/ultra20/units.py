"""The units that come out of the Ultra 20: cover, fan, cooler, processor, graphics card, disks.

SCALED    from PC Watch's 2005 photos of one machine, unit by unit: the graphics card and the disk
          backplane straight on, squared up; the cooler, disk and cover at an angle.
MEASURED  the cooler's duct ends 65 mm and the disks' fronts 79 mm to the open side of the case's
          middle, the fan's front is at y 173 (see kit.py for how).
ESTIMATED undersides, the card's back, the thickness of small parts.
"""

import math

import geo
from machines.ultra20 import ports
from parts import mark
from machines.ultra20.desk import B, block, F, FOOT, H, rx, SLAB, turn
from machines.ultra20.kit import near, XO


def side_panel(k):
    """Left cover: a sheet with folded edges, the logo outside, Sun's service sheet inside."""
    y0, y1, z0, z1 = F + SLAB + 1.1, B, FOOT + 15.3, H - 26.2
    pan = block("panel", -XO, -XO + 2.4, z0, z1, y0, y1, k.m["silver"], 0.8, 2)
    geo.cut(pan, [block("h", -XO + 1.1, -XO + 8, z0 + 1.2, z1 - 1.2, y0 + 1.2, y1 - 1.2, None, 0, 1)])
    out = [pan, mark(k.m, k.arts, "side", 86, (-XO - 0.15, 0, 236), (0, -1, 0))]
    x = -XO + 1.7
    out.append(k.box(x - 0.6, x, y0 + 1.2, y1 - 1.2, z0 + 1.2, z1 - 1.2, "galv"))
    out.append(k.pic("service", x + 0.12, y0 + 44 + 195, z1 - 65 - 138, 390, 276, (0, 1, 0)))
    for z in (z0 + 14, z1 - 17):  # folded channels along the top and the bottom
        out.append(k.box(x, x + 4, y0 + 60, y1 - 42, z - 1, z + 1, "silver", 0.4))
    out.append(k.box(x, x + 3, y0 + 38, y0 + 39.4, z0 + 28, z1 - 28, "silver", 0.3))
    for i in range(7):  # hooks that catch in the front strip
        z = z1 - 47 - 51.3 * i
        out.append(k.box(x + 0.05, x + 0.2, y0 + 15, y0 + 29, z - 7.5, z + 7.5, "char"))
        out.append(k.box(x + 0.2, x + 4.6, y0 + 16, y0 + 27, z - 6, z + 6, "silver", 0.5))
    for y in (y0 + 64, y0 + 230, y0 + 388):
        for z in (z0 + 6, z1 - 7):
            out.append(k.box(x + 0.1, x + 4, y - 9, y + 9, z - 3.6, z + 3.6, "silver", 0.5))
    return out


def fan(k):
    """92 mm rear fan, 370-7956, on the front of its white snap-in duct."""
    cx, cz, y0, y1, h = -31, 241, 173, 198, 46
    ang = [math.radians(-90 + 360 * (i + 0.5) / 28) for i in range(28)]
    out = []

    def sq(y, e=0.0):
        return geo.xz(geo.rrect(2 * h - 2 * e, 2 * h - 2 * e, 5, 6, cx, cz), y)

    def ro(y, r=43.0):
        return geo.xz([(cx + r * math.cos(t), cz + r * math.sin(t)) for t in ang], y)

    body = geo.loft("fan", [ro(y0), sq(y0), sq(y0 + 4), sq(y0 + 4.1, 2.5), sq(y1 - 4.1, 2.5), sq(y1 - 4), sq(y1), ro(y1)],
                    None, closed=True)  # fmt: skip
    out.append(k.metal(body, "char"))
    out += rotor(k, (cx, y0 + 6, cz), 42, "y")
    for a in (30, 150, 270):  # struts that carry the motor
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(k.wire([(cx + 14 * c, y1 - 3, cz + 14 * s), (cx + 43 * c, y1 - 3, cz + 43 * s)], 1.8, "char", 4, 1))
    out.append(k.metal(geo.cylinder("mot", 17, y1 - 5, y1 - 1, "y", None, (cx, cz), 20), "char"))
    disc = [(cx + 14.2 * math.cos(t), cz + 14.2 * math.sin(t)) for t in turn(24)]
    out.append(ports.plate(k.m, {"fanlbl": k.arts["in_fanlbl"]}, "fanlbl", disc, y1 - 0.9, mat="ins"))
    for q in (42, 35.5, 29, 22.5, 16, 9.5):  # chromed wire guard on the side the air comes from
        ring = [(cx + q * math.cos(t), y0 - 1.6, cz + q * math.sin(t)) for t in [*turn(26), 0.0]]
        out.append(k.wire(ring, 0.8, "steel", 4, 1))
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(
            k.wire([(cx + 5 * c, y0 - 2.6, cz + 5 * s), (cx + 57 * c, y0 - 2.4, cz + 57 * s)], 0.8, "steel", 4, 1)
        )
        out.append(k.metal(geo.cylinder("s", 3, y0 - 3, y0, "y", None, (cx + 57 * c, cz + 57 * s), 10), "steel"))
    # the duct behind it: a square sleeve with lime latches, its bar code towards the open side
    x0, x1, z0, z1, ye = cx - h - 1.5, cx + h + 1.5, cz - h - 1.5, cz + h + 3, B - 6
    outer = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    inner = [(x0 + 2, z0 + 2), (x1 - 2, z0 + 2), (x1 - 2, z1 - 2), (x0 + 2, z1 - 2)]
    sleeve = geo.loft(
        "duct", [geo.xz(outer, y1), geo.xz(outer, ye), geo.xz(inner, ye), geo.xz(inner, y1)], None, closed=True
    )
    out.append(k.metal(sleeve, "white"))
    out.append(k.pic("fanbar", x0 - 0.1, (y1 + ye) / 2, cz - 2, 17, 46))
    for z in (cz - 38, cz + 38):
        out.append(k.box(x0 - 1.6, x0, y1 - 3, y1 + 14, z - 6, z + 6, "white", 0.6))
        out.append(k.box(x0 - 2.6, x0 - 1.4, y1 + 3, y1 + 9, z - 3.5, z + 3.5, "lime", 0.4))
    for i, c in enumerate(("red", "blue", "gold", "black")):  # lead with its plug, coiled at the frame
        o = i * 1.3
        out.append(k.wire([(x0 + 4, y1 + 6 + o, z1), (x0 + 2, y1 + 4 + o, z1 + 9), (x0 + 16, y1 - 6, z1 + 14 + o),
                           (x0 + 40, y1 - 20 - o, z1 + 12), (x0 + 62, y0 - 6 - o, z1 + 4)], 0.7, c, 4, 4))  # fmt: skip
    out.append(k.box(x0 + 60, x0 + 67, y0 - 14, y0 - 4, z1, z1 + 7, "white", 0.4))
    return out


def rotor(k, at, r, axis, blades=7, hub=15.0, colour="black"):
    """Fan wheel: hub plus twisted blades. axis y faces the front, axis x the open side."""
    cx, cy, cz = at
    out = []

    def put(q, a, d):
        u, v = q * math.cos(a), q * math.sin(a)
        return (cx + u, cy + d, cz + v) if axis == "y" else (cx + d, cy + u, cz + v)

    rim = [[put(q, t, d) for t in turn(20)] for q, d in ((hub, 12), (hub, 1), (hub - 1.5, 0))]
    out.append(k.metal(geo.loft("hub", [[geo.Vector(p) for p in lp] for lp in rim], None), colour))
    for i in range(blades):
        a0, loops = 2 * math.pi * i / blades, []
        for j in range(5):
            q = hub - 1 + (r - 1 - hub) * j / 4
            a = a0 + 0.10 * j
            wide, lift = 0.80, 9.5
            lp = [put(q, a, 1), put(q, a + wide * 0.5, 3.4), put(q, a + wide, lift),
                  put(q, a + wide, lift + 1), put(q, a + wide * 0.5, 4.6), put(q, a, 2)]  # fmt: skip
            loops.append([geo.Vector(p) for p in lp])
        out.append(k.metal(geo.loft("blade", loops, None), colour))
    return out


CY, CZ = 36.5, 208.6  # middle of the processor


def heatsink(k):
    """Heat-pipe cooler 310-0036: copper foot, fins 38 mm, fan 25 mm and a 73 mm deep square duct."""
    cy, cz = CY, CZ
    out = [k.box(76, 80.2, cy - 21, cy + 21, cz - 21, cz + 21, "copper", 0.6),
           k.box(71, 76, cy - 34, cy + 34, cz - 36, cz + 36, "alu", 0.5)]  # fmt: skip
    for i in range(30):
        y = cy - 37.7 + i * 2.6
        out.append(k.box(35, 71, y - 0.3, y + 0.3, cz - 39, cz + 39, "alu"))
    for s, z in ((1, -17), (-1, 17)):  # two pipes; each bends at one side and is pinched off at the other
        pts = [(73.5, cy - s * 41, cz + z), (73.5, cy + s * 38, cz + z), (72, cy + s * 48, cz + z - 2 * s), (62, cy + s * 55, cz + z - 5 * s),
               (50, cy + s * 53, cz + z - 7 * s), (45, cy + s * 44, cz + z - 7 * s), (45, cy - s * 41, cz + z - 7 * s)]  # fmt: skip
        out.append(k.wire(pts, 3.0, "copper", 12, 4))
        for x, dz in ((73.5, 0), (45, -7 * s)):
            tip = [geo.xz([(x + r * math.cos(t), cz + z + dz + r * math.sin(t)) for t in turn(10)], cy - s * d)
                   for r, d in ((3, 41), (2.7, 44.5), (1.7, 47), (1.1, 49))]  # fmt: skip
            out.append(k.metal(geo.loft("tip", tip, None), "copper"))
    ang = [math.radians(-90 + 360 * (i + 0.5) / 40) for i in range(40)]

    def sq(x, half=46.0, r=9.0):
        return geo.yz(geo.rrect(2 * half, 2 * half, r, 9, cy, cz), x)

    def ro(x, r):
        return geo.yz([(cy + r * math.cos(t), cz + r * math.sin(t)) for t in ang], x)

    fan_ = [
        ro(33, 42),
        sq(33, 46, 5),
        sq(29, 46, 5),
        sq(28.9, 43, 6),
        sq(12.1, 43, 6),
        sq(12, 46, 5),
        sq(8, 46, 5),
        ro(8, 42),
    ]
    out.append(k.metal(geo.loft("frame", fan_, None, closed=True), "black"))
    duct = [sq(8, 44.5, 12), sq(-20, 45, 13), sq(-64, 45.6, 14), sq(-65, 45.2, 14), sq(-65, 43.8, 12.5), sq(-63, 43.2, 12), sq(3, 41.6, 11),
            ro(4, 41), ro(8, 41)]  # fmt: skip
    out.append(k.metal(geo.loft("duct", duct, None, closed=True), "char"))
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # screw columns in the duct's corners, open to the inside
        y, z = cy + a * 36.5, cz + b * 36.5
        col = [
            geo.yz([(y + r * math.cos(t), z + r * math.sin(t)) for t in turn(10)], x)
            for x, r in ((8, 5.2), (-30, 4.6), (-58, 3.4))
        ]
        out.append(k.metal(geo.loft("col", col, None), "char"))
        out.append(k.box(8.2, 12, cy + a * 41 - 3, cy + a * 41 + 3, cz + b * 41 - 3, cz + b * 41 + 3, "char", 0.8))
    out.append(k.pic("avcbar", 0, cy - 2, cz + 45.75, 40, 9, (0, -1, 0), (1, 0, 0)))
    out[-1] = geo.move(out[-1], loc=(-46, 0, 0.1))
    out += rotor(k, (14, cy, cz), 40.5, "x", 7, 16)
    out.append(k.disc("hub", 13.6, cy, cz, 14.5))
    x = 2.5
    for q in (37.7, 30.5, 23.5, 16.5):
        pts = [(x, cy + q * math.cos(t), cz + q * math.sin(t)) for t in [*turn(28), 0.0]]
        out.append(k.wire(pts, 0.8, "steel", 5, 1))
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(k.wire([(x - 0.9, cy + 9 * c, cz + 9 * s), (x - 0.9, cy + 47 * c, cz + 47 * s)], 0.8, "steel", 5, 1))
    # spring strap over the retention frame's lugs, with the black cam lever on one side
    for s in (-1, 1):
        out.append(k.box(36, 84, cy + s * 41.4, cy + s * 42.4, cz - 4, cz + 4, "steel", 0.3))
        out.append(k.box(76, 84, cy + s * 41.2, cy + s * 42.8, cz - 7, cz + 7, "steel", 0.3))
        out.append(k.box(77, 81, cy + s * 41.1, cy + s * 42.9, cz - 3.6, cz + 3.6, "char"))
    out.append(k.box(33.6, 42, cy - 46, cy - 40.5, cz - 12, cz + 12, "black", 1.2, 2))
    arm = [(cz + 6, 33), (cz + 34, 25), (cz + 44, 24), (cz + 44, 29), (cz + 34, 31), (cz + 6, 41)]
    lever = geo.loft("lever", [[geo.Vector((x_, y, z)) for z, x_ in arm] for y in (cy - 48.5, cy - 44)], None)
    out.append(k.metal(lever, "black"))
    for i, c in enumerate(("teal", "black", "yellow", "blue")):  # lead to the header above the socket
        o = i * 1.6
        out.append(k.wire([(26 + o, cy - 44, cz + 40), (30 + o, cy - 52, cz + 44), (48 + o, cy - 58, cz + 40), (66, cy - 64, cz + 34 + o),
                           (78, cy - 66.4 , cz + 33.4 + o)], 0.65, c, 4, 4))  # fmt: skip
    out.append(k.box(75.5, 81.5, cy - 69, cy - 63.6, cz + 30.5, cz + 41, "white", 0.4))
    return out


def cpu(k):
    cy, cz = CY, CZ
    out = [k.box(82.4, 83.8, cy - 20, cy + 20, cz - 20, cz + 20, "green"),
           k.box(83.8, 86.4, cy - 17.6, cy + 17.6, cz - 17.6, cz + 17.6, "gold")]  # fmt: skip
    lid = [
        geo.yz(geo.rrect(2 * q, 2 * q, r, 4, cy, cz), x) for x, q, r in ((82.4, 19, 3), (81.4, 19, 3), (80.2, 18.2, 3))
    ]
    out.append(k.metal(geo.loft("lid", lid, None), "steel"))
    out.append(k.pic("lid", 80.1, cy, cz, 34, 34))
    out.append(k.pic("cpupins", 86.45, cy, cz, 35, 35, (0, 1, 0)))
    return out


# Quadro FX 1400: mm from the bracket (u) and from the upper edge (v), read off the squared-up photo
COVER = ((45.9, 21.3), (117.7, 21.8), (126, 25), (131.5, 33.2), (131.8, 76.6), (122.6, 76.5), (121.9, 85.7), (67, 85.6),
         (55.2, 83.6), (50.5, 85), (46, 82.5), (45, 77), (40.8, 71.9), (39.2, 57), (40.4, 45), (42.7, 36.6), (40.5, 31), (41.5, 25.5))  # fmt: skip
OUTLINE = ((0, 0), (39.5, 0), (39.5, 8), (55.5, 8), (55.5, 0), (201, 0), (201, 96), (133.2, 96), (133.2, 102.4), (58.4, 102.4),
           (57.6, 98), (56.9, 102.4), (43, 102.4), (43, 96), (17, 96), (17, 103.5), (0, 103.5))  # fmt: skip
CAPS = ((166.5, 5.9, 4.0, 5, "purple", 200), (155.3, 14, 4.9, 9, "teal", 20), (165, 23.7, 4.1, 8, "purple", 190), (176, 24.5, 4.5, 9, "purple", 60),
        (165.5, 34.2, 4.9, 9.5, "purple", 180), (155.2, 44.4, 4.9, 9.5, "purple", 180), (165.5, 52.3, 4.9, 9.5, "purple", -60),
        (175.1, 69.2, 5, 10, "purple", 70), (188, 67.9, 4.9, 10, "purple", 10), (167.3, 78.9, 4.9, 10, "purple", 180),
        (187.4, 80.7, 4.2, 6, "purple", 80), (178.8, 89.3, 3.2, 5, None, 0), (63.9, 6, 3.3, 5, None, 0), (41.8, 88.8, 3.9, 5.5, None, 0))  # fmt: skip


def graphics(k):
    """nVidia Quadro FX 1400: the card's own bracket and sockets come from the rear panel.

    h runs away from the component side, which faces down in a tower.
    """
    z, y1, x0 = 151.0, 210.5, -24.0
    zf = z - 0.8

    def bit(u, v, w, d, h0, h1, colour, r=0.0, seg=1):
        return k.box(x0 + v - d / 2, x0 + v + d / 2, y1 - u - w / 2, y1 - u + w / 2, zf - h1, zf - h0, colour, r, seg)

    def tilted(u, v, w, d, h, deg, colour):
        return geo.move(bit(u, v, w, d, 0, h, colour), rot=(0, 0, deg), about=(x0 + v, y1 - u, 0))

    def can(u, v, r, h, colour, h0=0.0, n=14):
        return k.metal(geo.cylinder("cap", r, zf - h, zf - h0, "z", None, (x0 + v, y1 - u), n), colour)

    def paint(name, u, v, w, d, h):
        return k.pic(name, x0 + v, y1 - u, zf - h, w, d, (0, -1, 0), (-1, 0, 0))

    out = []
    pcb = geo.prism("pcb", [(x0 + v, y1 - u) for u, v in OUTLINE], "z", zf, z + 0.8, None)
    rects = {-1: (k.arts["in_gpuf"][0], 1), 1: (k.arts["in_gpu"][0], -1)}
    pcb = k.ink(pcb, "pcb")
    lay = pcb.data.uv_layers["art"].data
    for p in pcb.data.polygons:  # both faces carry their pictures, 201 x 104 mm
        if abs(p.normal.z) > 0.9:
            (u0, v0, u1, v1), way = rects[1 if p.normal.z > 0 else -1]
            for i in p.loop_indices:
                c = pcb.data.vertices[pcb.data.loops[i].vertex_index].co
                a, b = (y1 - c.y) / 201, (c.x - x0) / 104
                lay[i].uv = (u0 + (u1 - u0) * (a if way > 0 else 1 - a), v1 - (v1 - v0) * b)
    out.append(pcb)
    for a, b, v0, v1 in (
        (44.9, 56.8, 102, 108.3),
        (58.7, 132, 102, 108.3),
        (33.5, 41.8, 96, 103.5),
        (40.8, 54.2, 0.5, 8.5),
    ):
        out.append(k.box(x0 + v0, x0 + v1, y1 - b, y1 - a, z - 0.7, z + 0.7, "gold"))
    hook = [(134.5, 95), (141.5, 95), (141.5, 99), (146.8, 99), (145.5, 105.8), (134.5, 105.8)]
    out.append(k.metal(geo.prism("hook", [(x0 + v, y1 - u) for u, v in hook], "z", z - 0.6, z + 0.6, None), "gold"))
    for a, b, n in ((44.9, 56.8, 11), (58.7, 132, 71)):
        out.append(paint(f"fing{n}", (a + b) / 2, 105.2, b - a, 6.2, 0.02))
    # cooler: black duct, brushed cover with a round opening, smoky fan with a clear hub
    fu, fv, fr = 67.0, 57.3, 25.0
    hole = (x0 + fv, y1 - fu)
    duct = [(47, 23), (117, 23), (129, 34), (130.5, 88), (126, 90.5), (70, 91), (50, 86), (39, 73), (38, 56), (42, 36)]
    for name, pts, h0, h1, colour in (("duct", duct, 1.2, 10.4, "black"), ("cover", COVER, 10.4, 11.4, "alu")):
        ob = geo.prism(name, [(x0 + v, y1 - u) for u, v in pts], "z", zf - h1, zf - h0, k.m["dark"])
        lug = geo.cylinder("h", 5.2, zf - 40, zf - max(h0, 3), "z", None, (x0 + 31.5, y1 - 64.1), 14)
        geo.cut(ob, [geo.cylinder("h", fr, zf - 40, zf - max(h0, 3), "z", None, hole, 40)])
        geo.cut(ob, [lug])
        out.append(k.metal(ob, colour))
    out += [can(64.1, 30, 2.6, 9.5, "black", 3, 12), can(126.5, 81, 3.2, 10, "black", 1, 12)]
    out.append(can(fu, fv, 10.8, 10.4, "grey", 3, 28))
    out.append(paint("nvhub", *(fu, fv), 20, 20, 10.5))
    for i in range(9):
        t = 2 * math.pi * i / 9
        loops = []
        for q, o in ((10.4, 0.0), (17, 0.14), (24.2, 0.34)):
            pts = [(q, o, 9.8), (q, o + 0.55, 5.0), (q, o + 0.55, 4.4), (q, o, 9.2)]
            loops.append(
                [geo.Vector((hole[0] + r * math.cos(t + a), hole[1] + r * math.sin(t + a), zf - h)) for r, a, h in pts]
            )
        out.append(k.metal(geo.loft("bl", loops, None), "smoke"))
    badge = [
        (99.6, 45),
        (103, 42.6),
        (111, 41.6),
        (119, 42.6),
        (122.4, 45),
        (122.2, 62),
        (118.5, 64.6),
        (111, 65.8),
        (103, 64.6),
        (99.8, 62),
    ]
    ob = k.ink(geo.prism("badge", [(x0 + v, y1 - u) for u, v in badge], "z", zf - 11.9, zf - 11.4, None), "white")
    u0, v0, u1, v1 = k.arts["in_nvbadge"][0]
    for p in ob.data.polygons:
        if p.normal.z < -0.9:
            for i in p.loop_indices:
                c = ob.data.vertices[ob.data.loops[i].vertex_index].co
                a, b = (y1 - c.y - 99.6) / 22.8, (c.x - x0 - 41.6) / 24.2
                ob.data.uv_layers["art"].data[i].uv = (u0 + (u1 - u0) * a, v1 - (v1 - v0) * b)
    out.append(ob)
    for u, v in ((43.7, 27.7), (120, 27.3), (50.4, 80.3), (118.9, 83)):
        out += [
            can(u, v, 1.9, 12.0, "steel", 11, 10),
            bit(u, v, 2.4, 0.5, 12, 12.05, "black"),
            bit(u, v, 0.5, 2.4, 12, 12.05, "black"),
        ]
    # memory, chokes, polymer capacitors with their coloured half-moon
    for u, v, w, d in (
        (83.9, 14.5, 11.6, 12.5),
        (100.4, 14.5, 11.6, 12.5),
        (145.3, 62.4, 12.5, 11.6),
        (145.3, 78.6, 12.5, 11.6),
    ):
        out += [bit(u, v, w, d, 0, 1.2, "black"), paint("gmem", u, v, w - 0.3, d - 0.3, 1.24)]
    for u, v, deg in ((131.4, 22.8, 45), (143.2, 34.1, 45)):
        out += [tilted(u, v, 12.5, 11.6, 1.2, deg, "black")]
        out.append(geo.move(paint("gmem", u, v, 12.2, 11.3, 1.24), rot=(0, 0, deg), about=(x0 + v, y1 - u, 0)))
    out.append(tilted(39.2, 34, 20, 20, 1.6, 45, "char"))
    out += [bit(178.5, 41, 13, 13, 0, 4.4, "tan2", 0.8, 2), bit(177.2, 56, 12.4, 12.4, 0, 4.2, "grey", 1.6, 2),
            bit(188.5, 57.1, 7.6, 7.6, 0, 3, "char", 1.2, 2), can(177.4, 81.7, 3.4, 3.2, "grey", 0, 12),
            can(188.4, 90, 2.2, 3, "black", 0, 10)]  # fmt: skip
    for u, v, r, h, c, deg in CAPS:
        out += [
            can(u, v, r, h, "alu", 1.2),
            bit(u, v, 2 * r, 2 * r, 0, 1.2, "black", 0.3),
            can(u, v, r * 0.93, 1.6, "char", 1.0),
        ]
        if c:
            moon = [(x0 + v + r * 0.96 * math.sin(t), y1 - u + r * 0.96 * math.cos(t)) for t in
                    (math.radians(deg - 65 + 18.6 * i) for i in range(8))]  # fmt: skip
            out.append(k.metal(geo.prism("moon", moon, "z", zf - h - 0.08, zf - h, None), c))
    # bracket end: shielded S-video can, white DVI bodies, fan plug with its twisted lead
    out.append(bit(7.3, 13, 12.6, 13.4, 0, 12, "alu", 0.4))
    out.append(bit(30.9, 80.9, 6, 9, 0, 5.5, "white", 0.4))
    for c, o in (("red", 0.0), ("black", 1.1)):
        pts = [(30.9, 78.8, 6), (23.9, 81.5 + o, 7), (22.1 + o, 89.1, 7), (27.2, 95.3 - o, 7), (38.3, 95.7 - o, 7), (45.4 - o, 89.9, 8),
               (44.8 - o, 81.6, 8), (42.4 - o, 75, 8)]  # fmt: skip
        out.append(k.wire([(x0 + v, y1 - u, zf - h) for u, v, h in pts], 0.6, c, 5, 4))
    zc = rx(0, 560 + 552 / 3)[1]
    for a in (350, 636):  # DVI bodies behind the bracket
        x = rx(70 + a / 3, 0)[0]
        out.append(k.box(x - 19, x + 19, 199, B - 8, zc - 5, zf, "white", 0.4))
        out.append(k.pic("dvitail", x, 204.5, zc - 5.08, 34, 9, (1, 0, 0), (0, -1, 0)))
    return out


LID = ((9, -40), (9, 27), (19, 44), (60, 44), (66, 41), (69, 35), (81, 35), (84, 41), (90, 44), (131, 44), (140, 36),
       (140, -38), (132, -46), (18, -46))  # fmt: skip


def hdd(k, n):
    """Seagate SATA drive in Sun's bracket 540-3024; the front faces the open side."""
    z = near(0, 1028 if n == 1 else 1270)[1]
    ya, yb = near(655, 0)[0], near(1428, 0)[0]
    cy, x = -111.0, -78.0
    y0, y1, xd, top = cy - 50.8, cy + 50.8, x + 11, z + 12.7
    out = [
        k.box(xd, xd + 147, y0, y1, z - 9, top - 3, "black", 0.8),
        k.box(xd, xd + 147, y0, y1, top - 3, top - 1.6, "steel", 0.6),
    ]
    for s, h0, h1 in ((0.0, top - 1.7, top - 0.9), (1.6, top - 0.9, top)):  # stamped lid, stepped at its rim
        cx, sx, sy = 74.5, 1 - s / 66, 1 - s / 45
        pts = [(xd + cx + (a - cx) * sx, cy + b * sy) for a, b in LID]
        out.append(k.metal(geo.prism("lid", pts, "z", h0, h1, None, 0.35, 1), "steel"))
    out.append(k.pic("disk", xd + 75, cy, top + 0.08, 66, 108, (0, -1, 0), (1, 0, 0)))
    for a, b in ((5.5, 46), (5.5, -46.5), (75, 46.5), (75, -48), (142, 45), (142, -46)):
        out.append(k.metal(geo.cylinder("s", 2.7, top - 1.7, top + 0.2, "z", None, (xd + a, cy + b), 10), "steel"))
        out.append(k.box(xd + a - 1.3, xd + a + 1.3, cy + b - 0.3, cy + b + 0.3, top + 0.2, top + 0.25, "char"))
    out.append(k.box(xd + 50, xd + 146, y0 + 1, y1 - 1, z - 11.4, z - 10.2, "green"))
    out.append(k.pic("diskpcb", xd + 98, cy, z - 11.5, 96, 98, (0, 1, 0), (1, 0, 0)))
    for u, v, a, b in ((71, -100, 18, 18), (101, -130, 14, 20), (119, -90, 10, 8)):
        out.append(k.box(xd + u, xd + u + a, v - b / 2, v + b / 2, z - 12.7, z - 11.4, "black"))
    out.append(k.box(xd + 142, xd + 149, -149, -106, z - 5.4, z + 0.2, "black"))
    for y, s in ((y0, -1), (y1, 1)):  # moulded rails with slots, steel springs at both ends
        a, b = sorted((y, y + s * 2.2))
        rail = k.box(x + 9, x + 134, a, b, z - 9.5, z + 1.5, "taupe", 0.6)
        out.append(rail)
        for u0, u1 in ((22, 50), (74, 102)):
            c, d = sorted((y + s * 2.15, y + s * 2.3))
            out.append(k.box(x + u0, x + u1, c, d, z - 5.4, z - 2.4, "black", 0.0))
        for u in (17, 60, 112):
            c, d = sorted((y + s * 2, y + s * 2.9))
            out.append(k.metal(geo.cylinder("s", 2.9, c, d, "y", None, (x + u, z - 3.9), 10), "steel"))
        for u in (4, 126):
            c, d = sorted((y + s * 1.6, y + s * 3.4))
            out.append(k.box(x + u, x + u + 9, c, d, z - 8, z, "steel", 0.4))
    # front: logo end with its hinge pins, steel lever with label and window, handle
    p0, p1, w0, w1 = near(735, 0)[0], near(1212, 0)[0], near(1125, 0)[0], near(1178, 0)[0]
    out.append(k.box(x, x + 9, p0, ya, z - 11, z + 11, "taupe", 0.8))
    for s in (-1, 1):
        out.append(k.box(x + 0.6, x + 8, p0 + 2, ya - 5, z + s * 13.4 - 1.4, z + s * 13.4 + 1.4, "taupe", 0.6))
        out.append(k.box(x + 1.4, x + 8, p0 + 2, ya - 5, z + s * 11.4 - 0.8, z + s * 11.4 + 0.8, "char"))
    out.append(k.pic("logo", x - 0.1, (ya + p0) / 2, z, abs(ya - p0) - 1.2, 17))
    out.append(k.box(x - 0.8, x + 9, p1, p0 + 1.5, z - 13.4, z + 13.4, "steel", 0.5, 2))
    out.append(k.pic("spud", x - 0.9, (p1 + p0) / 2, z, abs(p0 - p1) - 1.6, 25.6))
    out.append(k.box(x - 1.0, x, w1, w0, z - 7.4, z + 2.4, "black", 0.4))
    out.append(k.box(x - 1.6, x, w1 + 2, w0 - 3, z - 5, z - 0.4, "char", 0.5))
    hx = block("handle", x, x + 10, z - 13, z + 13, yb, p1, None, 1.0, 2)
    recess = geo.prism("h", [(p1 - 3, z - 9.4), *((p1 - 13 - 9.4 * math.cos(t), z + 9.4 * math.sin(t)) for t in (math.radians(-90 + 15 * i) for i in range(13))), (p1 - 3, z + 9.4)], "x", x - 5, x + 7, None)  # fmt: skip
    hx.data.materials.clear()
    hx.data.materials.append(k.m["dark"])
    geo.cut(hx, [recess])
    out.append(k.ink(hx, "latch"))
    out.append(k.box(x - 0.1, x + 0.2, yb + 3, yb + 5.6, z - 1.3, z + 1.3, "char"))
    return out


def cage(k):
    """Folded steel cage of the two disks: ringed holes in its walls, a sunk panel in its top."""
    x0, x1 = -74, 79
    ya, yb, z0, z1 = -52.5, -171, 198.2, 284.2
    t = 1.0
    prof = [(ya, z0), (-73, z0), (-80, z0 - 7), (-139.5, z0 - 7), (-147, z0), (yb, z0), (yb, z1), (ya, z1)]
    inner = [(ya - t, z0 + t), (-72.6, z0 + t), (-79.6, z0 - 7 + t), (-139.9, z0 - 7 + t), (-147.4, z0 + t), (yb + t, z0 + t),
             (yb + t, z1 - t), (ya - t, z1 - t)]  # fmt: skip
    tube = geo.loft(
        "cage", [geo.yz(prof, x0), geo.yz(prof, x1), geo.yz(inner, x1), geo.yz(inner, x0)], k.m["galv"], closed=True
    )
    slots = [(x, z, 14, 6) for x in (52, 24, -14, -46) for z in (212, 271)]
    big = [(36, 241.5), (0, 241.5)]
    holes = [geo.prism("h", geo.rrect(w, h, 2.9, 4, x, z), "y", yb - 9, ya + 9, None) for x, z, w, h in slots]
    holes += [geo.prism("h", geo.rrect(25, 29, 10, 6, x, z), "y", yb - 9, ya + 9, None) for x, z in big]
    holes += [
        geo.prism("h", geo.rrect(9, 6, 0.4, 1, x, y), "z", z0 - 12, z0 + 3, None)
        for x, y in ((-46, -94), (-46, -109), (-46, -124))
    ]
    geo.cut(tube, holes)
    out = [k.metal(tube, "galv")]
    for y, s in ((ya - t, -1), (yb + t, 1)):  # the holes' rolled lips stand inwards and guide the disks
        for x, z, w, h in slots:
            pts = [(a, y + s * 0.9, b) for a, b in geo.rrect(w - 0.8, h - 0.8, 2.5, 3, x, z)]
            out.append(k.wire([*pts, pts[0]], 0.9, "steel", 4, 1))
        for x, z in big:
            pts = [(a, y + s * 1.1, b) for a, b in geo.rrect(24, 28, 9.6, 4, x, z)]
            out.append(k.wire([*pts, pts[0]], 1.3, "steel", 5, 1))
    # sunk panel of the top, seen as its sloping rim round a lower floor
    rim = [
        geo.xy(geo.rrect(118 - 2 * e, 88 - 2 * e, 5, 3, -4, -112), z1 + d)
        for e, d in ((-1.5, 0.05), (0, 0.8), (1.4, 0.8), (4, 0.06))
    ]
    out.append(k.metal(geo.loft("rim", rim, None, False, False), "steel"))
    out.append(k.box(x0, x0 + 1, ya, ya + 9, z0 - 1, z1, "galv", 0.3))
    out.append(k.box(x0, x0 + 9, ya + 8, ya + 9, z0 - 1, z1, "galv", 0.3))
    out.append(k.box(-86, -85, -205, yb - 3, z0 + 1, 278, "galv", 0.3))
    out.append(k.box(-86, x0 + 1, yb - 4, yb - 3, z0 + 1, 278, "galv", 0.3))
    out.append(k.box(x0, x0 + 1, yb - 4, yb, z0 + 1, 278, "galv"))
    out.append(k.box(86, XO - 6, -160, -78, z1 + 0.6, z1 + 9, "galv"))
    out.append(k.box(x1 - 0.6, 87, -160, -78, z1 - 0.6, z1 + 0.6, "galv"))
    for y in (-85, -154):
        out += k.screw(86, y, z1 + 5, 2.4)
    return out


def backplane(k):
    """SATA backplane 370-7955, squared up from a photo: 4.54 px a mm from its upper left corner."""
    y1, z1, x = -57.0, 277.0, 85.0
    y0, z0 = y1 - 100, z1 - 101

    def at(a, b):
        return y1 - (a - 133) / 4.54, z1 - (b - 118) / 4.54

    out = [
        k.box(x, x + 1.6, y0, y1, z0, z1, "bpgreen"),
        k.pic("bkpln", x - 0.08, (y0 + y1) / 2, (z0 + z1) / 2, 100, 101),
    ]
    for b in (184, 346):  # drive sockets, wall round two tongues
        y, z = at(455, b)
        out.append(k.box(x - 3, x, y - 21.6, y + 21.6, z - 2.8, z + 2.8, "grey", 0.3))
        for s in (-1, 1):
            out.append(k.box(x - 8, x - 2.8, y - 21.6, y + 21.6, z + s * 2.4 - 0.4, z + s * 2.4 + 0.4, "grey"))
            out.append(k.box(x - 8, x - 2.8, y + s * 21 - 0.6, y + s * 21 + 0.6, z - 2.8, z + 2.8, "grey"))
        for a, w in ((399, 11), (489, 21)):
            out.append(k.box(x - 7.4, x - 2.8, at(a, 0)[0] - w / 2, at(a, 0)[0] + w / 2, z - 0.7, z + 0.7, "char"))
    y, z = -86, 182
    out.append(k.box(x - 9, x, y - 11, y + 11, z - 5, z + 5, "ivory", 0.6))
    for y, c in ((-118.8, "sata"), (-139, "sgreen")):
        out.append(k.box(x - 9, x, y - 6.5, y + 6.5, z - 2.8, z + 3.2, c, 0.6))
    for a, b, r, h in ((317, 400, 3.3, 6), (195, 432, 3.1, 6)):
        y, z = at(a, b)
        out += [k.box(x - 1.2, x, y - r - 0.2, y + r + 0.2, z - r - 0.2, z + r + 0.2, "char", 0.3),
                k.metal(geo.cylinder("cap", r, x - h, x - 1, "x", None, (y, z), 14), "steel")]  # fmt: skip
    y, z = at(268, 402)
    out.append(k.box(x - 4.4, x, y - 6, y + 6, z - 5, z + 5, "black", 0.3))
    for a, b, w, h in (
        (490, 235, 4.2, 9.6),
        (537, 223, 7.6, 4.4),
        (537, 246, 7.6, 4.4),
        (490, 395, 4.2, 9.6),
        (537, 383, 7.6, 4.4),
        (537, 407, 7.6, 4.4),
    ):
        y, z = at(a, b)
        out.append(k.box(x - 2.4, x, y - w / 2, y + w / 2, z - h / 2, z + h / 2, "char", 0.3))
    for a, b in ((152, 160), (567, 137)):
        out += k.screw(x, *at(a, b), 3.4)
    for y in (-61.5, -152.5):
        out += k.screw(x, y, 181, 2.8)
    return out
