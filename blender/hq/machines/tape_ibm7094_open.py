"""Tape unit 3 as separate parts with their motions.

The CE reference manual 223-6988 shows the unit from all four sides with its covers off (figures 17 to 20), and the logic gate and the motor
control box open. The gate is hinged at the right post, the box at its foot. The order and how far each part travels are ESTIMATE. The left
cover slides out to the rear, because the next unit stands close beside it.
"""

import openable as op
from machines import ibm7094_kit as kits
from machines import tape_ibm7094_case as case
from machines import tape_ibm7094_foot as foot
from machines import tape_ibm7094_gate as gate
from machines import tape_ibm7094_power as power
from machines import tape_ibm7094_rear as rear
from machines import tape_ibm7094_works as works
from machines.vt100_open import share

STEPS = (
    "Slide the window down",
    "Open the front door",
    "Take both reels off their hubs",
    "Take the blue cover off and open the glass doors of the columns",
    "Take the read amplifiers out",
    "Draw the tape transport forward",
    "Take the rear cover off and unplug the signal cable",
    "Swing the logic gate out and draw a card",
    "Take the side covers off",
    "Draw out the vacuum pumps, the connectors and the motor control box, and drop its cover",
    "Draw the power supplies out to the rear",
    "Lift the top cover, the fan and the blower",
    "Draw the motors, the belts and the clutches back from the deck",
)


def clear_rail(obs):
    """The closed model has a side rail at 700 mm that no figure shows: it is hidden there and is left out here."""
    import bmesh

    for o in obs:
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[v for v in b.verts if 699 < v.co.z < 726], context="VERTS")
        b.to_mesh(o.data)
        b.free()


