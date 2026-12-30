"""The copier engine of the Xerox 7000 inside the Dover: drum, developer, brush, fuser, the three paper transports, compressor.

Places across the front are from the photos in the 7000 service manual (binder pages 387 and 395), forms from its figures and parts list;
depths and small sizes are an ESTIMATE. The paper goes from right to left: feeder, A transport, under the drum, fuser, C transport, tray.
"""

import math

from machines.xeroxdover import layout as lay
from machines.ibm5160.boards import Kit
from machines.xerox8044.case import bar, plate
from machines.xeroxdover.deck import turned

Y = lay.Y
PF, PR = Y(lay.PLATE_D[0]), Y(lay.PLATE_D[1])


def roll(k, x, z, r, y0, y1, col, n=16, shaft=0.0, out=8.0):
    k.at(x, 0, z).tube([(r - 0.8, y0), (r, y0 + 0.8), (r, y1 - 0.8), (r - 0.8, y1)], col, "y", n)
    if shaft:
        k.tube([(shaft, y0 - out), (shaft, y1 + out)], "alu", "y", 8)


def band(k, pts, y0, y1, col, back=None):
    """Thin sheet or belt along a path (x, z), seen from both sides."""
    k.at()
    n = k._add([(x, y, z) for x, z in pts for y in (y0, y1)])
    for i in range(len(pts) - 1):
        q = [n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2]
        k.poly(q, col)
        k.poly(q[::-1], back or col)


def base(m, arts):
    """Base casting between engine and lower bay, rear plate of the engine, posts, main motor behind."""
    k = Kit(arts)
    x0, x1 = lay.BX[0] + 14, lay.BX[1] - 8
    plate(k, (x0, x1), (Y(48), Y(736)), (394, 408), "cast")
    plate(k, (x0, x1), (Y(48), Y(60)), (408, 422), "cast")
    plate(k, (x0, x1), (PR, PR + 8), (408, 822), "innerlow")
    for a, b in ((x0, x0 + 12), (x1 - 26, x1)):
        plate(k, (a, b), (Y(560 + 40), Y(736)), (408, 860), "cast")
    for x, w in ((-420, 26), (-64, 20), (352, 24)):  # posts of the front frame, below the parts
        plate(k, (x, x + w), (PF - 8, PF), (408, 430 if x != -420 else 540), "cast")
    plate(k, (x0, x1), (Y(728), Y(730)), (408, 1026), "steeldark")  # rear bulkhead before the blowers
    # wire harness and switches along the rear plate
    for i in range(7):
        k.at().lead(
            [
                (-630, PR - 6 - 2 * i, 440 + 7 * i),
                (-300, PR - 8 - 2 * i, 428 + 5 * i),
                (100, PR - 6, 430 + 6 * i),
                (560, PR - 8, 436 + 7 * i),
            ],
            2.2,
            ("wred", "wblack", "wwhite", "wblue", "wyellow", "wgreen", "worange")[i],
            4,
            3,
        )
    # main drive motor and its chain behind the plate, page 389
    k.at(40, 0, 560).tube([(66, PR + 30), (70, PR + 36), (70, PR + 180), (60, PR + 190)], "motor", "y", 20)
    for x, z, r in ((204, 721, 74), (40, 560, 30), (-165, 600, 44)):
        k.at(x, 0, z).tube([(r, PR + 12), (r, PR + 18)], "steel", "y", 24)
    return [k.make("bits_base", m["sheet"])]


def drum(m, arts):
    """Selenium drum with its spoked hub, clamp knob and shaft. Page 437: it holds three images at once."""
    x, z, r = lay.DRUM
    y0, y1 = Y(lay.DRUM_D[0]), Y(lay.DRUM_D[1])
    k = Kit(arts)
    k.at(x, 0, z).tube(
        [(r - 12, y0), (r - 1, y0), (r, y0 + 1), (r, y1 - 1), (r - 1, y1), (r - 12, y1)], "drum", "y", 48
    )
    # front end: rim, three spokes, dark between them
    k.at(x, 0, z).tube([(r - 1.5, y0 - 5), (r - 1.5, y0)], "drumend", "y", 48)
    dark = y0 - 5.2
    n = k.at()._add(
        [
            (x + (r - 22) * math.sin(2 * math.pi * i / 36), dark, z + (r - 22) * math.cos(2 * math.pi * i / 36))
            for i in range(36)
        ]
    )
    k.poly([n + i for i in range(36)], "dark")
    for i in range(3):
        k.at(x, dark, z, 0, 90 + 120 * i).box(20, 3, r - 14, "drumend", y=-1.5, floor=True)
    k.at(x, 0, z).tube([(26, dark - 14), (30, dark - 10), (30, dark)], "drumend", "y", 20)
    k.tube([(15, dark - 40), (17, dark - 36), (17, dark - 14)], "knob", "y", 14)
    k.tube([(9, y1), (9, y1 + 40)], "alu", "y", 12)
    return [k.make("bits_drum", m["sheet"])]


