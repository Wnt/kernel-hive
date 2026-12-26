"""What works on the Sun Fire V120 set: the lamps that Sun's guides name, the tray of its slim drive and that drive's button
(docs/lab/HQ-LIVE-PARTS.md). Sources: v120.sources.md, "Lamps and parts that open". Frame of the server: v120_layout.py.

The disks stay in: they are reached only when the bezel is off. The rear switch only sends a signal; it is not a control here.
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines import ultra80_desk as desk
from machines.dim8100_live import tag
from machines.ibm_live import gather
from machines.v120_bezel import DRIVE

GREEN, AMBER = "#2fd457", "#ffa31a"
ABOUT = {
    "lamp_power": {"on": GREEN},
    "lamp_fault": {"on": AMBER},
    "lamp_rear_power": {"on": GREEN},
    "lamp_rear_fault": {"on": AMBER},
    "lamp_link_0": {"on": GREEN},
    "lamp_link_1": {"on": GREEN},
    "lamp_cd": {"on": GREEN, "rides": "tray_cd"},
    **{f"lamp_{n}": {"on": GREEN} for n in ("num", "caps", "scroll", "compose")},
    "tray_cd": {"name": "CD-ROM drawer", "open": {"move": (0, -132, 0), "time": 1.2}},
    "button_cd": {"press": (0, 0.9, 0), "works": "tray_cd", "rides": "tray_cd"},
}
Y = 3.0  # face of the drive
FACE = (DRIVE[0] + 0.6, DRIVE[1] - 0.6, 5.3, 18.3)
BUTTON = (-151.4, -136.8, 9.9, 14.4)
LENS = (-121.2, -116.2, 11.0, 13.0)
HOLE = (-107.2, 9.7)
DECK, LONG = 14.8, 132.0


def controls(groups):
    return gather(groups, ABOUT, {})


def drawer(m, arts):
    """(what slides out, what stays) of the slim drive: the whole front rides on the tray."""
    x0, x1, z0, z1 = FACE
    mid = (x0 + x1) / 2
    face = kit.sheet("cdfront", kit.rect(x0, x1, z0, z1, 0.4), [kit.rect(*BUTTON, 0.4), kit.rect(*LENS), kit.disc(*HOLE, 0.8, 8)], Y, Y + 3.6, m["print"], back=True)
    moving = [kit.paint(face, m, arts, "drive")]
    a, b, c, d = BUTTON
    button = kit.paint(kit.block("cdbutton", a + 0.3, b - 0.3, Y - 0.7, Y + 2.6, c + 0.3, d - 0.3, m["print"], 0.35), m, arts, "drive")
    moving.append(kit.ink(m, arts, "disc", 5.4, (-184.0, Y - 0.06, 11.7)))
    moving.append(kit.block("pinhole", HOLE[0] - 1.2, HOLE[0] + 1.2, Y + 2.6, Y + 3.5, HOLE[1] - 1.2, HOLE[1] + 1.2, m["dark"]))
    cy = Y + 66.0
    body = kit.block("fill_drawer", x0 + 1.4, x1 - 1.4, Y + 3.5, Y + LONG, z0 + 1.6, DECK, m["black"])
    geo.cut(body, [geo.cylinder("s", 60.4, DECK - 1.8, DECK + 3, "z", None, (mid, cy), 48)], m["black"])
    slot = [(mid + 9 * math.cos(q), cy + 9 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))] + [(mid + 9, cy + 46), (mid - 9, cy + 46)]
    geo.cut(body, [geo.prism("s", slot, "z", z0 + 2.6, DECK + 1, None)], m["dark"])
    moving += [
        body,
        geo.cylinder("fill_hub", 6.6, z0 + 2.5, DECK + 0.9, "z", m["steel"], (mid, cy), 24, 0.7),
        kit.block("fill_laser", mid - 7, mid + 7, cy + 16, cy + 31, z0 + 2.5, DECK - 3.0, m["steel"], 0.4),
        geo.cylinder("fill_eye", 2.4, DECK - 3.2, DECK - 2.4, "z", m["dark"], (mid, cy + 24), 14),
    ]
    well = kit.block("fill_well", x0 - 0.5, x1 + 0.5, 7.4, LONG + 10, z0 - 0.4, z1 + 0.5, m["dark"])
    geo.cut(well, [kit.block("s", x0 + 0.4, x1 - 0.4, 2, LONG + 8, z0 + 0.6, z1 - 0.5, None)], m["dark"])
    a, b, c, d = LENS
    lamp = kit.paint(kit.block("lamp", a + 0.2, b - 0.2, Y + 0.25, Y + 2.4, c + 0.2, d - 0.2, m["print"]), m, arts, "lenscd")
    moving.append(kit.block("lampseat", a, b, Y + 2.4, Y + 3.4, c, d, m["dark"]))
    return tag("tray_cd", *moving), [well, *tag("lamp_cd", lamp), *tag("button_cd", button)]


def key_lamps(m, arts):
    """Lenses over the four windows printed on the keyboard's lamp strip, in the frame of ultra80_desk.keyboard."""
    u = desk.U
    x0, y0 = -(24 * u + 24) / 2 + 2 * u + 8 + 6.2 * u + 46, desk.KY + 7.5 + u + 9.6
    a = math.radians(desk.SLOPE)
    out = []
    for i, name in enumerate(("num", "caps", "scroll", "compose")):
        ob = geo.cylinder("klamp", 0.95, 0.1, 0.55, "z", m["print"], (0, 0), 12)
        kit.paint(ob, m, arts, "lampkey")
        down = 3.8 - 5.75  # from the strip's middle to the middle of the windows
        y = y0 + down * math.cos(a)
        geo.move(ob, (x0 - 44 + 11 + 22 * i, y, desk.ktop(y)), (desk.SLOPE, 0, 0))
        out += tag(f"lamp_{name}", ob)
    return out
