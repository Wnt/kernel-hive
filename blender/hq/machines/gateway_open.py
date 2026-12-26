"""The Gateway 2000 P5-133 tower taken apart. The closed model gives the case, the fronts of the drives and all that shows at the
rear; gateway_boards.py and gateway_units.py add the rest, set up as in the machine of listing A: Intel Advanced/ATX board, Pentium
133, 32 MB in four modules, ATI 3D Rage II+ card, CD-ROM and diskette drive, no hard disk. Sources: gateway.sources.md, "Inside".
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import gateway as machine
from machines import gateway_boards as boards
from machines import gateway_inart, place
from machines import gateway_units as units
from machines.gateway_case import T

X0, Y0, Z0 = machine.TOWER

STEPS = ["Undo the cover screws", "Unclip the front", "Slide the cover off to the rear", "Unplug the cables", "Pull the graphics card", "Take the drives out",
         "Take out the power supply", "Take out the disk cage and the card guide", "Take out the main board", "Unplug the processor and the memory"]  # fmt: skip


def open_art(a):
    return gateway_inart.artwork(a)


def middle(o):
    """Middle and size of an object, in the tower frame."""
    lo = [min(v.co[i] for v in o.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in o.data.vertices) for i in range(3)]
    return [(p + q) / 2 - c for p, q, c in zip(lo, hi, (X0, Y0, Z0), strict=True)], [
        q - p for p, q in zip(lo, hi, strict=True)
    ]


def sort(objs):
    """The closed machine's objects by the part they belong to."""
    out = {n: [] for n in ("chassis", "cd", "floppy", "psu", "psuscrews", "card", "board", "cagescrews")}
    for o in objs:
        n = o.name.split(".")[0]
        (x, y, z), size = middle(o)
        key = "chassis"
        if n == "shroud":  # stand-in for the drives' bodies
            geo.bpy.data.objects.remove(o)
            continue
        if n == "fscrew":
            key = "cagescrews"
        elif n[0] == "f" and n in ("fdrive", "fflap", "flid", "feject", "fcatch", "fled"):
            key = "floppy"
        elif y < 60 and (
            n in ("cdrive", "cdoor", "cwheel", "ceject", "cled", "cjack") or (n.startswith("d_") and z > 340)
        ):
            key = "cd"
        elif y > 395 and z > T(100):
            if n in ("washer", "hexhead") or (n == "d_cross" and y > 418):
                key = "psuscrews"
            elif n in ("psu", "inlet", "blade", "screw", "vframe", "vslide", "d_115", "p_volt", "d_cross"):
                key = "psu"
        elif (
            y > 395
            and 109 < z < 124.6
            and -45 < x < 66
            and max(size) < 102
            and n not in ("rib", "eyelet", "eyehole", "p_mon", "p_net")
        ):
            key = "card"
        elif (
            y > 395
            and z > 180
            and n in ("dshell", "dface", "pin", "jack", "screw", "d_cross", "mdring", "mdface", "mdtip", "finger")
        ):
            key = "board"
        out[key].append(o)
    return out


def punch(objs, m):
    """Real holes in the port plate, so that it stays behind when the board leaves."""
    plate = next(o for o in objs if o.name.startswith("ioport"))
    fills = [o for o in objs if o.name.startswith("cutfill")]
    for f in fills:
        (x, _, z), size = middle(f)
        tall = size[2] - (12 if size[2] < 40 else 11)
        for o in (f, plate):
            tool = geo.box("s", (size[0] - 1.6, 12, tall), (x + X0, 408 + Y0, z - tall / 2), None, 0)
            geo.cut(o, [tool], m["dark"])


def slide(step, by, a=0.0, b=1.0):
    return op.move(step, by, (a, b))


def turn(step, at, axis, deg, a=0.0, b=1.0):
    return op.hinge(step, (at[0] + X0, at[1] + Y0, at[2] + Z0), axis, deg, (a, b))


