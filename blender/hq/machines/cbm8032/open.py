"""The CBM 8032 taken apart: parts, steps and motions for openable.py. What was seen where: sources.md, "Inside".

Order of work: the cover turns up on its hinge and stands on the rod, as in every photograph of an open machine; then leads,
keyboard, monitor, power supply, main board. Things that hang on the cover are its children: a player turns a part about its
resting point and adds the moves in the frame of its parent, so `up` turns a movement in the room into that frame."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines.cbm8032 import case
from machines.cbm8032 import inart as cbm8032_inart, inboard as cbm8032_inboard, inmon as cbm8032_inmon
from machines.cbm8032 import keys as kb
from machines.cbm8032 import layout as lay

try:
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = Matrix = Vector = None

at, unit = cbm8032_inboard.at, cbm8032_inboard.unit
STEPS = ["Swing the cover up and stand it on its rod", "Unplug the leads", "Take the keyboard out of the cover", "Undo four nuts and lift the monitor off the cover",
         "Pull the rear shell off the monitor", "Draw out the picture tube, unplug the lead and take out the monitor board", "Lift out the capacitor and the transformer",
         "Slide the main board forward and lift it out", "Take off the heat sink and pull the processor"]  # fmt: skip
TILT = 46
X = (1, 0, 0)


def open_art(a):
    return cbm8032_inart.artwork(a)


def up(x, y, z):
    """A movement in the room, for something that hangs on the open cover."""
    c, s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    return (x, y * c - z * s, y * s + z * c)


def slope(p, out=False):
    """Point (or direction) of the flat keyboard frame on the desk."""
    v = Matrix.Rotation(case.SLOPE, 3, "X") @ Vector(p)
    return tuple(v) if out else at(v.x, v.y + case.K[0], v.z + case.K[1])


def materials(m, a):
    m["board"] = pl.material("board", "#ffffff", 0.5, tex=f"{a}/cbm_board.png")
    m["solder"] = pl.material("solder", "#ffffff", 0.5, tex=f"{a}/cbm_solder.png")
    m["bits"] = pl.material("bits", "#ffffff", 0.45, tex=f"{a}/cbm_inside.png")
    for n in ("board", "solder"):  # seen flat through the rear slots: no white glare
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.15
    m["clear"] = pl.material("clear", "#cfd8d6", 0.06)
    m["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.28
    m["clear"].blend_method = "BLEND"
    return m


# --- power supply --------------------------------------------------------------------


def transformer(m, uv, rects):
    """Core on four spacers, arched coil with its label, solder tags along the front and the rear."""
    cx, cy, w, d, low, top = lay.TRANS
    h = top - low
    k = bits.Kit(uv, rects)
    k.at(cx, cy, 0).box(w - 0.6, d - 0.6, h - 1.6, "core", z=low, floor=True)
    u0, v0, u1, v1 = rects["lamina"][0]
    for s in (-1, 1):  # edges of the laminations on all four sides
        for (ax, ay), (bx, by) in (
            [(-s * w / 2, s * d / 2), (s * w / 2, s * d / 2)],
            [(s * w / 2, s * d / 2), (s * w / 2, -s * d / 2)],
        ):
            k.quad([(bx, by, low), (ax, ay, low), (ax, ay, top - 1.6), (bx, by, top - 1.6)], (u0, v0, u1, v1))
    k.box(w, d, 1.6, "steel2", z=top - 1.6, floor=True)
    for sign, z0 in ((1, top), (-1, low)):  # the coil comes out above and below the core
        n, half = 16, 29.0
        arc = [(37 * math.cos(math.pi * i / n), 19 * math.sin(math.pi * i / n) ** 0.62) for i in range(n + 1)]
        row = [k._add([(a, y, z0 + sign * b) for a, b in arc]) for y in (-half, half)]
        r0, q0, r1, q1 = rects["translabel"][0]
        for i in range(n):
            f = [row[0] + i, row[0] + i + 1, row[1] + i + 1, row[1] + i]
            k.poly(f[::-1] if sign > 0 else f, "wrap")
        for y, a, b in ((-half, row[0], 1), (half, row[1], -1)):
            f = [a + i for i in range(n + 1)]
            k.poly(f if b * sign > 0 else f[::-1], "paper")
            k.box(66, 2.4, 9 if sign > 0 else 7, "paper", 0, y - b * 1.2, z0 if sign > 0 else z0 - 7, floor=True)
        if sign > 0:  # label over the arch, read from the rear
            for i in range(4, 12):
                p, q = arc[i], arc[i + 1]
                a, b = ((j - 4) / 8 for j in (i, i + 1))
                e = k._add(
                    [
                        (p[0], 18, z0 + p[1] + 0.12),
                        (p[0], -18, z0 + p[1] + 0.12),
                        (q[0], -18, z0 + q[1] + 0.12),
                        (q[0], 18, z0 + q[1] + 0.12),
                    ]
                )
                ua, ub = r0 + (r1 - r0) * a, r0 + (r1 - r0) * b
                k.poly([e + 3, e + 2, e + 1, e], [(ub, q0), (ub, q1), (ua, q1), (ua, q0)])
    for s in (-1, 1):
        k.box(64, 6, 2, "bobbin", 0, s * 33, top + 1, floor=True)
        for x in (-24, -8, 8, 24):
            k.at(cx + x, cy + s * 33, top + 3).box(3.4, 1, 6, "pin", floor=True)
            k.tube([(2.2, 1.5), (2.4, 3), (1.2, 5)], "solder", "z", 8)
            k.at(cx, cy, 0)
    for x, y in lay.BOLTS:
        k.at(x, y, lay.ZB - 9).tube([(3.6, 0), (3.6, low - lay.ZB + 9)], "brass", "z", 10)
        k.at(x, y, top).tube([(5.6, 0), (5.6, 0.9)], "plate", "z", 16)
        k.screw(3.8, 0.9, 2.4)
    return k.make("bits_transformer", m["bits"])


def capacitor(m, uv, rects):
    """Lies front to rear on the floor of the pan, held by two ties; its two screw terminals face the rear."""
    x, y0, y1, z, r = lay.CAPACITOR
    ln = y1 - y0
    k = bits.Kit(uv, rects)
    k.at(x, y0, z, 90)
    k.tube([(r * 0.8, 1.2), (r * 0.82, 0), (r * 0.95, 0), (r, 1.4)], "caplid", "x", 36)
    k.tube([(r, 1.4), (r, ln - 8)], "caplid", "x", 36, "mepco")
    k.tube(
        [(r, ln - 8), (r * 0.96, ln - 6.5), (r * 0.96, ln - 5), (r, ln - 3.6), (r, ln - 1), (r * 0.94, ln)],
        "caplid",
        "x",
        36,
    )
    k.at(x, y1, z).tube([(r * 0.9, -0.4), (r * 0.9, 0.3)], "sleeve", "y", 30)
    for s in (-1, 1):
        k.at(x + s * 7.5, y1, z).tube([(4, 0), (4, 2.4), (2.4, 2.4), (2.4, 6.4)], "pin", "y", 12)
        k.wire([(0, 5, 0), (0, 6, 5), (s * 1.5, 7, 12)], 1.7, "yellow" if s < 0 else "blue", 8)
    for y in (y0 + 32, y1 - 12):
        k.at(x, y, z).tube([(r + 0.1, -2.4), (r + 1.2, -2.4), (r + 1.2, 2.4), (r + 0.1, 2.4)], "nylon", "y", 36)
        k.at(x - 6, y, z + r - 1).box(7, 6, 5.5, "nylon", taper=0.4)
        for s in (-1, 1):
            k.at(x + s * 9, y, 1.3).box(4, 6, z - r + 5, "nylon", taper=0.3, floor=True)
    return k.make("bits_capacitor", m["bits"])


def power_plate(m, uv):
    """Black plate under the transformer, folded up to a box over inlet, fuse and switch, as in drawing 8032051."""
    x0, x1, y0, y1, y2, h = lay.PLATE
    k = bits.Kit(uv)
    cx, w = (x0 + x1) / 2, x1 - x0
    k.at(cx, 0, 0).box(w, y1 - y0, 1.6, "sheet2", 0, (y0 + y1) / 2, 1.4, floor=True)
    k.box(w, 1.6, h - 1.4, "sheet2", 0, y1, 1.4, floor=True)
    k.box(w, y2 - y1, 1.6, "sheet2", 0, (y1 + y2) / 2, h - 1.6, floor=True)
    for x, y in ((-183, 338), (-97, 338)):
        k.at(x, y, 3).screw(4.2, 0, 2.2)
    for x, y, z, r, d in ((-153, 0, 24.0, 6.4, 30), (-115, 0, 28.5, 9, 22)):  # backs of the fuse holder and the inlet
        k.at(x, y, z).tube([(r, y2 - d), (r, y2 - 1.6)], "black", "y", 18)
    k.at(-175.3, y2 - 13, 31.5).box(13, 23, 26, "black", z=-13, floor=True)
    return k.make("bits_plate", m["bits"])


# --- on the cover --------------------------------------------------------------------


def keyboard(m, uv, obs):
    """The closed model's keys on their bare metal sheet; at its rear the reddish edge of the board with a white plug."""
    k = bits.Kit(uv)
    y = -(kb.V0 - 8) + 3
    k.at(16.5, y, -11.4).box(74, 9, 1.6, "phenred", floor=True)
    for i in range(20):
        k.box(0.64, 3.4, 0.64, "pin", (i - 9.5) * 3.2, 0, -9.9, floor=True)
        k.box(1.3, 0.1, 4, "tan", (i - 9.5) * 3.2, 4.55, -6.6)
    return [*obs, case.desk(case.deck(k.make("bits_keyboard", m["bits"])))]


