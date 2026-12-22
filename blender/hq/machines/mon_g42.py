"""IBM G42 display on its own, for the hall beside the rs6000. The model is the display of the pc300pl set, imported, not copied.
Its two captive cords are left out. Desk frame: origin at the middle of the foot, front -Y, millimetres.
"""

import commodore as cbm

from machines import pc300pl_monitor as mon
from machines import pc300pl as source
from machines import paint, place

FOOT = (0, -150, 0)  # moves the middle of the foot to the origin


def art(a):
    return source.art(a)


def build(a, arts):
    m = source.materials(a)
    parts, glass = mon.monitor(m, arts)
    cbm.swatch(parts, arts["swatch"], m["plate"])
    place([*parts, glass], FOOT)
    return {
        "groups": {"monitor": parts}, "glass": glass, "ground": paint(m["mon"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)},
        "far": lambda: place(mon.far(m["mon"]), FOOT),
    }  # fmt: skip
