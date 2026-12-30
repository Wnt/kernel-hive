"""The Kaypro II taken apart, for openable.py: named parts and their motions. Sources: sources.md, "Inside".

Order after the technical manual 1484-F, section 5.1, and the photographs: cords, ten screws, hood, main board, drives, cage,
front panel with the tube, the units on the rear panel and the floor. Everything is built in the frame of the closed
case (case.py) and tipped with it; `C` turns a movement of that frame into one of the desk."""

import geo
import openable as op
import pipeline as pl

from machines.kaypro import board as kb
from machines.kaypro import case as kc
from machines.kaypro import drive as kd
from machines.kaypro import kbd as kq
from machines.kaypro import keys as kk
from machines.kaypro import layout as lay
from machines.kaypro import leads as kl
from machines.kaypro import rear as kr
from machines.kaypro import units as ku

STEPS = ["Unplug the keyboard cord and the mains cord", "Remove the ten hood screws", "Lift the hood off", "Unplug the main board and lift it out", "Slide out the two disk drives",
         "Lift the drive cage out", "Take off the front panel with the picture tube", "Take out the power supply, the fan and the monitor board", "Open the keyboard",
         "Separate the picture tube, lift the drive boards and pull the chips"]  # fmt: skip


def open_art(a):
    from machines.kaypro import inart as kaypro_inart

    return kaypro_inart.artwork(a)


def materials(a):
    return {
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/kay_board.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/kay_inside.png"),
        "cage": pl.material("cage", "#ffffff", 0.42, 0.35, tex=f"{a}/kay_cage.png"),
        "inside": pl.material("inside", "#7f8488", 0.62, normal=0.5, grain=a),
        "steel": geo.bpy.data.materials["steel"],
        "black": geo.bpy.data.materials["sheet"],
    }


def C(x, y, z):
    """Movement along the tipped case's own axes, on the desk."""
    from machines.kaypro import model as kp

    return (x, y * kp.COS + z * kp.SIN, -y * kp.SIN + z * kp.COS)


