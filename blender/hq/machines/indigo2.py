"""Silicon Graphics Indigo2 (1993), the teal desktop with an R4600 processor and xZ graphics, with its 20-inch display beside it, the
granite AT-101 keyboard, the mouse and the leads between them. The display is the companion mon_20d11; keyboard and mouse are SGI's
own set that the museum's Indy has.

Desk frame: origin at the desk-top centre, front -Y, millimetres. The machine's own frame: indigo2_layout. How it opens (owner's
guide 007-9096): tip the door down, pull the bezel off, lift the lid at the front and swing it up and off to the rear.
"""

import commodore as cbm
import pipeline as pl
import sgi
import sgi_input

from machines import indigo2_art as artset
from machines import indigo2_case as case
from machines import indigo2_desk as desk
from machines import indigo2_front as front
from machines import indigo2_live as live
from machines import indigo2_rear as rear
from machines import paint, place
from machines.indigo2_open import open_art, open_kit

AT = (-262.0, 45.0, 0.0)
KEYS = (262.0, -350.0, 0.0)
MOUSE = (560.0, -345.0, 0.0)
TEAL = "#136b6e"


def art(a):
    return artset.artwork(a)


def materials(a):
    g = {"grain": a}
    m = sgi.materials(a) | {
        "teal": pl.material("teal", TEAL, 0.55, normal=0.24, **g),
        "galv": pl.material("galv", "#c3c4c0", 0.42, 0.35, normal=0.05, **g),
        "decal": pl.material("ink", "#ffffff", 0.45, tex=f"{a}/ind_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/ind_print.png"),
    }
    for n, c in artset.SWATCH.items():  # all of these end up in `print`, see commodore.swatch
        m[n] = pl.material(n, "#%02x%02x%02x" % c, 0.5)
    m["cdface"], m["cddoor"] = m["drive"], m["drivedoor"]
    return m


def unit(m, arts):
    """(everything of the computer but the door, the door) in the machine's own frame."""
    moving, still = live.drive(m, arts)
    units = {
        "lid": case.lid(m) + front.badges(m, arts) + front.light(m, arts),
        "base": case.tray(m),
        "bezel": front.bezel(m, arts) + front.graphics(m, arts),
        "cd": moving + still,
        "door": front.door(m, arts),
    }
    for name, obs in units.items():
        rear.mark(name, obs)
    door = units.pop("door")
    units["rear"] = rear.rear(m, arts)  # marked there
    return [ob for obs in units.values() for ob in obs], door


def desk_set(a, m, arts):
    """SGI's own keyboard and mouse, with their own print."""
    own = m | {"decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sgi_decals.png", blend=True)}
    return sgi_input.keyboard(own, arts["sgi"]), sgi_input.mouse(own, arts["sgi"])


def build(a, arts):
    m = materials(a)
    body, door = unit(m, arts)
    keys, mouse = desk_set(a, m, arts)
    cords = desk.leads(m, AT, KEYS, MOUSE)
    for group in (body, door, keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["print"])
    place([*body, *door], AT)
    place(keys, KEYS)
    place(mouse, MOUSE)
    groups = {"system": [*body, *door], "keyboard": keys, "mouse": mouse, "cables": cords}

    def far():
        return place(case.far(m), AT) + desk.far(m, KEYS, MOUSE)

    return {
        "groups": groups,
        "controls": live.controls(groups, AT),
        "ground": paint(m["teal"]),
        "far": far,
        "noao": (),
        "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 512)},
        "planar": {"keyboard": ("key", "keymod")},
    }


__all__ = ["art", "build", "open_art", "open_kit"]
