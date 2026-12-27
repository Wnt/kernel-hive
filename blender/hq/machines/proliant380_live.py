"""What works on the ProLiant DL380 set: the lamps that Compaq's guide names and the drawer of the slim CD-ROM drive
(docs/lab/HQ-LIVE-PARTS.md). Sources: proliant380.sources.md, "Lamps and parts that open".

The hot-plug drives stay in: pulling one out is a technician's work. The whole front of the slim CD-ROM drive, with its button and
its lamp, is the front of its drawer. Frame of the server as in proliant380_front.
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines.dim8100_live import tag
from machines.ibm_live import gather

GREEN, AMBER = "#6fe02e", "#ffa31a"
DRIVES = 4
ABOUT = {
    "lamp_power": {"on": GREEN, "amber": AMBER},
    "lamp_hd": {"on": GREEN},
    "lamp_link": {"on": GREEN},
    "lamp_net": {"on": GREEN},
    **{f"lamp_disk_{i}_power": {"on": GREEN} for i in range(DRIVES)},
    **{f"lamp_hd_{i}": {"on": GREEN} for i in range(DRIVES)},
    **{f"lamp_fault_{i}": {"on": AMBER} for i in range(DRIVES)},
    "lamp_cd": {"on": GREEN, "rides": "tray_cd"},
    "lamp_fd0": {"on": GREEN},
    "lamp_supply": {"on": GREEN},
    "lamp_nic_link": {"on": GREEN},
    "lamp_nic_active": {"on": GREEN},
    **{f"lamp_{n}": {"on": GREEN} for n in ("num", "caps", "scroll")},
    "tray_cd": {"name": "CD-ROM drawer", "open": {"move": (0, -128, 0), "time": 1.2}},
    "button_fd0": {"press": (0, 1.6, 0)},
}

BEZEL = (-55.0, 71.3, 110.2, 120.7)
Y = 0.6
MID, TOP, LONG = 8.0, 118.2, 130.0


def controls(groups):
    return gather(groups, ABOUT, {})


def drawer(m, arts):
    """(what slides out, what stays) of the slim CD-ROM drive."""
    k = m["opal"]
    x0, x1, z0, z1 = BEZEL
    eject, lens = kit.rect(-7.8, 6.4, 113.1, 117.7, 0.6), kit.rect(11.4, 15.0, 114.5, 116.3)
    moving = [
        kit.sheet("cdfront", kit.rect(*BEZEL), [eject, lens, kit.disc(34.2, 112.7, 0.95, 8)], Y, Y + 4, k, back=True),
        kit.block("eject", -7.5, 6.1, Y - 0.5, Y + 3.8, 113.4, 117.4, k, 0.5),
        kit.block("pinhole", 33.0, 35.4, Y + 3, Y + 3.8, 111.6, 113.8, m["dark"]),
    ]
    cy = Y + 65.0
    body = kit.block("fill_drawer", x0 + 1.6, x1 - 1.6, Y + 3.9, Y + LONG, 111.0, TOP, m["black"])
    geo.cut(body, [geo.cylinder("s", 60.4, TOP - 1.8, TOP + 3, "z", None, (MID, cy), 48)], m["black"])
    slot = [(MID + 9 * math.cos(q), cy + 9 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))]
    slot += [(MID + 9, cy + 46), (MID - 9, cy + 46)]
    geo.cut(body, [geo.prism("s", slot, "z", 112.0, TOP + 1, None)], m["dark"])
    moving += [
        body,
        geo.cylinder("fill_hub", 6.6, 111.9, TOP + 0.9, "z", m["steel"], (MID, cy), 24, 0.7),
        kit.block("fill_laser", MID - 7, MID + 7, cy + 16, cy + 31, 111.9, 115.6, m["steel"], 0.4),
        geo.cylinder("fill_eye", 2.4, 115.4, 116.2, "z", m["dark"], (MID, cy + 24), 14),
        kit.block("lampseat", 11.5, 14.9, Y + 2.4, Y + 3.9, 114.6, 116.2, m["dark"]),
    ]
    well = kit.block("fill_well", x0 - 1.8, x1 + 1.8, 6.2, LONG + 8, 108.6, 122.4, m["dark"])
    geo.cut(well, [kit.block("s", x0 - 0.2, x1 + 0.2, 2, LONG + 6, 110.0, 120.9, None)], m["dark"])
    lamp = kit.paint(kit.block("lamp", 11.5, 14.9, Y + 0.3, Y + 2.5, 114.6, 116.2, m["print"]), m, arts, "cdlamp")
    return tag("tray_cd", *moving), [well, *tag("lamp_cd", lamp)]


__all__ = ["controls", "drawer", "tag"]
