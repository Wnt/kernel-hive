"""Gateway 2000 P5-133 tower (model BATC): front moulding, drives, U-shaped cover and the front of the chassis.
Local frame: x 0 in the middle, y 0 the front plane, z 0 the desk. `T(d)` is the height of a point d mm below the top edge,
which is how the front and rear photographs were measured. Sources: gateway.sources.md.
"""

import math

import geo
import ports
from commodore import paint, plate

from machines.gateway_live import lens, mark

W, H, D = 178.0, 433.0, 417.0
FOOT = 4.5
BZ = 26.5  # depth of the front moulding
SEAMX = 69.5  # lengthwise joint in top and bottom between cover and chassis
TOP = FOOT + H


def T(d):
    return TOP - d


def rr(w, h, r, x, z, y, seg=3):
    return geo.xz(geo.rrect(w, h, r, seg, x, z), y)


def disc(r, x, z, y, n=28):
    return geo.xz(ports.circle(r, n, x, z), y)


def low_edge(x):
    """Lower edge of the control block, bowed down in the middle."""
    return T(202.0) + 2.2 * (x / 78) ** 2


def plinth(x):
    """Top of the plinth across the foot."""
    return FOOT + 21.0


def swell(x):
    """Front of the lower panel: bowed forward in the middle."""
    return 5.0 - 2.6 * (1 - (x / 50.6) ** 2)


WING = [
    (83.4, 0.0),
    (76, 0.5),
    (70, 1.2),
    (65.5, 2.3),
    (62, 4.2),
    (59, 6.8),
    (56, 9.8),
    (53.4, 12.4),
    (50.6, 13.6),
]  # x and depth; the depth is an estimate


def wing(s, prof):
    rows = [
        [geo.Vector((s * x, y, z)) for y, z in ((-1, plinth(x)), (d, plinth(x)), (d, low_edge(x)), (-1, low_edge(x)))]
        for x, d in prof
    ]
    return geo.loft("s", rows, None)


