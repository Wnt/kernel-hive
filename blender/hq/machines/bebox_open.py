"""BeBox taken apart: a Dual603e-133 as in the machine the closed model follows. The closed model gives the case, the drive fronts
and all that shows at the rear; bebox_boards.py and bebox_units.py add what is under the cover. Sources: bebox.sources.md, "Inside".
"""

import math

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import bebox, bebox_inart, place
from machines import bebox_boards as boards
from machines import bebox_front as front
from machines import bebox_layout as lay
from machines import bebox_rear as rear
from machines import bebox_units as units

Y0 = bebox.SPOT[1]  # desk = model + Y0
STEPS = ["Undo the cover screws", "Slide the cover off to the front", "Unplug the cables", "Take out the hard disk and its shelf", "Slide the drives out", "Lift out the power supply",
         "Take out the display card, the LED board and the loudspeaker", "Take out the port board", "Take out the main board", "Lift off the heat sinks, memory and battery"]  # fmt: skip

MAIN = ("scsi", "scsiface", "latch", "latchear")
SHELL = ("dshell", "dface", "pin", "jack", "dbflange", "kbdring", "kbdface")
LEDS = ("ledboard", "ledpart", "led", "chip", "chipleads", "header", "button", "buttoncap", "boardscrew", "d_boardmark")
SUPPLY = ("psuplate", "psubox", "fan", "strut", "iec", "sel", "blade", "hub")


def open_art(a):
    return bebox_inart.artwork(a)


def base(o):
    return o.name.split(".")[0]


def span(o, i):
    q = [(o.matrix_world @ v.co)[i] - (Y0 if i == 1 else 0) for v in o.data.vertices]
    return min(q), max(q)


def sort_closed(objs):
    """The closed machine's body by part, from name and place."""
    out = {n: [] for n in ("chassis", "led", "psu", "psuscrews", "cd", "fd", "bezel", "io", "main", "card")}
    for o in objs:
        n = base(o)
        (x0, x1), (y0, y1), (z0, z1) = (span(o, i) for i in range(3))
        z = (z0 + z1) / 2
        if n.startswith("card_"):
            k = "card"
        elif y1 < 46 and n in LEDS:
            k = "led"
        elif y1 < 60 and z0 > 190 and n not in ("frontsheet",):
            k = "cd" if z > 236 else "fd"
        elif n in ("bezel", "d_word", "d_bemark") and z > 190 and y0 > 430:
            k = "bezel"
        elif y0 > 420 and x0 > 60 and (n in MAIN or n in SHELL):
            k = "main"
        elif (
            y0 > 430
            and 190 < z < 302
            and x1 < 61
            and n not in ("rearplate", "strip", "wall", "box", "shelf", "blank", "blankrib")
        ):
            k = "io"
        elif n in ("screw", "d_cross") and z0 > 300 and y0 > rear.YR - 0.3 and y1 < rear.YR + 4:
            k = "psuscrews" if min(abs(z - q) for q in (341.9, 361.9, 325.6)) > 1 else "psu"
        elif z0 > 300 and y0 > 300 and x1 < 64 and n not in ("rearplate", "strip", "wall", "topsheet"):
            k = "psu"
        else:
            k = "chassis"
        out[k].append(o)
    return out


def opened_case(m, objs):
    """Cuts that the closed model does not need: the lead slot of the supply, behind the sockets of the rear strip, in the side and in the front sheet."""

    def box(x, y, z):
        size = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
        return geo.box("c", size, ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2 + Y0, z[0]), None, 0)

    def tube(r, y0, y1, x, z, n):
        ring = [(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)]
        return geo.prism("c", ring, "y", y0 + Y0, y1 + Y0, None)

    yr = rear.YR
    for o in objs:
        n = base(o)
        mat = o.data.materials[0]
        if n == "rearplate":
            geo.cut(
                o,
                [
                    box((63.2, 96.0), (yr - 9, yr + 9), (205, 385.6)),
                    box((-96.6, 58.4), (yr - 9, yr + 9), (194.4, 299.4)),
                ],
                mat,
            )
        elif n == "strip":
            geo.cut(
                o, [box((70.4, 83.0), (450, 470), (232.4, 287.6)), box((74.0, 82.8), (450, 470), (293.6, 343.6))], mat
            )
        elif n == "frontsheet":
            geo.cut(o, [tube(38, 40, 60, 18, 152, 40), tube(24, 40, 60, units.SPX, units.SPZ, 32)], mat)
        elif n == "psuplate":  # its upper edge would run into the roof
            geo.cut(o, [box((-99, 99), (430, 450), (384.5, 399))], mat)
        elif n == "psubox":  # the slot that the leads come out of, open below
            geo.cut(o, [box((-13.9, 53.9), (299, 330), (299, 326))], m["void"])
        elif n == "sidesheet":
            cuts = [geo.prism("c", geo.rrect(65, 181, 3, 2, 139.5 + Y0, 114.5), "x", 90, 110, None)]
            cuts += [geo.prism("c", geo.rrect(38, 9, 2, 2, 81 + Y0, z), "x", 90, 110, None) for z in range(36, 200, 24)]
            geo.cut(o, cuts, mat)
    return objs


