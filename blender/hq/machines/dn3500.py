"""Apollo DN3500, "Domain Series 3500", 1989: the desk unit of a workstation. Its display stands on it (mon_dn3500.py), keyboard, mouse and
leads are a set of their own (set_dn3500.py).

Frame: origin on the desk top, front -Y, millimetres; the front face stands at y = -150. Two photos of one machine, front and rear, were
solved as cameras against the maker's 531 x 169 x 437. Sources: dn3500.sources.md."""

import commodore as cbm
import pipeline as pl

from machines import dn3500_art as print_art
from machines import dn3500_case as case
from machines import dn3500_front as front
from machines import dn3500_live as live
from machines import dn3500_rear as rear
from machines import dn3500_sockets as sockets
from machines import paint


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#e6dcbb", 0.5, grain=a, normal=0.35),
        "case": pl.material("case", "#dfcfab", 0.55, grain=a, normal=0.5),
        "zinc": pl.material("zinc", "#e8edee", 0.45, 0.06, grain=a, normal=0.1, speck=f"{a}/dn_zinc.png"),
        "drive": pl.material("drive", "#5b5955", 0.62, grain=a, normal=0.5),
        "steel": pl.material("steel", "#c2c4c0", 0.3, 0.85),
        "pit": pl.material("pit", "#060606", 1.0),  # behind the grilles: smooth black would shine at a flat angle
        "gold": pl.material("gold", "#b99a52", 0.35, 0.7),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/dn_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dn_decals.png", blend=True),
    }
    m["chrome"] = m["steel"]
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}


def parts(m, arts):
    """The closed machine by what comes off together: {name: objects}, the colours not yet merged."""
    return {
        "cover": case.cover(m), "front": case.front(m) + front.badge(m, arts), "lamps": front.lamps(m, arts), "floppy": front.floppy(m, arts),
        "base": case.base(m), "rear": rear.sheet(m) + rear.labels(m, arts), "guard": rear.guard(m, arts), "fan_supply": rear.supply_fan(m, arts), "fan_middle": rear.middle_fan(m), "mains": sockets.mains(m, arts),
        "io": sockets.bay(m, arts), "cage": rear.cage(m), **{f"slot{n}": sockets.bracket(m, arts, n) for n in range(1, 8)},
        "fill": case.dark(m) + front.dark(m) + rear.dark(m),
    }  # fmt: skip


def build(a, arts):
    m = materials(a)
    p = parts(m, arts)
    groups = {
        "case": p["cover"] + p["front"] + p["lamps"] + p["floppy"],
        "rear": p["base"]
        + p["rear"]
        + p["guard"]
        + p["fan_supply"]
        + p["fan_middle"]
        + p["mains"]
        + p["io"]
        + p["cage"]
        + [ob for n in range(1, 8) for ob in p[f"slot{n}"]],
        "fill": p["fill"],
    }
    for group in groups.values():
        cbm.swatch(group, arts["swatch"], m["print"])
    return {
        "groups": groups, "controls": live.controls(groups), "ground": paint(m["black"]), "far": lambda: case.far(m), "noao": ("fill",), "far_size": 2048,
        "ao_size": {"case": (2048, 2048), "rear": (2048, 2048)},
    }  # fmt: skip


def open_art(a):
    from machines import dn3500_inart

    return dn3500_inart.artwork(a)


def open_kit(a, arts):
    from machines import dn3500_open

    return dn3500_open.open_kit(a, arts)