def bezel(m, arts):
    mat = m["case"]
    zc = FOOT + H / 2
    rad = [3, 6, 6, 3]
    loops = [rr(W - 2 * i, H - 2 * i, [max(r - i * 0.6, 0.6) for r in rad], 0, zc, a) for i, a in geo.edge_arc(2.2, 4)]
    loops += [rr(W, H, rad, 0, zc, BZ)]
    ob = geo.loft("bezel", loops, mat)
    geo.shade(ob, math.radians(32))
    geo.cut(ob, [geo.box("s", (W - 5, 30, H - 5), (0, 16.6 + 15, FOOT + 2.5), None, 1, 1)], mat)
    # band between the rails, sloping back above the trim bar
    a = [geo.Vector(p) for p in ((-83.4, -1, T(6.4)), (83.4, -1, T(6.4)), (83.4, -1, T(-2)), (-83.4, -1, T(-2)))]
    b = [geo.Vector(p) for p in ((-83.4, 0, T(6.4)), (83.4, 0, T(6.4)), (83.4, 0, T(-2)), (-83.4, 0, T(-2)))]
    c = [geo.Vector(p) for p in ((-78.8, 3.4, T(6.4)), (78.8, 3.4, T(6.4)), (74, 11, T(-2)), (-74, 11, T(-2)))]
    geo.cut(ob, [geo.loft("s", [a, b, c], None)], mat)
    # flank between each rail and the column of drives
    for s in (-1, 1):
        pts = [(s * 83.4, -1), (s * 83.4, 0), (s * 78.8, 4.2), (s * 78.5, 4.2), (s * 78.5, -1)]
        geo.cut(ob, [geo.prism("s", pts, "z", T(201.4), T(6.38), None)], mat)
    # one opening for the drives, and the little notches of the side strips between the bays
    geo.cut(ob, [geo.box("s", (149.6, 40, 153.9), (0, 10, T(164)), None, 0)], mat)
    for d in (9.9, 52.4, 95.8, 121.6, 164.2):
        geo.cut(ob, [geo.box("s", (3.95, 1.8, 0.9), (s * 76.8, 0, T(d) - 0.45), None, 0) for s in (-1, 1)], mat)
    # beside the lower panel: a broad, almost flat wing that falls away only close to the panel
    for s in (-1, 1):
        geo.cut(ob, [wing(s, WING)], mat)
    xs = [-50.61 + 101.22 * i / 12 for i in range(13)]
    rows = [
        [
            geo.Vector((x, y, z))
            for y, z in ((-1, plinth(x)), (swell(x), plinth(x)), (swell(x), low_edge(x)), (-1, low_edge(x)))
        ]
        for x in xs
    ]
    geo.cut(ob, [geo.loft("s", rows, None)], mat)
    pts = [(-80, 1), *((-80 + 160 * i / 12, -1.2 - 3.0 * (1 - (i / 6 - 1) ** 2)) for i in range(13)), (80, 1)]
    foot = geo.prism("plinth", pts, "z", FOOT + 1.2, plinth(0), mat, 0.7, 2)
    geo.shade(foot, math.radians(30))
    out = [ob, foot, geo.box("trim", (157.4, 3, 3.2), (0, 0.9, T(9.8)), mat, 0.5, 1)]
    # control block: buttons in dished rings, lamp holes, badge
    zb = T(180.1)
    for x in (-48.2, 48.9):
        geo.cut(
            ob,
            [
                geo.loft(
                    "s",
                    [
                        disc(10.9, x, zb, -1),
                        disc(10.9, x, zb, -0.01),
                        disc(8.6, x, zb, 1.7),
                        disc(6.7, x, zb, 2.4),
                        disc(6.7, x, zb, 12),
                    ],
                    None,
                )
            ],
            mat,
        )
        cap = geo.loft(
            "fbutton",
            [disc(4.9, x, zb, 0.9), disc(5.5, x, zb, 0.95), disc(6.1, x, zb, 1.7), disc(6.1, x, zb, 11)],
            m["button"],
            True,
            False,
        )
        geo.shade(cap, math.radians(35))
        out.append(cap)
        n = "i_reset" if x < 0 else "i_power"
        out.append(geo.decal("d_" + n, 6.0, 6.2, (x, 0.84, zb), (1, 0, 0), (0, 0, 1), m["decal"], arts[n][0]))
        out.append(geo.cylinder("fwell", 6.9, 11.5, 12.5, "y", m["void"], (x, zb), 16))
    for x, name in ((-25.9, "lamp_hd"), (26.5, "lamp_power")):
        geo.cut(
            ob,
            [
                geo.loft(
                    "s",
                    [
                        disc(4.3, x, zb, -1, 24),
                        disc(4.3, x, zb, -0.01, 24),
                        disc(3.4, x, zb, 1.0, 24),
                        disc(1.7, x, zb, 1.7, 24),
                        disc(1.7, x, zb, 9, 24),
                    ],
                    None,
                )
            ],
            mat,
        )
        out += mark(name, lens("lens", 1.6, x, zb, 4, m["led"], 5.5))
    geo.cut(ob, [geo.box("s", (30.0, 1.0, 29.9), (0.6, 0, T(198.2)), None, 0)], mat)
    out.append(plate(m, arts, "p5133", 29.6, 29.5, (0.6, 0.3, T(183.25))))
    geo.cut(ob, [geo.box("s", (23.0, 1.0, 19.1), (0.6, 2.4, plinth(0) + 13.3), None, 0)], mat)
    out.append(plate(m, arts, "gbadge", 22.6, 18.7, (0.6, 2.82, plinth(0) + 22.85)))
    x, zz = -32.7, plinth(0) + 9.6
    rect, asp = arts["pentium"]
    out.append(
        geo.wrap_decal(
            "d_pentium",
            lambda u, v: geo.Vector((x + 14.6 * u, swell(x + 14.6 * u) - 0.08, zz + 14.6 / asp * v)),
            m["decal"],
            rect,
            6,
            1,
        )
    )
    geo.shade(ob, math.radians(32))
    return out


def fillers(m):
    """What stays on the chassis when the front moulding comes off: blank covers, fillers and the notched strips beside the bays."""
    mat, out = m["case"], []
    # blank covers of the two empty bays and the fillers beside the diskette drive
    for x, w, d0, d1 in (
        (0, 148.6, 10.6, 52.0),
        (0, 148.6, 122.0, 163.5),
        (-62.1, 24.4, 96.3, 121.2),
        (62.5, 23.6, 96.3, 121.2),
    ):
        b = geo.box("blank", (w, 9, d1 - d0), (x, 4.7, T(d1)), mat, 0.7, 2)
        geo.cut(b, [geo.box("s", (w - 5, 12, d1 - d0 - 5), (x, 8.7, T(d1) + 2.5), None, 0)], mat)
        out.append(b)
    for k in (-1, 1):
        t = geo.box("bstrip", (3.0, 11, 155), (k * 77.3, 23, T(165)), mat, 0.3, 1)
        geo.cut(
            t,
            [
                geo.box("s", (5, 4, 5), (k * 77.3, 17.5, T(d) - 2.5), None, 0)
                for d in (24, 41, 66, 88, 104, 116, 136, 152)
            ],
            mat,
        )
        out.append(t)
    return out


