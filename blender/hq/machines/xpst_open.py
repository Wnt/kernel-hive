"""Dell Dimension XPS T500 taken apart: which object belongs to which part, and the order they come off.
Order after Dell's owner's manual. Everything here is in the tower's own frame (xpst_case); the closed objects are
brought back into it first."""

import geo
import openable as op
import pipeline as pl

from machines import xpst_boards as boards
from machines import xpst_inart as inart
from machines import xpst_metal as metal
from machines import xpst_plastic as plastic
from machines.dim8100_boards import Kit
from machines.dim8100_open import during, limits, turn

STEPS = [
    "Slide the cover back and lift it off",
    "Unlatch the support beam",
    "Unhook the front bezel",
    "Unplug the cables",
    "Take out the power supply",
    "Pull the two cards",
    "Lift off the air duct and the fan",
    "Take out the drive cage and the drives",
    "Take out the card guide and the system board",
    "Take the processor and the memory off the board",
]
DROP = ("rail", "fwall", "shadow")  # plain stand-ins of the closed model, made again with their detail
OPTICAL = (
    "dvd",
    "tray",
    "ejectd",
    "volume",
    "jackd",
    "jackv",
    "busy",
    "pinhole",
    "d_disc",
    "d_dvd",
    "d_phones",
    "d_wedge",
    "d_eject",
)
PORTS = ("diag", "shroud", "sock", "sockf", "usb", "usbf", "tongue", "jack", "pin", "dshell", "dface", "ajack", "ahole")


def open_art(a):
    return inart.artwork(a)


def owner(ob):
    """Part that an object of the closed `system` group belongs to."""
    n = ob.name.split(".")[0]
    x, y, z = (sum(e) / 2 for e in limits(ob))
    if n in DROP:
        return None
    if n in OPTICAL and y < 60:
        return "drive_optical"
    if n in ("shaft", "thumb", "hex", "hexr"):  # thumbscrew of the cover, captive in its lip
        return "panel_cover"
    if n in ("fdd", "flap"):
        return "drive_floppy"
    if y < 415:
        return "chassis"
    if n in ("psu", "inlet", "inletf", "blade", "selframe", "selector", "p_selector") or (
        n in ("screw", "d_cross") and z > 376
    ):
        return "psu"
    if n == "cover":
        return "card_graphics" if abs(z - 138.9) < 6 else "card_modem" if abs(z - 57.7) < 6 else "chassis"
    if n in ("vflange", "rj11", "rjh", "rjp") or (n in ("dshell", "dface", "hole", *PORTS) and z < 150):
        return "card_modem" if z < 80 else "card_graphics"
    return "mainboard" if n in PORTS else "chassis"


def card_out(target, c, a, b, up):
    """Out of its slot, forward off the rear panel, out of the case, turned to the front over the desk, and down."""
    at = lambda u: a + (b - a) * u  # noqa: E731
    d = [t - q for t, q in zip(target, c, strict=True)]
    return [
        during(at(0), at(0.14), 6, (-10, 0, 0)),
        during(at(0.03), at(0.28), 6, (0, -34, 0)),
        during(at(0.28), at(0.42), 6, (-170, 0, 0)),  # clear of the frame, then up over what lies on the desk
        during(at(0.4), at(0.54), 6, (0, 0, up)),
        during(at(0.52), at(0.66), 6, (d[0] + 180, 0, 0)),
        during(at(0.56), at(0.86), 6, (0, d[1] + 34, 0)),
        turn(at(0.56), at(0.86), 6, c, (1, -1, -1), -120),  # contacts down, bracket to the left
        during(at(0.84), at(1), 6, (0, 0, d[2] - up)),
    ]


