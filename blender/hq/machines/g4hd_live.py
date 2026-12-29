"""What lights and opens on the Power Mac G4 (FW 800): the upper mirrored door with the SuperDrive's tray behind it, the lit power mark.
docs/lab/HQ-LIVE-PARTS.md; sources: g4hd.sources.md, "Lamps and parts that open". Tower's own frame.

The drive here is a stand-in (names fill_...): in the open version the drive of g4hd_units.py takes its place."""

import geo

from commodore_live import named
from machines import g4hd_front as gf
from machines.apple_live import lamp

BEZEL = gf.FACE + 6.0  # y of the drive's own front
TRAY = (134.0, 224.6, 243.4)  # width, foot and top of the tray's front
OUT = 136.0


def drive(m):
    """Front of the SuperDrive, its dark well."""
    w, z0, z1 = TRAY
    y = BEZEL
    front = geo.box("fill_bezel", (146.0, 2.0, 41.2), (0, y + 1.0, 207.2), m["beige"], 0)
    geo.cut(front, [geo.box("c", (w + 1.4, 9, z1 - z0 + 1.2), (0, y, z0 - 0.6), None, 0)], m["beigelo"])
    p = [front]
    for x, z, r in ((-20, 215.6, 1.2), (4, 215.0, 0.9)):  # lamp and paper-clip hole
        p.append(geo.cylinder("fill_hole", r, y - 0.06, y + 0.3, "y", m["hollow"], (x, z), 10))
    p.append(geo.box("fill_key", (13, 2.2, 5.0), (52, y - 0.6, 212.8), m["beige"], 0))
    ring = [(-w / 2 - 0.7, z0 - 0.6), (w / 2 + 0.7, z0 - 0.6), (w / 2 + 0.7, z1 + 0.6), (-w / 2 - 0.7, z1 + 0.6)]
    p.append(geo.loft("fill_well", [geo.xz(ring, q) for q in (y + 1.9, -24)], m["hollow"], False, True))
    return p


def tray(m):
    """Whole tray with the hollows for discs of 12 and 8 cm and the window for the laser."""
    w, z0, z1 = TRAY
    y, cy, zt = BEZEL, BEZEL + 71.0, z0 + 8.4
    plate = geo.box("fill_tray", (128, 156, 7.4), (0, y + 79.5, z0 + 1.0), m["beigetray"], 0)
    geo.cut(plate, [geo.cylinder("c", 61.0, zt - 3.4, zt + 5, "z", None, (0, cy), 36)], m["beigetray"])
    geo.cut(plate, [geo.cylinder("c", 41.0, zt - 4.8, zt + 5, "z", None, (0, cy), 28)], m["beigetray"])
    geo.cut(plate, [geo.prism("c", geo.rrect(38, 92, 12, 4, 0, cy + 30), "z", z0 - 3, zt + 5, None)], m["hollow"])
    return [plate, geo.box("fill_traylip", (w, 4.0, z1 - z0), (0, y - 0.6, z0), m["beige"], 0.7, 2)]


def controls(body, caps, screen, at):
    """The parts are placed already; `at` is where the tower stands."""
    x, y, z = at
    foot = gf.DOORS[2]
    return {
        "lamp_power": lamp("system", named(body, "f_powerlamp"), "#f4f7ff"),
        "lamp_monitor": lamp("monitor", named(screen, "display_powerlamp"), "#f4f7ff"),
        "lamp_caps": lamp("caps", named(caps, "k_lampcaps"), "#62f06a"),
        "lamp_num": lamp("caps", named(caps, "k_lampnum"), "#62f06a"),
        "door_cd": {"of": "system", "parts": named(body, "f_door", "f_doorback"), "at": (x, y + gf.FACE + 1.2, z + foot + 1.0), "name": "Door of the SuperDrive",
                    "open": {"axis": (1, 0, 0), "deg": 90, "time": 0.4}},
        "tray_cd": {"of": "system", "parts": named(body, "fill_tray", "fill_traylip"), "at": (x, y + BEZEL, z + 234), "name": "Tray of the SuperDrive",
                    "open": {"move": (0, -OUT, 0), "time": 1.6}, "behind": "door_cd"},
        "button_eject": {"of": "caps", "parts": named(caps, "caps_eject"), "at": lamp("caps", named(caps, "caps_eject"), "")["at"], "press": (0, 0, -2.6),
                         "name": "Media Eject key", "works": "tray_cd"},
    }  # fmt: skip
