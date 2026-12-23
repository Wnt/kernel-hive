"""Inside of the VT52's housing: tube shroud, copier bay, rear wall, ribs; the opened base; transformer plate and capacitors.

Machine frame of vt52_case.py.  The shell's own objects come from the closed model; `vt52_open.py` sorts them.
"""

import math

import bits
import geo
import pipeline as pl
from inside import smooth
from machines import vt52_layout as lay
from machines.arc310_open import sheet
from machines.vt52_tube import SUPPLY_PLUG
from machines.vt52_case import CX, V340, half, lean, materials, switch_x
from machines.vt52_rear import COLS, FEET, ROW0, STEP, back_y

T = 2.4


def metals(a):
    shade = pl.material("vt52_shade", "#08080a", 0.95)
    shade.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    shade.use_backface_culling, shade.blend_method = True, "BLEND"
    return {
        **materials(a),
        "boards": pl.material("boards", "#ffffff", 0.5, tex=f"{a}/vt52_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/vt52_inside.png"),
        "inner": pl.material("inner", "#cccec0", 0.62, normal=0.5, grain=a),
        "zinc": pl.material("zinc", "#8f949b", 0.5, 0.55),
        "floorsteel": pl.material("floorsteel", "#a8a8a6", 0.38, 0.8),
        "sink": pl.material("sink", "#3c3e4a", 0.45, 0.35),
        "coat": pl.material("coat", "#17181b", 0.36),
        "cone": pl.material("cone", "#cdd0d2", 0.3, 0.45),
        "tape": pl.material("tape", "#165c42", 0.5),
        "rimglass": pl.material("rimglass", "#0a0b0c", 0.12),
        "shade": shade,
    }


def quads(m, name, pts, faces, mat, th=T):
    """Thin moulding through a list of points, thickened on both sides by a solidify modifier."""
    me = geo.bpy.data.meshes.new(name)
    me.from_pydata(pts, [], faces)
    me.materials.append(m[mat])
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    q = ob.modifiers.new("s", "SOLIDIFY")
    q.thickness, q.offset = th, 0
    geo.apply_mods(ob)
    geo.shade(ob, math.radians(35))
    return ob


# y, x of both sides, height of the roof, radius of its corners
SHROUD = (
    (192, -234, 63, 337, 14),
    (284, -234, 63, 331, 18),
    (330, -208, 38, 303, 34),
    (372, -176, 10, 268, 40),
    (436, -128, -42, 226, 24),
)


def shroud(m):
    """Roof over the bulb: open below, narrowing to the hole that the neck goes through."""
    pts, n = [], 0
    for y, x0, x1, top, r in SHROUD:
        row = [(x0, y, lay.DECK_Z - 1), (x0, y, (lay.DECK_Z + top - r) / 2)]
        row += [(x0 + r - r * math.cos(t), y, top - r + r * math.sin(t)) for t in (0, 0.52, 1.05, math.pi / 2)]
        row += [((x0 + x1) / 2, y, top)]
        row += [(x1 - r + r * math.cos(t), y, top - r + r * math.sin(t)) for t in (math.pi / 2, 1.05, 0.52, 0)]
        row += [(x1, y, (lay.DECK_Z + top - r) / 2), (x1, y, lay.DECK_Z - 1)]
        n = len(row)
        pts += row
    rows = len(SHROUD)
    faces = [
        (a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i) for a in range(rows - 1) for i in range(n - 1)
    ]
    ob = quads(m, "shroud", pts, faces, "inner")
    holes = []
    for i in range(20):  # two rows of slots let the warm air out under the slots of the lid
        x = -212 + i * 12.8
        holes.append(geo.box("s", (5.4, 15, 40), (x, 214, 315), None, 0))
        if i % 2:
            holes.append(geo.box("s", (9, 12, 40), (x, 238, 315), None, 0))
    geo.cut(ob, holes, m["inner"])
    return ob


