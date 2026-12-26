"""Measured places of the Consul 254. Millimetres, desk frame: origin under the middle of the footprint, front -Y, +Z up.

Scale: the key pitch is taken as 19 mm (ESTIMATE, the usual typewriter pitch); the A4 sheet in the platen (210 mm) agrees with it. See consul254.sources.md."""

import math

FRONT, REAR = -215, 215
HALF_F, HALF_R = 172.5, 182.5  # half widths of the body, front and from the middle back
SIDE = ((-215, 14), (-215, 58), (-210, 65), (-76, 95), (-68, 120), (28, 120), (34, 112), (178, 112), (215, 74), (215, 14))
KEY_LO, KEY_HI = (-210, 65), (-76, 95)
TILT = math.degrees(math.atan2(KEY_HI[1] - KEY_LO[1], KEY_HI[0] - KEY_LO[0]))
SLOPE = math.hypot(KEY_HI[1] - KEY_LO[1], KEY_HI[0] - KEY_LO[0])
MM = 19.0 / 54  # one pixel of the manual's keyboard drawing
MID_X, TOP_Y = 472, 140
PLATE = (300, 126)  # keyboard plate, along x and along the slope

# hood: half width at the bottom, at the edge of the chamfer, at the top; its corners in (y, z)
HOOD_W = (172, 169, 138)
HOOD_FRONT = ((-66, 120.6), (-49.4, 157), (-44.4, 168))
HOOD_REAR = (29, 187)
NOTCH = ((24, 40), (48, -4))  # half width and y: narrow at the rear edge, wide in front

PLATEN = (70, 165, 19)  # y, z, radius
PLATEN_HALF = 163
COVER = (167, 210)
COVER_SIDE = ((36, 116), (36, 176), (46, 190), (62, 202), (150, 206), (168, 196), (168, 116))
TABLE_SIDE = ((93, 150), (95, 179), (108, 192), (138, 201), (166, 196), (166, 116), (110, 116))
KNOB = (240, 21)  # outer end, radius

PAPER = 210
LEAVE = 125  # degrees round the platen where the paper lets go
RECESS = (62, 82)  # half width and height of the rear opening
SPOOL = ((-104, -12, 146), (104, -12, 146))
BASKET = (0, 40, 146)  # the middle of the type segment
DOWN = (0, -math.cos(math.radians(30)), -math.sin(math.radians(30)))  # towards the typist, along the lying type bars


def half(y):
    """Half width of the body at depth y."""
    return HALF_F + (HALF_R - HALF_F) * min(1, max(0, (y - FRONT) / 215))


def kx(px):
    return (px - MID_X) * MM


def kw(py):
    """Distance down the slope from the upper edge of the plate."""
    return (py - TOP_Y) * MM + 4


# rows of the manual's drawing: y of the middle, x of the first key, then the legends (upper, lower)
ROWS = (
    (231, 172, (("+", "␣"), ("1", ","), ("2", "."), ("3", "⏨"), ("4", "↑"), ("5", "("), ("6", ")"), ("7", "×"), ("8", ";"), ("9", "["), ("0", "]"), ("¯", "="), ("¯", "-"))),
    (286, 200, (("Й", "J"), ("Ц", "≠"), ("У", "U"), ("К", "≤"), ("Е", ":"), ("Н", "N"), ("Г", "G"), ("Ш", "‘"), ("Щ", "’"), ("З", "Z"), ("Х", "<"), ("/", ">"), ("@ret", ""))),
    (343, 159, (("@ring", ""), ("Ф", "F"), ("Ы", "!"), ("В", "W"), ("А", "-"), ("П", "⊃"), ("Р", "R"), ("О", "⌉"), ("Л", "L"), ("Д", "D"), ("Ж", "X"), ("Э", "≥"), ("@dot", ""))),
    (397, 184, (("ВР", ""), ("Я", "Q"), ("Ч", "÷"), ("С", "S"), ("М", "■"), ("И", "I"), ("Т", "∨"), ("Ь", "∧"), ("Б", "%"), ("Ю", "◇"), ("*", "|"), ("НР", ""))),
)  # fmt: skip
UPPER = ((301, "-"), (524, "ТБ"), (746, "+"))
