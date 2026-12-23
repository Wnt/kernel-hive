"""BBC Micro: the leads inside. The power leads, the keyboard's flat cable and the loudspeaker's plug.

Machine millimetres. Course of the power leads from the issue 7 board in the element14 teardown
(7 min 20 s), the flat cable from two videos of the opened machine (bbc.sources.md, "Inside")."""

import math

import bits
import geo
from machines import bbc_board as brd
from machines import bbc_case as case
from machines import bbc_layout as lay

START = (-110.0, 189.0, 40.0)  # where the bundle leaves the supply's corner, over the low front of the partition


def spline(pts, n=5):
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, p[-2]]


def twisted(pts, r, phase, turn=52.0, n=6):
    """A lead winding round the course of its bundle, one turn in `turn` mm."""
    line, out, s = spline(pts, n), [], 0.0
    for i, p in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        s += (p - a).length if i else 0
        side = (b - a).cross(geo.Vector((0, 0, 1))).normalized()
        up = side.cross((b - a).normalized())
        t = math.radians(phase) + math.tau * s / turn
        out.append(p + side * r * math.cos(t) + up * r * math.sin(t))
    return out


def loom(m, uv):
    """Seven leads in a loose bundle, red and black winding over each other."""
    k = bits.Kit(uv)
    q = lambda px, py, z: (brd.X(px), brd.Y(py), z)  # noqa: E731
    trunk = [
        START,
        q(70, 1390, 35),
        q(130, 1230, 27),
        q(180, 1000, 25),
        q(260, 800, 26),
        q(446, 690, 26),
        q(700, 655, 24),
    ]
    onward = [q(864, 675, 25), q(1199, 820, 22), q(1422, 960, 24), q(1617, 870, 27), q(1773, 700, 26), q(2035, 575, 25),
              q(2258, 650, 24), q(2425, 850, 23), q(2540, 985, 25)]  # fmt: skip
    ends = {n: q(*lay.TABS[n], 17.5) for n in lay.TABS}

    def lead(col, pts, end, r, phase, way, slack=()):
        path = twisted(pts, r, phase)
        e, back = geo.Vector(ends[end]), geo.Vector(way)
        tail = spline([path[-1], *slack, e + back * 12, e + back * 5], 5)
        k.at().wire([*path[:-1], *tail], 0.95, col, 6)
        k.wire([tuple(e + back * h) for h in (7, 5, 1)] + [tuple(e - back + geo.Vector((0, 0, -3)))], 2.1, "sleeve", 8)

    lead("leadred", [*trunk, *onward], "v3", 1.1, 0, (-0.45, 0.6, 0.6))
    lead("leadblack", [*trunk, *onward], "g3", 1.1, 180, (-0.45, 0.6, 0.6), [q(2650, 1010, 28)])
    lead("leadred", [*trunk, onward[0]], "v2", 2.3, 90, (-0.3, 0.7, 0.6), [q(1060, 600, 28)])
    lead("leadblack", [*trunk, onward[0]], "g2", 2.3, 270, (-0.5, 0.6, 0.6), [q(930, 730, 28)])
    lead("leadred", trunk[:3], "v1", 2.3, 40, (-0.5, 0.5, 0.7), [q(215, 1130, 33)])
    lead("leadblack", trunk[:3], "g1", 2.3, 220, (-0.6, 0.3, 0.7), [q(180, 1190, 33)])
    lead("leadviolet", [START, q(60, 1420, 37), q(105, 1330, 34)], "n", 1.6, 130, (0.1, 0.4, 0.9), [q(110, 1420, 38)])
    for (x, y, z), rz in ((trunk[2], 80), (trunk[5], 30), (onward[0], -10), (onward[4], 35), (onward[6], -35)):
        k.at(x, y, z, rz).tube([(3.3, -1.0), (3.3, 1.0)], "tie", "x", 10)
        k.box(2.0, 3.4, 2.2, "tie", z=2.6)
    return [k.make("bits_loom", m["bits"])]


