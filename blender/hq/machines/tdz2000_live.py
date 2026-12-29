"""What works on the TDZ 2000 (docs/lab/HQ-LIVE-PARTS.md): two lamps and a door on the front, and what the door hides: the tray and the eject
button of the CD-ROM drive, the diskette drive's button, and Standby. Sources: tdz2000.sources.md, "Lamps and parts that open"."""

from machines import tdz2000_door as door
from machines.ibm_live import gather
from machines.tdz2000_dim import AT

GREEN = "#6fe04a"
BEHIND = {"behind": "door_front"}
ABOUT = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": GREEN} | BEHIND,
    "lamp_fd0": {"on": GREEN} | BEHIND,
    "door_front": {"name": "Front door", "open": {"move": door.AWAY, "axis": (1, 0, 0), "deg": -90, "time": 1.4}},
    "tray_cd": {"name": "CD tray", "open": {"move": (0, -124, 0), "time": 1.4}} | BEHIND,
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd"} | BEHIND,
    "button_fd0": {"press": (0, 2.0, 0)} | BEHIND,
    "button_power": {"press": (0, 1.5, -0.5)} | BEHIND,
}


def controls(groups):
    hinge = tuple(p + q for p, q in zip(door.HINGE, AT, strict=True))
    return gather(groups, ABOUT, {"door_front": hinge})
