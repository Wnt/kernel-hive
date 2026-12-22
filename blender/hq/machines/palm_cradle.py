"""HotSync cradle, its serial cable and the DE-9 plug. The cradle is built upright: x = 0 the middle, y runs from the front face
of the cup to the back plate, z up along the slope from the crease over the skirt; `lean` tips it back on the desk.
"""

import math

import geo
import parts
from machines import palm_unit as unit
from machines.palm_unit import block, inset

try:
    from mathutils import Vector
except ImportError:
    Vector = None

TILT = 32.0  # degrees from upright
SKIRT = 8.7  # height of the upright strip under the slope
SEAT = 19.6  # the handheld's lower end up the slope
PLATE = unit.T + 0.8  # the plate the handheld's feet lie on
BACK = 100.0  # length of the foot on the desk
EXIT = (20.0, BACK - 1.0, 3.6)


def lean(ob):
    return geo.move(ob, (0, 0, SKIRT), (-TILT, 0, 0))


def seat(ob):
    """The handheld from its own frame into the cradle."""
    return lean(geo.move(ob, (0, unit.T, SEAT)))


def flat(y, z):
    """A point of the desk frame in the upright frame of the cradle."""
    c, s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    return y * c - (z - SKIRT) * s, y * s + (z - SKIRT) * c


def cup(m, arts):
    side = [flat(0.7, 0), flat(0, SKIRT), (0, 40), (PLATE, 40), (PLATE, 5), flat(24, 5), flat(24, 0)]
    body = geo.loft("cup", [[Vector((x, a, b)) for a, b in side] for x in (-40.2, 40.2)], m["cradle"])
    edge = [(x, z + SEAT - 0.45) for x, z in unit.smooth_wave()]
    geo.cut(
        body,
        [
            geo.prism(
                "c", [(-45, edge[0][1] + 0.1), *edge, (45, edge[-1][1] + 0.1), (45, 60), (-45, 60)], "y", -10, 40, None
            )
        ],
    )
    geo.cut(body, [block("c", (-37.2, 3.0, SEAT - 0.6), (37.2, 40, 60), None)])
    geo.bevel(body, 0.7, 2, 40)
    x, z = 28.2, 12.3
    dish = ((6.2, -0.3), (5.5, 0.05), (4.95, 0.35), (4.6, 0.9), (4.5, 3))
    geo.cut(
        body,
        [
            geo.loft(
                "c",
                [
                    geo.xz(
                        [(x + r * math.cos(k * math.pi / 20), z + r * math.sin(k * math.pi / 20)) for k in range(40)], y
                    )
                    for r, y in dish
                ],
                None,
            )
        ],
    )

    def dome(r):
        return -0.2 + 0.7 * (r / 4.2) ** 2

    rings = [geo.xz([(x + r * math.cos(k * math.pi / 18), z + r * math.sin(k * math.pi / 18)) for k in range(36)], y)
             for r, y in ((4.2, 2.9), (4.2, 0.75), (4.0, dome(4)), (3, dome(3)), (1.8, dome(1.8)), (0.6, dome(0.6)))]  # fmt: skip
    out = [body, geo.loft("sync", rings, m["button"], cap0=False)]
    out.append(
        geo.wrap_decal(
            "d_sync",
            lambda u, v: Vector((x + 8.0 * u, dome(min(4.6, math.hypot(8 * u, 8 * v))) - 0.03, z + 8.0 * v)),
            m["decal"],
            arts["sync"][0],
            8,
            8,
        )
    )
    out.append(parts.wide(m, arts, "logo", 15.4, (-24.9, -0.04, 6.4)))
    out.append(connector(m))
    return out


def connector(m):
    """Ten sprung contacts in a housing with cut corners, in the middle of the handheld's opening."""
    x0, x1, z0, z1 = unit.PORT[0] + 0.7, unit.PORT[1] - 0.7, SEAT - 0.8, SEAT + 6.6
    y0, y1 = unit.T - 3.6, PLATE + 0.2
    out = [
        geo.prism(
            "housing",
            [(x0, z0), (x1, z0), (x1, z1 - 2.6), (x1 - 2, z1), (x0 + 2, z1), (x0, z1 - 2.6)],
            "y",
            y0,
            y1,
            m["wheel"],
            0.25,
            1,
        )
    ]
    for i in range(10):
        x = 9.65 - 1.985 * i
        out.append(block("slot", (x - 0.68, y0 - 0.03, z0 + 1), (x + 0.68, y0 + 1, z1 - 0.9), m["void"]))
        prof = [
            (y0 + 0.1, z0 + 1.2),
            (y0 - 0.45, z0 + 3.4),
            (y0 - 0.5, z0 + 4.2),
            (y0 + 0.1, z1 - 1.3),
            (y0 + 0.4, z1 - 1.3),
            (y0 + 0.4, z0 + 1.2),
        ]
        out.append(geo.prism("pin", prof, "x", x - 0.42, x + 0.42, m["gold"]))
    return geo.join(out, "connector")


