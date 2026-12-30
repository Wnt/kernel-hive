"""The p5 550Q taken apart: what is behind the door and under the covers. The closed model gives every cover, the fronts of all drives and
the rear; this file adds the rest. Fitted: one processor card with its regulator and the filler of the second, one graphics card, four disks and the filler
of the second four, tape, slim DVD, two supplies, four fans. The order is that of IBM's service pages for the stand-alone machine.
Sources, sizes and estimates: sources.md, "Inside"."""

import math

import commodore as cbm
import openable as op
import pipeline as pl

from machines.p5550q import art as p5550q_art, inart as p5550q_inart, model as p5550q
from machines.p5550q import boards as brd
from machines.p5550q import cards as card
from machines.p5550q import drives as drv
from machines.p5550q import layout as lay
from machines.p5550q import live
from machines.p5550q import units as unit

STEPS = ["Open the front door", "Take off the front cover, slide off the side cover", "Pull out the disks and the drives", "Pull out the fans",
         "Unlatch the power supplies", "Pull out the processor card and its neighbour", "Take out the graphics card and the dividers",
         "Take out the card support and the disk backplane", "Swing the system board out"]  # fmt: skip


OUT = -600.0  # the supplies stand so far to the left that the system board swings out behind them
AZIMUTH = math.radians(41.0)  # the open view looks from the front left: removed cards turn their faces to it
RIGHT = (math.cos(AZIMUTH), -math.sin(AZIMUTH), 0.0)  # of that view
TOWARDS = (-math.sin(AZIMUTH), -math.cos(AZIMUTH), 0.0)


