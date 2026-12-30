"""What works on the Onyx2 rack (docs/lab/HQ-LIVE-PARTS.md): the curved front door, the small doors in front of the two controllers, and
the lamps: DC power on both module controllers, the node board's heartbeat, the network. Sources: sources.md."""

from machines.shared.ibm_live import gather, tag

GREEN, AMBER = "#5dff62", "#ffb02e"
PARTS = {
    "door_front": {"name": "Front door", "open": {"axis": (0, 0, 1), "deg": 118, "time": 1.2}},
    "door_graphics": {"name": "Controller door of the graphics module", "open": {"axis": (0, 0, 1), "deg": -105, "time": 0.8}},
    "door_drives": {"name": "Drive door of the compute module", "open": {"axis": (0, 0, 1), "deg": -105, "time": 0.8}},
    "lamp_power": {"on": GREEN},
    "lamp_power_2": {"on": GREEN},
    "lamp_node": {"on": AMBER},
    "lamp_net": {"on": GREEN},
}


def controls(at, doors, system):
    def p(x, y, z):
        return (at[0] + x, at[1] + y, z)

    return gather({"doors": doors, "system": system}, PARTS, {"door_front": p(362, 104, 900), "door_graphics": p(-165, 64, 1670), "door_drives": p(-288, 86, 680)})


__all__ = ["controls", "tag"]
