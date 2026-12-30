"""VAX-11/780 cabinets, opened: blowers, console computer and floppy drive, and the whole open kit.
Boards and cages are in boards.py, the Unibus box of the expansion cabinet in box.py, the power supplies in
supply.py. Everything is built in the cabinet's
frame (layout.py) and moved into the pair's frame at the end. Sources: sources.md, "Inside"."""

import random

try:
    import bpy
except ImportError:
    bpy = None

import openable as op
import pipeline as pl
from commodore import swatch
from machines import place
from machines.vax780_racks import box as vax780_box, inside_art as vax780_inside_art
from machines.vax780_racks import layout as lay
from machines.vax780_racks import supply as ps
from machines.vax780_racks.boards import (
    blank, board, bus_cables, cages, clock, Kit, plain_board, PLATED, plating, unibus_cables, uvbox
)


def open_art(a):
    return vax780_inside_art.artwork(a)


# --- lower bays -----------------------------------------------------------------------------------------------------


def shelf(k):
    vax780_box.header_bar(k, 74, 1107)
    y0, y1 = 46, 70
    z0, z1 = lay.SHELF
    k.bar(74, 1107, y0, y1, z0, z1, "zinc")
    k.bar(74, 1107, y1, 700, z1 - 3, z1 - 1, "zinc")
    k.bar(74, 1107, 684, 706, z0, z1, "zinc")
    for x in (87, 405, 780):  # channels that stiffen the shelf between the blowers
        for q in ((x - 34, x - 31, z0 - 17, z0), (x + 31, x + 34, z0 - 17, z0), (x - 34, x + 34, z0 - 20, z0 - 17)):
            k.bar(q[0], q[1], 71, 280, q[2], q[3], "zinc")
    a, b = lay.POST
    k.bar(a, b, 46, 48, 118, z0, "zinc")
    k.bar(b - 2, b, 48, 110, 118, z0, "zinc")
    k.bar(a, b, 660, 706, 118, z0, "zincdark")
    n = int((z0 - 130) / 44.45)
    for i in range(n):  # holes of the rail
        for d in (0, 15.9, 31.8):
            z = 128 + 44.45 * i + d
            k.spot(a + 5, 45.8, z)
    for i, (col, rad) in enumerate(
        (("wirered", 4), ("wireblack", 5), ("sleeve", 6), ("wireblack", 4), ("wirered", 4))
    ):  # harness by the right post
        x = 1080 + 9 * i
        k.pipe(
            [
                (x, 560 + 6 * i, 960),
                (x + 6, 552 + 6 * i, 700),
                (x + 2, 560 + 7 * i, 480),
                (x - 4, 556 + 7 * i, 300),
                (x - 30, 600, 232),
            ],
            rad,
            col,
            6,
        )
    # behind them panels stand in for the missing supplies
    for x in lay.SUPPLY_X[4:]:
        yy = lay.SUPPLY_Y + lay.SUPPLY[1] - 21
        k.bar(x + 1, x + 174, yy - 3, yy, lay.SUPPLY_Z, lay.SUPPLY_Z + 277, "zinc")
    # body of the 869D power controller behind its panel, angles that hold the connector panel
    k.bar(664, 1130, 500, 714, 118, 231, "zinc")
    k.bar(46, 70, 705, 707, 100, 231, "zinc")
    k.bar(498, 522, 700, 702, 100, 231, "zinc")
    k.bar(498, 500, 650, 700, 100, 231, "zinc")
    # fronts of the two places without a supply
    x, y, z = lay.SUPPLY_X[4], lay.SUPPLY_Y, lay.SUPPLY_Z
    k.bar(x + 4, x + 170, y + 1, y + 4, z + 4, z + 284, "ecream")
    x = lay.SUPPLY_X[5]
    k.bar(x + 2, x + 172, y + 2, y + 5, z + 4, z + 284, "zinc", "y-")
    k.sheet("blank_supply", x + 2, x + 172, z + 4, z + 284, y + 2)


