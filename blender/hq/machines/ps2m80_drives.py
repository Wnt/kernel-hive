"""Drives and flat cables inside the IBM PS/2 Model 80: two diskette drives, the 70 MB disk in its support, their leads.
Machine frame of ps2m80_layout.py; sources and estimates: ps2m80.sources.md, "Inside"."""

import math

import geo

from machines import ps2m80_layout as lay
from machines.ps2m80_inside import Kit
from machines.ps2m80_layout import block

KNOBS = [(y, z) for y in (398, 105) for z in (350, 222)]
CLAMPS = ((379, 431), (69, 121))


def diskette(arts, i):
    """A 1.44 MB drive without its front: metal box, loading slot, golden bar above, silver lip below, clear lamp rod."""
    top = lay.DRIVES[i][0]
    k = Kit(arts)
    z0, z1 = top - 44.4, top - 11.6
    for x in ((31.4, 32.8), (131.4, 132.8)):
        k.span(x, (20, 164), (z0, z1), "steelgrey")
    k.span((32.8, 131.4), (24, 164), (z1 - 1.2, z1), "steelgrey")
    k.span((32.8, 131.4), (30, 164), (z0, z0 + 3), "pcbmain")
    k.span((32.8, 131.4), (60, 164), (z0 + 3, z1 - 1.2), "fdblack")
    k.span((40, 128), (19, 22), (z1 - 7.6, z1 - 0.6), "goldsteel")
    k.span((33, 131.2), (18.8, 24), (z0 + 1, z0 + 12), "alu", 0.4)
    # carrier of the diskette and the floor under it, as the closed machine shows them through the slot
    k.span((36, 105), (27, 60), (top - 20.2, top - 19.4), "zincdark")
    k.span((33, 131.2), (24.2, 60), (top - 29.4, top - 28.4), "fdblack")
    k.span((76, 81), (18.6, 19), (z0 + 3, z0 + 9.4), "hole")
    k.span((105, 126), (20, 40), (z0 + 2, z0 + 16), "fdblack")
    k.span((36.4, 38.8), (8.4, 26), (top - 17.0, top - 15.4), "tin")
    k.span((66, 106), (164, 169.5), (z0 + 2, z0 + 11), "wblack")
    return k


def disk(m, arts):
    """The 5.25-inch disk lying on its side: black lid with a round end, chassis, board and sockets towards the front."""
    c, r = (328, 285), 69.0
    arc = [(c[0] - r * math.sin(math.pi * i / 22), c[1] + r * math.cos(math.pi * i / 22)) for i in range(23)]
    lid = geo.prism("disklid", [*arc, (438, 216), (454, 240), (454, 330), (438, 354)], "x", 52, 100, m["disklid"], 4, 3)
    k = Kit(arts)
    k.span((100, 118), (246, 450), (215, 355), "goldlow", 1.0)
    k.span((118, 132), (250, 446), (217, 353), "diskmid")
    k.span((132, 133.6), (246, 440), (219, 351), "pcbmain")
    k.span((98, 100.4), (246, 262), (215, 355), "goldsteel")
    for z in (220, 350):
        k.head(98, 252, z, 2.6)
        k.head(98, 446, z, 2.6)
    k.span((103, 107), (238, 247), (214, 257), "pcbmain")
    k.span((103, 107), (238, 247), (274, 300), "pcbmain")
    k.span((101, 112), (240, 247), (312, 336), "nylon")
    return [lid, k.make("bits_disk", m["inside"])]


def structure(m, arts):
    """Steel support for two disks: back plate with a rail along each edge and the four posts of the clamps."""
    g = m["goldsteel"]
    back = block("support", (140.6, 142), (58, 456), (203, 367), g)
    cells = [geo.prism("s", geo.rrect(76, 96, 12, 4, y, 285), "x", 120, 160, None) for y in (112, 208, 304, 400)]
    geo.cut(back, cells, g)
    out = [back]
    for z in ((203, 204.4), (365.6, 367)):
        out.append(block("support", (96, 142), (58, 456), z, g))
        out += [block("support", (46, 96.2), y, z, g) for y in CLAMPS]
    k = Kit(arts)
    for y in (64, 246, 450):
        for z in (212, 358):
            k.head(140.5, y, z, 3.2)
    return [*out, k.make("bits_support", m["inside"])]