def motions():
    cover, bay = (-82, 230, 230), (69, 326, 178)
    tail = (
        0,
        232,
        383,
    )  # plug at the optical drive: the cables tip about it, so that the sound lead passes the rear lip
    return {
        "chassis": [],
        "panel_cover": [during(0, 0.25, 1, (0, 26, 0)), during(0.25, 0.6, 1, (-252, 0, 0)), turn(0.5, 0.95, 1, cover, (0, 0, 1), 90), during(0.55, 1, 1, (0, 190, 0))],
        "beam": [during(0, 0.12, 2, (-12, 0, 0)), during(0.12, 0.45, 2, (-250, 0, 0)), during(0.4, 1, 2, (-140, -540, -137)), turn(0.45, 0.85, 2, (-80, 232, 148), (0, 0, 1), 90)],
        "panel_bezel": [turn(0, 0.35, 3, (88, 30, 230), (0, 0, 1), 14), during(0.25, 0.5, 3, (0, -120, 0)), turn(0.5, 0.8, 3, (88, 30, 230), (0, 0, 1), -14), during(0.5, 0.8, 3, (-650, 0, 0)), during(0.75, 1, 3, (0, 520, -4))],
        "cable_power": [during(0.62, 0.82, 4, (-150, 0, 0)), during(0.78, 1, 4, (-100, -60, 190)), during(0.3, 0.8, 5, (-320, -170, -438.5))],
        "cable_molex": [during(0, 0.1, 4, (0, 9, 1)), during(0.1, 0.35, 4, (-240, 0, 0)), during(0.3, 0.45, 4, (0, -30, 0)), during(0.1, 0.6, 5, (-130, 0, 0)), turn(0.4, 0.8, 5, (-55, 170, 290), (0, 1, 0), 90), during(0.5, 1, 5, (-5, -183, -267))],
        "cable_drives": [during(0.3, 0.36, 4, (-14, 4, 0)), during(0.38, 0.44, 4, (0, 1.2, 0)), during(0.36, 0.5, 4, (-102, 0, 0)), turn(0.5, 0.55, 4, tail, (1, 0, 0), -1.9), during(0.5, 0.55, 4, (0, -3.2, 0)), during(0.55, 0.65, 4, (-64, 0, 0)), turn(0.64, 0.76, 4, tail, (1, 0, 0), 1.9), during(0.62, 0.78, 4, (0, -422, 0)), during(0.74, 0.92, 4, (233, 0, 0)), during(0.85, 1, 4, (0, 0, -144))],
        "psu": [during(0, 0.12, 5, (0, -10, 0)), during(0.12, 0.6, 5, (-440, 0, 0)), during(0.6, 1, 5, (0, -180, -340))],
        "card_graphics": card_out((-430, -190, 48), (15, 343, 143), 0.0, 0.55, 80),
        "card_modem": card_out((-606, -190, 51), (12, 343, 62), 0.4, 1, 120),
        "air_duct": [during(0, 0.4, 7, (-262, 0, 0)), during(0.4, 0.75, 7, (0, -420, -201))],
        "fan": [during(0.35, 0.4, 7, (0, -3, 0)), during(0.39, 0.44, 7, (-12, 0, 0)), during(0.43, 0.58, 7, (0, 0, 87)), during(0.57, 0.63, 7, (0, -11, 0)), during(0.62, 0.78, 7, (-140, 0, 0)), during(0.76, 1, 7, (0, -406, -319))],
        "drive_cage": [during(0, 0.5, 8, (-612, 0, 0)), during(0.5, 0.75, 8, (0, 170, -276))],
        "drive_optical": [during(0.72, 0.9, 8, (0, -225, 0)), during(0.88, 1, 8, (0, 0, -98))],
        "drive_floppy": [during(0.3, 0.42, 8, (0, 106, 0)), during(0.42, 0.62, 8, (-270, 0, 0)), during(0.62, 0.86, 8, (0, -400, 0)), during(0.84, 1, 8, (0, 0, -234))],
        "drive_bracket": [during(0.35, 0.47, 8, (0, 62, 0)), during(0.48, 0.66, 8, (-148, 0, 0)), during(0.64, 0.84, 8, (0, -504, 0)), during(0.8, 0.92, 8, (104, 0, 0)), during(0.88, 1, 8, (0, 0, -204))],
        "drive_disk": [during(0, 0.25, 8, (-148, 0, 0)), during(0.2, 0.34, 8, (0, 0, 70)), during(0.34, 0.54, 8, (0, -262, 0)), during(0.52, 0.66, 8, (103, 0, 0)), during(0.6, 0.72, 8, (0, 0, -103))],
        "card_guide": [during(0, 0.08, 9, (-16, 0, 2)), during(0.08, 0.18, 9, (0, 24, 0)), during(0.18, 0.45, 9, (-414, 0, 0)), during(0.28, 0.4, 9, (0, 0, 75)), during(0.42, 0.6, 9, (0, 184, 0)), during(0.58, 0.7, 9, (0, 0, -105))],
        "mainboard": [during(0.36, 0.44, 9, (0, -32, 0)), during(0.44, 0.56, 9, (-60, 0, 0)), during(0.54, 0.6, 9, (0, 0, 10)), during(0.58, 0.78, 9, (-240, 0, 0)), turn(0.78, 1, 9, bay, (0, 0, 1), 90), during(0.78, 1, 9, (0, 18, -36))],
        "ic_cpu": [during(0, 0.4, 10, (-90, 0, 0)), turn(0.35, 0.7, 10, (31, 362, 292), (0, 0, 1), -90), during(0.35, 0.82, 10, (-374, -100, 0)), during(0.78, 1, 10, (0, 0, -153.5))],
        "cpu_guide": [during(0.4, 0.8, 10, (-60, 0, 0))],
        "ram_1": [during(0.2, 0.7, 10, (-70, 0, 0))], "ram_2": [during(0.3, 0.8, 10, (-105, 0, 0))],
        "battery": [during(0.5, 1, 10, (-30, 0, 0))],
    }  # fmt: skip


