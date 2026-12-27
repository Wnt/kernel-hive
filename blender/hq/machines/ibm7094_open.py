"""The 7151 console as separate parts with their motions.

Known: the lid and the door of the customer engineer's panel (manual 223-2723), the kick plate with its hinges at the foot of the frame (photo),
the rear doors hinged at the top (physical planning manual GC22-6706). ESTIMATE: how the lamp panels, the hood and the inner units come out.
"""

import openable as op
from machines import ibm7094_gates as gates
from machines import ibm7094_inside as inside
from machines import ibm7094_kit as kits
from machines import ibm7094_layout as lay
from machines import ibm7094_live as live
from machines.vt100_open import share

STEPS = (
    "Lift the plain lid off the marginal check panel",
    "Open the door of the customer engineer's panel",
    "Swing the kick plate down",
    "Lift the left desk panel with its keys forward",
    "Draw the three lamp panels out of the upright face",
    "Draw the customer engineer's panel out",
    "Lift the index register display and the name plate",
    "Slide the hood off to the rear",
    "Swing the rear doors up",
    "Draw the contact gate forward",
    "Slide the power supply, one card gate and the tail gate out to the rear",
    "Turn the gates to show the cards and the cable connectors, and draw a card",
)
NAMES = {
    "kick": ("kickplate",), "lid": ("desklid",), "keys": ("deskleft", "rockers", "deskkeys", "legends_desk"), "upper": ("board_upper", "keyframes_upper", "legends_upper"),
    "lower": ("board_lower",), "right": ("board_right", "keyframes_right", "legends_right"), "engineer": ("engineer",), "door": ("cedoor",),
    "index": ("topbox",), "sign": ("sign",), "hood": ("side", "roof", "back"), "meters": ("meters",),
}  # fmt: skip


def middle(o):
    n = len(o.data.vertices)
    return [sum(v.co[i] for v in o.data.vertices) / n for i in range(3)]


def lamp_part(o):
    """Which panel a lamp belongs to, by its place."""
    x, _, z = middle(o)
    x += lay.C
    if z > lay.TOP:
        return "index"
    if x > lay.CE[0]:
        return "engineer"
    if x > lay.RIGHT[0]:
        return "right"
    return "upper" if z > lay.FOOT[1] + lay.UP[2] * lay.vy(-45) else "lower"


