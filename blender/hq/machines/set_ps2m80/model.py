"""Keyboard, mouse and their leads of the IBM PS/2 Model 80, as a unit beside the machine, so that the closed and the open
machine stay as they are: Model M and PS/2 mouse, built by the functions of the ValuePoint set. The leads run from the
real sockets of the tower over the rear edge of the table. The display is the unit mon_ps2m80, which can be exchanged.

Frame: that of the tower (origin on the floor under its middle, front -Y, millimetres). The place of the table is read
from ps2m80/spec.json, the sockets from ps2m80/rear.py.
"""

import json
import os

import apple
import commodore as cbm
import geo

from machines import paint, place
from machines.ps2m80 import rear
from machines.table_ps2m80 import model as table
from machines.valuepoint import model as vp
from machines.valuepoint import art as print_art
from machines.valuepoint import live
from machines.valuepoint import modelm as kbd
from machines.valuepoint import mouse
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather
from machines.ps2m80.layout import AT

HERE = os.path.dirname(os.path.abspath(__file__))
# on the table, from its middle: (x, y)
KEYS_AT = (-50.0, -236.0)
MOUSE_AT = (270.0, -240.0)


def art(a):
    return print_art.artwork(a)


def seat():
    """Desk place (mm) of the table, from the "with" list of ps2m80/spec.json."""
    with open(f"{HERE}/../ps2m80/spec.json") as f:
        unit = next(w for w in json.load(f)["with"] if w["model"] == "table_ps2m80")
    assert not unit.get("rotY", 0), "the leads are laid for a table that faces straight forward"
    x, y, z = unit["pos"]
    return geo.Vector((x * 1000, -z * 1000, y * 1000))


def socket(x, z):
    """A socket of the tower's connector strip on the desk frame, on the face of its metal plate."""
    return geo.Vector((x, rear.PORT_Y - 1.0, z)) + geo.Vector(AT)


def plugged(parts, tail, origin, to, stand=False):
    """Moves a plug of the ValuePoint from its socket to another one; `stand` turns it upright. (parts, end of the cord)"""
    origin, tail = geo.Vector(origin), geo.Vector(tail)
    for p in parts:
        geo.move(p, to - origin, (0, 90 if stand else 0, 0), origin)
    return parts, tail - origin + to


def leads(m, at):
    """Coiled cord of the keyboard and cord of the mouse."""
    h, edge = at.z + table.H, at.y + table.D / 2
    out = []
    base = geo.Vector((at.x, at.y, h))
    # keyboard: round its left end, the coil beside the display, over the rear edge and down to the upper socket
    parts, e = plugged(*vp.plug6(m, "kbd", "kcable"), vp.port("kbd", 0.0), socket(*rear.KEYBOARD))
    c = m["kcable"]
    k = geo.Vector(kbd.cord_end()) + base + geo.Vector((*KEYS_AT, 0))
    x, r = at.x - 318, 6.4
    a, b = (x, k.y + 62, h + 9), (x - 4, edge - 90, h + 9)
    out += parts + [
        cord("cord", [(k.x, k.y - 6, k.z), (k.x, k.y + 6, k.z - 2), (k.x - 10, k.y + 14, h + 6), (k.x - 60, k.y + 18, h + 2.7), (x + 60, k.y + 14, h + 2.7), (a[0] + r + 6, a[1] - 26, h + 3), (a[0] + r, a[1], a[2])],
             2.5, c, 8, (2, 4, 5, 3, 5, 5)),
        apple.coil("coil", [a, (x - 3, (a[1] + b[1]) / 2, h + 9), b], r, 2.45, 38, c, 7, 9),
        cord("cord", [(b[0] + r, b[1], b[2]), (b[0] + r, b[1] + 16, h + 4), (x - 2, edge - 24, h + 2.7), (x - 5, edge + 1, h + 1.8), (x - 9, edge + 10, h - 12), (x - 30, edge + 14, h - 90), (x - 78, edge + 10, h - 230),
                      (e.x + 60, e.y + 82, e.z - 26), (e.x + 12, e.y + 48, e.z - 14), (e.x, e.y + 14, e.z - 1), (e.x, e.y - 4, e.z)], 2.5, c, 8, (4, 4, 5, 5, 5, 5, 6, 6, 5, 4)),
    ]  # fmt: skip
    # mouse: straight back beside the display, a loop behind the table
    parts, e = plugged(*vp.plug6(m, "mouse", "mcable"), vp.port("mouse", 0.0), socket(*rear.MOUSE))
    o = geo.Vector(mouse.CORD) + base + geo.Vector((*MOUSE_AT, 0))
    z = h + 2.1
    out += parts + [cord("mcord", [(o.x, o.y - 2, o.z), (o.x, o.y + 12, o.z - 2), (o.x - 2, o.y + 38, z), (o.x - 26, o.y + 130, z), (o.x - 14, o.y + 300, z), (o.x - 30, edge - 20, z), (o.x - 32, edge + 1, z - 0.8),
                                   (o.x - 36, edge + 9, h - 18), (o.x - 70, edge + 16, h - 130), (o.x - 220, edge + 30, h - 330), (at.x - 140, edge + 40, h - 440), (at.x - 340, edge + 34, h - 420),
                                   (e.x + 90, e.y + 104, e.z - 60), (e.x + 18, e.y + 62, e.z - 24), (e.x, e.y + 14, e.z - 1), (e.x, e.y - 4, e.z)], 2.0, m["mcable"], 8, (2, 4, 4, 4, 4, 4, 4, 5, 6, 6, 6, 6, 6, 5, 4))]  # fmt: skip
    return out


def table_top(m, at):
    """Stands in for the top of the table while the shade is baked; it is in no group, so it is not exported."""
    z = at.z + table.H - table.TOP - 0.7
    geo.box("shade_table", (table.W, table.D, table.TOP), (at.x, at.y, z), m["pearl"], 0, 1)


def build(a, arts):
    m = vp.materials(a)
    at = seat()
    keys_at, mouse_at = (geo.Vector((at.x + x, at.y + y, at.z + table.H)) for x, y in (KEYS_AT, MOUSE_AT))
    keys = kbd.keyboard(m, arts) + live.lock_lamps(m, arts)
    pointer = mouse.mouse(m, arts)
    cords = leads(m, at)
    for group in (keys, pointer, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place(keys, keys_at)
    place(pointer, mouse_at)
    lamps = {n: {"on": live.GREEN} for n in ("lamp_num", "lamp_caps", "lamp_scroll")}
    table_top(m, at)
    k = m["pearl"]
    return {
        "groups": {"keyboard": keys, "mouse": pointer, "cables": cords},
        "controls": gather({"keyboard": keys}, lamps, {}),
        "ground": paint(k), "far": lambda: place(kbd.far(k), keys_at) + place(mouse.far(k), mouse_at), "noao": (), "far_size": 1024,
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key", "keydark")},
    }  # fmt: skip