def cover_fittings(m, uv):
    """Inside of the cover: nuts of the hinge screws, a low ridge beside the opening."""
    k = bits.Kit(uv)
    for x in case.SCREWS:
        k.at(x, case.CF[0] - case.WALL - 0.4, 107.6).tube([(5.4, -0.8), (5.4, 0.4)], "plate", "y", 14)
        k.tube([(1.9, -8), (1.9, -0.8)], "pin", "y", 8)
        k.tube([(4.0, -4), (4.0, -0.8)], "pin", "y", 6)
    ribs = [
        geo.box("ridge", (84, 3, 5), (s * 147, 345, cbm8032_inmon.under(345) - 4.6), m["inner"], 0.6, 1)
        for s in (-1, 1)
    ]
    return [*ribs, k.make("bits_nuts", m["bits"])]


# --- all together ----------------------------------------------------------------------


def named(obs, *n):
    return [o for o in obs if o.name.startswith(n)]


def corners(obs):
    p = [ob.matrix_world @ Vector(q) for ob in obs for q in ob.bound_box]
    return [Vector([f(v[i] for v in p) for i in range(3)]) for f in (min, max)]


def middle(obs):
    a, b = corners(obs)
    return (a + b) / 2


def floor_of_shell(shell):
    """The strip of the shell in front of the pedestal stays with the front frame, or it could not pass the monitor's plate."""
    keep, strip = [], []
    for o in shell:
        if o.name.startswith("dish"):  # its closed ends would meet the shaft of the brightness control
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES_ONLY")
            bm.to_mesh(o.data)
            bm.free()
        if o.name.startswith(("shell", "seam")):
            o, low = geo.part(o, geo.box("c", (300, 28, 40), at(0, 242, 137), None, 0))
            strip.append(low)
        keep.append(o)
    return keep, strip


