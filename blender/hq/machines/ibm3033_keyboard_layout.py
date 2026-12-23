"""Places inside the 75-key keyboard of the IBM 3278, millimetres; sources in ibm3033.sources.md, "Keyboard".

Card table: u from the card's left end, v from its rear edge.  Slope: y from the top key row, z from the deck.
"""

HALF, BHALF = 203.0, 193.0  # half widths of the top and bottom plates
TOP, FLOOR, THICK = -15.0, -27.0, 1.2  # upper faces of the two plates on the slope
FRONT, REAR = -87.0, 12.0  # edges of the top plate on the slope
RAIL = (-102.0, 19.0)  # ends of the bottom plate's sloping part
STRIP = (177.0, 236.0, 26.0)  # level strip: y from, y to, height (keyboard frame)
SCREWS = (200.0, -38.0)  # end screws, on the slope
CLIPS = (-55.0, 41.0)
SPACE = (-84.0, 64.0)  # the two switches under the space bar

CARD = (-193.0, 226.0, 263.0, 43.0)  # left end, rear edge (keyboard frame), length, depth
CARD_Z = 28.9  # upper face
DIP = ((5.6, 26.0, 8), (19.6, 12.0, 16), (114.0, 12.0, 16), (124.0, 12.0, 16))
PURPLE = (179.0, 17.0)
MODULES = ((92.0, 27.0, 25.0, 23.0, "mod_a"), (141.7, 15.0, 11.0, 15.0, "mod_b"), (235.6, 34.0, 10.0, 11.0, "mod_b"))
TUBES = ((88.6, 6.0), (171.6, 4.5), (193.0, 4.5), (221.6, 5.0))  # metal-cased capacitors
RESISTORS = (
    (10.0, 3.0, "resistor"),
    (224.7, 18.0, "resistor"),
    (224.7, 24.0, "bluebody"),
    (153.0, 3.0, "darkgreen"),
    (238.7, 17.0, "yellow"),
)
DROPS = ((239.0, 9.0), (249.0, 20.0))
FASTENERS = ((5.5, 12.0), (255.0, 13.0))
EDGE = (166.3, 35.5, 124.0, 12.0)  # 30-way connector to the printed strip: u, v, length, depth
PLUG = (49.7, 29.0, 42.0, 13.0)  # cable connector
CLAMP = (53.0, -8.0, 39.0, 7.0)
JUMPERS = (26.0, 11.0)
CLICK_PLUG = (22.0, 34.0)

COIL = (150.0, 226.0, 21.0)  # middle of the clicker's coil (keyboard frame)
CORD = (-140.0, 235.0, 16.0)  # where the wires leave the cord's jacket
WIRES = (
    "wwhite",
    "black",
    "wwhite",
    "redwire",
    "yellow",
    "wwhite",
    "redwire",
    "wwhite",
    "green",
    "wwhite",
    "worange",
    "black",
)


def card(u, v, z=0.0):
    """Card table -> keyboard frame."""
    return CARD[0] + u, CARD[1] - v, CARD_Z + z
