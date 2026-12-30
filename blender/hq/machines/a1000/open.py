"""The Amiga 1000 comes apart: case, shield, disk drive, Kickstart RAM board, main board (inside.py) and power supply.

The boards are those of the first machines, REV A with the Kickstart memory on a board of its own; the first European
machines were built on them too. SCALED from photographs through solved cameras; what is ESTIMATED is said in place.
Sources: sources.md, "Inside".
"""

import math

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines.a1000 import inside as a1000_inside, model as a1000, units as a1000_units
from machines.a1000 import case
from machines.a1000 import layout as lay

AT = a1000.UNIT
ZB = lay.ZB


def open_art(a):
    from machines.a1000 import inart as a1000_inart

    return a1000_inart.artwork(a)


def materials(a):
    return a1000.materials(a) | {
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/a1000_board.png"),
        "solder": pl.material("solder", "#ffffff", 0.38, tex=f"{a}/a1000_solder.png"),
        "ramboard": pl.material("ramboard", "#ffffff", 0.4, tex=f"{a}/a1000_ramboard.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/a1000_inside.png"),
        "tin": pl.material("tin", "#bfc0bc", 0.36, 0.8),
        "zinc": pl.material("zinc", "#b4bbbf", 0.5, 0.45),
        "frame": pl.material("frame", "#1d1d20", 0.55),
        "greycap": pl.material("greycap", "#6f7a80", 0.45, 0.4),
        "relief": pl.material("relief", "#e2d9c2", 0.5),
    }


def middle(o):
    v = [c.co for c in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


STAND_INS = {
    "slot",
    "slotmouth",
    "strip",
    "bracket",
    "pivot",
    "blocklid",
    "edgeboard",
    "fingers",
    "dback",
    "dbody",
    "phonobody",
    "dinbody",
}
WELLS = {(-121, 47), (87, 47), (19, 174), (181, 277), (-120.4, 235)}


def sort_base(obs):
    """The closed model's low half, split by where its pieces belong once it is open."""
    sets = {n: [] for n in ("base", "rear", "psu", "conn", "front")}
    for o in obs:
        n, (x, y, z) = o.name.split(".")[0], middle(o)
        if n in STAND_INS:
            geo.bpy.data.objects.remove(o)
        elif (
            n in ("rearpanel", "bar")
            or n.startswith("d_")
            and y > 320
            or n.startswith("p_i")
            or "mark" in n
            or n.startswith("i")
            and y > 320
        ):
            sets["rear"].append(o)
        elif n in ("cradle", "rocker", "p_rocker") or n in ("flange", "well", "blade") and z < 36:
            sets["psu"].append(o)
        elif n in ("scr",) or n == "cross" and len(o.data.vertices) == 4:
            sets["front"].append(o)
        elif (
            y > 312 and 40 < z < 72 and n not in ("rim", "seam", "case", "base") or n == "pin" or n == "rim" and x > 200
        ):
            sets["conn"].append(o)
        else:
            sets["base"].append(o)
    return sets


def screw_set(uv, rects, spots, mat, length, head=True):
    """Screws from below: spots = (x, y, z of the seat); the front ones have their heads in the closed model."""
    k = bits.Kit(uv, rects)
    for x, y, z in spots:
        k.at(x, y, z)
        if head:
            k.tube([(1.7, -2.4), (2.4, -1.8), (2.4, 0)], "solder", "z", 12)
            for w, d in ((2.8, 0.6), (0.6, 2.8)):
                k.at(x, y, z - 2.4, 0, 0, 180).box(w, d, 0.05, "black")
            k.at(x, y, z)
        n = min(9, int(length / 1.4) - 1)
        z0 = length - 1.4 * n - 1.0
        prof = [(1.1, 0), (1.5, 0.2), (1.5, z0)]
        for i in range(n):
            prof += [(1.1, z0 + 0.4 + i * 1.4), (1.6, z0 + 1.0 + i * 1.4)]
        k.tube([*prof, (0.2, length)], "solder", "z", 8)
    return k.make("bits_thread", mat)


def pierce(ob, x, y, r, n=24):
    """A round hole through a flat printed label (one quad), where its print shows one; the print keeps its place."""
    me = ob.data
    uv = me.uv_layers["art"].data
    co = [me.vertices[i].co.copy() for i in me.polygons[0].vertices]
    st = [uv[i].uv.copy() for i in me.polygons[0].loop_indices]
    a, b = co[1] - co[0], co[3] - co[0]
    z = co[0].z

    def at(p):
        d = geo.Vector((p[0], p[1], z)) - co[0]
        return st[0] + (st[1] - st[0]) * (d.dot(a) / a.dot(a)) + (st[3] - st[0]) * (d.dot(b) / b.dot(b))

    xs, ys = sorted({round(c.x, 5) for c in co}), sorted({round(c.y, 5) for c in co})
    turn = sorted(
        [math.tau * i / n - math.pi for i in range(n)]
        + [math.atan2(v - y, u - x) for u in (xs[0], xs[-1]) for v in (ys[0], ys[-1])]
    )
    inner, outer = [(x + r * math.cos(t), y + r * math.sin(t)) for t in turn], []
    for t in turn:
        c, s = math.cos(t), math.sin(t)
        k = min(
            ((xs[-1] if c > 0 else xs[0]) - x) / c if abs(c) > 1e-9 else 1e9,
            ((ys[-1] if s > 0 else ys[0]) - y) / s if abs(s) > 1e-9 else 1e9,
        )
        outer.append((x + k * c, y + k * s))
    m, pts = len(turn), inner + outer
    faces = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]  # looks down
    new = geo.bpy.data.meshes.new(me.name)
    new.from_pydata([(p[0], p[1], z) for p in pts], [], faces)
    art = new.uv_layers.new(name="art").data
    for f in new.polygons:
        for li, vi in zip(f.loop_indices, f.vertices, strict=True):
            art[li].uv = at(pts[vi])
    for q in me.materials:
        new.materials.append(q)
    ob.data = new


