"""Cards of the Power Macintosh 9500: the 604 processor card with its heat sink, and Apple's video card.
Computer's own frame; pictures and tables in cardart.py. Sizes and grades: sources.md, "Inside"."""

from machines.pm9500 import cardart as art
from machines.pm9500 import layout as lay
from machines.ibm5160.boards import Kit
from machines.pm9500.open_board import chip, sheet

EDGE = lay.X - 10.5  # x of a card's edge; its contacts reach 8 mm further into the socket
CPU = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # own x to the front, own y to the logic board, parts up
PCI = ((0, 1, 0), (1, 0, 0), (0, 0, -1))  # own x to the rear, own y to the logic board, parts down
CPU_Y, CPU_Z = 363.7, lay.ZT - lay.CPU[2] + 0.8
VIDEO_Y, VIDEO_Z = 196.0, lay.ZT - lay.PCIS[1] - 0.8


def tab(ln, high, a, b, tip, key):
    """Outline: a board `high` deep with its contacts between a and b, a notch at the key."""
    return [
        (0, -high),
        (ln, -high),
        (ln, 0),
        (b, 0),
        (b, tip - 0.8),
        (b - 0.8, tip),
        (key + 0.9, tip),
        (key + 0.9, 0.6),
        (key - 0.9, 0.6),
        (key - 0.9, tip),
        (a + 0.8, tip),
        (a, tip - 0.8),
        (a, 0),
        (0, 0),
    ]


def processor(m, arts):
    """Bare aluminium sink of 28 upright fins on two plates over the processor and the chip beside it."""
    k = Kit(arts["in"], (EDGE, CPU_Y, CPU_Z), CPU)
    k.at()
    sheet(
        k,
        art.CL,
        art.CH + art.VTIP,
        tab(art.CL, art.CH, 84.0, art.CL - 0.8, art.VTIP, CPU_Y - (lay.YR - lay.CPUKEY)),
        "cpucard",
        "cpucard_b",
        "cardedge",
        -art.CH,
    )
    for s, a in ((62, 26), (128, 24)):  # the 604 and its companion under the plates
        k.at(s, -55).box(a, a, 4.6, "ceramic", z=0.2)
    t0, t1 = -95.0, -15.5  # depth of the sink
    fins = (
        [14.6 + 6.2 * i for i in range(17)] + [122.6 + 6.2 * i for i in range(6)] + [164.4 + 6.0 * i for i in range(4)]
    )
    for a, b in ((14, 116), (119, 184)):
        k.at((a + b) / 2, (t0 + t1) / 2).box(b - a, t1 - t0, 3.0, "alu", z=5.0, floor=True)
    for s in fins:
        k.at(s, (t0 + t1) / 2).box(1.3, t1 - t0, 12.6, "alu", z=7.9, taper=0.1)
    for a in (15.6, 114.4, 120.6, 182.6):  # feet of the plates
        k.at(a, t0 + 4).box(3, 7, 5.0, "alu")
        k.at(a, t1 - 4).box(3, 7, 5.0, "alu")
    for s in (117.6, 159.6):  # spring clips between the fins
        k.at(s, -55).box(2.6, 70, 1.2, "clip", z=8.4)
        for t in (-84, -26):
            k.at(s, t).box(3.2, 5, 4.6, "simmdark", z=8.0)
    for s, t in ((22, -6), (62, -7), (76, -7)):
        k.at(s, t).tube([(3.0, 0.4), (3.0, 4.6), (2.6, 5.0, "white")], "captop", "z", 12)
    for i in range(6):
        k.at(92 + 14 * i, -99.6 + 5).box(6, 3.4, 2.0, "tant" if i % 2 else "capblack", z=0.1)
    return [k.make("bits_cpucard", m["inside"])]


def video(m, arts):
    """ATI's card for Apple: four memory chips and four empty places, two long sockets, graphics chip, DAC, ROM in its socket."""
    k = Kit(arts["in"], (EDGE, VIDEO_Y, VIDEO_Z), PCI)
    k.at()
    sheet(
        k,
        art.VL,
        art.VH + art.VTIP,
        tab(art.VL, art.VH, art.VEDGE[0], art.VEDGE[1], art.VTIP, art.VEDGE[2]),
        "video",
        "video_b",
        "cardedge",
        -art.VH,
    )
    for name, s, t, a, b, h, ns, nt, *_ in art.VCHIPS:
        chip(k, s, -t, a, b, h, ns, nt, "ic:" + name)
    for s0, t, ln in art.VJ:
        k.at(s0 + ln / 2, -t).box(ln, 5, 5.4, "body", z=0.2)
        k.label("longsock", ln, 5, z=5.64)
    s, t, a, b = art.VROM  # ROM in a socket, a white label on it
    k.at(s, -t).box(a + 1.6, b, 3.4, "socket", z=0.2)
    k.box(a - 1.6, b, 3.8, "chip", z=3.7, taper=0.4)
    k.label("l_rom", 11.4, 25, 0, 2.6, 7.54)
    for i in range(14):
        for q in (-1, 1):
            k.box(0.6, 1.2, 2.0, "pin", q * (a / 2 - 0.4), (i - 6.5) * 2.54, 3.7)
    for s, t in art.VCANS:
        k.at(s, -t).box(6.4, 6.4, 0.9, "tantgrey", z=0.1)
        k.tube([(2.9, 1.0), (2.9, 5.4), (2.5, 6.0, "white")], "captop", "z", 12)
    k.at(97.3, -64.4, 0.2, -6).box(11, 4.4, 3.4, "crystal", taper=0.8)
    k.at(98.4, -70.6).box(7, 6.4, 2.2, "chip", z=0.1)
    k.at(110.4, -68).box(9, 5, 3, "bluechip", z=0.1)
    k.at(85.7, -80).box(19, 6.4, 3.8, "chip", z=0.6)
    for i in range(8):
        for q in (-1, 1):
            k.box(1.2, 1.0, 2.4, "pin", (i - 3.5) * 2.3, q * 3.7, 0)
    # connector body behind the bracket, and the two tongues of the bracket on the board
    t = EDGE - 6.1
    k.at(177.4, -t).box(13, 41, 11.6, "simmdark", z=0.2)
    for q in (-14, 14):
        k.box(9, 5, 0.6, "alu", 0.6, q, 11.8)
    for t in (4.0, 88.0):
        k.at(179.6, -t).box(12, 9, 0.8, "alu", z=0.1)
        k.tube([(2.0, 0.9), (2.0, 1.6)], "pin", "z", 12)
    return [k.make("bits_video", m["inside"])]