def liner(m, uv, rects):
    """Everything moulded in one with the shell, except the copier's bay."""
    c = m["inner"]
    z = lay.DECK_Z
    out = [shroud(m)]
    edge = [
        (-243, 284),
        (-234, 284),
        (-208, 330),
        (-176, 372),
        (-128, 436),
        (-42, 436),
        (10, 372),
        (38, 330),
        (63, 326),
        (63, 363),
        (89, 363),
        (89, 583),
        (-240, 583),
    ]
    deck = geo.prism("deck", edge, "z", z - T, z, c)
    geo.cut(deck, [geo.box("s", (22, 206, 20), (47, 482, z - 9), None, 0), geo.box("s", (62, 44, 20), (CX, 458, z - 9), None, 0),
                   geo.prism("s", [(-96, 508), (-80, 500), (-72, 516), (-79, 520), (-83, 509), (-93, 514)], "z", z - 9, z + 9, None)], c)  # fmt: skip
    out.append(deck)
    for x in (36, 58):  # long slot through a raised shelf
        out.append(geo.box("shelf", (T, 208, 26), (x, 482, z), c, 0))
    for y in (378, 586 - 3):
        out.append(geo.box("shelf", (24, T, 26), (47, y, z), c, 0))
    # wall behind the tube and the bay, in front of the monitor board
    x0, x1 = -half(585, 220) + 5, half(585, 220) - 5
    wall = geo.loft(
        "wall",
        [
            [geo.Vector((x, y, zz)) for x, zz in ((x0 - 1, z - T), (x1 + 1, z - T), (x1 - 11, 345), (x0 + 11, 345))]
            for y in (583.5, 586)
        ],
        c,
    )
    geo.cut(wall, [geo.box("s", (18, 12, 11), (x, 585, 322), None, 0) for x in (60, 118, 176)], m["dark"])
    out.append(wall)
    for x in (82, 104, 126, 148, 170, 192, 214):  # flutes of the rear wall, over the bay
        out.append(
            geo.prism("flute", [(x - 5, 584), (x + 5, 584), (x + 3.4, 580.5), (x - 3.4, 580.5)], "z", 212, 338, c)
        )
    k = bits.Kit(uv, rects)
    posts = [(-212, 344, 95), (24, 374, 95), (-150, 480, 150), (-60, 520, 150), (-30, 480, 150), (0, 440, 150), (0, 540, 150),
             (-60, 560, 150), (22, 400, 150), (22, 560, 150), (74, 400, 150), (74, 470, 150), (74, 560, 150)]  # fmt: skip
    for x, y, low in posts:
        top = z - T
        k.at(x, y, low).tube([(2.4, 0), (4.2, 0.1), (5.0, top - low)], "natural", "z", 10)
        k.tube([(1.9, -0.05), (1.9, 0)], "black", "z", 8)
    out.append(k.make("bits_posts", m["bits"]))
    for s in (-1, 1):  # ribs on the flanks
        for y in (300, 420, 540):
            if s > 0 and y > 290:
                continue
            a = [(s * (half(y, zz) - 2.2), zz) for zz in (72, 190)]
            pts = [a[0], a[1], (a[1][0] - s * 9, 190), (a[0][0] - s * 9, 72)]
            out.append(geo.prism("rib", pts if s < 0 else pts[::-1], "y", y - 1, y + 1, c))
    return out


