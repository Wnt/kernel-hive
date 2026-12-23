"""The cabinet at the back of the LA36's stand: hollow door, vents that are open, capacitors, transformer with the mains
filter, fan. From the photographs of an LA36-DE of 1977 (ef1j.org) and the exploded views in the maintenance manual."""

import math

import geo
import pipeline as pl
from machines.la36_case import BASE, COL, PAN, REAR, SHAFT, slab
from machines.la36_open_mech import FLOOR, bolt, kit

FAN = (463.0, 588.0)  # y, z of its axis: middle of the vents
FLOOR_C = 313.0
CAPS_X = (47.0, 279.0)
TRAFO = (-232.0, 495.0)


def shade():
    """The dark behind the vents, seen from outside only: from inside one looks out through them."""
    m = pl.material("la36_shade", "#08080a", 0.95)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    m.use_backface_culling, m.blend_method = True, "BLEND"
    return m


def sheet(m, pts):
    """One dark face; its corners run anticlockwise as seen from outside."""
    import bpy

    me = bpy.data.meshes.new("shade")
    me.from_pydata(pts, [], [range(len(pts))])
    me.materials.append(m["shade"])
    ob = bpy.data.objects.new("shade", me)
    bpy.context.collection.objects.link(ob)
    return ob


def named(obs, name):
    return [o for o in obs if o.name.split(".")[0] == name]


def cabinet(m, arts, closed):
    """Opens the vents and the two cable openings in the closed model's own columns and pan (still at the closed place)."""
    x0, x1 = COL[0], COL[1]
    dy = -REAR / 2
    for col in named(closed, "column"):
        s = 1 if sum(v.co.x for v in col.data.vertices) > 0 else -1
        a, b = sorted((s * (x0 - 4), s * (x1 + 4)))
        geo.cut(
            col,
            [
                slab("s", a, b, 413 + i * 7.1 + dy, 416.6 + i * 7.1 + dy, z, z + 44, None)
                for z in (595.5, 537.5)
                for i in range(14)
            ],
            m["black"],
        )
    pan = named(closed, "pan")[0]
    geo.cut(
        pan,
        [
            slab("s", -300, -224, 494 + dy, 544 + dy, PAN - 9, BASE + 9, None),
            slab("s", 226, 290, 505 + dy, 540 + dy, PAN - 9, BASE + 9, None),
        ],
        m["black"],
    )
    obs = []
    for s in (-1, 1):
        x = s * (x0 - 0.4)
        for z in (595.5, 537.5):
            y0, y1 = (411, 515) if s > 0 else (515, 411)
            obs.append(sheet(m, [(x, y0, z - 2), (x, y1, z - 2), (x, y1, z + 46), (x, y0, z + 46)]))
    for a, b, z0, z1 in (
        (x0, -x0, 658, PAN),
        (x0, -x0, FLOOR_C - 1, 318),
        (x0, x0 - 6, 318, 658),
        (6 - x0, -x0, 318, 658),
    ):  # behind the gaps round the door
        obs.append(sheet(m, [(a, 561.5, z0), (b, 561.5, z0), (b, 561.5, z1), (a, 561.5, z1)]))
    k = kit(arts)
    for x, z in ((-240, 338), (258, 457)):  # bodies of the two fuse holders
        k.at(x, 0, z).tube([(8.6, 366.2), (8.6, 372), (6.6, 372), (6.6, 404), (3, 404.2), (3, 410)], "black2", "y", 14)
    k.at(54, 190, FLOOR).box(16, 52, 4, "natural", taper=0.6, z=0.8)  # clamps of the print head's cable
    k.at(300, 211, FLOOR).box(70, 13, 3, "steelgrey", taper=0.4, z=0.8)
    for x, y, z in ((54, 169, 4.8), (54, 211, 4.8), (272, 211, 3.8), (328, 211, 3.8)):
        bolt(k, x, y, FLOOR + z, "z", 3.0, 1.8)
    head_cable(k)
    obs.append(slab("guide", -200, 200, 311.6, 313.2, FLOOR - 0.5, 732, m["black"]))  # paper guide before the slot
    obs.append(slab("guide", -200, 200, 313.2, 325, FLOOR - 0.5, FLOOR + 1.4, m["black"]))
    for x in (-236, 236):  # posts of the key panel
        for y, z in ((34, 703), (116, 722)):
            k.at(x, y, 0).tube([(4, FLOOR), (4, z)], "bright", "z", 6)
    for a, b, y0, y1 in ((-302, -222, 492, 546), (224, 292, 503, 542)):  # foam round the cable openings
        for y in (y0, y1):
            k.at((a + b) / 2, y, FLOOR).box(b - a, 5, 7, "cushion", taper=0.5)
        for x in (a, b):
            k.at(x, (y0 + y1) / 2, FLOOR).box(5, y1 - y0 - 5, 7, "cushion", taper=0.5)
    return [*obs, k.make("bits_cabinet", m["bits"])]


