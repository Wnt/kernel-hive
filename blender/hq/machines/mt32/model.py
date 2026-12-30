"""Roland MT-32 Multi Timbre Sound Module (1987) with two Fostex 6301 personal monitors and its leads, the MIDI lead's far plug free.

The set stands right of the hall's Atari ST and plays what the ST sends. Origin on the desk in the middle of the synthesizer and the speakers,
front -Y, millimetres; measures and their grounds: layout.py and sources.md. spec.json's `beside` is where that origin lies on the ST's desk
when the free plug sits in the ST's MIDI OUT.

The display is the node `lcd`: a flat quad of its own material whose first UV set is clean 0..1, u left to right, v (glTF) 0 at the top. One row of
20 characters: mt32_layout.CELLS. The version is the early one without a headphone jack.

How it opens: the top cover slides back and lifts off after two screws at the front and those from below; the front panel comes off forwards
with display and switch board; the main board lies on seven posts. open.py.
"""

import pipeline as pl
from machines import merge, paint, place
from machines.mt32 import art as mt32_art, case as mt32_case, leads as mt32_leads, speaker as mt32_speaker
from machines.mt32 import layout as lay


def art(a):
    return mt32_art.artwork(a, lay)


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#2a2b2e", 0.5, normal=0.5, **g),
        "front": pl.material("front", "#2c2e34", 0.5, normal=0.2, **g),
        "key": pl.material("key", "#1d1d20", 0.42, normal=0.1, **g),
        "gloss": pl.material("gloss", "#070708", 0.3),
        "black": pl.material("black", "#1b1b1d", 0.5, normal=0.2, **g),
        "dark": pl.material("dark", "#08080a", 0.7),
        "shell": pl.material("shell", "#84847d", 0.5, normal=0.4, **g),
        "steel": pl.material("steel", "#b4b5b2", 0.3, 0.9),
        "cord": pl.material("cord", "#19191b", 0.55),
        "led": pl.material("led", "#2c3d2c", 0.3),
        "redled": pl.material("redled", "#5a1512", 0.25),
        "lcd": pl.material("lcd", "#12140c", 0.3),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/mt32_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.6, tex=f"{a}/mt32_print.png"),
        "grille": pl.material("grille", "#ffffff", 0.45, tex=f"{a}/mt32_grille.png", blend=True),
    }


def controls(parts, lamps):
    """Buttons and lamps, each a node of its own. `at` is in the desk's axes."""
    ux, uy, uz = lay.UNIT_AT

    def at(p):
        return (p[0] + ux, p[1] + uy, p[2] + uz)

    push = (0, -lay.OUT[0] * lay.PRESS, -lay.OUT[1] * lay.PRESS)
    out = {
        f"button_{n}": {
            "of": "synth",
            "parts": [parts["buttons"][n]],
            "at": at(lay.face(x, lay.ROWS[row], 2.2)),
            "press": push,
        }
        for n, x, row, _ in lay.BUTTONS
    }
    out["button_power"] = {
        "of": "synth",
        "parts": parts["key"],
        "at": at((lay.KEY[0], lay.REAR + 3.5, lay.KEY[1])),
        "press": (0, -1.5, 0),
    }
    out["lamp_midi"] = {
        "of": "synth",
        "parts": parts["led"],
        "at": at(lay.face(lay.LED[0], lay.LED[1], 0.6)),
        "on": "#6dff52",
    }
    for side, ob in lamps.items():
        x, y = lay.SPEAKERS[side]
        out[f"lamp_speaker_{side}"] = {
            "of": "speakers",
            "parts": [ob],
            "at": (x - 18.3, y + mt32_speaker.FRONT - 2.7, 54.4),
            "on": "#ff3a20",
        }
    return out


def build(a, arts):
    m = materials(a)
    parts = mt32_case.unit(m, arts)
    synth = [o for n, v in parts.items() if n != "lcd" for o in (v.values() if isinstance(v, dict) else v)]
    glass = parts["lcd"][0]
    place([*synth, glass], lay.UNIT_AT)
    speakers, lamps = [], {}
    for side, (x, y) in lay.SPEAKERS.items():
        lamps[side] = mt32_speaker.lamp(m)
        speakers += place([*mt32_speaker.speaker(m, arts), lamps[side]], (x, y, 0))

    merge([*synth, *speakers], [(m["dark"], m["black"])])

    def far():
        out = place(mt32_case.far(m), lay.UNIT_AT)
        for x, y in lay.SPEAKERS.values():
            out += place(mt32_speaker.far(m), (x, y, 0))
        return out

    return {
        "groups": {"synth": synth, "speakers": speakers, "cables": mt32_leads.leads(m)}, "glass": glass, "ground": paint(m["case"]), "far": far,
        "controls": controls(parts, lamps), "ao_size": {"synth": (2048, 2048), "speakers": (2048, 2048), "cables": (1024, 1024)}, "far_size": 2048, "under": 40,
    }  # fmt: skip


from machines.mt32.open import open_art, open_kit  # noqa: E402,F401
