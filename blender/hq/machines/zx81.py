"""Sinclair ZX81 (1981) for the station zx81, with the Sinclair 16K RAM pack on its edge connector and its UK 700 power
supply, on a Fidelity 14 inch portable television (tv_fidelity14.py). All sizes and their sources, part by part:
zx81.sources.md.

MEASURED   computer 167 W x 175 D x 40 H mm.

How the case comes apart:
  panel_ramback  the rear half of the RAM pack: two screws at its top corners, two in the front face; lifted 95 mm.
  panel_top      the upper half of the computer with the keyboard sheet, which is glued to it, and the raised marks.
                 The screws are underneath, some below the front feet; straight up, 90 mm.
The sockets, the board's edge and the side print stay with the lower half. The room for the main board is bay "system",
that for the memory board bay "ram".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints
from machines import zx81_art as prints
from machines import zx81_case as case
from machines import zx81_ports as ports
from machines import zx81_ram as ram

try:
    import bpy
except ImportError:
    bpy = None

AT_PC, AT_TV, AT_PSU = (0, -305, 1.2), (0, -48, 0), (-292, 0, 0)
AT_RAM = tuple(a + b for a, b in zip(AT_PC, ram.AT, strict=True))


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def materials(a):
    decals = f"{a}/zx81_decals.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#1d1d1f", 0.55, normal=0.13, grain=f"{a}/fine"),
        "film": pl.material("film", "#ffffff", 0.4, tex=f"{a}/zx81_film.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#2c3533", 0.12),
    }


def build(a, arts):
    m = materials(a)
    top = [*case.upper(m), case.keyboard(m), *case.marks(m, arts)]
    base = [*case.lower(m), *ports.side(m), *ports.rear(m), *case.side_print(m, arts), case.underside_text(m, arts)]
    for g in (top, base):
        place(g, AT_PC)
    pack, back = place(ram.front(m, arts), AT_RAM), place(ram.rear(m, arts), AT_RAM)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    psu = place(ports.supply(m, arts), AT_PSU)
    wires = ports.cables(m, AT_PC, AT_TV, AT_PSU)
    for g in (top, base, pack, back, screen, psu, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = tv.bake_far
        line = case.seam_line(m)
        place([line], AT_PC)
        system = bpy.data.objects["system"]
        line.parent = system.parent
        bpy.context.view_layer.update()
        geo.join([system, line], "system")
        return [*place(case.far_box(m), AT_PC), *place(ram.far_box(m), AT_RAM), *place(tv.far(m), AT_TV), *place(ports.far_psu(m), AT_PSU)]

    x, y, z = AT_PC
    rx, ry, rz = AT_RAM
    return {
        "groups": {"system": base, "ram": pack, "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "controls": tv.programme_lamp(screen, AT_TV),
        "ground": paint(m["case"]),
        "far": far,
        "far_size": 2048,  # so that FIDELITY and the legends stay legible
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "ram": (1024, 1024), "monitor": (1024, 1024), "psu": (1024, 1024)},
        "panels": {
            "panel_ramback": {"of": "ram", "parts": back, "pivot": (rx, ry + 20, rz + 38), "move": (0, 0, 95), "order": 1},
            "panel_top": {"of": "system", "parts": top, "pivot": (x, y + 87, z + 16), "move": (0, 0, 90), "order": 2},
        },
        "bays": {"system": ((x - 60, y + 14, z + 4), (x + 70, y + 148, z + 13)), "ram": ((rx - 34, ry + 7, rz + 16), (rx + 34, ry + 26, rz + 73))},
    }


from machines.zx81_open import open_art, open_kit  # noqa: E402,F401
