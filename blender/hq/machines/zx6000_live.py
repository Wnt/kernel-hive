"""What works on the zx6000 set (docs/lab/HQ-LIVE-PARTS.md): lamps of the front, of the disks and of the network socket, and the drawer
of the slim DVD drive, which stands on edge. Sources: zx6000.sources.md, "Lamps and parts that open".
"""

import math

import geo

from machines.dl380g9_kit import X, block, disc, ink, paint, rect, sheet
from machines.rx2660_live import controls, lens, tag

GREEN, AMBER, RED = "#8df02c", "#ffa01e", "#ff3a22"
LAMPS = {
    "lamp_power": GREEN,
    "lamp_system_power": {"on": GREEN, "amber": AMBER, "red": RED},
    "lamp_net": GREEN,
    "lamp_link": GREEN,
    "lamp_cd": {"on": GREEN, "rides": "tray_cd"},
    **{f"lamp_diag_{i}": {"on": GREEN, "amber": AMBER, "red": RED} for i in range(1, 5)},
    **{f"lamp_hd_{i}": GREEN for i in range(3)},
    **{f"lamp_disk_{i}_fault": AMBER for i in range(3)},
    **{f"lamp_{n}": GREEN for n in ("num", "caps", "scroll")},
}
PARTS = {"tray_cd": {"name": "DVD drive drawer", "open": {"move": (0, -130, 0), "time": 1.2}}}
LONG = 128.0


def drawer(m, arts, hole, y):
    """(what slides out, what stays) of the slim drive in the opening `hole`; its label side looks to the left."""
    k, x0, x1, z0, z1 = m["black"], hole[0] + 0.7, hole[1] - 0.7, hole[2] + 0.7, hole[3] - 0.7
    lamp, key, pin = (
        rect(-30.2, -28.4, 358.8, 363.2, 0.3),
        rect(-32.0, -27.4, 379.0, 394.0, 0.6),
        disc(-26.4, 411.4, 0.6, 8),
    )
    moving = [
        sheet("dvd", rect(x0, x1, z0, z1, 0.6), [lamp, key, pin], y, y + 4, k, back=True),
        block("eject", -31.7, -27.7, y - 0.4, y + 3.8, 379.3, 393.7, k, 0.4),
        block("pinhole", -27.4, -25.4, y + 2.8, y + 3.8, 410.4, 412.4, m["dark"]),
        block("fill_seat", -30.1, -28.5, y + 2.6, y + 3.6, 358.9, 363.1, k),
        ink(m, arts, "dvd", 6.6, (-29.4, y - 0.1, 336.4), (0, 0, 1), (-1, 0, 0)),
    ]
    mid, cy, top = (z0 + z1) / 2, y + 66.0, x0 + 1.4
    body = block("fill_drawer", top, x1 - 1.0, y + 3.9, y + LONG, z0 + 1.4, z1 - 1.4, k)
    geo.cut(body, [geo.cylinder("s", 60.4, top - 3, top + 1.9, "x", None, (cy, mid), 48)], k)
    slot = [
        (cy + 9.0 * math.cos(q), mid + 9.0 * math.sin(q)) for q in (math.pi / 2 + math.pi * i / 10 for i in range(11))
    ]
    geo.cut(
        body,
        [geo.prism("s", [*slot, (cy + 45, mid - 9.0), (cy + 45, mid + 9.0)], "x", top - 1, x1 - 3.0, None)],
        m["dark"],
    )
    moving += [
        body,
        geo.cylinder("fill_hub", 6.6, top - 0.9, x1 - 2.9, "x", m["steel"], (cy, mid), 24, 0.7),
        block("fill_laser", x1 - 6.8, x1 - 2.9, cy + 16, cy + 31, mid - 7.6, mid + 7.6, m["steel"], 0.4),
        geo.cylinder("fill_eye", 2.4, x1 - 7.4, x1 - 6.6, "x", m["dark"], (cy + 24, mid), 14),
    ]
    well = block("fill_well", x0 - 1.8, x1 + 1.8, y + 1.0, y + LONG + 6, z0 - 1.6, z1 + 1.6, m["dark"])
    geo.cut(well, [block("s", x0 - 0.4, x1 + 0.4, y - 3, y + LONG + 4, z0 - 0.4, z1 + 0.4, None)], m["dark"])
    light = paint(block("lamp", -30.1, -28.5, y + 0.2, y + 2.6, 358.9, 363.1, None), m, arts, "led")
    return tag("tray_cd", *moving), [well, *tag("lamp_cd", light)]


__all__ = ["LAMPS", "PARTS", "X", "controls", "drawer", "lens", "tag"]