def blower(k, x, y=470):
    """Smooth drum hung under the shelf, a narrower motor below it with its cord at the front, a square mouth to the rear."""
    z = lay.SHELF[0] - 3
    k.tube_at(x, y, z - 128, [(150, 0), (161, 2), (165, 7), (165, 126), (165, 128)], "drum", "z", 36)
    k.tube_at(
        x, y, z - 212, [(52, 0), (66, 4), (72, 14), (72, 60), (74, 61), (74, 71), (72, 72), (72, 84)], "motor", "z", 24
    )
    k.bar(x - 9, x + 9, y - 80, y - 73, z - 154, z - 140, "steel")  # clamp of the motor's band
    for i in range(3):  # the arms that carry the motor
        keep = k.m
        k.at(x, y, 0, 90 + 120 * i)
        k.bar(66, 142, -6, 6, z - 137, z - 128, "zincdark")
        k.bar(136, 142, -6, 6, z - 128, z - 121, "zincdark")
        k.m = keep
    a, b, c, d, y0, y1 = x - 60, x + 100, z - 115, z - 13, y + 120, 690  # open square outlet to the plenum
    for q in ((a, a + 1.5, c, d), (b - 1.5, b, c, d), (a, b, c, c + 1.5), (a, b, d - 1.5, d)):
        k.bar(q[0], q[1], y0, y1, q[2], q[3], "zinc")
    for q in ((a - 6, a, c - 6, d + 6), (b, b + 6, c - 6, d + 6), (a, b, c - 6, c), (a, b, d, d + 6)):  # its flange
        k.bar(q[0], q[1], y1 - 2, y1, q[2], q[3], "zinc")
    for i in range(9):  # the wheel's blades at the back of the outlet
        k.bar(a + 12 + 16 * i, a + 15 + 16 * i, y0 + 30, y0 + 46, c + 2, d - 2, "motor", "z- z+")
    # inlet on the front of the motor, plug, and the cord: right, up under the shelf, to the rear and down to the controller
    m = z - 184
    k.bar(x - 11, x + 11, y - 82, y - 66, m - 15, m + 15, "steel")
    k.bar(x - 9, x + 9, y - 106, y - 82, m - 12, m + 12, "wireblack")
    s = x + 178 if x < 900 else x + 108
    path = [
        (x + 6, y - 97, m),
        (x + 40, y - 101, m),
        (x + 84, y - 112, m + 14),
        (x + 104, y - 138, z - 90),
        (x + 114, y - 150, z - 26),
        (s, y - 120, z - 12),
        (s, y + 150, z - 14),
        (s, y + 184, z - 50),
    ]
    if x < 500:  # across the floor to the controller
        path += [(s, y + 184, 200), (s + 30, y + 180, 126), (620, 640, 124), (664, 620, 150)]
    else:
        path += [(s, y + 184, 230)]
    k.pipe(path, 4.5, "wireblack", 6, 3)


def console(k):
    """Battery and clock panel over the LSI-11 console computer."""
    x0, x1, z0, z1 = lay.BATTERY
    y = 43.0
    k.bar(x0, x1, y, y + 3, z0, z1, "ecream", "y-")
    k.sheet("battery", x0, x1, z0, z1, y)
    k.bar(x0 + 34, x1 - 14, y + 3, 420, z0 + 6, z1 - 4, "zinc", "y-")
    for px, pz, r, col in ((40, 62, 5, "steel"), (56, 24, 8, "blackp"), (78, 64, 3.6, "ledoff")):
        k.tube_at(x0 + px, y - 9, z0 + pz, [(r * 0.8, 0), (r, 2), (r, 9)], col, "y", 12)
    k.bar(x0 + 236, x0 + 252, y - 9, y, z0 + 14, z0 + 22, "blackp", "y+")
    x0, x1, z0, z1 = lay.LSI
    k.bar(x0, x1, y - 6, y + 14, z0, z1, "blackp")
    k.bar(x0 + 16, x1 - 14, y + 14, 480, z0 + 4, z1 - 4, "zincdark", "y-")
    k.sheet("lsi", x1 - 178, x1 - 28, z0 + 30, z0 + 64, y - 6.3)
    for i in range(3):
        a = x1 - 178 + 76 + 22 * i
        k.bar(a - 3, a + 3, y - 14, y - 6, z0 + 44, z0 + 54, "plasticw", "y+")
        k.tube_at(a, y - 8.5, z0 + 59, [(1.6, 0), (2, 2)], "redled" if i == 0 else "ledoff", "y", 6)
    for z in (z0 + 20, z1 - 20):
        for x in (x0 + 5, x1 - 5):
            k.tube_at(x, y - 9, z, [(3.6, 0), (4, 3)], "steel", "y", 8)