def open_kit(a, arts):
    kit = machine.build(a, arts)
    got = op.closed(kit, "system")
    m = machine.materials(a)
    m["arts"] = arts
    for o in got["system"]:  # bare metal inside, where the rear parts show their other face
        if o.name.split(".")[0] in ("ioport", "ioblank", "bracket", "brib", "trayfloor", "rib"):
            cbm.paint(o, m["psu"], lambda f: f.normal.y < -0.5)
            cbm.swatch([o], arts["swatch"], m["plate"])
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/gw_inside.png")
    old = sort(got["system"])
    parts = []

    def add(pid, name, mine, motions, note="", have=(), **kw):
        """`mine` stands in the tower frame, `have` comes from the closed model."""
        cbm.swatch(mine, arts["swatch"], m["plate"])
        place(mine, machine.TOWER)
        parts.append(op.Part(pid, name, [*have, *mine], motions, note=note, **kw))

    punch(old["chassis"], m)
    for key, name, depth in (
        ("cd", "cdrive", 22),
        ("floppy", "fdrive", 20),
    ):  # plastic front only: the metal case starts behind it
        front = next(o for o in old[key] if o.name.startswith(name))
        geo.cut(front, [geo.box("s", (170, 60, 90), (X0, Y0 + depth + 30, Z0 + 305), None, 0)], m["void"])
        cbm.swatch([front], arts["swatch"], m["plate"])
    (hd, cd, fd), _ = units.ribbons(m, arts)
    up = (0, 0, 1)
    add(
        "chassis",
        "Chassis",
        units.chassis(m, arts),
        [],
        "Bare sheet metal with a tray for the main board.",
        old["chassis"],
        ao=(1024, 1024),
    )
    add(
        "screws_cover",
        "Cover screws",
        [],
        [slide(1, (0, 60, 0), 0, 0.4), slide(1, (480, 0, 0), 0.4, 0.7), slide(1, (0, -540, 0), 0.7, 1)],
        "The two that were left in the machine we followed.",
        got["panel_screws"],
    )
    add(
        "panel_bezel",
        "Front",
        [],
        [slide(2, (0, -120, 0), 0, 0.4), slide(2, (330, 60, 0), 0.4, 1)],
        "Clipped on, no screws.",
        got["panel_bezel"],
        ao=(1024, 1024),
    )
    add(
        "panel_cover",
        "Cover",
        [],
        [slide(3, (0, 440, 0), 0.1, 0.55), slide(3, (400, 0, 0), 0.55, 0.8), slide(3, (0, -300, 0), 0.8, 1)],
        "Top, one side and bottom are a single sheet.",
        got["panel_cover"],
        ao=(1024, 1024),
    )
    add(
        "cable_disk",
        "Hard disk cable",
        hd,
        [  # out of its socket, clear of the CD-ROM cable, then out
            slide(4, (-8, 0, 0), 0.02, 0.06),
            slide(4, (0, 10, 0), 0.06, 0.1),
            slide(4, (-13, 0, 0), 0.1, 0.15),
            slide(4, (0, 8, 0), 0.15, 0.19),
            slide(4, (-169, 0, 0), 0.19, 0.36),
            slide(4, (-200, -418, -200), 0.36, 0.8),
        ],
        "40 wires. No disk was left on it.",
    )
    add(
        "cable_cdrom",
        "CD-ROM cable",
        cd,
        [
            slide(4, (-11, 8, 0), 0.2, 0.28),
            slide(4, (0, 0, -85), 0.28, 0.4),
            slide(4, (-230, 0, 0), 0.4, 0.62),
            slide(4, (-300, -408, -119), 0.62, 0.92),
        ],
        "The drive has a channel of its own on the board.",
    )
    add(
        "cable_diskette",
        "Diskette drive cable",
        fd,
        [
            slide(4, (-20, 0, 0), 0.4, 0.45),
            slide(4, (0, 45, 0), 0.45, 0.53),
            slide(4, (0, 0, -80), 0.53, 0.62),
            slide(4, (-215, 0, 0), 0.62, 0.8),
            slide(4, (-445, -375, -130), 0.8, 1),
        ],
        "34 wires.",
    )
    # the whole tower comes forward while the cover slides off behind it, so that the cover clears the wall of the niche
    forward = [slide(3, (0, -140, 0), 0, 0.2), slide(3, (0, 140, 0), 0.8, 1)]
    card_at = (0, 311, 118)
    add("card_video", "Graphics card", [boards.graphics(m, arts), *card_top(m, arts)], [slide(5, (0, -2.2, 0), 0, 0.04), slide(5, (-11, 0, 0), 0.04, 0.12), slide(5, (0, -21.3, 0), 0.12, 0.2), slide(5, (-179, 0, 0), 0.2, 0.44),
         turn(5, card_at, (-1, 1, 1), 120, 0.44, 1), slide(5, (-420, -176.5, 190), 0.44, 1)],
        "ATI 3D Rage II+ with composite and S-video outputs.", old["card"])  # fmt: skip
    add(
        "panel_bays",
        "Drive bay plate",
        units.bay_plate(m, arts),
        [
            slide(6, (-120, 0, -20), 0, 0.2),
            turn(6, (-76, 98, 350), up, 90, 0.2, 0.6),
            slide(6, (-440, -30, -242), 0.2, 0.6),
        ],
        "Holds the drives by their sides.",
    )
    add(
        "drive_cdrom",
        "CD-ROM drive",
        units.cd_body(m, arts),
        [slide(6, (0, -400, 0), 0.4, 1)],
        "Toshiba XM-5602B.",
        old["cd"],
        ao=(512, 512),
    )
    add(
        "drive_diskette",
        "Diskette drive",
        units.floppy_body(m, arts),
        [slide(6, (0, -330, 0), 0.3, 0.75), slide(6, (0, -30, -120), 0.75, 1)],
        "3.5-inch, 1.44 MB.",
        old["floppy"],
        ao=(512, 512),
    )
    add(
        "screws_psu",
        "Power supply screws",
        [],
        [slide(7, (0, 50, 0), 0, 0.2), slide(7, (-190, 0, 0), 0.2, 0.5)],
        "They hold the supply to the rear wall.",
        old["psuscrews"],
    )
    add(
        "psu",
        "Power supply",
        units.supply(m, arts),
        [slide(7, (0, -24, 0), 0.2, 0.35), slide(7, (-360, 0, 0), 0.35, 0.75), slide(7, (0, 90, 90), 0.75, 1)],
        "145 watts, made by Powertech. It also gives 3.3 volts.",
        old["psu"],
        ao=(512, 512),
    )
    add(
        "fan",
        "Fan",
        units.fan(m, arts),
        [slide(10, (0, 6, -24), 0, 0.3), slide(10, (-160, -46, -26), 0.3, 1)],
        "Hangs under the power supply and blows on the processor.",
        parent="psu",
    )
    add(
        "cable_power",
        "Main power lead",
        units.main_lead(m, arts),
        [slide(4, (-11, 0, 0), 0.12, 0.2), slide(4, (0, -6, 0), 0.66, 0.75)],
        "One plug with 20 contacts, new with the ATX board format.",
        parent="psu",
    )
    add(
        "cable_drives",
        "Drive power leads",
        units.drive_leads(m, arts),
        [turn(4, (34, 276.5, 380), up, -15, 0, 0.12)],  # they swing on the end that stays in the supply
        "One plug was left free for a hard disk.",
        parent="psu",
    )
    add(
        "screws_cage",
        "Cage screws",
        [],
        [slide(8, (0, -470, 0), 0, 0.4), slide(8, (0, 0, -120), 0.4, 0.7)],
        "They hold the hard disk cage to the chassis.",
        old["cagescrews"],
    )
    add(
        "drive_cage",
        "Hard disk cage",
        units.cage(m),
        [
            slide(8, (0, 22, 0), 0.1, 0.2),
            slide(8, (-190, 0, 0), 0.2, 0.45),
            slide(8, (0, -385, -150), 0.45, 0.75),
            slide(8, (190, 0, 0), 0.75, 1),
        ],
        "Empty: the hard disk had been taken out.",
        ao=(512, 512),
    )
    add(
        "bracket_cards",
        "Card guide and speaker",
        units.guide(m, arts),
        [slide(8, (0, 14, 0), 0.4, 0.5), slide(8, (-250, 0, 0), 0.5, 0.75), slide(8, (0, -250, 0), 0.75, 1)],
        "Steadies the front end of long cards.",
    )
    add(
        "cable_front",
        "Front panel leads",
        units.front_leads(m, arts),
        [
            slide(4, (-10, 0, 0), 0, 0.3),
            slide(8, (0, 14, 0), 0.4, 0.5),
            slide(8, (-250, 0, 0), 0.5, 0.75),
            slide(8, (0, -250, 0), 0.75, 1),
        ],
        "Switches, lamps and speaker.",
    )
    pivot = (64, 281, 170)
    add("mainboard", "Main board", [boards.board(m, arts)], [slide(9, (0, -20.5, 0), 0, 0.12), slide(9, (-340, 0, 0), 0.12, 0.55), turn(9, pivot, up, 90, 0.55, 1), slide(9, (-60, -183.5, 0), 0.55, 1)],
        "Intel Advanced/ATX, one of the first boards in the ATX format.", old["board"], ao=(1024, 1024))  # fmt: skip
    add(
        "cooler",
        "Processor cooler",
        [boards.cooler(m, arts)],
        [slide(10, (-130, 0, 0), 0, 0.6), slide(10, (0, 80, 45), 0.6, 1)],
        "Heat sink with a fan of its own.",
        parent="mainboard",
    )
    add(
        "ic_cpu",
        "Pentium processor",
        [boards.processor(m, arts)],
        [slide(10, (-60, 0, 0), 0.4, 1)],
        "133 MHz, in Socket 7.",
        parent="mainboard",
    )
    add(
        "battery",
        "Battery",
        [boards.battery(m, arts)],
        [slide(10, (-40, 0, 0), 0.4, 1)],
        "Keeps the clock and the settings.",
        parent="mainboard",
    )
    for i in range(4):
        add(
            f"ram_{i + 1}",
            f"Memory module {i + 1}",
            [boards.memory(m, arts, i)],
            [slide(10, (-35 - 22 * i, 0, 0), 0.2, 1)],
            "72 pins, 8 MB. They work in pairs.",
            parent="mainboard",
        )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "motions": forward}


def card_top(m, arts):
    """Upper end of the card's bracket with its screw on the slot rail."""
    k = boards.Kit(arts)
    units.hexhead(k, -42.0, 409.4, 120)
    k.at(-41.6, 409.4, 113).box(0.8, 7.4, 13, "zinc", floor=True)
    return [k.make("bits_cardtop", m["inside"])]
