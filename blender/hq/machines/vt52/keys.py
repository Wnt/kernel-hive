"""VT52 keys: four sculpted rows, space bar and pad, laid on the slope of the deck."""

import math

import geo
import keyboard as kb
from machines.vt52 import art as vt52_art
from machines.vt52.case import deck, on_deck, PAD, SLOPE, WELL

ROW1 = 107.0  # y of the middle of the top row
TILT = math.degrees(math.atan(SLOPE))
SCULPT = {1: (1.6, 5), 2: (0.3, 0), 3: (0.0, -4), 4: (0.6, -8), 5: (0.0, -8)}


def lay(ob):
    return geo.move(ob, (0, ROW1, deck(ROW1)), (TILT, 0, 0))


def keys(m, arts):
    ks = vt52_art.keys()
    kb.assign(ks, arts["keys"])
    parts = []
    for tone, white in arts["keys"]["white"].items():
        mine = [k for k in ks if k.tone == tone]
        ob = kb.caps("caps_" + tone, mine, {tone: m["key"]}, white, vt52_art.TOPCUT, 13.2, 1.3, SCULPT, 1.7, True, 2)
        geo.move(ob, (0, 0, -4.6))
        parts.append(lay(ob))
    for pts in (WELL, PAD):  # the switch board under the caps
        x0, x1 = min(p[0] for p in pts) - 4, max(p[0] for p in pts) + 4
        y0, y1 = min(p[1] for p in pts) - 3, max(p[1] for p in pts) + 2
        parts.append(on_deck(geo.prism("board", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", -10.5, -9, m["dark"])))
    return parts
