"""The Symbolics 3600 taken apart in the order of the field maintenance manual: doors, covers, top, cards, blower, drive, backplane, power.
The I/O panel stays on the frame, as the lead of the console is plugged into it. Sources: symbolics3600.sources.md, "Inside"."""

import commodore as cbm
import openable as op
import pipeline as pl

from machines import symbolics3600_incage as incage
from machines import symbolics3600_indisk as indisk
from machines import symbolics3600_inpower as inpower
from machines import symbolics3600_intape as intape
from machines import symbolics3600_layout as lay
from machines import symbolics3600_units as units
from machines.h500_open import limits, way
from machines.symbolics3600_boards import card

STEPS = [
    "Open the front door and lift off the rear door",
    "Take off the side covers",
    "Lift off the top",
    "Take off the front panel, its small computer, and the tape drive with its cable card",
    "Pull out the seven cards",
    "Take out the blower",
    "Draw out the disk drive and take its cable card off at the rear",
    "Take the backplane out at the rear",
    "Take out the power supplies and the power control box, and lift the cover off the large supply",
    "Lift the disk enclosure off its frame and swing out the cards of the drive",
]
B, S = (1024, 1024), (512, 512)
NAMES = {
    "frame": ("Inner cabinet", "Holds everything on four castors. At its foot in the rear is the panel with the sockets.", (1024, 1024)),
    "door_front": ("Front door", "The blower draws its air through the louvres.", B),
    "door_rear": ("Rear door", "The warm air leaves through it.", S),
    "cover_left": ("Left cover", "Plain painted steel.", S),
    "cover_right": ("Right cover", "Plain painted steel.", S),
    "top": ("Top", "Its window frames the front panel.", B),
    "panel_front": ("Front panel", "Keys to answer the start-up questions, a key switch, and lamps for run, fault and power.", S),
    "nanofep": ("NanoFEP", "A small computer with an Intel 8749. It watches the power and the heat and starts the front-end processor.", S),
    "drive_tape": ("Tape drive", "A Cipher Quarterback for quarter-inch cartridges, to load software and to keep copies.", S),
    "card_mem1": ("Memory card, 2 MW", "Two million words. A word has 36 bits, and 7 more to find and mend errors.", S),
    "card_mem2": ("Memory card, 1 MW", "One million words.", S),
    "card_io": ("Input-output card", "Sends picture and sound to the console.", S),
    "card_fe": ("Front end card", "A Motorola 68000 that starts the Lisp processor and looks after slow devices.", S),
    "card_mc": ("Memory control card", "Turns the addresses of the program into places in the memory.", S),
    "card_sq": ("Sequencer card", "Steps through the microcode that carries out each Lisp instruction.", S),
    "card_dp": ("Data path card", "Computes, and checks the type of every value at the same time.", S),
    "blower": ("Blower", "Two bladed wheels on one motor push air up through the cards.", S),
    "drive_disk": ("Disk drive", "A Fujitsu M2351 on slides, 474 megabytes for the programs and the virtual memory. Its supply stands at the rear left.", (1024, 1024)),
    "paddle_io": ("Cable card of input-output", "Carries the signals from the backplane to the sockets.", None),
    "paddle_fe": ("Cable card of the front end", "For the serial lines.", None),
    "backplane": ("Backplane", "All cards meet here. The free places are for more memory and other cards.", S),
    "supply_multi": ("Multi-voltage supply", "Channel 1 gives -5.2 volts on two studs. The strip below gives -2, -12 and +12 volts.", S),
    "supply_five": ("5 volt supply", "Feeds the logic. Large capacitors keep the voltage steady while thousands of chips switch.", S),
    "cover_five": ("Cover of the 5 volt supply", "Holes let the warm air out and keep fingers away.", None),
    "box_power": ("Power control box", "Turns the supplies, the disk and the blower on in the right order. Its lid is left off.", S),
    "disk_enclosure": ("Disk enclosure", "Six disks turn in this sealed casting on the shaft of a motor below. An arm moves the heads.", S),
    "disk_cage": ("Cards of the disk drive", "One moves the arm, one holds the logic, one reads and writes. They fold out for service.", S),
    "tape_board": ("Board of the tape drive", "Runs the motors and turns the signal of the head into bits.", S),
}  # fmt: skip
INSIDE_OF = {
    "tape_board": "drive_tape",
    "cover_five": "supply_five",
    "disk_enclosure": "drive_disk",
    "disk_cage": "drive_disk",
}
CARDS = ("mem1", "mem2", "io", "fe", "mc", "sq", "dp")
Z90, ZM90, Z180 = ((0, 0, 1), 90), ((0, 0, 1), -90), ((0, 0, 1), 180)


