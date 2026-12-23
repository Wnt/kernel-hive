"""BBC Micro: the insides of the lower case and of the lid, as they show once the machine is open.

Machine millimetres as in bbc_case.py. The shelf, its tabs, the well over the outlet and the round
moulding marks were read from a straight picture of the opened case (bbc.sources.md, "Inside")."""

import math

import geo
from machines import bbc
from machines import bbc_case as case
from machines import bbc_layout as lay
from machines import place

try:
    import bpy
except ImportError:
    bpy = None

CASE_LOW, CASE_REAR = ((169.0, 48.8), (-169.7, 48.8)), ((183.1, 46.0), (-93.6, 45.6))
KEY_SCREWS = ((178.6, 83.0), (-179.6, 83.4))
PSU_SCREWS = ((-159.3, 318.1), (-138.8, 182.2), (-183.9, 182.4))
EDGE = 96.2  # where the shelf ends behind the latches of the bus headers


def base_inside(m, base):
    """What shows once the lid and the board are off."""
    low = next(o for o in base if o.name.startswith("base"))
    deck = next(o for o in base if o.name.startswith("deck"))
    c = m["case"]
    # the bus headers stand in the open: the shelf over the recess ends in front of them
    for a, b in ((-113.3, 4.6), (19.3, 200.2)):
        geo.cut(
            deck,
            place([geo.box("t", (b - a, 112 - EDGE, 60), ((a + b) / 2, (112 + EDGE) / 2, 3.6), None, 0)], bbc.AT_PC),
            c,
        )
    # the outlet's well is open at its inner rear corner
    geo.cut(deck, place([geo.box("t", (27, 17, 40), (-134.5, 159.0, case.roof(150) + 0.4), None, 0)], bbc.AT_PC), c)
    for o in base:  # the tongue in the parting line is cream like the case, and ends beside the rear slots
        if o.name.startswith("lip"):
            geo.cut(o, place([geo.box("t", (225.5, 14, 24), (45.2, case.D - 4, 38), None, 0)], bbc.AT_PC), None)
            o.data.materials.clear()
            o.data.materials.append(c)
            for f in o.data.polygons:
                f.material_index = 0
    geo.cut(low, place([geo.cylinder("t", 6.2, case.D - 9, case.D + 0.1, "y", None, (136.8, 17), 24)], bbc.AT_PC), c)
    for o in base:  # the film has the same hole; washer and nut hide it in the closed machine
        if o.name.startswith("rearfilm"):
            geo.cut(
                o, place([geo.cylinder("t", 6.2, case.D - 1, case.D + 2, "y", None, (136.8, 17), 24)], bbc.AT_PC), None
            )
    out = []
    # wall between the supply and the board, low at the front where the leads cross it
    wall = [(172, 3), (341.6, 3), (341.6, 49), (214, 38), (206, 24), (172, 24)]
    out.append(geo.prism("wall", wall, "x", -114.9, -113.2, c))
    for y in (48.8, 91.0):  # two ridges across the shelf, below the keyboard
        r = [
            (y - 1, case.roof(y) + 1),
            (y - 1, case.roof(y) + 4.6),
            (y + 1, case.roof(y) + 4.6),
            (y + 1, case.roof(y) + 1),
        ]
        out.append(geo.prism("rib", r, "x", -196, 196, c))
    for (x, y), rad, h in [(q, 5.2, 3.0) for q in CASE_LOW] + [(q, 4.4, 7.0) for q in KEY_SCREWS]:
        z = case.roof(y) + 1.5
        out.append(
            geo.loft("boss", ring_loops(x, y, ((rad + 0.4, z), (rad, z + h), (2.0, z + h), (2.0, z))), c, False, False)
        )
    for px, py in lay.SCREWS:
        x, y = lay.X(px), lay.Y(py)
        out.append(
            geo.loft(
                "post",
                ring_loops(x, y, ((4.6, 2.2), (4.0, lay.ZB - 1.7), (1.4, lay.ZB - 1.7), (1.4, 2.4))),
                c,
                False,
                False,
            )
        )
    for x, y in PSU_SCREWS:
        out.append(
            geo.loft("post", ring_loops(x, y, ((5.0, 2.3), (5.0, 2.9), (1.8, 2.9), (1.8, 2.3))), c, False, False)
        )
    # tongues that carry the keyboard's screws, and an unused pair beside the case screws
    for x, y0, y1, ye, h in [(x, y, 91.0, y, 7.0) for x, y in KEY_SCREWS] + [
        (s * 183.0, 48.8, 57.5, 57.5, 5.0) for s in (-1, 1)
    ]:
        other = y0 if ye != y0 else y1
        way = 1 if ye > other else -1
        z = case.roof(max(other, ye + 5.2)) + 1.6
        n = [(5.2 * math.cos(math.pi * i / 8), 5.2 * math.sin(math.pi * i / 8)) for i in range(9)]
        pts = [(x + a, ye + way * b) for a, b in n] + [(x - 5.2, other), (x + 5.2, other)]
        out.append(geo.prism("tab", pts, "z", z, z + h, c))
        out.append(geo.cylinder("tabhole", 1.5, z + h - 0.1, z + h + 0.03, "z", m["void"], (x, ye), 12))
    for s in (-1, 1):  # holes of the front feet
        out.append(geo.cylinder("foothole", 2.7, 2.4, 2.56, "z", m["void"], (s * 176.0, 24.5), 16))
        out.append(ringmark((s * 176.0, 24.5), 4.0, lambda x, y: 2.5, c, 0.5))
    shelf = lambda x, y: case.roof(y) + 2.0  # noqa: E731
    for x, y in ((-191.0, 91.8), (-161.5, 58.0), (-51.0, 58.0), (53.0, 58.0)):
        out.append(ringmark((x, y), 4.3, shelf, c))
    out.append(ringmark((-146.0, 112.0), 6.3, shelf, c))
    for x in (-187.0, -91.0, 1.0, 95.0, 188.0):
        out.append(ringmark((x, 17.0), 4.6, lambda x, y: 2.5, c))
    for x, _ in CASE_REAR:  # screw bosses inside the rear wall
        out.append(geo.box("boss", (13, 1.6, 9), (x, case.D - 3.0, 41), c, 0.4, 1))
    return [*out, *shades()]


