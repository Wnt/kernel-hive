"""NeXTstation Color N1200, openable: what comes off, in which order, and what each part is.

The order follows a repair guide and a video of the sister machine (the slab, its screws and its units are the same).
Built in the frame of slab.py (front edge y 0, z up); at the end the slab moves to its place on the desk.
"""

import json

import geo
from machines.indy import boards as ib
from machines import place
from machines.next import boards as bd, inside_art as next_inside_art, layout as lay, slab, units as un
from openable import Part, closed, hinge, move
import pipeline as pl

try:
    import bpy
except ImportError:
    bpy = None

AT = (0, -150, 0)  # the slab on the desk, as in model.py
STEPS = (
    "Switch off, unplug the cords at the back and lift the display off",
    "Undo the one screw at the back, swing the lid up and lift it off",
    "Unplug the ribbon and the power lead, undo one screw and lift the hard disk out",
    "Unplug the black ribbon, undo one screw and lift the diskette drive out",
    "Pull the red plug, undo two screws and lift the fan out",
    "Pull the power plug, undo one screw, then slide the logic board forward and lift it out",
    "Take the memory modules out of their sockets",
    "Slide the power supply forward and lift it out",
)
TRAY = ("pan", "rearpanel", "roof", "bulkhead", "cheek", "fin", "pad")
FLOOR = 5.0


def bare(ob, m, test):
    """Faces that pass `test` lose their paint: the castings are plain magnesium inside."""
    me = ob.data
    me.materials.append(m["bare"])
    k = len(me.materials) - 1
    for f in me.polygons:
        if test(f):
            f.material_index = k


def tray(m, arts, old):
    """The closed machine's tray with its inside: channel, box under the fan, bosses, hooks for the lid."""
    out = [o for o in old if o.name.split(".")[0] != "bulkhead"]
    for o in out:
        n = o.name.split(".")[0]
        if n == "pan":
            bare(
                o,
                m,
                lambda f: (
                    (f.normal.z > 0.2 and f.center.z > 4)
                    or (
                        f.center.z > 5
                        and abs(f.normal.z) < 0.5
                        and f.normal.dot(geo.Vector((0, slab.D / 2, f.center.z)) - f.center) > 0
                    )
                ),
            )
        elif n == "roof":
            bare(o, m, lambda f: f.normal.z > 0.5)
        elif n == "cheek":
            bare(o, m, lambda f: f.normal.x * f.center.x < 0)
        elif n == "rearpanel":
            bare(o, m, lambda f: f.normal.y < -0.8 and f.center.y < slab.D - 2.5)
    b = m["bare"]

    def box(size, at, r=0.0):
        out.append(geo.box("cast", size, at, b, r, 1))

    f0, f1, fy, top = slab.FIN0, slab.FIN1, slab.FIN_Y, lay.FAN[4]
    mid, wide = (f0 + f1) / 2, f0 - f1 + 5
    # the box the fan blows into; six ways lead from it between the fins and out at the back
    box((wide, 2.4, top - slab.FIN_Z + 2), (mid, fy - 1.2, slab.FIN_Z - 2))
    box((wide, 2.4, 1.4), (mid, fy - 1.2, 2.6))
    box((2.4, fy - 15, top - FLOOR), (f0 - 1.2, (fy + 15) / 2, FLOOR))
    box((2.4, fy - 15, top - FLOOR), (f1 - 1.2, (fy + 15) / 2, FLOOR))
    box((wide, 2.4, top - FLOOR), (mid, 15.6, FLOOR))
    x, y = lay.FAN[:2]
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(
                geo.cylinder(
                    "boss", 4.2, FLOOR, top - 0.1, "z", b, (x + sx * lay.FAN_SCREW, y + sy * lay.FAN_SCREW), 12
                )
            )
    box((46, 40, 0.6), (x, y, FLOOR))
    # wall between the supply and the board, with ribs
    box((2.2, slab.D - fy - 4, 7), (f0 - 1.2, (fy + slab.D - 4) / 2, slab.FIN_Z + 1))
    for i in range(6):
        box((2.0, 2.2, 14), (f0 + 0.8, 124 + i * 44, FLOOR))
    # floor: bosses under the board, a low rib, the shelf before the board
    for x, y, r, h in (
        (46.5 - 1, 323, 5, 4.3),
        (lay.SCREW_HOLE[0] - 1, 218, 5, 4.3),
        (-78, 60, 4, 4.3),
        (170, 60, 4, 4.3),
        (168, 318, 4, 4.3),
        (-80, 340, 4, 4.3),
        (-60, 27, 6, 1.4),
        (30, 27, 3.4, 3.8),
    ):
        out.append(geo.cylinder("boss", r, FLOOR - 0.1, FLOOR + h, "z", b, (x, y), 16))
    box((2, 26, 3.6), (-83, 28, FLOOR))
    box((260, 2, 3), (46, 37, FLOOR))
    # hooks along the front, notched rims at the sides
    for i in range(16):
        box((10, 2.4, 2.4), (-172.5 + 23 * i, 9.6, 11.6))
    for i in range(23):
        for s in (-1, 1):
            box((1.8, 8, 2.2), (s * 189.7, 28 + i * 14, 11.8))
    k = ib.loose(arts)
    for i in range(6):  # nuts of the connectors show inside too
        k.box(2, 2, 0.4, "silver", 150 - 40 * i, slab.D - 6, FLOOR)
    return [*out, k.make("bits", m["print"])]