def kit(a, arts, closed):
    import pipeline as pl

    sort, m = {}, {}
    for o in closed["console"]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
        base = o.name.split(".")[0]
        if base in ("lamp", "cap"):
            n = lamp_part(o)
        elif base.startswith("gate_"):
            n = "doors_left" if int(base[5:]) > 4 else "doors_right"  # counted from the right as seen from the front
        else:
            n = next((n for n, names in NAMES.items() if base in names), "frame")
        sort.setdefault(n, []).append(o)
    m["print"] = m["ibm7094_print"]
    m["in"] = pl.material(
        "ibm7094_in", "#ffffff", 0.5, tex=f"{a}/ibm7094_in_print.png", shine=f"{a}/ibm7094_in_shine.png"
    )
    marginal = kits.swatch(inside.marginal(arts, m["print"]), arts, m)
    new = {n: getattr(inside, n)(arts, m["in"]) for n in ("relay_gate", "power", "loom")}
    gm = kits.print_material(a, "ibm7094_gates")
    m["ibm7094_gates"] = gm
    rest = [o for i in (2, 3, 4, 5) for o in gates.gate(arts, gm, i, False)]
    show, wired, tail, supply, one = (
        gates.gate(arts, gm, 1, True),
        gates.gate(arts, gm, 6, True),
        gates.tail(arts, gm),
        gates.supply(arts, gm),
        gates.card(arts, gm, 1),
    )
    share(closed["console"], [*rest, *show, *wired, *tail, *supply, *one])
    share(closed["console"], marginal)
    P, mv = op.Part, op.move
    X = (1, 0, 0)
    n = (0, -lay.UP[2], lay.UP[1])  # straight out of the upright face
    out = lambda d: tuple(q * d for q in n)  # noqa: E731
    ce = live.about("door_ce")
    big, mid = (1024, 1024), (512, 512)
    guess = "How it is fastened is our estimate."
    parts = [
        P("frame", "Frame, table and end panels", sort["frame"], ao=(2048, 1024), note="Two end panels carry the console. The white table runs over its full width."),
        P("lid", "Lid of the marginal check panel", sort["lid"], [mv(1, (0, -30, 120), (0, 0.4)), mv(1, (600, 0, 0), (0.4, 1))], ao=mid, note="A plain lid. The operator has no need of what is below it."),
        P("marginal", "Marginal check panel", marginal, ao=mid,
          note="Here a customer engineer changes the supply voltages of one unit at a time a little up or down. A circuit that fails first is near the end of its life. The arrangement is in part our estimate."),
        P("meters", "Box with two hour meters", sort["meters"], [mv(4, (0, 0, 130))], ao=mid, note="It counts the hours that the machine has run. It stands loose on the table."),
        P("door", "Door of the customer engineer's panel", sort["door"], [op.hinge(2, ce["at"], ce["open"]["axis"], ce["open"]["deg"] + 20)], ao=mid, note="A plain grey door in the upright face."),
        P("engineer", "Customer engineer's panel", sort["engineer"], [mv(6, out(150))], ao=mid, note="Lamps for the address register, the tally counter and the cycle time, and switches for stepping through a program one cycle at a time."),
        P("kick", "Kick plate", sort["kick"], [op.hinge(3, (0, -62, lay.BOTTOM + 14), X, 88)], ao=mid, note="It is hinged at the foot of the frame. In the photo that we follow it has been taken off."),
        P("keys", "Left desk panel with the keys", sort["keys"], [mv(4, (0, 0, 60), (0, 0.3)), mv(4, (0, -490, 110), (0.3, 1))], ao=big,
          note="36 entry keys, one for each bit of a word, in groups of three as in octal notation. Behind them stand the buttons and the six sense switches that a program can read."),
        P("upper", "Upper lamp panel", sort["upper"], [mv(5, out(230))], ao=big,
          note="Index registers A, B and C, the instruction register and the instruction counter, one lamp for each bit. A lit lamp is a one."),
        P("lower", "Lower lamp panel", sort["lower"], [mv(5, out(110))], ao=big, note="Storage register, accumulator and MQ register. A word has 36 bits; the accumulator has two more."),
        P("right", "Panel of the channels and the power", sort["right"], [mv(5, out(170))], ao=big, note="One column of lamps for each of up to eight data channels, the red emergency handle, and the lamps and buttons of the power."),
        P("index", "Index register display", sort["index"], [mv(7, (0, 0, 230))], ao=mid, note="The 7094 has seven index registers where the 7090 had three. The box on the roof shows the four new ones, D to G."),
        P("sign", "Name plate", sort["sign"], [mv(7, (0, 0, 130))], note="It stands on the roof on two short posts."),
        P("hood", "Hood", sort["hood"], [mv(8, (0, 620, 0), (0, 0.6)), mv(8, (0, 0, 190), (0.6, 1))], ao=big, note=guess),
        P("doors_left", "Four rear doors", sort["doors_left"], [op.hinge(9, (0, lay.REAR, lay.GATE_Z[1]), X, 100)], ao=mid, note="Hinged at the top, one before each card gate. No photo of ours shows them, so their look is our estimate."),
        P("doors_right", "Four more rear doors", sort["doors_right"], [op.hinge(9, (0, lay.REAR, lay.GATE_Z[1]), X, 100, (0.2, 1))], ao=mid, note="6 7/8 inches wide and 25 inches long, from IBM's planning manual."),
        P("relay_gate", "Contact gate", new["relay_gate"], [mv(10, (0, -300, 0))], ao=mid, note="Rows of contacts with laced bundles of yellow wire, after the photo."),
        P("power", "Power section", new["power"], ao=mid, note="Rows of small parts and two rows of capacitors, after the photo. What stands behind them is our estimate."),
        P("loom", "Trunk cables", new["loom"], ao=mid, note="They bring the state of every register to the lamps."),
        P("card_gates", "Card gates C to F", rest, ao=big, note="Six narrow gates of cards stand side by side; IBM names the places A to H. Each slides out to the rear on its own. Yellow cables come up to them from the floor of the console."),
        P("gate_b", "Card gate B", show, [mv(11, (0, 900, 0)), op.hinge(12, (gates.at(1) - 78, gates.Y1, 440), (0, 0, 1), 122, (0, 0.6))], ao=big, note="Plug-in cards of the Standard Modular System, as in the whole machine. Which card is where is not copied from a real gate."),
        P("sms_card", "SMS card", one, [mv(12, (170, 0, 0), (0.6, 1))], parent="gate_b", ao=mid, note="A few circuits made of separate transistors, resistors and capacitors, with 16 contacts at the end."),
        P("gate_g", "Card gate G", wired, [mv(11, (0, 900, 0)), op.hinge(12, (gates.at(6) + 60, gates.Y1, 440), (0, 0, 1), -78, (0.3, 0.6))], ao=big, note="The back of a card gate: square pins, and yellow wires wrapped round them by machine."),
        P("tail_gate", "Tail gate", tail, [mv(11, (0, 780, 0)), mv(12, (-240, 0, 0), (0, 0.3)), op.hinge(12, (gates.at(7) + 20, gates.Y1, 440), (0, 0, 1), -62, (0.3, 0.6))], ao=big, note="All cables of the console come in here: twelve signal connectors of 40 wires each, which customer engineers call biscuits, and three power connectors at the foot."),
        P("power_gate", "Power supply", supply, [mv(11, (0, 440, 0)), mv(12, (330, 0, 0), (0, 0.35)), op.hinge(12, (gates.at(0) - 78, gates.Y1, 440), (0, 0, 1), 105, (0.35, 0.7))], ao=big, note="It stands in place A. The manual gives the place; how it looks is in part our estimate."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["console"], "at": (0, 0, 0)}
