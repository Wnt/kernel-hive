"""The IBM 3211 and 3811 as separate parts with their motions.

The operator's guide GA24-3543-0 gives the beginning: the cover rises by its motor (also on the Raise Cover command), the forms lie at the front, a release lever lets the print
unit gate swing out, then ribbon and type cartridge come off. The rest of the order, all paths and the hinge sides are ESTIMATE.
Everything goes up or forward, nothing behind the rear face.
"""

import openable as op
from machines import ibm3211_inside as inside
from machines import ibm3211_layout as lay
from machines import place
from machines.vt100_open import share

STEPS = (
    "Raise the motorized cover and lift it clear",
    "Open the forms window and draw the paper supply out",
    "Draw the printed forms up",
    "Open the front panels",
    "Swing the print unit gate out",
    "Take out the ribbon, the type cartridge and the hammer unit",
    "Lift the top plate with the operator's panel",
    "Lift out the tractors and the carriage",
    "Lift out the power stacker",
    "Draw the vacuum unit and the power supply forward",
    "Open the 3811 and swing its logic gate out",
)


def kit(a, arts, closed):
    m, sort = {}, {}
    for o in closed["printer"]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
        sort.setdefault(o.get("part", "base"), []).append(o)
    new = {n: getattr(inside, n)(m, arts) for n in ("vacuum", "psu", "boards", "control_power")}
    mine = [o for v in new.values() for o in v]
    place(mine, lay.SHIFT)
    share(closed["printer"], mine)

    def at(x, y, z):
        return tuple(p + q for p, q in zip((x, y, z), lay.SHIFT, strict=True))

    def end(node, p, out, spread=(0, 0, 0)):
        return op.end(node, at(*p), out, spread)

    P, mv = op.Part, op.move
    X, Z = (1, 0, 0), (0, 0, 1)
    guess = "Its form is our estimate."
    parts = [
        P("base", "Frame, plinth and rear panels", [*sort["base"], *sort["panel_side"], *new["control_power"]], ao=(1024, 1024),
          note="It carries the printer and the control unit. No photo of the inside is known, so the frame is our estimate."),
        P("panel_cover", "Motorized cover", sort["panel_cover"],
          [op.hinge(1, at(800, lay.HREAR - 2, lay.HTOP - 2), X, -50, (0, 0.6)), mv(1, (0, 0, 540), (0.6, 1))], ao=(1024, 1024),
          note="A motor raises it, by the COVER key or by a command from the program. How far it swings is our estimate."),
        P("panel_window", "Forms window", sort["panel_window"], [op.hinge(2, at(lay.DOOR[1], 0, 400), Z, 90, (0, 0.4))], ao=(512, 512),
          note="The white frame round the paper supply. That it swings open on its right side is our estimate."),
        P("supply", "Paper supply", sort["supply"], [mv(2, (0, -560, 0), (0.45, 1))],
          note="Fan-fold forms, 14 7/8 inches wide, 11 inches from fold to fold. The printer took forms from 3.5 to 18.75 inches wide."),
        P("paper", "Printout", closed["paper"], [mv(3, (0, 0, 480))],
          note="The part of the form that shows in the cover's window. A line comes into sight after 14 more lines are printed."),
        P("paper_web", "Forms on their way", sort["web"], [mv(3, (0, 0, 480))],
          note="They climb through the tractors past the print line, then run down to the stacker."),
        P("panel_flap", "Front panel", sort["panel_front"], [op.hinge(4, at(800, 0, lay.FLAP[2]), X, 90, (0, 0.6))], ao=(512, 512),
          note="Behind it is the print unit. The hinge at its lower edge is our estimate."),
        P("panel_left", "Left front panels", sort["panel_left"], [op.hinge(4, at(lay.COLUMN[0], 0, 600), Z, -100, (0.4, 1))], ao=(512, 512),
          note="IBM's mark and 3211 stand at the top, under the operator's panel."),
        P("panel_right", "Right front panel", sort["panel_right"], [op.hinge(4, at(lay.LOW_R[1], 0, 400), Z, 90, (0.4, 1))], ao=(512, 512),
          note="The hinge side is our estimate."),
        P("gate", "Print unit gate", sort["gate"], [op.hinge(5, at(276, 60, 1050), Z, -40)], ao=(512, 512),
          note=f"A lever lets it swing away from the paper, so that the operator reaches ribbon and type. {guess}"),
        P("ribbon", "Ribbon", sort["ribbon"], [mv(6, (150, 0, 0), (0, 0.3)), mv(6, (0, 0, 420), (0.3, 1))], "gate",
          note="A wide inked sheet between type and paper, wound from roll to roll."),
        P("cartridge", "3216 type train cartridge", sort["cartridge"], [mv(6, (150, 0, 0), (0, 0.3)), mv(6, (0, 0, 230), (0.3, 1))], "gate",
          note="432 characters run past the paper in an endless train. Swap the cartridge and the printer has another typeface."),
        P("hammers", "Hammer unit", sort["hammers"], [mv(6, (0, -210, 0))], "gate",
          note="One hammer for each of the 132 print positions. A hammer strikes as the right character passes, up to 2000 lines a minute."),
        P("panel_top", "Top plate and operator's panel", [*sort["panel_top"], *sort["panel_console"]], [mv(7, (0, 0, 420))], ao=(1024, 1024),
          note="Twenty places for lights and keys: ready and stop, checks, carriage control, and the key that raises the cover."),
        P("carriage", "Tractors and carriage", sort["carriage"], [mv(8, (0, 0, 240))], ao=(512, 512),
          note=f"Pins in the tractors pull the form by its edge holes, at up to 90 inches a second. The platen moves to suit thick forms. {guess}"),
        P("stacker", "Power stacker", sort["stacker"], [mv(9, (0, 0, 400))], ao=(512, 512),
          note=f"Driven rolls fold the printed forms on a shelf. A knob at the rear sets the rate. {guess}"),
        P("vacuum", "Vacuum unit", new["vacuum"], [mv(10, (0, -480, 0))],
          note=f"It draws ink and paper dust off the type into a bag. A light tells the operator to change the bag. {guess}"),
        P("psu", "Power supply", new["psu"], [mv(10, (0, -560, 0))], note=f"Transformers, large capacitors, a heat sink and circuit breakers. {guess}"),
        P("panel_control", "Door of the 3811", sort["panel_control"], [op.hinge(11, at(lay.CONTROL[1], 0, 600), Z, 100, (0, 0.5))], ao=(512, 512),
          note="The 3811 Control Unit joins the printer to a channel of the computer. The hinge side is our estimate."),
        P("logic_gate", "Logic gate of the 3811", new["boards"], [op.hinge(11, at(1504, 140, 600), Z, -75, (0.4, 1))],
          note="It holds a line of print and tells the hammers when to strike. Number and layout of the cards are our estimate."),
    ]  # fmt: skip
    flat = {"wires": ["#c9c6ba"] * 14, "r": 0.8}
    leads = {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#4a5ea0", "#e2e0d6"], "r": 1.8}
    hose = {"wires": ["#4c4e50"], "r": 11}
    cables = [
        {**flat, "a": end("gate", (300, 128, 1080), (0.3, 1, 0), (0, 0, 3)), "b": end("base", (42, 300, 1080), (1, 0, 0), (0, 0, 3))},
        {**flat, "a": end("logic_gate", (1540, 262, 1040), (0, 1, 0), (0, 0, 3)), "b": end("base", (1482, 640, 1040), (1, 0, 0), (0, 0, 3))},
        {**leads, "a": end("psu", (1330, 612, 180), (0, 1, 0), (6, 0, 0)), "b": end("base", (1300, 720, 104), (0, 0, 1), (6, 0, 0))},
        {**hose, "a": end("vacuum", (1080, 430, 101), (0, 1, 0)), "b": end("base", (1050, 700, 100), (0, 0, 1))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}
