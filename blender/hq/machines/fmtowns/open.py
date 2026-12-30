"""Fujitsu FM TOWNS Model 2F taken apart. The closed model gives the case, the front and the rear connectors; this file adds the inside:
steel frame, plastic cage, main and second board, midplane, riser card, power supply, fan, two diskette drives, CD unit, front board,
loudspeaker and battery. Order of the steps: a 2F and a 20F being taken apart. Sources, estimates: sources.md, "Inside".
"""

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines.fmtowns import open_boards as brd
from machines.fmtowns import open_frame as frm
from machines.fmtowns import open_units as unit

STEPS = ["Push the two latches down and take off the side cover", "Lift out the small hatch and undo the screw", "Pull off the upper front and lift off the top cover", "Slide out the two diskette drives",
         "Pull off the front with the CD drive, take out the loudspeaker and the battery", "Take off the rear cover and the other side cover", "Undo the strip that holds the slot card and pull out the fan",
         "Pull the main boards, the slot card and the power supply out at the rear", "Take off the steel frame", "Take the units apart"]  # fmt: skip
AT = (189.0, -70.0, 2.8)
FAKE = (
    "slotback",
    "fan",
    "jackback",
    "mainsback",
    "bulkhead",
    "sideframe",
    "shelf",
    "wellring",
    "hatchfloor",
    "wellback",
)
MAINS = ("outlet", "grommet", "cordplate", "cord", "blade")
REAR = ("rear", "slotplate", "springstrip", "notch", "tab", "rim")
CD = ("well", "wellfloor", "spindle", "sled", "laser", "spring")
DRIVE = ("bezel", "slit", "lip", "ledge", "eject0", "eject1", "ejectgap", "led0", "led1", "dflap0", "dflap1")
BASE = ("bottom", "foot", "vent", "disc", "window")


def open_art(a):
    from machines.fmtowns import inart

    return {"in": inart.artwork(a)}


def materials(a):
    import bpy

    m = {mat.name: mat for mat in bpy.data.materials}
    return m | {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/fmt_inside.png"),
        "frame": pl.material("frame", "#a3aab0", 0.5, 0.2),
        "supply": pl.material("supply", "#9aa3a8", 0.42, 0.5),
        "sheet": pl.material("sheet", "#aeb2b2", 0.38, 0.7),
        "alu": pl.material("alu", "#a9adb0", 0.42, 0.7),
        "cage": pl.material("cage", "#4d5058", 0.58, normal=0.12, grain=a),
        "fan": pl.material("fan", "#1f2022", 0.5),
        "ivory": pl.material("ivory", "#eadfb4", 0.5),
        "blackpl": pl.material("blackpl", "#1c1c1f", 0.5),
    }


def mid(o):
    """Middle of an object in the tower's own frame."""
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    return [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 - AT[i] for i in range(3)]


def sort(objs):
    """Objects of the closed near group by the real part they belong to."""
    import bpy

    out = {n: [] for n in ("base", "rear", "mains", "board", "cd", "drive0", "drive1")}
    for o in objs:
        n = o.name.split(".")[0]
        x, y, z = mid(o)
        if n.startswith(FAKE):
            bpy.data.objects.remove(o)
        elif n in DRIVE and y < 40:
            out["drive0" if z > 268 else "drive1"].append(o)
        elif n in CD:
            out["cd"].append(o)
        elif n in BASE and y < 380:
            out["base"].append(o)
        elif n.startswith(MAINS) or (n == "screw" and z < 40 and x > 15):
            out["mains"].append(o)
        elif n.startswith(REAR) or n.startswith("d_") or (n in ("screw", "cross") and x > -12):
            out["rear"].append(o)
        elif y > 300:
            out["board"].append(o)
        else:
            print("[hq] fmtowns: unsorted", n, round(x), round(y), round(z), flush=True)
            out["base"].append(o)
    return out


