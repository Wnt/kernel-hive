"""Keyboard, mouse and signal leads of the ICL TeamServer Hi, a unit beside the cabinet, so that the closed and the open cabinet stay as they are.

The keyboard is ICL's own. No ICL mouse was found: Compaq's M-S34 of the Deskpro 2000 set, a plain two-button PS/2 mouse, stands in for it,
without the maker's name (sources.md). The leads run through the cabinet's rear opening to their sockets, which look upwards inside; there one sees them when it is open.
Mains cords are left out. Frame: that of the cabinet (origin on the floor under its middle, front -Y, millimetres).
"""

import json
import os

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.dp2000 import mouse as rodent
from machines.icl import layout as lay
from machines.icl_mon import model as mon
from machines.icl_set import art as print_art
from machines.icl_set import keys
from machines import paint, place
from machines.table_es40 import model as table
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS_AT = (-70.0, 10.0)  # keyboard: x from the table's middle, front edge from the table's front edge
MOUSE_AT = (238.0, 60.0)
LAMPS = {f"lamp_{n}": {"on": "#6fdc4a"} for n in ("num", "caps", "scroll")}
# where the leads pass the cabinet's rear plate: x, z, radius
WAYS = {"video": (96.0, 553.5, 3.9), "keys": (72.0, 552.4, 2.3), "mouse": (58.0, 551.8, 1.9)}


def art(a):
    return print_art.art_set(a)


def seats():
    """Places (mm) of the table and the display, from the "with" list of icl/spec.json."""
    with open(f"{HERE}/../icl/spec.json") as f:
        units = {w["model"]: w for w in json.load(f)["with"]}
    out = {}
    for n in ("table_es40", "icl_mon"):
        x, y, z = units[n]["pos"]
        out[n] = geo.Vector((x * 1000, -z * 1000, y * 1000))
    return out


def materials(a):
    g = {"grain": a}
    m = {
        "kcase": pl.material("kcase", "#cfc9ba", 0.58, normal=0.28, **g),
        "blue": pl.material("blue", "#626990", 0.55, normal=0.2, **g),
        "mcase": pl.material("mcase", "#cfcabb", 0.42, normal=0.07, **g),
        "key": pl.material("key", "#d6d1c6", 0.55, tex=f"{a}/icl_set_keys.png"),
        "keydark": pl.material("keydark", "#a39d95", 0.55, tex=f"{a}/icl_set_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/icl_set_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/icl_set_prints.png"),
    }
    m["plate"] = m["print"]
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.PAINT.items()}


def mouse(m, arts):
    """The stand-in without its name."""
    return [
        *rodent.lower(m),
        rodent.button(m, 1),
        rodent.button(m, -1),
        rodent.palm(m),
        *rodent.liners(m),
        *rodent.underside(m, arts),
    ]


