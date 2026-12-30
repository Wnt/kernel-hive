"""The Gould 5000 as separate parts with their motions. The order of opening is an ESTIMATE from the seams both pictures show.

The printer stands with its back to a wall: everything goes up or forward, the side panels 205 mm outwards, nothing behind the rear face.
"""

import bits
import openable as op
from machines.gould5000 import model as g5
from machines.gould5000 import inside as gi
from machines.gould5000 import layout as lay
from machines import place
from machines.gould5000.inart import open_art
from machines.vt100.open import share, take

STEPS = (
    "Tear off the printout",
    "Swing the top cover up",
    "Draw the paper up off the heads",
    "Lower the front panel to the floor",
    "Take off the black fascia",
    "Slide the side panels outwards",
    "Lift out the rollers and the three heads",
    "Draw the toner tank and the circuit boards forward",
    "Take out the paper supply, the vacuum pump and the power supply",
)
UPPER, LOWER = -340, -600  # how far the two floors of the cabinet come forward
ASIDE = 205  # how far the side panels go out; the printout leans on the left one and goes with it


def kit(a, arts, closed):
    m = gi.metals(a)
    body = closed["printer"]
    for o in body:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
    page = closed["paper"]
    lid = take(body, "lid", "lid_lip", "lid_bed", "lid_bar", "lid_finger", "ctl_plate", "ctl_keys", "d_strip")
    fascia, front = take(body, "fascia", "fascia_cup"), take(body, "front", "d_logo", "d_number")
    left, right, leader = take(body, "side_l"), take(body, "side_r"), take(body, "leader")
    hook_l, hook_r = gi.hooks(m, arts)
    web = bits.Kit(arts["xt"]["patch"])
    g5.strip(web, lay.WEB, -lay.PAPER / 2, lay.PAPER / 2, "paper")
    new = {"frame": gi.frame(m, arts), "lid": gi.cover(m, arts), "door": gi.door(m, arts), "left": [hook_l], "right": [hook_r], "supply": gi.supply(m, arts),
           "web": [web.make("bits_web", m["bits"], 60)], "guides": gi.guides(m, arts), "write": gi.write_head(m, arts), "toner": gi.toner_head(m, arts),
           "clean": gi.clean_head(m, arts), "drive": gi.drive(m, arts), "tank": gi.tank(m, arts), "pump": gi.pump(m, arts), "psu": gi.psu(m, arts),
           "cards": gi.cards(m, arts)}  # fmt: skip
    mine = [o for v in new.values() for o in v]
    place(mine, lay.SHIFT)
    share([*body, *lid, *front], mine)

    def at(x, y, z):
        return tuple(p + q for p, q in zip((x, y, z), lay.SHIFT, strict=True))

    def end(node, p, out, spread=(0, 0, 0)):
        return op.end(node, at(*p), out, spread)

    def out(step, dy, dz=0):
        return (
            [op.move(step, (0, dy, 0), (0, 0.8)), op.move(step, (0, 0, dz), (0.8, 1))]
            if dz
            else [op.move(step, (0, dy, 0))]
        )

    P, mv = op.Part, op.move
    middle = at(0, sum(lay.SHEET[:2]) / 2, lay.SHEET[2])
    guess = "Its form is our estimate."
    parts = [
        P("base", "Frame, rear panel and casters", [*body, *new["frame"]], ao=(1024, 1024), note="No photo of the inside is known, so the frame, like all that stands in it, is our estimate."),
        P("paper", "Printout", page, [
              op.hinge(1, middle, (1, -1, -1), 120, (0.25, 0.65)), op.hinge(1, middle, (0, 1, 0), 4, (0.25, 0.65)),
              mv(1, (0, 0, 330), (0, 0.3)), mv(1, (-379.5, -12, 0), (0.25, 0.65)), mv(1, (0, 0, -1096.9), (0.65, 1)), mv(6, (-ASIDE, 0, 0))],
          note="Paper 11 inches wide with a coating that holds an electric charge. A line has 132 characters. Torn off, it leans on the side panel."),
        P("panel_top", "Top cover", [*lid, *new["lid"]], [op.hinge(2, at(0, 438, lay.Z1), (1, 0, 0), -90)], ao=(1024, 1024),
          note="The printout slides to the rear over its sunk bed. Three rocker switches sit at the right front corner."),
        P("panel_front", "Front panel", [*front, *new["door"]], [op.hinge(4, at(0, lay.FACE, lay.Z0 + 1.5), (1, 0, 0), 90, (0, 0.85)), mv(4, (0, 0, -84), (0.85, 1))],
          ao=(1024, 1024), note="It carries Gould's mark and the model number. Its grey lies between Gould's advertisement and the figure in Cray's manual, so the exact shade is our estimate."),
        P("panel_fascia", "Fascia", fascia, [mv(5, (0, -725, 0), (0, 0.6)), mv(5, (0, 0, -806), (0.6, 1))], note="Black, with a recessed pull."),
        P("panel_left", "Left side panel", [*left, *new["left"]], [mv(6, (-ASIDE, 0, 0))], ao=(512, 512), note="The side panels stand a little proud of the front and the top. Dark as in Cray's figure; the exact shade is our estimate."),
        P("panel_right", "Right side panel", [*right, *new["right"]], [mv(6, (ASIDE, 0, 0))], ao=(512, 512), note="Same as the left one."),
        P("paper_web", "Paper on its way", new["web"], [mv(3, (0, 0, 660))], note="It climbs from the stack behind the shelves and runs forward over the heads, written side down."),
        P("drive", "Drive roller and motor", [*new["drive"], *leader], [mv(7, (0, 0, 70), (0, 0.3)), mv(7, (0, -60, 0), (0.3, 0.6))],
          note=f"It pulls the paper through and turns it face up on its way to the slot. {guess}"),
        P("clean_head", "Clean-off head", new["clean"], [mv(7, (0, 0, 190), (0, 0.6))], note="Sucks the surplus toner off, so that the paper comes out dry."),
        P("toner_head", "Toner head", new["toner"], [mv(7, (0, 0, 300), (0, 0.75))], note="A pump draws liquid toner through its channels past the paper. The charged dots hold the toner."),
        P("write_head", "Writing head", new["write"], [mv(7, (0, 0, 420), (0, 0.9))], note="A row of 1100 fine points, 100 to the inch, puts the charge on the paper."),
        P("rollers", "Guide rollers", new["guides"], [mv(7, (0, 0, 530))], note=f"They lead the paper over the heads. {guess}"),
        P("toner_tank", "Toner tank and concentrate", new["tank"], out(8, UPPER), ao=(512, 512), note="The toner runs in a loop from the tank through the heads and back. The bottle tops up its strength."),
        P("cards", "Circuit boards", new["cards"], out(8, UPPER + 60), note="They turn characters into rows of dots and drive the writing head. Number and layout are our estimate."),
        P("paper_supply", "Paper supply", new["supply"], out(9, LOWER, -55), note="Fan-fold paper. The printer took rolls as well."),
        P("pump", "Vacuum pump", new["pump"], out(9, LOWER, -55), note=f"Its suction moves the toner and holds the paper against the heads. {guess}"),
        P("psu", "Power supply", new["psu"], out(9, LOWER, -55), note=f"Transformer, capacitors and regulators. {guess}"),
    ]  # fmt: skip
    hose = {"wires": ["#8f8a78"], "r": 5.5}
    up = lay.SHELF + 212
    s, d = lay.SHELF, lay.DECK
    ribbon, leads = (
        {"wires": ["#8fa9b4"] * 12, "r": 0.6},
        {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#4a5ea0"], "r": 1.1},
    )

    def run(kind, *ends):
        """A lead from end to end; an end in the frame is a hole in a shelf, so what comes out of it goes on the same way."""
        return [
            {**kind, "a": end(*p), "b": end(q[0], q[1], tuple(-v for v in q[2]) if q[0] == "base" else q[2], *q[3:])}
            for p, q in zip(ends, ends[1:], strict=False)
        ]

    cables = [
        *run(hose, ("toner_tank", (-90, 165, up), (0, 0, 1)), ("toner_head", (-60, lay.TONER, 836), (0, 0, -1))),
        *run(hose, ("toner_tank", (-50, 250, up), (0, 0, 1)), ("clean_head", (0, lay.CLEAN, 846), (0, 0, -1))),
        *run(hose, ("pump", (-223, 301, 224), (0, 0, 1)), ("base", (-223, 346, s), (0, 0, 1))),
        *run(hose | {"reach": (240, 130)}, ("base", (-223, 346, s), (0, 0, 1)), ("toner_head", (60, lay.TONER, 836), (0, 0, -1))),
        *run(hose, ("pump", (-267, 301, 224), (0, 0, 1)), ("base", (-267, 346, s), (0, 0, 1)), ("toner_tank", (-90, 250, up), (0, 0, 1))),
        *run(ribbon, ("cards", (208, 340, s + 266), (0, 0, 1), (2.6, 0, 0)), ("base", (100, 335, d), (0, 0, 1), (2.6, 0, 0)), ("write_head", (0, lay.WRITE - 9, 776), (0, -1, -0.3), (2.6, 0, 0))),
        *run(leads | {"reach": (210, 90)}, ("psu", (260, 118, 114), (0, -0.7, 1), (6, 0, 0)), ("base", (260, 383, s), (0, 0, 1), (6, 0, 0))),
        *run(leads, ("base", (260, 383, s), (0, 0, 1), (6, 0, 0)), ("cards", (260, 371, s + 40), (0, 1, 0), (6, 0, 0))),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art"]