def arc(x, z, r, a0, a1, n=10):
    return [
        (x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
        for i in range(n + 1)
    ]


def corotrons(m, arts):
    """Charge, pre-transfer and pre-clean corotrons: long shields with a fine wire, set round the drum."""
    x, z, r = lay.DRUM
    k = Kit(arts)
    y0, y1 = Y(lay.DRUM_D[0]) - 8, Y(lay.DRUM_D[1]) + 6
    for a in (140, -38, -142):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.at(x + (r + 9) * c, (y0 + y1) / 2, z + (r + 9) * s, 0, 90 - a)
        for side in (-13, 13):
            k.box(1.4, y1 - y0, 18, "alu", x=side, floor=True)
        k.box(26, y1 - y0, 1.4, "alu", z=17, floor=True)
        k.box(24, 16, 16, "nylon", y=-(y1 - y0) / 2, z=1, floor=True)
        k.wire([(0, -(y1 - y0) / 2, 7), (0, (y1 - y0) / 2, 7)], 0.4, "brass")
    return [k.make("bits_corotrons", m["sheet"])]


def developer(m, arts):
    """Developer housing at the right of the drum, after figure 2-81: bucket conveyor inside, toner dispenser at its top right."""
    x, z, r = lay.DRUM
    k = Kit(arts)
    ya, yb = Y(88), Y(492)
    inner = arc(x, z, r + 14, 52, -22, 10)
    prof = [*inner, (440, 640), (500, 640), (520, 700), (520, 940), (500, 958), (300, 958), (270, 930), (262, 846)]
    k.at()
    n = len(prof)
    a = k._add([(px, ya, pz) for px, pz in prof])
    b = k._add([(px, yb, pz) for px, pz in prof])
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, b + i, b + j, a + j][::-1], "castdark" if i < 10 else "cast")
    # end plates as a fan of quads, for a curved outline
    for s, f in ((a, False), (b, True)):
        for i in range(10):
            q = [s + i, s + i + 1]
            e = k._add(
                [(520, ya if s == a else yb, 940 - 300 * (i + 1) / 10), (520, ya if s == a else yb, 940 - 300 * i / 10)]
            )
            q += [e, e + 1]
            k.poly(q if f else q[::-1], "cast")
        t = [s, s + n - 1, s + n - 2, s + n - 3, s + n - 4, s + n - 5]
        k.poly(t if not f else t[::-1], "cast")
        t = [s + 10, s + 11, s + 12, s + 13]
        k.poly(t if f else t[::-1], "cast")
    turned(k, 0)
    # front plate details: ribs, bearing of the conveyor, latch
    for px, pz, pr in ((330, 900, 26), (460, 690, 30)):
        k.at(px, 0, pz).tube([(pr, ya - 9), (pr, ya)], "steel", "y", 20)
        k.tube([(8, ya - 16), (8, ya - 9)], "alu", "y", 10)
    k.at(395, ya - 5, 795, 0, 33).box(12, 5, 220, "castdark", z=-110)
    plate(k, (410, 500), (ya - 6, ya), (850, 930), "inner")
    # toner dispenser beside it, with its motor
    plate(k, (528, 584), (Y(100), Y(480)), (800, 990), "steel")
    k.at(556, 0, 760).tube([(22, Y(110)), (24, Y(114)), (24, Y(190)), (20, Y(196))], "motor", "y", 16)
    plate(k, (534, 578), (Y(96), Y(100)), (830, 930), "nylon")
    return [k.make("bits_developer", m["sheet"])]


