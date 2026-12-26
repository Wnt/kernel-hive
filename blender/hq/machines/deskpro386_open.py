"""The Compaq Deskpro 386s/20 taken apart. The closed model gives the cover, the drive fronts, the rear panel and what shows there;
deskpro386_boards.py and deskpro386_inside.py add the rest as it stands in listing 168783813808: system board 112684-003 revision N,
one memory module, a 3.5-inch diskette drive, no hard disk. Sources: deskpro386.sources.md, "Inside".
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import deskpro386 as machine
from machines import deskpro386_boards as boards
from machines import deskpro386_inart, place
from machines import deskpro386_inside as inside

STEPS = ["Undo the cover screws", "Slide the cover off to the front", "Take off the label plate and the disk bracket", "Unplug the cables", "Pull the drive and the blank fronts out",
         "Lift out the drive cage", "Take out the power supply", "Take out the fan and the speaker", "Lift out the system board", "Unplug the memory and the ROM"]  # fmt: skip

FANS = ("motor", "motorlabel", "blade", "fanframe", "fanedge")
PORTS = ("strip", "clip", "mdring", "mdface")
SWITCH = ("swframe", "swwell", "swbody", "swplate", "rocker", "signs")


def open_art(a):
    return deskpro386_inart.artwork(a)


def middle(o):
    """Middle of an object in the unit frame."""
    lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
    return [(p + q) / 2 - c for p, q, c in zip(lo, hi, machine.UNIT, strict=True)]


def sort(objs):
    """The closed machine's objects by the part they belong to."""
    out = {n: [] for n in ("chassis", "drive", "blanks", "psu", "fan", "board")}
    for o in objs:
        n = o.name.split(".")[0]
        x, y, z = middle(o)
        key = "chassis"
        if n == "swfoot":  # the switch sits on the supply itself, its foot was a guess of the closed model
            geo.bpy.data.objects.remove(o)
            continue
        if y < 24 and n in ("blank", "nub"):
            key = "blanks"
        elif y < 24 and n in ("fd", "door", "flap", "gap", "lamp", "button"):
            key = "drive"
        elif n in SWITCH or (y > 340 and x > 140 and 25 < z < 50 and n not in ("rear", "sign", "torx", "torxpit")):
            key = "psu"
        elif n in FANS:
            key = "fan"
        elif n in PORTS or (
            y > 340
            and z < 34
            and -72 < x < 116
            and n not in ("rear", "torx", "torxpit", "sign", "slotwall", "slotfloor", "pan", "panside")
        ):
            key = "board"
        out[key].append(o)
    return out


def slide(step, by, a=0.0, b=1.0):
    return op.move(step, by, (a, b))


def carry(step, up, to, a=0.0, b=1.0):
    """Straight up, over to its place, straight down: clear of the walls of the case."""
    (x, y, z), p, q = to, a + (b - a) * 0.35, a + (b - a) * 0.75
    return [slide(step, (0, 0, up), a, p), slide(step, (x, y, 0), p, q), slide(step, (0, 0, z), q, b)]


def unplug(to, first, up, a, b):
    """A cable of step 4: off its header, straight up, over and down to where it lies."""
    mid = a + (b - a) * 0.3
    over = [t - f for t, f in zip(to, first[:2], strict=True)]
    return [
        slide(4, first, a, mid),
        *carry(4, up - first[2], (*over, -18 - up), mid, b),
    ]  # ends 18 mm below the closed place


def lift_bracket():
    """Tipped front up and drawn forward, so that it leaves the drive leads and the fan alone."""
    at, y, z = (0, 200, 135), -22, 2.2
    return [
        op.hinge(3, at, (1, 0, 0), -7, (0.05, 0.2)),
        slide(3, (0, y, z), 0.2, 0.4),
        *carry(3, 80, (-500, -385 - y, -203 - z), 0.4, 1),
        op.hinge(3, at, (1, 0, 0), 7, (0.55, 0.75)),
    ]


