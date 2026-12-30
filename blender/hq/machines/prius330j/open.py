"""The FLORA Prius 330J taken apart: cover, steel cover with the diskette drive, drives, power supply, riser board, main board.
The closed model gives the case, the drive front and all that shows at the rear. The order of the steps and the main shapes follow
photos of a sister of 2001 in the same case; the board of 1998 is an ESTIMATE. Sources: sources.md, "Inside".
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import place
from machines.prius330j import inart as prius330j_inart
from machines.prius330j import model as machine
from machines.prius330j import boards
from machines.prius330j import layout as lay
from machines.prius330j import units

UX, UY, UZ = machine.UNIT
STEPS = ["Take the cover off to the left", "Lift off the steel cover with the diskette drive", "Unplug the drives and take out the CD-ROM drive", "Take out the power supply",
         "Take out the hard disk and its bracket", "Pull out the riser board", "Lift out the main board", "Take off the processor, the memory and the battery"]  # fmt: skip
LEADS = ["#e07a34", "#1c1c1e", "#1c1c1e", "#ce2222", "#ce2222", "#e0be28", "#1c1c1e", "#dedcd6", "#2a62b4", "#1c1c1e"]


def open_art(a):
    return prius330j_inart.artwork(a)


def span(objs):
    """Lower and upper corner of a list of objects, desk mm."""
    pts = [v.co for o in objs for v in o.data.vertices]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def sort(objs):
    """The closed machine's objects by the part they belong to."""
    out = {n: [] for n in ("chassis", "cd", "psu", "board")}
    for o in objs:
        lo, hi = span([o])
        x, y, z = ((p + q) / 2 - c for p, q, c in zip(lo, hi, machine.UNIT, strict=True))
        big = max(q - p for p, q in zip(lo, hi, strict=True)) > 150
        if y < 14 and z > 157 and x < -19:
            key = "cd"
        elif y > 300 and not big and x < 14 and z > 151:
            key = "psu"
        elif y > 300 and not big and x > 14 and 5 < z < 222 and not o.name.startswith(("standoff", "screw", "cross")):
            key = "board"
        else:
            key = "chassis"
        out[key].append(o)
    return out


def lay_down(
    step,
    objs,
    to,
    deg=90,
    sp=(0.0, 1.0),
    pull=(-185, 0, 0),
    first=None,
    rest=0.0,
    high=165,
    when=((0.32, 0.55), (0.36, 0.6), (0.5, 0.82)),
):
    """Pull a part out to the left, lift it, turn it on its back (+90: the side of the cover looks up) and lay it at `to` (x, y on
    the desk). `first` frees it from its place before that; `when` are the times of rising, turning and going across."""
    lo, hi = span(objs)
    c = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
    a, w = sp[0], sp[1] - sp[0]

    def part(p, q):
        return (a + w * p, a + w * q)

    f = first or (0, 0, 0)
    end = (hi[0] - lo[0]) / 2 + rest + 0.2  # half its thickness
    out = [op.move(step, f, part(0, 0.12))] if first else []
    done = [f[i] + pull[i] for i in range(3)]
    out.append(op.move(step, pull, part(0.12 if first else 0, min(0.36, when[0][0] + 0.04))))
    up = high + end - c[2]
    out.append(op.move(step, (0, 0, up - done[2]), part(*when[0])))
    if deg:
        out.append(op.hinge(step, c, (0, 1, 0), deg, part(*when[1])))
    out.append(op.move(step, (to[0] - c[0] - done[0], to[1] - c[1] - done[1], 0), part(*when[2])))
    out.append(op.move(step, (0, 0, -high), part(0.82, 1)))
    return out


def on_board(step, objs, board, target, to, first, sp, turn=None, thick=None):
    """The same for what sits on the board, which already lies with its parts up at `target`: all moves are in the board's own frame."""
    lo, hi = span(objs)
    c = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
    blo, bhi = span(board)
    bc = [(p + q) / 2 for p, q in zip(blo, bhi, strict=True)]
    zc = (bhi[0] - blo[0]) / 2 + 0.2  # height of the board's middle on the desk
    half = (thick or hi[0] - lo[0]) / 2 + 0.2
    want = (bc[0] - (half - zc), bc[1] + to[1] - target[1], bc[2] + to[0] - target[0])
    a, w = sp[0], sp[1] - sp[0]
    lift = (-110, 0, 0)
    rest = [want[i] - c[i] - lift[i] - first[i] for i in range(3)]
    out = [
        op.move(step, first, (a, a + w * 0.15)),
        op.move(step, lift, (a + w * 0.15, a + w * 0.45)),
        op.move(step, (0, rest[1], rest[2]), (a + w * 0.45, a + w * 0.8)),
        op.move(step, (rest[0], 0, 0), (a + w * 0.8, a + w)),
    ]
    if turn:
        out.append(op.hinge(step, c, (0, 1, 0), turn, (a + w * 0.45, a + w * 0.75)))
    return out


