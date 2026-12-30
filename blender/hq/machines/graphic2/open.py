"""How the GRAPHIC-2 console comes apart, in the order of the manual of DEC's Type 340 (H-340, pages 4-19 to 4-21, removing the tube).
What stood in the cabinet of a Type 343 is not proven: the note of each part says what is an estimate. See sources.md."""

import math

import geo
import openable as op
import pipeline as pl
from machines.graphic2 import desk
from machines.graphic2 import inside as inn
from machines.graphic2 import layout as lay
from machines.pdp7 import inside as dec
from machines.pdp7 import inside_layout as rack

STEPS = (
    "Open the rear doors",
    "Take the side panel off",
    "Swing out the plenum door with its power supply",
    "Take off the front panels",
    "Slide the table out",
    "Draw the tube assembly out",
    "Turn the assembly round",
    "Take off the socket, the shield and the coils",
)
AXIS = (0.0, math.cos(math.radians(lay.TILT)), -math.sin(math.radians(lay.TILT)))  # of the tube, to the rear
ON_PLATE = ("tube_plate", "rim", "knob", "knob_cap")


def round_glass(edge):
    """The border of the picture is a square behind the plate: bring its corners in to the rim of the tube."""
    r1 = 196.0
    back = geo.Matrix.Rotation(math.radians(lay.TILT), 4, "X") @ geo.Matrix.Translation(-geo.Vector(lay.PC))
    there = back.inverted()
    for v in edge.data.vertices:
        p = back @ v.co
        r = math.hypot(p.x, p.z)
        if r > r1:
            q = r1 / r
            v.co = there @ geo.Vector((p.x * q, geo.tube_y(p.x * q, p.z * q, 0, lay.APEX, lay.RADIUS), p.z * q))
    middle, me = there @ geo.Vector((0, lay.APEX + lay.RADIUS, 0)), edge.data
    me.update()
    me.normals_split_custom_set([(me.vertices[lp.vertex_index].co - middle).normalized() for lp in me.loops])


