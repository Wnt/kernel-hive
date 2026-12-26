"""The CONTROL DATA 501 as separate parts with their motions.

The reference manual 60156100 gives the beginning, as the operator does it to load forms and to change the ribbon: open the front doors, turn the crank to
draw the hammer bank back from the drum, slide the tractors on their shafts, take the ribbon rolls out, one at the front and one behind the
drum. The rest of the order, all paths and the hinge sides are ESTIMATE. Everything goes forward, up or sideways, nothing behind the rear face.
"""

import openable as op
from machines import cdc501_inside as inside
from machines import cdc501_layout as lay
from machines import place
from machines.vt100_open import share

STEPS = (
    "Open the two front doors",
    "Draw the paper supply out",
    "Lift the top cover with its window",
    "Lift off both ends of the top with the buttons",
    "Turn the crank to free the forms, then slide the tractors apart",
    "Take out both ribbon rolls",
    "Lift the printed forms out",
    "Pull the unprinted form out to the front",
    "Lift the print drum out",
    "Draw the hammer bank and the format tape reader forward",
    "Take off the side panels",
    "Draw out the card chassis and the power supply",
)


def at(x, y, z):
    return tuple(p + q for p, q in zip((x, y, z), lay.SHIFT, strict=True))


def kit(a, arts, closed):
    m, sort = {}, {}
    for o in closed["printer"]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
        sort.setdefault(o.get("part", "frame"), []).append(o)
    new = {n: getattr(inside, n)(m, arts) for n in ("power", "cards")}
    mine = [o for v in new.values() for o in v]
    place(mine, lay.SHIFT)
    share(closed["printer"], mine)

    def end(node, p, out, spread=(0, 0, 0)):
        return op.end(node, at(*p), out, spread)

    P, mv = op.Part, op.move
    Z = (0, 0, 1)
    hx, hy = lay.HINGE
    guess = "Its form and place are our estimate."
    parts = [
        P("frame", "Frame, mechanism blocks and stacker", sort["frame"], ao=(2048, 1024),
          note="The left block has knobs for character phasing, paper tension and form positioning, the right one the crank of the hammer bank. The box behind the cabinet is the stacker."),
        P("door_left", "Left front door", sort["door_left"], [op.hinge(1, at(hx, hy, 660), Z, -lay.SWING)], ao=(1024, 1024),
          note="Fourteen dark panes, each in a light frame. Printing can be watched through them. The hinge side is our estimate."),
        P("door_right", "Right front door", sort["door_right"], [op.hinge(1, at(lay.W - hx, hy, 660), Z, lay.SWING, (0.15, 1))], ao=(1024, 1024),
          note="Fourteen more panes. The two doors meet at the dark rail in the middle."),
        P("supply", "Paper supply and paper guide", sort["supply"], [mv(2, (0, -560, 0), (0, 0.75)), mv(2, (150, 0, 0), (0.75, 1))],
          note="Fan-fold forms, 14 7/8 inches wide, 11 inches from fold to fold. That the forms stand here is our estimate."),
        P("panel_lid", "Top cover with window", sort["panel_lid"], [mv(3, (0, 0, 590))], ao=(1024, 1024),
          note="The window shows the drum, the ribbon and the lines that have just been printed."),
        P("panel_ends", "Ends of the top with plate and buttons", sort["panel_ends"], [mv(4, (0, 0, 590))], ao=(1024, 512),
          note="Eight buttons: power on and off, start, stop, single space, page eject, paper out and parity error override. Five of them light."),
        P("tractor_left", "Left pair of tractors", sort["tractor_left"], [mv(5, (-52, 0, 0), (0.45, 1))],
          note="Pins on a belt pull the form by the holes in its edge. The tractors slide on their shafts to suit the width of the form."),
        P("tractor_right", "Right pair of tractors", sort["tractor_right"], [mv(5, (52, 0, 0), (0.45, 1))],
          note="One tractor below the drum and one above it. Fine screws on the right ones stretch the form."),
        P("ribbon", "Ribbon, outer roll", sort["ribbon"], [mv(6, (0, -135, -113), (0, 0.4)), mv(6, (0, -200, 0), (0.4, 0.7)), mv(6, (0, 0, 250), (0.7, 1))],
          note="The ribbon is as wide as the form and runs between drum and paper, from one roll to the other."),
        P("ribbon_inner", "Ribbon, inner roll", sort["ribbon_inner"], [mv(6, (0, 0, 500), (0.3, 1))], note="It lies behind the drum. When one roll is empty the ribbon runs back."),
        P("paper", "Printout", closed["paper"], [mv(7, (0, 0, 380))],
          note="It comes out under the rear edge of the top with the print up, and can be read from the front."),
        P("web_up", "Printed form on its way out", sort["web_up"], [mv(7, (0, 0, 380))], note="From the print line over the upper tractors to the slot in the rear."),
        P("web", "Unprinted form", sort["web"], [mv(8, (0, -125, -105), (0, 0.4)), mv(8, (0, -372, 0), (0.4, 0.8)), mv(8, (150, 0, 0), (0.8, 1))],
          note="It climbs from the supply, through the lower tractors, to the lower side of the drum."),
        P("drum", "Print drum in its housing", sort["drum"], [mv(9, (0, 0, 330))], ao=(512, 512),
          note="64 rows of raised characters in 136 columns. A line is printed in one turn of the drum, up to 1000 lines a minute."),
        P("hammers", "Hammer bank", sort["hammers"], [mv(5, (0, 24, -32), (0, 0.4)), mv(10, (0, -440, 0))],
          note=f"One hammer for each of the 136 columns. It strikes the paper against the drum as the right character passes. {guess}"),
        P("reader", "Format tape reader", sort["reader"], [mv(10, (0, -330, 0))],
          note="A loop of punched tape with eight tracks tells the printer where to stop when it skips lines. A lamp and photocells read it."),
        P("panel_left", "Left side panel", sort["panel_left"], [mv(11, (-420, 0, 0))], ao=(512, 512), note="A plain panel. How it is fastened is not known."),
        P("panel_right", "Right side panel", sort["panel_right"], [mv(11, (420, 0, 0))], ao=(512, 512), note="Behind it a belt drives the drum."),
        P("cards", "Card chassis", new["cards"], [mv(12, (0, -700, 0))], ao=(512, 512),
          note=f"Plug-in modules of the kind Control Data used, with the parts standing between two small boards. {guess}"),
        P("power", "Power supply", new["power"], [mv(12, (0, -400, 0))], note=f"Transformers, large capacitors and rectifiers. {guess}"),
    ]  # fmt: skip
    leads = {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#4a5ea0", "#e2e0d6"], "r": 1.8}
    flat = {"wires": ["#c9c6ba"] * 12, "r": 0.8}
    cables = [
        {**leads, "a": end("power", (280, 636, 300), (0, 1, 0), (6, 0, 0)), "b": end("frame", (200, 640, 120), (0, 0, 1), (6, 0, 0))},
        {**flat, "a": end("cards", (800, 640, 520), (0, 1, 0), (0, 0, 3)), "b": end("frame", (1036, 600, 520), (-1, 0, 0), (0, 0, 3))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}
