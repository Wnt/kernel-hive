"""The ImageWriter as separate parts with their motions. The parts are those of Apple's illustrated parts list of May 1984; the order of
opening follows its figures, the way each part travels is ours.

Beside the Macintosh there is room above, to the right and in front, none to the left and behind. The covers go to the right, the paper to the front, the mechanism up.
"""

import openable as op
import pipeline as pl
from machines import imagewriter_inside as inside
from machines import imagewriter_layout as lay
from machines import place
from machines.vt100_open import share, take

STEPS = (
    "Tear off the printout",
    "Take off the clear paper rest and the paper cover",
    "Open the paper clamps and lift the paper off the pins",
    "Lift the front cover away and open its clear lid",
    "Pull off the platen knob and lift off the top cover",
    "Lift out the paper bail, the ribbon, the print head and the platen",
    "Raise the main frame with its motors",
    "Take out the transformer and the logic board",
)
RIGHT = 440


def kit(a, arts, closed):
    body, page = closed["printer"], closed["paper"]
    m = {q.name.split(".")[0]: q for o in body for q in o.data.materials if q}
    m["board"] = pl.material("board", "#ffffff", 0.5, tex=f"{a}/iw_inside.png")
    names = {
        "rest": ("rest", "rest_side", "rest_rib", "rest_finger"), "pc": ("pc",), "cc": ("cc", "cc_rib", "cc_tab"), "lid": ("lid", "lid_side", "lid_pin"),
        "web": ("web_rear",), "left": ("bits_clamp_left",), "right": ("bits_clamp_right",), "knob": ("knob", "knob_hub"), "top": ("top", "topwall", "d_badge", "pan_wall"),
        "panel": ("pan", "pan_back", "d_panel", *("btn_" + n for n in lay.BUTTONS), *("lens_" + n for n in lay.LAMPS)), "bail": ("bits_bail",),
        "ribbon": ("bits_cassette",), "head": ("bits_head",), "platen": ("bits_platen", "web_platen"),
        "frame": ("bits_frame", "bits_shaft", "bits_feed", "bits_tractors", "bits_carriage", "bits_drive", "bits_paper_motor", "lever", "lever_arm"),
    }  # fmt: skip
    old = {n: take(body, *v) for n, v in names.items()}
    new = {"board": inside.mainboard(m, arts), "insul": inside.insulator(m, arts), "trans": inside.transformer(m, arts), "mains": inside.mains(m, arts), "keys": inside.switchboard(m, arts)}
    place([o for v in new.values() for o in v], lay.SHIFT)
    share([*body, *old["frame"]], [o for v in new.values() for o in v])

    def at(x, y, z):
        return tuple(p + q for p, q in zip((x, y, z), lay.SHIFT, strict=True))

    def way(step, *legs):
        """Straight legs one after another, each with its share of the step by length."""
        size = [sum(abs(q) for q in leg) for leg in legs]
        out, t = [], 0.0
        for leg, s in zip(legs, size, strict=True):
            out.append(op.move(step, leg, (t, min(1.0, t + s / sum(size)))))
            t += s / sum(size)
        return out

    P, mv = op.Part, op.move
    row = lay.PAPER_X - lay.HOLES / 2, lay.PAPER_X + lay.HOLES / 2
    up = 190
    parts = [
        P("base", "Bottom cover and rear panel", [*body, *new["mains"]], ao=(1024, 1024),
          note="Mains inlet, fuse and serial socket sit on the rear panel. The power switch stands on a tall bracket under its button."),
        P("paper", "Printout", page, way(1, (0, 0, 60), (0, -400, 0), (0, 0, -140)), note="Fan-fold paper 9.5 inches wide with the strips of holes, 8.5 inches without them."),
        P("panel_rest", "Clear paper rest", old["rest"], way(2, (0, 0, 240), (RIGHT, 0, 0)), ao=(512, 512), note="Its clear fingers turn the printed paper to the rear."),
        P("panel_paper", "Paper cover", old["pc"], way(2, (0, 0, 165), (RIGHT, 0, 0)), ao=(512, 512), note="Single sheets go in through the slot at its front edge, fan-fold paper comes in under its rear edge."),
        P("clamp_left", "Left paper clamp", old["left"], [op.hinge(3, at(row[0] - 13, 215, 94.5), (0, 1, 0), -100, (0, 0.2)), mv(7, (0, 0, up))], note="It holds the paper down on the pins."),
        P("clamp_right", "Right paper clamp", old["right"], [op.hinge(3, at(row[1] + 13, 215, 94.5), (0, 1, 0), 100, (0, 0.2)), mv(7, (0, 0, up))], note="Same as the left one."),
        P("paper_web", "Unprinted paper", old["web"], [mv(3, (0, 0, 135), (0.2, 0.4)), mv(3, (0, -505, 0), (0.4, 0.7)), mv(3, (290, 0, 0), (0.7, 0.88)), mv(3, (0, 0, -134), (0.88, 1))],
          note="It comes from a stack behind the printer. Cut behind the platen here, so that it lifts off."),
        P("panel_carrier", "Carrier cover", old["cc"], way(4, (0, 0, 165), (RIGHT, 0, 0)), ao=(1024, 1024), note="It gives access to the ribbon and the print head. A magnetic switch notes when it is off."),
        P("panel_lid", "Clear lid", old["lid"], [op.hinge(4, at(lay.W / 2, *lay.HINGE), (1, 0, 0), 100, (0.75, 1))], parent="panel_carrier", note="One can tear the paper off and watch the print head through it."),
        P("knob", "Platen knob", old["knob"], [mv(5, (30, 0, 0), (0, 0.1)), mv(5, (0, 0, 135), (0.1, 0.3)), mv(5, (RIGHT, 0, 0), (0.3, 0.8)), mv(5, (0, 0, -147), (0.8, 1))], note="It turns the platen by hand."),
        P("panel_top", "Top cover", old["top"], [mv(5, (0, 0, 135), (0.1, 0.3)), mv(5, (RIGHT, 0, 0), (0.3, 0.8)), mv(5, (0, 0, -147), (0.8, 1))], ao=(2048, 2048),
          note="One moulding with the front, the sides and the air slots at the rear."),
        P("control_panel", "Control panel and its board", [*old["panel"], *new["keys"]], [mv(5, (0, 0, 135), (0.1, 0.3)), mv(5, (RIGHT, 0, 0), (0.3, 0.8)), mv(5, (0, 0, -90), (0.8, 1))], ao=(512, 512),
          note="On/off, select, line feed and form feed, with lamps for power, paper error and select."),
        P("bail", "Paper bail", old["bail"], [mv(6, (0, 0, 180)), mv(7, (0, 0, up))], note="Its rollers hold the paper to the platen. The two red rings mark a line of 8 inches."),
        P("ribbon", "Ribbon cassette", old["ribbon"], [mv(6, (0, 0, 130)), mv(7, (0, 0, up))], note="The ribbon runs bare between the two arms, in front of the paper."),
        P("print_head", "Print head", old["head"], [mv(6, (0, 0, 70)), mv(7, (0, 0, up))], note="Nine wires strike the ribbon. The fins carry their heat away."),
        P("platen", "Platen", old["platen"], [mv(6, (0, 0, 150)), mv(7, (0, 0, up))], note="A rubber roller. The end of the cut paper is still round it."),
        P("frame", "Main frame, motors and tractors", old["frame"], [mv(7, (0, 0, up))], ao=(1024, 1024), note="One motor moves the head along the round shaft, another feeds the paper. The pin tractors slide to fit the paper."),
        P("transformer", "Transformer", new["trans"], [mv(8, (0, 0, 95))], note="Makes the low voltages from the mains. Its size is our estimate."),
        P("logic_board", "Logic board", new["board"], [mv(8, (0, 0, 75))], ao=(1024, 1024), note="A long heat sink runs along its front edge. The two switch blocks set page length, speed and characters. The layout is our estimate."),
        P("insulator", "Insulating sheet", new["insul"], [mv(8, (0, 0, 32))], note="It keeps the board off the metal of the bottom cover."),
    ]  # fmt: skip
    x, y, z, *_ = inside.BOARD
    tx, ty = inside.TRANS
    leads = {"wires": ["#96281f", "#96281f", "#345c96", "#345c96", "#1e1e1f"], "r": 1.0}
    cables = [
        {**leads, "a": op.end("transformer", at(tx + 35, ty, 58), (1, 0, 0), (0, 5, 0)), "b": op.end("logic_board", at(x + 8, y + 182, z + 6.4), (0, 0, 1), (0, 4, 0))},
        {"wires": ["#4a4a4d", "#8f8a7c", "#8f8a7c", "#96281f"], "r": 0.9, "a": op.end("frame", at(lay.MOTOR[0] + 25, lay.MOTOR[1], 22), (1, 0, 0), (0, 2.4, 0)), "b": op.end("logic_board", at(x + 8, y + 100, z + 6.4), (0, 0, 1), (0, 2.6, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}