def rest(m):
    """The plate behind the handheld, with a crowned top, a rib in a groove down the middle and a groove near each edge."""
    lo, hi, w = 5.5, 91.0, 37.0
    top = [(w - 2 * w * i / 24, hi + 4.7 * (1 - (1 - i / 12) ** 2)) for i in range(25)]
    pts = [(-w, lo), (w, lo), *top]
    back = PLATE + 4.0
    plate = geo.loft(
        "rest",
        [
            geo.xz(inset(pts, 0.9), PLATE),
            geo.xz(inset(pts, 0.25), PLATE + 0.25),
            geo.xz(pts, PLATE + 0.9),
            geo.xz(pts, back - 0.8),
            geo.xz(inset(pts, 0.8), back),
        ],
        m["cradle"],
    )
    for x in (-32.4, -30.2, 30.2, 32.4):
        geo.cut(plate, [block("c", (x - 0.32, PLATE - 2, 0), (x + 0.32, PLATE + 0.8, 120), None)])
    geo.cut(
        plate,
        [
            geo.prism(
                "c",
                [(-1.35, 0), (1.35, 0), (1.35, 83.5), (0.9, 84.5), (-0.9, 84.5), (-1.35, 83.5)],
                "y",
                PLATE - 2,
                PLATE + 0.9,
                None,
            )
        ],
    )
    rib = geo.box("rib", (1.5, 1.6, 78), (0, PLATE + 1.0, 5.5), m["cradle"], 0.55, 2)
    return [plate, rib]


def cradle(m, arts):
    out = [lean(p) for p in [*cup(m, arts), *rest(m)]]
    foot = geo.loft("foot", [geo.xy(geo.rrect(2 * h, BACK - 9 - 2 * d, (0.5, 5, 5, 0.5), 5, 0, (BACK + 9) / 2), z)
                             for h, d, z in ((39.1, 0.8, 0), (39.9, 0, 0.8), (39.9, 0, 4.0), (39.1, 0.8, 4.8))], m["cradle"])  # fmt: skip
    out.append(foot)
    out.append(geo.cylinder("boss", 3.5, BACK - 14, BACK + 1.6, "y", m["cradle"], (EXIT[0], EXIT[2]), 20, 0.5))
    # maker's mark on the skirt, whose face leans back by 0.7 mm in 8.7
    up = Vector((0, -0.7, SKIRT)).normalized()
    out.append(parts.wide(m, arts, "threecom", 6.9, (31.5, 0.35 - 0.05, SKIRT / 2), (1, 0, 0), up))
    return out


# --- serial cable ----------------------------------------------------------


def dee(w, h, grow=0.0, r=1.9, tilt=10):
    """D-shell outline, wide side up."""
    k = math.tan(math.radians(tilt)) * h
    a, b, c = w / 2 + grow, w / 2 - k + grow, h / 2 + grow
    pts = []
    corners = [(-b, -c), (b, -c), (a, c), (-a, c)]
    for i, p in enumerate(corners):
        q0, q1 = Vector(corners[i - 1]), Vector(corners[(i + 1) % 4])
        p = Vector(p)
        s, e = p + (q0 - p).normalized() * r, p + (q1 - p).normalized() * r
        pts += [tuple(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t) for t in (0, 0.25, 0.5, 0.75, 1)]
    return pts


