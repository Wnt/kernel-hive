"""Where the parts sit on the circuit boards inside the IBM PS/2 Model 80. No Blender, no Pillow: the artwork and the
model both read this table. Each board has a frame of its own in millimetres, `a` to the right and `h` upwards, components
towards the viewer.
  main  system board of the 16 MHz machines: a from the rear edge to the front, h from its lower edge
  esdi  "ESDI Hard Disk Attachment": a from its blue handle at the front to the bracket at the rear, h from the contacts
  mem   memory card of 1 MB: a from the rear to the front, h from its connector outwards
Sources and what is estimated: ps2m80.sources.md, "Inside".
"""

from machines.ps2m77_layout import Board

MAIN = (290.0, 400.0)
REAR_Y, LOW_Z = 468.0, 28.0  # machine frame: rear and lower edge of the system board
# card slots 1 to 8: contacts (from, to) along a; 1, 2 and 4 take 32 bits, 6 has the video extension
SLOTS = {1: (37, 157), 2: (37, 157), 3: (41, 118), 4: (37, 157), 5: (41, 118), 6: (28, 118), 7: (41, 118), 8: (41, 118)}
POWER = (93.5, 386.0)
MEMORY = (73.0, (368.0, 353.0))  # middle along a; both sockets
FLOPPY = (277.0, 377.0)
CPU, FPU, LID = (220.5, 78.0), (256.5, 68.0), (257.0, 103.0)
BATTERY = (284.0, 94.0)


def slot_h(n):
    return 195.0 - 21.25 * (8 - n) - 9.2 - LOW_Z


def photo(x, y):
    """Place on the system board from the square photo of the open machine."""
    return (x - 290) / 3.35 + 41, 94 - (y - 1452) / 3.2