def expander_panel(k):
    """Connector panel on the wall towards the neighbour: nine tall connectors and three small ones, J1-J3 hold the UNIBUS."""
    k.bar(28, 30, 200, 600, 112, 232, "zinc")
    for i in range(9):  # J10-J12, J1-J6 from the front
        y = 232 + 32 * i
        k.bar(30, 38, y - 7, y + 7, 126, 218, "blackp", "x-")
    for z in (134, 166, 198):
        k.bar(30, 35, 544, 560, z, z + 16, "blackp", "x-")


def hinge_post(k):
    """What stays when the floppy drive swings out: bar with its two pivots, and the drive's power unit behind."""
    x, y = lay.PIVOT
    for z in (lay.CARRIER[2] - 62, lay.CARRIER[3] + 4):
        k.bar(x - 16, x + 16, y - 18, y + 30, z, z + 14, "blackp")
        k.tube_at(x, y - 20, z + 7, [(4, 0), (4, 3)], "steel", "y", 8)
    k.bar(542, 606, 130, 420, 279, 497, "blackp")
    k.bar(540, 608, 128, 130, 277, 499, "zincdark")
    for i in range(6):
        for j in range(4):
            k.quad(
                [
                    (556 + 11 * j, 127.8, 300 + 30 * i),
                    (562 + 11 * j, 127.8, 300 + 30 * i),
                    (562 + 11 * j, 127.8, 312 + 30 * i),
                    (556 + 11 * j, 127.8, 312 + 30 * i),
                ],
                uvbox(k, "hole"),
            )


def floppy(k):
    """RX01 drive on end, on a plate that swings about the bar at its left."""
    x0, x1, z0, z1 = lay.DRIVE
    a, b, c, d = lay.CARRIER
    px, py = lay.PIVOT
    y = 50.0
    k.tube_at(px, py, c - 46, [(9, 0), (9, d - c + 48)], "blackp", "z", 10)
    k.bar(px - 12, px + 14, py - 16, py + 12, c + 6, d - 8, "blackp")
    k.bar(x0, x1, y, y + 250, z0, z1, "drive")
    k.bar(x0 + 5, x1 - 5, y - 2, y, z0 + 14, z1 - 12, "ecream", "y+")
    k.bar(x0 - 2, x1 + 2, y - 2, y + 252, z1, z1 + 20, "plasticw")  # its front, looking up
    k.bar(x0 + 6, x1 - 8, y + 4, y + 246, z1 + 20, z1 + 44, "plasticw")
    k.bar((x0 + x1) / 2 - 22, (x0 + x1) / 2 + 28, y - 1, y + 20, z1 + 26, z1 + 47, "blackp")
    k.bar(x0 + 30, x1 - 30, y + 90, y + 96, z1 + 44, z1 + 45, "blackp")  # the disk's slit
    p0, p1, q0, q1 = lay.WINDOW
    # plate in four pieces round the opening
    yy = y + 44
    r = k.rects["carrier"][0]

    def piece(xa, xb, za, zb):
        k.bar(xa, xb, yy, yy + 2.5, za, zb, "zinc", "y-")
        u = lambda t: r[0] + (r[2] - r[0]) * (t - a) / (b - a)  # noqa: E731
        v = lambda t: r[1] + (r[3] - r[1]) * (t - c) / (d - c)  # noqa: E731
        k.quad([(xa, yy, za), (xb, yy, za), (xb, yy, zb), (xa, yy, zb)], (u(xa), v(za), u(xb), v(zb)))

    piece(x1, p0, c, d)
    piece(p1, b, c, d)
    piece(p0, p1, c, q0)
    piece(p0, p1, q1, d)
    k.bar(p0 - 4, p1 + 4, yy + 14, yy + 16, q0 - 4, q1 + 4, "blackp")
    k.bar(px, x0, yy, yy + 3, c + 20, c + 60, "zinc")
    k.bar(px, x0, yy, yy + 3, d - 60, d - 20, "zinc")
    k.bar(x1, b, yy + 2, yy + 20, c, c + 2, "zinc")
    k.bar(x1, b, yy + 2, yy + 20, d - 2, d, "zinc")
    k.pipe(
        [
            (b - 16, yy, 398),
            (b - 16, yy - 26, 398),
            (b - 16, yy - 34, 410),
            (b - 16, yy - 34, 476),
            (b - 16, yy - 26, 488),
            (b - 16, yy, 488),
        ],
        4.6,
        "blackp",
        8,
    )
    k.bar(b - 14, b + 12, yy - 8, yy - 3, c - 32, c + 56, "blackp")  # latch arm
    for z in (c - 16, c + 34):
        k.tube_at(b - 1, yy - 12, z, [(5, 0), (5, 4)], "steel", "y", 8)
    k.outline([(690, 158), (756, 158), (756, z0), (690, z0)], y + 4, y + 7, "drive")
    k.bar(697, 749, y + 2, y + 4, 164, z0 - 8, "blackp", "y+")


