"""The Presario 5000 tower taken apart. The case, the drive fronts and all that shows at the rear come from the closed
model's own functions; this file sorts them by real part, adds the sheet metal inside and says how everything moves.

The closed model follows a 5320US whose inside no photo shows. The inside follows a tower of the same series with the
same port shield, power supply and drive fronts (presario5000.sources.md, "Inside").
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import presario5000_bays as bays
from machines import presario5000_case as case
from machines import presario5000_inart as inside_art
from machines import presario5000_indrives as drv
from machines import presario5000_inparts as ins
from machines import presario5000_rear as rear
from machines.presario5000_inparts import Kit

FACE = case.FACE
TURN = 72  # degrees the unit turns in the first step
SHIELD_OWN = ("shield", "tongue", "ohole", "d_p_", "dgap", "mdseat")  # what stays when the board leaves


def open_art(a):
    return inside_art.artwork(a)


def mid(o):
    vs = o.data.vertices
    return sum((v.co for v in vs), geo.Vector()) / len(vs)


def split(obs, test):
    yes = [o for o in obs if test(o)]
    return yes, [o for o in obs if o not in yes]


def drop(obs, *names):
    """Remove the closed model's stand-ins for what is inside."""
    out = []
    for o in obs:
        if o.name.startswith(names):
            geo.bpy.data.objects.remove(o)
        else:
            out.append(o)
    return out


def zinc(ob):
    """Lay the spangle picture over a sheet, from whichever side it looks."""
    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        n = [abs(q) for q in p.normal]
        i, j = ((1, 2), (0, 2), (0, 1))[n.index(max(n))]
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = (c[i] / 200 + 0.5, c[j] / 400 + 0.05)
    return ob


def sheet(m, name, x0, x1, y0, y1, z0, z1, holes=()):
    ob = geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["zinc"], 0)
    if holes:
        geo.cut(ob, list(holes), m["zinc"])
    return zinc(ob)


def lining(m, obs, way):
    """Inner face of a sheet that the closed model shows from outside only."""
    out = []
    for o in obs:
        c = o.copy()
        c.data = o.data.copy()
        geo.bpy.context.collection.objects.link(c)
        c.data.transform(geo.Matrix.Translation(way))
        c.data.flip_normals()
        out.append(c)
    return out


def yz_hole(y, z, w, h, r=2.0):
    """Cutter through a sheet that lies in the plane of the side panel."""
    return geo.prism("s", geo.rrect(w, h, r, 2, y, z), "x", -84, -57, None)


