"""Power Mac G4 (Gigabit Ethernet) taken apart: its parts and the timeline of the opening. The closed model gives the outer
case, the rear and the ports; g4_case.py the steel, g4_board.py the electronics, g4_units.py the units in the case.
Sources, sizes and estimates: g4.sources.md, "Inside".
"""

try:
    import bpy
except ImportError:
    bpy = None

import geo
import openable as op
import pipeline as pl
import ports

from machines import g4_board as bd
from machines import g4_case as cs
from machines import g4_inart as ia
from machines import g4_layout as lay
from machines import g4_rear as rear
from machines import g4_units as un
from machines.g4_board import UNIT, Kit

UX, UY = UNIT[:2]
STEPS = [
    "Pull the latch ring and lower the side door",
    "Unplug the cables between the case and the door",
    "Unscrew the graphics card and pull it out",
    "Take out the DVD-ROM drive with its cage",
    "Take out the fan, the loudspeaker and the button board",
    "Lift out the power supply with its leads, then the hard disk",
    "Pull the memory and the modem",
    "Unclip the heat sink and lift off the processor",
    "Lift the main board off the door",
    "Take off the front handles, the front and the left side",
]


def open_art(a):
    return ia.atlas(a)


def m3(name):
    return bpy.data.materials[name]


# --- sorting the closed machine --------------------------------------------------------------------------


def pick(objs, *names):
    """Take the objects whose names start so out of the list."""
    out = [o for o in objs if o.name.startswith(names)]
    for o in out:
        objs.remove(o)
    return out


def middle(o):
    n = len(o.data.vertices)
    return sum((v.co for v in o.data.vertices), geo.Vector()) / n - geo.Vector(UNIT)


def split(objs, test):
    out = [o for o in objs if test(middle(o))]
    for o in out:
        objs.remove(o)
    return out


def seat(sheet, ob):
    """Hollow a foot of a handle out behind the front sheet, so that it comes straight off forwards over the sheet's edge."""
    bm = geo.bmesh.new()
    bm.from_mesh(sheet.data)
    geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > -0.2], context="FACES")
    mid = geo.Vector((UX, 0, (min(v.co.z for v in bm.verts) + max(v.co.z for v in bm.verts)) / 2))
    for v in bm.verts:  # 0.6 mm of air all round
        d = v.co - mid
        v.co += geo.Vector((0.6 if d.x > 0 else -0.6, -0.4, 0.6 if d.z > 0 else -0.6))
    rear = geo.bmesh.ops.extrude_face_region(bm, geom=list(bm.faces))["geom"]
    geo.bmesh.ops.translate(bm, verts=[v for v in rear if isinstance(v, geo.bmesh.types.BMVert)], vec=(0, 60, 0))
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    geo.cut(ob, [geo._link("seat", bm, None)], walls=False)  # a wall would shine through the clear foot


def on_door(by):
    """World shift (x, y, z) of a part that hangs on the door once the door is down."""
    return (-by[2], by[1], by[0])


