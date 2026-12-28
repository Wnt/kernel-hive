"""Chassis, drives, supply, fan and small units of the opened Apollo DN3500, from the photo of the opened machine and the drawings of the
Technical Reference (disk 83 x 146 x 208 mm, floppy drive 41 x 145 x 201, supply 212.6 x 150). What the photo hides is an ESTIMATE."""

from machines import dn3500_board as plan
from machines import dn3500_dim as dim
from machines.dn3500_boards import Kit
from machines.dn3500_case import lamp_rows
from machines.dn3500_dim import DRIVE, FAN1, FAN2, SHEET, slot

BAY = (75.0, 237.0)  # outer faces of the drive bay
BAY_Y = (-128.0, 86.0)
LID = 157.0
FACE = -117.0  # front sheet of the chassis
MID = 155.6  # middle of the drives
PSU = (28.7, 241.3, 132.0, 281.0, 10.4, 160.2)
CHIPS = [(20 + 24 * i, 22 + 26 * j) for i in range(5) for j in range(3)]


def frame(m, arts):
    s = Kit(arts)
    b0, b1 = BAY
    y0, y1 = BAY_Y
    # sheet behind the plastic front: a window for the lamps, a notch above
    for x0, x1, z0, z1 in (
        (-262, -45, 9, 166),
        (-45, -27, 9, 150),
        (-27, 14, 9, 166),
        (14, 60, 9, 106),
        (14, 60, 152, 166),
        (60, 74, 9, 166),
    ):
        u0, v0, u1, v1 = s.bit("chfront", ((x0 + 262) / 340, (z0 - 9) / 157, (x1 + 262) / 340, (z1 - 9) / 157))
        s.quad([(x0, FACE, z0), (x1, FACE, z0), (x1, FACE, z1), (x0, FACE, z1)], (u0, v0, u1, v1))
        s.quad([(x1, FACE + 1, z0), (x0, FACE + 1, z0), (x0, FACE + 1, z1), (x1, FACE + 1, z1)], (u1, v0, u0, v1))
    for x0, x1 in ((-262, -45), (-27, b0 - 1)):
        s.block(x0, x1, FACE, FACE + 1.9, 165, 166, "zinc")
    s.block(b1 + 0.2, 262, FACE, FACE + 1, 9, 166, "zinc")
    s.sheet([(-250.5, FACE + 1, 159), (-262, FACE + 1, 159), (-253, -86, 159), (-250.5, -86, 159)], "zinc", 1.0)
    # one rail along the side of the cards; the other side is open once the cover is off
    s.block(-264, -254, -84, SHEET - 1.6, 99, 100, "zinc")
    s.block(-264, -263, -84, SHEET - 1.6, 62, 99, "zinc")
    s.block(-264, -254, -84, SHEET - 1.6, 61, 62, "zinc")
    # drive bay: two walls, a shelf's angles, the slots pressed in them
    for x, way in ((b0, 1), (b1 - 1.2, -1)):
        s.block(x, x + 1.2, y0, y1, 10, 152, "zinc")
        for z in (12.6, 100.0, 105.6):
            s.block(*sorted((x + (1.2 if way > 0 else 0), x + way * 7)), y0 + 4, y1 - 4, z, z + 1.0, "zinc2")
        for i in range(3):
            y = -90 + 62 * i
            for z in (44.0, 126.0):
                xx = x - 0.15 if way > 0 else x + 1.2
                s.block(xx, xx + 0.15, y, y + 26, z, z + 5, "void")
    s.block(b0, b1, y1 - 1.0, y1, 10, 14, "zinc")
    # ledge for the brackets of the cards
    s.block(-247, -80, dim.CARD + 7.8, SHEET - 1.6, 129.6, 130.8, "zinc")
    s.block(-247, -80, SHEET - 2.8, SHEET - 1.6, 126, 129.6, "zinc")
    return [s.make("bits_frame", m["inside"], 40)]


