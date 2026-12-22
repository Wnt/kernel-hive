"""Keyboard of the VIP7201: black low-profile case, 92 keys, coiled cord to the KB socket.

This is the terminal's own keyboard as in Figures 1-1, 2-5 and 3-1 of the manual CP92, not the white one with a
ribbon cable that lies beside a VIP7201 in some seller photos. x from the middle, y from the front edge (0) to
the rear (176), z from the desk.
"""

import math

import geo
import keyboard as kb
from apple import coil
from machines import dps8_art
from machines.dps8_case import inset

W, D, SEAM, WALL = 407.0, 176.0, 11.0, 2.5
U = kb.U
FRONT, SLOPE = 27.0, 0.112  # height of the deck at the front edge, and its rise
TILT = math.degrees(math.atan(SLOPE))
ROW0 = 124.0  # y of the middle of the top row
MID = 10.1  # middle of the keys in pitches from the left edge of SET UP
EXIT = (-W / 2, 140.0, 11.0)  # the cord leaves on the left


def deck(y):
    return FRONT + SLOPE * y


def lay(ob):
    return geo.move(ob, (0, ROW0, deck(ROW0)), (TILT, 0, 0))


def outline(d, r=4.0, front=None):
    """The case from above, drawn in by d; by `front` at the front edge."""
    f = d if front is None else front
    return geo.rrect(W - 2 * d, D - d - f, max(r - d, 1.0), 4, 0, (D - d + f) / 2)


def solid(name, mat, d=0.0, low=2.5, drop=0.0):
    """The whole case: straight walls drawn in a little, rounded top edge, rounder at the front."""
    loops = [geo.xy(outline(d + 1.6), low + d), geo.xy(outline(d), low + 1.8 + d), geo.xy(outline(d + 0.2), SEAM)]
    for i, f, dz in ((0.4, 0.5, 9.0), (0.7, 2.2, 5.0), (1.5, 4.8, 2.4), (2.8, 8.0, 0.8), (4.6, 11.5, 0.1), (6.0, 13.5, 0.0)):
        loops.append(geo.xy(outline(d + i, 4.0, d + f), lambda x, y, dz=dz: deck(y) - dz - drop))
    return geo.loft(name, loops, mat)


def slab(z0, z1):
    return geo.box("s", (900, 600, z1 - z0), (0, 88, z0), None, 0)


# the wells: main block (its three steps in one outline) and pad, in key pitches
HOLES = ([(0, 0), (15.5, 0), (15.5, -4), (15, -4), (15, -5), (12.25, -5), (12.25, -6), (2.25, -6), (2.25, -5), (0.5, -5), (0.5, -4), (0, -4)],
         [(16, 0), (20, 0), (20, -5), (16, -5)])  # fmt: skip


def keys(m, arts):
    """All caps in one material; the colour of each is in the atlas."""
    made = arts["keys"]
    out = []
    sculpt = {0: (1.8, 7), 1: (1.0, 4), 2: (0.1, 0), 3: (0.0, -4), 4: (0.4, -8), 5: (0.2, -9)}
    by = {}
    for (x, r, w, h, s, tone), rect in zip(dps8_art.layout(), made["rects"], strict=True):
        dish = 0.0 if w == 8 else 0.9
        k = kb.Key((x - MID) * U, (r - 0.5) * U, w * U, h * U, [], "a", r if h == 1 else 3, dish)
        k.rect = rect
        by.setdefault(tone, []).append(k)
        del s
    for tone, ks in by.items():
        ob = kb.caps("caps_" + tone, ks, {"a": m["key"]}, made["flat"][tone], dps8_art.TOPCUT, 11.6, 0.5, sculpt, 1.8, True, 2)
        geo.move(ob, (0, 0, -2.0))
        out.append(lay(ob))
    return out


