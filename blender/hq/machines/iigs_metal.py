"""Sheet metal and mouldings inside the Apple IIGS: power supply box, inner shield, speaker, slot clips, base posts.

SOURCES    E/237244553776 photos 07 and 08; V/internals (tyhja-pohja, sisasivu, virtalahde-*); O/muu-sisalta-3 and
           -korttipaikat-1 (front of the supply, slot clips, windows of the rear wall); service manual, figures 2 and 4.
ESTIMATE   sheet thicknesses, height of the shield's walls, how deep the slot clips stand out, height of the posts.
"""

import math

import geo
from machines import iigs_boards as boards
from machines import iigs_case as case
from machines import iigs_layout as lay
from machines import iigs_supply as supply
from machines import iigs_rear as rear

X0, X1, Y0, Y1, Z0, Z1 = lay.PSU
FLOOR = 9.0  # underside of the shield
NOTCH = (X0 + 45.8, 17.4)  # in the middle of the supply's front, at the bottom: x, width
HOLD = (
    (-101.0, 141.0),
    lay.mm(*lay.CUTS[0][:2]),
)  # the two tall posts under the supply, one of them up through the board


def ngon(x, y, r, n=8):
    return [
        (x + r * math.cos(2 * math.pi * (i + 0.5) / n), y + r * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)
    ]


def sector(r0, r1, a0, a1, at, n=5):
    """Arc-shaped slot round `at`."""
    ang = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return [(at[0] + r1 * math.cos(a), at[1] + r1 * math.sin(a)) for a in ang] + [
        (at[0] + r0 * math.cos(a), at[1] + r0 * math.sin(a)) for a in reversed(ang)
    ]


# --- power supply --------------------------------------------------------------------------------------


