"""What lights and opens on the Commodore desk mates: the front of the 1702 with its door, and the lamps and latch of the 1541.
docs/lab/HQ-LIVE-PARTS.md. commodore.py calls `chin`; a desk set passes its parts to `controls`.

SCALED     Places of the knobs, screws and labels behind the door, the arms of the door and the lamp in the badge: photos of a
           1702 with the door open and of a lit one (local comparison only).
MANUAL     1541 user's guide, fig. 1: green lamp = power, red lamp = drive active (flashing = error), latch shut = lever down.
ESTIMATED  Depth of the panel behind the door, length of the knobs.
"""


import commodore as cbm
import geo
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

HINGE = (8.0, 10.5)  # y, z of the door's hinge, over the lower edge of the base
KNOBS = {-132.0: "TINT", -110.6: "COLOR", -89.6: "BRIGHT", -68.7: "CONTRAST", -25.2: "H.POSITION", -4.8: "V.HOLD", 16.2: "VOLUME"}
ARMS = (-163.0, 108.0)
PANEL = 13.0  # y of the panel behind the door


def chin(m, arts, oz):
    p, h = [], cbm.MW / 2 - 2
    up = [(42, 62.6 + oz), (11, 62.6 + oz), (5, 39.5 + oz), (2.4, 38 + oz), (2.4, 37 + oz), (42, 37 + oz)]
    p.append(geo.prism("strip", up, "x", -h, h, m["mon"], 0.7, 2))
    low = [(42, 36.2 + oz), (2.0, 36.2 + oz), (2.0, 13 + oz), (5.5, 9.5 + oz), (42, 9.5 + oz)]
    p.append(geo.prism("jacks", low, "x", 118.4, h, m["mon"], 0.7, 2))
    p += door(m, -h, oz)
    p += adjusters(m, arts, -h, oz)
    # badge block stands proud of the leaning strip
    x0, x1 = -61.5, 53.5
    p.append(geo.box("bb", (x1 - x0 + 1.4, 16, 18.8), ((x0 + x1) / 2, 11.4, 43.4 + oz), m["mon"], 0.5, 2))
    p.append(cbm.plate(m, arts, "b1702", x1 - x0, 17.6, ((x0 + x1) / 2, 3.3, 52.8 + oz)))
    p.append(geo.box("lampmon", (5, 1.2, 1.5), (x0 + 97.7, 3.75, 52.2 + oz), m["lens"], 0.2, 1))
    lean = Vector((0, 6, 23.1)).normalized()
    n = Vector((0, -lean.z, lean.y))

    def on(x, z, d=0.0):
        return Vector((x, 5 + (z - 39.5) * 6 / 23.1, z + oz)) + n * d

    tag = geo.box("tag", (60.6, 1.2, 13), (0, 0, -6.5), m["mon"], 0.4, 2)
    geo.move(tag, on(118.8, 53.4, 0.2), (-14.5, 0, 0))
    p.append(tag)
    p.append(mark(m, arts, "m1702", 12.2, on(118.8, 53.4, 0.95), (1, 0, 0), lean))
    btn = geo.box("btn", (15.4, 9, 11.4), (0, 0, -5.7), m["monline"], 0.8, 2)
    p.append(geo.move(btn, on(163.4, 52.6, 0), (-14.5, 0, 0)))
    p.append(mark(m, arts, "dPOWER", 2.7, on(160, 43.2, 0.12), (1, 0, 0), lean))
    for x, c, s in ((131.6, "yellow", "dVIDEO"), (150.4, "white", "dAUDIO")):
        p += cbm.rca(m, x, 26.5 + oz, 1.9, -1, c, 6.6)
        p.append(mark(m, arts, s, 2.7, (x, 1.9, 16.4 + oz)))
    return p


def door(m, x0, oz):
    """The cover over the adjusters: a shallow tray with two arms, hinged at its lower edge."""
    x1 = 117.4
    skin = [(10, 36.2), (2, 36.2), (2, 13), (5.5, 9.5), (10, 9.5), (10, 11.5), (6.3, 11.5), (4, 13.8), (4, 34.2), (10, 34.2)]
    end = [(10, 36.2), (2, 36.2), (2, 13), (5.5, 9.5), (10, 9.5)]
    out = [geo.prism("door", [(y, z + oz) for y, z in skin], "x", x0, x1, m["mon"], 0.5, 2)]
    for a in (x0 + 0.05, x1 - 2.05):
        out.append(geo.prism("doorend", [(y, z + oz) for y, z in end], "x", a, a + 2, m["mon"], 0.5, 2))
    y, z = HINGE
    for x in ARMS:
        arm = [(y - 4.2, z + 3), (y - 4.2, z + 14), (y + 11.5, z + 1.5), (y + 11.5, z - 0.5)]
        out.append(geo.prism("doorarm", [(q, w + oz) for q, w in arm], "x", x - 0.9, x + 0.9, m["mon"]))
    return out