WELL = 61.7  # depth of the hole behind the CD tray; fill_core closes it


def cd_tray(m, top):
    """The tray behind its door, and the two slides it runs on. Shut, it stands inside fill_core."""
    x0, y0, z = -0.4, 6.4, top - 10.5
    deck = geo.box("fill_tray", (125.6, 144, 4.6), (x0, y0 + 72, z - 4.6), m["tray"], 0.5, 1)
    cy = y0 + 64.0
    geo.cut(deck, [geo.cylinder("s", 60.5, z - 1.8, z + 3, "z", None, (x0, cy), 48)], m["tray"])
    geo.cut(deck, [geo.cylinder("s", 41.0, z - 2.8, z + 3, "z", None, (x0, cy), 40)], m["tray"])
    n = 16
    slot = [(x0 + 22 * math.cos(math.pi * i / n), cy - 22 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    slot = [*slot, (x0 - 22, cy + 56), (x0 + 22, cy + 56)]
    holes = [geo.cylinder("s", 7.5, z - 9, z + 3, "z", None, (x0 + s * 45, cy - 14), 16) for s in (-1, 1)]
    geo.cut(deck, [geo.prism("s", slot, "z", z - 9, z + 3, None), *holes], m["tray"])
    skirts = [geo.box("fill_tray", (1.8, 143, 6.4), (x0 + s * 61.8, y0 + 72, z - 10.6), m["tray"], 0) for s in (-1, 1)]
    slides = [geo.box("fill_slide", (1.4, 48, 3), (s * 63.9 + x0 / 2, 34, top - 21), m["socket"], 0) for s in (-1, 1)]
    # a dark ledge behind the door: through the gap under it one would see the tray, which has no baked shade
    slides.append(geo.box("fill_ledge", (129.2, 2, 1.35), (x0, 8.2, top - 22.7), m["void"], 0))
    return [deck, *skirts], slides


def cd_drive(m, arts):
    """Toshiba-style half-height CD-ROM drive round its own origin: middle of its front, y 0 the face."""
    mat = m["case"]
    w, h = 147.4, 42.0
    top = h / 2
    ob = geo.box("cdrive", (w, WELL, h), (0, WELL / 2, -h / 2), mat, 0.6, 2)
    geo.cut(ob, [geo.box("s", (w + 4, 2, 18.5), (0, 0, top - 23.0), None, 0)], mat)  # band with the tray, 1 mm back
    geo.cut(ob, [geo.box("s", (129.4, 73, 17.8), (-0.4, 33.5, top - 22.7), None, 0.3, 1)], m["void"])
    door = geo.box("cdoor", (127.6, 6, 16.4), (-0.4, 3.5, top - 22.0), mat, 0.7, 2)
    paint(door, m["caseback"], lambda f: f.normal.y > 0.9)
    paint(door, m["caseedge"], lambda f: abs(f.normal.y) < 0.1)
    tray, slides = cd_tray(m, top)
    z = top - 32.0
    holes = [geo.cylinder("s", 3.1, -2, 9, "y", None, (-57.0, z), 18), geo.box("s", (15.2, 18, 4.0), (-35.2, 6, z - 2.0), None, 0),
             geo.box("s", (4.6, 6, 2.6), (29.5, 1, z - 1.4), None, 0), geo.box("s", (13.9, 16, 6.9), (48.4, 3, z - 3.5), None, 0.3, 1),
             geo.cylinder("s", 0.75, -2, 6, "y", None, (62.4, z + 4.4), 8)]  # fmt: skip
    geo.cut(ob, holes, m["void"])
    n = 30
    ribs = [
        geo.Vector(
            (
                -35.2 + (9.3 - 0.5 * (i % 2)) * math.cos(math.pi * i / n),
                9.0 + (9.3 - 0.5 * (i % 2)) * math.sin(math.pi * i / n),
                z - 1.6,
            )
        )
        for i in range(2 * n)
    ]
    wheel = geo.loft("cwheel", [ribs, [geo.Vector((v.x, v.y, z + 1.6)) for v in ribs]], m["wheel"])
    geo.shade(wheel, math.radians(50))
    out = [ob, wheel, *slides, *mark("tray_cd", door, *tray)]
    out += mark("button_cd", geo.box("ceject", (13.3, 8, 6.3), (48.4, 3.6, z - 3.2), m["button"], 0.5, 2))
    out += mark("lamp_cd", geo.box("cled", (4.2, 2.4, 2.2), (29.5, 2.1, z - 1.2), m["led"], 0))
    ring = [(ports.circle(3.05, 18), 0.5), (ports.circle(1.9, 18), 0.5), (ports.circle(1.9, 18), 6)]
    j = geo.loft("cjack", [geo.xz(ports.at(p, -57.0, z), y) for p, y in ring], m["socket"], False, False)
    out.append(j)
    for n_, x, zz, ww, y in (
        ("disc", -50.0, top - 13.6, 12.5, 0.44),
        ("i_phones", -49.4, z, 4.6, -0.05),
        ("i_wedge", -34.6, z + 3.9, 8.8, -0.05),
        ("i_eject", 48.4, z + 5.6, 3.8, -0.05),
    ):
        rect, asp = arts[n_]
        out.append(geo.decal("d_" + n_, ww, ww / asp, (x, y, zz), (1, 0, 0), (0, 0, 1), m["decal"], rect))
        if n_ == "disc":  # moulded into the tray's door
            mark("tray_cd", out[-1])
    return out


FLAP = (2.8, 12.2 - 3.4)  # y and z of the pin the diskette flap hangs on, hidden behind the brow over the slot


def floppy(m, arts):
    """3.5 in diskette drive round its own origin. The flap closes the whole slot; pushed in, it swings up behind the front."""
    mat = m["case"]
    w, h = 98.6, 24.4
    top = h / 2
    ob = geo.box("fdrive", (w, 58, h), (0.2, 29, -h / 2), mat, 0.6, 2)
    # hollows above and under the slot that slope in to the flap, with an upright step under it; then the slot
    a = [(-15.2, -1, top - 3), (16.0, -1, top - 3), (16.0, -1, top - 20.4), (-15.2, -1, top - 20.4)]
    b = [(-15.2, 0, top - 3), (16.0, 0, top - 3), (16.0, 0, top - 20.4), (-15.2, 0, top - 20.4)]
    b2 = [(-14.9, 2.4, top - 5.8), (15.7, 2.4, top - 5.8), (15.7, 2.4, top - 18.5), (-14.9, 2.4, top - 18.5)]
    c = [(-14.4, 6, top - 5.8), (15.2, 6, top - 5.8), (15.2, 6, top - 15.6), (-14.4, 6, top - 15.6)]
    geo.cut(ob, [geo.loft("s", [[geo.Vector(p) for p in q] for q in (a, b, b2, c)], None)], mat)
    geo.cut(ob, [geo.box("s", (90.4, 8, 6.4), (0.2, 0.6, top - 12.2), None, 0.2, 1)], mat)
    geo.cut(
        ob, [geo.box("s", (90.4, 31.5, 11.1), (0.2, 20.25, top - 12.2), None, 0)], m["void"]
    )  # room for the flap and a diskette
    geo.cut(
        ob, [geo.box("s", (30.6, 2.6, 4.9), (0.4, 4.2, top - 6.0), None, 0)], m["void"]
    )  # and for its thick middle, behind the brow
    geo.cut(ob, [geo.box("s", (30.6, 31.5, 2.0), (0.4, 20.25, top - 13.35), None, 0)], m["void"])
    geo.cut(ob, [geo.box("s", (12.7, 16, 5.6), (31.8, 3, top - 22.3), None, 0.3, 1)], m["void"])
    geo.cut(ob, [geo.box("s", (5.6, 5, 1.9), (-24.4, 1, top - 20.9), None, 0)], m["void"])
    flap = [geo.box("fflap", (90.3, 0.85, 6.2), (0.2, 5.1, top - 12.12), mat, 0)]
    flap.append(geo.box("flid", (29.4, 2.6, 7.1), (0.4, 3.9, top - 13.1), mat, 0.3, 1))
    flap += [geo.box("fcatch", (2.2, 3.7, 4.0), (x, 3.15, top - 10.5), mat, 0.4, 1) for x in (-35.6, 36.4)]
    out = [ob, *mark("flap_fd0", *flap)]
    out += mark("button_fd0", geo.box("feject", (12.1, 8, 5.0), (31.8, 3.4, top - 22.0), m["button"], 0.4, 2))
    out += mark("lamp_fd0", geo.box("fled", (5.3, 2.4, 1.65), (-24.4, 1.7, top - 20.78), m["led"], 0))
    # behind the flap: rails that a diskette slides between, and the lid of its carriage
    out += [geo.box("fill_guide", (2.6, 20, 1.4), (0.2 + s * 43.8, 25, top - 7.4), m["socket"], 0) for s in (-1, 1)]
    out.append(geo.box("fill_guide", (76, 18, 0.8), (0.2, 26, top - 6.0), m["psu"], 0))
    return out


CD_AT, FD_AT = (-0.4, 0.2, T(74.6)), (0.2, 0.6, T(108.7))
FLAP_AT = (FD_AT[0], FD_AT[1] + FLAP[0], FD_AT[2] + FLAP[1])


def drives(m, arts):
    cd, fd = cd_drive(m, arts), floppy(m, arts)
    for o in cd:
        geo.move(o, CD_AT)
    for o in fd:
        geo.move(o, FD_AT)
    return cd + fd


def bend(x0, x1, y, inset=0.0, r=3.0, right=False):
    """C-shaped section from x0 round the far side and back: outside line, `inset` mm in."""
    t, b, s = TOP - 0.4 - inset, FOOT + 0.4 + inset, x1 - (inset if x1 > 0 else -inset)
    k = 1 if x1 > 0 else -1
    q = max(r - inset, 0.3)
    pts = [(x0, t)]
    for i in range(4):
        a = math.pi / 2 * i / 3
        pts.append((s - k * q * (1 - math.sin(a)), t - q * (1 - math.cos(a))))
    for i in range(4):
        a = math.pi / 2 * i / 3
        pts.append((s - k * q * (1 - math.cos(a)), b + q * (1 - math.sin(a))))
    return [*pts, (x0, b)]


def shell(name, x0, x1, y0, y1, mat, lower=0.0, t=1.0):
    pts = bend(x0, x1, 0, lower) + bend(x0, x1, 0, lower + t)[::-1]
    ob = geo.prism(name, pts, "y", y0, y1, mat)
    geo.shade(ob, math.radians(32))
    return ob


def feet(m, x):
    """Clip-on bumpers on the long edges of one side, top and bottom, front and rear."""
    out, k = [], (1 if x > 0 else -1)
    for y0 in (BZ + 13, D - 39.7):
        for z, up in ((TOP - 0.4, 1), (FOOT + 0.4, -1)):
            pts = [
                (x + k * 0.5, z - up * 10),
                (x + k * 3.6, z - up * 9.4),
                (x + k * 4.2, z - up * 1),
                (x + k * 2.6, z + up * 3.2),
                (x - k * 1.6, z + up * 4.4),
                (x - k * 8.6, z + up * 3.7),
                (x - k * 9.4, z + up * 0.2),
                (x - k * 0.6, z - up * 0.6),
            ]
            ob = geo.prism("bumper", pts, "y", y0, y0 + 27, m["case"], 0.8, 1)
            geo.shade(ob, math.radians(35))
            out.append(ob)
    return out


def cover(m):
    """U-shaped sheet cover: top, the side to the left of the front, bottom, and its flange over the rear."""
    c = m["paint"]
    out = [shell("cover", SEAMX, -W / 2, BZ + 1.5, D, c)]
    w = 12.0
    pts = bend(SEAMX, -W / 2, 0, 0.2) + bend(SEAMX, -W / 2, 0, w, 0.3)[::-1]
    fl = geo.prism("flange", pts, "y", D - 1.0, D + 0.05, c)
    tool = [geo.cylinder("s", 5.6, D - 3, D + 3, "y", None, (89 - x, T(425.0)), 20) for x in (39.2, 102.4)]
    geo.cut(fl, tool, c)
    out.append(fl)
    for z, s in ((T(0), 1), (T(H), -1)):  # mitred corners of the flange
        a, b = geo.Vector((-W / 2 + 1.2, D + 0.1, z - s * 1.4)), geo.Vector((-W / 2 + 11.6, D + 0.1, z - s * 11.8))
        n = geo.Vector((b.z - a.z, 0, a.x - b.x)).normalized() * 0.25
        out.append(geo.face("mitre", [a + n, b + n, b - n, a - n], (0, 1, 0), m["dark"]))
    return out + feet(m, -W / 2)


def chassis(m, arts):
    """The side the chassis keeps, the collar behind the front moulding and the perforated front plate."""
    c = m["paint"]
    out = [shell("side", SEAMX + 0.5, W / 2, BZ + 1.5, D - 0.4, c, 0.15)]
    ring = [
        rr(W - 2 * i, H - 2 * i, 2.5, 0, FOOT + H / 2, y, 2)
        for i, y in ((1.6, BZ + 12), (1.6, BZ - 5), (2.8, BZ - 5), (2.8, BZ + 12))
    ]
    hood = [geo.xz([(-75.6, T(165)), (75.6, T(165)), (75.6, T(9.6)), (-75.6, T(9.6))], y) for y in (17.5, BZ + 3)]
    out.append(geo.loft("shroud", hood, m["void"], False, False))
    out.append(geo.loft("collar", ring, m["chassis"], False, False, True))
    pl = geo.box("cfront", (W - 6, 1.0, H - 6), (0, BZ + 3, FOOT + 3), m["chassis"], 0)
    geo.cut(pl, [geo.box("s", (152, 6, 157), (0, BZ + 3, T(165.6)), None, 0)], m["chassis"])
    out.append(pl)
    # front plate as in B 01: a field of holes above, a raised grille below it to the right, lamps, switch stem, slots
    y = BZ + 2.42

    def field(name, w, x, d, yy):
        rect, asp = arts[name]
        return geo.decal("d_" + name, w, w / asp, (x, yy, T(d)), (1, 0, 0), (0, 0, 1), m["decal"], rect)

    out.append(field("fp_up", 94.5, 0, 224, y))
    grille = geo.box("grille", (78, 2.4, 123), (3.9, y - 0.8, T(410)), m["chassis"], 1.6, 2)
    out += [grille, field("fp_low", 75.6, 3.9, 348.5, y - 2.08), field("fp_side", 25.2, 54.3, 348.5, y)]
    for x, d, w, h, c in (
        (-68, 224, 3.4, 22, "void"),
        (66, 218, 3.4, 22, "void"),
        (-64, 385, 20, 3, "void"),
        (76, 384, 17, 3, "void"),
        (-35, 177, 2.4, 10, "void"),
        (10, 180, 3.0, 10, "void"),
    ):
        out.append(geo.box("fslot", (w, 0.3, h), (x, y - 0.05, T(d) - h / 2), m[c], 0))
    for x in (-24.6, 28.4):
        out.append(geo.cylinder("flamp", 2.4, y - 3, y + 0.5, "y", m["green"], (x, T(174)), 12, 0.6))
    out.append(geo.box("fstem", (6, 9, 6), (49, y - 4, T(174) - 3), m["button"], 0.6, 1))
    for x, d in ((-58, 210), (-2, 262), (-1, 171)):
        out.append(geo.cylinder("fscrew", 3.4, y - 2, y + 0.5, "y", m["steel"], (x, T(d)), 12, 0.7))
    return out + feet(m, W / 2)


def far(mat):
    zc = FOOT + H / 2
    a = geo.loft("f", [rr(W - 2 * i, H - 2 * i, 3, 0, zc, y, 1) for i, y in ((1.4, 0), (0, 1.6), (0, D))], mat)
    for s in (-1, 1):
        geo.cut(a, [wing(s, [(83.4, 0.0), (66, 1.8), (57, 8.8), (50.6, 13.6)])], mat)
    geo.cut(a, [geo.box("s", (107, 18, 301), (14.15, D, T(415)), None, 0)], mat)
    out = [a]
    for x in (-W / 2, W / 2):
        k = 1 if x > 0 else -1
        for y0 in (BZ + 13, D - 39.7):
            for z in (TOP - 9,):
                out.append(geo.box("f", (12, 27, 13), (x - k * 2, y0 + 13.5, z), mat, 0))
    return out
