"""The LA120's covers and cabinet made hollow, so that they can come off: cuts in the closed model's own objects, the sheet-metal
box that takes the place of its solid stand-in, and one-sided dark faces behind the vents. Housing frame, millimetres."""

import math

import bits
import geo
import pipeline as pl
from machines import la120_case as case
from machines import la120_layout as lay
from machines import la120_stand as st

OUT = st.OUT
Y0, Y1, Z0 = st.BOX
WAY = (32.4, 45.6)  # slot under the shaft of the line-feed knob: the cover lifts off past it
# and in the wall beside the left side plate, for the bush of the square shaft and the stub of the idler gear: y0, y1, top
SLOTS = ((38.2, 55.8, 155.8), (79.2, 88.8, 118.8))


def shade_material():
    """The dark behind slots, seen from outside only: from inside one looks out through them. The bake leaves it out."""
    m = pl.material("la120_shade", "#050505", 0.95)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    m.use_backface_culling, m.blend_method = True, "BLEND"
    return m


def dark(m, pts):
    """One dark face; its corners run anticlockwise as seen from outside."""
    import bpy

    me = bpy.data.meshes.new("shade")
    me.from_pydata(pts, [], [range(len(pts))])
    me.materials.append(m["shade"])
    ob = bpy.data.objects.new("shade", me)
    bpy.context.collection.objects.link(ob)
    return ob


def box(x0, x1, y0, y1, z0, z1):
    return geo.box("s", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def slots():
    return [box(-233, -222, y0, y1, 50, top) for y0, y1, top in SLOTS]


def cover(m, obs):
    """Lid with its hood: moulded plastic, open from below."""
    c, way = m["case"], WAY
    for o in obs:
        n = o.name.split(".")[0]
        x = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)
        s = 1 if x > 0 else -1
        if n == "lid":
            geo.cut(o, [box(-224, 224, 70, 162, 50, 120)], c)
            for x0, x1 in ((-298, -230.5), (230.5, 268)):  # open below the hood, at the left as far as the knob's block
                geo.cut(o, [box(x0, x1, 14, 178, 50, 120)], c)
            geo.cut(o, [box(-310, -266, *way, 50, 120)], c)
            geo.cut(o, slots(), c)
        elif n == "hood_block":
            lo = [(s * 230.5, 11.5, 80), (s * 269.5, 11.5, 80), (s * 269.5, 180.5, 80), (s * 230.5, 180.5, 80)]
            hi = [
                (s * 228.5, 18.5, 163.5),
                (s * 261.5, 18.5, 163.5),
                (s * 261.5, 171.5, 163.5),
                (s * 228.5, 171.5, 163.5),
            ]
            geo.cut(o, [geo.hull("s", lo if s > 0 else lo[::-1], hi if s > 0 else hi[::-1], None)], c)
            if s < 0:
                geo.cut(o, [box(-280, -224, *way, 80, 146.4)], c)
                geo.cut(o, slots(), c)
        elif n == "hood_knob":
            geo.cut(
                o,
                [
                    geo.hull(
                        "s",
                        [(-299, 6, 80), (-265, 6, 80), (-265, 183, 80), (-299, 183, 80)],
                        [(-295, 12, 146.5), (-263, 12, 146.5), (-263, 173, 146.5), (-295, 173, 146.5)],
                        None,
                    )
                ],
                c,
            )
            geo.cut(o, [box(-310, -255, *way, 80, 146.4)], c)
    for x in (-236, 236):  # its two clips behind the front edge
        obs.append(geo.box("clip", (16, 9, 9), (x, -47, 78), c, 0.8, 1))
    return obs


def housing(m, ob):
    """Opening for the keyboard panel, which stays on the base when the housing is lifted off."""
    hole = case.tilt(geo.loft("s", [geo.xy(case.trapeze(1.0), -4.0), geo.xy(case.trapeze(1.0), 1.0)], None))
    n = len(hole.data.vertices) // 2
    for v in hole.data.vertices[:n]:  # straight down from the panel's edge, as the housing goes straight up
        v.co.y = hole.data.vertices[v.index + n].co.y
        v.co.z -= 70
    geo.cut(ob, [hole], m["case"])
    w, y0, y1, _ = case.LID
    out = [ob]
    for x, y, a, b in (
        (0, y0, 2 * w + 12, 12),
        (0, y1, 2 * w + 12, 12),
        (-w, (y0 + y1) / 2, 12, y1 - y0 - 12),
        (w, (y0 + y1) / 2, 12, y1 - y0 - 12),
    ):
        out.append(geo.box("seal", (a, b, 2.2), (x, y, 83.7), m["gear"], 0))  # dark strip on which the lid lies
    g = 0.65  # and its lip in the gap round the lid, which the closed model shows dark
    xs = [-295, -280, -235, -180, -120, -60, 0, 60, 120, 180, 235, 280, 295]
    edge = [(-295, 85.8), (295, 85.8)] + [(x, case.top(x, y0) - 0.3) for x in reversed(xs)]
    out.append(geo.prism("seal", edge, "y", y0 + 0.2, y0 + 1.1, m["gear"]))
    for x, y, a, b in (
        (0, y1 - g, 2 * w - 18, 0.9),
        (g - w, (y0 + y1) / 2, 0.9, y1 - y0 - 18),
        (w - g, (y0 + y1) / 2, 0.9, y1 - y0 - 18),
    ):
        out.append(geo.box("seal", (a, b, 8.0), (x, y, 85.8), m["gear"], 0))
    return out


