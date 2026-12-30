"""Power Macintosh 9500/132 taken apart. The closed model gives the case, the ports and the front; this file adds what is inside: chassis,
AppleCD 600i, diskette drive, 2 GB disk, power supply, loudspeaker, case fan, 604 processor card, video card, logic board with twelve memory
modules, its carrier and the cables. Order of the steps: Apple Service Source, "Take Apart"; the fan comes off before the cards, as its own
prerequisites say. Sources, sizes, estimates: sources.md, "Inside"."""

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines.pm9500 import case
from machines.pm9500 import layout as lay
from machines.pm9500 import open_board as brd
from machines.pm9500 import open_cards as cards
from machines.pm9500 import open_drives as drv
from machines.pm9500 import open_frame as frm
from machines.pm9500 import open_units as unit
from machines.pm9500 import rear

STEPS = ["Loosen the six thumbscrews", "Slide the housing forward and lift it off", "Slide out the CD-ROM drive, the floppy drive and the hard disk", "Take out the brace and the power supply",
         "Lift off the speaker housing", "Pull off the rear panel", "Swing the fan down and take it off", "Pull out the processor card and the video card", "Unplug the cables and lift them out",
         "Undo the screw and swing the logic board out", "Take the logic board apart", "Open the power supply, the front and the drives"]  # fmt: skip
AT = (-345, -194, 0)

SUPPLY = ("iecbody", "iecnose", "iecslot", "iecwell", "iecfloor", "blade")
BASE = ("tray", "foot", "d_footface", "floorrib", "d_floorvent")
REAR = ("rear", "bar", "rib", "lockblock", "blankp", "boss", "d_q_", "d_adbmark", "d_lockmark", "p_rating", "bracket")
SHEET = ("coverside", "caps_cover", "flange", "liner")


def open_art(a):
    from machines.pm9500 import inart

    return {"in": inart.artwork(a)}


def materials(m, a):
    return m | {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/pm9500_inside.png"),
        "frame": pl.material("frame", "#c9c7bf", 0.55, normal=0.12, grain=a),
        "supply": pl.material("supply", "#b4bcc4", 0.42, 0.5),
        "lining": pl.material("lining", "#9b9e9d", 0.4, 0.9),
        "cdsteel": pl.material("cdsteel", "#98a4ab", 0.45, 0.4),
        "alu": pl.material("alu", "#c3c7ca", 0.34, 0.8),
        "gilt": pl.material("gilt", "#b8a878", 0.4, 0.6),
        "fan": pl.material("fan", "#2c2e33", 0.5),
    }


