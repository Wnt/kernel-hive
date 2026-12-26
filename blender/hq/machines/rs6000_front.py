"""IBM 7020-40P, everything the visitor sees from the front: plastic bezel, drop-down door, sheet cover,
drive fronts. Unit frame: x 0 is the middle, y 0 the front face, z 0 the desk; millimetres.

The outside is 454.7 wide, 447 deep and 124 high (IBM brochure G326-0504-00, 17.9 x 17.6 x 4.9 in; its
"464 mm" does not match its own 17.9 in, and the photos give 450-455). Everything else is scaled off two
front photos and one with the door open, each solved for its camera.
"""

import math

import geo
import pipeline as pl
import ports

from machines import rs6000_live as live

W, H, D = 454.7, 124.0, 447.0
W2 = W / 2
SEAM = 49.0  # bezel to sheet cover
Z0 = 3.2  # lower edge of the bezel
XL, XR = -93.1, 217.3  # the door bay
BACK = 23.0  # front of the inner bezel, behind the door
SPLIT = 53.4  # lower edge of the upright part of the door
T = 2.8  # plastic
PITCH, HOLE = 9.24, 5.5
HINGE = (0, 3.0, 10.0)
FLOPPY = (-82.5, 23.5, 55.7, 110.4)  # openings: x0, x1, z0, z1
CDROM = (39.0, 192.8, 35.5, 109.4)


def block(x0, x1, y0, y1, z0, z1, mat=None, r=0.0, seg=2, name="b"):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def holes(x0, z0, nx, nz, y0, y1, dx=PITCH, lean=0.0):
    """Cutters of a grille of rounded squares; (x0, z0) is the middle of the top left hole."""
    out = []
    for j in range(nz):
        for i in range(nx):
            z = z0 - j * PITCH
            out.append(
                geo.prism("h", geo.rrect(HOLE, HOLE, 0.35, 1, x0 + i * dx, z), "y", y0 + lean * z, y1 + lean * z, None)
            )
    return out


def front_plate(m, pts, y, mat, rect, size, x, z, name="fp"):
    """Flat print that looks to the front."""
    ob = geo.face(name, [(px + x, y, pz + z) for px, pz in pts], (0, -1, 0), m[mat])
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = rect
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 + (c.x - x) / size[0]), v0 + (v1 - v0) * (0.5 + (c.z - z) / size[1]))
    return ob