def bay(m, uv, rects):
    """The empty room on the right that was meant for a copier; here it holds the transformer."""
    c, z = m["inner"], lay.BAY_Z
    pts = [(x if x < 200 else half(y, z) - 4.5, y) for x, y in lay.BAY]
    floor = geo.prism("bayfloor", [(x, min(y, 582.5)) for x, y in pts], "z", z - T, z, c)
    geo.cut(floor, [geo.cylinder("s", 27, z - 9, z + 9, "z", None, (208, 450), 36), geo.box("s", (158, 9, 20), (155, 306, z - 9), None, 0),
                    *(geo.box("s", (12, 9, 20), (96, y, z - 9), None, 0) for y in (396, 458, 520))], c)  # fmt: skip
    top = lay.DECK_Z - T
    walls = [(64, 292), (64, 362), (90, 362), (90, 534)]
    out = [floor]
    for y0, y1, z0, z1 in (
        (534, 558, z - T, 113),
        (534, 558, 155, top),
        (558, 582.5, z - T, top),
    ):  # hole for the leads
        pts = [(90, y0, z0), (90, y1, z0), (90, y1, z1), (90, y0, z1)]
        out.append(quads(m, "baywall", pts, [(0, 1, 2, 3)], "inner"))
    for a, b in zip(walls, walls[1:], strict=False):
        out.append(quads(m, "baywall", [(*a, z - T), (*b, z - T), (*b, top), (*a, top)], [(0, 1, 2, 3)], "inner"))
    x1 = half(292, 109) - 4.5
    out.append(
        quads(
            m,
            "baywall",
            [(64, 292, z - T), (x1, 292, z - T), (half(292, 210) - 4.5, 292, top), (64, 292, top)],
            [(0, 1, 2, 3)],
            "inner",
        )
    )
    out.append(
        geo.box("baywall", (half(585, 109) - 96, T, top - z + T), ((90 + half(585, 109) - 6) / 2, 584.7, z - T), c, 0)
    )
    for y in (372, 402, 492, 560):  # stiffening ribs under the floor
        out.append(
            geo.box("bayrib", (92 if y < 500 else 120, 1.6, 9), (184 - (0 if y < 500 else 14), y, z - T - 9), c, 0)
        )
    for x in (136, 160, 184, 232):
        for a, b in ((372, 422), (478, 560)) if x > 180 else ((372, 560),):
            out.append(geo.box("bayrib", (1.6, b - a, 9), (x, (a + b) / 2, z - T - 9), c, 0))
    k = bits.Kit(uv, rects)
    for x, y in ((76, 298), (100, 330), (120, 378), (238, 380), (238, 552), (108, 380), (74, 346)):
        k.at(x, y, z - T - 11).tube([(2.4, 0), (4.4, 0.1), (5, 11)], "natural", "z", 10)
    out.append(k.make("bits_bayposts", m["bits"]))
    return out


def lid_ribs(m, side):
    """Lattice under a lid, as in the photo of a cover lying on its back."""
    c = m["inner"]
    x0, x1, y0, y1 = (-222, 40, 262, 566) if side < 0 else (68, 216, 300, 566)
    out = []
    for i in range(5):
        y = y0 + (y1 - y0) * i / 4
        out.append(geo.box("lidrib", (x1 - x0, 1.8, 9), ((x0 + x1) / 2, y, 348.4), c, 0))
    n = 4 if side < 0 else 3
    for i in range(n + 1):
        out.append(geo.box("lidrib", (1.8, y1 - y0, 9), (x0 + (x1 - x0) * i / n, (y0 + y1) / 2, 348.4), c, 0))
    return out


def cut_louvres(m, back):
    """Open the slots behind the hoods of the closed model's plate; from outside the hoods hide them."""
    ob = next(o for o in back if o.name.split(".")[0] == "back")
    tools = []
    for i, x in enumerate(COLS):
        for r in range(16):
            if i == 0 and r in (3, 4):
                continue
            z = ROW0 - STEP * r
            rows = [
                [
                    geo.Vector((px, back_y(pz) + d - 345.0, pz))
                    for px, pz in ((x + 21, z - 2.2), (x - 21, z - 2.2), (x - 21, z - 8.6), (x + 21, z - 8.6))
                ]
                for d in (-6, 3)
            ]
            tools.append(geo.loft("s", rows, None))
    geo.cut(ob, tools, m["sheet"])