def card_guides(m, arts):
    """Shelf at the front that holds the free ends of the cards in black grooves."""
    s = Kit(arts)
    g0, g1, top = -84.0, -247.0, 160.0
    s.block(g1, g0, FACE + 1, -79, top, top + 1, "zinc")
    for x in (g0 - 1, g1):
        s.block(x, x + 1, FACE + 1, -72, 10, top, "zinc")
    s.block(g1 + 1, g0 - 1, -80, -79, 138, top, "zinc")
    s.rod(-104, -100, 0, 2.4, top + 1, top + 1.05, "void", "z", 12)
    for n in range(1, 8):
        x = slot(n) + plan.PCB - 0.8
        for t in (-4.2, 1.4):
            s.block(x + t, x + t + 2.8, -79, -66, 28, 137, "black2")
        s.block(x - 1.4, x + 1.4, -79, -77, 28, 137, "black2")
    return [s.make("bits_guides", m["inside"], 40)]


def plug(m, arts, name, *blocks):
    """Heads of leads that are pulled out before the parts they join come apart. Their shape is an ESTIMATE."""
    s = Kit(arts)
    for b in blocks:
        s.block(*b)
    return [s.make(f"bits_{name}", m["inside"], 40)]


def lamp_board(m, arts):
    """Small board with the five lamps that shine through the front."""
    s = Kit(arts)
    y = -125.0
    s.block(41, 67, y, y + 1.6, 106, 149, "pcbmem")
    for z in lamp_rows():
        s.rod(53.6, 0, z, 2.1, y - 11.0, y, "ledoff", "y", 10)
        s.rod(53.6, 0, z, 2.5, y - 2.4, y, "ledoff", "y", 10)
    s.block(47, 62, y - 6.4, y, 143.4, 150, "white2")
    s.block(43, 65, y + 1.6, y + 5.0, 111, 113, "zinc")
    for x in (44, 64):
        s.block(x - 1.4, x + 1.4, y + 1.6, FACE, 108, 111, "white2")
    return [s.make("bits_lamps", m["inside"], 40)]


def bay_cover(m, arts):
    """Zinc sheet over both drives, with two pressed steps, the warning about the battery, a hole and a catch."""
    s = Kit(arts)
    b0, b1 = BAY[0] - 1.4, BAY[1] + 1.4
    prof = [
        (-128, LID),
        (-74, LID),
        (-66, LID - 3),
        (-9, LID - 3),
        (-1, LID - 6),
        (82, LID - 6),
        (87.6, LID - 11),
        (87.6, 134),
    ]
    for (a, z), (b, w) in zip(prof, prof[1:]):
        s.sheet([(b0, a, z), (b1, a, z), (b1, b, w), (b0, b, w)], "zinc", 1.0)
        if z > 140:
            for x, t in ((b0, -1), (b1, 1)):
                p = [(x, a, z), (x, b, max(w, 140)), (x, b, 140), (x, a, 140)]
                s.sheet(p, "zinc", 1.0)
                del t
    s.frame((1, 0, 0), (0, 1, 0), (111.0, -125.0, LID + 0.62))
    s.quad([(0, 0, 0), (92, 0, 0), (92, 50, 0), (0, 50, 0)], "warning")
    s.rod(105, 156, 0, 4.0, -5.72, -5.6, "void", "z", 16)
    s.rod(-15, 28, 0, 4.0, 0, 0.8, "zinc2", "z", 14)
    return [s.make("bits_baycover", m["inside"], 40)]


def floppy_body(m, arts):
    s = Kit(arts)
    x0, x1 = MID - 73, MID + 73
    y, e = DRIVE + 13.2, DRIVE + 200.0
    s.block(x0, x0 + 3, y, e, 108, 147, "casting")
    s.block(x1 - 3, x1, y, e, 108, 147, "casting")
    s.block(x0 + 3, x1 - 3, y, e, 108, 110.5, "casting")
    s.block(x0 + 3, x1 - 3, y + 56, e, 110.5, 141, "casting")
    s.block(x0 + 6, x1 - 6, y + 62, e - 3, 145.6, 147, "pcbmem")
    old = s.frame((1, 0, 0), (0, 1, 0), (x0 + 6, y + 62, 147))
    for u, v in CHIPS:
        s.box(17.8, 6.6, 2.0, "chip", u, v, 0.0)
    s.m = old
    s.block(x0 + 3, x1 - 3, y + 3, y + 56, 146, 147.2, "zinc")
    s.block(MID - 58, MID - 12, e - 2, e + 7, 126, 127.6, "gold")
    s.block(MID + 34, MID + 56, e - 6, e + 5, 118, 127, "white2")
    return [s.make("bits_floppy", m["inside"], 40)]


