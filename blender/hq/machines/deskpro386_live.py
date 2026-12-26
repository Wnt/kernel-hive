"""What works on the Deskpro 386s/20 set: its lamps, the diskette flap and the eject key (docs/lab/HQ-LIVE-PARTS.md).
Sources: deskpro386.sources.md, "Lamps and parts that open". The flap is drawn in the frame of deskpro386_unit.diskette.
"""

import geo

from machines.dim8100_live import tag
from machines.ibm_live import gather
from machines.xpst_live import slot

LIT = "#b6f01e"  # lamps of the unit and of the display, both lit in a photo
GREEN = "#7be03a"

LAMPS = {
    "lamp_power": {"on": LIT},
    "lamp_monitor": {"on": LIT},
    "lamp_hd": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
    "button_fd0": {"press": (0, 1.6, 0)},
}
AXIS = (5.2, 21.4)  # y, z of the line the flap turns about
CAVITY = (26.4, 118.6, 11.0, 22.8)  # behind the slot: x0, x1, z0, z1
DEEP = 34.0


def controls(groups, fd_at):
    """`fd_at` is where the lower left corner of the diskette drive's face stands on the desk."""
    return gather(groups, LAMPS | PARTS, {"flap_fd0": (fd_at[0], fd_at[1] + AXIS[0], fd_at[2] + AXIS[1])})


def block(x0, x1, y0, y1, z0, z1):
    return geo.box("s", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def flap(m, front, moving):
    """Opens the drive's `front` behind its slot, all the way through, with a dark box after it; `moving` is the flap."""
    x0, x1, z0, z1 = CAVITY
    geo.cut(front, [block(x0, x1, 5.6, 20, z0, z1)], m["void"])
    return tag("flap_fd0", *moving) + slot(m, x0, x1, z0, z1, 13.6, DEEP)


def room(ob, x, y, z):
    """Takes the place of that box out of a stand-in; x, y, z: where the drive's front stands."""
    x0, x1, z0, z1 = CAVITY
    geo.cut(ob, [block(x + x0 - 1, x + x1 + 1, y + 13, y + DEEP - 0.5, z + z0 - 1, z + z1 + 1)])


__all__ = ["controls", "flap", "room", "tag"]