def chassis(m, arts, outside):
    """Fixed sheet metal: folded cover, tray, rails round the open side, cages of the drives."""
    out = list(outside)
    out.append(sheet(m, "tray", 77.0, 78.0, -328, -3.2, 1.2, 268))
    for y, z, w, h in ((-292, 90, 40, 120), (-300, 226, 34, 44)):  # pressed fields
        out.append(zinc(geo.prism("tray_field", geo.rrect(w, h, 8, 3, y, z), "x", 75.6, 77.2, m["zinc"], 0.6, 1)))
    # cage of the optical drives and that of the 3.5 inch drives below it
    slots = [yz_hole(-283, 291, 84, 7), yz_hole(-288, 308, 74, 6), yz_hole(-259, 274, 13, 20)]
    out.append(sheet(m, "cage5_side", -76.2, -75.4, -328.4, -238, 261.4, 348, slots))
    out += [
        sheet(m, "cage5_side", 75.4, 76.2, -328.4, -238, 261.4, 348),
        sheet(m, "cage5_floor", -75.4, 66, -328.4, -238, 260.7, 261.3),
    ]
    slots = [
        yz_hole(-283, 224, 14, 13),
        yz_hole(-309, 222, 34, 6),
        yz_hole(-283, 250, 14, 8),
        yz_hole(-309, 250, 34, 6),
    ]
    out.append(sheet(m, "cage3_side", -76.2, -75.4, -328.4, -276.4, 194.6, 260.7, slots))
    out += [
        sheet(m, "cage3_side", 28.2, 29.0, -328.4, -276.4, 194.6, 260.7),
        sheet(m, "cage3_floor", -75.4, 28.2, -328.4, -276.4, 194.6, 195.2),
    ]
    k = Kit(arts)
    for z in (209, 237.6):  # white ends of the levers that lock the 3.5 inch drives
        ends = [
            [(x, y, z + s) for x, s in ((-74.8, -w), (-79.0, 1.5 - w), (-79.0, w - 1.5), (-74.8, w))]
            for y, w in ((-277, 10.5), (-256, 9.0), (-249, 6.5))
        ]
        out.append(geo.loft("lever", [[geo.Vector(p) for p in e] for e in ends], m["cream"]))
    k.slab(-74.6, -40, -327.6, -318, 164, 184, "plastic")  # latch of the disk cage
    k.slab(-77.4, -74.6, -327.6, -314, 161, 186, "plastic")
    # rails of the open side
    x = -86.6
    k.print("rail_long", (x, -170, 324.4), (0, -1, 0), (0, 0, 1), 330, 12.5)
    k.print("rail_long", (x, -166, 6.6), (0, 1, 0), (0, 0, -1), 322, 11)
    k.print("rail_rear", (x, -8.6, 167), (0, 0, 1), (0, 1, 0), 326, 11)
    for x0, x1, y0, y1, z0, z1 in (
        (x + 0.05, x + 0.9, -335, -5, 318.2, 330.6),
        (x + 0.05, x + 0.9, -327, -5, 1.1, 12.1),
        (x + 0.05, x + 0.9, -14, -3.1, 4, 330),
    ):
        k.slab(x0, x1, y0, y1, z0, z1, "steel2")
    k.slab(-87.4, -76.4, -330, -5, 330.6, 331.4, "steel2")
    # curved zinc rail behind the moulding, with its row of dimples
    zs = [13.0 + 305.0 * i / 16 for i in range(17)]
    for z0, z1 in zip(zs, zs[1:], strict=False):
        (a, b), (c, d) = [(case.rear_y(z) + 16.6, case.rear_y(z) + 29.0) for z in (z0, z1)]
        n = k.at()._add([(x, b, z0), (x, a, z0), (x, c, z1), (x, d, z1)])
        k.poly([n, n + 1, n + 2, n + 3], "steel2")
        k.at(x, (a + b + c + d) / 4, (z0 + z1) / 2, ry=-90).tube([(2.4, 0.02), (1.2, 0.5)], "alulit", "z", 8)
    k.at()
    # dark sheet behind the gaps between the drive fronts
    k.slab(27, 75, -322.6, -322, 194, 262, "shadow")
    k.slab(-75, 75, -322.6, -322, 252, 262, "shadow")
    k.slab(-75, 28, -322.6, -322, 195.2, 223, "shadow")
    # ledge and screws of the card brackets, strip beside the ports
    k.slab(-36.2, -35.2, -7.4, -2.8, 14, 104, "steel2")
    for n, z in enumerate(rear.SLOTS):
        if n != 1:
            k.at().slab(-37.3, -36.3, -8.4, -2.8, z - 6.8, z + 6.8, "tin")
        k.at(-37.4, -5.6, z, ry=-90).screw(2.6, 0, 2.2)
    k.at().slab(32.6, 33.6, -12.4, -3.4, 108, 263, "steel2")
    k.slab(22, 33.0, -4.2, -3.2, 108, 263, "steel2")
    out.append(k.make("bits_chassis", m["inside"]))
    return out


def disk_cage(m, arts):
    """Box that holds the hard disk on end, with a field of holes towards the inside of the tower."""
    y0, y1, z1 = -326.6, -296.4, 140.0
    holes = [yz_hole(-311, 96, 20, 30, 3), yz_hole(-311, 26, 20, 26, 3)]
    out = [sheet(m, "hd_side", -62.6, -61.8, y0, y1, 5, z1, holes), sheet(m, "hd_side", 52.8, 53.6, y0, y1, 5, z1), sheet(m, "hd_floor", -61.8, 52.8, y0, y1, 5, 5.8),
           sheet(m, "hd_front", -61.8, 52.8, y0, y0 + 0.7, 5.8, z1), sheet(m, "hd_rear", -61.8, 52.8, y1 - 0.7, y1, 5.8, z1)]  # fmt: skip
    k = Kit(arts)
    k.print("holes", (-4, y1 + 0.06, 72), (-1, 0, 0), (0, 0, 1), 98, 128)
    for z in (30, 98):
        k.at(-62.7, -300.6, z, ry=-90).screw(2.8, 0, 1.6)
    out.append(k.make("bits_cage", m["inside"]))
    return out


