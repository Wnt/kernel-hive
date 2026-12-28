"""The XL1200 taken apart: covers, drives, the bridge, the two boards, fan, backplane and supply, and at last the large chips and the memory of
the main board. The order is an ESTIMATE; the manual tells only that the front cover comes off to reach the drives. Sources: xl1200.sources.md."""

import commodore as cbm
import openable as op
import pipeline as pl

from machines import xl1200_boards as boards
from machines import xl1200_dim as dim
from machines import xl1200_units as units
from machines.h500_open import LIE_ALONG, limits, way

STEPS = [
    "Lift off the top",
    "Take off the front cover",
    "Take off both side panels",
    "Draw the tape unit and the disk out to the front",
    "Take off the bridge, the lower plate and the covers of the empty slots at the rear",
    "Pull out the two boards at the rear",
    "Take out the fan and the power supply",
    "Take out the backplane",
    "Lift the processor, the floating point chip and the memory off the main board",
]
B, S = (1024, 1024), (512, 512)
NAMES = {
    "frame": ("Chassis", "Seven slots at the rear, three places for drives in front. The main switch and the mains socket are in the plinth.", B),
    "top": ("Top", "The warm air leaves through its slots on three sides.", B),
    "cover_front": ("Front cover", "Its opening shows only the topmost of the three drive places.", B),
    "side_left": ("Left panel", "Painted sheet steel.", S),
    "side_right": ("Right panel", "Painted sheet steel.", S),
    "panel_switch": ("Switch panel", "The left switch resets the machine. The right one is the power switch, with a green light in it.", None),
    "drive_tape": ("Tape unit", "A 3M MCD-40 for small DC2000 cartridges, to load software and to make backups. It has to be in the top place.", S),
    "drive_disk": ("Disk drive", "A full-height 5.25 inch disk. The machine holds up to three; the third place is empty here.", S),
    "bridge": ("IMbus bridge", "Joins the main board to the I/O board with 160 contacts, past the slower VMEbus.", None),
    "plate_low": ("Lower rear plate", "Closes the space under the cards.", None),
    "slot_covers": ("Slot covers", "Slots three to seven are free for VMEbus cards, such as a color display board.", S),
    "board_main": ("Main board", "A whole Lisp machine on one board: processor, memory and the start-up computer, the FEP. It must be in slot one.", S),
    "chip_ivory": ("Ivory processor", "Symbolics' own chip for Lisp. A word has 40 bits, 8 of them for the type of the data and the shape of lists.", None),
    "chip_weitek": ("Floating point chip", "A Weitek 3164 for calculating with fractions.", None),
    "memory_a": ("Memory board, rear", "One of two alike. Its memory chips stand on edge to save room.", None),
    "memory_b": ("Memory board, front", "The red bars bring the current to the chips.", None),
    "board_io": ("I/O board", "Serves the display and keyboard, the network, the disks and a serial line. Its chips are our estimate.", S),
    "fan": ("Fan", "One fan blows air up through the cards.", S),
    "supply": ("Power supply", "Turns the mains into the low voltages of the boards and drives.", S),
    "backplane": ("Backplane", "The seven slots of the VMEbus meet here, and the cables of the drives.", S),
}  # fmt: skip
INSIDE_OF = {n: "board_main" for n in ("chip_ivory", "chip_weitek", "memory_a", "memory_b")}
FACE_UP = [LIE_ALONG]  # a board laid down with its parts up, its rear edge to the left
Z180 = ((0, 0, 1), 180)
OVER = 660.0


def ways(box):
    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, **{"high": OVER, **k})

    out = {
        "frame": [],
        "top": w("top", 1, 0, 1, [(0, 12, 60)], (-690, 60)),
        "cover_front": w("cover_front", 2, 0, 1, [(0, -60, 0)], (-930, 330)),
        "side_left": w("side_left", 3, 0, 0.6, [(-30, 0, 0)], (-510, 60), high=0),
        "side_right": w("side_right", 3, 0.3, 1, [(90, 0, 0)], (-480, 60)),
        "panel_switch": w("panel_switch", 4, 0, 0.5, [(0, -60, 0)], (180, -560), high=0),
        "drive_tape": w("drive_tape", 4, 0.1, 0.55, [(0, -260, 0)], (100, -640), high=0),
        "drive_disk": w("drive_disk", 4, 0.5, 1, [(0, -260, 0)], (-10, -640), high=0),
        "bridge": w("bridge", 5, 0, 0.6, [(0, 110, 0)], (-470, -470)),
        "plate_low": w("plate_low", 5, 0.15, 0.75, [(0, 40, 0)], (-930, 250)),
        "slot_covers": w("slot_covers", 5, 0.35, 1, [(0, 110, 0)], (-930, 170)),
        "board_io": w("board_io", 6, 0, 0.65, [(0, 500, 0)], (-60, -1010), FACE_UP),
        "board_main": w("board_main", 6, 0.35, 1, [(0, 500, 0)], (-500, -1010), FACE_UP),
        "fan": w("fan", 7, 0, 0.6, [(-260, 0, 0)], (-310, 330), high=0),
        "supply": w("supply", 7, 0.35, 1, [(-130, 0, 0)], (-310, 70), high=300),
        "backplane": w("backplane", 8, 0, 1, [(-200, 0, 0)], (-310, -230), [Z180], high=0),
    }
    for i, (n, d) in enumerate(
        (
            ("chip_ivory", (-46, 0, 0)),
            ("chip_weitek", (-46, 0, 0)),
            ("memory_a", (-70, 0, 0)),
            ("memory_b", (-70, 0, 0)),
        )
    ):
        out[n] = [op.move(9, d, (0.22 * i, 0.34 + 0.22 * i))]
    return out


