"""The large colour monitor of the Apollo DN10000, 19-inch class, 1280 x 1024 dots at 60 Hz. It stands on a table beside the cabinet
(dn10000.json); its leads belong to dn10000_set.

`screen` is the whole lit raster on the curved glass, 356 x 278 mm: the 1024 x 800 dots of the station's picture. Sources:
dn10000_mon.sources.md."""

import art as pictures
import commodore as cbm
import geo
import pipeline as pl

from machines import dn3500_art as sister
from machines import dn10000_mon_case as case
from machines import paint
from machines.ibm_live import gather

AT = (0.0, 0.0, 0.0)
SWATCH = {"void": "#0b0b0c", "dark": "#2c2b2a", "steel2": "#a7a9a6"}


def badge(k=24):
    _x, _z, w, h = case.BADGE
    im = pictures.Image.new("RGB", (round(w * k), round(h * k)), (44, 43, 42))
    sister.apollo(im, (5.6 * k, 3.2 * k, k * 0.19), (206, 203, 192), 1.1)
    return im


def art(a):
    out = {"swatch": {}}
    pt, dt = pictures.Atlas(1100, 512, bg=(24, 24, 26, 255), pad=5), pictures.Atlas(256, 256, pad=5)
    for name, pic, atlas in (("badge", badge(), pt), ("cross", sister.cross(), dt)):
        out[name] = (atlas.add(pic), pic.width / pic.height)
    for n, c in SWATCH.items():
        r = pt.add(pictures.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/dnxm_prints.png")
    dt.im.save(f"{a}/dnxm_decals.png")
    return out


def build(a, arts):
    m = {
        "paint": pl.material("paint", "#cfc7b4", 0.58, grain=a, normal=0.45),
        "mask": pl.material("mask", "#5f605f", 0.55, grain=a, normal=0.35),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/dnxm_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dnxm_decals.png", blend=True),
        "steel": pl.material("steel", "#c2c4c0", 0.3, 0.85),
        "screen": pl.material("screen", "#1b1e20", 0.12),
        "tube": pl.material("tube", "#1b1e20", 0.12),
    }
    m |= {n: pl.material(n, c, 0.55) for n, c in SWATCH.items()}
    tube = (*case.GLASS, case.RADIUS, case.APEX, case.MIDZ, case.RASTER, m["screen"], m["tube"])
    glass, edge = geo.crt_face(*tube, 14, 1.0, 2.0)
    edge.name = "caps_tube_border"  # as in mon_dn3500
    spare, border = geo.crt_face(*tube, 6, 1.0, 2.0)
    geo.bpy.data.objects.remove(spare)
    head = [
        case.frame(m),
        case.mask(m),
        *case.controls(m, arts),
        case.drum(m),
        *case.cover(m),
        *case.rear(m, arts),
        edge,
    ]
    case.lean([*head, glass, border])
    geo.one_surface([glass, edge, border])
    link = geo.bpy.context.collection.objects
    link.unlink(border)  # the far shell takes it in

    def far():
        link.link(border)
        return [*case.far(m["paint"], pl.material("far_grey", "#5f605f", 0.55)), border]

    group = head + case.foot(m)
    cbm.swatch(group, arts["swatch"], m["print"])
    return {
        "controls": gather({"monitor": group}, {"button_power": {"press": (0, 1.5, 0.3)}}, {}),
        "groups": {"monitor": group}, "glass": glass, "ground": paint(m["paint"]), "noao": (),
        "far": far, "far_size": 2048, "ao_size": {"monitor": (2048, 2048)}, "under": 60,
    }  # fmt: skip
