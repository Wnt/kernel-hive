"""The MPS-803 as separate parts with their motions, in the order of the service manual (pages 2-10 and 4-2 to 4-7): paper, tractor
unit, top cover, ribbon, body cover, frame unit, board and transformer."""

import openable as op
from machines.mps803 import inside as inn
from machines.mps803 import layout as lay
from machines.mps803.case import tilted
from machines.mps803.inart import open_art
from machines.mps803.tractor import pivot
from machines.vt100.open import share, take

STEPS = (
    "Open the paper holders and lift the paper out",
    "Unhook the tractor unit",
    "Take the top cover off",
    "Take out the ribbon cassette",
    "Lift the body cover",
    "Lift the printing mechanism out",
    "Take out the circuit board, transformer and filter",
)
ASIDE = 352.0  # how far the tractor unit goes to the right


def side_of(obs, sx):
    """The objects of a list that lie on one side of the printer's middle."""
    return [o for o in obs if sum(v.co.x for v in o.data.vertices) * sx > 0]


def kit(a, arts, closed):
    m = inn.metals(a)
    body, page = closed["printer"], closed["paper"]
    holders = take(body, "holder")
    feeders = take(body, "bits_feeder")
    frame_tu = take(body, "tu_frame", "tu_rib", "tu_end", "tu_hook", "tu_link", "tu_front", "tu_cheek")
    drive = take(body, "tu_shaft", "tu_gear", "bits_wheel")
    back, leaf = take(body, "bits_back"), take(body, "bits_leaf")
    lid = take(body, "lid", "lid_plate", "lid_rib", "lid_window", "bits_strip", "bits_lens")
    ribbon, guide = take(body, "cassette", "bits_ribbon"), take(body, "bits_guide")
    card = take(body, "bits_card", "bits_key", "lens")
    base = take(body, "base", "base_ports", "base_boss", "base_frame", "base_switch", "bits_foot", "bits_rear", "bits_switch", "dinring", "dingroove", "dinface", "dinpins",
                "d_DEVICE", "d_LPI", "d_n45", "d_n68", "d_SERIAL INTERFACE", "d_POWER", "d_zero", "d_one")  # fmt: skip
    cover = take(body, "body_roof", "body_roof2", "body_side", "body_ledge", "body_floor", "body_inner", "body_fin", "body_rear", "body_shelf", "body_back", "body_rib",
                 "body_front", "body_deck", "body_pocket", "body_slot", "body_tray", "bits_deck", "d_OPEN")  # fmt: skip
    platen, head = take(body, "knob", "bits_platen"), take(body, "bits_head")
    works = take(body, "bits_works", "lever")
    if body:
        raise RuntimeError(f"parts without a place: {sorted(o.name for o in body)}")
    motors = tilted(inn.motors(m, arts))
    new = {"board": inn.mainboard(m, arts), "trafo": inn.transformer(m, arts), "filter": inn.mains(m, arts), "base": inn.base_inside(m, arts)}
    share([*base, *cover, *drive], [o for v in new.values() for o in v] + motors)

    def at(x, s, t):
        return (x, *lay.desk(s, t))

    P, mv = op.Part, op.move
    hold = at(0, *pivot())
    front = at(0, lay.SEAM, lay.SKIRT)
    out_tu = [mv(2, (0, 0, 92), (0, 0.35)), mv(2, (ASIDE, 0, 0), (0.35, 0.75)), mv(2, (0, 0, -92 - 56.5), (0.75, 1))]
    up = [mv(6, (0, 0, 100))]
    parts = [
        P("base", "Base", [*base, *new["base"]], ao=(1024, 1024), note="Power switch on the right. At the rear two serial sockets and two small switches: device number 4 or 5, and 6 or 8 lines to the inch."),
        P("paper", "Printout", [*page, *back], [mv(1, (0, 30, 385), (0.6, 1))], note="Fan-fold paper, 9.5 inches wide with the strips for the pins. The print is up to 8 inches wide: 80 characters or 480 dots."),
        P("paper_in", "Blank paper", leaf, [mv(3, (0, 30, 385))], note="It goes in at the rear, round the platen and up in front of it."),
        P("tractor", "Tractor unit TU-803", frame_tu, out_tu, ao=(512, 512), note="An extra that Commodore sold for fan-fold paper. It hooks onto the platen's shaft and into two slots in the rear wall."),
        P("tractor_shaft", "Pin wheels and paper wheel", [*drive, *feeders], parent="tractor", note="Two gears drive the square shaft from the platen knob. The pin wheels slide to fit paper from 4 to 10 inches wide."),
        P("holder_left", "Left paper holder", side_of(holders, -1), [op.hinge(1, hold, (1, 0, 0), -70, (0, 0.3)), mv(1, (0, 0, 40), (0.3, 0.42)), mv(1, (-48, 0, 0), (0.42, 0.6))], parent="tractor", note="It holds the edge of the paper on the pins."),
        P("holder_right", "Right paper holder", side_of(holders, 1), [op.hinge(1, hold, (1, 0, 0), -70, (0, 0.3)), mv(1, (0, 0, 40), (0.3, 0.42)), mv(1, (48, 0, 0), (0.42, 0.6))], parent="tractor", note="Same as the left one."),
        P("top_cover", "Top cover", lid, [op.hinge(3, front, (1, 0, 0), -lay.TILT, (0, 0.3)), mv(3, (0, 0, 62), (0, 0.3)), mv(3, (0, -160, 0), (0.3, 0.75)), mv(3, (0, 0, -62 - front[2] + 0.6), (0.75, 1))],
          ao=(1024, 1024), note="The teeth at the edge of the smoked window tear single sheets off."),
        P("ribbon", "Ribbon cassette", ribbon, [mv(4, (0, 0, 70), (0, 0.3)), mv(4, (12, -160, 0), (0.3, 0.8)), mv(4, (0, 0, -103), (0.8, 1))], note="The ribbon runs in an endless loop, out at one end of the cassette and in at the other."),
        P("ribbon_guide", "Ribbon guide", guide, [mv(4, (0, 0, 70), (0, 0.3)), mv(4, (12, -160, 0), (0.3, 0.8)), mv(4, (0, 0, -103), (0.8, 1))], note="It turns the ribbon round at the right end."),
        P("body_cover", "Body cover", cover, [mv(5, (-0.3, 0, 0), (0, 0.08)), mv(5, (0, 0, 250), (0.08, 1))], ao=(1024, 1024), note="Two screws at the front hold it. Paper goes in through the long slot behind."),
        P("card", "Lamp and switch card", card, parent="body_cover", note="Red power lamp, which also flashes when the paper runs out, and the Paper Advance switch. Its cap belongs to the top cover."),
        P("frame", "Frame of the mechanism", [*works, *motors], up, ao=(512, 512), note="One motor moves the print head by a toothed belt, the other feeds the paper. The black lever at the right frees single sheets."),
        P("platen", "Platen and knob", platen, [mv(6, (0, 0, 146))], note="The rubber roller behind the paper."),
        P("head", "Print head", head, [mv(6, (0, 0, 100), (0, 0.6)), mv(6, (0, -62, 0), (0.6, 1))], note="Needles print columns of dots, 60 characters a second in both directions. The fins cool it."),
        P("board", "Circuit board", new["board"], [mv(7, (0, 0, 42))], ao=(512, 512), note="An NEC D7811G processor runs the printer. Three driver chips and transistors feed the needles and the motors."),
        P("transformer", "Transformer", new["trafo"], [mv(7, (0, 0, 58))], note="It makes 19 and 9.5 volts from the mains."),
        P("filter", "Mains filter", new["filter"], [mv(7, (0, 0, 34))], note="Keeps noise out of the mains and out of the printer."),
    ]  # fmt: skip
    x0, y0, z0 = lay.BOARD
    tx, ty, tz = lay.TRAFO
    red, blue = {"wires": ["#c23a30"] * 2, "r": 1.0}, {"wires": ["#2f4f9a"] * 2, "r": 1.0}
    plug = (x0 + 94.6, y0 + 46.6, z0 + 8)
    ribbon_lead = {"wires": ["#b9794b"] * 9, "r": 0.5, "flat": True}
    hx, hy, hz = at(lay.HEAD, 1.0, -33.0)
    cables = [
        {**red, "a": op.end("transformer", (tx - 37, ty + 10, tz + 23), (0, 0, 1), (0, 6, 0)), "b": op.end("board", plug, (0, 0, 1), (0, 2.5, 0))},
        {**blue, "a": op.end("transformer", (tx - 37, ty - 8, tz + 23), (0, 0, 1), (0, 6, 0)), "b": op.end("board", (plug[0], plug[1] - 6, plug[2]), (0, 0, 1), (0, 2.5, 0))},
        {**ribbon_lead, "a": op.end("head", (hx, hy, hz), (0, 0, -1), (1.1, 0, 0)), "b": op.end("board", (x0 + 124.2, y0 + 66.1, z0 + 7.4), (0, 0, 1), (1.1, 0, 0))},
        {"wires": ["#d8d2c0", "#1d1d1f", "#b9794b"], "r": 0.9, "a": op.end("filter", (lay.FILTER[0] - 34, lay.FILTER[1] - 4, lay.FILTER[2] + 25), (0, 0, 1), (2.4, 0, 0)),
         "b": op.end("transformer", (tx + 37, ty, tz + 23), (0, 0, 1), (0, 6, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art"]
