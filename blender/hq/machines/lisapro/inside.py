"""Insides of the ProFile as solids: controller, supply, Seagate ST-506 mechanism with its two boards, rear bracket.

All in the ProFile's own frame of `lisapro_case`. The supply stays shut and the disk chamber sealed, as the maker orders.
"""

import math

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines.indy.boards import cheap_box, loose, swatch
from machines.lisa import boards as bd
from machines.lisapro import board_art as lisapro_board_art, case, layout as lay

assert lisapro_board_art  # its import adds the ProFile's kinds of small parts to the Lisa's table

BOX = ((-206.0, 2.0), (49.0, 219.4), (22.0, 76.0))  # the supply
DRIVE = (49.0, 212.0)  # left rear corner of the drive's lid
LID = 101.0


def materials(a, m):
    g = {"grain": a}
    m["print"] = pl.material("print", "#ffffff", 0.5, tex=f"{a}/lisapro_boards.png", shine=f"{a}/lisapro_shine.png")
    m["zinc"] = pl.material("zincplate", "#b9c4c8", 0.36, 0.6, normal=0.07, speck=f"{a}/galv.png", **g)
    m["cast"] = pl.material("cast", "#9b948a", 0.6, 0.25, normal=0.5, **g)
    m["lid"] = pl.material("lid", "#c6bda6", 0.42, 0.35, normal=0.12, **g)
    m["inner"] = pl.material("inner", "#7f776a", 0.6, normal=0.5, **g)
    return m


def label(m, arts, name, w, at, right=(1, 0, 0), up=(0, 1, 0)):
    return geo.decal("label", w, w / arts["aspect"][name], at, right, up, m["print"], arts["insides"][name])


def pins(k, x0, x1, n, y, z, ln, way):
    """Row of gold pins that lie along the board."""
    for i in range(n):
        k.box(0.64, ln, 0.64, "gold", x0 + (x1 - x0) * i / (n - 1), y + way * ln / 2, z)


def controller(m, arts, pa):
    ink = arts["insides"]
    f, u = ib_face(ink, lay.CTRL, "ctrl"), ib_face(ink, lay.CTRL, "ctrl_under")
    f.parts([r for r, _ in lay.CTRL_CHIPS])
    f.axial(lay.CTRL_AXIAL)
    k = f.k
    for x, y, w, h in lay.CTRL_SIPS:
        f.block(x, y, w, h, 7)
    x, y = lay._c(1642, 1622)
    k.at(x, -y)
    k.box(10.4, 13.4, 3.8, "silver", z=1.2, taper=1.0)
    # white five-way socket at the right edge, its pins bent over
    x, y0, y1 = lay._c(1895, 0)[0], lay._c(0, 285)[1], lay._c(0, 445)[1]
    k.at()
    k.box(12.4, y1 - y0, 10, "nylon", x, -(y0 + y1) / 2, 1.0)
    for i in range(5):
        y = -(y0 + 2 + i * (y1 - y0 - 4) / 4)
        k.box(22, 1.1, 1.1, "silver", x + 1.8, y, 5)
        k.box(7, 1.1, 1.1, "silver", x - 9, y, 0.8)
    # lamp header, its red plug
    x, y = lay._c(1777, 1640)
    k.box(5, 9, 5, "red", x, -y, 0.4)
    k.box(2, 5, 2.4, "red", x, -y - 6, 1.4)
    # ground wire
    a, b = lay._c(917, 215), lay._c(921, 512)
    k.wire(
        [
            (a[0], -a[1], 0.4),
            (a[0] + 0.6, -a[1] - 5, 5),
            (a[0] + 3, -a[1] - 14, 7.6),
            (b[0] + 2, -b[1] + 9, 7.6),
            (b[0], -b[1], 0.3),
        ],
        1.3,
        "ribbongrey",
        6,
    )
    w, h = lay.CTRL.size
    (x0, y0), (x1, y1) = lay._c(1848, 755), lay._c(1930, 1100)
    pts = [
        (0, 0),
        (w, 0),
        (w, 62),
        (x0, 64),
        (x0, y0),
        (x1, y0),
        (x1, y1),
        (x0, y1),
        (x0, 119),
        (w, 119.4),
        (w, h),
        (0, h),
    ]
    plate = bd.outline(m, f, u, pts)
    geo.cut(plate, [geo.cylinder("s", 1.7, -4, 4, "z", None, (x, -y), 10) for x, y in lay.CTRL_HOLES], m["print"])
    out = [plate, f.make(m)]
    for p in out:
        geo.move(p, lay.CTRL_AT)
    # the socket stands on a brown strip and looks out through the rear
    x, _ = case.DB25
    k = loose(ink)
    z = lay.CTRL_AT[2]
    k.box(51.5, 9.4, 1.4, "copper", x, 204, z)
    k.box(37, 9, 9.4, "socket", x, 211.6, z + 2.4)
    for s in (-1, 1):
        k.box(6.6, 9.4, 0.9, "yellowmet", x + s * 22.4, 204, z + 1.4)
        k.box(6.6, 11, 0.9, "yellowmet", x + s * 22.4, 211, z + 1.4)
        k.box(6.6, 1, 14, "yellowmet", x + s * 22.4, 217, z + 1.4)
        ib.screw(k, x + s * 22.4, 203.6, z + 2.3, 2.6, 1.4)
    for i in range(13):
        k.wire(
            [
                (x - 16.6 + i * 2.76, 207.4, z + 8),
                (x - 16.6 + i * 2.76, 204, z + 7),
                (x - 16.6 + i * 2.76, 203, z + 1.2),
            ],
            0.4,
            "gold",
        )
    return [*out, k.make("bits", m["print"]), *case.port(m, case.FACE_Y)[1:]]


