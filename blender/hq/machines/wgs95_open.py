"""Apple Workgroup Server 95 taken apart. The closed model gives the case, the ports and the front; this file adds what is inside:
logic board 820-0331, 68040 with its heat sink, 48 MB of memory, the PDS card with cache and SCSI, five-drive carrier with two disks,
tape and floppy drive, power supply with fan, loudspeaker, key lock and cables.
Order of the steps: Apple Service Source, Macintosh Quadra 900/950 and AWS 95, "Take Apart" and "Five-Drive Upgrade".
Sources, sizes, estimates: wgs95.sources.md, "Inside"."""

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import wgs95_case as case
from machines import wgs95_layout as lay
from machines import wgs95_open_board as brd
from machines import wgs95_open_drives as drv
from machines import wgs95_open_frame as frm
from machines import wgs95_open_units as unit

STEPS = ["Turn the key to off and lay the tower on its side", "Press the two latches and lift the side cover off", "Unplug the drive cables",
         "Take out the disk carrier and the drive shelf", "Unclip the front bezels and unplug the speaker", "Unplug the power supply and lift it out by its handles", "Pull out the PDS card",
         "Free the key switch and the buttons, slide the logic board forward and lift it out", "Take the drives off their carriers", "Take out the memory, the processor, the fan and the speaker"]  # fmt: skip

AT = (-375, -140, 0)
SUPPLY = ("iecbody", "iecnose", "iecslot", "blade")
BOARD = (
    "d-sub",
    "dshell",
    "dface",
    "dpost",
    "dplate",
    "dscrew",
    "din",
    "mdring",
    "mdface",
    "rca",
    "jack",
    "ajack",
    "ahole",
    "shield",
    "ebody",
    "eshell",
    "eface",
    "elatch",
    "epost",
)
BEZEL_SPK, BEZEL_TAPE = ("bezels", "d_apple", "d_word"), ("bezelt",)
TAPE = ("tapedoor", "tapelip", "tapeled", "tapebutton")
KEYS, LOCK, RODS = (
    ("keyblade", "keyhead", "lockslot", "lockcore"),
    ("lockring",),
    ("buttonnmi", "buttonreset", "d_w_nmi", "d_w_reset"),
)


def open_art(a):
    from machines import wgs95_inart as inart

    return {"in": inart.artwork(a)}


def materials(a):
    import bpy

    m = {q.name: q for q in bpy.data.materials}
    new = {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/wgs95_inside.png"),
        "zinc": pl.material("zinc", "#aeb1b0", 0.38, 0.75),
        "alu": pl.material("alu", "#c3c7ca", 0.34, 0.8),
        "cage": pl.material("cage", "#b4b5a8", 0.55),
        "fan": pl.material("fan", "#222427", 0.5),
    }
    return m | new | {"frame": m["case"], "board": m["inner"]}


def sort(objs):
    """Objects of the closed near group by the real part they belong to."""
    out = {
        n: [] for n in ("base", "psu", "mainboard", "pds", "bezel_speaker", "bezel_tape", "tape", "key", "lock", "rods")
    }
    for o in objs:
        n = o.name
        x = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices) - AT[0]
        if n.startswith("bracket") or (n.startswith(BOARD) and x > -60):
            q = "pds"
        else:
            table = (
                ("psu", SUPPLY),
                ("mainboard", BOARD),
                ("bezel_speaker", BEZEL_SPK),
                ("bezel_tape", BEZEL_TAPE),
                ("tape", TAPE),
                ("key", KEYS),
                ("lock", LOCK),
                ("rods", RODS),
            )
            q = next((p for p, names in table if n.startswith(names)), "base")
        out[q].append(o)
    return out


def w(step, x, y, z, span=(0, 1)):
    """A move in the frame of the room, x right, y back, z up, once the tower lies on its left side."""
    return op.move(step, (z, y, -x), span)


