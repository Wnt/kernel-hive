"""The Compaq Deskpro 2000 desktop taken apart, in the order of Compaq's Maintenance and Service Guide (September 1997). The closed
model gives the case and all that shows at the front and the rear; boards.py and inparts.py add the rest, set up as in
the 5200MMX of listing A: AMD-640 board 006761-101, one memory module, one diskette drive, one hard disk, no expansion card.
Sources: sources.md, "Inside".
"""

import commodore as cbm
import openable as op
import pipeline as pl

from machines.dp2000 import model as machine
from machines.dp2000 import boards
from machines import place
from machines.dp2000 import inart as dp2000_inart
from machines.dp2000 import inparts as inside

STEPS = ["Undo the thumbscrews", "Slide the cover off", "Unclip the front", "Take out the card guide", "Unplug the cables", "Take out the riser board and its brace",
         "Take out the drives and their cage", "Take out the power supply", "Take out the main board", "Unplug the memory, heat sink and processor"]  # fmt: skip
PSU = {"fanring", "blade", "hub", "p_fan", "wire", "spoke", "iecframe", "iecwell", "selwell", "selector", "selnotch"}
PORTS = {"portplate", "p_ports", "jack", "jackend", "jackhole", "dshell", "dface", "mdring", "mdface", "d_plugmark", "usbshell", "usbface", "usbgap"}  # fmt: skip


def open_art(a):
    return dp2000_inart.artwork(a)


def sort(objs):
    """The closed unit's body by the part it belongs to."""
    out = {n: [] for n in ("chassis", "psu", "psuscrews", "board")}
    for o in objs:
        n = o.name.split(".")[0]
        x = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)
        key = "psu" if n in PSU else "board" if n in PORTS else "chassis"
        if n in ("screw", "d_cross") and x > 40:
            key = "psuscrews"
        elif n == "pin":
            key = "psu" if x > 40 else "board"
        out[key].append(o)
    return out


def slide(step, by, a=0.0, b=1.0):
    return op.move(step, by, (a, b))


def turn(step, at, axis, deg, a=0.0, b=1.0):
    return op.hinge(step, tuple(p + q for p, q in zip(at, machine.UNIT, strict=True)), axis, deg, (a, b))


