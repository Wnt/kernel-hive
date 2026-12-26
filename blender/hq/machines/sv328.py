"""Spectravideo SV-328 (1983, the first badge, before the Mk II) for the station svi328, on a Fidelity 14 inch colour
television (tv_fidelity14.py), with its SV-201 power supply, modulator VMA #1, aerial lead and mains leads. All sizes and
their sources, part by part: sv328.sources.md.

SCALED     computer 410 W x 219 D x 75 H mm with its feet (key pitch 19.05 mm, checked on two connectors).

The SV-328 has no joystick of its own: that is the smaller SV-318. It has two sockets for them on the right side.

How the case comes apart (group "system"):
  panel_top   the upper half with the badge and the sticker. Three screws in the sloping front of the base and three in
              deep holes at its rear, then straight up, 110 mm.
  panel_keys  the keyboard (group "keys"): screwed to the upper half, it rises with it.
All sockets, the switch and the board edges stay with the base. The room of the main board is bay "system".
"""

import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import sv328_art as prints
from machines import sv328_case as case
from machines import sv328_keys as keyboard
from machines import sv328_live as live
from machines import sv328_ports as ports
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV, AT_MOD, AT_PSU = (0, -372, case.FOOT), (0, -48, 0), (-268, -76, 0), (300, -52, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures())


def materials(a):
    g = {"grain": a}
    decals = f"{a}/sv328_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#d6d1c4", 0.6, normal=0.3, **g),
        "box": pl.material("box", "#1d1c1d", 0.62, normal=0.3, **g),
        "plated": pl.material("plated", "#efe7d8", 0.22, metal=1.0),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/sv328_keys.png"),
        "step": pl.material("step", "#ffffff", 0.45, tex=f"{a}/sv328_keys.png"),  # own name: caps stand inside these blocks in the AO plan
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.58, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def build(a, arts):
    m = materials(a)
    m["far_dark"] = m["box"]
    top = case.upper(m, arts)
    base = [*case.lower(m, arts), *ports.rear(m, arts), *ports.side(m, arts)]
    keys = keyboard.board(m, arts)
    for g in (top, base, keys):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    psu = [*place(ports.supply(m, arts), AT_PSU), *place(ports.modulator(m, arts), AT_MOD)]
    wires = ports.cables(m, AT_PC, AT_TV, AT_MOD, AT_PSU)
    for g in (top, base, keys, screen, psu, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        # called after the near file is written: tinplate becomes plain paint of the tone it shows in a grey room
        m["plated"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*pl.srgb("#9b978d")[:3], 1)
        return [*place([*case.far(m), *keyboard.far(m, arts)], AT_PC), *place(tv.far(m), AT_TV), *ports.far_boxes(m, AT_MOD, AT_PSU)]

    x, y, z = AT_PC
    rise = {"pivot": (x, y + 110, z + 35), "move": (0, 0, 110), "order": 1}
    return {
        "controls": live.controls(top, keys, AT_PC) | tv.programme_lamp(screen, AT_TV),
        "groups": {"system": base, "keys": [], "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "under": 48,  # mm: the lip of the upper half lies 40.4 above the desk
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "psu": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_top": {"of": "system", "parts": top, **rise},
            "panel_keys": {"of": "keys", "parts": keys, **rise},
        },
        "bays": {"system": ((x - 175, y + 28, z + 4), (x + 175, y + 196, z + 26))},
    }


from machines.sv328_open import open_art, open_kit  # noqa: E402,F401