def head_cable(k):
    """The print head's flat cable, lying on the pan: to the right, folded, under the motor and down the rear opening."""
    y0, y1, x0, x1, z = 177.3, 202.7, 262.0, 287.4, FLOOR + 0.5
    u0, v0, u1, v1 = k.rects["flat"][0]
    k.at()
    n = k._add([(40, y0, z), (x0, y0, z), (x1, y1, z), (40, y1, z)])
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    rows = [((x0, y0, z + 0.3), (x1, y1, z + 0.3))]
    rows += [
        ((x0, y, h), (x1, y, h))
        for y, h in ((486, z + 0.3), (499, FLOOR + 8), (506, FLOOR + 8), (511, FLOOR + 3), (513, FLOOR - 16))
    ]
    for a, b in zip(rows, rows[1:], strict=False):
        n = k._add([*a, *reversed(b)])
        k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def door(m, arts, closed):
    """Hollows the closed model's solid door to a sheet-metal tray; stays and bushes of its hinge."""
    dy = -REAR / 2
    x0 = COL[0] - 1.5
    geo.cut(
        named(closed, "door")[0], [slab("s", -x0 + 2.4, x0 - 2.4, 540 + dy, 582 + dy, 317.4, 661.6, None)], m["black"]
    )
    k = kit(arts)
    for x in (-235, 235):
        k.at(x, 577, 646).box(26, 10, 8, "zincdark", taper=0.4)
    for s in (-1, 1):  # the braided earth strap's lug and the stay's stud
        bolt(k, s * 262, 582, 600, "-y", 4.0, 3)
    return [k.make("bits_door", m["bits"])]


def capacitors(m, arts):
    """Four big electrolytics lying side by side under a bent cover."""
    k = kit(arts)
    x0, x1 = CAPS_X
    z0 = FLOOR_C + 0.5
    cans = [(x0 + 34, 29.5), (x0 + 99, 29.5), (x0 + 158, 25.5), (x0 + 211, 19.5 + 6)]
    for i, (x, r) in enumerate(cans):
        k.at(x, 0, z0 + 3 + r)
        k.tube(
            [(r * 0.86, 414), (r, 419), (r, 534), (r * 0.9, 537)], "caps", "y", 28, "capacitor" if i in (0, 3) else None
        )
        k.tube([(r * 0.84, 537), (r * 0.84, 538.4)], "black2", "y", 24)
        for s in (-1, 1):
            k.at(x + s * r * 0.42, 0, z0 + 3 + r).tube([(4.4, 538.4), (4.4, 543)], "bright", "y", 10)
        for y in (436, 516):
            k.at(x, 0, z0 + 3 + r).tube([(r + 0.8, y - 4), (r + 0.8, y + 4)], "strap", "y", 28)
    obs = []
    top, back = z0 + 68, 554.0
    prof = [(404, top), (back, top), (back, z0 + 6), (back - 1.6, z0 + 6), (back - 1.6, top - 1.6), (404, top - 1.6)]
    obs.append(geo.prism("capcover", prof, "x", x0 - 3, x1 + 1, m["cover"]))
    k.at((x0 + x1) / 2, 474, z0).box(x1 - x0, 124, 1.6, "steelgrey", z=0, floor=True)
    for x in (x0 + 66, x0 + 184):  # columns that carry the cover
        k.at(x, 424, z0).tube([(3, 1.6), (3, 66)], "bright", "z", 6)
        for y in (424, 486):
            bolt(k, x, y, top, "z", 4.2, 2.4)
    # set forward, so that the flat cable between the boards has room behind the cover
    return [geo.move(o, (0, -20, 0)) for o in [*obs, k.make("bits_capacitors", m["bits"])]]


