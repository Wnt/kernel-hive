"""The SPARCstation Voyager taken apart in the order of Sun's service manual, chapters 7 to 10. The closed model gives every outside part;
this file adds the inside of a machine with its colour panel, the disk of 340 MB, the diskette drive and one memory card of 16 MB.
Sources, sizes and estimates: voyager.sources.md, "Inside".
"""

import math

import openable as op
import pipeline as pl

from machines import merge
from machines import voyager_boards as board
from machines import voyager_inart as inart
from machines import voyager_units as unit

STEPS = ["Slide the power supply door to the left, pull the ring and draw out the power supply", "Take the rubber plugs and two screws out of each end cap and slide the caps off", "Slide the rear cover back and lift it off", "Undo two captive screws and lift the display out of its connector",
         "Lift the front cover off", "Slide the bottom front cover off, unplug the disk's cable and take out the hard disk", "Unplug the flex cable, loosen the lever and take out the diskette drive", "Undo two screws from below and draw the bottom rear cover off the ports", "Pull out the memory card, then unplug the DC/DC converter and lift it off",
         "Undo two screws, push the CPU board up out of its socket and lift off its card cage and clock chip", "Unclip the speaker, then take out the video, infrared and I/O boards"]  # fmt: skip


def open_art(a):
    return {"inside": inart.artwork(a)}


def spot(objs, turns, goal):
    """Moves that bring the middle of `objs` to goal (x, y) and its lowest point to z: (pivot, move) after the turns."""
    from mathutils import Matrix, Vector

    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo, hi = (Vector([f(p[i] for p in pts) for i in range(3)]) for f in (min, max))
    mid = (lo + hi) / 2
    r = Matrix.Identity(3)
    for axis, deg in turns:
        r = Matrix.Rotation(math.radians(deg), 3, Vector(axis)) @ r
    q = [r @ (p - mid) + mid for p in pts]
    a, b = (Vector([f(p[i] for p in q) for i in range(3)]) for f in (min, max))
    return tuple(mid), (goal[0] - (a.x + b.x) / 2, goal[1] - (a.y + b.y) / 2, goal[2] - a.z)


def away(step, objs, path, goal, turns=(), when=(0.5, 0.75), flat=(0.55, 0.85), down=(0.8, 1.0)):
    """First the moves of `path` ((from, to), (x, y, z)), then across to the goal, turned on the way, and down."""
    at, need = spot(objs, turns, goal)
    out = [op.move(step, v, span=s) for s, v in path]
    rest = [n - sum(v[i] for _, v in path) for i, n in enumerate(need)]
    out.append(op.move(step, (rest[0], rest[1], 0), span=flat))
    out.append(op.move(step, (0, 0, rest[2]), span=down))
    if turns:
        out.append(op.turn(step, at, *turns, span=when))
    return out


def sort(objs, table):
    """Objects by the start of their names; what no row claims is under None."""
    out = {}
    for o in objs:
        key = next((k for k, names in table.items() if o.name.startswith(names)), None)
        out.setdefault(key, []).append(o)
    return out


