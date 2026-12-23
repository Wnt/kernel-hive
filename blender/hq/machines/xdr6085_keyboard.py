"""Keyboard of the Xerox 6085, only the version that opens: `build.py -- xdr6085_keyboard <dir> --open`.

The closed keyboard is the group `keyboard` of xdr6085.py; the insides are in xdr6085_keyboard_inside.py.
No service text on opening it was found: the order follows from the photo of the opened keyboard and that of its underside."""

import math

import commodore as cbm
import openable as op
import pipeline as pl

from machines import place
from machines import xdr6085 as desk
from machines import xdr6085_kbd as kbd
from machines import xdr6085_keyboard_inside as ki
from machines.xdr6085 import art
from machines.xdr6085_keyboard_art import open_art

STEPS = (
    "Squeeze the two latches and pull out the cord",
    "Press in the catches along the edge and lift off the top cover",
    "Lift out the key plate with the circuit board",
    "Pull the keycaps off their switches",
    "Pull off the ten function keys",
    "Unclip the two thumb wheels",
)


def open_kit(a, arts):
    m = desk.materials(a)
    m |= {
        "kboard": pl.material("kboard", "#ffffff", 0.42, tex=f"{a}/xdr_kbd_board.png"),
        "kbits": pl.material("kbits", "#ffffff", 0.48, tex=f"{a}/xdr_kbd_bits.png"),
    }
    low, (lid, fkeys), caps = ki.lower_shell(m), ki.cover(m, arts), kbd.key_caps(m, arts)
    loaded, wheels, nose = ki.assembly(m, arts), ki.wheels(m, arts), ki.plug_nose(m)
    for o in (*low, *lid, *fkeys, *caps, *loaded, *wheels, *nose):
        kbd.rise(o)
        place([o], desk.KEYS)
    cord = [*desk.keyboard_cord(m), *nose]
    for group in (low, lid, fkeys, caps, loaded, wheels, cord):
        cbm.swatch(group, arts["swatch"], m["plate"])

    def up(step, d, tilt, span=(0, 1)):
        """Away from a face that leans back by `tilt` degrees."""
        t = math.radians(tilt)
        return op.move(step, (0, -d * math.sin(t), d * math.cos(t)), span)

    top, foot = kbd.SLOPE + kbd.RISE, kbd.RISE
    P, mv = op.Part, op.move  # noqa: N806
    parts = [
        P("base", "Lower shell", low, ao=(1024, 512), note="Catches in the slots along its edge hold the top cover. There is no screw to be seen from below."),
        P("cable_cord", "Coiled cord", cord, [mv(1, (0, 18 * math.cos(math.radians(foot)), 18 * math.sin(math.radians(foot))), (0, 0.4)), mv(1, (0, 60, 0), (0.4, 1))], note="It runs to the foot of the display."),
        P("panel_keytop", "Top cover", lid, [up(2, 95, top, (0, 0.45)), mv(2, (0, -245, 0), (0.4, 0.85)), mv(2, (0, 0, -100), (0.8, 1))], ao=(1024, 512),
          note="The paper strip with the names of the function keys is on it, and so are the two fillers beside the space bar."),
        P("keyboard_board", "Key plate and circuit board", loaded, [up(3, 70, top)], ao=(1536, 768),
          note="An 8048 microcontroller scans the switches. The metal shell takes the cord, the black socket in the middle the mouse."),
        P("keycaps", "Keycaps", caps, [up(4, 45, top)], "keyboard_board", ao=(1024, 512), note="Light grey for typing, dark grey for commands such as COPY, MOVE and UNDO."),
        P("keys_function", "Function keys", fkeys, [up(5, 30, top)], "keyboard_board", note="Ribbed, without print: the paper strip in front of them says what they do."),
        # the four clips round each wheel reach 1 mm over its rim and hold it: it snaps out from under them, a touch the real part makes too
        P("wheels", "Thumb wheels", wheels, [up(6, 48, foot)], note="Turning a wheel screws its foot in or out, which sets the slope of the keyboard."),
    ]  # fmt: skip
    kept = {o for p in parts for o in p.objs}
    for o in list(op.bpy.data.objects):
        if o not in kept:
            op.bpy.data.objects.remove(o)
    return {"parts": parts, "steps": STEPS, "replaces": ["keyboard"], "cables": [], "at": (0, 0, 0)}


__all__ = ["art", "open_art", "open_kit"]
