"""The Archimedes 310 as separate parts, for openable.py.

Order of the work: 300 Series Service Manual, "Disassembly and assembly": lid, backplane, drive, front moulding, rear
moulding with the main board, power supply. Case, rear connectors, plates, inlet and switch are the closed model's own
objects. Sources and estimates: sources.md, "Inside".
"""

import geo
import openable as op
import pipeline as pl
from commodore import paint
from machines.arc310 import board as boards
from machines.arc310 import layout as lay
from machines.arc310 import units
from machines import place

STEPS = ["Take out the five screws of the lid", "Slide the lid back and lift it off", "Unplug the leads from the boards", "Lift out the expansion backplane", "Slide the disk drive back and lift it out",
         "Raise the unit and take out the screws underneath", "Pull off the front moulding", "Draw out the rear moulding with the main board", "Lift out the fan and the power supply",
         "Take off the rear moulding and lift the chips out"]  # fmt: skip

FRONT = {
    "fascia",
    "ribs",
    "dlamp",
    "plamp",
    "lipl",
    "lipt",
    "scoop",
    "cheek",
    "p_label",
    "front",
    "frontside",
    "nose",
    "noseface",
}
SUPPLY = {"iec", "tongue", "blade", "swframe", "rocker", "d_rocker", "d_s_top", "d_s_switch", "d_s_warn", "d_s_foot"}


def open_art(a):
    from machines.arc310 import inart as arc310_inart, model as arc310

    return {**arc310.art(a), **arc310_inart.artwork(a)}


def materials(a):
    return {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/arc_inside.png"),
        "sheet": pl.material("sheet", "#b4b8ba", 0.4, 0.75),
        "paint": pl.material("paint", "#6c6f71", 0.55),
        "black": pl.material("blackplastic", "#1d1d1f", 0.5),
        "dull": pl.material("platein", "#9c9680", 0.6),
        "shade": shade(),
    }


def shade():
    """The dark behind slots and gaps, seen from outside only: from inside one looks out through them. The bake leaves it out."""
    m = pl.material("arc_shade", "#08080a", 0.95)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    m.use_backface_culling, m.blend_method = True, "BLEND"
    return m


def sheet(m, pts):
    """One dark face; its corners run anticlockwise as seen from outside."""
    import bpy

    me = bpy.data.meshes.new("shade")
    me.from_pydata(pts, [], [range(len(pts))])
    me.materials.append(m["shade"])
    ob = bpy.data.objects.new("shade", me)
    bpy.context.collection.objects.link(ob)
    return ob


def slots(m, x, low, high, z0, z1):
    out = []
    for s in (-1, 1):
        for a, b in (low, high):
            q = [(s * x, a, z0), (s * x, b, z0), (s * x, b, z1), (s * x, a, z1)]
            out.append(sheet(m, q if s > 0 else q[::-1]))
    return out


def steel_inside(r, m):
    """Inner faces of the rear plates: bare steel above, a dull coat behind the sockets."""
    for part, mat in (("panel_rear", "sheet"), ("mainboard", "dull")):
        for o in r[part]:
            xs = [v.co.x for v in o.data.vertices]
            if o.name.split(".")[0] == "b" and max(xs) - min(xs) > 240:
                paint(o, m[mat], lambda f: f.normal.y < -0.9)


def box_of(o, at):
    p = [v.co for v in o.data.vertices]
    return [(min(q[i] for q in p) - at[i], max(q[i] for q in p) - at[i]) for i in range(3)]


def sort(q, at):
    """Objects of the closed unit by the part that carries them, told apart by name and place."""
    out = {n: [] for n in ("base", "panel_front", "panel_rear", "mainboard", "psu", "eject", "screws_base")}
    for o in q:
        n = o.name.split(".")[0]
        (x0, x1), (y0, _), (z0, z1) = box_of(o, at)
        if n == "eject":
            part = "eject"
        elif n in FRONT:
            part = "panel_front"
        elif n == "uscrew":
            part = "screws_base" if z0 < -0.5 else "base"
        elif n in ("rearbezel", "rearribs"):
            part = "panel_rear"
        elif n in SUPPLY or (y0 > 380 and x1 < -92):
            part = "psu"
        elif y0 > 380 and z1 < 40 and n not in ("foot", "rail"):
            part = "mainboard"
        elif y0 > 380 and n not in ("foot", "rail"):
            part = "panel_rear"
        else:
            part = "base"
        out[part].append(o)
    return out


def trim(obs, at):
    """The supply's rear plate runs on behind the moulding; here it ends inside the window, so that both can part."""
    x0, x1, z0, z1 = -165.7, -95.8, 17.4, 81.5
    for o in obs:
        if o.name.split(".")[0] == "b":
            for v in o.data.vertices:
                v.co.x = min(max(v.co.x, x0 + at[0]), x1 + at[0])
                v.co.z = min(max(v.co.z, z0 + at[2]), z1 + at[2])


