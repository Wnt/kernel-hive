"""The Commodore 4022 as separate parts with their motions, and what the case hides: circuit board, transformer and mains filter.

The order is that of the Epson MX-80's manual (knob, four screws, upper case, boards, mechanism), whose case and mechanism this printer
shares in all that can be seen. Places inside are an ESTIMATE after its photographs; the parts on the board are from the 4022's circuit drawing."""

import bits
import openable as op
import pipeline as pl
from machines.cbm4022 import layout as lay
from machines.cbm4022.inart import open_art
from machines.cbm4022.mech import pivot
from machines.ibm5160.boards import chips, Kit, sheet, small
from machines.vt100.open import share, take

STEPS = (
    "Open the paper cover and the paper holders",
    "Take the paper and the wire paper rest away",
    "Take the paper cover off",
    "Pull the knob off and lift the upper case",
    "Lift out the pin wheels and the ribbon cartridge",
    "Lift out the print head, the printing mechanism and the platen",
    "Take out the circuit board, transformer and filter",
)


def metals(a):
    return {"bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/cbm4022_inside.png")}


def mainboard(m, arts):
    b = lay.board()
    k = Kit(arts, lay.BOARD)
    sheet(k, b)
    chips(k, b)
    small(k, b)
    for x, y, d, h in ((218, 50, 30, 42), (222, 80, 21, 34), (196, 70, 12, 22), (186, 87, 9, 16)):  # C7, C26, C29, C1
        k.at(x, y).tube([(d / 2 - 0.8, 0.3), (d / 2, 1.2), (d / 2, h - 1.6), (d / 2 - 1.2, h), (d / 2 - 2, h - 0.4)], "capwrap", "z", 26)
        k.box(2.6, d - 5, 0.05, "capstripe", x=-d / 2 + 4, z=h + 0.02)
    k.at(8, 62).box(2.4, 58, 30, "sink")  # heat sink with the regulator and the large transistors
    for i in range(8):
        k.box(9, 1.6, 30, "sink", x=-3.6 if i % 2 else 4.6, y=-27 + 7.7 * i)
    for y, s in ((-16, "transistor"), (4, "transistor"), (20, "transistor")):
        k.at(10.4, 62 + y).box(4.4, 10, 15, s, z=9)
    k.at(62, 82).box(42, 12, 17, "hood")  # socket P2 behind the rear wall
    k.at(8, 20).box(9, 26, 9, "cream")  # P1, to the mechanism
    for x, y, w in ((206, 6, 12), (226, 6, 14), (184, 78, 5)):
        k.at(x, y).box(w, 6, 9, "cream")
    k.at(120, 87, 5).tube([(2.7, -10), (2.7, -5.4), (2.5, -5.4, "fuseglass"), (2.5, 5.4), (2.7, 5.4), (2.7, 10)], "plate", "x", 12)
    for q in (-1, 1):
        k.at(120 + q * 8, 87).box(5, 6.4, 5, "zinc")
    for x, y in ((4, 90), (232, 90), (4, 4), (232, 34), (100, 78)):
        k.at(x, y).screw(2.7, 0, 1.8)
    return [k.make("bits_board", m["bits"])]


def transformer(m, arts):
    x, y, z = lay.TRAFO
    k = bits.Kit(arts["xt"]["patch"], arts["xt"]["rects"])
    k.at(x, y, z)
    k.box(72, 86, 1.4, "steelgrey")
    k.box(58, 30, 58, "lam", z=1.4)
    k.label("trafo", 44, 24, z=59.45)
    for q in (-1, 1):
        k.box(44, 14, 40, "bobbin", y=q * 21.6, z=8, taper=0.8)
        k.box(3, 32, 59, "steelgrey", x=q * 30, z=1)
        for i in range(5):
            k.box(2, 1.4, 6, "pin", x=-16 + 8 * i, y=q * 24, z=46)
        for s in (-1, 1):
            k.at(x + q * 30, y + s * 37, z + 1.4).screw(3, 0, 2)
            k.at(x, y, z)
    return [k.make("bits_trafo", m["bits"])]


def mains(m, arts):
    x, y, z = lay.FILTER
    k = bits.Kit(arts["xt"]["patch"], arts["xt"]["rects"])
    k.at(x, y, z).box(28, 46, 1.6, "pcbg")
    k.box(18, 22, 20, "transistor", y=-8, z=1.6, taper=0.5)
    k.box(16, 7, 13, "yellowcap", y=12, z=1.6)
    k.at(x, y + 19.5, z + 1.6).box(18, 5, 8, "cream")
    return [k.make("bits_filter", m["bits"])]