def leads(m, kb_at, mouse_at, screen, h, edge):
    """Three leads over the table's rear edge, a slack loop, and up into the opening. `edge`: y of the table's rear edge."""
    face = lay.REAR + lay.AT[1]
    v, c = m["vcable"], m["cable"]

    def end(n):
        x, z, _ = WAYS[n]
        y = edge + {"keys": 14, "mouse": 6, "video": 24}[n]
        return [
            (x + 9, y + 12, z + lay.AT[2] - 3),
            (x, face + 13, z + lay.AT[2] + 0.4),
            (x, face - 1.5, z + lay.AT[2]),
            (x, face - 40, z + lay.AT[2] + 0.4),
        ]

    def inside(at, ln, back):
        """From the opening, under the shelf, down into the plug on the socket `at`."""
        x, y, z = at
        y, z = y + lay.AT[1], z + lay.AT[2]
        return [(x + 12, y + back * 0.45, z + ln + 16), (x + 2, y + 7, z + ln + 11), (x, y, z + ln - 1)]

    out = []
    for (x, y, z), col, vga in (
        (lay.VGA, "vcable", True),
        (lay.KEYS_IN, "cable", False),
        (lay.MOUSE_IN, "cable", False),
    ):
        plug = (
            ports.dsub_plug(m, y, x, z, 31.4, 15.0, 26, col, ports.DSUB[9][2], 8.0, 2.4, 8)
            if vga
            else ports.minidin_plug(m, y, x, z, col, 18)
        )
        for ob in plug:  # built looking to the rear, turned to stand on a socket that looks up
            ob.data.transform(geo.Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        out += place(plug, lay.AT)
    k = geo.Vector(keys.CORD) + kb_at
    z = h + 2.3
    out.append(cord("cord", [(k.x, k.y + 5, k.z), (k.x, k.y + 26, z + 5), (k.x + 12, k.y + 60, z), (846, 10, z), (862, 150, z), (842, edge - 50, z), (830, edge - 12, z + 0.1), (826, edge + 3, z - 0.4),
                             (820, edge + 11, h - 14), (790, edge + 18, h - 90), (680, edge + 24, 470), (520, edge + 28, 380), (360, edge + 30, 390), (220, edge + 32, 460), *end("keys"), *inside(lay.KEYS_IN, 28, 60)],
                    2.3, c, 10, (3, 4, 4, 5, 5, 3, 4, 4, 5, 6, 7, 7, 7, 7, 6, 5, 4, 5, 3, 3)))  # fmt: skip
    o = geo.Vector(rodent.MEXIT) + mouse_at
    z = h + 1.9
    out.append(cord("cord", [(o.x, o.y - 3, o.z), (o.x + 1, o.y + 26, z + 4), (o.x + 6, o.y + 70, z), (1006, 20, z), (1000, 160, z), (950, edge - 50, z), (930, edge - 12, z + 0.1), (925, edge + 3, z - 0.4),
                             (918, edge + 10, h - 14), (880, edge + 15, h - 100), (740, edge + 18, 440), (550, edge + 20, 345), (370, edge + 21, 352), (215, edge + 24, 440), *end("mouse"), *inside(lay.MOUSE_IN, 28, 48)],
                    1.9, c, 10, (3, 4, 4, 5, 5, 3, 4, 4, 5, 6, 7, 7, 7, 7, 6, 5, 4, 5, 3, 3)))  # fmt: skip
    bx, by, bz = mon.BOOT
    e = geo.Vector((bx, by - mon.FOOT_Y, bz + mon.STAND)) + screen
    out.append(cord("video", [(e.x, e.y + 22, e.z), (e.x, e.y + 36, e.z - 1), (e.x - 4, edge + 8, e.z - 26), (e.x - 12, edge + 26, h - 20), (e.x - 40, edge + 32, h - 110), (600, edge + 38, 500),
                              (480, edge + 40, 425), (350, edge + 41, 420), (225, edge + 43, 480), *end("video"), *inside(lay.VGA, 42, 150)],
                    3.9, v, 10, (3, 5, 6, 6, 6, 7, 7, 7, 7, 6, 5, 4, 5, 3, 3)))  # fmt: skip
    return out


def build(a, arts):
    m = materials(a)
    where = seats()
    at = where["table_es40"]
    h, front, edge = table.H, at.y - table.D / 2, at.y + table.D / 2
    kb_at = geo.Vector((at.x + KEYS_AT[0], front + KEYS_AT[1] + keys.CD / 2, h + 0.7))
    mouse_at = geo.Vector((at.x + MOUSE_AT[0], front + MOUSE_AT[1] + rodent.HALF, h))
    board, rat = keys.keyboard(m, arts), mouse(m, arts)
    cords = leads(m, kb_at, mouse_at, where["icl_mon"], h, edge)
    for group in (board, rat, cords):
        cbm.swatch(group, arts["swatch"], m["print"])
    place(board, kb_at)
    place(rat, mouse_at)
    working = gather({"keyboard": board}, LAMPS, {})
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (at.x, at.y, h - table.TOP - 0.7), m["kcase"], 0, 1)

    def far():
        return place(keys.far(m["kcase"]), kb_at) + place(rodent.mouse_far(m["kcase"]), mouse_at)

    return {
        "controls": working,
        "groups": {"keyboard": board, "mouse": rat, "cables": cords},
        "ground": paint(m["kcase"]), "far": far, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