def ib_face(ink, board, name):
    return bd.Face(ink, board, name)


def analog(m, arts):
    """Hangs under the drive, parts down, its plugs at the front."""
    ink = arts["insides"]
    f, u = ib_face(ink, lay.ANALOG, "analog"), ib_face(ink, lay.ANALOG, "analog_under")
    f.parts([r for r, _ in lay.ANALOG_CHIPS])
    f.axial(lay.ANALOG_AXIAL)
    k = f.k
    for x, y, w, h in lay.ANALOG_SIPS:
        f.block(x, y, w, h, 5.4)
    for x, y, w, h in lay.ANALOG_MICA:
        f.block(x, y, w, h, 4.6, 0, 0.8)
    for x, y in lay.ANALOG_SCREWS:
        ib.screw(k, x, -y, 0, 3.4, 2)
    k.box(47, 5, 5, "socket", sum(lay.J2) / 2, -9.6, 0.2)
    for z in (1.4, 3.9):
        pins(k, *lay.J2, 17, -8, z, 8, 1)
    y = lay._a(0, 1165)[1]
    k.box(22, 5, 5, "socket", sum(lay.J5) / 2, -y, 0.2)
    for z in (1.4, 3.9):
        pins(k, *lay.J5, 8, -y - 1, z, 9.6, -1)
    for i, y in enumerate(lay.PLUGS):
        x = lay._a(1812, 0)[0]
        k.box(10.4, 13, 7, "white", x, -y, 0.2)
        k.box(4.6, 12.6, 6.6, "blue", x + 7.6, -y, 0.4)
        for j, c in enumerate((("ywire", "wwire", "bwire", "rwire"), ("rwire", "bwire"), ("rwire", "rwire"))[i]):
            q = -y + (j - 1.5) * 2.4
            k.wire(
                [
                    (x + 9.6, q, 3),
                    (x + 10.8, q + 1, 2),
                    (x + 10.8, q + 3, 0),
                    (x + 9.4, q + 5, -2.4),
                    (x + 6, q + 8, -3),
                ],
                0.6,
                c,
                5,
            )
    w, h = lay.ANALOG.size
    plate = bd.outline(
        m,
        f,
        u,
        [(0, 0), (w - 4, 0), (w - 4, 8), (w, 10), (w, 128), (w - 6, 130), (w - 6, h), (2, h), (2, 128), (0, 127)],
    )
    out = [plate, f.make(m)]
    for p in out:  # page's right to the front, page's top to the left side
        geo.move(p, (50.5, 214.0, 26.0), (180, 0, 90))
    return out


