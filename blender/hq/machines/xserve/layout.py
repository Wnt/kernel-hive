"""Where everything inside the Xserve (Early 2008) sits. x as in the server's frame, d = millimetres behind the front of the bezel.

Read from a straight photo of the open machine (htomari, CC BY-SA 2.0; 0.4435 mm a pixel along d, 0.447 along x) and, for what the air duct
hides there, from the photos in Apple's take-apart guide, most of which show the Xserve of 2006: the order of its regulators, their number and
the front edge of the logic board are therefore estimates. So are the heights."""

import random

ZB = 6.6  # component side of the logic board
MAIN = (-75.0, 323.0, 213.0, 745.0)  # x0, d0, x1, d1
CPUS = ((54.0, 448.0), (-28.0, 448.0))  # A, B
SINK = (79.0, 88.5)
HOLES = (18.0, 39.6)
DIMMS = tuple(111.6 + 13.45 * i for i in range(8))
FITTED = (0, 2, 4, 6)  # of the plain server; the full one fills all eight
DIMM_D = (368.0, 506.0)
NORTH = (-53.0, 493.5, 61.0, 545.0, 84.0)  # fins, then how far the plate with the two heat pipes runs on
SOUTH = (-37.0, 595.0, 22.0, 637.0)
RISERS = ((63.7, 572.6, 737.0, 575.0), (194.0, 572.6, 737.0, 640.0))  # x of the card, d0, d1, where its slot begins
RISER_Z = (12.0, 42.0)
RISER_PLUG = 38.2  # height of the slot: a card hangs with its parts down behind a bracket whose opening ends at 39
VIDEO = (70.0, 636.0, 160.5, 738.0)
VIDEO_Z = 16.6
VIDEO_SCREWS = ((73.5, 641.5), (74.0, 720.0), (150.5, 641.5), (150.5, 733.0))
BATTERY = (195.0, 562.0)
SCREWS = (
    (-63.6, 714.5),
    (41.2, 734.5),
    (-63.0, 558.0),
    (72.6, 587.4),
    (201.5, 593.8),
    (201.5, 726.4),
    (203.0, 336.0),
    (57.0, 335.0),
    (-65.0, 335.0),
)

# x, d, size along x, size along d, height, colour or picture
CHIPS = (
    (1.0, 669.2, 21.7, 11.2, 1.2, "flash"), (-33.4, 710.3, 12.0, 12.0, 1.6, "enet"), (89.1, 601.5, 13.2, 13.2, 2.0, "smc"), (124.3, 597.5, 10.5, 15.0, 1.4, "ics"),
    (144.5, 621.2, 9.7, 20.8, 1.2, "flash2"), (142.3, 558.0, 6.7, 6.7, 1.0, "chip"), (28.5, 640.2, 7.5, 6.0, 1.2, "chip"), (24.7, 670.2, 7.5, 7.5, 1.0, "chip"),
    (-22.4, 683.3, 8.2, 6.0, 1.5, "chip"), (6.8, 656.5, 9.0, 5.7, 1.5, "chip"), (24.7, 729.3, 8.2, 6.0, 1.5, "chip"), (-46.4, 577.8, 7.0, 7.0, 1.0, "chip"),
    (-56.2, 624.8, 6.6, 5.6, 1.5, "chip"), (175.0, 725.8, 6.6, 8.6, 1.5, "chip"), (88.6, 566.0, 9.0, 5.6, 1.5, "chip"),
    (-3.0, 334.0, 7.0, 7.0, 1.0, "chip"), (79.0, 334.0, 7.0, 7.0, 1.0, "chip"), (128.0, 343.0, 9.0, 9.0, 1.2, "chip"), (165.0, 343.0, 7.0, 7.0, 1.0, "chip"),
)  # fmt: skip
COILS = tuple((126.6 + 16.4 * i, 525.8, 11.0, 10.8, 4.4) for i in range(4)) + tuple(
    (-42.9 + 13.0 * i, 551.0, 9.6, 10.0, 4.4) for i in range(2)
)
PHASES = tuple(84.0 - 14.6 * i for i in range(5)) + tuple(
    -2.0 - 14.6 * i for i in range(5)
)  # x of the regulators of each processor
CHOKES = tuple((x, 386.5, 7.6, 9.4, 4.6) for x in PHASES)
SQUARE = tuple((x, 537.6, 6.0, 5.6, 2.4) for x in (122.4, 129.4, 138.6, 145.6, 154.8, 161.8, 171.0, 178.0)) + tuple(
    (-53.6, q, 9.0, 4.0, 2.6) for q in (675.0, 681.0, 691.5, 697.0, 702.5)
)
TANTALS = tuple((x, 358.6, 4.3, 7.3, 2.8) for x in PHASES)
TANTALS += tuple((s + 5.2 * i, 407.4, 4.3, 7.0, 2.8) for s in (-38.4, 43.6) for i in range(5)) + (
    (-47.0, 562.0, 4.3, 7.3, 2.8),
    (-34.0, 562.0, 4.3, 7.3, 2.8),
    (-29.0, 562.0, 4.3, 7.3, 2.8),
)
WHITE = tuple((x, 372.6, 6.0, 8.0, 2.4) for x, *_ in CHOKES)
CANS = (
    (9.8, 687.2, 9.8, 9.4),
    (121.3, 627.4, 9.8, 9.4),
    (192.4, 541.4, 9.8, 9.4),
)  # tall silver ones: x, d, diameter, height
PURPLE = ((-28.9, 578.6, 8.0, 7.0), (-11.2, 707.7, 8.0, 7.0), (0.8, 704.0, 8.0, 7.0), (126.5, 562.6, 8.0, 7.0), (159.5, 554.2, 8.0, 7.0), (168.5, 564.2, 8.0, 7.0), (201.4, 646.0, 8.0, 7.0), (201.4, 657.0, 8.0, 7.0),
          (201.4, 667.6, 8.0, 7.0), (-62.9, 573.6, 8.0, 7.0), (41.0, 340.0, 8.0, 7.0), (30.0, 340.0, 8.0, 7.0), (-30.0, 340.0, 8.0, 7.0), (-41.0, 340.0, 8.0, 7.0), (146.0, 333.0, 8.0, 7.0), (182.0, 342.0, 8.0, 7.0), (113.0, 340.0, 8.0, 7.0))  # fmt: skip
