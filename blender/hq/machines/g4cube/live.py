"""What lights on the Power Mac G4 Cube set: the two power marks under their touch switches and the lock lamps of the keyboard.
docs/lab/HQ-LIVE-PARTS.md; sources: sources.md, "Lamps and parts that open". Nothing opens: the drive takes its disc through an open slot.
"""

import math

import geo

from commodore_live import named
from machines.shared.apple_live import lamp, middle


def power_mark(name, mat, x, v, axis, a, b, size=1.0):
    """Ring with a gap at the top and an upright bar, both seen along `axis`; `size` 1 is 6.3 mm high."""
    r0, r1, n = 2.3 * size, 2.9 * size, 24
    arc = [math.radians(122 + 296 * i / n) for i in range(n + 1)]
    ring = [(x + r1 * math.cos(t), v + r1 * math.sin(t)) for t in arc] + [(x + r0 * math.cos(t), v + r0 * math.sin(t)) for t in reversed(arc)]
    bar = geo.rrect(0.6 * size, 3.2 * size, 0.29 * size, 3, x, v + 1.8 * size)
    return [geo.prism(name, q, axis, a, b, mat) for q in (ring, bar)]


def controls(sleeve, screen, caps):
    """The parts are placed already."""
    eject = named(caps, "caps_eject")
    return {
        "lamp_power": lamp("sleeve", named(sleeve, "sleeve_powerlamp"), "#ffffff"),
        "lamp_monitor": lamp("monitor", named(screen, "display_powerlamp"), "#ffffff"),
        "lamp_caps": lamp("caps", named(caps, "k_lampcaps"), "#62f06a"),
        "lamp_num": lamp("caps", named(caps, "k_lampnum"), "#62f06a"),
        "button_eject": {"of": "caps", "parts": eject, "at": middle(eject), "press": (0, 0, -2.6), "name": "Media Eject key"},
    }