def hollow(obs, at):
    """The closed fascia runs on inside the moulding behind it, out of sight; seen from the rear that would look like shelves."""
    fascia = next(o for o in obs if o.name.split(".")[0] == "fascia")
    geo.cut(fascia, [geo.box("s", (352.4, 40, 63), (at[0], at[1] + 57, at[2] + 31), None, 0)])


def open_kit(a, arts):
    from machines.arc310 import model as arc310

    at = arc310.UNIT
    shut = op.closed(arc310.build(a, arts), "system")
    m = materials(a)
    r = sort(shut["system"], at)
    trim(r["psu"], at)
    hollow(r["panel_front"], at)
    steel_inside(r, m)
    m["wall"] = shut["panel_lid"][0].data.materials[0]  # painted like the outside
    eject = r.pop("eject")
    new = {
        "base": units.lining(m, arts), "screws_base": units.base_screws(m, arts), "psu": units.supply(m, arts), "fan": units.fan(m, arts), "battery": units.battery(m, arts),
        "panel_front": units.speaker(m, arts), "saddle": units.saddle(m, arts), "drive": units.drive(m, arts, []), "cable_data": units.ribbon(m, arts), "tags_board": units.tags_board(m, arts),
        "tags_backplane": units.tags_backplane(m, arts), "plug_drive": units.plug_drive(m, arts), "plug_fan": units.small_plug(m, arts, lay.PL12, 3, "nylon"),
        "plug_battery": units.small_plug(m, arts, lay.PL11, 2, "black"), "plug_speaker": units.small_plug(m, arts, lay.PL9, 6, "brown"),
        "mainboard": boards.main_board(m, arts) + units.brackets(m), "backplane": boards.backplane(m, arts), **boards.chips(m, arts),
    }  # fmt: skip
    new["panel_lid"] = slots(m, 177.0, (91.0, 151.0), (297.5, 380.5), 34.8, 87.0)
    new["base"] += slots(m, 176.6, (90.5, 151.5), (296.5, 382.5), 2.4, 20.6)
    new["panel_front"].append(sheet(m, [(-172, 51.7, 26.2), (172, 51.7, 26.2), (172, 51.7, 29.4), (-172, 51.7, 29.4)]))
    new["panel_front"].append(sheet(m, [(-124, 48, 34.7), (-76, 48, 34.7), (-76, 32, 34.7), (-124, 32, 34.7)]))
    for obs in new.values():
        place(obs, at)
    o = {n: new.get(n, []) + r.get(n, []) for n in {**new, **r}}
    o["drive"] += eject
    o["panel_lid"] += shut["panel_lid"]
    screws = shut["panel_screws"]
    for n, test in (
        ("screw_left", lambda x: x < -170),
        ("screw_right", lambda x: x > 170),
        ("screws_rear", lambda x: abs(x) < 170),
    ):
        o[n] = [s for s in screws if test(box_of(s, at)[0][0])]
    return {
        "parts": parts(o, at),
        "steps": STEPS,
        "replaces": ["system"],
        "at": (0, 0, 0),
        "cables": cables(at),
        "motions": [op.move(6, (0, 0, 115), (0, 0.7))],
    }


