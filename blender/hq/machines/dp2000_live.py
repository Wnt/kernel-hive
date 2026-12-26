"""What works on the Compaq Deskpro 2000 set: its lamps, the flap in the diskette slot and the flap over the buttons of the
151FS display (docs/lab/HQ-LIVE-PARTS.md). Sources: dp2000.sources.md, "Lamps and parts that open".

The drawing code marks the objects of a control with `tag`; `controls` gathers them when everything stands in its place.
"""

import commodore as cbm
import geo

from machines.dim8100_live import tag
from machines.presario5000_live import controls
from machines.xpst_live import slot

GREEN = "#7ae80a"  # both lamps, lit in photos

LAMPS = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
    "flap_monitor": {"name": "Flap over the monitor's buttons", "open": {"axis": (1, 0, 0), "deg": 146, "time": 0.6}},
    "button_fd0": {"press": (0, 1.4, 0)},
}


def works(groups, hinges):
    """The kit's "controls"; `hinges` {name: point on the desk}."""
    return controls(groups, hinges, LAMPS | PARTS)


def monitor_flap(m, arts, x, y, z):
    """The flap shut: 15.3 mm high, flush with the bar. x its middle, y its face, z its lower edge; hinged there. On its
    back are the white strip with the signs of the buttons, a lip along its free edge and an ear at either end."""
    k = m["mon"]
    out = [geo.box("flap151", (110.6, 1.8, 15.3), (x, y + 0.9, z), k, 0.4, 2)]
    out.append(geo.box("flaplip", (110.0, 1.0, 1.3), (x, y + 2.0, z + 13.8), k, 0))
    out += [geo.box("flapear", (1.6, 1.0, 3.2), (x + s * 54.2, y + 1.9, z + 2.4), k, 0) for s in (-1, 1)]
    # seen from behind and turned up it reads the right way round: its right is the desk's right, its up points down
    out.append(cbm.plate(m, arts, "flap", 106, 11.4, (x, y + 1.87, z + 8.1), (1, 0, 0), (0, 0, -1)))
    return tag("flap_monitor", *out)


__all__ = ["LAMPS", "PARTS", "monitor_flap", "slot", "tag", "works"]