def open_base(m, obs):
    """Cut the floor of the closed model open above the mains inlet and give the fan its room."""
    tray, block = (next(o for o in obs if o.name.split(".")[0] == n) for n in ("base", "block"))
    geo.cut(tray, [geo.box("c", (131.2, 39.6, 14), (-142.0, 265.6, 31), None, 0)], m["case"])
    rail = next(o for o in obs if o.name.split(".")[0] == "rail" and middle(o)[0] < 0)
    x0, x1, y0, _, z0, _ = lay.FAN
    geo.cut(rail, [geo.box("c", (x1 - x0 + 1.6, 44, 40), ((x0 + x1) / 2, y0 + 18.6, z0 - 0.6), None, 0)], m["case"])
    geo.cut(block, [geo.box("c", (x1 - x0 + 1.2, 44.5, 40), ((x0 + x1) / 2, y0 + 18.4, z0 - 0.6), None, 0)], m["case"])
    # the real openings are about a millimetre wider than the plugs all round; widened only behind the edge that shows
    pierce(next(o for o in obs if o.name.split(".")[0] == "p_unit"), -120.4, 235.0, 4.3)
    wide = [geo.prism("c", case.dee_y(20.6, 12.6, y, case.Z(52.5)), "x", 216, 223.3, None) for y in case.JOY]
    geo.cut(tray, wide, m["case"])


def take(obs, *names):
    out = [o for o in obs if o.name.split(".")[0] in names]
    for o in out:
        obs.remove(o)
    return out


