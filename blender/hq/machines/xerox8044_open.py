"""The Xerox 8044 printer as separate parts with their motions.

From the service manual 600P88767: the door hinges at the left, the covers come off by quarter-turn fasteners, the developer module comes out to the
right, drum and fuser are reached from the front. The rest of the order and all paths are ESTIMATE. Everything goes forward, up or
sideways, nothing behind the rear face.
"""

import openable as op
from machines import xerox8044_inside as inside
from machines import xerox8044_layout as lay
from machines.vt100_open import share

STEPS = (
    "Take the page from the output bin",
    "Swing the front door open",
    "Pull out both paper cassettes",
    "Lift off the top cover with the control panel",
    "Take off the side covers and the rear cover",
    "Lift out the laser scanner",
    "Draw the developer module out to the right",
    "Draw out the fuser and the drum module",
    "Pull out the paper transport",
    "Take off the belt drive and the fan",
    "Draw out the power supply and the circuit boards",
)


def kit(a, arts, closed):
    m, sort = {}, {}
    for o in closed["printer"]:
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
        sort.setdefault(o.get("part", "frame"), []).append(o)
    new = {
        n: getattr(inside, n)(m, arts)
        for n in ("frame", "scanner", "developer", "drum", "fuser", "transport", "drive", "fan", "psu", "boards")
    }
    share(closed["printer"], [o for v in new.values() for o in v])
    P, mv, end = op.Part, op.move, op.end
    (sx0, sz0), (sx1, sz1) = lay.sheet()
    middle = ((sx0 + sx1) / 2, lay.SHEET_Y, (sz0 + sz1) / 2)
    guess = "Its form is our estimate."
    parts = [
        P("frame", "Frame and casters", [*sort["frame"], *new["frame"]], ao=(1024, 1024),
          note="The front plate carries the main switch, the print counter and the lever that selects a cassette. The front casters have locks."),
        P("paper", "Printed page", closed["paper"],
          [mv(1, (0, 0, 8), (0, 0.08)), mv(1, (-232, 0, 0), (0.08, 0.5)), mv(1, (0, 0, 272), (0.5, 1)), op.hinge(1, middle, (0, 1, 0), -38, (0.6, 1))],
          note="US Letter, printed at 300 dots to the inch. It comes out long edge first, face up."),
        P("panel_front", "Front door", sort["panel_front"], [op.hinge(2, (-lay.W, -lay.D, 440), (0, 0, 1), -100)], ao=(1024, 1024),
          note="The cassettes pass through it, so paper can be changed with the door shut. The grille lets air in."),
        P("cassette_1", "Letter size cassette", sort["cassette_1"], [mv(3, (0, -560, 0))],
          note="Paper 8 1/2 by 11 inches. Letterhead lies face down with its head to the rear."),
        P("cassette_2", "Legal size cassette", sort["cassette_2"], [mv(3, (0, -420, 0))], note="Paper 8 1/2 by 14 inches. The lever between the cassettes selects the one in use."),
        P("panel_top", "Top cover and control panel", sort["panel_top"], [mv(4, (0, 0, 520))], ao=(1024, 1024),
          note="Ten digit keys, C, On Line, Off Line and a small display for status codes. The flip cards told the operator what each code means."),
        P("panel_left", "Left cover with output bin", sort["panel_left"], [mv(5, (-330, 0, 0))], ao=(1024, 1024),
          note="In the first machines the pages land inside the case. Later ones had a tray that stuck out."),
        P("panel_right", "Right cover", sort["panel_right"], [mv(5, (430, 0, 0))], ao=(512, 512), note="Held by two quarter-turn fasteners."),
        P("panel_rear", "Rear cover", sort["panel_rear"], [mv(5, (0, 0, 460))], ao=(512, 512), note="Two hand grips, an air grille and a notch for the cables. Two quarter-turn fasteners hold it."),
        P("scanner", "Laser scanner", new["scanner"], [mv(6, (0, 0, 190))], ao=(512, 512), note=f"Xerox called it the ROS, raster output scanner. A laser beam writes the page on the drum line by line. {guess}"),
        P("developer", "Developer module", new["developer"], [mv(7, (240, 0, 0))], note="A magnetic roll brushes toner on the drum. Xerox called toner dry imager. It is filled in through a cover at the top."),
        P("drum", "Drum module", new["drum"], [mv(8, (0, -540, 0))], note="The light sensitive drum. The laser discharges it where the page is to be black or white."),
        P("fuser", "Fuser", new["fuser"], [mv(8, (0, -540, 0))], note="Two hot rolls melt the toner into the paper. The slotted cage keeps fingers off."),
        P("transport", "Paper transport", new["transport"], [mv(9, (0, -470, 0))], note=f"It carries each sheet under the drum to the fuser. {guess}"),
        P("belt_drive", "Belt drive and main motor", new["drive"], [mv(10, (330, 0, 0))], note="One long toothed belt turns the drum, the rolls and the fuser. The manual shows it behind the rear cover."),
        P("fan", "Fan", new["fan"], [mv(10, (0, 0, 250))], note="Draws the heat of the fuser out through the grille in the rear cover."),
        P("psu", "Power supply", new["psu"], [mv(11, (0, -450, 0))], note=f"The manual gives its place at the bottom of the machine. {guess}"),
        P("boards", "Circuit boards", new["boards"], [mv(11, (200, 0, 0))], note="They run the printer. The page itself came as a picture from the 8000 processor. Number and layout are our estimate."),
    ]  # fmt: skip
    leads = {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#4a5ea0", "#e2e0d6"], "r": 1.6}
    flat = {"wires": ["#c9c6ba"] * 12, "r": 0.7}
    cables = [
        {**leads, "a": end("psu", (-40, 119, 130), (0, 1, 0), (5, 0, 0)), "b": end("frame", (-40, 266, 110), (0, -1, 0), (5, 0, 0))},
        {**flat, "a": end("scanner", (-110, -218, 792), (0, -1, 0.3), (2.6, 0, 0)), "b": end("frame", (-253, -150, 830), (0, 0, 1), (0, 2.6, 0))},
        {**flat, "a": end("boards", (150, 5, 330), (0, 1, 0), (2.6, 0, 0)), "b": end("frame", (150, 266, 330), (0, -1, 0), (2.6, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0), "cables": cables}
