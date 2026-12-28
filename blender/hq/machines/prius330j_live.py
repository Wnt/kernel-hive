"""What works on the FLORA Prius 330J set: the lamps, the drawer of the slim CD-ROM drive, the flap in the diskette slot
(docs/lab/HQ-LIVE-PARTS.md). Sources: prius330j.sources.md, "Lamps and parts that open".

The unit stands on its side, so the drawer comes out upright and its disc faces left. The front of the drawer carries the
eject button and the lamp. Frame of the unit as in prius330j_case.
"""

import math

import geo

from machines.dim8100_live import tag
from machines.presario5000_live import controls as gather

GREEN, AMBER = "#7ff03a", "#ffa31a"
ABOUT = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_standby": {"on": AMBER},
    "lamp_cd": {"on": GREEN, "rides": "tray_cd"},
    "lamp_fd0": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
    "tray_cd": {"name": "CD-ROM drawer", "open": {"move": (0, -126, 0), "time": 1.2}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (0, 0, -1), "deg": 82, "time": 0.25}},
    "button_cd": {"press": (0, 0.9, 0), "works": "tray_cd", "rides": "tray_cd"},
    "button_fd0": {"press": (0, 0.8, 0)},
    "button_power": {"press": (0, 1.6, 0)},
}
HINGE = (-28.95, 1.7)  # x, y of the upright hinge of the flap


def controls(groups, unit):
    x, y, z = unit
    return gather(groups, {"flap_fd0": (x + HINGE[0], y + HINGE[1], z + 65.0)}, ABOUT)


def b(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def cd_drawer(m, arts, hole):
    """Front, carrier and disc bed of the drive, and the dark well they run in."""
    k = m["shell"]
    x0, x1, z0, z1 = hole
    face = b("cdface", x0 + 0.8, x1 - 0.8, -0.4, 3.6, z0 + 0.8, z1 - 0.8, k, 0.5)
    mid = -26.4
    geo.cut(face, [b("c", mid - 3.0, mid + 3.0, -2, 5, 221.6, 234.4, None)], m["dark"])
    geo.cut(face, [b("c", mid - 1.2, mid + 1.2, -2, 5, 211.0, 214.0, None)], m["dark"])
    geo.cut(face, [geo.cylinder("c", 0.8, -2, 5, "y", None, (mid, 243.0), 10)], m["dark"])
    button = b("cdbutton", mid - 2.7, mid + 2.7, -0.75, 2.3, 221.9, 234.1, k, 0.4)
    lamp = b("cdlamp", mid - 1.1, mid + 1.1, -0.1, 2.6, 211.1, 213.9, m["lamp"])
    seat = b("cdseat", mid - 3.4, mid + 3.4, 3.4, 4.2, 210, 245, m["dark"])
    # carrier: the disc lies on its left side, the spindle in the middle of the drawer
    lo, hi, cy, cz, deep = -33.4, -23.0, 68.0, (z0 + z1) / 2, 131.0
    body = b("fill_carrier", lo, hi, 3.5, deep, z0 + 1.6, z1 - 1.6, m["tray"])
    geo.cut(body, [geo.cylinder("c", 60.4, lo - 3, lo + 1.9, "x", None, (cy, cz), 44)], m["tray"])
    turn = [math.pi * i / 8 for i in range(9)]
    slot = [(cy - 10 * math.sin(a), cz + 10 * math.cos(a)) for a in turn] + [(cy + 46, cz - 10), (cy + 46, cz + 10)]
    geo.cut(body, [geo.prism("c", slot, "x", lo - 1, lo + 6, None)], m["dark"])
    hub = geo.cylinder("fill_hub", 7.0, lo - 0.6, lo + 6.5, "x", m["steel"], (cy, cz), 24, 0.6)
    laser = b("fill_laser", lo + 2.2, lo + 6.5, cy + 18, cy + 33, cz - 7, cz + 7, m["steel"], 0.4)
    eye = geo.cylinder("fill_eye", 2.4, lo + 1.8, lo + 2.4, "x", m["dark"], (cy + 26, cz), 12)
    well = b("fill_well", x0 - 1.2, x1 + 1.4, 5.0, 150, z0 - 1.4, z1 + 1.4, m["dark"])
    geo.cut(well, [b("c", x0 - 0.1, x1 + 0.3, 3, 148, z0 - 0.3, z1 + 0.3, None)], m["dark"])
    rails = [b("fill_rail", lo + 3.0, lo + 6.0, 8, 145, z, z + 1.2, m["steel"]) for z in (z0 + 0.1, z1 - 1.3)]
    out = tag("tray_cd", face, seat, body, hub, laser, eye) + tag("button_cd", button) + tag("lamp_cd", lamp)
    return [*out, well, *rails]


def floppy(m, hole):
    """Flap just inside the slot, hinged at its right edge, and the dark throat for a diskette."""
    x0, x1, z0, z1 = hole
    flap = b("fdflap", x0 + 0.2, x1 - 0.2, 1.3, 2.1, z0 + 0.4, z1 - 0.4, m["well"])
    throat = b("fill_throat", x0 - 1.4, x1 + 3.0, 5.0, 100, z0 - 1.4, z1 + 1.4, m["well"])
    geo.cut(throat, [b("c", x0 + 0.1, x1 - 0.1, 3, 98, z0 + 0.2, z1 - 0.2, None)], m["well"])
    guides = [b("fill_guide", x0 + 0.1, x0 + 1.0, 8, 60, z, z + 2.0, m["wheel"]) for z in (z0 + 0.4, z1 - 2.4)]
    return [*tag("flap_fd0", flap), throat, *guides]


__all__ = ["ABOUT", "b", "cd_drawer", "controls", "floppy", "tag"]
