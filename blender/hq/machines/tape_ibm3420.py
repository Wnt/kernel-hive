"""IBM 3803 Model 2 Tape Control with three IBM 3420 Model 6 Magnetic Tape Units in one row, 3048 mm wide.

Origin on the floor under the middle of the row, front -Y, millimetres. The 3803 stands at the left, as its plan wants its left side free; the
tape units 0, 1 and 2 follow. By hand: front and rear doors, and the power window that slides inside each front door.
Sources: tape_ibm3420.sources.md.
"""

import pipeline as pl
from machines import ibm7094_kit as kit
from machines import paint
from machines import tape_ibm3420_art as pic
from machines import tape_ibm3420_case as case
from machines import tape_ibm3420_ctl as ctl
from machines import tape_ibm3420_deck as deck
from machines import tape_ibm3420_foot as foot
from machines import tape_ibm3420_rear as rear
from machines.tape_ibm3420_kit import U

X = {"control": -1143, 0: -381, 1: 381, 2: 1143}
LIT = {"ready": "#3dffa8", "select": "#fff0c8", "tape_indicate": "#fff0c8", "control_power": "#fff3d6"}


def art(a):
    return pic.artwork(a)


def about(name):
    words = name.split("_")
    if words[0] == "lamp":
        return {"on": LIT.get(name[5:].rstrip("_012"), "#ff4a3c")}
    if words[1] == "control":
        x, front = X["control"], words[2] == "front"
        h = ctl.HINGE if front else ctl.HINGE_REAR
        return {
            "name": f"{words[2].capitalize()} door, tape control",
            "at": (x + h[0], h[1], h[2]),
            "open": {"axis": (0, 0, 1), "deg": 88, "time": 1.8},
        }
    n = int(words[2])
    if words[1] == "window":
        return {
            "name": f"Power window, tape unit {n}",
            "rides": f"door_front_{n}",
            "open": {"move": (0, 0, -case.WINDOW), "time": 2.2},
        }
    h = case.HINGE if words[1] == "front" else case.HINGE_REAR
    return {
        "name": f"{words[1].capitalize()} door, tape unit {n}",
        "at": (X[n] + h[0], h[1], h[2]),
        "open": {"axis": (0, 0, 1), "deg": 88, "time": 1.8},
    }


# meshes of their own, because one shade map does not hold all pieces of a unit: the deck, and the round things behind it
SPLIT = {
    "deck": ("deck", "side_covers", "hubs", "reel_file", "reel_machine", "head", "columns", "tape", "column_door"),
    "works": (
        "motor_file",
        "motor_machine",
        "capstan",
        "small",
        "valve",
        "hoses",
        "canister",
        "gate_hose",
        "harness",
        "supply",
        "ac_box",
        "signal",
    ),
}


def materials(a):
    return {
        "print": kit.print_material(a, "tape_ibm3420"),
        "glass": pl.material("tape_ibm3420_glass", "#ffffff", 0.06, tex=f"{a}/tape_ibm3420_glass.png", blend=True),
        "ground": pl.material("tape_ibm3420_ground", pic.FLAT["frame"][0], 0.6),
    }


def drive(m, arts, n, fine=False):
    """{part: [objects]} of tape unit n."""

    def k():
        return U(arts, m["print"], X[n], fine)

    g = m["glass"]
    p = {
        "frame": case.frame(k()), "top": case.top(k()), "sides": case.sides(k(), 1 if n == 2 else 0),
        "front_door": case.front_door(k(), g, n), "window": case.window(k(), g, n), "rear_door": case.rear_door(k(), n),
        "deck": [deck.deck(k())], "side_covers": deck.side_covers(k()), "hubs": [deck.hubs(k())], "reel_file": [deck.reel(k(), "reel_file")],
        "reel_machine": [deck.reel(k(), "reel_machine")], "head": [deck.head(k())], "columns": [deck.columns(k())], "tape": deck.tape(k(), n),
        "column_door": deck.column_door(k(), g), "motor_file": [rear.reel_motor(k(), True)], "motor_machine": [rear.reel_motor(k(), False)],
        "capstan": [rear.capstan_motor(k())], "small": [rear.small_works(k())], "valve": [rear.valve(k())], "hoses": [rear.hoses(k())],
        "canister": [rear.canister(k())], "gate": [rear.gate(k())], "gate_hose": [rear.gate_hose(k())], "harness": [rear.harness(k())],
        "shelf": [rear.shelf(k())], "pneumatic": [foot.pneumatic(k())], "belt_covers": [foot.covers(k())],
        "supply": [foot.supply(k())], "ac_box": [foot.ac_box(k())], "signal": [foot.signal(k())],
    }  # fmt: skip
    p["belts"] = [foot.drive(k())] if fine else []  # behind the belt covers
    p["panel"], p["lamps"] = case.panel(k(), n)
    return p