def middle(o):
    """Middle of an object of the closed model in the computer's own frame."""
    vs = [o.matrix_basis @ v.co for v in o.data.vertices]
    return [(min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 - AT[i] for i in range(3)]


def sort(objs):
    """Objects of the closed near group by the real part they belong to."""
    out = {"base": [], "rear": [], "supply": [], "board": [], "screws": [], "video": []}
    (cx, cz), video = rear.at(*rear.CARD), rear.at(*rear.PORTS["video"])
    for o in objs:
        n = o.name
        x, y, z = middle(o)
        if abs(z - cz) < 9 and y > 376 and (n.startswith("bracket") or (abs(x - cx) < 24 and not n.startswith(REAR))):
            out["video"].append(o)
        elif n.startswith(SUPPLY):
            out["supply"].append(o)
        elif n.startswith(BASE):
            out["base"].append(o)
        elif n.startswith("thumb"):
            out["screws"].append(o)
        elif n.startswith(REAR) or abs(z - video[1]) < 6:
            out["rear"].append(o)
        elif x > 45 and z > 160:
            out["board"].append(o)
        else:
            print("[hq] pm9500: unsorted", n, round(x), round(y), round(z), flush=True)
            out["rear"].append(o)
    return out


def leads():
    """Loose wires, which the player draws between their two ends wherever these are."""
    x, y, z = AT

    def end(node, p, out, spread):
        return op.end(node, (x + p[0], y + p[1], z + p[2]), out, spread)

    red, black, orange, purple, yellow = "#b3322e", "#1c1c1e", "#d6702c", "#7a4ea0", "#d8c03c"
    main = [red, black, orange, black, red, black, yellow, black, red, black, black, red, black, orange]
    top = (unit.EXIT[0], unit.EXIT[1], unit.EXIT[2] + 0.5)
    fan = unit.fan_end()
    fy, fz = lay.at(*lay.FAN)
    return [
        {"wires": main, "r": 1.15, "reach": [46, 26], "a": end("psu", top, (0.05, 0, 1), (0.75, 0, 0)), "b": end("plug_main", unit.plug_ends(lay.POWER22), (0, -0.1, 1), (0, 3.3, 0))},
        {"wires": [purple, black, purple, black, purple, black, orange, black], "r": 1.15, "reach": [56, 26], "a": end("psu", top, (0.1, -0.05, 1), (0.9, 0, 0)), "b": end("plug_cpu", unit.plug_ends(lay.POWER10), (-0.05, 0.1, 1), (0, 2.4, 0))},
        {"wires": [red, black], "r": 0.8, "reach": [30, 30], "a": end("fan_case", fan, (1, -0.6, -0.1), (0, 1.8, 0)), "b": end("plug_fan", (lay.X - 5.2, fy - 17, fz), (-0.3, -1, 0), (0, 0, 2.4))},
    ]  # fmt: skip


def open_kit(a, arts):
    import bpy

    from machines.pm9500 import model as pm9500

    c = op.closed(pm9500.build(a, arts), "system")
    m = materials({mat.name: mat for mat in bpy.data.materials}, a)
    was = sort(c["system"])
    sheet, front, tray = [], [], []
    for o in c["panel_cover"]:
        n = o.name
        if n.startswith("fdface"):  # the drive has a real mouth here
            bpy.data.objects.remove(o)
            continue
        (sheet if n.startswith(SHEET) else tray if n.startswith(("traylip", "cdtray")) else front).append(o)
    parts, mv = [], op.move
    x, y, _z = AT

    def add(pid, name, new, motions, note, old=(), **kw):
        swatch(new, arts["swatch"], m["plate"])
        for o in new:  # the insides are made in the computer's own frame
            geo.move(o, AT)
        parts.append(op.Part(pid, name, [*old, *new], motions, note=note, **kw))

    big, mid, small = (1024, 1024), (768, 768), (512, 512)
    add(
        "base",
        "Base",
        frm.base(m),
        [],
        "Plastic tray on four round feet, lined with sheet metal against interference.",
        was["base"],
        ao=mid,
        mates=("chassis",),
    )
    add(
        "chassis",
        "Chassis",
        frm.chassis(m, arts),
        [],
        "One plastic frame holds the drives, the power supply and the logic board.",
        ao=big,
        mates=("base",),
    )
    add(
        "panel_cover",
        "Housing",
        frm.dark_cover(m),
        [mv(2, (0, -13, 0), (0, 0.25)), mv(2, (0, 0, 490), (0.25, 0.8)), mv(2, (0, 374, 0), (0.8, 1))],
        "Painted sheet steel. It takes the front panel with it.",
        sheet,
        ao=big,
    )
    lamp = [
        geo.box("dark", (6, 0.4, 6), (case.LED[0], 13.4, case.LED[1] - 3), m["void"], 0),
        geo.box("dark", (12, 0.4, 12), (case.BUTTON[0], 13.8, case.BUTTON[1] - 6), m["void"], 0),
    ]
    add(
        "panel_front",
        "Front panel",
        lamp,
        [mv(12, (0, -150, 0))],
        "Bezels for the CD-ROM drive, the floppy drive and one spare bay, with the light and the power button.",
        front,
        parent="panel_cover",
        ao=big,
    )
    add(
        "panel_rear",
        "Rear panel",
        frm.shield(m),
        [mv(6, (0, 130, 0), (0, 0.35)), mv(6, (670, 0, 0), (0.35, 1))],
        "Openings for the ports and for six PCI cards.",
        was["rear"],
        ao=mid,
    )
    add(
        "screws_cover",
        "Thumbscrews",
        [],
        [mv(1, (0, 9, 0))],
        "They stay in the rear panel when they are loose.",
        was["screws"],
        parent="panel_rear",
    )
    add(
        "drive_cd",
        "CD-ROM drive",
        drv.cdrom(m, arts, []),
        [mv(3, (0, -260, 0), (0, 0.45)), mv(3, (-200, 0, 90), (0.45, 0.8))],
        "AppleCD 600i, quadruple speed.",
        tray,
        ao=small,
    )
    add(
        "drive_floppy",
        "Floppy drive",
        drv.floppy(m, arts),
        [mv(3, (0, -240, 0), (0.15, 0.6)), mv(3, (-200, 0, 30), (0.6, 0.9))],
        "Apple SuperDrive for 1.4 MB diskettes.",
        ao=small,
    )
    add(
        "bracket_disk",
        "Hard disk carrier",
        drv.disk_carrier(m),
        [mv(3, (0, -240, 0), (0.25, 0.7)), mv(3, (-200, 0, 0), (0.7, 1))],
        "Plastic tray that clicks into the lowest drive bay.",
    )
    add(
        "drive_disk",
        "Hard disk",
        drv.hard_disk(m, arts),
        [mv(12, (0, 0, 40))],
        "A 3.5-inch SCSI disk of 2 GB.",
        parent="bracket_disk",
        ao=small,
    )
    add(
        "brace",
        "Chassis support brace",
        frm.brace(m),
        [mv(4, (-60, 0, 0), (0, 0.2)), mv(4, (-190, -160, -250), (0.2, 0.45))],
        "Ties the drive cage to the power supply.",
    )
    out = (0.42, 0.85)
    turn = (x + (unit.PSU[0] + unit.PSU[1]) / 2 - 175, y + 285, 0)
    swing = [mv(4, (0, -11, 0), (0.3, 0.42)), mv(4, (-175, 0, 0), out), op.hinge(4, turn, (0, 0, 1), -90, (0.85, 1))]
    add(
        "psu",
        "Power supply",
        [*unit.supply(m, arts), *unit.harness(m, arts)],
        swing,
        "Feeds the logic board, the processor card and the drives. A latch holds it on its shelf.",
        was["supply"],
        ao=small,
    )
    add(
        "fan_psu",
        "Fan with its wall",
        unit.supply_cover(m, arts),
        [mv(12, (60, 0, 0), (0, 0.4)), mv(12, (0, 0, 205), (0.4, 1))],
        "It draws air through the power supply.",
        parent="psu",
        ao=small,
    )
    lift = [mv(4, (0, 0, 60), (0.05, 0.28)), mv(4, (-175, -11, 0), out)]
    add(
        "plug_main",
        "Power plug of the logic board",
        unit.plug(m, arts, lay.POWER22, 11, "plugmain"),
        [*lift, mv(4, (-92, 38, -56), (0.86, 1))],
        "22 contacts: 5 volts, plus 12 and minus 12 volts.",
    )
    add(
        "plug_cpu",
        "Power plug of the processor card",
        unit.plug(m, arts, lay.POWER10, 5, "plugcpu"),
        [*lift, mv(4, (-92, 95, -56), (0.86, 1))],
        "Ten contacts: 3.3 volts for the processor card.",
    )
    add("speaker_housing", "Speaker housing", unit.speaker_housing(m, arts), [mv(5, (0, -2.4, 4), (0, 0.1)), mv(5, (0, 0, 70), (0.1, 0.35)), mv(5, (-250, 0, 0), (0.35, 0.8)), mv(5, (0, 0, 90), (0.8, 1))],
        "It sits right under the holes in the top of the housing.", ao=small)  # fmt: skip
    add(
        "speaker",
        "Loudspeaker",
        unit.speaker(m, arts),
        [mv(12, (0, 0, 60))],
        "A small cone in a square frame.",
        parent="speaker_housing",
    )
    tip = (x - 62, y, 18.6)
    add("fan_case", "Case fan", unit.case_fan(m, arts), [op.hinge(7, tip, (0, 1, 0), -32, (0.15, 0.4)), mv(7, (0, 0, 5), (0.15, 0.3)), mv(7, (-124, 0, 0), (0.4, 0.6)), mv(7, (0, 0, -5), (0.6, 0.66)), mv(7, (0, -360, 0), (0.6, 1))],
        "Blows on the processor card and the PCI cards. Its feet turn on two stays of the base.", ao=small)  # fmt: skip
    add(
        "plug_fan",
        "Plug of the case fan",
        unit.fan_plug(m, arts),
        [
            mv(7, (-14, 0, 0), (0, 0.1)),
            mv(7, (-60, -40, 0), (0.1, 0.45)),
            mv(7, (-114, 0, 0), (0.45, 0.6)),
            mv(7, (0, -330, 0), (0.6, 1)),
        ],
        "Two contacts near the lower edge of the logic board.",
    )
    add(
        "card_cpu",
        "Processor card",
        cards.processor(m, arts),
        [
            mv(8, (-240, 0, 0), (0, 0.45)),
            mv(8, (0, -216, 0), (0.45, 0.6)),
            mv(8, (0, 0, 340), (0.6, 0.74)),
            mv(8, (240, 0, 0), (0.74, 0.88)),
        ],
        "PowerPC 604 at 132 MHz under an aluminium heat sink. A faster card could take its place.",
        ao=small,
    )
    add(
        "card_video",
        "Video card",
        cards.video(m, arts),
        [
            mv(8, (-14, 0, 0), (0.1, 0.18)),
            mv(8, (0, -34, 0), (0.18, 0.28)),
            mv(8, (-226, 0, 0), (0.28, 0.68)),
            mv(8, (0, -196, 0), (0.68, 0.76)),
            mv(8, (0, 0, 480), (0.78, 0.92)),
            mv(8, (240, 0, 0), (0.92, 1)),
        ],
        "Apple's accelerated graphics card, made by ATI, with 2 MB of video memory.",
        was["video"],
        ao=small,
    )
    scsi, fd, audio = drv.cables(m, arts)
    add(
        "cable_audio",
        "Sound cable",
        audio,
        [mv(9, (0, 0, 100), (0, 0.15)), mv(9, (450, 0, 0), (0.15, 0.45))],
        "Brings the sound of the CD-ROM drive to the logic board.",
    )
    add(
        "cable_floppy",
        "Floppy cable",
        fd,
        [mv(9, (0, 0, 200), (0.15, 0.4)), mv(9, (380, 0, 0), (0.4, 0.62)), mv(9, (0, -44, 0), (0.62, 0.7))],
        "20 wires.",
    )
    add(
        "cable_scsi",
        "SCSI cable",
        scsi,
        [mv(9, (0, -14, 260), (0.35, 0.7)), mv(9, (657, 0, 0), (0.7, 1))],
        "One flat cable of 50 wires serves the hard disk and the CD-ROM drive; two plugs are free.",
    )
    add(
        "screw_board",
        "Logic board screw",
        frm.guard_screw(m),
        [mv(10, (50, 0, 0), (0, 0.1)), mv(10, (110, -260, -240), (0.1, 0.3))],
        "The only screw that holds the logic board.",
    )
    add(
        "actuator",
        "Power actuator",
        frm.actuator(m),
        [mv(10, (0, -80, 0), (0, 0.14)), mv(10, (60, -70, 0), (0.14, 0.3))],
        "Carries a press on the power button to a switch on the logic board.",
    )
    board = [
        mv(10, (0, -5, 0), (0.12, 0.2)),
        mv(10, (30, 0, 0), (0.2, 0.34)),
        op.hinge(10, (x + 90, y + 377, 0), (0, 0, 1), 90, (0.32, 0.8)),
        mv(10, (60, -190, 30), (0.4, 1)),
    ]
    add(
        "mainboard",
        "Logic board",
        [brd.main_board(m, arts)],
        board,
        "Six PCI slots, a slot for the processor card, twelve memory slots and 512 KB of cache. There is no video on it.",
        was["board"],
        ao=(1024, 1024),
    )
    add(
        "guard",
        "Logic board carrier",
        frm.guard(m),
        [mv(11, (60, 0, 0), (0, 0.4)), mv(11, (0, 0, 345), (0.4, 1))],
        "Plastic frame that stiffens the board and clips it to the chassis.",
        parent="mainboard",
        ao=small,
    )
    for pid, name, rows, by, note in (("ram_b", "Memory modules B6 to A5", lay.DIMMS[:8], -62, "Eight modules of 168 contacts. All twelve slots together take up to 1536 MB."), ("ram_a", "Memory modules A4 to A1", lay.DIMMS[8:], -62, "Two alike, one in each bank, work together and are read faster.")):  # fmt: skip
        add(
            pid, name, brd.dimms(m, arts, rows, pid), [mv(11, (by, 0, 0), (0, 0.6))], note, parent="mainboard", ao=small
        )
    add(
        "battery",
        "Battery",
        brd.cell(m, arts),
        [mv(11, (-50, 0, 0), (0, 0.6))],
        "Lithium cell for the clock and the start-up settings.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "cables": leads()}
