"""How the PDP-7 comes apart. Only the left bay (bay 1: core memory and processor) opens, because DEC's manual and photographs prove what
stands in it; the console bay, the right-hand bay and the Teletype stay closed. Sources and estimates: pdp7.sources.md, "Inside"."""

import openable as op
import pipeline as pl
from machines import pdp7_inside as inn
from machines import pdp7_inside_layout as lay
from machines import pdp7_inside_units as units

STEPS = (
    "Open the front doors of the left bay",
    "Take the end panel off",
    "Open the rear doors",
    "Swing out the plenum door with its power supplies",
    "Draw out four modules",
    "Turn the accumulator module to its parts",
    "Turn it over to its wiring",
    "Draw out a core memory stack",
    "Take out the fan and the air filter",
)
OPENS = {"panel_front_left_l", "panel_front_left_r", "panel_end_left", "panel_rear_a_l", "panel_rear_a_r"}
GRID = 64  # the closed parts are rounded to 1/64 mm: nothing to see, and it packs better


def open_kit(a, arts, build):
    kit = build(a, arts)
    turn = {n: (p["pivot"], p.get("deg")) for n, p in kit["panels"].items()}
    for ob in kit["groups"]["front"]:
        if ob.name.startswith("fill_"):  # the back of the reader's niche stays, or one would look into the empty bay
            ob.name = "niche_back"
    kit["groups"]["paper"] = [kit.pop("glass")]
    got = op.closed(kit, "cabinet", "front", "table", "teletype", "paper")
    got["teletype"] += got.pop("paper")
    for obs in got.values():
        for ob in obs:
            for v in ob.data.vertices:
                v.co = [round(c * GRID) / GRID for c in v.co]
    still = {g: [] for g in ("cabinet", "front", "table", "teletype")}
    for n, obs in got.items():
        if n not in OPENS:
            still[n if n in still else kit["panels"][n]["of"]] += obs
    mat = pl.material("p7_inside", "#ffffff", 0.55, tex=f"{a}/pdp7_inside.png", shine=f"{a}/pdp7_inside_shine.png")

    def make(name, *draw):
        k = inn.Kit(arts)
        for f in draw:
            f(k)
        return k.done(name, mat)

    P, move = op.Part, op.move

    def leaf(name, step, span=(0, 1), deg=None):
        at, own = turn[name]
        return op.hinge(step, at, (0, 0, 1), deg or own, span)

    def one(name):
        row, n = lay.DRAWN[name]
        p, low, types = lay.PROCESSOR[row]
        return make(name, lambda k: inn.module(k, n, lay.row_z(p, low), types[n - 1]))

    skip = set(lay.DRAWN.values())
    p, n = lay.SHOWN
    mid = (lay.slot(n), lay.BOARD_Y + 72, lay.panel_top(p) - lay.PANEL / 2)
    second, first = lay.STACK_X
    hang = ((lay.DX0, lay.DOOR_Y, 900), (0, 0, 1), 95)
    end = {"parent": "plenum_door"}
    panel = (0, 3, 4, 5, 6, 7, 8, 9)
    parts = [
        P("cabinet", "Cabinet", still["cabinet"], ao=(1024, 1024), note="Three bays of steel. The right-hand bay and the bay of the console stay closed: what stands in them on this machine is not proven by a picture."),
        P("front_panels", "Console, tape reader, punch and DECtape", still["front"], ao=(1024, 1024), note="The operator's switches and lamps, the paper tape units and two DECtape units, which were an option."),
        P("table", "Table", still["table"], ao=(512, 512), note="The operator's desk. How it is built underneath is an estimate."),
        P("teletype", "Teletype Model 33 KSR", still["teletype"], ao=(512, 512), note="Keyboard and printer in one. This model has no paper tape unit of its own."),
        P("panel_front_left", "Front door, left leaf", got["panel_front_left_l"], [leaf("panel_front_left_l", 1)], ao=(256, 256), note="Held by a magnetic catch."),
        P("panel_front_right", "Front door, right leaf", got["panel_front_left_r"], [leaf("panel_front_left_r", 1)], ao=(256, 256), note="The table stops it half way."),
        P("panel_end", "End panel", got["panel_end_left"], [move(2, (-420, 0, 0), (0, 0.45)), move(2, (0, 1000, 0), (0.45, 1))], ao=(256, 256), note="Closes the left end of the cabinet."),
        P("panel_rear_left", "Rear door, outer leaf", got["panel_rear_a_l"], [leaf("panel_rear_a_l", 3, deg=(1 if turn["panel_rear_a_l"][1] > 0 else -1) * 112)], ao=(256, 256), note="One of the two leaves behind the left bay. Its shape is an estimate."),
        P("panel_rear_right", "Rear door, inner leaf", got["panel_rear_a_r"], [leaf("panel_rear_a_r", 3, deg=(1 if turn["panel_rear_a_r"][1] > 0 else -1) * 140)], ao=(256, 256), note="One of the two leaves behind the left bay. Its shape is an estimate."),
        P("wiring", "Wiring side of the logic", make("wiring", lambda k: inn.panels(k, panel), inn.buses, inn.loose), note="Each mounting panel holds two rows of 32 modules. The front doors open on the wiring, the modules are plugged in from behind. The four switches at the left put a row on the marginal check voltage."),
        P("memory_modules", "Modules of the core memory", make("memory_modules", lambda k: inn.rows(k, lay.MEMORY)), note="Drivers, sense amplifiers and selectors for 8192 words of 18 bits. The G series has green handles."),
        P("processor_modules", "Modules of the processor", make("processor_modules", lambda k: inn.rows(k, lay.PROCESSOR, skip), lambda k: inn.wide(k, {lay.SHOWN})), note="Some 300 FLIP CHIP modules in the places of DEC's own module map. The colour of a handle tells the series: blue is B, red is R, white is W."),
        P("cable_flat", "Flat cables", make("cables", inn.cables), note="They join the processor to the console, the memory and the input and output bay."),
        P("memory_frame", "Memory frame", make("memory_frame", units.memory_frame, lambda k: units.matrix(k, first), lambda k: units.matrix(k, second), lambda k: units.stack(k, second)), note="Two stacks side by side, each between four selector boards."),
        P("memory_stack", "Core memory stack, 4096 words", make("memory_stack", lambda k: units.stack(k, first)), [move(8, (0, 760, 0))], note="Eighteen planes of 64 by 64 ferrite cores, in an aluminium housing of 5 3/4 by 5 3/8 by 5 3/16 inches that is bolted from two halves."),
        P("module_b210", "Accumulator module B210", make("b210", lambda k: inn.b210(k, n)), [move(5, (0, 850, 0), (0, 0.7)), move(5, (110, 0, 330), (0.7, 1)), op.hinge(6, mid, (0, 0, 1), -90), op.hinge(7, mid, (0, 0, 1), -180)], note="One bit of the accumulator with its adder, on a board two rows high. The processor has nineteen of them."),
        P("module_r603", "Module R603", one("module_r603"), [move(5, (0, 95, 0), (0.2, 0.7))], note="Red handle: R series."),
        P("module_w640", "Pulse amplifier W640", one("module_w640"), [move(5, (0, 95, 0), (0.3, 0.8))], note="White handle: W series. Three pulse amplifiers."),
        P("module_b115", "Diode gate B115", one("module_b115"), [move(5, (0, 95, 0), (0.4, 0.9))], note="Blue handle: B series, the fastest logic of the machine."),
        P("plenum_door", "Plenum door", make("door", units.door), [op.hinge(4, *hang)], ao=(512, 512), note="It closes the bay behind the modules, so that the air of the fan rises past them, and carries the power supplies on its inner side."),
        P("psu_728_a", "Upper power supply 728", make("psu_a", lambda k: units.supply_728(k, *lay.REAR["728a"])), **end, note="Plus 10 and minus 15 volts for the logic, from six capacitors of 35 000 microfarads."),
        P("psu_728_b", "Lower power supply 728", make("psu_b", lambda k: units.supply_728(k, *lay.REAR["728b"])), **end, note="The same supply again; the two share the load of the logic."),
        P("psu_739", "Memory power supply 739", make("psu_c", lambda k: units.supply_739(k, *lay.REAR["739"])), **end, note="Two floating supplies: one for the read and write currents, one for the inhibit current."),
        P("psu_relay", "Relay panel of the 739", make("psu_d", lambda k: units.relays(k, *lay.REAR["relay"])), **end, note="It switches the memory on some seconds after the logic."),
        P("power_channel", "Power channel", make("channel", units.channel, units.floor), note="Orange and green carry the marginal check voltages, red plus 10 volts, black ground, blue minus 15 volts."),
        P("fan", "Fan", make("fan", units.fan), [move(9, (0, 640, 0), (0, 0.7))], note="Two knurled screws hold it."),
        P("air_filter", "Air filter", make("air_filter", units.air_filter), [move(9, (0, 560, 0), (0.3, 1))], note="It was washed in soapy water and sprayed with oil."),
    ]  # fmt: skip
    xs = lay.DX0 + 36
    y = lay.DOOR_Y - 16 - 122
    top = lay.CHANNEL[3]
    cables = []
    for i, (part, name) in enumerate((("psu_728_a", "728a"), ("psu_728_b", "728b"))):
        z = sum(lay.REAR[name]) / 2 - 2
        cables.append({"wires": ["#2c4a9c", "#d4b430", "#b02220"], "r": 1.7, "reach": [60, 150],
                       "a": op.end(part, (xs + 26, y - 6, z), (0, -0.5, -1), (26, 0, 0)),
                       "b": op.end("power_channel", (lay.RX0 + 90 + i * 40, 346, top), (0, 0.3, 1), (7, 0, 0))})  # fmt: skip
    cables.append({"wires": ["#e0dcd0", "#b02220"], "r": 1.9, "reach": [60, 120],
                   "a": op.end("psu_739", (lay.DX0 + 36, y - 20, 470), (0, -0.5, -1), (7, 0, 0)),
                   "b": op.end("power_channel", (lay.RX0 + 190, 356, top), (0, 0.3, 1), (7, 0, 0))})  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["cabinet", "front", "table", "teletype", "paper"],
        "cables": cables,
        "at": (0, 0, 0),
    }