def open_kit(a, arts, build):
    import commodore as cbm

    own = {}
    kit = build(a, arts, own)
    for ob in own.pop("leads"):  # unplugged: they would hang in the air when the table is drawn out
        ob.name = "fill_lead"
    turn = {n: (p["pivot"], p.get("deg")) for n, p in kit["panels"].items()}
    for ob in kit["groups"]["front"]:
        if ob.name.startswith("lead"):
            ob.name = "fill_lead"
    got = op.closed(kit, "cabinet", "front", "desk")
    front = got["front"]
    edge = [o for o in front if o.name.startswith("tube_edge")]
    round_glass(edge[0])
    screws = [o for o in front if o.name.startswith("screw")]
    plate = [o for o in front if o.name.split(".")[0] in ON_PLATE] + screws
    strip = [o for o in front if o not in plate and o not in edge]
    from machines.graphic2 import model as graphic2

    m = graphic2.materials(a)
    mat = pl.material("g2_inside", "#ffffff", 0.5, tex=f"{a}/graphic2_inside.png")

    def make(name, *draw):
        k = dec.Kit(arts)
        for f in draw:
            f(k)
        return [geo.move(ob, (inn.SHIFT, 0, 0)) for ob in k.done(name, mat)]

    def tube(obs):
        cbm.swatch(obs, arts["flat"], m["print"])
        return desk.on_plate(obs)

    glass, label = inn.bulb(m)
    uv, (u0, v0, u1, v1) = label.data.uv_layers["art"].data, arts["danger"]
    for d in uv:
        d.uv = (u0 + (u1 - u0) * d.uv[0], v0 + (v1 - v0) * d.uv[1])
    P, move = op.Part, op.move
    along = lambda d: tuple(q * d for q in AXIS)  # noqa: E731

    def leaf(name, step, deg):
        return op.hinge(step, turn[name][0], (0, 0, 1), deg)

    out = -720.0
    tubes = {"parent": "tube_plate"}
    guess = " What a Type 343 held here is an estimate after the Type 340."
    hang = ((rack.DX0 + inn.SHIFT, rack.DOOR_Y, 900), (0, 0, 1), 95)
    parts = [
        P("cabinet", "Cabinet", got["cabinet"] + strip, ao=(1024, 1024), note="A steel bay of the PDP-7's own kind, 42 inches with its neighbour in DEC's Type 340. It rolls on casters and stands on two pads."),
        P("panel_rear_left", "Rear door, left", got["panel_rear_l"], [leaf("panel_rear_l", 1, 112)], ao=(256, 256), note="Seen from the front. DEC asks for three feet of room behind the bay."),
        P("panel_rear_right", "Rear door, right", got["panel_rear_r"], [leaf("panel_rear_r", 1, -140)], ao=(256, 256), note="Seen from the front."),
        P("panel_end_left", "Side panel, left", got["panel_end_left"], ao=(256, 256), note="It stays on: the computer stands beside it."),
        P("panel_end_right", "Side panel, right", got["panel_end_right"], [move(2, (640, 0, 0), (0, 0.6)), move(2, (0, 500, 0), (0.6, 1))], ao=(256, 256), note="It lifts up and out."),
        P("panel_upper", "Upper front panel", got["panel_upper"], [move(4, (0, -170, 0), (0, 0.35)), move(4, (620, 0, 0), (0.35, 1))], ao=(256, 256), note="Covers the racks of the deflection circuits."),
        P("panel_lower", "Lower front panel", got["panel_lower"], [move(4, (0, -80, 0), (0, 0.35)), move(4, (620, 0, 0), (0.35, 1))], ao=(256, 256), note="Covers the power supplies."),
        P("panel_kick", "Kick plate", got["panel_kick"], [move(4, (0, -80, 0), (0, 0.35)), move(4, (620, 0, 0), (0.35, 1))], ao=(256, 256), note="Bright metal, four screws."),
        P("table", "Table", own["table"], [move(5, (0, -340, 0))], ao=(512, 512), note="Two screws hold it on its bars; then it slides out."),
        P("keyboard", "Keyboard", own["keyboard"], parent="table", ao=(512, 512), note="It sends the whole ASCII code of seven bits. Bell Labs named only that: its shape and the order of its keys are an estimate."),
        P("button_box", "Push buttons", own["button_box"], parent="table", ao=(256, 256), note="Eight buttons. The program can light each of them. The shape of the box is an estimate."),
        P("light_pen", "Light pen", own["light_pen"], parent="table", ao=(256, 256), note="It sees the light of the point being drawn, so the computer knows what the user points at. Shape after DEC's Type 370, its holder an estimate."),
        P("tube_plate", "Tube plate", tube([]) + plate, [move(6, (0, -60, 0), (0, 0.12)), move(6, along(out), (0.12, 1)), op.hinge(7, lay.PC, (0, 0, 1), -80)], ao=(512, 512), note="Leans back 30 degrees. The knob at the lower left sets the gain of the light pen."),
        P("screen", "Screen", got["screen"], [], **tubes, note="Nothing is scanned: a list in the computer's memory sends the beam from dot to dot, and starts again before the dots have faded."),
        P("picture_tube", "Picture tube 16ADP7A", tube([*glass, label]) + edge, **tubes, ao=(512, 512), note="Round, 16 inches, with the P7 phosphor that glows on for a moment. The length is an estimate."),
        P("tube_casting", "Assembly casting", tube(inn.casting(m)), **tubes, ao=(256, 256), note="Carries the tube, the coils and the shield; six screws hold it in the bay."),
        P("coils", "Focus and deflection coils", tube(inn.coils(m)), [move(8, along(262), (0.3, 1))], **tubes, ao=(256, 256), note="They steer and focus the beam. Three bolts hold them to the casting."),
        P("shield", "Magnetic shield", tube(inn.shield(m)), [move(8, along(400), (0.15, 1))], **tubes, ao=(256, 256), note="Keeps other fields away from the beam."),
        P("magnet", "Centering magnet", tube(inn.magnet(m)), [move(8, along(520), (0.05, 1))], **tubes, note="Turning its two handles moves the whole picture."),
        P("tube_socket", "Tube socket", tube(inn.socket(m)), [move(8, along(560), (0, 1))], **tubes, note="Bias and power for the tube."),
        P("rack_logic", "Deflection logic", make("logic", inn.logic, inn.blanks), ao=(512, 512), note="Turns the position from the computer into two voltages. The front shows the wiring, the modules are plugged in from behind." + guess),
        P("rack_amplifier", "Deflection amplifiers", make("amplifier", inn.amplifier), ao=(512, 512), note="Drive the current through the deflection coil." + guess),
        P("mounting_plate", "Component mounting plate", make("mounting", inn.mounting), ao=(256, 256), note="The jacks of the two coils, the transistor of the focus coil and the four resistors that damp the deflection coil."),
        P("psu_770", "Power supply 770", make("low", inn.low_supply), ao=(256, 256), note="Feeds the deflection amplifiers." + guess),
        P("psu_high", "High voltage supply", make("high", inn.high_supply), ao=(256, 256), note="Makes the high voltage that speeds the beam up." + guess),
        P("plenum_door", "Plenum door", make("door", inn.door), [op.hinge(3, *hang)], ao=(512, 512), note="Closes the bay behind the racks, so that the air of the fan rises past them."),
        P("psu_728", "Power supply 728", make("supply", inn.supply), parent="plenum_door", ao=(256, 256), note="Plus 10 and minus 15 volts for the logic."),
        P("fan", "Fan", make("fan", inn.units.fan), ao=(256, 256), note="Blows the air up through the bay. Its place is an estimate after the PDP-7."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["cabinet", "front", "desk", "screen"],
        "cables": [],
        "at": (0, 0, 0),
    }
