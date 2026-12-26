"""IBM System p5 550Q, type 9133-55A, as a deskside tower (2005): the tower on its foot plate, alone. The desk, the T119 display, the
keyboard and the mouse are units of their own (p5550q.json, "with").

Size 533 x 201 x 779 mm MEASURED (IBM Redpaper redp4138). Front SCALED from photographs of two sisters in the same cabinet, rear SCALED
from IBM's drawing iphau721, the covers after its exploded view iphau760 (p5550q.sources.md).

How it opens: panel_door turns on its right edge, panel_front leans out and lifts off, panel_side slides back and comes off to the left.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import p5550q_art as print_art
from machines import p5550q_body as body
from machines import p5550q_door as front_door
from machines import p5550q_front as front
from machines import p5550q_live as live
from machines import p5550q_rear as back
from machines import paint
from machines.p5550q_kit import COVER, HALF, HOOD, REAR, SIDE


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#1b1c1e", 0.5, normal=0.2, **g),
        "door": pl.material("door", "#404346", 0.55, normal=0.3, **g),
        "doorin": pl.material("doorin", "#2a2c2e", 0.6),
        "gloss": pl.material("gloss", "#121417", 0.08),
        "handle": pl.material("handle", "#7486d2", 0.3, 0.55),
        "panel": pl.material("panel", "#34363b", 0.5, normal=0.15, **g),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/p5_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/p5_prints.png"),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.9),
        "steelplate": pl.material("steelplate", "#a9acad", 0.4, 0.5),
        "gold": pl.material("gold", "#c9a85a", 0.35, 0.8),
    }
    return m | {k: pl.material(k, c, 0.5) for k, c in print_art.PAINT.items()}


def far_solids(m):
    k = m["case"]
    return [*body.far(k), *front_door.far(m, k)]


def shut(m, arts):
    """All parts of the closed tower by the piece they belong to."""
    moving, well = front.dvd(m, arts)
    wall, ports, supplies, blanks, card = back.everything(m, arts)
    return {
        "door": front_door.door(m, arts), "front": front.cover(m, arts), "side": body.side_cover(m) + body.hood(m, True), "tray": moving, "well": well,
        "panel": front.panel(m, arts), "tape": front.tape(m, arts), "slim": front.slim_filler(m), "bigfiller": front.big_filler(m),
        "disks": [p for i in range(4) for p in front.carrier(m, arts, i)],
        "covers": body.wrap(m) + body.cap(m) + body.hood(m) + body.foot(m), "plugs": front.grille_plugs(m), "dark": front.dark_back(m),
        "wall": wall, "ports": ports, "supplies": supplies, "blanks": blanks, "card": card,
    }  # fmt: skip


def build(a, arts, fold=True):
    m = materials(a)
    p = shut(m, arts)
    if fold:
        for parts in p.values():
            cbm.swatch(parts, arts["swatch"], m["print"])
    live.tag(live.DOORNAME, *p["door"])
    live.tag("tray_dvd", *[o for o in p["tray"] if "control" not in o])
    system = [o for k, v in p.items() if k not in ("door", "front", "side", "tray") for o in v] + p["tray"]
    pins = [o for o in p["door"] if o.name.startswith("hingepin")]  # what is left of the door on the tower
    for o in pins:
        del o["control"]
    door = [o for o in p["door"] if o not in pins]
    working = live.controls({"door": door, "system": system})
    return {
        "controls": working,
        "groups": {"door": pins, "system": system}, "ground": paint(m["case"]), "far": lambda: far_solids(m), "noao": (),
        "far_size": 2048, "ao_size": {"door": (1024, 1024), "system": (2048, 2048)},
        "panels": {
            "panel_door": {"of": "door", "parts": door, "pivot": live.HINGES[live.DOORNAME], "axis": (0, 0, 1), "deg": 112, "order": 1},
            "panel_front": {"of": "system", "parts": p["front"], "pivot": (0, COVER, 260), "move": (0, -150, 60), "order": 2},
            "panel_side": {"of": "system", "parts": p["side"], "pivot": (-HALF, (SIDE + HOOD) / 2, 240), "move": (-150, 40, 0), "order": 3},
        },
        "bays": {"chassis": ((-95, SIDE + 2, 20), (92, REAR - 18, 470))},
    }  # fmt: skip


from machines.p5550q_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "geo", "materials", "open_art", "open_kit", "shut"]
