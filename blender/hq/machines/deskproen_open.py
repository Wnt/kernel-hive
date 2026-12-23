"""The Deskpro EN SFF taken apart in the order of the pictures on its own power supply: hood, drives, power supply, card cage,
board. The closed model gives the case, the CD-ROM front and all that shows at the rear; deskproen_boards.py and
deskproen_units.py add the rest, set up as in the machine of video gq_pBDOTGX0. Sources: deskproen.sources.md, "Inside".
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import deskproen as machine
from machines import deskproen_boards as boards
from machines import deskproen_inart, place
from machines import deskproen_units as units

UX, UY, UZ = machine.UNIT

STEPS = ["Press the side buttons and lift the hood off", "Unplug the flat cables and swing the drives up", "Unplug the power leads and lift the drives out", "Take the drives out of their cage", "Swing the power supply up and take it away",
         "Lift out the card cage", "Take out the speaker, the serial lead and the front strip", "Slide the board forward and lift it out", "Take off the cooler, the processor and the memory"]  # fmt: skip

SUPPLY = (
    "psu",
    "psuside",
    "psufloor",
    "louvre",
    "louvregap",
    "inlet",
    "inletwell",
    "blade",
    "blades",
    "vsel",
    "vselknob",
    "d_v230",
    "d_psu",
    "d_earth",
)
CARDS = ("slotbar", "barside", "slotback", "cover", "hook", "thread", "notch", "slotroof", "column", "columnside")
CDROM = ("cdface", "tray", "cdjack", "wheel", "cdlamp", "cdeject", "cdpin")
PORTS = (
    "flange",
    "dshell",
    "dface",
    "pin",
    "standoff",
    "rj",
    "usb",
    "usbback",
    "tongue",
    "usbpins",
    "mdring",
    "mdface",
    "ajack",
    "ahole",
    "finger",
    "contact",
)


def open_art(a):
    return deskproen_inart.artwork(a)


def middle(o):
    """Middle and size of an object, in the unit frame."""
    lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
    return [(p + q) / 2 - c for p, q, c in zip(lo, hi, machine.UNIT, strict=True)], [
        q - p for p, q in zip(lo, hi, strict=True)
    ]


def sort(objs):
    """The closed machine's objects by the part they belong to."""
    out = {n: [] for n in ("chassis", "cd", "psu", "cards", "board", "serial")}
    for o in objs:
        n = o.name.split(".")[0]
        (x, y, z), size = middle(o)
        if n == "rail":  # stand-ins for the walls, which are built here
            geo.bpy.data.objects.remove(o)
            continue
        if y < 30 and z > 40:
            key = "cd"
        elif n in CARDS:
            key = "cards"
        elif n in SUPPLY or (y > 365 and z > 40 and x > -12):
            key = "psu"
        elif (
            y > 340
            and z < 26
            and max(size) < 60
            and n
            not in (
                "iotab",
                "latch",
                "latchtab",
                "screw",
                "d_cross",
                "clip",
                "clipside",
                "cliprivet",
                "lever",
                "cliptab",
                "iowall",
                "foot",
                "iopanel",
            )
        ):
            key = "serial" if x > 78 else "board"
        else:
            key = "chassis"
        out[key].append(o)
    return out


def bare_inside(m, got, old):
    """The paint is outside only: the inner faces of the hood and of the pan are plain zinc."""
    tests = {
        "lid": lambda f: (
            (f.normal.z < -0.9 and f.center.z > 80) or (abs(f.normal.x) > 0.5 and f.normal.x * f.center.x < 0)
        ),
        "pan": lambda f: (
            (f.normal.z > 0.9 and f.center.z < 10) or (abs(f.normal.x) > 0.5 and f.normal.x * f.center.x < 0)
        ),
    }
    for o in got["panel_lid"] + old["chassis"]:
        test = tests.get(o.name.split(".")[0])
        if test:
            cbm.paint(o, m["bare"], test)


def go(step, by, a=0.0, b=1.0):
    return op.move(step, by, (a, b))


