"""PDP-11/70, the two racks opened: parts, steps and the way each part goes. The shell is made of the closed model's own
objects (pdp1170.units); inside: boards.py, _power.py, places in _layout.py. Sources: pdp1170/sources.md, "Inside"."""

import random

import bmesh
import bpy
import openable as op
import pipeline as pl
from commodore import swatch
from machines import place
from machines.pdp1170 import model as pdp1170
from machines.pdp1170 import rack as pr
from machines.pdp1170_racks import boards as pb
from machines.pdp1170_racks import kb11 as kb
from machines.pdp1170_racks import layout as lay
from machines.pdp1170_racks import live
from machines.pdp1170_racks import power as pp

STEPS = [
    "Open the rear doors",
    "Lift the end panels off their hooks",
    "Slide the processor drawer out on its rails",
    "Lift off the module cover and the fan guard",
    "Unscrew the console and the black covers",
    "Slide modules out of the card cage",
    "Unplug a regulator and slide it out",
    "Pull out the memory frame and take its cover off",
    "Pull out a disk drive and lift its cover",
]


def console_cables(k):
    """Flat cables from the console, folded in the empty slots 2 to 5."""
    path = [
        (-236, 776),
        (-243, 742),
        (-258, 706),
        (-262, 684),
        (-250, 668),
        (-240, 676),
        (-246, 700),
        (-268, 730),
        (-288, 744),
        (-302, 752),
    ]
    for x0, x1, d in ((92, 142, 0), (152, 202, -14)):
        for s in (0, 1):  # both sides
            n = k._add([(x, y + d * 0.3, z + d + (x - x0) * 0.35 + 0.4 * s) for y, z in path for x in (x0, x1)])
            for i in range(len(path) - 1):
                q = [n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2]
                k.poly(q if s else q[::-1], "wiregrey")


def fixed_slides(k):
    for s in (-1, 1):
        pb.slide(k, s, 0)
    for x in (-488.8, -35.3):  # of the memory frame and of the drive that comes out
        for z in (lay.MJ[4] + 56, lay.RL[4] + 98):
            k.bar(x, x + 1.3, -336, 304, z, z + 38, "slidedark")


