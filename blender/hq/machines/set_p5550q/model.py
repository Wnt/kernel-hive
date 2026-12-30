"""Keyboard, mouse and signal leads of the p5 550Q set, a unit beside the machine: the closed and the open tower stay as they are. The
keyboard and the mouse go into the two USB sockets at the rear, the T119 into the VGA socket of the graphics card in slot C2. Mains cords
are left out, as in the other sets.

Frame: that of the p5 550Q (origin on the floor under the middle of the tower, front -Y, millimetres). The places of the table and the
display are read from p5550q/spec.json, the sockets from p5550q/rear.py and mon_t119/model.py.
"""

import json
import math
import os

import commodore as cbm
import geo
import pipeline as pl
import ports
from machines.ultra20 import ports as up

from machines.mon_t119 import model as mon
from machines.p5550q import rear
from machines import paint, place
from machines.set_p5550q import art as print_art
from machines.set_p5550q import kbd
from machines.set_p5550q import mouse as mice
from machines.table_es40 import model as table
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS_AT = (-34.0, 158.0)  # x from the table's middle, the unit's own middle from the front edge
MOUSE_AT = (268.0, 150.0)
GREEN = {"on": "#4be36a"}


def art(a):
    return print_art.art_set(a)


def materials(a):
    m = {
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/p5set_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/p5set_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=f"{a}/p5set_plates.png"),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.9),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}


def seats():
    """Places (mm) of the table and the display."""
    with open(f"{HERE}/../p5550q/spec.json") as f:
        units = {w["model"]: w for w in json.load(f)["with"]}
    out = {}
    for n in ("table_es40", "mon_t119"):
        x, y, z = units[n]["pos"]
        assert not units[n].get("rotY", 0), "the leads are laid for units that face straight forward"
        out[n] = geo.Vector((x * 1000, -z * 1000, y * 1000))
    return out


def usb_plug(m, arts, at):
    """Plug on its edge in a rear USB socket: (parts, where the cord leaves)."""
    x, z = at
    y = rear.REAR + 1.6
    return [geo.move(p, (x, y, z), (0, 90, 0)) for p in up.usb_plug(m, arts, 2.0, "cord")], geo.Vector((x, y + 46, z))


def video(m, at):
    """VGA plug on the display: (parts, end of its cord, its direction)."""
    parts = ports.dsub_plug(m, 0, 0, 0, 31.4, 15.6, 32, "plugblue", ports.DSUB[9][2], 7.0, 2.4, 10)
    for p in parts:
        geo.move(p, (mon.SOCKETS["vga"], mon.SOCKET_Y, mon.CEIL - 0.7), (-90, 0, 0))
    mon.lean(parts)
    turn = geo.Matrix.Rotation(math.radians(mon.TILT), 3, "X")
    about = geo.Vector(mon.AXIS)
    tip = geo.Vector((mon.SOCKETS["vga"], mon.SOCKET_Y, mon.CEIL - 0.7 - 47.0))
    return place(parts, at), about + turn @ (tip - about) + at, turn @ geo.Vector((0, 0, -1))