def supply_box(m, arts):
    """Tray: floor and four walls."""
    k = m["steel"]
    cx, cy, w, d = (X0 + X1) / 2, (Y0 + Y1) / 2, X1 - X0, Y1 - Y0
    ob = geo.box("box", (w, d, Z1 - Z0 - 1.0), (cx, cy, Z0), k, 0)
    geo.cut(ob, [geo.box("in", (w - 1.6, d - 1.6, 80), (cx, cy, Z0 + 0.8), None, 0)])
    ix, iz = rear.IEC
    sx, sz = rear.SWITCH
    tools = [
        geo.prism("h", geo.rrect(22.6, 15.3, 3, 2, ix, iz), "y", Y1 - 4, Y1 + 4, None),
        geo.prism("h", geo.rrect(11.4, 17.0, 0.8, 1, sx, sz), "y", Y1 - 4, Y1 + 4, None),
    ]
    tools += [geo.prism("h", geo.rrect(7, 7, 0.3, 1, x, 86.6), "y", Y1 - 4, Y1 + 4, None) for x in (-47, -78, -113)]
    at = (100.0, 66.0)  # round grille in the side towards the board
    for r, n, a in ((6.6, 3, 80), (13.4, 4, 66), (20.4, 6, 46)):
        tools += [
            geo.prism("h", sector(r, r + 3.4, 360 / n * i + 20, 360 / n * i + 20 + a, at), "x", X1 - 3, X1 + 3, None)
            for i in range(n)
        ]
    gy, gz = supply.GROMMET[1:]
    tools.append(
        geo.prism(
            "h", [(gy - 4.6, gz - 4.6), (gy + 4.6, gz - 4.6), (gy + 4.6, Z1), (gy - 4.6, Z1)], "x", X1 - 3, X1 + 3, None
        )
    )  # open at the top
    tools += [
        geo.prism("h", geo.rrect(w, h, 0.3, 1, y, z), "x", X1 - 3, X1 + 3, None)
        for y, z, w, h in (
            (142, 47, 6, 5),
            (150, 60, 7, 1.4),
            (182, 47, 24, 1.2),
            (72, 47, 8, 5),
            (258, 64, 20, 1.2),
            (64, 84, 6, 4),
        )
    ]
    geo.cut(ob, tools)
    geo.cut(
        ob, [geo.box("notch", (NOTCH[1], 24, 9.6), (NOTCH[0], Y0 + 8, Z0 - 2), None, 0)]
    )  # room for the tab of the nose
    # under it: rounds in staggered rows under the front half
    low = []
    for j in range(9):
        for i in range(12):
            x, y = X0 + 12 + 5.0 * j, 72 + 9.1 * i + (4.55 if j % 2 else 0)
            if not (4 < j < 7 and i in (5, 6)) and not (y < 78 and abs(x - NOTCH[0]) < 11):
                low.append(geo.prism("h", ngon(x, y, 1.8, 6), "z", Z0 - 2, Z0 + 3, None))
    geo.cut(ob, low)
    p = [ob]
    k2 = boards.Kit(arts)
    w, h = 36.0, 56.0
    k2.quad(
        [
            (X0 + 26, 292, Z0 - 0.06),
            (X0 + 26 + w, 292, Z0 - 0.06),
            (X0 + 26 + w, 292 - h, Z0 - 0.06),
            (X0 + 26, 292 - h, Z0 - 0.06),
        ],
        "rating",
    )
    # front: white label under the maker's name, both a little left of the middle
    x0, x1 = X0 + 16.5, X0 + 71.3
    k2.quad([(x, Y0 - 0.06, z) for x, z in ((x0, 53.4), (x1, 53.4), (x1, 79.1), (x0, 79.1))], "model")
    for x in (ix - 17, ix + 17):  # rivets of the inlet
        k2.at(x, Y1, iz).tube([(2.6, 0), (2.4, 0.3), (1.2, 0.5)], "tin", "y", 10)
    for y in (143, 189):
        k2.at(X1, y, 55).tube([(2.6, 0), (2.6, 1.4), (1.6, 2.0)], "tin", "x", 10)
    for x, y in ((-118, 100), (-118, 250), (-45, 120), (-45, 250)):  # stand-offs of the board
        k2.at(x, y, Z0 + 0.8).tube([(2.4, 0), (2.4, 4.0)], "tin", "z", 8)
    p.append(k2.make("bits_box", m["inside"]))
    rect = arts["ink"]["maker"]
    p.append(geo.decal("ink_maker", 56, 8, (X0 + 44.5, Y0 - 0.08, 86.4), (1, 0, 0), (0, 0, 1), m["ink"], rect))
    return p


def supply_lid(m, arts):
    """Top of the supply: 203 rounds over the front half, the red warning over the rear one, two screws."""
    k = m["steel"]
    cx, cy, w, d = (X0 + X1) / 2, (Y0 + Y1) / 2, X1 - X0, Y1 - Y0
    ob = geo.box("lidtop", (w + 0.4, d, 0.8), (cx, cy, Z1 - 0.8), k, 0)
    tools = [geo.prism("h", geo.rrect(9, 9, 0.4, 1, X1, y), "z", Z1 - 3, Z1 + 3, None) for y in (74, 118)]
    tools += [geo.prism("h", geo.rrect(9, 3, 0.4, 1, X1, y), "z", Z1 - 3, Z1 + 3, None) for y in (282, 311)]
    geo.cut(ob, tools)
    holes = []
    for j in range(15):
        for i in range(14 if j % 2 == 0 else 13):
            holes.append(
                geo.prism(
                    "h",
                    ngon(X0 + 4.6 + 4.8 * j, 65.5 + 9.1 * i + (4.55 if j % 2 else 0), 1.85, 8),
                    "z",
                    Z1 - 3,
                    Z1 + 3,
                    None,
                )
            )
    geo.cut(ob, holes)
    p = [ob]
    p.append(geo.box("lip", (0.6, d - 2, 5.0), (X0 - 0.1, cy, Z1 - 5.6), k, 0))
    p += [
        geo.box("lip", (0.6, b - a, 3.4), (X1 + 0.1, (a + b) / 2, Z1 - 4.0), k, 0)
        for a, b in ((60, 68), (80, 112), (124, 168), (186, 278), (286, 307), (315, 333))
    ]
    k2 = boards.Kit(arts)
    k2.label("caution", 60, 117, -91.0, 259.5, Z1 + 0.06)
    for x, y in ((-85, 62.2), (-85, 329)):
        k2.at(x, y, Z1).screw(3.0, 0, 2.2)
    p.append(k2.make("bits_lid", m["inside"]))
    return p


