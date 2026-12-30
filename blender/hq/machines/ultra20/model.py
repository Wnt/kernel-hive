"""Sun Ultra 20 desk set."""

import geo
from machines.ultra20 import desk as ultra
from machines.ultra20 import art as ultra_art
from machines.ultra20 import open as ultra_open
from machines.ultra20 import ports
from machines import merge, paint, place
from machines.ultra20 import live as ultra20_live


def art(a):
    return ultra_art.artwork(a)


def open_art(a):
    return ultra_open.ultra20_open_art(a)


def open_kit(a, arts):
    return ultra_open.ultra20_open(a, arts)


def build(a, arts):
    m = ultra.materials(a)
    at_unit, at_mon, at_keys, at_mouse = (292, 40, 0), (-128, 10, 0), (-150, -240, 0), (172, -256, 0)
    unit = place(ultra.unit(m, arts), at_unit)
    mon, glass = ultra.monitor(m, arts)
    place([*mon, glass], at_mon)
    keys = place(ultra.keyboard(m, arts), at_keys)
    mouse = place(ultra.mouse(m, arts), at_mouse, -6)
    back = 40 + ultra.B
    ux, uz = ultra.rx(131, 681.7)  # the lower pair of rear USB sockets
    vx, vz = ultra.rx(187.2, 743.2)  # the card's first DVI socket: with a card fitted, the monitor goes there
    cables = [
        geo.tube("kcable", [(-316, -176, 5), (-316, -150, 3.2), (-290, -112, 3.2), (-200, -84, 3.2), (-40, -78, 3.2),
                            (70, -50, 3.2), (112, 60, 3.2), (128, 230, 3.2), (196, back + 62, 3.2), (270 + ux, back + 98, 10),
                            (292 + ux, back + 100, 60), (292 + ux, back + 84, uz - 26), (292 + ux, back + 58, uz - 2),
                            (292 + ux, back + 38, uz)], 2.4, m["cable"], 8, 5),
        geo.tube("mcable", [(177, -201, 10), (180, -186, 6), (172, -156, 2.2), (120, -122, 2.2), (20, -112, 2.2),
                            (-62, -84, 2.2), (-98, -72, 7), (-104, -88, 14.6), (-104, -117, 15.3)],
                 1.9, m["cable"], 7, 5),
        geo.tube("vcable", [(-4, 50, 134), (-8, 66, 118), (-10, 110, 30), (40, 190, 4.2), (150, back + 10, 4.2),
                            (250, back + 86, 30), (292 + vx, back + 104, 104), (292 + vx, back + 78, vz),
                            (292 + vx, back + 52, vz)], 4.0, m["cable"], 10, 7),
    ]  # fmt: skip
    for ob in ports.usb_plug(m, arts, 2.4):
        cables.append(geo.move(geo.move(ob, rot=(0, 90, 0)), (292 + ux, back - 7, uz)))
    cables += place(ports.dvi_plug(m), (292 + vx, back - 6.8, vz))
    for ob in ports.usb_plug(m, arts, 1.9):
        cables.append(geo.move(ob, (-150 + ultra.KPORT, -162.4, 15.3)))

    merge(unit, [(m["door"], m["black"]), (m["neck"], m["galv"])])
    merge(mon, [(m["tube"], m["dark"]), (m["neck"], m["shell"]), (m["silver"], m["steel"])])
    merge(keys, [(m["steel"], m["kcase"])])
    merge(mouse, [(m["black"], m["dark"]), (m["cable"], m["mlight"])])

    def far():
        return [
            *place(ultra.far_unit(m), at_unit),
            *place(ultra.far_monitor(m), at_mon),
            *place(ultra.far_keyboard(m), at_keys),
            *place(ultra.far_mouse(m), at_mouse, -6),
        ]

    groups = {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": cables}
    return {
        "groups": groups,
        "controls": ultra20_live.gather(groups, ultra20_live.LAMPS | ultra20_live.PARTS),
        "glass": glass,
        "ground": paint(m["silver"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
    }
