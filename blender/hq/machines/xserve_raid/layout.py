"""Where everything inside the Xserve RAID sits, and where it lies on the desk once taken out. x as in the unit's frame, d = millimetres
behind the front of the bezel.

Controller board and processor card are measured from a photograph of the production boards, scaled to the width of the cage. Heights of
the parts are ESTIMATES."""

import random

MID = (209.0, 210.6)  # the midplane, across the whole unit
MID_BOX = (-215.0, 3.0, 215.0, 128.0)
MODULE_D = (224.0, 450.0)  # bodies of everything that plugs in from behind
CAGE = (20.0, 205.0, 119.0)  # d0, d1, roof of the drive cage

BOARD = (-67.0, 226.0, 67.0, 449.0)
BOARD_Z = 6.0  # over the foot of the controller
# x, d, along x, along d, height, picture
CHIPS = (
    *((x, 284.6, 19.2, 19.2, 3.0, "ata") for x in (-50.1, -18.7, 12.2, 41.3)), *((-46.6 + 12.45 * i, 248.3, 10.5, 6.4, 1.4, "sata") for i in range(7)),
    (32.3, 314.8, 13.0, 13.0, 1.6, "cpld"), (52.4, 310.8, 9.6, 9.6, 1.4, "cpld2"), (57.6, 422.8, 18.0, 37.0, 9.5, "timer"), (28.5, 402.0, 11.6, 14.0, 3.2, "flash"),
    (-33.6, 395.5, 27.0, 27.0, 2.6, "fc"), (3.0, 400.0, 20.0, 14.0, 2.4, "chip"), (22.7, 418.0, 8.6, 8.6, 1.4, "chip"), (37.9, 418.0, 8.6, 8.6, 1.4, "chip"), (-5.5, 434.4, 9.4, 9.0, 5.0, "magnet"),
    (36.0, 346.7, 20.0, 11.0, 1.1, "sdram"), (36.0, 366.5, 20.0, 11.0, 1.1, "sdram"), (-15.0, 428.0, 4.0, 9.0, 1.5, "chip"), (44.0, 403.6, 8.0, 5.0, 1.5, "chip"), (39.6, 425.7, 10.5, 4.4, 3.6, "silver"), (-59.4, 413.5, 5.2, 7.0, 1.8, "silver"),
)  # fmt: skip
REGULATORS = ((-54.2, 319.0, -1), (49.5, 262.0, 1))  # and the side of the tab
SOCKET = (56.5, 357.8, 14.0, 68.0)  # of the memory module
MEZZ = ((0.6, 361.3, 26.0, 5.0),)  # connector under the processor card
HEADER = (9.3, 427.5, 6.0, 16.0)
HM = ((25.0, 46.0), (-31.0, 48.0))  # beige connectors to the midplane: x, length
SFP_CAGE = (-38.6, 417.0, 449.6)
DENSE = ((-60, 258, 60, 272, 6), (-64, 296, 60, 304, 3), (-64, 326, 20, 376, 4), (-62, 404, -48, 446, 6), (-28, 404, 24, 446, 6), (24, 426, 46, 446, 5), (42, 396, 66, 404, 5), (20, 324, 26, 392, 3))  # fmt: skip

