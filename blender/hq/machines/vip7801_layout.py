"""Places inside the VIP7801, millimetres, cabinet frame of vip7801_case.py.  No Blender here: the art stage reads it too.

Main units and where they sit: US patents 4 387 951 and 4 388 671.  Sizes are fitted to the closed model, see
vip7801.sources.md, "Inside".  The places of the chips are ESTIMATE.
"""

# logic unit: a flat plastic box that slides into the base from the rear
ENC = (194.0, 74.0, 433.2, 4.6, 62.0)  # half width, front, rear, bottom, top
SPLIT = 28.0  # where its two halves meet
BRD = (-188.0, 188.0, 78.0, 433.2, 24.0)  # x0, x1, y0, y1, top of the board
THICK = 1.6
TONGUE = (-180.0, -90.0, 60.0)  # contact fingers at the front edge
HOLE = (0.0, 254.0)  # the one screw
ROM = (-8.0, 181.0)  # plug-in character memory
SPRINGS = (-165.0, -85.0, -5.0, 80.0, 165.0)

# power supply: slides along a rail on the wall beside the tube
BAY = (101.8, 188.5, 76.0, 204.5, 4.0)  # the joint in the rear panel
PSU = (104.6, 186.0, 150.0, 422.0, 79.0, 201.0)
FINGERS = (92.0, 188.0)  # z of the supply's contact board

SHEET = 1.2
WALL_X = 98.5
SIDE_TOP = 202.0  # top of the side panel on the tube's other side
DECK = 69.0
DECK_Y = (232.0, 422.0)

# monitor board, standing left of the tube's neck (ESTIMATE)
MON = (-184.0, 236.0, 414.0, 78.0, 186.0)  # x of the parts side, y0, y1, z0, z1


def chips():
    """[(x, y, pins, row spacing)], pins along x."""
    out = [
        (-165 + i * 27.5, y, 16 if (i * 7 + j * 3) % 4 else 14, 7.62)
        for j, y in enumerate((340, 361, 382))
        for i in range(13)
    ]
    out += [(62 + i * 27, y, 16, 7.62) for y in (100, 121, 142, 163) for i in range(5)]
    out += [(-164 + i * 27, y, 14, 7.62) for y in (112, 133, 154, 175) for i in range(5)]
    out += [(x, 201, 16, 7.62) for x in (62, 89, 116, 143, 170)]
    out += [(-140, y, 40, 15.24) for y in (212, 242, 272)] + [(-82, 212, 24, 15.24), (-82, 242, 28, 15.24)]
    out += [(x, y, 24, 15.24) for y in (228, 256) for x in (54, 92, 130, 168)]
    out += [(-28 + i * 27, y, 16, 7.62) for y in (297, 318) for i in range(8)]
    return out


# keyboard: deck frame of vip7801_keys.py (x from the middle, y up the slope, z off the deck)
KPLATE = (-220.0, 220.0, -98.0, 44.0)
KBOARD = (-201.0, 198.0, -96.0, 78.0, -15.0)


def kphoto(px, py):
    """Point on the photo of the opened VIP7300 keyboard (2576 pixels wide) -> deck frame."""
    return (px - 1252) * 0.185, 44 + (302 - py) * 0.185
