"""Leads of the Atari TT030 set: coiled keyboard lead, mouse lead, video lead and the two mains leads. Desk millimetres.
The mouse is the STM1 of atarist_desk.py: Atari's brochure of the TT030 shows the same one."""

import math

import geo
from machines import atarist_desk as desk
from machines import place
from machines import tt030_case as case
from machines import tt030_keys as keys
from machines import tt030_monitor as ttm

try:
    from mathutils import Vector
except ImportError:
    Vector = None


def spline(pts, per):
    """Catmull-Rom through pts."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, p[-2]]


def coil(m, pts, turns, r=6.6, wire=1.95, per=11):
    """The coiled stretch of the keyboard lead, wound round the curve through pts; returns its two ends as well."""
    line = spline(pts, 24)
    run = [0.0]
    for a, b in zip(line, line[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    n, path = turns * per, []
    for i in range(n + 1):
        at = run[-1] * i / n
        k = min(next((j for j, q in enumerate(run) if q >= at), len(run) - 1), len(run) - 1) or 1
        t = (at - run[k - 1]) / max(1e-6, run[k] - run[k - 1])
        p, d = line[k - 1].lerp(line[k], t), (line[k] - line[k - 1]).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        a = math.tau * i / per
        q = r * min(1.0, 0.25 + 1.5 * min(i, n - i) / per)
        path.append(p + side * q * math.cos(a) + side.cross(d) * q * math.sin(a))
    ob = geo.tube("coil", path, wire, m["kcord"], 6, 1)
    return ob, path[0], path[-1]


def hood(m, w, screw, mat="cord"):
    """Moulded D plug with thumb screws: mating side at the origin looking -y, body towards +y."""
    rr = lambda a, h, y, r=1.6: geo.xz(geo.rrect(a, h, r, 2), y)  # noqa: E731
    out = [
        geo.loft(
            "hood",
            [
                rr(w, 13.4, 0),
                rr(w, 13.4, 5),
                rr(w - 11, 13.0, 9),
                rr(w - 13, 12.6, 27),
                rr(w - 17, 11, 31),
                rr(11, 9.4, 33, 3),
                rr(9.6, 8.6, 45, 3),
                rr(8, 7.6, 50, 3),
            ],
            m[mat],
        )
    ]
    for s in (-1, 1):
        x = s * screw / 2
        ring = lambda r, y, x=x: geo.xz(  # noqa: E731
            [(x + r * math.cos(i * math.tau / 10), r * math.sin(i * math.tau / 10)) for i in range(10)], y
        )
        out.append(
            geo.loft(
                "thumb",
                [ring(2.0, 2), ring(2.0, 9.2), ring(3.2, 9.6), ring(3.2, 19), ring(2.6, 19.6)],
                m[mat],
                False,
                True,
            )
        )
    return out


def cables(m, arts, at):
    (px, py, _), (mx, my, mz), (kx, ky, _), (qx, qy, turn) = at["pc"], at["mon"], at["keys"], at["mouse"]
    out = []
    # coiled lead: modular plug in the port panel, coil on the desk, straight tail in under the keyboard
    jx, jy = px - case.HW, py + 74.8
    out.append(geo.box("rjplug", (13, 11.2, 7.6), (jx - 3.5, jy, 15.2), m["kcord"], 0.8, 2))
    ob, a, b = coil(
        m,
        [
            (jx - 66, jy - 18, 8.7),
            (jx - 92, jy - 52, 8.7),
            (jx - 98, jy - 92, 8.7),
            (jx - 76, jy - 126, 8.7),
            (jx - 38, jy - 136, 8.7),
        ],
        25,
    )
    out.append(ob)
    out.append(
        geo.tube(
            "kcord",
            [(jx - 8, jy, 19), (jx - 20, jy, 18.4), (jx - 38, jy - 3, 11), (jx - 54, jy - 9, 5), tuple(a)],
            1.95,
            m["kcord"],
            6,
            5,
        )
    )
    out.append(
        geo.tube(
            "kcord",
            [
                tuple(b),
                (jx - 18, jy - 133, 5.5),
                (jx + 14, jy - 122, 4.5),
                (kx - 192, ky + 168, 8),
                (kx - 188.5, ky + 152, 13.6),
                (kx - 188.5, ky + 139, 14.5),
            ],
            1.95,
            m["kcord"],
            6,
            5,
        )
    )
    # mouse: plug in the right wing, lead in a loose S to the mouse as in Atari's brochure
    wx, wy = kx + keys.W / 2 + keys.WING[2], ky + keys.PORT_Y
    out += place(desk.mouse_plug(m, arts), (wx + 1.2, wy, keys.PORT_Z), 90)
    s, c = math.sin(math.radians(turn)), math.cos(math.radians(turn))
    end = lambda d, z: (qx - d * s, qy + d * c, z)  # noqa: E731
    out.append(geo.tube("mcable", [(wx + 54, wy, 12.4), (wx + 62, wy + 1, 10.8), (wx + 74, wy + 8, 4), (wx + 82, wy + 34, 2.3), (wx + 70, wy + 92, 2.3), (wx + 88, wy + 132, 2.3), (wx + 132, wy + 128, 2.3), (wx + 146, wy + 84, 2.3),
                                   (wx + 128, wy + 40, 2.3), (wx + 134, wy + 2, 2.3), (wx + 128, wy - 26, 2.3), end(112, 2.8), end(86, 9), end(66, 13.4)], 2.2, m["mcord"], 6, 5))  # fmt: skip
    # video: 15 pins at the computer, 9 at the monitor
    y0, yv = py + case.REAR - 3.4 + 5.2, my + ttm.VIDEO[1] + 1.1 + 5.2
    vz, tz = 18.2, mz + ttm.VIDEO[2]
    out += place(hood(m, 38.5, 25.0), (px - 38.4, y0, vz))
    out += place(hood(m, 34, 25.0), (mx, yv, tz))
    x = px - 38.4
    out.append(
        geo.tube(
            "video",
            [
                (x, y0 + 47, vz),
                (x, y0 + 62, 16.5),
                (x + 3, y0 + 92, 6),
                (x + 22, y0 + 128, 4.2),
                (x + 58, y0 + 146, 4.6),
                (x + 74, y0 + 162, 30),
                (mx + 22, yv + 78, 96),
                (mx + 6, yv + 80, 168),
                (mx, yv + 68, tz - 8),
                (mx, yv + 47, tz),
            ],
            3.6,
            m["cord"],
            8,
            5,
        )
    )
    # mains leads: down behind the set and away
    y1 = py + case.REAR + 0.6 - 2.0
    cx = px - 98
    out += place(desk.c13(m), (cx, y1, 41.2))
    out.append(
        geo.tube(
            "mains",
            [
                (cx, y1 + 42, 41.2),
                (cx, y1 + 56, 38),
                (cx - 4, y1 + 74, 18),
                (cx - 12, y1 + 98, 4.4),
                (cx - 30, y1 + 150, 3.8),
                (cx - 40, y1 + 200, 3.8),
                (cx - 42, y1 + 246, 3.8),
            ],
            3.6,
            m["power"],
            7,
            5,
        )
    )
    ax, ay, az = mx + ttm.MAINS[0], my + ttm.MAINS[1] - 1.4, mz + ttm.MAINS[2]
    out += place(desk.c13(m), (ax, ay, az))
    out.append(
        geo.tube(
            "mains",
            [
                (ax, ay + 42, az),
                (ax, ay + 58, az - 5),
                (ax + 3, ay + 74, az - 50),
                (ax + 5, ay + 76, 70),
                (ax + 7, ay + 74, 14),
                (ax + 16, ay + 72, 3.8),
                (ax + 44, ay + 78, 3.8),
                (ax + 66, ay + 98, 3.8),
                (ax + 70, ay + 116, 3.8),
            ],
            3.6,
            m["power"],
            7,
            5,
        )
    )
    return out