def control(m, arts, fine=False):
    """{part: [objects]} of the 3803."""

    def k():
        return U(arts, m["print"], X["control"], fine)

    p = {
        "frame": [ctl.frame(k())], "top": [ctl.top(k())], "sides": ctl.sides(k()), "front_door": ctl.front_door(k()), "rear_door": ctl.rear_door(k()),
        "gate": [ctl.gate(k())], "boards": [ctl.boards(k())], "card_covers": [ctl.card_side(k())], "ce_panel": [ctl.ce_panel(k())],
        "dc": [ctl.dc_supply(k())], "dc_cover": [ctl.dc_cover(k())], "ac": [ctl.ac_box(k())], "cables": [ctl.cables(k())],
    }  # fmt: skip
    p["panel"], lamp = ctl.panel(k())
    p["lamps"] = [lamp]
    return p


def flat(parts):
    return [o for obs in parts.values() for o in obs]


def build(a, arts):
    m = materials(a)
    groups = {}
    for n in range(3):
        p = drive(m, arts, n)
        for name, mine in SPLIT.items():
            groups[f"{name}_{n}"] = flat({q: p.pop(q) for q in mine})
        groups[f"drive_{n}"] = flat(p)
    groups["control"] = flat(control(m, arts))
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(arts, m), "far_size": 1024,
        "ao_size": {g: {"works": (1024, 1024), "deck": (1024, 1024), "drive": (2048, 1024)}.get(g[:-2], (2048, 2048)) for g in groups}, "under": 60,
    }  # fmt: skip


def far(arts, m):
    """The row from across the hall."""
    kit.dull("tape_ibm3420_print")
    out = []
    for n, x in X.items():
        k = U(arts, m["print"], x)
        f, w = case.F, case.W
        back = ctl.B if n == "control" else case.B
        front = f + 60 if n == "control" else deck.DECK + 4
        k.slab(-w, w, front, back, 60, 1524, "charcoal")
        k.slab(-w + 14, w - 14, f + 30, back - 30, 0, 60, "black")
        k.slab(-w + 4, w - 4, back, back + 0.6, 70, 1500, "white")
        if n == "control":
            k.slab(-w, w, f, f + 60, 84, ctl.DOOR, "blue")
            k.slab(-w, w, f + 6, f + 60, ctl.DOOR, 1524, "charcoal")
            k.show("plate3803", 106, 21, w - 100, f - 0.8, ctl.DOOR - 48)
        else:
            for x0, x1, z0, z1, c in ((-w, -w + 14, 62, 1522, "alu"), (w - 14, w, 62, 1522, "alu"), (-w + 14, w - 14, 1500, 1522, "alu"), (-w + 14, w - 14, 62, 84, "alu"),
                                      (-w + 14, -159, 84, 1090, "grey"), (159, w - 14, 84, 1090, "grey")):  # fmt: skip
                k.slab(x0, x1, f, f + 60, z0, z1, c, floor=False)
            for x0, x1 in (
                (-w, -w + 14),
                (w - 14, w),
            ):  # the box behind the door is open to the deck, as the bake must see it
                k.slab(x0, x1, f + 60, front, 60, 1524, "charcoal")
            k.slab(-w + 14, w - 14, f + 60, front, 1500, 1524, "charcoal")
            k.slab(-w + 14, w - 14, front - 4, front - 1, 1090, 1500, "white")
            k.slab(-159, 159, front - 8, front - 1, 84, 1090, "column")
            k.slab(-40, 11, deck.DECK - 58, front - 4, 1172, 1288, "black")
            k.slab(-170, 170, f - 1, f + 12, 1083, 1173, "blue")
            k.disc("reel_machine", -deck.HUB, deck.DECK - 32.4, deck.AXIS, deck.REEL, 16)
            k.disc("reel_file", deck.HUB, deck.DECK - 32.4, deck.AXIS, deck.REEL, 16)
            k.slab(-200, 200, -225, -10, 1524, 1698, "charcoal")
            k.slab(-214, 214, -245, -225, 1559, 1702, "white")
            k.show(f"upper_{n}", 428, 77, 0, -245.6, 1663)
        out.append(k.out(f"far_{n}"))
    return out


def open_kit(a, arts):
    from machines import tape_ibm3420_open

    return tape_ibm3420_open.kit(materials(a), arts)