def airflow(k):
    """Black plate with an orange stripe that takes the draught of a missing cage."""
    k.bar(1024, 1110, 176, 178, 978, 1382, "blackp")
    k.bar(1024, 1110, 178, 200, 978, 980, "blackp")
    k.bar(1024, 1110, 178, 200, 1380, 1382, "blackp")
    k.bar(1024, 1110, 175.4, 176, 1198, 1211, "orange", "y+")
    for z in (992, 1368):
        for x in (1032, 1102):
            k.tube_at(x, 173, z, [(3.2, 0), (3.6, 3)], "steel", "y", 8)


# --- the kit --------------------------------------------------------------------------------------------------------

STEPS = [
    "Unlock and open the front doors", "Unlock and open the rear doors", "Loosen the thumb screws and take off the exhaust plenum",
    "Turn the fasteners and lift off the top covers", "Pull off the end panels", "Unscrew the airflow panel",
    "Slide the UNIBUS box out on its rails", "Lift off its cover and pull a board", "Swing the floppy drive out",
    "Slide boards out of the card cages", "Unplug the memory power supply, pull it out and take off its side cover",
]  # fmt: skip


def chromate(obs, old, sheet, rects):
    """The closed model's plain colours to the inside sheet, its zinc as pieces of the plated picture."""
    was = {
        o: [i for i, p in enumerate(o.data.polygons) if o.data.materials[p.material_index].name == "zinc"]
        for o in obs
        if o.data.materials
    }
    swatch(obs, old, sheet)
    for o, faces in was.items():
        me = o.data
        uv = pl.layer(me, "art").data
        for i in faces:
            ls = me.polygons[i].loop_indices
            for li, c in zip(
                ls,
                plating([me.vertices[me.loops[q].vertex_index].co for q in ls], rects, PLATED["zinc"]),
                strict=True,
            ):
                uv[li].uv = c


