"""The Indigo2 taken apart in the order of SGI's owner's guide 007-9096, chapters 2, 3, 5 and 8. The closed model gives every outside
part; this file adds the inside of the machine on the photos: R4600 processor module, XZ graphics on two boards, the Indigo2 Video
board, two disks and a CD-ROM drive. Sources, sizes and estimates: indigo2.sources.md, "Inside".
"""

import openable as op
import pipeline as pl

from machines import indigo2_boards as boards
from machines import indigo2_inart as inart
from machines import indigo2_inside as inside
from machines import indigo2_layout as lay
from machines import merge, place

STEPS = [
    "Tip the drive door down, press the catch at each end and pull the front bezel off",
    "Lift the top cover at the front, swing it up and take it off",
    "Press the yellow levers and slide the three drives out to the front",
    "Fold down the metal panel before the card slots",
    "Undo the small screws and pull out the video board, then the two graphics boards",
    "Loosen the two captive screws, push the drive tray back and lift it out",
    "Loosen six screws and lift out the processor module",
    "Unplug the flat cable and three power plugs, push the power supply forward and lift it out",
    "Pull up the backplane together with its fan",
    "Pull the processor board forward and lift it out",
]


def open_art(a):
    return {"inside": inart.artwork(a)}


def open_kit(a, arts):
    from machines import indigo2 as machine

    at = machine.AT
    old = op.closed(machine.build(a, arts), "system")
    m = {q.name.split(".")[0]: q for q in pl.bpy.data.materials}
    m["inside"] = pl.material("indinside", "#ffffff", 0.5, tex=f"{a}/ind_inside.png")
    m["zinc"] = pl.material("zinc", "#a0a4a3", 0.42, 0.4, normal=0.05, grain=a)
    arts = arts | {"xt": arts["inside"]}
    was = {}
    for o in (o for objs in old.values() for o in objs):
        place([o], tuple(-v for v in at))
        o.data.transform(o.matrix_basis)
        o.matrix_basis.identity()
        was.setdefault(o["unit"], []).append(o)
    parts = []

    def go(step, p0, p1, *v):
        return op.move(step, v, span=(p0, p1))

    def swing(step, p0, p1, p, axis, deg):
        return op.hinge(step, tuple(p[i] + at[i] for i in range(3)), axis, deg, span=(p0, p1))

    def add(pid, name, objs, motions, note, **kw):
        merge(objs, [])
        parts.append(op.Part(pid, name, place(objs, at), motions, note=note, **kw))

    big, mid, low = (1024, 1024), (512, 512), (256, 256)
    add(
        "chassis",
        "Chassis",
        was["base"] + was["chassis"] + inside.chassis(m, arts),
        [],
        "Air enters at the front and leaves through two fans: one behind the front left corner, one in the power supply.",
        ao=(2048, 2048),
    )
    add(
        "panel_bezel",
        "Front bezel",
        was["bezel"],
        [go(1, 0.4, 0.7, 0, -150, 0), go(1, 0.7, 1, -448, 0, 0)],
        "It carries the power button and closes the drive bays.",
        ao=big,
    )
    add(
        "door_front",
        "Drive door",
        was["door"],
        [swing(1, 0, 0.35, (0, *lay.HINGE), (1, 0, 0), 108)],
        "It hides the drives. Its ribs line up with those of the case.",
        parent="panel_bezel",
        ao=big,
    )
    add("panel_top", "Top cover", was["lid"], [go(2, 0, 0.3, 0, 0, 140), swing(2, 0.3, 0.7, (0, lay.B, lay.TOP), (1, 0, 0), -90), go(2, 0.5, 0.8, 0, 132, 0), go(2, 0.8, 1, 0, 0, -150)],
        "Top, both sides and the ribbed left corner are one moulding. It lifts off without a screwdriver.", ao=(2048, 2048))  # fmt: skip
    add(
        "drive_cd",
        "CD-ROM drive",
        was["cd"] + inside.cdrom(m, arts),
        [go(3, 0, 0.45, 0, -215, 0), go(3, 0.45, 0.7, 0, 0, 92), go(3, 0.75, 1, 166, 0, 0)],
        "It plugs into the plate behind it as it slides in.",
        ao=mid,
    )
    add(
        "drive_1",
        "Upper hard disk",
        inside.disk(m, arts, True),
        [go(3, 0.2, 0.7, 0, -262, 0), go(3, 0.7, 0.9, 0, 0, 50)],
        "2.1 GB. Disk and sled leave together, held by one yellow lever.",
        ao=low,
    )
    add(
        "drive_2",
        "Lower hard disk",
        inside.disk(m, arts, False),
        [go(3, 0.45, 1, 0, -262, 0)],
        "A taller and older kind of disk. This bay takes the disk that the system starts from.",
        ao=low,
    )
    add(
        "panel_side",
        "Side panel",
        inside.side(m, arts),
        [swing(4, 0, 1, (-219.0, 0, 17.5), (0, 1, 0), -90)],
        "It holds the ends of the boards. Two labels tell to LIFT.",
        ao=mid,
    )
    free = [go(5, 0, 0.1, 0, -8, 0), go(5, 0.1, 0.4, -140, 0, 0)]
    add(
        "card_video",
        "Indigo2 Video board",
        was["video"] + boards.slotboard(m, arts, "video"),
        [*free, go(5, 0.4, 0.6, 0, 0, 170), go(5, 0.6, 0.75, -50, 0, 0)],
        "It turns television pictures into digital ones and back.",
        ao=mid,
    )
    late = [go(5, 0.35, 0.45, 0, -8, 0), go(5, 0.45, 0.7, -140, 0, 0)]
    add(
        "card_vb2",
        "Graphics board VB2",
        was["vb2"] + boards.slotboard(m, arts, "vb2"),
        [*late, go(5, 0.7, 0.85, 0, 0, 85), go(5, 0.85, 1, -120, 0, 0)],
        "The picture memory and the converters that drive the display.",
        ao=mid,
    )
    add(
        "card_gr5",
        "Graphics board GR5",
        boards.slotboard(m, arts, "gr5"),
        [*late, go(5, 0.85, 1, -190, 0, 0)],
        "The geometry engines: they turn and light every triangle.",
        ao=mid,
    )
    add(
        "bay_cd",
        "Drive tray",
        inside.tray(m, arts),
        [go(6, 0, 0.2, 0, 1.5, 0), go(6, 0.2, 1, 0, 0, 262)],
        "The punched front lets cool air in to the processor right behind it.",
        ao=mid,
    )
    add(
        "ic_cpu",
        "Processor module",
        boards.module(m, arts),
        [go(7, 0, 1, 0, 0, 215)],
        "A MIPS R4600 under the black pins. Newer processors came as new modules for the same board.",
        ao=low,
    )
    add(
        "cable_disk",
        "Disk cable",
        inside.flat(m, arts),
        [go(8, 0, 0.35, 0, 0, 275)],
        "Copper lines in a brown plastic film, bent over the power supply.",
    )
    add(
        "psu",
        "Power supply",
        was["psu"] + inside.supply(m, arts) + inside.power(m, arts),
        [go(8, 0.35, 0.5, 0, -9, 0), go(8, 0.5, 1, 0, 0, 206)],
        "Its fan pulls the warm air out at the rear.",
        ao=mid,
    )
    add(
        "backplane",
        "Backplane and front fan",
        boards.backplane(m, arts),
        [go(9, 0, 1, 0, 0, 135)],
        "The long sockets take four boards. The gold wall also keeps the air of the cards apart.",
        ao=mid,
    )
    add("mainboard", "Processor board", was["main"] + boards.mainboard(m, arts), [go(10, 0, 0.12, 0, -35, 0), go(10, 0.12, 0.4, 0, 0, 107), go(10, 0.4, 0.8, 0, -410, 0), go(10, 0.8, 1, 0, 0, -58)],
        "Memory, network, disk bus, sound and every socket at the rear.", ao=big)  # fmt: skip
    add(
        "ram",
        "Memory modules",
        boards.memory(m, arts),
        [go(10, 0.85, 1, 0, 0, 34)],
        "Four at a time. The board has twelve sockets.",
        parent="mainboard",
        ao=low,
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