def lift_board():
    """Back out of the ports, front up past the card guide, under the latch, up, level again, over and down."""
    at = (0, 250, 12)
    return [
        slide(9, (0, -11, 0), 0, 0.1),
        op.hinge(9, at, (1, 0, 0), -28, (0.14, 0.28)),
        slide(9, (0, -6, 0), 0.3, 0.4),
        slide(9, (0, -40, 0), 0.44, 0.52),
        slide(9, (0, 0, 180), 0.5, 0.62),
        op.hinge(9, at, (1, 0, 0), 28, (0.6, 0.78)),
        slide(9, (0, -359, 0), 0.62, 0.82),
        slide(9, (0, 0, -191.5), 0.82, 1),
    ]


def open_kit(a, arts):
    kit = machine.build(a, arts)
    got = op.closed(kit, "system")
    m = machine.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/dp_inside.png")
    m["sheet"] = pl.material("sheet", "#aeb3b5", 0.42, 0.3)
    old = sort(got["system"])
    x, y, z = machine.UNIT
    for o in old["psu"]:
        if o.name.startswith("swplate"):
            geo.cut(o, [geo.box("s", (60, 12, 40), (156.5 + x, 23.6 + y, -16 + z), None, 0)], m["zinc"])
    for o in got["panel_cover"]:  # the sheet cover is bare metal inside
        if o.name.split(".")[0] == "cover":
            cbm.paint(
                o,
                m["sheet"],
                lambda f: (
                    (f.normal.z < -0.5 and f.center.z > z + 100)
                    or (abs(f.normal.x) > 0.5 and f.normal.x * (f.center.x - x) < 0)
                ),
            )
    for o in old["chassis"]:  # galvanised sheet, seen from the inside
        if o.name.split(".")[0] in (
            "pan",
            "panside",
            "panlip",
            "slotcover",
            "slotside",
            "slotwall",
            "slottop",
            "slotfloor",
            "slotbar",
        ):
            cbm.paint(
                o,
                m["sheet"],
                lambda f: (
                    f.normal.z > 0.5
                    or f.normal.y < -0.5
                    and f.center.y > y + 100
                    or f.normal.y > 0.5
                    and f.center.y < y + 100
                    or f.normal.x * (f.center.x - x) < 0
                ),
            )
    pan = next(o for o in old["chassis"] if o.name.split(".")[0] == "pan")
    place([pan], [-c for c in machine.UNIT])
    inside.vent(pan, m)
    place([pan], machine.UNIT)
    parts = []

    def add(pid, name, mine, motions, note="", have=(), **kw):
        """`mine` stands in the unit frame, `have` comes from the closed model."""
        cbm.swatch(mine, arts["swatch"], m["plate"])
        place(mine, machine.UNIT)
        parts.append(op.Part(pid, name, [*have, *mine], motions, note=note, **kw))

    big, mid = {"ao": (1024, 1024)}, {"ao": (512, 512)}
    add(
        "chassis",
        "Chassis",
        inside.chassis(m, arts),
        [],
        "Black guides at the front steady long expansion cards.",
        old["chassis"],
        **big,
    )
    screws = {n: [o for o in got["panel_screws"] if (middle(o)[2] > 100) == n] for n in (False, True)}
    add("screws_cover", "Side cover screws", [], [slide(1, (0, 60, 0), 0, 0.25), slide(1, (0, 0, 130), 0.25, 0.5), slide(1, (30, -842, 0), 0.5, 0.85), slide(1, (0, 0, -182), 0.85, 1)],
        "Thumbscrews, undone without a tool.", screws[False])  # fmt: skip
    add(
        "screw_top",
        "Top cover screw",
        [],
        [
            slide(1, (0, 60, 0), 0, 0.25),
            slide(1, (0, 0, 48), 0.25, 0.5),
            slide(1, (30, -842, 0), 0.5, 0.85),
            slide(1, (0, 0, -182), 0.85, 1),
        ],
        "Holds the cover from above.",
        screws[True],
    )
    add(
        "panel_cover",
        "Cover and front",
        [],
        [slide(2, (0, -390, 0), 0, 0.5), slide(2, (-440, 0, 0), 0.5, 0.75), slide(2, (0, 425, -8), 0.75, 1)],
        "Front, sides and top come off in one piece.",
        got["panel_cover"],
        **big,
    )
    add(
        "panel_label",
        "Label plate",
        inside.label_plate(m, arts),
        carry(3, 110, (336, -215, -240)),
        "A drawing of the system board and what its six switches do.",
        **mid,
    )
    add(
        "bracket_disk",
        "Disk bracket",
        inside.disk_bracket(m, arts),
        lift_bracket(),
        "No hard disk was left in the machine we followed.",
    )
    add(
        "cable_disk",
        "Hard disk cable",
        inside.ribbon_disk(m, arts),
        unplug((-469, -455), (0, 0, 4), 215, 0.5, 1),
        "40 wires.",
    )
    add("cable_diskette", "Diskette drive cable", inside.ribbon_diskette(m, arts), unplug((-326, -386), (0, 0, 4), 170, 0, 0.55),
        "34 wires. The blue plug was free: it would fit a 5.25-inch drive.")  # fmt: skip
    add(
        "cable_flat",
        "Third flat cable",
        inside.ribbon_third(m, arts),
        unplug((-381, -420), (0, 0, 4), 240, 0, 0.65),
        "What it served is not known.",
    )
    add(
        "cable_drives",
        "Drive power leads",
        inside.leads_drive(m, arts),
        unplug((-419, -592), (0, -6, 4), 240, 0.2, 0.65),
        "The drives get their power through the system board.",
    )
    add(
        "drive_diskette",
        "Diskette drive",
        inside.drive(m, arts),
        [slide(5, (0, -190, 0), 0.4, 0.7), slide(5, (240, -190, -106), 0.7, 1)],
        "3.5-inch, 1.44 MB.",
        old["drive"],
        **mid,
    )
    add(
        "panel_blanks",
        "Blank fronts",
        inside.blanks(m, arts),
        [slide(5, (0, -60, 0), 0, 0.15), slide(5, (0, -300, 0), 0.15, 0.45), slide(5, (420, -22, -30), 0.55, 1)],
        "Room for two more drives.",
        old["blanks"],
    )
    add(
        "drive_cage",
        "Drive cage",
        inside.cage(m, arts),
        carry(6, 170, (392, 20, -198)),
        "Stands over the right half of the system board.",
        **mid,
    )
    add(
        "psu",
        "Power supply",
        inside.supply(m, arts),
        [slide(7, (0, -18, 0), 0, 0.15), *carry(7, 150, (112, 10, -170), 0.15, 1)],
        "As long as the case is deep. The power switch is in its front end.",
        old["psu"],
        **mid,
    )
    add(
        "cable_power",
        "Main power lead",
        inside.lead_main(m, arts),
        [slide(4, (0, 0, 12), 0.6, 0.8)],  # its plug comes straight up off the board
        "One plug with 15 contacts.",
        parent="psu",
    )
    add(
        "fan",
        "Fan",
        inside.fan(m, arts),
        [slide(8, (0, -8, 0), 0, 0.1), *carry(8, 130, (405, -352, -153.5), 0.1, 1)],
        "Plugs into the system board.",
        old["fan"],
    )
    add(
        "speaker",
        "Loudspeaker",
        inside.speaker(m, arts),
        [  # off the floor first, then clear of the card guide before the long way up
            slide(8, (0, 0, 12), 0.05, 0.13),
            slide(8, (0, 10, 0), 0.13, 0.19),
            slide(8, (0, 0, 128), 0.19, 0.45),
            slide(8, (-75, -440, 0), 0.45, 0.76),
            slide(8, (0, 0, -158), 0.76, 1),
        ],
        "For beeps: there was no sound card.",
    )
    add("mainboard", "System board", [boards.board(m, arts)], lift_board(),
        "The Intel 386SX processor is soldered on. The empty brown socket is for a maths coprocessor.", old["board"], **big)  # fmt: skip
    add(
        "ram_1",
        "Memory module",
        [boards.memory(m, arts)],
        [slide(10, (0, 0, 55))],
        "72 pins. Two more places are free.",
        parent="mainboard",
    )
    add(
        "ic_rom",
        "ROM",
        [boards.rom(m, arts)],
        [slide(10, (0, 0, 40))],
        "Holds the program that starts the machine.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