def power_plug(m, arts):
    x, y = lay.mm(*lay.POWER)
    k = boards.Kit(arts).at(x + 0.6, y, lay.BZ + 3.4)
    k.box(5.6, 28.0, 13.6, "nylon", floor=True)
    for i in range(7):
        k.box(3.0, 2.6, 0.1, "black", y=(i - 3) * 3.96, z=13.6)
        k.box(0.1, 2.2, 5.0, "black", x=2.85, y=(i - 3) * 3.96, z=4)
    return [k.make("bits_plug", m["inside"])]


# --- shield -------------------------------------------------------------------------------------------------


def shield(m):
    """Bright sheet under the board: vented floor, springy left edge, low right edge, rear wall with the openings of the ports and slots."""
    k = m["steel"]
    floor = geo.box("floor", (266.1, 276.8, 0.6), (0.75, 195.9, FLOOR), k, 0)
    tools = [
        geo.prism("v", case.pill(case.COLS[c], y), "z", 5, 14, None)
        for y, cs in case.VENTS.items()
        for c in cs
        if y > 60 and not near_post(case.COLS[c], y)
    ]
    tools += [geo.prism("v", geo.rrect(9.6, 9.6, 0.4, 1, x, y), "z", 5, 14, None) for x, y in posts()]
    tools += [geo.prism("v", geo.rrect(8.4, 8.4, 0.4, 1, x, y), "z", 5, 14, None) for x, y, _ in ears()]
    geo.cut(floor, tools)
    p = [floor]
    # left: wall and fourteen springs that press against the edge of the lid: two legs each, joined by a broad bright foot
    for i in range(14):
        y = 60.0 + 19.0 * i
        z = 27.2 + case.rise(y - 9)
        p.append(geo.box("wall", (0.5, 18.99, z - 6 - FLOOR - 0.6), (-132.0, y, FLOOR + 0.6), k, 0))
        f = min(z - 9.1, Z0 - 0.9)  # the feet lie below the supply
        leg = [(-132.3, z), (-131.8, z + 0.5), (-126.9, f - 0.5), (-127.4, f - 0.7)]
        p += [geo.prism("spring", leg, "y", y + s * 5.4 - 2.3, y + s * 5.4 + 2.3, k) for s in (-1, 1)]
        foot = [
            (-127.5, f - 0.4), (-127.0, f), (-125.6, f - 1.2), (-122.8, f - 1.6), (-122.3, f - 2.3), (-122.7, f - 4.5),
            (-123.2, f - 4.4), (-122.9, f - 2.4), (-123.1, f - 2.1), (-125.8, f - 1.7),
        ]  # fmt: skip
        # the first foot ends behind the edge of the nose, so that the sheet can rise past it
        p.append(geo.prism("spring", foot, "y", y - (8.55 if i else 6.0), y + 8.55, k))
    edge = [(53.0, 24.0 + case.rise(53)), (331.0, 24.0 + case.rise(331))]
    p.append(geo.prism("wallr", [(53.0, FLOOR + 0.6), (331.0, FLOOR + 0.6), *reversed(edge)], "x", 133.5, 133.85, k))
    p.append(geo.tube("roll", [(133.05, y, z) for y, z in edge], 0.8, k, 8, 1))
    y0, y1 = WALL
    out = [(-86, FLOOR), (131.4, FLOOR), (131.4, 63.5), (125, 63.5), (125, 101), (-36, 101), (-36, 37.5), (-86, 37.5)]
    wall = geo.prism("back", out, "y", y0, y1, k)

    def hole(pts):
        return geo.prism("h", pts, "y", y0 - 3, y1 + 3, None)

    # the openings of the ports are high enough for the board to rise off its hooks
    tools = [
        hole(geo.rrect(rear.DSUB[n][2] + 1.6, 17.0, 0.5, 1, x, z + 1.3)) for x, z, n in (rear.JOY, rear.DISK, rear.RGB)
    ]
    tools += [hole(geo.rrect(16.3, 18.8, 0.5, 1, x, z + 1.7)) for x, z in (rear.MODEM, rear.PRINTER)]
    mid = (rear.ADB[0] + rear.VIDEO[0]) / 2  # these two are so close that they share one
    tools.append(hole(geo.rrect(31.2, 18.8, 0.5, 1, mid, rear.ADB[1] + 1.7)))
    tools.append(hole(geo.rrect(12.6, 15.4, 0.5, 1, rear.JACK[0], rear.JACK[1] + 1.3)))
    tools += [
        hole(geo.rrect(w - 1.6, b - max(a, 36.5) - 2, 0.6, 1, x, (max(a, 36.5) + b) / 2 + 0.6))
        for x, w, a, b in rear.COVERS
    ]
    tools += [hole(geo.rrect(17.4, 5.9, 0.2, 1, x, WINDOW)) for x in windows()]
    tools.append(hole(ngon(*EYE, 4.7, 16)))
    geo.cut(wall, tools)
    p.append(wall)
    return p


