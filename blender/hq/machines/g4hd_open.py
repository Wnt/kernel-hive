"""Power Mac G4 (FW 800) taken apart: its parts and the timeline of the opening, in the order of Apple's service manual. The
closed model gives the outer case, the rear and the mouths of the ports; g4hd_frame.py the steel, g4hd_board.py the
electronics, g4hd_units.py the units in the case. Sources, sizes and estimates: g4hd.sources.md, "Inside".
"""

try:
    import bpy
except ImportError:
    bpy = None

import geo
import openable as op
import pipeline as pl

from machines import g4_units as g4u
from machines import g4hd_board as bd
from machines import g4hd_frame as fr
from machines import g4hd_inart as ia
from machines import g4hd_layout as lay
from machines import g4hd_units as un
from machines.g4_open import on_door, seat
from machines.g4hd_board import UNIT, Kit

UX, UY = UNIT[:2]
STEPS = [
    "Pull the latch ring and lower the side door",
    "Unplug the cables between the case and the door",
    "Lift out the two hard disk carriers",
    "Unscrew the optical drive carrier and take it out",
    "Lift out the lower fan, the loudspeaker and the button board",
    "Slide the power supply forward and lift it out with its leads",
    "Take out the optical fan, the memory, the modem and the graphics card",
    "Unscrew the heat sink, then lift off the stiffener and the processor card",
    "Slide the logic board forward and lift it off the door",
    "Take off the handles, the front and the left side, and pull the drives out",
]


def open_art(a):
    return ia.atlas(a)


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