def transformer(m, arts):
    """Constant-voltage transformer with its oval capacitor strapped on top; the mains filter's steel box behind it."""
    k = kit(arts)
    x, y = TRAFO
    z = FLOOR_C + 1
    n = 12
    for s in (-1, 1):  # legs and yokes of the core, sheet by sheet
        k.at(x + s * 41, y, z).box(18, 56, 112, "core", z=4)
        for i in range(n):
            k.box(18.3, 0.7, 112.2, "black", y=(i - n / 2 + 0.5) * 56 / n, z=3.9)
    for q in (4, 52, 100):
        k.at(x, y, z).box(66, 56, 16, "core", z=q)
    u0, v0, u1, v1 = k.rects["transformer"][0]
    k.at()
    a = x + 50.4
    k.quad([(a, y + 25, z + 14), (a, y + 25, z + 104), (a, y - 25, z + 104), (a, y - 25, z + 14)], (u0, v0, u1, v1))
    for q, h in ((20.4, 31), (68.4, 31)):  # paper-wrapped coils with round corners
        rings = ((0, -3.0), (2.4, -0.6), (6, 0), (h - 6, 0), (h - 2.4, -0.6), (h, -3.0))
        skin(
            k,
            [[(x + u, y + v, z + q + d) for u, v in geo.rrect(62 + 2 * g, 101 + 2 * g, 23 + g, 5)] for d, g in rings],
            "wrap",
        )
    for s in (-1, 1):  # clamping angles and feet
        k.at(x + s * 41, y, z).box(20, 66, 3, "steelgrey", z=116)
        k.box(22, 84, 3, "steelgrey", z=0)
        for t in (-1, 1):
            bolt(k, x + s * 41, y + t * 37, z + 3, "z", 3.8, 2.4)
            bolt(k, x + s * 41, y + t * 22, z + 119, "z", 4.6, 3.4)
    # oval oil capacitor in its strap, rubber boot over the terminals
    c = z + 119 + 19
    w, h, ln = 44, 34, 92
    loops = []
    for d, f in ((-ln / 2, 0.86), (-ln / 2 + 3, 1), (ln / 2 - 3, 1), (ln / 2, 0.9)):
        loops.append([(x + d, y + f * u, c + f * v) for u, v in geo.rrect(w, h, 16.8, 5)])
    skin(k, loops, "alu")
    skin(
        k,
        [
            [(x + d, y + f * u, c + f * v) for u, v in geo.rrect(w + 3, h + 3, 18.2, 5)]
            for d, f in ((-ln / 2 - 14, 0.62), (-ln / 2 - 10, 0.9), (-ln / 2 + 16, 1.0))
        ],
        "rubber",
    )
    skin(k, [[(x + d, y + u, c + v) for u, v in geo.rrect(w + 2.4, h + 2.4, 18, 5)] for d in (6, 24)], "steelgrey")
    # filter box
    k.at(-203, 421, z).box(82, 40, 108, "zinc", taper=0.3)
    k.box(84, 2, 110, "steelgrey", y=20.4, z=0)
    k.box(96, 24, 2.4, "zinc", z=0)
    for s in (-1, 1):
        bolt(k, -203 + s * 34, 442.4, z + 60, "y", 3.2, 2)
    return [k.make("bits_transformer", m["bits"])]


def skin(k, loops, col):
    """Closed rings of equal length, joined and capped."""
    k.at()
    rows = [k._add(q) for q in loops]
    n = len(loops[0])
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)
    k.poly([rows[0] + i for i in reversed(range(n))], col)
    k.poly([rows[-1] + i for i in range(n)], col)