WALL, WINDOW, EYE = (
    (335.55, 336.05),
    97.2,
    (4.7, 91.2),
)  # shield's rear wall; the slits over the tall covers; round hole over the short one


def windows():
    return [x for x, _w, _a, b in rear.COVERS if b > 80]


def rims(m):
    """Light plastic frames of the upper slits and of the round hole: they belong to the rear wall and stand in the shield's openings."""
    k, p = m["case"], []
    y0, y1 = 335.1, 336.52
    for x in windows():
        ob = geo.prism("rim", geo.rrect(16.8, 5.3, 0.3, 1, x, WINDOW), "y", y0, y1, k)
        geo.cut(ob, [geo.prism("h", geo.rrect(13.6, 2.3, 0.1, 1, x, WINDOW), "y", y0 - 1, y1 + 1, None)])
        p.append(ob)
        p.append(
            geo.face(
                "slit",
                [(x + a, y1 - 0.1, WINDOW + b) for a, b in ((-7, -1.3), (7, -1.3), (7, 1.3), (-7, 1.3))],
                (0, -1, 0),
                m["void"],
            )
        )
    ob = geo.prism("rim", ngon(*EYE, 4.3, 16), "y", y0, y1, k)
    geo.cut(ob, [geo.prism("h", ngon(*EYE, 3.0, 16), "y", y0 - 1, y1 + 1, None)])
    for y, look in ((336.3, -1), (336.5, 1)):  # dark from both sides
        p.append(geo.face("eye", [(x, y, z) for x, z in ngon(*EYE, 3.5, 16)], (0, look, 0), m["void"]))
    return [*p, ob]


def clips(m):
    """Bent steel clip over the middle of every slot cover: plate on the wall, ridge folded forward, broad lip towards the board."""
    k, p = m["steel"], []
    for x, _w, z0, z1 in rear.COVERS:
        z = 65.0 if z1 > 80 else 56.5
        mid = [(335.0, z - 5.5), (335.0, z + 6.6), (334.2, z + 7.8), (331.2, z + 7.9), (330.0, z + 6.9), (329.9, z + 2.2), (330.4, z + 0.9), (329.0, z - 0.4), (326.0, z - 6.2), (325.2, z - 6.9)]  # fmt: skip
        p.append(ribbon(mid, 0.5, x, 14.6, k))
        disc = geo.prism("boss", ngon(x, z - 0.6, 10.0, 28), "y", 335.0, 335.5, k)  # round pressing it sits on
        geo.cut(disc, [geo.box("c", (11.0, 4, 30), (x, 335.2, z - 16), None, 0)])
        p.append(disc)
    return p


