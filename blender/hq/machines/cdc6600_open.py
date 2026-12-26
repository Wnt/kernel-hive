"""The CDC 6600 opened: a front wing with two of its chassis swung out, a rear bay, the gauges and the refrigeration unit.

Doors, frame, gauges and refrigeration unit are the closed model's own drawing. The leaves and what is on them: cdc6600_inside.py.
What each part was drawn from: cdc6600.sources.md, "Inside". The console is a unit of its own, cdc6600_console.py."""

import math

import bits
import commodore as cbm
import geo
import openable as op
import pipeline as pl
from machines import cdc6600_bay as bay
from machines import cdc6600_cooler as cooler
from machines import cdc6600_inside as ins
from machines import cdc6600_layout as lay
from machines import cdc6600_wing as wing

STEPS = (
    "Open the doors of two chassis bays",
    "Swing out the first chassis",
    "Swing out the second chassis",
    "Pull four modules out of their sockets",
    "Turn one module over and take off its face plate",
    "Bring the gauge panel forward",
    "Roll out the refrigeration unit",
)
MID_S = 1123.0  # middle of a leaf along the wing's face
HINGE_S = 1590.0
LEAVES = (70.0, 236.0, 417.0)  # depth of the front of the first three leaves of the left wing
TURN = (85.0, 38.0)
REAR = (2, "A")  # the bay that opens at the back
PULLED = ((36, 8, 95.0), (34, 9, 135.0), (37, 10, 70.0))  # column, row, how far
SHOWN = (33, 7, 250.0)
VISITOR = (0.22, -1.0, 0.0)  # which way the taken-apart module looks


def along(f, x, y):
    """A direction of a face's own frame in desk axes."""
    a = math.radians(f.rz)
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), 0)


def over(look, turned):
    """One turn (axis, degrees) that brings a module's face plate up and one of its open sides to the visitor; its chassis is `turned`."""
    v = bits.Matrix.Rotation(math.radians(-turned), 3, "Z") @ geo.Vector(VISITOR).normalized()
    up = (geo.Vector((0, 0, 1)) + v * 0.3).normalized()
    v = (v - up * v.dot(up)).normalized()
    a, b = geo.Vector(look), geo.Vector((0, 0, 1))
    best = None
    for s in (1, -1):
        old = bits.Matrix((a, b, a.cross(b)))  # rows; its transpose has the old axes as columns
        new = bits.Matrix((up, v * s, up.cross(v * s)))
        axis, angle = (new.transposed() @ old).to_quaternion().to_axis_angle()
        if best is None or abs(angle) < abs(best[1]):
            best = (axis, angle)
    return tuple(best[0]), math.degrees(best[1])


def leaf(f, objs, depth, back=False):
    """Puts a leaf's parts in the wing: its middle at MID_S, its front at `depth`; `back` = the wiring looks away from the door."""
    for o in [*objs[0], *objs[1]]:
        geo.move(o, (f.k * MID_S, depth + (ins.THICK if back else 0), 0), (0, 0, 180 if back else 0))
    return f.set(objs[0]), f.set(objs[1])


def materials(a):
    printed = pl.material(
        "cd_print", "#ffffff", 0.45, tex=f"{a}/cdc6600_open_print.png", shine=f"{a}/cdc6600_shine.png"
    )
    inner = pl.material(
        "cd_inside", "#ffffff", 0.5, tex=f"{a}/cdc6600_inside.png", shine=f"{a}/cdc6600_inside_shine.png"
    )
    return printed, inner


