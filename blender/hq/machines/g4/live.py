"""What lights and opens on the Power Mac G4: the drop-down door of the DVD-ROM drive with the tray behind it, the lit power mark.
docs/lab/HQ-LIVE-PARTS.md; sources: sources.md, "Lamps and parts that open". Tower's own frame.

The drive here is a stand-in (names fill_...): in the open version the real drive of units.py takes its place.
"""

import math

import geo

from commodore_live import named
from machines.g4 import front as gf
from machines.shared.apple_live import lamp

DOOR = (-82, 82, 274.2, 312.2)  # the door in the front insert
HOLE = (-78.5, 78.5, 275.6, 311.0)  # what it leaves open
BEZEL = -178.4  # y of the drive's own front
TRAY = (134.0, 290.2, 309.2)  # width, foot and top of the tray's front
OUT = 136.0


def opening(m):
    """The dark sheet behind the insert, with the hole of the drive in it."""
    x0, x1, z0, z1 = HOLE
    lo, hi = gf.Z0 + 3, gf.Z1 - 3
    p = [gf.patch("f_back", m["frame"], -85, 85, lo, z0, 0.35), gf.patch("f_back", m["frame"], -85, 85, z1, hi, 0.35)]
    p += [gf.patch("f_back", m["frame"], a, b, z0, z1, 0.35) for a, b in ((-85, x0), (x1, 85))]
    ring = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    p.append(geo.loft("f_backrim", [[gf.on(x, z, h) for x, z in ring] for h in (0.35, -9.0)], m["frame"], False, False))
    return p


