"""What works on the IBM PC 300PL set: its lamps, the tray of the CD-ROM drive, the diskette flap and both eject buttons
(docs/lab/HQ-LIVE-PARTS.md). Sources: pc300pl.sources.md, "Lamps and parts that open".

The CD-ROM drive is the LG CRD-8322B: tray, door and front are drawn after the exploded view in LG's service manual. The
diskette flap is the dark shutter that stands behind the slot of the bezel; the diskette goes on into the drive behind it.
"""

import math

import geo

from machines.ibm_live import gather, tag

LIT = "#a3ee1e"  # yellow-green, off the lamp of a running G42
GREEN = "#6fdc3a"

LAMPS = {
    "lamp_power": {"on": LIT},
    "lamp_hd": {"on": LIT},
    "lamp_net": {"on": LIT},
    "lamp_fd0": {"on": LIT},
    "lamp_cd": {"on": GREEN},
    "lamp_link": {"on": GREEN},
    "lamp_socket": {"on": "#ffc21a"},
    "lamp_monitor": {"on": LIT},
    **{f"lamp_adjust_{i}": {"on": LIT} for i in range(8)},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.25}},
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd"},
    "button_fd0": {"press": (0, 2.0, 0)},
}
FLAP = (4.3, 105.4)  # y, z of the flap's hinge in the frame of the case
MOUTH = (132.5, 98.3, 128.6, 16.6)  # opening behind the tray's door: middle x, lower edge, width, height


def controls(groups, unit):
    """`unit` is where the case stands on the desk."""
    hinge = (unit[0] - 11, unit[1] + FLAP[0], unit[2] + FLAP[1])
    return gather(groups, LAMPS | PARTS, {"flap_fd0": hinge})


def hollow(ob, y0, y1, mat):
    """Cut the room of the CD tray into `ob`, from y0 to y1."""
    x, z, w, h = MOUTH
    geo.cut(ob, [geo.box("s", (w, y1 - y0, h), (x, (y0 + y1) / 2, z), None, 0)], mat)
    return ob


def tray(m, y):
    """The tray behind its door, whose back is at y: hollow for the disc with the step for the small ones, the wide opening
    for motor and lens from the middle to the rear, two holes beside it, and the raised channel behind."""
    k, x = m["knobwall"], MOUTH[0]
    top, length = MOUTH[1] + 11.0, 146.0
    deck = geo.box("fill_tray", (124.0, length, 4.8), (x, y + length / 2 - 0.2, top - 4.8), k, 0.5, 1)
    cy = y + 64.0
    geo.cut(deck, [geo.cylinder("s", 60.3, top - 1.8, top + 3, "z", None, (x, cy), 48)], k)
    geo.cut(deck, [geo.cylinder("s", 41.0, top - 2.8, top + 3, "z", None, (x, cy), 36)], k)
    turn = [math.pi * i / 14 for i in range(15)]
    hole = [(x + 23 * math.cos(a), cy - 22 * math.sin(a)) for a in turn]
    hole += [(x - 23, cy + 40), (x - 16, cy + 56), (x + 16, cy + 56), (x + 23, cy + 40)]
    geo.cut(deck, [geo.prism("s", hole, "z", top - 9, top + 3, None)], k)
    geo.cut(deck, [geo.cylinder("s", 4.6, top - 9, top + 3, "z", None, (x + s * 37, cy), 12) for s in (-1, 1)], k)
    out = [deck, geo.box("fill_tray", (44, length - 126, 1.2), (x, y + 63 + length / 2 - 1, top), k, 0.4, 1)]
    for s in (-1, 1):
        out.append(geo.box("fill_tray", (1.8, length - 1, 6.0), (x + s * 61.0, y + length / 2, top - 10.4), k, 0))
    return out


def slides(m, y):
    """What stays in the opening: the rails at both sides."""
    x, z, w, _ = MOUTH
    return [
        geo.box("fill_slide", (1.2, 70, 2.6), (x + s * (w / 2 - 0.6), y + 42, z + 1.0), m["collar"], 0) for s in (-1, 1)
    ]


__all__ = ["FLAP", "controls", "hollow", "slides", "tag", "tray"]
