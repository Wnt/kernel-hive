"""What works on the Xerox 6085: the green power lamp in the switch module (docs/lab/HQ-LIVE-PARTS.md). Nothing on the
processor, the display or the keyboard opens by hand. Sources: xdr6085.sources.md, "Lamps"."""

import geo

from machines.ibm_live import gather, tag

LAMPS = {"lamp_power": {"on": "#c6f23c"}}


def controls(system):
    return gather({"system": system}, LAMPS, {})


def lens(m, x, z):
    """Fills a stretch of a groove, as dark as the groove: a machine that is off shows nothing but the groove."""
    return tag("lamp_power", geo.box("powerlight", (7.0, 2.3, 1.56), (x, 1.2, z - 0.78), m["lens"], 0.2, 1))