def open_kit(a, arts):
    c = op.closed(a1000.build(a, arts), "system")
    for obs in c.values():
        for o in obs:
            geo.move(o, (-AT[0], -AT[1], -AT[2]))
    m, uv, rects = materials(a), arts["in_uv"], arts["in"]
    s = sort_base(c["system"])
    open_base(m, s["base"])
    b = m["bits"]
    flat = next(x for o in s["base"] for x in o.data.materials if x.name.startswith("plate"))
    chips, sock = a1000_inside.chips(uv, rects, b)
    a1000_inside.small(sock)
    backs, screws = bits.Kit(uv, rects), bits.Kit(uv, rects)
    a1000_inside.connector_backs(backs)
    a1000_inside.board_screws(screws)
    walls, canlid = a1000_inside.clock_can(uv, rects, m)
    eject = take(c["panel_bezel"], "eject")
    for o in c["panel_bezel"]:
        if o.name.split(".")[0] == "latch" and middle(o)[2] < 60:
            geo.move(o, (0, 0, 0.8))  # clear of the floor of the front cover
    parts = {
        "base": [*s["base"], *a1000_units.base_inside(m)],
        "panel_rear": [*s["rear"], *a1000_units.rear_inside(m)],
        "screws_case": [screw_set(uv, rects, [(x, y, 47.6) for x, y in lay.SCREWS if y > 100], b, 52)],
        "screws_front": [*s["front"], screw_set(uv, rects, [(x, y, 47.6) for x, y in lay.SCREWS if y < 100], b, 52), screw_set(uv, rects, [(-121, 28, 35.4), (87, 28, 35.4)], b, 10, False)],
        "panel_cover": [*c["panel_cover"], *a1000_units.cover_inside(m)],
        "panel_front": c["panel_front"], "panel_door": c["panel_door"], "panel_bezel": [*c["panel_bezel"], *a1000_units.bezel_inside(m)],
        "shield": a1000_units.shield(m, uv, rects),
        "floppy_drive": [*a1000_units.drive(m, uv, rects), *eject],
        "ram_board": a1000_inside.ram_board(uv, rects, m),
        "mainboard": [a1000_inside.board(m), sock.make("bits_small", b), *chips.pop("ic_logic"), *walls, *a1000_inside.combs(m)],
        "screws_board": [screws.make("bits_boardscrews", b)],
        "shield_clock": [canlid],
        "connectors": [*s["conn"], backs.make("bits_backs", b)],
        "psu": [*s["psu"], *a1000_units.supply(m, uv, rects)],
        "fan": a1000_units.fan(m, uv, rects),
        **chips, **a1000_units.plugs(uv, rects, b),
    }  # fmt: skip
    for obs in parts.values():
        for o in obs:  # a part's node takes its id: no object may hold that name already
            if not o.name.startswith("bits"):
                o.name = "x_" + o.name
        swatch(obs, arts["swatch"], flat)
    return {
        "parts": [part(i, obs) for i, obs in parts.items()],
        "steps": lay.STEPS,
        "replaces": ["system"],
        "cables": cables(),
        "at": AT,
        "motions": [op.move(1, (0, 0, RISE), (0, 0.3)), op.move(2, (0, 0, -RISE), (0.7, 1))],
    }


RISE = 90.0