def open_base(m, base, sheets):
    """The closed model's tub gets the openings of the real one; its two sheets cover them until they come off."""
    tub = next(o for o in base if o.name.split(".")[0] == "base")
    front = geo.prism(
        "s",
        [(-182, 66), (182, 66), (182, 226), (166, 236), (166, 270), (-166, 270), (-166, 236), (-182, 226)],
        "z",
        8,
        52,
        None,
    )
    rear = [(-166, 266), (166, 266), (166, 276), (186, 280), (186, 402), (150, 402), (140, 412), (140, 488), (150, 498), (186, 498), (186, 578), (166, 584), (166, 604),
            (-166, 604), (-166, 584), (-186, 578), (-186, 280), (-166, 276)]  # fmt: skip
    for tool in (front, geo.prism("s", rear, "z", 8, 26, None), geo.box("s", (34, 42, 20), (194, 450, 8), None, 0)):
        geo.cut(tub, [tool], m["base"])
    walls = [
        geo.box("block", (2.4, 80, 22), (141, 450, 17), m["base"], 0),
        *(geo.box("block", (60, 2.4, 22), (170, y, 17), m["base"], 0) for y in (411, 489)),
    ]
    for o in sheets:  # the feet stand through the sheets
        if o.name.split(".")[0] in ("coversheet", "screenback"):
            geo.cut(
                o, [geo.box("s", (60, 34.4, 60), (x + math.copysign(12.8, x), y, 0), None, 0) for x, y in FEET], None
            )
    return walls


def seams(m, side):
    """Dark strips just under the joint round a lid; they are fixed to the lid and seen from outside only."""

    def over(y, low):
        """Section of the shell's inner face at y, from the flank over the rounded edge to the joint between the lids."""
        out = [(half(y, low) - 2.7, low)]
        c = half(y, 340.0) - 20.0
        for q in (0, 22.5, 45, 67.5, 90):
            a = math.radians(q)
            out.append((c + 17.3 * math.cos(a), 340.0 + 17.3 * math.sin(a)))
        return [(side * x, z) for x, z in out] + [(55.2 if side < 0 else 60.0, 357.3)]

    def strip(a, b):
        """Faces between two rows of points, turned outward."""
        faces = []
        for i in range(len(a) - 1):
            q = [geo.Vector(p) for p in (a[i], b[i], b[i + 1], a[i + 1])]
            n = (q[1] - q[0]).cross(q[2] - q[0])
            faces.append(sheet(m, q if n.dot(geo.Vector((side * 0.6, 0, 0.8))) > 0 else q[::-1]))
        return faces

    if side < 0:
        ends = (
            (lambda z: 186 if z > 357 else 186 + (357 - z) * 0.615),
            (lambda z: 589.5 if z > 357 else 589.5 + (357 - z) * 0.558),
        )
        low, flank = 331.0, ((201, 604.5),)
    else:
        ends = (
            (lambda z: 273 if z > 352 else 273 + (352 - z) * 0.0625),
            (lambda z: 589.5 if z > 352 else 589.5 + (352 - z) * 0.0846),
        )
        low, flank = 216.0, ((281, 345), (577.5, 601.5))
    out = []
    for end in ends:
        reach = (
            (-1.5, 4) if end(400) < 400 else (-4, 1.5)
        )  # 4 mm under the shell, no more than the joint outside the lid
        rows = [[(x, end(z) + d, z) for x, z in over(end(low), low)] for d in reach]
        out += strip(*rows)
    for y0, y1 in flank:
        rows = [[(side * (half(y, z) - 2.7), y, z) for y in (y0, y1)] for z in (low - 1.4, low + 3.5)]
        out += strip(*rows)
    if side < 0:  # the joint between the two lids
        out.append(sheet(m, [(49, 185, 357.3), (55.2, 185, 357.3), (55.2, 591, 357.3), (49, 591, 357.3)]))
    return out