def ways(box):
    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, **k)

    out = {
        "frame": [],
        "door_front": [
            op.hinge(1, (*lay.HINGE, 800), (0, 0, 1), -112, (0, 0.55)),
            op.hinge(2, (*lay.HINGE, 800), (0, 0, 1), -68, (0.6, 1)),
        ],
        "door_rear": w("door_rear", 1, 0.3, 1, [(0, 60, 0), (0, 380, 0)], (-600, 440), [Z90], high=0),
        "cover_left": w("cover_left", 2, 0, 0.55, [(0, 14, 0), (-60, 0, 0)], (-440, 90), high=0),
        "cover_right": w("cover_right", 2, 0.2, 1, [(40, 0, 0)], (-510, 76), high=1700),
        "top": w("top", 3, 0, 1, [(0, -30, 0)], (-960, 100), high=1700),
        "panel_front": w("panel_front", 4, 0, 0.5, [(0, -40, 0)], (-1000, 590), high=1700),
        "nanofep": w("nanofep", 4, 0.2, 0.75, [(0, 40, 0)], (-1065, -1200), [((1, 0, 0), 90)], high=1700),
        "drive_tape": w("drive_tape", 4, 0.4, 0.9, [(0, 30, 0)], (670, -1130), high=1700),
        "tape_board": w("tape_board", 4, 0.9, 1, [(0, 0, 60)], (450, -1130), high=0, parent="drive_tape"),
        "blower": w("blower", 6, 0, 1, [(0, -520, 0)], (562, -690), high=0),
        "drive_disk": w("drive_disk", 7, 0, 1, [(0, -760, 0)], (108, -870), high=0),
        "paddle_io": w("paddle_io", 7, 0.05, 0.9, [(0, 700, 0)], (165, -444), [Z90], high=1750),
        "paddle_fe": w("paddle_fe", 4, 0.4, 0.95, [(0, 700, 0)], (425, -960), [Z180], high=1750),
        "backplane": w("backplane", 8, 0, 1, [(0, 800, 0)], (-1055, -700), [Z180], high=1750),
        "supply_multi": w("supply_multi", 9, 0, 0.5, [(0, 540, 0)], (-1240, -1030), [Z180], high=1750),
        "supply_five": w("supply_five", 9, 0.15, 0.7, [(0, 540, 0)], (-1066, -1030), [Z180], high=1750),
        "box_power": w("box_power", 9, 0.4, 0.95, [(0, 0, 300), (0, 400, 0)], (-797, -1120), [Z180], high=1750),
        "disk_cage": [op.hinge(10, indisk.HINGE, (0, 1, 0), -90, (0.5, 1))],
    }
    out["cover_five"] = w("cover_five", 9, 0.72, 1, [(0, 0, 420)], (-1150, 750), high=900, parent="supply_five")
    out["disk_enclosure"] = w("disk_enclosure", 10, 0, 0.6, [(0, 0, 240)], (-472, -1030), high=440, parent="drive_disk")
    for i, n in enumerate(CARDS):
        a, to = 0.1066 * (6 - i), (-854 + 64 * i, -440 - 33 * i)
        out["card_" + n] = w("card_" + n, 5, a, 0.36 + a, [(0, -470, 0)], to, [ZM90], high=1480)
    return out