def flat_cable(m, arts):
    """From the analog board to the controller, with the grey connector that grips the controller's edge."""
    ink = arts["insides"]
    k = loose(ink)
    k.box(13, 55, 7.4, "ribbongrey", 14.5, 118, 78.4)
    k.box(5, 58, 9.4, "ribbongrey", 22.4, 118, 77.4)
    k.box(5, 47, 7.4, "ribbongrey", 46.0, 105.3, 19.8)
    return [k.make("bits", m["print"]), flat(m, ink["ribbon"])]


def flat(m, rect):
    """34-way cable from the edge connector down to the header, bent only in x and z."""
    run = [
        (24.4, 82.0),
        (29, 82.4),
        (32.6, 80),
        (34, 74),
        (34.4, 58),
        (35, 42),
        (36, 31),
        (39, 25),
        (43, 23.4),
        (47.4, 23.4),
    ]
    y0, y1 = 126.6, 84.0
    loops = []
    for i, (x, z) in enumerate(run):
        a, b = run[max(i - 1, 0)], run[min(i + 1, len(run) - 1)]
        d = geo.Vector((b[0] - a[0], b[1] - a[1])).normalized()
        nx, nz = -d.y * 0.5, d.x * 0.5
        yy = (y0 + (1 - i / (len(run) - 1)) * 13, y1 + (1 - i / (len(run) - 1)) * 13)
        loops.append(
            [geo.Vector((x + s * nx, q, z + s * nz)) for q, s in ((yy[0], 1), (yy[1], 1), (yy[1], -1), (yy[0], -1))]
        )
    ob = geo.loft("bits", loops, m["print"])
    v = (rect[1] + rect[3]) / 2

    def uv(p):
        t = (y0 + 14 - p.y) / 57.0
        return (rect[0] + (rect[2] - rect[0]) * min(max(t, 0.01), 0.99), v)

    return ib.paint(ob, uv)


def motor(m, arts):
    """Speed control of the spindle motor, between the analog board and the disk chamber."""
    ink = arts["insides"]
    f, u = ib_face(ink, lay.MOTOR, "motor"), ib_face(ink, lay.MOTOR, "motor_under")
    f.parts([r for r, _ in lay.MOTOR_CHIPS])
    f.axial(lay.MOTOR_AXIAL)
    k = f.k
    f.block(14, 5, 3.6, 8, 7)
    f.block(74, 30, 6, 11, 5)
    for x, y in lay.MOTOR_TABS:
        k.box(10, 9, 4.4, "chip", x, -y + 1, 0.6)
        k.box(10, 2.4, 1.2, "silver", x, -y - 4.6, 0.6)
    w, h = lay.MOTOR.size
    a, b = lay.MOTOR_STEP
    k.wire([(4, -8, 1), (-2, -8, 3), (-7, -12, 4), (-8, -20, 3)], 0.8, "rwire", 5)
    k.wire([(4, -11, 1), (-1, -11, 3), (-5, -14, 4), (-6, -20, 3)], 0.8, "kwire", 5)
    k.box(6, 12, 5, "nylon", -7, -26, 0.5)
    out = [bd.outline(m, f, u, [(0, 0), (w, 0), (w, h), (a, h), (a, b), (0, b)], 1.2), f.make(m)]
    for p in out:
        geo.move(p, (150.8, 32.0, 36.0), (0, 0, 90))
    return out


# --- supply ----------------------------------------------------------------------------


