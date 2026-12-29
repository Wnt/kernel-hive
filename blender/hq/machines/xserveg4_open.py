"""The Xserve G4 (Slot Load) taken apart in the order of Apple's service guide. The closed model gives every outside part and the rack; this
file adds the inside: two 1.33 GHz PowerPC G4 processors, 2 GB in four DIMMs, four drives, both risers with their three cards.
Sources, sizes and estimates: xserveg4.sources.md, "Inside". Parts are drawn in the server's own frame and then moved to its place.

One liberty: the real cover stays in the rack while the server slides out of it. On this desk it lifts off, so that the inside can be seen."""

import openable as op
import pipeline as pl

from machines import place
from machines import xserveg4_board as board
from machines import xserveg4_inart as inart
from machines import xserveg4_layout as lay
from machines import xserveg4_units as unit
from machines.xserve_open import base, box, carry, report

STEPS = ["Undo the two thumbscrews at the front and slide the server forward", "Take off the top cover, which in a real rack stays behind", "Press the handles and pull out the four drive modules", "Lift out the CD drive with its film cable",
         "Loosen the thumbscrews at the rear and lift out the cards and their risers", "Unscrew the cooler and lift out the processor module", "Lift out the memory and both blowers", "Take out the lock rod, the cables and the front panel board",
         "Lift out the power supply, the ATA controller board and the drive interconnect board", "Loosen the thumbscrew and lift out the logic board"]  # fmt: skip


def open_art(a):
    return {"inside": inart.artwork(a)}


def materials(m, a):
    m["inside"] = pl.material("x4inside", "#ffffff", 0.5, tex=f"{a}/x4_inside.png")
    m["inmetal"] = pl.material("x4inmetal", "#ffffff", 0.36, 0.55, tex=f"{a}/x4_inside.png")
    return m