def leads():
    """Leads from unit to unit, by the manual's wiring drawings (PDF pages 67 and 69): drawn by the player, so they follow what is taken out."""
    k = "#1d1d1f"

    def lead(wires, r, a, b, reach, **more):
        return {"wires": wires, "r": r, "a": op.end(*a), "b": op.end(*b), "reach": reach} | more

    _x, mx1, _y0, my1, _z, mz1 = inpower.MULTI
    fx1 = inpower.FIVE[1]
    y, bx, bz = my1 - 6, inpower.BOX[1], inpower.BOX[5]
    top = inpower.BOX[2] + 32
    zs = inpower.SHELF + 160
    return [
        lead([k], 4.0, ("box_power", (bx - 171, top, bz + 5), (0, 0.2, 1), (1, 0, 0)), ("supply_five", (fx1 - 56, y, zs), (0, 1, -0.4), (1, 0, 0)), [90, 60]),
        lead([k], 4.0, ("box_power", (bx - 210, top, bz + 5), (0, 0.2, 1), (1, 0, 0)), ("supply_multi", (mx1 - 50, y, zs), (0, 1, -0.4), (1, 0, 0)), [90, 60]),
        lead(["#b9babb"] * 16, 0.45, ("disk_enclosure", indisk.ENDS["heads"][0], (1, 0, 0), (0, 0, 2.6)), ("disk_cage", (lay.DISK[0] + 64, 0, 404), (0.3, 0, 1), (0, 2.6, 0)), [70, 60], flat=True),
        lead(["#b9babb"] * 24, 0.45, ("drive_disk", indisk.ENDS["board"][0], (0, 0.5, 1), (0, 2.4, 0)), ("paddle_io", (lay.CARDS["io"] + 4, lay.BACKPLANE + 36, 1075), (0, 1, 0), (0, 0, 1.6)), [70, 80], flat=True),
        lead(["#b9babb"] * 20, 0.45, ("tape_board", (intape.BOARD[0] + 40, intape.BOARD[1] + 206, intape.BOARD[2] + 9), (0, 0.4, 1), (2.6, 0, 0)), ("paddle_fe", (lay.CARDS["fe"] + 4, lay.BACKPLANE + 36, 976), (0, 1, 0), (0, 0, 1.8)), [70, 80], flat=True),
    ]  # fmt: skip


def open_kit(a, arts):
    from machines import symbolics3600 as mac

    m = mac.materials(a)
    m["inside"] = pl.material("sy_inside", "#ffffff", 0.5, tex=f"{a}/sy_inside.png", shine=f"{a}/sy_inside_shine.png")
    shut = mac.parts(m, arts)
    objs = {n: [] for n in NAMES}
    for ob in shut["frame"]:
        objs["backplane" if ob.name.startswith(("backplane", "backbar", "bussocket")) else "frame"].append(ob)
    objs["frame"] += shut["hinges"] + shut["io"] + units.shelf(m) + incage.cage(m, arts)
    objs["backplane"] += incage.back(m, arts)
    objs["door_front"] = shut["door"] + shut["grille"]
    objs["door_rear"] = shut["door_rear"]
    objs["cover_left"], objs["cover_right"] = shut["left"], shut["right"]
    objs["top"] = shut["top"]
    objs["panel_front"] = shut["panel"] + units.panel_foot(m)
    objs["nanofep"] = incage.nanofep(m, arts)
    objs["drive_tape"], objs["tape_board"] = intape.drive(m, arts), intape.board(m, arts)
    for n in CARDS:
        objs["card_" + n] = card(m, arts, n)
    objs["blower"] = inpower.blower(m, arts)
    objs["drive_disk"], objs["disk_enclosure"] = indisk.chassis(m, arts), indisk.enclosure(m, arts)
    objs["disk_cage"] = indisk.cage(m, arts)
    objs["paddle_io"], objs["paddle_fe"] = incage.paddle(m, arts, 0), incage.paddle(m, arts, 1)
    objs["supply_multi"], objs["supply_five"] = inpower.multi(m, arts), inpower.five(m, arts)
    objs["cover_five"], objs["box_power"] = inpower.lid(m, arts), inpower.control(m, arts)
    for obs in objs.values():
        cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [
        op.Part(n, title, objs[n], move[n], INSIDE_OF.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["case", "doors", "inside"], "at": (0, 0, 0), "cables": leads()}