def flat(n, a, b, reach=(16, 16)):
    """Flat cable that the player draws between two parts; `reach`: how far each end runs straight on."""
    ends = [op.end(p, (x + UX, y + UY, z + UZ), way, row) for p, (x, y, z), way, row in (a, b)]
    return {
        "wires": ["#b0482f", *["#b9b6b0", "#a9a6a0"] * (n // 2)][:n],
        "r": 0.45,
        "flat": True,
        "reach": list(reach),
        "a": ends[0],
        "b": ends[1],
    }


def loose(wires, r, a, b, reach):
    ends = [op.end(p, (x + UX, y + UY, z + UZ), way, row) for p, (x, y, z), way, row in (a, b)]
    return {"wires": wires, "r": r, "reach": list(reach), "a": ends[0], "b": ends[1]}


def free_rear(objs):
    """Real openings in the rear sheet for the sockets that leave with the board."""
    from machines.prius330j import rear

    sheet = next(o for o in objs if o.name.startswith("rearsheet"))
    for n, w, t in (("ser", 22.0, 13.2), ("dfp", 34.4, 10.8), ("vga", 22.0, 13.2), ("par", 41.0, 11.0)):
        x, _, z = rear.point(n, 0)
        geo.cut(
            sheet, [geo.box("s", (t, 12, w), (UX + x, UY + rear.Y, UZ + z - w / 2), None, 0)], sheet.data.materials[0]
        )


def open_kit(a, arts):
    got = op.closed(machine.build(a, arts), "system")
    m = machine.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.55, tex=f"{a}/pj_inside.png")
    m["bare"] = pl.material("bare", "#a9afb0", 0.4, 0.4, normal=0.1, grain=a)
    old = sort(got["system"])
    free_rear(old["chassis"])
    parts, objs = [], {}

    def make(pid, mine, have=()):
        """`mine` stands in the unit frame, `have` comes from the closed model."""
        cbm.swatch(mine, arts["swatch"], m["plate"])
        place(mine, machine.UNIT)
        objs[pid] = [*have, *mine]
        return objs[pid]

    def add(pid, name, motions, note, **kw):
        parts.append(op.Part(pid, name, objs[pid], motions, note=note, **kw))

    big, mid = {"ao": (1024, 1024)}, {"ao": (512, 512)}
    make("chassis", units.chassis(m, arts), old["chassis"])
    add("chassis", "Case", [], "78 mm wide. The big opening behind the front is for the drives.", **big)
    cover = make("panel_cover", [], got["panel_cover"])
    add(
        "panel_cover",
        "Cover",
        lay_down(1, cover, (-395, 206)),
        "The left side with its folds over top and bottom is one sheet.",
        **big,
    )

    steel = make("panel_steel", units.plate(m, arts))
    add(
        "panel_steel",
        "Steel cover",
        lay_down(2, steel, (-135, 190), -90, sp=(0, 0.75), first=(0, 27, 0)),
        "Closes the space of the main board and carries the diskette drive.",
        **mid,
    )
    make("drive_diskette", units.diskette(m, arts))
    add("drive_diskette", "Diskette drive", [], "3.5-inch, a slim one.", parent="panel_steel", **mid)
    plug = make("cable_diskette", units.ribbon_plug(m, arts, *lay.FLOPPY, 17, "bits_fdplug"))
    add(
        "cable_diskette",
        "Diskette drive cable",
        lay_down(2, plug, (-135, 205), sp=(0, 0.75), first=(0, 0, 0), rest=18),
        "34 wires.",
    )

    leads = make("cable_power", units.drive_leads(m, arts))
    add(
        "cable_power",
        "Drive power leads",
        lay_down(3, leads, (-18, 55), sp=(0, 0.6), first=(0, 5, 0)),
        "One plug each for the hard disk and the CD-ROM drive.",
    )
    cd = make("drive_cdrom", units.cdrom(m, arts), old["cd"])
    add(
        "drive_cdrom",
        "CD-ROM drive",
        lay_down(3, cd, (-200, -52), sp=(0.3, 1), first=(0, 32, 0)),
        "24-speed. It is as flat as the drives of portable computers.",
        **mid,
    )
    plug = make("cable_cdrom", units.ribbon_plug(m, arts, *lay.IDE[1], 20, "bits_cdplug"))
    add(
        "cable_cdrom",
        "CD-ROM cable",
        lay_down(
            3,
            plug,
            (-232, 48),
            sp=(0.3, 1),
            pull=(-110, 0, 0),
            first=(0, 0, 0),
            when=((0.32, 0.55), (0.36, 0.6), (0.66, 0.84)),
        ),
        "40 wires.",
    )

    power = make("cable_main", units.main_plug(m, arts))
    add("cable_main", "Main power lead", lay_down(4, power, (62, 128), sp=(0.35, 1)), "Feeds the main board.")
    psu = make("psu", units.supply(m, arts), old["psu"])
    add(
        "psu",
        "Power supply",
        lay_down(4, psu, (18, 235), sp=(0.35, 1), first=(0, -6, 0)),
        "Holds the mains switch and the mains socket.",
        **mid,
    )
    frame = make("drive_cage", units.bracket(m, arts))
    add(
        "drive_cage",
        "Drive bracket",
        lay_down(5, frame, (-355, -215), sp=(0, 0.7)),
        "Holds the hard disk behind the CD-ROM drive.",
    )
    disk = make("drive_disk", units.disk(m, arts))
    add(
        "drive_disk",
        "Hard disk",
        lay_down(5, disk, (-194, -250), sp=(0.35, 1)),
        "6.4 GB. BeOS and Windows 98 were both on it.",
        **mid,
    )
    plug = make("cable_disk", units.ribbon_plug(m, arts, *lay.IDE[0], 20, "bits_diskplug"))
    add(
        "cable_disk",
        "Hard disk cable",
        lay_down(5, plug, (-122, -142), sp=(0.35, 1), pull=(-110, 0, 0), first=(0, 0, 0)),
        "40 wires.",
    )

    card = make("board_riser", [boards.riser(m, arts)])
    add(
        "board_riser",
        "Riser board",
        lay_down(6, card, (52, 60), 0),
        "Turns two PCI cards on their side, so that the case can be slim. None is fitted.",
    )

    make("cable_parallel", units.ribbon_plug(m, arts, *lay.PARALLEL, 13, "bits_parplug"))
    add(
        "cable_parallel",
        "Parallel port lead",
        [op.move(7, (-24, 0, 0), (0, 0.12)), op.move(7, (0, 0, 44), (0.1, 0.25))],
        "The parallel port is on this lead, not on the board.",
    )
    target = (0, -130)
    board = make("mainboard", [boards.mainboard(m, arts)], old["board"])
    add(
        "mainboard",
        "Main board",
        lay_down(
            7,
            board,
            target,
            sp=(0.2, 1),
            first=(0, -13, 0),
            pull=(-82, 0, 0),
            when=((0.2, 0.5), (0.62, 0.82), (0.45, 0.8)),
        ),
        "Sound, network and graphics are all on the board.",
        **big,
    )
    on = {"parent": "mainboard"}
    cpu = make("ic_cpu", [boards.processor(m, arts)])
    add(
        "ic_cpu",
        "Pentium II processor",
        on_board(8, cpu, board, target, (-395, -40), (0, 0, -9), (0, 0.7)),
        "400 MHz, in a cartridge with its cache. How it lay in this case is our estimate.",
        ao=(256, 256),
        **on,
    )
    ram = make("ram_1", [boards.memory(m, arts)])
    add(
        "ram_1",
        "Memory module",
        on_board(8, ram, board, target, (-332, -40), (-34, 0, 0), (0.3, 1), 90, 4),
        "64 MB. The second socket is empty.",
        **on,
    )
    cell = make("battery", [boards.battery(m, arts)])
    add(
        "battery",
        "Battery",
        on_board(8, cell, board, target, (-294, -40), (-3, 0, 0), (0.2, 1)),
        "Keeps the clock running.",
        **on,
    )

    def top(place, up=12.8):
        return boards.spot(*place, up)

    left, rear, front, along, tall = (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 1.27, 0), (0, 0, 1.27)
    zc = (units.HDD[4] + units.HDD[5]) / 2 - 5.5
    # each way is chosen so that nothing is cut, closed or at any step
    cables = [
        flat(40, ("cable_disk", top(lay.IDE[0]), left, along), ("drive_disk", (3, units.HDD[3] + 2.6, zc), rear, tall), (4, 7)),
        flat(40, ("cable_cdrom", top(lay.IDE[1]), left, along), ("drive_cdrom", (-28, units.CD[3] + 8, units.CD[4] + 53), rear, tall), (86, 40)),
        flat(34, ("cable_diskette", top(lay.FLOPPY), left, along), ("drive_diskette", (-29.7, units.FDD[3] + 4.6, units.FDD[4] + 47), rear, tall), (52, 6)),
        flat(26, ("cable_parallel", top(lay.PARALLEL), left, along), ("chassis", (27, 312, 257), front, tall)),
        loose(LEADS, 0.9, ("psu", (-8, 198.6, 167), front, (0, 0, 1.9)), ("cable_main", top(lay.POWER, 16.2), left, (0, 3.6, 0)), (5, 6)),
        loose(["#ce2222", "#1c1c1e", "#1c1c1e", "#e0be28"], 0.9, ("psu", (-18, 198.4, 198), (-0.94, -0.34, 0), (0, 0, 2.2)), ("cable_power", (0, units.HP[1] + 6.2, units.HP[2] - 3), rear, (0, 0, 2.4)), (3, 5)),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "cables": cables}
