"""HP Workstation zx6000 taken apart, in the order of HP's operation and maintenance guide. The closed model gives the skins, the front,
the rear wall with its sockets and the faces of the drives; zx6000_board and zx6000_units add the inside. Two processors, eight memory
modules and three disks, as in the machine Thomas Schanz photographed. Sources and estimates: zx6000.sources.md, "Inside".
"""

import math

import openable as op
import pipeline as pl
from geo import Vector

from machines import place
from machines import zx6000_board as board
from machines import zx6000_inart as inart
from machines import zx6000_units as unit

STEPS = [
    "Swing the silver side out and lift it off",
    "Turn the blue lever, slide the metal side cover back and take it off",
    "Take off the top cover, swing the front panel out and lift it off",
    "Pull the card cage out by its grip and slide off its cover",
    "Take out the graphics card, unplug the cables",
    "Slide out the DVD drive and the three disks",
    "Pull out the two power supplies",
    "Lift out the air cover, the fans and the disk backplane",
    "Pull out the memory and unscrew the processor modules",
    "Take the power connectors aside, slide the system board forward and lift it out",
]

# The tower turns its open side to the viewer and stands in the middle of the table, a little back: the parts lie beside and before it.
AXIS, BACK = 30, 590
ROOT = [op.hinge(1, (0, 0, 0), (0, 0, 1), 90, span=(0, 0.3)), op.move(1, (AXIS, BACK, 0), span=(0, 0.3))]
FLAT = ((0, 1, 0), 90)  # what faced the open side looks up


def open_art(a):
    return {"inside": inart.artwork(a)}


def turned(v, axis, deg):
    """Vector v turned about `axis`, right-hand rule."""
    k, t = Vector(axis).normalized(), math.radians(deg)
    return v * math.cos(t) + k.cross(v) * math.sin(t) + k * k.dot(v) * (1 - math.cos(t))


def total(motions):
    return [sum((m["move"][0], -m["move"][2], m["move"][1])[i] for m in motions if "move" in m) for i in range(3)]


def lay(step, p0, p1, obs, x, z, spin=(), pre=(), up=0.0, clear=0.0, late=False):
    """Towards the viewer, sideways and down to a place on the table: x to the right of its middle, z to the viewer, underside at `up`.
    `spin` turns the part about its own middle on the way, `pre` are the motions it has made before, its parent's too; `clear` lifts it
    while it travels sideways; `late` turns it only at the end, for sheets that would sweep into the tower."""
    v = [Vector(q.co) for o in obs for q in o.data.vertices]
    mid = Vector([(min(c[i] for c in v) + max(c[i] for c in v)) / 2 for i in range(3)])
    w = [c - mid for c in v]
    for axis, deg in spin:
        w = [turned(c, axis, deg) for c in w]
    lo, hi = ([f(c[i] for c in w) + mid[i] for i in range(3)] for f in (min, max))
    before = total(pre)
    dx = -BACK - z - (lo[0] + hi[0]) / 2 - before[0]
    dy = AXIS - x - (lo[1] + hi[1]) / 2 - before[1]
    t = [p0 + (p1 - p0) * q for q in (0, 0.4, 0.75, 1)]
    out = [
        op.move(step, (dx, 0, clear), span=(t[0], t[1])),
        op.move(step, (0, dy, 0), span=(t[1], t[2])),
        op.move(step, (0, 0, up - lo[2] - before[2] - clear), span=(t[2], t[3])),
    ]
    if spin:
        out.append(op.turn(step, tuple(mid), *spin, span=(t[2], t[3]) if late else (t[1], t[2])))
    return out


def base(o):
    return o.name.split(".")[0]


def middle(o, i):
    v = [q.co[i] for q in o.data.vertices]
    return (min(v) + max(v)) / 2


def split(by, doors):
    """The closed tower's objects by the part they leave with, without the stand-ins for its inside."""
    drop = {"supply": ("back", "inside", "sill"), "disks": ("bayback",), "case": ("fill",)}
    by = {
        n: [o for o in obs if not base(o).startswith("fill_") and base(o) not in drop.get(n, ())]
        for n, obs in by.items()
    }
    out = {n: list(by[n]) for n in ("case", "right", "bezel", "dvd", "rear", "ports", "ac")}
    out["case"] = [o for o in out["case"] if not (base(o) == "trim" and middle(o, 0) < 0)]
    edge = [o for o in by["case"] if o not in out["case"]]  # the strip along the rear edge belongs to the side cover
    held = [o for o in out["case"] if base(o) in ("frame", "rail") and middle(o, 0) < 0]
    out["case"] = [o for o in out["case"] if o not in held]
    out |= {
        "left": [*doors["left"], *held],  # the frames inside a foot go with it
        "lid": doors["lid"] + edge,
        "top": [],
        "disk": [[], [], []],
        "psu": [[], []],
        "cage": [],
        "card": [],
    }
    for o in by["cover"]:
        out["top" if base(o) == "cover" else "bezel"].append(o)
    for o in by["disks"]:
        x = middle(o, 0)
        out["disk"][0 if x > 13 else 1 if x > -13.5 else 2].append(o)
    for o in by["supply"]:
        if base(o) in ("rail", "psurod"):
            out["case"].append(o)
        else:
            out["psu"][0 if middle(o, 2) > 315.4 else 1].append(o)
    for o in by["cards"]:
        frame = base(o) in ("cw", "cageback", "press", "guard", "latch")
        out["cage" if frame or middle(o, 0) > 2 else "card"].append(o)
    return out