def open_foot(o):
    """The end panel is a folded sheet, open at the foot; the closed model shuts it, unseen, right across the hollow."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    low = min(v.co.z for v in bm.verts)
    bmesh.ops.delete(
        bm,
        geom=[f for f in bm.faces if abs(f.normal.z) > 0.9 and max(v.co.z for v in f.verts) < low + 0.5],
        context="FACES_ONLY",
    )
    bm.to_mesh(o.data)
    bm.free()


def open_kit(a, arts):
    m = pdp1170.materials(a)
    sheet = pl.material("pdpin", "#ffffff", 0.5, tex=f"{a}/pdp1170_inside.png", shine=f"{a}/pdp1170_inside_shine.png")
    uv, rects = arts["in_uv"], arts["in"]
    unit, lids, doors, ends = pdp1170.units(m, arts)
    live.unmark(o for obs in unit.values() for o in obs)
    # stand-ins go; so do the thin sheets that close the sides of the empty racks
    gone = [o for obs in unit.values() for o in obs if o.name.startswith(("fill_", "side", "rl_lid"))]
    unit = {n: [o for o in obs if o not in gone] for n, obs in unit.items()}
    for o in gone:  # left in the scene they would shade the baked maps
        bpy.data.objects.remove(o)
    for o in (o for e in ends for o in e if o.name.startswith("end") and "cap" not in o.name):
        open_foot(o)
    paint = {"p_" + n: c for n, c in arts["plain"].items()}
    plain = {n: uv[n] for n in ("steel", "void")}
    for g in (*unit.values(), *lids, *doors, *ends):
        swatch(g, paint, m["paint"])
        swatch(g, plain, sheet)

    def mk(name, *draw):
        k = pb.Kit(uv, rects)
        for d in draw:
            d(k)
        return place([k.make("bits_" + name, sheet)], (0, 0, 0))

    rng = random.Random(1170)

    def modules(k):
        for n in lay.HEX:
            pb.hexboard(pb.cpu_slot(k, n), rng, "high" if n % 3 else "three")
        for item in lay.SHORT:
            pb.short(pb.cpu_slot(k, item[0]), item, rng)
        pb.rest(k)

    def disk(k):
        pb.disk_board(pb.cpu_slot(k, lay.OUT["disk"]), rng)

    def processor(k):
        kb.module(pb.cpu_slot(k, lay.OUT["processor"]), "M8123")

    def cache(k):
        kb.module(pb.cpu_slot(k, lay.OUT["cache"]), "M8142")

    def bus(k):
        pb.short(pb.cpu_slot(k, lay.BUS[0]), lay.BUS, rng)

    def supplies(k):
        for u, names in lay.FILLED.items():
            pp.supply(k, u)
            for n in names:
                if (u, n) != ("upper", "C"):
                    pp.regulator(k, u, n)
                    pp.plug(k, u, n)
        pp.meter(k)

    P, up, H = op.Part, op.move, op.hinge
    z, x = (0, 0, 1), pr.LEFT[1]
    out = (0, -lay.TRAVEL, 0)
    y = pr.REAR + 21
    t = lay.RL_TRAVEL
    parts = [
        P("frame", "Racks", [*unit["frame"], *unit["blank_mid"], *unit["blank_top"], *unit["blank_cpu"], *lids[0], *lids[1], *mk("rails", fixed_slides)], ao=(2048, 2048), note="Two DEC H960 racks. The right one holds the processor."),
        P("drives", "DECtape and disk drives", [*unit["tu56"], *unit["rl02_2"], *unit["rl02_0"], *mk("bodies", pp.rl_rears)], ao=(2048, 1024), note="TU56 DECtape and two RL02 disk drives."),
        P("panel_door_left", "Left rear door", doors[0], [H(1, (-pr.PITCH + 9, y, 900), z, 100)], ao=(1024, 1024), note="Opens the rear of the left rack."),
        P("panel_door_right", "Right rear door", doors[1], [H(1, (x + 9, y, 900), z, 100)], ao=(1024, 1024), note="Opens the rear of the right rack, which holds the processor."),
        P("panel_end_left", "Left end panel", ends[0], [up(2, (0, 0, 25), (0, 0.2)), up(2, (-420, 0, 0), (0.2, 0.9)), up(2, (0, 0, -25), (0.9, 1))], ao=(512, 512), note="It hangs on hooks on the side of the rack."),
        P("panel_end_right", "Right end panel", ends[1], [up(2, (0, 0, 25), (0, 0.2)), up(2, (420, 0, 0), (0.2, 0.9)), up(2, (0, 0, -25), (0.9, 1))], ao=(512, 512), note="It hangs on hooks on the side of the rack."),
        P("slides", "Slides", mk("slides", lambda k: pb.slide(k, -1, 1), lambda k: pb.slide(k, 1, 1)), [up(3, (0, -lay.TRAVEL / 2, 0))], note="Three lengths a side carry the drawer clear of the rack."),
        P("drawer", "Processor drawer", mk("drawer", pb.cage, pb.fans, pb.bridge, pb.rear_plate, console_cables, lambda k: pb.slide(k, -1, 2), lambda k: pb.slide(k, 1, 2)), [up(3, out)], ao=(2048, 1024), mates=("modules",), note="44 slots. Slot 1 is at the front, slot 44 at the rear."),
        P("wire_side", "Backplane and power harness", mk("wires", lambda k: pb.wire_side(k, rects)), parent="drawer", note="The slots are joined by thousands of wrapped wires."),
        P("modules", "Processor, cache and controller modules", mk("modules", modules), parent="drawer", note="Slots 6 to 22 hold the KB11-C processor, memory management and the cache; 24 to 27 an RH70 controller."),
        P("panel_modules", "Module cover", mk("label", pb.label_cover), [up(4, (0, 0, 230), (0.25, 1))], parent="drawer", note="Its label tells which module belongs in which slot."),
        P("panel_fans", "Fan guard", mk("hood", pb.hood), [up(4, (0, 0, 120), (0, 0.7))], parent="drawer", ao=(512, 512), note="Slotted black hood over five fans."),
        P("console", "Operator's console", unit["console"], [up(5, (0, -240, 0), (0.3, 1))], parent="drawer", ao=(1024, 1024), note="Switches set an address or data word; the lamps show what the processor does."),
        P("panel_cover", "Black covers", [*unit["cover"], *unit["loops"]], [up(5, (0, -150, 0), (0, 0.6))], parent="drawer", ao=(512, 512), note="They close the front of the processor drawer round the console."),
        P("card_processor", "Processor module M8123", mk("kb11", processor), [up(6, (-244, 0, 0), (0, 0.6))], parent="drawer", note="Slot 9, RAC: ROM and control of the KB11-C processor. About 120 chips."),
        P("card_cache", "Cache control module M8142", mk("ccb", cache), [up(6, (-244, 0, 0), (0.1, 0.7))], parent="drawer", note="Slot 17, CCB: decides whether a word comes from the cache or from core memory."),
        P("card_bus", "Controller module M8153", mk("bct", bus), [up(6, (-120, 0, 0), (0.2, 0.8))], parent="drawer", note="Slot 27, BCT, part of the RH70 controller."),
        P("card_disk", "Disk controller M7762", mk("rl11", disk), [up(6, (-244, 0, 0), (0.4, 1))], parent="drawer", note="RL11, the controller of the RL02 drives, in a slot for small peripherals."),
        P("supplies", "Power supplies H7420", mk("supplies", supplies), ao=(1024, 1024), note="One above the other beside the drawer, with their H744 regulators: 5 volts, 25 amperes each."),
        P("regulator", "Regulator H744", mk("reg", lambda k: pp.regulator(k, "upper", "C")), [up(7, (-200, 0, 0), (0.38, 1))], ao=(512, 512), note="Regulator C feeds slots 10 to 15."),
        P("plug_regulator", "Regulator plug", mk("plug", lambda k: pp.plug(k, "upper", "C")), [up(7, (0, -14, 0), (0, 0.12)), H(7, (400, lay.reg_y("upper", "C") - 26, lay.PSU_Z["upper"] + 224), (1, 0, 0), -30, (0.1, 0.35))], note="Eight pins: the alternating current comes in and 5 volts goes out here."),
        P("control", "Power control 861", mk("control", pp.control), ao=(512, 512), note="Takes the mains and switches the outlets of the whole rack."),
        P("panel_blank_low", "Lowest blank panel", unit["blank_low"], [up(8, (0, -110, 0), (0, 0.15)), up(8, (-590, 0, 0), (0.15, 0.35))], ao=(512, 256), note="The memory frame stands behind it here."),
        P("memory", "Memory frame MJ11", mk("mj", pp.mj_frame), [up(8, (0, -lay.MJ_TRAVEL, 0), (0.35, 0.65))], ao=(1024, 1024), mates=("memory_modules",), note="Core memory behind the cache. Its place in this rack is an assumption."),
        P("memory_modules", "Core memory modules", mk("mjcards", lambda k: pp.mj_modules(k, rng)), parent="memory", note="Eight stacks of three modules, control and transceiver in the middle."),
        P("panel_memory", "Memory frame cover", mk("mjcover", pp.mj_cover), [up(8, (0, -115, 0), (0.65, 0.78)), up(8, (0, 0, 14), (0.78, 0.82)), up(8, (-435, 0, 0), (0.82, 1))], parent="memory", ao=(512, 512), note="Covers the core memory modules."),
        P("drive", "Disk drive RL02", [*unit["rl02_1"], *mk("rl", pp.rl_body)], [up(9, (0, -t, 0), (0, 0.6))], ao=(1024, 1024), note="Takes one cartridge of 10.4 megabytes, loaded from above."),
        P("panel_drive", "Cartridge cover", mk("rllid", pp.rl_lid), [H(9, (-260, lay.RL_HINGE, lay.RL[5]), (1, 0, 0), -70, (0.65, 1))], parent="drive", ao=(512, 512), note="It is lifted to load a cartridge."),
    ]  # fmt: skip
    cables = [
        {"wires": ["#6a6a6a"] * 10, "r": 0.7, "a": op.end("console", (230, -352, 742), (0, 1, 0), (1.4, 0, 0)), "b": op.end("drawer", (230, -314, 742), (0, -1, 0), (1.4, 0, 0))},
        {"wires": ["#1b1b1d"] * 2, "r": 9, "a": op.end("drawer", (350, 278, 838), (0, 1, 0), (20, 0, 0)), "b": op.end("supplies", (426, 200, 708), (0, 0, 1), (20, 0, 0))},
        {"wires": ["#96969e"] * 14, "r": 2, "a": op.end("drawer", (105, 288, 374), (0, 0, -1), (4.6, 0, 0)), "b": op.end("control", (105, 338, 226), (0, 0, 1), (4.6, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["racks", "console"], "cables": cables, "at": (0, 0, 0)}
