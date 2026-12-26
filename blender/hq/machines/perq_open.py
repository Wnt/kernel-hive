"""The PERQ cabinet that opens: what the closed model leaves out of the frame, the parts, their order and their ways.

Order: covers as in the closed model, then what a picture shows out of its place: floppy drive, cables, boards, disk, supply,
fans, backplane. How far each part travels is chosen so that all of them can be seen; no picture shows that."""

import math

try:
    import bpy
except ImportError:  # the artwork stage has no Blender
    bpy = None

import geo
import inside
import openable as op

from machines import perq_disk as hdd
from machines import perq_inside as pin
from machines import perq_layout as lay
from machines import place

FANS = {
    "fanplate",
    "fanframe",
    "fanback",
    "fanhub",
    "fancap",
    "flash",
    "gap",
    "blade",
    "wire",
    "guard",
    "fanscrew",
    "knobslot",
    "knobstrip",
    "knob",
    "p_cheat",
}
BACK = {
    "board",
    "p_board",
    "dblock",
    "shell",
    "contacts",
    "jack",
    "bore",
    "bncnut",
    "bncbody",
    "bncbarrel",
    "bncwell",
    "bncpin",
    "bncear",
    "gflange",
    "gshell",
    "gfloor",
    "gtongue",
    "gfinger",
    "gfingers",
    "gpost",
    "gbore",
}
DRIVE = {
    "ddoor",
    "dface",
    "dfaceback",
    "dguide",
    "dlug",
    "dlens",
    "dbody",
    "dcheek",
    "dhead",
    "dgroove",
    "dsill",
    "dlatch",
    "dtab",
    "dvoid",
    "dlower",
    "dbutton",
}

STEPS = [
    "Pull off the front panel",
    "Pull off the rear panel",
    "Lift off the top cover",
    "Take off the side sheets",
    "Slide out the floppy drive",
    "Unplug the ribbon cables",
    "Slide out the circuit boards",
    "Take out the hard disk",
    "Take the covers off the hard disk",
    "Slide out the power supply",
    "Pull off the fan plate",
    "Take out the backplane",
]


def kind(ob):
    return ob.name.split(".")[0]


def mean_y(ob):
    return sum(v.co.y for v in ob.data.vertices) / len(ob.data.vertices)


def bundle(k, way, colours, r):
    """Tied wires along `way`: one in the middle, the others round it, turning a little and lying unevenly."""
    pts = inside.smooth(way, 3)
    pts = [geo.Vector(p) for p in pts]
    side = None
    rows = [[] for _ in colours]
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.orthogonal() if side is None else side - d * side.dot(d)
        side.normalize()
        up = d.cross(side)
        for j, row in enumerate(rows):
            a = 2 * math.pi * j / (len(rows) - 1) + 0.09 * i
            e = 0 if j == 0 else 2.05 * r * (1 + 0.24 * math.sin(i * 0.5 + j * 2.1))
            row.append(tuple(p + side * (e * math.cos(a)) + up * (e * math.sin(a))))
    for j, (row, c) in enumerate(zip(rows, colours, strict=True)):
        k.wire(row, r * (1.08 if j % 3 == 0 else 0.92), c, 5)


