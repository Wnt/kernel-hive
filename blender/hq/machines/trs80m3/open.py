"""The TRS-80 Model III taken apart, for openable.py: named parts and their motions. Sources: sources.md, "Inside".

Order after the service manual 26-1061/1062/1063, "Disassembly", and the photographs: screws, case top with the tube, keyboard,
shield and boards at the rear, supplies, drives, brackets, then the tube out of the case top. New parts are built in
the case frame (case.py) and set on the desk by trs80m3.desk."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines.kaypro import drive as kd
from machines.trs80m3 import base as tb
from machines.trs80m3 import boards as bd
from machines.trs80m3 import case as tc
from machines.trs80m3 import layout as lay
from machines.trs80m3 import metal as mt
from machines.trs80m3 import units as un

STEPS = ["Turn out the screws below and at the rear", "Lift the case top off with the picture tube", "Lift the keyboard off", "Take off the shield and lift the CPU board out",
         "Lift out the disk controller and the RS-232 board", "Slide out the two disk drives", "Remove the two power supplies", "Take out the drive bracket",
         "Take the picture tube and the video board out of the case top", "Open the keyboard, lift a logic board and pull the chips"]  # fmt: skip


def open_art(a):
    from machines.trs80m3 import inart as trs80m3_inart

    return trs80m3_inart.artwork(a)


def materials(a):
    mats = geo.bpy.data.materials
    return {
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/tr_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/tr_inside.png"),
        "zincsheet": pl.material("zincsheet", "#959a99", 0.46, 0.45, normal=0.4, grain=a),
        "steel": mats["steel"], "black": mats["panel"], "inner": mats["inner"],
    }  # fmt: skip


def middle(o):
    v = [p.co for p in o.data.vertices]
    return sum(v, geo.Vector()) / len(v)


def take(obs, test):
    """Move out of `obs` what the test (name, middle in the case frame) picks."""
    got = [o for o in obs if test(o.name.split(".")[0], middle(o) - geo.Vector(desk((0, 0, 0))))]
    obs[:] = [o for o in obs if o not in got]
    return got


def desk(p):
    from machines.trs80m3 import model as tr

    return tr.desk(p)


def near(x, y, spots):
    return any(abs(x - a) < 1.5 and abs(y - b) < 1.5 for a, b in spots)


def drive(m, uv, rects, i, front):
    """A drive with the front of the closed machine, and its logic board."""
    body = kd.drive(m, uv, rects, 0)
    roof = kd.FLOORS[0] + bd.LOGIC - 0.2
    for o in body:  # posts and wires end under the logic board
        for v in o.data.vertices:
            v.co.z = min(v.co.z, roof)
    bd.seat(body, i)
    logic = bd.seat(bd.logic(m, uv, rects), i)
    return front + desk(body), desk(logic)


def open_kit(a, arts):
    from machines.trs80m3 import model as tr

    c = op.closed(tr.build(a, arts), "system", "keyboard", "cables")
    base, shell, front, keys = c["system"], c["panel_shell"], c["panel_tube"], c["panel_keys"]
    m = materials(a)
    uv, rects = arts["in_uv"], arts["in"]
    P, move, hinge = op.Part, op.move, op.hinge

    # --- the closed machine, sorted -----------------------------------------------
    names = ("drive", "slotrim", "door", "doorlug", "stop", "ring", "throat", "ledfd0", "ledfd1", "well", "guide")
    fronts = [
        take(base, lambda n, p, hi=hi: p.x > 60 and p.z > 60 and p.y < 40 and (p.z > 185) == hi) for hi in (False, True)
    ]
    print("[hq] fronts", sorted({o.name.split(".")[0] for f in fronts for o in f} - set(names)))
    rear = take(base, lambda n, p: n in ("screw", "d_cross") and p.z > 200)
    heads = {}
    groups = {
        "left": lambda x, y: x < -200,
        "right": lambda x, y: x > 200,
        "front": lambda x, y: y < -200 and abs(x) < 5,
        "back": lambda x, y: y > 280,
    }
    for g, f in groups.items():
        spots = [q for q in (*tb.SCREWS, *mt.DEEP) if f(*q)]
        heads[g] = take(base, lambda n, p, s=spots: n in ("screw", "d_cross") and near(p.x, p.y, s)) + desk(
            mt.shanks(m, spots)
        )
    rear += desk([geo.cylinder("shank", 2.0, 268, tc.lean(250.5, 281.0) - 0.8, "y", m["steel"], (0, 250.5), 8)])
    edge = take(front, lambda n, p: n == "tube_edge")
    rim = take(keys, lambda n, p: n in ("keybezel", "hairline", "collar", "ram", "ramart"))
    shell += front + desk(mt.posts(m))
    for o in rim:  # a little air between the surround and its opening, so that the case top slides past it
        if o.name.startswith("keybezel"):
            for v in o.data.vertices:
                v.co.x *= 0.9965
                v.co.y = MIDDLE + (v.co.y - MIDDLE) * 0.988

    # --- new parts ----------------------------------------------------------------
    cpu, ics = bd.cpu(m, uv, rects)
    fdc, ic_fdc = bd.fdc(m, uv, rects)
    flat = bd.films(m, uv, rects)
    main, second = un.supplies(m, uv, rects)
    crt = un.tube(m, uv, rects)
    new = {"serial": bd.serial(m, uv, rects), "video": un.video(m, uv, rects), "chassis": mt.chassis(m, uv, rects), "bracket": mt.brackets(m, uv, rects), "shield": mt.shield(m), "base": mt.base(m, uv, rects),
           "keys": mt.keyboard(m, uv, rects), "power": mt.drive_power(m, uv, rects), "ribbon": mt.drive_cable(m, uv, rects)}  # fmt: skip
    for obs in (cpu, *ics.values(), fdc, ic_fdc, flat, main, second, crt, *new.values()):
        desk(obs)
    drives = [drive(m, uv, rects, i, fronts[i]) for i in (0, 1)]

    # --- motions ------------------------------------------------------------------
    s = tr.SHIFT
    out = geo.Vector((0, -math.cos(math.radians(tc.LEAN)), math.sin(math.radians(tc.LEAN))))  # way out of a drive
    up = geo.Vector((0, out.z, -out.y))

    def pull(i, t0, t1, x):
        """Out along its tilted seat, level, to the right and down onto the desk."""
        p = geo.Vector(desk(tuple(bd.seat_matrix(i) @ bits.Vector((kd.XM, kd.FRONT, kd.FLOORS[0])))))
        t = [t0 + (t1 - t0) * q for q in (0, 0.45, 0.55, 0.8, 1)]
        return [
            move(6, tuple(out * 232), (t[0], t[1])),
            hinge(6, tuple(p), (1, 0, 0), tc.LEAN, (t[1], t[2])),
            move(6, (x - p.x, 0, 0), (t[2], t[3])),
            move(6, (0, -442 - p.y - out.y * 232, 5 - p.z - out.z * 232), (t[3], t[4])),
        ]

    def fall(x, y, rise=60):
        """A screw: down out of its hole, aside, and level with the desk again while the computer is set down."""
        return [
            move(1, (0, 0, -rise), (0.22, 0.42)),
            move(1, (x, y, 0), (0.42, 0.66)),
            move(1, (0, 0, rise - 12), (0.7, 1)),
        ]

    cx = lay.CPU_AT[0] - lay.CPU.w / 2
    vy = lay.VIDEO_AT[1] + lay.VIDEO[0] / 2 + s
    parts = [
        P("base", "Lower case half", base + new["base"], [], None, (2048, 2048), note="All sockets look down through it; the brightness and contrast wheels sit at its left edge."),
        P("chassis", "Metal chassis", new["chassis"], [], None, (1024, 1024), note="This upright plate carries every circuit board of the computer."),
        P("cable_mains", "Mains cord", c["cables"], [], "base", note="It is fixed to the computer."),
        P("screws_left", "Case screws, left", heads["left"], fall(-50, 0), note="Four screws that come in from below."),
        P("screws_right", "Case screws, right", heads["right"], fall(42, 0), note="Three screws that come in from below."),
        P("screw_front", "Case screw, front", heads["front"], fall(0, -44), note="It sits under the middle of the keyboard."),
        P("screws_rear", "Case screws, rear edge", heads["back"], fall(0, 62), note="Two screws under the rear edge."),
        P("screw_back", "Screw of the rear wall", rear, [move(1, (0, 40, 0), (0.1, 0.4)), move(1, (0, 0, -236), (0.45, 0.95))], note="The only case screw that is not on the underside."),
        P("panel_top", "Case top", shell, [move(2, (0, 0, 340), (0, 0.55)), move(2, (-480, 0, -40), (0.55, 1))], None, (1024, 1024), note="It lifts off with the picture tube and the video board still inside."),
        P("crt", "Picture tube", edge + crt, [move(9, (0, 13, -2), (0, 0.05)), move(9, (45, 0, 0), (0.05, 0.12)), move(9, (0, 31, -34), (0.12, 0.18)), move(9, (0, 0, -318), (0.18, 0.44)), move(9, (67, -90, 0), (0.44, 0.55))], "panel_top", (512, 512), note="A 12-inch black-and-white tube."),
        P("screen", "Picture", c["screen"], parent="crt", note="16 lines of 64 characters, or 128 by 48 blocks."),
        P("board_video", "Video board", new["video"], [move(9, (22, 0, 0), (0.55, 0.6)), move(9, (0, 0, -337), (0.6, 0.78)), hinge(9, (lay.VIDEO_AT[0], vy, 0), (0, 0, 1), -90, (0.78, 0.88)),
                                                         move(9, (28, -285, 0), (0.88, 1))], "panel_top", (512, 512), note="Makes the high voltage of the tube and steers its beam."),
        P("keyboard", "Keyboard", keys + new["keys"], [move(3, (0, 0, 45), (0, 0.3)), move(3, (0, -238, 0), (0.3, 0.8)), move(3, (0, 0, -35), (0.8, 1))], None, (1024, 512), note="65 keys made by Alps, and the orange reset button."),
        P("keyboard_bezel", "Keyboard surround", rim, [move(10, (0, 0, 50), (0, 0.15)), move(10, (0, -150, 0), (0.15, 0.4)), move(10, (0, 0, -50), (0.4, 0.5))], "keyboard", (1024, 512), note="The chrome plate on it tells the size of the memory."),
        P("panel_shield", "Shield", new["shield"], [move(4, (0, 30, 0), (0, 0.1)), move(4, (0, 0, 495), (0.1, 0.35)), move(4, (385, 0, 0), (0.35, 0.5))], None, (512, 512), note="A metal sheet over the CPU board."),
        P("cable_flat", "Flat cables between the boards", flat, [move(4, (0, 0, 440), (0.35, 0.55))], note="They join the two smaller boards to the CPU board."),
        P("mainboard", "CPU board", cpu, [move(4, (0, 0, 315), (0.55, 0.78)), move(4, (0, 60, 0), (0.78, 0.84)), hinge(4, (cx, lay.CPU_AT[1] + s, 0), (0, 0, 1), 180, (0.84, 1))], None, (1024, 1024), note="It stands upright at the rear, with its parts facing backwards."),
        P("board_fdc", "Disk controller board", fdc, [move(5, (0, 0, 330), (0, 0.3)), move(5, (190, 0, 0), (0.3, 0.5)), hinge(5, (lay.FDC_AT[0] + lay.FDC.h / 2, lay.FDC_AT[1] + s, 0), (0, 0, 1), 180, (0.5, 0.6))], None, (512, 512),
          note="It was sold with the drives; a Model III without drives has none."),
        P("board_serial", "RS-232 board", new["serial"], [move(5, (0, 0, 330), (0.35, 0.65)), move(5, (460, -60, 0), (0.65, 0.88)), hinge(5, (lay.SERIAL_AT[0] - lay.SERIAL.h / 2, lay.SERIAL_AT[1] + s, 0), (0, 0, 1), 180, (0.88, 1))], None, (512, 512),
          note="Serial port for a modem or another computer."),
        P("cable_power", "Power leads of the drives", new["power"], [move(7, (0, 3, 12), (0, 0.05)), move(7, (0, 0, 330), (0.05, 0.25)), move(7, (0, -80, 0), (0.25, 0.3)), move(7, (560, 0, 0), (0.3, 0.45)), move(7, (0, -120, -400), (0.45, 0.55))], note="Red-brown plugs go to the supply, white ones to the drives."),
        P("psu_drives", "Power supply of the drives", second, [move(7, (-46, 0, 0), (0.25, 0.32)), move(7, (0, 0, 240), (0.32, 0.5)), hinge(7, (lay.PSU_DRIVE[0], lay.PSU_DRIVE[1] - 55 + s, 0), (0, 0, 1), 90, (0.5, 0.6)),
                                                                    move(7, (-160, -28, 0), (0.6, 0.72)), move(7, (0, 0, -240), (0.72, 0.85))], None, (512, 512), note="The same board as the main supply. Both were made by Astec."),
        P("psu_main", "Main power supply", main, [move(7, (-4, -80, 0), (0.85, 1))], None, (512, 512), note="Feeds the boards and the picture tube."),
        P("drive_0", "Disk drive 0", drives[0][0], pull(0, 0.42, 1.0, 354), None, (1024, 1024), note="Tandon TM100-1, one head, 5.25-inch disks. The computer starts from this one."),
        P("drive_0_board", "Logic board of drive 0", drives[0][1], [move(10, tuple(up * 75), (0, 0.4))], "drive_0", note="Runs the motors of the drive and amplifies the signal of the head."),
        P("drive_1", "Disk drive 1", drives[1][0] + drives[1][1], pull(1, 0.0, 0.58, 516), None, (1024, 1024), note="The same as drive 0, shown whole."),
        P("cable_drives", "Drive cable", new["ribbon"], [move(8, (0, -14, 0), (0, 0.05)), move(8, (0, -16, 300), (0.05, 0.3)), move(8, (440, 0, 0), (0.3, 0.5)), move(8, (0, 0, -300), (0.5, 0.62))], note="One 34-way ribbon serves both drives."),
        P("bracket", "Drive bracket", new["bracket"], [move(8, (0, 0, 80), (0.5, 0.65)), move(8, (335, 0, 0), (0.65, 0.88)), move(8, (0, 0, -95), (0.88, 1))], None, (512, 512), note="Two bent plates hold the drives, tilted like the front of the case."),
        P("ic_cpu", "Z80 processor", ics["ic_cpu"], [move(10, (0, 48, 0), (0.5, 0.9))], "mainboard", note="It runs at about 2 MHz."),
        P("rom", "ROM chips", ics["rom"], [move(10, (0, 34, 0), (0.45, 0.85))], "mainboard", note="They hold the BASIC language, so the computer can start without a disk."),
        P("ram", "Memory chips", ics["ram"], [move(10, (0, 26, 0), (0.4, 0.8))], "mainboard", note="Three rows of eight chips make 48 KB."),
        P("ic_fdc", "FD1793 disk controller", ic_fdc, [move(10, (0, 40, 0), (0.5, 0.9))], "board_fdc", note="Made by Western Digital. It turns the signal of the drives into bytes and back."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "keyboard", "cables"],
        "at": (0, 0, 0),
        "cables": cables(),
        "motions": [move(1, (0, 0, RISE), (0, 0.2)), move(1, (0, 0, -RISE), (0.7, 1))],
    }


RISE = 125.0
MIDDLE = -177.0  # y of the middle of the keyboard surround on the desk


def cables():
    """Loose cables between parts; the wires of the photographs."""
    black, white, orange, violet, grey, red = "#1b1b1d", "#dcd6c6", "#ce6a2c", "#6e4682", "#9ea2a8", "#b02c30"

    def end(node, p, way, spread):
        return op.end(node, desk(tuple(p)), way, spread)

    key = math.radians(tc.SLOPE)
    x, v, z = mt.CABLE
    q = (x, tc.DECK0[1] + v * math.cos(key) - z * math.sin(key), tc.DECK0[2] + v * math.sin(key) + z * math.cos(key))
    ax, ay, az = lay.VIDEO_AT
    px, py, pz = lay.PSU_MAIN
    dx, dy, dz = lay.PSU_DRIVE
    (r0, r1, r2), (e0, _, _) = mt.RIBBON
    return [
        {"wires": [black, black, orange, white, violet], "r": 1.1, "reach": [14, 14], "a": end("base", (-183, 182, 56), (0.2, -0.3, 1), (2.6, 0, 0)), "b": end("board_video", (ax + 16, ay + 104, az - 20), (0.6, 0, -1), (0, 2.6, 0))},
        {"wires": [red, *[grey] * 19], "r": 0.45, "flat": True, "reach": [20, 20], "a": end("chassis", ((r0 + e0) / 2, r1, r2), (0, -1, 0), (-1.27, 0, 0)), "b": end("keyboard", q, (0, 1, 0.05), (1.27, 0, 0))},
        {"wires": [black, white], "r": 1.1, "reach": [16, 16], "a": end("base", (-137, 209, 27), (1, -0.3, 0.2), (0, 3, 0)), "b": end("psu_main", (px - 132, py - 24, pz + 81), (-1, -0.2, -0.2), (0, 0, 3))},
        {"wires": [black, white], "r": 1.1, "reach": [16, 16], "a": end("base", (-137, 203, 27), (1, -0.3, 0.2), (0, 3, 0)), "b": end("psu_drives", (dx - 24, dy - 81, dz + 132), (-0.4, 0, 1), (0, -3, 0))},
    ]  # fmt: skip
