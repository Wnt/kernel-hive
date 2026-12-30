"""Picture tube with its yoke, video board and the two Astec power supplies of the TRS-80 Model III; case frame.

Sources: adam-1103, -1107 (tube and video board), adam-1109, -1118 (supplies), service manual figures 1 (page 76) and 2.
ESTIMATE: the depth of the tube (215 mm), the size of the video board and of the supplies."""

import math

import bits
import geo
from machines.kaypro import board as kb
from machines.kaypro import case as kaypro_case
from machines.kaypro import drive as kd
from machines.kaypro import leads as kl
from machines.trs80m3 import boards as bd
from machines.trs80m3 import case as tc
from machines.trs80m3 import layout as lay
from machines.kaypro.units import paint

TX, TZ = tc.TUBE
NECK = 214.0


# --- picture tube, in the upright frame of the face; `tube` leans it ------------------


def tube(m, uv, rects):
    def oval(w, h, r, y, bow=8.0):
        return geo.xz(kaypro_case.barrel(w, h, r, bow, TX, TZ), y)

    def rim(w, h, r, e):
        return [
            geo.Vector((x, geo.tube_y(x - TX, z, TZ, *tc.GLASS) + e, z))
            for x, z in kaypro_case.barrel(w, h, r, 8.0, TX, TZ)
        ]

    glass = geo.loft(
        "skirt",
        [rim(264, 211, 17, 0.4), rim(269, 216, 19, 3.0), oval(272, 219, 22, 30), oval(272, 219, 22, 34)],
        None,
        False,
        False,
    )
    band = geo.loft(
        "band",
        [oval(w, h, 23, d) for w, h, d in ((272, 219, 31), (275.4, 222.4, 31.4), (275.4, 222.4, 51.6), (270, 217, 52))],
        None,
        False,
        False,
    )
    grey = geo.loft(
        "glasscone",
        [oval(270, 217, 23, 50), oval(260, 209, 28, 62), oval(236, 190, 36, 78), oval(216, 175, 42, 88, 7)],
        None,
        False,
        False,
    )
    dag = geo.loft(
        "cone",
        [
            oval(216.4, 175.4, 42, 88, 7),
            oval(184, 150, 48, 103, 6),
            oval(144, 120, 46, 119, 5),
            oval(104, 92, 40, 133, 3),
            oval(70, 66, 31, 145, 2),
            oval(46, 45, 22, 154, 1),
        ],
        None,
        False,
        True,
    )
    for o in (grey, dag, glass):
        geo.shade(o, math.radians(60))
    out = [paint(o, m, uv, c) for o, c in ((glass, "skirt"), (band, "band"), (grey, "skirt"), (dag, "aquadag"))]
    for sx in (-1, 1):  # ears of the band on the posts of the case top
        for sz in (-1, 1):
            x, z = TX + sx * 135.0, TZ + sz * 108.0
            pts = [
                (x - sx * 26, z - sz * 1),
                (x - sx * 3, z - sz * 24),
                (x + sx * 4.0, z - sz * 3),
                (x - sx * 3, z + sz * 4),
            ]
            out.append(paint(geo.prism("ear", pts, "y", 38, 40, None), m, uv, "band"))
            out.append(
                paint(geo.cylinder("nut", 5.0, 40, 45, "y", None, (x - sx * 6.0, z - sz * 5.0), 6), m, uv, "pin")
            )
    out += [yoke(m, uv, rects)]
    return [tc.onface(o) for o in out]


