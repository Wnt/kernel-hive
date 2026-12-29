"""The Xserve (Early 2008) taken apart in the order of Apple's take-apart guide. The closed model gives every outside part and the rack; this
file adds the inside: two quad-core Xeon 5400 processors, four FB-DIMMs, three drives, one 750 W supply, graphics card, two risers.
Sources, sizes and estimates: xserve.sources.md, "Inside". Parts are drawn in the server's own frame and then moved to its place.
"""

import openable as op
import pipeline as pl

from machines import place
from machines import xserve_board as board
from machines import xserve_inart as inart
from machines import xserve_layout as lay
from machines import xserve_units as unit
from machines.xserve_kit import B, F

STEPS = ["Slide the server forward in its rack", "Undo the two thumbscrews at the rear and lift off the cover", "Slide out the power supply and the filler, pull out the three drive modules", "Release the optical drive and lift it out",
         "Unscrew the air duct, then lift out the fan array", "Take out the lock rod, the cables and the front panel board", "Lift out the memory, the cards and their two risers", "Lift out the drive backplane and the power board",
         "Unscrew the copper coolers and lift out the processors", "Loosen nine thumbscrews and lift out the logic board"]  # fmt: skip
CLEAR = 262.0  # a part is carried this high above the desk: over the rack and all that lies there


def open_art(a):
    return {"inside": inart.artwork(a)}


def materials(m, a):
    m["inside"] = pl.material("xsinside", "#ffffff", 0.5, tex=f"{a}/xs_inside.png")
    m["inmetal"] = pl.material("xsinmetal", "#ffffff", 0.36, 0.55, tex=f"{a}/xs_inside.png")
    return m


def base(o):
    return o.name.split(".")[0]


def points(objs):
    return [o.matrix_basis @ v.co for o in objs for v in o.data.vertices]


def box(objs):
    v = points(objs)
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]


def sort(objs):
    """Objects of the closed server by the part they leave with."""
    out = {
        n: []
        for n in ("chassis", "board", "panel", "video", "psu", "blank", "drive0", "drive1", "drive2", "fibre", "psu_2")
    }
    for o in objs:
        n = base(o)
        lo, hi = box([o])
        x, y, z = ((p + q) / 2 for p, q in zip(lo, hi, strict=True))
        key = "chassis"
        if "unit" in o:
            key = o["unit"]
        elif "drive" in o:
            key = f"drive{o['drive']}"
        elif n.startswith(("psu_", "fan_", "guard_", "clip_")):
            key = "psu"
        elif n.startswith("blank_"):
            key = "blank"
        elif y > B - 25 and n.startswith("dvi_"):
            key = "video"
        elif y > B - 25 and n.startswith(("rj_", "fw_")):
            key = "board"
        elif n.startswith("usb"):
            key = "board" if y > 0 else "panel"
        out[key].append(o)
    return out


def carry(objs, pid, step, t0, t1, first=(0, 0, 0), spin=None, home=None, cut=0.12):
    """Motions of a part from its place to lay.REST: `first` out of its seat, up, across, down. `spin` = (axis, degrees) about its middle.
    Returns them and the box in which it lies at the end."""
    lo, hi = box(objs)
    mid = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
    half = [(q - p) / 2 for p, q in zip(lo, hi, strict=True)]
    motions, w = [], t1 - t0
    if spin:
        axis, deg = spin
        i = axis.index(1)
        a, b = (j for j in range(3) if j != i)
        half[a], half[b] = (half[b], half[a]) if deg % 180 else (half[a], half[b])
    x, y = home or lay.REST[pid]
    here = [mid[0], mid[1] - lay.SLIDE, mid[2]]
    first = [first] if isinstance(first[0], (int, float)) else first
    first = [v for v in first if any(v)]
    out = [sum(v[i] for v in first) for i in range(3)]
    top = max(CLEAR + half[2], here[2] + out[2])
    cut = cut if first else 0.0
    up, down = max(0.36, cut + 0.14), 0.72

    def go(p, q, v):
        if max(map(abs, v)) > 0.01:
            motions.append(op.move(step, tuple(v), span=(t0 + w * p, t0 + w * q)))

    for n, v in enumerate(first):
        go(cut * n / len(first), cut * (n + 1) / len(first), v)
    go(cut, up, (0, 0, top - here[2] - out[2]))
    go(up, down, (x - here[0] - out[0], y - here[1] - out[1], 0))
    go(down, 1, (0, 0, half[2] + 0.3 - top))
    if spin:
        motions.append(op.hinge(step, tuple(mid), axis, deg, span=(t0 + w * up, t0 + w * down)))
    return motions, (x - half[0], y - half[1], x + half[0], y + half[1])


