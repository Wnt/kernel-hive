"""What works on the Symbolics XL1200: its lights, and the buttons that go in (docs/lab/HQ-LIVE-PARTS.md). Names and meanings from the XL
User's Guide; the lit colours of the network lights are an ESTIMATE, the guide does not give them."""

from machines.shared.ibm_live import gather

RED, GREEN, YELLOW = "#ff3326", "#46e06a", "#ffc832"
ABOUT = {
    "lamp_power": {"on": GREEN},
    "lamp_mains": {"on": RED},
    "lamp_fault": {"on": RED},
    "lamp_run": {"on": GREEN},
    "lamp_u1": {"on": YELLOW},
    "lamp_u0": {"on": YELLOW},
    **{f"lamp_{n}": {"on": GREEN} for n in ("12v", "rcv", "cd", "xmt", "scsi")},
    "button_reset": {"name": "Reset switch", "press": (0, 2.2, 0)},
    "button_power": {"name": "Power switch", "press": (0, 0.9, 0)},
    "button_eject": {"name": "Eject button", "press": (0, 1.4, 0)},
    "button_board": {"name": "Reset button of the main board", "press": (0, -1.6, 0)},
}


def controls(groups):
    return gather(groups, ABOUT, {})
