"""Home-built PC in a white NZXT H500 case, 2018, with a monitor, keyboard and mouse of its years. Sources: h500.sources.md."""

import sys

import geo
import pipeline as pl
import ultra_ports as up
from machines import h500_art
from machines import h500_case as case
from machines import h500_closed as closed
from machines import h500_desk as desk
from machines import h500_desk_art
from machines import h500_inside as inside
from machines import h500_live as live
from machines import h500_rear as rear
from machines import h500_tray as tray
from machines import paint, place

# the tower stands on the left, so that its glass side faces the room and not the monitor
AT, MON, KEYS, MOUSE = (-290, 50, 0), (150, 40, 0), (115, -235, 0), (392, -250, 0)


def art(a):
    return h500_art.artwork(a, h500_desk_art.extra(a))


def build(a, arts):
    m = desk.materials(a, case.materials(a))
    glass, right = case.glass_door(m, arts), case.right_door(m, arts)
    # see-through prints are drawn in this order, so what lies deeper comes first
    unit = [
        *inside.chassis(m, arts),
        *inside.fill(m, arts),
        *case.feet(m, arts),
        *case.underside(m, arts),
        *rear.wall(m, arts),
        *case.skin(m, arts),
        *tray.rail(m, arts),
    ]
    for parts in (unit, glass, right):
        place(parts, AT)
    if not {"--case", "--open"} & set(sys.argv):
        left = set(closed.close([*unit, *glass, *right], AT))
        unit, glass, right = ([o for o in parts if o in left] for parts in (unit, glass, right))
        unit += place(closed.backs(m, arts), AT)

    mon, screen = desk.monitor(m, arts)
    place([*mon, screen], MON)
    keys, mouse = place(desk.keyboard(m, arts), KEYS), place(desk.mouse(m, arts), MOUSE, -4)

    def at(p):
        return tuple(p[i] + AT[i] for i in range(3))

    def far():
        drop_glass([*case.far_backs(m, arts), *rear.far_backs(m, arts)])
        return [
            *place([*case.far(m), *rear.far(m)], AT),
            *place(desk.far_monitor(m), MON),
            *place(desk.far_keyboard(m), KEYS),
            *place(desk.far_mouse(m), MOUSE, -4),
        ]

    groups = {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": leads(m, arts)}
    return {
        "groups": groups,
        "controls": live.controls(groups, live.LAMPS),
        "glass": screen,
        "panels": {
            "panel_glass": {
                "of": "system",
                "parts": glass,
                "pivot": at((-105, 214, 122)),
                "axis": (0, 1, 0),
                "deg": -14,
                "move": (-210, 0, -30),
                "order": 1,
            },
            "panel_right": {
                "of": "system",
                "parts": right,
                "pivot": at((105, 0, 25)),
                "move": (30, 440, 0),
                "order": 1,
            },
        },
        "bays": {n: (at(p), at(q)) for n, (p, q) in inside.BAYS.items()},
        "ground": paint(m["white"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (1024, 1024)},
        "far_size": 2048,
    }


def usb_at(m, arts, x, z, y):
    """A USB plug standing on its end in a rear socket, trident towards the glass side."""
    return [geo.move(geo.move(ob, rot=(0, 90, 0)), (x, y, z)) for ob in up.usb_plug(m, arts, 1.9)]


def leads(m, arts):
    y = AT[1] + 214.0
    out = []
    ends = []
    for i in (3, 4):  # keyboard and mouse go to the lower pair of USB sockets
        u, v = h500_art.USB2[i]
        x, z = rear.R(28.75 + u, 24.5 + v)
        ends.append((x + AT[0], z))
        out += usb_at(m, arts, *ends[-1], y - 12.5)
    (x0, z0), (x1, z1) = ends
    kx, ky, kz = (p + q for p, q in zip(desk.KCORD, KEYS, strict=True))
    out.append(
        geo.tube(
            "kcable",
            [
                (kx, ky - 3, kz),
                (kx, ky + 9, kz - 0.6),
                (kx - 1, ky + 24, 6.4),
                (kx - 7, ky + 44, 2.4),
                (kx - 24, ky + 68, 2.0),
                (110, -64, 2.0),
                (30, -34, 2.0),
                (-130, 40, 2.2),
                (-150, 200, 2.2),
                (-185, y + 62, 2.2),
                (x0 + 6, y + 92, 20),
                (x0, y + 106, 120),
                (x0, y + 104, z0 - 80),
                (x0, y + 88, z0 - 14),
                (x0, y + 34, z0),
            ],
            1.9,
            m["cable"],
            7,
            7,
        )
    )
    out.append(
        geo.tube(
            "mcable",
            [
                (MOUSE[0] + 4, MOUSE[1] + 60, 12),
                (MOUSE[0] + 6, MOUSE[1] + 78, 6),
                (MOUSE[0] - 6, -130, 1.9),
                (330, -20, 1.9),
                (250, 170, 1.9),
                (110, 262, 1.9),
                (-80, y + 32, 1.9),
                (x1 + 60, y + 82, 4),
                (x1 + 12, y + 98, 40),
                (x1, y + 100, 130),
                (x1, y + 96, z1 - 70),
                (x1, y + 76, z1 - 10),
                (x1, y + 34, z1),
            ],
            1.9,
            m["cable"],
            7,
            7,
        )
    )
    dx, dz = rear.R(*inside.DP_OUT)
    dx += AT[0]
    out += [geo.move(o, (dx, y - 3.4, dz)) for o in desk.dp_plug(m)]
    mx, my = MON[0] + desk.CN, MON[1] + 31
    out += [geo.move(geo.move(o, rot=(-90, 0, 0)), (mx, my, desk.LIFT + 61.5)) for o in desk.dp_plug(m)]
    out.append(
        geo.tube(
            "vcable",
            [
                (mx, my, 134),
                (mx, my + 3, 108),
                (mx - 2, my + 26, 62),
                (mx - 12, my + 80, 16),
                (mx - 50, 205, 3.2),
                (mx - 130, 262, 3.2),
                (dx + 70, y + 78, 3.2),
                (dx + 14, y + 98, 34),
                (dx, y + 104, 120),
                (dx, y + 98, dz - 40),
                (dx, y + 72, dz - 4),
                (dx, y + 46, dz),
            ],
            3.1,
            m["cable"],
            9,
            6,
        )
    )
    return out


def drop_glass(backs):
    """The far bake makes see-through paint solid: take the pane off first, so the picture shows what is behind it. Adds the
    `backs` of the grilles, which only that bake needs."""
    ob = geo.bpy.data.objects["system"]
    i = next(
        i
        for i, q in enumerate(ob.data.materials)
        if q.name.split(".")[-1] == "glass" or q.name.split(".")[0] == "glass"
    )
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == i], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    geo.bpy.context.view_layer.update()
    for b in place(backs, AT):
        pl.order_layers(b)
        b.matrix_world = (
            ob.matrix_world.copy()
        )  # hung under the scaled root at this point, its mesh still in millimetres
        geo.join([ob, b], "system")


from machines.h500_open import open_art, open_kit  # noqa: E402, F401
