"""What works on the Apollo DN10000: the display and key of its control panel, the flap, the lever and light of the floppy drive
(docs/lab/HQ-LIVE-PARTS.md)."""

from machines.dn10000.dim import FLAP, FRONT
from machines.dn10000.drive import PIVOT
from machines.shared.ibm_live import gather

GREEN = "#5cf08a"
BEHIND = "flap_floppy"
ABOUT = {
    "lamp_display": {"on": GREEN},
    "lamp_floppy": {"on": "#46e06a", "behind": BEHIND},
    "button_front": {"press": (0, 1.3, -0.8)},
    BEHIND: {"name": "Floppy flap", "open": {"axis": (1, 0, 0), "deg": 96, "time": 0.8}},
    "lever_floppy": {"name": "Floppy lever", "behind": BEHIND, "open": {"axis": (0, 1, 0), "deg": -90, "time": 0.5}},
}


def controls(groups):
    return gather(groups, ABOUT, {BEHIND: (0.0, FRONT + 8.0, FLAP[2] + 1.5), "lever_floppy": PIVOT})
