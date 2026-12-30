"""What works on the Apollo DN3500: its lights, the lever of the floppy drive and the mains switch (docs/lab/HQ-LIVE-PARTS.md)."""

from machines.dn3500.dim import SHEET, SWITCH
from machines.dn3500.front import PIVOT
from machines.shared.ibm_live import gather

GREEN, RED, AMBER = "#46e06a", "#ff4a26", "#ffb52e"
ABOUT = {
    "lamp_pwr": {"on": GREEN},
    **{f"lamp_{n}": {"on": RED} for n in "abcd"},
    "lamp_floppy": {"on": GREEN},
    "lamp_rxlk": {"on": GREEN},
    "lamp_cnct": {"on": AMBER},
    "lever_floppy": {"name": "Floppy lever", "open": {"axis": (0, 1, 0), "deg": 90, "time": 0.5}},
    "button_power": {"name": "Power switch", "press": (0, 0, 0), "tilt": {"press": ((1, 0, 0), 17)}},
}


def controls(groups):
    return gather(groups, ABOUT, {"lever_floppy": PIVOT, "button_power": (SWITCH[0], SHEET + 0.5, SWITCH[1])})