def round_glass(obs, r=20.0):
    """The glass of the closed model runs square into the bezel, which hides its corners: round them as the band is."""
    from machines.cbm8032.monitor import frame, FRONT, TUBE

    _, _, apex, rad = TUBE
    o, x, y, z = (
        Vector(at(*(frame(FRONT) @ Vector(q))))
        for q in ((0, 0, TUBE[1]), (1, 0, TUBE[1]), (0, 1, TUBE[1]), (0, 0, TUBE[1] + 1))
    )
    x, y, z = x - o, y - o, z - o
    for ob in obs:
        inv = ob.matrix_world.inverted()
        for v in ob.data.vertices:
            p = ob.matrix_world @ v.co - o
            a, b = p.dot(x) / x.length_squared, p.dot(z) / z.length_squared
            u, w = abs(a) - (137 - r), abs(b) - (113 - r)
            if u > 0 and w > 0 and math.hypot(u, w) > r:
                k = r / math.hypot(u, w)
                a, b = math.copysign(137 - r + u * k, a), math.copysign(113 - r + w * k, b)
                v.co = inv @ (o + x * a + z * b + y * geo.tube_y(a, b, 0, apex, rad))
        ob.data.update()


def dim_neck(lid, m):
    """The walls of the shaft up to the monitor are bare inside, not painted cream."""
    for o in named(lid, "pedestal", "cover"):
        o.data.materials.append(m["inner"])
        for f in o.data.polygons:
            c = o.matrix_world @ f.center
            if abs(f.normal.z) < 0.5 and abs(c.x) < 98.5 and abs(c.y - case.HOLE[2] - case.Y0) < 53.5 and c.z > 120:
                f.material_index = len(o.data.materials) - 1


