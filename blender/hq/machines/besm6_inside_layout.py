"""Places inside the opened cabinet of the BESM-6, in millimetres. Sources: besm6.sources.md, "Inside".

A card has its own frame: u from the front of its end towards the rear, v up from its foot, w out of the side that carries the parts (that
is the right side as one stands before the rack). Places on the two cards were read off two photos through solved cameras."""

from machines import besm6_layout as lay

UNIT = 1  # the control unit, second from the left
END, RAIL, DEEP = 7.4, 176, 186  # thickness of the end bar, length of the frame, depth with the connector
LEDGE, GROOVE = 3.6, 5.2  # the groove the guide pins run in, above and below
RIM = 9.0  # height of the frame's rails with the groove
FACE, BACK = 0.0, -1.6  # the two faces of the board
BOARD = {"u": (26, 160), "ur": (17, 160)}  # u of the board
STRIP = {"u": (26, 47), "ur": (17, 47)}  # the small board in front, on top of the other
V0, V1 = 9.5, 143.5
CONTACTS = [146 - 7.0 * i for i in range(20)]
LAMPS = [lay.CARD_H - 22.3 - 31 * i for i in range(4)]
JACKS = [lay.CARD_H - 38 - 31 * i for i in range(4)]
# drawn out: name -> (row, place from the left, kind, how far it comes out)
PULLED = {"shown": (0, 70, "u", 222), "two": (0, 69, "ur", 118), "three": (1, 65, "ur", 96)}
WORDS = {"u": "У", "ur": "УР"}
SOCKET = (258.5, 276)  # y of the sockets' contacts and of the sheet behind them
REAR = 279  # y of the wiring side
BARE = {(1, 53), (1, 54)}  # places with no socket behind the empty slot, only the slotted sheet

CELL = 32.0
# one of the four equal circuits of the card marked У, the uppermost: kind, u, v, angle from u, colour
_ONE = (
    ("res", 48.2, 132.4, 90, "orange"), ("res", 41.9, 124.8, 90, "green"), ("res", 49.0, 123.6, -12, "orange"), ("black", 42.5, 111.5, 0, ""),
    ("can", 61.7, 128.0, 0, ""), ("can", 62.3, 110.7, 0, ""), ("core", 81.8, 120.5, 0, "016"), ("res", 80.2, 135.4, -14, "red"), ("res", 78.5, 105.4, -6, "green"),
    ("res", 105.8, 136.0, -8, "green"), ("res", 100.5, 132.0, -8, "green"), ("res", 101.4, 127.5, -8, "black"), ("res", 101.6, 123.2, -8, "black"),
    ("res", 100.8, 119.0, -8, "black"), ("res", 100.2, 114.7, -8, "black"), ("res", 100.1, 110.4, -4, "green"), ("res", 99.0, 106.6, -4, "green"),
    ("res", 113.6, 126.0, 90, "red"), ("res", 112.4, 109.6, 88, "red"), ("can", 121.5, 127.4, 0, ""), ("can", 121.5, 111.6, 0, ""),
    ("can", 153.0, 131.0, 0, ""), ("res", 136.4, 136.1, -10, "green"), ("res", 142.7, 132.0, -8, "grey"), ("res", 137.4, 127.6, -8, "orange"), ("res", 143.0, 123.8, -8, "grey"),
    ("res", 138.5, 118.9, -8, "green"), ("res", 153.0, 118.4, -12, "green"), ("res", 142.7, 114.6, -8, "grey"), ("res", 141.8, 110.4, -8, "grey"),
    ("res", 140.9, 106.2, -8, "grey"),
)  # fmt: skip
U_PARTS = tuple((k, u, v - CELL * i, a, c) for i in range(4) for k, u, v, a, c in _ONE)
U_PARTS += (("flat", 83, 141.2, 0, ""), ("flat", 97.5, 141.2, 0, ""), ("flat", 113, 141.2, 0, ""), ("flat", 151, 141, 0, ""), 
            ("square", 30.6, 21, 90, ""), ("flat", 78, 11.6, 0, ""), ("square", 96, 13.5, 20, ""))  # fmt: skip
# the card marked УР: two halves of a circuit round a long tube
_HALF = (
    ("res", 38.9, 25.6, 90, "orange"), ("res", 30.1, 18.4, 90, "orange"), ("res", 39.0, 18.2, 0, "orange"), ("black", 32.3, 6.2, 0, ""),
    ("res", 91.5, 22.0, 90, "orange"), ("res", 95.5, 21.0, 90, "black"), ("res", 99.0, 20.6, 90, "black"), ("res", 102.5, 20.4, 90, "grey"), ("res", 83.5, 14.4, 0, "orange"),
    ("res", 105.0, 15.0, 90, "black"), ("res", 119.0, 24.0, 90, "orange"), ("square", 109.5, 27.5, 0, ""), ("square", 125.5, 24.0, 90, ""),
    ("core", 93.6, 0, 0, "016"), ("core", 109.6, 0, 0, "015"), ("res", 84.0, -14.4, 0, "orange"), ("res", 84.0, -18.2, 0, "orange"), ("res", 91.0, -18.6, 90, "orange"),
    ("res", 95.0, -17.6, 90, "black"), ("res", 99.4, -17.4, 90, "black"), ("res", 103.5, -17.2, 90, "black"), ("res", 107.8, -17.0, 90, "grey"),
    ("res", 114.7, -11.6, 90, "orange"), ("res", 121.5, -10.0, 90, "grey"), ("res", 125.0, -9.0, 90, "grey"), ("res", 122.0, 8.0, 90, "grey"), ("res", 118.5, 7.0, 90, "orange"),
)  # fmt: skip
UR_PARTS = tuple((k, u, 106 + v, a, c) for k, u, v, a, c in _HALF) + tuple(
    (k, u, 47 + v * (0.94 if v < 0 else 1), a, c) for k, u, v, a, c in _HALF if (k, u) != ("square", 125.5)
)
UR_PARTS += (
    ("tube", 102, 76.7, 0, ""),
    ("res", 119.5, 76.5, 90, "orange"),
    ("square", 27.5, 21.0, 90, ""),
    ("flat", 36.0, 12.0, 0, ""),
)
UR_CANS = [128.2 - 14.8 * i for i in range(8)]  # tops of the transistors in the wide carrier
UR_CARRIER, UR_REAR, UR_INNER = (55, 71), (131, 149), (47.5, 54)
UR_HOLES = {32: (83, 23)}  # empty round holes in the small board
UR_FULL = (1, 6)  # which holes of the rear carrier hold a transistor
PARTS = {"u": U_PARTS, "ur": UR_PARTS}


def empty(row):
    return [j for j, k in enumerate(lay.runs(lay.CARDS[UNIT][row])) if k == "."]


def open_places(row):
    """Places without a card once the three are drawn out."""
    return sorted({*empty(row), *(j for r, j, _, _ in PULLED.values() if r == row)})


def gaps(row):
    """Runs of neighbouring open places: (first, last)."""
    out = []
    for j in open_places(row):
        if out and out[-1][1] == j - 1:
            out[-1][1] = j
        else:
            out.append([j, j])
    return [tuple(g) for g in out]


def place_x(j):
    return -lay.SLOTS * lay.PITCH / 2 + (j + 0.5) * lay.PITCH
