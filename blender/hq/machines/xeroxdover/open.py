"""The Xerox Dover as separate parts with their motions.

From the maintenance binder: the covers swing up on gas springs (page 182), the register stop drawer and the transports come out to the front
(393, 427), drum, brush, developer and fuser are reached from the front (395, 398, 437, 442), the modules stand in a card cage under the left cover
(117-133). The order, the paths and the places at the end are an ESTIMATE. Nothing goes behind the rear face but the raised covers.
"""

import math

import openable as op
from machines.xeroxdover import layout as lay
from machines.ibm5160.boards import Kit

Y = lay.Y
STEPS = (
    "Take the printed page from the receiving tray",
    "Raise the two top covers",
    "Open the front doors",
    "Take off the receiving tray and the paper feeder",
    "Lift out the laser scanner and take it apart",
    "Lift out the power supply and the five logic modules",
    "Take off the covers of drum and toner, lift out the console",
    "Draw out the drum and its cleaning brush",
    "Draw out the fuser and the paper transport",
    "Draw out the developer",
)
CARDS = (
    (
        "card_engine",
        "Engine Control module",
        "It runs the motors, corotrons and transports of the printer in step with the paper.",
    ),
    ("card_motor", "Motor Driver module", "It drives the motor of the spinning mirror."),
    (
        "card_video",
        "Video Adapter module",
        "It turns the bits that come from the Alto into the light pulses of the laser.",
    ),
    (
        "card_command",
        "Command Adapter module",
        "It takes the Alto's commands to the printer and sends its status back.",
    ),
)


def springs(m, arts):
    """(barrels, rods) of the two gas springs with the covers shut, the way they turn (degrees) and how far the rods come out (mm)."""
    along, up = lay.STRUT_BALL
    a = math.radians(lay.LID_DEG)
    foot = (Y(lay.STRUT_FOOT[0]), lay.STRUT_FOOT[1])
    shut = (Y(lay.HINGE[0]) - along, lay.HINGE[1] + up)
    wide = (
        Y(lay.HINGE[0]) - along * math.cos(a) + up * math.sin(a),
        lay.HINGE[1] + along * math.sin(a) + up * math.cos(a),
    )
    (l0, t0), (l1, t1) = (
        (math.hypot(p[0] - foot[0], p[1] - foot[1]), math.degrees(math.atan2(p[1] - foot[1], p[0] - foot[0])))
        for p in (shut, wide)
    )
    barrel, rod = Kit(arts), Kit(arts)
    for k, prof, col in (
        (barrel, [(4, 0), (9, 6), (9, l0 - 14), (6, l0 - 12)], "strut"),
        (rod, [(3.6, 40), (3.6, l0 - 4), (6, l0 - 4), (6, l0 + 4)], "rod"),
    ):
        for x in lay.STRUTS:
            k.at(x, *foot, 0, 0, t0 - 90).tube(prof, col, "z", 14)
    out = l1 - l0
    way = tuple(out * q for q in (0.0, (shut[0] - foot[0]) / l0, (shut[1] - foot[1]) / l0))
    return [barrel.make("bits_barrels", m)], [rod.make("bits_rods", m)], foot, t1 - t0, way


