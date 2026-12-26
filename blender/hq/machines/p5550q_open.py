"""The p5 550Q taken apart: what is behind the door and under the covers. The closed model gives every cover, the fronts of all drives and
the rear; this file adds the rest. Fitted: one processor card and the filler of the second, one graphics card, four disks and the filler
of the second four, tape, slim DVD, two supplies, four fans. The order is that of IBM's service pages for the stand-alone machine.
Sources, sizes and estimates: p5550q.sources.md, "Inside"."""

import commodore as cbm
import openable as op
import pipeline as pl

from machines import p5550q, p5550q_art, p5550q_inart
from machines import p5550q_boards as brd
from machines import p5550q_layout as lay
from machines import p5550q_live as live
from machines import p5550q_units as unit

STEPS = ["Open the front door", "Take off the front cover, slide off the side cover", "Pull out the disks and the drives", "Pull out the fans",
         "Unlatch the power supplies", "Pull out the processor card and its neighbour", "Take out the graphics card and the dividers",
         "Take out the card support and the disk backplane", "Swing the system board out"]  # fmt: skip


OUT = -560.0  # the row of large units stands so far to the left that the system board swings out behind it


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
        [go(0, 0.2, 2, (0, -75, 0)), go(0.2, 0.45, 2, (0, -95, 30)), go(0.45, 0.8, 2, (-350, -20, -36))],
        "Two blue slides at its upper corners hold it.", ao=big)  # fmt: skip
    add("panel_side", "Side cover", [*p["side"], *unit.cover_inside(m, art)],
        [go(0.3, 0.42, 2, (0, 24, 0)), go(0.42, 0.65, 2, (-170, 0, 0)), go(0.65, 1, 2, (40, 680, 0)), op.hinge(2, (-100.5, 12, 0), (0, 0, 1), -62, span=(0.82, 1))],
        "The only cover that has to come off. Two thumbscrews hold it at the rear.", ao=big)  # fmt: skip
    for i in range(4):
        add(f"drive_disk_{i + 1}", f"Disk {i + 1}", [*split(p["disks"], i), *unit.disk(m, art, i)],
            [go(0.08 * i, 0.4 + 0.08 * i, 3, (0, -200 - 26 * (3 - i), 0))], ("73.4 GB at 15 000 turns a minute.", "It can be changed while the machine runs.", "", "")[i] or "Same disk as the first.", ao=low)  # fmt: skip
    add("filler_disks", "Filler for four more disks", [*p["bigfiller"], *unit.filler_back(m, art)], [go(0.3, 0.7, 3, (0, -150, 0))],
        "A second set of four disks was an option.", ao=low)  # fmt: skip
    add("drive_tape", "Tape drive", [*p["tape"], *unit.tape(m, art)], [go(0.2, 0.55, 3, (0, -240, 0)), go(0.55, 0.9, 3, (-150, -10, 80))],
        "A half-height drive for backups, standing on its edge.", ao=low)  # fmt: skip
    add("drive_dvd", "Slim DVD drive", [*p["tray"], *unit.dvd(m, art)], [go(0.1, 0.4, 3, (0, -190, 0)), go(0.75, 1, 3, (-10, -30, 90))],
        "The same kind of drive as in a laptop.", ao=low)  # fmt: skip
    add("filler_slim", "Slim drive filler", [*p["slim"], *unit.slim(m, art)], [go(0.1, 0.5, 3, (0, -130, 0)), go(0.5, 0.9, 3, (60, -20, 40))],
        "Place of a second slim drive.")  # fmt: skip
    add("control_panel", "Operator panel", [*p["panel"], *unit.panel_back(m, art)], [go(0.5, 0.75, 3, (0, -120, 0)), go(0.75, 1, 3, (0, 0, 110))],
        "The display shows progress and fault codes in two lines.", ao=low)  # fmt: skip
    out = -(200 + lay.FAN)
    add("fan_cpu", "Processor fan", unit.fan(m, art, "cpu"), [go(0, 0.5, 4, (out, 0, 0)), go(0.5, 1, 4, (-20, -90, 30))],
        "It pushes the air past the heat sinks to the rear.", ao=low)  # fmt: skip
    add("fan_pci_1", "PCI fan 1", unit.fan(m, art, "pci_a"), [go(0.1, 0.6, 4, (out, 0, 0)), go(0.6, 1, 4, (-20, -100, 0))],
        "Two fans stand one behind the other: if one fails, the other goes on.", ao=low)  # fmt: skip
    add("fan_pci_2", "PCI fan 2", unit.fan(m, art, "pci_b"), [go(0.2, 0.7, 4, (out, 0, 0)), go(0.7, 1, 4, (-20, -90, 0))],
        "The colour of the latches means that a fan may be changed while the machine runs.", ao=low)  # fmt: skip
    add(
        "fan_rear",
        "Rear fan",
        unit.fan(m, art, "rear"),
        [go(0.3, 0.75, 4, (out - 300, 0, 0)), go(0.75, 1, 4, (0, -350, -176))],
        "The second fan of the processors: it pulls the air out.",
        ao=low,
    )
    for i, by in enumerate((40, 6)):
        add(f"psu_{i + 1}", f"Power supply {i + 1}", [*sort_supply(p["supplies"], i), *unit.supply(m, art, i)], [go(0.2 * i, 0.6 + 0.2 * i, 5, (OUT, 0, 0)), go(0.6 + 0.2 * i, 0.8 + 0.2 * i, 5, (0, 0, by))],
            ("1475 watts, with two fans of its own.", "The second one is a spare: one is enough to run the machine.")[i], ao=mid)  # fmt: skip
    add("ic_cpu", "Processor card", brd.cpu_card(m, art), [go(0, 0.6, 6, (OUT, 0, 0)), go(0.6, 1, 6, (0, 0, -16))],
        "A quad-core module of two POWER5+ chips under copper heat sinks, with eight memory modules beside it.", ao=(2048, 2048))  # fmt: skip
    add("filler_cpu", "Processor card filler", brd.cpu_filler(m, art), [go(0.2, 0.8, 6, (OUT, 0, 0)), go(0.8, 1, 6, (0, 0, -40))],
        "It stands in for a second processor card, so that the air goes where it should.", ao=mid)  # fmt: skip
    add("card_graphics", "Graphics card", [*p["card"], *brd.graphics(m, art)], [go(0, 0.05, 7, (0, -1.9, 0)), go(0.05, 0.12, 7, (-11, 0, 0)), go(0.12, 0.25, 7, (0, -26, 0)), go(0.25, 0.5, 7, (-220, 0, 0)), go(0.5, 0.75, 7, (0, 0, 410)), go(0.75, 1, 7, (OUT + 240, 0, 0)), op.hinge(7, (30, 215, 135), (0, 1, 0), 180, span=(0.55, 0.75))],
        "GXT135P with two monitor sockets. Four such cards could be fitted.", ao=big)  # fmt: skip
    add("dividers", "PCI dividers", unit.dividers(m, art), [go(0.5, 0.7, 7, (-240, 0, 0)), go(0.7, 0.78, 7, (0, 0, -34)), go(0.78, 1, 7, (OUT + 240, 0, 0))],
        "They keep the air moving between the cards.", ao=mid)  # fmt: skip
    add("bracket_cards", "Processor card support", unit.support(m, art), [go(0, 0.5, 8, (-200, 0, 0)), go(0.5, 1, 8, (0, 0, 320))],
        "Trays and guides for the two processor cards.", ao=mid)  # fmt: skip
    add("backplane", "Disk backplane", brd.disk_backplane(m, art), [go(0.1, 0.6, 8, (-200, 0, 0)), go(0.6, 1, 8, (0, -60, 0))],
        "The disks plug straight into it.", ao=low)  # fmt: skip
    pivot = (lay.BOARD_X, lay.BOARD_Y - 509, 0)
    turn = lambda deg, a, b: op.hinge(9, pivot, (0, 0, 1), deg, span=(a, b))  # noqa: E731
    add("mainboard", "System board", [*p["ports"], *brd.system_board(m, art)],
        [go(0, 0.12, 9, (0, -23, 0)), turn(18, 0.12, 0.3), go(0.12, 0.3, 9, (0, 24, 0)), turn(27, 0.3, 0.5), go(0.3, 0.5, 9, (0, 90, 0)), go(0.5, 0.75, 9, (-200, 0, 0)), go(0.75, 1, 9, (0, 300, 0))],
        "Everything plugs straight into it: supplies, processor cards, PCI cards and fans.", ao=big)  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "door"], "at": (0, 0, 0)}


def split(disks, i):
    n = len(disks) // 4
    return disks[n * i : n * (i + 1)]


def sort_supply(obs, i):
    n = len(obs) // 2
    return obs[n * i : n * (i + 1)]


__all__ = ["open_art", "open_kit"]
