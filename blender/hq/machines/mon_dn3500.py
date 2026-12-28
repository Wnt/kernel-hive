"""Apollo 15-inch colour monitor, 1024 x 800 dots at 60 Hz, the display of the Domain Series 3000 and 3500 (1986 to 1990). It stands on the
system unit, dn3500; the leads belong to set_dn3500.

Outer box by the maker, front from a photo with a solved camera, profile from the maker's drawing: mon_dn3500.sources.md. `screen` is the
whole lit raster, 267 x 200 mm, on the curved glass; the glass round it stays dark."""

import commodore as cbm
import geo
import pipeline as pl

from machines import mon_dn3500_art as prints
from machines import mon_dn3500_case as case
from machines import mon_dn3500_dim as dim
from machines import paint
from machines.ibm_live import gather

AT = (0.0, 0.0, 0.0)
LIT = "#d4e83c"  # yellow-green in the photo


def art(a):
    return prints.art_all(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#d8ccb0", 0.58, grain=a, normal=0.45),
        "blue": pl.material("blue", "#676a7b", 0.5, grain=a, normal=0.4),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/dnmon_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/dnmon_prints.png"),
        "steel": pl.material("steel", "#c9cac8", 0.3, 0.85),
        "screen": pl.material("screen", "#1d2023", 0.12),
        "tube": pl.material("tube", "#1d2023", 0.12),
    }
    return m | {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()}


def parts(m, arts):
    """The closed monitor by what comes apart."""
    glass, border = geo.crt_face(
        *case.GLASS, dim.RADIUS, dim.APEX, dim.MIDZ, dim.RASTER, m["screen"], m["tube"], 14, 1.0, 1.6
    )
    return {
        "front": [*case.frame(m), case.mask(m), *case.controls(m, arts)], "tray": [case.tray(m)], "foot": case.foot(m), "cover": case.cover(m), "fill": case.fill(m),
        "screws": case.screws(m, arts), "panel": case.panel(m, arts), "border": [border], "glass": [glass],
    }  # fmt: skip


def build(a, arts):
    m = materials(a)
    kit = parts(m, arts)
    glass = kit.pop("glass")[0]
    edge = kit["border"][0]
    edge.name = "caps_tube_border"  # not "tube_edge": build.py would export the far border as a third draw; "caps" keeps its normals
    screen, border = geo.crt_face(
        *case.GLASS, dim.RADIUS, dim.APEX, dim.MIDZ, dim.RASTER, m["screen"], m["tube"], 6, 1.0, 1.6
    )
    geo.bpy.data.objects.remove(screen)
    geo.one_surface([glass, edge, border])
    link = geo.bpy.context.collection.objects
    link.unlink(border)  # the far shell takes it in

    def far():
        link.link(border)
        return [*case.far(m["paint"], pl.material("far_blue", "#676a7b", 0.5)), border]

    group = [ob for obs in kit.values() for ob in obs]
    cbm.swatch(group, arts["swatch"], m["print"])
    return {
        "controls": gather({"monitor": group}, {"lamp_power": {"on": LIT}}, {}),
        "groups": {"monitor": group}, "glass": glass, "ground": paint(m["paint"]), "noao": (),
        "far": far, "far_size": 2048, "ao_size": {"monitor": (2048, 2048)}, "under": 60,
    }  # fmt: skip


from machines.mon_dn3500_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