def brush(m, arts):
    """Drum cleaning: rotary fur brush in its housing at the left of the drum, with the hose of the vacuum."""
    x, z, r = lay.BRUSH
    k = Kit(arts)
    ya, yb = Y(90), Y(490)
    shell = arc(x, z, r + 8, 55, 300, 12)
    band(k, shell, ya, yb, "steel", "steeldark")
    n = k.at()._add([(px, ya - 0.4, pz) for px, pz in shell])
    k.poly([n + i for i in reversed(range(13))], "innerlow")
    k.poly([n + i for i in range(13)], "innerlow")
    roll(k, x, z, r - 6, ya + 6, yb - 6, "belt", 20, 7)
    for i in range(3):
        k.at(x - 20 + 26 * i, ya - 4, z - 18 + 14 * i).tube([(5, -3), (5, 3)], "alu", "y", 8)
    k.at().lead(
        [(x - 50, yb - 60, z + 26), (x - 90, yb - 40, z + 44), (x - 140, yb - 12, z + 46), (x - 160, PR - 4, z + 46)],
        17,
        "hose",
        10,
        4,
    )
    return [k.make("bits_brush", m["sheet"])]


def fuser(m, arts):
    """Heated upper roller with the lubricator on top, oil pan, housing; the pressure roller below rides on the drawer."""
    x0, x1, z0, z1 = lay.FUSER
    k = Kit(arts)
    ya, yb = Y(84), Y(500)
    xm = (x0 + x1) / 2
    nip = 574.0
    for y in (ya, yb - 8):
        plate(k, (x0, x1), (y, y + 8), (nip + 4, z1), "castdark")
    plate(k, (x0, x1), (ya + 8, yb - 8), (z1 - 6, z1), "steel")
    plate(k, (x0, x0 + 3), (ya + 8, yb - 8), (nip + 16, z1 - 6), "steel")
    roll(k, xm, nip + 38, 36, ya + 14, yb - 14, "teflon", 28, 12, 26)
    plate(k, (xm - 30, xm + 34), (ya + 20, yb - 20), (z1, z1 + 24), "fuserred")
    plate(k, (xm - 22, xm + 26), (ya + 30, yb - 30), (z1 + 24, z1 + 30), "steel")
    k.at(xm, 0, nip + 38).tube([(24, ya - 18), (24, ya - 10)], "steel", "y", 18)
    plate(k, (x0 + 10, x0 + 44), (ya - 5, ya), (z1 - 34, z1 - 8), "nylon")
    for i, c in enumerate(("wred", "wblack", "wwhite")):
        k.at().lead(
            [
                (x0 + 18 + 9 * i, ya - 5, z1 - 20),
                (x0 + 12 + 9 * i, ya - 20, z1 - 60),
                (x0 + 9 + 7 * i, ya - 14, 520),
                (x0 + 6 + 8 * i, ya - 6, 426),
            ],
            2.4,
            c,
            5,
            4,
        )
    return [k.make("bits_fuser", m["sheet"])]


def drawer(m, arts):
    """Register stop drawer: B transport, transfer corotron and, at its left end, the fuser's pressure roller."""
    x0, x1, z0, z1 = lay.DRAWER
    k = Kit(arts)
    ya, yb = Y(76), Y(498)
    plate(k, (x0, x1), (ya, ya + 5), (z0, z1), "inner")
    plate(k, (x0, x1), (yb - 5, yb), (z0, z1 - 10), "innerlow")
    plate(k, (x0, x1), (ya + 5, yb - 5), (z0, z0 + 4), "innerlow")
    plate(k, (x0, x0 + 4), (ya + 5, yb - 5), (z0 + 4, z1 - 24), "innerlow")
    plate(k, (x1 - 4, x1), (ya + 5, yb - 5), (z0 + 4, z1 - 14), "innerlow")
    xd = lay.DRUM[0]
    for i in range(6):  # belts of the B transport
        y = ya + 46 + 62 * i
        plate(k, (x0 + 14, xd - 34), (y, y + 22), (z1 + 3, z1 + 5), "belt")
        plate(k, (xd + 40, x1 - 12), (y, y + 22), (z1 - 2, z1 + 0.5), "belt")
    for x in (x0 + 18, x0 + 110, xd - 40, xd + 46, x1 - 16):
        roll(k, x, z1 - 6, 8, ya + 12, yb - 12, "steel", 10, 4)
    plate(k, (xd - 14, xd + 14), (ya + 10, yb - 10), (z1 - 14, z1 + 4), "alu")
    plate(k, (xd - 10, xd + 10), (ya + 12, yb - 12), (z1 + 4, z1 + 4.3), "dark")
    # front: handle, latch, label plate
    plate(k, (x0 + 110, x0 + 230), (ya - 24, ya - 16), (z0 + 70, z0 + 82), "knob")
    for x in (x0 + 116, x0 + 218):
        plate(k, (x, x + 8), (ya - 16, ya), (z0 + 72, z0 + 80), "knob")
    k.at(x1 - 50, 0, z1 - 50).tube([(16, ya - 18), (18, ya - 14), (18, ya)], "knob", "y", 18)
    for x in (x0 + 20, x1 - 20):
        k.at(x, 0, z0 + 22).tube([(6, ya - 3), (6, ya)], "alu", "y", 8)
    # pressure roller on its lever at the left
    xm = (lay.FUSER[0] + lay.FUSER[1]) / 2
    roll(k, xm, 536, 34, Y(96), Y(486), "rubber", 26, 10, 14)
    for y in (Y(80), Y(490)):
        plate(k, (xm - 14, x0 + 4), (y, y + 6), (500, 524), "steel")
        plate(k, (xm - 14, xm + 14), (y, y + 6), (524, 552), "steel")
    return [k.make("bits_drawer", m["sheet"])]


