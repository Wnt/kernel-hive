"""What works on the Compaq Deskpro EN SFF set: its lamps, the tray of the CD-RW drive and the flap in the diskette slot
(docs/lab/HQ-LIVE-PARTS.md). Sources: deskproen.sources.md, "Lamps and parts that open".

The drawing code marks the objects of a control with `tag`; `controls` gathers them when everything stands in its place.
"""

import geo

from machines.dim8100_live import tag
from machines.presario5000_live import controls, drive_tray
from machines.xpst_live import slot

GREEN = "#8cef0c"  # the MV540's lamp, lit in a photo

LAMPS = {
    "lamp_power": {"on": GREEN, "red": "#ff3b22"},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "CD-RW tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd"},
    "button_fd0": {"press": (0, 2.0, 0)},
}
FLAP = (81.5, 19.5, 38.0)  # hinge line of the diskette flap, in the unit's frame


def works(groups, unit):
    """The kit's "controls"; `unit` is the place of the system unit on the desk."""
    return controls(groups, {"flap_fd0": tuple(a + b for a, b in zip(FLAP, unit, strict=True))}, LAMPS | PARTS)


def flap(m, bump):
    """The flap between the roof of the niche and the lower lip, its upper edge risen like the roof; `bump` as in the case."""
    y, z = FLAP[1], FLAP[2]
    xs = [105, 99, 94, 88.5, 83, 77.5, 72, 67, 61]
    line = [
        (35.4, 31.6),
        (127.6, 31.6),
        (127.6, z - 0.7),
        (126.2, z + 0.75),
        *((x, z + 0.75 + 1.55 * bump(x)) for x in xs),
        (36.8, z + 0.75),
        (35.4, z - 0.7),
    ]
    ob = geo.prism("fill_fdflap", line, "y", y - 0.5, y + 0.5, m["flap"])
    return tag("flap_fd0", ob)


def behind_flap(m):
    """Dark box for the diskette behind the niche."""
    return slot(m, 35.2, 127.8, 28.5, 40.9, 25.5, 84.0)


def cd_tray(m, x, y, z, back):
    """Tray and well behind the CD-RW drive's door: x its middle, y its back, z the lower edge of its opening."""
    moving, still = drive_tray(m, y, z, back)
    for ob in [*moving, *still]:
        geo.move(ob, (x, 0, 0))
    return tag("tray_cd", *moving) + still


__all__ = ["LAMPS", "PARTS", "behind_flap", "cd_tray", "flap", "tag", "works"]
