"""Macintosh Quadra 800 taken apart. The closed model gives the case, the ports and the front; this file adds what is inside:
logic board 820-0380-A, 68040, power supply with fan, loudspeaker, floppy drive, hard disk, AppleCD 300i, cables and chassis.
Order of the steps: Apple Service Source, Macintosh Quadra 800/WS 80, "Take Apart". Sources, sizes, estimates: quadra800.sources.md, "Inside".
"""

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import quadra800_case as case
from machines import quadra800_open_board as brd
from machines import quadra800_open_drives as drv
from machines import quadra800_open_frame as frm
from machines import quadra800_open_units as unit

STEPS = ["Loosen the four cover screws", "Slide the cover forward and lift it off", "Unclip the speaker housing", "Unplug and slide out the three drives",
         "Unplug the cables from the logic board and lift them out", "Take out the brace and the power supply", "Undo the screw and swing the logic board out",
         "Pull off the rear cover", "Take the logic board apart", "Open the power supply, the front and the drives"]  # fmt: skip

SUPPLY = ("iecbody", "iecnose", "iecslot", "iecwell", "iecfloor", "blade")
BOARD = (
    "dshell",
    "dface",
    "jack",
    "mdring",
    "mdface",
    "shield",
    "ajack",
    "ahole",
    "eside",
    "ebody",
    "eshell",
    "eface",
    "elatch",
    "epost",
    "swbtn",
    "swslot",
    "dpost",
    "dplate",
    "dscrew",
)
BASE = ("tray", "foot", "d_footface", "floorrib", "d_floorvent")
REAR = ("rear", "bar", "rib", "back", "slotframe", "slotcover", "scoop", "boss", "d_q_", "p_rating")
SHEET = ("caps_cover", "flange")
AT = (250, -160, 0)


def open_art(a):
    from machines import quadra800_inart as inart

    return {"in": inart.artwork(a)}


def materials(m, a):
    return m | {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/q800_inside.png"),
        "frame": pl.material("frame", "#bfc0be", 0.55, normal=0.12, grain=a),
        "supply": pl.material("supply", "#b0b6b8", 0.42, 0.5),
        "lining": pl.material("lining", "#8e918f", 0.42, 0.9),
        "alu": pl.material("alu", "#c3c7ca", 0.34, 0.8),
        "gilt": pl.material("gilt", "#c2ad78", 0.4, 0.6),
        "fan": pl.material("fan", "#222427", 0.5),
    }


def sort(objs):
    """Objects of the closed near group by the real part they belong to."""
    out = {"base": [], "rear": [], "supply": [], "board": [], "screws": []}
    for o in objs:
        n = o.name
        for part, names in (
            ("supply", SUPPLY),
            ("board", BOARD),
            ("base", BASE),
            ("screws", ("thumb",)),
            ("rear", REAR),
        ):
            if n.startswith(names):
                out[part].append(o)
                break
        else:
            print("[hq] quadra800: unsorted", n, flush=True)
            out["rear"].append(o)
    return out


