"""Deskpro EN SFF, front and sheet metal. Unit frame: x 0 in the middle, y 0 the foremost point of the front, z 0 the
underside of the pan (the feet reach FOOT below it), millimetres. Sizes and sources: deskproen.sources.md.
"""

import math

import geo
import parts
import ports

from machines import deskproen_live as live
from machines.deskproen_kit import cling, curve, tree

W, D, H, FOOT = 317.5, 370.8, 90.4, 2.0
EDGE = 82.8  # the face ends in a definite edge, a flat bevel runs from it to the top
SEAM = 21.6  # joint of plastic front and sheet lid
JOINT = 15.4  # joint of the upper front and the control strip
WALL = 2.5
BASE = 154.2  # half width of the pan; the lid overlaps it
FRONT = curve([(0, 8.8), (2, 7.6), (6, 7.1), (14.4, 6.9), (22, 5.8), (30, 4.4), (42, 2.1), (54, 0.6), (65, 0), (75, 0.5), (EDGE, 1.7), (90, 2.9)])
CD = (61.1, 45.6, 10.8)  # middle of the 5.25-inch front in x, its lower edge, its depth
FD = (81.5, 93.0)  # middle and width of the diskette opening


def deck(z):
    """Depth of the sunk panel right of the plain field: meets the front again at its lower edge."""
    return 11.0 if z > 45 else 11.0 - 4.2 * ((45 - z) / 29.8) ** 1.2