def leads():
    """Loose cables, drawn by the player so that they follow what is taken out."""
    x0, _x1, y0, y1, z0, _z1 = units.SUPPLY
    bx, bz, by = -42.5, dim.PANEL[0] + 2, units.BACK_Y - 4.2
    h = dim.PANEL[1] - dim.PANEL[0] - 4
    a, b = units.PLACES[0], units.PLACES[1]
    d = units.DRIVE + 9.4

    def lead(wires, r, p, q, reach, **more):
        return {"wires": wires, "r": r, "a": op.end(*p), "b": op.end(*q), "reach": reach} | more

    grey = ["#b6b8ba"] * 18
    return [
        lead(["#a3261f", "#a3261f"], 2.2, ("supply", (x0 + 72, y1 - 12, z0 + 330), (-1, 0.4, 0), (0, 0, 9)), ("backplane", (bx + 24, by - 4, bz + 236), (0, -1, 0), (0, 0, 88)), [50, 50]),
        lead(["#1d1d1f", "#1d1d1f"], 2.2, ("supply", (x0 + 72, y1 - 12, z0 + 110), (-1, 0.4, 0), (0, 0, 9)), ("backplane", (bx + 120, by - 4, bz + 60), (0, -1, 0), (0, 0, 88)), [50, 50]),
        lead(["#cfae3c", "#1d1d1f", "#1d1d1f", "#a3261f"], 0.9, ("supply", (x0 + 72, y1 - 14, z0 + 290), (-1, 0.4, 0), (0, 0, 2.4)), ("drive_tape", (units.BAY[0] + 26, d + 184, a[0] + 21), (0, 1, 0), (0, 0, 5)), [50, 50]),
        lead(["#cfae3c", "#1d1d1f", "#1d1d1f", "#a3261f"], 0.9, ("supply", (x0 + 72, y1 - 14, z0 + 270), (-1, 0.4, 0), (0, 0, 2.4)), ("drive_disk", (units.BAY[1] - 18, d + 207, b[1] - 20), (0, 1, 0), (0, 0, 5)), [50, 50]),
        lead(grey, 0.6, ("drive_tape", (units.BAY[0] + 27, d + 185, a[0] + 73), (0, 1, 0), (0, 0, 3.4)), ("backplane", (bx + 70, by - 10, bz + h - 34), (0, -1, 0), (3.4, 0, 0)), [40, 40], flat=True),
        lead(grey[:14], 0.6, ("drive_disk", (units.BAY[1] - 11, d + 211, b[0] + 47), (0, 1, 0), (0, 0, 3.4)), ("backplane", (bx + 70, by - 10, bz + h - 58), (0, -1, 0), (3.4, 0, 0)), [40, 40], flat=True),
    ]  # fmt: skip


def open_kit(a, arts):
    from machines import xl1200 as mac

    m = mac.materials(a)
    m["inside"] = pl.material("xl_inside", "#ffffff", 0.5, tex=f"{a}/xl_inside.png", shine=f"{a}/xl_inside_shine.png")
    shut = mac.parts(m, arts, True)
    objs = {
        "frame": shut["plinth"] + shut["rear"] + shut["cage"] + units.frame(m, arts), "top": shut["lid"], "cover_front": shut["front"] + units.ribs(m), "side_left": shut["left"], "side_right": shut["right"],
        "panel_switch": shut["switches"] + units.switch_foot(m), "drive_tape": shut["tape"] + units.tape_body(m, arts), "drive_disk": units.disk(m, arts), "bridge": shut["bridge"], "plate_low": shut["low"], "slot_covers": shut["covers"],
        "board_main": shut["main"] + boards.main_board(m, arts), "chip_ivory": boards.ivory(m, arts), "chip_weitek": boards.weitek(m, arts), "memory_a": boards.memory(m, arts, 0), "memory_b": boards.memory(m, arts, 1),
        "board_io": shut["io"] + boards.io_board(m, arts), "fan": units.fan(m, arts), "supply": units.supply(m, arts), "backplane": units.backplane(m, arts),
    }  # fmt: skip
    for obs in objs.values():
        cbm.swatch(obs, arts["swatch"], m["print"])
    move = ways({n: limits(obs) for n, obs in objs.items()})
    parts = [
        op.Part(n, title, objs[n], move[n], INSIDE_OF.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["case", "rear", "fill"], "at": (0, 0, 0), "cables": leads()}