def shades(m):
    """One-sided black faces behind the openings: {part: [faces]}. From inside one looks out through them."""
    z0, z1, w = 121.0, 347.5, 1.9
    back = sheet(
        m,
        [
            (-219.5, back_y(z0) - w, z0),
            (219.5, back_y(z0) - w, z0),
            (206, back_y(z1) - w, z1),
            (-206, back_y(z1) - w, z1),
        ][::-1],
    )
    lid = sheet(m, [(-228, 207, 341.5), (-196, 207, 341.5), (-196, 580, 341.5), (-228, 580, 341.5)])
    side = sheet(m, [(-205, 207, 341.5), (-205, 580, 341.5), (-205, 580, 357), (-205, 207, 357)][::-1])
    front = sheet(m, [(-222, 9.6, V340 + 2), (222, 9.6, V340 + 2), (222, 9.6, V340 + 21), (-222, 9.6, V340 + 21)])
    ceiling = sheet(m, [(-212, 20, V340 + 3), (44, 20, V340 + 3), (44, 64, V340 - 9), (-212, 64, V340 - 9)][::-1])
    gap = sheet(m, [(-166, 252, 17.9), (-166, 266, 17.9), (166, 266, 17.9), (166, 252, 17.9)])
    lead = sheet(m, [(176, 428, 17.9), (176, 472, 17.9), (212, 472, 17.9), (212, 428, 17.9)])
    lip = sheet({"shade": m["base"]}, [(-234, 3, 73), (-249, 32, 62), (249, 32, 62), (234, 3, 73)])
    wall = sheet(m, [(50, 583.2, 315), (186, 583.2, 315), (186, 583.2, 336), (50, 583.2, 336)][::-1])
    return {
        "panel_bottom": [gap, lead],
        "base": [lip],
        "panel_back": [back],
        "panel_top": [lid, side, *seams(m, -1)],
        "panel_access": seams(m, 1),
        "housing": [lean(front), lean(ceiling), wall],
    }


# --- transformer plate ------------------------------------------------------------------------------------------------------


