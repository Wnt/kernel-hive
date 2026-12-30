"""Onyx rack taken apart: what is behind the doors and in the card cages. The closed model gives the rack, all its covers and
panels; this file adds the inside and sorts both into parts.

Set-up: the photographed rack, two card cages in use. Cage 1 (front): four air baffles, system controller and three power
boards. Cage 2 (rear): memory, processors, two I/O boards, video, InfiniteReality graphics. Cage 3 empty. Five disks.
Sources, sizes and estimates: sources.md, "Inside". y in the helpers is the depth from the front of the doors."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import place
from machines.onyx import inart as onyx_inart, model as onyx
from machines.onyx import boards as brd
from machines.onyx import cables
from machines.onyx import cage
from machines.onyx import layout as lay
from machines.onyx import units as unit

STEPS = ["Open the front doors", "Fold down the cover of card cage 1 and the lids of the disk boxes", "Pull out a disk sled and the power supplies",
         "Slide out the front blower", "Clear card cage 1", "Open the rear door", "Fold down the connector panel and the cover of card cage 3", "Unplug the cables from the boards and lay them on the connector panel",
         "Slide out the processors and the memory", "Slide out the graphics and I/O boards", "Slide out the rear blower"]  # fmt: skip
FOLD = {"black": "black", "edge": "zincdark", "white": "white", "gold": "gold", "red": "red", "box": "plate"}
Y0 = onyx.AT[1]


def open_art(a):
    return {"onyx_inside": onyx_inart.artwork(a)}


def middle(o):
    """Centre of an object's box in the rack's own frame: x, depth, z."""
    v = [p.co for p in o.data.vertices]
    c = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]
    return c[0], c[1] - Y0, c[2]


def size(o, i):
    v = [p.co[i] for p in o.data.vertices]
    return max(v) - min(v)


def cutter(x0, x1, y0, y1, z0, z1):
    return geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2 + Y0, z0), None, 0)


def sort(c):
    """The closed machine's objects by real part."""
    out = {k: [] for k in ("chassis", "front_blower", "rear_blower", "psu", "lid_1", "lid_2")}
    for o in [*c["system"], *c["doors"]]:  # "doors" keeps the frame halves of the hinges
        n = o.name.split(".")[0]
        x, y, z = middle(o)
        if n == "cage_middle":
            op.bpy.data.objects.remove(o)
        elif y < 160 and z > 1190 and n in ("blower_panel", "blower_door", "d_slots_front", "screw") and abs(x) < 222:
            out["front_blower"].append(o)
        elif n.startswith("rear_blower") or n == "d_slots":
            out["rear_blower"].append(o)
        else:
            out["chassis"].append(o)
    for i in (1, 2):
        z0, z1 = lay.BOXES[i]
        for o in c[f"panel_scsi_{i}"]:
            n = o.name.split(".")[0]
            if n.endswith("_ears"):  # the closed plate gets the mouth that its lid hides
                geo.cut(o, [cutter(-214.5, 209.5, 140, 160, z0 + 7.5, z1 - 8.5)])
                out["chassis"].append(o)
            elif n.endswith("_hole") or n == f"scsi_box_{i}":
                out["chassis"].append(o)
            else:
                out[f"lid_{i}"].append(o)
    for o in c["panel_power"]:
        x, y, z = middle(o)
        n = o.name.split(".")[0]
        own = n.startswith(("switcher_1", "switcher_2", "switcher_gap", "switcher_led", "pull_ring")) or (
            n in ("captive", "d_cross") and (y < 144.35 and -100 < x < 170 or -88 < x < 172 and 67 < z < 283)
        )
        if n == "power_supply" and size(o, 1) < 5:
            geo.cut(o, [cutter(-90, 34, 130, 160, 65, 285), cutter(46, 174, 130, 160, 65, 285)])
        out["psu" if own else "chassis"].append(o)
    out["chassis"] += [o for n, obs in c.items() if n.startswith("panel_side_") for o in obs]
    out["chassis"] += c["panel_top"] + c["panel_graphics_io"] + c["panel_main_io"] + c["panel_remote_control"]
    return out


