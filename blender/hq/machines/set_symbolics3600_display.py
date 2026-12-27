"""Display of the Symbolics console, 508 x 508 mm with its foot, for 1150 x 900 black and white points. Front SCALED from the pictures of
the brochures of 1983 and 1984; the sockets at the rear keep the order of the drawing in the field maintenance manual, their places and
all of the shell behind the seam are ESTIMATES.

Own frame: middle of the foot's front edge on the table, front -Y. The head is built upright and then leaned back."""

import math

import geo
import ports

from machines.onyx_shape import slab

W, H = 508.0, 380.0
CZ = 318.0  # middle of the case
DEPTH = 344.0
FOOT = (387.0, 381.0, 42.0)
TILT = -4.0
AXIS = (0.0, 190.0, 128.0)
MOUTH, OPEN = (405.0, 311.0), (333.0, 256.0)
MZ = CZ + H / 2 - 34.0 - MOUTH[1] / 2  # middle of the funnel and of the tube
RECESS = 40.0
GLASS, RADIUS, APEX = (352.0, 275.0), 760.0, 30.0
RASTER = (308.0, 241.0)
REAR_X = -232.0  # the sockets' column: at the right edge seen from the rear
HOST, KEYS = (REAR_X, DEPTH, CZ - 158.0), (REAR_X, DEPTH, CZ - 121.0)
MOUSE = (FOOT[0] / 2, 318.0, 24.0)


def rr(w, h, r, y, cz, seg=6):
    return geo.xz(geo.rrect(w, h, max(r, 0.6), seg, 0, cz), y)


def head(m, arts):
    p = m["paint"]
    # front moulding: from the seam round the edge and down the funnel to the tube
    arc = geo.edge_arc(9.0, 5)
    loops = [rr(W, H, 18, 62, CZ), *(rr(W - 2 * q, H - 2 * q, 18 - q, k, CZ) for q, k in reversed(arc))]
    lip = [(0.0, 0.0), (1.2, 0.35), (2.6, 1.5), (3.8, 3.4)]
    loops += [rr(MOUTH[0] + 4 - 2 * q, MOUTH[1] + 4 - 2 * q, 19 - q * 0.4, k, MZ) for q, k in lip]
    loops += [
        rr(OPEN[0] + 2.4, OPEN[1] + 2.4, 15.5, RECESS - 1, MZ),
        rr(OPEN[0], OPEN[1], 15, RECESS + 1.2, MZ),
        rr(OPEN[0] + 2, OPEN[1] + 2, 15, 66, MZ),
    ]
    out = [geo.loft("bezel", loops, p, False, False)]
    out.append(geo.loft("seam", [rr(W - 5, H - 5, 16, 61, CZ), rr(W - 5, H - 5, 16, 65, CZ)], m["seam"], False, False))
    back = geo.edge_arc(12.0, 5)
    loops = [rr(W - 5, H - 5, 16, 63.6, CZ), rr(W, H, 18, 63.8, CZ), rr(W - 10, H - 10, 18, DEPTH - 12, CZ - 1)]
    loops += [rr(W - 10 - 2 * q, H - 10 - 2 * q, 18 - q, DEPTH - k, CZ - 1) for q, k in reversed(back)]
    out.append(geo.loft("shell", loops, p, False, True))
    rect, asp = arts["setword"]
    w = 74.0 * 1866 / 1840
    out.append(
        geo.decal("d_word", w, w / asp, (170.0, -0.14, CZ + H / 2 - 19.5), (1, 0, 0), (0, 0, 1), m["decal"], rect)
    )
    return out + rear(m, arts)


def sideways(parts, x, z):
    """Parts built round the origin of the rear face, turned to stand upright and brought to their place."""
    for ob in parts:
        geo.move(ob, (0, 0, 0), (0, 90, 0))
        geo.move(ob, (x, 0, z))
    return parts


def lemo(m, arts, x, y, z, r=8.2):
    st = [(r + 1.6, 0.0), (r + 1.6, 1.4), (r, 1.8), (r, 5.0), (7.4, 5.4), (6.9, 5.0), (6.9, 1.6)]
    return [
        ports.turned("lemo", [(ports.circle(q, 20), y + k) for q, k in st], m["steel"], x, z),
        ports.plate("lemo_face", ports.circle(6.95, 20), x, z, y + 1.7, m["print"], arts["lemo"][0], (14.4, 14.4)),
    ]


