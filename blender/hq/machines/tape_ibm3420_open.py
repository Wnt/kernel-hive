"""The 3803 with its covers and doors open, tape unit 1 taken apart, tape units 0 and 2 with their doors open.

Nothing may stand at the ends of the row and only 914 mm are free before it, so the parts of unit 1 go forward and up, inside its own width.
The order is that of the maintenance manual, volume 2, where it gives one: doors, covers, column door, deck, motors, supplies. How far each
part travels is ESTIMATE.
"""

import openable as op
from machines import tape_ibm3420 as row
from machines import tape_ibm3420_case as case
from machines import tape_ibm3420_ctl as ctl
from machines import tape_ibm3420_deck as deck
from machines.tape_ibm3420_kit import U

STEPS = (
    "Lower the power windows",
    "Open the front doors",
    "Open the rear doors",
    "Take the reels off tape unit 1",
    "Take the side covers off the deck",
    "Open the glass doors of the vacuum columns",
    "Draw the vacuum columns out",
    "Lift the operator's panel and the top cover",
    "Lift the deck and draw it forward",
    "Draw the pneumatic supply out and turn it round",
    "Draw the power supply out and turn it round",
    "Turn the AC box round and lift it out",
    "Draw the reel motors and the capstan motor forward",
    "Swing the logic gates of the tape units out",
    "Lift the top and the card covers off the tape control, draw a card, and let the cover of the DC supply down",
)
Z = (0, 0, 1)


def merge(p, *names):
    return [o for n in names for o in p[n]]


def lids(n, p):
    """Doors that every tape unit opens in the same way."""
    x = row.X[n]
    P, mv = op.Part, op.move
    h, r = case.HINGE, case.HINGE_REAR
    c = deck.COLUMN_HINGE
    owner = "columns" if n == 1 else f"unit_{n}"
    return [
        P(f"front_door_{n}", f"Front door, tape unit {n}", p["front_door"], [op.hinge(2, (x + h[0], h[1], h[2]), Z, 88)], ao=(512, 512),
          note="A safety switch stops the unit when the door is opened. The motor of the window sits in the door, behind the grey panel at the hinge."),
        P(f"window_{n}", f"Power window, tape unit {n}", p["window"], [mv(1, (0, 0, -case.WINDOW))], parent=f"front_door_{n}", ao=(256, 256),
          note="It goes up when the operator presses LOAD REWIND and comes down when the tape is unloaded. A cable along its top edge stops it if something is in the way."),
        P(f"rear_door_{n}", f"Rear door, tape unit {n}", p["rear_door"], [op.hinge(3, (x + r[0], r[1], r[2]), Z, 88)], ao=(512, 512),
          note="Lined with foam against the noise of the pumps and blowers."),
        P(f"column_door_{n}", f"Column door, tape unit {n}", p["column_door"], [op.hinge(6, (x + c[0], c[1], c[2]), Z, 92)], parent=owner, ao=(256, 256),
          note="It closes both vacuum columns airtight. Its black head lies over the capstan and the read/write head."),
        P(f"gate_{n}", f"Logic gate, tape unit {n}", p["gate"], [op.hinge(14, (x + 342, 336, 1140), Z, -88)], ao=(512, 512),
          note="Cards with the unit's own logic, wired on the side that looks to the rear. The grey hose blows cooling air in at its foot."),
    ]  # fmt: skip