NAMES = {
    "base": ("Bottom case", "The computer stands on two rails, so the keyboard slides in under it."),
    "panel_rear": ("Rear panel", "The back of the case, with openings for the sockets."), "screws_case": ("Rear case screws", "They hold the upper case at the back."), "screws_front": ("Front case screws", "The two long ones reach up through posts into the upper case; the short ones hold the front moulding."),
    "panel_cover": ("Upper case", "Its inside carries the moulded signatures of the people who made the Amiga, and a dog's paw print."),
    "panel_front": ("Front cover", "Behind it a 256 KB memory cartridge plugs straight onto the edge of the main board."), "panel_door": ("Expansion door", "Covers the expansion connector on the side of the case."), "panel_bezel": ("Front moulding", "The plastic front of the case, round the disk drive."),
    "shield": ("Metal shield", "Keeps the radio noise of the electronics inside."), "floppy_drive": ("3.5 inch disk drive", "Stores 880 KB on one disk; even Kickstart, the core of the system, is read from disk."),
    "ram_board": ("Kickstart memory board", "Lies upside down on the main board; its 256 KB hold Kickstart after it is read from disk."),
    "mainboard": ("Main board", "Revision A of 1985, the board of the first Amigas."), "screws_board": ("Main board screws", "They hold the main board to the bottom of the case."), "shield_clock": ("Clock shield", "Under this pierced lid one 28 MHz oscillator sets the pace for the whole computer."),
    "connectors": ("Rear and side connectors", "Sockets for the monitor, printer, modem, a second disk drive, sound, mouse and joystick."), "psu": ("Power supply", "It fills the whole left side of the case; the mains switch sits on it."), "fan": ("Fan", "Stands between the power supply and the grille, and keeps the air moving."),
    "ic_cpu": ("68000 processor", "The same processor family as in the first Macintosh."), "ic_agnus": ("Agnus", "Shares out the memory and holds the blitter, which moves blocks of picture without the processor."),
    "ic_denise": ("Denise", "Makes the picture, sprites and up to 4096 colours."), "ic_paula": ("Paula", "Plays four channels of sampled sound and reads the disk."),
    "ic_cia": ("Two 8520 interface chips", "Timers and the ports for keyboard, printer and drive control."), "ic_rom": ("Start-up ROMs", "They only show the picture that asks for the Kickstart disk and load it."),
    "ram": ("Memory chips", "Eight chips make the 256 KB of memory on the main board."),
    "cable_drive": ("Disk drive plugs", "One plug carries the data of the disk drive, the other its power."), "cable_power": ("Power plug", "Brings the voltages of the power supply to the main board."),
}  # fmt: skip
AO = {"base": (1024, 1024), "panel_cover": (768, 768), "panel_rear": (512, 512), "panel_bezel": (1024, 512), "panel_front": (256, 256), "shield": (512, 512), "floppy_drive": (512, 512), "psu": (512, 512), "fan": (256, 256), "mainboard": (1024, 1024), "ram_board": (512, 512)}  # fmt: skip
ON_BOARD = ("ic_cpu", "ic_agnus", "ic_denise", "ic_paula", "ic_cia", "ic_rom", "ram", "connectors", "shield_clock")
MATES = {"mainboard": ("ram", "connectors")}  # the others leave the board: their shade must not stay behind
PARENT = {"cable_drive": "floppy_drive", "cable_power": "psu", "fan": "psu", **dict.fromkeys(ON_BOARD, "mainboard")}
TILT = ((223.1, 160, 54.8), (0, 1, 0))  # the joystick ports stand in the right wall: left edge up first
MOVES = {
    # the heads come down out of the lifted machine, travel to the front under it and stand in one row when it is lowered
    "screws_case": [op.move(1, (0, 0, -104), (0.3, 0.6)), op.move(1, (20, -430, 0), (0.6, 1)), op.move(1, (0, 0, -31), (0.85, 1)), op.move(2, (0, 0, RISE), (0.7, 1))],
    "screws_front": [op.move(1, (0, 0, -104), (0.3, 0.55)), op.move(1, (0, -190, 0), (0.55, 0.85)), op.move(1, (0, 0, -20.4), (0.8, 1)), op.move(2, (0, 0, RISE), (0.7, 1))],
    "panel_front": [op.move(2, (0, -150, 0), (0, 0.6)), op.move(2, (0, 0, -30), (0.5, 1))],
    "panel_door": [op.move(2, (60, 0, 0), (0, 0.4)), op.move(2, (0, -330, -37), (0.35, 1))],
    "panel_cover": [op.move(3, (0, 0, 260), (0, 0.5)), op.move(3, (0, 230, 0), (0.4, 0.75)), op.hinge(3, (0, 330, 90), (1, 0, 0), -78, (0.6, 1)), op.move(3, (0, 0, -240), (0.7, 1))],
    "panel_bezel": [op.move(4, (0, -100, 0), (0, 0.7))],
    "shield": [op.move(5, (0, 0, 190), (0, 0.5)), op.move(5, (-440, 130, 0), (0.45, 1))],
    "cable_drive": [op.move(6, (0, 0, 34), (0, 0.3)), op.move(6, (30, -70, 0), (0.35, 0.7))],
    "floppy_drive": [op.move(6, (0, 0, 90), (0.25, 0.6)), op.move(6, (190, 0, 0), (0.55, 0.9)), op.move(6, (0, 0, -153), (0.7, 1))],
    "cable_power": [op.move(7, (0, 0, 50), (0, 0.25)), op.move(7, (-172, -135, -3), (0.2, 0.5))],
    "ram_board": [op.move(7, (0, 0, 190), (0.45, 0.8)), op.move(7, (335, 0, 0), (0.7, 1))],
    "panel_rear": [op.move(8, (0, 62, 0), (0, 0.3)), op.move(8, (0, 58, 95), (0.5, 1))],
    "screws_board": [op.move(8, (0, 0, 72), (0, 0.3)), op.move(8, (0, -372, 0), (0.25, 0.65)), op.move(8, (0, 0, -108), (0.6, 0.9))],
    # ports out of the wall a little, left edge up over the drive posts while it slides on, then straight up
    "mainboard": [op.move(8, (-0.4, 0, 0), (0.2, 0.27)), op.hinge(8, *TILT, 11.9, (0.27, 0.5)), op.move(8, (-0.3, 0, 0), (0.27, 0.39)), op.move(8, (-2.2, 0, 0), (0.37, 0.5)), op.move(8, (0, 0, 170), (0.5, 1)), op.move(8, (2.9, 0, 0), (0.8, 1)), op.hinge(8, *TILT, -11.9, (0.8, 1))],
    "psu": [op.move(9, (0, -2, 0), (0, 0.12)), op.move(9, (0, 0, 92), (0.12, 0.5)), op.move(9, (-165, 0, 0), (0.45, 0.8)), op.move(9, (0, 0, -96.5), (0.78, 0.95))],
    "fan": [op.move(9, (0, 34, 0), (0.9, 1))],
    "shield_clock": [op.move(10, (0, 0, 40), (0, 0.5))],
    **{i: [op.move(10, (0, 0, 46), (0.08 + j * 0.08, 0.58 + j * 0.08))] for j, i in enumerate(("ic_denise", "ic_agnus", "ic_paula", "ic_rom", "ic_cia", "ic_cpu"))},
}  # fmt: skip