def shades():
    """One-sided black sheets in the openings of the closed case. The room's light does not know that the case is shut; seen from
    outside the openings are dark, from inside the sheets are not drawn."""
    mat = bpy.data.materials.new("shade")
    mat.use_nodes = True
    p = mat.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (0.003, 0.003, 0.003, 1)
    p.inputs["Roughness"].default_value = 1.0
    mat.use_backface_culling = True
    mat["flat"] = [0.003] * 3

    def down(x0, x1, y0, y1, z):  # seen from below
        return [(x0, y0, z(y0)), (x0, y1, z(y1)), (x1, y1, z(y1)), (x1, y0, z(y0))]

    roof = lambda y: case.roof(y) + 0.7  # noqa: E731
    quads = [down(-187.4, -117.8, 201, 307, lambda y: 1.3), down(-148.0, -121.0, 150.4, 167.4, roof)]
    quads += [down(a, b, EDGE - 0.1, 108.6, roof) for a, b in ((-112.5, 4.7), (19.2, 197.7))]
    for a, b in ((57.0, 156.4), (-66.0, 35.5)):  # seen from the rear
        quads.append([(b, 343.7, 45), (a, 343.7, 45), (a, 343.7, 52.3), (b, 343.7, 52.3)])
    me = bpy.data.meshes.new("bits_shade")
    me.from_pydata([v for q in quads for v in q], [], [tuple(range(i * 4, i * 4 + 4)) for i in range(len(quads))])
    me.materials.append(mat)
    ob = bpy.data.objects.new("bits_shade", me)
    bpy.context.collection.objects.link(ob)
    return [ob]


def ringmark(at, r, z, mat, w=0.35, up=1, n=22):
    """Round mark of an ejector pin: a fine raised ring on a face."""
    loops = []
    for q, h in ((r - w, -0.05), (r - w * 0.7, 0.14), (r + w * 0.7, 0.14), (r + w, -0.05)):
        p = [(at[0] + q * math.cos(math.tau * i / n), at[1] + q * math.sin(math.tau * i / n)) for i in range(n)]
        loops.append([geo.Vector((x, y, z(x, y) + up * h)) for x, y in p])
    return geo.loft("mark", loops if up > 0 else loops[::-1], mat, False, False)


def ring_loops(x, y, prof, n=18):
    return [
        geo.xy([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)], z)
        for r, z in prof
    ]


def lid_inside(m):
    c = m["case"]
    out = []
    y = 170.5
    out.append(geo.prism("rib", [(y - 1, 56.2), (y - 1, 61), (y + 1, 61), (y + 1, 56.2)], "x", -201, 201, c))
    for x, y in CASE_LOW:
        z = case.roof(y) + 4.6
        out.append(
            geo.loft(
                "post",
                ring_loops(x, y, ((4.4, case.panel(y) - 1.2), (4.0, z), (1.5, z), (1.5, z + 14))),
                c,
                False,
                True,
            )
        )
        for s in (-1,) if x < 0 else (1,):  # web that stiffens the post on the side away from the keys
            out.append(
                geo.prism(
                    "rib",
                    [
                        (y - 0.8, z + 6),
                        (y + 0.8, z + 6),
                        (y + 0.8, case.panel(y) - 1.4),
                        (y - 0.8, case.panel(y) - 1.6),
                    ],
                    "x",
                    *sorted((x + s * 3.6, x + s * 8.5)),
                    c,
                )
            )
    inside = lambda x, y: 62.0 + (y - 168) * 4.0 / 172.5 - case.WALL  # noqa: E731
    for x, y in ((183.0, 318.0), (-93.6, 318.0), (128.0, 316.0), (-150.0, 312.0), (-20.0, 318.0)):
        out.append(ringmark((x, y), 6.0, inside, c, 0.6, -2))
    for x, z in CASE_REAR:  # forked lugs that the rear screws pull on
        u = [
            (-7, 62),
            (-7, 40),
            (-2.8, 40),
            (-2.8, 45.6),
            (-1.6, 47.8),
            (0, 48.6),
            (1.6, 47.8),
            (2.8, 45.6),
            (2.8, 40),
            (7, 40),
            (7, 62),
        ]
        out.append(geo.prism("lug", [(x + a, z - 45.8 + b) for a, b in u], "y", 336.4, 339.6, c, 0.3, 1))
        for s in (-1, 1):
            out.append(geo.prism("rib", [(339, 40.4), (339, 62), (316, 62)], "x", *sorted((x + s * 5.2, x + s * 7)), c))
    return out
