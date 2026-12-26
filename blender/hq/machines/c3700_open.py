"""The hp workstation c3700 taken apart in the order of HP's service handbook, chapter 4. The closed model gives every outside part;
this file adds the inside of the machine on the photos: one PA-8700 processor, four memory modules on the board as photographed,
one graphics card, two disks, a DVD drive. Sources, sizes and estimates: c3700.sources.md, "Inside".
"""

import math

import openable as op
import pipeline as pl

from machines import c3700_board as board
from machines import c3700_cables as cables
from machines import c3700_inart as inart
from machines import c3700_layout as lay
from machines import c3700_units as unit
from machines import merge, place

STEPS = ["Press the two round buttons and swing the front panel off to the left", "Pull the two disks out to the front", "Undo the two thumbscrews at the rear, swing the left side panel out and unhook it", "Swing the power supply up, unplug it and lift it out",
         "Pull out the blue card holder, undo one screw and lift out the graphics card", "Lift out the air divider and the fan of the cards", "Unplug the grey cables and slide the DVD drive and the bay below it out to the front",
         "Take off the display with the power button, the memory fan and the memory", "Push out the rivets and lift out the two large fans", "Slide the system board forward and lift it out"]  # fmt: skip

PLATE = ("ioplate", "iolip", "cableclip", "p_signs", "signs", "rear", "rivet", "bezel")


def open_art(a):
    return {"inside": inart.artwork(a)}


def box(o):
    v = [p.co for p in o.data.vertices]
    return [(min(p[i] for p in v), max(p[i] for p in v)) for i in range(3)]


def sort(objs):
    """Objects of the closed machine, in its own frame, by the part they leave with."""
    out = {n: [] for n in ("chassis", "board", "card", "dvd", "display")}
    for o in objs:
        n = o.name.split(".")[0]
        (x0, x1), (y0, y1), (z0, z1) = box(o)
        key = "chassis"
        if y1 < 170 and x0 > lay.CD[0] - 2 and x1 < lay.CD[1] + 2 and z0 > lay.CD[2] - 2 and z1 < lay.CD[3] + 2:
            key = "dvd"
        elif y1 < 30 and z0 > 360 and x1 < 5:
            key = "display"
        elif (
            y0 > 440
            and x0 > 53
            and x1 < 98.6
            and z0 > 22
            and z1 < 287
            and n not in PLATE
            and not n.startswith(("p_", "d_", "fill"))
        ):
            key = "board"
        elif (
            y0 > 440
            and lay.CARD[0] - 3 < z0
            and z1 < lay.CARD[1] + 3
            and x0 > -16
            and n not in ("slotscrew", "bar", "cover", "coverbar", "numbers")
            and not n.startswith("p_slot")
        ):
            key = "card"
        out[key].append(o)
    return out


def again(a, deg, by, w, more):
    """Second turn about a vertical line. The player adds the shift of every hinge as if the part had not moved yet, so the line to
    give is not the one it turns about. a, deg: first hinge (x, y); by: moves after it; w, more: where it turns now and how far."""

    def rot(q, p):
        c, s = math.cos(math.radians(q)), math.sin(math.radians(q))
        return c * p[0] - s * p[1], s * p[0] + c * p[1]

    r1, r12 = rot(deg, a), rot(deg + more, a)
    q = rot(more, (a[0] + by[0] - w[0], a[1] + by[1] - w[1]))
    d = [w[i] + q[i] - r12[i] - by[i] - (a[i] - r1[i]) for i in (0, 1)]
    c, s = 1 - math.cos(math.radians(more)), math.sin(math.radians(more))
    n = c * c + s * s  # (I - R) p = d
    return (c * d[0] - s * d[1]) / n, (s * d[0] + c * d[1]) / n, 0


