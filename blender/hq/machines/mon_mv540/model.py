"""Compaq MV540 monitor on its own, for the hall beside the es40. The model is the monitor of the deskpro set, imported, not copied.
Its fixed video cable is left out, the ribbed boot stays. Desk frame: origin at the middle of the foot, front -Y, millimetres.
"""

import commodore as cbm

from machines.deskproen import model as source
from machines.deskproen import live
from machines.deskproen import mv540 as mon
from machines import paint, place
from machines.shared.ibm_live import gather

FOOT = (0, -125, 0)  # moves the middle of the foot to the origin


def art(a):
    return source.art(a)


def build(a, arts):
    m = source.materials(a)
    parts, glass, _end, _way = mon.monitor(m, arts)
    cbm.swatch(parts, arts["swatch"], m["plate"])
    place([*parts, glass], FOOT)
    return {
        "controls": gather({"monitor": parts}, {"lamp_monitor": live.LAMPS["lamp_monitor"]}, {}),
        "groups": {"monitor": parts}, "glass": glass, "ground": paint(m["mon"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)},
        "far": lambda: place(mon.far(m["mon"], True), FOOT),
    }  # fmt: skip