def kit(m, arts):
    P, mv = op.Part, op.move
    big, mid = (1024, 1024), (512, 512)
    units = {n: row.drive(m, arts, n, n == 1) for n in range(3)}
    con = row.control(m, arts, True)
    for u in (*units.values(), con):
        for o in row.flat(u):
            o.pop("control", None)
    p, cx = units[1], row.X[1]
    k = U(arts, m["print"], row.X["control"], True)
    cards = ctl.cards(k)
    k = k.new()
    x, z = ctl.COLS[1][0] + 18 + (ctl.COLS[1][1] - ctl.COLS[1][0] - 36) * 11 / 18, (ctl.ROWS[1][0] + ctl.ROWS[1][1]) / 2
    ctl.mst_card(k, x, z, 232, 0.01)
    one_card = k.out("one_card")

    parts = []
    for n in (0, 2):
        u = units[n]
        doors = ("front_door", "window", "rear_door", "column_door", "gate")
        inner = {name: [q for q in mine if q not in doors] for name, mine in row.SPLIT.items()}
        body = merge(u, *(q for q in u if q not in (*doors, *inner["deck"], *inner["works"])))
        parts += [
            P(
                f"unit_{n}",
                f"Tape unit {n}",
                body,
                ao=big,
                note="An IBM 3420 Model 6: the tape runs at 125 inches a second, with up to 6250 bytes on an inch.",
            ),
            P(
                f"deck_{n}",
                f"Deck, tape unit {n}",
                merge(u, *inner["deck"]),
                parent=f"unit_{n}",
                ao=big,
                note="A tape is loaded. It runs from the right reel through both columns to the left one.",
            ),
            P(
                f"works_{n}",
                f"Works behind the deck, tape unit {n}",
                merge(u, *inner["works"]),
                parent=f"unit_{n}",
                ao=mid,
                note="Motors, hoses, power supply and AC box at their places, as the customer engineer sees them.",
            ),
        ]
        parts += lids(n, u)

    def about(y, x=0):
        """Middle of a part that is turned round."""
        return (cx + x, y, 300)

    parts += [
        P("frame", "Frame on casters", merge(p, "frame", "sides", "harness", "signal"), ao=big,
          note="A welded frame. The boards in its left side drive the reel motors and the capstan motor."),
        P("top", "Top cover", p["top"], [mv(8, (0, 0, 640))], ao=mid, note="The grille lets the warm air out. The rail above the door comes off with it, so that the deck can pass."),
        P("panel", "Operator's panel", merge(p, "panel", "lamps"), [mv(8, (0, 0, 720))], ao=mid,
          note="The disc shows the address of the unit. Six lamps tell its state, four keys work it by hand, and the meter counts the hours of use."),
        P("reel_file", "File reel", p["reel_file"], [mv(4, (0, -90, 0)), mv(9, (0, -110, 0), (0.6, 1))], parent="deck", ao=mid,
          note="The reel the operator brings from the library, 10 1/2 inches across. A reel in a cartridge can stay in it: the unit opens the cartridge by itself."),
        P("reel_machine", "Machine reel", p["reel_machine"], [mv(4, (0, -90, 0)), mv(9, (0, -40, 0), (0.6, 1))], parent="deck", ao=mid,
          note="It stays on the unit. Air draws the end of the tape round its hub, so nobody has to thread it."),
        P("deck", "Deck", [*merge(p, "deck", "hubs", "head"), *p["tape"][:1]], [mv(9, (0, -12, 0), (0, 0.15)), mv(9, (0, 0, 580), (0.15, 0.6)), mv(9, (0, -428, 0), (0.6, 1))], ao=big,
          note="A heavy casting that carries the reels, the threading channels, the capstan and the head. The two curved black pieces hold the cartridge and blow air at the reel."),
        P("cover_left", "Left side cover", p["side_covers"][:1], [op.hinge(5, (cx - 355, deck.DECK, 600), Z, -90, (0, 0.6)), mv(5, (40, 0, 0), (0.2, 0.35)), mv(5, (0, -830, 0), (0.35, 1))], ao=(256, 256),
          note="It covers the vacuum switches that feel where the loop of tape is."),
        P("cover_right", "Right side cover", p["side_covers"][1:], [op.hinge(5, (cx + 355, deck.DECK, 600), Z, 90, (0, 0.6)), mv(5, (-96, 0, 0), (0.2, 0.35)), mv(5, (0, -830, 0), (0.35, 1))], ao=(256, 256),
          note="A plain cover."),
        P("columns", "Vacuum columns", [*p["columns"], *p["tape"][1:]], [mv(7, (0, -590, 0), (0, 0.55)), mv(7, (-188, 0, 0), (0.55, 1))], ao=big,
          note="Vacuum pulls a loop of tape down into each column. The light loops follow the capstan at once, while the heavy reels catch up later."),
        P("motor_file", "Motor of the file reel", p["motor_file"], [mv(9, (0, 8, 0), (0, 0.08)), mv(13, (0, -338, 0))], ao=mid, note="A direct current motor on the shaft of the reel. The housing at its end lets air in to lock the reel on its hub."),
        P("motor_machine", "Motor of the machine reel", p["motor_machine"], [mv(9, (0, 8, 0), (0, 0.08)), mv(13, (0, -338, 0))], ao=mid, note="Each reel has a motor of its own. Vacuum switches in the columns tell it when to turn."),
        P("motor_capstan", "Capstan motor", p["capstan"], [mv(9, (0, 8, 0), (0, 0.08)), mv(13, (0, -338, 0))], ao=mid, note="It starts and stops the tape at every block. Its light armature reaches full speed in about a thousandth of a second."),
        P("small_works", "Light source and cartridge motor", p["small"], [mv(9, (0, 8, 0), (0, 0.08)), mv(13, (0, -338, 0))], ao=mid, note="One lamp feeds the light guides that watch the tape. The round motor opens the cartridge."),
        P("air", "Transfer valve and air hoses", merge(p, "valve", "hoses", "canister", "gate_hose"), ao=mid, note="The cream cylinder leads the vacuum first to the threading channels, then to the columns. The hoses also cool the motors."),
        P("shelf", "Cooling blower and air box", p["shelf"], ao=mid, note="It blows air through the logic gate and the motors."),
        P("pneumatic", "Pneumatic supply", merge(p, "pneumatic", "belts"), [mv(10, (0, -360, 0), (0, 0.27)), mv(10, (-60, 0, 0), (0.25, 0.35)), op.hinge(10, about(107, 178), Z, 180, (0.35, 0.65)), mv(10, (60, -607, 0), (0.65, 1))], ao=mid,
          note="One motor drives two pumps with belts: the vacuum pump above and the pressure pump below."),
        P("belt_covers", "Belt covers", p["belt_covers"], [], ao=(256, 256), note="The card lists the parts that are changed at fixed times, such as the cleaner block and the vacuum tubing."),
        P("supply", "Power supply", p["supply"], [mv(11, (150, -270, 0), (0, 0.25)), op.hinge(11, about(141, -55), Z, 180, (0.25, 0.5)), mv(11, (65, -330, 0), (0.5, 0.65)), mv(11, (0, 0, 470), (0.65, 0.85)), mv(11, (0, -280, 0), (0.85, 1))], ao=mid,
          note="It makes the direct voltages of the unit: 48, 12, 6 and 4 volts. The fuses are on its rear."),
        P("ac_box", "AC box", p["ac_box"], [mv(12, (45, -320, 0), (0, 0.2)), op.hinge(12, about(217, -239), Z, 180, (0.2, 0.4)), mv(12, (-45, -610, 0), (0.4, 0.6)), mv(12, (0, 0, 880), (0.6, 0.8)), mv(12, (380, 0, 0), (0.8, 1))], ao=mid,
          note="Power comes in here from the tape control. The three circuit protectors guard the motors."),
        *lids(1, p),
        P("control", "Tape control", merge(con, "frame", "sides", "panel", "lamps", "dc", "ac", "cables"), ao=big,
          note="An IBM 3803 Model 2 joins up to eight tape units to a channel of the computer."),
        P("control_gate", "Logic gate, tape control", merge(con, "gate", "boards", "ce_panel"), parent="control", ao=big,
          note="Its rear shows the wired sides of five boards and the panel of the customer engineer, who can stop the control unit here and step it by hand."),
        P("control_front", "Front door, tape control", con["front_door"], [op.hinge(2, (row.X["control"] + ctl.HINGE[0], ctl.HINGE[1], 700), Z, 88)], ao=mid, note="A plain cover in the colour of the computer room."),
        P("control_rear", "Rear door, tape control", con["rear_door"], [op.hinge(3, (row.X["control"] + ctl.HINGE_REAR[0], ctl.HINGE_REAR[1], 700), Z, 88)], ao=mid, note="Behind it are the panel of the customer engineer and the connectors of the tape units."),
        P("control_top", "Top cover, tape control", con["top"], [mv(15, (0, 0, 840), (0, 0.45))], ao=mid, note="The grille lets the warm air of the logic gate out."),
        P("card_covers", "Card covers", con["card_covers"], [mv(15, (0, -38, 0), (0, 0.12)), mv(15, (0, 0, 860), (0.15, 0.5)), mv(15, (0, -602, 0), (0.5, 0.75))], ao=mid, note="Steel with a yellow chromate finish. They keep the cooling air between the cards."),
        P("cards", "Logic cards", [cards], ao=mid, note="Monolithic circuits, IBM's name for its first integrated circuits, under square metal caps."),
        P("card", "One logic card", [one_card], [mv(15, (0, -80, 0), (0.6, 0.8))], ao=(128, 128), note="The latch at its edge draws it out of the board."),
        P("dc_cover", "Cover of the DC supply", ctl_cover(con, k), [op.hinge(15, (row.X["control"], -254, 334), (1, 0, 0), 84, (0.75, 1))], ao=mid, note="It turns down on the hinge at its foot. The capacitors and boards behind it are an estimate: no picture of them was found."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": [*(f"{q}_{n}" for q in ("drive", "deck", "works") for n in range(3)), "control"],
        "at": (0, 0, 0),
    }


def ctl_cover(con, k):
    """The cover without the strip that holds it shut."""
    import bpy

    for o in con["dc_cover"]:
        bpy.data.objects.remove(o)
    return [ctl.dc_cover(k.new(), False)]
