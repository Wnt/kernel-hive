"""Control panel of the IBM 3036 on its foot, own frame: face at y = 0 looking to -y, middle at x = 0, heights from the floor.

Outside and inside after two colour photos of a real one, shut and open; words after the guide GC20-1859-4, figure 20.10.1.
Places on the face are written as (from its left edge, from its upper edge), as they were read from the photos.
"""

import math
import random

import geo
from machines import desk_ibm3036_layout as lay
from machines import desk_ibm3036_marks as marks
from machines.ibm7094_kit import box, mark
from machines.ibm7094_wire import W

PW, PH, SEAM = marks.PW, marks.PH, marks.SEAM
Z0 = 809.0
DEEP = 152.0
TH = 4.0  # thickness of the front
WINDOWS = ((217, 35), (217, 121))  # meters: 52 x 14
FLAP_AT, DOOR_AT = (0.0, TH - 0.5, Z0 + 0.5), (-PW / 2 + 1, TH, Z0)
FLAP, DOOR = 90, -105


def X(v):
    return v - PW / 2


def Zz(v):
    return Z0 + PH - v


def on(m, arts, x, y, d=0.0):
    k = W(arts["shut"], m["print"])
    return k.on((X(x), -d, Zz(y)))


def housing(m, arts):
    w = m["white"]
    s = lambda i, r: geo.rrect(PW - 2 * i, PH - 2 * i, r, 5, 0, Z0 + PH / 2)  # noqa: E731
    rows = [
        geo.xz(s(3.2, 13), DEEP - 3),
        geo.xz(s(3.2, 13), TH + 0.4),
        geo.xz(s(0.2, 15), TH + 0.4),
        geo.xz(s(0, 15), TH + 2),
        geo.xz(s(0, 15), DEEP - 12),
        geo.xz(s(3, 13), DEEP - 3),
        geo.xz(s(10, 8), DEEP),
    ]
    body = geo.loft("housing", rows, w)
    out = [body, box("plinth", X(57.5), X(582.5), 14, 128, lay.TOP, Z0 + 0.2, w, 2)]
    k = W(arts["shut"], m["print"])
    k.on((0, DEEP + 0.1, Z0 + PH / 2), (-1, 0, 0))
    for i in range(16):  # louvres, seen from both sides
        k.slab(-262, 190, -84 + 9.6 * i, -79 + 9.6 * i, -0.4, 2.0, "cover")
        k.slab(-262, 190, -85.6 + 9.6 * i, -84 + 9.6 * i, -0.4, 0.3, "void")
    k.on((0, DEEP - 3.2, Z0 + PH / 2))
    for i in range(16):
        k.slab(-190, 262, -84 + 9.6 * i, -81.6 + 9.6 * i, 0, 0.6, "coverdark")
    for x in (-70, 40, 150):
        k.slab(x - 5, x + 5, -90, 80, 0.6, 5, "cover")
    k.on((0, 6, Zz(3.4)), (1, 0, 0), (0, 1, 0))
    for x in (-88, 185):  # latches of the front
        k.slab(x - 26, x + 26, 4, 20, -9, 0, "gold", 0.5)
        k.slab(x - 16, x + 16, 8, 14, -9.8, -9, "steel")
    out.append(k.out("louvres"))
    return out


def sign(m, arts):
    x0, x1, z = 200, 569, Z0 + PH + 15
    k = W(arts["shut"], m["print"])
    y0, y1 = 30, 41
    k.at()
    k.slab(X(x0), X(x1) - 6, y0 + 0.2, y1, z, z + 50, "panel", 0)
    k.slab(X(x1) - 6, X(x1), y0, y1, z, z + 50, "chrome", 0)
    k.on(((X(x0) + X(x1) - 6) / 2, y0, z + 25)).label("sign", x1 - x0 - 6, 50)
    for x in (x0 + 62, x1 - 55):
        k.at(X(x), (y0 + y1) / 2).tube([(5.2, Z0 + PH - 3), (5.2, z)], "chrome", "z", 14)
    return [k.out("sign")]


