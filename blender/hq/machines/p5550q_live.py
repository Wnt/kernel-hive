"""What works on the p5 550Q: the lamps of the operator panel, the disks, the drives, the supplies and the rear ports, the front door and
the drawer of the slim DVD drive behind it (docs/lab/HQ-LIVE-PARTS.md). Sources: p5550q.sources.md, "Lamps and parts that open".

The door hangs on the right. The DVD drive stands on its edge, its whole front is the front of its drawer.
"""

from machines.dim8100_live import tag
from machines.ibm_live import gather
from machines.p5550q_kit import DOOR, FRONT, HALF

GREEN, AMBER = "#35d85a", "#ffa21c"
DOORNAME = "door_front"
BEHIND = {"behind": DOORNAME}
DISKS = 4

ABOUT = {
    "lamp_power": {"on": GREEN, **BEHIND},
    "lamp_attention": {"on": AMBER, **BEHIND},
    "lamp_display_power": {"on": "#c4d41e", **BEHIND},  # off the lit display of the sister machine
    **{f"lamp_hd_{i}": {"on": GREEN, **BEHIND} for i in range(DISKS)},
    **{f"lamp_locate_{i}": {"on": AMBER, **BEHIND} for i in range(DISKS)},
    "lamp_tape": {"on": "#c8e02a", **BEHIND},
    "lamp_tape_fault": {"on": "#ff6a1e", **BEHIND},
    "lamp_dvd": {"on": GREEN, "rides": "tray_dvd"},
    **{f"lamp_supply_ac_{i}": {"on": GREEN} for i in range(2)},
    **{f"lamp_supply_dc_{i}": {"on": GREEN} for i in range(2)},
    **{f"lamp_link_{i}": {"on": GREEN} for i in range(4)},
    **{f"lamp_net_{i}": {"on": GREEN} for i in range(4)},
    **{f"lamp_slot_{i}": {"on": GREEN} for i in range(5)},
    DOORNAME: {"name": "Front door", "open": {"axis": (0, 0, 1), "deg": 112, "time": 1.0}},
    "tray_dvd": {"name": "DVD drawer", "open": {"move": (0, -126, 0), "time": 1.2}, **BEHIND},
}
HINGES = {DOORNAME: (HALF, FRONT + DOOR, 268.0)}


def controls(groups):
    return gather(groups, ABOUT, HINGES)


__all__ = ["controls", "tag"]
