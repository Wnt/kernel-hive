"""Compaq Deskpro 386s/20 (model 2535) desk set for the stations xenix, os213 and linux012: system unit,
420SC colour display, Enhanced Keyboard, green-button Microsoft Mouse and their cords.
Desk frame: origin at the desk-top centre, front -Y, millimetres. Sources: deskpro386.sources.md.

How the unit opens, in this order (the cover off and the bare chassis: photo M/10):
  1 panel_screws    the three knurled screws at the rear come out backwards, 8 mm; on the machine they stay captive
    panel_leads     the video cable, and the mouse's plug and cord, are pulled straight out backwards, 500 mm;
    panel_mouse     the mouse goes with its cord
  2 panel_keyboard  the keyboard is moved aside to the right, 600 mm, out of the way of the cover;
    panel_kcord     its cord and plug go with it
  3 panel_cover     front moulding, skirt and sheet cover, one assembly, slide 400 mm straight forward, clear of the drives;
    panel_monitor   the display stands on the cover and rides with it
The drive fronts, the power switch on its bracket (ESTIMATE) and the rear moulding stay on the chassis.
"""

import sys

import commodore as cbm
import geo
import panels
import pipeline as pl

from machines import deskpro386_art as print_art
from machines import deskpro386_desk as desk
from machines import deskpro386_kbd as kbd
from machines import deskpro386_live as live
from machines import deskpro386_monitor as mon
from machines import deskpro386_rear as rear
from machines import deskpro386_unit as unit
from machines import paint, place

UNIT = (-30, -125, unit.FOOT)
MON = (UNIT[0] + 6, UNIT[1] + 36, UNIT[2] + unit.H)
KEYS = (-40, UNIT[1] - 34 - kbd.CD / 2, 0)
MOUSE = (252, UNIT[1] - 120, 0)
BACK, ASIDE, SLIDE = (0, 500, 0), (600, 50, 0), (0, -400, 0)  # leads and mouse, keyboard, cover with the display on it


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#cfc6b1", 0.6, normal=0.4, **g),
        "paint": pl.material("paint", "#c3beb1", 0.6, normal=0.35, **g),
        "mon": pl.material("mon", "#cbc6b8", 0.58, normal=0.35, **g),
        "drive": pl.material("drive", "#7f7c70", 0.6, normal=0.3, **g),
        "trim": pl.material("trim", "#73766c", 0.48, normal=0.3, **g),
        "zinc": pl.material("zinc", "#d6d9db", 0.4, 0.3),
        "strip": pl.material("strip", "#d8d6d3", 0.45, 0.1),
        "steel": pl.material("steel", "#c2c3c2", 0.32, 0.9),
        "key": pl.material("key", "#d0cab9", 0.55, tex=f"{a}/dp_keys.png"),
        "keydark": pl.material("keydark", "#7a776a", 0.55, tex=f"{a}/dp_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dp_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/dp_plates.png"),
        "badge": pl.material("badge", "#ffffff", 0.38, tex=f"{a}/dp_badges.png"),
        "screen": pl.material("screen", "#1a1f1f", 0.12),
        "tube": pl.material("tube", "#1c2221", 0.12),
    }
    m["print"], m["bright"] = m["plate"], m["zinc"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def far_solids(m):
    k, h, w = m["case"], unit.H, unit.W / 2

    def lp(w, z0, z1, r, y):
        return geo.xz(geo.rrect(w, z1 - z0, r, 2, 0, (z0 + z1) / 2), y)

    box = geo.loft(
        "f",
        [
            lp(393, 28, h - 9, 1.5, 0),
            lp(398, 23, h - 2.6, 4, 2.6),
            lp(401, unit.Z0, h, 5, 9),
            lp(401, unit.Z0, h, 5, 370),
        ],
        k,
    )
    # the rear moulding in one piece, so that no joint crosses the ports and the slots
    n, lo = 194.5, 24.0
    edge = [(n, 8), (n, lo), (w, lo), (w, h), (-w, h), (-w, lo), (-n, lo), (-n, 8)]
    back = geo.prism("f", edge, "y", 366, rear.FACE, k)
    under = geo.box("f", (374, 355, 16), (0, 188, 6), k, 0)
    unit.shed(box, lambda c, v: v.y > 0.9 or v.z < -0.9)
    unit.shed(back, lambda c, v: v.y < -0.9 or v.z < -0.9)
    unit.shed(under, lambda c, v: abs(v.z) > 0.9 or v.y > 0.9)
    feet = [
        unit.shed(geo.cylinder("f", 17.5, -unit.FOOT, 8, "z", k, (fx, fy), 6), lambda c, v: abs(v.z) > 0.9)
        for fx in (-162, 162)
        for fy in (43, 335)
    ]
    out = place([box, back, under, *feet], UNIT)
    return out + place(mon.far(k), MON) + place(kbd.far(k), KEYS) + place(desk.far(k), MOUSE)


def build(a, arts):
    m = materials(a)
    cover = unit.bezel(m, arts) + unit.cover(m)
    screws = rear.thumbscrews(m)
    body = unit.base(m, arts) + unit.drives(m) + unit.switch(m, arts) + rear.panel(m, arts)
    body.append(geo.box("fill_core", (366, 300, 118), (0, 190, 12), m["void"], 0))
    parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts)
    pointer = desk.mouse(m, arts)
    kcord, mcord, video = desk.cords(m, UNIT, MON, KEYS, MOUSE)
    leads = [*mcord, *video]
    for group in (cover, screws, body, parts, keys, pointer, kcord, leads):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*cover, *screws, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(pointer, MOUSE)
    x, y, z = UNIT
    # the border of the tube stays in `groups` for near and far; the case that opens carries it on the panel
    opens, edge = "--case" in sys.argv, parts[-1]
    if opens:  # the picture rides with the display
        glass["group"], glass["order"], glass["deg"] = "monitor", 3, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(SLIDE, 0.001)
    at = {"pivot": (x, y, 75)}
    back, aside, off = ({**at, "move": v, "order": n} for n, v in ((1, BACK), (2, ASIDE), (3, SLIDE)))
    fd = tuple(a + b for a, b in zip(UNIT, unit.FD_AT, strict=True))
    return {
        "controls": live.controls({"system": [*body, *cover], "monitor": parts, "keyboard": keys}, fd),
        "groups": {"system": body, "monitor": [] if opens else [edge], "keyboard": [], "mouse": [], "cables": []},
        "glass": glass, "ground": paint(m["paint"]), "far": lambda: far_solids(m), "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_screws": {"of": "system", "parts": screws, "pivot": (x, y + rear.FACE, 75), "move": (0, 8, 0), "order": 1},
            "panel_leads": {"of": "cables", "parts": leads, **back},
            "panel_mouse": {"of": "mouse", "parts": pointer, **back},
            "panel_keyboard": {"of": "keyboard", "parts": keys, **aside},
            "panel_kcord": {"of": "cables", "parts": kcord, **aside},
            "panel_cover": {"of": "system", "parts": cover, **off},
            "panel_monitor": {"of": "monitor", "parts": parts if opens else parts[:-1], **off},
        },
        "bays": {"system": ((x - 180, y + 30, z + 14), (x + 180, y + 340, z + 134))},
    }  # fmt: skip


from machines.deskpro386_open import open_art, open_kit  # noqa: E402, F401