def ribbon(mid, t, x, w, mat):
    """Bent strip: `mid` is its middle line in (y, z), the free end has cut corners."""
    a, b = [], []
    for i, (y, z) in enumerate(mid):
        (y0, z0), (y1, z1) = mid[max(i - 1, 0)], mid[min(i + 1, len(mid) - 1)]
        ln = math.hypot(y1 - y0, z1 - z0)
        dy, dz = -(z1 - z0) / ln * t / 2, (y1 - y0) / ln * t / 2
        a.append((y + dy, z + dz))
        b.append((y - dy, z - dz))
    wide = [w / 2] * (len(mid) - 1) + [w / 2 - 1.2]
    loops = [
        [(x + s * q, *p) for s, p in ((-1, u), (1, u), (1, v), (-1, v))] for q, u, v in zip(wide, a, b, strict=True)
    ]
    ob = geo.loft("clip", loops, mat)
    geo.shade(ob, math.radians(30))
    return ob


# --- mouldings of the base ---------------------------------------------------------------------------------------


def hooks():
    """Clips that go through the square openings of the board: x, y, length along x."""
    return [(*lay.mm(px, py), w) for px, py, _d, w in lay.CUTS[1:]]


HOOK = {True: (-1.4, 0.8), False: (-1.35, 0.5)}  # place and thickness of the lug in a long and in a short opening


def posts():
    return [(x, y) for x, y, _ in hooks()] + [*HOLD]


def ears():
    """Three clips that hold the loudspeaker: x, y, turn."""
    x, y = SPEAKER
    return [(x + 30.6 * math.cos(math.radians(a)), y + 30.6 * math.sin(math.radians(a)), a) for a in (95, 205, 285)]


def near_post(x, y):
    return any(abs(x - a) < 8.4 and abs(y - b) < 12 for a, b in [*posts(), *(e[:2] for e in ears())])


def mouldings(m):
    """Posts, board clips, and the row of catches along the deck."""
    k, p = m["case"], []
    top = lay.BZ - lay.THICK
    for x, y, w in hooks():
        p.append(geo.box("post", (7.4, 7.4, top - 8.0 - 0.02), (x, y, 8.0), k, 0.3, 1))
        p.append(geo.box("hookup", (w - 1.6, HOOK[w > 5.8][1], 2.1), (x, y + HOOK[w > 5.8][0], top - 0.1), k, 0))
    for x, y in posts()[len(hooks()) :]:  # split blades with ribs, a thin tongue between them
        for s in (-1, 1):
            foot = [
                (x + s * 0.5, y - 1.8, 8.0),
                (x + s * 4.0, y - 1.8, 8.0),
                (x + s * 4.0, y + 1.8, 8.0),
                (x + s * 0.5, y + 1.8, 8.0),
            ][::s]
            head = [
                (x + s * 0.5, y - 1.3, 29.0),
                (x + s * 3.0, y - 1.3, 29.0),
                (x + s * 3.0, y + 1.3, 29.0),
                (x + s * 0.5, y + 1.3, 29.0),
            ][::s]
            p.append(geo.hull("tall", foot, head, k))
            p += [geo.box("rib", (0.7, 3.8, 17.0), (x + s * q, y, 8.0), k, 0) for q in (1.4, 3.0)]
        p.append(geo.box("tongue", (1.0, 1.8, 30.6), (x, y, 8.0), k, 0))
    for i in range(10):
        x = -117.0 + 26.0 * i
        prof = [(46.8, 29.6), (53.8, 29.6), (54.4, 30.2), (53.6, 33.4), (51.0, 34.6), (46.8, 34.0)]
        p.append(geo.prism("catch", prof, "x", x - 7.0, x + 7.0, k, 0.4, 1))
        p.append(
            geo.box("spring", (9.0, 4.4, 0.4), (x + 13.0, 49.4, 33.2), m["steel"], 0)
            if i < 9
            else geo.box("spring", (4, 4.4, 0.4), (x + 10.2, 49.4, 33.2), m["steel"], 0)
        )
    for x in (-15.5, 48.0):  # two longer prongs over the board
        p.append(geo.box("prong", (3.0, 12.0, 4.0), (x, 52.0, 29.6), k, 0.4, 1))
    # broad tab of the nose in the notch of the supply
    x, w = NOTCH[0], NOTCH[1] - 1.8
    p.append(geo.box("tab", (w, 1.6, 15.6), (x, 57.4, 28.6), k, 0.3, 1))
    p.append(geo.box("tab", (w, 12.0, 1.8), (x, 52.0, 28.6), k, 0.3, 1))
    p += rims(m)
    # what the lock slot under the switch looks into
    p.append(
        geo.face(
            "dark",
            [(x, 336.3, z) for x, z in ((-124.5, 5.7), (-100, 5.7), (-100, 13), (-124.5, 13))],
            (0, 1, 0),
            m["void"],
        )
    )
    for x, y, a in ears():
        p.append(geo.move(geo.box("spclip", (3.0, 6.0, 5.0), (0, 0, 0), k, 0.5, 1), (x, y, 8.0), (0, 0, a)))
    return p


