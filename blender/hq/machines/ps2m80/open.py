"""IBM PS/2 Model 80 type 8580-071 taken apart: the closed model gives the case, the fronts and all that shows at the rear;
this file adds the insides and says how they move, in the order of the service manual's parts drawing. Fitted as sold
with a second diskette drive: disk adapter in slot 8, display adapter 8514/A in slot 6 (the slot with the video extension), two memory cards on the board, one 70 MB disk in the rear place.
Sources, sizes and estimates: sources.md, "Inside".
"""

import openable as op
import pipeline as pl

try:
    import bpy
except ImportError:  # the artwork stage runs without Blender
    bpy = None

from machines import place
from machines.ps2m80 import inart as ps2m80_inart
from machines.ps2m80 import boards as pcb
from machines.ps2m80.layout import AT

STEPS = ["Unlock the left cover, loosen its two screws and take it off", "Lift out the speaker and battery unit", "Pull off the drive fronts and the front panel", "Unplug the cables", "Slide the diskette drives out to the front",
         "Turn the four knobs, take the clamps and the hard disk off", "Pull the two adapters and the memory cards", "Take out the supports of the drives", "Take out the power supply", "Lift out the system board"]  # fmt: skip


def open_art(a):
    return ps2m80_inart.artwork(a)


def path(step, *moves):
    """Moves one after another within one step: (share of the step, (x, y, z))."""
    out, t, total = [], 0.0, sum(s for s, _ in moves)
    for s, by in moves:
        if any(by):
            out.append(op.move(step, by, (round(t / total, 3), round((t + s) / total, 3))))
        t += s
    return out


STAY = (0, 0, 0)


