"""What works on the Silicon Graphics Onyx rack (docs/lab/HQ-LIVE-PARTS.md): the two front doors and the rear door, and behind the lower one the
system controller, which stands in the rack and swings out on the same hinge line, with its two lamps; and the four lamps of the
power supplies. Sources: sources.md, "Lamps and parts that open".

The drawing code marks the objects of a control with `tag`. Heights and x as in the desk frame, y the depth from the doors.
"""

import math

import geo

from machines.shared.ibm_live import gather, tag
from machines.onyx.shape import label, pan, screws, slab

GREEN, AMBER = "#5dff62", "#ffb02e"
HINGE = (-342.0, 144.5)  # x and depth of the line both doors turn on
REAR_HINGE = (343.0, 1182.0)
UPPER, LOWER, REAR, CONTROLLER = "door_upper", "door_lower", "door_rear", "door_controller"

SUPPLIES = [f"lamp_{kind}_{n}_normal" for n in (1, 2) for kind in ("ac", "dc")]  # from the left
PARTS = {
    UPPER: {"name": "Upper front door", "open": {"axis": (0, 0, 1), "deg": -110, "time": 1.0}},
    LOWER: {"name": "Lower front door", "open": {"axis": (0, 0, 1), "deg": -110, "time": 1.0}},
    REAR: {"name": "Rear door", "open": {"axis": (0, 0, 1), "deg": -110, "time": 1.2}},
    CONTROLLER: {"name": "System controller", "open": {"axis": (0, 0, 1), "deg": -110, "time": 0.9}, "behind": LOWER},
    "lamp_power": {"on": GREEN, "rides": CONTROLLER},
    "lamp_fault": {"on": AMBER, "rides": CONTROLLER},
    **{name: {"on": AMBER if "_ac_" in name else GREEN} for name in SUPPLIES},
}

FACE = 51.2  # depth of the controller's black front; the door's window ends at 50
GLASS = (-200, -58, 815, 893)
KEY = (88.0, 849.0)
SIGNS = (-24.0, 122.0, 838.0, 902.0)  # field of the white signs


def controller(m, arts):
    """The box with its black front: display, two lamps, four keys and the key switch, as SGI's figures 2-3 and 2-14 show them."""
    y, p = FACE, m["plastic"]
    out = [pan("system_controller", -298, 300, 803, 924, 136, 82, m["chromate"], sign=1, t=1.2, r=1.5, corner=1.5)]
    out.append(slab("system_controller", -296, 298, y, 54.6, 805, 922, p, 0.5, 1))
    a, b, c, d = GLASS
    out.append(geo.face("band_display", [(a, y - 0.3, c), (b, y - 0.3, c), (b, y - 0.3, d), (a, y - 0.3, d)], (0, -1, 0), m["lcd"]))
    x0, x1, z0, z1 = SIGNS
    out.append(label(m, arts, "controller", x1 - x0, (x0 + x1) / 2, y - 0.12, (z0 + z1) / 2))
    for x in (-12, 6, 24, 42):
        out.append(slab("controller_key", x - 6.5, x + 6.5, y - 1.6, y, 825.5, 838, m["grey"], 0.5, 1))
    x, z = KEY
    ring = [[(x + r * math.cos(2 * math.pi * i / 24), y - q, z + r * math.sin(2 * math.pi * i / 24)) for i in range(24)] for r, q in ((17, 0), (16.4, 2.4), (13, 2.8), (12.4, 1.4), (9.5, 1.4), (9, 4.0))]
    out += [geo.loft("key_switch", ring, m["steel"], False, True), slab("key_slot", x - 1.1, x + 1.1, y - 4.15, y - 3.9, z - 5, z + 5, p)]
    out += screws(m, [(x, z) for x in (-49, 168) for z in (813, 897)], y, 2.6, 1.0, n=8)
    for z in (815, 903):  # straps to the hinge line, and the ear that rests on the rack
        out.append(geo.prism("controller_strap", [(-297, 131), (-334, 139), (-334, 142), (-297, 134)], "z", z, z + 12, m["grey"]))
    out.append(slab("controller_strap", 299, 317, 134, 136, 830, 898, m["grey"]))
    tag(CONTROLLER, *out)
    for name, x in (("lamp_fault", 3.0), ("lamp_power", 28.0)):
        out += tag(name, geo.cylinder("controller_led", 2.2, y - 1.0, y + 0.5, "y", m["edge"], (x, 878), 12))
    return out


def controls(at, doors, system):
    hinge = (at[0] + HINGE[0], at[1] + HINGE[1])
    rear = (at[0] + REAR_HINGE[0], at[1] + REAR_HINGE[1], 880.0)
    return gather({"doors": doors, "system": system}, PARTS, {UPPER: (*hinge, 1260.0), LOWER: (*hinge, 480.0), CONTROLLER: (*hinge, 863.0), REAR: rear})