def middle(o):
    """Middle of an object in the frame of the case."""
    from machines.kaypro import model as kp

    vs = [v.co for v in o.data.vertices]
    x, y, z = ((min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 for i in range(3))
    y, z = y - kp.DESK, z - kp.SOLE
    return x, y * kp.COS - z * kp.SIN, y * kp.SIN + z * kp.COS


def take(obs, test):
    """Move out of `obs` what the test (name, x, y, z) picks."""
    got = [o for o in obs if test(o.name.split(".")[0], *middle(o))]
    obs[:] = [o for o in obs if o not in got]
    return got


def grey(m, obs):
    """Faces of the chassis that look into the case: the same paint, but as even and dark as in photographs 06 and 07. The outside keeps the
    material of the closed model."""
    from machines.kaypro import model as kp

    for o in obs:
        if not o.name.startswith(("rear", "floor", "flange", "fold")) or o.data.materials[0].name != "case":
            continue
        o.data.materials.append(m["inside"])
        for f in o.data.polygons:
            n, c = f.normal, f.center
            y, z = c.y - kp.DESK, c.z - kp.SOLE
            y, z = y * kp.COS - z * kp.SIN, y * kp.SIN + z * kp.COS
            ny, nz = n.y * kp.COS - n.z * kp.SIN, n.y * kp.SIN + n.z * kp.COS
            if ny < -0.7 and y > -30 or nz > 0.7 and z < 4 or n.x * c.x < -0.7 * abs(c.x) or nz < -0.7 and z > 190:
                f.material_index = 1


def shanks(m, screws):
    """The threaded part of each hood screw, behind its head."""
    from machines.kaypro import model as kp

    out = []
    for o in screws:
        x, y, z = middle(o)
        if o.name.startswith("screw"):
            s = 1 if x > 0 else -1
            a, b = sorted((s * (kc.W / 2 - 9), s * (kc.W / 2 + 0.1)))
            out.append(geo.cylinder("shank", 1.7, a, b, "x", m["steel"], (y, z), 8))
        elif o.name.startswith("flat"):
            out.append(geo.cylinder("shank", 1.7, kc.H - 9, kc.H - 0.1, "z", m["steel"], (x, y), 8))
    return kp.tip(out)


def flanges(m):
    """Folded edges of the black front panel, and the lip along the top of the rear one."""
    y, t, w = kc.PANEL + 1.0, 1.2, kc.W - 2 * kc.T - 2.0
    front = [geo.box("fold", (w, 14, t), (0, y + 7, 200.0), m["black"], 0)]
    front += [geo.box("fold", (t, 14, 188), (s * (w / 2 - t / 2), y + 7, 12.0), m["black"], 0) for s in (-1, 1)]
    front.append(geo.box("bare", (22, 11, 0.2), (0, y + 7, 201.2), m["steel"], 0))
    return front


def rear_lip(m):
    w = kc.W - 2 * kc.T - 0.8
    out = [
        geo.box("fold", (w, 13, 1.2), (0, kr.FACE - 1.2 - 6.5, 200.4), m["case"], 0),
        geo.box("bare", (24, 10, 0.2), (0, kr.FACE - 8, 201.6), m["steel"], 0),
    ]
    return out


def open_kit(a, arts):
    from machines.kaypro import model as kp

    kit = kp.build(a, arts)
    c = op.closed(kit, "system", "keyboard", "cables")
    base, hood, tray, keys, cords = c["system"], c["panel_hood"], c["keyboard"], c["panel_keyplate"], c["cables"]
    m = materials(a)
    case = next(o for o in base if o.name.startswith("rear")).data.materials[0]
    uv, rects = arts["in_uv"], arts["in"]
    P, move = op.Part, op.move

    # --- the closed machine, sorted -----------------------------------------------
    drop = take(base, lambda n, x, y, z: n in ("tubeback", "throat"))
    fronts = [
        take(
            base,
            lambda n, x, y, z, lo=lo: (
                x > 65
                and lo < z < lo + 87
                and y < kc.PANEL + 20
                and n in ("drive", "slotrim", "door", "doorlug", "stop", "ring", "ledfd0", "ledfd1")
            ),
        )
        for lo in (96, 10)
    ]
    ports = take(
        base,
        lambda n, x, y, z: (
            n in ("dbody", "dface", "dflange", "cshell", "cplate", "cface", "ctongue", "sock", "wire") and y > -20
        ),
    )
    edge = take(base, lambda n, *q: n == "tube_edge")
    lipscrews = take(base, lambda n, x, y, z: n in ("screw", "d_cross") and y < kc.PANEL and z < 12)
    panel = take(
        base,
        lambda n, x, y, z: (
            y < kc.PANEL + 6 and n in ("panel", "bezel", "ring", "ledpower", "t_a", "t_p", "t_b", "d_t_a", "d_t_p", "d_t_b")
        ),
    )
    for o in drop:
        geo.bpy.data.objects.remove(o)
    screws = take(hood, lambda n, x, y, z: n in ("screw", "flat", "d_cross"))
    side = {
        n: take(screws, lambda _, x, y, z, f=f: f(x))
        for n, f in (("left", lambda x: x < -100), ("right", lambda x: x > 100), ("top", lambda x: True))
    }
    for obs in side.values():
        obs += shanks(m, obs)
    mains = take(cords, lambda n, x, y, z: n in ("cplug", "cneck", "mains"))
    top = take(keys, lambda n, *q: n in ("plate", "d_frame", "d_badge"))

    # --- new parts --------------------------------------------------------------------
    chips = kb.chips(m, uv, rects)
    drives = [kd.drive(m, uv, rects, i) for i in (0, 1)]
    logic = [kd.logic(m, uv, rects, z, i == 0) for i, z in enumerate(kd.FLOORS)]
    new = {
        "board": kb.board(m, uv, rects) + chips.pop("ic_logic"), "ribbon": kb.ribbon(m, uv, rects), "lead": kl.power_plug(m, uv, rects), "cage": kd.cage(m),
        "crt": ku.tube(m, uv) + kl.yoke(m, uv, rects), "monitor": ku.monitor(m, uv, rects), "psu": ku.supply(m, uv, rects), "fan": ku.fan(m, uv, rects),
        "base": kb.bracket(m, uv, rects) + kl.switches(m, uv, rects) + rear_lip({**m, "case": case}), "panel": flanges(m) + kl.lamp_back(m, uv, rects), "lamp": kl.lamp_plug(m, uv, rects),
    }  # fmt: skip
    for obs in (*new.values(), *chips.values(), *drives, *logic):
        kp.tip(obs)
    inner = {"switch": kq.switches(m, uv, rects), "keys": kq.board(m, uv, rects)}
    for obs in inner.values():
        for o in kk.seat(obs):
            geo.move(o, (0, kp.TRAY, 0))

    grey(m, base + new["base"])

    # --- motions ----------------------------------------------------------------------
    def go(step, x, y, z, span=(0, 1)):
        return move(step, C(x, y, z), span)

    # the board turns its face to the visitor once it hangs free; the hinge is given where the board is by then
    px, py, pz = kp.spot(0, (lay.Y0 + lay.Y1) / 2, lay.TOP)
    qx, qy, qz = C(0, -13, 170)
    TURN = op.hinge(4, (px + qx, py + qy, pz + qz + 130), (1, 0, 0), 58, (0.8, 1))

    def chip(x, y, z, span=(0.45, 1)):
        return [move(10, C(0, 0, 26), (span[0], span[0] + 0.25)), move(10, C(x, y, z), (span[0] + 0.25, span[1]))]

    parts = [
        P("base", "Chassis with the rear panel", base + new["base"], [], None, (2048, 2048), note="Floor and rear panel are bent from one sheet of steel."),
        P("cable_keyboard", "Keyboard cord", cords, [move(1, (0, 8, 0), (0, 0.06)), go(1, 0, 0, 4, (0.06, 0.14)), go(1, 0, 38.5, 0, (0.14, 0.34)), move(1, (-250, 0, 3), (0.34, 0.7)), move(1, (0, 212, 0), (0.7, 1))], note="A coiled cord with telephone plugs at both ends."),
        P("cable_mains", "Mains cord", mains, [go(1, 0, 60, 0, (0, 0.4)), move(1, (110, 60, 11), (0.4, 1))], note="It pulls out of the socket at the rear, so the computer can be carried without it."),
        P("panel_hood", "Hood", hood, [go(3, 0, 0, 260, (0, 0.6)), move(3, (0, 190, 330), (0.6, 1))], None, (1024, 1024), note="Top and sides are one folded sheet of metal."),
        P("screws_left", "Hood screws, left", side["left"], [move(2, (-70, 0, 0))], note="Four round-headed screws along the left side."),
        P("screws_right", "Hood screws, right", side["right"], [move(2, (70, 0, 0))], note="Four round-headed screws along the right side."),
        P("screws_top", "Hood screws, top", side["top"], [go(2, 0, 0, 80, (0, 1)), go(3, 0, 0, 260, (0, 0.6)), move(3, (0, 190, 330), (0.6, 1))], note="Two flat-headed screws. With the four on each side they make ten."),
        P("mainboard", "Main board", new["board"] + ports, [go(4, 0, -13, 0, (0.4, 0.56)), go(4, 0, 0, 170, (0.56, 0.75)), move(4, (0, 0, 130), (0.75, 1)), TURN], None, (1024, 1024), note="It lies on top, under the hood, with its parts facing up."),
        P("cable_ribbon", "Drive cable", new["ribbon"], [go(4, 3.2, 0, 0, (0.08, 0.14)), go(4, 0, 28, 0, (0.14, 0.24)), go(4, 0, 0, 200, (0.24, 0.45)), move(4, (250, 24, 150), (0.45, 1))], note="One 34-way ribbon serves both drives."),
        P("connector_power", "Power plug of the main board", new["lead"], [go(4, 7, 0, 0, (0, 0.06)), go(4, -1, -20, -30, (0.08, 0.2))], "psu", note="Six wires bring 5 and 12 volts from the supply."),
        P("connector_lamp", "Plug of the power lamp", new["lamp"], [go(4, 3.2, 0, 0, (0, 0.06)), go(4, 0, 0, 22, (0.06, 0.16)), go(4, -20, -70, -20, (0.16, 0.36))], "panel_front", note="Brings power to the red lamp in the front panel."),
        P("drive_a", "Disk drive A", fronts[0] + drives[0], [go(5, 0, -230, 0, (0, 0.55)), move(5, (260, 0, 100), (0.55, 0.8)), move(5, (0, 60, 0), (0.8, 1))], None, (1024, 1024), note="Tandon TM100-1A: one head, 40 tracks, 5.25-inch disks."),
        P("drive_a_board", "Logic board of drive A", logic[0], [go(10, 0, 0, 70, (0, 0.4))], "drive_a", note="Runs the motors of the drive and amplifies the signal of the head."),
        P("drive_b", "Disk drive B", fronts[1] + drives[1] + logic[1], [go(5, 0, -230, 0, (0, 0.55)), move(5, (260, 0, -20), (0.55, 0.8)), move(5, (0, 60, 0), (0.8, 1))], None, (1024, 1024), note="The same as drive A, shown whole. Programs usually ran from A, with the user's own files in B."),
        P("cage", "Drive cage", new["cage"], [go(6, 0, 0, 215, (0, 0.5)), move(6, (560, 60, -120), (0.5, 1))], None, (512, 512), note="Both drives slide into this one bent sheet."),
        P("panel_front", "Front panel", panel + lipscrews + new["panel"], [go(7, 0, -8, 6, (0, 0.05)), go(7, 0, -290, 0, (0.05, 0.5)), move(7, (-500, 160, 130), (0.5, 1))], None, (1024, 1024), note="A black sheet that carries the picture tube, with openings for the two drives."),
        P("crt", "Picture tube", edge + new["crt"], [go(10, 0, 200, 0, (0, 0.4)), move(10, (0, 0, 240), (0.4, 0.8))], "panel_front", note="A 9-inch green tube; it hangs in the front panel by four ears."),
        P("screen", "Picture", c["screen"], parent="crt", note="80 characters on each of 24 lines, in green."),
        P("psu", "Power supply", new["psu"], [go(8, 0, -14, 0, (0.4, 0.5)), go(8, 0, 0, 190, (0.5, 0.8)), go(8, -20, -56, 40, (0.8, 1))], note="A bare board made by Astec, standing on edge at the rear. It gives 5 and 12 volts."),
        P("fan", "Fan", new["fan"], [go(8, 0, -14, 0, (0, 0.1)), go(8, 0, 0, 120, (0.1, 0.4)), go(8, 70, 0, 20, (0.4, 0.6))], note="Moves air through the case and past the drives."),
        P("board_monitor", "Monitor board", new["monitor"], [go(8, 0, -14, 0, (0, 0.05)), go(8, 14, 0, 0, (0.05, 0.1)), go(8, 0, -60, 0, (0.1, 0.18)), move(8, (0, 0, 80), (0.18, 0.32)), move(8, (0, -370, 0), (0.32, 0.6)), move(8, (-240, 0, 0), (0.6, 0.85)), move(8, (0, 0, -100), (0.85, 1))], note="It drives the tube; the small board on the neck and the high-voltage lead come off with it."),
        P("keyboard", "Keyboard tray", tray, [move(9, (0, -240, 0), (0, 0.3))], None, (1024, 512), note="It hooks onto the front of the computer and is the lid when the Kaypro is carried."),
        P("keyboard_board", "Keyboard board", inner["keys"], [move(9, (0, 30, 45), (0.6, 1))], "keyboard", note="Each key moves a foil pad over two copper plates; nothing touches."),
        P("keyboard_keys", "Keys in their steel plate", keys + inner["switch"], [move(9, (0, 70, 95), (0.5, 1))], "keyboard", (1024, 512), note="76 keys on one steel plate. The blue ones are the number pad."),
        P("panel_keyplate", "Keyboard top plate", top, [move(9, (0, 0, 60), (0.3, 0.5)), move(9, (0, 130, 90), (0.5, 0.9))], "keyboard", note="The metal frame round the keys. Two screws on each side hold it to the tray."),
        P("ram", "Memory chips", chips["ram"], chip(0, 0, 14), "mainboard", note="Eight chips hold 64 KB for programs, four more hold the picture."),
        P("ic_cpu", "Z80 processor", chips["ic_cpu"], chip(0, 0, 30), "mainboard", note="It runs at 2.5 MHz."),
        P("rom", "Two ROM chips", chips["rom"], chip(0, 0, 14), "mainboard", note="One starts the machine, the other holds the shapes of the letters."),
        P("ic_fdc", "FD1793 disk controller", chips["ic_fdc"], chip(0, 0, 14), "mainboard", note="Made by Western Digital. It turns the signal of the disk drives into bytes and back."),
        P("ic_io", "Z80 SIO and PIO chips", chips["ic_io"], chip(0, 0, 14), "mainboard", note="One serial and two parallel chips serve the keyboard, the ports and the drives."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "keyboard", "cables"],
        "at": (0, 0, 0),
        "cables": kl.cables(kp.spot, lambda *q: C(*q)),
    }