def kit(a, arts, closed):
    sort, glass = {}, None
    for o in closed["drive_3"]:
        for q in o.data.materials:
            if q and q.name.startswith("tape_ibm7094_glass"):
                glass = q
        sort.setdefault(o["part"], []).append(o)
    art, mat = arts["in"], kits.print_material(a, "tape_ibm7094_in")
    cx = 750
    clear_rail(sort["frame"])
    lead_file, loops, lead_machine = sort["tape"]
    doors = rear.column_doors(art, mat, glass, cx)
    new = {
        "clutch_l": works.clutch(art, mat, cx, -1), "clutch_r": works.clutch(art, mat, cx, 1), "cap_l": works.capstan(art, mat, cx, -1), "cap_r": works.capstan(art, mat, cx, 1),
        "rewind": works.rewind(art, mat, cx), "fan": rear.fan(art, mat, cx), "forward": works.drive_motor(art, mat, cx, 1), "backward": works.drive_motor(art, mat, cx, -1),
        "belts": works.belts(art, mat, cx), "casting": rear.casting(art, mat, cx), "harness": rear.harness(art, mat, cx), "col_l": doors[-1], "col_r": doors[1],
        "supply": power.supply(art, mat, cx), "supply_low": power.supply_low(art, mat, cx), "box": power.control_box(art, mat, cx), "cover": power.box_cover(art, mat, cx), "raceway": power.raceway(art, mat, cx),
        "pump_a": foot.pump(art, mat, cx, True), "pump_b": foot.pump(art, mat, cx, False), "connectors": foot.connectors(art, mat, cx), "cable": foot.signal_cable(art, mat, cx),
        "plate_l": foot.side_plate(art, mat, cx, -1), "plate_r": foot.side_plate(art, mat, cx, 1), "rail": foot.rail(art, mat, cx), "take_up": rear.take_up(art, mat, cx), "frame": foot.frame(art, mat, cx), "logic": gate.gate(art, mat, cx), "card": gate.card(art, mat, cx), "preamp": gate.preamp(art, mat, cx),
    }  # fmt: skip
    share(closed["drive_3"], [o for v in new.values() for o in v])
    P, mv = op.Part, op.move
    Z = (0, 0, 1)
    W, F = case.W, case.F
    big, mid = (1024, 1024), (512, 512)
    back = [mv(13, (0, 75, 0), (0.45, 1))]
    parts = [
        P("frame", "Frame on casters", [*sort["frame"], *new["frame"]], ao=big, note="A welded frame. The tape transport hangs in it on three shock mounts."),
        P("door", "Front door", sort["door"], [op.hinge(2, (cx + W - 4, F + 36, 900), Z, 88)], ao=big, note="The clear middle shows the tape loops in the vacuum columns."),
        P("window", "Sliding window", sort["window"], [mv(1, (0, 0, -case.WINDOW))], parent="door",
          note="The operator pushes it down to change a reel. A spring drum balances its weight."),
        P("panel", "Operator's panel", sort["panel"], ao=mid,
          note="The wheel at the left sets the address of the unit. Five keys work the unit by hand. The lamps tell its state to the operator."),
        P("reel_file", "File reel", [*sort["reel_file"], lead_file], [mv(3, (0, -430, 0))], note="The reel that is brought from the library, 10 1/2 inches across, with up to 2400 feet of half-inch tape."),
        P("reel_machine", "Machine reel", [*sort["reel_machine"], lead_machine], [mv(3, (0, -330, 0))], note="It stays on the unit and takes the tape up."),
        P("blue_cover", "Cover of the read amplifiers", sort["blue_cover"], [mv(4, (0, -500, 0), (0, 0.4)), mv(4, (-430, 0, 0), (0.4, 0.7))], ao=mid, note="The blue strip between the two vacuum columns."),
        P("transport", "Tape transport", [*sort["transport"], loops], [mv(6, (0, -230, 0))], ao=big,
          note="Deck, rollers, head and vacuum columns. A vacuum pulls a loop of tape down in each column, so that the tape at the head can start in a few thousandths of a second while the heavy reels follow later."),
        P("hubs", "Reel hubs", [*sort["hub_file"], *sort["hub_machine"]], parent="transport", note="A turn of the square latch locks the reel."),
        P("column_door_left", "Glass door, left column", new["col_l"], [op.hinge(4, (cx - 201, case.DECK - 50, 700), Z, -95, span=(0.4, 1))], parent="transport", ao=mid, note="It closes the column airtight, so that the vacuum can hold the loop."),
        P("column_door_right", "Glass door, right column", new["col_r"], [op.hinge(4, (cx + 201, case.DECK - 50, 700), Z, 95, span=(0.4, 1))], parent="transport", ao=mid, note="It opens for cleaning the column."),
        P("service", "Service panels and column switches", sort["service"], parent="transport", ao=mid,
          note="Vacuum switches at the sides of the columns feel where the loop is and tell the clutches to wind or unwind. The panels are for the customer engineer."),
        P("preamp", "Read amplifiers", new["preamp"], [mv(5, (0, -130, 0))], parent="transport", ao=mid, note="One card for each of the seven tracks strengthens the weak signal close to the head."),
        P("casting", "Castings and worm shaft", new["casting"], parent="transport", ao=mid, note="The rear of the transport. The worm shaft turns both reels slowly to wind the tape out of the columns before the unit unloads."),
        P("take_up", "Take-up motor", new["take_up"], [mv(13, (0, 300, 0), (0, 0.4))], parent="transport", ao=mid, note="It turns the worm shaft."),
        P("harness", "Wiring of the transport", new["harness"], back, parent="transport", ao=mid, note="Laced looms carry power to the motors and signals to the gate."),
        P("clutch_left", "Reel clutches, file reel", new["clutch_l"], back, parent="transport", ao=mid,
          note="Three magnetic clutches on one shaft: forward, backward and brake. Current in a coil stiffens a mixture of iron powder and graphite, and the reel turns with the pulley."),
        P("clutch_right", "Reel clutches, machine reel", new["clutch_r"], back, parent="transport", ao=mid, note="The disc at the end of the shaft is an eddy current switch. It feels how fast the reel turns."),
        P("belts", "V-belts", new["belts"], back, parent="transport", note="Each motor drives a pulley of both reels, so that two belts cross behind the deck. They run all the time."),
        P("motor_forward", "Forward motor", new["forward"], back, parent="transport", ao=mid, note="A quarter-horsepower motor, 1140 turns a minute."),
        P("motor_backward", "Backward motor", new["backward"], back, parent="transport", ao=mid, note="It turns the other way."),
        P("capstan_left", "Capstan motor, left", new["cap_l"], [mv(13, (0, 210, 0), (0.42, 0.75))], parent="transport", ao=mid, note="One capstan pulls the tape forward, the other backward."),
        P("capstan_right", "Capstan motor, right", new["cap_r"], [mv(13, (0, 210, 0), (0.42, 0.75))], parent="transport", ao=mid, note="The motors run all the time; a small roller presses the tape against the capstan."),
        P("rewind", "High-speed rewind motor", new["rewind"], [mv(13, (0, 300, 0), (0, 0.4))], parent="transport", ao=mid, note="It rewinds a long tape with the tape lifted out of the columns."),
        P("rear_door", "Rear covers", [*sort["rear_door"], *new["rail"]], [mv(7, (0, 520, 0), (0, 0.5)), mv(7, (820, 0, 0), (0.5, 1))], ao=mid, note="No photo of ours shows them, so their look is our estimate."),
        P("logic", "Rear logic gate", new["logic"], [op.hinge(8, (cx + 262, 338, 1240), Z, -88)], ao=big, note="Ten rows of plug-in cards with transistors. The pins at the back are joined with wrapped wires. Under it are the customer engineer's switches and two small fans."),
        P("sms_card", "SMS card", new["card"], [mv(8, (0, -190, 0), (0.6, 1))], parent="logic", ao=mid, note="One card of IBM's Standard Modular System, 2 1/2 by 4 1/2 inches, with 16 contacts. All transistor machines of IBM of those years use such cards."),
        P("connectors", "Connectors", new["connectors"], [mv(10, (0, 1010, 0), (0, 0.65))], ao=mid, note="Signals come in and go on to the next tape unit through the two large receptacles. Below them are power, two outlets for test equipment, and two lights."),
        P("signal_cable", "Signal cable", new["cable"], [mv(7, (0, 250, 0), (0.4, 0.7)), mv(7, (330, 0, 0), (0.7, 1))], ao=mid, note="A shoe with a bail locks the thick grey cable to the unit."),
        P("side_right", "Right side cover", [*sort["side_right"], *new["plate_r"]], [mv(9, (860, 0, 0))], ao=mid, note="A plain cover."),
        P("side_left", "Left side cover", [*sort["side_left"], *new["plate_l"]], [mv(9, (-4, 0, 0), (0, 0.05)), mv(9, (0, 1420, 0), (0.05, 0.55)), mv(9, (1260, 0, 0), (0.55, 1))], ao=mid, note="A plain cover. Units often stood close together in a row."),
        P("pump_front", "Vacuum pump, upper", new["pump_a"], [mv(10, (330, 0, 0))], ao=mid, note="It draws the air from the columns below the tape loops."),
        P("pump_rear", "Vacuum pump, lower", new["pump_b"], [mv(10, (330, 0, 0))], ao=mid, note="The two pumps stand one on the other."),
        P("control_box", "Motor control box", new["box"], [mv(10, (0, 760, 0), (0.1, 0.7))], ao=mid, note="Relays, filters, resistors and terminal blocks for the motors and clutches."),
        P("box_cover", "Cover of the control box", new["cover"], [op.hinge(10, (cx, case.D - 95.8, 508), (-1, 0, 0), 100, span=(0.72, 1))], parent="control_box", ao=mid, note="It drops down on its hinge. The AC circuit protectors are on it."),
        P("raceway", "AC raceway", new["raceway"], ao=mid, note="Every motor plugs into it."),
        P(
            "supply",
            "Power supplies",
            new["supply"],
            [mv(11, (0, 700, 0))],
            ao=big,
            note="Above: +140 volts for the clutches, +62, -48 and -7.5. In the middle: 6 and 12 volts for the transistors, with two regulator cards.",
        ),
        P("supply_low", "Ferro-resonant transformer", new["supply_low"], parent="supply", ao=mid, note="It evens out the line voltage for the supplies above."),
        P("top", "Top cover", sort["top"], [mv(12, (0, 0, 420))], ao=mid, note="It lifts straight up."),
        P("fan", "Circulating fan and pressurizing blower", new["fan"], [mv(12, (0, 0, 250))], ao=mid, note="The fan moves the air inside. The blower keeps a slight pressure at the deck, so that dust stays out."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["drive_3"], "at": (0, 0, 0)}
