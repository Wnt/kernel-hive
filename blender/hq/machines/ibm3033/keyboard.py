"""Keyboard of the IBM 3278, only the version that opens: `build.py -- ibm3033_keyboard <dir> --open`.

The closed keyboard belongs to the desk set of model.py; the insides are in keyboard_inside.py.
Order: Parts Catalog S126-0020-4 figure 6. Pulling the keycaps comes early so that the switches show.
"""

import openable as op
from machines.ibm3033 import model as ibm3033
from machines.ibm3033 import keyboard_inside as ki
from machines.ibm3033 import keyboard_layout as lay
from machines.ibm3033.model import art
from machines.ibm3033.inside import metals, replate
from machines.ibm3033.keyboard_art import open_art
from machines.ibm3033.open import share, take

STEPS = (
    "Turn out the four screws in the corners underneath",
    "Lift the cover straight up over the keys",
    "Pull off the keycaps and the space bar",
    "Unplug the cable and the clicker lead from the logic card",
    "Undo the screw at each end and lift out the key assembly",
    "Undo two screws and draw the logic card off the key assembly",
    "Take the clicker off the casting",
)


def open_kit(a, arts):
    c = op.closed(ibm3033.build(a, arts), "keyboard", "cables")
    low, flap, cord = c["keyboard"], c["panel_flap"], c["cables"]
    for o in take(low, "keyboardplate"):  # stand-in of the closed model
        op.bpy.data.objects.remove(o)
    lid = take(low, "kcover", "fin", "hingerod", "latch", "tray", "guide", "d_guide") + flap
    caps = [o for o in low if o.name.startswith(("caps", "space", "d_front"))]
    low = [o for o in low if o not in caps]
    m = metals(a)
    replate(m, cord)
    new = {
        "low": ki.casting(m, arts), "lid": ki.cover_posts(m), "screws": ki.corner_screws(m, arts), "keys": ki.assembly(m, arts), "ends": ki.end_screws(m, arts),
        "card": ki.logic_card(m, arts), "plug": ki.cable_plug(m, arts), "click": ki.clicker(m, arts), "lead": ki.clicker_lead(m, arts),
    }  # fmt: skip
    mine = [o for v in new.values() for o in v]
    for o in mine:
        op.geo.move(o, ibm3033.KEYS)
    share([*low, *lid, *caps, *cord], mine)

    def end(node, at, out, spread=(0, 0, 0)):
        return op.end(node, tuple(p + q for p, q in zip(at, ibm3033.KEYS, strict=True)), out, spread)

    P, mv = op.Part, op.move
    parts = [
        P("base", "Base casting", [*low, *new["low"]], ao=(1024, 512), note="Heavy cast metal: the keyboard stays where it is put."),
        P("cable_cord", "Keyboard cord", cord, note="It carries power to the keyboard and the key codes back."),
        P("screws_lid", "Corner screws", new["screws"], [mv(1, (0, 0, -5))], "base", note="Four screws, turned out from underneath, free the cover."),
        P("panel_keytop", "Cover", [*lid, *new["lid"]], [mv(2, (0, 0, 90), (0, 0.4)), mv(2, (0, -285, 0), (0.35, 0.85)), mv(2, (0, 0, -90), (0.75, 1))], ao=(1024, 512),
          note="The flap at its front holds the Problem Determination Guide."),
        P("keyboard_keys", "Key assembly", new["keys"], [mv(5, (0, 0, 120))], ao=(1024, 512),
          note="Each key bends a spring until it snaps over and lifts a small plate off the printed board below: the switch has no contacts."),
        P("keycaps", "Keycaps", caps, [mv(3, (0, 0, 60))], "keyboard_keys", ao=(1024, 512), note="75 keys with the space bar."),
        P("screws_ends", "End screws", new["ends"], [mv(5, (0, 0, 18), (0, 0.2))], "keyboard_keys", note="One at each end holds the key assembly."),
        P("card_keys", "Logic card", new["card"], [mv(6, (0, 55, 0), (0, 0.6)), mv(6, (0, 0, 40), (0.5, 1))], "keyboard_keys", ao=(512, 256),
          note="It scans the switches and sends the code of each key to the terminal."),
        P("connector_cable", "Cable plug", new["plug"], [mv(4, (0, 0, 26), (0.4, 0.65)), mv(4, (0, 58, 0), (0.6, 0.9)), mv(4, (0, 0, -14), (0.8, 1))], note="24 contacts; a bar clamps the wires."),
        P("connector_clicker", "Clicker lead", new["lead"], [mv(4, (0, 0, 45), (0, 0.2)), mv(4, (0, 122, 0), (0.18, 0.5)), mv(4, (0, 0, -61), (0.42, 0.6))], note="Black and white lead from the logic card to the clicker."),
        P("clicker", "Clicker", new["click"], [mv(7, (0, 0, 60))], note="A solenoid that knocks on the casting at every key, so that the keyboard sounds like a typewriter."),
    ]  # fmt: skip
    x, y, z = lay.COIL
    cu, cv, _, cb = lay.CLAMP
    cables = [
        {"wires": ["#e2ded2", "#be2c28", "#1e1e1f", "#3e8e70", "#e2ded2", "#dab230"], "r": 0.8, "a": end("base", lay.CORD, (0, 0.2, 1), (1.1, 0, 0)),
         "b": end("connector_cable", lay.card(cu, cv - cb / 2, 3.4), (0, 1, 0.1), (5, 0, 0))},
        {"wires": ["#1e1e1f", "#e2ded2"], "r": 0.72, "a": end("connector_clicker", ki.lead_end(), (1, 0.4, 0), (0, 1.4, 0)), "b": end("clicker", (x + 2, y - 8.6, z), (0, -1, 0.2), (2, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["keyboard", "cables"], "at": (0, 0, 0), "cables": cables}


__all__ = ["art", "open_art", "open_kit"]