def knob(k, y, z, x=36.0):
    """Round blue knob that looks to the left: six hollows in its rim, a raised ring and a slotted screw."""
    k.turned(x, y, z)
    n, rings = 40, []
    for f, h in ((0.9, 0.0), (1.0, 1.4), (1.0, 10.0), (0.93, 13.0), (0.56, 14.4), (0.48, 12.4)):
        ring = []
        for i in range(n):
            t = math.tau * i / n
            dent = abs(math.cos(3 * t)) ** 2.0 if f > 0.8 else 0.0
            r = f * 22.4 - 1.5 * dent
            ring.append((r * math.cos(t), r * math.sin(t), h - (4.2 * dent if h == 13.0 else 0.0)))
        rings.append(k._add(ring))
    for a, b, col in zip(
        rings, rings[1:], ("blueknobdark", "blueknob", "blueknob", "blueknob", "blueknobdark"), strict=False
    ):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)
    k.poly([rings[-1] + i for i in range(n)], "blueknob")
    k.screw(3.6, 12.4, 2.0)


def clamps(m, arts):
    """The two bridges across the disks with their knobs."""
    g, out = m["goldsteel"], []
    k = Kit(arts)
    for y0, y1 in CLAMPS:
        pts = [
            (203.2, 46),
            (203.2, 38),
            (252, 38),
            (255, 35.6),
            (311, 35.6),
            (314, 38),
            (366.8, 38),
            (366.8, 46),
            (365.4, 46),
            (365.4, 39.4),
            (313.4, 39.4),
            (310.4, 37),
            (255.6, 37),
            (252.6, 39.4),
            (204.6, 39.4),
            (204.6, 46),
        ]
        out.append(geo.prism("clamp", [(x, z) for z, x in pts], "y", y0, y1, g))
        c = (y0 + y1) / 2
        k.turned(35.5, c, 283).tube([(7.4, 0), (7.4, 0.5), (4.4, 0.6)], "zinc", "z", 18)
        k.box(7.0, 2.4, 0.2, "hole", z=0.6)
        for z in (267, 299):
            k.head(35.5, c, z, 2.6)
    for y, z in KNOBS:
        knob(k, y, z, 37.9)
    return [*out, k.make("bits_clamps", m["inside"])]


def disk_ribbons(arts):
    """Control and data ribbon from the adapter's edges, folded once, to the disk."""
    k = Kit(arts)
    for y, w, x, zc, plug in ((338, 43, 32, 235.5, (314, 362)), (285, 25, 27, 287, (268.6, 301.4))):
        k.at()
        lo = zc - w / 2
        k.ribbon([(50, y, 186), (x + 6, y, 189), (x, y, 201), (x, y, lo), (x, y, lo + w)], w, (0, 1, 0), 4)
        k.at()
        k.ribbon(
            [(x - 0.9, y + w / 2, zc), (x - 0.9, 258, zc), (x + 6, 238, zc), (70, 233, zc), (98, 234.4, zc)],
            w,
            (0, 0, 1),
            5,
        )
        k.span((49, 66), plug, (180.4, 191.4), "wwhite")
        k.span((50.2, 65), (plug[0] + 3, plug[1] - 3), (191.4, 191.8), "tin")
        k.span((97, 109), (233, 245), (zc - w / 2 - 2, zc + w / 2 + 2), "wblack")
    return k


def diskette_ribbon(arts):
    """One ribbon for both diskette drives and the system board."""
    k = Kit(arts)
    k.at()
    k.ribbon([(134, 191, 405), (120, 188, 405), (107, 184, 405), (64, 184, 405)], 43, (0, 0, 1), 4)
    k.at()
    k.ribbon([(85.5, 183, 383.6), (85.5, 183, 430), (85.5, 182, 466)], 43, (1, 0, 0), 4)
    for i in (0, 1):
        z = lay.DRIVES[i][0] - 38
        k.span((63, 109), (170, 181.6), (z - 4.6, z + 4.6), "wblack")
    k.span((131, 143.4), (186.8, 195.2), (379, 431), "ribblue")
    return k


def power_lead(arts):
    """Twisted leads from plug P1 of the supply down to the disk."""
    k = Kit(arts)
    way = [
        (51, 349, 420),
        (50, 346, 408),
        (44, 326, 416),
        (40, 290, 426),
        (38, 256, 416),
        (36, 232, 390),
        (34, 224, 350),
        (44, 224, 330),
        (70, 228, 324),
        (100, 233, 324),
    ]
    k.twist(way, ("wyellow", "wblack", "wyellow", "wblack"), 1.05, 11, 8)
    k.span((40, 62), (337, 361), (418, 434), "nylon", 0.4)
    k.span((99, 113), (231, 242), (313, 335), "nylon")
    return k
