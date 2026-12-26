"""The Canon LBP-CX as separate parts with their motions. Order from the service manual, chapter 4, with one change: what lies in the lower body comes
out while the upper body still stands open, so that it is raised only once.

It stands on a table with a computer on its left and a wall behind: parts go up, forward and to the right.
"""

import math

import openable as op
from machines import lbpcx_inside as li
from machines import lbpcx_layout as lay
from machines.lbpcx_inart import open_art
from machines.vt100_open import share

STEPS = (
    "Pull out the cassette and take off the print tray",
    "Raise the upper body and open the right door",
    "Draw out the EP cartridge",
    "Take out the fixing unit",
    "Take out the transfer corona with its guides, and the pickup roller",
    "Close the door and lower the upper body",
    "Take off the rear panel and the top cover",
    "Take off the side panels and the front panel",
    "Lift off the DC controller and open the laser scanner",
    "Take out the laser scanner, the power supply and the main motor",
)


def kit(a, arts, p):
    """p: the pieces of the closed machine by name."""
    m = li.metals(a)
    pivot, ax = (0, *lay.PIVOT), (1, 0, 0)
    P, mv = op.Part, op.move
    up, dc, laser = li.upper(m, arts), li.controller(m, arts), li.scanner(m, arts)
    new = {
        n: getattr(li, n)(m, arts)
        for n in ("lower", "fixing", "transfer", "pickup", "scanner_cover", "supply", "motor")
    }
    mine = [o for v in (up, dc, laser, *new.values()) for o in v]
    share([o for n, v in p.items() for o in v], mine)
    y0, _, z0, _ = lay.DOOR
    ajar = ((lay.HX - 1, y0, z0 + 1), (0, 1, 0))
    r, c = lay.PULL, lay.CLEAN
    run = (0, -r * math.cos(math.radians(c)), r * math.sin(math.radians(c)))
    aside = [mv(1, (0, -170, 0), (0.4, 1))]
    base = [*p["pedestal"], *p["bar"], *p["manual"], *p["cord"], *p["video"], *new["lower"]]
    parts = [
        P("base", "Lower case and paper deck", base, ao=(2048, 2048), note="Cassette, pickup and feed rollers, transfer and fixing sit in the lower body. The label at its right edge is where the machine says Canon LBP-CX."),
        P("cassette", "Paper cassette", p["cassette"], [mv(1, run, (0, 0.6))], ao=(1024, 1024), note="Holds a hundred sheets, here US Letter. Springs under the metal plate press them against the pickup roller."),
        P("tray", "Print tray", p["tray"], aside, note="Takes about twenty printed sheets."),
        P("paper", "Printed page", p["paper"], aside, note="Pages come out face up with their upper edge first, about eight a minute."),
        P("upper", "Upper frame and fan", up, [op.hinge(2, pivot, ax, -lay.RAISE), op.hinge(6, pivot, ax, lay.RAISE, (0.4, 1))], ao=(1024, 1024),
          note="Swings up on a hinge at the rear, so that a jammed sheet can be reached. Laser, controller, motor and the bay of the cartridge are fixed to it."),
        P("cartridge", "EP cartridge", p["cartridge"], [
            op.hinge(2, pivot, ax, -lay.RAISE), mv(3, (0, 8.5, 13.6), (0, 0.2)), mv(3, (445, 0, 0), (0.2, 0.7)), op.hinge(3, pivot, ax, lay.RAISE, (0.7, 1)), mv(3, (0, -8.5, -118.4), (0.7, 1))],
          ao=(1024, 1024), note="Drum, toner, developer and cleaner in one box that the user throws away when the toner is used up. That did away with most of the service calls."),
        P("fixing", "Fixing unit", new["fixing"], [mv(4, (0, 0, 45), (0, 0.25)), mv(4, (0, -290, 0), (0.25, 1)), mv(4, (0, 0, 110), (0.25, 0.7))], ao=(1024, 1024),
          note="A lamp heats the upper roller, a soft roller presses the paper against it, and the toner melts into the sheet."),
        P("transfer", "Transfer corona, guides and registration rollers", new["transfer"], [mv(5, (0, 0, 43), (0, 0.15)), mv(5, (0, -130, 0), (0.15, 0.28)), mv(5, (430, 0, 0), (0.28, 0.55))], ao=(512, 512),
          note="The rollers hold the sheet until the picture on the drum is in step. A charged wire then pulls the toner from the drum onto the paper."),
        P("pickup", "Pickup roller", new["pickup"], [mv(5, (0, 0, 76), (0.5, 0.6)), mv(5, (0, -120, 58), (0.6, 0.75)), mv(5, (430, 0, 0), (0.75, 1))], note="One turn takes one sheet from the cassette. Its flat side lets go of the next one."),
        P("panel_rear", "Rear panel", p["rear"], [mv(7, (0, 45, 0), (0, 0.2)), mv(7, (0, 0, 330), (0.2, 0.7))], parent="upper", ao=(1024, 1024), note="Slats let out the heat of the power supply. Four screws."),
        P("panel_top", "Top cover", p["top"], [mv(7, (0, 0, 420), (0.4, 1))], parent="upper", ao=(1024, 1024),
          note="Three lamps for the user: ready, paper out, paper jam. The two beside a serviceman, A and B, report a fault of the laser or of the fixing heat."),
        P("panel_right", "Right side panel", p["right"], [mv(8, (65, 0, 0))], parent="upper", ao=(1024, 1024), note="The lever in the recess lets the upper body go."),
        P("door", "Right door", p["door"], [op.hinge(2, *ajar, 95, (0.4, 1)), op.hinge(6, *ajar, -95, (0, 0.4))], parent="panel_right", ao=(512, 512), note="The way in for the EP cartridge."),
        P("panel_left", "Left side panel", p["left"], [mv(8, (-90, 0, 0))], parent="upper", ao=(1024, 1024), note="The dial sets how dark the print is. The small button beside it prints a test page."),
        P("panel_front", "Front panel", p["front"], [mv(8, (0, -110, 0))], parent="upper", ao=(1024, 1024), note="Four screws hold it."),
        P("controller", "DC controller", dc, [mv(9, (0, 0, 150))], parent="upper", ao=(1024, 1024), note="Runs motor, laser and heat in step with the paper. The computer sends it finished rows of dots: this printer has no fonts of its own. The chips are drawn from an estimate."),
        P("laser_cover", "Cover of the laser scanner", new["scanner_cover"], [mv(9, (0, 0, 250))], parent="upper", note="The light inside cannot be seen and can harm the eye, so the lid is screwed shut."),
        P("laser", "Laser scanner", laser, [mv(10, (0, 0, 150))], parent="upper", ao=(1024, 1024), note="A laser chip shines on a spinning mirror with six faces. Each face draws one line, 300 to the inch, across the drum."),
        P("supply", "Power supply", new["supply"], [mv(10, (0, 0, 190), (0, 0.6))], parent="upper", ao=(1024, 1024), note="Makes the low voltages for the electronics and the motors. Its parts are drawn from an estimate."),
        P("motor", "Main motor, gears and high voltage unit", new["motor"], [mv(10, (0, 0, 130), (0.3, 1))], parent="upper", ao=(1024, 1024), note="One motor turns the drum and all the rollers. The box in front feeds the charging wires with several thousand volts."),
    ]  # fmt: skip

    def end(node, at, out, spread=(2.4, 0, 0)):
        return op.end(node, at, out, spread)

    lead = {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#4a5ea0", "#c9c5b8"], "r": 0.8}
    cables = [
        {
            **lead,
            "a": end("controller", (55, -156, 228), (0, 1, 0.12)),
            "b": end("laser", (118, -7.6, 232), (0, -1, 0.12)),
        },
        {
            **lead,
            "a": end("controller", (-66, -156, 228), (0, 1, 0.12)),
            "b": end("supply", (-150, 60, 233), (0, -1, 0.1)),
        },
        {
            **lead,
            "a": end("motor", (-190, -18, 160), (-1, 0, 0.4), (0, 2.4, 0)),
            "b": end("supply", (-190, 60, 233), (0, -1, 0.1)),
        },
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}


__all__ = ["open_art"]