def lid(m, old):
    """Inside of the lid: bare casting with raised fields, marks of the ejector pins and the lug for the screw."""
    shell = next(o for o in old if o.name == "lid")
    mid = geo.Vector((0, slab.D / 2, 30))

    def inside(f):
        n, c = f.normal, f.center
        if n.z < -0.5:
            return c.z > 55 and abs(c.x) < 193
        return abs(n.z) < 0.3 and n.dot(mid - c) > 0 and abs(c.x) < 192.6 and 6 < c.y < slab.D - 6

    bare(shell, m, inside)
    b, z = m["bare"], slab.H - slab.WALL
    out = [*old]

    def down(size, x, y, r=0.0):
        out.append(geo.box("cast", size, (x, y, z - size[2] + 0.02), b, r, 1))

    down((96, 118, 0.5), 126, 72)  # field over the diskette drive
    down((226, 1.2, 0.7), 40, 128)
    down((226, 1.2, 0.7), 40, 312)
    down((1.6, 228, 0.7), -100, 236)
    for x in range(-150, 180, 55):
        for y in (40, 150, 245, 335):
            out.append(geo.cylinder("mark", 3.0, z - 0.35, z + 0.1, "z", b, (x, y), 14))
    for x, y in ((-60, 96), (15, 210), (100, 214), (60, 340)):
        out.append(geo.cylinder("mark", 2.4, z - 2.2, z + 0.1, "z", b, (x, y), 12))
    # lug behind the vents; the screw of the rear panel goes into it
    lug = geo.box("cast", (11, 7, 24), (slab.SCREW, slab.D - slab.PANEL - 5.4, z - 23.9), b, 0.8, 1)
    geo.cut(lug, [geo.cylinder("s", 1.8, slab.D - 14, slab.D, "y", None, (slab.SCREW, 42.6), 12)], m["bare"])
    return [*out, lug]


def insides(a, arts, kit):
    m = bd.materials(a, kit["materials"])
    ink = arts["inside"]
    m["bracket"] = pl.material("bracket", "#a9b1b4", 0.42, 0.55)
    system = kit["system"]
    for g in ("system", "panel_lid", "panel_screw"):
        for o in kit[g]:
            geo.move(o, tuple(-c for c in AT))
    base = [o for o in system if o.name.split(".")[0] in TRAY]
    rest = [o for o in system if o not in base]
    middle = {o: sum((v.co for v in o.data.vertices), geo.Vector()) / len(o.data.vertices) for o in rest}
    # printed symbols lie on the panel; everything else in the row belongs to the board, the inlet to the supply
    prints = [o for o in rest if o.data.materials[0].name == "decal"]
    inlet = [o for o in rest if o not in prints and middle[o].x < -115]
    ports = [o for o in rest if o not in prints and o not in inlet]
    out = {
        "logic_board": bd.board(m, ink, ports),
        "memory": [o for i in range(8) for o in bd.module(m, ink, i)],
        "power_supply": un.supply(m, ink, inlet),
        "cable_power": un.harness(m, ink),
        "fan": un.fan(m, ink),
        "diskette_drive": un.diskette(m, ink),
        "cable_diskette": un.diskette_ribbon(m, ink),
        "hard_disk": un.disk(m, ink),
        "cable_disk": un.disk_leads(m, ink),
        "lid": lid(m, kit["panel_lid"]),
        "lid_screw": kit["panel_screw"],
        "tray": [*tray(m, ink, base), *prints],
    }
    place([o for obs in out.values() for o in obs], AT)
    return out | {
        "display": kit["panel_monitor"], "screen": kit["screen"], "cable_rear": kit["panel_leads"], "soundbox": kit["soundbox"],
        "keyboard": kit["keyboard"], "mouse": kit["mouse"], "cable_desk": kit["cables"],
    }  # fmt: skip