def door(m, arts):
    """Left part: a plain black door. Inside: studs, and the strip with the five lamps of the initial power control."""
    pts = geo.rrect(SEAM - 0.4, PH, (0.4, 0.4, 16, 16), 5, X(SEAM / 2), Z0 + PH / 2)
    leaf = geo.prism("door", pts, "y", 0, TH, m["black"], 0.8, 2)
    k = W(arts["shut"], m["print"])
    k.on((X(0), TH, Zz(0)), (-1, 0, 0))
    for x, y in ((52, 58), (70, 58), (120, 58), (138, 58), (92, 206), (110, 206)):
        k.on((X(x), TH, Zz(y)), (-1, 0, 0)).tube([(4.4, 0), (4.4, 2), (2.6, 4.5)], "bright", "z", 10)
    k.on((X(0), TH, Zz(0)), (-1, 0, 0))
    k.slab(-26, -14, -238, -24, 0, 9, "black", 1)
    for i in range(5):
        y = -46 - 41 * i
        k.on((X(20), TH, Zz(-y)), (-1, 0, 0)).tube([(3.2, 8.6), (3.2, 11), (1.8, 12.6)], "steel", "z", 10)
        k.slab(-3, 3, -17, -15, 9, 9.3, "white")
    return [leaf, k.out("door_back")]


def flap(m, arts):
    """Right part: the front with all controls. It folds down on its lower edge."""
    pts = geo.rrect(PW - SEAM - 0.4, PH, (16, 16, 0.4, 0.4), 5, X((PW + SEAM) / 2), Z0 + PH / 2)
    leaf = geo.prism("flap", pts, "y", 0, TH, m["black"], 0.8, 2)
    for x, y in WINDOWS:
        geo.cut(leaf, [box("s", X(x), X(x + 52), -20, 20, Zz(y + 14), Zz(y), None)], m["black"])
    u0, v0, u1, v1 = arts["shut"]["rects"]["face"][0]
    k = W(arts["shut"], m["print"])
    k.on((X(0), -0.12, Zz(0)))

    def piece(a0, a1, b0, b1):
        ua, ub = (u0 + (u1 - u0) * (a - SEAM) / (PW - SEAM) for a in (a0, a1))
        va, vb = (v1 - (v1 - v0) * b / PH for b in (b0, b1))
        k.quad([(a0, -b1, 0), (a1, -b1, 0), (a1, -b0, 0), (a0, -b0, 0)], (ua, vb, ub, va))

    lo, hi = 3, PH - 3
    piece(SEAM + 2, 217, lo, hi)
    piece(217, 269, lo, 35), piece(217, 269, 49, 121), piece(217, 269, 135, hi)
    piece(269, 628, lo, hi)
    out = [leaf, k.out("face")]
    k = on(m, arts, 0, 0)
    for x, y, col, words in (
        (320, 152, "grey", "btn_blank"),
        (401, 152, "", "btn_implb"),
        (452, 152, "", "btn_impla"),
        (520, 118, "", "btn_ipc"),
        (560, 149, "", "btn_off"),
    ):
        cap(k, x, y, words)
    # lamps that are buttons, then the three round ones
    out.append(k.out("buttons"))
    for x, y, words, name in ((520, 149, "btn_on", "lamp_power"), (322, 33, "btn_tp", "lamp_tp_active")):
        q = on(m, arts, 0, 0)
        cap(q, x, y, words)
        out.append(mark(q.out("lens"), name))
    k = on(m, arts, 0, 0)
    for y, name in ((110.5, "lamp_impl_pending"), (122.5, "lamp_microcode_power"), (134.5, "lamp_off_pending")):
        q = on(m, arts, 598, y)
        q.tube([(2.5, 0.2), (2.5, 1.6), (1.4, 2.6)], "lensoff", "z", 10)
        out.append(mark(q.out("lens"), name))
        k.on((X(598), 0, Zz(y))).tube([(3.6, 0), (3.6, 0.9), (2.6, 0.9)], "steel", "z", 12)
    toggles(k)
    rocker(k)
    knobs(k)
    keyholes(k)
    out.append(k.out("controls"))
    out += works(m, arts)
    return out


def cap(k, x, y, rect, w=31, h=21):
    k.on((X(x + w / 2), 0, Zz(y + h / 2)))
    k.slab(-w / 2 - 0.8, w / 2 + 0.8, -h / 2 - 0.8, h / 2 + 0.8, 0, 0.5, "void", floor=False)
    k.box(w, h, 3.6, "btnside", taper=0.5)
    k.label(rect, w - 1, h - 1, 0, 0, 3.65)