def part(i, obs):
    name, note = NAMES[i]
    return op.Part(i, name, obs, MOVES.get(i, []), PARENT.get(i), AO.get(i), MATES.get(i, ()), (), note)


def cables():
    """Loose leads: ribbon and power of the drive, the lead of the power supply. The reach keeps them low, under the shield."""
    fx, fy = lay.mm(*lay.FLOPPY)
    px, py = lay.mm(*lay.FDPOWER)
    qx, qy = lay.mm(733, 523)
    x0, x1, _, y1, z0, _ = lay.FD
    cx = (x0 + x1) / 2
    gx, gy, gz = lay.GROMMET
    return [
        {"wires": ["#b2b2b0"] * 33 + ["#a83a3a"], "r": 0.62, "a": op.end("cable_drive", (fx, fy - 3.2, ZB + 12.6), (0, -0.95, 0.25), (1.27, 0, 0)), "b": op.end("floppy_drive", (cx - 8, y1 + 6, z0 + 15), (0, 1, 0), (1.27, 0, 0))},
        {"wires": ["#b82632", "#1c1c1e", "#1c1c1e", "#de7a2c"], "r": 0.75, "a": op.end("cable_drive", (px, py, ZB + 14), (0.75, 0, 0.6), (0, 2.5, 0)), "b": op.end("floppy_drive", (cx - 38, y1 + 4, z0 + 14), (0, 1, 0), (2.5, 0, 0)), "reach": [34, 10]},
        {"wires": ["#b82632", "#b82632", "#de7a2c", "#1c1c1e", "#1c1c1e", "#5f6266", "#683e8e"], "r": 0.95, "a": op.end("cable_power", (qx - 0.4, qy, ZB + 18.6), (-0.86, 0.49, 0.13), (0, 3.6, 0)), "b": op.end("psu", (gx + 6, gy, gz + 0.4), (0.99, 0.14, 0.04), (0, 1.0, 0)), "reach": [40, 77]},
    ]  # fmt: skip


__all__ = ["open_art", "open_kit"]