def open_kit(a, arts):
    from machines import wgs95

    c = op.closed(wgs95.build(a, arts), "system")
    m = materials(a)
    was = sort(c["system"])
    print("[hq] wgs95 base:", sorted({o.name.split(".")[0] for o in was["base"]}), flush=True)
    parts = []

    def add(pid, name, new, motions, note, old=(), **kw):
        for o in new:  # the insides are made in the tower's own frame
            geo.move(o, AT)
        swatch(new, arts["swatch"], m["plate"])
        parts.append(op.Part(pid, name, [*old, *new], motions, note=note, **kw))

    def pt(x, y, z):
        return tuple(p + q for p, q in zip(AT, (x, y, z), strict=True))

    up, mv = (0, 1, 0), op.move
    add("base", "Tower case", frm.inside(m, arts), [], "Plastic, lined with metal against interference. Everything slides or lifts out of the open side.", was["base"], ao=(1024, 1024))  # fmt: skip
    add("panel_cover", "Side cover", frm.cover_lining(m, arts), [w(2, 0, 0, 320, (0, 0.4)), w(2, 0, 490, 0, (0.35, 0.8)), op.hinge(2, pt(92, 0, 229), (0, 0, 1), 90, (0.4, 0.8)), w(2, 0, 0, -262, (0.8, 1))],
        "Lined with steel. The five shelves near its foot steady the expansion cards.", c["panel_cover"], ao=(1024, 1024))  # fmt: skip
    add("key", "Key", [], [op.hinge(1, pt(case.KEY[0], 0, case.KEY[1]), up, -45, (0, 0.2))], "Three positions: off, on, and secure, which locks out the keyboard and the disk slot.", was["key"], parent="keylock")  # fmt: skip
    add(
        "keylock",
        "Key lock",
        [],
        [mv(8, (0, -80, 0), (0, 0.3))],
        "The tower has no other power switch on its front.",
        was["lock"],
    )
    add("cable_key", "Key switch contacts", unit.key_contacts(m, arts), [mv(8, (6, 16, 0), (0, 0.1)), w(8, 0, 0, 240, (0.1, 0.35)), w(8, 587, -215, 0, (0.35, 0.65)), w(8, 0, 0, -257, (0.65, 0.8))],
        "They tell the logic board which way the key points.")  # fmt: skip
    add("cable_power", "Drive power cables", drv.power_cables(m, arts), [w(3, 0, 0, 260, (0, 0.22)), w(3, 1130, 362, 0, (0.22, 0.4)), w(3, 0, 0, -410, (0.4, 0.5))], "They plug into the lower side of the power supply.")  # fmt: skip
    add("cable_floppy", "Floppy cable", drv.floppy_cable(m, arts), [w(3, 0, 0, 260, (0.22, 0.42)), w(3, 915, 558, 0, (0.42, 0.6)), w(3, 0, 0, -298, (0.6, 0.7))], "Twenty wires from the logic board to the floppy drive.")  # fmt: skip
    add("cable_scsi", "SCSI cable", drv.scsi_cable(m, arts), [w(3, 0, 0, 260, (0.56, 0.76)), w(3, 590, 360, 0, (0.76, 0.92)), w(3, 0, 0, -345, (0.92, 1))],
        "One flat cable has a plug for the tape drive and for each of five disks. Three plugs stay free here.")  # fmt: skip
    add("carrier", "Five-drive carrier", drv.carrier(m, arts), [w(4, 0, 0, 280, (0, 0.2)), w(4, 1044, 25, 0, (0.2, 0.42)), op.hinge(4, pt(0, 75, 375), up, 90, (0.2, 0.42)), w(4, 0, 0, -352, (0.42, 0.55))],
        "It holds the disks above the power supply: two below, and up to three more on top.", ao=(512, 512))  # fmt: skip
    add("carrier_lid", "Carrier lid", drv.carrier_lid(m, arts), [mv(9, (0, 0, 170), (0, 0.4)), mv(9, (0, 130, 0), (0.3, 0.8))], "Two screws hold it. Slots C, D and E on top of it are empty.", parent="carrier")  # fmt: skip
    add("disk_1", "230 MB hard disk", drv.disk(m, arts, drv.SLOT_A, False, "l_disk1"), [mv(9, (0, 0, 70), (0.4, 1))], "SCSI disk in slot A, the first place to be filled.", parent="carrier", ao=(512, 512))  # fmt: skip
    add("disk_2", "1000 MB hard disk", drv.disk(m, arts, drv.SLOT_B, True, "l_disk2"), [mv(9, (0, 0, 70), (0.4, 1))], "SCSI disk in slot B: a full gigabyte, a great deal in 1993.", parent="carrier", ao=(512, 512))  # fmt: skip
    add("shelf", "Drive shelf", drv.shelf(m, arts), [mv(4, (0, 34, 0), (0.45, 0.53)), w(4, 0, 0, 280, (0.53, 0.7)), w(4, 1026, -28, 0, (0.7, 0.88)), op.hinge(4, pt(9, -160, 375), up, 90, (0.7, 0.88)), w(4, 0, 0, -352, (0.88, 1))],
        "Holds the two drives that show at the front.")  # fmt: skip
    add("drive_tape", "DDS-DC tape drive", drv.tape(m, arts, []), [mv(9, (0, 0, 60), (0.3, 0.55)), mv(9, (172, 0, 0), (0.55, 0.85)), mv(9, (0, 0, -84), (0.85, 1))],
        "Stores 2 GB on a cassette with 4 mm tape.", was["tape"], parent="shelf", ao=(512, 512))  # fmt: skip
    add("drive_floppy", "Floppy drive", drv.floppy(m, arts), [mv(9, (0, 0, 90), (0, 0.25)), mv(9, (165, 180, 0), (0.25, 0.6)), mv(9, (0, 0, -162), (0.6, 0.8))], "Apple SuperDrive for 1.4 MB diskettes.", parent="shelf", ao=(512, 512))  # fmt: skip
    add(
        "bezel_tape",
        "Tape drive bezel",
        [],
        [mv(5, (0, -110, 0), (0, 0.4))],
        "Each kind of drive had a bezel of its own.",
        was["bezel_tape"],
        ao=(512, 512),
    )
    add(
        "bezel_speaker",
        "Speaker bezel",
        [],
        [mv(5, (0, -180, 0), (0.5, 1))],
        "The loudspeaker is screwed to its back.",
        was["bezel_speaker"],
        ao=(512, 512),
    )
    add("cable_speaker", "Speaker lead", unit.speaker_lead(m, arts), [w(5, 0, 0, 10, (0, 0.04)), mv(5, (0, 45, 0), (0.04, 0.12)), w(5, 0, 0, 240, (0.12, 0.3)), w(5, 180, -265, 0, (0.3, 0.45)), w(5, 0, 0, -284, (0.45, 0.5))], "A twisted pair to the logic board.")  # fmt: skip
    add(
        "speaker",
        "Loudspeaker",
        unit.speaker(m, arts),
        [mv(10, (0, 74, 0), (0, 0.4)), mv(10, (150, 0, 0), (0.4, 1))],
        "A paper cone some 11 cm wide.",
        parent="bezel_speaker",
    )
    add("psu", "Power supply", unit.supply(m, arts), [mv(6, (0, -8, 0), (0.12, 0.24)), w(6, 0, 0, 250, (0.24, 0.5)), w(6, 717, 0, 0, (0.5, 0.8)), w(6, 0, 0, -317, (0.8, 1))],
        "303 watts, made by Delta Electronics. The rear outlet feeds the display.", was["psu"], ao=(1024, 512))  # fmt: skip
    add("cable_board", "Logic board power cable", unit.board_cable(m, arts), [mv(6, (15, 0, 0), (0, 0.12)), mv(6, (11, 0, 0), (0.75, 1))], "Twenty wires in one plug.", parent="psu")  # fmt: skip
    add(
        "fan",
        "Fan",
        unit.fan(m, arts),
        [mv(10, (0, -60, 0))],
        "120 mm wide, fixed to the front of the power supply.",
        parent="psu",
        ao=(512, 512),
    )
    add("pds_card", "PDS card", [brd.pds_card(m, arts)], [w(7, 0, 0, 11, (0, 0.1)), mv(7, (0, -10, 0), (0.1, 0.2)), w(7, 0, 0, 260, (0.2, 0.5)), w(7, 260, 247, 0, (0.5, 0.8)), op.hinge(7, pt(0, 65, lay.CZ), up, -90, (0.5, 0.8)), w(7, 0, 0, -380, (0.8, 1))],
        "Made for the Workgroup Server 95: a second-level cache and SCSI channels of its own, straight on the processor's bus.", was["pds"], ao=(512, 512))  # fmt: skip
    add("cache", "512 KB cache", [brd.cache(m, arts)], [mv(10, (0, 0, -45))], "Two modules of fast memory and a tag module that remembers what is in them.", parent="pds_card")  # fmt: skip
    add(
        "actuators",
        "Reset and interrupt buttons",
        unit.rods(m),
        [mv(8, (0, -80, 0), (0, 0.3))],
        "Two rods that reach the switches on the logic board.",
        was["rods"],
    )
    add("mainboard", "Logic board", [brd.main_board(m, arts)], [mv(8, (0, -14, 0), (0.35, 0.45)), w(8, 0, 0, 250, (0.45, 0.65)), w(8, 372, -79, 0, (0.65, 0.88)), w(8, 0, 0, -274, (0.88, 1))],
        "The board of the Macintosh Quadra 950 from 1992, with five NuBus slots.", was["mainboard"], ao=(1024, 1024))  # fmt: skip
    add(
        "memory",
        "48 MB of memory",
        [brd.memory(m, arts)],
        [mv(10, (75, 0, 0))],
        "Twelve modules of 4 MB with parity. Four places are free.",
        parent="mainboard",
    )
    add(
        "ic_cpu",
        "Motorola 68040 processor",
        [brd.processor(m, arts)],
        [mv(10, (45, 0, 0))],
        "33 MHz, with a floating-point unit on the chip. It sits in a socket.",
        parent="mainboard",
    )
    add(
        "heatsink",
        "Heat sink",
        [brd.heat_sink(m, arts)],
        [mv(10, (85, 0, 0))],
        "Black pins that spread the heat of the processor.",
        parent="mainboard",
    )
    add(
        "battery",
        "Battery",
        [brd.cell(m, arts)],
        [mv(10, (45, 0, 0))],
        "Lithium cell for the clock and the start-up settings.",
        parent="mainboard",
    )
    x, y, _ = AT
    root = [w0((0, 0, 113), (0.2, 0.6)), op.hinge(1, AT, up, -90, (0.45, 0.85)), w0((140, 120, 0), (0.5, 1))]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "motions": root}


def w0(by, span):
    return op.move(1, by, span)