def supply(m, arts, pa):
    ink = arts["insides"]
    (x0, x1), (y0, y1), (z0, z1) = BOX
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ob = geo.box("shut", (x1 - x0, y1 - y0, z1 - z0), (cx, cy, z0), m["zinc"], 1.0, 2)
    # field of holes in the lid
    k = loose(ink)
    for r in range(14):
        for c in range(26):
            k.at(cx - 62 + c * 4.9 + (r % 2) * 2.45, 92 + r * 4.3, z1 + 0.05)
            k.poly(
                list(
                    range(
                        k._add(
                            [(1.75 * math.cos(i * math.pi / 3), 1.75 * math.sin(i * math.pi / 3), 0) for i in range(6)]
                        ),
                        len(k.v),
                    )
                ),
                "chip",
            )
    for r in range(4):
        for c in range(27):
            k.at(cx - 64 + c * 4.9 + (r % 2) * 2.45, y0 - 0.05, 40 + r * 4.3, rx=90)
            k.poly(
                list(
                    range(
                        k._add(
                            [(1.7 * math.cos(i * math.pi / 3), 1.7 * math.sin(i * math.pi / 3), 0) for i in range(6)]
                        ),
                        len(k.v),
                    )
                ),
                "chip",
            )
    k.at()
    for i, (px, py) in enumerate(lay.CTRL_HOLES):
        x, y = lay.CTRL_AT[0] + px, lay.CTRL_AT[1] - py
        k.at(x, y, z1)
        if i in lay.CTRL_CLIPS:  # brown clip that snaps through the board
            k.tube([(4, 0), (4, 1), (2.4, 1.4), (2.4, 4), (1.5, 4.1), (1.5, 6), (2.3, 6.6), (0.8, 9)], "clip", n=10)
        else:
            k.tube([(4.6, 0), (4.6, 0.6), (2.6, 0.7), (2.6, 3.9)], "silver", n=12)
        k.at()
    for z in (32, 66):
        for x in (x0 + 5, x1 - 5):
            k.at(x, y1, z, rx=-90)
            k.tube([(2, 0), (2, 0.4), (1, 0.8)], "chip", n=8)
    # leads through the right wall, a ferrite ring, orange plug for the controller
    k.at(x1, 178, 60, ry=90)
    k.tube([(5, 0), (5, 1.6), (3.4, 2.4)], "chip", n=12)
    k.at()
    cols = ("rwire", "bwire", "wwire", "kwire", "rwire")
    for i, c in enumerate(cols):
        o = (i - 2) * 1.6
        k.wire(
            [
                (x1, 178 + o, 60),
                (x1 + 8, 177 + o, 59),
                (x1 + 16, 172 + o, 56),
                (x1 + 25, 170 + o, 60),
                (34, 176 + o, 72),
                (36, 183 + o * 2, 84),
                (33, 185.4 + o * 2.4, 87),
            ],
            0.8,
            c,
            5,
        )
    k.at(x1 + 21, 171, 58, ry=70)
    k.tube([(5.4, -5), (9.4, -5), (10, -4), (10, 4), (9.4, 5), (5.4, 5)], "chip", n=16)
    k.at()
    k.box(9, 21, 8.6, "plug", 28.8, 185.4, 82.6)
    k.box(3, 19, 5, "chip", 34, 185.4, 84.4)
    # what shows at the rear
    out = [ob, k.make("bits", m["print"]), *case.inlet(m, case.FACE_Y), *case.rocker(m, pa, case.FACE_Y)]
    out.append(label(m, arts, "volts", 44, (-140, 210, z1 + 0.12), (-1, 0, 0), (0, -1, 0)))
    out.append(label(m, arts, "astec", 42, (x0 - 0.12, 150, 66), (0, -1, 0), (0, 0, 1)))
    out.append(label(m, arts, "supply_warning", 56, (x0 - 0.12, 110, 46), (0, -1, 0), (0, 0, 1)))
    return out


# --- Seagate ST-506 ----------------------------------------------------------------------

PLAN = [(0, 36), (7, 27), (37, 0), (92, 0), (103, 3), (121, 11), (127, 20), (138, 36), (145, 60), (146, 187), (0, 187)]


