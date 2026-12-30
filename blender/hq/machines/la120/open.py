"""The LA120 as separate parts, for openable.py.

Order of the work: chapter 6 of DEC's technical manual EK-LA120-TM-001. Covers, keyboard panel, caps, tractors, knob, legs, door
and leads are the closed model's own objects. Sources and estimates: sources.md, "Inside".
"""

import openable as op
import pipeline as pl
from machines.la120 import layout as lay
from machines.la120 import open_boards as boards
from machines.la120 import open_case as shell
from machines.la120 import open_mech as mech
from machines.la120 import open_power as power
from machines import place

UP = 666.0  # the housing's frame stands this high above the floor

STEPS = ["Unplug the cables, open the clear cover and take out the paper", "Lift off the cover with its hood", "Tilt the housing and lift it off", "Pull the shafts out to the left and lift out the paper tractors",
         "Take out the paper-feed motor and lift off the ribbon", "Lift off the keyboard bezel and take out the keyboard", "Take off the print head, the timing belt, the carriage, its motor and the print bar",
         "Lower the rear door and take out the power supply", "Take out the fan and swing out the logic board"]  # fmt: skip


def open_art(a):
    from machines.la120 import inart as la120_inart, model as la120

    return {**la120.art(a), **la120_inart.artwork(a)}


