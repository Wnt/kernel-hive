"""ICL TeamServer Hi taken apart. Which units there are, where they sit and how the door moves comes from ICL's own drawings; the order of the
steps and the looks of most units are ESTIMATE (sources.md, "Inside"). The closed model gives everything that shows outside.

Nothing goes to the right further than the console table beside the cabinet allows; the parts end up in front, to the left and above."""

import commodore as cbm
import openable as op
import pipeline as pl

from machines import place
from machines.icl import inart as icl_inart, model as icl
from machines.icl import boards as brd
from machines.icl import inside as unit
from machines.icl import layout as lay

STEPS = ["Slide the front door down and swing it open", "Take off the door and the lower front", "Take off the top cover and the side panels", "Pull out the drives and the disks",
         "Take out the control board, the disk cage and the backplane", "Pull out the four cards", "Take out the main board", "Take out the fans and the power supply"]  # fmt: skip
CASE = ("upperfront", "panelface", "panelside", "lock", "keyhole", "d_key", "cap")


def open_art(a):
    return {"icl_inside": icl_inart.artwork(a)}


def middle(o):
    v = [p.co for p in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 - lay.AT[i] for i in range(3)]


def sort(obs):
    """The closed machine's `system` objects: the three drives and the rest."""
    out = {"cd": [], "tape": [], "fd": [], "chassis": []}
    for o in obs:
        x, y, z = middle(o)
        drive = (
            -40 < y < 130
            and abs(x - lay.BX) < 76
            and lay.BAYS[2] < z < lay.BAYS[0] + lay.BH
            and not o.name.startswith(CASE)
        )
        out["cd" if z > lay.BAYS[0] else "tape" if z > lay.BAYS[1] else "fd"].append(o) if drive else out[
            "chassis"
        ].append(o)
    return out


