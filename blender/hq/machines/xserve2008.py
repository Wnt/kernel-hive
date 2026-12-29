"""Apple Xserve (Early 2008, model A1246) with every option Apple sold for it, on top of an Xserve RAID in a small open desk rack: two
quad-core processors, eight DIMMs, three drive modules, both power supplies and the Dual-Channel 4Gb Fibre Channel card. With the 23-inch
aluminium Cinema HD Display, the largest its built-in port drives (Technology Overview, p. 17), the aluminium Apple Keyboard (A1243) and the
Mighty Mouse (A1152). Desk frame: origin at the desk-top centre, front -Y, millimetres.

The server is that of xserve.py, whose modules it shares; the Xserve RAID is a model of its own, named in xserve2008.json under "with".
How it opens: as there."""

import commodore as cbm

from machines import cinema23hd_display as cd
from machines import merge, paint, place
from machines import xserve as plain
from machines import xserve_case as case
from machines import xserve_fibre as fibre
from machines import xserve_front as front
from machines import xserve_input as xi
from machines import xserve_live as live
from machines import xserve_open as opened
from machines import xserve_rear as rear
from machines import xserveg4_cables as leads
from machines.xserve_kit import B, F, H

FULL = True
UNIT, RACK, KEYS, MOUSE, BRICK = plain.UNIT, plain.RACK, plain.KEYS, plain.MOUSE, plain.BRICK
MON = (-318.0, 20.0, 0.0)
art, materials, off = plain.art, plain.materials, plain.off


def cables(m, arts):
    out = plain.cables(m, arts, cd, MON, plug=False)
    out += leads.fibre(m, UNIT, RACK, fibre.sockets())
    out += leads.raid_mains(m, RACK)
    for i in (0, 1):  # both leads run off the rear edge of the desk
        x, y, z = off(UNIT, rear.inlet_at(i))
        path = [
            (x - 1, y + 74, 100),
            (x + 2, y + 64, 22),
            (x - 4, y + 74, 4.6),
            (x - 9, y + 88, 3.7),
            (x - 10, y + 98, 3.7),
        ]
        out += leads.black_mains(m, (x, y, z), True, path)
    return out


def build(a, arts):
    m = materials(a)
    body, drives, lamps = front.front(m, arts)
    more, psu, second, tag, back = rear.rear_side(m, arts, full=True)
    card, lights = fibre.outside(m, arts)
    lamps |= back | lights
    for objs, name in (
        (second, "psu_2"),
        ([lamps["lamp_supply_1"]], "psu_2"),
        (card, "fibre"),
        (lights.values(), "fibre"),
    ):
        for o in objs:
            o["unit"] = name
    body += case.tray(m) + more + psu + second + card
    lid = case.cover(m, arts)
    frame = case.rack(m, arts, blank=0)
    screen, glass = cd.display(m, arts | {"cinema_low": arts["cinema_low23"]})
    keys, caps = xi.keyboard(m, arts)
    rat = xi.mouse(m, arts) + place(xi.brick(m, arts), off(BRICK, tuple(-v for v in MOUSE)))
    cords = cables(m, arts)
    pits = {n: arts["swatch"][n] for n in ("black", "dark", "sock", "funnel", "fan")}
    for group in (body, screen):
        cbm.swatch(group, pits, m["matt"])
    for i, (parts, _) in enumerate(drives):
        merge(parts, [(m["steel"], m["disk"])])
        cbm.swatch(parts, arts["swatch"], m["sheet"])
        for o in parts:
            o["drive"] = i
    for group in (body, lid, tag, frame, screen, keys, rat, cords):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    loose = [o for parts, lens in drives for o in [*parts, *lens]]
    place([*body, *lid, *tag, *loose, *lamps.values()], UNIT)
    place(frame, RACK)
    place([*screen, glass], MON)
    place([*keys, caps], KEYS)
    place(rat, MOUSE)
    led = [o for o in screen if o.name.startswith("status_led")]
    ux, uy, uz = UNIT
    return {
        "groups": {"system": body + lid + tag + loose + list(lamps.values()), "rack": frame, "monitor": screen, "keyboard": [*keys, caps], "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["alu"]), "far": lambda: plain.far_solids(m, cd, MON, blank=False),
        "noao": ("cables",), "under": 20,
        "ao_size": {"system": (2048, 2048), "rack": (1024, 1024), "monitor": (1024, 1024), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("keycap",)},
        "panels": {"panel_cover": {"of": "system", "parts": lid, "pivot": (ux, uy, uz + H), "move": (0, 30, 180), "order": 1}},
        "controls": live.controls(lamps, drives, tag, led, caps),
        "bays": {"system": ((ux - 190, uy + F + 240, uz + 4), (ux + 200, uy + B - 82, uz + 40))},
    }  # fmt: skip


open_art = opened.open_art


def open_kit(a, arts):
    import sys

    return opened.open_kit(a, arts, sys.modules[__name__])


__all__ = ["art", "build", "open_art", "open_kit"]
