"""Places inside the Alto II control cabinet, for the version that comes apart. Cabinet frame as in alto_cabinet.py, mm:
x to the viewer's right, y back from the front face, z up from the bottom sheet. Sources: alto.sources.md, "Inside".

The cards lie flat, one above the other, and come out to the right; the wire-wrapped backplane is at the left.
"""

from machines.alto_cards import CHIPS

# --- processor chassis (drawing 216302, sheets 1 and 2) -------------------------
HALF, BASE, TOP, REAR = 210.5, 11.0, 354.0, 616.0
OUT = 606.0  # how far it runs forward: its rear end then clears the cabinet's front face
OPEN_L, OPEN_R = (80.0, 322.0), (72.0, 314.0)  # openings over the backplane (left) and over the cards (right)
NOOK_L, NOOK_R = -147.0, 104.0  # inner walls of the two front corners
FANS = [(x, z) for z in (253.0, 105.0) for x in (-78.0, 42.0)]
FAN, FAN_Y = 119.0, (-12.0, 27.0)
BULK_F, BULK_R = 72.0, 313.0  # slotted sheets in front of the cards and behind them
BULK_X = (-140.0, 127.0)

# --- cards ----------------------------------------------------------------------
SLOTS, PITCH, SLOT1 = 21, 15.24, 336.6
WIDE, LONG, DEEP = 187.0, 252.0, 270.0  # across, from the lever edge to the shoulder, to the end of the contacts
CARD_X, CARD_Y = 127.0, 287.0  # lever edge; the side of the card that is at the rear


def slot(n):
    """Upper face of the card in slot n."""
    return SLOT1 - PITCH * (n - 1)


# slot: (picture, legend on the card as in the drawing, tongues on the lever edge (from, to) across the card)
CARDS = {
    1: ("storage", "", ()), 2: ("storage", "", ()), 3: ("storage", "", ()), 4: ("storage", "", ()),
    7: ("terminator", "", ((18.6, 60.8), (79.0, 126.6))),
    8: ("data", "ALTO II MEMORY DATA INTERFACE  EXTN MEM", ()),
    9: ("address", "ALTO II MEMORY ADDRESS INTERFACE  EXTN MEM", ((18.6, 87.0), (99.0, 165.4))),
    10: ("cram", "ALTO II CRAM BOARD  EXTN MEM", ()),
    11: ("control", "ALTO II CONTROL BOARD (2K)  EXTN MEM", ((27.8, 103.2), (119.5, 164.3))),
    12: ("alu", "ALTO II ARITHMETIC LOGIC UNIT", ()),
    13: ("display", "ALTO II DISPLAY CONTROL", ((115.3, 150.4),)),
    14: ("ethernet", "ALTO II ETHERNET", ((58.0, 94.3),)),
    21: ("disk", "ALTO II DISK CONTROL", ((70.4, 125.0),)),
}  # fmt: skip

# Storage card: the drawing shows five columns and its first and last rows; the rows between are spread evenly.
_COL = [38.4, 66.5, 94.6, 122.6, 150.7]
STORAGE = [(10.0, "net", _COL), *((25.0 + 13.2 * i, "ram", _COL) for i in range(8)), *((134.0 + 13.2 * i, "x16" if i % 3 else "x14", _COL) for i in range(8))]  # fmt: skip


def chips(name):
    """Rows of parts on one card: (distance from the lever edge, kind, places across)."""
    return STORAGE if name == "storage" else CHIPS[name]


# --- backplane (drawing 216284; photo BP) ----------------------------------------
BACK_X, BACK_Y, BACK_Z = -155.0, (81.0, 321.0), (13.0, 350.0)
PIN_Y, PINS = (118.0, 272.4), 61
LEDS = [("+15V", 238.0), ("-15V", 215.0), ("+5V", 192.0), ("+12V", 168.0), ("-5V", 145.0)]
SWITCH = (99.0, 326.0)
BARS = ((302.0, 316.0), (283.0, 298.0))  # two upright bus bars, y from and to
BAR_Z = (14.0, 274.0)
STUDS = [(290.5, 229.0), (309.0, 187.0), (290.5, 150.0), (309.0, 109.0), (290.5, 72.0), (309.0, 35.0)]
POSTS = [(302.0, 334.0), (302.0, 316.0)]

# --- supplies: x, y, z ranges ------------------------------------------------------
PS1 = ((78.0, 208.0), (329.0, 409.0), (32.0, 330.0))
PS2 = ((78.0, 208.0), (424.0, 508.0), (32.0, 330.0))
PS3 = ((78.0, 208.0), (524.0, 594.0), (32.0, 330.0))
PS4 = ((-199.0, -125.0), (355.0, 589.0), (34.0, 332.0))

# Barrier strip TB1 on the tray: its middle, x and y (drawing 216302, sheet 1)
TB1 = (-40.0, 389.0)

# --- disk drive --------------------------------------------------------------------
DRIVE_X, DRIVE_Y, DRIVE_Z = 214.0, (6.0, 575.0), (405.0, 539.0)
DRIVE_OUT = 670.0
# Connectors in the finned rear panel: x, z of the middle, width, height (Diablo manual, figure 2-5)
P1, P2, P5 = (51.0, 506.0, 20.0, 26.0), (-68.0, 490.0, 18.0, 52.0), (107.0, 490.0, 18.0, 52.0)
