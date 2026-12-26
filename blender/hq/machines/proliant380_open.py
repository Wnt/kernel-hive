"""The first ProLiant DL380 taken apart in the order of Compaq's Setup and Installation Guide, chapter 3. The closed model gives every
outside part; this file adds the inside of a server as it left the factory: one Pentium III with its power module, one 128 MB memory module, the
Integrated Smart Array Controller, one supply, empty expansion slots. Sources, sizes and estimates: proliant380.sources.md, "Inside".
"""

import openable as op
import pipeline as pl

from machines import merge, place
from machines import proliant380_board as board
from machines import proliant380_inart as inart
from machines import proliant380_units as unit
from machines.proliant380_drives import PITCH

STEPS = ["Pull the lever and slide the power supply out of the rear", "Undo the three thumbscrews, slide the lid back and lift it off", "Loosen the two screws of the brace and lift out the riser board", "Unplug the cables",
         "Lift out the processor, its power module and the memory", "Slide the diskette drive back and lift it out", "Slide the CD-ROM drive and the bay covers out forward", "Swing out the levers and pull the four hard disks",
         "Lift out the fans, the disk backplane, the array card and the battery", "Undo the thumbscrew and lift out the system board"]  # fmt: skip

BOARD = ("shield", "flange", "hdshell", "hdface", "boardtab", "mdinsert")
PORTS = ("dface", "dshell", "dflange", "standoff", "rj", "jack", "md", "pin", "hole", "lamp", "socket", "nut", "hex")


def open_art(a):
    return {"inside": inart.artwork(a)}


def box(o):
    v = [p.co for p in o.data.vertices]
    return [(min(p[i] for p in v), max(p[i] for p in v)) for i in range(3)]


def sort(objs):
    """Objects of the closed server, in its own frame, by the part they leave with."""
    out = {
        n: [] for n in ("chassis", "board", "psu", "blank", "cd", "covers", "floppy", *(f"disk{i}" for i in range(4)))
    }
    for o in objs:
        n = o.name.split(".")[0]
        (x0, x1), (y0, y1), (z0, z1) = box(o)
        x, z = (x0 + x1) / 2, (z0 + z1) / 2
        key = "chassis"
        if (
            y1 < 200
            and n
            not in ("front", "seat", "knob", "knobseat", "handle", "logo", "name", "side", "rail", "rivet", "strip")
            or n == "strip"
            and y0 > 40
        ):
            if x0 > -208.5 and x1 < -81:
                key = f"disk{min(3, max(0, int((z - 7.6) / PITCH)))}"
            elif n == "cover":
                key = "covers"
            elif x0 > -63 and x1 < 82:
                key = "cd"
            elif x0 > 119 and x1 < 146:
                key = "floppy"
        elif y0 > 530 and n not in ("rear", "lip", "scsiplate", "sill", "sillend"):
            if (
                x1 < -148.5
                and z > 20
                and x0 > -214
                or n in ("arm", "bracket", "knuckle", "frame", "bolt", "d_lever")
                and x < -164
            ):
                key = "psu"
            elif x1 < -82 and z > 20:
                key = "blank"
            elif z1 < 39 and x0 > -80.5 and n not in ("cover", "wall", "pocket", "screw", "d_cross"):
                key = "board"
        out[key].append(o)
    return out


def materials(m, a):
    m["inside"] = pl.material("plinside", "#ffffff", 0.5, tex=f"{a}/pl_inside.png")
    return m


