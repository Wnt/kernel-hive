"""Measures of the Roland MT-32, its speakers and leads, millimetres. What each rests on: mt32.sources.md.

`UNIT` coordinates: x 0 in the middle of the case, y 0 in the middle of its depth, front -y, z 0 on the desk. The front face leans
back; `face(x, s, d)` is the point x, `s` mm down the slope from its upper edge, `d` mm out of it.
"""

import math

# ---- the synthesizer: 305 x 220 x 51 over all, Roland's service notes
HW, HD, TOP = 152.5, 110.0, 51.0
COVER_T, COVER_Z, EDGE = 1.0, 49.4, 5.0  # sheet, its upper side, the lower edge of its sides
LIP = 7.7  # width of the flange that runs round the rear
FLOOR = 6.0  # underside of the chassis; the feet fill the gap
CREST = (-89.6, 50.6)  # y, z of the upper edge of the sloping face
FOOT_EDGE = (-110.0, 11.6)  # its lower edge
SLOPE = math.hypot(CREST[0] - FOOT_EDGE[0], CREST[1] - FOOT_EDGE[1])
DOWN = ((FOOT_EDGE[0] - CREST[0]) / SLOPE, (FOOT_EDGE[1] - CREST[1]) / SLOPE)
OUT = (DOWN[1], -DOWN[0])  # out of the face, towards the viewer and up
BACK = 9.0  # how far the front panel's top reaches back over the cover


def face(x, s, d=0.0):
    return (x, CREST[0] + DOWN[0] * s + OUT[0] * d, CREST[1] + DOWN[1] * s + OUT[1] * d)


UPSLOPE = (0, -DOWN[0], -DOWN[1])

WINDOW = (-133.5, -21.7, 34.3)  # x0, x1 and how far down the slope the smoked cover goes
LCD = (-122.2, -51.5, 17.0, 27.0)  # x0, x1, s0, s1 of the opening
CELLS = {"columns": 20, "pitch": 3.30, "char": (2.65, 4.4), "cell": (3.30, 10.0)}
LED = (-37.5, 21.9, 4.0, 1.0)  # x, s, w, h
SMALL, WIDE = (7.5, 8.0), (19.8, 8.0)
ROWS = (14.1, 29.4)
BUTTONS = [  # word, x, row, size
    ("part1", 1.2, 0, SMALL), ("part2", 16.3, 0, SMALL), ("part3", 31.4, 0, SMALL),
    ("part4", 1.2, 1, SMALL), ("part5", 16.3, 1, SMALL), ("rhythm", 31.4, 1, SMALL),
    ("sound_group", 56.9, 0, WIDE), ("volume", 83.9, 0, WIDE), ("sound", 56.9, 1, WIDE), ("master_volume", 83.9, 1, WIDE),
]  # fmt: skip
PRESS = 1.2
KNOB = (123.7, 22.4)  # x, s
KNOB_R, KNOB_H, DOTS_R = 10.2, 13.0, 12.3
POINTER = 48.0  # degrees clockwise from the top: a middling volume

# rear: x of each thing, seen from the front (+x is on the left of someone behind the machine)
KEY = (126.5, 23.3, 7.0, 13.4)  # x, z, w, h
DC = (107.9, 22.6, 8.8, 9.6)
DINS = {"thru": 74.8, "out": 52.8, "in": 30.5}
DIN_Z, DIN_R = 26.9, 8.2
DIN_SCREWS = (89.3, 15.7)
JACKS = {"r": -47.3, "l": -77.4}
JACK_Z = 23.9
FCC = (-114.0, 29.3, 38.0, 20.8)
REAR = 108.8  # outer side of the rear wall, just inside the cover's flange

# ---- Fostex 6301: 120 x 188 x 118, the catalogue
SW, SH, SD = 120.0, 188.0, 118.0
CASE_D = 109.0  # the box; the bowed grille stands 9 mm before it
GRILLE = (112.0, 71.0, 183.6)  # width, z0, z1
STRIPE = (65.0, 71.0)
SJACKS = {"input": -36.0, "ext": -10.0}  # x from the middle, seen from the front; z below
SJACK_Z, SCORD_Z = 160.5, 15.0

# ---- the set on its desk. Origin: the middle of the synthesizer and the speakers together
UNIT_AT = (0.0, -140.0, 0.0)
SPEAKERS = {"left": (-92.0, 85.0), "right": (92.0, 85.0)}  # x, y of the front of the grille
SET_IN_ST = (560.0, -80.0)  # where that origin lies on the Atari ST's desk
MIDI_OUT = (-225.0, -61.8, 26.5)  # the ST's MIDI OUT: mouth of the socket, in the ST's own coordinates
PLUG = (MIDI_OUT[0] - SET_IN_ST[0], MIDI_OUT[1] - SET_IN_ST[1], MIDI_OUT[2])
WALL = 488.0  # the mains leads end here, behind the desk
