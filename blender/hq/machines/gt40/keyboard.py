"""LK40 keyboard of the GT40, only the version that opens: `build.py -- gt40_keyboard <dir> --open`.

The closed keyboard belongs to the desk set of model.py; the insides are in keyboard_inside.py.
Order after the assembly drawing: four flat-head screws from below hold the lid; everything else stands on the base.
"""

import math

import geo
import openable as op
from machines import place
from machines.gt40 import desk as gt40_desk, model as gt40
from machines.gt40 import keyboard_inside as ki
from machines.gt40.model import art
from machines.gt40.keyboard_art import open_art
from machines.gt40.open import share, take

STEPS = (
    "Undo the four screws under the keyboard",
    "Lift the lid off over the keys",
    "Unplug the flat cable from the large key board",
    "Lift the large key board off its brackets",
    "Lift out the cursor keys",
    "Lift out the transmitter board and the loudspeaker",
    "Pull the keycaps off their stems",
)


def turn(x, y):
    a = math.radians(gt40_desk.KTURN)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def open_kit(a, arts):
    low = op.closed(gt40.build(a, arts), "keyboard")["keyboard"]
    m = ki.metals(a, gt40.materials)
    lid, caps = take(low, "lid", "lidfront"), take(low, "caps")[0]
    # back to its own frame: the pads are told apart by x there
    back = geo.Vector(gt40_desk.KPOS) + geo.Vector(gt40.AT)
    geo.move(caps, tuple(-back))
    geo.move(caps, (0, 0, 0), (0, 0, -gt40_desk.KTURN))
    main, pad = ki.split_caps(caps)
    big, small = ki.main_board(m, arts), ki.cursor_board(m, arts)
    plug, p = ki.plugs(m, arts)
    for o in (*big, *small, *plug):
        gt40_desk.lay(o)
    new = {
        "base": ki.base_inside(m, arts),
        "lid": ki.lid_inside(m, arts),
        "screws": ki.screws(m, arts),
        "sender": ki.sender(m, arts),
        "speaker": ki.loudspeaker(m, arts),
    }
    mine = [*big, *small, *plug, *(o for v in new.values() for o in v)]
    place([*mine, main, pad], gt40_desk.KPOS, gt40_desk.KTURN)
    place([*mine, main, pad], gt40.AT)
    share([*low, *lid, main], [*mine, pad])

    def end(node, at, out, spread=(0, 0, 0)):
        q = [u + v for u, v in zip(gt40_desk.kpoint(*at), gt40.AT, strict=True)]
        return op.end(node, q, (*turn(*out[:2]), out[2]), (*turn(*spread[:2]), spread[2]))

    P, mv = op.Part, op.move
    away = turn(0, 395)  # behind the keyboard: there is no table left in front of it
    parts = [
        P("base", "Base", [*low, *new["base"]], ao=(1024, 512), note="One sheet bent to a U. The on and off switch and the cable stay on it."),
        P("panel_lid", "Lid", [*lid, *new["lid"]], [mv(2, (0, 0, 95), (0, 0.4)), mv(2, (*away, 0), (0.35, 0.85)), mv(2, (0, 0, -95), (0.75, 1))], ao=(1024, 512), note="Four screws from below hold it."),
        P("screws_lid", "Lid screws", new["screws"], [mv(1, (0, 0, -5.6))], "base", note="Flat heads, driven in from below."),
        P("keyboard_board", "Large key board", big, [mv(4, (0, 0, 150))], ao=(1024, 512),
          note="The white chip is a read-only memory: it turns the place of a key into its code. A slide switch chooses 64 or 128 characters."),
        P("keycaps", "Keycaps", [main], [mv(7, (0, 0, 55))], "keyboard_board", ao=(1024, 512), note="They pull straight off the stems of the switches."),
        P("board_cursor", "Cursor keys", small, [mv(5, (0, 0, 110))], note="Eight keys on a board and a bracket of their own."),
        P("keycaps_cursor", "Cursor keycaps", [pad], [mv(7, (0, 0, 55))], "board_cursor", note="Caps of the eight cursor keys."),
        P("connector_keys", "Flat cable plug", plug, [mv(3, (0, 0, 26), (0, 0.5)), mv(3, (*turn(0, 42), -20), (0.4, 1))], note="Joins the large key board to the transmitter board."),
        P("board_m7011", "Transmitter board", new["sender"], [mv(6, (0, 0, 46))], note="M7011. It sends each key code to the processor one bit after the other."),
        P("speaker", "Loudspeaker", new["speaker"], [mv(6, (0, 0, 60), (0.2, 1))], note="It sounds the bell."),
    ]  # fmt: skip
    q = ki.slope(*p)
    x, y, z = ki.SENDER
    pin = ki.slope(ki.X0 + 6, ki.REAR - 20, ki.TOP)
    cur = ki.slope(ki.PADX + 24, ki.REAR - 26, ki.TOP + 1)
    e, sw = gt40_desk.EXIT, gt40_desk.SWITCH
    sx, sy = ki.SPEAKER
    cables = [
        {"wires": ["#a6a49c", "#8c8a84"] * 8, "r": 1.1, "a": end("connector_keys", q, (0, 1, 0.2), (2.4, 0, 0)), "b": end("board_m7011", (x - 12, y + 28.5, z + 9), (0, 1, 0.3), (2.4, 0, 0))},
        {"wires": ["#a6a49c", "#8c8a84"] * 5, "r": 1.0, "a": end("board_cursor", cur, (0.4, 1, 0), (1.0, 0, 1.8)), "b": end("keyboard_board", pin, (-0.4, 1, 0), (1.0, 0, 1.8))},
        {"wires": ["#e0ded4", "#6b4a8c"], "r": 0.8, "a": end("speaker", (sx + 34, sy, ki.FLOOR + 15), (1, 0, 0), (0, 2.4, 0)), "b": end("board_m7011", (x + 42, y + 29, z + 7), (-0.5, 0.15, 0.9), (0, 2.2, 0))},
        {"wires": ["#232325", "#2b2b2d", "#232325"], "r": 1.7, "a": end("base", (e[0] + 9, 151, 14), (1, -0.05, 0), (0, 0.4, 3.5)), "b": end("board_m7011", (x + 50, y + 29, z + 7), (-1, 0.05, -0.1), (0.6, 0, 3.5))},
        {"wires": ["#232325", "#b8322c"], "r": 0.8, "a": end("base", (sw[0], 143, sw[1] - 0.6), (0, -1, -0.3), (7, 0, 0)), "b": end("board_m7011", (x + 56, y + 29, z + 7), (0.8, 0.5, 0.2), (2.2, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["keyboard"], "at": (0, 0, 0), "cables": cables}


__all__ = ["art", "open_art", "open_kit"]