def materials(m, a):
    m["inside"] = pl.material("zxinside", "#ffffff", 0.5, tex=f"{a}/zx_inside.png")
    return m


def open_kit(a, arts):
    from machines import zx6000 as u

    m = materials(u.materials(a), a)
    was = split(*u.tower(m, arts))
    arts = arts | {"xt": arts["inside"]}
    parts, last = [], {}

    def go(step, p0, p1, *v):
        return op.move(step, v, span=(p0, p1))

    def add(pid, name, obs, motions, note="", **kw):
        place(obs, u.UNIT)
        last[pid] = motions(obs) if callable(motions) else motions
        parts.append(op.Part(pid, name, obs, last[pid], note=note, **kw))

    def out(step, p0, p1, x, z, *pre, **kw):
        """Straight to the table after the motions `pre`."""
        return lambda obs: [*pre, *lay(step, p0, p1, obs, x, z, pre=pre, **kw)]

    def swing(step, at, axis, deg, *spans):
        """Out and, at the end, upright again."""
        return [
            op.hinge(step, tuple(p + q for p, q in zip(at, u.UNIT, strict=True)), axis, q, span=s)
            for q, s in zip((deg, -deg), spans, strict=True)
        ]

    up = (0, 0, 1)
    add(
        "chassis",
        "Chassis",
        [*was["case"], *was["right"], *was["rear"], *unit.case(m, arts)],
        [],
        "Sheet steel. The same box lies on its side in the rack version of the machine.",
        ao=(1024, 1024),
    )
    add(
        "panel_left",
        "Left side",
        was["left"],
        out(
            1,
            0.6,
            1,
            -710,
            -130,
            *swing(1, (-61, 0, 0), (0, 1, 0), -38, (0.32, 0.5), (0.6, 0.76)),
            go(1, 0.32, 0.5, -10, 0, 78),
            spin=((up, 60),),
            late=True,
        ),
        "One bent sheet forms the side and half of the foot.",
        ao=(512, 512),
    )
    add(
        "panel_cover",
        "Metal side cover",
        was["lid"],
        out(2, 0.12, 1, 780, -130, go(2, 0, 0.12, 0, 14, 0), spin=((up, -60),), late=True),
        "Holds the air in, so that the fans can move it past everything that gets hot.",
        ao=(512, 512),
    )
    add(
        "cover_top",
        "Top cover",
        was["top"],
        out(3, 0.1, 0.5, 0, -88, go(3, 0, 0.1, 0, 0, 50)),
        "Arched like the round of the front panel.",
        ao=(256, 512),
    )
    add(
        "panel_front",
        "Front panel",
        was["bezel"],
        out(
            3,
            0.65,
            1,
            -410,
            -110,
            *swing(3, (0, -335, 34), (1, 0, 0), 22, (0.4, 0.55), (0.65, 0.8)),
            go(3, 0.5, 0.65, 0, -70, 15),
            spin=((up, -90),),
        ),
        "Behind the fins are the faces of the power supplies.",
        ao=(512, 512),
    )
    add(
        "cage_cards",
        "Card cage",
        [*was["cage"], *unit.cage(m, arts)],
        out(4, 0.06, 0.6, -490, 60, go(4, 0, 0.06, -16, -6, 0)),
        "Holds three PCI slots and one AGP slot on a riser board.",
        ao=(512, 512),
    )
    held = last["cage_cards"]
    slid = [*held, go(4, 0.6, 0.7, 0, -24, 0)]
    add(
        "cage_side",
        "Cover of the card cage",
        unit.cage_side(m, arts),
        lambda obs: [slid[-1], *lay(4, 0.7, 1, obs, -490, 195, spin=(FLAT,), pre=slid)],
        "Its label shows how to add memory and cards.",
        parent="cage_cards",
    )
    free = [*held, go(5, 0, 0.12, 0, -6, -16)]
    add(
        "card_graphics",
        "Graphics card",
        [*was["card"], *unit.card(m, arts)],
        lambda obs: [free[-1], *lay(5, 0.12, 0.6, obs, -490, 335, spin=((up, 180),), pre=free)],
        "Two DVI sockets and a socket for stereo glasses.",
        parent="cage_cards",
        ao=(512, 512),
    )
    add(
        "cable_power",
        "Power leads",
        unit.cable_power(m, arts),
        out(5, 0.36, 0.8, -470, 405, go(5, 0.3, 0.36, 0, 0, -3), spin=(FLAT,)),
        "Feed the system board from the power supplies.",
    )
    add(
        "cable_drive",
        "Drive cable",
        unit.cable_drive(m, arts),
        out(5, 0.5, 1, -470, 520, spin=(FLAT,)),
        "From the DVD drive to the system board.",
    )
    add(
        "drive_optical",
        "DVD drive",
        [*was["dvd"], *unit.optical(m, arts)],
        out(6, 0.2, 0.7, 430, 325, go(6, 0, 0.2, 0, -160, 0), spin=(FLAT,)),
        "A slim drive, standing on edge.",
        ao=(256, 256),
    )
    for i in range(3):
        p = 0.2 * (2 - i)  # the one nearest the open side first and farthest away
        add(
            f"drive_{i}",
            f"Hard disk {i}",
            [*was["disk"][i], *unit.disk(m, arts, i)],
            out(6, 0.25 + p, 0.6 + p, 440 + 180 * i, 190, go(6, 0.05 + p, 0.25 + p, 0, -205, 0), clear=130),
            "3.5-inch Ultra320 SCSI disk in a hot-plug carrier.",
            ao=(256, 256),
        )
    for i, name in enumerate(("Upper", "Lower")):
        p = 0.3 * i
        add(
            f"psu_{i + 1}",
            f"{name} power supply",
            [*was["psu"][i], *unit.supply(m, arts, i == 0)],
            out(7, 0.25 + p, 0.7 + p, 430 + 165 * i, 70, go(7, p, 0.25 + p, 0, -185, 0)),
            "650 watts.",
            ao=(256, 256),
        )
    add(
        "board_status",
        "Lamp board",
        unit.lamps(m, arts),
        out(7, 0.6, 1, 860, 330, spin=(FLAT,)),
        "Carries the power key and the diagnostic lamps.",
    )
    add(
        "duct_air",
        "Air cover",
        unit.air_cover(m, arts),
        out(8, 0, 0.5, 480, 510, spin=(FLAT,)),
        "Leads the air of the two fans through the processor coolers.",
    )
    add(
        "fan_cpu",
        "Processor fans",
        unit.fans_cpu(m, arts),
        out(8, 0.12, 0.62, 745, 70),
        "Fans 1A and 1B in their duct.",
        ao=(256, 256),
    )
    add(
        "fan_memory",
        "Memory fan",
        unit.fan_memory(m, arts),
        out(8, 0.24, 0.74, 550, 330),
        "Fan 2 blows over the memory.",
        ao=(256, 256),
    )
    add(
        "fan_cards",
        "Card fan",
        unit.fan_cards(m, arts),
        out(8, 0.36, 0.86, 640, 330, clear=130),
        "Fan 3 cools the card cage. Its lavender frame shows how it turns out.",
        ao=(256, 256),
    )
    add(
        "disk_backplane",
        "Disk backplane",
        unit.backplane(m, arts),
        out(
            8, 0.6, 1, 750, 330, go(8, 0.42, 0.48, 0, 16, 0), go(8, 0.48, 0.6, -190, 0, 0), spin=((up, 90),), clear=260
        ),
        "The disks plug straight into it.",
    )
    add(
        "ram",
        "Memory",
        board.memory(m, arts),
        out(9, 0, 0.5, 0, 455, spin=(FLAT,)),
        "Eight DDR modules, fitted in matched pairs.",
        ao=(512, 512),
    )
    for i in range(2):
        add(
            f"cpu_{i}",
            f"Itanium 2 processor {i}",
            board.processor(m, arts, i),
            out(9, 0.3, 1, (-110, 110)[i], 365, spin=(FLAT,), clear=(50, 0)[i], late=True),
            "The processor under its copper cooler, with its power pod beside it.",
        )
    add(
        "power_inlets",
        "Power connectors",
        [*was["ac"], *unit.inlets(m, arts)],
        out(10, 0.08, 0.5, 0, 560, go(10, 0, 0.08, 0, -26, 0), spin=(FLAT,)),
        "Two screws hold them to the rear wall. The upper one is capped here.",
    )
    add(
        "mainboard",
        "System board",
        [*was["ports"], *board.board(m, arts)],
        out(
            10,
            0.48,
            1,
            0,
            150,
            go(10, 0.4, 0.48, 0, -26, 0),
            spin=(FLAT,),
        ),
        "HP's zx1 chipset sits under the large cooler.",
        ao=(1536, 1536),
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "motions": ROOT}