def gap(ob, x, y, z):
    """Take the sheet of `ob` away inside a box of tower coordinates."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    lim = [[UNIT[i] + v for v in r] for i, r in enumerate((x, y, z))]
    for i, r in enumerate(lim):
        for v in r:
            on = [v if i == k else 0 for k in range(3)]
            geo.bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=on, plane_no=[i == k for k in range(3)])  # fmt: skip
    gone = [f for f in bm.faces if all(a < c < b for (a, b), c in zip(lim, f.calc_center_median(), strict=True))]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def route(step, *legs, t0=0.0, t1=1.0):
    """One leg after another, each its share of the time."""
    total = sum(sum(q * q for q in d) ** 0.5 for d in legs)
    out, t = [], t0
    for d in legs:
        e = t + (t1 - t0) * sum(q * q for q in d) ** 0.5 / total
        out.append(op.move(step, d, (round(t, 4), round(e, 4))))
        t = e
    return out


def timed(step, *legs):
    """The same with the span of every leg given, so that parts tied by wires travel side by side."""
    return [op.move(step, d, (a, b)) for d, a, b in legs]


def world(step, *legs, **kw):
    """The same for a part that hangs on the door, once the door is down: legs in the frame of the desk."""
    return route(step, *(on_door(d) for d in legs), **kw)


def materials(a):
    m = {n: bpy.data.materials[n] for n in ("steel", "sheet")}
    m["inside"] = pl.material("inside", "#ffffff", 0.46, 0.12, tex=f"{a}/g4hd_inside.png")
    m["zinc"] = pl.material("zinc", "#b6bbbf", 0.4, 0.45)
    m["alu"] = pl.material("alu", "#dcdfe1", 0.34, 0.55)
    return m


def open_kit(a, arts):
    from machines import g4hd

    c = op.closed(g4hd.build(a, arts), "system")
    body, door = c["system"], c["panel_door"]
    m = materials(a)

    split(body, lambda p: 80 < p.x < 88 and 50 < p.z < 66 and abs(p.y) < 5)  # the lower rail gives way to the frame
    for o in body + door:
        if o.name.startswith(("c_", "d_wall", "d_flange")) and o.name != "c_under":
            o.data.materials[0] = m["zinc"]
    for o in body:
        if o.name.startswith(("curtain", "handle", "cheek")):  # hidden in the shut door, in the way of its corner
            gap(o, (75, 95.5), (182, 194.6), (345, 354.8))
        if o.name.startswith("handle"):
            gap(o, (75, 95.5), (182, 197.5), (354.8, 359.6))
        if o.name.startswith("handle") and middle(o).y > 0:
            gap(o, (80, 95.5), (194, 203), (70, 83))
        if o.name.startswith("r_screen"):  # dark plates behind the moulding, over the well
            gap(o, (29, 95), (150, 200), (350, 364))
        if o.name.startswith("c_rail"):
            geo.cut(o, [geo.box("s", (30, 9, 40), (UX + 84, UY + y, 356), None, 0) for y in (-26, 26)])
        if o.name.startswith("c_front"):  # openings for the loudspeaker and the buttons
            geo.cut(o, [geo.prism("s", [(UX + p, q) for p, q in un._circle(24, 20, 0, 330)], "y", UY - 170, UY - 150, None),
                        geo.box("s", (108, 9, 24), (UX + 12, UY - 161, 250.2), None, 0)])  # fmt: skip
            gap(o, (79.5, 95), (-166, -156), (50, 372))
    for o in door:
        if o.name.startswith("rear"):
            fr.thin_edge(o)
        if o.name.startswith("r_edge"):  # the sockets of the graphics card leave through the end of the well
            gap(o, (-17, -13), (160, 172.6), (252.2, 272.4))

    mains = pick(body, "iec", "blade", "r_powerbed")
    left = pick(body, "side_skin", "side_rim", "s_cup", "s_head", "s_hex")
    apples = pick(body, "d_apple")
    left += split(apples, lambda p: p.y > -100)
    body += apples
    bars = pick(body, "handle", "f_boss", "f_screw", "f_hex", "f_scoop", "f_step")
    handles = split(bars, lambda p: p.y < 0)
    front = pick(body, "front", "f_", "d_phones")
    sheet = next(o for o in front if o.name.startswith("front"))
    for o in handles:
        if o.name.startswith(("handle", "f_boss")):
            seat(sheet, o)
    body += pick(front, "c_") + pick(front, "foot", "lid")
    body += bars
    front += fr.front_back(m, arts)

    sockets = pick(door, "p_")
    door += split(sockets, lambda p: p.x < 60)  # the modem's jack stays with its filter box
    agp = pick(door, "agp_")
    tabs = pick(door, "sl_tab", "sl_screw", "sl_slit")
    agp += split(tabs, lambda p: p.z < 273)
    door += tabs

    parts = []

    def add(pid, name, objs, motions, note="", **kw):
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    mv = op.move
    ax, az = lay.HINGE

    add("chassis", "Case", body + fr.chassis(m, arts), [], "Steel frame with the rear, the top and the feet. The flat cable of the hard disk stays in it.", ao=(2048, 1024))  # fmt: skip
    # the curled lower edge of the door would turn up into the case: the hinge comes out 10 mm with it, a little more half way.
    # The well of the slots would rise through the rear moulding over it: door and hinge dip and slide out as much as it turns up
    dip = [
        mv(1, (0, 0, -14), (0.03, 0.26)),
        mv(1, (0, 0, 14), (0.29, 0.55)),
        mv(1, (8, 0, 0), (0.12, 0.28)),
        mv(1, (-8, 0, 0), (0.5, 0.75)),
    ]
    out = [mv(1, (10, 0, 0), (0, 0.25)), mv(1, (3, 0, 0), (0.4, 0.55)), mv(1, (-3, 0, 0), (0.85, 1))]
    add("hinge", "Hinge of the side door", fr.hinge(m, arts), [*out, *dip], "A long steel hinge along the lower edge of the case.", rests=("chassis", "panel_door"))  # fmt: skip
    add("panel_door", "Side door", door + fr.door_inside(m, arts), [op.hinge(1, (UX + ax, UY, az), (0, 1, 0), 90), mv(1, (1.5, 2.8, 0), (0, 0.12)), mv(1, (-1.5, -2.8, 0), (0.4, 0.5)), *out, *dip],
        "Carries the logic board, the slots and all the ports. Its bracket with four openings guides long cards and holds an AirPort card, which was an option.", ao=(1024, 1024), planar=(), rests=("chassis",))  # fmt: skip
    add("panel_left", "Left side panel", left, route(10, (-150, 0, 0), (0, 0, -27)), "Clear plastic over a silver painted sheet.", ao=(256, 512))  # fmt: skip
    add("panel_front", "Front panel", front, route(10, (0, -110, 0), (0, 0, -30), t0=0.45), "Two mirrored drive doors, the loudspeaker grille and four air intakes.", ao=(512, 512))  # fmt: skip
    add("handles", "Front handles", handles, [mv(10, (0, -230, 0), (0, 0.8))], "Clear polycarbonate. Each foot of a handle is held by one screw.")  # fmt: skip

    # --- on the door; their legs are in the frame of the desk, as the door lies there
    dr = {"parent": "panel_door"}
    add("mainboard", "Logic board", [*bd.main_board(m, arts), *sockets], [mv(9, (0, -17, 0), (0, 0.2)), mv(9, (-110, 0, 0), (0.2, 1))],
        "Apple 820-1496, with FireWire 800, Gigabit Ethernet, an AGP slot and four PCI slots.", ao=(1024, 1024), **dr)  # fmt: skip
    add("heatsink", "Heat sink", bd.heat_sink(m, arts), world(8, (0, 0, 60), (0, -392, 0), (126, 0, 0), (0, 0, -116.6), t1=0.5),
        "Close thin fins, one block for both processors, held by screws.", **dr)  # fmt: skip
    add("bracket_cpu", "Stiffener", bd.stiffener(m, arts), world(8, (0, 0, 50), (0, -547, 0), (-43, 0, 0), (0, 0, -98), t0=0.3, t1=0.75),
        "Black strip that supports the front edge of the processor card.", **dr)  # fmt: skip
    add("ic_cpu", "Processor card", bd.processor(m, arts), world(8, (0, 0, 70), (0, -387, 0), (-13, 0, 0), (0, 0, -119.2), t0=0.5),
        "Two PowerPC G4 at 1.42 GHz, each with 2 MB of level 3 cache.", **dr)  # fmt: skip
    add("ram_1", "Memory modules", bd.memory(m, arts), world(7, (0, 0, 60), (0, -561, 0), (45, 0, 0), (0, 0, -106.4), t1=0.5),
        "Two modules of 256 MB PC2700. Two more sockets are free.", **dr)  # fmt: skip
    add("card_modem", "Modem card", bd.modem(m, arts), world(7, (0, 0, 62), (0, -435, 0), (-85, 0, 0), (0, 0, -109.2), t0=0.3),
        "56K telephone modem. A lead runs to its jack at the rear.", **dr)  # fmt: skip
    add("battery", "Battery", bd.battery(m, arts), world(8, (0, 0, 64), (0, -346, 0), (-94, 0, 0), (0, 0, -108.4), t0=0.35, t1=0.8),
        "3.6 volt lithium cell, half AA size, for the clock.", **dr)  # fmt: skip
    add("card_graphics", "Graphics card", [*bd.graphics(m, arts), *agp], world(7, (0, 0, 64), (0, -430, 0), (100, 0, 0), (0, 0, -96.4), t0=0.3),
        "ATI Radeon 9000 Pro in the AGP slot, with an ADC and a DVI socket. The ADC socket feeds the display.", **dr)  # fmt: skip
    add("fan_optical", "Optical fan", un.optical_fan(m, arts), world(7, (0, 0, 50), (0, -315, 0), (-88, 0, 0), (0, 0, -81.4), t1=0.6),
        "A small fan in a wall of foam, which draws air through the holes in the door.", ao=(256, 256), **dr)  # fmt: skip

    # --- units of the case: out over the open door, round the front, down on the desk at the left
    add("bay_disk", "Rear hard disk carrier", un.rear_carrier(m, arts), route(3, (0, 0, 4), (62, 0, 0), (0, 0, 66), (230, 0, 0), (0, -500, 0), (-842, 0, 0), (0, 474, 0), (0, 0, -162)),
        "Holds up to two disks upright, on the fast ATA 100 cable.", mates=("drive_disk",), ao=(256, 256))  # fmt: skip
    add(
        "drive_disk",
        "Hard disk",
        un.hard_disk(m, arts),
        route(10, (62, 0, 0), (0, 0, -4.5), t0=0.2),
        "120 GB, 7200 turns a minute.",
        parent="bay_disk",
    )
    add("bay_front", "Front hard disk carrier", un.front_carrier(m, arts), route(3, (0, 1, -10), (184, 0, 0), (0, 0, 90), (0, -310, 0), (-771, 0, 0), (0, 252, 0), (0, 0, -172), t0=0.35),
        "Room for two more disks. It was empty in this configuration.")  # fmt: skip
    k = Kit(arts)
    un.drive_plug(k)
    add("bay_optical", "Optical drive carrier", [*un.optical_carrier(m, arts), k.make("bits_driveplug", m["inside"])], route(4, (228, 0, 0), (0, -330, 0), (-614, 0, 0), (0, 465, 0), (0, 0, -163.4)),
        "Two bays. The lower one is free for a second optical drive.", ao=(512, 512), mates=("drive_optical",))  # fmt: skip
    add("drive_optical", "SuperDrive", un.super_drive(m, arts), route(10, (0, -176, 0), (0, 0, -43.4)), "Reads and writes DVD and CD.", parent="bay_optical")  # fmt: skip
    add("fan", "Lower fan", un.lower_fan(m, arts), route(5, (0, 0, 44), (110, 0, 0), (0, 0, 101), (80, 0, 0), (0, -402, 0), (-932, 0, 0), (0, 230, 0), (0, 0, -186), t1=0.7),
        "120 mm across. It draws air past the disks and the processors.")  # fmt: skip
    add("speaker", "Loudspeaker", un.loudspeaker(m, arts), route(5, (0, 22, 0), (0, 0, -18), (170, 0, 0), (0, -283, 0), (-1045, 0, 0), (0, 256, 0), (0, 0, -269), t0=0.42),
        "Sits in a white box behind the round grille.")  # fmt: skip
    add("panel_board", "Front panel board", un.button_board(m, arts), route(5, (0, 14, 0), (170, 0, 0), (0, -265, 0), (-1058, 0, 0), (0, 160, 0), (0, 0, -251), t0=0.3, t1=0.9),
        "Carries the power button with its lamp and the headphone jack.")  # fmt: skip
    add("psu", "Power supply", un.power_supply(m, arts) + mains, [*timed(6, ((0, -46, 0), 0, 0.05), ((230, 0, 0), 0.05, 0.18), ((0, 0, 92), 0.15, 0.22), ((0, -402, 0), 0.28, 0.42), ((-884.5, 0, 0), 0.42, 0.78), ((0, 430, 0), 0.78, 0.9), ((0, 0, -369), 0.9, 1)),
         op.hinge(6, (221.5, 127, 310), (0, 1, 0), 90, (0.5, 0.7))],
        "Made by AcBel. Two small fans of its own cool it.", ao=(256, 256))  # fmt: skip
    add("connector_diskpower", "Leads of the power supply", un.leads(m, arts), [*timed(6, ((0, -30, 0), 0, 0.05), ((0, 0, 92), 0.18, 0.24), ((215, 0, 0), 0.23, 0.31), ((0, -400, 0), 0.3, 0.42), ((-1103.5, 0, 0), 0.42, 0.78), ((0, 456.5, 0), 0.78, 0.9), ((0, 0, -196), 0.9, 1)),
         op.turn(6, (266.5, 109, 136), ((1, 0, 0), 90), ((0, 0, 1), 90), span=(0.5, 0.7))],
        "One bundle for the logic board, with branches of 5 and 12 volts for the drives.")  # fmt: skip

    # --- plugs
    add("connector_power", "Main power plug", un.power_plug(m, arts),
        [*world(2, (0, 0, 21), (-60, 4, 0), (0, 0, -25)),
         *timed(6, *((on_door(d), a, b) for d, a, b in (((0, 0, 50), 0.1, 0.2), ((120, 0, 0), 0.2, 0.31), ((0, -362, 0), 0.31, 0.42), ((-1173, 0, 0), 0.42, 0.78), ((0, 586, 0), 0.78, 0.9), ((0, 0, -93), 0.9, 1))))],
        "Twenty-four contacts, with 25 volts for an Apple display.", **dr)  # fmt: skip
    add("connector_optical", "Optical drive cable plug", un.optical_plug(m, arts),
        [*world(2, (0, 0, 50), (-76, -16, 0), (0, 0, -48)), *world(4, (0, 0, 60), (225, 0, 0), (0, -330, 0), (-775, 0, 0), (0, 610, 0), (0, 0, -104))],
        "The board end of the optical drive's flat cable, on the ATA 33 header.", **dr)  # fmt: skip
    add("connector_disk", "Hard disk cable plug", un.disk_plug(m, arts), world(2, (-6, 0, 0), (0, 0, 46), (-54, -3, 0), (0, 0, -40)),
        "The board end of the hard disk's flat cable. It goes in from the hinge.", **dr)  # fmt: skip
    add("connector_panel", "Small plugs", un.small_plugs(m, arts), world(2, (0, 0, 20), (-98, 0, 0), (0, 0, -22)),
        "For the power button and the loudspeaker. Their cables stay in the guides of the case.", **dr)  # fmt: skip
    add("connector_fan", "Fan plug", un.fan_plug(m, arts),
        [*world(2, (0, 0, 20), (-98, 0, 0), (0, 0, -8)), *world(5, (0, 0, 46), (205, 0, 0), (0, -340, 0), (-960, 0, 0), (0, 200, 0), (0, 0, -104), t1=0.8)],
        "For the lower fan.", **dr)  # fmt: skip

    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "cables": loose_cables()}


def loose_cables():
    def p(q):
        return (UX + q[0], UY + q[1], q[2])

    cables, face = [], lay.FACE

    def cable(a, b, wires, r, **more):
        """Ends: (part, place, way out, step from wire to wire). A row is split where a wire is missing."""
        n = len(wires)
        for i, j in ((0, n),) if None not in wires else ((0, wires.index(None)), (wires.index(None) + 1, n)):
            shift = (i + j - n) / 2
            ends = [op.end(q[0], p([q[1][e] + q[3][e] * shift for e in range(3)]), q[2], q[3]) for q in (a, b)]
            cables.append({"a": ends[0], "b": ends[1], "wires": wires[i:j], "r": r, **more})

    rise, tie = un.RISE, un.TIE
    y, z = lay.at(*lay.POWER)
    for j, row in enumerate(g4u.MAIN):
        s = j - 0.5
        cable(("psu", (-56 + 2.2 * s, 29, 249), (0, 0, -1), (0, 1.6, 0)), ("connector_diskpower", (rise[0] + 2 * s, rise[1], rise[2] + 1.6), (0, 0, 1), (0, 1.6, 0)), row, 1.0)  # fmt: skip
        cable(("connector_diskpower", (tie[0], tie[1], tie[2] + 1.9 * s), (1, -0.3, 0.3), (0, 1.6, 0)), ("connector_power", (face - 23.6, y, z + 4.4 * s), (-1, 0, 0.1), (0, 4.2, 0)), row, 1.0)  # fmt: skip
    black = ["#1e1e20"] * 40
    y, z = lay.at(*lay.ATA33)
    cable(("bay_optical", (22, lay.DRIVE[3] + 17, 215.4), (0, 1, 0.3), (1.27, 0, 0)), ("connector_optical", (face - 20, y, z + 2.4), (-0.6, 0, 0.8), (0, 1.27, 0)), black, 0.45, flat=True, reach=[50, 24])  # fmt: skip
    y, z = lay.at(*lay.ATA100)
    cable(("chassis", (54, 90, 42.8), (1, 0, 0.3), (0, 1.27, 0)), ("connector_disk", (face - 5, y, z - 17.6), (0, 0, -1), (0, 1.27, 0)), black, 0.45, flat=True, reach=[14, 14])  # fmt: skip
    y, z = lay.at(*lay.PANEL)
    cable(("chassis", (14, -126, 44.2), (1, 0, 0.3), (0, 1.27, 0)), ("connector_panel", (face - 17, y, z), (-1, 0, 0), (0, 1.27, 0)), ["#5c2624", *black[:9]], 0.45, flat=True, reach=[14, 14])  # fmt: skip
    y, z = lay.at(*lay.SPEAK)
    cable(("chassis", (14, -106, 45), (1, 0, 0.3), (0, 1.9, 0)), ("connector_panel", (face - 13.8, y, z), (-1, 0, 0), (0, 2.2, 0)), ["#1a1a1c", "#1a1a1c"], 0.9, reach=[14, 14])  # fmt: skip
    y, z = lay.at(*lay.FAN_A)
    cable(("fan", (40, 16, 46), (1, 0, 0.2), (0, 1.7, 0)), ("connector_fan", (face - 13.8, y, z), (-1, 0, 0), (0, 2.0, 0)), ["#c4221e", "#2c62b0", "#1a1a1c"], 0.8)  # fmt: skip
    return cables