def spot(across, depth, z):
    """A place in the open view: mm to the right of the machine's middle, mm away from the eye, height."""
    return (RIGHT[0] * across - TOWARDS[0] * depth, RIGHT[1] * across - TOWARDS[1] * depth, z)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def shown(step, at, side, front, tilt, span):
    """Turn about `at` after which the direction `side` of a part points to the right of the view and `front` to the eye, `tilt` degrees up."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    n = (TOWARDS[0] * c, TOWARDS[1] * c, s)
    src, dst = (side, cross(front, side), front), (RIGHT, cross(n, RIGHT), n)
    r = [[sum(d[i] * q[j] for d, q in zip(dst, src, strict=True)) for j in range(3)] for i in range(3)]
    ang = math.acos(max(-1.0, min(1.0, (r[0][0] + r[1][1] + r[2][2] - 1) / 2)))
    axis = (r[2][1] - r[1][2], r[0][2] - r[2][0], r[1][0] - r[0][1])
    if math.hypot(*axis) < 1e-6:
        axis = (0, 0, 1)
    size = math.hypot(*axis)
    return op.hinge(step, at, tuple(q / size for q in axis), math.degrees(ang), span)


def out_and_show(step, at, pulls, goal, side, front, tilt, turn, rest):
    """Motions of a card: the pulls ((a, b), by) that free it, then a turn and the way to its place in the open view."""
    by = [goal[i] - at[i] - sum(q[1][i] for q in pulls) for i in range(3)]
    return [
        *[op.move(step, q[1], span=q[0]) for q in pulls],
        shown(step, at, side, front, tilt, turn),
        op.move(step, by, span=rest),
    ]


def open_art(a):
    return {"p5_inside": p5550q_inart.artwork(a)}


def go(a, b, step, by):
    return op.move(step, by, span=(a, b))


def open_kit(a, arts):
    p = {k: [o for o in v if not o.name.startswith("fill_")] for k, v in p5550q.shut(p5550q.materials(a), arts).items()}
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material("inside", "#ffffff", 0.48, tex=f"{a}/p5_inside.png")
    art = arts["p5_inside"]
    patch = {n: art["xt"]["patch"]["p_" + n] for n in p5550q_art.PAINT}
    pins = [o for o in p["door"] if o.name.startswith("hingepin")]
    parts = []

    def add(pid, name, objs, motions, note, **kw):
        for o in objs:
            if "control" in o:
                del o["control"]
        cbm.swatch(objs, patch, m["inside"])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    big, mid, low = (1024, 1024), (512, 512), (256, 256)
    add("chassis", "Cabinet and chassis", [*unit.chassis(m, art), *unit.rear_wall(p["wall"]), *p["covers"], *p["blanks"], *p["plugs"]], [],
        "The machine for a rack, turned on its side: in a rack the left side is the top.", ao=(2048, 2048))  # fmt: skip
    add("panel_door", "Front door", [o for o in p["door"] if o not in pins], [op.hinge(1, live.HINGES[live.DOORNAME], (0, 0, 1), 112)],
        "It hangs on the right. Behind it are the drives, the disks and the operator panel.", ao=big)  # fmt: skip
    add("panel_front", "Front cover", [*p["front"], *pins],
        [go(0, 0.15, 2, (0, -75, 0)), go(0.15, 0.3, 2, (-460, -20, 0)), go(0.3, 0.62, 2, (-98, 1148, -4)), op.hinge(2, (0, -316, 0), (0, 0, 1), -41, span=(0.3, 0.62))],
        "Two blue slides at its upper corners hold it.", ao=big)  # fmt: skip
    add("panel_side", "Side cover", [*p["side"], *unit.cover_inside(m, art)],
        [go(0.62, 0.68, 2, (0, 24, 0)), go(0.68, 0.8, 2, (-90, 0, 0)), go(0.8, 1, 2, (100, 700, 0)), op.hinge(2, (-100.5, 12, 0), (0, 0, 1), -62, span=(0.85, 1))],
        "The only cover that has to come off. Two thumbscrews hold it at the rear.", ao=big)  # fmt: skip
    for i in range(4):
        add(f"drive_disk_{i + 1}", f"Disk {i + 1}", [*split(p["disks"], i), *drv.disk(m, art, i)],
            [go(0.08 * i, 0.4 + 0.08 * i, 3, (0, -200 - 26 * (3 - i), 0))], ("73.4 GB at 15 000 turns a minute.", "It can be changed while the machine runs.", "", "")[i] or "Same disk as the first.", ao=low)  # fmt: skip
    add("filler_disks", "Filler for four more disks", [*p["bigfiller"], *drv.filler_back(m, art)], [go(0.3, 0.7, 3, (0, -150, 0))],
        "A second set of four disks was an option.", ao=low)  # fmt: skip
    add("drive_tape", "Tape drive", [*p["tape"], *drv.tape(m, art)], [go(0.2, 0.55, 3, (0, -240, 0)), go(0.55, 0.9, 3, (-150, -10, 80))],
        "A half-height drive for backups, standing on its edge.", ao=low)  # fmt: skip
    add("drive_dvd", "Slim DVD drive", [*p["tray"], *drv.dvd(m, art)], [go(0.1, 0.4, 3, (0, -190, 0)), go(0.75, 1, 3, (-10, -30, 90))],
        "The same kind of drive as in a laptop.", ao=low)  # fmt: skip
    add("filler_slim", "Slim drive filler", [*p["slim"], *drv.slim(m, art)], [go(0.1, 0.5, 3, (0, -130, 0)), go(0.5, 0.9, 3, (60, -20, 40))],
        "Place of a second slim drive.")  # fmt: skip
    add("control_panel", "Operator panel", [*p["panel"], *drv.panel_back(m, art)], [go(0.5, 0.75, 3, (0, -120, 0)), go(0.75, 1, 3, (0, 0, 110))],
        "The display shows progress and fault codes in two lines.", ao=low)  # fmt: skip

    def fan_out(name, across, a, b):
        y, z = lay.FANS[name]
        return out_and_show(
            4,
            (0, y, z),
            [((a, b), (-220, 0, 0))],
            spot(across, -430, 61),
            (0.866, -0.5, 0),
            (-0.5, -0.866, 0),
            0,
            (b, 1),
            (b, 1),
        )

    add("fan_cpu", "Processor fan", drv.fan(m, art, "cpu"), fan_out("cpu", 45, 0, 0.5),
        "It pushes the air past the heat sinks to the rear.", ao=low)  # fmt: skip
    add("fan_pci_1", "PCI fan 1", drv.fan(m, art, "pci_a"), fan_out("pci_a", -85, 0.1, 0.6),
        "Two fans stand one behind the other: if one fails, the other goes on.", ao=low)  # fmt: skip
    add("fan_pci_2", "PCI fan 2", drv.fan(m, art, "pci_b"), fan_out("pci_b", -215, 0.2, 0.7),
        "The colour of the latches means that a fan may be changed while the machine runs.", ao=low)  # fmt: skip
    add(
        "fan_rear",
        "Rear fan",
        drv.fan(m, art, "rear"),
        fan_out("rear", -345, 0.3, 0.75),
        "The second fan of the processors: it pulls the air out.",
        ao=low,
    )
    for i, by in enumerate((-327, -319)):
        add(f"psu_{i + 1}", f"Power supply {i + 1}", [*sort_supply(p["supplies"], i), *drv.supply(m, art, i)], [go(0.35 - 0.35 * i, 0.8 - 0.35 * i, 5, (OUT, 0, 0)), go(0.8 - 0.35 * i, 1 - 0.3 * i, 5, (0, 0, by))],
            ("It feeds the whole machine and has two fans of its own.", "The second one is a spare: one is enough to run the machine.")[i], ao=mid)  # fmt: skip
    add("ic_cpu", "Processor card", card.cpu_card(m, art), out_and_show(6, (9, 93.5, 270), [((0, 0.35), (-330, 0, 0))], spot(-75, -430, 315), (0, 1, 0), (0, 0, 1), 46, (0.4, 0.62), (0.35, 0.7)),
        "A quad-core module of two POWER5+ chips under copper heat sinks, with four memory modules and room for four more.", ao=big)  # fmt: skip
    add("vrm_cpu", "1.2 V regulator card", card.regulator(m, art), out_and_show(6, (48, 145, 295), [((0.62, 0.8), (-240, 0, 0))], spot(-440, 30, 560), (0, 1, 0), (0, 0, 1), 14, (0.8, 1), (0.8, 1)),
        "It turns 12 volts into the 1.2 volts of the processors. Each processor card has one of its own.", ao=low)  # fmt: skip
    add("filler_cpu", "Processor card filler", card.cpu_filler(m, art), out_and_show(6, (-18, 93.5, 200), [((0.2, 0.45), (-470, 0, 0)), ((0.58, 0.8), (-180, 480, 0))], spot(-900, -40, 58), (0, 1, 0), (0, 0, 1), 58, (0.45, 0.58), (0.8, 1)),
        "It stands in for a second processor card, so that the air goes where it should.", ao=mid)  # fmt: skip
    add("card_graphics", "Graphics card", [*p["card"], *card.graphics(m, art)], out_and_show(7, (33, 216, lay.PCB[1]), [((0, 0.04), (0, -1.9, 0)), ((0.04, 0.1), (-11, 0, 0)), ((0.1, 0.2), (0, -26, 0)), ((0.2, 0.35), (-260, 0, 0))], spot(-650, 30, 560), (0, -1, 0), (0, 0, -1), 14, (0.38, 0.55), (0.35, 0.6)),
        "GXT135P with two monitor sockets. Four such cards could be fitted.", ao=mid)  # fmt: skip
    add("dividers", "PCI dividers", unit.dividers(m, art), out_and_show(7, (7, 140, sum(lay.SHEETS) / 4), [((0.55, 0.72), (-250, 0, 0)), ((0.72, 0.82), (0, 0, 280))], spot(-915, -40, 205), (0, 1, 0), (0, 0, 1), 58, (0.82, 0.97), (0.82, 1)),
        "They keep the air moving between the cards.", ao=mid)  # fmt: skip
    add("bracket_cards", "Processor card support", unit.support(m, art), out_and_show(8, (3, 93.5, 238), [((0, 0.4), (-250, 0, 0)), ((0.4, 0.55), (0, 0, 160))], spot(-925, -40, 400), (0, 1, 0), (0, 0, 1), 90, (0.6, 0.85), (0.55, 1)),
        "Trays for the two processor cards, between the sheets that part them from the supplies and the PCI cards.", ao=mid)  # fmt: skip
    add("backplane", "Disk backplane", card.disk_backplane(m, art), out_and_show(8, (-2, -165, 207.6), [((0.1, 0.55), (-240, 0, 0))], spot(195, -430, 180), (1, 0, 0), (0, -1, 0), 12, (0.6, 0.9), (0.55, 1)),
        "The disks plug straight into it.", ao=low)  # fmt: skip
    pivot = (lay.BOARD_X, lay.BOARD_Y - 509, 0)
    turn = lambda deg, a, b: op.hinge(9, pivot, (0, 0, 1), deg, span=(a, b))  # noqa: E731
    add("mainboard", "System board", [*p["ports"], *brd.system_board(m, art)],
        [go(0, 0.12, 9, (0, -23, 0)), turn(18, 0.12, 0.3), go(0.12, 0.3, 9, (0, 35, 0)), turn(12, 0.3, 0.42), go(0.3, 0.42, 9, (0, 43, 0)), turn(15, 0.42, 0.55), go(0.42, 0.55, 9, (0, 68, 0)), go(0.55, 0.78, 9, (-200, 0, 0)), go(0.78, 1, 9, (0, 268, 0))],
        "Everything plugs straight into it: supplies, processor cards, PCI cards and fans.", ao=big)  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "door"], "at": (0, 0, 0)}


def split(disks, i):
    n = len(disks) // 4
    return disks[n * i : n * (i + 1)]


def sort_supply(obs, i):
    n = len(obs) // 2
    return obs[n * i : n * (i + 1)]


__all__ = ["open_art", "open_kit"]
