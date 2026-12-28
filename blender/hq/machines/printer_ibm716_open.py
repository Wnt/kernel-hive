"""The IBM 716 as separate parts with their motions.

The CE manual shows the printer without its covers from the front and from the rear. The swing of the relay gate and the door of the control panel
are from the installation manual. The rest of the order and of the travel is ESTIMATE.
"""

import openable as op
from machines import printer_ibm716_case as case
from machines import printer_ibm716_inside as inside
from machines.vt100_open import share

STEPS = (
    "Tip the door open and take the control panel out",
    "Lift the hood off",
    "Take the end covers off",
    "Take the front and rear covers off",
    "Lift the carriage off, then the top cover",
    "Swing the relay gate out",
    "Lift the type wheels and the analyzer out",
    "Draw the circuit breakers, the drive and the connectors out",
    "Lift the oil pump and the 55 volt supply out",
)
UNITS = (
    "frame",
    "relay_gate",
    "print_unit",
    "analyzer",
    "oil_and_clutch",
    "cam_unit",
    "drive",
    "timer",
    "connectors",
    "supply55",
    "fuse_panel",
    "switches",
    "harness",
)


def kit(a, arts, closed):
    sort = {}
    for o in (*closed["printer"], *closed["paper"]):
        sort.setdefault(o["part"], []).append(o)
    mat = next(q for o in sort["base"] for q in o.data.materials if q)
    make = {n: getattr(inside, n)(arts, mat) for n in UNITS}
    share(closed["printer"], [o for v in make.values() for o in v])
    P, mv, hg = op.Part, op.move, op.hinge
    big, mid = (1024, 1024), (512, 512)
    y0, y1, z0, _ = case.DOOR
    parts = [
        P("frame", "Frame on casters", [*sort["base"], *make["frame"]], ao=big, note="Two feet at the front keep the printer from tipping when the relay gate is out."),
        P("hood", "Hood", sort["hood"], [mv(2, (0, 0, 300), (0, 0.4)), mv(2, (0, -120, 400), (0.4, 1))], ao=mid, note="It covers the type wheels and dampens their noise."),
        P("panel_top", "Top cover", [*sort["top"], *sort["keys"]], [mv(5, (0, 0, 420), (0.5, 1))], ao=big, note="It carries the three keys and the five lamps."),
        P("panel_front", "Front cover", sort["front"], [mv(4, (0, -1150, 0))], ao=mid, note="Two bands of ribbed aluminium run across it."),
        P("panel_left", "End cover, left", sort["side_left"], [mv(3, (-520, 0, 0))], ao=mid, note="The fuses are behind it."),
        P("panel_right", "End cover, right", sort["side_right"], [mv(3, (700, 0, 0))], ao=mid, note="It has the door of the control panel."),
        P("panel_door", "Door of the control panel", sort["door"], [hg(1, (case.W - 3, (y0 + y1) / 2, z0), (0, 1, 0), 44, span=(0, 0.45))], parent="panel_right", ao=mid, note="It tips out on its foot, 12 1/2 inches."),
        P("control_panel", "Control panel", sort["plugboard"], [mv(1, (70, 0, 5), (0.45, 0.6)), mv(1, (260, 0, 380), (0.6, 1))], ao=mid,
          note="Two halves. The user wires which bits of the computer's words go to which of the 120 printing positions."),
        P("contact_frame", "Connector frame", sort["well"], ao=mid, note="Its spring contacts meet the wires of the control panel."),
        P("panel_rear", "Rear covers", sort["rear"], [mv(4, (0, 760, 0))], ao=mid, note="The manual shows the printer only without them, so their louvres are our estimate."),
        P("cables", "Cables", sort["cables"], [mv(8, (0, 520, 0))], note="They go to the computer, to the card reader and to the card punch."),
        P("carriage", "Tape-controlled carriage", [*sort["carriage"], *sort["supply"]], [mv(5, (0, 0, 760), (0, 0.5))], ao=big,
          note="A loop of paper tape with punched holes tells it where each form begins, so that it can skip there at once."),
        P("platen", "Platen", sort["platen"], parent="carriage", ao=mid, note="Pin wheels at its ends draw the paper by the holes in its edges."),
        P("paper", "Paper", sort["paper"], parent="carriage", ao=mid, note="Fan-fold, 14 7/8 inches wide, with 120 characters in a line."),
        P("switches", "Switches", make["switches"], [mv(8, (0, 0, 180))], note="Test, stop before printing, form stop and four alteration switches, under a lid beside the carriage."),
        P("relay_gate", "Relay gate", make["relay_gate"], [hg(6, (*inside.PIVOT, 380), (0, 0, 1), 90)], ao=big,
          note="It swings out 40 inches on its right edge. Its wire contact relays hold a line until every wheel has been set."),
        P("print_unit", "Type wheels", make["print_unit"], [mv(7, (0, 0, 420))], ao=mid,
          note="120 wheels, one for each position, with 47 characters and a blank round each. All 120 turn to their characters and strike the paper almost at once, 150 times a minute."),
        P("analyzer", "Analyzer unit", make["analyzer"], [mv(7, (0, 0, 330))], ao=mid, note="Magnets and cams turn the pulses of each column into the place where its type wheel must stop."),
        P("cam_unit", "Circuit breakers", make["cam_unit"], [mv(8, (0, 620, 0))], ao=big, note="Rows of contacts on cam shafts. They time every step of a cycle of 400 milliseconds."),
        P("timer", "Dynamic timer", make["timer"], [mv(8, (0, 620, 120))], ao=mid, note="Its dial shows the degree of the cycle at which a contact closes."),
        P("drive", "Motor and generator", make["drive"], [mv(8, (0, 620, 0))], ao=mid, note="The motor turns the shafts through belts, and the generator beside it makes 40 volts for the relays of the printer and of the card reader."),
        P("connectors", "Shoe connectors", make["connectors"], [mv(8, (0, 420, 0))], ao=mid, note="Four connectors with rows of spring contacts. The data of the card reader passes through here as well."),
        P("oil_and_clutch", "Oil pump, clutch and master circuit breakers", make["oil_and_clutch"], [mv(9, (0, 0, 470))], ao=mid, note="The pump sends a drop of oil through thin pipes to every bearing. The magnetic clutch below it joins the motor to the works."),
        P("supply55", "55 volt supply", make["supply55"], [mv(9, (0, -560, 0))], ao=mid, note="Twelve capacitors under bus bars, with a transformer below. Where it stands is our estimate."),
        P("fuse_panel", "Fuse panel", make["fuse_panel"], [mv(8, (-300, 0, 0))], ao=mid, note="A row of signal fuses. When one of them blows, the printer stops and the FUSE lamp comes on."),
        P("harness", "Wiring", make["harness"], note="Looms laced with waxed cord."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["printer", "paper"], "at": (0, 0, 0)}
