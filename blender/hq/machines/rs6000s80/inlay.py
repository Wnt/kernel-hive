"""Places inside the RS/6000 S80, millimetres, in the frames of rs6000s80_layout. Slots after the location drawings of the service guide, which are
schematic: their proportions are kept and fitted between the posts. Depths are SCALED from the exploded drawings."""

from machines.rs6000s80 import layout as lay

POST = 256.0  # half the opening of the frame
OPEN_Z = (112.0, 1332.0)
CAGE_W = 504.0
CARD_Z = (832.0, 1312.0)
CARD_D = 340.0
CARD_Y = 112.0  # front edge of the cards behind the cover plane
PLANE_Y = (454.0, 462.0)  # the system backplane
SHELF_CARDS = 822.0
SHELF_LOW = 552.0
REG_Z = (566.0, 802.0)
REG_D = 300.0
BLOW_Z = (364.0, 516.0)
BLOW_D = 262.0
BULK_Z = (122.0, 350.0)
BULK_W = 80.0
BULK_D = 285.0
LOW_Y = 96.0  # front of the blowers and the bulk supplies
SHIELD_Y = 86.0
SHIELDS = {"cards": (821.0, 1320.0), "regulators": (557.0, 806.0), "power": (120.0, 523.0)}  # measured in their drawing
REAR_CARD_Y = lay.DEEP["cec"] - PLANE_Y[1] - 2 - CARD_D  # front edge of the rear cards, from the rear cover plane


def _row(items, gap_after, gap):
    """Slots from the left: (name, x0, x1, kind)."""
    x, out = -CAGE_W / 2, []
    k = CAGE_W / (sum(w for _, w, _ in items) + gap)
    for n, w, kind in items:
        out.append((n, x, x + w * k, kind))
        x += w * k + (gap * k if n == gap_after else 0)
    return out


def _memory(a, b, w):
    return [(f"M{n:02d}", w, "memory") for n in range(a, b)]


FRONT = _row([*_memory(1, 4, 42), ("M04", 50, "regulator"), ("M05", 52, "processor"), ("M06", 52, "processor"), ("M07", 52, "regulator"), *_memory(8, 11, 42)], "M05", 105)  # fmt: skip
REAR = _row([*_memory(11, 16, 42.5), ("M16", 64, "processor"), ("M17", 64, "hub"), ("M18", 64, "processor"), ("M19", 64, "clock"), *_memory(20, 25, 42.5)], "M17", 21)  # fmt: skip
REGULATORS = [(-219 + 42.4 * i, -219 + 42.4 * i + 38) for i in range(10)]
BLOWERS = ((-252.0, -2.0), (2.0, 252.0))
BULKS = [(-249 + 83 * i, -249 + 83 * i + BULK_W) for i in range(6)]
SPCN = (200.0, 236.0)  # seen from the rear
AC_BOX = (4.0, 250.0)

# --- the I/O drawer, seen from the front or from the rear, z from its lower edge -----------------------------------------------------
PSU = (366 * lay.RPX[0], 228 * lay.RPX[1])
PSU_D = 425.0
TRAY_Z = (lay.rz(458), lay.rz(243))
TRAY_D = 397.0
PLANAR = (426.0, 372.0)
PCI = (175.0, 98.0)
CAGE_D = 283.0
BLOWER_D = 242.0
SLOTS = [1230 + 35.5 * i for i in range(8)] + [1719 + 36.2 * i for i in range(6)]
LONG = (1, 5, 9, 10, 14)  # the 64-bit slots; IBM numbers them from the left
BOARD_X = 1577.0 - PLANAR[0] / 2 / lay.RPX[0]  # left end of the board in the pixels of the drawing


def slot_places():
    """(x, y0, y1) of the PCI slots on the board: x from its left end as seen from the rear, y from its inner edge to the rear."""
    y1 = PLANAR[1] - 32
    return [((x + 11 - BOARD_X) * lay.RPX[0], y1 - (128 if i + 1 in LONG else 85), y1) for i, x in enumerate(SLOTS)]
