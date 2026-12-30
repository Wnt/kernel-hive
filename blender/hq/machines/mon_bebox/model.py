"""Gateway 2000 Vivitron 1572 display (made by Sony) on its own, for the hall beside the bebox. The model is the display of the gateway
set, imported, not copied. Its captive video cable comes with the bebox (bebox/desk.py). Desk frame: origin at the middle of the foot, front -Y, millimetres.
"""

import commodore as cbm

from machines.gateway import monitor as mon
from machines.gateway import model as source
from machines.gateway import live
from machines import paint, place
from machines.shared.ibm_live import gather

FOOT = (0, -151, 0)  # moves the middle of the foot to the origin


def art(a):
    return source.art(a)


def build(a, arts):
    m = source.materials(a)
    parts, glass = mon.monitor(m, arts)
    cbm.swatch(parts, arts["swatch"], m["plate"])
    place([*parts, glass], FOOT)
    works = {n: d for n, d in (live.LAMPS | live.PARTS).items() if n.endswith(("_monitor", "_saving"))}
    return {
        "controls": gather({"monitor": parts}, works, {"flap_monitor": (FOOT[0], FOOT[1] + mon.HINGE[0], mon.HINGE[1])}),
        "groups": {"monitor": parts}, "glass": glass, "ground": paint(m["mon"]), "noao": (), "ao_size": {"monitor": (2048, 2048)},
        "far": lambda: place(mon.far(m["mon"]), FOOT),
    }  # fmt: skip