def turn(step, at, axis, deg, a=0.0, b=1.0):
    return op.hinge(step, (at[0] + UX, at[1] + UY, at[2] + UZ), axis, deg, (a, b))


def loose(wires, r, a, b):
    """Bundle that the player draws: its ends follow the two parts."""
    ends = [op.end(n, (x + UX, y + UY, z + UZ), way, row) for n, (x, y, z), way, row in (a, b)]
    return {"wires": wires, "r": r, "a": ends[0], "b": ends[1]}


SWING = (153, 0, 14)  # lower right edge of the power supply
ACROSS, ALONG = (1, 0, 0), (0, 1, 0)
MAIN_WIRES = [
    "#e07a34",
    "#e07a34",
    "#1c1c1e",
    "#ce2222",
    "#1c1c1e",
    "#ce2222",
    "#1c1c1e",
    "#8f8f92",
    "#6d4a88",
    "#e0be28",
    "#2f8f62",
    "#2a62b4",
    "#1c1c1e",
    "#dedcd6",
]
DRIVE_WIRES = ["#e07a34", "#1c1c1e", "#1c1c1e", "#ce2222", "#e07a34", "#1c1c1e", "#ce2222"]


def open_kit(a, arts):
    got = op.closed(machine.build(a, arts), "system")
    m = machine.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/dp_inside.png")
    m["bare"] = pl.material("bare", "#969d9f", 0.42, 0.35, normal=0.12, grain=a)
    m["grey"] = pl.material("grey", "#9badb3", 0.6, normal=0.3, grain=a)
    old = sort(got["system"])
    bare_inside(m, got, old)
    parts = []

    def add(pid, name, mine, motions, note="", have=(), **kw):
        """`mine` stands in the unit frame, `have` comes from the closed model."""
        cbm.swatch(mine, arts["swatch"], m["plate"])
        place(mine, machine.UNIT)
        parts.append(op.Part(pid, name, [*have, *mine], motions, note=note, **kw))

    big, mid = {"ao": (1024, 1024)}, {"ao": (512, 512)}
    hood = [
        go(1, (0, -28, 0), 0, 0.2),
        go(1, (0, 0, 150), 0.2, 0.5),
        go(1, (0, 370, 0), 0.5, 0.8),
        turn(1, (0, 185, 50), ACROSS, -90, 0.75, 1),
    ]
    add(
        "chassis",
        "Chassis",
        units.chassis(m, arts),
        [],
        "Bare sheet steel. The windows in the front wall let the air in.",
        old["chassis"],
        **big,
    )
    add(
        "panel_lid",
        "Hood",
        units.hood(m, arts),
        hood,
        "Its label shows the board and explains the lamp signals.",
        got["panel_lid"],
        **big,
    )
    add(
        "panel_front",
        "Front",
        [],
        [],
        "Stays on the hood when that comes off.",
        got["panel_front"],
        parent="panel_lid",
        **mid,
    )

    # drives: the cage turns on its front edge with everything in it, then travels to the left and lies down again
    lift = [
        go(3, (0, 0, 130), 0.35, 0.6),
        go(3, (-335, 0, 0), 0.5, 0.85),
        turn(3, units.HINGE, ACROSS, -90, 0.7, 1),
        go(3, (0, 0, -130), 0.82, 1),
    ]
    up = turn(2, units.HINGE, ACROSS, 90, 0.2, 1)
    add(
        "drive_cage",
        "Drive cage",
        units.cage(m, arts),
        [up, *lift],
        "Turns on its front edge to clear the board.",
        **mid,
    )
    add(
        "drive_disk",
        "Hard disk",
        units.disk(m, arts),
        [go(4, (0, 0, 75), 0.5, 0.9)],
        "Seagate Barracuda ATA III, 20 GB.",
        parent="drive_cage",
        **mid,
    )
    add(
        "drive_cdrom",
        "CD-ROM drive",
        units.cdrom(m, arts),
        [go(4, (0, 0, 75), 0.6, 1)],
        "Reads CDs. It is of the standard 5.25-inch size.",
        old["cd"],
        parent="drive_cage",
        **mid,
    )
    add(
        "drive_diskette",
        "Diskette drive",
        units.diskette(m, arts),
        [go(4, (0, -185, 0), 0.4, 1)],
        "3.5-inch, 1.44 MB.",
        parent="drive_cage",
        **mid,
    )
    out, back = go(2, (11, 0, 0), 0, 0.2), go(2, (-11, 0, 0), 0.6, 0.8)
    add(
        "cable_disk",
        "Hard disk cable",
        units.disk_cable(m, arts),
        [out, back, go(4, (0, 230, 0), 0, 0.6), go(4, (-75, 0, 0), 0.6, 1)],
        "80 fine wires. The green tab is for pulling the plug.",
        parent="drive_cage",
    )
    add(
        "cable_cdrom",
        "CD-ROM cable",
        units.cd_cable(m, arts),
        [out, back, go(4, (0, 230, 0), 0, 0.6), go(4, (45, 0, 0), 0.6, 1)],
        "Runs to the second channel on the board.",
        parent="drive_cage",
    )
    add(
        "cable_diskette",
        "Diskette drive cable",
        units.diskette_cable(m, arts),
        [
            go(2, (0, -1.5, 0), 0, 0.2),
            go(2, (0, 1.5, 0), 0.6, 0.8),
            go(4, (0, 230, 0), 0, 0.6),
            go(4, (0, 0, 85), 0.6, 0.75),
            go(4, (0, 190, 0), 0.7, 0.9),
            go(4, (0, 0, -85), 0.88, 1),
        ],
        "34 wires.",
        parent="drive_cage",
    )
    add("cable_power", "Drive power leads", units.drive_leads(m, arts), [up, go(3, (0, 0, 24), 0, 0.12), go(3, (0, 60, 40), 0.12, 0.35), turn(3, units.HINGE, ACROSS, -90, 0.35, 0.8), go(3, (150, -95, 70), 0.35, 0.8), go(5, (205, 45, -20), 0.65, 1)],
        "One plug each for the hard disk and the CD-ROM drive.")  # fmt: skip
    add(
        "cable_main",
        "Main power lead",
        units.main_plug(m, arts),
        [
            go(3, (16, 0, 0), 0, 0.1),
            go(3, (0, -34, 0), 0.1, 0.3),
            go(3, (10, 0, 80), 0.3, 0.6),
            go(5, (200, -20, 0), 0.3, 0.8),
            go(5, (0, 0, -70), 0.8, 1),
        ],
        "Feeds the board through 14 contacts.",
    )

    away = [
        go(5, (-1.5, 0, 0), 0, 0.1),
        turn(5, SWING, ALONG, 90, 0.1, 0.45),
        go(5, (1.5, 0, 0), 0.45, 0.6),
        go(5, (60, 0, 0), 0.4, 0.6),
        turn(5, SWING, ALONG, -90, 0.6, 1),
        go(5, (145, 0, 0), 0.6, 1),
    ]
    add(
        "psu",
        "Power supply",
        units.supply(m, arts),
        away,
        "The label on top shows how the machine opens.",
        old["psu"],
        **mid,
    )
    add(
        "fan",
        "Fan",
        units.fan(m, arts),
        [go(5, (-20, -44, 0), 0.9, 1)],
        "Draws the warm air from the processor into the power supply.",
        parent="psu",
    )

    add(
        "riser_frame",
        "Card cage",
        units.frame(m, arts),
        [
            go(6, (0, 0, 130), 0, 0.4),
            go(6, (0, -225, 0), 0.35, 0.65),
            go(6, (355, 0, 0), 0.55, 0.85),
            go(6, (0, 0, -130), 0.8, 1),
        ],
        "Holds up to three PCI cards. None is fitted here.",
        old["cards"],
        **mid,
    )
    add(
        "board_riser",
        "Riser board",
        [boards.riser(m, arts)],
        [go(6, (70, 0, 0), 0.8, 1)],
        "Turns the cards on their side, so that the case can be low.",
        parent="riser_frame",
    )

    add(
        "speaker",
        "Speaker",
        units.loudspeaker(m, arts),
        [go(7, (0, 0, 110), 0, 0.4), go(7, (215, -60, 0), 0.3, 0.8), go(7, (0, 0, -110), 0.7, 1)],
        "Its box gives the small cone more bass.",
    )
    add(
        "cable_serial",
        "Serial port lead",
        units.serial_lead(m, arts),
        [
            go(7, (0, -12, 0), 0, 0.15),
            go(7, (0, 0, 120), 0.15, 0.45),
            go(7, (200, -480, 0), 0.4, 0.9),
            go(7, (0, 0, -120), 0.8, 1),
        ],
        "Serial port A is not on the board but on this lead.",
        old["serial"],
    )
    lock = (119, 318.6, 9)
    add(
        "cable_lock",
        "Hood lock lead",
        units.lock_lead(m, arts),
        [  # off the board, then round to the side on the end that stays at the lock
            go(7, (0, 0, 12), 0.5, 0.6),
            go(7, (5, 0, 0), 0.6, 0.66),
            turn(7, lock, (0, 0, 1), 90, 0.66, 0.92),
            go(7, (-5, 0, -12), 0.92, 1),
        ],
        "The lock under the power supply keeps the hood shut.",
    )
    add(
        "panel_strip",
        "Front strip",
        [],
        [go(7, (0, -275, 0), 0, 0.55), go(7, (-335, 0, 0), 0.5, 1)],
        "Power button, two lamps, and sockets for headphones and a microphone.",
        got["panel_strip"],
        **mid,
    )

    add("mainboard", "Main board", [boards.mainboard(m, arts)], [go(8, (0, -7.6, 0), 0, 0.15), go(8, (0, 0, 130), 0.15, 0.5), go(8, (0, -361, 0), 0.4, 0.85), go(8, (0, 0, -125), 0.8, 1)],
        "Compaq called it the processor board. The place for a separate graphics chip is empty.", old["board"], **big)  # fmt: skip
    on = {"parent": "mainboard"}
    add(
        "cooler",
        "Processor cooler",
        [boards.cooler(m, arts)],
        [go(9, (0, 0, 95), 0, 0.7)],
        "Aluminium fins under a 60 mm fan.",
        ao=(256, 256),
        **on,
    )
    add("ic_cpu", "Pentium III processor", [boards.processor(m, arts)], [go(9, (0, 0, 42), 0.2, 0.8)], "Sits in a socket under the fins and the fan.", **on)
    for i in (1, 0):
        add(
            f"ram_{2 - i}",
            f"Memory module {2 - i}",
            [boards.memory(m, arts, i + 1)],
            [go(9, (0, 0, 30 + 34 * (1 - i)), 0.3, 1)],
            "168 contacts. The third socket is empty.",
            **on,
        )
    add("battery", "Battery", [boards.battery(m, arts)], [go(9, (0, -2, 0), 0.4, 0.55), go(9, (0, 0, 30), 0.55, 0.85), go(9, (0, 2, 0), 0.85, 1)], "Keeps the clock running.", **on)

    x, y, _ = boards.spot(*units.MAIN_PLUG)
    cables = [
        loose(
            MAIN_WIRES,
            0.85,
            ("psu", (110, 226, 34), (0, -1, -0.2), (1.8, 0, 0)),
            ("cable_main", (x + 7.8, y, 11.4), (1, 0, 0), (0, 1.9, 0)),
        ),
        loose(
            DRIVE_WIRES,
            0.95,
            ("psu", (74, 226, 72), (-0.8, -0.35, 0), (0.6, 0, 1.2)),
            ("cable_power", (units.P4[0] + 4, units.P4[1] + 11, units.P4[2] + 3), (0.95, 0.1, 0.3), (1.0, 0, 1.2)),
        ),
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "cables": cables}