CARD = (-68.0, 293.5, 20.0, 408.0)  # processor card over the board; one corner is cut out
CARD_CUT = (-46.5, 329.5)
CARD_CHIPS = (
    (-12.2, 334.0, 21.0, 21.0, 2.4, "cpu"), (-39.6, 345.6, 9.5, 9.5, 1.4, "phy"), (-39.2, 367.7, 9.5, 9.5, 1.4, "phy"), (3.5, 385.0, 10.5, 20.3, 1.1, "sdram2"),
    (-52.7, 397.8, 7.4, 11.6, 1.2, "bus"), (-42.0, 383.9, 7.4, 11.6, 1.2, "bus"), (-41.6, 397.4, 7.4, 11.6, 1.2, "bus"), (-22.0, 396.0, 7.4, 11.6, 1.2, "bus"), (-53.3, 385.6, 6.4, 7.0, 1.2, "chip"), (-31.0, 396.7, 6.6, 7.4, 1.2, "chip"),
    (-35.3, 319.5, 7.0, 9.4, 1.6, "chip"), (-28.0, 356.0, 4.4, 10.8, 3.6, "silver"), (-20.6, 356.6, 4.6, 5.0, 1.4, "chip"), (-20.6, 366.8, 4.6, 5.0, 1.4, "chip"), (-11.0, 371.4, 5.6, 6.2, 1.4, "chip"),
    (-6.0, 299.8, 10.5, 8.6, 4.2, "chip"), (-15.4, 297.8, 7.4, 4.2, 2.6, "chip"), (8.0, 298.6, 4.2, 7.4, 2.6, "chip"),
)  # fmt: skip
CARD_COIL = (7.6, 343.0)
POSTS = ((-40.6, 309.4), (-12.6, 385.4))  # white nylon posts that carry the card
CARD_DENSE = ((-64, 332, -50, 380, 4), (-44, 312, -30, 340, 5), (-32, 312, -24, 324, 6), (-26, 346, -2, 352, 6), (6, 316, 16, 336, 6), (12, 360, 18, 402, 5), (-46, 352, -36, 360, 6), (-12, 376, -2, 380, 5))  # fmt: skip
MEMORY = (-33.8, 0.0, 33.8, 31.75)  # its own frame

# front panel boards behind the bezel: x0, z0, x1, z1
LEFT, RIGHT, CENTRE = (-186.4, 117.6, -95.0, 128.0), (96.0, 117.6, 202.0, 128.0), (-6.6, 12.0, 6.6, 112.0)
PANEL_D = 14.8  # rear face of these boards
SHELF = 103.2  # top of the shelf that carries the rear cables

REST = {  # middle of each part on the desk: x, y
    "controller_b": (-610.0, -318.0), "controller_a": (-430.0, -350.0), "board_a": (-258.0, -372.0), "lid_a": (-92.0, -385.0), "card_a": (41.0, -446.0), "memory_a": (41.0, -338.0),
    "cooling_a": (-610.0, -58.0), "cooling_b": (-430.0, -92.0), "supply_left": (-272.0, -120.0), "supply_right": (-132.0, -120.0), "battery_left": (-12.0, -146.0), "battery_right": (-12.0, 104.0),
    "midplane": (-330.0, 152.0), "rear_cable_left": (-292.0, 48.0), "rear_cable_right": (-292.0, 74.0), "id_panel": (-142.0, 44.0), "power_panel": (-92.0, 44.0),
    "bezel": (-440.0, 468.0), "board_left": (-620.0, 400.0), "board_right": (-500.0, 400.0), "board_centre": (-620.0, 340.0), "pipes_centre": (-500.0, 340.0),
    "pipes_left": (-410.0, 400.0), "pipes_right": (-350.0, 400.0), "button_carrier": (-290.0, 400.0), "lock_switch": (-410.0, 340.0),
}  # fmt: skip
AT = (330.0, 101.0, 0.0)  # where the unit stands on the desk


def small(areas, taken, seed):
    """Small parts by lot in the crowded areas, clear of the large ones: x, d, a, b, colour."""
    rng, out, taken = random.Random(seed), [], list(taken)
    kinds = (
        (1.6, 0.9, "tan"),
        (2.0, 1.2, "tan"),
        (1.6, 0.9, "sblack"),
        (3.2, 1.6, "tan"),
        (2.6, 1.6, "sblack"),
    )
    for x0, y0, x1, y1, n in areas:
        for _ in range(int((x1 - x0) * (y1 - y0) / 100 * n)):
            a, b, c = rng.choice(kinds)
            a, b = (b, a) if rng.random() < 0.5 else (a, b)
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if all(abs(x - p[0]) > (p[2] + a) / 2 + 0.7 or abs(y - p[1]) > (p[3] + b) / 2 + 0.7 for p in taken):
                out.append((x, y, a, b, c))
                taken.append((x, y, a, b))
    return out
