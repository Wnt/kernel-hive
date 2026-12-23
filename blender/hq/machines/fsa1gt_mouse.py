"""Panasonic FS-JM1-H: the grey MSX mouse of the FS-A1GT, made by Mitsumi and sold under six names. Lead at +y, stands on z = 0.

SCALED    62 W x 94 L mm, from photos square to the top and the underside, set by the nose of its nine-pin plug.
ESTIMATE  height 32 mm and the arch from front to back: no photo from the side. Sources: fsa1gt.sources.md.
"""

import math

import geo
from machines import fsa1gt_ports as fp

NOSE, TAIL, ROUND = 47.0, -47.0, 31.0  # the tail is a half circle of this radius
SEAM = 9.4
CENTRE = -8.0


def outline(n=9):
    """Half circle at the tail, sides that close in by 5.5 mm each, small front corners."""
    y0, front, r = TAIL + ROUND, 25.5, 6.5
    half = [(ROUND * math.sin(math.pi / 2 * i / n), y0 - ROUND * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    end = NOSE - r
    for i in range(1, 8):
        t = i / 7
        half.append((ROUND - (ROUND - front) * t**1.6, y0 + (end - y0) * t))
    half += [(front - r + r * math.cos(a), end + r * math.sin(a)) for a in (math.pi / 2 * i / 5 for i in range(1, 6))]
    half += [(12.0, NOSE), (5.0, NOSE)]
    return half + [(-x, y) for x, y in half[:0:-1]]


EDGE = outline()


def inset(d):
    """The outline, `d` mm smaller all round."""
    out = []
    for i, (x, y) in enumerate(EDGE):
        (ax, ay), (bx, by) = EDGE[i - 1], EDGE[(i + 1) % len(EDGE)]
        s = math.hypot(bx - ax, by - ay)
        out.append((x - (by - ay) / s * d, y + (bx - ax) / s * d))
    return out


def half(y):
    """Half width of the outline at this depth."""
    side = [(q, x) for x, q in EDGE if x >= 0]
    for (a, u), (b, v) in zip(side, side[1:], strict=False):
        if a <= y <= b and b > a:
            return u + (v - u) * (y - a) / (b - a)
    return 0.01


def round_off(t, n):
    return max(0.0, 1 - min(max(t, 0.0), 1.0) ** n) ** (1 / n)


def top(x, y):
    """Height of the shell: a dome over the half circle of the tail that sinks to the buttons and ends in a steep front."""
    a = max(0.0, (y + 16) / 63)
    ends = round_off((TAIL + ROUND - y) / ROUND, 2.3) * round_off((y - NOSE + 7) / 7, 3)
    return SEAM + (32.0 - 11.0 * a * a - SEAM) * ends * round_off(abs(x) / half(y), 2.5 + 1.2 * a * a)


def button(name, s, mat, grow, up, front):
    """Lies on the shell: 18 mm wide at the front and 9 mm at its rear end; `grow` widens it for the gap round it."""
    rows = []
    for i in range(8):
        t = i / 7
        y = 27.6 - grow + (front - 27.6 + grow) * t
        k = max(0.0, min(1.0, (y - 27.6) / 19.4))
        a, b = 2.6 - grow, 11.6 + 8.6 * k + grow
        low = 0.7 if i in (0, 7) and up > 0.3 else 0.0  # softened ends
        pts = []
        for j in range(6):
            u = (0, 0.08, 0.35, 0.65, 0.92, 1)[j]
            x = a + (b - a) * u
            z = top(x, min(y, NOSE - 1.2)) + up - low - (0.6 if j in (0, 5) and up > 0.3 else 0)
            pts.append((s * x, z))
        pts += [(s * b, pts[-1][1] - 3.5), (s * a, pts[0][1] - 3.5)]
        rows.append(geo.xz(pts, y))
    ob = geo.loft(name, rows, mat)
    geo.shade(ob, math.radians(40))
    return ob


def mouse(m, arts):
    k = m["mouse"]
    low = [(3.4, 1.0), (1.4, 2.0), (0.5, 4.0), (0.2, 8.4)]
    p = [geo.loft("under", [geo.xy(inset(d), z) for d, z in low], k), geo.loft("seam", [geo.xy(inset(0.9), z) for z in (8.2, 9.6)], m["void"], False, False)]
    loops = [geo.xy(inset(0.0), 9.0)]
    for d in (0.9995, 0.996, 0.985, 0.965, 0.935, 0.89, 0.82, 0.72, 0.59, 0.44, 0.28, 0.12):
        q = [(x * d, CENTRE + (y - CENTRE) * d) for x, y in EDGE]
        loops.append([(x, y, top(x, y)) for x, y in q])
    shell = geo.loft("shell", loops, k, False)
    geo.shade(shell, math.radians(50))
    p.append(shell)
    for s in (-1, 1):
        p += [button("gap", s, m["void"], 0.7, 0.12, NOSE + 0.12), button("button", s, m["mbutton"], 0.0, 0.8, NOSE + 0.5)]
    # name plate in the tail, across the seam of the shell
    def tail(r, half, z0, z1):
        return lambda u, v: (r * math.sin(2 * u * half), TAIL + ROUND - r * math.cos(2 * u * half), z0 + (z1 - z0) * (v + 0.5))

    h = 3.0
    w = h * arts["panasonic"][1]
    p.append(geo.wrap_decal("nameplate", tail(ROUND + 0.12, 0.38, 9.7, 14.3), m["void"], (0, 0, 0, 0), 8, 1))
    p.append(geo.wrap_decal("name", tail(ROUND + 0.2, w / 2 / ROUND, 12.0 - h / 2, 12.0 + h / 2), m["decal"], arts["panasonic"][0], 8, 1))
    # what it slides on: a bar under the buttons, a curved pad behind the ball
    p += [geo.box("pad", (31, 5.4, 1.4), (0, 39.5, 0), m["cream"], 0.4, 1), geo.box("pad", (22, 5.4, 1.4), (0, -25, 0), m["cream"], 0.4, 1)]
    p.append(geo.cylinder("disc", 17.2, 0.7, 1.4, "z", m["soft"], (0, 4), 28))
    p.append(geo.cylinder("ball", 7.0, 0.1, 1.2, "z", m["groove"], (0, 4), 18))
    return p + [geo.move(o, (0, NOSE - 0.5, 10.5)) for o in strain(m["mlead"], 3, 13)]


def strain(mat, n, ln):
    """Sleeve with cross ribs: a row of square plates round the lead."""
    p = [fp.lathe("core", [(2.7, 0), (2.5, ln)], mat, n=10)]
    for i in range(n):
        s = 9.0 - i * 0.8
        p.append(geo.box("rib", (s, 2.2, s * 0.8), (0, 1.4 + i * (ln - 2.4) / n, -s * 0.4), mat, 0.5, 1))
    return p


def plug(m):
    """Nine-pin plug on a socket whose edge is at y = 0: bare steel nose, long black body with a ribbed field, plain sleeve."""
    p = [geo.loft("nose", [geo.xz(geo.rrect(17.4, 9.2, 1.6, 2), y) for y in (-4.6, 3.0)], m["msteel"], False, False)]
    sec = lambda w, h, y: geo.xz([(-w / 2, -h / 2 + 2), (-w / 2 + 2, -h / 2), (w / 2 - 2, -h / 2), (w / 2, -h / 2 + 2), (w / 2, h / 2 - 2), (w / 2 - 2, h / 2), (-w / 2 + 2, h / 2), (-w / 2, h / 2 - 2)], y)  # noqa: E731
    p.append(geo.loft("body", [sec(20.8, 12.8, 1.8), sec(21.6, 13.6, 2.4), sec(21.6, 13.6, 34.4), sec(20.4, 12.4, 35.2)], m["soft"]))
    for i in range(9):
        p.append(geo.box("grip", (13, 0.7, 0.5), (0, 18.4 + i * 1.6, 6.7), m["soft"], 0))
    p.append(fp.lathe("sleeve", [(4.2, 35), (3.7, 45), (4.3, 45.4), (4.3, 46.8), (2.6, 47.2)], m["soft"], n=12))
    return p


def lead(m, port, at, yaw):
    """From the socket in the flank (faces +x) out, through the ferrite sleeve, one open loop, into the nose of the mouse."""
    x, y, z = port
    p = fp.turn(plug(m), port, -90)
    s, c = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    tip = lambda d: (at[0] - s * (NOSE + d), at[1] + c * (NOSE + d))  # noqa: E731
    (ax, ay), (bx, by) = tip(8), tip(28)
    r = 2.1
    f0, f1 = (x + 96, y + 62), (x + 100, y + 90)
    way = [(x + 45, y, z), (x + 53, y + 0.5, z - 1.5), (x + 70, y + 8, 5.5), (x + 87, y + 32, r + 0.6), (*f0, 5.2), (*f1, 5.2), (x + 108, y + 118, r + 0.5), (x + 128, y + 142, r), (x + 154, y + 138, r), (x + 162, y + 108, r), (x + 148, y + 74, r), (x + 134, y + 46, 2.4), (bx, by, 6.0), (ax, ay, 10.5)]
    p.append(geo.tube("mlead", way, r, m["mlead"], 7, 5))
    ln = math.hypot(f1[0] - f0[0], f1[1] - f0[1])
    core = fp.lathe("ferrite", [(2.6, 0), (7.4, 0.4), (8.0, 1.2), (8.0, ln - 1.2), (7.4, ln - 0.4), (2.6, ln)], m["mlead"], n=16)
    return [*p, geo.move(core, (*f0, 8.0), (0, 0, -math.degrees(math.atan2(f1[0] - f0[0], f1[1] - f0[1]))))]


def far(m):
    return [geo.loft("f", [geo.xy(inset(2.0), 1), geo.xy(inset(0.0), 9), *[[(x * d, CENTRE + (y - CENTRE) * d, top(x * d, CENTRE + (y - CENTRE) * d)) for x, y in EDGE] for d in (0.97, 0.85, 0.5)]], m["mouse"])]