def open_kit(a, arts, server=None):
    """`server`: the module that builds the closed model; one that has `FULL` set brings a second supply, eight DIMMs and a card."""
    from machines import xserve_fibre as fibre
    from machines import xserve_case as rack

    if server is None:
        from machines import xserve as server
    full = getattr(server, "FULL", False)
    rest = lay.REST_FULL if full else lay.REST
    at = server.UNIT
    old = op.closed(server.build(a, arts), "system", "rack")
    m = materials({q.name.split(".")[0]: q for q in pl.bpy.data.materials}, a)
    arts = arts | {"xt": arts["inside"]}
    was = sort([o for o in old["system"] if o not in old["panel_cover"]])
    parts, lies = [], {}

    def add(pid, name, new, motions, note, have=(), **kw):
        parts.append(op.Part(pid, name, [*have, *place(new, at)], motions, note=note, **kw))

    def part(pid, name, new, step, t0, t1, note, have=(), first=(0, 0, 0), spin=None, cut=0.12, **kw):
        objs = [*have, *place(new, at)]
        motions, lies[pid] = carry(objs, pid, step, t0, t1, first, spin, home=rest[pid], cut=cut)
        parts.append(op.Part(pid, name, objs, motions, parent="chassis", note=note, **kw))

    add(
        "rack",
        "Desk rack",
        [],
        [],
        "A plain four-unit rack. The server fills its top unit"
        + (", the Xserve RAID the three below." if full else "; blanking panels close the other three."),
        old["rack"],
        ao=(1024, 1024),
    )
    add(
        "chassis",
        "Chassis",
        unit.case(m, arts),
        [
            op.move(1, (0, -lay.SLIDE, 0)),
            op.move(3, (0, -lay.EXTRA, 0), (0, 0.12)),
            op.move(3, (0, lay.EXTRA, 0), (0.8, 0.95)),
        ],
        "One rack unit high: 44 mm. The perforated plate covers the drive bays.",
        was["chassis"],
        ao=(2048, 2048),
    )
    lid = old["panel_cover"]
    lo, hi = box(lid)
    mid = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
    # it ends on its long side at the back of the desk
    x, y = lay.LID[0] + (hi[1] - lo[1]) / 2, lay.LID[1]
    motions = [op.move(2, (0, 16, 0), (0, 0.12)), op.move(2, (0, 0, 420), (0.12, 0.5)), op.turn(2, tuple(mid), ((0, 0, 1), 90), ((1, 0, 0), 90), span=(0.42, 0.78)),
               op.move(2, (x - mid[0], y - mid[1] + lay.SLIDE - 16, 0), (0.5, 0.82)), op.move(2, (0, 0, (hi[0] - lo[0]) / 2 + 0.3 - mid[2] - 420), (0.8, 1))]  # fmt: skip
    motions += [
        op.move(3, (0, lay.EXTRA, 0), (0, 0.12)),
        op.move(3, (0, -lay.EXTRA, 0), (0.8, 0.95)),
    ]  # it stays where it is
    parts.append(
        op.Part(
            "panel_cover",
            "Top cover",
            lid,
            motions,
            parent="chassis",
            note="It slides back a little before it lifts off.",
            ao=(1024, 1024),
        )
    )
    part(
        "psu",
        "Power supply",
        unit.supply(m, arts),
        3,
        0.1,
        0.8,
        "750 watts. "
        + (
            "If one of the two fails, the other carries the server alone."
            if full
            else "The second bay takes a spare that can take over."
        ),
        was["psu"],
        first=(0, 352, 0),
        cut=0.34,
        ao=(512, 512),
    )
    if full:
        part("psu_2", "Second power supply", unit.supply(m, arts, 1), 3, 0.3, 0.95, "A spare of 750 watts. It can be changed while the server runs.", was["psu_2"], first=(0, 352, 0), cut=0.34, ao=(512, 512))  # fmt: skip
    else:
        part("psu_blank", "Bay filler", [], 3, 0.52, 1, "Keeps the cooling air from escaping through the empty bay.", was["blank"], first=(0, 80, 0))  # fmt: skip
    for i in (2, 1, 0):
        objs = [*was[f"drive{i}"], *place(unit.drive_board(m, arts, i), at)]
        lo, hi = box(objs)
        t = 0.3 * (2 - i) / 2
        x, y = lay.REST[f"drive_{i + 1}"]
        c = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
        out = 246.0
        motions = [op.move(3, (0, -out, 0), (t, t + 0.25)), op.move(3, (x - c[0], 0, 0), (t + 0.25, t + 0.45)), op.move(3, (0, y - c[1] + lay.SLIDE + out, 0), (t + 0.45, t + 0.6)), op.move(3, (0, 0, 0.3 - lo[2]), (t + 0.58, t + 0.7))]  # fmt: skip
        lies[f"drive_{i + 1}"] = (
            x - (hi[0] - lo[0]) / 2,
            y - (hi[1] - lo[1]) / 2,
            x + (hi[0] - lo[0]) / 2,
            y + (hi[1] - lo[1]) / 2,
        )
        parts.append(op.Part(f"drive_{i + 1}", f"Drive module {i + 1}", objs, motions, parent="chassis", note="An Apple Drive Module with a 3.5-inch disk. It can be changed while the server runs.", ao=(512, 512)))  # fmt: skip
    part(
        "optical",
        "Optical drive",
        unit.optical(m, arts),
        4,
        0,
        1,
        "A slot-loading SuperDrive: it reads and writes CDs and DVDs.",
    )
    part(
        "duct",
        "Air duct",
        unit.duct(m, arts),
        5,
        0,
        0.6,
        "Closes the space over the coolers, so that all air goes through their fins.",
        ao=(512, 512),
    )
    part(
        "fans",
        "Fan array",
        unit.fans(m, arts),
        5,
        0.4,
        1,
        "Seven fans in a row push the air from the drives over the processors.",
    )
    part(
        "lock_rod",
        "Lock rod",
        unit.lock_rod(m, arts),
        6,
        0,
        0.5,
        "Joins the lock in the front to the latch that holds cover and drives.",
    )
    part(
        "cables",
        "Panel cable",
        unit.cables(m, arts),
        6,
        0.15,
        0.7,
        "Joins the front panel to the fans and the logic board.",
    )
    part(
        "front_board",
        "Front panel board",
        board.panel(m, arts),
        6,
        0.45,
        1,
        "Carries the buttons, the USB port and the row of activity lamps.",
        was["panel"],
        first=(0, 14, 0),
    )
    part(
        "flex",
        "Optical drive cable",
        unit.flex(m, arts),
        6,
        0.3,
        0.85,
        "A film cable that runs along the right wall to the logic board.",
    )
    part(
        "ram",
        "Memory modules",
        board.memory(m, arts, range(8) if full else lay.FITTED),
        7,
        0,
        0.55,
        "Eight fully buffered DIMMs of 4 GB: 32 GB, the most this server takes."
        if full
        else "Four fully buffered DIMMs. The board has eight slots, for up to 32 GB.",
    )
    if full:
        part("fibre", "Fibre Channel card", fibre.inside(m, arts), 7, 0.1, 0.65, "Apple's card with two ports of 4 gigabits, made by LSI. One cable goes to each controller of the Xserve RAID.", was["fibre"], first=(0, -14, 0), spin=((0, 1, 0), 180))  # fmt: skip
    for i in (0, 1):
        part(f"riser_{i + 1}", f"Riser card {i + 1}", board.riser(m, arts, i), 7, 0.2 + 0.1 * i, 0.75 + 0.1 * i, "Turns a PCI Express slot on its side, so that a card can lie flat.", spin=((0, 1, 0), 90))  # fmt: skip
    part(
        "video",
        "Graphics card",
        board.video(m, arts),
        7,
        0.45,
        1,
        "ATI Radeon X1300 with 64 MB. The Mini-DVI port is on this card.",
        was["video"],
        first=((0, -3, 0), (0, 0, 3.2), (0, -12, 0)),
    )
    part(
        "backplane",
        "Drive backplane",
        board.backplane(m, arts),
        8,
        0,
        0.6,
        "The three drives plug into its front edge.",
        first=(0, 13, 0),
        ao=(512, 512),
    )
    part(
        "power_board",
        "Power board",
        board.power(m, arts),
        8,
        0.4,
        1,
        "Leads the current of one or two power supplies to the logic board.",
        first=(-6.5, 0, 0),
    )
    for i, n in enumerate("ab"):
        part(
            f"heatsink_{n}",
            f"Processor cooler {n.upper()}",
            board.cooler(m, arts, i),
            9,
            0.12 * (1 - i),
            0.55 + 0.12 * (1 - i),
            "Solid copper, held by four screws. It has no fan of its own.",
            ao=(256, 256),
        )
        part(f"ic_cpu_{n}", f"Xeon processor {n.upper()}", board.processor(m, arts, i), 9, 0.35 + 0.1 * (1 - i), 0.9 + 0.1 * (1 - i), "A quad-core Intel Xeon 5400 at 2.8 GHz.")  # fmt: skip
    part(
        "mainboard",
        "Logic board",
        board.mainboard(m, arts),
        10,
        0,
        1,
        "Blue like all boards of this server. Nine black thumbscrews hold it.",
        was["board"],
        first=(0, -16, 0),
        ao=(1024, 1024),
    )
    report(lies, rack, server)
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "rack"], "at": (0, 0, 0)}


def report(lies, rack, server):
    """Says at build time whether the parts on the desk are clear of one another, of the rack and of the edge."""
    q = lies | {
        "rack": (
            server.RACK[0] - rack.RACK_W / 2 - 1,
            F + server.RACK[1],
            server.RACK[0] + rack.RACK_W / 2 + 1,
            rack.Y1 + server.RACK[1],
        )
    }
    names = sorted(q)
    ends = [f(v[i] for v in lies.values()) for i, f in enumerate((min, min, max, max))]
    print(
        "[hq] parts lie between x, y",
        *(round(v) for v in ends),
        "| cover from x",
        lay.LID[0],
        "at y",
        lay.LID[1],
        flush=True,
    )
    for i, a in enumerate(names):
        x0, y0, x1, y1 = q[a]
        if x0 < -725 or x1 > 725 or y0 < -525 or y1 > 486:
            print("[hq] OUT", a, [round(v) for v in q[a]])
        for b in names[i + 1 :]:
            c0, d0, c1, d1 = q[b]
            gap = max(c0 - x1, x0 - c1, d0 - y1, y0 - d1)
            if gap < 5:
                print("[hq] CLOSE", a, b, round(gap, 1))


__all__ = ["open_art", "open_kit"]