def base(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Objects whose name begins so, removed from the list."""
    out = [o for o in obs if base(o).startswith(names)]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a, shut):
    m = {}
    for obs in shut.values():
        for o in obs:
            for q in o.data.materials:
                m.setdefault(q.name.split(".")[0], q)
    m |= {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/la120_inside.png"),
        "boards": pl.material("boards", "#ffffff", 0.45, tex=f"{a}/la120_boards.png"),
        "alu": pl.material("alu", "#b4b7b8", 0.42, 0.7),
        "gear": pl.material("gear", "#1c1d1f", 0.5),
        "bronze": pl.material("bronze", "#746a45", 0.42, 0.85),
        "shade": shell.shade_material(),
    }
    m["sheet"] = m["panel"]
    return m


def halve(ob, z, below):
    """Cut a sheet at height z and keep the half below or above."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    geom = [*bm.verts, *bm.edges, *bm.faces]
    bmesh.ops.bisect_plane(
        bm, geom=geom, plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=below, clear_inner=not below
    )
    bm.to_mesh(ob.data)
    bm.free()


def split_paper(ob):
    """The web tears just under the base: what is above lifts out with the printed sheet, the rest stays with the pile."""
    import bpy

    for v in ob.data.vertices:  # a hair steeper than drawn, so that it clears the tractors on its way up
        z = v.co.z
        v.co.y -= 4 * max(0, min(1, -z / 34 if z > -34 else (z + 300) / 266))
    low = ob.copy()
    low.data = ob.data.copy()
    bpy.context.collection.objects.link(low)
    halve(ob, -34, False)
    halve(low, -34, True)
    return ob, low


def folds(low):
    """The web below the base in two lengths, so that it folds down on the pile."""
    import bpy

    top = low.copy()
    top.data = low.data.copy()
    bpy.context.collection.objects.link(top)
    halve(low, -317, True)
    halve(top, -317, False)
    return [low], [top]


def open_kit(a, arts):
    from machines.la120 import model as la120

    import bpy

    shut = op.closed(la120.build(a, arts), "terminal", "keyboard", "stand", "cables")
    m = materials(a, shut)
    t, kb, s = shut["terminal"], shut["keyboard"], shut["stand"]
    every = [o for obs in shut.values() for o in obs]
    place(every, (0, 0, -UP))  # work in the housing's frame, as the closed model's files do
    drop = [*take(t, "side_plate", "rear_sheet", "ribbon", "carriage_rod", "head"), *take(kb, "keybed")]
    drop += [o for o in s if base(o) == "box"]
    s[:] = [o for o in s if base(o) != "box"]
    for o in drop:
        bpy.data.objects.remove(o)
    r = {
        "guide": take(t, "guide"), "paper": take(t, "paper"), "window": take(t, "cover"), "housing": take(t, "housing"),
        "tractors": take(t, "tractor", "pin"), "shafts": take(t, "shaft_", "knob"), "print_bar": take(t, "print_bar", "side_screw"),
        "cables": shut["cables"], "door": take(s, "door", "d_name", "d_oval", "d_small"), "pile": take(s, "pile"), "keys": take(kb, "caps"),
    }  # fmt: skip
    # the cover's own tabs belong to the window, everything left of the terminal is the lid with its hood
    r["lid"], r["panel"], r["base"] = t, kb, s
    up = next(o for o in r["paper"] if base(o) == "paper_up")
    _, low = split_paper(up)
    r["fold1"], r["fold2"] = folds(low)
    for o in r["shafts"]:
        for v in o.data.vertices:
            v.co.x = min(v.co.x, lay.PLATE_X - 0.9)  # the clear cover swings past their ends
    shell.cover(m, r["lid"])
    r["housing"] = shell.housing(m, r["housing"][0])
    shell.tray(m, r["base"])
    for o in [o for o in r["base"] if base(o) == "leg"]:
        r["base"] += shell.leg(m, o)
    r["base"] += [*shell.cabinet(m, arts), *power.entry(m, arts)]
    r["panel"] += shell.bezel(m, arts)
    r["keys"] += boards.keys(m, arts)
    r["shafts"] += mech.shafts(m, arts)
    r |= {
        "frame": [*mech.frame(m, arts), *r.pop("guide")], "ribbon": mech.ribbon(m, arts), "head": mech.head(m, arts), "carriage": mech.carriage(m, arts), "belt": mech.belt(m, arts),
        "feed_motor": mech.feed_motor(m, arts), "servo": mech.servo(m, arts), "supply": power.supply(m, arts), "fan": power.fan(m, arts),
        "regulator": boards.regulator(m, arts, (-222.0, 111.0, -110.0)), "logic": boards.logic(m, arts),
    }  # fmt: skip
    for obs in r.values():
        place(obs, (0, 0, UP))
    return {
        "parts": parts(r),
        "steps": STEPS,
        "replaces": ["terminal", "keyboard", "stand", "cables"],
        "at": (0, 0, 0),
        "cables": cables(),
    }


def p(x, y, z):
    return (x, y, z + UP)


def cables():
    def end(node, at, out, spread):
        return op.end(node, p(*at), out, spread)

    x = lay.HEAD_X
    return [
        {"wires": ["#dcdcd6"] * 18, "r": 0.4, "flat": True, "reach": [40, 40], "a": end("print_head", (x, -81, 48.4), (0, -0.8, -0.6), (0.8, 0, 0)),
            "b": end("mechanism", (150, -112, -1), (-0.6, -0.2, 0.6), (0, 1.0, 0))},
        {"wires": ["#b02c26", "#202022", "#d8b828", "#d06a28", "#2a5a9a", "#dcdad0"], "r": 1.1, "a": end("regulator", (-262, 150, -272), (-0.7, -0.5, 0), (0, 0, 2.6)),
         "b": end("psu", (-190, 152, -262), (-0.2, -1, 0), (0, 0, 2.6))},
    ]  # fmt: skip


def parts(r):
    mv, hinge, P = op.move, op.hinge, op.Part
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    tip = p(-349, 0, 0)
    paper = [
        mv(1, (0, 39, 190), (0.2, 0.42)),
        mv(1, (0, 21, 90), (0.4, 0.52)),
        mv(1, (-640, -100, 0), (0.5, 0.74)),
        hinge(1, p(0, -5, -34), X, -24.9, (0.6, 0.8)),
        mv(1, (0, 27, -909), (0.74, 1)),
    ]
    pile = [mv(1, (0, -505, 0), (0.45, 0.64)), mv(1, (-640, 0, 0), (0.62, 0.8)), mv(1, (0, 236, 0), (0.86, 1))]
    leads = [mv(1, (12, -14, 0), (0, 0.06)), mv(1, (0, -520, 0), (0.74, 1))]
    lid = [mv(2, (0, 0, 190), (0, 0.45)), mv(2, (0, 470, 365), (0.4, 1))]
    house = [
        hinge(3, tip, Y, -12, (0, 0.25)),
        mv(3, (-27, 0, 0), (0.22, 0.32)),
        mv(3, (0, 0, 200), (0.3, 0.6)),
        mv(3, (27, 500, 220), (0.55, 1)),
        hinge(3, tip, Y, 12, (0.6, 1)),
    ]
    shafts = [mv(4, (-462, 0, 0), (0, 0.36)), mv(4, (0, 0, 275), (0.36, 0.52)), mv(4, (462, 40, 0), (0.52, 0.86))]
    tractors = [mv(4, (0, 0, 130), (0.4, 0.6)), mv(4, (-590, 0, 0), (0.6, 0.84)), mv(4, (0, 0, 120), (0.84, 1))]
    feed = [
        mv(5, (32, 0, 0), (0, 0.15)),
        mv(5, (0, 0, 130), (0.15, 0.33)),
        mv(5, (-425, -60, 0), (0.31, 0.52)),
        mv(5, (0, 0, -155), (0.5, 0.66)),
    ]
    ribbon = [mv(5, (0, 0, 130), (0.5, 0.68)), mv(5, (-600, -60, 20), (0.66, 1))]
    panel = [mv(6, (0, 0, 127), (0, 0.28)), mv(6, (0, -330, 0), (0.26, 0.55)), mv(6, (0, 0, -90), (0.86, 1))]
    keys = [
        mv(6, (0, 0, 8), (0.45, 0.5)),
        mv(6, (0, -320, 0), (0.5, 0.68)),
        mv(6, (-652, 0, 0), (0.66, 0.88)),
        mv(6, (0, 250, -230), (0.86, 1)),
    ]
    head = [mv(7, (0, 0, 40), (0, 0.15)), mv(7, (0, -62, 160), (0.13, 0.4))]
    belt = [mv(7, (0, -22, 0), (0.2, 0.32)), mv(7, (0, 0, 30), (0.32, 0.45))]
    servo = [mv(7, (0, 0, 6), (0.4, 0.46)), mv(7, (70, 0, 0), (0.42, 0.6)), mv(7, (30, -60, 44), (0.6, 0.85))]
    carriage = [mv(7, (0, -8, 100), (0.5, 0.75)), mv(7, (0, -12, 0), (0.72, 1))]
    bar = [mv(7, (0, 0, 215), (0.5, 0.85))]
    supply = [mv(8, (0, 340, 0), (0.28, 0.48)), mv(8, (770, 60, 0), (0.46, 0.7)), mv(8, (0, -560, -120), (0.66, 0.9))]
    fan = [mv(9, (8, 0, 0), (0, 0.06)), mv(9, (0, 330, 0), (0.05, 0.25))]
    corner = (lay.BOARD_AT[0], lay.BOARD_AT[1], UP)
    logic = [
        hinge(9, corner, Z, -40, (0.12, 0.34)),
        mv(9, (-18, 0, 0), (0.14, 0.32)),
        mv(9, (-345, 290, 0), (0.33, 0.52)),
        mv(9, (520, 170, 0), (0.5, 0.72)),
        hinge(9, corner, Z, -140, (0.68, 0.9)),
        mv(9, (0, -530, 330), (0.8, 1)),
    ]
    fan += [
        mv(9, (985, 120, 0), (0.25, 0.45)),
        mv(9, (0, -560, 0), (0.45, 0.65)),
        hinge(9, p(*lay.FAN), Z, -90, (0.5, 0.65)),
        mv(9, (0, 0, -240), (0.6, 0.78)),
    ]
    return [
        P("base", "Stand and cabinet", r["base"], ao=(2048, 2048), note="The logic and the power supply hang in the steel cabinet between the legs."),
        P("mechanism", "Printer frame", r["frame"], ao=(1024, 1024), note="Two steel side plates hold the shafts, the rollers and the ribbon deck."),
        P("panel_window", "Clear cover", r["window"], [mv(1, (0, 0, 2), (0.06, 0.1)), hinge(1, p(0, -14.5, 98.5), X, 72, (0.08, 0.2)), hinge(2, p(0, -14.5, 98.5), X, -72, (0.5, 0.94)), mv(2, (0, 0, -2), (0.92, 1))], "panel_cover", note="It swings forward on two tabs, so that the paper can be put in."),
        P("panel_cover", "Top cover with hood", r["lid"], lid, ao=(1024, 1024), note="Two small clips at its front edge hold it."),
        P("panel_housing", "Housing", r["housing"], house, ao=(1024, 1024), note="Six screws from below hold it to the base."),
        P("paper", "Printed sheet", r["paper"], paper, note="Fanfold paper up to 378 mm wide, with holes along both edges."),
        P("paper_pile", "Paper supply", r["pile"], pile, note="The paper comes up from a pile on the floor, through a slot in the base."),
        P("paper_fold1", "Lower fold of the paper", r["fold1"], [hinge(1, p(0, -71, -607), X, -81, (0.74, 0.92))], "paper_pile", note="The sheets fold over each other at every perforation."),
        P("paper_fold2", "Upper fold of the paper", r["fold2"], [hinge(1, p(0, -29, -317), X, 173, (0.74, 0.92))], "paper_fold1", note="The next sheet of the same strip, folded back over the one below."),
        P("cable_leads", "Mains and data cables", r["cables"], leads, note="The data cable led to the computer, or to a telephone modem."),
        P("shafts", "Tractor shafts and feed gears", r["shafts"], shafts, note="The motor turns the square shaft through the idler gear; the knob does it by hand."),
        P("tractors", "Paper tractors", r["tractors"], tractors, ao=(512, 512), note="Their pins go into the holes of the paper and pull it past the print head."),
        P("motor_feed", "Paper-feed motor", r["feed_motor"], feed, note="A stepping motor: it moves the paper a small, exact step at a time."),
        P("ribbon", "Ink ribbon on two spools", r["ribbon"], ribbon, note="The needles strike the ribbon, and the ribbon marks the paper."),
        P("print_head", "Print head", r["head"], head, ao=(512, 512), note="Seven needles, each with its own magnet, build up the letters from dots."),
        P("carriage", "Carriage", r["carriage"], carriage, note="Carries the print head from side to side on two steel shafts."),
        P("belt", "Timing belt", r["belt"], belt, note="Its teeth keep the carriage exactly in step with the motor."),
        P("print_bar", "Print bar", r["print_bar"], bar, note="A heavy steel bar behind the paper that takes the blows of the needles."),
        P("motor_carriage", "Carriage motor and encoder", r["servo"], servo, note="The black encoder at its rear tells the logic how far the head has moved."),
        P("panel_keyboard", "Keyboard bezel", r["panel"], panel, ao=(1024, 512), note="Black plastic round the keys; it unsnaps to give access to the carriage."),
        P("keyboard", "Keyboard and number pad", r["keys"], keys, ao=(1024, 512), note="Two boards; the row of chips along the rear edge drives the lamps and reads the keys."),
        P("panel_door", "Rear door", r["door"], [hinge(8, p(0, 255.5, -394), X, -112, (0, 0.28))], ao=(512, 512), note="Two screws at the top hold it; the power supply and the logic board are behind it."),
        P("psu", "Power supply", r["supply"], supply, ao=(1024, 1024), note="A heavy transformer that keeps its own output steady, and large capacitors."),
        P("regulator", "Regulator board", r["regulator"], [mv(8, (0, -150, 0), (0.8, 0.87)), hinge(8, p(-222, 111, -205), Z, 90, (0.86, 0.94)), mv(8, (195, 60, 60), (0.88, 1))], "psu", note="Four power transistors give the steady voltages of the logic."),
        P("fan", "Fan", r["fan"], fan, note="Keeps air moving through the cabinet."),
        P("mainboard", "Logic and power board", r["logic"], logic, ao=(1024, 1024), note="An 8080 processor runs it. The aluminium plates cool the transistors of the motors and the needles."),
    ]  # fmt: skip