Y = AT[1]
# id: name, note, motions (step, by, span), side of its AO map, parent
RESTS = {"cable_power": ("power_supply",)}  # soft or sliding parts that stay in their holder
INFO = {
    "tray": ("Tray", "Cast magnesium. The fins under the power supply are part of it, and the fan blows between them.", [], 2048, None),
    "soundbox": ("Sound Box", "Holds the speaker, the microphone and the sockets for headphones and keyboard.", [], 1024, None),
    "keyboard": ("Keyboard", "84 keys. The keys for power, volume and brightness are on the keyboard itself.", [], 1024, None),
    "mouse": ("Mouse", "Two buttons, with a ball underneath.", [], 512, None),
    "cable_desk": ("Keyboard and mouse cords", "The mouse plugs into the keyboard, and the keyboard into the Sound Box.", [], None, None),
    "cable_rear": ("Cords at the back", "One plug carries picture, sound, keyboard and power for the Sound Box.", [(1, (0, 30, 0), (0, 0.4))], None, None),
    "display": ("MegaPixel Color Display", "17-inch tube, 1120 by 832 dots.", [(1, (0, 0, 480), (0.4, 1))], 2048, None),
    "screen": ("Screen", "The picture on the tube, in up to 4,096 colours.", [], None, "display"),
    "lid_screw": ("Lid screw", "The only screw on the outside of the machine.", [(2, (0, 25, 0), (0, 0.2)), (2, (0, 0, -30), (0.2, 0.3))], None, None),
    "lid": ("Lid", "Cast magnesium, bare on the inside. The bright edges on the right show through the diskette slot.",
            [hinge(2, (0, Y + 10, slab.RIM), (1, 0, 0), 30, (0.25, 0.6)), (2, (0, -20, 160), (0.6, 0.75)), (2, (0, 394, 0), (0.75, 1))], 2048, None),
    "hard_disk": ("Hard disk", "Seagate ST1480N, 426 MB, SCSI. Its plate holds it clear of the board.", [(3, (0, 0, 150), (0.2, 0.6)), (3, (300, 40, 0), (0.6, 1))], 1024, None),
    "cable_disk": ("Disk cables", "SCSI ribbon and power lead.", [(3, (0, 0, 14), (0, 0.2))], None, "hard_disk"),
    "diskette_drive": ("Diskette drive", "Sony 3.5-inch drive for 2.88 MB disks. There is no eject button: the computer pushes the disk out.", [(4, (0, 0, 120), (0.2, 0.6)), (4, (300, -90, 0), (0.6, 1))], 1024, None),
    "cable_diskette": ("Diskette ribbon", "34 wires between the drive and the logic board, folded to turn the corner.", [(4, (0, 0, 12), (0, 0.2))], None, "diskette_drive"),
    "fan": ("Fan", "The one fan of the machine: it blows down into a box and out between the fins.", [(5, (0, 0, 110), (0, 0.5)), (5, (0, -190, 0), (0.5, 1))], 512, None),
    "cable_power": ("Power cable", "+5 V, +12 V and -12 V for the board.", [hinge(6, (-146, Y + 137, 43), (0, 1, 0), -16, (0, 0.12)), hinge(6, (-146, Y + 137, 43), (0, 1, 0), -55, (0.12, 0.3))], None, "power_supply"),
    "logic_board": ("Logic board", "Motorola 68040 at 25 MHz under the black heat sink, a 56001 signal processor for sound, and twelve bits of colour a dot.", [(6, (0, -22, 0), (0.3, 0.5)), (6, (0, 0, 130), (0.5, 1))], 2048, None),
    "memory": ("Memory modules", "Eight sockets for 72-pin modules, up to 32 MB.", [(7, (0, 0, 70))], 1024, "logic_board"),
    "power_supply": ("Power supply", "Made by Sony: 5 volts at 7 amperes, 12 volts at 4.", [(8, (0, -8, 0), (0, 0.2)), (8, (0, 0, 110), (0.2, 1))], 1024, None),
}  # fmt: skip


def open_art(a):
    return next_inside_art.artwork(a)


def open_kit(a, arts):
    from machines.next import model as desk

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    mats = {q.name: q for q in bpy.data.materials}
    objs = insides(a, arts, closed(kit, *groups) | {"materials": mats})
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        part = Part(
            name, label, objs.pop(name), [q if isinstance(q, dict) else move(*q) for q in moves], parent, note=note, rests=RESTS.get(name, ())
        )
        part.ao = (size, size) if size else None
        made.append(part)
    if objs:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(objs))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
