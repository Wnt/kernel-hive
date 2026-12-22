"""HP Visualize B160L desk set."""

import geo
import hp
import hp_art
from machines import paint, place


def art(a):
    return hp_art.artwork(a, "B160L")


def build(a, arts):
    m = hp.materials(a)
    at_unit, at_mon = (-40, 120, 0), (-52, -68, hp.H)
    at_keys, at_mouse = (-60, -246, 0), (292, -212, 0)
    unit = place(hp.unit(m, arts), at_unit)
    mon, glass = hp.monitor(m, arts)
    place([*mon, glass], at_mon)
    keys = place(hp.keyboard(m, arts), at_keys, 1.2)
    mouse = place(hp.mouse(m, arts), at_mouse, -8)
    cables = [
        geo.tube("kcable", [(120, -155, 14), (128, -140, 8), (206, -116, 3.2), (262, -40, 3.2), (268, 160, 3.2),
                            (240, 372, 3.2), (120, 420, 5), (30, 392, 24), (19.6, 350, 43)], 2.9, m["cable"]),
        geo.tube("mcable", [(301, -151, 11), (304, -134, 6), (318, -84, 2.4), (300, 0, 2.4), (292, 160, 2.4),
                            (262, 392, 2.4), (120, 440, 5), (30, 410, 40), (19.6, 350, 55)], 2.0, m["cable"]),
    ]  # fmt: skip

    def far():
        return [
            *place(hp.far_unit(m), at_unit),
            *place(hp.far_monitor(m), at_mon),
            *place(hp.far_keyboard(m), at_keys, 1.2),
            *place(hp.far_mouse(m), at_mouse, -8),
        ]

    return {
        "groups": {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }
