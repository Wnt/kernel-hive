"""Sun Ultra 20 desk set."""

import geo
import ultra
import ultra_art
from machines import merge, paint, place


def art(a):
    return ultra_art.artwork(a)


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
    vx, vz = ultra.rx(135.3, 521.7)
    cables = [
        geo.tube("kcable", [(-316, -176, 5), (-316, -150, 3.2), (-290, -112, 3.2), (-200, -84, 3.2), (-40, -78, 3.2),
                            (70, -50, 3.2), (112, 60, 3.2), (128, 230, 3.2), (200, back + 40, 3.2),
                            (292 + ux, back + 58, 60), (292 + ux, back + 32, uz), (292 + ux, back + 20, uz)],
                 2.4, m["cable"], 8, 5),
        geo.tube("mcable", [(177, -201, 10), (180, -186, 6), (172, -156, 2.2), (120, -122, 2.2), (20, -112, 2.2),
                            (-70, -92, 2.2), (-102, -100, 6), (-104, -116, 14), (-104, -124, 15)],
                 1.9, m["cable"], 8, 5),
        geo.tube("vcable", [(-4, 50, 134), (-8, 66, 118), (-10, 110, 30), (40, 190, 4.2), (150, back + 10, 4.2),
                            (250, back + 86, 30), (292 + vx, back + 80, 160), (292 + vx, back + 52, vz),
                            (292 + vx, back + 24, vz)], 4.0, m["cable"], 10),
    ]  # fmt: skip
    plug = geo.box("vplug", (15, 34, 33), (292 + vx, back + 10, vz - 16.5), m["cable"], 3, 2)
    cables.append(geo.box("uplug", (8, 28, 15), (292 + ux, back + 6, uz - 7.5), m["cable"], 1.6, 2))
    cables.append(geo.box("uplug", (15, 28, 8), (-150 + ultra.KPORT, -157, 11.5), m["cable"], 1.6, 2))
    cables.append(geo.cylinder("kboot", 3.0, -143, -124, "y", m["cable"], (-150 + ultra.KPORT, 15.3), 10, 0.6))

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

    return {
        "groups": {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": [*cables, plug]},
        "glass": glass,
        "ground": paint(m["silver"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
    }