def bezel(m, arts):
    """Black skirt under the keyboard panel, by figure 14 of the parts book: it stands on the front edge of the base."""
    k = m["panel"]
    w0, w1 = 284.0, 279.0
    out = [
        geo.box("skirt", (2 * w0 - 4, 1.2, 23), (0, -282.8, 20), k, 0),
        geo.box("skirt", (2 * w1 - 4, 1.4, 73), (0, -137.2, 4), k, 0),
    ]
    for s in (-1, 1):
        wall = [(-282, 20), (-282, 42.5), (-138, 79.5), (-138, 4), (-236, 4), (-240, 20)]
        out.append(geo.prism("skirt", wall, "x", *sorted((s * 276.5, s * 278.9)), k))
        out.append(geo.box("skirt", (9, 40, 2.2), (s * 270, -222, 4), k, 0))
    return out


def tray(m, obs):
    """Base plate: a tray, its floor 12 mm below the rim, that carries the printing works."""
    for o in obs:
        if o.name.split(".")[0] == "pan":
            geo.cut(o, [geo.prism("s", geo.rrect(606, 486, 3, 2, 0, 12.5), "z", lay.FLOOR, 12, None)], m["stand"])
            x, y = lay.GROMMET
            geo.cut(o, [geo.cylinder("s", 20, -60, 30, "z", None, (x, y), 24)], m["stand"])
    return obs


def leg(m, o):
    """The leg's flank is one sheet that also closes the cabinet; inside it is hollow and its vents are open."""
    s = 1 if o.data.vertices[0].co.x > 0 else -1
    geo.cut(o, [box(*sorted((s * 270, s * (OUT - 2.0))), Y0 + 2, 226, Z0 + 2, -35)], m["stand"])
    out = []
    for z0, z1 in ((-248, -203), (-300, -255)):
        q = [
            (s * (OUT - 0.9), 36, z0),
            (s * (OUT - 0.9), 129, z0),
            (s * (OUT - 0.9), 129, z1),
            (s * (OUT - 0.9), 36, z1),
        ]
        out.append(dark(m, q if s > 0 else q[::-1]))
    return out


def cabinet(m, arts):
    """Sheet-metal box between the legs: front, floor and the wall between the logic board and the supply."""
    k = m["stand"]
    out = [
        geo.box("wall_front", (569, 2, -33 - Z0), (0, Y0 + 1, Z0), k, 0),
        geo.box("floor", (569, Y1 - Y0 - 10, 2), (0, (Y0 + Y1) / 2 - 5, Z0), k, 0),
    ]
    wall = geo.box("divider", (1.6, 214, -35.5 - Z0), (lay.DIVIDER, 139.5, Z0 + 2), k, 0)
    _, y, z = lay.FAN
    geo.cut(wall, [geo.cylinder("s", 54, -120, -60, "x", None, (y, z), 32)], k)
    out.append(wall)
    out.append(geo.box("shield", (656, 62, 1.6), (0, -260, 9), m["gear"], 0))  # closes the gap below the keyboard
    for s in (-1, 1):  # flanges beside the door opening, where the screws of the door go
        out.append(
            geo.box("flange", (12, 1.6, 330), (s * 267, 226.4, Z0 + 10), k, 0)
            if s < 0
            else geo.box("flange", (10, 1.6, 330), (s * 279, 227.2, Z0 + 10), k, 0)
        )
    kit = bits.Kit(arts["in_uv"], arts["in_rects"])
    for x, y in lay.SCREWS:  # posts behind the logic board
        kit.at(lay.BOARD_AT[0] - x, Y0 + 2, lay.BOARD_AT[2] - y, 0, 0, -90).tube([(4, 0), (4, 16.2)], "tin", "z", 6)
    x, y = lay.SPEAKER
    kit.at(x, y, lay.FLOOR).tube([(30, 0), (30, 3), (25, 5), (25, 9), (15, 9.4), (15, 17), (13, 18)], "black", "z", 28)
    for i in range(9):
        t = 2 * math.pi * i / 9
        kit.at(x + 21 * math.cos(t), y + 21 * math.sin(t), lay.FLOOR + 9.2).tube([(3.0, 0), (3.0, 0.1)], "tin", "z", 8)
    x, y = lay.GROMMET
    kit.at(x, y, lay.FLOOR - 1).tube([(23, 0), (23, 3), (20, 4), (17, 4), (17, 0.5)], "black", "z", 24)
    for x0, x1, y0, y1, h in (
        (-205, 205, -88, -66, 24),
        (-205, 205, -34, -20, 22),
        (-218, 218, -226, -100, 6),
    ):  # black foam round the carriage's way
        kit.at((x0 + x1) / 2, (y0 + y1) / 2, lay.FLOOR).box(x1 - x0, y1 - y0, h, "foam")
    out.append(kit.make("bits_cabinet", m["inside"]))
    return out


__all__ = ["bezel", "cabinet", "cover", "dark", "housing", "leg", "shade_material", "tray"]