def opened_bays(objs):
    """The hidden inner faces of the pillars and bay sides run through the CD-ROM drive; open them at its height, so that the cover clears it."""
    for o in objs:
        if base(o) in ("bayside", "pillar"):
            box = geo.box("c", (149.2, 60, 43.3), (0, 20 + Y0, 237.2), None, 0)
            geo.cut(o, [box], o.data.materials[0])


def during(a, b, fn, *args):
    return fn(*args, span=(a, b))


def desk(objs):
    return place(objs, bebox.SPOT)


def open_kit(a, arts):
    old = op.closed(bebox.build(a, arts), "system")
    m = bebox.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/be_inside.png")
    own = sort_closed(old["system"])
    mv = op.move
    parts = []

    def add(pid, name, objs, motions, note="", **kw):
        cbm.swatch(objs, arts["swatch"], m["print"])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    add(
        "chassis",
        "Chassis",
        opened_case(m, own["chassis"]),
        [],
        "Sheet steel, with room for five ISA and three PCI cards.",
        ao=(1024, 1024),
    )
    opened_bays(old["panel_cover"])
    add("panel_cover", "Cover", old["panel_cover"], [during(0, 0.5, mv, 2, (0, -500, 0)), during(0.5, 0.75, mv, 2, (330, 0, 0)), during(0.75, 1, mv, 2, (0, 480, 0))],
        "Blue steel and the front moulding in one piece. The two light bars on the front show the load of the two processors.", ao=(1024, 1024))  # fmt: skip
    add(
        "screws_cover",
        "Cover screws",
        old["panel_screws"],
        [mv(1, (0, 40, 0))],
        "Two brass screws, turned with a coin.",
    )
    add("cable_scsi", "SCSI cable", desk(units.cable_scsi(m, arts)), [during(0.15, 0.25, mv, 3, (-24, 3, -6)), during(0.25, 0.29, mv, 3, (0, -3, -2)), during(0.29, 0.45, mv, 3, (-266, 0, 0)), during(0.45, 0.6, mv, 3, (-10, -500, -172.9))],
        "50 wires from the main board to the hard disk and the CD-ROM drive.")  # fmt: skip
    add(
        "cable_audio",
        "CD audio cable",
        desk(units.cable_audio(m, arts)),
        [during(0, 0.15, mv, 3, (-200, 0, 0)), during(0.15, 0.3, mv, 3, (110, -515, -140))],
        "Carries the sound of music CDs to the port board.",
    )
    add(
        "shelf",
        "Hard disk shelf",
        desk(units.shelf(m) + units.shelf_parts(m, arts)),
        [during(0, 0.45, mv, 4, (-240, 0, 0)), during(0.45, 1, mv, 4, (430, -20, 160))],
        "Hangs under the roof, above the drives.",
        ao=(512, 512),
    )
    add(
        "drive_disk",
        "Hard disk",
        desk(units.hard_disk(m, arts)),
        [during(0.45, 1, mv, 4, (0, 0, 70))],
        "A 3.5-inch SCSI drive, here a Quantum Fireball. Owners chose their own.",
        parent="shelf",
    )
    add(
        "drive_cd",
        "CD-ROM drive",
        own["cd"] + desk(units.cd_drive(m, arts)),
        [during(0, 0.6, mv, 5, (0, -330, 0)), during(0.6, 1, mv, 5, (150, 0, -120))],
        "On the SCSI bus.",
        ao=(512, 512),
    )
    add(
        "drive_floppy",
        "Diskette drive",
        own["fd"] + desk(units.floppy_drive(m, arts)),
        [during(0, 0.6, mv, 5, (0, -300, 0)), during(0.6, 1, mv, 5, (150, 0, -185))],
        "1.44 MB on a 3.5-inch diskette.",
        ao=(512, 512),
    )
    add(
        "cable_floppy",
        "Diskette drive cable",
        desk(units.cable_floppy(m, arts)),
        [
            during(0.55, 0.6, mv, 5, (-12, 10, 12)),
            during(0.6, 0.72, mv, 5, (-290, 0, 0)),
            during(0.72, 0.84, mv, 5, (-180, -350, -200)),
        ],
        "34 wires.",
    )
    add(
        "drive_cage",
        "Drive cage",
        desk(units.cage(m, arts)),
        [during(0.78, 0.9, mv, 5, (-230, 0, 0)), during(0.9, 1, mv, 5, (-60, -230, -150))],
        "The slots let each drive be set flush with the front.",
        ao=(512, 512),
    )
    add("psu", "Power supply", opened_case(m, own["psu"]) + desk(units.supply_front(m, arts)), [during(0.1, 0.25, mv, 6, (0, -12, 0)), during(0.25, 0.6, mv, 6, (-240, 0, 0)), during(0.6, 0.8, mv, 6, (0, 0, 195)), during(0.8, 1, mv, 6, (225, 20, 0))],
        "Its fan cools the whole machine.", ao=(512, 512))  # fmt: skip
    add("screws_psu", "Supply screws", own["psuscrews"], [during(0, 0.1, mv, 6, (0, 40, 0))], "Four at the rear.")
    add(
        "cable_power",
        "Power leads",
        desk(units.cable_power(m, arts)),
        [during(0.8, 1, mv, 3, (-14, 10, 0))],
        "Plugs P8 and P9 for the main board, and one for each drive in the bay.",
        parent="psu",
    )
    hx, hy, hz = units.HOLE
    add(
        "cable_power_disk",
        "Hard disk power lead",
        desk(units.cable_power_disk(m, arts)),
        [
            during(0.6, 0.7, mv, 3, (-10, 0, 0)),
            during(0.7, 0.8, op.hinge, 3, (hx - 20, hy + Y0, hz), (0, -1, 0), 50),
            during(0.7, 0.8, mv, 3, (2, 0, 0)),
        ],
        "5 volts on the red wire, 12 on the yellow.",
        parent="psu",
    )
    add(
        "cable_switch",
        "Mains switch lead",
        desk(units.cable_switch(m, arts)),
        [during(0.8, 1, mv, 3, (0, -14, 0))],
        "From the supply to the switch in the rear strip.",
        parent="psu",
    )
    cx, cy, cz = 40.0, 366.0 + Y0, 158.0
    add(
        "card_video",
        "Display card",
        [*own["card"], *desk([boards.video_card(m, arts)])],
        [
            during(0, 0.1, mv, 7, (-16, 0, 0)),
            during(0.1, 0.2, mv, 7, (0, -12, 0)),
            during(0.2, 0.55, mv, 7, (-324, 0, 0)),
            during(0.55, 1, op.hinge, 7, (cx, cy, cz), (1, 0, 0), -90),
            during(0.55, 1, mv, 7, (145, -8, 330)),
        ],
        "A PCI card with 2 MB of its own memory. The display plugs in here.",
    )
    add(
        "led_board",
        "LED board",
        own["led"] + desk(units.led_back(m, arts)),
        [during(0, 0.4, mv, 7, (0, -110, 0))],
        "Two rows of green lights, driven by the load of the processors.",
    )
    add(
        "speaker",
        "Loudspeaker",
        desk(units.speaker(m, arts)),
        [
            during(0.4, 0.55, mv, 7, (0, 24, 0)),
            during(0.55, 0.8, mv, 7, (-190, 0, 0)),
            during(0.8, 1, mv, 7, (0, -72, 0)),
        ],
        "Behind the front sheet.",
    )
    add(
        "panel_ports",
        "Port panel",
        own["bezel"],
        [
            during(0, 0.2, mv, 8, (0, 50, 0)),
            during(0.2, 0.6, mv, 8, (-330, 0, 0)),
            during(0.6, 1, mv, 8, (0, -20, 290)),
        ],
        "Plastic frame round the ports.",
    )
    add("io_board", "Port board", [*own["io"], *desk([boards.io_board(m, arts)])], [during(0.2, 0.3, mv, 8, (0, -14, 0)), during(0.3, 0.6, mv, 8, (-200, 0, 0)), during(0.6, 1, mv, 8, (-240, -20, 290))],
        "Four serial ports, two joystick ports, four MIDI ports, sound, and the 37-pin GeekPort for home-built electronics.")  # fmt: skip
    by, bz = 300 + Y0, 200
    main = [*own["main"], *desk([boards.main_board(m, arts)])]
    add("mainboard", "Main board", main, [during(0, 0.12, mv, 9, (0, -26, 4)), during(0.12, 0.6, mv, 9, (-360, 0, 0)), during(0.6, 1, op.hinge, 9, (lay.BX, by, bz), (0, 0, 1), 90), during(0.6, 1, mv, 9, (-130, -20, 90))],
        "Two PowerPC 603e processors at 133 MHz share this board.", ao=(1024, 1024))  # fmt: skip
    for i in (0, 1):
        add(
            f"heatsink_{i + 1}",
            f"Heat sink, CPU {i}",
            desk([boards.heat_sink(m, arts, i)]),
            [mv(10, (-60, 0, 0))],
            "Over a PowerPC 603e, which is soldered to the board.",
            parent="mainboard",
        )
    for i in range(0, lay.FITTED, 2):
        objs = desk([boards.memory(m, arts, i), boards.memory(m, arts, i + 1)])
        add(
            f"ram_{i // 2 + 1}",
            f"Memory modules, bank {i}/{i + 1}",
            objs,
            [mv(10, (-60, 0, 0))],
            "Two 72-pin modules. They work only in pairs.",
            parent="mainboard",
        )
    add(
        "battery",
        "Battery",
        desk([boards.battery(m, arts)]),
        [mv(10, (-40, 0, 0))],
        "Keeps the clock running.",
        parent="mainboard",
    )
    print("[hq] sorted", {k: sorted({base(o) for o in v}) for k, v in own.items()}, front.D)
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