def drives(add, was, new, lies):
    """Each module comes out in front; three go to the right of the rack, the first to the left."""
    for i in (3, 2, 1, 0):
        pid = f"drive_{i + 1}"
        objs = [*was[pid], *new(unit.disk, i)]
        lo, hi = box(objs)
        t = 0.14 * (3 - i)
        x, y = lay.REST[pid]
        c = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
        out = 246.0
        motions = [op.move(3, (0, -out, 0), (t, t + 0.2)), op.move(3, (x - c[0], 0, 0), (t + 0.2, t + 0.36)), op.move(3, (0, y - c[1] + lay.SLIDE + out, 0), (t + 0.36, t + 0.48)), op.move(3, (0, 0, 0.3 - lo[2]), (t + 0.46, t + 0.58))]  # fmt: skip
        a, b = (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2
        lies[pid] = (x - a, y - b, x + a, y + b)
        add(
            pid,
            f"Drive module {i + 1}",
            objs,
            motions,
            "Apple Drive Module with a 180 GB parallel ATA disk. It can be changed while the server runs.",
            parent="chassis",
            ao=(512, 512),
        )


def cover(lid):
    """It ends on its long side at the back of the desk."""
    lo, hi = box(lid)
    mid = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
    x, y = lay.LID[0] + (hi[1] - lo[1]) / 2, lay.LID[1]
    return [op.move(2, (0, 16, 0), (0, 0.12)), op.move(2, (0, 0, 420), (0.12, 0.5)), op.turn(2, tuple(mid), ((0, 0, 1), 90), ((1, 0, 0), 90), span=(0.42, 0.78)),
            op.move(2, (x - mid[0], y - mid[1] + lay.SLIDE - 16, 0), (0.5, 0.82)), op.move(2, (0, 0, (hi[0] - lo[0]) / 2 + 0.3 - mid[2] - 420), (0.8, 1))]  # fmt: skip


def open_kit(a, arts):
    from machines import xserve_case as rack
    from machines import xserveg4 as server

    at = server.UNIT
    old = op.closed(server.build(a, arts), "system", "rack")
    m = materials({base(q): q for q in pl.bpy.data.materials}, a)
    arts = arts | {"xt": arts["inside"]}
    was, parts, lies = {}, [], {}
    lid = old["panel_cover"]
    for o in old["system"]:
        if o not in lid:
            was.setdefault(o.get("unit", "chassis"), []).append(o)

    def new(make, *more):
        return place(make(m, arts, *more), at)

    def add(pid, name, objs, motions, note, **kw):
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    def part(pid, name, objs, step, t0, t1, note, first=(0, 0, 0), spin=None, cut=0.12, **kw):
        motions, lies[pid] = carry(objs, pid, step, t0, t1, first, spin, home=lay.REST[pid], cut=cut)
        add(pid, name, objs, motions, note, parent="chassis", **kw)

    add(
        "rack",
        "Desk rack",
        old["rack"],
        [],
        "A plain four-unit rack. The server fills its top unit, the Xserve RAID the three below.",
        ao=(1024, 1024),
    )
    add(
        "chassis",
        "Housing",
        [*was["chassis"], *new(unit.case)],
        [op.move(1, (0, -lay.SLIDE, 0))],
        "One rack unit high: 44 mm. The perforated plate covers the four drive bays.",
        ao=(2048, 2048),
    )
    add(
        "panel_cover",
        "Top cover",
        lid,
        cover(lid),
        "The real one is screwed to the rack and stays there: the server slides out of it.",
        parent="chassis",
        ao=(1024, 1024),
    )
    drives(add, was, new, lies)
    part("optical", "Optical drive", new(unit.optical), 4, 0, 0.7, "Slot-loading drive that reads DVDs and burns CDs.")
    part(
        "flex",
        "Optical drive cable",
        new(unit.flex),
        4,
        0.4,
        1,
        "A film cable that joins the drive to the interconnect board.",
    )
    # each card draws back from its bracket's opening before it rises
    back = ((0, -14, 0),)
    part(
        "fc",
        "Fibre Channel card",
        [*was["fc"], *new(board.card, "fc")],
        5,
        0,
        0.5,
        "Two ports of 2 gigabits, one for each controller of the Xserve RAID.",
        first=back,
        spin=((0, 1, 0), 180),
    )
    part(
        "lan",
        "Gigabit Ethernet card",
        [*was["lan"], *new(board.card, "lan")],
        5,
        0.14,
        0.62,
        "A second network port, beside the one on the logic board.",
        first=back,
        spin=((0, 1, 0), 180),
    )
    part(
        "riser_1",
        "Double riser card",
        new(board.riser, 0),
        5,
        0.28,
        0.74,
        "Two PCI slots of 64 bits at 66 MHz, turned on their side.",
        spin=((0, 1, 0), 90),
    )
    part(
        "video",
        "Graphics card",
        [*was["video"], *new(board.card, "video")],
        5,
        0.42,
        0.88,
        "Optional ATI Radeon card with 64 MB. The display hangs on its DVI port.",
        first=back,
        spin=((0, 1, 0), 180),
    )
    part(
        "riser_2",
        "Single riser card",
        new(board.riser, 1),
        5,
        0.56,
        1,
        "Holds one AGP or PCI card.",
        spin=((0, 1, 0), 90),
    )
    part(
        "heatsink",
        "Processor cooler",
        new(board.cooler),
        6,
        0,
        0.6,
        "One cooler for both processors, held by three screws. The label warns that it gets hot.",
        ao=(512, 512),
    )
    part(
        "cpu",
        "Processor module",
        new(board.processor),
        6,
        0.4,
        1,
        "Two PowerPC G4 processors at 1.33 GHz, each with 2 MB of level 3 cache.",
        ao=(512, 512),
    )
    part(
        "ram",
        "Memory modules",
        new(board.memory),
        7,
        0,
        0.55,
        "Four DDR modules of 512 MB: 2 GB, the most this server takes.",
    )
    for i in (0, 1):
        part(
            f"blower_{i + 1}",
            f"Blower {i + 1}",
            new(unit.blower, i),
            7,
            0.25 + 0.15 * i,
            0.82 + 0.15 * i,
            "It draws air through the drive bays and blows it over " + ("the cards." if i == 0 else "the processors."),
            ao=(512, 512),
        )
    part(
        "lock_rod",
        "Lock rod",
        new(unit.lock_rod),
        8,
        0,
        0.5,
        "Joins the lock in the front to the latch that holds the drive modules.",
    )
    part(
        "ribbon",
        "Panel cable",
        new(unit.ribbon),
        8,
        0.15,
        0.65,
        "Flat cable between the front panel and the interconnect board.",
    )
    part("lead", "FireWire cable", new(unit.lead), 8, 0.3, 0.8, "Leads to the FireWire 400 port in the front.")
    part(
        "front_board",
        "Front panel board",
        [*was["front_board"], *new(board.panel)],
        8,
        0.45,
        1,
        "Carries the buttons, the FireWire port and the two rows of activity lamps.",
        first=(0, 14, 0),
    )
    part(
        "psu",
        "Power supply",
        [*was["psu"], *new(unit.supply)],
        9,
        0,
        0.5,
        "One supply with its own fan at the rear.",
        first=(0, -9, 0),
        ao=(512, 512),
    )
    part(
        "bridge",
        "ATA controller board",
        new(board.bridge),
        9,
        0.2,
        0.7,
        "Its Promise chip gives the drives ATA channels of their own. White clips draw the board out.",
    )
    part(
        "interconnect",
        "Drive interconnect board",
        new(board.interconnect),
        9,
        0.5,
        1,
        "The four drive modules plug into its front edge.",
        first=((0, 0, 3), (0, 9, 0)),
        ao=(512, 512),
    )
    part(
        "mainboard",
        "Logic board",
        [*was["board"], *new(board.mainboard)],
        10,
        0,
        1,
        "One black thumbscrew at the rear holds it. The battery is the lilac cell.",
        first=(0, -16, 0),
        ao=(1024, 1024),
    )
    report(lies, rack, server)
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "rack"], "at": (0, 0, 0)}


__all__ = ["open_art", "open_kit"]