def open_kit(a, arts):
    import commodore as cbm

    from machines.ps2m80 import model as closed_machine
    from machines.ps2m80 import drives
    from machines.ps2m80 import inside
    from machines.ps2m80 import rear

    m = closed_machine.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/ps2m80_inside.png")
    m["cage"] = pl.material("cage", "#968e82", 0.5, 0.45)
    m["goldsteel"] = pl.material("goldsteel", "#d2cab4", 0.36, 0.5)
    m["disklid"] = pl.material("disklid", "#1b1b1d", 0.42)
    s = {
        n: [o for o in obs if not o.name.startswith("fill_")]
        for n, obs in closed_machine.pieces(m, arts).items()
        if n != "fills"
    }
    for o in list(bpy.data.objects):
        if o.name.startswith("fill_"):
            bpy.data.objects.remove(o)

    def of(group, *names):
        """The objects of a piece with these names, taken out of it."""
        got = [o for o in s[group] if o.name.split(".")[0] in names]
        s[group] = [o for o in s[group] if o not in got]
        return got

    inlet = of("rear", "inlet", "blade", "iecpin", "pin_iec")
    ports_ = of(
        "rear",
        "portplate",
        "mdring",
        "mdface",
        "dshell",
        "dface",
        "pin",
        "jack",
        "finger",
        "dinsert",
        "dbody",
        "contact",
    )
    print("[hq] rear left on the case:", sorted({o.name.split(".")[0] for o in s["rear"]}))
    bracket = [
        o
        for o in s["slots"]
        if o.name.split(".")[0] in ("slotcover", "thumb") and o.data.vertices[0].co.z > rear.slot_z(8) - 20.0
    ]
    s["slots"] = [o for o in s["slots"] if o not in bracket]
    parts = []

    def add(pid, name, objs, motions, note, **kw):
        place(objs, AT)
        cbm.swatch(objs, arts["swatch8"], m["plate"])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    def made(kit, name):
        """Bits stand on the desk frame already: back to the machine's, so that add() treats all alike."""
        return place([kit.make("bits_" + name, m["inside"])], tuple(-q for q in AT))

    def mixed(objs):
        return [o if not o.name.startswith("bits_") else place([o], tuple(-q for q in AT))[0] for o in objs]

    body = s["case"] + s["rear"] + s["slots"] + s["handle"] + s["feet"] + s["label"] + inside.front_frame(m, arts)
    add(
        "case",
        "Case",
        body + made(inside.case_fittings(arts), "case"),
        [],
        "The frame of the machine, rust red inside, with its carrying handle and turn-out feet.",
        ao=(2048, 2048),
    )
    add("cover", "Left cover", s["cover"], [op.hinge(1, (AT[0], 0, AT[2]), (0, 1, 0), -14, (0, 0.2)), *path(1, (0.2, STAY), (0.25, (-150, 0, 25)), (0.55, (-40, 520, -25))), op.hinge(1, (AT[0], 0, AT[2]), (0, 1, 0), 14, (0.55, 0.9))],
        "It has the lock, and two screws that a coin can turn.", ao=(1024, 1024))  # fmt: skip
    add(
        "panel_front",
        "Front panel",
        s["panel"],
        path(3, (0.35, STAY), (0.3, (0, -150, 0)), (0.35, (190, -20, 0))),
        "Snaps on to the frame. The badge sits below the plain front of the large drive space.",
        ao=(1024, 1024),
    )
    for i, q in enumerate("AB"):
        add(
            f"bezel_{q.lower()}",
            f"Front of diskette drive {q}",
            s[f"front{i}"],
            path(3, (0.3, (0, -46 - 14 * i, 0)), (0.7, STAY)),
            "Snaps into the front panel; the lamp shines through its window.",
            parent="panel_front",
            ao=(256, 256),
        )
    add(
        "speaker",
        "Speaker and battery unit",
        made(inside.speaker(m, arts), "speaker"),
        path(2, (0.4, (-130, 0, 0)), (0.6, (-40, -190, 0))),
        "The loudspeaker points to the slots in the front. The holder behind it takes the battery.",
        ao=(512, 512),
    )
    add(
        "battery",
        "Battery",
        made(inside.battery(arts), "battery"),
        path(2, (0.6, STAY), (0.4, (-52, 0, 0))),
        "Keeps the clock and the settings while the power is off.",
        parent="speaker",
    )
    add(
        "cable_power",
        "Disk power lead",
        made(drives.power_lead(arts), "power"),
        path(4, (0.24, (-104, 0, 0)), (0.3, (0, 0, 330)), (0.46, STAY)),
        "From plug P1 of the power supply to the hard disk.",
    )
    add(
        "cable_disk",
        "Hard disk ribbons",
        made(drives.disk_ribbons(arts), "ribbons"),
        path(4, (0.3, STAY), (0.3, (-130, 0, 0)), (0.4, (0, -150, 420))),
        "The wide one carries the control lines, the narrow one the data.",
    )
    add(
        "cable_diskette",
        "Diskette ribbon",
        made(drives.diskette_ribbon(arts), "fdribbon"),
        path(4, (0.2, STAY), (0.04, (-13, 0, 0)), (0.03, (0, 8, 0)), (0.28, (-157, 0, 0)), (0.45, (0, -168, 250))),
        "One ribbon serves both diskette drives.",
    )
    for i, q in enumerate("AB"):
        add(f"drive_{q.lower()}", f"Diskette drive {q}", s[f"drive{i}"] + made(drives.diskette(arts, i), f"fd{i}"), path(5, (0.1 * i + 0.01, STAY), (0.8, (0, -190 - 40 * i, 0)), (0.2 - 0.1 * i, STAY)),
            "1.44 MB on a 3.5-inch diskette." + ("" if not i else " The second drive was an option."), ao=(512, 512))  # fmt: skip
    add(
        "card_esdi",
        "ESDI disk adapter",
        bracket + made(pcb.adapter(arts), "esdi"),
        path(7, (0.1, (-12, -4, 0)), (0.5, (-218, 0, 0)), (0.4, STAY)),
        "Micro Channel card in slot 8. The blue handles are for the fingers.",
        ao=(1024, 512),
    )
    add(
        "card_8514",
        "Display adapter 8514/A",
        s["display_card"]
        + [
            o
            for i, kit in enumerate(pcb.display_adapter(arts, rear.CARD_SLOT, rear.CARD_PORT[0]))
            for o in made(kit, f"video{i}")
        ],
        path(7, (0.12, STAY), (0.1, (-12, -4, 0)), (0.5, (-268, 0, 0)), (0.28, STAY)),
        "Two boards, the upper one holds the picture memory. It gives the 8514 display its 1024 x 768 dots.",
        ao=(1024, 512),
    )
    for i, w in enumerate(("Upper", "Lower")):
        add(
            f"card_memory_{i + 1}",
            f"{w} memory card",
            made(pcb.memory(arts, i), f"mem{i}"),
            path(7, (0.35 + 0.1 * i, STAY), (0.55 - 0.1 * i, (-215 - 60 * i, 0, 0))),
            "1 MB in twelve metal-capped chips.",
        )
    add(
        "clamps",
        "Clamps with knobs",
        mixed(drives.clamps(m, arts)),
        path(6, (0.45, (-330, 0, 0)), (0.55, STAY)),
        "Four blue knobs hold the disks. They are turned by hand.",
        ao=(512, 512),
    )
    add(
        "disk",
        "70 MB hard disk",
        mixed(drives.disk(m, arts)),
        path(6, (0.35, STAY), (0.4, (-235, 0, 0)), (0.25, (0, -330, 0))),
        "A 5.25-inch ESDI drive. The place in front of it is free for a second one.",
        ao=(512, 512),
    )
    add(
        "support_diskette",
        "Diskette drive support",
        mixed(inside.cage(m, arts)),
        path(8, (0.5, (-190, 0, 0)), (0.5, STAY)),
        "Four screws hold it to the case.",
        ao=(512, 512),
    )
    add(
        "support_disk",
        "Hard disk support",
        mixed(drives.structure(m, arts)),
        path(8, (0.4, STAY), (0.6, (-215, 0, 0))),
        "Carries one or two disks beside the system board.",
        ao=(1024, 512),
    )
    add(
        "psu",
        "Power supply",
        s["switch"] + inlet + made(inside.psu(m, arts), "psu"),
        path(9, (0.1, (0, -5, 0)), (0.9, (-195, 0, 0))),
        "225 watts. It sets itself to the mains voltage, and the red switch is part of it.",
        ao=(1024, 1024),
    )
    add(
        "mainboard",
        "System board",
        ports_ + made(pcb.system_board(arts), "main"),
        path(10, (0.15, (0, -20, 0)), (0.85, (-172, 0, 0))),
        "Intel 386 at 16 MHz, an empty socket for the 387, eight Micro Channel slots and all the connectors at the rear.",
        ao=(1024, 1024),
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
