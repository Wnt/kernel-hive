"""ZX81: what is behind the openings of its left side and rear, the plugs, the UK 700 power supply and the leads."""

import math

import geo
from commodore import rounded
from machines import tv_fidelity14 as tv
from machines import zx81_case as case

try:
    from mathutils import Vector
except ImportError:
    Vector = None

FACE_X = -75.5  # faces the plugs push against


def circle(r, y, n=18):
    return geo.xz([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def turned(parts, at, rz=90.0):
    """Parts built round the y axis, facing +y, put at `at` and turned: 90 faces them to the left."""
    for o in parts:
        geo.move(o, at, (0, 0, rz))
    return parts


def jack(m, y):
    """3.5 mm socket: a black block with a ring round its mouth."""
    b = geo.loft("jack", [circle(r, y, 20) for r, y in ((2.6, 0), (4.0, 0), (4.0, -1.0), (3.4, -1.1), (3.4, -1.9), (4.0, -2.0), (4.0, -3.0), (3.4, -3.1), (3.4, -3.9), (4.0, -4.0), (4.0, -6.0))], m["soft"])
    geo.cut(b, [geo.cylinder("t", 1.85, -4, 2, "y", None, (0, 0), 18)], m["void"])
    p = [b, geo.loft("collar", [circle(2.95, 0), circle(2.95, 0.9), circle(2.7, 1.1), circle(1.9, 1.1), circle(1.85, -0.6)], m["ring"], False, False)]
    p.append(geo.box("jackbody", (10.5, 7.0, 11.0), (0, -9.4, -6.4), m["soft"], 0.3, 1))
    return turned(p, (FACE_X, y, case.JACK_Z))


def side(m):
    p = [o for y in case.JACKS.values() for o in jack(m, y)]
    y = -7.0  # the tin of the modulator lies behind a grey gasket
    q = [geo.box("gasket", (22, 1.0, 19), (0, y - 0.9, -10), m["gasket"], 0)]
    q.append(geo.loft("sleeve", [circle(4.1, y, 28), circle(4.1, -0.4, 28), circle(3.8, 0, 28), circle(3.2, 0, 28), circle(3.2, -0.6, 28)], m["nickel"], False, False))
    q.append(geo.cylinder("insul", 3.2, y, -0.45, "y", m["tan"], (0, 0), 28))
    q.append(geo.cylinder("bore", 1.5, y, -0.38, "y", m["void"], (0, 0), 16))
    p += turned(q, (FACE_X, *case.TV))
    p.append(geo.box("fill_shade", (0.4, 96, 17), (-66.5, 119, 6.0), m["void"], 0))
    return p


def rear(m):
    """The board's edge in the slot: 23 ways a side less the key at the third."""
    x0, x1 = 12.0, 72.2
    z = 7.7
    edge = geo.box("board", (x1 - x0, 12, 1.55), ((x0 + x1) / 2, 160.0, z), m["board"], 0)
    geo.cut(edge, [geo.box("t", (1.3, 8, 4), (18.7, 164, z - 1), None, 0)], m["board"])
    p = [edge, geo.box("fill_board", (134, 138, 1.55), (0, 85, z), m["void"], 0)]
    p.append(geo.box("fill_shade", (66, 0.4, 15), (42, 154.2, 3.8), m["void"], 0))
    for i in range(23):
        if i != 2:
            p += [geo.box("way", (1.5, 6.5, 0.04), (13.6 + i * 2.54, 162.5, q), m["tin"], 0) for q in (z - 0.04, z + 1.55)]
    return p


# --- plugs, facing +y from the face they push against ------------------------------------------

PHONO_END, DC_END = 32.0, 32.0


def phono_plug(m):
    skirt = geo.loft("skirt", [circle(4.25, -5.0), circle(4.25, 3.0), circle(4.65, 3.2), circle(4.65, -5.0)], m["nickel"], False, False)
    geo.cut(skirt, [geo.box("t", (1.0, 7.0, 12), (0, -4.5, -6), None, 0)], m["nickel"])
    geo.cut(skirt, [geo.box("t", (12, 7.0, 1.0), (0, -4.5, -0.5), None, 0)], m["nickel"])
    p = [skirt, geo.cylinder("flange", 4.9, 2.4, 3.4, "y", m["nickel"], (0, 0), 18)]
    p.append(geo.loft("grip", [circle(r, y, 16) for r, y in ((5.5, 3.4), (6.0, 3.9), (6.0, 16.0), (5.2, 18.6), (3.6, 19.4), (2.4, PHONO_END))], m["case"]))
    return p + [geo.cylinder("rib", 4.1 - i * 0.22, 20.8 + i * 2.5, 22.2 + i * 2.5, "y", m["lead"], (0, 0), 14) for i in range(4)]


def aerial_plug(m):
    """Coaxial plug of the computer's own lead: bare metal collar, grained grip, ribs at its neck only."""
    p = [geo.cylinder("nose", 4.6, -5.5, 5.0, "y", m["nickel"], (0, 0), 18)]
    p.append(geo.loft("grip", [circle(r, y, 18) for r, y in ((5.9, 4.2), (6.4, 4.7), (6.4, 15.5), (5.4, 19.5), (3.8, 20.4), (2.6, tv.PLUG_END))], m["case"]))
    return p + [geo.cylinder("rib", 4.3 - i * 0.22, 21.4 + i * 2.7, 23.0 + i * 2.7, "y", m["lead"], (0, 0), 14) for i in range(4)]


def jack_plug(m):
    """3.5 mm jack on the 9 V lead."""
    p = [geo.cylinder("shank", 1.75, -3, 2.2, "y", m["nickel"], (0, 0), 14), geo.cylinder("collar", 2.9, 1.2, 2.6, "y", m["nickel"], (0, 0), 16)]
    p.append(geo.loft("grip", [circle(r, y, 16) for r, y in ((4.0, 2.4), (4.4, 2.9), (4.4, 15.0), (3.9, 15.8), (3.0, 16.2), (2.2, DC_END))], m["lead"]))
    return p + [geo.cylinder("rib", 3.9 - i * 0.22, 17.2 + i * 2.5, 18.7 + i * 2.5, "y", m["lead"], (0, 0), 12) for i in range(5)]


# --- power supply ---------------------------------------------------------------------------------

# Sizes from a camera fitted to five video frames, tied to the 84.5 mm of the top: zx81.sources.md
TW, TD = 59.2, 84.5  # its top
PW, PD, PZ = 67.0, 97.2, 20.5  # the ridge round its waist, where the two halves meet, and its height
BW, BD = 59.2, 86.2  # its underside
PSU_H, PSU_RISE = 56.8, 0.37
PSU_DC, PSU_AC = (PW / 2 - 1.8, -34.6, 17.4), (0.0, PD / 2 - 1.6, 17.0)


def psu_top(y):
    """Flat, then one soft bend and a straight rise to the marked end."""
    d, w = y - 17.0, 9.0
    return PSU_H + PSU_RISE * (max(d, 0) if abs(d) >= w else (d + w) ** 2 / (4 * w))


def supply(m, arts):
    """UK 700; the end with the mark is the rear (+y). Its walls widen down to the ridge and narrow again below it; the 9 V lead
    leaves plain through a square opening under the ridge on the right near the front, the mains lead under it in the middle of the rear."""
    a, b = TD / 2, PD / 2
    sec = lambda yt, yl, arc=None: case.section(yt, psu_top(yt), yl, PZ, 2.0, None, PW / 2, (PW - TW) / 2, PW / 2 - 6.0, arc=arc)  # noqa: E731
    ends = case.rounded_end(2.5, 2.0)
    loops = [sec(v - a, v - b, arc) for v, arc in ends]
    loops += [sec(y, y * b / a) for y in (7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27)]
    loops += [sec(a - v, b - v, arc) for v, arc in reversed(ends)]
    body = geo.loft("psu", loops, m["case"])
    geo.shade(body, math.radians(40))
    low = [(PW, PD, 2.5, PZ - 0.15), (BW + 0.4, BD + 0.6, 2.5, 1.0), (BW - 0.4, BD - 0.2, 2.2, 0.3), (BW - 2.0, BD - 2.0, 1.6, 0.0)]
    base = geo.loft("psubase", [geo.xy(geo.rrect(w, d, r, 4), z) for w, d, r, z in reversed(low)], m["case"])
    x, y, z = PSU_DC
    geo.cut(base, [geo.box("t", (9.0, 7.0, 7.0), (x, y, PZ - 5.8), None, 0)], m["void"])
    geo.shade(base, math.radians(40))
    p = [case.soften(body), case.soften(base)]
    ox, oy = -30.0, -TD / 2  # corner the marks were measured from
    on = lambda y: psu_top(y) + 0.18  # noqa: E731
    flat = 1 / math.hypot(1, PSU_RISE)  # the marks keep their height along the slope
    lay = lambda loops_: [[(x, y * flat) for x, y in q] for q in loops_]  # noqa: E731
    p.append(case.rim_line(m, arts, 48.6, (ox + 5.2, oy + 74.4, psu_top(oy + 74.4) + 0.07), (0, 1, PSU_RISE)))
    p.append(case.raised("psusinclair", lay(arts["sinclair_psu"]), (ox + 5.2, oy + 74.4, on), 0.6, m["case"], m["case"]))
    p.append(case.raised("psutext", lay(arts["psutext"]), (ox + 5.5, oy + 67.3, on), 0.5, m["red"], m["red"], 0.05))
    p.append(rounded(m, arts, "psulabel", 28.4, 22.0, 0.8, (ox + 42.0, oy + 13.6, PSU_H + 0.06), (1, 0, 0), (0, 1, 0)))
    x, y, z = PSU_AC
    p += [geo.cylinder("relief", 4.4 - i * 0.2, y + i * 3.3, y + 2.2 + i * 3.3, "y", m["lead"], (x, z), 14) for i in range(6)]
    p.append(geo.cylinder("relief", 3.3, y, y + 20.5, "y", m["lead"], (x, z), 12))
    return p


def far_psu(m):
    a, b = TD / 2, PD / 2
    sec = lambda y, yl: case.section(y, psu_top(y), yl, PZ, 1.0, None, PW / 2, (PW - TW) / 2, PW / 2 - 3, n=1)  # noqa: E731
    top = geo.loft("f", [sec(-a, -b), sec(9, 9), sec(17, 17), sec(25, 25), sec(a, b)], m["case"])
    return [top, geo.loft("f", [geo.xy(geo.rrect(w, d, 2, 1), z) for w, d, z in ((BW, BD, 0), (PW, PD, PZ))], m["case"])]


# --- leads ----------------------------------------------------------------------------------------


def flow(pts, per=5):
    """Dense points of a smooth curve led by pts (cubic B-spline from the first to the last): geo.tube alone swings
    between points that are unevenly spaced."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(len(p) - 3):
        a, b, c, d = p[i : i + 4]
        for k in range(per):
            t = k / per
            out.append((a * (1 - t) ** 3 + b * (3 * t**3 - 6 * t * t + 4) + c * (-3 * t**3 + 3 * t * t + 3 * t + 1) + d * t**3) / 6)
    return [*out, p[-2]]


def twin_lead(m, pts):
    """Flat 9 V lead: two black cores, a narrow white stripe along one of them."""
    p = flow(pts)
    off, line = [], []
    for i in range(len(p)):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        s = Vector((-d.y, d.x, 0)).normalized()
        off.append(s * 0.95)
        line.append(p[i] + s * (0.95 + 0.82 * 0.5) + d.cross(s) * 0.82 * 0.87)
    cores = [geo.tube("twin", [q + s * k for q, s in zip(p, off, strict=True)], 1.0, m["lead"], 8, 1) for k in (-1, 1)]
    return [*cores, geo.tube("stripe", line, 0.3, m["leadwhite"], 5, 1)]


def cables(m, at_pc, at_tv, at_psu):
    # aerial lead: phono at the computer, round the left of the set, coaxial plug on the set
    x, y, z = at_pc[0] + FACE_X, at_pc[1] + case.TV[0], at_pc[2] + case.TV[1]
    p = turned(phono_plug(m), (x, y, z))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    p += turned(aerial_plug(m), (ax, ay, az), 0.0)
    s, e, t = x - PHONO_END + 2, ay + tv.PLUG_END - 2, at_tv[1]
    p.append(geo.tube("aerial", flow([(s, y, z), (s - 14, y, z - 0.9), (s - 32, y + 3, z - 5.6), (s - 52, y + 10, z - 13.0), (s - 74, y + 26, 2.6), (-204, t + 36, 2.4), (-214, t + 130, 2.4), (-206, t + 236, 2.4),
                                 (-168, t + 290, 2.4), (-104, t + 298, 2.6), (ax + 30, t + 288, 16), (ax + 28, t + 262, 46), (ax + 13, t + 238, 65), (ax + 2, e + 9, az), (ax, e, az)], 6),
                      2.2, m["lead"], 10, 1))  # fmt: skip
    # 9 V lead: out of the supply on its right, forward, into the socket nearest the front
    y, z = at_pc[1] + case.JACKS["9V DC"], at_pc[2] + case.JACK_Z
    p += turned(jack_plug(m), (x, y, z))
    s = x - DC_END + 2
    sx, sy, sz = (at_psu[i] + PSU_DC[i] for i in range(3))
    p += twin_lead(m, [(s, y, z), (s - 12, y, z - 1.2), (s - 28, y + 2, z - 7.5), (s - 48, y + 9, 1.8), (s - 82, y + 36, 1.3), (sx + 34, sy - 100, 1.3), (sx + 38, sy - 40, 1.4), (sx + 31, sy - 8, 5.5), (sx + 20, sy - 2, sz - 4.0), (sx + 8, sy, sz - 0.4), (sx - 3, sy, sz)])
    # mains leads, over the rear edge of the desk
    sx, sy, sz = (at_psu[i] + PSU_AC[i] for i in range(3))
    p.append(geo.tube("psumains", flow([(sx, sy + 19, sz), (sx, sy + 33, sz - 1.0), (sx, sy + 48, sz - 6.0), (sx - 1, sy + 68, 5.0), (sx - 4, sy + 100, 3.0), (sx + 4, sy + 180, 3.0), (sx + 2, 330, 3.0)]), 2.9, m["lead"], 10, 1))
    cx, cy, cz = tv.CORD
    run = flow([(cx, cy + 10, cz - 2), (cx, cy + 22, cz - 5.5), (cx + 1, cy + 36, 4.6), (cx + 4, cy + 56, 3.4), (cx + 12, cy + 90, 3.4), (cx + 14, cy + 130, 3.4), (cx + 12, 330 - t, 3.4)], 3)
    q = tv.mains(m, run[2:])
    return p + turned(q, at_tv, 0.0)
