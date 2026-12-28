"""Symbolics console display PE36-PCONS (about 1988 to 1992), the 19-inch monochrome display of the XL1200, on its own beside the tower.
Desk frame: origin on the desk under the middle of the foot, front -Y, millimetres.

All sizes come from cameras solved for four photos of one unit, scaled by the jack posts of its 25-way socket: mon_xl1200.sources.md.
`screen` is the part of the raster that shows between the edges of the opening: 1024 x 846 square dots."""

import commodore as cbm
import geo
import pipeline as pl

from machines import mon_xl1200_art as prints
from machines import mon_xl1200_case as case
from machines import mon_xl1200_rear as back
from machines import paint, place
from machines.dim8100_live import tag
from machines.ibm_live import gather

MID = back.Y_LOW / 2  # the foot runs from the front to the lower part of the back
FEET = 3.0
AT = (0.0, -MID, FEET)
FLAP = {
    "flap_sockets": {
        "name": "Flap over the keyboard and mouse sockets",
        "open": {"axis": (1, 0, 0), "deg": -90, "time": 0.6},
    }
}


def art(a):
    return prints.art_all(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#cdcac0", 0.6, grain=a, normal=0.55),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/xlmon_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/xlmon_prints.png"),
        "steel": pl.material("steel", "#c9cac8", 0.3, 0.85),
        "badge": pl.material("badge", "#b9bab7", 0.25, 0.3),
        "letter": pl.material("letter", "#f2f2ef", 0.3),
        "screen": pl.material("screen", "#29312f", 0.12),
        "tube": pl.material("tube", "#29312f", 0.12),
    }
    return m | {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()}


def parts(m, arts):
    """The mouldings by what comes apart, in the frame of mon_xl1200_case."""
    glass, border = geo.crt_face(
        *case.GLASS, case.RADIUS, case.APEX, case.CZ, case.RASTER, m["screen"], m["tube"], 14, 1.0, 1.4
    )
    cover, screws = back.rear(m, arts)
    feet = [
        geo.cylinder("foot", 9.0, -FEET, 0.6, "z", m["rubber"], (sx * 205, y), 14) for sx in (-1, 1) for y in (34, 262)
    ]
    return {
        "head": [case.bezel(m), case.head_seam(m), *case.head_shell(m), *case.word(m), border],
        "body": [*case.body(m), *case.foot_front(m, arts), *feet],
        "flap": case.flap(m),
        "cover": cover + back.fill(m),
        "screws": screws,
        "glass": [glass],
    }


def far(k):
    p, b = case, case.B
    prof = [
        (1, 0),
        (0, p.FOOT),
        (p.BOX, p.FOOT),
        (p.BOX, p.TOP),
        (p.SIDE, p.TOP),
        (p.SEAM, p.TOP - 1),
        (p.SEAM, 0),
    ]
    out = [geo.prism("f", prof, "x", -b, b, k)]
    e, w, n = back.EDGE, back.WING, back.LOW
    for (z0, z1), (half, y, t0, t1) in (
        ((0, back.L1), (n, back.Y_LOW, 0, back.L1)),
        ((back.L1, back.ROOF), (w, back.Y_UP, back.T0, back.T1)),
    ):
        rings = [[(-e, z0), (e, z0), (e, z1), (-e, z1)], [(-half, t0), (half, t0), (half, t1), (-half, t1)]]
        out.append(geo.loft("f", [geo.xz(rings[0], p.SEAM), geo.xz(rings[1], y)], k, False, True))
    out.append(
        geo.prism(
            "f", [(300, 440), (back.Y_HUMP, back.HT), (back.Y_HUMP, back.HB), (300, 100)], "x", -back.HX, back.HX, k
        )
    )
    h = p.HALF

    def ring(q, y):
        return p.rect(-h + q, h - q, p.Z0 + q, p.Z1 - q, 0.5, y, 4, 1)

    o, oz0, oz1 = p.OPEN
    a, az0, az1 = p.MOUTH
    loops = [
        ring(36, lambda x, z: 154.0),
        ring(0, lambda x, z: p.HEAD_SIDE),
        ring(0, lambda x, z: p.bow(x)),
        p.rect(-a, a, az0, az1, 0.5, lambda x, z: p.bow(x) + 3, 4, 1),
        p.rect(-o, o, oz0, oz1, 0.5, lambda x, z: p.tube_at(x, z) - 0.6, 4, 1),
    ]
    out.append(geo.loft("f", loops, k, False, False))
    return place(out, AT)


def build(a, arts):
    m = materials(a)
    kit = parts(m, arts)
    tag("flap_sockets", *kit["flap"])
    glass = kit.pop("glass")[0]
    group = [ob for obs in kit.values() for ob in obs]
    place([*group, glass], AT)
    cbm.swatch(group, arts["swatch"], m["print"])
    y, z = case.PIVOT
    return {
        "controls": gather({"monitor": group}, FLAP, {"flap_sockets": (0, y + AT[1], z + AT[2])}),
        "groups": {"monitor": group}, "glass": glass, "ground": paint(m["paint"]), "noao": (),
        "far": lambda: far(m["paint"]), "far_size": 2048, "ao_size": {"monitor": (2048, 2048)}, "under": 60,
    }  # fmt: skip


from machines.mon_xl1200_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