def a_transport(m, arts):
    """A transport: takes the sheet from the feeder to the register stop."""
    k = Kit(arts)
    ya, yb = Y(110), Y(480)
    path = [(350, 590), (420, 584), (500, 566), (586, 552)]
    for i in range(5):
        y = ya + 30 + 66 * i
        band(k, path, y, y + 24, "belt")
    for dz, x, z in ((0, 354, 580), (0, 470, 562), (0, 582, 542)):
        roll(k, x, z - dz, 9, ya, yb, "steel", 10, 4)
    for y in (ya - 6, yb):
        bar(k, [(346, 556), (590, 520), (590, 560), (420, 594), (346, 600)], y, y + 4, "inner")
    band(k, [(352, 612), (430, 606), (520, 592), (590, 576)], ya + 10, yb - 10, "steel", "steeldark")
    # under it the developer/feeder motor
    k.at(480, 0, 462).tube([(34, Y(70)), (38, Y(76)), (38, Y(176)), (30, Y(184))], "motor", "y", 18)
    k.tube([(8, Y(62)), (8, Y(70))], "alu", "y", 8)
    return [k.make("bits_a_transport", m["sheet"])]


def c_transport(m, arts):
    """C transport: belts carry the warm sheet from the fuser up the left side and out over the receiving tray."""
    k = Kit(arts)
    ya, yb = Y(146), Y(556)
    path = [(-246, 574), (-330, 580), (-420, 604), (-500, 660), (-556, 740), (-596, 820), (-640, 888)]
    low = [(x - 6, z - 22) for x, z in path]
    for i in range(6):
        y = ya + 22 + 66 * i
        band(k, path, y, y + 26, "belt")
    band(k, low, ya + 8, yb - 8, "steel", "steeldark")
    for x, z in ((-256, 562), (-424, 590), (-560, 724), (-636, 872)):
        roll(k, x, z, 11, ya, yb, "steel", 12, 5)
    up = [(-270, 600), (-340, 606), (-412, 628), (-482, 676), (-534, 752), (-572, 830), (-610, 896)]
    band(k, up, ya + 8, yb - 8, "alu", "steel")
    for y in (ya - 5, yb):
        pts = [(x - 12, z - 40) for x, z in path[1:]] + [(-606, 912), *up[::-1][1:-1]]
        n = len(pts) // 2
        for i in range(n - 1):  # side plate as quads along the bend
            q = [pts[i], pts[i + 1], pts[len(pts) - 2 - i], pts[len(pts) - 1 - i]]
            bar(k, q[::-1], y, y + 4, "inner")
    # antistatic bar over the tray
    plate(k, (-656, -640), (ya, yb), (918, 934), "alu")
    return [k.make("bits_c_transport", m["sheet"])]


def supplies(m, arts):
    """Corotron and developer supplies at the lower left, and the laser's own supply beside them."""
    k = Kit(arts)
    ya = Y(80)
    plate(k, (-632, -520), (ya, ya + 200), (412, 520), "innerlow")
    plate(k, (-630, -522), (ya - 1.4, ya), (416, 516), "inner")
    k.at(-600, ya - 1.6, 480).tube([(9, -10), (10, -8), (10, 0)], "knob", "y", 14)
    for i in range(4):
        k.at(-566 + 11 * i, ya - 1.4, 440).tube([(3, -4), (3, 0)], ("wred", "wblack", "wblue", "wyellow")[i], "y", 8)
    plate(k, (-500, -430), (ya + 14, ya + 220), (412, 470), "steeldark")
    for i in range(6):
        plate(k, (-496, -434), (ya + 40 + 28 * i, ya + 54 + 28 * i), (470, 470.6), "dark")
    return [k.make("bits_supplies", m["sheet"])]