def profile(z0, z1, n=22, cap=True):
    """Front line from z0 up to z1; with `cap` it goes on round the top edge to the joint with the lid."""
    p = [(FRONT(z0 + (z1 - z0) * i / n), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    return p + ([(9.0, 89.3), (10.4, 90.1), (12.4, H), (SEAM - 0.3, H)] if cap else [])


def hollow(name, line, zlow, half, mat, floor=True):
    """Moulding with the section `line` (y, z), its ends closed, open at the back; wall WALL."""
    back = SEAM - 0.3
    ob = geo.prism(name, [*line, (back, zlow)], "x", -half, half, mat, 0.9, 2)
    ztop = line[-1][1]
    inner = []
    for i, (y, z) in enumerate(line):  # moved inwards along the normal
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        t = geo.Vector((b[0] - a[0], b[1] - a[1])).normalized()
        inner.append((y + t.y * WALL, z - t.x * WALL))
    low = zlow + (WALL if floor else -1)
    inner = [(y, min(max(z, low), ztop - WALL)) for y, z in inner if z > low - 0.5]
    inner = [(inner[0][0], low), *inner[1:]]
    end = inner[-1][1]
    geo.cut(ob, [geo.prism("c", [*[q for q in inner if q[0] < back - 1], (back + 9, end), (back + 9, low)], "x", -half + WALL, half - WALL, None)])
    return ob


def drawn_in(ob):
    """The front gets narrower towards its foot: 158.75 mm half width at mid height, 153.5 at the bottom."""
    for v in ob.data.vertices:
        if abs(v.co.x) > 150:
            v.co.x -= math.copysign(5.2 * (max(0.0, 34 - v.co.z) / 34) ** 1.4, v.co.x)


def sheet(name, grid, thick, mat):
    """Moulded skin from rows of points; `thick` is the vector to its back."""
    t = geo.Vector(thick)
    loops = []
    for row in grid:
        row = [geo.Vector(p) for p in row]
        loops.append([*row, *(p + t for p in reversed(row))])
    return geo.loft(name, loops, mat)


def scoop(m):
    """Finger-wide hollow at the left with the maker's name: runs from the front into the case, a dark gap at its deep end."""
    x0, x1, z0, z1 = -149.9, -99.5, 21.6, 81.6
    zs = [z0, *(z for _y, z in profile(JOINT, EDGE, 20, False) if z0 + 0.5 < z < z1 - 0.5), z1]  # the same heights as the front, so the two agree
    us = [-0.05, 0.02, 0.15, 0.3, 0.45, 0.6, 0.72, 0.86, 1.0]
    # the first column runs on behind the edge of the opening, so that the hollow starts without a gap
    skin = sheet("scoop", [[(x0 + (x1 - x0) * u, FRONT(z) - 0.05 + 15.6 * max(u, 0) ** 2.3, z) for z in zs] for u in us], (0, 1.8, 0), m["shell"])
    out = [skin]
    for z, s in ((z1, 1), (z0, -1)):  # flat roof and floor of the hollow
        pts = [(x0 + 4, FRONT(z) + 1.6), (x1 + 0.2, FRONT(z) + 1.6), (x1 + 0.2, 23), (x0 + 30, 23)]
        out.append(geo.prism("scoopend", pts, "z", z, z + 1.6 * s, m["shell"]))
    side = [(FRONT(z) + 0.6, z) for z in zs]
    out.append(geo.prism("scoopwall", [*side, (23, z1), (23, z0)], "x", x1, x1 + 1.8, m["shell"]))
    out.append(geo.box("fill_scoop", (9, 1, 60), (x1 - 4, 23.2, 22.5), m["void"], 0))
    return out


def upper(m, arts):
    """The large front moulding with its openings, linings and prints."""
    ob = hollow("bezel", profile(JOINT, EDGE, 20), JOINT, W / 2, m["shell"])
    geo.cut(ob, [geo.box("c", (50.4, 40, 60.0), (-124.7, 0, 21.6), None, 0)])
    # opening for the drives: its side walls slope, its lower edge dies out where the sunk panel meets the front
    a, b = [(-23.6, -6), (149.4, -6), (136.2, 14), (-13.6, 14)], 83.0
    geo.cut(ob, [geo.prism("c", a, "z", 16.2, b - 1.4, None)])
    drawn_in(ob)
    out = [ob, *scoop(m)]
    zs = [16.2 + 65.4 * i / 14 for i in range(15)]
    for xa, xb in ((-23.6, -13.6), (149.4, 136.2)):
        s = 1 if xa > 0 else -1
        grid = [[(xa + (xb - xa) * u + 0.25 * s * (1 - u), FRONT(z) + 0.05 + (deck(z) + 0.55 - FRONT(z)) * u, z) for z in zs] for u in (0, 1)]
        out.append(sheet("cheek", grid, (1.6 * s, 0.4, 0), m["shell"]))
    out.append(geo.prism("lintel", [(FRONT(81.6) + 0.5, 81.6), (16, 81.6), (16, 83.0), (FRONT(82.6) + 0.7, 83.0)], "x", -23.8, 149.6, m["shell"]))
    # sunk panel below the disc drive, with the opening of the diskette drive
    line = [(deck(z), z) for z in [16.0 + 29.6 * i / 10 for i in range(11)]]
    low = geo.prism("sunk", [*line, (line[-1][0] + 2.4, 45.6), (line[-1][0] + 2.4, 16.0)], "x", -14.2, 138.0, m["shell"])
    geo.cut(low, [geo.prism("c", mouth(NICHE), "y", 0, 30, None)])
    out += [low, *diskette(m, arts)]
    t = tree(ob, low, out[1])
    y = (0, 1, 0)
    out.append(cling(t, m, arts, "logored", 34.4, (-131.0, -5, 49.5), (1, 0, 0), (0, 0, 1), y, 12, 2))
    out.append(cling(t, m, arts, "win", 19.3, (2.6, -5, 30.75), (1, 0, 0), (0, 0, 1), y, 1, 9))
    out.append(cling(t, m, arts, "intel", 19.7, (23.9, -5, 29.6), (1, 0, 0), (0, 0, 1), y, 1, 7))
    return out


NICHE = 2.6  # the diskette opening narrows by this much from the panel's face inwards


def mouth(k):
    """Outline (x, z) of the diskette opening, k wider at the sides and the top."""
    a, b, z = FD[0] - FD[1] / 2 - k, FD[0] + FD[1] / 2 + 3 * k, 39.0 + 0.7 * k  # the right side slopes wider
    return [(a, 17.5), (b, 17.5), (b, z - 1.5), (b - 1.5, z), *((x, z + 1.6 * bump(x)) for x in (105, 99, 94, 88.5, 83, 77.5, 72, 67, 61)), (a + 1.5, z), (a, z - 1.5)]


def bump(x):
    """0 to 1: the finger dip in the middle of the diskette slot, 44 mm wide."""
    u = (x - 83.0) / 22.0
    return (1 - u * u) ** 2 if abs(u) < 1 else 0.0


def diskette(m, arts):
    """Sunk 3.5-inch front. The slot is 4.8 mm high, 90 mm wide; its lower lip dips and its upper edge rises in the middle.
    Below it the face rolls outwards."""
    x0, x1, z0 = FD[0] - FD[1] / 2, FD[0] + FD[1] / 2, 17.5
    # it runs on to the edge of the opening on both sides, below the slopes of the niche
    xs = [x0 - 2.7, x0, 50, 61, 67, 72, 77.5, 83, 88.5, 94, 99, 105, 116, x1, x1 + 7.9]

    def face(x, k):
        """Point at height k = 0..1 between the foot and the lip."""
        b = bump(x)
        top = 33.7 - 4.6 * b
        z = z0 + (top - z0) * k
        near = max(0.0, 1 - (top - z) / (3.5 + 6 * b))
        return (x, deck(z) + 0.4 + (2.2 + 4.5 * b) * near**2, z)

    ks = [0, 0.16, 0.45, 0.6, 0.72, 0.82, 0.9, 0.96, 1]
    ob = sheet("fdface", [[face(x, k) for k in ks] for x in xs], (0, 1.6, 0), m["shell"])
    lx, lz = 55.3, 23.2
    geo.cut(ob, [geo.cylinder("c", 2.3, 0, 20, "y", None, (lx, lz), 20)])
    out = [ob]
    # sloping sides and top of the niche, then its straight part; the lip's roll runs out to the panel on both sides
    rim = [[geo.Vector((x, deck(z) + d, z)) if d < 9 else geo.Vector((x, 25.5, z)) for x, z in mouth(k)] for k, d in ((NICHE + 0.2, 0.05), (NICHE * 0.45, 1.3), (0, 4.2), (0, 9))]
    fr = geo.loft("fdniche", [[p[i] for i in range(1, len(p))] + [p[0]] for p in rim], m["shell"], False, False)
    out.append(fr)
    out += live.behind_flap(m) + live.flap(m, bump)
    out += live.tag("button_fd0", geo.cylinder("fdeject", 4.8, 0.2, 18, "y", m["button"], (116.5, 23.9), 18, 0.8))
    y = face(lx, (lz - z0) / (33.7 - z0))[1]
    dome = [(ports.circle(2.35, 12), y + 2.4), (ports.circle(2.0, 12), y + 0.9), (ports.circle(1.0, 12), y + 0.25)]
    out += live.tag("lamp_fd0", ports.turned("lamp", dome, m["led"], lx, lz, False, True))
    return out


def lamp(m, name, x, z, y, r=2.0):
    """Green lamp, dark while off, in a round dish."""
    ring = [(ports.circle(r + 0.8, 18), y + 0.1), (ports.circle(r + 0.5, 18), y - 0.35), (ports.circle(r, 18), y - 0.2), (ports.circle(r - 0.1, 18), y + 1.6)]
    dome = [(ports.circle(r - 0.1, 12), y + 1.4), (ports.circle(r * 0.8, 12), y + 0.7), (ports.circle(r * 0.35, 12), y + 0.35)]
    return [ports.turned("lamprim", ring, m["shell"], x, z), *live.tag(name, ports.turned("lamp", dome, m["led"], x, z, False, True))]


def strip(m, arts):
    """The separate lower moulding: lamps, power button, sound jacks, model name; seven openings underneath."""
    line = [(FRONT(z), z) for z in (0.0, 0.7, 2, 4, 7, 10, JOINT - 0.4)] + [(SEAM - 0.3, JOINT - 0.4)]
    ob = hollow("strip", line, 0.0, 158.75, m["strip"])
    drawn_in(ob)
    geo.cut(ob, [geo.box("c", (30, 7.4, 8), (x, 16.4, -4), None, 0) for x in (-126.5, -82.5, -39, 3.9, 46.4, 88.2, 130.4)])
    bx, bz, bw, bh = -73.9, 6.9, 25.4, 6.6
    geo.cut(ob, [geo.prism("c", geo.rrect(bw, bh, 0.5, 2, bx, bz), "y", 0, 18, None)])
    dish = [(15.7, 7.0), (33.2, 7.0)]
    for x, z in dish:
        geo.cut(ob, [geo.cylinder("c", 6.1, 4, 18, "y", None, (x, z), 24)])
    for x in (-101.4, -46.8):
        geo.cut(ob, [geo.cylinder("c", 2.0, 4, 18, "y", None, (x, 6.6), 16)])
    out = [ob]
    out.append(geo.box("fill_strip", (300, 7.6, 0.5), (0, 16.6, 3.2), m["void"], 0))
    # recess with the button in it: the button's own face leans like the strip
    y = FRONT(bz)
    frame = [geo.xz(geo.rrect(bw + a, bh + a, 0.6, 2, bx, bz), y + d) for a, d in ((2.0, 0.15), (0.4, 1.0), (0, 4))]
    out.append(geo.loft("btnwell", frame, m["strip"], False, False))
    out.append(geo.box("pbutton", (bw - 0.7, 8, 5.2), (bx, y + 2.5, bz - 2.8), m["button"], 0.5, 2))
    out.append(geo.box("fill_btn", (bw, 1, bh), (bx, y + 9, bz - bh / 2), m["void"], 0))
    for x, z in dish:
        yy = FRONT(z)
        s = [(ports.circle(6.45, 24), yy + 0.3), (ports.circle(6.35, 24), yy - 0.08), (ports.circle(6.0, 24), yy - 0.06), (ports.circle(5.5, 24), yy + 0.8), (ports.circle(3.6, 24), yy + 3.0)]
        cone = ports.turned("dish", s, m["strip"], x, z)
        for v in cone.data.vertices:  # its rim lies on the bent face of the strip
            v.co.y += (FRONT(v.co.z) - yy) * min(1.0, max(0.0, (math.hypot(v.co.x - x, v.co.z - z) - 3.6) / 2.2))
        out.append(cone)
        s = [(ports.circle(3.7, 24), yy + 2.9), (ports.circle(3.2, 24), yy + 2.3), (ports.circle(2.0, 24), yy + 2.4), (ports.circle(1.8, 24), yy + 3), (ports.circle(1.8, 24), yy + 8)]
        out.append(ports.turned("fjack", s, m["black"], x, z, False, True))
    for name, x in (("lamp_power", -101.4), ("lamp_hd", -46.8)):
        out += lamp(m, name, x, 6.6, FRONT(6.6))
    t = tree(ob)
    for n, x, z, w in (("ipower", -93.8, 6.4, 4.6), ("idisk", -54.7, 6.4, 4.6), ("imic", 7.4, 10.2, 4.4), ("iphones", 24.4, 10.4, 4.2), ("deskpro", 125.9, 5.6, 32.5)):
        out.append(cling(t, m, arts, n, w, (x, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1, 2))
    return out


def cdrom(m, arts):
    """Front of a 5.25-inch CD-ROM drive, 148.6 x 41.3: blank tray, headphone jack, volume wheel, lamp, eject."""
    x0, z0, y = CD[0] - 74.3, CD[1], CD[2]
    up = z0 + 41.3
    face = geo.box("cdface", (148.6, 9, 41.3), (CD[0], y + 4.5, z0), m["drive"], 0.7, 2)
    geo.cut(face, [geo.box("c", (136.6, 40, 21.6), (x0 + 73.7, y, up - 25.2), None, 0)], m["groove"])
    geo.cut(face, [geo.box("c", (14.6, 6, 5.0), (x0 + 28.2, y, up - 36.2), None, 0)], m["drive"])
    out = [face, *live.tag("tray_cd", geo.box("tray", (135.8, 3.2, 19.1), (x0 + 73.7, y + 1.4, up - 24.8), m["drive"], 0.8, 2))]
    out += live.cd_tray(m, x0 + 73.7, y + 3.0, up - 25.2, y + 9.0)
    z = up - 33.4
    j = [(ports.circle(3.5, 20), y + 0.1), (ports.circle(3.1, 20), y - 0.4), (ports.circle(1.9, 20), y - 0.4), (ports.circle(1.8, 20), y + 1.5)]
    out.append(ports.turned("cdjack", j, m["black"], x0 + 8.6, z, False, True))
    n = 28
    rim = [[(x, y + 5.2 + (6.0 - (0.35 if i % 2 else 0)) * math.sin(2 * math.pi * i / n), z + (6.0 - (0.35 if i % 2 else 0)) * math.cos(2 * math.pi * i / n)) for i in range(n)]
           for x in (x0 + 23.2, x0 + 33.2)]  # fmt: skip
    wheel = geo.loft("wheel", [[geo.Vector(p) for p in lp] for lp in rim], m["drive"])
    geo.cut(wheel, [geo.box("c", (20, 20, 20), (x0 + 28.2, y + 12, z - 10), None, 0)])
    out.append(wheel)
    out += live.tag("lamp_cd", geo.box("cdlamp", (6.4, 1.2, 2.4), (x0 + 49.6, y + 0.3, z - 1.2), m["led"], 0.3, 1))
    out += live.tag("button_cd", geo.box("cdeject", (16, 5, 5.2), (x0 + 128.6, y + 0.6, z - 2.6), m["drive"], 1.6, 2))
    out.append(geo.cylinder("cdpin", 0.7, y - 0.05, y + 1, "y", m["void"], (x0 + 57, up - 28.2), 8))
    for name, x, zz, w in (("cd", 98, z, 11.5), ("ieject", 128.6, z + 5.0, 3.6), ("iphones", 8.6, z + 5.6, 3.6)):
        out.append(parts.wide(m, arts, name, w, (x0 + x, y - 0.08, zz)))
    return out


def button():
    """Outline (y, z) of the release button and the middle of its round dish, read off frame gq_pBDOTGX0 02m05s; 39.4 mm high."""
    px = [(905, 285), (960, 322), (1030, 450), (1080, 570), (1115, 700), (1133, 830), (1137, 950), (1115, 1012), (1055, 1032), (960, 1038), (850, 1036), (700, 1014), (560, 970), (455, 900),
          (390, 825), (368, 755), (378, 680), (430, 590), (560, 468), (700, 382), (820, 320)]  # fmt: skip
    c, s = math.cos(math.radians(15.4)), math.sin(math.radians(15.4))
    turn = lambda p: (-p[0] * c + p[1] * s, -p[0] * s - p[1] * c)  # noqa: E731
    uv = [turn(p) for p in px]
    u0, v0, v1 = min(u for u, _ in uv), min(v for _, v in uv), max(v for _, v in uv)
    k = 39.4 / (v1 - v0)
    put = lambda q: (30.4 + (q[0] - u0) * k, 55 + (q[1] - (v0 + v1) / 2) * k)  # noqa: E731
    p, out = [put(q) for q in uv], []
    for i in range(len(p)):  # a smooth curve through the points
        q = [p[(i + j) % len(p)] for j in (-1, 0, 1, 2)]
        out += [q[1], tuple((9 * (q[1][n] + q[2][n]) - q[0][n] - q[3][n]) / 16 for n in (0, 1))]
    return out, *put(turn((612, 758)))


def lid(m, arts):
    """Painted sheet, top and two sides in one, with a rolled rear edge; holes over the loudspeaker on the right."""
    def lp(o, y):  # the outline: outside up, then the inside back
        x, r = W / 2 - o, 3.0
        arc = [(x - r + r * math.cos(math.radians(a)), H - o - r + r * math.sin(math.radians(a))) for a in range(0, 91, 18)]
        out = [(x, JOINT - 0.4), *arc, *((-a, b) for a, b in reversed(arc)), (-x, JOINT - 0.4)]
        inn = [(a - math.copysign(1.0, a) if abs(a) > x - 0.3 else a * (x - 1) / x, min(b, H - o - 1.0)) for a, b in out]
        return geo.xz([*out, *reversed(inn)], y)

    ob = geo.loft("lid", [lp(0.5, SEAM), lp(0, SEAM + 0.5), lp(0, D - 0.6), lp(0.4, D)], m["lid"])
    # 13 x 10 round holes over the loudspeaker, printed on both sides of the 1 mm sheet
    out = [ob]
    for x, s in ((W / 2 + 0.06, 1), (W / 2 - 1.06, -1)):
        out.append(parts.wide(m, arts, "lidholes", 47, (x, 125, 47.65), (0, s, 0), (0, 0, 1)))
    drop, dx, dz = button()
    for s in (-1, 1):
        x = s * W / 2
        geo.cut(ob, [geo.prism("c", [(48 + (a - 48) * 1.03, 55 + (b - 55) * 1.03) for a, b in drop], "x", x - 3, x + 3, None)])
        ob2 = geo.prism("release", drop, "x", x - s * 3.0, x + s * 0.1, m["shell"])
        rings = [(8.2, 0.8), (7.4, 0.1), (6.0, -0.55), (3.6, -1.1), (1.0, -1.35)]
        geo.cut(ob2, [geo.loft("c", [[geo.Vector((x + s * d, dx + q * math.cos(math.pi * i / 10), dz + q * math.sin(math.pi * i / 10))) for i in range(20)] for q, d in rings], None)])
        geo.shade(ob2, math.radians(30))
        out.append(ob2)
        out.append(geo.box("fill_release", (0.5, 40, 43), (x - s * 3.4, 48, 33.5), m["void"], 0))
    for w, dp, x, y in ((0.7, 9, 151, 35), (8, 0.7, 147, 31), (0.7, 6, 110, 34)):  # pressed marks at the front right
        out.append(geo.box("press", (w, dp, 0.5), (x, y, H - 0.35), m["lid"], 0.12, 1))
    return out


def pan(m, arts):
    """Lower half: painted sheet with turned-up sides, rubber feet, pressed rib and the approval label."""
    t, w = 1.0, BASE
    y0, y1 = SEAM + 0.2, D - 1.0
    ring = [(-w, 22), (-w, 1), (-w + 1, 0), (w - 1, 0), (w, 1), (w, 22), (w - t, 22), (w - t, t), (-w + t, t), (-w + t, 22)]
    ob = geo.prism("pan", ring, "y", y0, y1, m["base"])
    geo.cut(ob, [geo.box("c", (4, 20, 30), (s * w, D + 4, 9), None, 0) for s in (-1, 1)])
    geo.cut(ob, [geo.cylinder("c", 1.8, -3, 5, "z", None, p, 12) for p in ((-146, 363), (131, 357))], m["black"])
    out = [ob, geo.box("rib", (242, 7.5, 1.6), (6, 340, -0.8), m["base"], 0.75, 2)]
    for x, y in ((-138, 44), (138, 44), (-136, 345), (143, 345)):
        out.append(geo.cylinder("foot", 11, -FOOT, 0.4, "z", m["foot"], (x, y), 14, 0))
    out.append(geo.decal("d_bottom", 177, 41.5, (20, 306, -0.12), (-1, 0, 0), (0, 1, 0), m["plate"], arts["bottom"][0]))
    for s in (-1, 1):  # inner side rails that carry the lid, seen when it is off
        out.append(geo.box("rail", (1.0, 120, 62), (s * (w - 2.2), 90, 20), m["zinc"], 0.3, 1))
    return out
