"""What lights and opens on the Power Mac G5: the optical door that slides down behind the front sheet, the tray behind it.
docs/lab/HQ-LIVE-PARTS.md; sources: sources.md, "Lamps and parts that open". Tower's own frame.

The drive here is a stand-in (names fill_...): in the open version the drive of units.py takes its place.
"""

import geo

from commodore_live import named
from machines.shared.apple_live import lamp

BEZEL = -208.0  # y of the drive's own front, as in g5_units.optical
DRIVE = (146.0, 400.6, 443.0)  # width, foot and top
TRAY = (134.0, 411.4, 429.0)  # width, foot and top of the tray's front
OUT = 150.0
DROP = (0, 2.2, -26.6)  # inwards by its own sunk edge, then down: the sheet is in front of it all the way


def opening(m, y, w, h, cx, cz):
    """Edge of the opening on three sides, for the door leaves through the fourth, and the dark way to the drive."""
    x0, x1, z0, z1, t = cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2, 0.5
    u = [(x0 - t, z0), (x0, z0), (x0, z1), (x1, z1), (x1, z0), (x1 + t, z0), (x1 + t, z1 + t), (x0 - t, z1 + t)]
    out = [geo.loft("door_edge", [geo.xz(u, q) for q in (y, y + 6)], m["alu"], False, False)]
    ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    way = geo.loft("fill_way", [geo.xz(ring, q) for q in (y + 6, BEZEL + 0.1)], m["dark"], False, False)
    way.data.flip_normals()
    return [*out, way]


def slit(m, rect, y, w, h, cx, cz, edge=2.0):
    """The printed line round the door in four strips, so that nothing hangs across the opening."""
    u0, v0, u1, v1 = rect
    a, b = edge / w, edge / h
    out = []
    for s0, t0, s1, t1 in ((0, 0, 1, b), (0, 1 - b, 1, 1), (0, b, a, 1 - b), (1 - a, b, 1, 1 - b)):
        at = (cx + ((s0 + s1) / 2 - 0.5) * w, y, cz + ((t0 + t1) / 2 - 0.5) * h)
        part = (u0 + (u1 - u0) * s0, v0 + (v1 - v0) * t0, u0 + (u1 - u0) * s1, v0 + (v1 - v0) * t1)
        out.append(geo.decal("door_slit", (s1 - s0) * w, (t1 - t0) * h, at, (1, 0, 0), (0, 0, 1), m["decal"], part))
    return out


def drive(m, cx):
    w, z0, z1 = TRAY
    slot = lambda: geo.box("c", (w + 1.4, 164, z1 - z0 + 1.2), (cx, BEZEL + 79, z0 - 0.6), None, 0)  # noqa: E731
    face = geo.box("fill_bezel", (DRIVE[0], 2, DRIVE[2] - DRIVE[1]), (cx, BEZEL + 1, DRIVE[1]), m["sock"], 0)
    body = geo.box("fill_drive", (DRIVE[0] - 2, 196, DRIVE[2] - DRIVE[1]), (cx, BEZEL + 100, DRIVE[1]), m["alu2"], 0)
    for ob in (face, body):
        geo.cut(ob, [slot()], m["black"])
    return [face, body]


def tray(m, cx):
    """Whole tray with the hollows for discs of 12 and 8 cm and the window for the laser."""
    w, z0, z1 = TRAY
    y, cy, zt = BEZEL, BEZEL + 71.0, z0 + 8.4
    plate = geo.box("fill_tray", (128, 156, 7.4), (cx, y + 79.5, z0 + 1.0), m["k_dark"], 0)
    geo.cut(plate, [geo.cylinder("c", 61.0, zt - 3.4, zt + 5, "z", None, (cx, cy), 48)], m["k_dark"])
    geo.cut(plate, [geo.cylinder("c", 41.0, zt - 4.8, zt + 5, "z", None, (cx, cy), 40)], m["k_dark"])
    geo.cut(plate, [geo.prism("c", geo.rrect(38, 92, 12, 4, cx, cy + 30), "z", z0 - 3, zt + 5, None)], m["black"])
    return [plate, geo.box("fill_traylip", (w, 4.0, z1 - z0), (cx, y - 0.6, z0), m["k_dark"], 0.7, 2)]


def controls(body, screen, keys, caps):
    """The parts are placed already. The eject key leans off the rounded corner of the tray as it goes down."""
    door, slide, eject = named(body, "optical_door"), named(body, "fill_tray", "fill_traylip"), named(caps, "caps_eject")
    spot = lambda parts: lamp("", parts, "")["at"]  # noqa: E731
    return {
        "lamp_power": lamp("system", named(body, "led"), "#ffffff"),
        "lamp_monitor": lamp("monitor", named(screen, "status_led"), "#ffffff"),
        "lamp_caps": lamp("keyboard", named(keys, "kbd_lamp"), "#62f06a"),
        "door_cd": {"of": "system", "parts": door, "at": spot(door), "name": "Door of the SuperDrive", "open": {"move": DROP, "time": 0.4}},
        "tray_cd": {"of": "system", "parts": slide, "at": spot(slide), "name": "Tray of the SuperDrive", "open": {"move": (0, -OUT, 0), "time": 1.6}, "behind": "door_cd"},
        "button_eject": {"of": "caps", "parts": eject, "at": spot(eject), "press": (-0.4, -0.5, -2.0), "name": "Media Eject key", "works": "tray_cd"},
    }  # fmt: skip
