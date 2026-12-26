"""VEB Mikroelektronik "Wilhelm Pieck" Muehlhausen KC 85/4 (1988) for the station kc854: base unit with its module
slots C and 8 behind blank covers, separate keyboard, aerial lead with its white plug block, mains lead, and a 14 inch
colour television (tv_fidelity14.py, a British set standing in for an East German one). Table of sizes and sources,
item by item: kc85.sources.md.

MEASURED   base unit 384 W x 79 H (with feet) x 260 D mm (Computer History Museum 102766484).
Arrangement: television left, base unit right, keyboard in front, as in kc85-refs/photos/327400049411/02.

How the case comes apart (group "system"):
  panel_cover_c, panel_cover_8  blank covers of the module slots: pull straight forward, 60 mm (order 1).
  panel_lid   the upper bent sheet with the vents: four screws, two a side above the rail, then straight up, 150 mm (order 2).
The two moulded frames, the lower sheet, the rails, the panels and the sockets stay together. The room for the boards
and the power supply is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import kc85_art as prints
from machines import kc85_case as case
from machines import kc85_kbd as kbd
from machines import paint, place
from machines import tv_fidelity14 as tv

AT_PC, AT_TV, AT_KB = (190, -60, 7), (-205, -48, 0), (-10, -322, 0)


def art(a):
    return prints.artwork(a)


def materials(a):
    g = {"grain": a}
    decals = f"{a}/kc85_decals.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "frame": pl.material("frame", "#cbc9bc", 0.52, normal=0.12, **g),
        "kb": pl.material("kb", "#cac6b6", 0.55, normal=0.2, **g),
        "sheet": pl.material("sheet", "#a5a9a2", 0.5, normal=0.75, **g),
        "alu": pl.material("alu", "#b0b0ae", 0.42, metal=0.12),
        "foil": pl.material("foil", "#ffffff", 0.38, tex=f"{a}/kc85_foil.png"),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/kc85_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def build(a, arts):
    m = materials(a)
    base, lid, cover_c, cover_8 = case.build(m, arts)
    for g in (base, lid, cover_c, cover_8):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts, raster=(261, 195.75))
    place([*screen, glass], AT_TV)
    keys = place(kbd.keyboard(m, arts), AT_KB)
    wires = kbd.cables(m, AT_PC, AT_TV, AT_KB)
    for g in (base, lid, cover_c, cover_8, screen, keys, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = tv.bake_far
        return [*place(case.far(m), AT_PC), *place(tv.far(m), AT_TV), *place(kbd.far(m), AT_KB)]

    x, y, z = AT_PC
    red, green = (o for o in reversed(base) if o.name.split(".")[0] == "caps_led")
    lamps = {n: {"of": "system", "parts": [o], "at": (x + case.LEDS[c][0], y + case.PF, z + case.LEDS[c][1]), "on": on}
             for n, o, c, on in (("lamp_power", red, "red", "#ff2a2a"), ("lamp_system", green, "green", "#3dff7a"))}  # fmt: skip
    slide = {"of": "system", "move": (0, -60, 0), "order": 1}
    return {
        "groups": {"system": base, "keyboard": keys, "monitor": screen, "cables": wires},
        "controls": lamps | tv.programme_lamp(screen, AT_TV),
        "glass": glass,
        "ground": paint(m["frame"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "monitor": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_cover_c": {**slide, "parts": cover_c, "pivot": (x + case.SLOTS["c"][0], y, z + case.SLOTS["c"][1])},
            "panel_cover_8": {**slide, "parts": cover_8, "pivot": (x + case.SLOTS["8"][0], y, z + case.SLOTS["8"][1])},
            "panel_lid": {"of": "system", "parts": lid, "pivot": (x, y + case.D / 2, z + case.H), "move": (0, 0, 150), "order": 2},
        },
        "bays": {"system": ((x - 186, y + 22, z + 4), (x + 186, y + case.D - 32, z + 67))},
    }


from machines.kc85_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "geo", "open_art", "open_kit"]