NAMES = {
    "chassis": ("Chassis", "Steel frame. The right side and the foot stay on it.", (1024, 1024)),
    "panel_cover": ("Cover", "Side, edge of the top and rear lip in one piece. It slides 25 mm back before it comes off.", (512, 512)),
    "beam": ("Support beam", "Stiffens the open side. Dell pressed 'Not a handle' into it.", None),
    "panel_bezel": ("Front bezel", "Held by three tabs. The drives stay in the frame.", (1024, 1024)),
    "cable_power": ("Board power plugs", "A 20-pin plug and a second one for 3.3 volts.", None),
    "cable_molex": ("Drive power lead", "One lead feeds the DVD drive and the hard drive.", None),
    "cable_drives": ("Drive cables", "Ribbons for the DVD, disk and diskette drives, and a brown sound lead.", None),
    "psu": ("Power supply", "200 watts.", (512, 512)),
    "card_graphics": ("Graphics card", "Sits in the AGP slot.", None),
    "card_modem": ("Modem card", "Connects to the telephone line.", None),
    "air_duct": ("Air duct", "Makes the rear fan pull its air past the processor.", (512, 512)),
    "fan": ("Fan", "The only fan outside the power supply.", (512, 512)),
    "drive_cage": ("Drive cage", "Slides out sideways with its drives in place.", (512, 512)),
    "drive_optical": ("DVD-ROM drive", "Screwed to the drive cage.", (512, 512)),
    "drive_floppy": ("Diskette drive", "3.5-inch diskettes of 1.44 MB.", None),
    "drive_bracket": ("Second hard-drive bracket", "Empty in this machine.", None),
    "drive_disk": ("Hard drive", "13.6 GB. It stands on edge behind the front bezel.", (256, 256)),
    "card_guide": ("Card guide", "One moulding steadies long cards and holds the hard drive and the diskette drive.", (1024, 1024)),
    "mainboard": ("System board", "Intel 440BX chipset, one AGP, five PCI and one ISA slot.", (1024, 1024)),
    "ic_cpu": ("Pentium III processor", "500 MHz, on a cartridge with its heat sink.", (256, 256)),
    "cpu_guide": ("Processor bracket", "Two uprights that hold the cartridge in Slot 1.", None),
    "ram_1": ("Memory module 1", "SDRAM. The board takes three modules.", None),
    "ram_2": ("Memory module 2", "SDRAM. The board takes three modules.", None),
    "battery": ("Battery", "Keeps the clock running when the power is off.", None),
}  # fmt: skip
ON_BOARD = ("ic_cpu", "cpu_guide", "ram_1", "ram_2", "battery")
BLACK, RED, YELLOW, BLUE, ORANGE, WHITE, GREY, PURPLE = (
    "#1c1c1e",
    "#c41e22",
    "#e8be1e",
    "#2c54be",
    "#d67422",
    "#d8d8d4",
    "#808286",
    "#54408c",
)