def window(ob):
    """Take the blue moulding away behind the door: it is cut along the edge of the hole first."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    x0, x1, z0, z1 = HOLE
    for co, no in (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1))):
        geo.bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co, plane_no=no, dist=1e-4)
    gone = [f for f in bm.faces if x0 < (c := f.calc_center_median()).x < x1 and z0 < c.z < z1]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def door(m, arts):
    """The striped door is a shallow slab; its eject bar goes with it."""
    x0, x1, z0, z1 = DOOR
    p = [gf.patch("f_door1", m["sheet"], *DOOR, 0.75, arts["door1"][0]), gf.patch("f_doorback", m["frame"], x1, x0, z0, z1, -1.6)]
    n = 6
    side = [(x0, z0), *((x1, z0 + (z1 - z0) * i / n) for i in range(n + 1)), *((x0, z1 - (z1 - z0) * i / n) for i in range(n))]
    p.append(geo.loft("f_dooredge", [[gf.on(x, z, h) for x, z in side] for h in (0.75, -1.6)], m["frame"], False, False))
    pill = [geo.rrect(18 - 2 * i, 5.4 - 2 * i, 2.6 - i, 4, 0, 280.0) for i in (0, 0.2, 1.2)]
    p.append(geo.loft("f_eject", [[gf.on(x, z, d) for x, z in q] for q, d in zip(pill, (0.6, 1.8, 2.6), strict=True)], m["rim"]))
    return p


def power_mark(m, z=154.0):
    """The mark on the power button is the window of its lamp: white plastic when off."""
    y = gf.on(0, z).y - 2.62
    cz, r0, r1, n = z - 1.0, 2.25, 3.3, 20
    arc = [math.radians(126 + 288 * i / n) for i in range(n + 1)]
    ring = [(r1 * math.cos(t), cz + r1 * math.sin(t)) for t in arc] + [(r0 * math.cos(t), cz + r0 * math.sin(t)) for t in reversed(arc)]
    bar = geo.rrect(1.05, 3.4, 0.5, 3, 0, cz + 3.1)
    return [geo.prism("f_powerlamp", q, "y", y, y + 0.7, m["lens"]) for q in (ring, bar)]


def drive(m):
    """Beige front of the DVD-ROM drive, its dark well and its tray."""
    w, z0, z1 = TRAY
    y = BEZEL
    front = geo.box("fill_bezel", (147.4, 2.0, 41.4), (0, y + 1.0, 271.9), m["beige"], 0)
    geo.cut(front, [geo.box("c", (w + 1.4, 9, z1 - z0 + 1.2), (0, y, z0 - 0.6), None, 0)], m["beigelo"])
    geo.cut(front, [geo.box("c", (12.4, 3, 6.4), (-38.4, y, 279.4), None, 0)], m["beigelo"])
    p = [front, geo.cylinder("fill_wheel", 5.6, -4.4, 4.4, "x", m["btn"], (y + 4.4, 282.6), 18)]
    geo.move(p[1], (-38.4, 0, 0))
    p.append(geo.cylinder("fill_phones", 2.9, y - 0.1, y + 0.4, "y", m["hollow"], (-57, 281.0), 16))
    for x, z, r in ((19, 281.4, 1.2), (37, 286.2, 0.9)):  # lamp and paper-clip hole: seldom seen, the door hides them
        p.append(geo.cylinder("fill_hole", r, y - 0.06, y + 0.3, "y", m["hollow"], (x, z), 10))
    p.append(geo.box("fill_dvdkey", (23, 2.2, 6.6), (45, y - 0.6, 276.8), m["beige"], 0.5, 1))
    ring = [(-w / 2 - 0.7, z0 - 0.6), (w / 2 + 0.7, z0 - 0.6), (w / 2 + 0.7, z1 + 0.6), (-w / 2 - 0.7, z1 + 0.6)]
    p.append(geo.loft("fill_well", [geo.xz(ring, q) for q in (y + 1.9, -16)], m["hollow"], False, True))
    return p


def tray(m):
    """Whole tray with the hollows for discs of 12 and 8 cm and the window for the laser."""
    w, z0, z1 = TRAY
    y, cy, zt = BEZEL, BEZEL + 71.0, z0 + 8.4
    plate = geo.box("fill_tray", (128, 156, 7.4), (0, y + 79.5, z0 + 1.0), m["beigetray"], 0)
    geo.cut(plate, [geo.cylinder("c", 61.0, zt - 3.4, zt + 5, "z", None, (0, cy), 48)], m["beigetray"])
    geo.cut(plate, [geo.cylinder("c", 41.0, zt - 4.8, zt + 5, "z", None, (0, cy), 40)], m["beigetray"])
    geo.cut(plate, [geo.prism("c", geo.rrect(38, 92, 12, 4, 0, cy + 30), "z", z0 - 3, zt + 5, None)], m["hollow"])
    lip = geo.box("fill_traylip", (w, 4.0, z1 - z0), (0, y - 0.6, z0), m["beige"], 0.7, 2)
    return [plate, lip]


def controls(body, caps, screen, at):
    """The parts are placed already; `at` is where the tower stands."""
    x, y, z = at
    hinge = gf.on(0, 274.4).y + 0.6
    return {
        "lamp_power": {**lamp("system", named(body, "f_powerlamp"), "#5cf07a"), "amber": "#ff9a2e"},
        "lamp_monitor": {**lamp("monitor", named(screen, "sd_button"), "#6af07c"), "amber": "#ff7a2e"},
        "lamp_caps": lamp("caps", named(caps, "k_lampcaps"), "#62f06a"),
        "lamp_num": lamp("caps", named(caps, "k_lampnum"), "#62f06a"),
        "door_cd": {"of": "system", "parts": named(body, "f_door1", "f_doorback", "f_dooredge", "f_eject"), "at": (x, y + hinge, z + 274.4), "name": "Door of the DVD-ROM drive",
                    "open": {"axis": (1, 0, 0), "deg": 90, "time": 0.4}},
        "tray_cd": {"of": "system", "parts": named(body, "fill_tray", "fill_traylip"), "at": (x, y + BEZEL, z + 300), "name": "Tray of the DVD-ROM drive",
                    "open": {"move": (0, -OUT, 0), "time": 1.6}, "behind": "door_cd"},
        "button_eject": {"of": "caps", "parts": named(caps, "caps_eject"), "at": lamp("caps", named(caps, "caps_eject"), "")["at"], "press": (0, 0, -2.6),
                         "name": "Media Eject key", "works": "tray_cd"},
    }  # fmt: skip