def outline(pts, off=0.0):
    c = geo.Vector((73, 95))
    out = []
    for u, v in pts:
        d = geo.Vector((u, v)) - c
        d = d * (1 - off / d.length)
        out.append((DRIVE[0] + c.x + d.x, DRIVE[1] - (c.y + d.y)))
    return out[::-1]


def drive(m, arts):
    ink = arts["insides"]
    lid = geo.prism("lidplate", outline(PLAN), "z", LID - 2.2, LID, m["lid"], 0)
    slots = [
        geo.prism("s", geo.rrect(3.6, 46, 1.7, 3, DRIVE[0] + 122 + i * 7, DRIVE[1] - 150), "z", LID - 5, LID + 3, None)
        for i in range(3)
    ]
    geo.cut(lid, slots, m["lid"])
    geo.bevel(lid, 0.5, 1)
    body = geo.prism("chamber", outline(PLAN, 1.4), "z", 52, LID - 2.2, m["cast"])
    x, y = DRIVE
    geo.cut(body, [geo.box("s", (60, 70, 60), (x + 108 + 30, y - 122 - 35, 45), None, 0)], m["cast"])
    geo.bevel(body, 1.2, 2)
    out = [lid, body]
    k = loose(ink)
    # screws round the edge
    for u, v in ((8, 36), (38, 5), (90, 5), (131, 38), (138, 84), (5, 104), (6, 181), (70, 182), (104, 182)):
        ib.screw(k, x + u, y - v, LID, 3.2, 2)
    ib.screw(k, x + 104, y - 126, LID, 3.2, 2)
    k.box(8, 1.4, 0.2, "red", x + 104, y - 121.6, LID)
    # drive for the heads: stepper motor lying on its side, its arm
    k.at(x + 118, y - 154, 76, ry=90)
    k.tube([(21, -8), (21, 18), (4, 18.2), (4, 21)], "stepper", n=8)
    k.tube([(6, 20), (6, 22), (2.6, 22.2), (2.6, 24)], "yellowmet", n=14)
    k.box(5, 26, 1.2, "yellowmet", 0, 12, 21)
    k.at()
    k.box(9, 6, 12, "chip", x + 134, y - 183, 66)
    for i, c in enumerate(("rwire", "rwire", "kwire")):
        k.wire(
            [
                (x + 134, y - 186, 70 + i * 2),
                (x + 131 - i, y - 191, 64),
                (x + 120 - 4 * i, y - 192, 53),
                (x + 100, y - 190, 47),
            ],
            0.6,
            c,
            5,
        )
    # spindle motor below, with its shield
    k.at(x + 73, y - 74, 52, rx=180)
    k.tube([(46, 0), (46, 2.2), (28.5, 2.4), (28.5, 13), (26, 14), (9, 14.1), (9, 15.6)], "silver", n=28)
    k.at()
    # frame: two folded rails with holes, a bridge at each end
    for s, xr in ((1, x), (-1, x + 146)):
        rail = cheap_box((1.4, 200, 33), (xr + s * 0.7, 113, 19), m["zinc"])
        geo.cut(
            rail,
            [
                geo.box("s", (6, 58, 11), (xr, 106 if s > 0 else 120, 17), None, 0),
                *[geo.cylinder("s", 2.2, xr - 4, xr + 4, "x", None, (yy, 38), 10) for yy in (30, 75, 160, 196)],
            ],
            m["zinc"],
        )
        out.append(rail)
        for yy, ln in ((44, 62), (184, 56)):
            out.append(cheap_box((9, ln, 1.2), (xr + s * 5.2, yy, 19), m["zinc"]))
    for yy in (17, 208):
        out.append(cheap_box((143, 7, 1.4), (x + 73, yy, 50.4), m["zinc"]))
    # ground braid at the front left
    ib_ = [(x - 1.6, 28, 32), (x - 3.4, 21, 34), (x - 4.8, 18, 44), (x - 4, 20, 56)]
    k.wire(ib_, 2.2, "braid", 6)
    # white plug of the spindle motor, at the rear
    k.box(8, 15, 7, "nylon", x + 132, y - 14, 62)
    for i, c in enumerate(("rwire", "kwire")):
        k.wire(
            [
                (x + 131 + i * 3, y - 21, 65),
                (x + 132 + i * 3, y - 27, 60),
                (x + 136, y - 30, 50),
                (x + 138, y - 26, 44),
            ],
            0.8,
            c,
            5,
        )
    out.append(k.make("bits", m["print"]))
    out.append(label(m, arts, "fragile", 58, (x + 66, y - 56, LID + 0.12)))
    out.append(label(m, arts, "warning", 58, (x + 70, y - 151, LID + 0.12)))
    out.append(label(m, arts, "seagate", 62, (x + 1.2, y - 145, 77), (0, -1, 0), (0, 0, 1)))
    out.append(label(m, arts, "interrupter", 16, (x + 108.4, y - 124, 70), (0, 1, 0), (0, 0, 1)))
    return out


