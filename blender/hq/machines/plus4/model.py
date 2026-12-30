"""Commodore Plus/4 (1984) for the station plus4, with the Commodore 1551 disk drive (shared/c1551.py) and the 1702 monitor
(commodore.py). All sizes and their sources, part by part: sources.md.

MEASURED   computer 335 W x 202 D x 65 H mm, drive 200 W x 374 D x 97 H mm, both secondary sources.

How the case comes apart (group "computer"):
  panel_top       the upper half with ribs, name strip and power light. Three screws under the rear ledge and two at the
                  front corners, all from below; then straight up, 120 mm.
  panel_keyboard  keys, function keys and cursor keys on their steel plate (group "keys"). Screwed to the inside of the
                  upper half: it rises with it, 120 mm.
The tray keeps all sockets and the front lip. The room for the main board is bay "computer".
"""

import geo
import pipeline as pl
from machines import paint, place
from machines.plus4 import art as plus4_art, case as plus4_case, keys as plus4_keys, rear as plus4_rear
from machines.shared import c1551

import commodore as cbm
import commodore_live as live

AT_PC, AT_MON, AT_DRIVE = (-70, -375, 3.6), (-70, -20, 0), (236, -110, 0)
PLUG = (-40, 195.5, 5.2)  # in the computer's frame


def art(a):
    return plus4_art.artwork(a, plus4_keys.key_list(), plus4_keys.top_size, plus4_keys.front_size, plus4_keys.f_sizes())


def materials(a):
    g = {"grain": a}
    m = cbm.materials(a)
    # a second material of the same name would miss its patch in the atlas
    return m | {n: pl.material(n, c, 0.55) for n, c in plus4_art.SWATCH.items() if n not in m} | {
        "case": pl.material("case", "#393837", 0.52, normal=0.2, **g),
        "fkey": pl.material("fkey", "#ffffff", 0.95, tex=f"{a}/plus4_keys.png"),
        "lamp4": pl.material("lamp4", "#4a1218", 0.4),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/plus4_keys.png", grain=a, normal=0.06),
    }


def build(a, arts):
    m = materials(a)
    top = plus4_case.upper(m, arts)
    base = plus4_case.tray(m, arts)
    base += plus4_rear.rear(m, arts, base[0]) + plus4_rear.sides(m, arts, base[0])
    keys = plus4_keys.keyboard(m, arts)
    for g in (top, base, keys):
        place(g, AT_PC)
    mon, glass = cbm.monitor1702(m, arts)
    place([*mon, glass], AT_MON)
    drive = place(c1551.drive(m, arts), AT_DRIVE)
    at = tuple(p + q for p, q in zip(AT_PC, PLUG, strict=True))
    plug = place(c1551.plug(m, arts), at)
    x, y, _ = AT_PC
    rest = [(at[0] - 33, at[1] + 122, 3.6), (at[0] - 8, at[1] + 138, 3.6), (at[0] + 60, at[1] + 130, 3.6), (x + 168, y + 336, 3.6), (x + 196, y + 380, 3.6), (x + 198, y + 440, 3.6), (AT_DRIVE[0] - 90, 128, 5)]
    wires = [*plug, *c1551.lead(m, at, AT_DRIVE, rest), *plus4_rear.video_lead(m, AT_PC, AT_MON)]
    for g in (top, base, keys, mon, drive, wires):
        cbm.swatch(g, arts["swatch"], m["flat"])

    def far():
        k = m["cream"]
        out = plus4_case.far_case(m)
        for x0, x1, r0, r1 in ((-152, 152, 0, 2), (-152, 133, 2, 3), (-152, 114, 3, 4), (-85, 85, 4, 5)):
            ys = [plus4_keys.YTOP - r * 18.9 for r in (r1, r0)]
            out.append(geo.loft("f", [geo.xy([(x0, ys[0]), (x1, ys[0]), (x1, ys[1]), (x0, ys[1])], lambda x, y, d=d: plus4_keys.field(y) + d) for d in (-3, 7.5)], k))
        return [*place(out, AT_PC), *place(cbm.far_monitor(m), AT_MON), *place(c1551.far(m), AT_DRIVE)]

    x, y, z = AT_PC
    controls = {
        "lamp_power": {"of": "computer", "parts": live.named(top, "lamp"), "at": (x - 134.6, y + 27.2, z + plus4_keys.field(27.2) - 0.7), "on": "#ff2348"},
        **c1551.controls(drive, AT_DRIVE),
        **live.controls_1702(mon, AT_MON),
    }
    return {
        "controls": controls,
        "groups": {"computer": base, "keys": [], "monitor": mon, "drive": drive, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"keys": (2048, 1024), "computer": (2048, 2048), "monitor": (1024, 1024)},
        "planar": {"keys": ("key", "fkey")},
        "panels": {
            "panel_top": {"of": "computer", "parts": top, "pivot": (x, y + 100, z + 20), "move": (0, 0, 120), "order": 1},
            "panel_keyboard": {"of": "keys", "parts": keys, "pivot": (x, y + 70, z + 20), "move": (0, 0, 120), "order": 1},
        },
        "bays": {"computer": ((x - 138, y + 40, z + 3.2), (x + 138, y + 156, z + 13))},
    }


from machines.plus4.open import open_art, open_kit  # noqa: E402,F401
