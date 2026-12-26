"""What works on the Sun Ultra 80 set: its lamps (docs/lab/HQ-LIVE-PARTS.md). Sources: ultra80.sources.md, "Lamps and parts that
open". Nothing opens: the machine of Sun's own photo, which is modelled, has blank covers in all three bays.

The Blade 1000 uses the lamp in the power button and the lamps of the desk (display and keyboard) as well.
"""

import math

import geo

from machines import ultra80_desk as desk
from machines.dim8100_live import tag
from machines.ibm_live import gather
from machines.v120_live import key_lamps

GREEN, AMBER = "#7be04c", "#ffa31a"
DESK = {
    "lamp_monitor": {"on": GREEN, "amber": AMBER},
    "lamp_source_0": {"on": GREEN},
    "lamp_source_1": {"on": GREEN},
    **{f"lamp_{n}": {"on": GREEN} for n in ("num", "caps", "scroll", "compose")},
}
ABOUT = {"lamp_power": {"on": GREEN}, **DESK}


def controls(groups):
    return gather(groups, ABOUT, {})


def button_lamp(m, x, z, y, r=1.3):
    """The end of the light guide in the middle of the power button, its face at y."""
    pts = [(x + r * math.cos(2 * math.pi * i / 16), z + r * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    return tag("lamp_power", geo.face("lamp_dot", geo.xz(pts, y), (0, -1, 0), m["dark"]))


def monitor_lamps(m, parts):
    """Tags the power lamp among the display's parts and adds the two that show the chosen input, in the display's own frame."""
    lamp = [ob for ob in parts if ob.name.startswith("mlamp")]
    tag("lamp_monitor", *lamp)
    out = []
    for i, x in enumerate(desk.INPUTS):
        ob = geo.cylinder("mdot", 1.0, desk.F0 + 3.7, desk.F0 + 4.6, "y", m["dark"], (x, 66.5), 12)
        out += tag(f"lamp_source_{i}", ob)
    return out


__all__ = ["DESK", "button_lamp", "controls", "gather", "key_lamps", "monitor_lamps", "tag"]