# --- base and rear ------------------------------------------------------------------------


def bracket(m, arts):
    """Zinc plate that stands behind the two dark ones."""
    ob = cheap_box((412, 1.1, 90), (-3, 220.1, 13.5), m["zinc"])
    cut = [
        geo.box("s", (152, 8, 70), (122, 220, 33), None, 0),
        geo.box("s", (196, 8, 40), (-102, 220, 78), None, 0),
        geo.box("s", (96, 8, 42), (-158, 220, 29), None, 0),
    ]
    geo.cut(ob, cut, m["zinc"])
    k = loose(arts["insides"])
    out = [ob]
    for x in (-205, 18, 36, 200):
        out.append(cheap_box((7, 9, 1.2), (x, 215.2, 102.3), m["zinc"]))
        ib.screw(k, x, 214, 103.5, 2.4, 1.4)
    return [*out, k.make("bits", m["print"])]


def tray(m, base):
    """Ribs and posts on the floor of the base; openings under the drive."""
    holes = [
        geo.box("s", (w, d, 8), (x, y, 8), None, 0) for x, w in ((68, 48), (147, 80)) for y, d in ((152, 40), (88, 55))
    ]
    geo.cut(base, holes, m["case"])
    out = []
    for x in (98.5, 192):
        out.append(cheap_box((3, 150, 5), (x, 118, 12.8), m["inner"]))
    for y in (56, 124, 176):
        out.append(cheap_box((150, 3, 5), (115.5, y, 12.9), m["inner"]))
    for x in (-206, -150, -95, -40, 12):
        out.append(cheap_box((2, 130, 4), (x, 150, 12.8), m["inner"]))
    for x, y in ((-200, 44), (8, 44), (-200, 212), (8, 212)):
        out.append(geo.cylinder("post", 4.4, 12.8, 21.8, "z", m["inner"], (x, y), 10))
    return [base, *out]


def rear(m, arts):
    """The two dark plates, joined behind the pillar of the cover."""
    p = case.plates(m, arts)
    return [cheap_box((34, 0.5, 54), (27, 221.0, 47.5), m["zinc"]), *p["left"], *p["right"]]


def lamp_board(m, arts):
    """What sits behind READY inside the cover, with its two loose wires."""
    k = loose(arts["insides"])
    k.box(16, 1.4, 14, "green", 172.4, 4.6, 45)
    for i, c in enumerate(("rwire", "kwire")):
        k.wire(
            [(171 + i * 3, 5.4, 52), (168 + i * 3, 9, 60), (150, 11 + i, 76), (120, 11 + i, 86), (96, 12 + i, 88)],
            0.7,
            c,
            5,
        )
    k.box(9, 5, 5, "red", 92, 12.4, 85.6)
    return [k.make("bits", m["print"])]


__all__ = [
    "analog",
    "bracket",
    "controller",
    "drive",
    "flat_cable",
    "lamp_board",
    "materials",
    "motor",
    "rear",
    "supply",
    "swatch",
    "tray",
]