def open_kit(a, arts):
    c = op.closed(onyx.build(a, arts, fold=False), "system", "doors")
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/onyx_inside.png", shine=f"{a}/onyx_inside_shine.png")
    art = arts["onyx_inside"]
    patch = {k: art["xt"]["patch"][v] for k, v in FOLD.items()}
    s = sort(c)
    mv, parts = op.move, []

    def add(pid, name, new, old=(), motions=(), note="", **kw):
        place(new, onyx.AT)
        obs = [*new, *old]
        cbm.swatch(obs, patch, m["inside"])
        parts.append(op.Part(pid, name, obs, list(motions), note=note, **kw))

    def turn(step, x, y, z, axis, deg, a=0, b=1):
        return op.hinge(step, (x, y + Y0, z), axis, deg, span=(a, b))

    def go(step, by, a=0, b=1):
        return mv(step, by, span=(a, b))

    UP, X = (0, 0, 1), (1, 0, 0)
    big, mid = (1024, 1024), (512, 512)
    wall = cage.wall(m, geo)
    first, *rest = lay.DRIVES
    inner = (
        cage.rails(m, art)
        + wall
        + unit.scsi_box(m, art, 1)
        + unit.scsi_box(m, art, 2)
        + unit.power_bay(m, art)
        + [o for q in rest for o in unit.sled(m, art, *q)]
    )
    add(
        "chassis",
        "Rack",
        inner,
        s["chassis"],
        note="Three card cages: one is reached from the front, two from the rear.",
        ao=(2048, 2048),
    )
    add(
        "panel_door_upper",
        "Upper front door",
        [],
        c["panel_door_upper"],
        [turn(1, -342, 144.5, 0, UP, -110, 0, 0.8)],
        ao=big,
        note="Black plastic. Behind it are the front blower and the cover of card cage 1.",
    )
    add("panel_door_lower", "Lower front door", [], c["panel_door_lower"], [turn(1, -342, 144.5, 0, UP, -110, 0.2, 1)],
        "The purple band, the display and the system controller behind them travel with the door.", ao=big)  # fmt: skip
    add(
        "panel_cage1_cover",
        "Cover of card cage 1",
        [],
        c["panel_cage1_cover"],
        [turn(2, 0, 147, 747, X, 92, 0, 0.7)],
        ao=mid,
        note="It folds down on its lower edge. Behind it are the power boards and the air baffles.",
    )
    for i in (1, 2):
        add(f"panel_scsi_{i}", ("Lid of the upper disk box", "Lid of the lower disk box")[i - 1], [], s[f"lid_{i}"],
            [turn(2, 0, 145, lay.BOXES[i][0] + 2.6, X, 95, 0.15 * i, 0.7 + 0.15 * i)], ("It folds down. The box has eight bays for disks, and one holds a disk.", "It folds down. Four of the eight bays in this box hold disks.")[i - 1], ao=mid)  # fmt: skip
    add("drive_sled", "Disk sled", unit.sled(m, art, *first, loose=True), (), [go(3, (0, -470, 0), 0, 0.4), go(3, (760, 0, 0), 0.4, 0.8), go(3, (0, 0, -160), 0.75, 1), turn(3, -187, 300, 0, UP, -65, 0.55, 1)],
        "The disk plugs into the backplane through a small adapter board on its sled.")  # fmt: skip
    add("psu", "Offline switchers", unit.switcher(m, art, -96, 40) + unit.switcher(m, art, 41.5, 180), s["psu"], [go(3, (0, -500, 0), 0.1, 0.5), go(3, (640, 0, 0), 0.5, 1)],
        "They turn the mains into 48 volts for the whole rack.", ao=mid)  # fmt: skip
    add(
        "panel_blower_front",
        "Front blower panel",
        [],
        s["front_blower"],
        [go(4, (0, -800, 0), 0, 0.3), go(4, (-1010, 0, 0), 0.3, 0.55), go(4, (0, 700, -1155), 0.55, 0.85)],
        ao=mid,
        note="Plain sheet at the top of the rack. The front blower is behind it.",
    )
    add("fan_1", "Front blower", unit.blower(m, art, 1), (), [go(4, (0, -640, 0), 0.3, 0.7), go(4, (900, 120, 110), 0.7, 1), turn(4, 0, 395, 1290, X, -75, 0.72, 1)],
        "An 11 inch rotor. The two blowers draw the air up through the disks and the card cages.", ao=mid)  # fmt: skip
    add("baffles", "Air baffles", cage.baffles(m, art), (), [go(5, (0, -520, 0), 0.4, 0.65), go(5, (440, 0, 0), 0.65, 0.85), go(5, (0, 0, -140), 0.84, 1)],
        "Black boxes fill the empty slots, so that the air goes where the boards are.", ao=mid)  # fmt: skip
    add("power_boards", "Power boards", cage.power_boards(m, art), (),
        [go(5, (0, -520, 0), 0, 0.3), go(5, (1010, 0, 0), 0.3, 0.6), go(5, (0, 60, -140), 0.6, 0.8), turn(5, -98, 435, 0, UP, -50, 0.5, 0.75)],
        "Three turn 48 volts into the voltages of the circuit boards, the fourth watches over the rack.", ao=mid)  # fmt: skip
    add(
        "midplane",
        "Midplane",
        cage.midplane(m, art),
        note="Boards plug into it from both sides, so the rack holds twice as many.",
    )
    add("panel_rear_door", "Rear door", [], c["panel_rear_door"], [turn(6, 343, 1182, 0, UP, -110)], ao=big, note="Behind it are card cages 2 and 3 with the sockets for all cables.")
    add(
        "panel_cage2_io",
        "Connector panel of card cage 2",
        unit.panel_back(m, art) + cables.heap(m, art),
        c["panel_cage2_io"],
        [turn(7, 0, 1125, 747, X, -98, 0, 0.8)],
        ao=mid,
        note="Sockets for SCSI, serial lines and video. It folds down with the cables still attached.",
    )
    add(
        "cable_sleeves",
        "Wrapped cables and ribbons",
        cables.plugs(m, art),
        (),
        [go(8, (0, 390, 0), 0, 0.45), go(8, (30, 0, -263), 0.45, 1), turn(8, 0, 1072, 1000, X, 82, 0.4, 0.95)],
        "They join the boards to the connector panel.",
    )
    add(
        "panel_cage3_cover",
        "Cover of card cage 3",
        unit.cover_back(m, art, 203, 602),
        c["panel_cage3_cover"],
        [turn(7, 0, 1125, 199, X, -88, 0.2, 1)],
        ao=mid,
        note="A blank cover that folds down. The third card cage of this rack is empty.",
    )
    add(
        "other_boards",
        "What stays in card cage 2",
        brd.others(m, art) + cage.rear_baffles(m, art),
        note="A second I/O board, a video board and three air baffles.",
        ao=mid,
    )

    def out(step, slot, col, row, a, b):
        """A board leaves backwards over the panel, rises over the cords, passes the rack on its left side and turns its parts to the front."""
        x, q, up = lay.slot_x(slot), (b - a), 182
        return [go(step, (0, 580, 0), a, a + 0.3 * q), go(step, (0, 0, up), a + 0.3 * q, a + 0.42 * q), go(step, (-1060 - 430 * col - x, 0, 0), a + 0.42 * q, a + 0.7 * q),
                turn(step, x, 863, 0, UP, 90, a + 0.55 * q, a + 0.78 * q), go(step, (0, -1390, 400 - 400 * row - up), a + 0.7 * q, b)]  # fmt: skip

    add(
        "ic_cpu",
        "IP25 processor board",
        brd.processors(m, art),
        (),
        out(9, 5, 0, 0, 0, 0.7),
        "Four R10000 processors, one under each bright heat sink.",
    )
    add(
        "ram_1",
        "MC3 memory board",
        brd.memory(m, art),
        (),
        out(9, 1, 1, 0, 0.3, 1),
        "Thirty-two sockets for memory modules.",
    )
    for pid, name, objs, slot, col, row, a0, note in (
        (
            "card_dg4",
            "DG4 display generator",
            brd.graphics(m, art, "dg4", 21),
            21,
            1,
            2,
            0.0,
            "It turns the finished picture into the signal for the screens.",
        ),
        (
            "card_rm6",
            "RM6 raster manager",
            brd.graphics(m, art, "rm6", 17),
            17,
            0,
            2,
            0.15,
            "It fills the triangles with colour and texture.",
        ),
        (
            "card_ge12",
            "GE12 geometry engine",
            brd.graphics(m, art, "ge12", 16),
            16,
            0,
            1,
            0.3,
            "It places and lights the corners of every triangle.",
        ),
        (
            "card_io4",
            "IO4 input and output board",
            brd.in_out(m, art),
            11,
            1,
            1,
            0.45,
            "Smaller boards ride on it, for more SCSI and for the VME bus.",
        ),
    ):
        add(pid, name, objs, (), out(10, slot, col, row, a0, a0 + 0.55), note)
    add(
        "panel_blower_rear",
        "Rear blower panel",
        [],
        s["rear_blower"],
        [
            go(11, (0, 330, 0), 0, 0.15),
            go(11, (-1465, 0, 0), 0.15, 0.4),
            go(11, (0, 0, -1155), 0.4, 0.65),
            go(11, (0, -1420, 0), 0.65, 1),
        ],
        ao=mid,
        note="Plain sheet at the top of the rear. The rear blower is behind it.",
    )
    add("fan_2", "Rear blower", unit.blower(m, art, 2), (), [go(11, (0, 640, 0), 0.3, 0.45), go(11, (0, 0, 505), 0.45, 0.58), go(11, (1345, 0, 0), 0.56, 0.72), go(11, (0, -1650, 0), 0.72, 0.9), go(11, (0, 0, -395), 0.88, 1), turn(11, 0, 885, 1290, X, -75, 0.84, 1)], ao=mid, note="The same blower as in front. It stands above the rear card cage.")  # fmt: skip
    wires = cables.loose()
    for sx in (-1, 1):  # cords that hold the two covers level
        for q, y0, z0, pid, y1, z1 in (
            (212, 190, 932, "panel_cage1_cover", 151, 1000),
            (220, 1113.5, 925, "panel_cage2_io", 1119, 1114),
        ):
            n = 1 if y0 < 600 else -1
            wires.append({"wires": ["#70603e"], "r": 1.1, "reach": [6, 6], "a": op.end("chassis", (sx * q, y0 + Y0, z0), (0, -n, 0), (0, 0, 1.5)),
                           "b": op.end(pid, (sx * q, y1 + Y0, z1), (0, n, 0), (0, 0, 1.5))})  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "doors"], "at": (0, 0, 0), "cables": wires}
