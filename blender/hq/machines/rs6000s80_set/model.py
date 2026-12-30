"""Keyboard, mouse and leads of the console beside the RS/6000 S80, a unit of its own. IBM sold the S80 with a black 101-key keyboard and a
black three-button mouse; both are built after IBM's photos of the RS/6000 workstations of the same years (rs6000s80/kbd.py). The leads run
along the floor to the first I/O rack, where the rack's own model takes them up to the primary drawer. Their route is ESTIMATE.

Frame: that of the row (rs6000s80/model.py). The places of the table and the display are read from rs6000s80/spec.json.
"""

import json
import os

import commodore as cbm
import geo
import pipeline as pl
from machines.ultra20 import ports as up

from machines.mon_p260 import model as mon
from machines import paint, place
from machines.rs6000s80 import kbd as desk
from machines.rs6000s80 import setart as print_art
from machines.set_p5550q import mouse as mice
from machines.table_es40 import model as table
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS_AT = (-20.0, 158.0)  # x from the table's middle, the unit's own middle from the front edge
MOUSE_AT = (276.0, 120.0)
GREEN = {"on": "#4be36a"}
ENTRY = (250.0, 408.0, 46.0)  # under the first I/O rack


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/s80set_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/s80set_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=f"{a}/s80set_plates.png"),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.9),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}


def seats():
    with open(f"{HERE}/../rs6000s80/spec.json") as f:
        units = {w["model"]: w["pos"] for w in json.load(f)["with"]}
    return {n: geo.Vector((x * 1000, -z * 1000, y * 1000)) for n, (x, y, z) in units.items()}


def run(x, i, edge, h, r):
    """From the rear edge of the table to the floor, behind the system rack and in under the I/O rack."""
    ex, ey, ez = ENTRY
    v = 566 + 11 * i
    return [(x, edge - 14, h + r), (x - 3, edge + 4, h - 1), (x - 6, edge + 11 + 2 * i, h - 26), (x - 14, edge + 16 + 3 * i, h - 150), (x - 60, edge + 34, 330), (x - 110, edge + 80, 90), (x - 150, edge + 160, r + 3), (1330 - 26 * i, v - 60, r + 0.6), (1120 - 20 * i, v, r + 0.6),
            (760, v + 5, r + 0.6), (430 + 10 * i, v, r + 0.6), (300 + 9 * i, v - 46, r + 0.6), (ex + 9 * i, ey + 50, r + 3), (ex + 9 * i, ey, ez), (ex + 9 * i, ey - 3, 98)]  # fmt: skip


PERS = (3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 4, 4, 3)


def leads(m, at, kb_at, mouse_at):
    v = geo.Vector
    h, edge = table.H, at["table_es40"].y + table.D / 2
    x0 = at["table_es40"].x
    out = []
    k, z = v(desk.CORD) + kb_at, h + 2.2
    # the lead leaves at the right of the keyboard's rear edge and passes in front of the display's foot, under its chin
    y1 = at["mon_p260"].y - 156
    path = [(k.x, k.y + 4, k.z), (k.x, k.y + 16, k.z - 1), (k.x - 6, k.y + 32, z + 2), (k.x - 40, y1, z), (x0 - 190, y1 + 10, z), (x0 - 262, edge - 110, z)]  # fmt: skip
    out.append(cord("cord", path + run(x0 - 270, 0, edge, h, 2.0), 2.0, m["cord"], 8, (3, 3, 4, 5, 5, 4, *PERS)))
    o, z = v(mice.CORD) + mouse_at, h + 1.9
    path = [(o.x, o.y - 2, o.z), (o.x, o.y + 14, o.z - 1), (o.x + 4, o.y + 40, z + 2), (o.x + 2, at["table_es40"].y + 30, z), (o.x - 30, edge - 120, z)]  # fmt: skip
    out.append(cord("cord", path + run(x0 + 170, 1, edge, h, 1.8), 1.8, m["cord"], 8, (3, 3, 4, 4, 4, *PERS)))
    parts, e = video(m, at["mon_p260"])
    path = [(e.x, e.y - 2, e.z), (e.x, e.y + 12, e.z - 3), (e.x - 2, e.y + 24, e.z - 40)]
    out += [*parts, cord("video", path + drop(e, h), 3.5, m["vcord"], 9, (3, 5, 5, 4, 4, 5, 5, 5, 4, 4, 3))]
    return out


def video(m, at):
    """DVI plug on the display: (parts, end of its cord)."""
    x, y, z = mon.SOCKETS["dvi"], mon.REAR + 1.4 - mon.FOOT_Y, mon.SOCKET_Z
    parts = [geo.move(p, (x, y, z)) for p in up.dvi_plug(m, 1.8, "vcord")]
    return place(parts, at), at + geo.Vector((x, y + 58, z))


def drop(e, h):
    """The display's rear stands out over the edge of the table: its lead hangs clear of the edge to the floor."""
    ex, ey, ez = ENTRY
    r, i, v = 3.5, 2, 588
    return [(e.x - 8, e.y + 26, h - 60), (e.x - 40, e.y + 34, 330), (e.x - 80, e.y + 70, 90), (e.x - 130, e.y + 150, r + 3), (1090, v, r + 0.6), (760, v + 5, r + 0.6), (320, v - 46, r + 0.6), (ex + 9 * i, ey, ez), (ex + 9 * i, ey - 3, 98)]  # fmt: skip


def build(a, arts):
    m = materials(a)
    at = seats()
    t = at["table_es40"]
    front = t.y - table.D / 2
    kb_at = geo.Vector((t.x + KEYS_AT[0], front + KEYS_AT[1], table.H))
    mouse_at = geo.Vector((t.x + MOUSE_AT[0], front + MOUSE_AT[1], table.H))
    keys, mouse = desk.keyboard(m, arts), desk.mouse(m, arts)
    cords = leads(m, at, kb_at, mouse_at)
    for group in (keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place(keys, kb_at)
    place(mouse, mouse_at)
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (t.x, t.y, table.H - table.TOP - 0.7), m["plate"], 0, 1)
    return {
        "controls": gather({"keyboard": keys}, {f"lamp_{n}": GREEN for n in ("num", "caps", "scroll")}, {}),
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cords},
        "ground": paint(m["black"]), "far": lambda: place(desk.far(m["black"]), kb_at) + place(mice.far(m["black"]), mouse_at), "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