def bezel(m, arts):
    b = geo.loft("bezel", [geo.xz(geo.rrect(W - 2 * i, H - Z0 - 2 * i, 2.4, 4, 0, (H + Z0) / 2), y) for i, y in
                           [*((a, d) for a, d in geo.edge_arc(1.6, 3)), (0, SEAM)]], m["case"])  # fmt: skip
    # hollow: left compartment, right column, then the room behind the inner bezel
    x = W2 - T
    geo.cut(b, [block(-x, XL - T, T, 60, Z0 + T, H - T), block(XR + T, x, T, 60, Z0 + T, H - T)])
    geo.cut(b, [block(-x + 0.01, x - 0.01, BACK + T, 60, Z0 + T + 0.01, H - T - 0.01)])
    # the door bay with the stepped lip over it
    lip = [
        (-5, -5),
        (BACK, -5),
        (BACK, 115.6),
        (8.4, 115.6),
        (7.6, 116.4),
        (7.6, 120.4),
        (10.4, 120.4),
        (10.4, 122.2),
        (12.7, 122.2),
        (12.7, 130),
        (-5, 130),
    ]
    geo.cut(b, [geo.prism("bay", lip, "x", XL, XR, None)])
    # on top: a shelf behind the door that ends in a ledge, and the two seams back to the cover
    geo.cut(b, [block(XL + 0.6, XR - 0.6, 12.0, 16.2, H - 1.4, H + 1)])
    geo.cut(
        b,
        [
            block(XL - 0.1, XL + 0.5, 10.0, SEAM + 1, H - 1.0, H + 1),
            block(XR - 0.5, XR + 0.1, 10.0, SEAM + 1, H - 1.0, H + 1),
        ],
    )
    geo.cut(b, holes(-211.2, 50.0, 12, 5, -1, T + 1, 9.2))
    # the holes are deeper than the wall: in F4 their lower side fills almost half of each
    thick = block(-217.5, -103.5, T - 0.01, T + 1.3, 6.4, 56.4, m["case"], 0, 1, "grilleback")
    geo.cut(thick, holes(-211.2, 50.0, 12, 5, T - 1, T + 3, 9.2))
    geo.cut(
        b, [geo.prism("led", geo.rrect(2.4, 5.4, 0.3, 1, lx, 104.7), "y", -1, T + 1, None) for lx in (-131.9, -122.9)]
    )
    geo.cut(b, [block(a, c, BACK - 1, BACK + T + 1, e, f) for a, c, e, f in (FLOPPY, CDROM)])
    # vents of the inner bezel: 17 columns, one more than in the door
    geo.cut(b, holes(42.3, 20.0, 17, 2, BACK - 1, BACK + T + 1, 9.14))
    # shallow field round the power switch, and the switch opening
    geo.cut(b, [block(194.6, XR + 0.01, BACK - 1, BACK + 0.7, 71.5, 110.0)])
    geo.cut(b, [block(199.6, 216.6, BACK, BACK + T + 1, 75.3, 93.0)])
    # clip notches in both walls of the bay
    geo.cut(
        b,
        [
            block(XL - T - 1, XL + 0.5, 11.5, BACK - 0.4, 70.6, 73.0),
            block(XR - 0.5, XR + T + 1, 11.5, BACK - 0.4, 70.6, 73.0),
        ],
        m["void"],
    )
    out = [b, thick]
    sw = geo.box("switch", (15.9, 10, 16.7), (208.1, BACK + 3.2, 75.8), m["white"], 0.7, 2)
    geo.cut(sw, [geo.cylinder("c", 6.2, BACK - 4, BACK - 1.3, "y", None, (208.1, 84.2), 20)])
    out.append(sw)
    d, up, right = m["decal"], (0, 0, 1), (1, 0, 0)
    for n, px, y, pz, h in (
        ("i_power", -142.5, -0.05, 104.7, 5.6),
        ("i_disk", -112.8, -0.05, 104.7, 6.0),
        ("i_onoff", 209.5, BACK + 0.65, 101.6, 5.6),
    ):
        rect, asp = arts[n]
        out.append(geo.decal("d_" + n, h * asp, h, (px, y, pz), right, up, d, rect))
    out.append(
        front_plate(m, geo.rrect(29, 6.6, 0.3, 1), BACK - 0.08, "print", arts["flabel"][0], (29, 6.6), -72.7, 24.7)
    )
    # dark backs behind the grilles, slits and corner holes; they belong to the bezel, so the holes stay dark
    # while it is in place even without the fill_ parts (ESTIMATE: stands for the shade inside)
    v = m["void"]
    out += [
        block(-222, XL - T - 0.6, 5.0, 5.8, Z0 + T + 0.1, 62, v, 0, 1, "backing"),
        block(XL + 0.6, XR - 0.6, 26.6, 27.4, Z0 + T + 0.1, 30, v, 0, 1, "backing"),
    ]
    out += [
        block(XL - T - 0.9, XL - T - 0.2, 9, BACK + T, 67, 77, v, 0, 1, "backing"),
        block(XR + T + 0.2, XR + T + 0.9, 9, BACK + T, 67, 77, v, 0, 1, "backing"),
    ]
    # end stops of the label, and the square holes at the lower corners of the bay
    out += [
        block(px - 0.35, px + 0.35, BACK - 0.7, BACK + 0.3, 21.0, 28.4, m["case"], 0, 1, "stop")
        for px in (-87.8, -57.6)
    ]
    geo.cut(
        b,
        [
            block(-92.2, -89.0, BACK - 1, BACK + T + 1, 8.8, 13.2),
            block(212.6, 215.8, BACK - 1, BACK + T + 1, 8.8, 13.2),
        ],
    )
    return out


