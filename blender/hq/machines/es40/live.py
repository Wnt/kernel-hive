"""What works on the AlphaServer ES40: the lamps and the display of the control panel, the lamps of the drives and of the three power
supplies, the upper front door before the front plate and the system disks, the small door that hangs on it, the tray of the CD-ROM
drive behind that, and the lower front door before the second shelf of disks (docs/lab/HQ-LIVE-PARTS.md). Sources: sources.md, "Lamps and parts that open".

The small door is the everyday way to the controls and the drives, so they need only that one open. It rides on the upper door.
"""

import geo

from machines.dim8100.live import tag
from machines.shared.ibm_live import gather
from machines.presario5000.live import drive_tray

GREEN = "#6fdc2e"
AMBER = "#ffa31a"
SMALL = "door_small"
UPPER = "door_upper"

ABOUT = {
    "lamp_power": {"on": GREEN},
    "lamp_halt": {"on": AMBER},
    "lamp_display_power": {"on": "#46c814"},  # off the lit display in a photo
    "lamp_cd": {"on": GREEN},
    "lamp_fd0": {"on": AMBER},
    **{f"lamp_supply_{i}": {"on": GREEN} for i in range(3)},
    "lamp_mains": {"on": GREEN},
    **{f"lamp_shelf_{i}": {"on": GREEN} for i in range(4)},
    **{f"lamp_fault_{i}": {"on": AMBER} for i in range(4)},
    UPPER: {"name": "Upper front door", "open": {"axis": (0, 0, 1), "deg": -110, "time": 1.0}},
    SMALL: {"name": "Small front door", "rides": UPPER, "open": {"axis": (0, 0, 1), "deg": 98, "time": 0.7}},
    "door_lower": {"name": "Lower front door", "open": {"axis": (0, 0, 1), "deg": -110, "time": 1.0}},
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -122, 0), "time": 1.6}, "behind": SMALL},
    "button_cd": {"press": (0, 0.8, 0), "works": "tray_cd", "behind": SMALL},
    "button_fd0": {"press": (0, 1.2, 0), "behind": SMALL},
}
HINGES = {UPPER: (-254.2, -0.3, 580), SMALL: (212.6, -54.0, 660), "door_lower": (-254.2, -0.3, 200)}


def controls(groups, at):
    """`at` is where the cabinet stands."""
    return gather(groups, ABOUT, {n: tuple(a + b for a, b in zip(p, at, strict=True)) for n, p in HINGES.items()})


def cd_tray(m, x, z, front, back, solids):
    """Cuts the drive's mouth through `solids` and puts the tray there. x its middle, z its lower edge, `front` the back of the
    tray's own front, `back` the rear of the bezel: (what moves with that front, what stays)."""
    for ob in solids:
        geo.cut(ob, [geo.box("c", (132.0, 60, 20.2), (x, front + 28, z), None, 0)], m["void"])
    moving, still = drive_tray(m | {"tray": m["black"], "well": m["void"], "wheel": m["lampoff"]}, front, z, back)
    # the closed underside, so that the laser's slot does not show the front of the drive below
    moving.append(geo.box("fill_tray", (121, 138, 0.8), (0, front + 74, z + 1.0), m["black"], 0))
    for ob in [*moving, *still]:
        geo.move(ob, (x, 0, 0))
    return moving, still


__all__ = ["cd_tray", "controls", "tag"]
