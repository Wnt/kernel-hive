"""Display of the IBM PS/2 Model 80, a unit of its own so that another display can take its place: IBM 8513, built by the
functions of the ValuePoint set, with its lead to the bottom socket of the tower. The mains cord is left out.

Frame: that of the tower, as in set_ps2m80.py (origin on the floor under the tower's middle, front -Y, millimetres).
"""

import commodore as cbm
import geo

from machines import paint, place
from machines import ps2m80_rear as rear
from machines import table_ps2m80 as table
from machines import valuepoint as vp
from machines import valuepoint_8513 as mon
from machines import valuepoint_art as print_art
from machines import valuepoint_live as live
from machines.deskproen_kit import cord
from machines.ibm_live import gather
from machines.set_ps2m80 import plugged, seat, socket, table_top

MON_AT = (10.0, -62.0)  # on the table, from its middle


def art(a):
    return print_art.artwork(a)


def lead(m, at):
    """From the back of the display over the rear edge of the table to the tower."""
    h, edge = at.z + table.H, at.y + table.D / 2
    base = geo.Vector((at.x, at.y, h))
    parts, e = plugged(*vp.vga_plug(m), vp.port("vga", 0.0), socket(rear.PORT_X, rear.VGA), True)
    q = [geo.Vector(mon.exit_point(d)) + base + geo.Vector((*MON_AT, 0)) for d in (-2, 4, 14)]
    x = q[2].x
    return parts + [cord("video", [*q, (x - 3, edge - 4, h + 17), (x - 8, edge + 15, h - 6), (x - 16, edge + 22, h - 50), (x - 60, edge + 22, h - 190), (x - 190, edge + 34, h - 400), (x - 360, edge + 44, h - 512),
                                   (e.x + 70, e.y + 96, e.z - 40), (e.x + 12, e.y + 56, e.z - 18), (e.x, e.y + 16, e.z - 1), (e.x, e.y - 3, e.z)], 4.4, m["vcable"], 11, (2, 4, 7, 5, 6, 6, 7, 7, 7, 6, 5, 3))]  # fmt: skip


def build(a, arts):
    m = vp.materials(a)
    at = seat()
    mon_at = geo.Vector((at.x + MON_AT[0], at.y + MON_AT[1], at.z + table.H))
    parts, glass = mon.monitor(m, arts)
    cable = lead(m, at)
    for group in (parts, cable):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*parts, glass], mon_at)
    table_top(m, at)
    return {
        "groups": {"monitor": parts, "cables": cable}, "glass": glass,
        "controls": gather({"monitor": parts}, {"lamp_monitor": {"on": live.GREEN}}, {}),
        "ground": paint(m["pearl"]), "far": lambda: place(mon.far(m["pearl"]), mon_at), "noao": (), "far_size": 2048,
        "ao_size": {"monitor": (2048, 2048), "cables": (1024, 512)},
    }  # fmt: skip