def posts(m, arts):
    """Posts of the lower case that carry the boards, and the towers of its four screws."""
    k = bits.Kit(arts["xt"]["patch"], arts["xt"]["rects"])
    x0, y0, z0 = lay.BOARD
    f = lay.FOOT + 3.0
    for x, y in ((4, 90), (232, 90), (4, 4), (232, 34)):
        k.at(x0 + x, y0 + y, f).tube([(3.4, 0), (3, z0 - f - 1.8)], "cream", "z", 10)
    for x in (-167, 167):
        for y in (-143, 146):
            if (x, y) != (-167, 146):
                k.at(x, y, f).tube([(5, 0), (4.4, 22), (1.8, 22), (1.8, 21)], "cream", "z", 14)
    return [k.make("bits_posts", m["bits"])]


def side_of(obs, sx):
    return [o for o in obs if (sum(v.co.x for v in o.data.vertices) / len(o.data.vertices) - lay.MID) * sx > 0]


def kit(a, arts, closed):
    m = metals(a)
    body, page = closed["printer"], closed["paper"]
    holders, feeders = take(body, "holder"), take(body, "bits_feeder")
    back, leaf, around = take(body, "bits_back"), take(body, "bits_leaf"), take(body, "bits_turn")
    lid = take(body, "cover", "cover_rib", "cover_pane")
    knob, rest = take(body, "knob", "knob_shaft"), take(body, "rest")
    ribbon = take(body, "cassette", "bits_ribbon")
    button = take(body, "key", "lens", "bits_panel")
    base = take(body, "low", "bits_foot", "bits_rear", "inlet", "blade", "fusenut", "fusebody", "fusecap", "swbezel", "rocker", "flange", "shroud", "contact", "post")
    top = take(body, "up", "up_deck", "up_wall", "up_frame", "bits_strip")
    drive = take(body, "mech_shaft", "bits_wheel")
    head = take(body, "bits_head", "bits_flex")
    platen = take(body, "bits_platen")
    works = take(body, "bits_frame", "bits_works", "mech_gear")
    if body:
        raise RuntimeError(f"parts without a place: {sorted(o.name for o in body)}")
    new = {"board": mainboard(m, arts), "trafo": transformer(m, arts), "filter": mains(m, arts), "base": posts(m, arts)}
    share([*base, *top], [o for v in new.values() for o in v])

    P, mv = op.Part, op.move
    hinge, hold = (0, *lay.HINGE), (0, *pivot())
    parts = [
        P("base", "Lower case", [*base, *new["base"]], ao=(1024, 1024), note="At the rear the mains socket, a fuse, the power switch and the IEEE-488 socket that every PET and CBM peripheral shares."),
        P("paper", "Printout", [*page, *back], [mv(2, (0, -78, 62), (0, 0.2)), mv(2, (0, 0, 128), (0.2, 0.45)), mv(2, (0, 372, 40), (0.45, 0.8))], note="Fan-fold paper, 9.5 inches wide with the strips for the pins. A line holds 80 characters in 8 inches."),
        P("paper_in", "Blank paper", leaf, [mv(2, (0, 0, 14), (0.65, 0.7)), mv(2, (0, 330, 0), (0.7, 0.95)), mv(2, (0, 0, -14), (0.95, 1))], note="It comes up behind the printer, goes under the wires, down round the platen and up over the pin wheels."),
        P("rest", "Wire paper rest", rest, [mv(2, (0, 9, 0), (0.45, 0.5)), mv(2, (0, 0, 90), (0.5, 0.65)), mv(2, (-400, -120, 0), (0.65, 0.9)), mv(2, (0, 0, -140), (0.9, 1))], note="Its two ends stand in two holes of the rear wall. Printed paper slides over it, blank paper comes in below."),
        P("cover", "Paper cover", lid, [op.hinge(1, hinge, (1, 0, 0), lay.SWING, (0, 0.5)), mv(3, (0, 0, 45), (0, 0.2)), mv(3, (0, -320, 0), (0.2, 0.8)), mv(3, (0, 0, -100), (0.8, 1))], ao=(1024, 1024), note="It tips forward for the ribbon and the paper. The dark window shows the print head at work."),
        P("ribbon", "Ribbon cartridge", ribbon, [mv(5, (0, 0, 45), (0.4, 0.55)), mv(5, (0, -180, 0), (0.55, 0.85)), mv(5, (0, 0, -80), (0.85, 1))], note="Commodore part 905242-01. The ribbon runs in an endless loop between the two arms, right in front of the platen."),
        P("knob", "Platen knob", knob, [mv(4, (90, 0, 0), (0, 0.3))], note="Turns the paper by hand while the printer waits. Its round axle goes on the shaft of the pin wheels."),
        P("upper_case", "Upper case", top, [mv(4, (0, 0, 340), (0.3, 1))], ao=(2048, 2048), note="Four screws from below hold it."),
        P("button", "Paper feed button and lamp", button, [mv(4, (0, 0, 40), (0.6, 1))], parent="upper_case", note="The red lamp in the button lights when the printer waits for more from the computer, and tells of errors."),
        P("pin_wheels", "Shaft of the pin wheels", drive, [mv(5, (0, 0, 190), (0, 0.4))], note="A square shaft turns the wheels, so that they can slide along it. The white wheel supports the middle of the paper."),
        P("tractor_left", "Left pin wheel", side_of(feeders, -1), [mv(5, (-34, 0, 0), (0.4, 0.6))], parent="pin_wheels", note="Pins half an inch apart pull the paper by its holes. The white lever locks the wheel at the width of the paper."),
        P("tractor_right", "Right pin wheel", side_of(feeders, 1), [mv(5, (34, 0, 0), (0.4, 0.6))], parent="pin_wheels", note="Same as the left one."),
        P("holder_left", "Left paper holder", side_of(holders, -1), [op.hinge(1, hold, (1, 0, 0), -75, (0.55, 0.8)), mv(1, (-26, 0, 9), (0.8, 1))], parent="tractor_left", note="It keeps the edge of the paper on the pins."),
        P("holder_right", "Right paper holder", side_of(holders, 1), [op.hinge(1, hold, (1, 0, 0), -75, (0.55, 0.8)), mv(1, (26, 0, 9), (0.8, 1))], parent="tractor_right", note="Same as the left one."),
        P("head", "Print head", head, [mv(6, (0, 0, 70), (0, 0.25))], parent="frame", note="Eight needles print a character as a pattern of dots, column by column. The fins cool the magnets that fire them."),
        P("frame", "Frame of the mechanism", works, [mv(6, (0, 0, 60), (0.3, 0.55)), mv(6, (0, -230, 0), (0.55, 0.9))], ao=(1024, 1024), note="One stepper motor moves the head by a toothed belt, the other turns the pin wheels and the platen."),
        P("platen", "Platen", [*platen, *around], [mv(6, (0, 0, 60), (0.75, 1))], parent="frame", note="The rubber roller behind the paper, with the last of the blank paper round it."),
        P("board", "Circuit board", new["board"], [mv(7, (0, 0, 70))], ao=(512, 512), note="A 6504 processor, a small relative of the 6502 in the computer, runs the printer with two 6532 chips, a 6522 and a program ROM."),
        P("transformer", "Transformer", new["trafo"], [mv(7, (0, 0, 96))], note="Makes the low voltages for the motors, the needles and the chips."),
        P("filter", "Mains filter", new["filter"], [mv(7, (0, 0, 60))], note="Keeps noise out of the mains and out of the printer."),
    ]  # fmt: skip
    x0, y0, z0 = lay.BOARD
    tx, ty, tz = lay.TRAFO
    fx, fy, fz = lay.FILTER
    cables = [
        {"wires": ["#c23a30", "#c23a30", "#2f4f9a", "#2f4f9a"], "r": 1.0, "a": op.end("transformer", (tx - 10, ty - 24, tz + 52), (0, 0, 1), (4, 0, 0)), "b": op.end("board", (x0 + 226, y0 + 6, z0 + 9), (0, 0, 1), (2.5, 0, 0))},
        {"wires": ["#d8d2c0", "#1d1d1f"], "r": 1.0, "a": op.end("filter", (fx, fy + 19.5, fz + 9.6), (0, 0, 1), (4, 0, 0)), "b": op.end("transformer", (tx + 10, ty + 24, tz + 52), (0, 0, 1), (6, 0, 0))},
        {"wires": ["#b9b3a4"] * 10, "r": 0.6, "flat": True, "a": op.end("board", (x0 + 8, y0 + 20, z0 + 9), (0, 0, 1), (0, 2.4, 0)), "reach": [14, 14], "b": op.end("frame", (*lay.TAIL, lay.FLOOR + 8.4), (0, 0, 1), (2.4, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art"]