def cables(at):
    def p(x, y, z):
        return (x + at[0], y + at[1], z + at[2])

    gx, gy, gz = lay.GROMMET
    gx += 2.0
    out = []

    def lead(wires, node, end, way, spread, dy=0.0, dz=0.0, turn=0.0):
        out.append(
            {
                "wires": wires,
                "r": 0.9,
                "a": op.end("psu", p(gx, gy + dy, gz + dz), (1, 0.05 * dy - turn, 0.05 * dz), (0, 1.7, 0.5)),
                "b": op.end(node, p(*end), way, spread),
            }
        )

    for i, (px, py, c, *_) in enumerate(lay.TAGS):
        x, y = lay.mm(px, py)
        lead(
            [c, c] if i in (1, 2) else [c],
            "tags_board",
            (x, y, lay.BZ + 18.0),
            (-0.2, 0.1, 1),
            (1.6, 0, 0),
            -4 + 2.4 * i,
            -3,
        )
    for i, (x, z, c, _) in enumerate(lay.BP_TAGS):
        lead(
            [c],
            "tags_backplane",
            (x, lay.BP[2] - 17.0, z),
            (-1, -0.4, 0.2),
            (0, 0, 1),
            3 - 2.4 * i,
            1.5,
            (0.25, 0.12, 0)[i],
        )
    bx, by, bz, gap = units.BEND
    lead([c for _, c in units.DRIVE_LEAD], "plug_drive", (bx, by, bz), (-1, 0, -0.2), (0, gap, 0), 0, 4, 0.35)
    lx, ly, lz = units.LAMP
    sx, sy, sz = units.SPOT
    for node, start, way, plug, n, wires, r, dy, up in (
        ("fan", (-147, 139, 13), (0.7, 0.4, 0.5), lay.PL12, "plug_fan", ["#b8241c", "#2c3f94"], 0.8, 0, (-0.3, 0, 1)),
        (
            "battery",
            (-112, 131.4, 9.0),
            (0.2, 0.5, 1),
            lay.PL11,
            "plug_battery",
            ["#b8241c", "#1c1c1e"],
            0.75,
            0,
            (-0.35, -0.1, 1),
        ),
        (
            "panel_front",
            (sx, sy + 9.0, sz + 18.4),
            (0.3, 1, -0.5),
            lay.PL9,
            "plug_speaker",
            ["#dcdad0"] * 2,
            0.75,
            -3.6,
            (-0.2, -0.8, 1),
        ),
        (
            "panel_front",
            (lx, ly, lz),
            (0, 1, -0.4),
            lay.PL9,
            "plug_speaker",
            ["#b8241c", "#1c1c1e"],
            0.6,
            3.6,
            (0.1, -0.8, 1),
        ),
    ):
        x, y = lay.mm(*plug)
        out.append(
            {
                "wires": wires,
                "r": r,
                "a": op.end(node, p(*start), way, (1.8, 0, 0)),
                "b": op.end(n, p(x - 0.4, y + dy, lay.BZ + 12.6), up, (0, 2.5, 0)),
            }
        )
    return out


