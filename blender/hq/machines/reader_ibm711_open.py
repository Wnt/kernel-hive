"""The IBM 711 as separate parts with their motions.

The figures of the CE manual show the reader from all four sides without its covers. Which cover comes first and how far a part travels are ESTIMATE.
"""

import openable as op
from machines import reader_ibm711_case as case
from machines import reader_ibm711_inside as inside
from machines.vt100_open import share

STEPS = (
    "Tip the door open and take the control panel out",
    "Lift the top cover off",
    "Take the side covers off",
    "Take the front and rear covers off",
    "Swing the two relay gates out",
    "Lift the card feed out",
    "Lift the dynamic timer, the motor and the gears out",
    "Draw the cam contacts and the fuse panel out",
)


def kit(a, arts, closed):
    sort = {}
    for o in closed["reader"]:
        sort.setdefault(o["part"], []).append(o)
    mat = next(q for o in sort["base"] for q in o.data.materials if q)
    make = {
        n: getattr(inside, n)(arts, mat)
        for n in (
            "frame",
            "feed",
            "motor",
            "drive",
            "timer",
            "cam_unit",
            "gate_side",
            "gate_rear",
            "fuse_panel",
            "harness",
            "connector_pins",
        )
    }
    share(closed["reader"], [o for v in make.values() for o in v])
    P, mv, hg = op.Part, op.move, op.hinge
    big, mid = (1024, 1024), (512, 512)
    da, db, dc, _ = case.DOOR
    X, Z = (1, 0, 0), (0, 0, 1)
    ajar = [hg(1, ((da + db) / 2, 3 - case.D, dc), X, 42, span=(0, 0.45))]
    parts = [
        P("frame", "Frame on casters", [*sort["base"], *make["frame"]], ao=big, note="Angle iron, welded. The whole reader rolls on four casters."),
        P("panel_top", "Top cover", [*sort["top"], *sort["keys"]], [mv(2, (0, 0, 14), (0, 0.05)), mv(2, (0, 12, 0), (0.05, 0.1)), mv(2, (0, 0, 606), (0.1, 1))], ao=big, note="It carries the three keys and the five lamps, and a loose tray for the next deck of cards."),
        P("panel_front", "Front cover", [*sort["front"], *sort["lining"]], [mv(4, (0, -860, 0))], ao=big, note="Stainless steel lines the opening for the cards. The black switch is the main line switch."),
        P("panel_door", "Door of the control panel", sort["door"], ajar, parent="panel_front", ao=mid, note="It tips forward on its foot."),
        P("control_panel", "Control panel", sort["plugboard"], [mv(1, (0, -88, 8), (0.45, 0.6)), mv(1, (0, -260, 330), (0.6, 1))], ao=mid,
          note="The user wires it. The wires choose which 72 of the 80 columns of a card go into the two halves of a computer word."),
        P("panel_left", "Side cover, hopper side", sort["side_left"], [mv(3, (-620, 0, 0))], ao=mid, note="A double-walled cover with a rounded edge."),
        P("panel_right", "Side cover, panel side", sort["side_right"], [mv(3, (560, 0, 0))], ao=mid, note="It has the type plate of the machine."),
        P("panel_rear", "Rear cover", sort["rear"], [mv(4, (0, 700, 0))], ao=mid, note="The manual shows the reader only without this cover, so its louvres are our estimate."),
        P("cables", "Cables to the printer and the power supply", sort["cables"], [mv(4, (0, 330, 0))], note="The reader has no power supply of its own. The 716 printer sends it 40 and 55 volts, and passes its data on to the computer."),
        P("connector", "Connector", make["connector_pins"], ao=mid, note="A shoe connector with rows of spring contacts. A bail presses the two halves together."),
        P("contact_frame", "Connector frame", sort["well"], ao=mid, note="A toggle presses the control panel against these spring contacts, so that every hub of the panel meets its own wire."),
        P("feed", "Card feed", [*make["feed"], *sort["hopper"]], [mv(6, (0, 0, 400), (0, 0.5)), mv(6, (-560, 0, 0), (0.5, 1))], ao=big,
          note="Two knives push the lowest card out of the hopper, nines edge first. Rolls carry it past two rows of 80 brushes. A brush that meets a hole touches the roll behind the card and closes a circuit."),
        P("deck", "Deck of cards", sort["cards"], [mv(6, (0, 0, 80), (0.6, 1))], parent="feed", note="It lies face down under a card weight. The reader takes 250 cards a minute, about four in a second."),
        P("drum", "Stacker drum", sort["drum"], parent="feed", note="Its grippers take each card from the last rolls and carry it round into the stacker."),
        P("stacker", "Stacker", sort["stacker"], parent="feed", ao=mid, note="The cards push the sliding plate outwards. When the tray is full, a switch stops the feed."),
        P("gate_side", "Relay gate, side", make["gate_side"], [hg(5, (-inside.FX + 42, 212, 220), Z, -80)], ao=mid, note="Wire contact relays. They hold the reader back until the computer asks for a card."),
        P("gate_rear", "Relay gate, rear", make["gate_rear"], [hg(5, (-306, inside.FY - 10, 220), Z, 88)], ao=mid, note="More relays, with resistors beside them. The numbers were written on them by hand."),
        P("drive", "Gear reduction and clutch", make["drive"], [mv(7, (0, 0, 420))], ao=mid, note="A shaft turns all the time. The clutch with four teeth joins the feed to it within a quarter of a turn when a card is wanted."),
        P("motor", "Drive motor", make["motor"], [mv(7, (0, 0, 420), (0, 0.6)), mv(7, (0, -330, 0), (0.6, 1))], ao=mid, note="It runs as long as the main line switch is on."),
        P("timer", "Dynamic timer", make["timer"], [mv(7, (0, 0, 420), (0, 0.6)), mv(7, (240, 0, 0), (0.6, 1))], ao=mid, note="A disk marked in degrees of the machine cycle. The customer engineer sets the contacts by it."),
        P("cam_unit", "Card feed cams", make["cam_unit"], [mv(8, (0, 660, 0))], ao=mid, note="Cams on three shafts open and close contacts at fixed points of every card cycle."),
        P("fuse_panel", "Fuse panel", make["fuse_panel"], [mv(8, (420, 0, 0))], ao=mid, note="When a signal fuse burns through, a small plunger springs out of it and stops the machine."),
        P("harness", "Wiring", make["harness"], note="Looms laced with waxed cord."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["reader"], "at": (0, 0, 0)}
