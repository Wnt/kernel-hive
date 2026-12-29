"""Compaq AlphaServer GS320, introduced 2000 (code name Wildfire): the largest AlphaServer of its time, up to 32 Alpha processors in two
system cabinets and a power cabinet, bolted together in one row.

Desk frame: origin on the floor under the middle of the row, front -Y, millimetres. Size 2000 x 1000 x 1700 mm MEASURED (Compaq's site
preparation guide EK-GS320-SP). Front, plan and rear SCALED from the figures of Compaq's guides on that size, looks from Compaq's own
films of the machine and from photos of a GS80, the small model in the same family of cabinets. Everything else: gs320.sources.md."""

import commodore as cbm
import geo
import pipeline as pl

from machines import gs320_art as print_art
from machines import gs320_body as body
from machines import gs320_doors as doors
from machines import gs320_live as live
from machines import gs320_logic as logic
from machines import gs320_power as power
from machines import paint
from machines.gs320_shape import BANDS, CABS, TOP, Y0, Y1, half, section


def art(a):
    return print_art.artwork(a)


def materials(a):
    def flat(name, colour, rough, metal=0.0, **kw):
        return pl.material(name, colour, rough, metal, **kw)

    g = {"grain": a, "normal": 0.16}
    m = {
        "slate": flat("slate", "#53606f", 0.5, **g),
        "silver": flat("silver", "#b4b6b7", 0.36, 0.35, grain=a, normal=0.12),
        "zinc": flat("zinc", "#c3c9cc", 0.36, 0.45, speck=f"{a}/onyx_zinc.png"),
        "zincr": flat("zincr", "#dde2e4", 0.34, 0.4, speck=f"{a}/onyx_zinc.png"),
        "meshd": flat("meshd", "#4b4c4e", 0.5, 0.2, speck=f"{a}/onyx_mesh.png"),
        "lens": flat("lens", "#1c1e24", 0.12),
        "vfd": flat("vfd", "#101f22", 0.15),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/gs320_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/gs320_decals.png", blend=True),
    }
    m |= {n: flat(n, c, 0.5) for n, c in print_art.PLAIN.items()}
    for k in ("print", "lens", "vfd", "ledoff"):
        m[k]["noao"] = 1
    return m


def groups(m, arts):
    """Everything by real part."""
    p = {f"door_{c}": doors.front(m, arts, c) for c in CABS}
    p |= {f"door_rear_{c}": doors.rear(m, c) for c in CABS}
    p["hinges"] = doors.hinges(m)
    return p | body.parts(m, arts) | logic.parts(m, arts) | power.parts(m, arts)


def lit(ob):
    return str(ob.get("control", "")).startswith("lamp_")


def far_solids(m):
    s = m["slate"]
    p = [geo.box("f", (2000, Y1 - Y0, TOP - 55), (0, 0, 55), s, 0)]
    for c in CABS:
        cx, h = half(c)
        for k, (z0, z1) in BANDS.items():
            silver = k in ("cap", "mid") or (k == "ocp" and c == "power")
            p += section("f", c, z0, z1, m["silver"] if silver else s, step=140)
        p.append(geo.box("f", (2 * h, 46, 1626), (cx, 475, 62), s, 0))
    return p


def build(a, arts):
    m = materials(a)
    p = groups(m, arts)
    hung = [
        o
        for k, obs in p.items()
        if k.startswith("door_")
        for o in (*live.tag(k, *[x for x in obs if not lit(x)]), *[x for x in obs if lit(x)])
    ]
    fixed = [o for k, obs in p.items() if not k.startswith("door_") for o in obs]
    stop = geo.box(
        "door_stop", (2, 2, 8), (0, Y0 - 1, 1660), m["black"], 0
    )  # keeps the group alive when every door is a control
    cbm.swatch([o for o in [*fixed, *hung, stop] if not lit(o)], arts["patch"], m["print"])
    return {"groups": {"doors": [*hung, stop], "system": fixed}, "ground": paint(m["black"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
            "ao_size": {"doors": (2048, 2048), "system": (2048, 2048)}, "controls": live.controls({"doors": hung, "system": fixed})}  # fmt: skip


from machines.gs320_open import open_art, open_kit  # noqa: E402, F401