def parts(o, at):
    mv, hinge, P = op.move, op.hinge, op.Part
    X, Z = (1, 0, 0), (0, 0, 1)

    def p(x, y, z):
        return (x + at[0], y + at[1], z + at[2])

    lid = [
        mv(2, (0, 62, 0), (0, 0.25)),
        mv(2, (0, 0, 130), (0.2, 0.5)),
        mv(2, (-70, 308, -10), (0.45, 1)),
        hinge(2, p(0, 240, 63), X, -72, (0.5, 1)),
    ]
    back = [
        mv(4, (-3, -3, 0), (0, 0.05)),
        mv(4, (0, 0, 100), (0, 0.4)),
        mv(4, (-447, -327, 0), (0.35, 0.8)),
        mv(4, (0, 0, -127), (0.75, 1)),
        hinge(4, p(83, 222, 50), Z, 180, (0.45, 0.8)),
    ]
    drive = [
        mv(5, (0, 63, 0), (0, 0.3)),
        mv(5, (0, 0, 80), (0.3, 0.55)),
        mv(5, (210, -215, 0), (0.5, 0.85)),
        mv(5, (0, 0, -130), (0.8, 1)),
    ]
    # rear moulding and board: up off the pillars, back past the drive's bridge, over the side wall, down beside the unit
    board = [
        mv(8, (0, 0, 5), (0, 0.08)),
        mv(8, (0, 161, 0), (0.08, 0.34)),
        mv(8, (0, 0, 80), (0.32, 0.52)),
        mv(8, (285, 0, 0), (0.52, 0.82)),
        mv(8, (0, -109, -86), (0.8, 1)),
        hinge(8, p(44, 54, 12), X, 24, (0.8, 1)),
    ]
    fan = [
        mv(9, (0, 0, 100), (0, 0.25)),
        mv(9, (-190, -66, 0), (0.2, 0.55)),
        mv(9, (0, 0, -108), (0.5, 0.7)),
        hinge(9, p(-160, 113, 50), Z, -90, (0.25, 0.55)),
    ]
    supply = [mv(9, (0, 0, 110), (0.3, 0.55)), mv(9, (-218, -20, 0), (0.55, 0.85)), mv(9, (0, 0, -112), (0.8, 1))]

    def chip(up):
        return [mv(10, (0, 0, up), (0.35, 1))]

    return [
        P("base", "Lower case", o["base"], ao=(1024, 1024), note="A folded steel pan with a bright steel lining."),
        P("panel_lid", "Lid", o["panel_lid"], lid, ao=(1024, 1024), note="One steel sheet for the top and both sides."),
        P("screws_rear", "Rear lid screws", o["screws_rear"], [mv(1, (0, 14, 0), (0, 0.6)), mv(1, (0, 20, 0), (0.5, 1))], "panel_lid", note="Three screws in deep pockets along the rear edge."),
        P("screw_left", "Left lid screw", o["screw_left"], [mv(1, (-34, 0, 0))], "panel_lid", note="Sits low at the front of the left side."),
        P("screw_right", "Right lid screw", o["screw_right"], [mv(1, (34, 0, 0))], "panel_lid", note="Sits low at the front of the right side."),
        P("backplane", "Expansion backplane", o["backplane"], back, ao=(512, 512), note="Takes two expansion cards, which Acorn called podules."),
        P("drive", "Floppy disk drive", o["drive"], drive, ao=(512, 512), note="3.5-inch disks of 800 KB."),
        P("cable_data", "Disk drive cable", o["cable_data"], [mv(3, (0, 0, 16), (0, 0.4)), mv(3, (0, 10, 0), (0.4, 0.7))], "drive", note="A flat ribbon that carries data and commands between the main board and the disk drive."),
        P("saddle", "Drive bridge", o["saddle"], note="Carries the disk drive above the memory chips."),
        P("panel_front", "Front moulding", o["panel_front"], [mv(7, (0, -145, 0))], ao=(1024, 512), note="The loudspeaker sounds down through seven slots in it."),
        P("plug_speaker", "Loudspeaker and lamp lead", o["plug_speaker"], [mv(3, (0, 0, 10), (0, 0.12)), mv(3, (-9, 0, 0), (0.1, 0.2)), mv(3, (-5, -28, 0), (0.18, 0.3)), mv(3, (0, 0, 48), (0.28, 0.45)), mv(3, (0, -56, 0), (0.42, 0.7))], "panel_front", note="The loudspeaker and the power lamp share this one plug."),
        P("screws_base", "Case screws", o["screws_base"], [mv(6, (0, 0, -58), (0.55, 1))], note="They go up through the lower case into the mouldings and the parts inside."),
        P("battery", "Battery holder", o["battery"], note="Two AA cells keep the clock and the settings."),
        P("plug_battery", "Battery lead", o["plug_battery"], [mv(3, (0, 0, 14), (0, 0.25)), mv(3, (-10, 0, 0), (0.2, 0.32)), mv(3, (0, -22, 0), (0.32, 0.5))], "battery", note="Brings the current of the two AA cells to the clock on the main board."),
        P("fan", "Fan", o["fan"], fan, ao=(512, 512), note="Fitted together with the expansion backplane."),
        P("plug_fan", "Fan lead", o["plug_fan"], [mv(3, (0, 0, 28), (0, 0.45)), mv(3, (-52, -8, 0), (0.45, 1)), mv(9, (-28, 34, -30), (0.7, 1))], "fan", note="Feeds the fan from the main board."),
        P("psu", "Power supply", o["psu"], supply, ao=(1024, 512), note="Gives +5, +12 and -5 volts."),
        P("tags_board", "Power leads of the main board", o["tags_board"], [mv(3, (0, 0, 24), (0, 0.4)), mv(3, (-13, -46, 22), (0.4, 0.9))], "psu", note="Four push-on tags bring the voltages of the power supply to the main board."),
        P("tags_backplane", "Power leads of the backplane", o["tags_backplane"], [mv(3, (0, -13, 0), (0.45, 0.55)), mv(3, (0, 0, 50), (0.55, 0.8)), mv(3, (-48, -25, 0), (0.75, 1))], "psu", note="Three push-on tags feed the expansion cards."),
        P("plug_drive", "Power lead of the drive", o["plug_drive"], [mv(3, (0, 7.5, 0), (0, 0.1)), mv(3, (0, 0, 56), (0.1, 0.3)), mv(3, (-106, -36, 0), (0.28, 0.55)), mv(3, (0, 0, -50), (0.55, 0.7))], "psu", note="Four wires from the power supply to the disk drive."),
        P("mainboard", "Main board", o["mainboard"], board, ao=(2048, 2048), mates=("ic_arm", "ic_memc", "ic_vidc", "ic_ioc", "rom"), note="Carries the first ARM chip set sold in a home computer."),
        P("panel_rear", "Rear moulding", o["panel_rear"], [mv(10, (0, 70, 0), (0, 0.6))], "mainboard", ao=(512, 512), note="Two blank plates cover the openings for expansion cards."),
        P("ic_arm", "ARM2 processor", o["ic_arm"], chip(34), "mainboard", note="A 32-bit chip of about 30,000 transistors, run at 8 MHz."),
        P("ic_memc", "MEMC memory controller", o["ic_memc"], chip(34), "mainboard", note="Shares the memory between processor, picture and sound."),
        P("ic_vidc", "VIDC video controller", o["ic_vidc"], chip(34), "mainboard", note="Makes the picture and eight channels of sound."),
        P("ic_ioc", "IOC input and output controller", o["ic_ioc"], chip(34), "mainboard", note="Looks after interrupts, timers and the keyboard line."),
        P("rom", "ROM board", o["rom"], chip(42), "mainboard", note="RISC OS 3.1 in four chips, on a carrier in the old ROM sockets."),
    ]  # fmt: skip