def frame(m, arts, unit):
    """Rest of the frame, in the taupe of the closed model's: beam and floor rail that carry the disk, mid plate, drive rails,
    switches on the bar, box with the relays, harness of the rear."""
    b = bpy.data.materials["taupe"]
    beam = [(-72, 462), (-18, 462), (-18, 501), (-19.6, 501), (-19.6, 463.6), (-70.4, 463.6), (-70.4, 501), (-72, 501)]
    out = [geo.prism("beam", beam, "y", 26, 625, b)]
    for y in (26, 623.4):
        out.append(geo.box("beamend", (50.8, 1.6, 37), (-45, y + 0.8, 463.8), b, 0))
    out.append(geo.box("floorrail", (48, 540, 3), (-42, 330, 63.2), b, 0))
    for y0, y1 in ((60, 140), (520, 600)):
        for x in (-65.2, -18.8):
            out.append(geo.box("railleg", (1.6, y1 - y0, 23), (x, (y0 + y1) / 2, 40.2), b, 0))
    out.append(geo.box("midplate", (281, 1.6, 114), (-6.5, 411, 502.5), b, 0))
    for y in (120, 300):
        out.append(geo.box("driverail", (293, 18, 16), (0, y, 525.6), b, 0.6, 1))
    out.append(geo.box("topbar", (293, 18, 13), (0, 411, 653.5), b, 0.6, 1))
    floor = geo.box("floor", (278, 616, 0.8), (0, 335, 40.1), m["perfb"], 0)
    pin.tiled([floor])
    out.append(floor)
    danger = [geo.box("dback", (82, 1.4, 201), (-97, 609, 235), b, 0)]
    for x in (-138, -57.4):
        danger.append(geo.box("dside", (1.4, 25, 201), (x + 0.7, 621, 235), b, 0))
    for z in (235, 434.6):
        danger.append(geo.box("dend", (79, 25, 1.4), (-97, 621, z), b, 0))
    danger.append(geo.box("dbracket", (24, 1.6, 30), (-143, 608, 256), b, 0))
    out += danger
    k = pin.Set(arts["in_uv"], arts["in"])
    y = 609.8
    k.quad([(-58, y, 236.6), (-136, y, 236.6), (-136, y, 434), (-58, y, 434)], "danger")
    for x in (-72, -120):  # relays in their clear cases
        k.at(x, 621, 352).box(27, 22, 38, "relay", floor=True, taper=0.6)
        k.at(x, 632.1, 358).box(15, 0.8, 22, "zincplate")
    for x in (-76, -114):
        k.at(x, 617, 262).box(25, 15, 25, "molex", floor=True)
        k.at(x, 627, 265).box(21, 6, 19, "molex", floor=True)
    k.at(-63, 610, 292, rx=-90).tube([(4, 0), (4, 8), (2.5, 9)], "red", "z", 12)
    # crossbar: toggle, sliding interlock with its knob, nuts
    f = 22.4
    k.at(-47, f - 0.6, 509).box(17, 1.6, 17, "black")
    k.at(-47, f - 2.2, 514).box(8, 3.4, 7, "black", floor=True)
    k.at(47, f - 0.3, 510).box(40, 0.8, 20, "black")
    k.at(51, f - 0.9, 511).box(31, 0.8, 18, "white")
    for x in (-114, 105):
        k.at(x, f, 519, rx=90).tube([(4.6, 0), (4.6, 2), (3, 2.6)], "tin", "z", 6)
    for s, rect, y0, y1 in ((1, "right", 26, 40), (-1, "left", 40, 26)):
        x = s * 161.15
        k.at().quad([(x, y0, 408), (x, y1, 408), (x, y1, 482), (x, y0, 482)], rect)
    # inner bundle: from the upper bay down in front of the rear post, over the floor and along the foot of the backplane
    red = ("red", "black", "wbrown", "red", "black", "red", "worange", "black")
    bundle(k, [(-118, 603, 497), (-140, 606, 489), (-164, 616, 468), (-168, 618.6, 420), (-167, 618, 330), (-168, 618.6, 240),
               (-167, 618.4, 150), (-158, 618, 86), (-132, 627, 59), (-90, 632, 53), (-40, 632, 52), (30, 632, 51.4), (110, 632, 51.4)], red, 2.0)  # fmt: skip
    # outer bundle: from the relays' supply down behind the post to the mains plate
    pale = ("black", "white", "black", "black", "wgreen", "white")
    bundle(k, [(-110, 606, 497), (-119, 630, 491), (-134, 650, 476), (-141, 656.5, 440), (-139, 657.5, 360), (-142, 657, 280),
               (-140, 657, 205), (-130, 652, 168), (-104, 640, 148), (-84, 626, 129)], pale, 1.8)  # fmt: skip
    for j, x in enumerate((-114, -76)):  # from the two plugs of the box to the bundle
        for i, c in enumerate(("white", "black", "wgreen", "white")):
            q = i * 4.4 - 6.6
            inside.cable(
                k,
                [
                    (x + q, 632, 272),
                    (x + q * 0.8 - 4, 643, 268 - j * 8),
                    (-122 + i, 650 + j, 258 - j * 16 - i * 2),
                    (-133, 655, 262 - j * 12 - i * 2),
                    (-139, 657, 280 - j * 10 - i * 2),
                ],
                1.4,
                c,
                5,
                4,
            )
    for z in (446, 372, 296, 214, 140):  # white ties, their tails pointing out
        k.at(-167.6, 618.2, z).box(13.4, 13, 3, "wtie", floor=True)
        k.at(-172, 608, z + 0.6).box(3, 8, 1.8, "wtie", floor=True)
    for z in (430, 356, 284, 212):
        k.at(-140.5, 657, z).box(11.6, 11.4, 2.8, "wtie", floor=True)
        k.at(-148.5, 658, z + 0.6).box(8, 2.6, 1.6, "wtie", floor=True)
    k.at()
    bundle(k, [(-126, 600, 500), (-131, 594, 518), (-132, 560, 523), (-131, 500, 522.4), (-129, 440, 523), (-122, 418, 535), (-108, 414.6, 558)],
           ("red", "black", "blue", "wbrown", "red", "black", "white"), 1.9)  # fmt: skip
    for y in (560, 500, 440):
        k.at(-131.6, y, 516.2).box(13.6, 2.8, 13.4, "wtie", floor=True)
    k.at(-98, 626, 67).box(
        88, 15.6, 60, "black", floor=True
    )  # behind the mains plate, where the closed model has a longer one
    out.append(k.make("bits_frame", m["bits"]))
    return place(out, unit)