STEPS = ["Pull the latch down and take the side panel off", "Pull the front moulding off", "Undo four screws, unplug the leads and lift out the power supply", "Unplug the cables", "Pull out the graphics card",
         "Slide the drives out", "Take out the system board", "Take the cooler, processor and memory off"]  # fmt: skip


def materials(m, a):
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/pre_inside.png")
    m["drivecase"] = pl.material("drivecase", "#b4b7b5", 0.4, 0.45)
    return m


def open_kit(a, arts):
    from machines import presario5000 as desk

    m = materials(desk.materials(a), a)
    turn = geo.Matrix.Rotation(geo.math.radians(desk.LEAN), 3, "X")
    parts = []

    def mv(step, by, span=(0, 1)):
        """Along the tower's own axes, which lean back."""
        return op.move(step, turn @ geo.Vector(by), span)

    def rot(step, at, axis, deg, span=(0, 1)):
        return op.hinge(step, desk.on_desk(*at), turn @ geo.Vector(axis), deg, span)

    def add(pid, name, objs, motions, note="", **kw):
        objs = [o.make("bits_" + pid, m["inside"]) if isinstance(o, Kit) else o for o in objs]
        cbm.swatch(objs, arts["swatch"], m["plate"])
        desk.lean(objs)
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    # the closed model's own pieces, by real part
    front = drop(case.front(m, arts), "fill_")
    side = case.panel(m)
    side += lining(m, side[:1], (1.0, 0, 0)) + rear.panel_edge(m)
    fixed = case.body(m, arts) + rear.frame(m)
    wall = rear.sheet(m)
    fixed += [wall, *lining(m, [wall], (0, -1.0, 0)), *rear.latch(m, arts)]
    whole = rear.rear(m, arts)  # rivets, hooks and the caution label; the rest of it is made piece by piece here
    extra, rest = split(whole, lambda o: o.name.startswith(("rivet", "rivhole", "hook", "d_caution")) and mid(o).z > 14)
    for o in rest:
        geo.bpy.data.objects.remove(o)
    fixed += extra
    ports, keep = split(rear.shield(m, arts), lambda o: not o.name.startswith(SHIELD_OWN))
    fixed += keep
    near = lambda o: abs(mid(o).z - rear.SLOTS[1]) < 8  # noqa: E731
    slots = drop(rear.slots(m, arts), "slot_back", "fill_")
    card, keep = split(
        slots, lambda o: near(o) and not o.name.startswith(("tab_", "slot_rib", "ledge", "rivet", "rivhole"))
    )
    fixed += keep
    supply = drop(rear.supply(m, arts), "fill_")
    screws, supply = supply[-8:], supply[:-8]
    if not all(o.name.startswith(("csw", "d_cross")) for o in screws):
        raise ValueError("the four case screws are no longer the last parts of rear.supply")
    ledge = geo.box("ledge", (148.4, 6, 10.6), (0, FACE + 3.2, 249.8), m["cream"], 0.5, 1)
    whole = bays.bays(m, arts)
    door, rest = split(whole, lambda o: o.name.startswith(("usb_door", "blank")))
    for o in rest:
        geo.bpy.data.objects.remove(o)
    fixed += [ledge, *door]

    add(
        "chassis",
        "Chassis",
        chassis(m, arts, fixed),
        [],
        "Zinc-plated steel; the top and the right side are one painted sheet fixed to it.",
        ao=(1024, 1024),
    )
    add("panel_side", "Side panel", side, [mv(1, (-6, 40, 0), (0.3, 0.45)), mv(1, (-34, 0, 0), (0.45, 0.55)), mv(1, (-110, 0, 0), (0.55, 0.7)), mv(1, (0, 385, 0), (0.7, 1)), mv(2, (290, 0, 20))],
        "One sheet with 39 slots, held by the thumb latch at the rear.", ao=(512, 512))  # fmt: skip
    add(
        "panel_front",
        "Front moulding",
        front,
        [mv(2, (0, -420, 0))],
        "The blue window, the hood and the lid of the CD store come off in one piece.",
        ao=(1024, 512),
    )
    add(
        "cable_optical",
        "Optical drive cable",
        [drv.optical_cable(arts)],
        [mv(3, (-250, 0, 0), (0.25, 0.3)), mv(3, (71, 34, 240), (0.3, 0.4))],  # off both drives and out of the supply's way
        "One flat cable serves both drives.",
    )
    add(
        "cable_disk",
        "Hard disk cables",
        [drv.disk_cable(arts)],
        [mv(4, (-14, 8, 3), (0.00, 0.05)), mv(4, (-165, 0, 0), (0.05, 0.25)), mv(4, (0, -100, 330), (0.27, 0.52))],
        "Data cable and power lead.",
    )
    add(
        "cable_diskette",
        "Diskette drive cable",
        [drv.floppy_cable(arts)],
        [mv(4, (-14, 5, -3), (0.20, 0.25)), mv(4, (-165, 0, 0), (0.25, 0.45)), mv(4, (0, 150, 320), (0.47, 0.72))],
        "34 wires.",
    )
    add(
        "cable_front",
        "Front panel lead",
        [drv.front_cable(arts)],
        [mv(4, (0, 5, 0), (0.00, 0.05)), mv(4, (-14, 12, 0), (0.50, 0.55)), mv(4, (-165, 0, 0), (0.55, 0.75)), mv(4, (0, -215, 330), (0.77, 1.00))],
        "Power button and lamps.",
    )
    z = ins.CARD_Z
    add("card_video", "Graphics card", [*card, ins.video_card(arts)],
        [mv(5, (-14, 0, 0), (0, 0.12)), mv(5, (0, -16, 0), (0.12, 0.2)), mv(5, (-265, 0, 0), (0.2, 0.55)), rot(5, (14, -84, z), (0, 1, 0), 90, (0.55, 0.75)), mv(5, (0, 0, 455), (0.55, 0.85)), mv(5, (0, 225, 0), (0.85, 1))],
        "Drives the monitor.")  # fmt: skip
    for pid, name, zz, kind, by, note in (
        ("drive_dvd", "DVD-ROM drive", 304.2, "dvd", -205, "Reads DVDs and CDs."),
        ("drive_cdrw", "CD-RW drive", 261.6, "cdrw", -205, "Writes CD-R and CD-RW discs."),
    ):
        obs = [geo.move(o, (0, FACE, zz)) for o in drop(bays.optical(m, arts, kind), "fill_")]
        add(pid, name, obs + drv.optical_body(m, arts, zz, FACE), [mv(6, (0, by, 0), (0, 0.6))], note, ao=(256, 256))
    obs = [geo.move(o, (-23.8, FACE, 223.4)) for o in drop(bays.floppy(m), "fill_")]
    add(
        "drive_diskette",
        "Diskette drive",
        obs + drv.floppy_body(m, arts, FACE),
        [mv(6, (0, -205, 0), (0, 0.6))],
        "3.5-inch, 1.44 MB.",
        ao=(256, 256),
    )
    add("cage_disk", "Hard disk cage", disk_cage(m, arts), [mv(6, (0, 34, 8), (0, 0.1)), mv(6, (-160, 0, 0), (0.1, 0.5)), mv(6, (0, -154, 0), (0.5, 0.75))],
        "Stands behind the CD store in the front.", ao=(512, 512))  # fmt: skip
    (x0, x1), (y0, y1), (z0, z1) = drv.DISK
    add("drive_disk", "Hard disk", [drv.hard_disk(arts)],
        [mv(6, (0, 0, 150), (0.6, 0.76)), rot(6, ((x0 + x1) / 2, (y0 + y1) / 2, z0), (0, 0, 1), 90, (0.76, 0.9)), mv(6, (0, -150, 0), (0.76, 0.92)), mv(6, (0, 0, -145), (0.9, 1))],
        "Stands on end in its cage, sockets up.", parent="cage_disk")  # fmt: skip
    # back and down under the top rail, past the drive cable and the rear post, then out and up beside the case
    away = [mv(3, (0, -9, 0), (0.2, 0.25)), mv(3, (0, 0, -2), (0.22, 0.32)), mv(3, (-40, 0, 0), (0.38, 0.44)), mv(3, (0, 0, -140), (0.46, 0.62)),
            mv(3, (0, -16, 0), (0.32, 0.54)), mv(3, (-24, 0, 0), (0.5, 0.58)), mv(3, (-80, 0, 0), (0.58, 0.7)), mv(3, (-140, 0, 0), (0.7, 0.82)),
            mv(3, (118, 0, 0), (0.82, 0.88)), mv(3, (0, 298, 0), (0.87, 0.94)), mv(3, (0, 0, 216), (0.93, 1))]  # fmt: skip
    add("screws_psu", "Power supply screws", screws, [mv(3, (0, 45, 0), (0, 0.15))], "Four. They hold the supply to the rear wall.")
    add(
        "psu",
        "Power supply",
        supply + ins.psu_box(m, arts),
        away,
        "250 watts, made for Compaq in China. Its fan also draws the warm air out of the case.",
        ao=(512, 512),
    )
    add(
        "cable_power",
        "Power leads",
        [drv.power_leads(arts)],
        [mv(3, (-60, 20, -6), (0, 0.06)), mv(3, (46, -16, -4), (0.9, 1))],
        "One plug for the board, one for the processor's supply, one for each drive.",
        parent="psu",
    )
    add("mainboard", "System board", [*ports, ins.mainboard(arts)], [mv(7, (0, -13, 0), (0, 0.12)), mv(7, (0, 0, -4), (0.12, 0.15)), mv(7, (-230, 0, 0), (0.15, 0.6)), mv(7, (0, 299, 0), (0.6, 1))],
        "The network, USB, sound, printer and serial ports are all built in. Three PCI slots and one for graphics.", ao=(768, 768))  # fmt: skip
    b = "mainboard"
    add(
        "fan_cpu",
        "Processor fan",
        [ins.cooler_fan(arts)],
        [mv(8, (-160, 0, 0), (0, 0.45)), mv(8, (0, 176, 128), (0.45, 1))],
        "60 mm.",
        parent=b,
    )
    add(
        "heatsink_cpu",
        "Processor heat sink",
        [ins.cooler(arts)],
        [mv(8, (-100, 0, 0), (0, 0.45)), mv(8, (0, 176, 38), (0.45, 1))],
        "A spring clip with a teal lever holds it down.",
        parent=b,
    )
    add(
        "ic_cpu",
        "Intel Pentium 4 processor",
        [ins.processor(arts)],
        [mv(8, (-38, 0, 0), (0, 0.45)), mv(8, (0, 176, -171), (0.45, 1))],
        "1.5 GHz in the machine this model follows.",
        parent=b,
    )
    add(
        "ram_1",
        "Memory module",
        [ins.memory(arts)],
        [
            mv(8, (-48, 0, 0), (0, 0.45)),
            rot(8, (38, -174, 173), (0, 0, 1), -90, (0.45, 1)),
            mv(8, (0, 260, -56), (0.45, 1)),
        ],
        "168-pin SDRAM. Two slots are left free.",
        parent=b,
    )
    add(
        "heatsink_chipset",
        "Memory controller with heat sink",
        [ins.chipset_sink(arts)],
        [],
        "Joins the processor, the memory and the graphics slot.",
        parent=b,
    )
    add(
        "battery",
        "Clock battery",
        [ins.battery(arts)],
        [mv(8, (-22, 0, 0))],
        "Keeps the clock and the settings while the machine is off.",
        parent=b,
    )
    # the open side turns to the viewer: about the desk's own origin and back, so that the tower stays where it stands
    c, t = geo.Vector((232, 5, 0)), (0, 0.35)
    back = c - geo.Matrix.Rotation(geo.math.radians(TURN), 3, "Z") @ c
    motions = [op.hinge(1, (0, 0, 0), (0, 0, 1), TURN, t), op.move(1, back, t)]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "motions": motions}