def open_kit(a, arts):
    from machines import c3700 as machine

    at = machine.AT
    old = op.closed(machine.build(a, arts), "system")
    m = {q.name.split(".")[0]: q for q in pl.bpy.data.materials}
    m["inside"] = pl.material("c37inside", "#ffffff", 0.5, tex=f"{a}/c37_inside.png")
    m["zinc"], m["psu"] = m["galv"], m["galv"]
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
        merge(objs, [(m["steel"], m["galv"])] if "steel" in m else [])
        parts.append(op.Part(pid, name, place(objs, at), motions, note=note, **kw))

    def swing2(step, p0, p1, first, deg, by, now, more):
        """Turns back or further about `now`; all in the machine's frame."""
        f, w = ((p[0] + at[0], p[1] + at[1]) for p in (first, now))
        return op.hinge(step, again(f, deg, by, w, more), (0, 0, 1), more, span=(p0, p1))

    big, mid, low = (1024, 1024), (512, 512), (256, 256)
    h = lay.HALF
    add(
        "chassis",
        "Chassis",
        unit.chassis(m, arts),
        [],
        "Top and right side are one piece of steel. Everything opens from the left.",
        was["chassis"],
        ao=(2048, 2048),
    )
    add("panel_front", "Front panel", [], [swing(1, 0, 0.45, (-h, 22, 0), (0, 0, 1), -92), go(1, 0.4, 0.7, 0, -270, 0), go(1, 0.65, 1, 285, 0, 0), swing2(1, 0.7, 1, (-h, 22), -92, (285, -270), (-h + 285, 22 - 270), 92)],
        "The slots let in the air that cools the whole machine.", old["panel_front"], ao=big)  # fmt: skip
    for i in range(2):
        add(f"drive_{i + 1}", f"Hard disk {i + 1}", unit.disk(m, arts, i), [go(2, 0.15 * i, 0.6 + 0.15 * i, 0, -226, 0), go(2, 0.7, 1, 76 * i, -74 * i, 0)],
            "18.2 GB, 10,000 turns a minute. One socket carries both power and data." if i == 0 else "The second bay. The two disks sit side by side in the bays numbered 5 and 6.", ao=low)  # fmt: skip
    add("panel_side", "Left side panel", [], [go(3, 0, 0.1, -14, 0, 0), swing(3, 0.1, 0.42, (-h, 22, 0), (0, 0, 1), 45), go(3, 0.42, 0.75, 0, 548, 0), swing2(3, 0.75, 1, (-h, 22), 45, (-14, 548), (-h - 14, 570), 45)], "Opening it while the machine runs switches the power off.", old["panel_side"], ao=big)  # fmt: skip
    add("psu", "Power supply", unit.supply(m, arts), [go(4, 0, 0.1, -16, 0, 0), go(4, 0.1, 0.15, 0, 0, 12), swing(4, 0.15, 0.4, (-108, 0, 221), (0, 1, 0), 90), go(4, 0.4, 0.5, -24, 0, 0), go(4, 0.5, 0.75, 0, 0, 333), go(4, 0.75, 1, 270, 0, 0)],
        "It covers the processor and the memory, so it swings up on its edge like a lid.", ao=mid)  # fmt: skip
    add(
        "cable_power",
        "Power cables",
        cables.cable_power(m, arts),
        [go(4, 0.72, 0.87, -340, 0, 0), go(4, 0.87, 1, -60, -330, -30)],
        "Two go to the system board, one to the disks.",
    )
    add(
        "retainer",
        "Card holder",
        unit.retainer(m, arts),
        [go(5, 0, 0.5, -480, 0, 0)],
        "It keeps the long cards from shaking loose. The two tabs say PULL.",
        ao=low,
    )
    add(
        "card_graphics",
        "Graphics card",
        board.card(m, arts),
        [go(5, 0.4, 0.55, 0, -9, 0), go(5, 0.55, 1, -410, 0, 0)],
        "With sockets for a digital and an analog display and for 3D glasses.",
        was["card"],
        ao=mid,
    )
    add(
        "divider",
        "Air divider",
        unit.divider(m, arts),
        [go(6, 0, 0.6, -200, 0, 0), go(6, 0.6, 1, 0, 0, 152)],
        "It parts the air for the cards from the air for the processor.",
        ao=mid,
    )
    add(
        "fan_cards",
        "Card fan with the loudspeaker",
        unit.card_fan(m, arts),
        [go(6, 0.2, 0.65, -250, 0, 0), go(6, 0.65, 1, 0, 0, 160)],
        "The loudspeaker sits on the front of the fan.",
        ao=low,
    )
    add(
        "cable_data",
        "Data cables",
        cables.cable_media(m, arts),
        [
            go(7, 0, 0.05, -12, 0, 0),
            go(7, 0.05, 0.1, 0, 0, 16),
            go(7, 0.1, 0.38, -358, 0, 0),
            go(7, 0.38, 0.7, 0, -290, 0),
        ],
        "Flat cables from the system board to the drives.",
    )
    add(
        "cable_disk",
        "Disk cable",
        cables.cable_disk(m, arts),
        [
            go(7, 0.02, 0.06, -12, 0, 0),
            go(7, 0.06, 0.1, 0, -8, 5),
            go(7, 0.1, 0.45, -338, 0, 0),
            go(7, 0.45, 0.8, 0, -340, 0),
        ],
        "Its wires are woven in pairs, so that they disturb each other less.",
    )
    add(
        "drive_dvd",
        "DVD drive",
        unit.dvd(m, arts),
        [go(7, 0.4, 1, 0, -262, 0)],
        "It slides out with its steel frame.",
        was["dvd"],
        ao=mid,
    )
    add(
        "bay_media",
        "Bay for a diskette drive",
        unit.media(m, arts),
        [go(7, 0.5, 0.85, 0, -250, 0), go(7, 0.85, 1, -170, 0, -20)],
        "Empty in this machine: two steel covers close it.",
        ao=low,
    )
    add(
        "display",
        "Display and power button",
        unit.display(m, arts),
        [go(8, 0, 0.5, 0, -170, 0)],
        "Two lines of 16 characters tell what the machine is doing, even before it has started.",
        was["display"],
        ao=low,
    )
    add(
        "fan_memory",
        "Memory fan",
        unit.memory_fan(m, arts),
        [go(8, 0.1, 0.55, -218, 0, 0), go(8, 0.55, 1, 0, -285, 0)],
        "It hangs on the disk cage and blows at the memory.",
        ao=low,
    )
    for i, (x, z) in enumerate(lay.FANS):
        add(f"fan_{('upper', 'lower')[i]}", f"System fan, {('upper', 'lower')[i]}", unit.fan(m, arts, x, z, f"bits_fan{i}"), [go(9, 0.1 * i, 0.2 + 0.1 * i, 0, -22, 0), go(9, 0.2 + 0.1 * i, 1, -500, 0, 0)],
            "120 mm wide. Together they draw the air from the front through the machine." if i == 0 else "Plastic rivets hold it to the rear plate.", ao=low)  # fmt: skip
    add(
        "mainboard",
        "System board",
        board.board(m, arts),
        [go(10, 0, 0.25, 0, -28, 0), go(10, 0.25, 0.3, 0, 0, 3), go(10, 0.3, 1, -330, 0, 0)],
        "It carries the rear sockets and six slots for cards.",
        was["board"],
        ao=big,
    )
    add(
        "ic_cpu",
        "Processor with its cooler",
        board.processor(m, arts),
        [go(10, 0.7, 1, -46, 0, 0)],
        "A PA-8700 at 750 MHz under a round cooler. HP changed it only together with the whole board.",
        parent="mainboard",
        ao=low,
    )
    add(
        "ram",
        "Memory modules",
        board.memory(m, arts),
        [go(8, 0.5, 1, -56, 0, 0)],
        "Four modules here. The board has room for eight, and a blue label tells the order.",
        parent="mainboard",
        ao=low,
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
