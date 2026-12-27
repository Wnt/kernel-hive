"""The IBM 3036 as separate parts with their motions; display A, one diskette drive and gate A are taken apart.

Order of the display: installation book INST 120 (keyboard, front cover, side covers, top cover). Where the parts are set down is ours: on the
floor in front, so that a visitor sees them all. The gates come out to the rear, where their doors are, and are carried over the desk.
"""

import geo
import openable as op
from machines import desk_ibm3036_case as case
from machines import desk_ibm3036_display as display
from machines import desk_ibm3036_gates as gates
from machines import desk_ibm3036_layout as lay
from machines import desk_ibm3036_panel as panel
from machines import desk_ibm3036_tube as tube
from machines import ibm7094_kit as kits
from machines.dasd_ibm3350_open import late
from machines.desk_ibm3036_notes import NOTES
from machines.vt100_open import share

STEPS = (
    "Roll the chair aside",
    "Open the door of the error indicators and fold the control panel down",
    "Open the front door and draw out a diskette drive",
    "Take the keyboard of display A down and lift its plates off",
    "Take off the front cover, the rear cover and the side covers",
    "Slide the top cover forward and off",
    "Take out the analog card with its shield and the high voltage supply",
    "Take out the two card gates",
    "Lift out the picture tube",
    "Open the rear doors, carry gate A to the front and draw a card",
    "Carry gate C to the front",
)
Z = (0, 0, 1)
A = lay.DISPLAY_A


def bounds(obs):
    co = [v.co for o in obs for v in o.data.vertices]
    return [(min(c[i] for c in co), max(c[i] for c in co)) for i in range(3)]


def carry(step, obs, to, *first, over=None, span=(0, 1), foot=1.0):
    """Set the objects down on the floor with their middle at `to`: after the moves in `first` they rise until their lower edge is `over` high."""
    (x0, x1), (y0, y1), (z0, _) = bounds(obs)
    d = [to[0] - (x0 + x1) / 2, to[1] - (y0 + y1) / 2]
    for f in first:
        d = [d[0] - f[0], d[1] - f[1]]
    z = z0 + sum(f[2] for f in first)
    up = max(0.0, over - z) if over else 0.0
    legs = [*first, *([(0, 0, up)] if up else []), (*d, 0), (0, 0, foot - z - up)]
    return late(step, *span, *legs)


