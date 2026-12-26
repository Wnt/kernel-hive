"""What works on the IBM PS/2 Model 80 (docs/lab/HQ-LIVE-PARTS.md): the lamps of power, fixed disk and both diskette
drives, the blue eject buttons, the red power switch and the carrying handle. Sources: ps2m80.sources.md, "Lamps and
parts that open".
"""

from machines import ps2m80_front as front
from machines.ibm_live import gather
from machines.ps2m80_case import HINGE, THICK
from machines.ps2m80_layout import D, H

GREEN = "#5fe33c"
AMBER = "#ffb21a"

ABOUT = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": AMBER},
    "lamp_fd0": {"on": GREEN},
    "lamp_fd1": {"on": GREEN},
    "button_fd0": {"press": (0, 3.0, 0)},
    "button_fd1": {"press": (0, 3.0, 0)},
    "lever_power": {"name": "Power switch", "open": {"axis": (1, 0, 0), "deg": front.SWING, "time": 0.15}},
    "lever_handle": {"name": "Carrying handle", "open": {"axis": (0, 1, 0), "deg": -90, "time": 0.6}},
}


def controls(groups, at):
    """`at` is where the machine frame stands on the desk frame."""
    pins = {"lever_power": front.PIVOT, "lever_handle": (HINGE, D / 2, H - THICK / 2)}
    return gather(groups, ABOUT, {n: tuple(a + b for a, b in zip(p, at, strict=True)) for n, p in pins.items()})
