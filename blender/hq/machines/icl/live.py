"""What works on the ICL TeamServer Hi: the door, which slides down over the lower front, and behind it the tray of the CD-ROM drive,
the diskette flap, the buttons and the lamps of the three drives (docs/lab/HQ-LIVE-PARTS.md). obServer knows no lamp on the cabinet
itself, so there is none. Sources: sources.md, "Lamps and parts that open"."""

from machines.icl import layout as lay
from machines.shared.ibm_live import gather

GREEN, AMBER = "#6fdc4a", "#ffa31a"
DOOR = "door_front"
ABOUT = {
    "lamp_cd": {"on": GREEN},
    "lamp_tape": {"on": GREEN},
    "lamp_fd0": {"on": AMBER},
    DOOR: {"name": "Front door", "open": {"move": (0, 0, lay.DROP), "time": 1.2}},
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -122, 0), "time": 1.6}, "behind": DOOR},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}, "behind": DOOR},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd", "behind": DOOR},
    "button_tape": {"press": (0, 1.0, 0), "behind": DOOR},
    "button_fd0": {"press": (0, 2.0, 0), "behind": DOOR},
    "button_service": {"press": (0, 1.0, 0), "behind": DOOR},
    "button_reset": {"press": (0, 1.0, 0), "behind": DOOR},
}
HINGE = (lay.BX, lay.RY + 1.5, lay.BAYS[2] + 26.5)


def controls(groups):
    return gather(groups, ABOUT, {"flap_fd0": tuple(a + b for a, b in zip(HINGE, lay.AT, strict=True))})
