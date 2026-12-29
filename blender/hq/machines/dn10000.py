"""Apollo DN10000, "Domain Series 10000", 1988: a deskside workstation for up to four of Apollo's own PRISM processors. The cabinet alone;
its monitor (dn10000_mon.py), keyboard, mouse and leads (dn10000_set.py) stand on a table beside it.

Frame: origin on the floor under the middle, front -Y, millimetres. Sources: dn10000.sources.md."""

import commodore as cbm
import geo
import pipeline as pl

from machines import dn10000_art as print_art
from machines import dn10000_case as case
from machines import dn10000_drive as drive
from machines import dn10000_live as live
from machines import dn10000_rear as rear
from machines import paint
from machines.dn10000_dim import brow


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "front": pl.material("front", "#cdc6b2", 0.56, grain=a, normal=0.45),
        "cover": pl.material("cover", "#d9d5c8", 0.5, grain=a, normal=0.35),
        "zinc": pl.material("zinc", "#e4e6e2", 0.42, 0.12, grain=a, normal=0.1, speck=f"{a}/dnx_zinc.png"),
        "drive": pl.material("drive", "#77777a", 0.6, grain=a, normal=0.45),
        "steel": pl.material("steel", "#c2c4c0", 0.3, 0.85),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/dnx_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dnx_decals.png", blend=True),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}


def badge(m, arts):
    """Square plate at the left end of the brow."""
    up = tuple(p - q for p, q in zip(brow(0, 1.0), brow(0, 0.0), strict=True))
    plate = case.tile("badge", (-245.4, -204.6, 13.1, 53.9), -1.0, 0.3, m["front"], 0.2)
    at = brow(-225.0, 33.5, 0.4)
    return [plate, geo.decal("badge_print", 40, 40, at, (1, 0, 0), up, m["print"], arts["badge"][0])]


def parts(m, arts):
    """The closed machine by what comes off together: {name: objects}, the colours not yet merged."""
    return {
        "front": case.grille(m) + case.notches(m) + case.crown(m) + case.panel(m) + badge(m, arts), "flap": case.flap(m) + case.flap_notches(m),
        "lid_right": case.lid(m, 1), "lid_left": case.lid(m, -1), "side_right": case.side_panel(m, 1), "side_left": case.side_panel(m, -1),
        "drive": drive.drive(m), "bay": drive.bay(m), "base": case.base(m), "casters": case.casters(m),
        "rear": rear.upper(m) + rear.sockets(m, arts) + rear.labels(m, arts) + rear.lower(m) + rear.inlet(m), "fan": rear.fan(m, arts), "fans": rear.lower_fans(m, arts),
        "cards": rear.cards(m), "hood": rear.hood(m), "fill": case.dark(m),
    }  # fmt: skip


def build(a, arts):
    m = materials(a)
    p = parts(m, arts)
    front = ("front", "flap", "drive", "bay", "lid_right", "lid_left", "side_right", "side_left")
    rest = ("base", "casters", "rear", "fan", "fans", "cards", "hood")
    groups = {"case": [o for n in front for o in p[n]], "rear": [o for n in rest for o in p[n]], "fill": p["fill"]}
    for group in groups.values():
        cbm.swatch(group, arts["swatch"], m["print"])
    return {
        "groups": groups, "controls": live.controls(groups), "ground": paint(m["cover"]), "far": lambda: case.far(m), "noao": ("fill",), "far_size": 2048,
        "ao_size": {"case": (2048, 2048), "rear": (2048, 2048)},
    }  # fmt: skip


from machines.dn10000_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