def yoke(m, uv, rects):
    k = bits.Kit(uv, rects)

    def at(dx=0.0, d=0.0, dz=0.0, **kw):
        return k.at(TX + dx, d, TZ + dz, **kw)

    at(d=136).tube([(40, 0), (41, 1), (41, 4), (30, 5)], "sheetwhite", "y", 28)  # white ring towards the cone
    at(d=140).tube([(37, 0), (36, 6), (30, 12), (28, 34), (27, 36)], "winding", "y", 26)
    for i in range(26):  # bare copper strands along the core
        a = 2 * math.pi * i / 26
        c, s = math.cos(a), math.sin(a)
        at()
        k.wire([(q * c, d, q * s) for q, d in ((37.6, 143), (31.6, 151), (29.4, 173))], 1.3, "copper", 4)
    at(d=174).tube([(33, 0), (33.6, 1), (33.6, 6), (18, 7)], "sheetwhite", "y", 28)
    at(d=181).tube([(16.6, 0), (16.6, 8)], "galv", "y", 18)  # clamp and centring rings
    at(18, 185, 0).box(8, 5, 5, "galv", z=-2.5, floor=True)
    at(d=150).tube([(14.4, 0), (14.4, NECK - 158)], "glass", "y", 20)
    at(d=NECK - 9).tube([(13.6, 0), (13.6, 6), (8, 7)], "chip", "y", 18)
    for i in range(7):
        a = 2 * math.pi * (i + 0.5) / 8
        at(7.0 * math.cos(a), NECK - 2.4, 7.0 * math.sin(a)).tube([(0.6, 0), (0.6, 6)], "pin", "y", 5)
    # small neck board and the bundle that goes from it and from the yoke down to the video board
    at(d=NECK - 1.5).tube([(19, 0), (19, 1.6)], "phenolic", "y", 24)
    at(-4, NECK + 1, 9).box(9, 7, 5, "white", taper=0.4, floor=True)
    for i, c in enumerate(("wred", "pink", "wwhite", "worange", "wblack")):
        a = i - 2.0
        kl.lead(
            k,
            [
                (TX - 6 + a * 3, NECK + 0.4, TZ - 10),
                (TX - 12 + a * 2, NECK + 4, TZ - 30),
                (TX - 40 + a * 1.8, 190, TZ - 52),
                (TX - 66 + a * 1.6, 170, TZ - 60),
            ],
            1.0,
            c,
            4,
        )
    for i, c in enumerate(("wwhite", "pink", "wblack", "wgreen")):
        a = i - 1.5
        kl.lead(
            k,
            [(TX - 24, 171 + a * 2, TZ - 20 + a * 3), (TX - 42 + a, 172, TZ - 34), (TX - 66 + a * 1.6, 157, TZ - 58)],
            1.0,
            c,
            4,
        )
    kl.tie(k, (TX - 62, 163, TZ - 59), 9, 8, ry=70)
    # anode cup on the upper side of the cone, and its lead
    at(-42, 104, 69, rz=132, ry=-53).tube([(4.0, -14), (4.4, -9), (9, -5), (14.5, -1.0), (15, 2)], "belt", "x", 22)
    kl.lead(
        k,
        [(TX - 46, 108, TZ + 74), (TX - 58, 118, TZ + 78), (TX - 72, 136, TZ + 62), (TX - 80, 152, TZ + 20)],
        2.2,
        "belt",
        8,
        4,
    )
    k.at()  # ground braid across the cone
    k.wire(
        [
            (TX + 118, 58, TZ - 84),
            (TX + 84, 96, TZ - 60),
            (TX + 50, 128, TZ - 40),
            (TX, 141, TZ - 44),
            (TX - 50, 128, TZ - 40),
            (TX - 84, 96, TZ - 60),
            (TX - 118, 58, TZ - 84),
        ],
        1.2,
        "pin",
        5,
    )
    return k.make("bits_yoke", m["bits"])


# --- video board ----------------------------------------------------------------------