def leads(m, arts, kb_at, mouse_at, top):
    h, edge = top
    out = []
    v = geo.Vector
    # keyboard: back beside the display's foot, over the rear edge of the table, behind it and into the outer USB socket
    parts, tail = usb_plug(m, arts, rear.USB[0])
    out += parts
    k = v(kbd.CORD) + kb_at
    z = h + 2.2
    path = [(k.x, k.y - 1, k.z), (k.x, k.y + 14, k.z - 1), (k.x - 8, k.y + 40, z + 1.5), (k.x - 60, k.y + 80, z), (470, 40, z), (420, 190, z), (404, edge - 60, z), (398, edge - 12, z + 0.1),
            (396, edge + 3, z - 0.5), (393, edge + 10, h - 14), (386, edge + 16, h - 70), (350, 392, 560), (290, 430, 440), (210, 462, 352), (140, 470, 322), (94, 448, 330), (tail.x, tail.y + 26, tail.z - 3), (tail.x, tail.y, tail.z)]  # fmt: skip
    out.append(cord("cord", path, 2.0, m["cord"], 10, (3, 3, 4, 5, 5, 5, 4, 3, 4, 4, 5, 6, 6, 6, 6, 6, 5)))
    # mouse: to the right of the display, then behind the others
    parts, tail = usb_plug(m, arts, rear.USB[1])
    out += parts
    o = v(mice.CORD) + mouse_at
    z = h + 1.9
    path = [(o.x, o.y - 2, o.z), (o.x, o.y + 14, o.z - 1), (o.x + 4, o.y + 40, z + 2), (o.x + 2, 0, z), (o.x - 20, 160, z), (930, edge - 50, z), (900, edge - 12, z + 0.1),
            (892, edge + 3, z - 0.5), (884, edge + 10, h - 14), (862, edge + 15, h - 80), (740, 376, 540), (580, 392, 430), (420, 424, 360), (290, 468, 318), (180, 492, 306), (100, 474, 320), (tail.x, tail.y + 30, tail.z - 6), (tail.x, tail.y, tail.z)]  # fmt: skip
    out.append(cord("cord", path, 1.8, m["cord"], 10, (3, 3, 4, 4, 5, 4, 3, 4, 4, 5, 7, 7, 7, 6, 6, 6, 5)))
    # display: out of the plug, over the rear edge and down behind the tower to the graphics card
    parts, e, d = video(m, seats()["mon_t119"])
    out += parts
    x, sz = rear.VGA_X, rear.SLOTS[rear.CARD]
    face = rear.REAR + rear.RAISED
    out += ports.dsub_plug(m, x, sz, face, 31.4, 15.6, 32, "plugblue", ports.DSUB[9][2], 7.0, 2.4, 10)
    nose = face + 47
    r = 3.5
    a, b = v((516, edge + 18, 612)), v((478, edge + 27, 540))
    path = [e - d * 2, e + d * 14, (e.x - 3, e.y + 34, h + 40), (e.x - 10, e.y + 82, h + 27), (e.x - 16, e.y + 122, h + 24.5), (e.x - 26, edge - 14, h + 4.4), (e.x - 34, edge + 7, h + 0.5), (e.x - 44, edge + 14, h - 30),
            a, b, (420, 402, 430), (330, 440, 310), (230, 470, 210), (140, 476, 150), (80, 452, 126), (x, nose + 26, sz - 2), (x, nose - 1.5, sz)]  # fmt: skip
    out.append(cord("video", path, r, m["vcord"], 10, (3, 5, 5, 4, 5, 4, 5, 5, 5, 6, 7, 7, 7, 7, 6, 4)))
    core = ports.turned(
        "core",
        [
            (ports.circle(q, 14), y)
            for q, y in (
                (3.6, -24),
                (4.8, -23),
                (4.8, -16.5),
                (7.0, -16),
                (8.1, -15),
                (8.1, 15),
                (7.0, 16),
                (4.8, 16.5),
                (4.8, 23),
                (3.6, 24),
            )
        ],
        m["vcord"],
    )
    core.data.transform(v((0, 1, 0)).rotation_difference(b - a).to_matrix().to_4x4())
    out.append(geo.move(core, (a + b) / 2))
    return out


def build(a, arts):
    m = materials(a)
    at = seats()["table_es40"]
    h, front, edge = table.H, at.y - table.D / 2, at.y + table.D / 2
    kb_at = geo.Vector((at.x + KEYS_AT[0], front + KEYS_AT[1], h))
    mouse_at = geo.Vector((at.x + MOUSE_AT[0], front + MOUSE_AT[1], h))
    keys, mouse = kbd.keyboard(m, arts), mice.mouse(m, arts)
    cords = leads(m, arts, kb_at, mouse_at, (h, edge))
    for group in (keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place(keys, kb_at)
    place(mouse, mouse_at)
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (at.x, at.y, h - table.TOP - 0.7), m["plate"], 0, 1)
    return {
        "controls": gather({"keyboard": keys}, {f"lamp_{n}": GREEN for n in ("num", "caps", "scroll")}, {}),
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cords},
        "ground": paint(m["black"]), "far": lambda: place(kbd.far(m["black"]), kb_at) + place(mice.far(m["black"]), mouse_at), "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