def off_cover(obs):
    """Out of its wells, past the rod, forward while the underside turns to the viewer, then to the right."""
    out = Vector(slope((0, 0, -1), True))
    return [op.move(3, out * 12, (0, 0.05)), op.move(3, (3, 0, 0), (0.05, 0.08)), op.move(3, out * 28, (0.08, 0.2)), op.move(3, (6, 0, 0), (0.18, 0.26)), op.move(3, out * 50, (0.24, 0.42)), op.move(3, up(0, -160, -30), (0.38, 0.68)),
            op.move(3, up(425, 40, -30), (0.66, 1)), op.hinge(3, middle(obs), X, -57, (0.4, 0.68))]  # fmt: skip


def open_kit(a, arts):
    from machines.cbm8032 import model as cbm

    held = {}
    plain = cbm.materials
    cbm.materials = lambda q: held.setdefault("m", plain(q))  # build() makes the materials: keep hold of them
    try:
        kit = cbm.build(a, arts)
    finally:
        cbm.materials = plain
    c = op.closed(kit, "system", "deck", "monitor", "cables")
    m, uv, rects = materials(held["m"], a), arts["in_uv"], arts["in"]
    import bpy

    cord = [o for o in c["cables"] if corners([o])[1].x < -50]  # the other cables belong to the disk drive
    for o in set(c["cables"]) - set(cord):
        bpy.data.objects.remove(o)
    dim_neck(c["panel_cover"], m)
    mon = cbm8032_inmon
    b = cbm8032_inboard.build(m, uv, rects)
    keys = keyboard(m, uv, c["panel_deck"])
    round_glass(named(c["panel_monitor"], "tube_edge"))
    shell, strip = floor_of_shell(c["panel_shell"])
    shaft = named(shell, "shaft")
    shell = [o for o in shell if o not in shaft]
    front = [o for o in c["panel_monitor"] if not o.name.startswith("tube_edge")]
    front += [*strip, *case.desk(mon.plate(m, uv))]
    tube = [*named(c["panel_monitor"], "tube_edge"), *case.desk(mon.tube(m, uv, rects))]
    trans, cap, plate, nuts, plug = case.desk(
        [
            transformer(m, uv, rects),
            capacitor(m, uv, rects),
            power_plate(m, uv),
            mon.nuts(m, uv),
            mon.supply_plug(m, uv),
        ]
    )
    inside = case.desk([geo.decal("p", h, 45, (-45.4, y0 + h / 2, 1.3), (0, 1, 0), (-1, 0, 0), m["plate"], arts[n][0])
                        for n, y0, h in (("perf1", 139.2, 121), ("perf2", 290, 144))])  # fmt: skip
    P, move, turn = op.Part, op.move, op.hinge
    lid = turn(1, cbm.HINGE, X, -TILT, (0, 0.6))
    lift = Vector((0, 0, 90))
    away = [
        move(4, lift, (0.12, 0.4)),
        move(4, Vector(up(0, 180, 230)) - lift, (0.35, 1)),  # behind the cover, so that the leads run straight through its opening
        turn(4, cbm.HINGE, X, TILT, (0.42, 1)),
    ]
    parts = [
        P("base", "Base pan", [*c["system"], *inside, *b["supports"], plate], ao=(1024, 1024), note="Air comes in through the small holes under the main board."),
        P("cable_mains", "Mains lead", cord, parent="base", note="It plugs in at the back, beside the fuse and the power switch."),
        P("prop", "Rod that holds the cover up", c["panel_prop"], [turn(1, at(-196, 60, 40), X, 75, (0.62, 1))], "base", note="It lies in the base when the machine is closed."),
        P("panel_cover", "Cover", [*c["panel_cover"], *case.desk(cover_fittings(m, uv))], [lid], ao=(1024, 1024), note="It turns up on a long hinge at the back, with keyboard and monitor still on it."),
        P("keyboard", "Keyboard", keys, off_cover(keys), "panel_cover", (1024, 1024), planar=("key",), note="73 keys on one metal sheet. Twenty wires run to the main board."),
        P("nuts_monitor", "Nuts of the monitor", [nuts], [move(4, (0, 0, -34), (0, 0.12))], "panel_cover", note="They hold the monitor on the lid of the computer."),
        P("panel_monitor", "Front of the monitor", front, away, "panel_cover", (1024, 1024), note="The frame round the picture tube."),
        P("panel_shell", "Rear shell of the monitor", shell,
          [move(5, (0, 278, 0), (0, 0.4)), move(5, (-440, 0, 0), (0.4, 0.75)), move(5, (0, -330, 0), (0.75, 1))], "panel_monitor", (1024, 1024),
          note="The hump at the back covers the neck of the picture tube."),
        P("crt", "Picture tube with its deflection coils", tube,
          [move(6, (0, 60, 40), (0, 0.1)), move(6, (0, 240, 60), (0.08, 0.22)), move(6, (400, 0, -40), (0.78, 0.92)), move(6, (0, -348, 0), (0.88, 1)), turn(6, middle(tube), (0, 0, 1), 50, (0.82, 1))],
          "panel_monitor", (1024, 1024), note="A 12-inch tube with a green phosphor."),
        P("screen", "Picture", c["screen"], parent="crt", note="What the machine shows: 80 characters on a line."),
        P("monitor_board", "Monitor board", [*case.desk([mon.board(m, uv, rects)]), *shaft],
          [move(6, (0, 0, 5), (0.56, 0.59)), move(6, (0, 230, 0), (0.58, 0.7)), move(6, (380, 0, -90), (0.69, 0.82)), move(6, (0, -260, 0), (0.8, 0.93))], "panel_monitor", (512, 512),
          note="It makes the scanning currents and the high voltage for the tube."),
        P("plug_monitor", "Plug of the monitor lead", [plug], plug_way(),
          "panel_monitor", note="It brings the picture signals and the supply up from the base."),
        P("transformer", "Mains transformer", [trans], [move(7, (0, -20, 44), (0.25, 0.42)), move(7, (0, -420, 0), (0.42, 0.68)), move(7, (-255, 0, 0), (0.68, 0.88)), move(7, (0, 0, -50), (0.88, 1))],
          ao=(512, 512), note="It stands on four spacers over a black plate."),
        P("capacitor", "Smoothing capacitor", [cap], [move(7, (0, 0, 50), (0, 0.15)), move(7, (0, -385, 0), (0.12, 0.45)), move(7, (-235, 0, 0), (0.45, 0.7)), move(7, (0, -40, -55), (0.7, 0.85))],
          ao=(512, 512), note="23 000 microfarads: it evens out the supply before the regulators."),
        P("mainboard", "Main board", b["mainboard"], [move(8, (0, -45, 0), (0, 0.2)), move(8, (0, 0, 55), (0.18, 0.42)), move(8, (0, -355, 0), (0.4, 0.9)), move(8, (0, 0, -20), (0.9, 1))],
          ao=(1024, 1024), note="Marked UNIVERSAL DYNAMIC PET: the same board also served in 40-column machines."),
        P("regulators", "Heat sink with two voltage regulators", b["regulators"], [move(9, (0, 0, 60), (0, 0.4)), move(9, (-160, -40, -40), (0.4, 1))], "mainboard", (512, 512),
          note="The two metal cans screwed to it are the regulators."),
        P("ic_cpu", "Processor MOS 6502", b["ic_cpu"], [move(9, (0, 0, 60), (0.3, 1))], "mainboard", note="It runs at 1 MHz and is the only big chip in a socket."),
        *(P(i, n, b[i], parent="mainboard", note=t) for i, n, t in (
            ("ic_io", "Interface chips 6520 and 6522", "They serve the keyboard, the cassette recorder and the ports at the back."),
            ("ic_video", "Video controller, video memory and character ROM", "The 6545 chip makes the picture of 80 columns by 25 lines."),
            ("ic_rom", "ROM chips", "BASIC and the operating system, in five chips."),
            ("ic_ram", "RAM chips", "Sixteen 4116 chips make 32 KB."))),
        P("sounder", "Sounder", b["sounder"], parent="mainboard", note="A thin disc that beeps and chirps when the machine starts."),
        P("plug_keyboard", "Plug of the keyboard lead", b["plug_keyboard"], [move(2, (0, 0, 70)), move(3, (300, -170, 80), (0.4, 1))], note="Joins the keyboard to the main board."),
        P("plug_video", "Plug of the video lead", b["plug_video"], [move(2, (0, 0, 70)), move(7, (0, -150, 0), (0.5, 0.7)), move(7, (-235, 0, -60), (0.7, 1))], note="Carries the picture from the main board to the monitor."),
        P("plug_power", "Plug of the power lead", b["plug_power"], [move(2, (0, 0, 60)), move(7, (0, -250, 0), (0.45, 0.7)), move(7, (-250, 0, -40), (0.7, 1))], note="Brings the voltage of the transformer to the main board."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "deck", "monitor"],
        "at": (0, 0, 0),
        "cables": cables(),
    }