def kit(a, arts, made):
    groups, glass, m = made
    sort = {}
    for obs in groups.values():
        for o in obs:
            o.pop("control", None)
            sort.setdefault(o["part"] if obs is not groups["display_b"] else "b_" + o["part"], []).append(o)
    lit = [o for o in sort["b_tube"] if o.name.startswith("tube_edge_picture")]
    sort["b_tube"] = [o for o in sort["b_tube"] if o not in lit]
    geo.one_surface([glass, *sort["tube"], *sort["b_tube"], *lit])
    art, mat = arts["in"], kits.print_material(a, "desk_ibm3036_in")
    put = _put()
    flat = lambda obs: kits.swatch(put(obs, A), arts["shut"], m)  # noqa: E731
    bits = {n: [o for o in sort["cover"] if o.name.startswith(n)] for n in ("front_bits", "shadow", "lock")}
    old = sort.pop("case")
    cov = {n: flat([o]) for n, o in display.covers(m).items()}
    shield, card = tube.analog(art, mat)[::-1]
    new = {
        "crt": flat(tube.crt(art, mat, m)), "chassis": put(tube.chassis(art, mat), A), "supply": put(tube.supply(art, mat), A), "analog": put(card, A), "shield": put(shield, A),
        "gate_l": put(tube.card_gate(art, mat, -1), A), "gate_r": put(tube.card_gate(art, mat, 1), A), "keys_in": put(tube.keys_inside(art, mat), A), "one": put(gates.one_card(art, mat)),
    }  # fmt: skip
    share([o for obs in sort.values() for o in obs], [o for obs in new.values() for o in obs])
    for o in old:
        geo.bpy.data.objects.remove(o)
    parts = []

    def P(key, obs, motions=(), ao=(512, 512), parent=None):
        name, note = NOTES[key]
        parts.append(op.Part(key, name, obs, list(motions), parent=parent, ao=ao, note=note))

    w, big = lay.way, (1024, 1024)
    front, right = w((0, -1, 0)), w((1, 0, 0))  # of display A
    f = lambda v, d: tuple(q * d for q in v)  # noqa: E731
    P("chair", sort["chair"], late(1, 0, 1, (0, -900, 0), (1434, 0, 0), (0, 370, 0)))
    P(
        "desk",
        sort["top_11"]
        + sort["top_10"]
        + sort["top_12"]
        + sort["covers_11"]
        + sort["covers_12"]
        + sort["side_10"]
        + sort["north_10"],
        ao=(2048, 2048),
    )
    P("frame", sort["frame_10"] + sort["frame_11"] + sort["frame_12"] + sort["inner_fixed"], ao=big)
    P("sign", sort["housing"] + sort["sign"] + sort["panel_inside"])
    d = panel.about("door_indicator")
    P("door_indicator", sort["panel_door"], [op.hinge(2, d["at"], Z, panel.DOOR, span=(0, 0.45))])
    d = panel.about("flap_panel")
    P("flap_panel", sort["panel_flap"], [op.hinge(2, d["at"], d["open"]["axis"], panel.FLAP, span=(0.45, 1))])
    P("door_front", sort["door_front"], [op.hinge(3, case.about("door_front")["at"], Z, -175, span=(0, 0.35))])
    body = sort["drive_b_body"]
    P("drive", body, late(3, 0.35, 0.8, f(right, 700), (0, 0, -371)))
    at = lay.out(lay.local(((*gates.DRIVE["b"][0],), gates.DRIVE["b"][1]), (27, 146, 0)))
    P("drive_cover", sort["drive_b_cover"], [op.hinge(3, at, Z, 38, span=(0.8, 0.92))], ao=None, parent="drive")
    P("diskette", sort["drive_b_diskette"], [op.move(3, f(right, 105), span=(0.92, 1))], ao=None, parent="drive")
    P("drive_a", sort["drive_a_body"] + sort["drive_a_cover"] + sort["drive_a_diskette"])
    keys = sort["kb_pan"] + sort["keys"] + new["keys_in"]
    P("keyboard", keys, carry(4, keys + sort["kb_front"], (60, -1230), (0, 0, 60), f(front, 460), span=(0, 0.6)))
    shift = _shift(keys + sort["kb_front"], (60, -1230))
    for key, group, to, t in (
        ("key_plate_front", "kb_front", (560, -1200), (0.6, 0.8)),
        ("key_plate_rear", "kb_rear", (560, -800), (0.8, 1)),
    ):
        (x0, x1), (y0, y1), (z0, _) = bounds(sort[group])
        go = (to[0] - (x0 + x1) / 2 - shift[0], to[1] - (y0 + y1) / 2 - shift[1])
        P(
            key,
            sort[group],
            late(4, *t, (0, 0, 160), (*go, 0), (0, 0, 1 - z0 - shift[2] - 160)),
            ao=(256, 256),
            parent="keyboard",
        )
    P(
        "cover_front",
        cov["front"] + bits["front_bits"],
        carry(5, cov["front"], (-60, -1720), f(front, 420), span=(0, 0.25)),
        ao=(256, 256),
    )
    P(
        "cover_rear",
        cov["rear"],
        carry(5, cov["rear"], (1640, -1720), f(front, -90), over=1320, span=(0.25, 0.55)),
        ao=(256, 256),
    )
    P(
        "cover_right",
        cov["right"] + bits["lock"],
        carry(5, cov["right"], (560, -1700), f(right, 120), over=1320, span=(0.55, 0.78)),
        ao=(256, 256),
    )
    P(
        "cover_left",
        cov["left"],
        carry(5, cov["left"], (290, -1700), f(right, -120), over=1320, span=(0.78, 1)),
        ao=(256, 256),
    )
    P("cover_top", cov["top"], carry(6, cov["top"], (1060, -1560), f(front, 60), (0, 0, 90), f(front, 560)))
    P("shield", new["shield"], carry(7, new["shield"], (-1640, -1700), over=1320, span=(0, 0.35)), ao=(256, 256))
    P("analog", new["analog"], carry(7, new["analog"], (-1450, -1700), over=1320, span=(0.3, 0.7)), ao=(256, 256))
    P(
        "supply",
        new["supply"],
        carry(7, new["supply"], (-1250, -1690), f(right, -150), over=1320, span=(0.6, 1)),
        ao=(256, 256),
    )
    P(
        "card_gate_l",
        new["gate_l"],
        carry(8, new["gate_l"], (-1050, -1700), f(front, -150), over=1320, span=(0, 0.6)),
        ao=None,
    )
    P(
        "card_gate_r",
        new["gate_r"],
        carry(8, new["gate_r"], (-830, -1700), f(front, -150), over=1320, span=(0.4, 1)),
        ao=None,
    )
    whole = sort["bezel"] + sort["tube"] + new["crt"]
    P("tube", whole, carry(9, whole, (-600, -1250), f(front, 500)))
    P("screen", [glass], ao=None, parent="tube")
    P("chassis", new["chassis"] + sort["base"] + bits["shadow"])
    for n in "abcd":
        d = case.about(f"door_{n}")
        P(
            f"door_{n}",
            sort[f"door_{n}"],
            [op.hinge(10 if n in "ab" else 11, d["at"], Z, d["open"]["deg"], span=(0, 0.25))],
        )
    P(
        "gate_a",
        sort["gate_a"],
        carry(10, sort["gate_a"], (-2050, -1250), f(right, -290), over=1360, span=(0.2, 0.9)),
        ao=big,
    )
    P("logic_card", new["one"], [op.move(10, f(right, 130), span=(0.9, 1))], ao=None, parent="gate_a")
    P("gate_b", sort["gate_b"], ao=big)
    P(
        "gate_c",
        sort["gate_c"],
        carry(11, sort["gate_c"], (2150, -380), f(front, -330), over=1360, span=(0.25, 1)),
        ao=big,
    )
    P("display_b", [o for n, obs in sort.items() if n.startswith("b_") for o in obs], ao=big)
    P("screen_b", lit, ao=None)
    keep = {o for p in parts for o in p.objs}
    for o in [o for o in geo.bpy.data.objects if o.type == "MESH" and o not in keep]:
        geo.bpy.data.objects.remove(o)
    return {"parts": parts, "steps": STEPS, "replaces": [*groups, "screen"], "at": (0, 0, 0)}


def _shift(obs, to, foot=1.0):
    (x0, x1), (y0, y1), (z0, _) = bounds(obs)
    return (to[0] - (x0 + x1) / 2, to[1] - (y0 + y1) / 2, foot - z0)


def _put():
    from machines import desk_ibm3036

    return lambda obs, place=((0, 0, 0), 0.0): desk_ibm3036.put(obs, place)