def transformer(m, uv, rects):
    """L-shaped steel plate: its upright is the switch panel, its floor carries the transformer."""
    x1 = switch_x(460, 115) - 1.2
    z = 114.0
    floor = geo.prism(
        "floorsteel",
        [(x1 - 155, 352), (x1, 352), (x1, 574), (x1 - 116, 574), (x1 - 116, 548), (x1 - 155, 548)],
        "z",
        z,
        z + 2,
        m["floorsteel"],
    )
    out = [floor]
    k = bits.Kit(uv, rects)
    zf = z + 2
    x, y = x1 - 84, 498.0
    k.at(x, y, zf, 32)
    k.box(48, 104, 82, "lamin", z=4, top="lamin", floor=True)
    for s in (-1, 1):
        k.box(2, 96, 11, "brassplate", x=s * 25, z=8, floor=True)
        k.box(2, 96, 11, "brassplate", x=s * 25, z=71, floor=True)
        for q in (-1, 1):
            for v in (13, 77):
                k.at(x, y, zf, 32)
                keep = k.m
                k.m = (
                    keep
                    @ bits.Matrix.Translation((s * 26, q * 44, v))
                    @ bits.Matrix.Rotation(math.radians(90 * s), 4, "Y")
                )
                k.tube([(4.4, 0), (4.0, 2.2), (2.2, 3.4)], "silver", "z", 10)
                k.m = keep
    k.at(x, y, zf, 32)
    u0, v0, u1, v1 = rects["foil"][0]
    prof = [(-46, 12), (-46, 66), (-36, 78), (-26, 86.6), (26, 86.6), (36, 78), (46, 66), (46, 12)]
    n = k._add([(a, q * 27, b) for q in (-1, 1) for a, b in prof])
    for i in range(7):
        s, t = i / 7, (i + 1) / 7
        k.poly(
            [n + i, n + 8 + i, n + 9 + i, n + 1 + i],
            [(u0, v0 + (v1 - v0) * s), (u1, v0 + (v1 - v0) * s), (u1, v0 + (v1 - v0) * t), (u0, v0 + (v1 - v0) * t)],
        )
    k.poly([n + i for i in range(8)], "foil")
    k.poly([n + 8 + i for i in reversed(range(8))], "foil")
    for s in (-1, 1):
        for q in (-1, 1):
            k.at(x, y, zf, 32).box(16, 14, 1.8, "brassplate", x=s * 30, y=q * 44, floor=True)
            k.tube([(0, 0), (0.1, 0.1)], "silver", "z", 4)
    fx, fy, fz = switch_x(440, 150) - 3, 446.0, 138.0  # mains filter in its bright can
    k.at(fx, fy, fz, -90, 0, 0)
    k.box(50, 32, 40, "silver", y=-16, z=0, taper=1.6, floor=True)
    k.quad([(-24, -32.4, 5), (24, -32.4, 5), (22.6, -30.9, 33), (-22.6, -30.9, 33)], "filter")
    for s in (-1, 1):
        k.at(fx, fy, fz, -90, 0, 0)
        k.box(9, 1.6, 14, "silver", x=s * 29, y=-1, z=13, floor=True)
        k.at(fx - 17, fy + s * 13, fz + 40).tube([(7, 0), (7, 2.4), (5, 3)], "bakelite", "z", 14)
        k.box(1, 6, 9, "silver", z=3)
    sx = switch_x(396, 152) - 2.4  # voltage selector and its white tab shells
    k.at(sx, 395.5, 140, -90, 0, 0).box(40, 9, 22, "zincs", y=-5, floor=True)
    for i in range(4):
        k.at(sx - 9, 382 + i * 9, 131).box(20, 7.6, 12, "white", x=-9, z=3, floor=True)
    bx = switch_x(562, 150) - 3  # circuit breaker
    k.at(bx - 17, 561, 128).box(34, 18, 46, "black", taper=0.4, floor=True)
    for s in (0, 1):
        k.at(bx - 40, 561, 136 + s * 24).box(13, 6.4, 6.4, "wwire", floor=True)
    # leads
    k.at()
    zl = zf + 5
    px, py, pz = SUPPLY_PLUG
    lay5 = ((-1.9, -1.9), (1.9, -1.9), (-1.9, 1.9), (1.9, 1.9), (0, 5.0))
    for i, c in enumerate(
        ("wviolet", "wviolet", "wteal", "wteal", "wgrn")
    ):  # secondaries: one tied bundle to the board
        o, (a, b) = i * 3.6, lay5[i]
        k.wire(smooth([(x - 20 + o, y - 44, zf + 40 - o), (x - 32 + o * 0.6, y - 68, zf + 24), (118 + a, y - 58, zf + 10 + b), (104 + a, y - 24, zf + 12 + b), (104 + a, 526, 139 + b),
                       (92, 545 + a, 142 + b), (62, 546 + a, 141 + b), (30, 546 + a, 128 + b), (px + 9, py + a, pz + b * 0.6)], 5), 1.7, c, 6)  # fmt: skip
    for tx, tz in ((70, 142.6), (34, 130.6)):  # nylon ties
        k.at(tx, 546, tz).tube([(5.6, -1.2), (6.6, -1.2), (6.6, 1.2), (5.6, 1.2)], "white", "x", 12)
    k.at(px, py, pz).box(18, 17, 12, "nylonold", z=-6, taper=0.6, floor=True)
    k.at()
    for i in range(4):
        k.wire(
            smooth(
                [
                    (x + 28, y - 36 + i * 3, zf + 20),
                    (x + 40, y - 56 + i * 2, zl + i * 2),
                    (x + 34 + i * 3, y - 84, zl + 2),
                    (x + 26 + i * 4, y - 108, zl + 5),
                ],
                4,
            ),
            1.6,
            "wred",
            6,
        )
    k.at(x + 30, y - 112, zl + 2).box(
        34, 19, 13, "nylonold", taper=0.5, floor=True
    )  # plug that is meant for the copier
    for i, (a, b) in enumerate(((x1 - 138, 404), (x1 - 128, 384), (x1 - 112, 372))):
        k.at(a, b, zl + 3, 20 + 30 * i).tube(
            [(4.6, -12), (5.2, -10), (4.4, 0), (2.4, 3), (2.2, 9), (3, 12)], "nut", "x", 10
        )
        k.at().wire(
            smooth([(a + 12, b + 3, zl + 3), (a + 44, b + 4, zl + 14), (sx - 34, 386 + i * 9, 138)], 5),
            1.1,
            ("wblack", "wwire", "wblack")[i],
            5,
        )
    for s in (0, 1):
        k.wire(
            smooth(
                [
                    (bx - 46, 561, 139 + s * 24),
                    (bx - 56, 540, 146 + s * 14),
                    (fx - 20, fy + 34, 150 + s * 20),
                    (fx - 18, fy + (13 if s else -13), 186),
                ],
                5,
            ),
            1.2,
            ("wblack", "wwire")[s],
            5,
        )
    k.at(208, 450, z - 5).tube([(3.9, 0), (3.9, 8), (5.4, 8.2), (5.4, 13), (3.9, 13.2), (3.6, 20)], "wgrey", "z", 12)
    for i, c in enumerate(("wbrown", "wblue", "wgrn")):
        k.at().wire(
            smooth(
                [
                    (208, 450, z + 14),
                    (206 - i * 3, 446, z + 24),
                    (212 + i * 3, 440 + i * 8, z + 22),
                    (fx - 14, fy - 10 + i * 10, fz + 1),
                ],
                4,
            ),
            1.1,
            c,
            5,
        )
    out.append(k.make("bits_transformer", m["bits"], 45))
    return out