def leads(ends):
    """Live leads from the supply to its two plugs and to the drives."""
    main, small = ends
    a = lambda x, z: op.end("psu", (x, 287, z), (0, -1, 0), (2.0, 0, 0.5))  # noqa: E731
    m = metal.MOLEX[0]
    return [
        {"wires": [RED, YELLOW, BLACK, RED, BLACK, RED, GREY, BLACK, ORANGE, RED, WHITE, BLACK, PURPLE, RED, BLACK, YELLOW], "r": 1.0, "a": a(-46, 385), "b": op.end("cable_power", main, (-1, -0.15, 0), (0, 0, 2.6))},
        {"wires": [BLUE, BLUE, BLUE, BLACK, BLACK, BLACK], "r": 1.0, "a": a(-46, 377), "b": op.end("cable_power", small, (-1, -0.2, 0), (0, 0, 4))},
        {"wires": [YELLOW, BLACK, BLACK, RED], "r": 1.05, "a": a(-46, 370), "b": op.end("cable_molex", (m[0], m[1] + 13, m[2]), (0, 1, 0), (3.6, 0, 0))},
    ]  # fmt: skip


def open_kit(a, arts):
    from machines import xpst as mac

    shut = op.closed(mac.build(a, arts), "system")
    m = {"inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/xpst_inside.png")}
    objs = {n: [] for n in NAMES}
    for group, obs in shut.items():
        for ob in obs:
            geo.move(ob, [-c for c in mac.TOWER])
            part = owner(ob) if group == "system" else group
            if part:
                objs[part].append(ob)
    print("[hq] owners", {n: sorted({o.name.split(".")[0] for o in v}) for n, v in objs.items() if v})

    def add(part, draw):
        k = Kit(arts)
        got = draw(k)
        objs[part].append(k.make("bits_" + part, m["inside"]))
        return got

    add("chassis", metal.chassis)
    add("beam", plastic.beam)
    ends = add("cable_power", plastic.power_plugs)
    add("cable_molex", plastic.drive_plugs)
    add("cable_drives", plastic.drive_cables)
    add("psu", metal.supply)
    add("air_duct", metal.duct)
    add("fan", metal.fan)
    add("drive_cage", metal.drive_cage)
    add("drive_optical", metal.optical)
    add("drive_floppy", metal.floppy)
    add("drive_bracket", metal.bracket)
    add("drive_disk", metal.disk)
    add("card_guide", plastic.card_guide)
    add("battery", boards.cell)
    for n in ("card_graphics", "card_modem"):
        objs[n].append(boards.card(m, arts, n))
    objs["mainboard"].append(boards.mainboard(m, arts))
    objs["ic_cpu"].append(boards.cpu(m, arts))
    objs["cpu_guide"].append(boards.guide(m, arts))
    objs["ram_1"].append(boards.dimm(m, arts, 2, "ram_1"))
    objs["ram_2"].append(boards.dimm(m, arts, 1, "ram_2"))
    way, parts = motions(), []
    for n, (title, note, ao) in NAMES.items():
        parent = "mainboard" if n in ON_BOARD else "drive_cage" if n == "drive_optical" else None
        parts.append(op.Part(n, title, objs[n], way[n], parent=parent, ao=ao, note=note))
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "at": mac.TOWER,
        "cables": leads(ends),
        "motions": [op.move(1, (400, 0, 0))],
    }  # to the right on the table: the parts lie at the left
