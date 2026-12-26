"""The Sun Fire V120 taken apart in the order of Sun's User's Guide, chapters 4 and 11. The closed model gives every outside part; this file
adds the inside of a server with one disk, one memory module of 512 MB, the slim CD-ROM drive and the PGX64 card. Sources, sizes and
estimates: v120.sources.md, "Inside".
"""

import openable as op
import pipeline as pl

from machines import merge, place
from machines import v120_board as board
from machines import v120_inart as inart
from machines import v120_units as unit

STEPS = ["Press the clips at both ends and pull off the bezel", "Pull out the two disk grilles, release the lever and slide out the disk", "Cut the tie-wrap and pull out the system configuration card", "Undo the captive screw, slide the lid back and lift it off", "Slide the CD-ROM drive out to the front",
         "Turn the retention bracket and pull the graphics card out of its slot", "Unplug and lift out the fans at the rear, fan 3 and its duct", "Undo two screws at the rear, slide the power supply forward and lift it out", "Unscrew the card reader and lift out the board behind the drive",
         "Lift out the memory module, the NVRAM, the heat sink and the processor", "Undo the 13 screws and the two SCSI pillars, slide the system board forward and lift it out"]  # fmt: skip


def open_art(a):
    return {"inside": inart.artwork(a)}


def open_kit(a, arts):
    from machines import v120 as server

    at = server.AT
    kit = server.build(a, arts)
    owner = kit["units"]
    old = op.closed(kit, "system")
    m = {q.name.split(".")[0]: q for q in pl.bpy.data.materials}
    m["inside"] = pl.material("v120inside", "#ffffff", 0.5, tex=f"{a}/v120_inside.png")
    m["violet"] = pl.material("violetduct", "#4a4a68", 0.5)
    was = {}
    for objs in old.values():
        place(objs, tuple(-v for v in at))
        for o in objs:
            o.data.transform(o.matrix_basis)
            o.matrix_basis.identity()
            was.setdefault(owner[o.name], []).append(o)
    parts = []

    def go(step, p0, p1, *v):
        return op.move(step, v, span=(p0, p1))

    def add(pid, name, new, motions, note, have=(), **kw):
        objs = [*have, *new]
        merge(objs, [(m["matt"], m["black"])])
        parts.append(op.Part(pid, name, place(objs, at), motions, note=note, **kw))

    big, mid, low = (1536, 1536), (768, 768), (256, 256)
    shell = [*was["case"], *was["back"]]
    add("chassis", "Chassis", unit.cage(m, arts, shell), [], "One rack unit high, 43.6 mm. Black plastic runners on its sides slide into the rack.", shell, ao=big)
    add("panel_bezel", "Bezel", [], [go(1, 0, 1, 0, -200, 0)], "The two lamps shine through it: green for running, amber for a fault.", was["bezel"], ao=mid)
    add("panel_grille_0", "Grille of disk bay 0", unit.grille(m, arts, 0), [go(2, 0.12, 0.24, 0, -30, 0), go(2, 0.26, 0.48, 424, 0, 0), go(2, 0.44, 0.52, 0, 0, -5.2)], "Its spring fingers keep radio noise inside.", ao=low)
    add("panel_grille_1", "Grille of disk bay 1", unit.grille(m, arts, 1), [go(2, 0, 0.12, 0, -30, 0), go(2, 0.12, 0.3, 310, 0, 0), go(2, 0.3, 0.4, 0, 14, -5.2)], "Behind it is room for a second disk.", ao=low)
    add("drive_disk", "Hard disk", unit.disk(m, arts), [go(2, 0.4, 0.62, 0, -192, 0), go(2, 0.62, 0.82, 295, 0, 0), go(2, 0.8, 1, 0, 200, 0), go(2, 0.94, 1, 0, 0, -8.2)], "36 GB, SCSI, 10 000 turns a minute. It can be changed while the server runs.", ao=mid)
    add("card_scc", "System configuration card", unit.scc(m, arts), [go(3, 0, 0.5, 0, -112, 0), go(3, 0.5, 0.8, -116, 0, 0), go(3, 0.8, 1, 0, 0, -30.1)], "A smart card that holds the host identity and the network address, so they can move to a spare server.")
    add("panel_lid", "Lid", unit.lid_inside(m, arts), [go(4, 0, 0.14, 0, 25, 0), go(4, 0.14, 0.4, 0, 0, 260), op.hinge(4, (at[0], at[1] + 20.5, at[2] + 43.6), (1, 0, 0), 82, span=(0.34, 0.62)), go(4, 0.5, 0.82, 0, 495, 0), go(4, 0.78, 1, 0, 0, -301.4)],
        "Sun's service label on its inside shows how to take every part out.", old["panel_lid"], ao=big)  # fmt: skip
    add("drive_cd", "CD-ROM drive", unit.optical(m, arts), [go(5, 0, 0.45, 0, -170, 0), go(5, 0.45, 0.75, -190, 0, 0), go(5, 0.72, 1, 0, 172, 0), go(5, 0.94, 1, 0, 0, -4.6)], "A slim drive as in a laptop. Many servers were sold without one.", was["cd"], ao=low)
    add("card_graphics", "PGX64 graphics card", board.card(m, arts), [go(6, 0, 0.2, 7.0, 0, 0), go(6, 0.2, 0.3, 0, -9, 0), go(6, 0.3, 0.55, 0, 0, 90), go(6, 0.45, 0.85, -212, 0, 0), go(6, 0.82, 1, 0, 0, -111.8)], "The server has no graphics of its own. This card, with an ATI Rage XL chip, gives it a picture.", was["card"], ao=mid)
    add("fan_rear", "Fans 1 and 2", unit.rear_fans(m, arts), [go(7, 0, 0.3, 0, 0, 80), go(7, 0.3, 0.75, 405, -40, 0), go(7, 0.7, 0.9, 0, 0, -80.8)], "They blow the air out at the rear.", ao=low)
    add("fan_3", "Fan 3", unit.fan3(m, arts), [go(7, 0.1, 0.35, 0, 0, 60), go(7, 0.35, 0.8, 480, 0, 0), go(7, 0.72, 0.88, 0, 160, 0), go(7, 0.85, 1, 0, 0, -73)], "It drives air through the duct to the processor.", ao=low)
    add("duct", "Air duct", unit.duct(m, arts), [go(7, 0.42, 0.62, 0, 0, 80), go(7, 0.6, 0.9, -402, 0, 0), go(7, 0.88, 1, 0, 0, -94.6)], "The rail on its left wall carries the free edge of a card.", ao=mid)
    add("block_support", "Support block", unit.support(m, arts), [go(8, 0, 0.2, 0, 0, 60), go(8, 0.2, 0.45, 296, 0, 0), go(8, 0.42, 0.55, 0, 0, -61.6)], "It holds down the edge of the system board.")
    add("psu", "Power supply", unit.supply(m, arts), [go(8, 0.4, 0.5, 0, -6.6, 0), go(8, 0.5, 0.7, 0, 0, 70), go(8, 0.68, 0.92, 184, 0, 0), go(8, 0.88, 1, 0, 0, -71.8)], "130 watts, made by Delta. Fan 4 at its front end cools it.", was["psu"], ao=mid)
    add("cable_reader", "Cable of the card reader", unit.reader_cable(m, arts), [go(9, 0, 0.25, 0, 0, 70), go(9, 0.25, 0.6, 602, -62, 0), go(9, 0.55, 0.75, 0, 0, -78)], "It also feeds the two lamps of the front.")
    add("card_reader", "Card reader and lamp board", unit.reader(m, arts), [go(9, 0.25, 0.45, 0, 0, 60), go(9, 0.42, 0.75, -190, 0, 0), go(9, 0.6, 0.85, 0, 120, 0), go(9, 0.82, 1, 0, 0, -82.4)], "It reads the system configuration card. The green and the amber lamp stand on it.", ao=low)
    add("paddleboard", "Paddleboard with its cable", unit.paddle(m, arts), [go(9, 0.35, 0.55, 0, 0, 80), go(9, 0.52, 0.85, 614, 0, 0), go(9, 0.82, 1, 0, 0, -81.6)], "The slim drive plugs into it without a cable of its own.")
    add("mainboard", "System board", board.board(m, arts), [go(11, 0, 0.2, 0, -7.4, 0), go(11, 0.2, 1, 0, 0, 130)], "Everything is on it: SCSI for the disks, two network ports and the lights-out management, which lets one switch the server on from afar.", was["board"], ao=big)
    add("ram", "Memory module", board.memory(m, arts), [go(10, 0, 0.15, -10.5, 0, 6.9), go(10, 0.15, 0.6, 0, 0, 66)], "512 MB. The four sockets lean over so that the module fits under the lid.", parent="mainboard")
    add("ic_nvram", "NVRAM", board.nvram(m, arts), [go(10, 0.15, 0.6, 0, 0, 52)], "Clock and settings, with a battery inside the chip.", parent="mainboard")
    add("heatsink", "Heat sink", board.heatsink(m, arts), [go(10, 0.2, 0.8, 0, 0, 78)], "Copper fins under a grey hood, open at both ends for the air of fan 3.", parent="mainboard", ao=low)
    add("ic_cpu", "UltraSPARC IIi processor", board.processor(m, arts), [go(10, 0.45, 1, 0, 0, 42)], "650 MHz, 64 bits, in a violet ceramic case.", parent="mainboard")
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
