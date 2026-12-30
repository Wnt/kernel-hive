"""Keyboard, mouse and leads of the Onyx2, as a unit beside the rack, so that the closed and the open rack stay as they are.
Granite keyboard and oval mouse are those of the Octane, sold in the same years; their models are octane/input.py. The leads end in
the primary sockets of the rack's I/O panel ("on the right side", SGI's guide) and in the first 13W3 socket of the DG5 board.

Frame: that of the rack (origin on the floor under its middle, front -Y, millimetres). Table and monitor stand as onyx2/spec.json says."""

import json
import os

import geo
import pipeline as pl

from machines import paint, place
from machines.octane import input as octane_input, model as octane
from machines.onyx2 import model as onyx2
from machines.set_onyx import model as set_onyx
from machines.table_onyx import model as table_onyx
from machines.deskproen.kit import cord
from machines.onyx2.rear import GX, IO, Y

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS_AT, MOUSE_AT = (-25.0, 120.0), (285.0, 95.0)  # from the table's middle and front edge
VIDEO = (32.0, 263.4, 197.0)  # the monitor's 13W3 socket, from the middle of its foot


def art(a):
    return octane.art(a)


def units():
    with open(f"{HERE}/../onyx2/spec.json") as f:
        at = {w["model"]: w for w in json.load(f)["with"]}
    out = []
    for n in ("table_onyx", "mon_20d11"):
        x, y, z = at[n]["pos"]
        assert not at[n]["rotY"], "the leads are laid for units that face straight forward"
        out.append(geo.Vector((x * 1000, -z * 1000, y * 1000)))
    return out


def sockets():
    """Primary keyboard and mouse socket and the first 13W3 of the rack: x, face, z."""
    face = Y + onyx2.AT[1]
    x = lambda u: IO[0] + (IO[1] - IO[0]) * u / 228  # noqa: E731
    z = IO[3] - (IO[3] - IO[2]) * 341 / 490
    return (x(145), face + 2.3, z), (x(188), face + 2.3, z), (GX(341) - 13, face + 3.1, 1722.0)


def w3_on_end(m, x, y, z):
    plug = set_onyx.w3plug(m, 0, 0, 0)
    for p in plug:
        geo.move(p, (0, 0, 0), (0, -90, 0))
        geo.move(p, (x, y, z))
    return plug


def leads(m, kb_at, mouse_at, mon, h, edge):
    ks, ms, vs = sockets()
    out = []

    def lead(pts, rad, n=7, step=20, c="cable"):
        pers = [max(3, min(7, round((geo.Vector(b) - geo.Vector(a)).length / step))) for a, b in zip(pts, pts[1:], strict=False)]
        ob = cord("lead", pts, rad, m[c], n, pers)
        for v in ob.data.vertices:
            v.co.z = max(v.co.z, 0.1)
        out.append(ob)

    for i, ((sx, sy, sz), (x, y, z), rad) in enumerate(((ks, (kb_at.x + 10, kb_at.y + octane_input.KR + 4, h + 12), 2.4), (ms, (mouse_at.x, mouse_at.y + octane_input.ML / 2 + 6, h + 9.5), 2.0))):
        out.extend(set_onyx.dinplug(m, sx, sz, sy))
        t, tail, o = h + rad, sy + 28, 14.0 * i
        way = [(x, y - 3, z), (x, y + 10, z - 4), (x - 2, y + 40, t)]
        if i:  # the mouse has slack beside the monitor
            way += [(x + 26, y + 120, t), (x + 70, y + 190, t), (x + 40, y + 300, t), (tab_side(mon) + 20, edge - 150, t)]
        else:
            way += [(x - 60, y + 74, t), (tab_side(mon) - 30, y + 130, t), (tab_side(mon) - 30, edge - 150, t)]
        e = way[-1][0]
        way += [(e, edge - 20, t), (e, edge + 2, h), (e, edge + 12, h - 16), (e, edge + 16, h - 100), (e - 8, edge + 26, 330), (e - 16, edge + 44, 120), (e - 30, edge + 70, 36), (e - 56, edge + 100, rad)]
        way += [(e - 130, edge + 170, rad), (470, 548 + o, rad), (330, 566 + o, rad), (120, 572 + o, rad), (sx + 40, 566 + o, rad), (sx + 6, 556 + o, 30), (sx, 540 + o, 110), (sx - 3 - o, 505 + o, 330), (sx - 2, tail + 50 + o, 500), (sx, tail + 30, sz - 42), (sx, tail + 20, sz - 10), (sx, tail - 1, sz)]
        lead(way, rad)
    x, y, z = mon + geo.Vector(VIDEO)
    out.extend(set_onyx.w3plug(m, x, z, y + 1))
    vx, vy, vz = vs
    out.extend(w3_on_end(m, vx, vy, vz))
    r, a, tail = 4.4, y + 41, vy + 40
    lead([(x, a - 1, z), (x, a + 14, z - 3), (x, a + 30, z - 24), (x, a + 34, z - 70), (x - 2, a + 34, h - 30), (x - 6, a + 38, 440), (x - 14, a + 50, 170), (x - 30, a + 76, 50), (x - 60, a + 110, r), (x - 200, 470, r),
          (640, 560, r), (480, 608, r), (330, 616, r), (210, 604, r), (158, 580, 12), (150, 566, 70), (152, 540, 300), (158, 530, 700), (154, 520, 1100), (vx + 24, 506, 1480), (vx + 6, tail + 40, vz - 90), (vx, tail + 26, vz - 24), (vx, tail + 14, vz - 3), (vx, tail - 1, vz)], r, 9, 26, "video")  # fmt: skip
    return out


def tab_side(mon):
    """x of the leads' way past the monitor's foot, on the side of the rack."""
    return mon.x - 215.0


def build(a, arts):
    m = octane.materials(a)
    m["video"] = pl.material("video", "#a3a29b", 0.5)
    tab, mon = units()
    h, front, edge = table_onyx.H, tab.y - table_onyx.D / 2, tab.y + table_onyx.D / 2
    kb_at = geo.Vector((tab.x + KEYS_AT[0], front + KEYS_AT[1], h))
    mouse_at = geo.Vector((tab.x + MOUSE_AT[0], front + MOUSE_AT[1], h))
    keys = place(octane.fold(octane_input.keyboard(m, arts), m, arts), kb_at)
    pointer = place(octane.fold(octane_input.mouse(m), m, arts), mouse_at)
    cords = octane.fold(leads(m, kb_at, mouse_at, mon, h, edge), m, arts)
    for o in keys:  # the lamps belong to the rack's own controls, and this unit has none
        if "control" in o:
            del o["control"]
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table_onyx.W, table_onyx.D, table_onyx.TOP), (tab.x, tab.y, h - table_onyx.TOP - 0.7), m["gran"], 0, 1)
    return {"groups": {"keyboard": keys, "mouse": pointer, "cables": cords}, "ground": paint(m["gran"]), "noao": ("cables",), "far_size": 1024,
            "far": lambda: place(octane_input.far(m), kb_at) + place(octane_input.far_mouse(m), mouse_at), "ao_size": {"keyboard": (1024, 1024), "mouse": (512, 512)}}  # fmt: skip