def adjusters(m, arts, x0, oz):
    """What the door hides: seven knobs in round holes, three screws and the raised lettering."""
    x1, lo, hi = 117.4, 12.2 + oz, 36.9 + oz
    panel = geo.box("panel", (x1 - x0, 24, hi - lo), ((x0 + x1) / 2, PANEL + 12, lo), m["mon"], 0)
    holes = [geo.cylinder("h", 5.2, PANEL - 2, PANEL + 7, "y", None, (x, 28.2 + oz), 20) for x in KNOBS]
    holes += [geo.cylinder("h", 5.4, PANEL - 2, PANEL + 4, "y", None, (x, z + oz), 20) for x, z in ((-152.5, 28), (-49.9, 31.2))]
    holes += [geo.cylinder("h", 2.3, PANEL - 2, PANEL + 6, "y", None, (36.5, 28.2 + oz), 14)]
    geo.cut(panel, holes, m["void"])
    slots = [geo.box("h", (4, 14, 32), (x, PANEL + 5, oz), None, 0) for x in ARMS]
    geo.cut(panel, slots, m["void"])
    lines = [geo.box("h", (0.5, 2, 30), (x, PANEL, 14.2 + oz), None, 0) for x in (-40.8, 97.0)]
    geo.cut(panel, lines, m["monline"])
    out = [panel]
    out.append(geo.box("sill", (x1 - x0, 31, 2.6), ((x0 + x1) / 2, 26.3, 9.6 + oz), m["mon"], 0))
    out.append(geo.box("cheek", (19, 3.5, hi - lo), (x0 + 10, PANEL - 0.8, lo), m["mon"], 0.4, 1))
    for x, text in KNOBS.items():
        out.append(geo.cylinder("knob", 2.2, 5.6, PANEL + 6, "y", m["black"], (x, 28.2 + oz), 14, 0.4))
        out.append(mark(m, arts, "k" + text, 1.9, (x, PANEL - 0.06, 18.2 + oz)))
    for x, z in ((-152.5, 28), (-49.9, 31.2)):
        out.append(geo.cylinder("screw", 4.2, PANEL + 2.4, PANEL + 5, "y", m["steel"], (x, z + oz), 16, 0.7))
        for w, t in ((4.6, 0.9), (0.9, 4.6)):
            out.append(geo.decal("cross", w, t, (x, PANEL + 2.34, z + oz), (1, 0, 0), (0, 0, 1), m["void"], (0, 0, 0, 0)))
    return out


def named(parts, *names):
    return [o for o in parts if o.name.split(".")[0] in names]


def controls_1702(parts, at, deg=90):
    """The lamp and the door of a placed 1702 whose group is called "monitor". `deg`: less than the full 90 where a computer
    stands close in front, or the door would go down out of sight behind it."""
    y, z = HINGE
    return {
        "lamp_monitor": {"of": "monitor", "parts": named(parts, "lampmon"), "at": (at[0] + 36.2, at[1] + 3.7, at[2] + 60), "on": "#35e87c"},
        "door_monitor": {"of": "monitor", "parts": named(parts, "door", "doorend", "doorarm"), "at": (at[0], at[1] + y, at[2] + z + 7),
                         "name": "Door over the picture controls", "open": {"axis": (1, 0, 0), "deg": deg, "time": 0.6}},
    }  # fmt: skip


def controls_1541(parts, at):
    """The two lamps and the latch of a placed 1541 whose group is called "drive"."""
    x, y, z = at
    f = y - cbm.DD / 2
    return {
        "lamp_drive_power": {"of": "drive", "parts": named(parts, "led"), "at": (x - 88, f, z + 28), "on": "#3dff6e"},
        "lamp_fd0": {"of": "drive", "parts": named(parts, "busy"), "at": (x - 45, f, z + 19.6), "on": "#ff2f1c"},
        "lever_fd0": {"of": "drive", "parts": named(parts, "hub", "paddle"), "at": (x - 36, f, z + 48.5), "name": "Disk drive lever",
                      "open": {"axis": (0, -1, 0), "deg": 90, "time": 0.25}},
    }  # fmt: skip
