"""Sun Ultra 40 taken apart, in the order of its service manual (820-0123-13, chapters 3 to 7), which is the Ultra 45's too. The case,
the tray with its latch, the fan tray, the disks and the supply are that machine's; ultra40_board and ultra40_units hold the rest.
Sources: ultra40.sources.md, "Inside".
"""

from machines import ultra40_board as board
from machines import ultra40_inart as inart
from machines import ultra40_units as unit
from machines import ultra45_open as sister

WORDS = {
    "card_graphics": ("Graphics card", "PCI Express card for two digital displays, with a socket for stereo glasses."),
    "cable_graphics": ("Graphics power lead", "Brings more power to the graphics slots than the board alone can give."),
    "cable_signal": ("Signal cables", "The four red ones are for the disks, the flat grey one is for the DVD drive."),
    "cable_power": ("Power leads", "Plugs P1 and P2 feed the system board, P3 the disks and P4 the graphics cards."),
    "mainboard": ("System board", "Board for two AMD Opteron processors, on a steel tray."),
    "ram_1": ("Memory of processor 0", "Four DDR modules. The slots of processor 1 are empty."),
    "io_module": ("DVD and audio module", "Slides out through the front. It carries the FireWire, USB and sound sockets."),
} | {f"heatsink_cpu_{i}": (f"Processor cooler {i}", "Six heat pipes, two stacks of fins and a fan between them.") for i in (0, 1)} | {
    f"ic_cpu_{i}": (f"AMD Opteron processor {i}", "64-bit processor with its own memory controller.") for i in (0, 1)
}  # fmt: skip
STEPS = [*sister.STEPS]
STEPS[2] = "Unplug the power lead, remove the screw and pull out the graphics card"


def open_art(a):
    return {"inside": inart.artwork(a)}


def open_kit(a, arts):
    from machines import ultra40 as u

    return sister.kit(a, arts, u, board, unit, WORDS, STEPS, 145.1)
