"""Places on the circuit board of the Shugart SA850, read from figure 5-2 of its service manual (39018-0).

u, v are pixels of that picture at 1700 wide: u grows to the front of the drive, v to its right side; S is mm a pixel,
set by the published width of the drive (217 mm). The table is measured, the picture itself is not used."""

S = 0.284

_ROWS = {
    415: (590, 742, 880, 957),
    510: (437, 513, 590, 665, 742, 803, 880, 957),
    610: (437, 513, 590, 665, 742, 957),
    712: (437, 513, 590, 665, 742),
    815: (437, 590, 665, 742),
}
# u, v, legs, colour
CHIPS = [(u, v, 14 if (u + v) % 3 else 16, "k") for u, vs in _ROWS.items() for v in vs]
CHIPS += [
    (790, 854, 18, "k"),
    (782, 957, 14, "k"),
    (415, 667, 16, "b"),
    (400, 803, 8, "k"),
    (885, 590, 8, "k"),
    (885, 665, 8, "k"),
]
CERAMIC = (815, 512)  # the large pale-lidded one

_FLAT = {
    512: (407, 463, 547, 620, 691, 773, 834, 915, 978),
    612: (407, 466, 545, 618, 690, 705, 772, 980),
    715: (465, 480, 540, 550, 690),
    805: (380, 393, 406, 419),
    815: (463, 553, 640, 690, 765),
    415: (617, 773),
    892: (558, 630),
    776: (880, 893, 906, 919),
    862: (770, 783, 796, 830, 843, 856, 869, 882, 895, 908, 921, 934),
    620: (900, 913, 926),
    700: (838, 910, 923, 936, 949),
}
SMALL = [(u, v, False) for u, vs in _FLAT.items() for v in vs]
SMALL += [(912, v, False) for v in range(690, 815, 13)] + [(897, v, False) for v in (402, 414, 426, 470, 483, 496, 509)]
# axial capacitors: u, v, length mm, colour
CANS = [
    (440, 390, 13, "alu"),
    (462, 480, 13, "alu"),
    (746, 626, 12, "tanres"),
    (707, 846, 11, "tanres"),
    (862, 957, 11, "nylon"),
]
FILMS = [(420, 832, 21, 6.5), (705, 880, 19, 6)]  # white blocks
JUMPERS = [
    (428, 517),
    (457, 562),
    (360, 577),
    (352, 672),
    (510, 705),
    (820, 712),
    (548, 776),
    (600, 840),
    (462, 917),
    (676, 630),
]
TANTALUM = [(697, 627), (784, 747), (768, 768)]
SCREWS = [(360, 363), (712, 357), (370, 990), (720, 990)]