def lamps(m):
    """The two status lamps behind their slots, dark: power on the left, hard disk on the right."""
    out = []
    for name, x in (("lamp_power", -131.9), ("lamp_hd", -122.9)):
        out += live.tag(name, block(x - 1.6, x + 1.6, 1.4, 3.6, 101.4, 108.0, m["lampoff"], 0.2, 1, "lamp"))
    return out


def door(m, arts):
    """Drop-down door, one tray-shaped moulding: upright face, a set-back sloping skirt with 2 x 16 holes,
    and flanges all round."""
    c, x0, x1 = m["case"], XL + 0.4, XR - 0.4
    top, y1, z1 = H, 11.9, 119.6
    lean = -6.4 / (SPLIT - 10.4)  # the skirt comes forward towards the bottom
    sy = lambda z: 0.2 - lean * (z - 10.4)  # noqa: E731
    r = [(1.4 - 1.4 * math.sin(a), top - 1.4 + 1.4 * math.cos(a)) for a in (math.radians(q) for q in (0, 30, 60, 90))]
    upper = [
        (y1, top),
        *r,
        (0, SPLIT + 0.6),
        (0.6, SPLIT),
        (sy(SPLIT) + 2.6, SPLIT),
        (sy(SPLIT) + 2.6, SPLIT + 2.6),
        (2.6, SPLIT + 2.6),
        (2.6, z1),
        (9.9, z1),
        (9.9, 122.7),
        (y1, 122.7),
    ]
    a = geo.prism("door", upper, "x", x0, x1, c)
    lower = [
        (sy(SPLIT) + 0.01, SPLIT + 0.4),
        (sy(10.4), 10.4),
        (2.7, 3.9),
        (10.5, 3.9),
        (10.5, 6.4),
        (4.3, 6.4),
        (2.9, 10.8),
        (sy(SPLIT) + 2.6, SPLIT + 0.4),
    ]
    s = geo.prism("skirt", lower, "x", x0, XR - 3.6, c)
    geo.cut(s, holes(51.6, 35.9, 16, 2, sy(0) - 1.5, sy(0) + 4.0, 9.1, -lean))
    geo.cut(a, [geo.prism("notch", geo.rrect(24, 3.4, 0.8, 2, 62.0, 7.6), "z", H - 1.2, H + 1, None)])
    # the ledge between the two has a row of 28 square holes that open downwards
    ledge = [block(188.1 - 9.1 * i - 2.7, 188.1 - 9.1 * i + 2.7, 2.9, 6.3, SPLIT - 1, SPLIT + 4) for i in range(28)]
    geo.cut(a, ledge)
    out = [a, s]
    out += [block(px - 0.6, px + 0.6, 4.4, 10.4, 6.2, 9.4, c, 0, 1, "rib") for px in (-80, 58, 200)]
    ring = [
        geo.xz(ports.at(ports.circle(r, 18), 184.2, 97.0), y)
        for r, y in ((3.6, 2.4), (3.2, 3.8), (2.1, 3.8), (2.1, 2.9))
    ]
    out += [
        geo.loft("pivot", ring, c, False, False),
        geo.face("pivothole", [(184.2 + p, 2.95, 97 + q) for p, q in ports.circle(2.1, 18)], (0, 1, 0), m["dark"]),
    ]
    side = [
        (1.0, z1 + 0.5),
        (1.0, SPLIT + 1),
        (sy(SPLIT) + 1, SPLIT),
        (1.5, 10.6),
        (4.0, 5.0),
        (9.5, 5.0),
        (9.5, z1 + 0.5),
    ]
    out.append(geo.prism("flange", side, "x", x0 + 0.05, x0 + 2.4, c))
    out.append(
        geo.prism(
            "flange",
            [(1.0, z1 + 0.5), (1.0, SPLIT + 1), (9.5, SPLIT + 1), (9.5, z1 + 0.5)],
            "x",
            x1 - 2.4,
            x1 - 0.05,
            c,
        )
    )
    out.append(
        geo.prism(
            "flange",
            [(sy(SPLIT) + 1, SPLIT + 1), (1.5, 10.6), (4.0, 5.0), (9.5, 5.0), (9.5, SPLIT + 1)],
            "x",
            XR - 6.0,
            XR - 3.65,
            c,
        )
    )
    # the shade seen through the holes of the shut door: one face without a back, so nothing covers the holes when it lies open
    out.append(
        geo.face("doorshade", [(45, 6.0, 20), (194, 6.0, 20), (194, 6.0, 42), (45, 6.0, 42)], (0, -1, 0), m["shadow"])
    )
    # badge: a thin convex capsule 30.2 x 21.3
    bx, bz = 184.2, 97.0

    def cap(k):
        return geo.rrect(30.2 - 2 * k, 21.3 - 2 * k, 10.6 - k, 9)

    out.append(
        geo.loft(
            "badge",
            [geo.xz(ports.at(cap(k), bx, bz), y) for k, y in ((0, 0.3), (0, -0.55), (0.35, -0.9))],
            m["badge"],
            False,
            False,
        )
    )
    out.append(front_plate(m, cap(0.35), -0.9, "print", arts["badge"][0], (30.2, 21.3), bx, bz, "badgeface"))
    rect, asp = arts["ppc"]
    w = 54.0
    out.append(
        geo.decal("ppc", w, w / asp, (-46.9, -0.12, 97.9), (0.9996, 0, 0.0297), (-0.0297, 0, 0.9996), m["decal"], rect)
    )
    return out


