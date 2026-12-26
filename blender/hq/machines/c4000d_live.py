"""The lamps of the Corsair 4000D build (docs/lab/HQ-LIVE-PARTS.md): the sign on the power button, the monitor's lamp and the
three channel lights of the cordless keyboard, which has no lock lamps. Nothing opens: the case has no drive bay to the
outside. Sources: c4000d.sources.md, "Lamps"."""

import math

import geo
from machines.h500_live import WHITE, controls, tag

LAMPS = {
    "lamp_power": "#dffcff",
    "lamp_monitor": WHITE,
    **{f"lamp_channel_{i}": WHITE for i in range(3)},
}


def power_sign(x, y, z, mat):
    """The sign on the button, 6 mm across, lit from behind: an open ring of stroke 0.72 and a bar of 0.8."""
    r, t, y, n = 2.65, 0.36, y - 0.3, 16
    turn = [math.radians(125 + 290 * i / n) for i in range(n + 1)]
    out = []
    for a, b in zip(turn, turn[1:], strict=False):
        pts = [((r + s) * math.cos(q), (r + s) * math.sin(q)) for q, s in ((a, t), (b, t), (b, -t), (a, -t))]
        out.append(geo.face("sign", [(x + u, y + v, z) for u, v in pts], (0, 0, 1), mat))
    bar = ((-0.4, 0.6), (0.4, 0.6), (0.4, 3.6), (-0.4, 3.6))
    out.append(geo.face("sign", [(x + u, y + v, z) for u, v in bar], (0, 0, 1), mat))
    return tag("lamp_power", *out)


__all__ = ["LAMPS", "controls", "power_sign", "tag"]
