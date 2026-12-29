"""Apple ProFile, only the version that opens: `build.py -- lisapro_disk <dir> --open`.

The closed disk belongs to the desk set of lisapro.py. Order of steps from section 2 of the ProFile service manual
(072-0116); the plate at the rear comes off with the supply there, here as a step of its own. ESTIMATED: the way the
parts are laid out on the desk.
"""

from machines import (
    bbc_slim as slim,
    lisapro,
    lisapro_art,
    lisapro_board_art,
    lisapro_case as case,
    lisapro_inside as ins,
)
from openable import Part, hinge, move

STEPS = (
    "Switch off, unplug both cables and lift the hard disk down to the desk",
    "Undo three screws below and four at the rear, then lift the cover off",
    "Take the dark plates off the rear",
    "Unplug the flat cable and lift the controller board off its clips",
    "Lift the power supply out",
    "Lift out the drive with the boards below it",
    "Take the analog board and the motor board off the drive",
)
O = lisapro.seat(0, 0, 0)
DOWN = (O[0], -200.0, 0.0)  # where its front stands on the desk afterwards


def shift(step, by, span=(0, 1)):
    """A move in the disk's own upright frame: it was modelled leaning with the Lisa, and is levelled in step 1."""
    return move(step, tuple(q - o for q, o in zip(lisapro.seat(*by), O, strict=True)), span)


# The cables go back out of their sockets and are laid down behind the disk, their upper ends towards it.
# They stay clear of the wall behind the desk (short pull, turn, then the rest), the mains cord first.
def lay(up, start, aside=0):
    return [
        move(1, (0, 125, 0), (start, start + 0.1)),
        *([move(1, (aside, 0, 0), (0.1, 0.18))] if aside else []),
        hinge(1, (0, 240, 0), (1, 0, 0), 90, (0.28, 0.45)),
        move(1, (0, 0, up), (0.28, 0.45)),
        move(1, (0, 135, 0), (0.4, 0.5)),
    ]


# id: name, note, side of its AO map, parent, motions
INFO = {
    "base": ("Base", "Open under the drive, so that air reaches the boards. Six rubber feet stand on the Lisa.", 1024, None,
             [move(1, (0, 0, 110), (0.18, 0.3)), hinge(1, O, (1, 0, 0), -lisapro.seat.tilt, (0.6, 0.7)), move(1, (0, DOWN[1] - O[1], 0), (0.65, 0.85)), move(1, (0, 0, DOWN[2] - O[2] - 110), (0.85, 1))]),
    "data_cable": ("Data cable", "25 wires from the disk to the Lisa's parallel port, side by side.", None, None, lay(13, 0.18)),
    "mains_cord": ("Mains cord", "The disk has a mains supply and a switch of its own.", None, None, lay(26, 0, -75)),
    "cover": ("Cover", "The red READY lamp in its front lights when the disk has reached its speed.", 1024, "base", [shift(2, (0, 0, 170), (0, 0.4)), shift(2, (-460, 0, 0), (0.4, 0.8)), shift(2, (0, 0, -180), (0.8, 1))]),
    "rear_plates": ("Rear plates", "Slots for warm air, and the openings for the data socket, mains inlet and switch.", 512, "base", [shift(3, (0, 75, 0))]),
    "bracket": ("Rear bracket", "Zinc-plated steel. Holds the rear of the case together.", 512, "base", []),
    "controller": ("Controller board", "A small computer of its own: it finds the blocks on the disk and talks to the Lisa.", 1024, "base",
                   [shift(4, (0, 0, 130), (0.2, 0.45)), shift(4, (460, 0, 0), (0.45, 0.8)), shift(4, (0, 0, -205), (0.8, 1))]),
    "power_supply": ("Power supply", "Astec AA11771B, a closed box: the maker forbids opening it.", 1024, "base",
                     [shift(5, (0, -14, 0), (0, 0.1)), shift(5, (0, 0, 130), (0.1, 0.4)), shift(5, (450, 280, 0), (0.4, 0.8)), shift(5, (0, 0, -152), (0.8, 1))]),
    "drive": ("Disk drive", "Seagate ST-506, the first 5.25-inch hard disk: 5 megabytes. Its chamber is sealed against dust.", 1024, "base",
              [shift(6, (0, 0, 190), (0, 0.4)), shift(6, (475, 0, 0), (0.4, 0.75)), shift(6, (0, 0, -209), (0.75, 1))]),
    "analog_board": ("Analog board", "Reads and writes the faint signals of the heads. It sits below the sealed chamber.", 1024, "drive", [shift(7, (0, 220, 0), (0, 0.5))]),
    "flat_cable": ("Flat cable", "34 wires between the analog board and the edge of the controller board.", None, "analog_board",
                   [hinge(4, lisapro.seat(15, 118, 23), tuple(q - o for q, o in zip(lisapro.seat(0, 1, 0), O, strict=True)), 9.5, (0, 0.2)), shift(4, (0, 0, 6), (0, 0.2))]),
    "motor_board": ("Motor control board", "Keeps the disk at 3 600 turns a minute.", 512, "drive", [shift(7, (0, 415, 0), (0.4, 0.9)), shift(7, (0, 0, -15), (0.9, 1))]),
}  # fmt: skip


def art(a):
    return {"profile": lisapro_art.artwork(a)}


def open_art(a):
    return {"disk": lisapro_board_art.artwork(a)}


def open_kit(a, arts):
    pa, ink = arts["profile"], arts["disk"]
    m = ins.materials(a, case.materials(a))
    data, mains = lisapro.lisapro_cables.leads(m, pa, lisapro.seat)
    cover, base = case.body(m, deep=True)
    objs = {
        "base": [*ins.tray(m, base), *case.feet(m)],
        "cover": [cover, *case.fronts(m, pa), *ins.lamp_board(m, ink)],
        "rear_plates": ins.rear(m, pa),
        "bracket": ins.bracket(m, ink),
        "controller": ins.controller(m, ink, pa),
        "power_supply": ins.supply(m, ink, pa),
        "drive": ins.drive(m, ink),
        "analog_board": ins.analog(m, ink),
        "flat_cable": ins.flat_cable(m, ink),
        "motor_board": ins.motor(m, ink),
    }
    lisapro.stand([o for obs in objs.values() for o in obs])
    objs |= {"data_cable": data, "mains_cord": mains}
    parts = []
    for name, (label, note, size, parent, motions) in INFO.items():
        case.paint(objs[name], m, pa)
        p = Part(name, label, objs[name], motions, parent, ao=(size, size) if size else None, note=note)
        slim.trim(p)
        parts.append(p)
    return {"parts": parts, "steps": STEPS, "at": (0, 0, 0), "replaces": ["profile", "profile_leads"]}


__all__ = ["art", "open_art", "open_kit"]
