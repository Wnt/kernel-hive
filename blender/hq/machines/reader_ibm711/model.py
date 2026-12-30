"""IBM 711 Card Reader, Model 2 (1959), as it stood beside the console of an IBM 7090 or 7094.

Origin on the floor in the middle of the machine, front -Y, millimetres. 806 x 749 x 803 mm (31 3/4 x 29 1/2 x 31 5/8 in), MEASURED: IBM 7094
installation manual GC22-6706-2, page 45. The rest is in sources.md.

The top cover lifts, the front and rear covers come straight off, the side covers sideways. By hand: door_panel, the door of the control panel,
tips forward on its foot. For the hall: drum_stacker turns and cards_hopper sinks as cards are read.
"""

import openable
from machines.shared import ibm71x_parts as parts
from machines.ibm7094 import kit
from machines import paint
from machines.reader_ibm711 import art as pic
from machines.reader_ibm711 import case

NAME = "reader_ibm711"
LIT = {"lamp_selected": "#fff0c4", "lamp_ready": "#fff0c4"}


def art(a):
    return pic.artwork(a)


def about(name):
    if name == "door_panel":
        a, b, c, _ = case.DOOR
        return {
            "name": "Door of the control panel",
            "at": ((a + b) / 2, 3 - case.D, c),
            "open": {"axis": (1, 0, 0), "deg": 42, "time": 1.1},
        }
    if name == "drum_stacker":
        return {"at": ((case.CARD[0] + case.CARD[1]) / 2, *case.DRUM[:2]), "spins": (-1, 0, 0)}
    if name == "cards_hopper":
        return {"slides": (0, 0, -25.5)}
    return {"on": LIT.get(name, "#ff5236")}


def materials(a):
    from machines.ibm7094.kit import flats, print_material

    m = flats(parts.FLAT)
    m["print"] = print_material(a, NAME)
    m["ground"] = m["paint"]
    return m


def pieces(m, arts):
    """{part: [objects]} of the closed reader."""
    p = m["print"]
    strip, lamps = case.keys(arts, p)
    out = {
        "base": case.base(arts, p), "top": case.top_cover(arts, p), "keys": [*strip, *case.lamps(lamps)], "front": case.front_cover(arts, p), "lining": case.lining(arts, p),
        "side_left": parts.side("side_left", m, -1, case.W, case.D, case.SIDE, 784), "side_right": case.side_right(arts, p, m), "rear": case.rear_cover(arts, p),
        "door": case.door(arts, p), "plugboard": case.plugboard(arts, p), "well": case.well(arts, p), "fill": case.fill(arts, p),
        "hopper": case.hopper(arts, p), "cards": [*case.cards(arts, p), *case.weight(arts, p)], "stacker": case.stacker(arts, p), "drum": case.drum(arts, p), "cables": case.cables(arts, p),
    }  # fmt: skip
    for k, n in (("door", "door_panel"), ("drum", "drum_stacker"), ("cards", "cards_hopper")):
        for o in out[k]:
            kit.mark(o, n)
    for k, obs in out.items():
        kit.swatch(obs, arts, m)
        for o in obs:
            o["part"] = k
    return out


def build(a, arts):
    m = materials(a)
    groups = {"reader": [o for obs in pieces(m, arts).values() for o in obs]}
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 1024,
        "ao_size": {"reader": (2048, 2048)}, "under": 84,
    }  # fmt: skip


def far(m):
    kit.dull(f"{NAME}_print")
    return case.far(m, m["ground"])


def open_kit(a, arts):
    from machines.reader_ibm711 import open as reader_ibm711_open

    return reader_ibm711_open.kit(a, arts, openable.closed(build(a, arts), "reader"))
