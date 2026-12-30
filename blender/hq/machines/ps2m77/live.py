"""What works on the PS/2 Model 77 set: its lamps, the flap of the 2.88 MB diskette drive and its eject button
(docs/lab/HQ-LIVE-PARTS.md). Sources: sources.md, "Lamps and parts that open".

The flap is the dark plate that stands right behind the slot and its notch; the diskette pushes it inwards.
"""

import geo

from machines.shared.ibm_live import gather, lock_lamps, tag

GREEN = "#5fe33c"  # off the lamps of the running set in the photo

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
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.25}},
    "button_fd0": {"press": (0, 2.0, 0)},
}
ROOM = (176.5, 272.5, 18.2, 33.0)  # behind the slot, on the front as in ps2m77_unit.at: left, right, top, bottom
FLAP = (177.2, 271.8, 19.0, 32.4)
HINGE, BACK = 5.7, 30.6  # depth of the hinge, depth where the room ends


def controls(groups, unit, at):
    """`unit` is where the unit stands on the desk, `at` turns a place on its front into x and z."""
    x, z = at((FLAP[0] + FLAP[1]) / 2, FLAP[2] + 0.4)
    return gather(groups, LAMPS | PARTS, {"flap_fd0": (unit[0] + x, unit[1] + HINGE, unit[2] + z)})


def block(at, r, y0, y1, name="s", mat=None, grow=0.0):
    (x0, z1), (x1, z0) = at(r[0] - grow, r[2] - grow), at(r[1] + grow, r[3] + grow)
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0)


def flap(at, m):
    return tag("flap_fd0", block(at, FLAP, HINGE - 0.4, HINGE + 0.4, "fdflap", m["dark"]))


def room(at, m, y):
    """The dark way in behind the drive front, whose back is at y: a sleeve closed at its end."""
    ob = block(at, ROOM, y - 0.2, BACK, "fill_slot", m["void"], 0.6)
    geo.cut(ob, [block(at, ROOM, y - 5, BACK - 0.6)], m["void"])
    return [ob]


__all__ = ["block", "controls", "flap", "lock_lamps", "room", "tag"]