def open_kit(a, arts):
    vb = vax780_box
    from machines.vax780_racks import case as vc
    from machines.vax780_racks import model as vr
    from machines.vax780_racks import rear

    m = vc.materials(a)
    sheet = pl.material("vaxin", "#ffffff", 0.5, tex=f"{a}/vax780_inside.png", shine=f"{a}/vax780_inside_shine.png")
    uv, rects = arts["in_uv"], arts["in"]
    ebody, ep = vr.expander(m, arts)
    cbody, cp = vr.processor(m, arts)
    for o in cbody:  # the lower front beam stands higher than in the closed model, where doors hide it
        zs = [v.co.z for v in o.data.vertices]
        if o.name.startswith("rail") and max(zs) < 130 and max(v.co.y for v in o.data.vertices) < 100:
            mid = (max(zs) + min(zs)) / 2
            for v in o.data.vertices:
                v.co.z = 128 if v.co.z > mid else 108

    def keep(obs):
        """Without the stand-ins of the closed model, which go for good: left in the scene they would shade the bake."""
        out = [o for o in obs if not o.name.startswith("fill_")]
        for o in set(obs) - set(out):
            bpy.data.objects.remove(o)
        return out

    ebody, cbody = keep(ebody), keep(cbody)
    # the closed model's grained paints, prints and lit lamps stay; its other colours move to the one sheet
    old = {
        n: c
        for n, c in uv.items()
        if n.startswith("p_") or n in ("zinc", "steel", "olive", "gapside", "vaxvoid", "black", "smoke")
    }
    for at, groups in ((vr.EXP, (ebody, *ep.values())), (vr.CPU, (cbody, *cp.values()))):
        for g in groups:
            chromate(place(g, at), old, sheet, rects)

    def mk(name, at, *draw):
        k = Kit(uv, rects)
        for d in draw:
            d(k)
        return place([k.make("bits_" + name, sheet)], at)

    rng = random.Random(780)

    def boards(k):
        for c, (_, _, slots) in lay.CAGES.items():
            for n, kind in slots.items():
                if (c, n) in lay.OUT:
                    continue
                if kind == "b":
                    blank(k, lay.slot(c, n))
                else:
                    board(k, lay.slot(c, n), rng)

    def supplies(k):
        for i in range(3):
            ps.closed(k, lay.SUPPLY_X[i])
            ps.mains_plug(k, i)
            ps.leads(k, i)
        ps.link(k, 0, 103)
        ps.link(k, 1, 71)

    cpu, exp = vr.CPU, vr.EXP
    w, dep, e = vc.CPU_W, vc.DEPTH, vr.EDGE
    f, b = vc.DOOR_Y, dep - rear.FACE

    def pt(at, x, y, z):
        return (x + at[0], y + at[1], z)

    P, up, H = op.Part, op.move, op.hinge
    z = (0, 0, 1)
    # the airflow panel reaches 3 mm behind the front post at its right: it goes a little to the left on its way out
    sx = lay.slot
    parts = [
        P("frame_cpu", "CPU cabinet frame", [*cbody, *mk("shelf", cpu, shelf, hinge_post)], ao=(2048, 2048), note="Zinc-plated steel. The control panel stays on it."),
        P("frame_exp", "UNIBUS cabinet frame", [*ebody, *mk("rails", exp, vb.rails)], ao=(1024, 1024), note="Expansion cabinet for terminal lines and other slow devices."),
        P("door_exp", "UNIBUS cabinet front door", ep["door_exp"], [H(1, pt(exp, e, f, 760), z, -108)], ao=(1024, 1024), note="Four rows of slots let the air through."),
        P("door_left", "Left front door", cp["door_left"], [H(1, pt(cpu, e, f, 760), z, -100)], ao=(1024, 1024), note="Two flush latches and a lock."),
        P("door_right", "Right front door", cp["door_right"], [H(1, pt(cpu, w - e, f, 760), z, 100)], ao=(1024, 1024), note="It covers the memory. Four rows of slots let the air through."),
        P("back_exp", "UNIBUS cabinet rear door", ep["back_exp"], [H(2, pt(exp, e, b, 800), z, 100)], ao=(1024, 1024), note="One full-length door, with slots for the air."),
        P("back_left", "Rear door behind the processor", cp["back_left"], [H(2, pt(cpu, e, b, 1050), z, 100)], ao=(1024, 1024), note="One of a pair with the hinges on the outside. Slots let the air through."),
        P("back_right", "Rear door behind the memory", cp["back_right"], [H(2, pt(cpu, w - e, b, 1050), z, -100)], ao=(1024, 1024), note="The other door of the pair. One lock holds both."),
        P("plenum", "Exhaust plenum", cp["plenum_cpu"], [up(3, (0, 250, 0), (0, 0.6)), up(3, (0, 60, -165), (0.6, 1))], ao=(1024, 512), note="The blowers push the warm air out through its slots."),
        P("top_exp", "UNIBUS cabinet cover", ep["top_exp"], [up(4, (0, 0, 250))], ao=(512, 512), note="Held by fasteners that turn, like the cover of the CPU cabinet."),
        P("top_cpu", "CPU cabinet cover", cp["top_cpu"], [up(4, (0, 0, 250))], ao=(512, 512), note="It lifts off once its fasteners are turned."),
        P("end_exp", "Left end panel", ep["end_exp"], [up(5, (-250, 0, 0))], ao=(512, 512), note="This cabinet's only end panel: its other side stands against the CPU cabinet."),
        P("end_right", "Right end panel", cp["end_right"], [up(5, (250, 0, 0))], ao=(512, 512), note="It hangs on buttons and pulls off."),
        P("panel_air", "Airflow panel", mk("airflow", cpu, airflow), [up(6, (0, -90, 0), (0, 0.12)), up(6, (-8, 0, 0), (0.08, 0.18)), up(6, (0, -330, 0), (0.18, 0.42)), up(6, (0, 0, -974), (0.4, 0.8)), H(6, pt(cpu, 1067, 176, 978), (1, 0, 0), 90, (0.8, 1))], note="Holds the draught back where no boards are fitted."),
        P("cages", "Card cages and SBI backplane", mk("cages", cpu, cages, ps.strips, ps.headers), ao=(2048, 1024), note="Processor at the left, UNIBUS adapter in the middle, memory at the right."),
        P("cable_sbi", "SBI cables", mk("sbi", cpu, bus_cables), note="The synchronous backplane interconnect ties processor, memory and adapters together."),
        P("cable_unibus", "UNIBUS cables", mk("unibus", cpu, unibus_cables, expander_panel), note="From the adapter to the neighbouring cabinet."),
        P("boards", "Circuit boards", mk("boards", cpu, boards), note="The processor fills more than twenty boards of ordinary TTL chips."),
        P("card_clock", "Clock board M8232", mk("clock", cpu, lambda k: clock(k, sx("ka", 16))), [up(10, (0, -390, 0), (0, 0.8))], note="Slot 16. Three crystal oscillators set the pace of the processor."),
        P("card_unibus", "UNIBUS adapter board M8271", mk("ucb", cpu, lambda k: plain_board(k, sx("dw", 2), rng, "chipb")), [up(10, (0, -260, 0), (0.1, 0.9))], note="Slot 2 of the DW780."),
        P("card_memory", "Memory board", mk("ram", cpu, lambda k: plain_board(k, sx("ms", 10), rng, "chipc")), [up(10, (0, -345, 0), (0.2, 1))], note="One of the arrays of the MS780."),
        P("supplies", "Power supplies H7100", mk("supplies", cpu, supplies), ao=(1024, 1024), note="One for the floating point unit and two for the processor."),
        P("psu_memory", "Memory power supply H7100", mk("psu", cpu, lambda k: ps.whole(k, lay.SUPPLY_X[3])), [up(11, (0, -500, 0), (0.35, 0.8))], ao=(1024, 1024), note="Five lamps tell what went wrong. The two large capacitors store the rectified mains."),
        P("psu_cover", "Side cover of the power supply", mk("cover", cpu, lambda k: ps.cover(k, lay.SUPPLY_X[3])), [up(11, (0, -500, 0), (0.35, 0.8)), up(11, (150, 0, 0), (0.8, 1))], note="Taken off, it shows the inside of the memory power supply."),
        P("plug_memory", "Power plug", mk("plug", cpu, lambda k: ps.mains_plug(k, 3)), [up(11, (0, -60, 12), (0, 0.15)), up(11, (350, 0, 0), (0.15, 0.35))], note="It is pulled before the memory power supply comes out."),
        P("leads_memory", "Memory supply leads", mk("leads", cpu, ps.memory_leads), [up(11, (0, 70, 0), (0, 0.25))], note="They carry the supply voltage to the memory boards."),
        P("blowers", "Blowers", mk("blowers", cpu, *(lambda k, x=x: blower(k, x) for x in lay.BLOWERS)), ao=(1024, 512), note="Three drums under the shelf move the cooling air."),
        P("console", "LSI-11 console computer", mk("console", cpu, console), ao=(512, 512), note="A small PDP-11 that starts the VAX and watches over it."),
        P("floppy", "Floppy drive RX01", mk("floppy", cpu, floppy), [H(9, pt(cpu, *lay.PIVOT, 400), z, -78)], ao=(1024, 512), note="Eight-inch disk with the microcode and the console program."),
        *vb.parts(mk, exp),
    ]  # fmt: skip
    for q in parts:  # places on a grid of 1/16 mm pack to less
        for o in q.objs:
            for v in o.data.vertices:
                v.co = [round(c * 16) / 16 for c in v.co]
    cables = [{"wires": ["#8c8e90"] * 6, "r": 1.6, "a": op.end("floppy", pt(cpu, 690, 302, 270), (0, 1, 0), (3.4, 0, 0)),
               "b": op.end("frame_cpu", pt(cpu, 574, 422, 330), (0, 1, 0), (0, 0, 3.4))}]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["cpu", "expander"], "cables": cables, "at": (0, 0, 0)}