def cover(m):
    """Painted steel cover: top and two sides, 1.2 mm, with a rolled 3 mm edge at the rear."""
    z0, r = 5.2, 2.6

    def u(o, t):  # outline o inside the outer face, wall t
        w, h = W2 - o, H - o

        def arc(w, h, r, way):
            q = [
                (w - r + r * math.cos(math.radians(a)), h - r + r * math.sin(math.radians(a)))
                for a in (0, 22.5, 45, 67.5, 90)
            ]
            q += [(-x, z) for x, z in reversed(q)]
            return q if way else q[::-1]

        return [(w, z0), *arc(w, h, r, 1), (-w, z0), (-w + t, z0), *arc(w - t, h - t, max(r - t, 0.5), 0), (w - t, z0)]

    a = geo.prism("cover", u(0, 1.2), "y", SEAM + 0.5, D - 3.4, m["paint"])
    st = [(0.0, D - 3.4), (0, D - 1.2), (0.35, D - 0.35), (1.1, D)]
    rim = geo.loft("rim", [geo.xz(u(k, 3.0 - 2 * k), y) for k, y in st], m["paint"], True, True)
    return [a, rim]


def drives(m, arts):
    """Diskette drive, CD-ROM drive and the two blank fronts; they stay on the chassis when the case comes off."""
    g, y = m["drive"], BACK - 0.6
    x0, x1, z0, z1 = FLOPPY
    out = [block(x0 + 0.8, x1 - 0.8, y, 52, z0 + 0.8, 83.6, g, 0.8, 2, "blank35")]
    f = block(x0 + 0.8, x1 - 0.8, y, 52, 84.6, z1 - 0.9, g, 0.8, 2, "floppy")

    def X(px):  # noqa: N802 - pixels of the open-door photo, squared up
        return x0 + (px - 78) * 0.1762

    def Z(py):  # noqa: N802
        return 110.0 - (py - 165) * 0.186

    # raised-edge field with its hump, the disk slot inside it, and the finger hollow
    hump = [(X(118), Z(214)), (X(118), Z(191)), (X(286), Z(191)), (X(300), Z(178)), (X(462), Z(178)), (X(470), Z(196)), (X(650), Z(200)), (X(650), Z(222)),
            (X(550), Z(222)), (X(532), Z(212)), (X(300), Z(212)), (X(286), Z(217)), (X(196), Z(217)), (X(190), Z(214))]  # fmt: skip
    out += live.flap(m, f, hump, y)
    geo.cut(
        f,
        [
            geo.hull(
                "c",
                [
                    (X(294), y - 1, Z(282)),
                    (X(467), y - 1, Z(282)),
                    (X(467), y + 0.3, Z(282)),
                    (X(294), y + 0.3, Z(282)),
                ],
                [
                    (X(306), y - 1, Z(227)),
                    (X(464), y - 1, Z(227)),
                    (X(464), y + 5.5, Z(227)),
                    (X(306), y + 5.5, Z(227)),
                ],
                None,
            )
        ],
    )
    geo.cut(f, [block(X(182), X(210), y - 1, y + 1.4, Z(272), Z(263))], m["void"])
    out += live.lens(m, "fdlamp", "lamp_fd0", (X(182), X(210), Z(272), Z(263)), y + 0.5, y + 1.5)
    geo.cut(f, [block(X(505), X(582), y - 1, y + 3.8, Z(292), Z(262))])
    out += [f, *live.tag("button_fd0", block(X(507), X(580), y - 0.9, y + 1.9, Z(290.5), Z(263.5), g, 0.4, 1, "eject"))]
    # CD-ROM drive over a deep blank, as in the video of the 1U0; its whole front is the drawer's
    x0, x1, z0, z1 = CDROM
    out.append(block(x0 + 0.8, x1 - 0.8, y, 52, z0 + 0.8, 83.3, g, 0.8, 2, "blank525"))
    out += [
        block(x0 + 0.8, 44.0, y + 1.0, 52, 84.2, z1 - 0.9, g, 0.4, 1, "filler"),
        block(188.6, x1 - 0.8, y + 1.0, 52, 84.2, z1 - 0.9, g, 0.4, 1, "filler"),
    ]
    y -= 1.5  # it stands proud of the blank below
    x0, x1, z0, z1 = live.FACE
    d = block(x0, x1, y, y + 3.5, z0, z1, g, 0.6, 2, "cdrom")
    drawer, still = live.drawer(m, d, y)
    geo.cut(d, [block(89.8, 105.5, y - 1, y + 7, 89.8, 94.4), geo.cylinder("c", 0.8, y - 1, y + 6, "y", None, (177.7, 101.1), 10),
                geo.cylinder("c", 3.0, y - 1, y + 5, "y", None, (73.7, 92.1), 18)], m["void"])  # fmt: skip
    geo.cut(d, [block(155.7, 170.8, y - 1, y + 2, 90.2, 94.3)])
    out += still
    drawer += [d, block(156.0, 170.5, y - 0.7, y + 3, 90.5, 94.0, g, 0.4, 1, "cdeject")]
    c = ports.circle
    drawer.append(
        geo.loft(
            "cdjack",
            [
                geo.xz(ports.at(c(r, 18), 73.7, 92.1), y + e)
                for r, e in ((2.95, 0.4), (2.95, -0.3), (1.9, -0.3), (1.8, 4.5))
            ],
            m["nickel"],
            False,
            False,
        )
    )
    drawer.append(geo.face("cdjackend", [(73.7 + p, y + 0.6, 92.1 + q) for p, q in c(1.9, 18)], (0, -1, 0), m["void"]))
    wheel = geo.cylinder("volume", 8.6, 91.2, 93.0, "z", m["fan"], (97.6, y + 8.3), 40)
    geo.cut(
        wheel,
        [
            block(
                97.6 + 8.6 * math.sin(a) - 0.25,
                97.6 + 8.6 * math.sin(a) + 0.25,
                y - 1,
                y + 8.8 - 8.1 * math.cos(a),
                90,
                94,
            )
            for a in (-0.75, -0.55, -0.35, -0.15, 0.05, 0.25, 0.45, 0.65)
        ],
        m["dark"],
    )
    drawer.append(wheel)
    for n, px, pz, h in (("i_phones2", 74.0, 98.0, 3.6), ("i_eject", 163.2, 97.4, 2.4)):
        rect, asp = arts[n]
        drawer.append(geo.decal("d_" + n, h * asp, h, (px, y - 0.05, pz), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out + live.tag("tray_cd", *drawer)