def winchester(m, arts):
    """Full-height disk with the two edge contacts of ESDI and its power socket at the rear."""
    s = Kit(arts)
    x0, x1 = MID - 73, MID + 73
    y, z0, z1 = -136.0, 14.4, 97.6
    s.block(x0 - 1, x1 + 1, y, y + 5, z0 - 0.4, z1 + 1, "bezeldark")
    # the maker's front view draws a band of grooves with a small light in it
    for i in range(4):
        z = z0 + 34 + 5.0 * i
        s.block(MID - 61, MID - 28, y - 0.15, y, z, z + 1.8, "void")
        s.block(MID - 8, MID + 61, y - 0.15, y, z, z + 1.8, "void")
    s.block(MID - 24, MID - 12, y - 0.6, y, z0 + 38, z0 + 46, "ledoff")
    s.block(x0 + 4, x1 - 4, y + 5, y + 196, z0 + 12, z1 - 2, "casting")
    for x in (x0, x1 - 6):
        s.block(x, x + 6, y + 5, y + 200, z0 + 4, z0 + 26, "casting")
    for i in range(8):
        for x in (x0 + 2.6, x1 - 4):
            s.block(x, x + 1.4, y + 20 + i * 22, y + 24 + i * 22, z0 + 30, z1 - 8, "casting")
    s.block(x0 + 6, x1 - 6, y + 8, y + 201, z0 + 1, z0 + 2.6, "pcbmem")
    s.block(x0 + 10, x1 - 10, y + 194, y + 203, z0 + 12, z0 + 60, "casting")
    old = s.frame((1, 0, 0), (0, 1, 0), (MID - 55, y + 60, z1 - 1.9))
    s.quad([(0, 0, 0), (110, 0, 0), (110, 40, 0), (0, 40, 0)], "drivelabel")
    s.m = old
    s.block(x0 + 14, x1 - 24, y + 203, y + 203.4, z0 + 44, z0 + 56, "redlabel")
    s.block(MID - 60, MID - 14, y + 200, y + 209, z0 + 1, z0 + 2.6, "gold")
    s.block(MID - 6, MID + 22, y + 200, y + 209, z0 + 1, z0 + 2.6, "gold")
    s.block(MID + 34, MID + 56, y + 198, y + 208, z0 + 2.6, z0 + 13, "white2")
    return [s.make("bits_winchester", m["inside"], 40)]


def supply(m, arts):
    """The Astec box: its lid with the printed labels, two screws, the grommet from which the loom comes."""
    s = Kit(arts)
    x0, x1, y0, y1, z0, z1 = PSU
    fx, fz = FAN1
    deep = y1 - 21.5
    s.block(x0, x1, y0, deep, z0, z1, "psu")
    s.block(x0, x1, deep, y1, fz + 45.8, z1, "psu")
    s.block(x0, fx - 46.6, deep, y1, 49, fz + 45.8, "psu")
    s.block(fx + 46.6, x1, deep, y1, 49, fz + 45.8, "psu")
    s.block(fx - 46.6, fx + 46.6, deep, y1, 49, fz - 45.8, "psu")
    s.frame((-1, 0, 0), (0, -1, 0), (x1, y1, z1 + 0.15))
    s.quad([(0, 0, 0), (x1 - x0, 0, 0), (x1 - x0, y1 - y0, 0), (0, y1 - y0, 0)], "psutop")
    s.screws((28.5, 6.0, 0), (181, 5.0, 0), r=3.8)
    # tongues that hold the lid at both ends
    for u in (0.0, x1 - x0):
        a = -0.8 if not u else 0.0
        s.block(u + a, u + a + 0.8, 52, 104, -46, 0.1, "seal")
    s.rod(0, 131, -18, 11, x1 - x0, x1 - x0 + 5, "dark", "x", 18)
    s.rod(0, 131, -18, 8.4, x1 - x0 + 5, x1 - x0 + 14, "black2", "x", 18)
    return [s.make("bits_supply", m["inside"], 40)]


