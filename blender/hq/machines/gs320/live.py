"""What works on the AlphaServer GS320 (docs/lab/HQ-LIVE-PARTS.md): three front doors, three rear doors, and on the operator control
panel the lamps Secure, Power and Halt and the light of the display. Sources: sources.md.

The middle door stops at a right angle, as in Compaq's film: further out it would stand in the way of the power cabinet's door."""

from machines.gs320.shape import CABS
from machines.shared.ibm_live import gather, tag

GREEN, AMBER, CYAN = "#6fdc2e", "#ffa31a", "#39d6c4"
UP = (0, 0, 1)
NAMES = {"two": "system cabinet 2", "one": "system cabinet 1", "power": "power cabinet"}
TURN = {"two": -112, "one": 90, "power": 106}
PARTS = {
    **{
        f"door_{c}": {"name": f"Front door of {n}", "open": {"axis": UP, "deg": TURN[c], "time": 1.2}}
        for c, n in NAMES.items()
    },
    **{
        f"door_rear_{c}": {
            "name": f"Rear door of {n}",
            "open": {"axis": UP, "deg": 105 if c == "two" else -105, "time": 1.2},
        }
        for c, n in NAMES.items()
    },
    "lamp_power": {"on": GREEN, "rides": "door_power"},
    "lamp_secure": {"on": GREEN, "rides": "door_power"},
    "lamp_halt": {"on": AMBER, "rides": "door_power"},
    "lamp_display_power": {"on": CYAN, "rides": "door_power"},
}
HINGES = {}
for c, (a, b) in CABS.items():
    HINGES[f"door_{c}"] = (a + 13 if c == "two" else b - 13, -462.0, 900.0)
    HINGES[f"door_rear_{c}"] = (a + 13 if c == "two" else b - 13, 462.0, 900.0)


def controls(groups):
    return gather(groups, PARTS, HINGES)


__all__ = ["controls", "tag"]
