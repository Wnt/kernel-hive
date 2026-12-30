"""Keyboard of the Apple IIe: 63 keys and Reset in brown, the plate with the power lamp, the dark plate below."""

import geo
import keyboard as kb
from machines.apple2e import art as apple2e_art
from machines.apple2e.case import CUT, deck, DECK_DEG

DEEP = 6.6  # foot of the keys below the deck, square to it
SCULPT = {0: (1.5, 9), 1: (0.7, 5), 2: (0.0, 0), 3: (0.1, -4), 4: (0.4, -6), 5: (0.0, 0)}


def keyboard(m, arts):
    ks = apple2e_art.keys()
    kb.assign(ks, arts["keys"])
    space = max(ks, key=lambda k: k.w)
    space.dish = 0.0
    reset = ks[-1]  # its legend was drawn for the wider top it has here
    reset.x, reset.y, reset.w, reset.h = 290 - 8.5, 8.5 - 8.3, 17.0, 16.6
    rest = [k for k in ks if k not in (space, reset)]
    p = [kb.caps("caps", rest, {"a": m["key"]}, arts["keys"]["white"], (7.2, 5.2), 11.6, 0.9, SCULPT, 1.5, True, plain=True)]
    p.append(kb.caps("caps", [reset], {"a": m["key"]}, arts["keys"]["white"], (2.6, 2.4), 11.6, 0.2, SCULPT, 1.3))
    p.append(kb.caps("caps", [space], {"a": m["key"]}, arts["keys"]["white"], (3.4, 6.4), 11.0, 1.2, SCULPT, 1.8))
    bumps = [k for k in ks if k.items and k.items[0][-1] in ("D", "K", "r")]
    for k in bumps:
        p.append(geo.cylinder("bump", 0.7, 10.6, 11.9, "z", m["key"], (k.x + k.w / 2, -(k.y + k.h / 2 + 0.6)), 8))
    for s in (-1, 1):  # wire of the space bar showing at its front edge
        p.append(geo.cylinder("wire", 0.6, 3, 9.6, "z", m["steel"], (space.x + space.w / 2 + (31 if s > 0 else -38), -(space.y + space.h - 0.9)), 8))
    x, y = 2.5 * kb.U, -4.5 * kb.U  # the lamp's plate fills the third place of the front row
    box = geo.box("lampbox", (17.4, 17.4, 7.6), (x, y, 0), m["case"], 0.6, 2)
    geo.cut(box, [geo.box("s", (13.2, 18, 3), (x, y - 2.0, 6.4), None, 0)], m["case"])  # sunk field, open to the front
    p.append(box)
    p.append(geo.decal("lampart", 13.0, 14.6, (x, y - 0.9, 6.46), (1, 0, 0), (0, 1, 0), m["sheet"], arts["lamp"][0]))
    p.append(geo.box("lampwindow", (7.7, 3.6, 0.5), (x, y - 2.25, 6.2), m["window"], 0.15, 1))
    p.append(geo.box("kbplate", (322, 104, 1.2), (-7.3 + 138.1, -47.6, -1.4), m["void"], 0))
    y1 = CUT[3] - 0.2
    for o in p:
        geo.move(o, (-138.1, 0, 0))
        kb.tilt_onto(o, DECK_DEG, y1, deck(y1) - DEEP)
    return p