CRYSTALS = ((15.3, 709.0, 4.6, 10.6, 3.4), (84.2, 616.0, 10.0, 4.4, 3.4))
BUTTONS = tuple((110.6 + 7.4 * i, 579.0) for i in range(4)) + ((176.0, 583.3),)
HEADERS = ((-65.0, 624.5, 7.0, 16.0, 7.0), (35.4, 564.0, 6.0, 7.4, 5.0), (87.5, 627.0, 8.0, 5.6, 3.4))
FOAM = ((11.8, 366.0, 4.6, 76.0), (93.0, 366.0, 4.6, 76.0))
DENSE = (  # x0, d0, x1, d1, how many small parts for a square centimetre
    (-60, 565, -5, 592, 5), (-60, 640, 58, 742, 3.6), (28, 560, 58, 572, 1.5), (72, 548, 108, 632, 5), (110, 540, 186, 578, 4), (110, 585, 170, 632, 2.6),
    (172, 580, 190, 740, 1.6), (-68, 326, 104, 350, 3.4), (-68, 363, 104, 404, 2.6), (106, 326, 210, 362, 4), (24, 595, 58, 640, 3), (163, 640, 176, 738, 3), (-72, 547, -60, 740, 1.5), (90, 510, 210, 522, 2),
)  # fmt: skip

# drive backplane: a strip behind the drives that widens on the left; it lies over the tongue of the power board
BACK = ((-211, 229), (213, 229), (213, 250), (-111, 250), (-111, 366), (-176, 366), (-176, 331), (-211, 331))
BACK_BOX = (-211.0, 229.0, 213.0, 366.0)
BACK_Z = 14.4
BACK_SINK = (-157.0, 305.5, -125.0, 337.5)
BACK_FLASH = (-122.3, 278.5, 11.8, 21.0, 1.2, "flash2")
BACK_KNOB = (-163.0, 247.0)
BACK_PLUG = (-208.0, 317.0, -184.5, 336.0)
BACK_SLOTS = ((-168.5, 355.0), (-120.5, 355.0), (-30.0, 239.5), (90.0, 239.5))
BACK_DENSE = (
    (-208, 232, -114, 300, 5),
    (-108, 231, 210, 247, 1.8),
    (-208, 305, -160, 328, 3),
    (-178, 338, -114, 362, 1.4),
)
SATA = (-164.9, 0.0, 164.9)

