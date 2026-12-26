"""Gateway 2000 P5-133 desk set for the stations win95, tinycore, slackware and magiccap: tower (model BATC), Vivitron 1572
colour display, AnyKey keyboard 2194002, Microsoft Mouse 2.0 and their cables. Desk frame: origin at the desk-top centre, front -Y,
millimetres.

How the tower opens, in this order:
  1 panel_leads    keyboard, mouse and video leads are unplugged and leave the picture: they sink out of sight below the desk
  2 panel_screws   the two screws left in the cover's rear flange come out backwards, 490 mm, clear of the cover's way
  3 panel_bezel    front moulding unclips forward, 40 mm, short of the mouse; blank covers, fillers and strips stay on the chassis
  4 panel_cover    U-shaped cover (top, left side, bottom) slides straight back, 430 mm. No photo shows the real direction
The right side, the rear wall and the drives stay on the chassis.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import gateway_art as print_art
from machines import gateway_cables as leads
from machines import gateway_case as case
from machines import gateway_kbd as kbd
from machines import gateway_live as live
from machines import gateway_monitor as mon
from machines import gateway_mouse as mouse
from machines import gateway_rear as rear
from machines import paint, place

TOWER = (318, -190, 0)
MON = (-62, -150, 0)
KEYS = (-62, -272, 0)
MOUSE = (256, -296, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#cbc9bd", 0.58, normal=0.35, **g),
        "paint": pl.material("paint", "#d0d0c8", 0.5, normal=0.25, **g),
        "mon": pl.material("mon", "#d0ccbe", 0.56, normal=0.3, **g),
        "shield": pl.material("shield", "#d9d5c9", 0.42, 0.35),
        "steel": pl.material("steel", "#c2c2be", 0.32, 0.9),
        "key": pl.material("key", "#d6d2c5", 0.55, tex=f"{a}/gw_keys.png"),
        "keydark": pl.material("keydark", "#8f8e86", 0.55, tex=f"{a}/gw_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/gw_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/gw_plates.png"),
        "screen": pl.material("screen", "#1d2224", 0.1),
        "tube": pl.material("tube", "#1d2224", 0.1),
    }
    m["bare"] = pl.material(
        "bare", "#ffffff", 0.55, tex=f"{a}/gw_plates.png"
    )  # plate without the baked shade: see gateway_live.py
    m["bare"]["noao"] = 1
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def far_solids(m):
    k = m["case"]
    return place(case.far(k), TOWER) + place(mon.far(k), MON) + place(kbd.far(k), KEYS) + place(mouse.far(k), MOUSE)


def build(a, arts):
    m = materials(a)
    bezel = case.bezel(m, arts)
    cover = case.cover(m) + rear.flange_holes(m)
    screws = rear.cover_screws(m, arts)
    body = case.chassis(m, arts) + case.fillers(m) + case.drives(m, arts) + rear.panel(m, arts)
    body.append(geo.box("fill_core", (170, 334, 424), (0, 62 + 167, case.FOOT + 4), m["void"], 0))
    parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts)
    mice = mouse.mouse(m, arts)
    cords = leads.cables(m, TOWER, MON, KEYS, MOUSE)
    unshaded = {n: arts["swatch"][n] for n in ("tray", "caseback", "caseedge", "monin")}
    cbm.swatch([*body, *parts], unshaded, m["bare"])
    for group in (bezel, cover, screws, body, parts, keys, mice, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*bezel, *cover, *screws, *body], TOWER)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(mice, MOUSE)
    x, y = TOWER[0], TOWER[1]
    hinges = {
        "flap_fd0": tuple(a + b for a, b in zip(TOWER, case.FLAP_AT, strict=True)),
        "flap_monitor": (MON[0], MON[1] + mon.HINGE[0], mon.HINGE[1]),
    }
    works = live.controls({"system": [*body, *bezel], "monitor": parts, "keyboard": keys}, hinges)
    return {
        "controls": works,
        "groups": {"system": body, "monitor": parts, "keyboard": keys, "mouse": mice, "cables": []},
        "glass": glass, "ground": paint(m["case"]), "far_size": 2048, "far": lambda: far_solids(m), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_leads": {"of": "cables", "parts": cords, "pivot": (x, y + case.D, 0), "move": (0, 0, -420), "order": 1},
            "panel_screws": {"of": "system", "parts": screws, "pivot": (x, y + case.D, 220), "move": (0, 490, 0), "order": 2},
            "panel_bezel": {"of": "system", "parts": bezel, "pivot": (x, y, 220), "move": (0, -40, 0), "order": 3},
            "panel_cover": {"of": "system", "parts": cover, "pivot": (x, y + 200, 220), "move": (0, 430, 0), "order": 4},
        },
        "bays": {"system": ((x - 85, y + 62, case.FOOT + 4), (x + 85, y + 392, case.TOP - 4))},
    }  # fmt: skip


from machines.gateway_open import open_art, open_kit  # noqa: E402, F401
