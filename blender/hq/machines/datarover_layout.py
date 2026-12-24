"""Sizes and places of the DataRover 840, outside. Plain data, millimetres.

The frame is the machine lying on its back: x 0..185 from the left end, y = 0 the rear wall and minus to the front, z = 0 the face
and minus down. SCALED: the camera of each of eight photos was solved from the 480 x 320 dots of the picture and the marks of the
face, then every feature read where its sight line meets its wall. More: datarover.sources.md."""

import math

W, SEAM, FLOOR, POD = 185.0, -14.8, -31.0, -34.0  # width, parting line, underside, underside of the battery end
POD_X = (48.8, 51.5)  # where the step between the two undersides ends and begins
RECESS = -1.7  # the hollow for the cover
DOT = 0.21945
RASTER = (480 * DOT, 320 * DOT)
PICTURE = (106.87, -55.3, -3.1)  # its middle and depth
OPTIONS = {"option_l": (34.8, -28.9), "option_r": (175.2, -28.7)}
MIC = [(26.8 + 2.01 * i, -11.4) for i in range(9)]
SPEAKER = [(27.0 + 2.01 * i, -83.2 - 2.01 * j) for i in range(9) for j in range(13)]
THUMB = (107.4, -100.0, 13.6, 10.6)  # hollow for the finger: middle, half axes
BLOCK = (82.6, 132.4)  # hinge block, left and right end
BARRELS = ((62.7, 81.9), (133.1, 151.2))
STRUT = (82.6, 131.2)
SCREWS = [(13.4, -83.8, POD), (78.4, -5.4, FLOOR), (136.5, -5.4, FLOOR), (163.2, -102.6, FLOOR), (178.2, -6.0, FLOOR)]

# the stand, in the y z plane of that frame
PIN = (-2.2, -2.2)  # axis of the cover's barrels, folded away
HINGE = (-2.6, -17.0)  # axis of the block in the case
FOOT = (-103.0, -30.0)  # axis of the strut
BLOCK_TURN, COVER_TURN, STRUT_TURN = -128.8, -179.2, -59.0  # out of the folded state, the cover's relative to the block


def arc(x):
    """Front edge right of the step."""
    return (0.001666 if x < 105.5 else 0.00147) * (x - 105.5) ** 2 - 113.0


def corner(cx, cy, r, a0, n=5):
    return [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]


def left_end():
    """The outline's points round the battery end, counter-clockwise from the rear."""
    return [*corner(4, -4, 4, 90), *corner(3.5, -107.9, 3.5, 180)]


def right_part():
    """The rest of it: step, bowed front, right end."""
    return [
        (47.0, -111.4),
        (49.4, -111.2),
        (51.2, -110.2),
        (53.0, -109.2),
        (55.4, -108.75),
        *((x, arc(x)) for x in range(60, 180, 8)),
        (179.6, arc(179.6)),
        (182.4, -103.9),
        (184.2, -102.2),
        (185.0, -99.8),
        *corner(181, -4, 4, 0),
    ]


def swing(p, about, deg):
    """A point of the y z plane turned about the x axis through `about`."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    y, z = p[0] - about[0], p[1] - about[1]
    return about[0] + y * c - z * s, about[1] + y * s + z * c


def stance():
    """(lean, height): the unit turned up by `lean` stands on its front edge and on the end of the strut, `height` over the frame."""
    front = [(-109.0, -31.0), (-106.9, POD), (-110.2, -28.0), (-113.0, SEAM)]
    rear = [swing(p, FOOT, STRUT_TURN) for p in ((-0.4, FLOOR - 0.6), (-10.0, FLOOR - 0.6))]
    lo, hi = 40.0, 75.0
    for _ in range(40):
        a = (lo + hi) / 2
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        f, r = (min(y * s + z * c for y, z in q) for q in (front, rear))
        lo, hi = (lo, a) if r > f else (a, hi)
    return a, -min(f, r)