def open_kit(a, arts):
    from machines.fmtowns import model as fmtowns

    c = op.closed(fmtowns.build(a, arts), "system")
    m = materials(a)
    was = sort(c["system"])
    for pid in ("panel_top", "panel_front_lower"):  # what only hid the empty case
        for o in [o for o in c[pid] if o.name.startswith(FAKE)]:
            import bpy

            c[pid].remove(o)
            bpy.data.objects.remove(o)
    grip = ("handle", "rivet", "d_e_PUSH", "d_e_chev")  # the handle sits on the inner cage, not on the cover
    was["grip"] = [o for o in c["panel_top"] if o.name.startswith(grip)]
    c["panel_top"] = [o for o in c["panel_top"] if o not in was["grip"]]
    parts, mv = [], op.move
    shades = {n: arts["swatch"][n] for n in arts["swatch"]}

    def add(pid, name, new, motions, note="", old=(), **kw):
        swatch(new, shades, m["plate"])
        for o in new:  # the insides are made in the tower's own frame
            geo.move(o, AT)
        parts.append(op.Part(pid, name, [*old, *new], motions, note=note, **kw))

    def turn(step, x, y, deg, span):
        return op.hinge(step, (AT[0] + x, AT[1] + y, 0), (0, 0, 1), deg, span)

    big, half = (1024, 1024), (512, 512)
    add(
        "base",
        "Bottom and inner cage",
        frm.cage(m, arts),
        [],
        "The handle belongs to it and reaches through the top cover.",
        [*was["base"], *was["grip"]],
        ao=big,
    )
    add("panel_side_left", "Left side cover", [], [mv(1, (-230, 0, 0), (0, 0.4)), mv(1, (-120, 160, 0), (0.4, 1)), turn(1, -72, 203, 90, (0.5, 1)), mv(8, (-78, -163, 400), (0, 0.25))],
        "Two sliding latches hold it; no tool is needed.", c["panel_side_left"], ao=big)  # fmt: skip
    k = unit.kit(arts)
    k.at(0, 40.5, 311).tube([(2.0, -11), (2.0, 0), (3.6, 0), (3.6, 1.6), (2.4, 2.4)], "pin", "z", 14)
    k.box(4.2, 0.9, 0.05, "black", z=2.42)
    add(
        "panel_screw_cover",
        "Hatch and screw",
        [k.make("bits_screw", m["inside"])],
        [mv(2, (0, 0, 40), (0, 0.3)), mv(2, (-90, -288, 0), (0.3, 0.6)), mv(2, (0, 0, -342.5), (0.6, 1))],
        "It hides the screw of the upper front.",
        c["panel_screw_cover"],
    )
    add(
        "panel_front_upper",
        "Upper front",
        [],
        [mv(3, (0, -200, 0), (0, 0.4)), mv(3, (406, 0, 46), (0.4, 0.8)), mv(3, (0, 150, 0), (0.8, 1))],
        "The part of the front round the drives.",
        c["panel_front_upper"],
        ao=half,
    )
    add(
        "panel_top",
        "Top cover",
        [],
        [mv(3, (0, 0, 68), (0.45, 1))],
        "Closes the tower from above.",
        c["panel_top"],
        ao=big,
    )
    for i, z in enumerate(unit.DRIVES):
        out = [
            mv(4, (0, -290, 0), (0, 0.45)),
            mv(4, (-560 + 130 * i, 0, 0), (0.55, 0.8)),
            mv(4, (0, -10, -z - 1.4), (0.8, 1)),
        ]
        add(
            f"drive_floppy{i}",
            f"Diskette drive {i}",
            unit.floppy(m, arts, z),
            out,
            "3.5-inch drive for 1.2 MB diskettes." if i == 0 else "Reads 3.5-inch diskettes, like the drive beside it.",
            was[f"drive{i}"],
            ao=half,
        )
    front = [mv(5, (0, -240, 0), (0, 0.35)), mv(5, (406, 0, 0), (0.35, 0.65)), mv(5, (0, 190, 0), (0.65, 0.9))]
    add(
        "panel_front_lower",
        "Front with the CD door",
        [],
        front,
        "The disc stands upright behind the round window.",
        c["panel_front_lower"],
        ao=big,
    )
    add("drive_cd", "CD-ROM drive", unit.cd_unit(m, arts), [mv(10, (0, 60, 0), (0, 0.3)), mv(10, (160, 0, 0), (0.3, 0.7)), mv(10, (0, -60, 0), (0.7, 1))],
        "Every FM TOWNS has one built in.", was["cd"], parent="panel_front_lower", ao=half)  # fmt: skip
    add(
        "cable_cd",
        "CD cable with its interface card",
        unit.cd_cable(m, arts),
        [mv(10, (0, 60, 0), (0.1, 0.4)), mv(10, (30, 0, 150), (0.4, 1))],
        "Carries the data of the CD drive to its interface card.",
        parent="drive_cd",
    )
    add(
        "board_front",
        "Front board",
        unit.front_board(m, arts),
        [mv(10, (0, 40, 0), (0, 0.15)), mv(10, (0, 0, 0), (0.15, 0.3))],
        "Seven green and three red lamps show the sound level.",
        parent="panel_front_lower",
    )
    add(
        "speaker",
        "Loudspeaker",
        unit.speaker(m, arts),
        [
            mv(5, (-5, 0, 0), (0.35, 0.4)),
            mv(5, (0, -350, 0), (0.4, 0.7)),
            mv(5, (-217, 0, -160), (0.7, 1)),
            turn(5, 54, 101, -90, (0.7, 1)),
        ],
        "It plays through the holes in the right side cover.",
    )
    add(
        "battery",
        "Backup battery",
        unit.battery(m, arts),
        [
            mv(5, (-33, 0, 0), (0.33, 0.42)),
            mv(5, (0, -375, 0), (0.43, 0.7)),
            mv(5, (-229, 0, -138.5), (0.7, 1)),
            turn(5, -8, 125, 90, (0.75, 1)),
        ],
        "It keeps the clock and the settings while the computer is off.",
    )
    add(
        "panel_rear",
        "Rear cover",
        [],
        [
            mv(6, (0, 150, 0), (0, 0.2)),
            mv(6, (572, 0, 0), (0.2, 0.5)),
            turn(6, 0, 390, 180, (0.3, 0.6)),
            mv(6, (0, 0, 370), (0.5, 0.8)),
            mv(6, (0, -340, 0), (0.8, 1)),
        ],
        "Three expansion slots, a fan grille and openings for the sockets.",
        [*was["rear"]],
        ao=big,
    )
    add(
        "panel_side_right",
        "Right side cover",
        [],
        [mv(6, (230, 0, 0), (0, 0.4)), mv(6, (-2, -3, 420), (0.4, 1)), turn(6, 72, 203, -90, (0.6, 1))],
        "The holes are for the loudspeaker, the round button is the reset.",
        c["panel_side_right"],
        ao=big,
    )
    add(
        "fan",
        "Fan",
        unit.fan(m, arts),
        [
            mv(7, (0, 130, 0), (0, 0.2)),
            mv(7, (130, 0, 0), (0.2, 0.35)),
            mv(7, (0, -770, 0), (0.35, 0.7)),
            mv(7, (-30, 0, -60), (0.7, 1)),
        ],
        "80 millimetres, in a plastic holder that clips in behind the grille.",
        ao=half,
    )
    add(
        "strip_slots",
        "Strip of the slot card",
        unit.clamp(m, arts),
        [
            mv(7, (40, 0, 0), (0, 0.2)),
            mv(7, (170, 0, 0), (0.2, 0.4)),
            mv(7, (0, -480, -217), (0.4, 0.9)),
            op.hinge(7, (AT[0] + 66, 0, AT[2] + 219), (0, 1, 0), 90, (0.6, 0.9)),
        ],
        "While it is screwed on, the main boards cannot come out.",
    )
    psu = [
        mv(8, (0, 262, 0), (0.1, 0.4)),
        mv(8, (194, 0, 0), (0.45, 0.65)),
        turn(8, 24, 280, 90, (0.6, 0.8)),
        mv(8, (0, -480, 0), (0.78, 1)),
    ]
    add(
        "psu",
        "Power supply",
        [*unit.supply_tray(m, arts), brd.supply_board(m, arts)],
        psu,
        "Made by TDK. It plugs straight into the board behind the drives.",
        was["mains"],
        ao=half,
    )
    add(
        "cover_psu",
        "Power supply cover",
        unit.supply_cover(m, arts),
        [mv(10, (-60, 0, 0), (0, 0.4)), mv(10, (60, 0, 156), (0.4, 1))],
        "Keeps hands off the mains voltage in the power supply.",
        parent="psu",
        ao=half,
    )
    add("frame", "Steel frame", frm.steel(m, arts), [mv(9, (-130, 0, 0), (0, 0.3)), mv(9, (0, 0, 420), (0.3, 0.65)), mv(9, (82, 0, 0), (0.65, 0.85)), turn(9, -67, 205, 90, (0.8, 1))],
        "It carries the drives and shields the boards.", ao=big)  # fmt: skip
    board = [
        mv(8, (0, 262, 0), (0.1, 0.4)),
        mv(8, (-275, 0, 0), (0.45, 0.7)),
        turn(8, -40, 283, 90, (0.62, 0.82)),
        mv(8, (0, -485, 0), (0.8, 1)),
    ]
    add(
        "mainboard",
        "Main board",
        [brd.main_board(m, arts)],
        board,
        "386 system with two ROM chips and three sockets for memory modules.",
        was["board"],
        ao=big,
    )
    add(
        "ic_cpu",
        "Intel 386DX processor",
        [brd.processor(m, arts)],
        [mv(10, (-70, 0, 0), (0, 0.6))],
        "32-bit processor at 16 MHz, in a socket.",
        parent="mainboard",
    )
    add("board_second", "Second board", [brd.second_board(m, arts)], [mv(10, (70, 0, 0), (0.25, 0.4)), mv(10, (0, 296, 0), (0.4, 0.75)), turn(10, -30, 283, 180, (0.75, 0.95)), mv(10, (-70, 0, 0), (0.82, 1))],
        "It sits back to back with the main board and holds the screen and sound sockets.", parent="mainboard", ao=half)  # fmt: skip
    add(
        "midplane",
        "Connecting board",
        brd.midplane(m, arts),
        [],
        "Drives, power supply and main boards all plug into it.",
        ao=half,
    )
    add(
        "riser",
        "Card for the expansion slots",
        [brd.riser(m, arts)],
        [
            mv(10, (110, 0, 0), (0, 0.15)),
            mv(10, (0, -100, 0), (0.15, 0.35)),
            turn(10, 25, 187, 90, (0.35, 0.5)),
            mv(10, (-296, 0, 0), (0.5, 0.9)),
        ],
        "Its two white sockets take expansion cards.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