def video(m, uv, rects):
    """Lies along the left side wall of the case top on four black clips; parts towards the tube."""
    w, h = lay.VIDEO
    f = bd.frame(lay.VIDEO_AT, (0, 1, 0), (0, 0, 1))
    out = bd.plate(m, uv, rects, f, w, h, "b_video")
    k = bd.Kit(uv, rects, f)

    def at(x, y, z=0.0, **kw):
        return k.at(*lay.video(x, y), z, **kw)

    # flyback: pot, core, stopper of the anode lead; places from the drawing
    at(296, 290).tube([(20, 0), (20, 6), (17, 8), (17, 30), (14, 32), (5, 32.4), (5, 37)], "chip", "z", 28)
    at(390, 290).box(12, 14, 34, "bead")
    at(330, 290, 34).box(44, 11, 7, "bead", floor=True)
    at(596, 170).box(40, 24, 2.4, "galv", z=9, floor=True)  # line transistor on its plate
    at(596, 170, 11.4).tube([(10.4, 0), (10.4, 1), (9.6, 1.4), (9.6, 7.6), (9, 8.2)], "galv", "z", 20)
    for s in (-1, 1):
        at(596 + s * 80, 170, 11.4).screw(2.8, 0, 2)
        at(596 + s * 80, 170).tube([(3, 0), (3, 9)], "sheetwhite", "z", 8)
    at(590, 580).tube(
        [
            (9, 0),
            (9, 2, "copper"),
            (6, 2, "copper"),
            (6, 14, "sheetwhite"),
            (9, 14, "sheetwhite"),
            (9, 16),
            (3, 16),
            (3, 13),
        ],
        "sheetwhite",
        "z",
        18,
    )  # width coil
    at(740, 420).box(14, 14, 16, "sheetwhite", taper=0.3)
    at(760, 210).box(12, 16, 14, "galv", taper=0.3)
    for x, y, d, hh, c in ((166, 170, 10, 20, "cap"), (150, 395, 10, 24, "cap"), (150, 560, 13, 30, "cap"), (150, 660, 13, 30, "cap"), (290, 885, 8, 16, "blue"), (480, 800, 9, 18, "blue"), (405, 770, 8, 15, "blue"),
                           (560, 955, 8, 16, "blue"), (430, 995, 6, 12, "cap"), (690, 560, 8, 15, "blue")):  # fmt: skip
        at(x, y).can(d, hh, c)
    for x, y, a in (
        (600, 260, 0),
        (520, 470, 90),
        (370, 530, 0),
        (560, 420, 0),
        (330, 880, 90),
        (590, 720, 0),
        (730, 790, 90),
        (420, 230, 90),
    ):
        at(x, y, rz=a).box(15, 5.4, 10, "wred", z=2.0, taper=1.5)
    for x, y, a in ((700, 480, 90), (560, 830, 0), (280, 620, 0)):
        at(x, y, rz=a).box(18, 7, 11, "greencap" if x == 700 else "sheetwhite", z=1.0, taper=0.6)
    for i, (x, y) in enumerate(((180, 135), (350, 160), (630, 330), (620, 390), (560, 505), (270, 575), (360, 620), (450, 650), (300, 720), (380, 700), (500, 710), (640, 770), (690, 730), (250, 800),
                                (540, 870), (640, 900), (320, 990), (380, 950), (480, 930), (240, 940), (720, 930), (700, 620), (440, 560), (640, 660))):  # fmt: skip
        kd.straight(at(x, y, rz=90 * (i % 3 == 0)), 7.0, 1.4, 12, f"res{i % 4}")
    for x, y in ((730, 340), (560, 380), (380, 760), (340, 800), (640, 850), (270, 720)):
        at(x, y).tube([(2.5, 2), (2.5, 7)], "transistor", "z", 10)
    for i, (x, y) in enumerate(((520, 180), (680, 270), (240, 560), (700, 880), (450, 860))):
        at(x, y, rz=i * 40)
        kb.disc(k, 12, 10)
    at(205, 890).tube([(3, -12), (3, 12)], "glass", "y", 10)  # fuse
    for s in (-1, 1):
        at(205, 890 + s * 58).box(5, 6, 7, "pin")
    for x, y in ((120, 830), (330, 640)):  # trimmers
        at(x, y).box(11, 9, 8, "wblue", taper=0.4)
        at(x, y, 8).tube([(3, 0), (3, 1.4)], "white", "z", 10)
    # black connector on the lower edge with the wires of the base
    k.at(105.0, 0.6).box(56.0, 15.0, 11.0, "black", z=-5.6, taper=0.4, floor=True)
    for i, c in enumerate(("wblack", "wwhite", "wred", "worange")):
        kl_wire(k, [(98 + i * 5, -6, 0), (99 + i * 4, -12, 3), (100 + i * 3, -18, 8), (101 + i * 2.6, -20, 16)], c)
    for u, v in ((6, 6), (w - 6, 6), (6, h - 6), (w - 6, h - 6)):  # clips to the wall of the case
        k.at(u, v, -4.4).box(17, 17, 2.8, "belt", floor=True)
        k.at(u, v).screw(3.2, 0, 1.8)
    return [*out, k.make("bits_video", m["bits"])]


def kl_wire(k, pts, col, r=1.0, seg=2):
    k.at()
    k.wire(kl.smooth(pts, seg), r, col, 5)


# --- power supplies -------------------------------------------------------------------