def open_kit(a, arts):
    kit = machine.build(a, arts)
    got = op.closed(kit, "system")
    m = machine.materials(a)
    m["arts"] = arts
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/dp_inside.png")
    m["bare"] = pl.material("bare", "#9da5a7", 0.5, 0.1, normal=0.15, grain=a)
    for o in got["panel_cover"] + got["system"]:  # the inner side of the sheets, never seen on the closed machine
        if o.name.split(".")[0] in ("cover", "pan", "panwall", "panfront", "rearpanel", "recess", "recessfloor"):
            cbm.paint(o, m["bare"], inward)
    old = sort(got["system"])
    parts = []

    def add(pid, name, mine, motions, note="", have=(), **kw):
        """`mine` stands in the frame of the unit, `have` comes from the closed model."""
        cbm.swatch(mine, arts["swatch"], m["plate"])
        place(mine, machine.UNIT)
        parts.append(op.Part(pid, name, [*have, *mine], motions, note=note, **kw))

    east, up = (1, 0, 0), (0, 0, 1)
    big, mid = (1024, 1024), (512, 512)
    hd, fd = inside.ribbons(m, arts)
    add(
        "chassis",
        "Chassis",
        inside.chassis(m, arts),
        [],
        "Bare zinc-coated steel; the large drive bay is part of it.",
        old["chassis"],
        ao=big,
    )
    add("screws_cover", "Thumbscrews", [], [slide(1, (0, 60, 0), 0, 0.3), slide(1, (0, 0, 130), 0.3, 0.5), slide(1, (0, -550, 0), 0.5, 0.85), slide(1, (0, 0, -160), 0.85, 1)],
        "Two, so no tool is needed.", got["panel_screws"])  # fmt: skip
    add("panel_cover", "Cover", inside.cover_inside(m, arts), [slide(2, (0, 26, 0), 0, 0.2), slide(2, (0, 0, 330), 0.2, 0.5), turn(2, (0, 425, 65), east, -90, 0.5, 0.8), slide(2, (0, 75, 0), 0.5, 0.8), slide(2, (0, 0, -391), 0.8, 1)],
        "A label inside explains the board and its switches.", got["panel_cover"], ao=big)  # fmt: skip
    add("panel_bezel", "Front", [], [slide(3, (0, -40, 45), 0, 0.25), slide(3, (0, -220, 0), 0.25, 0.85), turn(3, (0, 30, 4), east, -90, 0.4, 0.85), slide(3, (0, 0, -33), 0.85, 1)],
        "Held by latches, no screws.", got["panel_bezel"], ao=big)  # fmt: skip
    add("bracket_cards", "Card guide", inside.guide(m, arts), [slide(4, (0, 0, 9), 0, 0.08), slide(4, (0, 9, 0), 0.08, 0.16), slide(4, (0, 0, 141), 0.16, 0.45), slide(4, (-140, 345, 0), 0.45, 0.8), slide(4, (0, 0, -155), 0.8, 1)],
        "Steadies long cards; the grille has room for a second fan.")  # fmt: skip
    add(
        "battery",
        "Clock battery",
        inside.battery(m, arts),
        [],
        "4.5 volts. It took over when the one on the board was flat.",
        parent="bracket_cards",
    )
    add(
        "cable_disk",
        "Hard disk cable",
        hd,
        [
            slide(5, (0, 13, 13), 0.35, 0.45),
            slide(5, (-18, 0, 0), 0.45, 0.5),
            slide(5, (0, 0, 120), 0.5, 0.65),
            slide(5, (458, -263, 0), 0.65, 0.92),
            slide(5, (0, 0, -155), 0.92, 1),
        ],
        "40 wires.",
    )
    add(
        "cable_diskette",
        "Diskette drive cable",
        fd,
        [
            slide(5, (0, 13, 13), 0.1, 0.2),
            slide(5, (0, 0, 120), 0.2, 0.35),
            slide(5, (546, -313, 0), 0.35, 0.62),
            slide(5, (0, 0, -155), 0.62, 0.72),
        ],
        "34 wires.",
    )
    add("cable_lamps", "Lamp lead", inside.lamps(m, arts), [slide(5, (0, 0, 10), 0, 0.1), slide(6, (0, 17, 0), 0.62, 0.68), slide(6, (0, 0, 120), 0.68, 0.8), slide(6, (520, -227, 0), 0.8, 0.94), slide(6, (0, 0, -150), 0.94, 1)],
        "To the lamps for power and disk.")  # fmt: skip
    rear, bar = (-83, 318, 26), (-78, 226, 124)
    add(
        "screws_riser",
        "Screws of the riser board and brace",
        inside.brace_screws(m, arts),
        [
            slide(6, (0, 0, 60), 0, 0.12),
            slide(6, (78, -255, 0), 0.12, 0.34),
            turn(6, bar, up, 90, 0.12, 0.34),
            slide(6, (0, 0, -174), 0.34, 0.42),
        ],
        "They hold the riser board and its brace to the chassis.",
    )
    add(
        "screws_backplane",
        "Riser board screws",
        inside.riser_screws(m, arts),
        [
            slide(6, (-30, 0, 0), 0, 0.1),
            slide(6, (0, 0, 60), 0.1, 0.25),
            slide(6, (-307, 76, 0), 0.25, 0.45),
            turn(6, rear, up, 90, 0.25, 0.45),
            slide(6, (0, 0, -168), 0.45, 0.55),
        ],
        "They hold the riser board at the rear.",
    )
    add("riser", "Riser board", [boards.riser(m, arts)], [slide(6, (0, 0, 140), 0.52, 0.68), slide(6, (-337, 110, 0), 0.68, 0.9), turn(6, rear, up, 90, 0.68, 0.9), slide(6, (0, 0, -164), 0.9, 1)],
        "Lets the cards lie flat, so the case can be low.", ao=mid)  # fmt: skip
    add(
        "bracket_riser",
        "Riser brace",
        inside.brace(m, arts),
        [
            slide(6, (0, 0, 60), 0.2, 0.32),
            slide(6, (78, -290, 0), 0.32, 0.52),
            turn(6, bar, up, 90, 0.32, 0.52),
            slide(6, (0, 0, -170), 0.52, 0.62),
        ],
        "Holds the riser board and stiffens the case.",
    )
    add("drive_disk", "Hard disk", inside.disk(m, arts), [slide(7, (0, -230, 0), 0, 0.15), slide(7, (0, 0, 90), 0.15, 0.22), slide(7, (440, 300, 0), 0.22, 0.42), slide(7, (0, 0, -146), 0.42, 0.5)],
        "Western Digital Caviar 23200, 3.2 GB.", ao=mid)  # fmt: skip
    add("drive_diskette", "Diskette drive", inside.diskette(m, arts), [slide(7, (0, -230, 0), 0.2, 0.38), slide(7, (0, 0, 60), 0.38, 0.43), slide(7, (331, 230, 0), 0.43, 0.6), slide(7, (0, 0, -146), 0.6, 0.68)],
        "3.5-inch, 1.44 MB. Its slot is part of the front.", ao=mid)  # fmt: skip
    add(
        "screws_cage",
        "Cage screws",
        inside.cage_screws(m, arts),
        [slide(7, (0, -45, 0), 0.4, 0.48), slide(7, (0, 0, -52), 0.48, 0.55)],
        "Three. They hold the drive cage to the large bay.",
    )
    add("drive_cage", "Drive cage", inside.cage(m, arts), [slide(7, (0, 22, 0), 0.48, 0.52), slide(7, (-19, 0, 0), 0.52, 0.56), slide(7, (0, 0, 130), 0.56, 0.67), slide(7, (351, -189, 0), 0.67, 0.82), slide(7, (0, 0, -186), 0.82, 0.9)],
        "Hooks onto the large bay beside it.", ao=mid)  # fmt: skip
    add(
        "screws_psu",
        "Power supply screws",
        [],
        [
            slide(8, (0, 30, 0), 0, 0.1),
            slide(8, (0, 0, 110), 0.1, 0.18),
            slide(8, (320, 0, 0), 0.18, 0.32),
            slide(8, (0, -195, 0), 0.32, 0.45),
            slide(8, (0, 0, -136), 0.45, 0.5),
        ],
        "They hold the supply to the rear wall.",
        old["psuscrews"],
    )
    add("psu", "Power supply", inside.supply(m, arts), [slide(8, (0, -26, 0), 0.12, 0.24), slide(8, (0, 0, 130), 0.24, 0.5), slide(8, (320, 0, 0), 0.5, 0.85), slide(8, (0, 26, -135), 0.85, 1)],
        "200 watts, with a fan of its own.", old["psu"], ao=big)  # fmt: skip
    add(
        "cable_power",
        "Main power lead",
        inside.main_lead(m, arts),
        [slide(5, (0, 0, 24), 0, 0.12), turn(5, inside.OUT, up, -20, 0.12, 0.3)],
        "Plugs into P1 on the main board.",
        parent="psu",
    )
    add(
        "cable_drives",
        "Drive power leads",
        inside.drive_leads(m, arts),
        [slide(5, (-4, 0, 4), 0, 0.06), slide(5, (0, 18, 0), 0.06, 0.2), slide(5, (4, 0, -4), 0.2, 0.28)],
        "One plug for each drive.",
        parent="psu",
    )
    add(
        "cable_switch",
        "Power switch",
        inside.switch(m, arts),
        [slide(8, (0, 40, 0), 0, 0.12), slide(8, (0, -40, 0), 0.6, 0.85)],
        "Wired straight to the power supply.",
        parent="psu",
    )
    add(
        "screws_board",
        "Main board screws",
        [boards.screws(m, arts)],
        [slide(9, (0, 0, 130), 0, 0.2), slide(9, (-300, -60, 0), 0.4, 0.8), slide(9, (0, 0, -108), 0.8, 1)],
        "They hold the main board to the chassis.",
    )
    add("mainboard", "Main board", [boards.board(m, arts)], [slide(9, (0, -20, 0), 0.05, 0.15), slide(9, (0, 0, 108), 0.15, 0.4), slide(9, (-300, -40, 0), 0.4, 0.8), slide(9, (0, 0, -126), 0.8, 1)],
        "Assembly 006761-101 with the AMD-640 chip set.", old["board"], ao=(2048, 2048))  # fmt: skip
    ram = (-166.5, 166.4, 27.2)
    add("ram_1", "Memory module", [boards.memory(m, arts)], [slide(10, (0, 0, 45), 0, 0.15), slide(10, (23, -106, 0), 0.15, 0.42), turn(10, ram, up, 90, 0.15, 0.42), slide(10, (0, 0, -48), 0.42, 0.52)],
        "168 contacts, so one is enough. Two sockets are free.", parent="mainboard")  # fmt: skip
    add("cooler", "Heat sink", [boards.cooler(m, arts)], [slide(10, (0, 0, 40), 0.42, 0.55), slide(10, (52, -195, 0), 0.55, 0.78), slide(10, (0, 0, -49), 0.78, 0.86)],
        "No fan on it: the one in the power supply draws the air.", parent="mainboard")  # fmt: skip
    add("ic_cpu", "Pentium MMX processor", [boards.processor(m, arts)], [slide(10, (0, 0, 42), 0.72, 0.8), slide(10, (-107, -165, 0), 0.8, 0.94), slide(10, (0, 0, -51), 0.94, 1)],
        "200 MHz, in Socket 7.", parent="mainboard")  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}


def inward(f):
    """Faces of the sheets that look into the case."""
    c, n = f.center, f.normal
    if abs(n.z) > 0.7:
        return (n.z < 0) == (c.z > 60) and 5 < c.z < 126
    if abs(n.y) > 0.7:
        return (n.y > 0) == (c.y < 60) and 33.5 < c.y - machine.UNIT[1] < 422.5
    return abs(n.x) > 0.7 and n.x * c.x < 0