def rear(m, arts):
    """Sockets one under another, then the mains switch and inlet in the other corner."""
    y, x = DEPTH, REAR_X
    out = []
    ieee = [
        slab("ieee", -26, 26, y - 1, y + 5, -6.5, 6.5, m["steel"], 1.2, 2),
        slab("ieee", -20, 20, y + 4.9, y + 5.2, -3.2, 3.2, m["void"]),
        *(geo.cylinder("ieee_post", 2.8, y, y + 6, "y", m["steel"], (s * 32, 0), 6) for s in (-1, 1)),
    ]
    out += sideways(ieee, x, CZ + 138)
    out += sideways(ports.dsub(m, arts, 37, 0, 0, y, "d37", size=(55.4, 8.3, 63.5)), x, CZ + 55)
    out += sideways(ports.dsub(m, arts, 25, 0, 0, y, "d25"), x, CZ - 20)
    for z in (CZ - 73, CZ - 97, KEYS[2]):
        out += lemo(m, arts, x, y, z, 7.6)
    out += lemo(m, arts, *HOST, 9.0)
    for s, z, off in (
        ("IEEE", CZ + 141, 0),
        ("488", CZ + 135, 0),
        ("PARALLEL", CZ + 58, 0),
        ("I/O", CZ + 52, 0),
        ("RS-232", CZ - 20, 0),
        ("KEYPAD", CZ - 73, 0),
        ("MOUSE", CZ - 97, 0),
        ("KEYBOARD", KEYS[2], 0),
        ("HOST", HOST[2], 0),
    ):
        rect, asp = arts["s_" + s]
        h = 3.2
        out.append(
            geo.decal(
                "d_name", h * asp, h, (x + 14 + off + h * asp / 2, y + 0.14, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect
            )
        )
    # switch and inlet, at the left seen from the rear
    z = CZ - 150
    out += [
        slab("switch", 164, 186, y - 1, y + 2, z - 15, z + 15, m["black"], 1.0, 2),
        geo.prism(
            "rocker",
            [(y + 1, z - 12), (y + 6.4, z - 12), (y + 3.0, z), (y + 2.6, z + 12), (y + 1, z + 12)],
            "x",
            166.5,
            183.5,
            m["socket"],
        ),
    ]
    for s, dz, k in (("1", 6, 2.75), ("0", -6, 4.75)):
        rect, asp = arts["w_" + s]
        out.append(
            geo.decal("d_name", 4.0 * asp, 4.0, (175, y + k + 0.2, z + dz), (-1, 0, 0), (0, 0, 1), m["decal"], rect)
        )
    body = geo.prism("inlet", geo.rrect(48, 27, 2.0, 2, 122, z - 1), "y", y - 1, y + 2.4, m["black"])
    well = geo.prism(
        "well",
        [(107, z - 12), (137, z - 12), (137, z + 4), (132, z + 9), (112, z + 9), (107, z + 4)],
        "y",
        y - 0.6,
        y + 9,
        None,
    )
    out.append(geo.cut(body, [well], m["void"]) or body)
    out += [
        slab("inlet_pin", 122 + d - 1, 122 + d + 1, y - 0.5, y + 1.9, z - 1 + e - 3, z - 1 + e + 3, m["steel"])
        for d, e in ((-8, -3), (8, -3), (0, 3))
    ]
    return out


def stand(m, arts):
    """Low box that lies on the table, and the dark swivel between it and the case."""
    w, d, h = FOOT
    p = m["paint"]
    out = []
    for q, z in ((0.0, 0),):
        loops = [
            geo.xy(geo.rrect(w - 2 * a, d - 2 * a, 12 - a, 5, 0, d / 2), b)
            for a, b in (
                (6 + q, 2.0 + z),
                (1.0, 2.0),
                (0.0, 3.2),
                (0.0, h - 6),
                (0.8, h - 2.6),
                (2.8, h - 0.7),
                (6.0, h),
            )
        ]
        out.append(geo.loft("foot", loops, p))
    out += [geo.cylinder("pad", 9, 0, 2.4, "z", m["rubber"], (sx * 165, y), 14) for sx in (-1, 1) for y in (28, d - 28)]
    out.append(
        geo.loft(
            "swivel",
            [
                geo.xy(geo.rrect(a, b, 14, 4, 0, 190), z)
                for a, b, z in (
                    (250, 236, h - 1),
                    (250, 236, h + 9),
                    (206, 190, h + 16),
                    (198, 180, h + 40),
                    (198, 180, 112),
                    (226, 214, 124),
                    (226, 214, 134),
                )
            ],
            m["neck"],
        )
    )
    # on the right side: the mouse's D socket and the two knobs of the manual's drawing (brightness and sound)
    x, y, z = MOUSE
    sock = ports.dsub(m, arts, 9, 0, 0, 0, "d9")
    for ob in sock:
        geo.move(ob, (0, 0, 0), (0, 0, -90))
        geo.move(ob, (x, y, z))
    out += sock
    for yy in (258.0, 226.0):
        out += [
            geo.cylinder("knob", 7.0, x - 1, x + 7.0, "x", m["knob"], (yy, z), 20, 1.0),
            slab("knob_mark", x + 6.95, x + 7.2, yy - 0.5, yy + 0.5, z + 1.0, z + 6.0, m["button"]),
        ]
    return out


def lean(parts):
    for ob in parts:
        geo.move(ob, (0, 0, 0), (TILT, 0, 0), AXIS)
    return parts


def leaned(point):
    turn = geo.Matrix.Rotation(math.radians(TILT), 3, "X")
    at = geo.Vector(AXIS)
    return at + turn @ (geo.Vector(point) - at), turn


def display(m, arts):
    """(parts, glass)"""
    glass, rim = geo.crt_face(*GLASS, RADIUS, APEX, MZ, RASTER, m["screen"], m["tube"], 14, corner=7)
    upper = lean([*head(m, arts), rim, glass])
    return [ob for ob in upper if ob is not glass] + stand(m, arts), glass


def far(mat):
    # open at the front like the near one, so that the glass with its picture is seen in it
    front = [
        rr(W, H, 18, 62, CZ, 2),
        rr(W, H, 18, 0, CZ, 2),
        rr(*MOUTH, 17, 0, MZ, 2),
        rr(*OPEN, 15, RECESS, MZ, 2),
        rr(*OPEN, 15, 66, MZ, 2),
    ]
    back = [rr(W, H, 18, 62, CZ, 2), rr(W - 10, H - 10, 18, DEPTH, CZ - 1, 2)]
    parts = lean([geo.loft("f", front, mat, False, False), geo.loft("f", back, mat, False, True)])
    w, d, h = FOOT
    return [
        *parts,
        geo.box("f", (w, d, h - 2), (0, d / 2, 2), mat, 0),
        geo.box("f", (200, 184, 100), (0, 190, h - 1), mat, 0),
    ]


__all__ = ["display", "far", "lean", "leaned"]
