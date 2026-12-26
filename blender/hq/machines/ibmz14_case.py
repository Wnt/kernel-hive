"""The two frames of the IBM z14 without their covers: uprights, side covers, top, floor, casters, and the dark behind the drawers."""

import geo

from machines import ibmz14_layout as lay
from machines.ibmz14_shape import slab, wall

LEFT, RIGHT, HEAD, FOOT = 27, 721, 1988, 100  # the opening


def frame(name, m):
    """One frame: a ring at the front and at the rear, the walls between them, and dark sheets behind the drawers."""
    out, w = [], lay.W
    c, k = m["char"], m["zx_black"]
    for d0, d1 in ((0, 42), (lay.DEEP - 42, lay.DEEP)):
        out += [slab("upright", name, 0, LEFT, d0, d1, 70, lay.H - 2, c, 2), slab("upright", name, RIGHT, w, d0, d1, 70, lay.H - 2, c, 2),
                slab("lintel", name, LEFT, RIGHT, d0, d1, HEAD, lay.H - 2, c, 1.5), slab("sill", name, LEFT, RIGHT, d0, d1, 70, FOOT, c, 1.5)]  # fmt: skip
    for x in (3, w - 6):  # the bright strips on the uprights
        out.append(slab("trim", name, x, x + 3, -0.6, 1, 80, lay.H - 12, m["zx_trim"]))
    a, b = 42, lay.DEEP - 42
    inner = [
        ([(LEFT - 12, -a, FOOT - 12), (LEFT - 12, -b, FOOT - 12), (LEFT - 12, -b, HEAD), (LEFT - 12, -a, HEAD)], (1, 0, 0)), ([(RIGHT + 12, -a, FOOT - 12), (RIGHT + 12, -b, FOOT - 12), (RIGHT + 12, -b, HEAD), (RIGHT + 12, -a, HEAD)], (-1, 0, 0)),
        ([(LEFT - 12, -a, HEAD), (RIGHT + 12, -a, HEAD), (RIGHT + 12, -b, HEAD), (LEFT - 12, -b, HEAD)], (0, 0, -1)), ([(LEFT - 12, -a, FOOT - 12), (RIGHT + 12, -a, FOOT - 12), (RIGHT + 12, -b, FOOT - 12), (LEFT - 12, -b, FOOT - 12)], (0, 0, 1)),
    ]  # fmt: skip
    out.append(wall("inner_wall", name, inner, k))
    out += [
        slab("fill_back", name, LEFT, RIGHT, 190, 196, FOOT, HEAD, m["zx_void"]),
        slab("fill_back", name, LEFT, RIGHT, lay.DEEP - 196, lay.DEEP - 190, FOOT, HEAD, m["zx_void"]),
    ]
    for d in (110, lay.DEEP - 110):  # casters
        for x in (81, 667):
            out += [
                geo.cylinder("caster", 32, x - 22, x + 22, "x", m["zx_black2"], (0, 0), 16),
                slab("caster_fork", name, x - 28, x + 28, d - 20, d + 20, 56, 70, k, 1),
            ]
            geo.move(out[-2], (lay.FRAMES[name], lay.Y0 + d, 32))
    for d in (58, lay.DEEP - 62):  # skirt before the casters
        out.append(slab("skirt", name, 24, 716, d, d + 3, 22, 70, k))
    return out


def shell(m):
    """Side covers in four sheets each, the roof, and the strip between the frames."""
    out, c = [], m["char"]
    half = lay.GAP / 2 + lay.W
    y0, y1 = lay.Y0 + 1, lay.Y1 - 1
    seams = [y0 + (y1 - y0) * i / 4 for i in range(5)]
    for s in (-1, 1):
        for a, b in zip(seams, seams[1:]):
            out.append(
                geo.box(
                    "side_cover",
                    (lay.SIDE, b - a - 3, lay.H - 32),
                    (s * (half + lay.SIDE / 2), (a + b) / 2, 28),
                    c,
                    1.5,
                    2,
                )
            )
        out.append(
            geo.box("side_seam", (6, y1 - y0 - 8, lay.H - 60), (s * (half + 5), (y0 + y1) / 2, 44), m["zx_void"], 0)
        )
    out.append(geo.box("gap", (lay.GAP + 1, lay.DEEP - 24, lay.H - 90), (0, (y0 + y1) / 2, 74), m["zx_black"], 0))
    for q in (y0 + 8, y1 - 8):
        out.append(geo.box("trim_gap", (4, 3, lay.H - 96), (0, q, 80), m["zx_trim"], 0))
    for x0 in lay.FRAMES.values():
        mid = x0 + lay.W / 2
        out.append(geo.box("roof", (lay.W - 3, lay.DEEP - 4, 6), (mid, (y0 + y1) / 2, lay.H - 6), c, 1.5, 2))
        for dx, dy in ((-250, 470), (250, -470)):  # closed openings for cables at opposite corners
            out += [
                geo.cylinder("roof_hole", 46, lay.H, lay.H + 1.6, "z", m["zx_black2"], (mid + dx, dy), 28, 0.6),
                geo.cylinder("roof_plug", 38, lay.H + 1.5, lay.H + 2.4, "z", c, (mid + dx, dy), 24),
            ]
        for dy in (-300, 150):
            out.append(geo.box("roof_plate", (560, 330, 2), (mid, dy, lay.H), c, 0.8, 1))
            for ax in (-262, 262):
                for ay in (-150, 150):
                    out.append(
                        geo.cylinder(
                            "roof_screw", 5, lay.H + 1.8, lay.H + 4, "z", m["zx_steel2"], (mid + ax, dy + ay), 8
                        )
                    )
    out.append(geo.box("bridge", (lay.GAP + 2, lay.DEEP - 30, 5), (0, (y0 + y1) / 2, lay.H - 7), m["zx_black"], 0))
    return out


def side_marks(m):
    """The large eight-bar mark of the side covers, on end: IBM's own picture of the machine shows it; its place is an estimate."""
    from machines.ibmz14_pic import ibm_bars

    out = []
    x = lay.GAP / 2 + lay.W + lay.SIDE + 0.5
    h, mid = 250.0, (lay.Y0 + lay.Y1) / 2 + 318
    for s in (-1, 1):
        bm = geo.bmesh.new()
        for piece in ibm_bars():
            f = bm.faces.new([bm.verts.new((s * x, mid + s * (h / 2 - v * h) * -1, 690 + u * h)) for u, v in piece])
            f.normal_update()
            if f.normal.x * s < 0:
                f.normal_flip()
        me = geo.bpy.data.meshes.new("mark_side")
        bm.to_mesh(me)
        bm.free()
        ob = geo.bpy.data.objects.new("mark_side", me)
        geo.bpy.context.collection.objects.link(ob)
        me.materials.append(m["zx_logo"])
        out.append(ob)
    return out