def plug_way():
    """The plug comes off the monitor board, tips up behind the front edge of the board and goes down through the plate of the
    monitor and the opening of the cover; then it leaves the base with the transformer, to which two of its wires are soldered."""
    at_lead = at(*cbm8032_inmon.LEAD)
    way = [  # end of the step's part, place and turn of the lead's end from rest
        (0.28, (0, 0, 22), 0),
        (0.38, (-23.4, -14.5, -45), 34.9),
        (0.45, (-8.5, 29, -69.5), 71.5),
        (0.52, (-24.3, 53, -109), 97.8),
        (0.62, (-13.8, -55.8, -174), 22.9),
        (0.73, (-30, -149.4, -285), 47.2),
        (0.78, (-23.5, -146.7, -295.6), 24.5),
    ]
    out, t0, p0, a0 = [], 0.24, Vector((0, 0, 0)), 0
    for t, p, a in way:
        out.append(op.move(6, Vector(p) - p0, (t0, t)))
        if a != a0:
            out.append(op.hinge(6, at_lead, X, a - a0, (t0, t)))
        t0, p0, a0 = t, Vector(p), a
    return [
        *out,
        op.move(7, (0, -20, 44), (0.25, 0.42)),
        op.move(7, (0, -341, 0), (0.42, 0.68)),
        op.move(7, (-349.5, 0, -80), (0.7, 0.95)),
        op.hinge(7, at_lead, X, -a0, (0.55, 0.9)),
    ]