def hoop(k, prof, col, n):
    """Ring round the x axis, open in the middle: prof = (radius, x), going round the section."""
    rows = [
        k._add([(x, r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)]) for r, x in prof
    ]
    for q, a in enumerate(rows):
        b = rows[(q + 1) % len(rows)]
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)


def hollow(m, closed):
    """The closed model leaves the housing solid round the key panel; here it becomes a shell there too."""
    ob = named(closed, "housing")[0]
    dy = -REAR / 2
    front = [(5, 660), (5, 690), (11.5, 719), (24, 722), (168, 756), (168, 660)]
    rear = [(166, 660), (166, 759), (175, 760.5), (176, 769), (207, 773.5), (207, 660)]
    for q in (front, rear):
        geo.cut(ob, [geo.prism("s", [(y + dy, z) for y, z in q], "x", -341.5, 341.5, None)], ob.data.materials[0])


def notch(closed):
    """Narrow slots in the rim of the cover's deck right under the paper shaft: without them the cover could not swing up past it."""
    ob = named(closed, "cover")[0]
    y0, y1 = SHAFT[0] - 9.5 - REAR / 2, SHAFT[0] + 6.5 - REAR / 2
    for a, b in ((-312, -220), (220, 235)):
        geo.cut(ob, [slab("s", a, b, y0, y1, 770, 792, None)], ob.data.materials[0])


def fan(m, arts):
    """Round open-frame fan on the side wall behind the vents: black frame, metal blades."""
    k = kit(arts)
    y, z = FAN
    a, b = -290.5, -253.0  # wall side, inner side
    k.at(0, y, z)
    hoop(k, [(52, a), (57, a), (57, a + 4), (54, a + 5), (54, b - 5), (57, b - 4), (57, b), (52, b)], "black2", 40)
    for r in (50, 34, 23):
        hoop(k, [(r - 1.3, b - 2.4), (r + 1.3, b - 2.4), (r + 1.3, b), (r - 1.3, b)], "black2", 32)
    for i in range(5):
        t = math.tau * i / 5 + 0.3
        c, s = math.cos(t), math.sin(t)
        k.wire([(b - 1.2, 10 * c, 10 * s), (b - 1.2, 55 * c, 55 * s)], 1.9, "black2", 4)
        k.wire([(a + 2.0, 10 * c, 10 * s), (a + 2.0, 55 * c, 55 * s)], 1.9, "black2", 4)
        blade(k, t + 0.4, a + 9, b - 9)
    k.tube([(18, a + 3), (20, a + 5), (20, b - 7), (17, b - 4)], "black2", "x", 24)
    k.tube([(10, b - 4), (10, b + 0.6)], "black2", "x", 16)
    for i in range(4):
        t = math.tau * (i + 0.5) / 4
        for x in (a + 2, b - 2):
            k.at(x, y + 60 * math.cos(t), z + 60 * math.sin(t)).tube([(6, -2), (6, 2)], "black2", "x", 12)
        bolt(k, b, y + 60 * math.cos(t), z + 60 * math.sin(t), "x", 3.0, 2)
    k.at(a + 18, y + 6, z - 59).box(16, 26, 6, "black2")
    return [k.make("bits_fan", m["bits"])]


def blade(k, t, a, b):
    """One twisted metal blade, both faces."""
    pts = []
    for r, twist, wide in ((19, 0.62, 0.42), (34, 0.5, 0.44), (50, 0.4, 0.46)):
        for s in (-1, 1):
            q = t + s * wide
            pts.append((((a + b) / 2) + s * twist * (b - a) * 0.75, r * math.cos(q), r * math.sin(q)))
    n = k._add(pts)
    o = k._add([(x + 0.8, u, v) for x, u, v in pts])
    for i in (0, 2):
        k.poly([n + i, n + i + 1, n + i + 3, n + i + 2], "bright")
        k.poly([o + i, o + i + 2, o + i + 3, o + i + 1], "bright")