def supply(m, uv, rects, f, name):
    """Astec board of 1980 seen from its parts: plugs at the upper edge, mains side below. Both supplies are alike."""
    w, h = lay.PSU
    out = bd.plate(m, uv, rects, f, w, h, "b_psu")
    k = bd.Kit(uv, rects, f)
    for u, v in ((5, 5), (w - 6, 5), (w - 6, h - 5)):
        k.at(u, v).screw(3.0, 0, 1.8)
        k.at(u, v, -8.6).tube([(3.6, 0), (3.6, 7)], "white", "z", 8)
    for i, (u, v, r, hh, c) in enumerate(lay.PSU_CANS):
        r *= 0.92
        k.at(u, v).tube(
            [(r * 0.94, 0.4), (r, 1.2), (r * 0.94, 2.4), (r, 3.2), (r, hh - 1), (r * 0.86, hh, "captop")],
            "cap" if c == "cap" else c,
            "z",
            20,
            {38: "can0", 34: "can0"}.get(hh) if c == "cap" else "canred",
        )
    for i in range(3):  # finned aluminium plates of the output rectifiers, on edge across the board
        u = 14 + i * 13
        k.at(u, 107).box(1.8, 24, 26, "steel", z=3)
        for j in range(3):
            k.at(u - 3.0, 98 + j * 8.6).box(6.0, 5.0, 1.6, "steel", z=27.5 - j * 3, floor=True)
        k.at(u + 2.4, 107).box(3.4, 11, 14, "transistor", z=2)
    # transformer: black ends, amber windings, red core of foil, label
    k.at(32, 72).box(44, 40, 28, "epoxy", z=2, taper=0.8)
    k.at(32, 72).box(45.4, 23, 25, "amber", z=4, taper=1.0)
    k.at(32, 72).box(27, 25, 33, "winding", z=3, taper=2.4)
    k.at(32, 72, 36.1).label("l_danger", 21.6, 18)
    k.at(63, 74).box(15, 31, 24, "chip", taper=1.4)  # mains choke with its red window
    k.at(63, 74, 24.05).box(6.0, 19, 0.3, "glow")
    k.at(88, 80).box(22, 9, 20, "bead", taper=0.3)  # line filter
    k.at(88, 72).box(15, 14, 12, "copper", taper=0.8)
    k.at(88, 64).box(20, 5.4, 13, "disc", taper=1.2)
    k.at(88, 55).box(20, 7.6, 14, "capyellow", z=0.6, taper=0.5)
    k.at(88, 48.6).box(16, 5.6, 12, "chip", taper=0.3)
    k.at(90, 42.5).box(13, 4.6, 8, "wred", z=1, taper=1)
    k.at(87.5, 95).box(4.6, 21, 11, "kraft", taper=0.3)
    k.at(94, 95, 7).tube([(3.0, -10), (3.0, 10)], "glass", "y", 12)  # fuse
    for s in (-1, 1):
        k.at(94, 95 + s * 10.4).box(6.4, 6.0, 9.0, "pin", taper=0.3)
    for u, v, a in lay.PSU_DISCS:
        k.at(u, v, rz=a)
        kb.disc(k, 13 if u > 50 else 9, 6)
    for i, (u, v, up) in enumerate(lay.PSU_RES):
        kd.straight(k.at(u, v, rz=90 * up), 6.4, 1.2, 11, f"res{i % 4}")
    for u, v, a in ((72, 119, 0), (77, 118, 90), (62, 100, 90)):
        k.at(u, v, rz=a).box(9, 3.6, 7, "wred", z=1, taper=1)
    for u, v in ((74, 107), (72, 98), (40, 34)):
        k.at(u, v).tube([(3, 1), (3, 7)], "greencap", "z", 10)
    # switching transistor in a TO-3 can on its bracket at the lower edge
    k.at(24, 14).box(40, 2, 24, "steel", z=0)
    k.at(24, 20).box(40, 12, 2, "steel", z=22, floor=True)
    k.at(25, 13, 12, rx=90).tube([(10.4, 0), (10.4, 1), (9.6, 1.4), (9.6, 7.4), (9, 8)], "galv", "z", 20)
    k.at(20, 34).tube([(5.6, 0), (5.6, 8)], "chip", "z", 14)
    # output headers; the red-brown plugs of the main supply stay on it, those of the other belong to its leads
    for u in (66, 77, 88):
        k.at(u, 146).box(9.8, 5.0, 4.6, "white")
    k.at(87, 116).box(15, 7, 7, "white", taper=0.2)
    k.at(87, 117, 7).box(14, 8, 7.4, "white", taper=0.4)
    for i in range(2):
        kl_wire(
            k,
            [(84 + i * 6, 117, 14), (84 + i * 5, 118, 19), (82 + i * 3, 124, 23), (80 + i * 3, 132, 24)],
            ("wblack", "wwhite")[i],
            1.1,
        )
    if name == "main":
        for u in (66, 77, 88):
            k.at(u, 147, 3.4).box(9.4, 9.0, 10.0, "molex", taper=0.3)
        for i in range(6):
            u, a = 64.0 + (i % 2) * 4.0 + (i // 2) * 11.0, i - 2.5
            kl_wire(
                k,
                [(u, 150, 11), (u, 155, 11.6), (74 + a * 1.8, 162, 12), (74 + a * 2.2, 168, 12)],
                ("worange", "wyellow", "wblack", "worange", "wblack", "wred")[i],
                1.2,
            )
    return [*out, k.make("bits_psu", m["bits"])]


def supplies(m, uv, rects):
    a = bd.frame(lay.PSU_MAIN, (0, 0, 1), (-1, 0, 0))
    b = bd.frame(lay.PSU_DRIVE, (0, -1, 0), (0, 0, 1))
    return supply(m, uv, rects, a, "main"), supply(m, uv, rects, b, "drives")
