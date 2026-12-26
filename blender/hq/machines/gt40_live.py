"""Lamps of the GT40 (docs/lab/HQ-LIVE-PARTS.md): the 16 ADDRESS/DATA lights and RUN behind the console's smoked front, and
the red lamp of the display. Nothing opens by hand. Sources: gt40.sources.md, "Lamps"."""

import math

import geo

from machines.ibm_live import gather, tag

RED = "#ff1414"
BITS = [f"lamp_data_{i}" for i in range(16)]  # by bit: 0 is the window at the right
LAMPS = {name: {"on": RED} for name in ("lamp_run", "lamp_monitor", *BITS)}
R = 2.3  # of the spot of light


def controls(display, console):
    return gather({"display": display, "system": console}, LAMPS, {})


def spot(name, x, y, z, tilt, mat):
    """Disc on the front, in the colour of what is round it: with the lamp out there is only smoked plastic to see."""
    right, up = (geo.Vector(v) for v in tilt)
    ring = [2 * math.pi * i / 16 for i in range(16)]
    pts = [geo.Vector((x, y, z)) + right * (R * math.cos(a)) + up * (R * math.sin(a)) for a in ring]
    back = [p + geo.Vector((0, 0.06, 0)) for p in pts]
    return tag(name, geo.loft("spot", [back, pts], mat, cap0=False))
