"""The Symbolics 3600 taken apart in the order of the field maintenance manual: doors, covers, top, cards, blower, drive, backplane, power.
The I/O panel stays on the frame, as the lead of the console is plugged into it. Sources: symbolics3600.sources.md, "Inside"."""

import commodore as cbm
import openable as op

from machines import symbolics3600_inside as inside
from machines import symbolics3600_layout as lay
from machines import symbolics3600_units as units
from machines.h500_open import limits, way
from machines.symbolics3600_boards import card

STEPS = [
    "Open the front door and lift off the rear door",
    "Take off the side covers",
    "Lift off the top",
    "Take off the front panel, its small computer and the tape drive",
    "Pull out the seven cards",
    "Take out the blower",
    "Draw out the disk drive",
    "Take the cable cards and the backplane out at the rear",
    "Take out the power supplies and the power control box",
]
B, S = (1024, 1024), (512, 512)
NAMES = {
    "frame": ("Inner cabinet", "Holds everything on four castors. At its foot in the rear is the panel with the sockets.", (2048, 2048)),
    "door_front": ("Front door", "The blower draws its air through the louvres.", B),
    "door_rear": ("Rear door", "The warm air leaves through it.", B),
    "cover_left": ("Left cover", "Plain painted steel.", S),
    "cover_right": ("Right cover", "Plain painted steel.", S),
    "top": ("Top", "Its window frames the front panel.", B),
    "panel_front": ("Front panel", "Keys to answer the start-up questions, a key switch, and lamps for run, fault and power.", S),
    "nanofep": ("NanoFEP", "A small computer with an Intel 8749. It watches the power and the heat and starts the front-end processor.", S),
    "drive_tape": ("Tape drive", "For quarter-inch cartridges, to load software and to keep copies.", S),
    "card_mem1": ("Memory card, 2 MW", "Two million words. A word has 36 bits, and 7 more to find and mend errors.", S),
    "card_mem2": ("Memory card, 1 MW", "One million words.", S),
    "card_io": ("Input-output card", "Sends picture and sound to the console.", S),
    "card_fe": ("Front end card", "A Motorola 68000 that starts the Lisp processor and looks after slow devices.", S),
    "card_mc": ("Memory control card", "Turns the addresses of the program into places in the memory.", S),
    "card_sq": ("Sequencer card", "Steps through the microcode that carries out each Lisp instruction.", S),
    "card_dp": ("Data path card", "Computes, and checks the type of every value at the same time.", S),
    "blower": ("Blower", "Two wheels on one motor push air up through the cards.", B),
    "drive_disk": ("Disk drive", "A Fujitsu drive on slides, for the programs and the virtual memory.", B),
    "paddle_io": ("Cable card of input-output", "Carries the signals from the backplane to the sockets.", None),
    "paddle_fe": ("Cable card of the front end", "For the serial lines.", None),
    "backplane": ("Backplane", "All cards meet here. The free places are for more memory and other cards.", S),
    "supply_multi": ("Multi-voltage supply", "Gives +12, -12, -5.2 and -2 volts.", S),
    "supply_five": ("5 volt supply", "Feeds the logic through two copper bars.", S),
    "box_power": ("Power control box", "Turns the supplies, the disk and the blower on in the right order.", S),
}  # fmt: skip
CARDS = ("mem1", "mem2", "io", "fe", "mc", "sq", "dp")
Z90 = ((0, 0, 1), 90)


def ways(box):
    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, **k)

    out = {
        "frame": [],
        "door_front": [op.hinge(1, (*lay.HINGE, 800), (0, 0, 1), -112, (0, 0.55))],
        "door_rear": w("door_rear", 1, 0.3, 1, [(0, 60, 0), (0, 380, 0)], (-600, 440), [Z90], high=0),
        "cover_left": w("cover_left", 2, 0, 0.6, [(0, 14, 0), (-60, 0, 0)], (-440, 14), high=0),
        "cover_right": w("cover_right", 2, 0.2, 1, [(40, 0, 0)], (-510, 0), high=1700),
        "top": w("top", 3, 0, 1, [(0, -30, 0)], (-960, 0), high=1700),
        "drive_tape": w("drive_tape", 4, 0.45, 1, [(0, 30, 0)], (-1130, 640), high=1700),
        "nanofep": w("nanofep", 4, 0.25, 0.85, [(0, 40, 0)], (-850, 610), high=1700),
        "panel_front": w("panel_front", 4, 0, 0.6, [(0, -40, 0)], (-930, 490), high=1700),
        "blower": w("blower", 6, 0, 1, [(0, -520, 0)], (540, -800), high=0),
        "drive_disk": w("drive_disk", 7, 0, 1, [(0, -760, 0)], (0, -870), high=0),
        "paddle_io": w("paddle_io", 8, 0, 0.5, [(0, 700, 0)], (-60, 1000), high=0),
        "paddle_fe": w("paddle_fe", 8, 0.1, 0.6, [(0, 700, 0)], (-130, 1000), high=0),
        "backplane": w("backplane", 8, 0.4, 1, [(0, 800, 0)], (260, 1000), high=0),
        "supply_multi": w("supply_multi", 9, 0, 0.7, [(0, 540, 0)], (-770, 895), high=1050),
        "supply_five": w("supply_five", 9, 0.3, 1, [(0, 540, 0)], (-990, 895), high=1050),
        "box_power": w("box_power", 9, 0.6, 1, [(0, 0, 300), (0, 400, 0)], (-540, 880), [Z90], high=1050),
    }
    for i, n in enumerate(CARDS):
        out["card_" + n] = w(
            "card_" + n,
            5,
            0.1066 * (6 - i),
            0.36 + 0.1066 * (6 - i),
            [(0, -470, 0)],
            (-643 - 72 * i, -760),
            [((0, 0, 1), 180)],
            high=1480,
        )
    return out


def open_kit(a, arts):
    from machines import symbolics3600 as mac

    m = mac.materials(a)
    shut = mac.parts(m, arts)
    objs = {n: [] for n in NAMES}
    for ob in shut["frame"]:
        objs["backplane" if ob.name.startswith(("backplane", "backbar", "bussocket")) else "frame"].append(ob)
    objs["frame"] += shut["hinges"] + shut["io"] + units.shelf(m)
    objs["door_front"] = shut["door"] + shut["grille"]
    objs["door_rear"] = shut["door_rear"]
    objs["cover_left"], objs["cover_right"] = shut["left"], shut["right"]
    objs["top"] = shut["top"]
    objs["panel_front"] = shut["panel"] + units.panel_foot(m)
    objs["nanofep"], objs["drive_tape"] = units.nanofep(m), units.tape(m, arts)
    for n in CARDS:
        objs["card_" + n] = card(m, arts, n)
    objs["blower"], objs["drive_disk"] = inside.blower(m), inside.drive(m, arts)
    objs["paddle_io"], objs["paddle_fe"] = units.paddle(m, 0), units.paddle(m, 1)
    objs["supply_multi"], objs["supply_five"], objs["box_power"] = (
        units.supply_multi(m),
        units.supply_five(m),
        units.sequencer(m),
    )
    for obs in objs.values():
        cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [op.Part(n, title, objs[n], move[n], ao=ao, note=note) for n, (title, note, ao) in NAMES.items()]
    return {"parts": parts, "steps": STEPS, "replaces": ["case", "doors", "inside"], "at": (0, 0, 0), "cables": []}