def keyboard(m, arts):
    """(fixed parts, parts of the lift-off upper shell)."""
    c = m["black"]
    top = solid("ktop", c)
    geo.cut(top, [solid("s", None, WALL, -3.0, WALL)], c)
    wells = [inset([((x - MID) * U, (y + 0.5) * U) for x, y in pts], -0.8) for pts in HOLES]
    geo.cut(top, [lay(geo.prism("s", q, "z", -9, 12, None)) for q in wells], c)
    low = top.copy()
    low.data = top.data.copy()
    low.name = "kbottom"
    geo.bpy.context.collection.objects.link(low)
    geo.cut(top, [slab(-9, SEAM + 0.25)], c)
    geo.cut(low, [slab(SEAM - 0.25, 80)], c)
    for ob in (top, low):
        geo.cut(ob, [geo.cylinder("s", 3.0, -W / 2 - 9, -W / 2 + 9, "x", None, EXIT[1:], 14)], m["dark"])
    parts = [low, *keys(m, arts)]
    parts.append(geo.prism("kfloor", outline(4.0), "z", 2.4, 4.0, c))
    parts.append(lay(geo.box("switchplate", (386, 118, 1.2), (0, -46, -4.5), m["void"], 0)))
    for x in (-187, 187):  # posts that carry the switch plate
        for y in (32, 128):
            parts.append(geo.cylinder("kpost", 4, 3.5, deck(y) - 4.0, "z", c, (x, y), 12))
    for x in (-180, 180):
        for y in (18, 158):
            parts.append(geo.cylinder("kfoot", 7, 0, 3, "z", m["coil"], (x, y), 18, 0.6))
    for x in (-150, 150):  # the two pegs that tilt it, turned in
        parts.append(geo.cylinder("peg", 8, 1.2, 3, "z", m["dark"], (x, 150), 18, 0.4))
    return parts, [top]


def cord(m, start, plug):
    """From the keyboard's left side round the display unit to the KB socket; both ends in the desk frame."""
    k = m["coil"]
    x, y, z = start
    px, py, pz = plug
    big, wire = 6.6, 1.9
    fl = big + wire + 0.2
    path = [(x - 38, y + 62, fl + 1), (x - 56, y + 130, fl), (x - 66, y + 215, fl), (x - 60, y + 300, fl), (x - 36, y + 380, fl)]
    parts = [coil("coil", path, big, wire, 44, k, 6, 12)]
    vs = parts[0].data.vertices
    a, b = (sum((vs[i].co for i in r), geo.Vector((0, 0, 0))) / 6 for r in (range(6), range(len(vs) - 6, len(vs))))
    parts.append(geo.tube("lead", [(x + 5, y, z), (x - 6, y, z), (x - 20, y + 8, 6), (x - 32, y + 34, 5), tuple(a)], wire, k, 8, 6))
    parts.append(geo.cylinder("grommet", 3.6, x - 4.5, x + 1, "x", k, (y, z), 14, 0.5))
    parts.append(geo.tube("tail", [tuple(b), (x - 4, y + 424, 3), (px - 26, py + 52, 2.4), (px - 3, py + 44, 8), (px, py + 26, pz - 1), (px, py + 13, pz), (px, py + 8, pz)], wire, k, 8, 7))
    # four-wire modular plug, seated, its latch below
    c = m["clear"]
    parts.append(geo.box("plug", (7.5, 21, 6.6), (px, py + 0.5, pz - 2.7), c, 0.4, 1))
    parts.append(geo.hull("latch", [(px - 1.5, py - 8, pz - 5.2), (px + 1.5, py - 8, pz - 5.2), (px + 1.5, py + 11, pz - 7.2), (px - 1.5, py + 11, pz - 7.2)],
                          [(px - 1.5, py - 8, pz - 4.2), (px + 1.5, py - 8, pz - 4.2), (px + 1.5, py + 11, pz - 6.2), (px - 1.5, py + 11, pz - 6.2)], c))  # fmt: skip
    for ob in parts:
        if ob.name.split(".")[0] in ("coil", "lead", "tail"):
            geo.shade(ob, math.radians(75))
    return parts