def open_kit(a, arts):
    from machines import apple_pro_input as pro
    from machines import g4

    c = op.closed(g4.build(a, arts), "system")
    body, door = c["system"], c["panel_door"]
    m = {n: m3(n) for n in ("steel", "sheet", "blueb")}
    m["inside"] = pl.material("inside", "#ffffff", 0.46, 0.12, tex=f"{a}/g4_inside.png")
    m["zinc"] = pl.material(
        "zinc", "#b6bbbf", 0.4, 0.45
    )  # galvanised sheet; the closed model's steel mirrors the dark case
    m["pit2"] = pl.material("slotwall", "#707376", 0.5, 0.0)
    m["alu"] = pl.material("alu", "#dcdfe1", 0.34, 0.55)
    m["frost"] = pro.clear_material(a, tint="#cdd3d2", name="frost")
    m["frost"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.5

    # sheet metal of the closed model that is seen from inside now; the far wall and the lower rail give way to g4_case.py
    pick(body, "c_wall")
    split(body, lambda p: 80 < p.x < 88 and 50 < p.z < 66 and abs(p.y) < 5)
    for o in body + door:
        if o.name.startswith(("c_", "d_wall", "d_flange", "io_back")) and o.name != "c_under":
            o.data.materials[0] = m["zinc"]
        if o.name.startswith("sl_rail"):  # the wall with the numbers: dark, as it looks in the closed machine
            o.data.materials[0] = m["pit2"]
    for o in door:
        if o.name.startswith("d_flange"):
            cs.gap(o, (-200, 200), (un.RIB_Y - 28, un.RIB_Y + 28), (0, 90))
        if o.name.startswith("rear"):
            cs.thin_edge(o)
        if o.name.startswith("r_slotwell"):  # the sockets of the graphics card leave through the end of the well
            cs.gap(o, (-40, -15), (160, 172.6), (154, 179.5))
    door.append(geo.box("sl_wall", (20.6, 0.4, 84), (UX + 71.8, UY + 168.95, 99), m["pit2"], 0))
    for o in body:
        if o.name.startswith(("curtain", "handle", "cheek")):  # hidden in the shut door, in the way of its corner
            cs.gap(o, (75, 95.5), (182, 194.6), (345, 354.8))
        if o.name.startswith("handle"):
            cs.gap(o, (75, 95.5), (182, 197.5), (354.8, 359.6))
        if o.name.startswith("c_rail"):
            geo.cut(o, [geo.box("s", (30, 9, 40), (UX + 84, UY + y, 366), None, 0) for y in (-20, 24)])
        if o.name.startswith("c_front"):
            geo.cut(o, [geo.box("s", (150, 9, 43), (UX, UY - 180, 279), None, 0), geo.box("s", (104, 9, 28), (UX, UY - 180, 248), None, 0),
                        geo.box("s", (56, 9, 60), (UX - 13, UY - 180, 102), None, 0)])  # fmt: skip
        if o.name.startswith("r_powerback"):  # the sockets leave with the power supply: holes of their own shape
            y = rear.surf(35, 264) - 5 + UY
            out = [(b, a) for a, b in ports.iec_outline(30.3, 23.3, 6.6, 2.3)]
            geo.cut(
                o,
                [
                    geo.prism("s", [(UX - u + a, 264 + b) for a, b in out], "y", y - 4, y + 4, None)
                    for u in (17.5, 53.4)
                ],
            )
            geo.cut(o, [geo.box("s", (7, 9, 16), (UX - 35.4, y, 256), None, 0)])

    mains = pick(body, "iec", "blade", "r_switch", "d_v230")
    left = pick(body, "side_skin", "side_rim", "s_cup", "s_head", "s_hex")
    apples = pick(body, "d_apple")
    left += split(apples, lambda p: p.y > -100)
    front = apples + pick(
        body,
        "front",
        "f_back",
        "f_door",
        "f_lower",
        "f_frame",
        "f_eject",
        "f_bezel",
        "f_mesh",
        "f_well",
        "f_power",
        "f_small",
    )
    front += split(body, lambda p: p.y < -165 and abs(p.x) < 84 and 100 < p.z < 330)
    body += pick(front, "c_")
    front += [geo.move(o, UNIT) or o for o in cs.front_back(m3("blue"))]
    bars = pick(body, "handle", "f_boss", "f_screw", "f_hex", "f_scoop", "f_step")
    handles = split(bars, lambda p: p.y < 0)
    body += bars
    sheet = next(o for o in front if o.name.startswith("front"))
    for o in handles:
        if o.name.startswith(("handle", "f_boss")):
            seat(sheet, o)

    sockets = [
        o
        for o in door
        if o.name.startswith(("fw", "usb", "ajack", "ahole"))
        or (o.name.startswith("rj") and not o.name.startswith("rj11"))
    ]
    for o in sockets:
        door.remove(o)
    agp = pick(door, "adc", "jack.", "dshell", "d_monicon", "standoff", "de15", "vga")
    agp += split(door, lambda p: 160 < p.y < 190 and 158 < p.z < 176 and -26 < p.x < 66)

    parts = []

    def add(pid, name, objs, motions, note="", **kw):
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    mv = op.move

    def route(step, *legs, t0=0.0, t1=1.0):
        """One leg after another, each its share of the time."""
        total = sum(sum(q * q for q in d) ** 0.5 for d in legs)
        out, t = [], t0
        for d in legs:
            e = t + (t1 - t0) * sum(q * q for q in d) ** 0.5 / total
            out.append(mv(step, d, (round(t, 4), round(e, 4))))
            t = e
        return out

    def world(step, *legs, **kw):
        return route(step, *(on_door(d) for d in legs), **kw)

    ax, az = lay.HINGE

    def lay_down(step, at, deg, span, axis=(0, 1, 0)):
        """Turn a plug about its own middle `at` (tower), so that it lies on its side."""
        return op.hinge(step, (UX + at[0], UY + at[1], at[2]), axis, deg, span)

    add(
        "chassis",
        "Case",
        body + cs.chassis(m, arts) + cs.drive_ribbon(m, arts) + un.carriers(m, arts),
        [],
        "Steel frame with the rear, the top and the feet. Two bays for hard disks are empty.",
        ao=(2048, 1024),
    )
    # the curled lower edge of the door would turn up into the case: the hinge comes out 10 mm with it, a little more half way
    out = [mv(1, (10, 0, 0), (0, 0.25)), mv(1, (3, 0, 0), (0.4, 0.55)), mv(1, (-3, 0, 0), (0.85, 1))]
    add("hinge", "Hinge of the side door", cs.hinge(m, arts), out, "A long steel hinge. The flat cable of the DVD-ROM drive runs under it.", rests=("chassis", "panel_door"))
    add("panel_door", "Side door", door + cs.door_inside(m, arts) + cs.airport_holder(m, arts), [op.hinge(1, (UX + ax, UY, az), (0, 1, 0), 90), mv(1, (1.5, 2.8, 0), (0, 0.12)), mv(1, (-1.5, -2.8, 0), (0.4, 0.5)), *out],
        "Turns down on a hinge along its lower edge. The main board is on its inside, beside a holder for an AirPort card.", ao=(1024, 1024), planar=(), rests=("chassis",))  # fmt: skip
    add(
        "panel_left",
        "Left side panel",
        left,
        [mv(10, (-150, 0, 0))],
        "Clear plastic over a silver painted sheet.",
        ao=(256, 512),
    )
    add("panel_front", "Front panel", front, [mv(10, (0, -110, 0), (0.45, 1))],
        "Two drive doors, the loudspeaker grille and the power button.", ao=(512, 512))  # fmt: skip
    add("handles", "Front handles", handles, route(10, (0, -95, 0), (60, 0, 0), (0, -139, 0), (284, 0, 0), t1=0.7),
        "Clear polycarbonate. Each foot of a handle is held by one screw.")  # fmt: skip

    # on the door
    dr = {"parent": "panel_door"}
    add("mainboard", "Main board", [*bd.main_board(m, arts), *sockets],
        [mv(9, (0, -14, 0), (0, 0.15)), mv(9, (-14, 0, 0), (0.15, 0.3)), mv(9, (0, -32, 0), (0.3, 0.5)), mv(9, (-96, 0, 0), (0.5, 1))],
        "Apple 820-1153-A, with Gigabit Ethernet and two FireWire ports.", ao=(1024, 1024), **dr)  # fmt: skip
    bo = {"parent": "mainboard"}
    add(
        "ic_cpu",
        "Processor card",
        [bd.processor(m, arts)],
        [mv(8, (-64, 0, 0), (0.3, 1))],
        "PowerPC G4 at 400 MHz with 1 MB of cache.",
        **bo,
    )
    add("heatsink", "Heat sink", bd.heat_sink(m, arts), [mv(8, (-150, 0, 0))],
        "Aluminium, held by two steel clips. It has no fan of its own.", **bo)  # fmt: skip
    add(
        "ram_1",
        "Memory module",
        [bd.memory(m, arts)],
        [mv(7, (-95, 0, 0))],
        "64 MB of PC100 memory. Three more sockets are free.",
        **bo,
    )
    add("card_modem", "Modem card", [bd.modem(m, arts)], [mv(7, (-80, 0, 0))],
        "56K telephone modem. Its jack is in the metal box at the rear.", **bo)  # fmt: skip
    add("battery", "Battery", [bd.battery(m, arts)], [mv(8, (-60, 0, 0))], "3.6 volt lithium cell for the clock.", **bo)
    add("card_graphics", "Graphics card", [bd.graphics(m, arts), *agp], world(3, (0, 0, 62), (0, -375, 0), (0, 0, -108)),
        "ATI Rage 128 Pro in the AGP slot, with an ADC and a VGA socket.", **dr)  # fmt: skip

    # units of the case: out over the open door, round the front, down on the desk at the left
    cage = ((0, 6, 0), (195, 0, 0), (0, -242, 0), (-540, 0, 0), (0, 0, -244))
    add("bay_drives", "Drive cage", un.drive_cage(m, arts), route(4, *cage, t0=0.1),
        "The bay under the DVD-ROM drive is for a Zip drive, which was not fitted.", ao=(512, 256), mates=("drive_optical",))  # fmt: skip
    add(
        "drive_optical",
        "DVD-ROM drive",
        un.dvd_drive(m, arts),
        route(10, (0, -192, 0), (0, 0, -34)),
        "Reads DVD and CD.",
        parent="bay_drives",
    )

    # the fan first swings out at the rear about its front edge, then goes back, clear of the front panel board beside it
    edge = ((235, -63, 100), (0, 0, 1))
    fan = [op.hinge(5, *edge, -16, (0, 0.05)), mv(5, (0, 18.5, 0), (0.045, 0.06)), mv(5, (95, 0, 0), (0.06, 0.1)), mv(5, (0, 0, 58), (0.1, 0.13)),
           op.hinge(5, *edge, 16, (0.13, 0.18)), mv(5, (110, 0, 0), (0.13, 0.18)), mv(5, (0, -434, 0), (0.18, 0.37)),
           mv(5, (-645, 0, 0), (0.37, 0.6734)), mv(5, (0, 0, -152), (0.6734, 0.75))]  # fmt: skip
    add(
        "fan",
        "Main fan",
        un.main_fan(m, arts),
        fan,
        "120 mm across. It cools the whole case.",
        ao=(256, 256),
    )
    spk = ((0, 20, 0), (100, 0, 0), (0, 0, 40), (100, 0, 0), (0, -440, 0), (-170, 0, 0), (0, 0, -212))
    add("speaker", "Loudspeaker", un.loudspeaker(m, arts), route(5, *spk, t0=0.25),
        "Sits in a box of milky plastic behind the front panel.")  # fmt: skip
    box = ((0, 20, 0), (86, 0, 0), (0, 0, 40), (114, 0, 0), (0, -440, 0), (-90, 0, 0), (0, 0, -134))
    add("panel_board", "Front panel board", un.panel_box(m, arts), route(5, *box, t0=0.25),
        "Carries the power button and its lamp, under a steel shield.")  # fmt: skip

    psu = ((0, -46, 0), (203, 0, 0), (0, -360, 0), (-340, 0, 0), (0, 0, -230))
    add("psu", "Power supply", un.power_supply(m, arts) + mains, route(6, *psu, t0=0.06, t1=0.75),
        "Made by AcBel. It also feeds the display through the ADC socket.", ao=(256, 256))  # fmt: skip
    leads = ((0, 0, 95), (195, 0, 0), (0, -390, 0), (-345, 0, 0), (0, 0, -137))
    add("connector_diskpower", "Leads of the power supply", un.disk_power(m, arts),
        [mv(6, (12, 0, 0), (0, 0.06)), *route(6, *leads, t0=0.06, t1=0.75)],
        "One bundle for the main board, a branch with 5 and 12 volts for the hard disk.")  # fmt: skip
    dvd = (-49.5, 16.0, 289.0)
    add("connector_dvdpower", "DVD-ROM power plug", un.dvd_power(m, arts),
        [mv(4, (0, 24, 0), (0, 0.1)), lay_down(4, dvd, 90, (0.6, 0.9), (1, 0, 0)), mv(4, (3, -112, -52.4), (0.6, 1)),
         *route(6, (0, -46, 0), (203, 0, 0), (0, -268, 0), (-408, 0, 0), (0, 0, -229.6), t0=0.06, t1=0.75)], "Four wires with 5 and 12 volts for the drive.")  # fmt: skip
    disk = ((0, 0, 92), (202, 0, 0), (0, -612, 0), (-345, 0, 0), (0, 0, -130.5))
    k = Kit(arts)
    un.disk_end(k)
    un.disk_carrier(k)
    add("drive_disk", "Hard disk", [*un.hard_disk(m, arts), k.make("bits_diskend", m["inside"])], route(6, *disk, t0=0.35),
        "20 GB, on its steel carrier. The case has room for three.")  # fmt: skip

    # plugs and ribbons
    add("connector_optical", "DVD-ROM cable plug", un.optical_plugs(m, arts),
        [mv(4, (0, 24, 0), (0, 0.1)), lay_down(4, (22, 16.0, 288.4), 90, (0.6, 0.9), (1, 0, 0)), mv(4, (0, -112, -53.4), (0.6, 1))], "The drive end of the flat cable that carries the data of the disc.")  # fmt: skip
    add("connector_drive", "Drive ribbon cable", un.door_ribbon(m, arts), world(2, (0, -14.5, 0)), "The board end of the DVD-ROM drive's flat cable. It runs under the hinge, so the door can open.", rests=("panel_door",), **dr)
    y, z = lay.POWER
    main = (lay.FACE - 17.4, y, z)
    add("connector_power", "Main power plug", un.power_plug(m, arts),
        [*world(2, (0, 0, 45), (-95, -46, 0), (0, 0, -56.6)), lay_down(2, main, -90, (0.25, 0.8)), *world(6, *leads, t0=0.06, t1=0.75)],
        "Twenty-two contacts, with 28 volts for an Apple display.", **dr)  # fmt: skip
    yd, zd = lay.IDE_DISK
    add("connector_disk", "Disk cable plug", un.disk_plugs(m, arts),
        [*world(2, (0, 0, 70), (-92, 0, 0), (0, 0, -51.3)), lay_down(2, (lay.FACE - 11.5, yd, zd), 90, (0.25, 0.8)), *world(6, *disk, t0=0.35)],
        "The board end of the flat cable to the hard disk. It sits beside the hinge of the door.", **dr)  # fmt: skip
    yp, zp = lay.PANEL
    ys, zs = lay.SPEAK
    small = ((95, 0, 60), (0, -405, 0), (-78, 0, 0), (0, 0, -102.7))
    add("connector_panel", "Front panel plugs", un.panel_plugs(m, arts),
        [*world(2, (0, 0, 50), (-99, -62, 0), (0, 0, -50.8)), lay_down(2, (lay.FACE - 8.5, (yp + ys) / 2, (zp + zs) / 2), -90, (0.25, 0.8)), *world(5, *small, t0=0.25)],
        "For the power button and the loudspeaker.", **dr)  # fmt: skip

    def p(x, y, z):
        return (UX + x, UY + y, z)

    x0 = lay.FACE
    grey, stripe = ["#a9a59f", "#96928c"], "#b03c38"
    flat = [stripe, *(grey * 20)[:39]]
    bush = lay.PSU[2] - 4
    rx, ry, rz = un.RISE
    tx, ty, tz = un.TIE
    cables = []

    def cable(a, b, wires, r, **more):
        """A row of wires; a missing one (None) leaves its place empty, so the row is split there."""
        n = len(wires)
        for i, j in ((0, n),) if None not in wires else ((0, wires.index(None)), (wires.index(None) + 1, n)):
            shift = (i + j - n) / 2
            ends = [op.end(q[0], p(*[q[1][e] + q[3][e] * shift for e in range(3)]), q[2], q[3]) for q in (a, b)]
            cables.append({"a": ends[0], "b": ends[1], "wires": wires[i:j], "r": r, **more})

    for j, row in enumerate(un.MAIN):
        s = j - 0.5
        cable(
            ("psu", (-20, bush, 257 + 2.2 * s), (-0.55, -1, -0.15), (1.6, 0, 0)),
            ("connector_diskpower", (rx + 1.9 * s, ry, rz + 2), (-0.1, 0, 1), (0, 1.7, 0)),
            row,
            1.0,
        )
        cable(
            ("connector_diskpower", (tx - 1, ty - 0.4, tz + 1.9 * s), (1, 0.42, 0.25), (-0.65, 1.55, 0)),
            ("connector_power", (x0 - 25.4, y, z - 4.8 * s), (-1, 0, 0.1), (0, 4.2, 0)),
            row,
            1.0,
        )
    cable(
        ("psu", (-20, bush, 262), (-0.55, -1, -0.1), (1.9, 0, 0)),
        ("connector_diskpower", (rx + 4.6, ry, rz + 2), (-0.1, 0, 1), (0, 1.9, 0)),
        un.DRIVE,
        1.0,
    )
    cable(
        ("psu", (-20, bush, 265), (-0.4, -0.6, 0.6), (1.9, 0, 0)),
        ("connector_dvdpower", (-49.5, 21.4, 289), (0, 0.6, -0.5), (5.08, 0, 0)),
        un.DRIVE,
        1.0,
    )
    w = lay.DISK[1] + 10.2
    cable(
        ("drive_disk", (w, 88, 52.5), (1, 0, 0.9), (0, 1.32, 0)),
        ("connector_disk", (x0 - 19, yd, zd), (-1, 0, -0.1), (0, 1.32, 0)),
        flat,
        0.72,
    )
    cable(
        ("panel_board", (-6, -118, 97), (0.05, 0.56, -0.83), (1.2, 0, 0)),
        ("connector_panel", (x0 - 13, yp, zp), (-0.81, -0.37, 0.46), (0, 1.3, 0)),
        flat[:10],
        0.7,
        reach=[15, 35],
    )
    cable(
        ("speaker", (6, -119, 178), (0, 0.8, -0.5), (1.6, 0, 0)),
        ("connector_panel", (x0 - 13, ys, zs), (-1, 0, 0.1), (0, 2.4, 0)),
        ["#c4221e", "#1a1a1c"],
        0.8,
    )
    cable(
        ("chassis", (79.5, un.RIB_Y, 40.8), (0.4, 0, 1), (0, 1.25, 0)),
        ("connector_drive", (84.4, un.RIB_Y, 70), (0, 0, -1), (0, 1.25, 0)),
        flat,
        0.7,
    )
    cable(
        ("chassis", (-80.4, un.WALL_Y, 237.6), (0.5, 1, 0.1), (0, 1.25, 0)),
        ("connector_optical", (22, 21.4, 288.3), (0, 0.12, -1), (1.32, 0, 0)),
        flat,
        0.7,
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "cables": cables}