def open_kit(a, arts):
    c = op.closed(icl.build(a, arts, fold=False), "system")
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/icl_inside.png")
    art = arts["icl_inside"]
    for n, col in icl_inart.EXTRA.items():
        m[n] = pl.material(n, col, 0.5)
    m["pcbback"] = pl.material("pcbback", "#1e4e34", 0.5)
    ins = m | {"print": m["inside"]}
    patch = {k: v for k, v in art["patch"].items() if k in m}
    s = sort(c["system"])
    for o in s["chassis"]:  # the plinth is open above the supply
        if o.name.startswith("plinthtop"):
            op.geo.cut(o, place([op.geo.box("c", (250, 380, 10), (0, 415, lay.Z1 - 5), None, 0)], lay.AT))
    new = {
        "chassis": unit.chassis(m), "cd": unit.drive_box(m, 0), "tape": unit.drive_box(m, 1), "fd": unit.drive_box(m, 2), "disks": unit.disks(m), "cage": unit.cage(m),
        "back": brd.backplane(ins, art), "ccs": brd.control_board(ins, art), "vga": brd.adapter(ins, art, 7, "vga"), "scsi": brd.adapter(ins, art, 5, "scsi"),
        "mem": brd.memory_card(ins, art), "cpu": brd.cpu_card(ins, art), "main": brd.main_board(ins, art), "fan1": unit.fan(m, 0), "fan2": unit.fan(m, 1),
        "hatch": unit.hatch(m), "psu": unit.supply(m),
    }  # fmt: skip
    parts, y0 = [], lay.AT[1]
    for obs in new.values():
        place(obs, lay.AT)

    def mv(step, t0, t1, x=0, y=0, z=0):
        return op.move(step, (x, y, z), span=(t0, t1))

    def turn(step, t0, t1, at, deg, axis=(0, 0, 1)):
        return op.hinge(step, (at[0], at[1] + y0, at[2] + lay.AT[2]), axis, deg, span=(t0, t1))

    def add(pid, name, objs, motions, note="", ao=(512, 512), **kw):
        cbm.swatch(objs, patch, m["inside"])
        parts.append(op.Part(pid, name, objs, motions, note=note, ao=ao, **kw))

    x = lay.DOOR["x"]
    add(
        "chassis",
        "Cabinet",
        s["chassis"] + new["chassis"],
        [],
        "ICL's system software calls it the Intel H-series System Cabinet.",
        ao=(2048, 2048),
    )
    add("panel_door", "Front door", c["panel_door"],
        [mv(1, 0, 0.55, y=-6, z=lay.DROP), turn(1, 0.5, 1, (-x, -3, 0), -105), mv(2, 0, 0.35, x=-130), turn(2, 0.3, 0.9, (-x, -3, 0), 105), mv(2, 0.3, 1, x=-600, y=705, z=690)],
        "It slides down to give access to the drives, or swings open.", ao=(1024, 1024))  # fmt: skip
    add("panel_front", "Lower front", c["panel_front"], [mv(2, 0.3, 0.6, y=-260), mv(2, 0.55, 0.8, x=-420), mv(2, 0.7, 1, y=965, z=460)],
        "The holes let the cooling air in to the disks.", ao=(1024, 1024))  # fmt: skip
    add(
        "panel_top",
        "Top cover",
        c["panel_top"],
        [mv(3, 0, 0.4, z=420), mv(3, 0.35, 0.6, y=60, z=60)],
        "Its arch carries on the line of the door.",
        ao=(1024, 1024),
    )
    add(
        "panel_left",
        "Left side panel",
        c["panel_left"],
        [
            mv(3, 0.1, 0.45, x=-470),
            mv(3, 0.45, 0.65, y=575),
            mv(3, 0.5, 0.7, x=-300),
            turn(3, 0.7, 0.9, (-145, 340, 0), 90),
            mv(3, 0.88, 1, x=190),
        ],
        "Six small fasteners hold it.",
        ao=(1024, 1024),
    )
    add(
        "panel_right",
        "Right side panel",
        c["panel_right"],
        [
            mv(3, 0.1, 0.25, x=62),
            mv(3, 0.2, 0.55, z=780),
            mv(3, 0.5, 0.75, y=560),
            turn(3, 0.55, 0.8, (145, 340, 0), 90),
            mv(3, 0.75, 1, x=-20, z=-780),
        ],
        "All the boards are behind this side.",
        ao=(1024, 1024),
    )
    add(
        "drive_cd",
        "CD-ROM drive",
        s["cd"] + new["cd"],
        [mv(4, 0.2, 0.55, y=-330)],
        "The first of three places for exchangeable media.",
    )
    add(
        "drive_tape",
        "Tape drive",
        s["tape"] + new["tape"],
        [mv(4, 0.1, 0.42, y=-330), mv(4, 0.5, 0.65, z=-24)],
        "Tape cartridges carried the backup copies.",
    )
    add(
        "drive_floppy",
        "Diskette drive",
        s["fd"] + new["fd"],
        [mv(4, 0, 0.3, y=-330), mv(4, 0.32, 0.5, z=-48)],
        "For 3.5-inch diskettes.",
    )
    add(
        "drive_disks",
        "Four hard disks",
        new["disks"],
        [mv(4, 0.4, 0.65, y=-300), mv(4, 0.65, 1, x=-800, y=-130, z=-30)],
        "The cabinet has places for twelve.",
    )
    add("board_control", "Cabinet control board", new["ccs"], [mv(5, 0, 0.12, x=80), mv(5, 0.1, 0.3, y=-560), turn(5, 0.3, 0.42, (118, 100, 460), -90), mv(5, 0.3, 0.6, x=-990, y=200, z=150)],
        "It lets the system watch temperatures, fans, door and key switch.")  # fmt: skip
    add(
        "cage_disks",
        "Disk cage",
        new["cage"],
        [mv(5, 0.25, 0.5, y=-200), mv(5, 0.5, 0.75, x=-800)],
        "Three rows of four disks, all standing on edge.",
        ao=(1024, 1024),
    )
    add(
        "backplane",
        "Disk backplane",
        new["back"],
        [mv(5, 0.6, 0.72, y=-178), mv(5, 0.74, 0.9, x=-800), mv(5, 0.88, 1, y=230)],
        "It has one connector for each disk place, so the disks need no cables.",
        ao=(1024, 1024),
    )
    row = {
        "vga": ("card_graphics", "Graphics card", 0.14, -625, 330),
        "scsi": ("card_scsi", "Disk controller card", 0.0, -505, 330),
        "mem": ("ram_card", "Memory card", 0.26, -385, 390),
        "cpu": ("ic_cpu", "Processor card", 0.37, -265, 390),
    }
    notes = {
        "vga": "The display plugs in here.",
        "scsi": "It joins the disks to the main board.",
        "mem": "It holds up to eight more memory modules.",
        "cpu": "The processor has a card of its own, so that it can be changed for a faster one.",
    }
    for n, (pid, name, t, dx, dz) in row.items():
        py = {"vga": lay.EISA[7], "scsi": lay.EISA[5], "mem": 401, "cpu": 491}[n]
        yc = lay.BOARD_AT[1] + (py - 15) * lay.BPY
        add(
            pid,
            name,
            new[n],
            [
                mv(6, t, t + 0.12, x=152),
                mv(6, t + 0.12, t + 0.3, y=-(yc + 46)),
                mv(6, t + 0.3, t + 0.44, z=dz + 70),
                turn(6, t + 0.43, t + 0.54, (60, yc, 0), 180),
                mv(6, t + 0.42, t + 0.54, x=dx - 152),
                mv(6, t + 0.54, t + 0.63, y=180, z=-70),
            ],
            notes[n],
        )
    add("mainboard", "Main board", new["main"], [mv(7, 0, 0.45, x=-440), turn(7, 0.45, 0.85, (-10, 400, 340), -90), mv(7, 0.6, 1, x=-20, y=215)],
        "Eight slots for adapter cards, one for the memory card and one for the processor card. The sockets look upwards inside the cabinet.", ao=(1024, 1024))  # fmt: skip
    add(
        "fan_1",
        "Upper fan",
        new["fan1"],
        [mv(8, 0, 0.3, z=170)],
        "It draws air from the drives into the space at the top.",
    )
    add("fan_2", "Lower fan", new["fan2"], [mv(8, 0.05, 0.4, z=240)], "It draws the warm air up from the boards.")
    add(
        "hatch",
        "Floor over the power supply",
        new["hatch"],
        [mv(8, 0.1, 0.35, x=-300), mv(8, 0.3, 0.6, x=-130, y=-620, z=-125)],
        "The main board stands above it.",
    )
    add(
        "psu",
        "Power supply",
        new["psu"],
        [mv(8, 0.35, 0.5, z=130), mv(8, 0.5, 0.72, x=-300), mv(8, 0.7, 1, x=-130, y=-590, z=-126)],
        "It sits low in the foot of the cabinet.",
        ao=(1024, 512),
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
