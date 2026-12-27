"""The 7110 Instruction Processing Unit as separate parts with their motions.

IBM's plans give the main moves: the four gates slide 34 in to the front, in pairs, and the outer ones then turn 90 degrees; the rear section
with the cable connectors draws out 22 in at the rear (GC22-6706-2, page 49). Covers, blowers and cards: ESTIMATE in order and path.
"""

import openable as op
from machines import cpu_ibm7094_case as case
from machines import cpu_ibm7094_inside as inside
from machines import cpu_ibm7094_rear as back
from machines.ibm7094_kit import print_material, swatch
from machines.vt100_open import share

STEPS = (
    "Lift the control strip off",
    "Draw the left pair of gates out",
    "Draw the right pair of gates out",
    "Turn the outer gates aside",
    "Draw a row of cards",
    "Lift one card out",
    "Take the rear covers off",
    "Draw the rear connector frame out",
    "Swing the two tail gates open",
    "Take the side covers off",
    "Take the top cover and the rear kick plate off",
)


def kit(a, arts, closed):
    sort, m = {}, {}
    for o in closed["frame_2"]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
        n = o["part"]
        if n == "gate_a" and o.name.startswith(("strip", "caps_strip", "lampcap", "legends_strip")):
            n = "strip"
        sort.setdefault(n, []).append(o)
    mat = m["cpu_ibm7094_print"]
    m["print"] = mat
    cx = case.W + 1
    art, gm = arts["in"], print_material(a, "cpu_ibm7094_in")
    row, one = inside.cards(m, arts, mat, cx)
    fans = {i: back.blower(art, gm, cx, i) for i in range(4)}
    tails = {w: back.tail(art, gm, cx, w) for w in (1, -1)}
    tower, power = back.tower(art, gm, cx), back.distribution(art, gm, cx)
    pins = {i: back.pins(art, gm, cx, i) for i in (0, 3)}
    new = [*tower, *power, *(o for d in (tails, pins, fans) for v in d.values() for o in v)]
    share(closed["frame_2"], new)
    mine = [*row, *one]
    swatch(mine, arts, m)
    share(closed["frame_2"], mine)
    P, mv = op.Part, op.move
    Z = (0, 0, 1)
    rear = -case.D + 16 + case.GATE_L  # where the hinge is while the gate is still in
    out, big, mid = (0, -case.SLIDE, 0), (1024, 1024), (512, 512)
    guess = "How it is fastened is our estimate."
    left, right = cx + case.gate_x(0) - 74, cx + case.gate_x(3) + 74
    parts = [
        P("frame", "Frame on casters", sort["frame"], ao=big,
          note="Welded steel, 29 1/2 inches wide, 56 inches deep and 69 inches high. Neighbouring frames are bolted together."),
        P("strip", "Control strip", sort["strip"], [mv(1, (0, -170, 0))], parent="gate_a", ao=(512, 512),
          note="Three pairs of caps. The upper pair is for the power of the frame, and one of its caps is a lamp. The other legends cannot be read in our photos, so those caps are blank."),
        P("gate_a", "Outer left gate", sort["gate_a"], [mv(2, out), op.hinge(4, (left, rear, 900), Z, -90)], ao=big,
          note="A gate holds up to four panels of plug-in cards. This side has the cards, the other side the wires. The two covers belong to the gate and travel with it."),
        P("gate_b", "Inner left gate", sort["gate_b"], [mv(2, out)], ao=big,
          note="Gates come out in pairs, which IBM calls towers, on casters of their own."),
        P("gate_c", "Inner right gate", sort["gate_c"], [mv(3, out)], ao=big, note="The wires are wrapped around square pins by machine. The run of the wires here is not copied from a real gate."),
        P("gate_d", "Outer right gate", sort["gate_d"], [mv(3, out), op.hinge(4, (right, rear, 900), Z, 90)], ao=big,
          note="The outer gates of a pair turn a quarter turn, so that a customer engineer reaches the cards between them."),
        P("fans_left", "Blowers of the left gates", [*fans[0]], parent="gate_a", note="Boxes with filters at the sides blow air up through the cards."),
        P("fans_b", "Blowers of the inner left gate", [*fans[1]], parent="gate_b", note="A thermal switch at the top of each gate cuts the power if the air stops."),
        P("fans_c", "Blowers of the inner right gate", [*fans[2]], parent="gate_c", note="Form and place are our estimate."),
        P("fans_right", "Blowers of the right gate", [*fans[3]], parent="gate_d", note="Form and place are our estimate."),
        P("cards", "Row of SMS cards", row, [mv(5, (190, 0, 0))], parent="gate_a",
          note="Standard Modular System cards, 2 1/2 by 4 1/2 inches with 16 contacts. Each holds a few circuits made of separate transistors. We drew more air between them than there is."),
        P("card", "One SMS card", one, [mv(5, (190, 0, 0)), mv(6, (60, 0, 330))], parent="gate_a",
          note="A faulty card is pulled out and a good one put in its place. The parts on this card show the kind, not one card type."),
        P("rear_covers", "Rear covers", sort["rear"], [mv(7, (0, 420, 0), (0, 0.6)), mv(7, (900, 0, 0), (0.6, 1))], ao=(512, 512), note=guess),
        P("tail", "Rear connector frame", tower, [mv(8, (0, 300, 0))], ao=(512, 512), note="It carries the two tail gates."),
        P("tail_e", "Tail gate E", tails[1], [op.hinge(9, (cx - 326, back.YP + 1, 1300), Z, 95)], parent="tail", ao=big,
          note="The cables to the other frames plug in here, each with 40 contacts. Some join two places of the same frame. At the back yellow wires lead to the logic gates. Which places are in use is not copied from a real frame."),
        P("tail_f", "Tail gate F", tails[-1], [op.hinge(9, (cx - 326, back.YP + 1, 600), Z, 48)], parent="tail", ao=big,
          note="Cables from outside come up through the floor. A bar at the foot holds each of them in a rubber ring, so that nobody can pull a plug out."),
        P("distribution", "Power distribution", power, ao=mid, note="It spreads the direct voltages to the gates. Relays let a customer engineer vary the voltages of one gate at a time from the console. Form and place are our estimate."),
        P("pins_a", "Wrapped wires, outer left gate", pins[0], parent="gate_a", ao=mid, note="Each wire is wrapped round square pins by machine. The run of the wires is drawn by a rule."),
        P("pins_d", "Wrapped wires, outer right gate", pins[3], parent="gate_d", ao=mid, note="A gate has four panels, each with ten rows of 28 card places."),
        P("sides_left", "Left side covers", [o for i in (1, 2, 3) for o in sort[f"side_left_{i}"]], [mv(10, (-300, 0, 0))], ao=(512, 512),
          note="Three plain covers. In a row of bolted frames only the end frames have them."),
        *(P(f"side_right_{i}", f"Right side cover {i}", sort[f"side_right_{i}"], [mv(10, (230 + 90 * i, 0, 0))], ao=(512, 512), note=f"The grid below it lets the cooling air in. {guess}") for i in (1, 2, 3)),
        P("roof", "Top cover", sort["roof"], [mv(11, (0, 0, 320))], note=guess),
        P("kick_rear", "Rear kick plate", sort["kick_rear"], [mv(11, (0, 620, 0))], note="Expanded metal in a dark frame, screwed to the foot of the frame."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["frame_2"], "at": (0, 0, 0)}
