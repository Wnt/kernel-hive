"""Tape unit 3 as separate parts with their motions.

The CE reference manual 223-6988 shows the units with the door open and the covers off. The way each part comes out is ESTIMATE, and so is the
order. The left cover slides out to the rear, because the next unit stands close beside it.
"""

import openable as op
from machines import tape_ibm7094_case as case
from machines import tape_ibm7094_inside as inside
from machines.ibm7094_kit import swatch
from machines.vt100_open import share

STEPS = (
    "Slide the window down",
    "Open the front door",
    "Take both reels off their hubs",
    "Take the blue cover off",
    "Take the read preamplifiers out",
    "Draw the tape transport forward",
    "Open the rear door and take it off",
    "Swing the logic gate out",
    "Take the right cover off, slide the left one out to the rear",
    "Draw out the vacuum pumps and the motor control box",
    "Draw the power supplies out to the rear",
    "Lift the top cover and the fan",
    "Draw the motors and clutches back from the deck",
)


def kit(a, arts, closed):
    m, sort = {}, {}
    for o in closed["drive_3"]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
        sort.setdefault(o["part"], []).append(o)
    mat = m["print"] = m["tape_ibm7094_print"]
    cx = 750
    new = {
        "clutch_l": inside.clutch(arts, mat, cx, -1), "clutch_r": inside.clutch(arts, mat, cx, 1), "cap_l": inside.capstan(arts, mat, cx, -1), "cap_r": inside.capstan(arts, mat, cx, 1),
        "rewind": inside.rewind(arts, mat, cx), "fan": inside.fan(arts, mat, cx), "supply": inside.supply(arts, mat, cx), "box": inside.control_box(arts, mat, cx),
        "logic": inside.logic(arts, mat, cx), "preamp": inside.preamp(arts, mat, cx),
    }  # fmt: skip
    new["pump_a"], new["pump_b"] = inside.pumps(arts, mat, cx)
    mine = [o for v in new.values() for o in v]
    swatch(mine, arts, m)
    share(closed["drive_3"], mine)
    P, mv = op.Part, op.move
    Z = (0, 0, 1)
    W, F = case.W, case.F
    big, mid = (1024, 1024), (512, 512)
    guess = "Its size is our estimate."
    parts = [
        P("frame", "Frame on casters", sort["frame"], ao=big, note="A welded frame. The tape transport hangs in it on three shock mounts."),
        P("door", "Front door", sort["door"], [op.hinge(2, (cx + W - 4, F + 36, 900), Z, 88)], ao=big, note="The clear middle shows the tape loops in the vacuum columns."),
        P("window", "Sliding window", sort["window"], [mv(1, (0, 0, -case.WINDOW))], parent="door",
          note="The operator pushes it down to change a reel. A spring drum balances its weight."),
        P("panel", "Operator's panel", sort["panel"], ao=mid,
          note="The wheel at the left sets the address of the unit. Five keys work the unit by hand. The lamps tell its state to the operator."),
        P("reel_file", "File reel", sort["reel_file"], [mv(3, (0, -430, 0))], note="The reel that is brought from the library, 10 1/2 inches across, with up to 2400 feet of half-inch tape."),
        P("reel_machine", "Machine reel", sort["reel_machine"], [mv(3, (0, -330, 0))], note="It stays on the unit and takes the tape up."),
        P("blue_cover", "Cover of the preamplifiers", sort["blue_cover"], [mv(4, (0, -500, 0))], ao=mid, note="The blue strip between the two vacuum columns."),
        P("transport", "Tape transport", sort["transport"], [mv(6, (0, -230, 0))], ao=big,
          note="Deck, rollers, head and vacuum columns. A vacuum pulls a loop of tape down in each column, so that the tape at the head can start in a few thousandths of a second while the heavy reels follow later."),
        P("hubs", "Reel hubs", [*sort["hub_file"], *sort["hub_machine"]], parent="transport", note="A turn of the square latch locks the reel."),
        P("service", "Service panels and column switches", sort["service"], parent="transport", ao=mid,
          note="Vacuum switches at the sides of the columns feel where the loop is and tell the clutches to wind or unwind. The panels are for the customer engineer."),
        P("preamp", "Read preamplifiers", new["preamp"], [mv(5, (0, -130, 0))], parent="transport", note="They strengthen the weak signals of the seven tracks close to the head."),
        P("clutch_left", "Reel clutch, file reel", new["clutch_l"], [mv(13, (0, 95, 0))], parent="transport",
          note=f"Magnetic clutches join the reel to one of two belts that run in opposite directions, or stop it. {guess}"),
        P("clutch_right", "Reel clutch, machine reel", new["clutch_r"], [mv(13, (0, 95, 0))], parent="transport", note=guess),
        P("capstan_left", "Capstan motor, left", new["cap_l"], [mv(13, (0, 170, 0))], parent="transport", note=f"One capstan pulls the tape forward, the other backward. {guess}"),
        P("capstan_right", "Capstan motor, right", new["cap_r"], [mv(13, (0, 170, 0))], parent="transport", note=f"The motors run all the time; a small roller presses the tape against the capstan. {guess}"),
        P("rewind", "High-speed rewind motor", new["rewind"], [mv(13, (0, 230, 0))], parent="transport", note=f"It rewinds a long tape with the tape lifted out of the columns. {guess}"),
        P("rear_door", "Rear covers", sort["rear_door"], [mv(7, (0, 520, 0), (0, 0.5)), mv(7, (820, 0, 0), (0.5, 1))], ao=mid, note="No photo of ours shows the rear, so its look is our estimate."),
        P("logic", "Rear logic gate", new["logic"], [op.hinge(8, (cx - 330, 346, 1240), Z, 86)], ao=mid, note=f"Plug-in cards with transistors run the unit. {guess}"),
        P("side_right", "Right side cover", sort["side_right"], [mv(9, (860, 0, 0))], ao=mid, note="A plain cover."),
        P("side_left", "Left side cover", sort["side_left"], [mv(9, (0, 1150, 0))], ao=mid, note="A plain cover. Units often stood close together in a row."),
        P("pump_front", "Vacuum pump, front", new["pump_a"], [mv(10, (330, 0, 0))], note=f"It draws the air from the columns below the tape loops. {guess}"),
        P("pump_rear", "Vacuum pump, rear", new["pump_b"], [mv(10, (330, 0, 0))], note=guess),
        P("control_box", "Motor control box", new["box"], [mv(10, (330, 0, 0))], ao=mid, note=f"Relays and circuit breakers of the motors. {guess}"),
        P("supply", "Power supplies", new["supply"], [mv(11, (0, 700, 0))], ao=big, note=f"Three shelves with transformers, capacitors and terminal boards. {guess}"),
        P("top", "Top cover", sort["top"], [mv(12, (0, 0, 420))], ao=mid, note="It lifts straight up."),
        P("fan", "Circulating fan", new["fan"], [mv(12, (0, 0, 250))], note=f"It moves the air in the upper part. {guess}"),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["drive_3"], "at": (0, 0, 0)}
