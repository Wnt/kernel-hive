"""What works on the HP Compaq dc5800 set: its lamps, the tray of the DVD writer and its eject button
(docs/lab/HQ-LIVE-PARTS.md). Sources: dc5800.sources.md, "Lamps and parts that open".

The front has no door: rails, cap and grille are fixed, and the bezel comes off only when the case is opened.
The card reader has open slots without flaps.
"""

import geo

from machines.ibm_live import gather, tag
from machines.presario5000_live import drive_tray

GREEN = "#6fdc2e"  # the power lamp of a running machine
AMBER = "#ffa31a"

LAMPS = {
    "lamp_power": {"on": GREEN, "red": "#ff2a18"},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": GREEN},
    "lamp_card": {"on": GREEN},
    "lamp_link": {"on": GREEN},
    "lamp_net": {"on": AMBER},
    "lamp_monitor": {"on": GREEN, "amber": AMBER},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "DVD tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd"},
}
MOUTH = (0.75, 131.8, 342.6, 362.6)  # opening in the writer's front: middle, width, lower and upper edge
ROOF = 361.4  # the box behind it stays under the edge of the opening in the sheet-metal wall


def controls(groups):
    return gather(groups, LAMPS | PARTS, {})


def dvd(m, body, moving, door_back, back):
    """Opens the writer's front `body`, which ends at depth `back`, and puts the tray behind its door; `moving` is the door
    with its print."""
    x, w, z0, z1 = MOUTH
    geo.cut(body, [geo.prism("c", geo.rrect(w, z1 - z0, 1.0, 2, x, (z0 + z1) / 2), "y", 0, 40, None)], m["void"])
    goes, stays = drive_tray(m, door_back, z0, back)
    for ob in stays:
        if ob.name.startswith("fill_well"):
            for v in ob.data.vertices:
                if v.co.z > z1:
                    v.co.z -= z0 + 22.15 - ROOF
    # the closed underside, so that the laser's slot does not show the front of the drive below
    goes.append(geo.box("fill_tray", (121, 138, 0.8), (0, door_back + 74, z0 + 1.0), m["tray"], 0))
    for ob in (*goes, *stays):
        geo.move(ob, (x, 0, 0))
    return tag("tray_cd", *moving, *goes) + stays


def clear(fills):
    """Takes the room of the tray's box out of the dark stand-ins behind the front."""
    for ob in fills:
        if not ob.name.startswith("fill_front"):
            geo.cut(ob, [geo.box("c", (139.0, 170, 24.0), (MOUTH[0], 97, 340.0), None, 0)])
    return fills


__all__ = ["clear", "controls", "dvd", "tag"]