def toggles(k):
    """Levers: up is enable or secure, down disable. In normal work the interfaces are enabled, the diagnostics off, the clock secure."""
    for x, y, up in ((409, 60, 1), (450.6, 60, 1), (410, 125, -1), (451.6, 125, -1), (328, 125, 1)):
        k.on((X(x), 0, Zz(y)))
        k.slab(-2.4, 2.4, -7.5, 7.5, 0.1, 0.4, "void")
        a = (0, -1.8 * up, 0)
        b = (0, 7.5 * up, 10.5)
        q = k._add(
            [(s * 1.9, a[1] + t * 1.6, 0.4) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            + [(s * 1.9, b[1] + t * 1.7, b[2]) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        )
        for i in range(4):
            j = (i + 1) % 4
            k.poly([q + i, q + j, q + 4 + j, q + 4 + i], "black")
        k.poly([q + 4, q + 5, q + 6, q + 7], "greyside")
    for x in (428, 469.6):  # the dark studs right of the interface switches
        k.on((X(x), 0, Zz(63))).tube([(3.6, 0.1), (3.6, 1.2), (2, 2)], "black", "z", 12)


def rocker(k):
    """Unit Emergency: a guarded red rocker; its upper half is pressed in while power is enabled."""
    k.on((X(538), 0, Zz(60.5)))
    k.slab(-15.5, 15.5, -24, 24, 0, 2.0, "redorange", 0.8)
    for a, b in ((-1, 1),):
        q = k._add(
            [
                (-12, -21, 6.6),
                (12, -21, 6.6),
                (12, 1, 3.4),
                (-12, 1, 3.4),
                (12, 21, 4.6),
                (-12, 21, 4.6),
                (-12, -21, 1),
                (12, -21, 1),
                (12, 21, 1),
                (-12, 21, 1),
            ]
        )
        for f in (
            (0, 1, 2, 3),
            (3, 2, 4, 5),
            (6, 7, 1, 0),
            (5, 4, 8, 9),
            (7, 8, 4, 2),
            (7, 2, 1),
            (9, 6, 3),
            (6, 0, 3),
            (9, 3, 5),
        ):
            k.poly([q + i for i in f], "redorange")
    k.on((X(538), -3.6, Zz(60.5))).slab(-8, 8, 1.4, 3.4, 0.2, 0.5, "white")


def knobs(k):
    """Alarm Volume, Operator Console on IMPL (at A), Power Select (at System)."""
    for x, y, r, deg in ((335, 222, 21, 48), (442, 226, 20, 14), (556, 226, 20, 14)):
        k.on((X(x), 0, Zz(y)))
        k.m = k.m @ geo.Matrix.Rotation(math.radians(-deg), 4, "Z")
        k.tube([(r, 0.2), (r, 6), (r - 2, 8)], "knob", "z", 28)
        k.slab(-4.6, 4.6, -r + 1.5, r - 1, 8, 20, "knob", 1.2)
        k.slab(-2.6, 2.6, r - 8, r - 1.6, 20, 20.3, "white")


def keyholes(k):
    for x, y in ((338, 82), (244, 222)):
        k.on((X(x), 0, Zz(y))).tube([(8, 0), (8, 2.4), (6.4, 3.4), (5.2, 3.4), (5, 2.4), (0.2, 2.4)], "chrome", "z", 20)
        k.slab(-0.9, 0.9, -3.6, 3.6, 2.4, 2.6, "void")


def works(m, arts):
    """Back of the front: switch bodies with white plugs, looms, the raised steel plate on six posts, the cells, the yellow card."""
    k = W(arts["shut"], m["print"])
    rnd = random.Random(3036)
    k.on((X(0), TH, Zz(0)), (-1, 0, 0))  # x runs the other way: a place v is at -v
    base = k.m.copy()
    # plate on posts behind the lower half of the controls
    for x in (309, 400, 480, 580):
        for y in (150, 235):
            k.put(base @ geo.Matrix.Translation((-x, -y, 0))).tube([(4, 0), (4, 62)], "bright", "z", 8)
    k.put(base)
    k.slab(-600, -301, -248, -140, 62, 64.5, "plate", 0.4)
    # bodies of the switches and buttons
    for x, y, w, h, d in (
        (335, 43, 22, 18, 44),
        (338, 82, 16, 16, 30),
        (425, 60, 24, 34, 40),
        (466, 60, 24, 34, 40),
        (538, 60, 30, 46, 52),
        (342, 125, 26, 26, 38),
        (424, 125, 24, 26, 38),
        (466, 125, 24, 26, 38),
        (536, 128, 24, 18, 42),
        (335, 162, 24, 18, 40),
        (417, 162, 24, 18, 42),
        (468, 162, 24, 18, 42),
        (536, 160, 24, 18, 42),
        (576, 158, 24, 18, 42),
        (585, 122, 40, 30, 14),
    ):
        k.put(base)
        k.slab(-x - w / 2, -x + w / 2, -y - h / 2, -y + h / 2, 0, d * 0.62, "black", 1)
        k.slab(-x - w / 2 + 2, -x + w / 2 - 2, -y - h / 2 + 2, -y + h / 2 - 2, d * 0.62, d * 0.72, "phenol")
        for i in range(4):
            u, v = -x + (i % 2 - 0.5) * w * 0.55, -y + (i // 2 - 0.5) * h * 0.5
            k.slab(u - 1, u + 1, v - 2.4, v + 2.4, d * 0.72, d, "brass")
            if i % 3 == 0:
                k.slab(u - 3, u + 3, v - 5, v + 5, d - 4, d + 10, "white", 1)
            c = ("yellow", "black")[i % 2]
            k.cord(
                [
                    (u, v, d + 6),
                    (u - 8, v + 5, d + 16),
                    (u - 22 - 6 * rnd.random(), v - 12, d + 4),
                    (-x - 26, -134 + 3 * i, 30 + 3 * i),
                ],
                1.2,
                c,
                3,
                2,
            )
    k.put(base)
    for i, c in enumerate(
        ("yellow", "black", "yellow", "black", "yellow", "yellow", "black")
    ):  # the loom to the hinge side
        o = 2.6 * i
        k.cord(
            [
                (-306, -132 - o, 30),
                (-380, -134 - o, 34 + i % 3),
                (-500, -132 - o, 32),
                (-604, -138 - o, 36),
                (-618, -190, 44 + o),
                (-606, -246, 70 + o),
            ],
            1.5,
            c,
            3,
            3,
        )
    # on the plate: transformer, bracket, relays with their springs
    k.put(base @ geo.Matrix.Translation((-332, -196, 0))).tube(
        [(27, 64.5), (28, 67), (28, 88), (24, 92)], "coreblack", "z", 22
    )
    k.put(base)
    k.slab(-372, -369, -232, -160, 64.5, 112, "steel")
    for x, n in ((404, 5), (450, 6), (532, 9)):
        k.slab(-x - n * 4, -x + n * 4, -222, -170, 64.5, 76, "coreblack", 1)
        for i in range(n):
            for v in (-212, -196, -180):
                k.slab(-x - n * 4 + 8 * i + 2, -x - n * 4 + 8 * i + 5, v - 1, v + 1, 76, 92, "bright")
            k.cord(
                [
                    (-x - n * 4 + 8 * i + 3.5, -196, 90),
                    (-x - n * 4 + 8 * i, -190, 102 + 3 * (i % 3)),
                    (-x + 10 - 8 * i, -158, 98),
                    (-x - 30, -140, 78),
                ],
                1.1,
                ("black", "yellow", "white")[i % 3],
                3,
                2,
            )
    # two cells that keep the counter alive, at the outer edge
    for y in (18, 40):
        k.put(base @ geo.Matrix.Translation((-392, -y, 13)))
        k.tube([(9.5, -42), (10, -41), (10, 38), (9.5, 39), (3, 39.5), (3, 42)], "cell", "x", 16)
        k.tube([(10.1, 26), (10.1, 34)], "steel", "x", 16)
    k.put(base)
    k.slab(-440, -346, -52, -6, 0, 3, "black", 0.5)
    k.slab(-440, -437, -52, -6, 3, 22, "bright")
    k.slab(-349, -346, -52, -6, 3, 22, "bright")
    k.slab(-600, -480, -56, -8, 12, 13.6, "ylwcard")  # the yellow card with red parts
    for x, y in ((486, 14), (594, 14), (486, 50), (594, 50)):
        k.slab(-x - 2, -x + 2, -y - 2, -y + 2, 0, 17, "bright")
    for x, y, w in ((520, 24, 24), (548, 40, 34), (516, 42, 12)):
        k.slab(-x - w / 2, -x + w / 2, -y - 5, -y + 5, 13.6, 23, "red", 1.5)
    k.slab(-272, -196, -30, -12, 0, 0.6, "ylwcard")  # a yellow notice
    k.slab(-320, -298, -74, -46, 0, 34, "steel", 1)  # the lock switch
    return [k.out("works")]


def inside(m, arts):
    """Stays in the housing: the two usage meters on their bracket, the black box of the error indicators, its cable."""
    k = W(arts["shut"], m["print"])
    k.at()
    a = Z0 + 8
    k.slab(X(189), X(193), 12, 100, a, Z0 + PH - 8, "gold")
    k.slab(X(193), X(296), 18, 20, a + 80, Z0 + PH - 8, "gold")
    for i, (x, y) in enumerate(WINDOWS):
        k.on((X(x + 26), 6.4, Zz(y + 7)))
        k.slab(-33, 41, -27, 25, -11, -2.2, "meter", 1)
        k.slab(-30, 30, -24, 22, -92, -11, "meterback", 3)
        k.label(f"meter_{i}", 51, 13.4, 0, 0, 0)
        k.slab(-26, 26, -7, 7, -2.2, -0.1, "void")
        for u, v in ((-29, -23), (37, -23), (-29, 21), (37, 21)):
            k.screw(u, v, -2.2, 2.6)
        for j in range(3):
            k.cord(
                [(-10 + 8 * j, 0, -92), (-14 + 8 * j, -4, -106), (-20 + 10 * j, -50, -112), (0, -96 + 40 * i, -108)],
                1.5,
                ("yellow", "black", "yellow")[j],
                3,
                2,
            )
    k.at()
    k.slab(X(64), X(178), 34, 74, Z0 + 14, Z0 + 218, "coreblack", 2)
    k.on((X(121), 33.8, Z0 + 116)).label("errors", 112, 202)
    for i in range(2):
        for j in range(5):
            k.on((X(121), 33.8, Z0 + 116 + (101 if i == 0 else 0))).put(k.m)
            k.on((X(121) - 34 + 16 * j, 33.6, Z0 + 116 + (56 if i == 0 else -45))).tube(
                [(2.6, 0), (2.6, 1.4), (1.4, 2.4)], "ledoff", "z", 8
            )
            k.on((X(121) - 34 + 16 * j, 33.6, Z0 + 116 + (13 if i == 0 else -88))).tube(
                [(2.6, 0), (2.6, 1.4), (1.4, 2.4)], "ledoff", "z", 8
            )
    k.at()
    for s in (0, 1):
        k.cord(
            [
                (X(90 + 40 * s), 60, Z0 + 216),
                (X(80 + 44 * s), 60, Z0 + 238),
                (X(60 + 50 * s), 100, Z0 + 246),
                (X(50 + 50 * s), 140, Z0 + 230),
            ],
            3.6,
            "cable",
            8,
            4,
        )
    # cord that holds the front
    return [k.out("inside")]


def about(name):
    p = lay.PANEL
    if name == "flap_panel":
        return {
            "name": "Front of the control panel",
            "at": lay.out(lay.local(p, FLAP_AT)),
            "behind": "door_indicator",
            "open": {"axis": lay.way(lay.aim(p, (1, 0, 0))), "deg": FLAP, "time": 1.3},
        }
    if name == "door_indicator":
        return {
            "name": "Door of the error indicators",
            "at": lay.out(lay.local(p, DOOR_AT)),
            "open": {"axis": (0, 0, 1), "deg": DOOR, "time": 0.9},
        }
    on = {"lamp_power": {"on": "#fff3d6", "red": "#ff3b22"}, "lamp_tp_active": {"on": "#ffe23a"}}.get(
        name, {"on": "#ffd98a"}
    )
    return {**on, "rides": "flap_panel"}