def kit(a, arts):
    from machines import cdc6600

    shut = cdc6600.build(a, arts, True)
    turns = {n: (d["pivot"], d["deg"]) for n, d in shut["panels"].items()}
    shut = op.closed(shut, "frame", "wires")
    for o in list(geo.bpy.data.materials):
        if o.name.startswith("cd_print"):
            o.name = "old_print"
    known = geo.bpy.data.materials
    m = {n: known["cd_" + n] for n in ("grey", "cream")} | {n: known[n] for n in lay.FLAT}
    m["print"], mi = materials(a)
    rects = arts["in_rects"]
    new = lambda: bits.Kit(arts["in_uv"], rects)  # noqa: E731
    flat = arts["flat"]
    out = []  # parts
    P, move, hinge = op.Part, op.move, op.hinge
    left, right, rear = lay.Face(*lay.PLATE), lay.Face(*lay.OPEN), lay.Face(*REAR)

    # the open face of the closed model is made again, sorted: what stays, the gauges, the refrigeration unit
    gone = [o for o in shut["frame"] if o.name.split(".")[0] in OPEN_FACE and near(o, right)]
    keep = [o for o in shut["frame"] if o not in gone]
    for o in gone:
        geo.bpy.data.objects.remove(o)
    fixed = wing.frame(right, m, False) + [right.box("rail", (78, 554), (lay.FRAME, 66), (1093, 1148), m["grey"], 1.2)]
    fixed += cooler.back(right, m) + bay.chassis(right, m, arts)
    unit = cooler.parts(right, m, arts)
    stays = [o for o in unit if o.name.split(".")[0] in ("latch", "bar")]
    unit = [o for o in unit if o not in stays]
    fixed += stays
    gauges = bay.gauges(right, m, arts)
    geo.bpy.data.objects.remove(gauges.pop(0))
    # the panel must pass between the posts, so it is made again a little narrower
    gauges.append(right.box("navy", (79, 553), (bay.PANEL_D, bay.PANEL_D + 3), (1149.5, 1964.5), m["cd_navy"]))
    k = new()
    ins.gauge_backs(k, right.k)
    gauges.append(k.make("bits_gauges", mi))
    k = new()
    ins.cooler_more(k, right.k)
    unit.append(k.make("bits_unit", mi))
    keep += right.set(fixed)
    gauges, unit = right.set(gauges), right.set(unit)

    # walls and hinge cables of the two bays that open
    keep += left.set(ins.cave(left, m, 600)) + rear.set(ins.cave(rear, m, 250))
    k = new()
    ins.hoses(k, 1652, 1680, 110, 560, 3, 12)
    keep += left.set([k.make("bits_hoses", mi)])

    def make(free, supply, number, picture, mat, walls=None, bundles=0.0, seed=1965):
        """One leaf in its own frame: its body, and the thin things on it, which get no baked shade."""
        k, q = new(), new()
        ins.body(k, free)
        if number:
            q.quad(ins.seen(free * 250, ins.HIGH - 56, 34, 62, ins.THICK - 0.6), number)
        if walls:
            ins.modules(k, q, supply, seed, *walls)
        if bundles:
            ins.supply_boxes(k, ins.SHEET, 190, 292)
        loose = [q.make("bits_studs", mi)] if q.f else []
        painted, marks = ins.front(m, arts, picture, mat, free)
        return [k.make("bits_leaf", mi), *painted], loose + marks + (
            ins.looms(mi, rects, ins.SHEET, bundles, seed) if bundles else []
        )

    taken = {p[:2] for p in PULLED} | {SHOWN[:2]}
    relief = {(i, j) for i in range(30, ins.COLS) for j in range(6, 12)}
    one, on_one = leaf(left, make(-1, True, "one", rects["left_wires"][0], mi, ((), ()), 1.0), LEAVES[0])
    two, on_two = leaf(left, make(1, False, "two", arts["wires"], m["print"], (taken, relief), 0, 7), LEAVES[1], True)
    three, on_three = leaf(left, make(-1, False, None, arts["wires"], m["print"], None, 0.35, 9), LEAVES[2])
    four, on_four = leaf(rear, make(-1, True, None, arts["wires"], m["print"], None, 0.5, 11), LEAVES[0])

    up = (0, 0, 1)
    pivot = [left.world(HINGE_S, d + 40, 1000) for d in LEAVES]
    out.append(P("frame", "Frame of the central computer", keep, ao=(1536, 1536), mates=("chassis_right", "chassis_three", "chassis_rear"),
                 note="Four wings in a cross. Each holds four chassis, two behind every long face, and at its end the unit that cools them."))  # fmt: skip
    for n in sorted(shut):
        if n.startswith("panel_"):
            _, kind, where = n.split("_")
            if where == f"{lay.PLATE[0] + 1}{lay.PLATE[1]}" and kind == "wide":
                side, f, deg = "front", left, 90
            elif where == f"{REAR[0] + 1}{REAR[1]}" and kind == "wide":
                side, f, deg = "rear", rear, 80
            else:
                keep += shut[n]
                continue
            out.append(P(f"panel_{side}", f"Door of the {side} chassis bay", shut[n], [hinge(1, turns[n][0], up, f.k * deg)], ao=(256, 256),
                         note="Plain sheet steel; the wiring of a chassis is right behind it."))  # fmt: skip
    for obs in (keep, gauges, unit, one, two, three, four, on_one, on_two, on_three, on_four, *(p.objs for p in out)):
        for o in obs:
            for i, x in enumerate(o.data.materials):
                if x and x.name.startswith("old_print"):
                    o.data.materials[i] = m["print"]
        cbm.swatch(obs, flat, m["print"])
    for o in shut["wires"]:
        o.data.materials.clear()
        o.data.materials.append(m["print"])

    turn = [hinge(2 + i, pivot[i], up, left.k * TURN[i]) for i in range(2)]
    look = along(left, 0, -1)  # the modules of the second leaf look to the closed door
    out += [
        P("chassis_right", "Wiring of the chassis on the right", shut["wires"], note="Twisted pairs, cut to length so that signals arrive in step."),
        P("chassis_one", "First chassis", one, [turn[0]], ao=(768, 768), note="It hangs on hinges like a page: wiring on one side, modules on the other. The five white boxes are supply modules."),
        P("chassis_two", "Second chassis", two, [turn[1]], ao=(768, 768), note="18 lettered rows of 42 places: up to 756 modules in one chassis."),
        P("chassis_three", "Third chassis", three, ao=(512, 512), mates=("frame",), note="It belongs to the other side of the wing and opens toward the back."),
        P("chassis_rear", "Chassis in a rear wing", four, ao=(512, 512), mates=("frame",), note="Every wing is built the same way. The wiring drawn here repeats that of the right front chassis."),
    ]  # fmt: skip

    word = "Leads of twisted pairs, tied in bundles only where they are many; the finer wiring behind them is painted."
    for n, name, obs in (
        ("one", "Wiring of the first chassis", on_one),
        ("three", "Wiring of the third chassis", on_three),
        ("rear", "Wiring of the rear chassis", on_four),
    ):
        out.append(P(f"wires_{n}", name, obs, parent=f"chassis_{n}", note=word))
    out.append(
        P(
            "points_two",
            "Screws, test points and letters",
            on_two,
            parent="chassis_two",
            note="Each face plate has four screws and six test points.",
        )
    )

    def spot(i, j):
        """Middle of a module's face plate in the frame of the left face: the second leaf is turned round."""
        return (MID_S - ins.col(i), LEAVES[1] + ins.THICK - ins.FACE, ins.row(j))

    def module(place_, fn, *args):
        s, d, z = place_
        k = new()
        fn(k, *args)
        o = k.make("bits_module", mi)
        geo.move(o, (left.k * s, d, z), (0, 0, 180))
        return left.set([o])

    def plain(k):
        ins.block_and_boards(k, rects)
        ins.parts(k, False)
        ins.plate_box(k, False, "mod_YT")

    for n, (i, j, far) in enumerate(PULLED):
        out.append(P(f"module_{n + 1}", f"Logic module {n + 1}", module(spot(i, j), plain), [move(4, tuple(v * far for v in look), (0.12 * n, 0.55 + 0.12 * n))], parent="chassis_two",
                     note="Two boards with the parts packed between them like cordwood. Every module of one type is alike and can be swapped."))  # fmt: skip
    i, j, far = SHOWN
    s, d, z = spot(i, j)
    at = left.world(s, d + 35, z)  # a turn is made before the slides are added
    tip = [move(4, tuple(v * far for v in look), (0.3, 1)), hinge(5, at, *over(look, left.k * TURN[1]), (0, 0.5))]
    out += [
        P("module_tq", "Module TQ", module((s, d, z), lambda k: ins.block_and_boards(k, rects)), tip, ao=(384, 384), parent="chassis_two",
          note="Two boards of glass cloth with tinned tracks, a cast bracket for the face plate and a connector with 30 pins."),
        P("module_tq_parts", "Transistors, resistors and diodes", module((s, d, z), lambda k: ins.parts(k, True)), parent="module_tq",
          note="Transistors in metal cans on both boards; resistors and diodes stand across the gap and join the boards."),
        P("module_tq_plate", "Face plate", module((s, d, z), lambda k: ins.plate_box(k, True)), [move(5, tuple(v * 42 for v in look), (0.55, 1))], parent="module_tq",
          note="Six test points for a probe, the letters of the type, and four screws. It carries heat from the module to the cooled chassis."),
    ]  # fmt: skip
    ahead = along(right, 0, -1)
    out += [
        P("gauge_panel", "Gauge panel", gauges, [move(6, tuple(v * 330 for v in ahead))], ao=(512, 512), note="Pressures of the condenser and of the four chassis, temperature warnings and fuses."),
        P("refrigeration", "Refrigeration unit", unit, [move(7, tuple(v * 560 for v in ahead))], ao=(768, 768),
          note="Compressor, condenser and copper lines: refrigerant flows through the frames of the chassis and keeps the modules cool. Its rear is an estimate."),
    ]  # fmt: skip
    d = bay.PANEL_D + 60
    ends = []
    for wires_, r, u in (
        (["#8a5a40", "#8a5a40", "#8a5a40", "#8a5a40", "#8a5a40"], 2.2, 330),
        (["#cecbb8", "#a02824", "#ceb230", "#232427"], 2.4, 215),
    ):
        a0 = op.end("frame", right.world(u, 300, 1135), (0, 0, 1), along(right, 7, 0))
        b0 = op.end("gauge_panel", right.world(u, d, 1172), (0, 0, -1), along(right, 7, 0))
        ends.append({"wires": wires_, "r": r, "a": a0, "b": b0})
    return {"parts": out, "steps": STEPS, "replaces": ["frame", "wires"], "cables": ends, "at": (0, 0, 0)}


LENSES = [f"lens_{n}_{i}" for n in ("high", "low") for i in range(1, 5)] + ["lens_compressor"]
OPEN_FACE = {
    "post", "rail", "back", "side", "floor", "ceiling", "navy", "print", "fuse", "lamp", *LENSES, "plate", "gauge", "hand", "knob", "screw", "chassis", "wall", "dot", "block", "rod", "catch", "void",
    "module", "can", "toggle", "pipe", "disc", "nut", "unit", "shelf", "bar", "latch", "control", "cap", "crank", "fin", "coil", "barrel", "head", "bolt", "foot", "washer", "spring", "beam",
    "starter", "gland",
}  # fmt: skip


def near(o, f):
    """Whether an object of the closed frame belongs to this face: its middle is within the open half of the wing."""
    v = [o.matrix_world @ w.co for w in o.data.vertices]
    c = sum(v, geo.Vector((0, 0, 0))) / len(v)
    a = math.radians(f.rz)
    x, y = c.x - f.at[0], c.y - f.at[1]
    s, d = f.k * (x * math.cos(a) + y * math.sin(a)), -x * math.sin(a) + y * math.cos(a)
    return 0 < s < lay.BAY + 1 and -40 < d < 460 and c.z < 1995