# --- loudspeaker -----------------------------------------------------------------------------------------------------

SPEAKER = (-102.0, 101.0)
SPOT = (-102.0, 75.5, 17.6)  # where its leads are soldered


def speaker(m, arts):
    x, y = SPEAKER
    k = boards.Kit(arts).at(x, y, FLOOR + 0.7)
    k.tube([(25.0, 2.5), (13.0, 5.8), (12.0, 5.8)], "cone", "z", 24)
    n, r = 24, 10.6
    u0, v0, u1, v1 = k.rects["magnet"][0]
    pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    i0 = k._add([(a, b, 22.24) for a, b in pts])
    k.poly(
        [i0 + i for i in range(n)], [(u0 + (u1 - u0) * (a / 23 + 0.5), v0 + (v1 - v0) * (b / 23 + 0.5)) for a, b in pts]
    )
    k.at(x, y - 21.0, FLOOR + 5.2).box(20, 5.6, 1.2, "phenlug")
    for s in (-1, 1):
        k.at(x + s * 7.4, y - 22.6, FLOOR + 6.4).tube([(1.5, 0), (1.3, 1.2), (0.5, 1.9)], "solder", "z", 8)
        k.at(x, y, FLOOR + 0.7).wire([(s * 7.0, -21.6, 5.8), (s * 5, -17, 7.2), (s * 3, -13.4, 7.0)], 0.3, "copperfoil")
    printed = k.make("bits_speaker", m["inside"], 35)
    k = boards.Kit(arts).at(x, y, FLOOR + 0.7)  # basket and magnet cup: yellow chromate on steel
    k.tube([(28.4, 0), (28.6, 1.0), (28.4, 2.0), (26.4, 2.4), (25.0, 2.6)], "chromate", "z", 32)
    for a in (0, 90, 180, 270):
        k.at(x, y, FLOOR + 0.7, a + 45)
        n = k._add([(-7.6, 26.4, 2.45), (7.6, 26.4, 2.45), (5.6, 13.0, 5.9), (-5.6, 13.0, 5.9)])
        k.poly([n, n + 3, n + 2, n + 1][::-1], "chromate")
        k.poly([n, n + 3, n + 2, n + 1], "chromate")
    k.at(x, y, FLOOR + 0.7).tube(
        [(13.8, 5.6), (14.2, 6.0), (14.2, 10.8), (11.6, 11.2), (11.6, 21.4), (10.8, 22.2)], "magsteel", "z", 28
    )
    return [printed, k.make("bits_basket", m["gilt"], 35)]


def speaker_plug(m, arts):
    x, y = lay.mm(*lay.J17)
    k = boards.Kit(arts).at(x + 0.6, y, lay.BZ + 3.3)
    k.box(4.4, 5.6, 9.4, "nylon", floor=True)
    for s in (-1, 1):
        k.box(1.8, 1.8, 0.1, "black", y=s * 1.25, z=9.4)
    return [k.make("bits_spplug", m["inside"])]