def open_kit(a, arts):
    from machines import voyager as closed

    desk = closed.build(a, arts)
    desk["groups"]["monitor"].append(desk["glass"])  # a flat panel has no tube_edge for `closed` to know it by
    picture = desk["glass"]
    old = op.closed(desk, "system", "monitor")
    old["monitor"].remove(picture)
    m = {q.name.split(".")[0]: q for q in pl.bpy.data.materials}
    m["inside"] = pl.material("voyagerinside", "#ffffff", 0.5, tex=f"{a}/voyager_inside.png")
    s = sort(old["system"], {
        "gone": ("floor", "tunnel", "frame", "deck", "ledge", "cardcage"), "feet": ("foot",), "front": ("frontcover", "crossbar", "shelf", "pocket"),
        "base": ("basefront", "irlens", "live_lamp", "led", "sole", "d_station", "d_voyager"), "rear": ("baserear", "portpanel", "swknob", "hook", "d_i_", "d_service"), "floppy": ("floppy", "live_flap", "drive", "rail"), "cards": ("cardblank", "live_button"),
    })  # fmt: skip
    for o in s.pop("gone"):
        pl.bpy.data.objects.remove(o)
    unit.fit(m, s["front"], s["rear"])
    for o in s["rear"]:
        if o.name.startswith("portpanel"):
            unit.openings(m, o)
    parts = []

    def add(pid, name, objs, motions, note, **kw):
        merge(objs, [(m["dark"], m["black"])])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    big, mid, low = (1536, 1536), (768, 768), (256, 256)
    lie, face = ((1, 0, 0), -90), (((1, 0, 0), 90), ((0, 0, 1), 180))
    add(
        "chassis",
        "Chassis",
        unit.chassis(m, arts, s["feet"]),
        [],
        "Sheet metal with a tunnel for the power supply. The boards hang on both sides of the wall behind it.",
        ao=big,
    )
    q = old["panel_door"]
    add(
        "panel_door",
        "Power supply door",
        q,
        [op.move(1, (-130, 0, 0), span=(0, 0.3)), op.move(1, (-280, 50, 0), span=(0.25, 0.6))],
        "The mains plug goes through it.",
        ao=low,
    )
    q = unit.supply(m, arts)
    add(
        "psu",
        "Power supply",
        q,
        [op.move(1, (-292, 0, 0), span=(0.45, 0.95)), op.move(1, (0, 0, -2.4), span=(0.93, 1))],
        "60 watts. A lithium-ion battery pack of the same size could take its place in the tunnel, and the machine ran without a mains socket.",
        ao=mid,
    )
    q = old["panel_right_cap"]
    add(
        "panel_right_cap",
        "Right cap",
        q,
        away(2, q, [((0, 0.5), (120, 0, 0))], (296, 128, 0)),
        "It has the slot for diskettes and the opening for two PC Cards.",
        ao=mid,
    )
    q = old["panel_left_cap"]
    add(
        "panel_left_cap",
        "Left cap",
        q,
        away(2, q, [((0, 0.5), (-120, 0, 0))], (-296, 128, 0)),
        "The four sockets on it are for sound.",
        ao=mid,
    )
    q = old["panel_rear_cover"]
    add(
        "panel_rear_cover",
        "Rear cover",
        q,
        away(3, q, [((0, 0.25), (0, 90, 0)), ((0.2, 0.5), (0, 0, 200))], (-350, 262, 0)),
        "Sixty-one slots let the warm air out.",
        ao=big,
    )

    mon = sort(old["monitor"], {"foot": ("bracket",)})
    shell = mon[None]
    hinge, tilt = (0, -3.4, 209.0), -(90 - 16.6 - 18.2)
    pts = [o.matrix_world @ v.co for o in shell for v in o.data.vertices]
    c, n = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    ys = [hinge[1] + c * (p.y - hinge[1]) - n * (p.z - hinge[2]) for p in pts]
    zs = [hinge[2] + n * (p.y - hinge[1]) + c * (p.z - hinge[2]) for p in pts]
    dx, dy, dz = -405 - sum(f(p.x for p in pts) for f in (min, max)) / 2, -255 - (min(ys) + max(ys)) / 2, -min(zs) + 1.0
    go = [
        op.move(4, (0, 0, 60), span=(0, 0.3)),
        op.move(4, (0, -120, 60), span=(0.28, 0.5)),
        op.move(4, (dx, dy + 120, 0), span=(0.45, 0.85)),
        op.hinge(4, hinge, (1, 0, 0), tilt, span=(0.5, 0.85)),
        op.move(4, (0, 0, dz - 120), span=(0.8, 1)),
    ]
    add(
        "display",
        "Display",
        shell,
        go,
        "A 12-inch colour panel of 1024 x 768 dots. The hinge lets it lean back.",
        ao=big,
        mates=("display_foot",),
    )
    add(
        "display_foot",
        "Foot of the display",
        unit.foot(m, arts, mon["foot"]),
        [],
        "Its plug goes straight into the video board and carries both the picture and the power.",
        parent="display",
    )
    add("screen", "Picture", [picture], [], "HotJava, Sun's web browser.", parent="display")

    q = s["front"]
    add(
        "panel_front_cover",
        "Front cover",
        q,
        away(5, q, [((0, 0.12), (0, -14, 0)), ((0.1, 0.45), (0, 0, 172))], (356, 262, 0)),
        "The hinge of the display sits in the pocket at its top.",
        ao=big,
    )
    q = s["base"] + unit.ledge(m)
    add(
        "panel_base_front",
        "Bottom front cover",
        q,
        [op.move(6, (0, -417, 0), span=(0, 0.4))],
        "Behind the dark window in its corner are the lamps and the eye for infrared. Pocket organizers could talk to it without a cable.",
        ao=mid,
    )
    q = unit_scsi = board.scsi(m, arts)
    add(
        "cable_scsi",
        "Disk cable",
        q,
        away(
            6,
            unit_scsi,
            [((0.35, 0.5), (0, -14, 0)), ((0.48, 0.62), (0, -110, 0)), ((0.6, 0.7), (0, 0, 40))],
            (226, -133, 0),
            flat=(0.66, 0.85),
            down=(0.84, 1),
        ),
        "The white tab is there to pull the plug off the disk.",
    )
    q = unit.disk(m, arts)
    add(
        "drive_disk",
        "Hard disk",
        q,
        away(
            6,
            q,
            [((0.6, 0.78), (0, -116, 0)), ((0.76, 0.84), (0, 0, 40)), ((0.82, 0.9), (110, 0, 0))],
            (238, -24, 0),
            flat=(0.88, 0.95),
            down=(0.92, 1),
        ),
        "340 MB, SCSI, made by Toshiba: a 2.5-inch disk for portable computers.",
    )
    q = board.flex(m, arts)
    swing = [
        op.hinge(7, (16, 7.0, 60), (0, 0, 1), d, span=w) for d, w in ((-20, (0.09, 0.22)), (20, (0.38, 0.48)))
    ]  # out from under the CPU board
    add(
        "cable_flex",
        "Flex cable",
        q,
        [
            *swing,
            *away(
                7,
                q,
                [
                    ((0, 0.1), (0, 0, -12)),
                    ((0.09, 0.2), (0, 1.5, 0)),
                    ((0.22, 0.26), (0, 0, 11)),
                    ((0.26, 0.36), (0, -60, 0)),
                    ((0.33, 0.42), (0, 0, 50)),
                ],
                (490, -136, 0),
                (lie,),
                when=(0.48, 0.64),
                flat=(0.36, 0.66),
                down=(0.64, 0.74),
            ),
        ],
        "Printed film that joins the CPU board and the video board round the edge of the wall.",
    )
    q = unit.diskette(m, arts, s["floppy"])
    add(
        "drive_floppy",
        "Diskette drive",
        q,
        away(
            7,
            q,
            [((0.35, 0.45), (8, 0, 0)), ((0.45, 0.6), (0, -70, 0)), ((0.58, 0.7), (0, 0, 50))],
            (354, -136, 0),
            (lie,),
            when=(0.66, 0.84),
            flat=(0.64, 0.88),
            down=(0.86, 1),
        ),
        "For 3.5-inch diskettes of 1.44 MB. It stands on edge behind the right cap.",
        ao=low,
    )
    add(
        "panel_base_rear",
        "Bottom rear cover",
        s["rear"],
        [op.move(8, (0, 126, 0))],
        "Its ports stay on the I/O board.",
        ao=mid,
    )
    q = board.memory(m, arts)
    add(
        "ram_1",
        "Memory card",
        q,
        away(
            9,
            q,
            [((0, 0.25), (0, 0, 66)), ((0.2, 0.4), (0, -110, 0))],
            (285, -432, 0),
            face,
            when=(0.35, 0.55),
            flat=(0.3, 0.55),
            down=(0.5, 0.65),
        ),
        "16 MB on a card as large as a credit card. With two cards the Voyager has up to 80 MB.",
    )
    q = board.converter(m, arts)
    add(
        "converter",
        "DC/DC converter",
        q,
        away(
            9,
            q,
            [((0.4, 0.48), (0, 0, 9)), ((0.46, 0.58), (0, 32, 0)), ((0.56, 0.7), (0, 0, 80))],
            (404, -432, 0),
            face,
            when=(0.7, 0.88),
            flat=(0.68, 0.9),
            down=(0.88, 1),
        ),
        "It makes the voltages for the boards out of the 16.8 volts of the power supply or the battery.",
        ao=low,
    )
    q = board.cpu(m, arts)
    add(
        "mainboard",
        "CPU board",
        q,
        away(
            10,
            q,
            [((0, 0.2), (0, 0, 170)), ((0.18, 0.36), (0, -120, 0))],
            (404, -280, 0),
            face,
            when=(0.32, 0.6),
            flat=(0.3, 0.62),
            down=(0.58, 0.72),
        ),
        "Its lower edge plugs into the I/O board. Chips for Ethernet, ISDN and sound stand below the processor.",
        ao=big,
    )
    add(
        "ic_cpu",
        "microSPARC-II processor",
        board.processor(m, arts),
        [],
        "32 bits, made by Fujitsu. The Voyager runs it at 60 MHz.",
        parent="mainboard",
        ao=low,
    )
    add(
        "ic_nvram",
        "Clock chip",
        board.clock(m, arts),
        [op.move(10, (0, 34, 0), span=(0.75, 1))],
        "It keeps the time, the settings and the machine's address, with a lithium battery inside.",
        parent="mainboard",
        ao=low,
    )
    add(
        "cage_cards",
        "Card cage",
        board.cage(m, arts, s["cards"]),
        [op.move(10, (0, 38, 0), span=(0.75, 1))],
        "Room for two PC Cards. The two buttons push them out.",
        parent="mainboard",
        ao=low,
    )
    q = unit.speaker(m, arts)
    add(
        "speaker",
        "Speaker",
        q,
        away(
            11,
            q,
            [((0, 0.12), (0, -60, 0)), ((0.1, 0.2), (0, 0, 10))],
            (-196, -290, 0),
            (lie,),
            when=(0.15, 0.3),
            flat=(0.15, 0.35),
            down=(0.3, 0.42),
        ),
        "Two clips hold it on the wall.",
    )
    q = board.video(m, arts)
    add(
        "board_video",
        "Video board",
        q,
        away(
            11,
            q,
            [((0.15, 0.2), (0, 0, -4)), ((0.2, 0.35), (0, -70, 0)), ((0.33, 0.42), (0, 0, 60))],
            (-58, -270, 0),
            (lie,),
            when=(0.36, 0.55),
            flat=(0.36, 0.6),
            down=(0.58, 0.7),
        ),
        "The violet chip draws, the Bt445 turns its numbers into colours.",
        ao=mid,
    )
    q = board.ir(m, arts)
    add(
        "board_ir",
        "Infrared board",
        q,
        away(11, q, [((0.4, 0.52), (0, 0, 70))], (120, -270, 0), flat=(0.5, 0.72), down=(0.7, 0.8)),
        "Three clear lamps send, the black eye beside them receives.",
        ao=low,
    )
    q = board.io(m, arts, s[None])
    add(
        "board_io",
        "I/O board",
        q,
        away(
            11,
            q,
            [((0.45, 0.5), (0, 0, 4)), ((0.5, 0.62), (0, 54, 0)), ((0.6, 0.76), (0, 0, 205))],
            (0, -142, 0),
            flat=(0.74, 0.9),
            down=(0.88, 1),
        ),
        "It holds the ports, and in its brown socket stands the CPU board.",
        ao=mid,
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "monitor"], "at": (0, 0, 0)}


__all__ = ["open_art", "open_kit"]
