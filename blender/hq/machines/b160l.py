"""HP Visualize B160L desk set."""

import geo
import hp
import hp_art
import hp_ports as hpp
import ports as pt
from commodore import swatch
from machines import paint, place


AT_MON = (-52, -68, hp.H)


def art(a):
    return hp_art.artwork(a, "B160L")


def on_monitor(ob):
    return place([hp.tilted(ob)], AT_MON)[0]


def spot(x, y, z):
    """Where a point given in the monitor's axes ends up on the desk."""
    ob = on_monitor(geo.box("probe", (1, 1, 1), (x, y, z - 0.5), None, 0))
    c = sum((v.co for v in ob.data.vertices), ob.data.vertices[0].co * 0) / len(ob.data.vertices)
    geo.bpy.data.objects.remove(ob)
    return tuple(c)


def cords(m):
    """Every cord ends in a seated plug: rear plate at y = 346.7, port tray at 329.7, monitor 425."""
    tray = 331.6
    out = [*pt.minidin_plug(m, 25, 35.6, tray), *pt.minidin_plug(m, 25, 50.6, tray)]
    out += [
        geo.tube("kcable", [(120, -155, 14), (128, -140, 8), (206, -116, 3.2), (262, -40, 3.2), (268, 160, 3.2),
                            (240, 372, 3.2), (140, 436, 3.6), (52, 428, 14), (25, 392, 33), (25, 363, 35.6)], 2.7, m["cable"], 8, 5),
        geo.tube("mcable", [(301, -151, 11), (304, -134, 6), (318, -84, 2.4), (300, 0, 2.4), (292, 160, 2.4),
                            (262, 392, 2.4), (130, 462, 3), (50, 446, 22), (25, 398, 47), (25, 363, 50.6)], 2.1, m["cable"], 8, 5),
    ]  # fmt: skip
    # picture: the 35-contact plug at the unit, a D plug at the monitor
    out += pt.dsub_plug(m, 62, 34, 329.7, 40, 14, 40, "cable", 34.8, 7.5)
    out += [on_monitor(o) for o in pt.dsub_plug(m, *hpp.VIDEO, 488.4, 40, 14, 40, "cable", 33.32, 7.5)]
    x, y, z = spot(hpp.VIDEO[0], 542, hpp.VIDEO[1])
    out.append(geo.tube("vcable", [(x, y, z), (x, y + 18, z - 1.4), (x + 3, y + 46, z - 26), (x + 14, y + 52, 160), (x + 34, y + 30, 90),
                                   (60, 440, 46), (62, 402, 34.6), (62, 383, 34)], 3.9, m["cable"], 10, 6))  # fmt: skip
    # mains, both leaving over the back edge of the desk
    out.append(hpp.upright_iec(m, -144.6, 46.3, 333.4))
    out.append(geo.tube("pcable", [(-144.6, 390.6, 46.3), (-144.6, 408, 42), (-142, 440, 12), (-130, 474, 3.8), (-112, 510, 3.8),
                                   (-106, 560, 3.8)], 3.8, m["black"], 8, 5))  # fmt: skip
    out += [on_monitor(pt.iec_plug(m, *hpp.MAINS, 492.6))]
    x, y, z = spot(hpp.MAINS[0], 549, hpp.MAINS[1])
    out.append(geo.tube("pcable", [(x, y, z), (x, y + 17, z - 1.4), (x, y + 46, z - 28), (x + 6, y + 60, 130), (x + 10, y + 56, 24),
                                   (x + 12, y + 68, 3.8), (x + 14, y + 100, 3.8)], 3.8, m["black"], 8, 6))  # fmt: skip
    return out


def build(a, arts):
    m = hp.materials(a)
    at_unit, at_mon = (-40, 120, 0), AT_MON
    at_keys, at_mouse = (-60, -246, 0), (292, -212, 0)
    unit = place(hp.unit(m, arts), at_unit)
    mon, glass = hp.monitor(m, arts)
    place([*mon, glass], at_mon)
    keys = place(hp.keyboard(m, arts), at_keys, 1.2)
    mouse = place(hp.mouse(m, arts), at_mouse, -8)
    cables = cords(m)

    def far():
        return [
            *place(hp.far_unit(m), at_unit),
            *place(hp.far_monitor(m), at_mon),
            *place(hp.far_keyboard(m), at_keys, 1.2),
            *place(hp.far_mouse(m), at_mouse, -8),
        ]

    for g in (unit, mon, keys, mouse, cables):
        swatch(g, arts["swatch"], m["print"])
    return {
        "groups": {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }
