"""Front moulding, bays and blue steel cover of the BeBox. Origin: middle of the front at desk level, the pillar noses at y 0."""

import math

import geo
import ports
from machines.ultra20 import ports as up

from machines.bebox import art as art_be
from machines.bebox import live

W2, H, TOP, D = 105.0, 398.0, 388.0, 461.0
BX, BY, BZ0, BZ1 = 74.2, 8.5, 190.7, 367.5  # bay block: half width, face, bottom, top
SX, SY = 99.5, 43.5  # steel cover: half width, front edge
RIB0 = 9.0
LED_Z, LED_L = 100.0, 150.0
CD_AT, FD_AT = (0, BY - 0.2, 238.2), (1.1, BY + 0.2, 210.1)  # frames of the two drives
# right pillar in plan, from the comb round the nose to the ribs
NOSE = [(100, 19.4), (104.3, 18.6), (105, 16.8), (105, 11.5), (104.2, 7.6), (102.2, 4.2), (99.2, 1.7), (95.6, 0.3), (91.5, 0), (87.4, 0.4), (83.6, 1.4),
        (80.2, 3.1), (77.6, 5.2), (75.2, 8.0), (62, 33)]  # fmt: skip
CAP_END = [
    (58.2, 40.2),
    (57.6, 45.0),
    (59.6, 50.0),
    (64.0, 53.8),
    (69.6, 55.4),
    (75.0, 54.4),
    (79.4, 51.2),
    (99.6, 21.4),
    (103.6, 16.0),
    (105, 11.5),
]  # rounded rear end of the top cap
FACE = ((62 - 75.2) / 28.27, 25 / 28.27)  # along the slanted inner face, front to back


def offset(path, t):
    """Open 2D path moved to its left by t, corners mitred."""
    out = []
    for i, p in enumerate(path):
        n = []
        for a, b in ((path[i - 1], p) if i else None, (p, path[i + 1]) if i + 1 < len(path) else None) if 0 < i < len(path) - 1 else (
            ((p, path[1]),) if i == 0 else ((path[-2], p),)):  # fmt: skip
            dx, dy = b[0] - a[0], b[1] - a[1]
            ln = math.hypot(dx, dy)
            n.append((-dy / ln, dx / ln))
        mx, my = sum(q[0] for q in n) / len(n), sum(q[1] for q in n) / len(n)
        k = t / (mx * mx + my * my)
        out.append((p[0] + mx * k, p[1] + my * k))
    return out


def mirror(pts):
    return [(-x, y) for x, y in reversed(pts)]


def band(name, outer, inner, z0, z1, mat):
    """Wall between two plan paths of equal length."""
    return geo.prism(name, [*outer, *reversed(inner)], "z", z0, z1, mat)


def arc_y(x):
    return 21.0 + 12.0 * (x / 62.0) ** 2


def ribs():
    """Zigzag of 11 peaks on the bowed panel, left to right: (outer, inner)."""
    out = [(-62.0, 33.0)]
    for i in range(-5, 6):
        x = 10.5 * i
        out += [(x - 5.25, arc_y(x - 5.25) + 1.2), (x, arc_y(x) - 1.8)]
    out += [(57.75, arc_y(57.75) + 1.2), (62.0, 33.0)]
    return out, [(x, arc_y(x) + 4.0) for x, _ in out]


def pillar(m, s):
    """One pillar: shell with the load-bar slot, foot cap, top cap, comb. s = 1 is the +X one."""
    c = m["cream"]
    out, inn = NOSE, offset(NOSE, -2.5)
    if (inn[7][1] - out[7][1]) < 0:
        inn = offset(NOSE, 2.5)
    shell = band("pillar", out, inn, 10.2, TOP - 0.3, c)
    lx, ly = 74.6 - 0.2, 9.4
    fx, fy = FACE
    nx, ny = -fy, fx  # out of the face
    q = [(lx + fx * a + nx * b, ly + fy * a + ny * b) for a, b in ((-0.5, 2.0), (4.9, 2.0), (4.9, -6), (-0.5, -6))]
    geo.cut(shell, [geo.prism("slot", q, "z", LED_Z - LED_L / 2, LED_Z + LED_L / 2, None)])
    parts = [shell]
    plan = [*NOSE[:-1], (62, 33), (66, 36), (97, 24)]
    foot = [(k, z) for k, z in ((0, 9.9), (0, 5.0), (0.9, 3.1), (3.0, 2.0))]
    cx, cy = 88.0, 15.0
    parts.append(
        geo.loft(
            "foot", [geo.xy([(x + (cx - x) * k / 20, y + (cy - y) * k / 20) for x, y in plan], z) for k, z in foot], c
        )
    )
    # top cap: a stadium lying along the slanted face, reaching back over the steel cover
    plan = [*reversed(CAP_END), *reversed(NOSE[4:-1])]
    st = lambda d: up.grow(plan, -d)  # noqa: E731
    prof = [(0.5, TOP + 0.1), (0.5, TOP + 0.6), (0, TOP + 0.7), (0, H - 3), (0.5, H - 1.4), (1.6, H - 0.4), (3.2, H)]
    parts.append(geo.loft("cap", [geo.xy(st(d), z) for d, z in prof], c))
    # comb: 62 slots, 63 teeth
    parts.append(geo.box("comb", (2.0, 2.5, TOP - 11), (99.0, 20.4, 10.6), c, 0))
    for i in range(63):
        z = 386.52 - 6.05 * i
        parts.append(geo.box("tooth", (3.2, 24.0, 2.7), (98.2, 31.9, z - 1.35), c, 0.0))
    parts.append(geo.box("fill_comb", (1.0, 26.0, TOP - 13), (93.5, 32.5, 11.5), m["void"], 0))
    parts.append(geo.box("fill_comb", (4.8, 0.8, TOP - 13), (95.9, 45.2, 11.5), m["void"], 0))
    if s < 0:
        for p in parts:
            p.data.transform(geo.Matrix.Diagonal((-1, 1, 1, 1)))
            p.data.flip_normals()
    return parts


def led_strips(m):
    """Clear strips of the two load bars; they come off with the front."""
    fx, fy = FACE
    return live.bars(m, ((74.4 + fx * 2.2, 9.4 + fy * 2.2), FACE), 5.36, LED_Z, LED_L)


def bezel(m, arts):
    """The light front moulding with its bay frame and blanks: comes off with the cover."""
    out = pillar(m, 1) + pillar(m, -1)
    o, i = ribs()
    out += [band("ribs", o, i, RIB0, BZ0 - 0.3, m["cream"]), band("ribs", o, i, BZ1 + 0.3, TOP - 0.4, m["cream"])]
    # blue bay frame: shelves above and below that follow the slanted pillar faces
    shelf = [(-BX, BY + 0.6), (BX, BY + 0.6), (62.6, 33), (-62.6, 33)]
    out += [
        geo.prism("bayframe", shelf, "z", BZ1 - 2.2, BZ1, m["navy"], 0.4, 1),
        geo.prism("bayframe", shelf, "z", BZ0, BZ0 + 2.2, m["navy"], 0.4, 1),
    ]
    for s in (-1, 1):
        side = [(s * BX, BY + 2.6), (s * (BX - 2), BY + 2.6), (s * 60.6, 33), (s * 62.6, 33)]
        out.append(geo.prism("bayside", side, "z", BZ0 + 2.3, BZ1 - 2.3, m["navy"]))
    for o in out:  # their hidden inner faces would stand in the way of the CD tray
        if o.name.split(".")[0] in ("bayside", "pillar"):
            geo.cut(o, [geo.box("s", (139.0, 60, 27.0), (0, 45, 255.5), None, 0)], m["well"])
    for z0, h in ((324.1, 43.4), (280.6, 42.9)):
        out.append(geo.box("blank", (2 * BX - 0.6, 2.5, h), (0, BY + 1.25, z0), m["navy"], 0.5, 2))
    out.append(geo.box("badgeplate", (27.8, 0.8, 28.2), (0, BY - 0.3, 331.9), m["steel"], 0.25, 1))
    out.append(
        geo.decal("badge", 27.4, 27.8, (0, BY - 0.72, 346.0), (1, 0, 0), (0, 0, 1), m["print"], arts["badge"][0])
    )
    fl = geo.box("surround", (2 * BX - 0.6, 2.5, 45.6), (0, BY + 1.25, 191.0), m["navy"], 0.5, 2)
    geo.cut(fl, [geo.prism("c", geo.rrect(103.8, 26, 0.6, 2, -0.1, 222.6), "y", 0, 30, None)])
    out.append(fl)
    for x in (35.8, 38.0, 40.7, 58.6, 61.2, 63.8):  # two rows of three pegs that show below the bay block
        out.append(geo.box("baypeg", (1.5, 1.8, 3.0), (x, BY + (1.6 if x < 50 else 2.6), BZ0 - 2.3), m["navy"], 0.4, 1))
    return out


def cover(m):
    """Blue steel cover: top and two sides, 1 mm, open at the bottom and the rear."""
    r, z0 = 2.0, 10.0

    def u(t):
        w, h, q = SX - t, TOP - t, r - t * 0.6
        arc = [(w - q + q * math.cos(math.radians(a)), h - q + q * math.sin(math.radians(a))) for a in (0, 30, 60, 90)]
        return [(w, z0), *arc, *[(-x, z) for x, z in reversed(arc)], (-w, z0)]

    out = [geo.prism("cover", [*u(0), *reversed(u(1.0))], "y", SY, D, m["blue"])]
    # the top runs on to the back of the ribs, under the pillar caps
    edge = [(x, arc_y(x) + 3.4) for x in (-62, -45, -30, -15, 0, 15, 30, 45, 62)]
    out.append(
        geo.prism(
            "coverlip", [*edge, (74, 30), (82, SY + 0.2), (-82, SY + 0.2), (-74, 30)], "z", TOP - 1.0, TOP, m["blue"]
        )
    )
    for s in (-1, 1):
        out.append(
            geo.prism(
                "combtop",
                [(s * 80, 22), (s * 99.6, 20), (s * 99.6, SY), (s * 82, SY)],
                "z",
                TOP - 1.2,
                TOP - 0.05,
                m["cream"],
            )
        )
    return out


def rect(x0, x1, z0, z1, r=0.6, n=2):
    return geo.rrect(x1 - x0, z1 - z0, r, n, (x0 + x1) / 2, (z0 + z1) / 2)


def cdrom(m, arts):
    """CD-ROM drive front, 148 x 42, round its own origin: middle of its face, bottom edge."""
    c = m["drive"]
    f = geo.box("cd", (148, 6, 41.6), (0, 3, 0), c, 0.9, 2)
    X = lambda v: v - 74.0  # noqa: E731
    Z = lambda v: 41.6 - v  # noqa: E731
    geo.cut(
        f, [geo.prism("c", rect(X(6.4), X(140.6), Z(24.4), Z(4.9), 1.2, 4), "y", -2, 0.7, None)]
    )  # stepped frame round the door
    geo.cut(
        f, [geo.prism("c", rect(X(8.4), X(138.6), Z(22.6), Z(6.8), 0.8), "y", -2, 2.8, None)], m["seam"]
    )  # dark gap round the door
    geo.cut(f, [geo.prism("c", rect(X(21.5), X(126.6), Z(38.4), Z(30.2), 0.6), "y", -2, 0.8, None),
                geo.prism("c", rect(X(131.6), X(139.0), Z(36.9), Z(33.2), 1.8, 4), "y", -2, 0.6, None)])  # fmt: skip
    geo.cut(f, [geo.prism("c", ports.circle(4.0, 24, X(13.6), Z(33.2)), "y", -2, 0.7, None)])  # hollow round the jack
    geo.cut(
        f,
        [
            geo.prism("c", ports.circle(2.5, 16, X(13.6), Z(33.2)), "y", -2, 5, None),
            geo.prism("c", ports.circle(0.6, 10, X(35.9), Z(28.1)), "y", -2, 4, None),
        ],
        m["black"],
    )
    door = geo.box("cddoor", (129.0, 2.4, 14.8), (X(73.5), 1.9, Z(22.2)), c, 0.6, 2)
    mark = geo.decal("d_disc", *art_be.DISC, (X(119.0), 0.64, 27.3), (1, 0, 0), (0, 0, 1), m["decal"], arts["disc"][0])
    lip = geo.box("cdlip", (128.0, 0.6, 2.0), (X(73.5), 0.55, Z(21.6)), c, 0.2, 1)
    out = [f, *live.cd_tray(m, f, [door, mark, lip])]
    bar = geo.box("cdbar", (86.0, 1.6, 7.4), (X(65.0), 0.55, Z(38.0)), c, 0.5, 2)
    geo.cut(bar, [geo.prism("c", rect(X(24), X(37), Z(35.9), Z(32.5), 0.4), "y", -2, 0.7, None)], m["dark"])
    key = [geo.box("cdeject", (17.2, 2.0, 7.4), (X(117.4), 0.35, Z(38.0)), c, 0.6, 2)]
    out.append(bar)
    w = geo.cylinder("cdwheel", 6, Z(35.6), Z(32.8), "z", m["dark"], (X(30.5), 5.4), 24)
    out += [w, ports_disc(m, X(13.6), Z(33.2), 2.5, 3.4)]
    out += live.tag(
        "lamp_cd", geo.prism("cdlamp", rect(X(132.7), X(137.9), Z(36.3), Z(33.8), 1.2, 4), "y", 0.35, 1.2, m["lampoff"])
    )
    ring = [(ports.circle(r, 16), y) for r, y in ((2.55, 0.72), (2.45, 0.3), (2.0, 0.3), (1.9, 1.2))]
    out.append(geo.loft("cdjack", [geo.xz(ports.at(p, X(13.6), Z(33.2)), y) for p, y in ring], m["dark"], False, False))
    for n, u, v, y in (("phones", 13.6, 26.8, -0.04), ("wedge", 27.9, 28.1, -0.04), ("eject", 117.9, 34.2, -0.69)):
        sign = geo.decal(
            "d_cd" + n, art_be.SIGN, art_be.SIGN, (X(u), y, Z(v)), (1, 0, 0), (0, 0, 1), m["decal"], arts["cd_" + n][0]
        )
        (key if n == "eject" else out).append(sign)
    return out + live.tag("button_cd", *key)


def ports_disc(m, x, z, r, y):
    return geo.face("hole", [(x + p, y, z + q) for p, q in ports.circle(r, 14)], (0, -1, 0), m["black"])


def floppy(m, arts):
    """3.5 inch drive front, 100 x 25, round its own origin: middle of its face, bottom edge."""
    c = m["drive"]
    q = lambda x0, x1, y, z0, z1: [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]  # noqa: E731
    r = lambda x0, x1, y, z: [(x0, -2, z), (x1, -2, z), (x1, y, z), (x0, y, z)]  # noqa: E731
    f = geo.box("fd", (100, 7, 25.0), (0, 3.5, 0), c, 0.7, 2)
    geo.cut(f, [geo.prism("c", rect(-45.2, 46.0, 13.3, 18.6, 0.3), "y", -2, 5.0, None)])  # trough of the disk opening
    geo.cut(
        f, [geo.hull("c", q(-45.2, 46.0, 1.4, 13.3, 18.7), q(-46.6, 47.4, -0.1, 12.2, 20.0), None)]
    )  # its slanting rim
    geo.cut(f, [geo.hull("c", r(-15.4, 15.4, 4.6, 18.2), r(-15.9, 15.9, 1.6, 22.3), None)])  # finger notch above it
    geo.cut(
        f, [geo.hull("c", r(-16.0, 16.0, 0.5, 4.3), r(-14.8, 14.8, 4.4, 13.6), None)]
    )  # bright ramp below, side walls aslant
    geo.cut(
        f,
        [
            geo.prism("c", rect(26.0, 38.6, 2.4, 8.2, 0.4), "y", -2, 2.0, None),
            geo.prism("c", rect(-26.8, -21.2, 4.6, 6.4, 0.2), "y", -2, 1.5, None),
        ],
    )
    flap = [geo.box("fdflap", (90.8, 1.0, 5.0), (0.4, 3.4, 13.45), c, 0.2, 1)]
    flap += [geo.box("fdrib", (1.2, 1.0, 4.6), (x, 3.0, 13.6), c, 0.2, 1) for x in (-36.5, 36.0)]
    out = [f, *live.fd_flap(m, f, flap)]
    out += live.tag("button_fd0", geo.box("fdeject", (12.0, 3.4, 5.2), (32.3, 0.9, 2.7), c, 0.6, 2))
    return out + live.tag("lamp_fd0", geo.box("fdlamp", (5.4, 0.8, 1.6), (-24.0, 1.0, 4.7), m["lampoff"], 0))


def drives(m, arts):
    cd = [geo.move(p, CD_AT) for p in cdrom(m, arts)]
    fd = [geo.move(p, FD_AT) for p in floppy(m, arts)]
    return cd + fd
