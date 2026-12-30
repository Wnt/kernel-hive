"""Keyboard, mouse and leads of the console place beside the AlphaServer GS320, as a unit of its own.

The same stand-ins as on the ES40's table: Compaq's PS/2 keyboard and M-S69 mouse of the Deskpro EN set, built by its functions. The
three leads go over the table's rear edge to the floor and under the side panel into the power cabinet, where the PCI box with the
keyboard, mouse and graphics sockets stands. Their route is ours (sources.md).

Frame: that of the GS320 (origin on the floor under the middle of the row, front -Y, millimetres). The places of the table and the
monitor are read from gs320/spec.json."""

import json
import os

import commodore as cbm
import geo

from machines.deskproen import model as dp
from machines.deskproen import desk
from machines.deskproen import live
from machines import paint, place
from machines.set_es40 import model as set_es40
from machines.set_es40 import art as print_art
from machines.table_es40 import model as table
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
END = 870.0  # x where the leads end, out of sight under the power cabinet


def art(a):
    return print_art.art_set(a)


def seats():
    """Desk places (mm) of the table and the monitor, from the "with" list of gs320/spec.json."""
    with open(f"{HERE}/../gs320/spec.json") as f:
        units = {w["model"]: w for w in json.load(f)["with"]}
    out = {}
    for n in ("table_es40", "mon_mv540"):
        x, y, z = units[n]["pos"]
        assert not units[n].get("rotY", 0), "the leads are laid for units that face straight forward"
        out[n] = geo.Vector((x * 1000, -z * 1000, y * 1000))
    return out


def fall(x, edge, h, r, y):
    """From the table's rear edge at x down to the floor and to the left under the cabinet, `y` behind the middle of the row."""
    return [
        (x - 4, edge + 11, h - 14),
        (x - 10, edge + 19, h - 80),
        (x - 22, edge + 24, 420),
        (x - 30, edge + 30, 140),
        (x - 52, edge + 38, 26),
        (x - 110, (edge + 38 + y) / 2, r + 0.4),
        (1220, y, r + 0.3),
        (1080, y, r + 0.3),
        (960, y - 6, r + 0.3),
        (END, y - 8, r + 0.3),
    ]


def lay(name, pts, r, mat):
    return cord(name, pts, r, mat, 8, [4] * (len(pts) - 1))


def leads(m, kb_at, mouse_at, monitor, tab):
    h, edge = table.H, tab.y + table.D / 2
    c = m["cable"]
    out = []
    k, z, x = geo.Vector(desk.CORD) + kb_at, h + 2.3, tab.x - 290
    out.append(
        lay(
            "cord",
            [
                (k.x, k.y + 12, k.z),
                (k.x, k.y + 34, z + 3),
                (k.x - 2, k.y + 70, z),
                (x + 6, tab.y + 60, z),
                (x, edge - 60, z),
                (x, edge - 14, z + 0.1),
                (x, edge + 3, z - 0.4),
                *fall(x, edge, h, 2.3, 120.0),
            ],
            2.3,
            c,
        )
    )
    o, z, x = geo.Vector(desk.MCORD) + mouse_at, h + 1.9, tab.x + 150
    out.append(
        lay(
            "cord",
            [
                (o.x, o.y - 2, o.z),
                (o.x, o.y + 24, z + 3),
                (o.x - 6, o.y + 60, z),
                (tab.x + 210, tab.y + 40, z),
                (tab.x + 190, tab.y + 190, z),
                (x + 14, edge - 50, z),
                (x, edge - 12, z + 0.1),
                (x - 2, edge + 3, z - 0.4),
                *fall(x - 2, edge, h, 1.9, 146.0),
            ],
            1.9,
            c,
        )
    )
    e, d = set_es40.boot(m)
    e = e + monitor
    x = e.x - 30
    out.append(
        lay(
            "video",
            [
                e - d * 3,
                e + d * 16,
                (e.x - 12, edge - 13, h + 20),
                (x, edge + 10, h + 2),
                *fall(x, edge + 6, h - 20, 3.9, 178.0),
            ],
            3.9,
            m["vcable"],
        )
    )
    return out


def build(a, arts):
    m = dp.materials(a)
    at = seats()
    tab = at["table_es40"]
    h, front = table.H, tab.y - table.D / 2
    kb_at = geo.Vector((tab.x + set_es40.KEYS_AT[0], front + set_es40.KEYS_AT[1], h))
    mouse_at = geo.Vector((tab.x + set_es40.MOUSE_AT[0], front + set_es40.MOUSE_AT[1], h))
    keys, mouse = desk.keyboard(m, arts), desk.mouse(m, arts)
    cords = leads(m, kb_at, mouse_at, at["mon_mv540"], tab)
    for group in (keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place(keys, kb_at)
    place(mouse, mouse_at)
    working = gather({"keyboard": keys}, {n: live.LAMPS[n] for n in ("lamp_num", "lamp_caps", "lamp_scroll")}, {})
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (tab.x, tab.y, h - table.TOP - 0.7), m["shell"], 0, 1)

    def far():
        return place(desk.far(m["shell"]), kb_at) + place(desk.far_mouse(m["shell"]), mouse_at)

    return {
        "controls": working,
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cords},
        "ground": paint(m["shell"]), "far": far, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