def open_kit(a, arts):
    import bpy

    from machines import quadra800

    c = op.closed(quadra800.build(a, arts), "system")
    m = materials(quadra800_materials(), a)
    was = sort(c["system"])
    sheet, front, cdface = [], [], []
    for o in c["panel_cover"]:
        n = o.name
        if n.startswith("fdface"):  # the drive has a real mouth here
            bpy.data.objects.remove(o)
            continue
        (sheet if n.startswith(SHEET) else cdface if "cdface" in n else front).append(o)
    parts = []

    def add(pid, name, new, motions, note="", old=(), **kw):
        swatch(new, arts["swatch"], m["plate"])
        for o in new:  # the insides are made in the computer's own frame
            geo.move(o, AT)
        parts.append(op.Part(pid, name, [*old, *new], motions, note=note, **kw))

    mv = op.move
    x, y, _z = AT
    add(
        "base",
        "Base",
        frm.lining(m),
        [],
        "Plastic tray on four round feet, lined with sheet metal against interference.",
        was["base"],
        ao=(1024, 1024),
        mates=("chassis",),
    )
    add(
        "chassis",
        "Chassis",
        frm.chassis(m, arts),
        [],
        "One plastic frame holds the drives, the power supply and the logic board.",
        ao=(1024, 1024),
        mates=("base",),
    )
    add("panel_cover", "Cover", frm.dark_cover(m), [mv(2, (0, -13, 0), (0, 0.25)), mv(2, (0, 0, 420), (0.25, 0.8)), mv(2, (0, 300, 0), (0.8, 1))],
        "Painted sheet steel. It takes the front panel with it.", sheet, ao=(1024, 1024))  # fmt: skip
    add(
        "panel_front",
        "Front panel",
        [
            geo.box("dark", (6, 0.4, 6), (case.BX + case.BW - 14, 6.4, case.CD[0] + 6.1), m["void"], 0)
        ],  # behind the hole of the light
        [mv(10, (0, -150, 0))],
        "The slots of the two drives, the light, and the reset and interrupt buttons.",
        front,
        parent="panel_cover",
        ao=(1024, 1024),
    )
    add(
        "panel_rear",
        "Rear cover",
        [*frm.shield(m), *frm.dark_rear(m)],
        [mv(8, (0, 130, 0), (0, 0.35)), mv(8, (-560, 0, 0), (0.35, 0.75)), mv(8, (0, 0, 300), (0.75, 1))],
        "Openings for the ports and for three expansion cards.",
        was["rear"],
        ao=(1024, 1024),
    )
    add(
        "screws_cover",
        "Cover screws",
        [],
        [mv(1, (0, 9, 0))],
        "They stay in the rear cover when they are loose.",
        was["screws"],
        parent="panel_rear",
    )
    add("drive_cd", "CD-ROM drive", drv.cdrom(m, arts, []), [mv(4, (0, -250, 0), (0, 0.6)), mv(4, (-190, 0, 60), (0.6, 1))],
        "AppleCD 300i, double speed. The disc goes in inside a caddy.", cdface, ao=(512, 512))  # fmt: skip
    add(
        "drive_floppy",
        "Floppy drive",
        drv.floppy(m, arts),
        [mv(4, (0, -240, 0), (0.1, 0.65)), mv(4, (-190, 0, 20), (0.65, 1))],
        "Apple SuperDrive for 1.4 MB diskettes.",
        ao=(512, 512),
    )
    add(
        "bracket_disk",
        "Hard disk carrier",
        drv.disk_carrier(m),
        [mv(4, (0, -240, 0), (0.2, 0.7)), mv(4, (-190, 0, -40), (0.7, 1))],
        "Plastic tray that clicks into the drive bay.",
    )
    add(
        "drive_disk",
        "Hard disk",
        drv.hard_disk(m, arts),
        [mv(10, (0, 0, 32))],
        "A 3.5-inch SCSI disk.",
        parent="bracket_disk",
        ao=(512, 512),
    )
    scsi, fd = drv.cables(m, arts)
    # the floppy ribbon hangs over the lower end of the SCSI ribbon, and that one lies over the power cable: they leave in that order
    add(
        "cable_power",
        "Logic board power cable",
        unit.board_power(m, arts),
        [
            mv(5, (-4, 0, 9), (0.56, 0.62)),
            mv(5, (0, 0, 250), (0.62, 0.76)),
            mv(5, (520, 0, 0), (0.75, 0.9)),
            mv(5, (0, -110, -80), (0.89, 1)),
        ],
        "Brings five and twelve volts to the board.",
    )
    add(
        "cable_floppy",
        "Floppy cable",
        fd,
        [
            mv(5, (-6, -9, 0), (0, 0.06)),
            mv(5, (0, 0, 210), (0.06, 0.22)),
            mv(5, (540, 0, 0), (0.22, 0.4)),
            mv(5, (0, -51, -360), (0.4, 0.56)),
        ],
        "20 wires.",
    )
    add(
        "cable_scsi",
        "SCSI cable",
        scsi,
        [
            mv(5, (-4, 0, 0), (0.28, 0.34)),
            mv(5, (0, 0, 250), (0.34, 0.52)),
            mv(5, (552, 0, 0), (0.52, 0.7)),
            mv(5, (0, -60, -220), (0.7, 0.84)),
        ],
        "One flat cable of 50 wires serves the hard disk and the CD-ROM drive.",
    )
    add(
        "speaker_housing",
        "Speaker housing",
        unit.speaker_housing(m, arts),
        [
            mv(3, (0, -5.5, 0), (0, 0.1)),
            mv(3, (0, 1.5, 60), (0.1, 0.35)),
            mv(3, (-230, 0, 0), (0.35, 0.8)),
            mv(3, (0, 0, 90), (0.8, 1)),
        ],
        "It sits right under the holes in the top of the cover.",
        ao=(512, 512),
    )
    add("speaker", "Loudspeaker", unit.speaker(m, arts), [mv(10, (0, 0, 60))], parent="speaker_housing", note="A small cone in a square frame, 78 mm wide.")
    add(
        "brace",
        "Chassis support brace",
        frm.brace(m),
        [mv(6, (-60, 0, 0), (0, 0.25)), mv(6, (-60, -160, -190), (0.25, 0.5))],
        "Ties the drive cage to the power supply.",
    )
    turn = (x + (unit.PSU[0] + unit.PSU[1]) / 2 - 240, y + 285, 0)
    add("psu", "Power supply", [*unit.supply(m, arts, []), *unit.harness(m, arts)], [mv(6, (0, -11, 0), (0.25, 0.4)), mv(6, (-240, 0, 0), (0.4, 0.8)), op.hinge(6, turn, (0, 0, 1), -90, (0.8, 1))],
        "200 watts, made by Delta Electronics.", was["supply"], ao=(512, 512))  # fmt: skip
    add(
        "fan",
        "Fan with its wall",
        unit.supply_cover(m, arts),
        [mv(10, (60, 0, 0), (0, 0.4)), mv(10, (0, 0, 205), (0.4, 1))],
        "The only fan in the machine: 120 mm, twelve volts.",
        parent="psu",
        ao=(512, 512),
    )
    add(
        "screw_board",
        "Logic board screw",
        brd.guard_screw(m),
        [mv(7, (50, 0, 0), (0, 0.12)), mv(7, (110, -240, -170), (0.12, 0.3))],
        "The only screw that holds the logic board.",
    )
    add(
        "actuator",
        "Reset and interrupt actuator",
        brd.actuator(m),
        [mv(7, (0, -70, 0), (0, 0.14)), mv(7, (60, -60, 0), (0.14, 0.3))],
        "Carries a press on the front buttons to two switches on the logic board.",
    )
    board = [brd.main_board(m, arts)]
    out = [
        mv(7, (0, -6, 0), (0.12, 0.2)),
        mv(7, (16, 0, 0), (0.2, 0.32)),  # its rear corner goes past the upper clip of the chassis
        op.hinge(7, (x + 90, y + 360, 0), (0, 0, 1), 90, (0.27, 0.8)),
        mv(7, (74, -204, 40), (0.34, 1)),
    ]
    add(
        "mainboard",
        "Logic board",
        board,
        out,
        "33 MHz system with 8 MB of memory soldered in place, three NuBus slots and a processor-direct slot.",
        was["board"],
        ao=(1024, 1024),
    )
    add(
        "guard",
        "Logic board guard",
        brd.guard(m),
        [mv(9, (60, 0, 0), (0, 1)), mv(9, (0, 0, 285), (0.3, 1))],
        "Plastic frame that stiffens the board and clips it to the chassis.",
        parent="mainboard",
        ao=(512, 512),
    )
    add("heatsink", "Heat sink", [brd.heat_sink(m, arts)], [mv(9, (-105, 0, -45), (0, 0.6))], parent="mainboard", note="Black pins that spread the heat of the processor. A light wire clip holds it down.")
    add(
        "ic_cpu",
        "Motorola 68040 processor",
        [brd.processor(m, arts)],
        [mv(9, (-48, 0, 0), (0, 0.6))],
        "33 MHz, with a floating-point unit on the chip. It sits in a socket.",
        parent="mainboard",
    )
    add(
        "battery",
        "Battery",
        [brd.cell(m, arts)],
        [mv(9, (-50, 0, 0), (0, 0.6))],
        "Lithium cell for the clock and the start-up settings.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}


def quadra800_materials():
    """The closed machine's own materials, by name."""
    import bpy

    return {mat.name: mat for mat in bpy.data.materials}