def open_kit(a, arts):
    from machines import proliant380 as server

    at = server.AT
    old = op.closed(server.build(a, arts), "system")
    m = materials({q.name.split(".")[0]: q for q in pl.bpy.data.materials}, a)
    arts = arts | {"xt": arts["inside"]}
    for objs in old.values():
        place(objs, tuple(-v for v in at))
        for o in objs:
            o.data.transform(o.matrix_basis)
            o.matrix_basis.identity()
    was = sort(old["system"])
    parts = []

    def go(step, p0, p1, *v):
        return op.move(step, v, span=(p0, p1))

    def swing(step, p0, p1, p, axis, deg):
        return op.hinge(step, tuple(p[i] + at[i] for i in range(3)), axis, deg, span=(p0, p1))

    def add(pid, name, new, motions, note, have=(), **kw):
        objs = [*have, *new]
        merge(objs, [(m["zinc"], m["galv"]), (m["matt"], m["black"])])
        parts.append(op.Part(pid, name, place(objs, at), motions, note=note, **kw))

    big, mid, low = (1024, 1024), (512, 512), (256, 256)
    add(
        "chassis",
        "Chassis",
        unit.cage(m, arts),
        [],
        "Three rack units high, 131 mm. The front plate carries the lamps and the power button.",
        was["chassis"],
        ao=(1536, 1536),
    )
    add("psu", "Power supply", unit.supply(m, arts), [go(1, 0, 0.42, 0, 300, 0), go(1, 0.42, 0.72, -190, 0, 0), go(1, 0.7, 1, 0, -160, -3.6)], "275 watts. It can be changed while the server runs if the second bay is filled too.", was["psu"], ao=mid)  # fmt: skip
    add("psu_blank", "Cover of the second supply bay", [], [go(1, 0.45, 0.6, 0, 74, 0), go(1, 0.6, 0.9, -180, 0, 0), go(1, 0.88, 1, 0, -74, -3.6)], "A second supply goes here, so that one may fail.", was["blank"], ao=low)  # fmt: skip
    add("panel_lid", "Lid", [], [go(2, 0, 0.18, 0, 25, 0), go(2, 0.18, 0.45, 0, 0, 260), go(2, 0.35, 0.72, 0, 612, 0), go(2, 0.68, 1, 0, 0, -374.5), swing(2, 0.6, 1, (0, 3, 129), (1, 0, 0), 82)], "One sheet of steel. It slides back an inch before it comes free.", old["panel_lid"], ao=big)  # fmt: skip
    add("riser", "Riser board with its brace", board.riser(m, arts), [go(3, 0, 0.35, 0, 0, 130), go(3, 0.33, 0.7, 292, 0, 0), go(3, 0.65, 0.84, 0, 0, -133.6), swing(3, 0.82, 1, (83, 0, 12), (0, 1, 0), -90)], "Four PCI slots, three of them 64 bits wide. The cards lie flat in it.", ao=mid)  # fmt: skip
    add("cable_scsi", "Disk cable", unit.cable_scsi(m, arts), [go(4, 0.3, 0.5, 0, 0, 128), go(4, 0.48, 0.8, 392, 0, 0), go(4, 0.65, 0.88, 0, 325, 0), go(4, 0.85, 1, 0, 0, -137.2)], "A ribbon cable cut into strands and tied together, so that air gets past it.")  # fmt: skip
    add("cable_media", "Cables of the CD-ROM and diskette drives", unit.cable_media(m, arts), [go(4, 0, 0.35, 0, 0, 232)], "One for each drive. They plug into the front edge of the system board.")  # fmt: skip
    add("cable_power", "Power cables", unit.cable_power(m, arts), [go(4, 0.2, 0.5, 0, 0, 125), go(4, 0.5, 0.8, -88, 100, 0), go(4, 0.8, 1, 0, 0, -26)], "From the two supply bays to the system board.")  # fmt: skip
    add("drive_diskette", "Diskette drive", unit.diskette(m, arts), [go(6, 0, 0.2, 0, 13, 0), go(6, 0.2, 0.5, 0, 0, 122), go(6, 0.5, 0.85, 306, 282, 0), go(6, 0.82, 1, 0, 0, -125.8)], "A 1.44 MB drive that stands on its side behind the front plate.", was["floppy"], ao=low)  # fmt: skip
    add("drive_cd", "CD-ROM drive", unit.cdrom(m, arts), [go(7, 0, 0.3, 0, -178, 0), go(7, 0.3, 0.55, 466, 0, 0), go(7, 0.5, 0.75, 0, 178, 0), go(7, 0.85, 1, 0, 0, -99)], "A slim drive in a frame of its own. One screw holds it.", was["cd"], ao=low)  # fmt: skip
    add("panel_media", "Covers of the middle bays", unit.trays(m), [go(7, 0.08, 0.38, 0, -178, -2.4), go(7, 0.38, 0.58, 466, 0, 0), go(7, 0.55, 0.82, 0, 322, 0)], "Behind them is room for a tape drive or for two more hot-plug disks.", was["covers"], ao=low)  # fmt: skip
    for i in range(4):
        add(f"drive_{i + 1}", f"Hard disk {i}", unit.disk(m, arts, i), [go(8, 0, 0.35, 0, -246, 0), go(8, 0.35, 0.65, -190 - 142 * (i > 1), 0, 0), go(8, 0.62, 0.88, 0, 250 + 224 * (i % 2), 0), go(8, 0.86, 1, 0, 0, -8.0 - PITCH * i)],
            "18.2 GB, Wide Ultra2 SCSI. Pulling the red tab swings the lever that frees it.", was[f"disk{i}"], ao=low)  # fmt: skip
    add("fan_disks", "Fan of the disks and supplies", unit.fan_drives(m, arts), [go(9, 0, 0.3, 0, 0, 135), go(9, 0.3, 0.6, -345, 0, 0), go(9, 0.5, 0.8, 0, 232, 0), go(9, 0.78, 1, 0, 0, -138)], "It draws air through the disks and blows it at the power supplies.", ao=low)  # fmt: skip
    add("fan_rear", "Processor fan", unit.fan_rear(m, arts), [go(9, 0.05, 0.35, 0, 0, 120), go(9, 0.35, 0.7, 400, -8, 0), go(9, 0.7, 1, 0, 0, -147)], "It sits behind the round grille of the rear.", ao=low)  # fmt: skip
    add("backplane", "Disk backplane", unit.backplane(m, arts), [go(9, 0.3, 0.7, 0, 0, 132)], "The disks plug straight into it.", ao=mid)  # fmt: skip
    add("mainboard", "System board", board.board(m, arts), [go(10, 0, 0.2, 0, -38, 0), go(10, 0.2, 0.8, 0, 0, 170), go(10, 0.6, 1, 0, 68, 0)], "Room for two processors and four memory modules. Graphics, network and the disk controller are on the board.", was["board"], ao=big)  # fmt: skip
    add("ic_cpu", "Pentium III processor", board.processor(m, arts), [go(5, 0, 0.6, 0, 0, 96)], "In a cartridge with its cache, under a heat sink without a fan. A second one fits beside it.", parent="mainboard")  # fmt: skip
    add("power_module", "Processor power module", board.module(m, arts), [go(5, 0.2, 0.7, 0, 0, 70)], "Makes the low voltage of the processor. Each processor needs its own.", parent="mainboard", ao=low)  # fmt: skip
    add("ram", "Memory module", board.memory(m, arts), [go(5, 0.4, 0.9, 0, 0, 64)], "128 MB of registered SDRAM for a 133 MHz bus, in socket 1 of 4.", parent="mainboard")  # fmt: skip
    add("card_array", "Smart Array memory card", board.array_card(m, arts), [go(9, 0.5, 0.75, 2.6, 0, 1.5), go(9, 0.7, 1, 0, 0, 44)], "Memory of the disk controller on the board, which joins the disks into one safe array.", parent="mainboard")  # fmt: skip
    add("battery", "Battery", board.battery(m, arts), [go(9, 0.6, 1, 0, 0, 38)], "Keeps the clock and the settings while the power is off.", parent="mainboard")  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
