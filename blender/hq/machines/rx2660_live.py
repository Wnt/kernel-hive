"""What works on the rx2660 set (docs/lab/HQ-LIVE-PARTS.md): lamps of the front, of the disks, of the rear sockets, of monitor and
keyboard, and the drawer of the slim DVD drive. Sources: rx2660.sources.md, "Lamps and parts that open".

The disks stay in: only a technician pulls a carrier. The drive's whole front is the front of its drawer, so one clicks the drawer.
"""

import math

import geo

from machines.h500_live import controls, tag
from machines.rx2660_kit import DISKS, F, block, disc, ink, paint, rect, sheet, turned

GREEN, BLUE, AMBER, RED = "#7dea2c", "#3f8cff", "#ffa01e", "#ff3a22"
ON = {"on": GREEN, "amber": AMBER}
LAMPS = {
    "lamp_power": ON,
    "lamp_health_power": {"on": GREEN, "amber": AMBER, "red": RED},
    "lamp_internal_power": {"on": GREEN, "amber": AMBER, "red": RED},
    "lamp_external_power": {"on": GREEN, "amber": AMBER, "red": RED},
    "lamp_net": GREEN,
    "lamp_uid": BLUE,
    "lamp_uid_rear": BLUE,
    "lamp_cd": {"on": GREEN, "rides": "tray_cd"},
    "lamp_monitor": ON,
    **{f"lamp_{n}": GREEN for n in ("num", "caps", "scroll", "mp_link", "mp_active", "mp_power", "mp_beat")},
    **{f"lamp_hd_{i}": GREEN for i in range(DISKS)},
    **{f"lamp_disk_{i}_fault": AMBER for i in range(DISKS)},
}
PARTS = {"tray_cd": {"name": "DVD drive drawer", "open": {"move": (0, -130, 0), "time": 1.2}}}


def lens(m, arts, name, x, z, y, r, colour="led", n=12, way=-1):
    ob = turned("lens", [(r, y + 2.4 * -way), (r, y), (r * 0.7, y + 0.35 * way)], m["dark"], x, z, n)
    return tag(name, paint(ob, m, arts, colour))


def lamps(m, arts, at, power):
    """Four small lenses, the UID button and the power button with its ring."""
    p = []
    for (x, *_), n in zip(at, ("health_power", "internal_power", "external_power", "net"), strict=True):
        p += lens(m, arts, f"lamp_{n}", x, 11.6, F + 0.5, 1.3)
    x, z = 11.8, 13.4
    p.append(
        turned(
            "uidrim",
            [(3.05, F + 3), (3.05, F + 0.1), (2.5, F - 0.3), (2.2, F + 0.3)],
            m["steel"],
            x,
            z,
            20,
            False,
            False,
        )
    )
    p += lens(m, arts, "lamp_uid", x, z, F + 0.2, 2.2, "led", 18)
    x, z = power
    p.append(
        turned(
            "powrim",
            [(7.1, F + 4), (7.1, F + 0.4), (6.7, F - 0.5), (6.0, F - 0.6), (5.7, F + 0.6)],
            m["bezel"],
            x,
            z,
            32,
            False,
            False,
        )
    )
    ring = turned("powring", [(5.7, F + 1.0), (5.3, F + 0.2), (4.5, F + 0.2)], m["dark"], x, z, 32, False, False)
    p += tag("lamp_power", paint(ring, m, arts, "led"))
    p.append(turned("powkey", [(4.5, F + 2), (4.5, F + 0.1), (4.1, F - 0.2)], m["bezel"], x, z, 28))
    p.append(ink(m, arts, "power", 5.0, (x, F - 0.32, z), (1, 0, 0)))
    return p


def disk_lamps(m, arts, i, x, y):
    a = lens(m, arts, f"lamp_hd_{i}", x - 2.4, 7.2, y + 0.5, 0.95, "led", 10)
    return a + lens(m, arts, f"lamp_disk_{i}_fault", x + 2.4, 7.2, y + 0.5, 0.95, "led", 10)


# --- the DVD drive ----------------------------------------------------------------------------------------

LONG = 128.0  # the drawer behind its front


def drawer(m, arts, hole, y):
    """(what slides out, what stays) of the slim drive in the opening `hole`, its front at depth y."""
    k, x0, x1, z0, z1 = m["black"], hole[0] + 0.5, hole[1] - 0.5, hole[2] + 0.5, hole[3] - 0.5
    lx, ex, lz = -127.6, -112.6, 9.4  # lamp window and eject key, below the middle
    lamp, key, pin = (
        rect(lx - 2.4, lx + 2.4, lz - 0.7, lz + 0.7, 0.3),
        rect(ex - 5.2, ex + 5.2, lz - 1.6, lz + 1.6, 0.5),
        disc(-96.0, lz, 0.6, 8),
    )
    moving = [
        sheet("dvd", rect(x0, x1, z0, z1, 0.6), [lamp, key, pin], y, y + 4, k, back=True),
        block("eject", ex - 4.9, ex + 4.9, y - 0.4, y + 3.8, lz - 1.3, lz + 1.3, k, 0.4),
        block("pinhole", -97.0, -95.0, y + 2.8, y + 3.8, lz - 1, lz + 1, m["dark"]),
        block("fill_seat", lx - 2.3, lx + 2.3, y + 2.6, y + 3.6, lz - 0.65, lz + 0.65, k),
        ink(m, arts, "dvd", 6.2, (-179.0, y - 0.1, 11.4), (1, 0, 0)),
    ]
    mid, cy, top = (x0 + x1) / 2, y + 66.0, z1 - 1.4
    body = block("fill_drawer", x0 + 1.4, x1 - 1.4, y + 3.9, y + LONG, z0 + 1.0, top, k)
    geo.cut(body, [geo.cylinder("s", 60.4, top - 1.9, top + 3, "z", None, (mid, cy), 48)], k)
    slot = [(mid + 9.0 * math.cos(q), cy + 9.0 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))]
    geo.cut(
        body,
        [geo.prism("s", [*slot, (mid + 9.0, cy + 45), (mid - 9.0, cy + 45)], "z", z0 + 2.4, top + 1, None)],
        m["dark"],
    )
    moving += [
        body,
        geo.cylinder("fill_hub", 6.6, z0 + 2.3, top + 0.9, "z", m["steel"], (mid, cy), 24, 0.7),
        block("fill_laser", mid - 7.6, mid + 7.6, cy + 16, cy + 31, z0 + 2.3, z0 + 6.2, m["steel"], 0.4),
        geo.cylinder("fill_eye", 2.4, z0 + 6.0, z0 + 6.8, "z", m["dark"], (mid, cy + 24), 14),
    ]
    well = block("fill_well", x0 - 1.6, x1 + 1.6, y + 1.6, y + LONG + 6, z0 - 1.4, z1 + 1.4, m["dark"])
    geo.cut(well, [block("s", x0 - 0.3, x1 + 0.3, y, y + LONG + 4, z0 - 0.3, z1 + 0.3, None)], m["dark"])
    light = paint(block("lamp", lx - 2.3, lx + 2.3, y + 0.2, y + 2.6, lz - 0.65, lz + 0.65, None), m, arts, "led")
    return tag("tray_cd", *moving), [well, *tag("lamp_cd", light)]


__all__ = ["LAMPS", "PARTS", "controls", "disk_lamps", "drawer", "lamps", "lens", "tag"]
