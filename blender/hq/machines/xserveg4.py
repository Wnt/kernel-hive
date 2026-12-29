"""Apple Xserve (Slot Load, RackMac1,2, February 2003) with every option Apple sold for it, on top of an Xserve RAID in a small open desk
rack: two 1.33 GHz processors, four drive modules, Fibre Channel, AGP and Gigabit Ethernet cards. With the 23-inch Cinema HD Display in clear
acrylic on its DVI to ADC Adapter, the white Apple Keyboard (A1048) and the white Apple Mouse. Desk frame: origin at the desk-top centre,
front -Y, millimetres. The Xserve RAID is a model of its own, xserve_raid.py, named in xserveg4.json under "with".

How it opens: two thumbscrews at the front, then the server slides out of its cover, which stays in the rack. Here `panel_cover` goes back
and up instead, so that server and cables stay where they are. The four drive modules and all lamps are live parts (xserveg4_live.py)."""

import commodore as cbm
import pipeline as pl

from machines import apple_pro_input as pro
from machines import cinema23_display as cd
from machines import g5_input as gi
from machines import merge, paint, place
from machines import xserve_case as rackcase
from machines import xserveg4_art as drawn
from machines import xserveg4_cables as leads
from machines import xserveg4_case as case
from machines import xserveg4_front as front
from machines import xserveg4_live as live
from machines import xserveg4_rear as rear
from machines.xserveg4_open import open_art, open_kit
from machines.xserveg4_kit import B, F, H, SWATCH, W, block

UNIT = (283.0, 46.0, rackcase.SEAT)
RACK = (UNIT[0], UNIT[1], 0.0)
MON = (-316.0, -20.0, 0.0)
KEYS = (-330.0, -250.0, 0.0)
MOUSE = (-40.0, -250.0, 0.0)
BOX = (-125.0, 255.0, 0.0)
ALU = "#dadcde"


def art(a):
    return drawn.artwork(a, cd.outline())


def materials(a):
    m = {
        "alu": pl.material("alu", ALU, 0.36, 0.62, grain=a, normal=0.05),
        "lid": pl.material("lid", "#b4babd", 0.42, 0.55, grain=a, normal=0.06),
        "steel": pl.material("steel", "#dddfdf", 0.34, 0.5),
        "rack": pl.material("rack", "#1d1f21", 0.55, grain=a, normal=0.09),
        "sheet": pl.material("sheet", "#ffffff", 0.42, tex=f"{a}/x4_sheet.png"),
        "matt": pl.material("matt", "#ffffff", 0.95, tex=f"{a}/x4_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/x4_decals.png", blend=True),
        "keys": pl.material("keys", "#eeefed", 0.5, tex=f"{a}/g5_keys.png"),
        "clear": pro.clear_material(a, far=(0.72, 0.72, 0.68)),
        "mclear": pro.clear_material(a, far=(0.78, 0.78, 0.77), name="mclear"),
        "mwhite": pl.material("mwhite", "#eeefed", 0.18),
        "screen": pl.material("screen", "#15171a", 0.55),
    }
    for n, c in SWATCH.items():
        m[n] = pl.material(n, c, 0.4)
    m["print"] = m["sheet"]
    return m | cd.materials(a)


def far_solids(m):
    k, r = m["alu"], m["rack"]
    s = [block("f", -W / 2, W / 2, F + 8, B, 0, H, k), block("f", -241.3, 241.3, F, F + 8, 2.4, H, k)]
    c = rackcase
    q = [
        block("f", x, x + c.POST, y, y + 38, c.FOOT, c.TOP, r)
        for x in (-c.RACK_W / 2, c.GAP)
        for y in (c.Y0, c.Y1 - 38)
    ]
    q += [
        block("f", x * c.RACK_W / 2, x * (c.RACK_W / 2 - 28), c.Y0 + 38, c.Y1 - 38, z, z + 24, r)
        for x in (-1, 1)
        for z in (c.FOOT, c.TOP - 24)
    ]
    return (
        place(s, UNIT)
        + place(q, RACK)
        + place(cd.far(m, k), MON)
        + place(gi.far(m), KEYS)
        + place(gi.far_mouse(m), MOUSE)
        + place(cd.far_adapter(k), BOX, -90)
    )


def far_clear(m, arts):
    x = {**m, "c23clear": m["c23clear"].copy()}  # the bake turns the machine's own clear material into paint
    x["c23clear"].name = "farclear"
    return [cd.geo.join(place(cd.far_clear(x, arts), MON), "farglass")]


def build(a, arts):
    m = materials(a)
    body, drives, lamps = front.front(m, arts)
    more, back = rear.rear_side(m, arts)
    body += case.tray(m) + more
    lamps |= back
    lid, frame = case.cover(m), rackcase.rack(m, arts, 0)
    screen, glass = cd.display(m, arts)
    keys, caps = gi.keyboard(m, arts)
    rat, box = gi.mouse(m, arts), cd.adapter(m, arts)
    cords = leads.cables(m, UNIT, RACK, MON, KEYS, MOUSE, BOX)
    pits = {n: arts["swatch"][n] for n in ("black", "dark", "sock", "fan", "lip", "c_well", "c_dark")}
    for group in (body, screen, keys):
        cbm.swatch(group, pits, m["matt"])
    for parts, _ in drives:
        cbm.swatch(parts, arts["swatch"], m["sheet"])
    for group in (body, lid, frame, screen, keys, rat, box, cords):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    merge(cords, [(m["steel"], m["sheet"])])
    loose = [o for parts, lens in drives for o in [*parts, *lens]]
    place([*body, *lid, *loose, *lamps.values()], UNIT)
    place(frame, RACK)
    place([*screen, glass], MON)
    place([*keys, *caps], KEYS)
    place(rat, MOUSE)
    place(box, BOX, -90)
    ux, uy, uz = UNIT
    return {
        "groups": {"system": body + lid + loose + list(lamps.values()), "rack": frame, "monitor": screen, "keyboard": keys, "caps": caps, "mouse": rat + box, "cables": cords},
        "glass": glass, "ground": paint(m["alu"]), "far": lambda: far_solids(m), "far_extra": lambda: far_clear(m, arts),
        "noao": ("cables",), "under": 20,
        "ao_size": {"system": (2048, 2048), "rack": (1024, 1024), "monitor": (2048, 2048), "keyboard": (1024, 1024), "caps": (2048, 1024), "mouse": (512, 512)},
        "planar": {"caps": ("keys",)},
        "panels": {"panel_cover": {"of": "system", "parts": lid, "pivot": (ux, uy, uz + H), "move": (0, 40, 180), "order": 1}},
        "controls": live.controls(lamps, drives, body, screen, keys, caps),
        "bays": {"system": ((ux - 200, uy + F + 240, uz + 4), (ux + 200, uy + B - 95, uz + 40))},
    }  # fmt: skip


__all__ = ["art", "build", "open_art", "open_kit"]