def ribbon(m, uv):
    """Seventeen-way flat cable soldered to the board, with the white housing that slides on to the keyboard's pins."""
    px, _, n = lay.PL13
    x0, w = lay.X(px), n * 2.54
    ys, h = 163.4, lay.KB_Z + 4.0  # front of the housing, along the slope and off the panel
    c, s = case.COS, case.TS * case.COS
    y, z = ys * c - h * s, case.Z0 + ys * s + h * c
    k = bits.Kit(uv)
    k.at(x0, y, z, 0, 0, case.ANG).box(w + 0.8, 12.5, 4.6, "white", y=6.25, z=-2.3, floor=True)
    for i in range(n):
        x = (i - (n - 1) / 2) * 2.54
        k.box(1.5, 7.0, 0.12, "tag", x=x, y=4.4, z=2.3)
        k.box(0.5, 12.2, 0.5, "white", x=x + 1.27, y=6.25, z=2.3)
    a = geo.Vector((0, y + 12.0 * c, z + 12.0 * s))
    yb = lay.Y(lay.PL13[1])
    line = spline([a, a + geo.Vector((0, 8, 2.0)), (0, 197, 53.0), (0, 206, 45.5), (0, 206, 36), (0, 199, 28.5), (0, 188, 25.5), (0, 181, 21.5),
                   (0, yb, lay.ZB + 3)], 4)  # fmt: skip
    rows = []
    for i, p in enumerate(line):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        up = geo.Vector((0, -d.z, d.y))
        top = [(j * 2.54 - w / 2 + dx, t) for j in range(n) for dx, t in ((0.0, 0.18), (0.55, 0.6), (1.99, 0.6))]
        top.append((w / 2, 0.18))
        ring = top + [(x, -t) for x, t in reversed(top)]
        rows.append([geo.Vector((x0 + x, p.y, p.z)) + up * t for x, t in ring])
    for r, q in zip(rows, rows[1:], strict=False):
        k.at()
        i0, i1 = k._add(r), k._add(q)
        ln = len(r)
        for i in range(ln):
            j = (i + 1) % ln
            groove = i % 3 == 2 if i < ln // 2 else (ln - 2 - i) % 3 == 2
            k.poly([i0 + j, i0 + i, i1 + i, i1 + j], "ribbonlow" if groove else "ribbon")
    k.at(x0, yb, lay.ZB + 2.5).box(w, 3.0, 2.0, "ribbonlow")
    return [k.make("bits_ribbon", m["bits"], 60)]


def speaker_plug(m, uv):
    k = bits.Kit(uv)
    x, y, n = lay.PL15
    k.at(lay.X(x), lay.Y(y), lay.ZB + 2.6).box(n * 2.54 + 0.6, 4.0, 8.0, "black", floor=True)
    return [k.make("bits_plugs", m["bits"])]


def video(m, x=136.8, z=17.0):
    """Inside of the video socket: (what leaves with the socket, the nut with its solder tag)."""
    d = case.D
    body = [
        geo.cylinder("thread", 4.7, d - 8.0, d + 1.0, "y", m["steel"], (x, z), 20),
        geo.cylinder("insul", 3.1, d - 10.5, d - 7.9, "y", m["nylon"], (x, z), 16, 0.3),
        geo.cylinder("stub", 0.8, d - 13.5, d - 10.4, "y", m["tin"], (x, z), 8),
    ]

    def ring(name, r, n, a, b):
        def lp(q, y, k):
            return geo.xz(
                [
                    (x + q * math.cos(math.tau * (i // k) / n), z + q * math.sin(math.tau * (i // k) / n))
                    for i in range(n * k)
                ],
                y,
            )

        inner = [(x + 4.95 * math.cos(math.tau * i / n), z + 4.95 * math.sin(math.tau * i / n)) for i in range(n)]
        return geo.loft(name, [lp(r, a, 1), lp(r, b, 1), geo.xz(inner, b), geo.xz(inner, a)], m["tin"], closed=True)

    nut = [ring("inut", 8.6, 6, d - 6.4, d - 3.4), ring("itag", 7.4, 24, d - 3.3, d - 2.7)]
    nut.append(geo.box("itag", (3.0, 0.6, 7.0), (x - 4.5, d - 3.0, z + 5.6), m["tin"], 0))
    return body, nut