def middle_fan(m, arts):
    """Holder of the middle fan: a light plastic frame before and behind it."""
    s = Kit(arts)
    x, z = FAN2
    for a, b in ((SHEET - 40, SHEET - 34), (SHEET - 9.0, SHEET - 5.6)):
        s.block(x - 49.5, x - 45.5, a, b, z - 45.5, z + 49.5, "resin")
        s.block(x + 45.5, x + 49.5, a, b, z - 45.5, z + 49.5, "resin")
        s.block(x - 49.5, x + 49.5, a, b, z + 45.5, z + 49.5, "resin")
        s.block(x - 49.5, x + 49.5, a, b, z - 45.5, z - 43.6, "resin")
    s.block(x - 22, x + 26, SHEET - 38, SHEET - 34.5, z + 49.5, z + 51.5, "resin")
    for sx in (-1, 1):  # frame of the fan itself, open between its two flanges
        s.block(x + sx * 45 - 0.6, x + sx * 45 + 0.6, SHEET - 34, SHEET - 9, z - 43.6, z + 45.5, "black2")
    s.block(x - 45, x + 45, SHEET - 34, SHEET - 31, z + 42, z + 45.4, "black")
    s.block(x - 45, x + 45, SHEET - 12, SHEET - 9.1, z + 42, z + 45.4, "black")
    s.rod(x, 0, z, 43.4, SHEET - 31, SHEET - 12, "black", "y", 28)
    # wires with half of the red plug
    for d, c in ((0, "wred"), (3, "black2")):
        s.cord(
            [
                (x + 30 + d, SHEET - 20, z + 46),
                (x + 26 + d, SHEET - 44, z + 40),
                (x + 30 + d, SHEET - 60, z + 22),
                (x + 27.5 + d, SHEET - 84, 62),
            ],
            1.1,
            c,
            5,
            4,
        )
    s.block(x + 23, x + 35, SHEET - 108, SHEET - 83, 56, 68, "redplug")
    return [s.make("bits_fanhold", m["inside"], 40)]


def battery(m, arts):
    s = Kit(arts)
    s.block(47.5, 69.5, 6, 59, 19, 62, "battery")
    s.block(48.5, 68.5, 7, 58, 62, 62.3, "black2")
    return [s.make("bits_battery", m["inside"], 40)]


def memory_bracket(m, arts):
    """Plate in front with a window for the lamp wires, a strip of tongues on it, one to each rail of the memory boards."""
    s = Kit(arts)
    z = 158.0
    for x0, x1, y0, y1 in ((-19, 72, -105, -80), (46, 72, FACE + 1.2, -105), (-19, 14, FACE + 1.2, -105)):
        s.block(x0, x1, y0, y1, z, z + 1.2, "zinc")
    s.block(43, 72, -81.2, -80, z - 20, z, "zinc")
    s.block(-19, 44, -94, -80, z + 1.2, z + 2.2, "zinc")
    for x in plan.MEM_X:
        s.block(x - 7.0, x + 5.0, -80, -69.4, z + 1.2, z + 2.2, "zinc")
        s.block(x - 7.0, x + 5.0, -70.6, -69.4, 113, z + 1.2, "zinc")
        s.screws((x - 1.0, -76.5, z + 2.2), r=3.8)
        s.rod(x + 7.0, 0, 128, 1.6, -80, -68, "tin", "y", 8)
    s.screws((35, -87, z + 2.2), (-6, -87, z + 2.2), r=3.6)
    for x in (62, -9):
        s.rod(x, -106, 0, 3.0, z + 1.2, z + 1.26, "void", "z", 12)
    return [s.make("bits_membracket", m["inside"], 40)]