def cables():
    e, mon = op.end, cbm8032_inmon
    kx, ky, _ = lay.KEYS
    vx, vy, _ = lay.VIDEO
    px, py, _ = lay.POWER
    top = lay.ZT + 15
    cx, cy, _, _, _, th = lay.TRANS
    x, _, y1, z, _ = lay.CAPACITOR
    tags = cy - 33
    n = -(kb.V0 - 8) + 7.6

    def tube(q, d):  # point of the tube, d behind the front plane
        from machines.cbm8032.monitor import frame, FRONT

        return at(*(frame(FRONT) @ Vector((q[0], d, mon.S0 + q[1]))))

    return [
        {"wires": list(cbm8032_inboard.KEY_WIRES), "r": 0.62, "a": e("keyboard", slope((16.5, n, -17)), slope((0, 0.9, -0.44), True), (3.1, 0, 0)),
         "b": e("plug_keyboard", at(kx, ky, top), unit(0, 0.3, 0.95), (2.54, 0, 0))},
        {"wires": ["#e8c83a", "#4f8a4a", "#e07a30", "#e8e4d6"], "r": 0.75, "a": e("plug_video", at(vx, vy, top), unit(0.04, 1, 0.03), (2.54, 0, 0)),
         "b": e("plug_monitor", at(*mon.LEAD), unit(-0.03, 0.68, -0.73), (1.5, 0, 0)), "reach": [66, 66]},
        {"wires": ["#7a4a2c", "#262628"], "r": 0.8, "a": e("transformer", at(cx + 16, cy + 33, th + 8), unit(0.44, -0.67, 0.59), (16, 0, 0)),
         "b": e("plug_monitor", at(*mon.LEAD), unit(-0.49, -0.36, -0.8), (0, 1.6, 0)), "reach": [148, 31]},
        {"wires": ["#6f9ad6", "#6f9ad6", "#7a4a2c", "#7a4a2c"], "r": 1.0, "a": e("transformer", at(cx, tags - 1, th + 7), unit(0.485, -0.867, 0.113), (16, 0, 0)),
         "b": e("plug_power", at(px - 5, py + 7, top - 3), unit(-0.93, 0.06, 0.36), (0, 3.9, 0)), "reach": [99, 46]},
        {"wires": ["#c8284a", "#c8284a", "#262628", "#262628"], "r": 1.0, "a": e("capacitor", at(x, y1 + 7, z + 12), unit(-0.48, 0.41, 0.78), (5, 0, 0)),
         "b": e("plug_power", at(px - 5, py - 9, top - 3), unit(-0.92, -0.23, 0.32), (0, 3.9, 0)), "reach": [34, 18]},
        {"wires": list(mon.SOCKET), "r": 0.9, "a": e("crt", tube((12, -14), 284), unit(0.2, -0.75, -0.62), (3, 0, 0)),
         "b": e("monitor_board", at(*lay.mon(1012, 640), mon.BT + 1), unit(0, 0.3, 0.95), (0, 8, 0))},
        {"wires": list(mon.YOKE), "r": 0.8, "a": e("crt", tube((44, 0), 176), unit(0.9, 0.2, -0.4), (0, 0, 8)),
         "b": e("monitor_board", at(*lay.mon(733, 512), mon.BT + 8), unit(0, 0.2, 0.97), (3.8, 0, 0))},
        {"wires": ["#d8d2c4"], "r": 1.8, "a": e("crt", tube((78, 74), 112), unit(0.6, 0.7, 0.3), (0, 0, 1)),
         "b": e("monitor_board", at(*lay.mon(1580, 730), mon.BT + 35), unit(0, 0.1, 1), (1, 0, 0))},
    ]  # fmt: skip