def plug(m, arts):
    """Moulded DE-9 socket with two long thumbscrews, one of them drawn back as in the photo. Mating face at y = 0, looking to -y."""
    z = 6.5
    up = lambda pts: [(x, z + v) for x, v in pts]  # noqa: E731
    k = m["cable"]
    out = [
        geo.box("flange", (32.0, 2.6, 13.0), (0, 7.3, 0), k, 0.6),
        geo.box("steel", (30.6, 0.5, 11.8), (0, 5.95, 0.6), m["steel"], 0.2, 1),
    ]
    ring = [(0.0, 5.9), (-0.1, 5.6), (-0.7, 5.2), (-0.75, 0.3), (-0.95, 0.05), (-1.15, 0.05), (-1.2, 0.5), (-1.2, 1.2)]
    out.append(geo.loft("shell", [geo.xz(up(dee(18.4, 9.8, g)), y) for g, y in ring], m["steel"], cap0=False))
    out.append(geo.loft("insert", [geo.xz(up(dee(18.4, 9.8, -1.25)), y) for y in (1.3, 0.35)], m["wheel"], cap0=False))
    out.append(geo.decal("dsub", 14.2, 6.94, (0, 0.32, z), (1, 0, 0), (0, 0, 1), m["decal"], arts["dsub"][0]))
    body = geo.loft(
        "body",
        [
            geo.xz(geo.rrect(w, h, r, 4, 0, z), y)
            for w, h, r, y in (
                (19.6, 11.6, 2.2, 8.4),
                (19.6, 11.6, 2.2, 25),
                (18.8, 11.0, 2.4, 27),
                (15.5, 9.4, 3, 28.6),
                (12, 8, 3, 29),
            )
        ],
        k,
    )
    for i in range(6):
        geo.cut(body, [block("c", (-4.6, 17 + 1.55 * i, 11.7), (4.6, 17.55 + 1.55 * i, 14), None)])
    geo.cut(body, [block("c", (-4.6, 10.6, 11.9), (4.6, 15.6, 14), None)])
    out.append(body)
    out.append(geo.cylinder("relief", 4.3, 28, 42, "y", k, (0, z), 20, 0.8))
    for s, gap in ((-1, 0.4), (1, 3.4)):
        x = 12.6 * s
        out.append(geo.cylinder("sleeve", 3.5, 8.4, 24, "y", k, (x, z), 18, 0.5))
        out.append(geo.cylinder("rod", 1.6, 23, 25 + gap, "y", m["steel"], (x, z), 12))
        out.append(geo.cylinder("knob", 3.6, 24 + gap, 40 + gap, "y", k, (x, z), 18, 1.0))
        out.append(geo.cylinder("nut", 2.0, 5.3, 6, "y", m["steel"], (x, z), 20, 0.2))
        out.append(geo.cylinder("thread", 1.35, 2.6 + gap, 6, "y", m["steel"], (x, z), 10, 0.3))
    return out


PLUG_AT, PLUG_TURN = (82.0, -6.0), -28.0
CORD = 2.4  # radius


def cord_path():
    """From the foot of the cradle: a turn and a half behind it on the desk, the second pass on the first, then forward to the plug."""
    r, (x, y, z) = CORD, EXIT
    path = [(x, y - 4, z), (x, y + 8, z - 0.4), (x + 1, y + 22, r)]
    for k in range(24):
        a, g = math.radians(-168 - 22.5 * k), 1.0 if k < 9 else 0.96
        lift = r + 4.9 * min(1.0, max(0.0, (k - 9) / 5))
        t0 = min(1.0, k / 5)  # eases from the exit into the ring
        px, py = 60 + 40 * g * math.cos(a), 140 + 26 * g * math.sin(a)
        path.append((px * t0 + (x + 2 + 2.0 * k) * (1 - t0), py * t0 + (y + 34 + 9 * k) * (1 - t0), lift))
    path += [(105, 140, 6.6), (114.5, 121, 4.6), (119, 100, 2.8), (119.5, 80, r)]
    t = math.radians(PLUG_TURN)
    return path + [
        (PLUG_AT[0] - q * math.sin(t), PLUG_AT[1] + q * math.cos(t), h)
        for q, h in ((78, r + 0.2), (62, 4.4), (48, 6.3), (40, 6.5))
    ]


def cables(m, arts):
    p = [geo.move(ob, (*PLUG_AT, 0), (0, 0, PLUG_TURN)) for ob in plug(m, arts)]
    return [geo.tube("cord", cord_path(), CORD, m["cord"], 12, 4), *p]


def far(m):
    k = m["cradle"]
    c = [flat(0.7, 0), flat(0, SKIRT), (0, SEAT + 6), (PLATE, SEAT + 6), (PLATE, 5), flat(24, 0)]
    out = [geo.loft("f", [[Vector((x, a, b)) for a, b in c] for x in (-40.2, 40.2)], k)]
    out.append(
        geo.prism(
            "f",
            [(-37, 5.5), (37, 5.5), (37, 91), (20, 94.4), (0, 95.7), (-20, 94.4), (-37, 91)],
            "y",
            PLATE,
            PLATE + 4,
            k,
        )
    )
    for ob in out:
        lean(ob)
    out.append(geo.box("f", (80.4, BACK - 12, 4.8), (0, (BACK + 12) / 2, 0), k, 0))
    return out


def far_cable(m):
    path = cord_path()
    cord = geo.tube("f", [*path[1:-1:2], path[-1]], CORD, m["cable"], 5, 2)
    body = geo.box("f", (31, 24, 12.6), (0, 18, 0.2), m["cable"], 0)
    nose = geo.box("f", (18, 6, 9), (0, 3, 2), m["cable"], 0)
    tail = geo.box("f", (31, 14, 7), (0, 35, 3), m["cable"], 0)
    return [cord, *(geo.move(o, (*PLUG_AT, 0), (0, 0, PLUG_TURN)) for o in (body, nose, tail))]