def capacitors(m, uv, rects):
    """Two smoothing capacitors, one white and one blue, under a steel clamp."""
    k = bits.Kit(uv, rects)
    for (x, y0, y1, r), c in ((lay.CAP_WHITE, "capwhite"), (lay.CAP_BLUE, "capblue")):
        k.at(x, 0, lay.CAP_Z).tube(
            [(r - 2, y0), (r, y0 + 2), (r, y1 - 9), (r - 0.8, y1 - 7), (r, y1 - 5), (r, y1 - 1.5), (r - 2, y1)],
            c,
            "y",
            28,
        )
        k.tube([(r - 3, y1), (r - 3, y1 + 0.3)], "black", "y", 24)
        for s in (-1, 1):
            k.at(x + s * r * 0.4, 0, lay.CAP_Z).tube(
                [(3.4, y1), (3.4, y1 + 3), (2, y1 + 3.1), (2, y1 + 6)], "silver", "y", 8
            )
        n = 20
        ring = [
            (
                x + (r + 0.9) * math.cos(math.pi * i / n + math.pi),
                lay.CAP_Z + (r + 0.9) * math.sin(math.pi * i / n + math.pi),
            )
            for i in range(n + 1)
        ]
        y = 548.0
        for a, b in zip(ring, ring[1:], strict=False):
            q = k.at()._add([(a[0], y - 13, a[1]), (b[0], y - 13, b[1]), (b[0], y + 13, b[1]), (a[0], y + 13, a[1])])
            k.poly([q, q + 3, q + 2, q + 1], "silver")
            k.poly([q, q + 1, q + 2, q + 3], "silver")
    xw, xb = lay.CAP_WHITE[0] - lay.CAP_WHITE[3], lay.CAP_BLUE[0] + lay.CAP_BLUE[3]
    k.at((xw + xb) / 2, 548, lay.CAP_Z - 1).box(xw - xb + 2, 26, 1.8, "silver", floor=True)
    k.at((xw + xb) / 2, 548, lay.CAP_Z - 1, 0, 180).tube([(4.6, 0), (4.6, 2.4), (2.4, 2.5), (2.4, 5)], "solder", "z", 8)
    k.at((xw + xb) / 2, 548, lay.CAP_Z + 1).tube([(4.2, 0), (5, lay.DECK_Z - T - lay.CAP_Z - 1)], "natural", "z", 10)
    return [k.make("bits_caps", m["bits"], 45)]