def interlock(m, arts):
    """Knob of the safety switch, held in by the front panel as long as that is on."""
    k = pin.Set(arts["in_uv"], arts["in"])
    k.at(52, 36.6, 520, rx=90).tube([(4.6, 0), (4.6, 12), (5.6, 13), (5.6, 17), (4, 18.2)], "knob", "z", 18)
    return [k.make("bits_interlock", m["bits"])]


def open_kit(arts, m, shell, unit):
    def at(x, y, z):
        return (x + unit[0], y + unit[1], z)

    system = shell["system"]
    for ob in [o for o in system if kind(o) in ("dskirt", "mainsbox")]:
        if kind(ob) == "dskirt":  # closes the gap round the drive; comes with the panel
            shell["panel_front"].append(ob)
        else:
            bpy.data.objects.remove(ob)
            system = [o for o in system if o is not ob]
    system = [o for o in system if o not in shell["panel_front"]]
    for ob in [o for o in system if kind(o) == "rail" and mean_y(o) - unit[1] < 200]:
        system = [o for o in system if o is not ob]  # pictures of the open frame show no bar above the drive
        bpy.data.objects.remove(ob)
    fans = [o for o in system if kind(o) in FANS]
    back = [o for o in system if kind(o) in BACK]
    drive = [o for o in system if kind(o) in DRIVE]
    rest = [o for o in system if o not in fans and o not in back and o not in drive]
    bare = [o for o in back if kind(o) != "board"]
    for ob in back:
        if kind(ob) == "board":
            bpy.data.objects.remove(ob)

    def new(obs):
        return place(obs, unit)

    P, mv, hinge = op.Part, op.move, op.hinge
    cards = {}
    for name in ("cpu", "mem", "iob"):
        cards[name] = new(pin.card(m, arts, name))

    def out(name, dx, order):
        x = lay.SLOT[name]
        t = order * 0.12
        return [
            mv(7, (0, -565, 0), (t, t + 0.5)),
            hinge(7, at(x, lay.FRONT, 300), (0, 0, 1), -46, (0.72, 1)),
            mv(7, (dx, 0, 0), (0.7, 1)),
        ]

    disk_way = [
        mv(8, (-330, 0, 0), (0.25, 1)),
        hinge(9, at(-80, 325, 260), (0, 0, 1), -128, (0.25, 0.62)),
        mv(9, (-160, 0, 0), (0.25, 0.6)),
    ]
    parts = [
        P("frame", "Frame", [*rest, *frame(m, arts, unit)], [], ao=(1536, 1536), note="Welded steel. The box at the rear holds the power relays."),
        P("switch_interlock", "Interlock switch", new(interlock(m, arts)), [mv(1, (0, -14.4, 0), (0.05, 0.2))], note="Pushed in by the front panel; it stops the machine when the panel comes off."),
        P("panel_front", "Front panel", shell["panel_front"], [mv(1, (0, -260, 15), (0, 0.35)), mv(1, (650, 0, 0), (0.3, 0.75)), mv(1, (0, 350, 0), (0.75, 1))], ao=(1024, 1024), note="One moulding with grilles for the air. Pulling it off stops the machine."),
        P("panel_rear", "Rear panel", shell["panel_rear"], [mv(2, (0, 290, 0), (0, 0.5)), mv(2, (650, 40, 0), (0.45, 1))], ao=(1024, 1024), note="One moulding, with two round openings for the fans."),
        P("panel_top", "Top cover", shell["panel_top"], [mv(3, (0, 0, 430))], ao=(1024, 1024), note="One folded sheet: the top and the upper part of both sides."),
        P("panel_left", "Left side sheet", shell["panel_left"], [mv(4, (-300, 0, 0), (0, 0.5)), mv(4, (0, 450, 0), (0.3, 0.8)), mv(4, (-374, 0, 0), (0.5, 1))], ao=(512, 512), note="Covers the lower part of the side; the upper part belongs to the top cover."),
        P("panel_right", "Right side sheet", shell["panel_right"], [mv(4, (150, 0, 0), (0, 0.3)), mv(4, (0, 290, 0), (0.2, 0.5)), mv(4, (525, 0, 0), (0.5, 1))], ao=(512, 512), note="Covers the lower part of the side; the upper part belongs to the top cover."),
        P("floppy", "Floppy drive", [*drive, *new(hdd.floppy_body(m, arts))], [mv(5, (0, -400, 0))], ao=(1024, 1024), note="8-inch, an option of the machine."),
        P("cable_floppy", "Floppy drive cable", new(pin.floppy_cable(m, arts)), [], note="Stays with the cage; the drive slides off its plugs."),
        P("cable_io", "I/O board cables", new(pin.io_cables(m, arts)), [mv(6, (0, -25, 0), (0, 0.3)), mv(6, (280, -40, 0), (0.3, 1))], note="JA above JB, from the front of the I/O board to the side of the cage."),
        P("cable_disk", "Hard disk cable", new(pin.disk_cable(m, arts)), [mv(6, (14, 0, 0), (0.2, 0.4)), hinge(6, at(pin.FLAP[0], 0, pin.FLAP[1]), (0, 1, 0), 98, (0.4, 1))], note="Flat cable from the card cage to the hard disk."),
        P("connector_disk", "Hard disk cable plug", new(pin.disk_plug(m, arts)), [mv(8, (0, 9.4, 0), (0, 0.2))], note="Runs under the power supply."),
        P("connector_power", "Hard disk supply plug", new(hdd.power_plug(m, arts)), [mv(8, (0, 19.5, 0), (0, 0.2))], note="Brings power to the hard disk."),
        P("card_cpu", "CPU board", cards["cpu"], out("cpu", -330, 0), ao=(768, 576), note="A 20-bit microcoded processor of TTL chips. The chips with written names hold its fixed tables."),
        P("card_memory", "Memory board", cards["mem"], out("mem", -70, 1), ao=(768, 576), note="Four rows of 64-kilobit chips are filled, four are empty."),
        P("card_io", "I/O board", cards["iob"], out("iob", 200, 2), ao=(768, 576), note="A Z80 looks after the disk, floppy, keyboard, tablet and serial ports."),
        P("hdd", "Hard disk", new(hdd.disk(m, arts)), disk_way, ao=(1024, 1024), note="Shugart SA4000 series, 14-inch platter, turned by a belt."),
        P("hdd_guard", "Belt cover", new(hdd.belt_guard(m, arts)), [mv(9, (-130, 0, 0), (0, 0.25)), mv(9, (0, 0, -20), (0, 0.25))], "hdd", note="It covers the belt between the motor and the platter."),
        P("hdd_cover", "Smoked disk cover", new(hdd.smoked(m, arts)), [mv(9, (190, 0, 0), (0.62, 0.82)), mv(9, (154, 209, 0), (0.78, 1))], "hdd", note="Opened only in a clean room in real life."),
        P("cage", "Card cage", new(pin.cage(m, arts)), [], ao=(1024, 1024), note="Five slots: CPU option, CPU, memory, I/O and I/O option."),
        P("psu", "Power supply", new(pin.supply(m, arts)), [mv(10, (0, 0, 12), (0, 0.15)), mv(10, (300, 0, 0), (0.15, 1))], ao=(512, 512), note="Switching supply. No picture shows its inside, so it stays closed."),
        P("fans", "Fan plate", fans, [mv(11, (0, 230, 0))], ao=(1024, 1024), note="Two 120 mm fans and the switch that stops the machine when the panel is off."),
        P("backplane", "Backplane", new(pin.backplane(m, arts, [])) + bare, [mv(12, (0, 13.4, 0), (0, 0.15)), mv(12, (300, 0, 0), (0.15, 1))], ao=(1024, 1024), note="Carries the slots and the connectors at the rear."),
    ]  # fmt: skip
    wires = ["#c9502a", "#202022", "#c9502a", "#5c408c"]
    ends = {
        "a": op.end("frame", at(-162, 617, 262), (0, 0, 1), (4, 0, 0)),
        "b": op.end("connector_power", at(-149, lay.DISK_REAR - 1, lay.DISK_TOP - 135), (0, 0, -1), (0, 0, 4)),
    }
    lead = {
        "a": op.end("frame", at(-134, 602, 526), (0, 0, 1), (0, 3, 0)),
        "b": op.end("fans", at(-105, 612, 556), (0, -1, 0), (3, 0, 0)),
    }
    return {
        "parts": parts,
        "steps": STEPS,
        "motions": [mv(1, (370, -80, 0))],  # to the middle of the table: its parts go to both sides
        "replaces": ["system", "cables"],
        "cables": [{"wires": wires, "r": 1.4, **ends}, {"wires": ["#202022", "#d8d4c8"], "r": 1.3, **lead}],
        "at": (0, 0, 0),
    }
