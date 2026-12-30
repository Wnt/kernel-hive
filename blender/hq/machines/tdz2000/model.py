"""Intergraph TDZ 2000, 1997: a dual Pentium II graphics workstation, here on its wide expansion base, standing on the floor beside the desk.
Its display, keyboard, mouse and Jaz drive are machines of their own (mon_interview21, set_tdz2000, jaz1gb).

Frame: origin on the floor under the middle of the base, front -Y, millimetres; the modules draw in the tower's own frame
(dim.py) and AT moves it all here. Sources: sources.md."""

import commodore as cbm
import geo
import pipeline as pl

from machines import paint
from machines.tdz2000 import art as print_art
from machines.tdz2000 import case
from machines.tdz2000 import door
from machines.tdz2000 import far as distant
from machines.tdz2000 import front
from machines.tdz2000 import live
from machines.tdz2000 import rear
from machines.dim8100.live import tag
from machines.tdz2000.dim import AT
from machines.tdz2000.open import open_art, open_kit


def art(a):
    return print_art.artwork(a)


def materials(a, arts):
    m = {
        "blue": pl.material("blue", "#25326f", 0.46, grain=a, normal=0.5),
        "bay": pl.material("bay", "#192046", 0.5, grain=a, normal=0.45),
        "zinc": pl.material("zinc", "#d6d8da", 0.42, 0.2, grain=a, normal=0.1, speck=f"{a}/tdz_zinc.png"),
        "steel": pl.material("steel", "#c6c8ca", 0.28, 0.85),
        "print": pl.material("print", "#ffffff", 0.44, tex=f"{a}/tdz_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/tdz_decals.png", blend=True),
        "uv": arts["swatch"],
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}


def parts(m, arts):
    """The closed machine in the tower's frame, by what comes off together: {name: objects}, colours not yet merged."""
    stay, tray, eject = door.cdrom(m, arts)
    fd, fd_key = door.floppy(m, arts)
    sill, standby = door.sill(m)
    p = {
        "bezel": front.bezel(m, arts), "door": door.door(m, arts), "cover": [*case.cover(m), *front.band(m)],
        "side_left": case.side(m, -1), "side_right": case.side(m, 1), "base": case.base(m, arts),
        "cdrom": [*stay, *tag("tray_cd", *tray), *tag("button_cd", *eject)], "floppy": [*fd, *tag("button_fd0", *fd_key)],
        "blank_1": door.blank(m, *door.BLANKS[0]), "blank_2": door.blank(m, *door.BLANKS[1]),
        "fascia": [*door.fascia(m), *sill, *tag("button_power", *standby)],
        "rear": rear.rear(m, arts), "fan": rear.fan(m, arts), "supply": rear.supply(m, arts), "cord": rear.cord(m),
    }  # fmt: skip
    return p | {f"slot_{i}": obs for i, obs in rear.cards(m, arts).items()}


REAR = ("rear", "fan", "supply", "cord", *(f"slot_{i}" for i in range(8)))


def build(a, arts):
    m = materials(a, arts)
    p = parts(m, arts)
    for obs in p.values():
        for ob in obs:
            geo.move(ob, AT)
        cbm.swatch(obs, arts["swatch"], m["print"])
    base = p.pop("base")
    back = [o for n in REAR for o in p.pop(n)]
    groups = {"case": [o for obs in p.values() for o in obs], "base": base, "rear": back}
    return {
        "groups": groups, "controls": live.controls(groups), "ground": paint(m["blue"]), "far": lambda: distant.far(m), "far_size": 2048,
        "ao_size": {"case": (2048, 2048), "base": (1024, 1024), "rear": (2048, 2048)},
    }  # fmt: skip


__all__ = ["art", "build", "open_art", "open_kit"]