def kit(a, arts, closed):
    sort, sheet = {}, None
    for o in closed["printer"]:
        for q in o.data.materials:
            if q and q.name.split(".")[0] == "sheet":
                sheet = q
        sort.setdefault(o["part"], []).append(o)
    P, mv, end = op.Part, op.move, op.end
    barrels, rods, foot, swing, way = springs(sheet, arts)
    (sx0, sz0), (sx1, sz1) = lay.sheet()
    middle = ((sx0 + sx1) / 2, lay.SHEET_Y, (sz0 + sz1) / 2)
    hy, hz = Y(lay.HINGE[0]), lay.HINGE[1]
    lift = [op.hinge(2, (0, hy, hz), (-1, 0, 0), lay.LID_DEG)]
    dy = Y(lay.DOOR_D) - 2

    def take(*names):
        return [o for n in names for o in sort.pop(n)]

    controls = [n for n in sort if n.startswith("lamp_")] + [
        "button_power",
        "button_start",
        "button_stop",
        "button_local",
    ]
    tail = [
        P("paper", "Printed page", closed["paper"],
          [mv(1, (0, 0, 40), (0, 0.12)), mv(1, (-224, 0, 3), (0.12, 0.5)), mv(1, (0, 0, 440), (0.5, 1)), op.turn(1, middle, ((0, 1, 0), lay.SLOPE), ((1, 0, 0), 40), span=(0.6, 1))],
          note="Letter paper, 8 1/2 by 11 inches. It comes out long edge first, face up, so each new page lies on top of the one before."),
        P("lid_left", "Left top cover", take("lid_left"), lift, ao=(1024, 1024), note="New on the Dover. Laser, power supply and logic lie under it, where the copier had its optics."),
        P("lid_right", "Right top cover", take("lid_right"), lift, ao=(1024, 1024), note="The control console is under this cover."),
        P("springs", "Gas springs", barrels, [op.hinge(2, (0, *foot), (1, 0, 0), swing)], rests=("frame",), note="They hold the covers up."),
        P("rods", "Rods of the gas springs", rods, [mv(2, way)], parent="springs", rests=("springs", "lid_left", "lid_right"), note="They slide out of the barrels as the covers rise."),
        P("door_left", "Left front door", take("door_left"), [op.hinge(3, (lay.DOOR[0], dy, 716), (0, 0, 1), -110)], ao=(1024, 1024), note="It has a pocket for papers on the inside."),
        P("door_right", "Right front door", take("door_right"), [op.hinge(3, (lay.DOOR[1], dy, 716), (0, 0, 1), 110)], ao=(1024, 1024), note="Drum, developer and fuser are behind the two doors."),
        P("tray", "Receiving tray", take("tray"), [mv(4, (-270, 0, 0))], ao=(512, 512), note="The finished pages slide down its slope to the outer edge."),
        P("feeder", "Paper feeder", take("feeder"), [mv(4, (400, 0, 0))], ao=(512, 512), note="Its elevator motor raises the stack so that the top sheet is always at the feed rolls."),
        P("scanner", "Laser scanner", take("scanner_base"), [mv(5, (0, 0, 260), (0, 0.35)), mv(5, (0, -900, 0), (0.3, 0.75))], ao=(512, 512),
          note="Called the slot head or ROS. It writes the page on the drum line by line, some 350 dots to the inch."),
        P("laser", "Laser tube", take("laser"), [mv(5, (0, 0, 130), (0.7, 1))], parent="scanner", note="The beam runs from here through the modulator to the spinning mirror."),
        P("optics", "Spinning mirror and optics", take("optics"), [mv(5, (0, 0, 60), (0.75, 1))], parent="scanner",
          note="A mirror with 32 facets turns under the round cover. Each facet draws one line across the page."),
        P("psu", "Logic power supply", take("psu"), [mv(6, (0, 0, 200), (0, 0.25)), mv(6, (0, -600, 0), (0.22, 0.5))], ao=(512, 512), note="Made by LH Research. It feeds the logic modules."),
        P("relay", "Relay Module", take("relay"), [mv(6, (0, 0, 260), (0.45, 0.68)), mv(6, (0, -420, 0), (0.65, 0.9))], ao=(512, 512),
          note="Solid state relays switch the motors and the other mains parts here."),
    ]  # fmt: skip
    for i, (n, name, note) in enumerate(CARDS):
        tail.append(
            P(n, name, take(n), [mv(6, (0, 0, 240), (0.6, 0.84)), mv(6, (0, -250 + 60 * i, 0), (0.84, 1))], note=note)
        )
    tail += [
        P("covers", "Covers of drum and toner", take("drum_lid", "toner_lid"), [mv(7, (0, 0, 130), (0, 0.3)), mv(7, (840, 0, 0), (0.25, 0.75))], ao=(512, 512), note="Toner is filled in under the narrow lid."),
        P("console", "Control console", take("console", *controls), [mv(7, (0, 0, 190), (0.45, 0.75)), mv(7, (0, -420, 0), (0.7, 1))], ao=(512, 512),
          note="Lamps for paper and faults, two counters, start and stop for test prints, and a switch between Local and Remote."),
        P("drum", "Drum and corotrons", take("drum", "corotrons"), [mv(8, (0, -900, 0))], ao=(512, 512), note="The light-sensitive drum. It is so large that three pages fit round it."),
        P("brush", "Cleaning brush", take("brush"), [mv(8, (0, -560, 0), (0.1, 0.8)), mv(8, (0, 0, 100), (0.75, 1))],
          note="A turning brush sweeps the leftover toner off the drum, and a vacuum draws it away."),
        P("fuser", "Fuser", take("fuser"), [mv(9, (0, -680, 0), (0, 0.55)), mv(9, (0, 0, 22), (0.5, 0.6))], ao=(512, 512), note="A hot roll melts the toner into the paper. It must be above 285 degrees Fahrenheit before the printer is ready."),
        P("transport", "Paper transport and register stop drawer", take("drawer", "a_transport"), [mv(9, (-45, 0, 0), (0.35, 0.45)), mv(9, (0, -620, 0), (0.45, 0.92)), mv(9, (43, 0, 0), (0.92, 1))], ao=(512, 512),
          note="Belts carry each sheet from the feeder under the drum to the fuser, at 10 inches a second."),
        P("developer", "Developer", take("developer"), [mv(10, (-45, 0, 0), (0, 0.12)), mv(10, (0, -475, 0), (0.12, 1))], ao=(512, 512), note="It brings the black toner to the drum."),
    ]  # fmt: skip
    frame = P("frame", "Frame and paper-handling engine", [o for v in sort.values() for o in v], ao=(2048, 2048), rests=("springs",),
              note="From a Xerox 7000 copier. Its optics, logic and console were taken out and its paper path was kept.")  # fmt: skip
    leads = {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#4a5ea0", "#e2e0d6"], "r": 1.6}
    flat = {"wires": ["#8f9296"] * 9, "r": 0.8}
    x0, x1, _, d1 = lay.SLOT
    cables = [
        {**leads, "a": end("psu", ((lay.LH[0] + lay.LH[1]) / 2, Y(lay.LH[3]) + 2, 960), (0, 1, 0), (4, 0, 0)), "b": end("frame", (lay.CAGE[0] - 1, Y(lay.CAGE[2] + 60), 900), (-1, 0, 0), (0, 4, 0))},
        {**flat, "a": end("scanner", ((x0 + x1) / 2, Y(d1), lay.SLOT_Z - 5), (0, 1, 0), (2, 0, 0)), "b": end("frame", (lay.CAGE[1] + 1, Y(lay.CAGE[2] + 60), 900), (1, 0, 0), (0, 2, 0))},
        {**flat, "a": end("console", (381, Y(600), 990), (0, 1, -0.3), (2, 0, 0)), "b": end("frame", (381, Y(700), lay.SHELF[4]), (0, 0, 1), (2, 0, 0))},
    ]  # fmt: skip
    return {
        "parts": [frame, *tail],
        "steps": STEPS,
        "replaces": ["printer", "paper"],
        "at": (0, 0, 0),
        "cables": cables,
    }
