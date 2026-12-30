"""VT100 keyboard, only the version that opens: `build.py -- vt100_keyboard <dir> --open`.

The closed keyboard belongs to the desk set of model.py; the insides are in keyboard_inside.py.
Order: VT100 Mini Maintenance Hardware Guide 5.6-5.9.  Pulling the keycaps is an extra last step, as in the photo of the parts.
"""

import openable as op
from machines.vt100 import model as vt100
from machines.vt100 import keyboard_inside as ki
from machines.vt100 import keys as vk
from machines.vt100.model import art
from machines.vt100.keyboard_art import open_art
from machines.vt100.open import share, take

STEPS = (
    "Loosen the two captive screws under the keyboard",
    "Lift the top cover straight up",
    "Unplug the cable from the circuit board",
    "Lift the board out of the lower shell",
    "Pull the two leads off the speaker",
    "Slide the speaker toward the front and lift it out",
    "Pull the keycaps off their switches",
)


def open_kit(a, arts):
    c = op.closed(vt100.build(a, arts), "keyboard", "cables")
    low, lid, cord = c["keyboard"], c["panel_keytop"], c["cables"]
    for o in take(low, "switchplate", "speaker"):  # stand-ins of the closed model
        op.bpy.data.objects.remove(o)
    caps = take(low, "caps", "caps_low", "caps_ret")
    m = ki.metals(a)
    new = {
        "low": ki.shell_inside(m, arts), "lid": ki.lid_inside(m), "board": ki.loaded_board(m, arts), "plug": ki.cable_plug(m, arts),
        "speaker": ki.speaker(m, arts), "leads": ki.speaker_plugs(m, arts), "screws": ki.screws(m, arts),
    }  # fmt: skip
    for o in (*new["board"], *new["plug"]):
        vk.lay(o)
    mine = [o for v in new.values() for o in v]
    for o in mine:
        op.geo.move(o, vt100.KEYS)
    share([*low, *lid, *caps, *cord], mine)

    def end(node, at, out, spread=(0, 0, 0)):
        return op.end(node, tuple(p + q for p, q in zip(at, vt100.KEYS, strict=True)), out, spread)

    P, mv = op.Part, op.move
    parts = [
        P("base", "Lower shell", [*low, *new["low"]], ao=(1024, 512), note="Ribs along the rear edge carry the circuit board."),
        P("cable_cord", "Coiled cord", cord, note="One three-contact plug carries power, key codes and lamp data."),
        P("screws_lid", "Captive screws", new["screws"], [mv(1, (0, 0, -9))], "base", note="They stay in the lower shell when loosened."),
        P("panel_keytop", "Top cover", [*lid, *new["lid"]],
          [mv(2, (0, 0, 95), (0, 0.4)), mv(2, (0, -250, 0), (0.35, 0.85)), mv(2, (0, 0, -114), (0.75, 1))], ao=(1024, 512),
          note="The black panel and the strip that names the indicators are fixed to it."),
        P("keyboard_board", "Keyboard circuit board", new["board"], [mv(4, (0, 0, 135))], ao=(1024, 512),
          note="It scans the switches and sends each key to the terminal as a serial code. Seven lamps shine through the strip."),
        P("keycaps", "Keycaps", caps, [mv(7, (0, 0, 60))], "keyboard_board", ao=(1024, 512), note="83 keys."),
        P("connector_cable", "Cable plug", new["plug"], [mv(3, (0, 6, 1.4), (0, 0.25)), mv(3, (0, 6, 48), (0.25, 0.65)), mv(3, (0, 34, -28), (0.65, 1))], note="Joins the coiled cord to the circuit board."),
        P("speaker", "Speaker", new["speaker"], [mv(6, (0, -34, 0), (0, 0.4)), mv(6, (0, -8, 34), (0.4, 1))],
          note="It makes the key click and the bell."),
        P("connector_speaker", "Speaker leads", new["leads"], [mv(5, (0, -11, 0), (0, 0.5)), mv(5, (0, 60, 32), (0.5, 1))], note="Two leads, yellow and brown, pushed onto the speaker."),
    ]  # fmt: skip
    plug = ki.drop_to(ki.J2[0], ki.J2[1] + 9.6, -ki.DEPTH + 4.4)
    tab = [sum(t) / 2 for t in zip(*ki.TABS, strict=True)]
    cables = [
        {"wires": ["#17181a"], "r": 2.2, "a": end("connector_cable", plug, (0.5, 1, -0.4)), "b": end("base", (225, 185, 31.4), (-1, 0, 0))},
        {"wires": ["#d2a22e", "#5e3a26"], "r": 0.8, "a": end("connector_cable", (plug[0] - 4, *plug[1:]), (-0.6, 1, -0.6), (2.4, 0, 0)),
         "b": end("connector_speaker", (tab[0], tab[1] - 4, tab[2] + 0.6), (0.2, -1, 0.1), (14, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["keyboard", "cables"], "at": (0, 0, 0), "cables": cables}


__all__ = ["art", "open_art", "open_kit"]