POWER = ((-211, 333), (-131, 333), (-131, 275), (-86, 275), (-86, 404), (-211, 404))
POWER_BOX = (-211.0, 275.0, -86.0, 404.0)
POWER_Z = 6.6
POWER_KNOB = (-195.0, 387.0)
POWER_PLUG = (-206.0, 358.0, -184.0, 366.0)
POWER_OUT = tuple((x, 408.5) for x in (-194.0, -176.0, -122.0, -104.0))

PANEL = ((-209, 23), (-209, 10), (-141, 10), (-141, 23), (-68, 23), (-68, 70), (-209, 70))
PANEL_BOX = (-209.0, 10.0, -68.0, 70.0)
PANEL_Z = 33.2
PANEL_PLUG = (-99.0, 66.0, 40.0, 9.0, 8.0)
PANEL_DENSE = ((-206, 25, -120, 66, 4), (-118, 26, -72, 58, 4))

OPTICAL = ((92, 13), (218, 13), (218, 108), (196, 138), (92, 138))
OPTICAL_Z = (30.3, 42.6)
FAN_X = tuple(-65.6 + 42.86 * i for i in range(7))
FAN_BOX = (-88.0, 236.0, 212.0, 322.0)
DUCT = (
    (-109, 264),
    (-90, 264),
    (-90, 323),
    (213, 323),
    (213, 356),
    (101, 356),
    (101, 490),
    (-75.4, 490),
    (-75.4, 413),
    (-109, 413),
)
CAGE_Z = 30.0  # upper face of the plate over the drives


def small(areas, taken, seed):
    """Small parts by lot in the crowded areas, clear of the large ones: x, d, a, b, colour."""
    rng, out = random.Random(seed), []
    kinds = (
        (1.6, 0.9, "tan"),
        (2.0, 1.2, "tan"),
        (1.6, 0.9, "sblack"),
        (3.2, 1.6, "tan"),
        (2.6, 1.6, "sblack"),
        (1.0, 0.6, "white"),
    )
    for x0, y0, x1, y1, n in areas:
        for _ in range(int((x1 - x0) * (y1 - y0) / 100 * n)):
            a, b, c = rng.choice(kinds)
            if rng.random() < 0.5:
                a, b = b, a
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if all(abs(x - p[0]) > (p[2] + a) / 2 + 0.6 or abs(y - p[1]) > (p[3] + b) / 2 + 0.6 for p in taken):
                out.append((x, y, a, b, c))
                taken = (*taken, (x, y, a, b))
    return out


def large():
    """Everything big on the logic board: x, d, a, b."""
    out = [q[:4] for q in (*CHIPS, *COILS, *CHOKES, *SQUARE, *TANTALS, *WHITE, *CRYSTALS, *HEADERS, *FOAM)]
    out += (
        [(x, y, d, d) for x, y, d, _ in (*CANS, *PURPLE)]
        + [(x, y, 7, 7) for x, y in BUTTONS]
        + [(x, y, 13, 13) for x, y in SCREWS]
    )
    a, b, c, d = SOUTH
    out.append(((a + c) / 2, (b + d) / 2, c - a + 6, d - b + 16))
    a, b, c, d, e = NORTH
    out.append(((a + e) / 2, (b + d) / 2, e - a, d - b + 12))
    return out


# --- where the parts lie at the end: desk x, y of their middle ---------------------------------------------------------------------------

SLIDE = 150.0  # how far the server comes forward in its rack
EXTRA = 140.0  # and how much farther while the power supply comes out behind: the hall has a wall there
REST = {
    "mainboard": (-576, 256), "duct": (-261, 364), "fans": (-270, 196), "cables": (-62, 200), "psu": (-26, -312), "backplane": (-511, -41),
    "heatsink_a": (-156, -8), "heatsink_b": (-244, -8), "ic_cpu_a": (-156, -84), "ic_cpu_b": (-244, -84), "flex": (-660, -216), "power_board": (-526, -190), "ram": (-408, -190), "video": (-309, -190),
    "riser_1": (-236, -206), "riser_2": (-190, -206), "lock_rod": (-140, -214), "front_board": (-650, -362), "optical": (-486, -390), "psu_blank": (-370, -390),
    "drive_1": (662, -311), "drive_2": (662, -73), "drive_3": (662, 165),
}  # fmt: skip
REST_FULL = REST | {
    "ram": (-409, -190),
    "power_board": (-533, -190),
    "video": (-303, -190),
    "backplane": (-505, -41),
    "psu_2": (-104, -312),
    "fibre": (-362, -394),
    "lock_rod": (-158, -214),
}
LID = (-724.0, 494.0)  # its left edge, and the middle of its thickness
