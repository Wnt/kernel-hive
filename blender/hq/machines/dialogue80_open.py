"""The Dialogue 80 as separate parts with their motions. Desk frame, millimetres.

Two terminals stand side by side, 1.1 m apart, with their backs to a wall: everything goes up or forward, nothing further than
0.6 m sideways and nothing behind the desk.
"""

import openable as op
from machines import dialogue80_case as dc
from machines import dialogue80_inside as di
from machines import dialogue80_keys as dk
from machines import dialogue80_layout as lay
from machines import place
from machines.dialogue80_inart import open_art
from machines.vt100_open import share, take

STEPS = (
    "Unplug the mains cord and the data lead",
    "Lift the upper half of the housing",
    "Take the front bezel off",
    "Pull the socket off the tube's neck and the cup off its bulb",
    "Lift out the picture tube",
    "Draw the logic board up out of its guides",
    "Lift out the monitor board and the power supply",
    "Lift the lower half of the housing off the foot",
    "Unclip the black plate of the keyboard",
    "Undo six screws and lift off the keyboard's upper shell",
    "Unplug the lead and lift out the key mechanism",
    "Take the circuit board off the mechanism and pull the key tops",
)


def kit(a, arts, closed, keys_at):
    m = di.metal(a)
    term, keys, cables, glass = (closed[n] for n in ("terminal", "keyboard", "cables", "screen"))
    names = {o: o.name.split(".")[0] for o in (*term, *keys, *cables)}
    for o in (*term, *keys):
        for q in o.data.materials:
            if q:
                m.setdefault(q.name.split(".")[0], q)
    top, ring = take(term, "housing_top"), take(term, "ring", "front", "d_cray")
    edge, low = take(term, "tube_edge"), take(term, "housing_low", "housing_lip", "knob")
    plate, upper = take(keys, "kplate", "kwall", "d_label"), take(keys, "kupper")
    caps, frame = take(keys, "caps", "caplamp"), take(keys, "kframe")
    lead = [o for o in cables if min(v.co.y for v in o.data.vertices) < -200]
    rear = [o for o in cables if o not in lead]
    cup, cup_at = di.anode(m, arts)
    new = {"logic": di.logic(m, arts), "crt": di.crt(m, arts), "neck": di.neck_socket(m, arts), "mon": di.monitor(m, arts), "psu": di.supply(m, arts),
           "low": di.cage(m), "ring": di.liner(m)}  # fmt: skip
    kn = {"board": di.key_board(m, arts), "frame": di.key_frame(m, arts), "plug": di.key_plug(m, arts), "screws": di.key_screws(m, arts),
          "low": di.key_bosses(m), "plate": di.tongues(m)}  # fmt: skip
    place([*cup, *(o for v in new.values() for o in v)], lay.TERM)
    place([o for v in kn.values() for o in v], keys_at)
    old = [o for o in names if o.name]
    share(old, [*cup, *(o for v in (*new.values(), *kn.values()) for o in v)])

    def end(node, at, out, spread=(0, 0, 0), by=lay.TERM):
        return op.end(node, tuple(p + q for p, q in zip(at, by, strict=True)), out, spread)

    P, mv = op.Part, op.move
    parts = [
        P("base", "Foot", term, ao=(1024, 512), note="It lifts the display off the desk. The sockets and two rows of small switches open at its rear."),
        P("cable_rear", "Mains cord and data lead", rear, [mv(1, (0, 13, 0))], note="The data lead is RS-232. A second socket beside it takes a printer."),
        P("panel_top", "Upper housing", top, [mv(2, (0, 0, 640))], ao=(1024, 1024), note="Moulded plastic with air slots along the rear edge."),
        P("panel_front", "Front bezel", [*ring, *new["ring"]], [mv(3, (0, -120, 0), (0, 0.4)), mv(3, (0, 0, 300), (0.35, 1))], ao=(1024, 1024),
          note="Cray put its own name where Ampex printed Dialogue 80."),
        P("crt", "Picture tube", [*new["crt"], *edge], [mv(5, (0, 0, 297), (0, 0.8)), mv(5, (0, -108, 0), (0.7, 1))], note="12 inches, white phosphor, with its deflection coil. The bulb is under vacuum."),
        P("screen", "Screen", glass, [], "crt", note="24 lines of 80 characters and a status line."),
        P("connector_neck", "Neck socket", new["neck"], [mv(4, (0, 15, -2)), mv(5, (0, 0, 297), (0, 0.8)), mv(5, (0, -84, 0), (0.7, 1))], note="Feeds the electron gun."),
        P("connector_anode", "Anode cup", cup, [mv(4, (0, 42, 36)), mv(5, (0, 0, 297), (0, 0.8)), mv(5, (0, -68, 0), (0.7, 1))], note="Brings the high voltage to the tube."),
        P("monitor_board", "Monitor board", new["mon"], monitor_moves(), note="Deflection, video and high voltage. Its layout is our estimate."),
        P("psu", "Power supply", new["psu"], [mv(7, (0, 0, 165), (0, 0.4)), mv(7, (-290, -40, 0), (0.4, 0.75)), mv(7, (0, 0, -155), (0.75, 1))],
          note="Transformer, capacitors and regulators. Its layout is our estimate."),
        P("logic_board", "Logic board", new["logic"], logic_moves(), note="A Z80 processor, twelve 4027 memory chips and an SMC display controller. The tab at its lower edge carries both data sockets."),
        P("housing_low", "Lower housing", [*low, *new["low"]], [mv(8, (0, 0, 78))], ao=(1024, 1024), note="The brightness control hangs under its right front corner."),
        P("kb_base", "Keyboard bottom shell", [*keys, *kn["low"]], ao=(1024, 512), note="Four pads, three screw pillars and a hole for the lead."),
        P("cable_keyboard", "Keyboard lead", lead, note="It goes to the front of the foot."),
        P("panel_plate", "Black top plate", [*plate, *kn["plate"]], [mv(9, (0, 0, 117), (0, 0.55)), mv(9, (0, -232, 0), (0.55, 1))],
          ao=(1024, 512), note="Six tabs at the rear and a snap fit in front. Cray's label sits in its corner."),
        P("panel_upper", "Keyboard upper shell", upper, [mv(10, (0, 0, 40), (0.3, 0.5)), mv(10, (0, -226, 0), (0.5, 0.9)), mv(10, (0, 0, -18), (0.9, 1))], ao=(1024, 512),
          note="Light plastic with the rim that shows round the black plate."),
        P("screws_upper", "Shell screws", kn["screws"], [mv(10, (0, 4, 24), (0, 0.3)), mv(10, (0, 0, 20), (0.3, 0.5)), mv(10, (0, -226, 0), (0.5, 0.9))],
          note="Four slotted brass screws at the sides and two cross-head screws at the rear."),
        P("connector_keys", "Lead plug", kn["plug"], [mv(11, (0, 3, 12), (0, 0.2)), mv(11, (0, 0, 58), (0.2, 0.45))], note="Joins the lead to the circuit board."),
        P("kb_board", "Keyboard circuit board", kn["board"], [mv(11, (0, 0, 55), (0.45, 1))], note="It senses the keys by capacitance: one copper pad under each."),
        P("kb_frame", "Key mechanism", [*frame, *kn["frame"]], [mv(11, (0, 0, 55), (0.45, 1)), mv(12, (0, 0, 45), (0.5, 1))], note="Under each of the 98 keys a black slider rides on a violet spring."),
        P("keycaps", "Key tops", caps, [mv(11, (0, 0, 55), (0.45, 1)), mv(12, (0, 0, 88), (0, 0.5))], ao=(1024, 512), note="98 keys. The blue-black ones edit the page and drive the printer."),
    ]  # fmt: skip
    fly = dc.at_box(di.MON[0] - 34, di.MON[1] + 112, di.MON[2] + 128)
    sock = dc.at_panel(lay.CX + 12, 283, lay.CW - 12)
    plug = dk.spot(*di.J01)
    hole = (*lay.CORD, dk.FLOOR + 8)
    cables = [
        {"wires": ["#a8322c"], "r": 1.9, "a": end("connector_anode", (cup_at[0] + 3, cup_at[1] + 6, cup_at[2] + 8), (0.7, 0.3, 0.5)), "b": end("monitor_board", fly, (-0.8, 0, 0.6))},
        {"wires": ["#d2b232", "#2f7a4a", "#b0302a", "#1d1d1f", "#4a5ea0"], "r": 0.9, "a": end("connector_neck", sock, (0.95, 0.1, 0.1), (0, 0, 3)),
         "b": end("monitor_board", dc.at_box(di.MON[0] - 6, di.MON[1] + 146, di.MON[2] + 40), (-0.6, 0.3, 0.6), (0, 0, 3.2)), "reach": [45, 45]},
        {"wires": ["#b0302a", "#1d1d1f", "#d2b232", "#2f7a4a", "#e2e0d6", "#6a4630"], "r": 0.7, "a": end("connector_keys", (plug[0] - 12, plug[1], plug[2] + 4), (-0.75, 0.45, -0.3), (2.6, 0, 0), keys_at),
         "b": end("kb_base", (hole[0], hole[1], hole[2]), (0.5, 0.05, 0.9), (0.8, 0, 0), keys_at), "reach": [14, 14]},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["terminal", "keyboard", "cables", "screen"],
        "at": (0, 0, 0),
        "cables": cables,
    }


def logic_moves():
    """Up along the guides, to the right of the housing, half a turn so that the parts look forward, and down behind its corner."""
    mid = tuple(p + q for p, q in zip(dc.at_box(0, lay.BU, 120), lay.TERM, strict=True))
    up = (0, 36, 332)
    return [
        op.move(6, up, (0, 0.4)),
        op.move(6, (368, 71, 0), (0.4, 0.8)),
        op.hinge(6, mid, (0, 0, 1), 180, (0.64, 0.86)),
        op.move(6, (0, 0, -318), (0.86, 1)),
    ]


def monitor_moves():
    """Up, over to the place above the logic board, a quarter turn so that its parts look forward."""
    x, u, v = di.MON
    mid = tuple(p + q for p, q in zip(dc.at_box(x - 15, u + 75, v + 85), lay.TERM, strict=True))
    return [
        op.move(7, (0, 0, 335), (0, 0.45)),
        op.move(7, (255, 0, 0), (0.45, 1)),
        op.hinge(7, mid, (0, 0, 1), 90, (0.55, 1)),
    ]


__all__ = ["open_art"]