def main():
    b = Board("main", *MAIN)
    n = 0

    def so(a, h, wide=False):
        nonlocal n
        n += 1
        size = (7.5, 12.8, (10, 0)) if wide else (3.9, 9.9, (8, 0))
        b.chip(f"U{n}", a, h, *size, "", 1.2, 2.2 if wide else 1.6)

    for x, y in ((650, 1470), (740, 1580), (795, 1580), (855, 1580), (735, 1625), (795, 1625), (865, 1630), (735, 1670), (795, 1665), (860, 1665),
                 (575, 585), (620, 585), (700, 585), (745, 585), (635, 632), (670, 632), (710, 632), (750, 632), (870, 585)):  # fmt: skip
        so(*photo(x, y), True)
    for x, y in ((235, 1500), (235, 1545), (235, 1582), (235, 1620), (235, 1660), (818, 535), (850, 620)):
        so(*photo(x, y))
    # the middle of the board is hidden by the disk in every photo: ESTIMATE
    for a, h in [(150 + 14 * i, 262 - 21 * j) for j in range(5) for i in range(6)] + [
        (118 + 12 * i, 215 - 20 * j) for j in range(2) for i in range(2)
    ]:
        so(a, h, True)
    b.chip("U70", 173, 386, 51.0, 13.6, (0, 20), "", 1.0, 4.4, turn=0, pitch=2.54)
    for i in range(4):
        kind = "label" if i in (1, 2) else "chip"
        b.chip(f"U{71 + i}", 258, 273 - 22.3 * i, 35.6, 13.6, (0, 14), "", 1.0, 4.4, kind, 0, 2.54)
    b.chip("U80", 83, 199, 28, 28, (32, 32), "IBM", 1.6, 3.6, turn=0, pitch=0.8)
    b.chip("U81", 246, 318, 28, 28, (17, 17), "IBM", 1.0, 4.2, turn=0)
    b.chip("U82", *LID, 27, 27, (0, 0), "", 0.0, 3.4, "metal")
    b.chip("U83", *photo(680, 1577), 11.4, 11.4, (7, 7), "", 0.7, 4.0)
    b.chip("U84", *photo(817, 592), 11.4, 11.4, (7, 7), "", 0.7, 4.0)
    b.chip("U12", *photo(980, 1645), 18.8, 6.4, (0, 8), "", 0.8, 3.6, turn=0, pitch=2.54)
    for x, y in ((575, 1470), (710, 1536), (770, 1705), (822, 1700), (235, 1695)):
        b.chip("", *photo(x, y), 10.6, 5.4, (0, 0), "", 0.0, 2.4, "tan", 0)
    for x, y in ((186, 1530), (975, 1505), (955, 1580), (690, 1680), (525, 560), (772, 520)):
        b.bit("elco", *photo(x, y), 0, c="tant")
    for i in range(16):
        b.bit("smd", *photo(572 + 14 * (i % 3), 492 + 13 * (i // 3)), 0, w=2.6, d=1.4, c="smdtan")
    b.bit("crystal", *photo(985, 1690), 0)
    b.holes = [(5, 5, 2), (285, 5, 2), (5, 236, 2), (285, 236, 2), (5, 395, 2), (240, 395, 2)]
    b.text = [(100, 396.6, "© IBM 1987", 2.6, 0), (15, 368, "J16", 2.6, 0), (15, 353, "J15", 2.6, 0)]
    b.text += [(33 if q[0] > 36 else 22, slot_h(i) + 0.2, f"J{i}", 3.2, 90) for i, q in SLOTS.items()]
    return b


# --- disk adapter: from a photo square to it, 4.71 pixels a millimetre ------------------------------------

ESDI = (292.0, 88.5)
FOOT = 8.6  # height of its contacts
EDGE = (161.4, 176.4, 178.2, 233.6)  # contacts below: from, key, key, to
TOPS = ((49.0, 76.0), (93.4, 121.0), (138.0, 182.2))  # three gold edges above, for the disk's ribbons


def e(x, y):
    return (x - 105) / 4.71, (485 - y) / 4.71


def esdi():
    b = Board("esdi", *ESDI)
    n = 0

    def ic(x, y, w, d, pins, top="", kind="chip", turn=0, high=2.2, pitch=1.27, lead=1.2):
        nonlocal n
        n += 1
        b.chip(f"U{n}", *e(x, y), w / 4.71, d / 4.71, pins, top, lead, high, kind, turn, pitch)

    for x, y, top in ((490, 185, ""), (475, 252, "TI 745DF"), (735, 185, "TI 736AF"), (735, 250, ""), (735, 318, "TI 736AF"), (476, 313, ""), (476, 386, ""), (563, 390, ""), (647, 390, ""),
                      (287, 182, ""), (990, 387, ""), (1065, 390, ""), (1205, 165, ""), (1205, 232, "")):  # fmt: skip
        ic(x, y, 56, 36, (0, 10), top)
    for x, y in ((182, 247), (182, 305), (184, 365), (660, 165), (660, 220), (660, 272), (660, 328),
                 (814, 184), (878, 184), (942, 185), (1133, 383), (1199, 380), (1200, 290), (1200, 335)):  # fmt: skip
        ic(x, y, 36, 22, (0, 7), high=1.6, lead=0.9)
    for x, y in ((380, 185), (745, 387), (856, 390)):
        ic(x, y, 84, 40, (0, 14), "MALAYSIA/HM6264LFP" if x < 400 else "JAPAN/HM6264LFP")
    ic(575, 197, 74, 84, (17, 17), "adaptec", high=4.0, lead=0.8)
    ic(574, 303, 74, 84, (17, 17), "adaptec", high=4.0, lead=0.8)
    ic(286, 362, 78, 84, (17, 17), high=4.0, lead=0.8)
    ic(866, 288, 112, 116, (30, 30), "72X8305/IBM 14", high=3.6, pitch=0.7, lead=1.3)
    ic(1083, 263, 134, 138, (42, 42), "IBM 14", high=3.8, pitch=0.65, lead=1.4)
    for x, y in ((220, 115), (184, 186)):
        ic(x, y, 88, 32, (0, 8), "MC3486P", high=3.8, pitch=2.54, lead=0.7)
    for x, y in ((1346, 350), (1346, 398)):
        ic(x, y, 132, 32, (0, 10), "© 1987 IBM", high=3.8, pitch=2.54, lead=0.7)
    for x, y, top in ((386, 330, "15F6807"), (1310, 212, "90X8970"), (1408, 208, "90X8969")):
        ic(x, y, 70, 176, (14, 0), top + "/© IBM CORP/1987", "label", 90 if x < 400 else -90, 7.4, 2.54, 0.7)
    b.chip("Y1", *e(293, 280), 11.0, 13.0, (0, 0), "10.000", 0.0, 4.4, "osc", 0)
    for x, y in ((216, 240), (927, 388)):
        b.bit("elco", *e(x, y), 0, c="tant")
    b.holes = [(*e(1400, 100), 1.8), (*e(1370, 460), 1.8), (*e(1440, 97), 2.2), (*e(1428, 459), 2.2)]
    b.text = [(*e(1090, 86), "ESDI HARD DISK", 2.3, 0), (*e(1066, 105), "ATTACHMENT", 2.3, 0), (*e(362, 126), "J3", 1.6, 0),
              (*e(610, 130), "J2", 1.6, 0), (*e(783, 133), "J1", 1.6, 0), (*e(1187, 434), "P2", 1.6, 0)]  # fmt: skip
    return b


# --- memory card: 12 metal-capped chips -----------------------------------------------------------------

MEM = (98.0, 108.0)


def mem():
    b = Board("mem", *MEM)
    for i in range(12):
        a, h = (13.6, 31.0, 66.0, 84.0)[i // 3], 88.0 - 20.6 * (i % 3)
        b.chip(f"U{i + 1}", a, h, 12.6, 12.6, (0, 0), "IBM", 0.0, 6.4, "metal", 90)
        b.bit("elco", a, h - 10.4, 0, c="tantlow")
    b.text = [(4.5, 84, "1MB", 2.6, 90)]
    b.holes = [(7, 101, 1.8), (91, 101, 1.8)]
    return b
