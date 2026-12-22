"""Atari 800XL: connectors behind the openings of the rear and the right flank, the cover of the expansion connector, the
plugs and the leads. Plugs are built round their own origin and look along +y from the face they push against."""

import math

import geo
from machines import atari800xl_case as case
from machines import tv_fidelity14 as tv
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LEFT = (-1, 0, 0)
Y = case.PANEL_Y
SIO, MON, TV, PWR = (139.9, 14.5), (-11.3, 16.6), (-63.2, 15.8), (-133.2, 16.2)
SIO_W, SIO_H = 32.8, 15.9
SWITCH = (-163.8, 15.4, 11.6, 18.6)
JOY = ((91.4, 14.3), (129.9, 14.3))  # controller ports: y, z
BUS = (2.4, 95.8, -4.1, 16.4)


def circle(r, y, at=(0, 0), n=24):
    return geo.xz([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def sio_shape():
    """Outline of the 13-pin opening, all but rectangular: (x, z) round its middle."""
    return geo.rrect(SIO_W, SIO_H, 0.9, 2)


def sio_mouth(grow=0.0):
    """Outline of its cavity, and of the plug's nose: wider below, on the side of the seven pins."""
    w, h = 28.6 + 2 * grow, 11.2 + 2 * grow
    return [(x - math.copysign(1.8 * (0.5 + z / h), x), z) for x, z in geo.rrect(w, h, 1.0, 2)]


def sio_socket(m, x, z, y, flip=1):
    """Black 13-pin peripheral socket behind a wall whose outside is at y: seven pins below, six above."""
    s = geo.rrect(SIO_W - 0.9, SIO_H - 0.9, 1.5, 2)
    at = lambda p, yy: geo.xz([(x + a, z + b) for a, b in p], yy)  # noqa: E731
    big = geo.rrect(SIO_W + 1.6, SIO_H + 1.6, 1.5, 2)
    p = [geo.loft("sio", [at(big, y - 6), at(s, y - 6), at(s, y - 1.3), at(geo.rrect(SIO_W - 1.6, SIO_H - 1.6, 1.3, 2), y - 0.9), at(sio_mouth(), y - 0.9)], m["shell"], False, False)]
    p.append(geo.loft("siofloor", [at(sio_mouth(), y - 0.9), at(sio_mouth(-0.4), y - 13)], m["pit"], False, False))
    p.append(geo.face("siofloor", at(sio_mouth(-0.4), y - 12.95), (0, 1, 0), m["pit"]))
    for n, zz in ((7, -1.9), (6, 0.9)):
        for i in range(n):
            p.append(geo.loft("pin", [circle(r, yy, (x + (i - (n - 1) / 2) * 3.5, z + zz), 6) for r, yy in ((0.6, y - 13), (0.6, y - 5.0), (0.3, y - 4.6))], m["bright"], False, True))
    return p


def din(m, x, z, y, pins):
    """Round socket: a radial contact slot at each angle of `pins`, the key notch at the top."""
    p = [geo.loft("din", [circle(9.6, y - 3.2, (x, z)), circle(7.9, y - 3.2, (x, z)), circle(7.6, y - 2.8, (x, z)), circle(6.9, y - 2.8, (x, z)), circle(6.7, y - 3.4, (x, z)), circle(6.7, y - 8, (x, z)), circle(9.6, y - 8, (x, z))], m["socket"], False, False)]
    p.append(geo.cylinder("dincore", 6.75, y - 8.5, y - 5.6, "y", m["insert"], (x, z), 24))
    p.append(geo.face("dinkey", [(x + a, y - 5.55, z + b) for a, b in ((-1.5, 4.8), (1.5, 4.8), (1.5, 6.6), (-1.5, 6.6))], (0, 1, 0), m["pit"]))
    slot = ((1.8, 0.45), (2.7, 0.45), (3.0, 0.95), (4.1, 0.95), (4.5, 0.5), (5.6, 0.5))  # distance from the middle, half width
    for a in pins:
        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = [(r, h) for r, h in slot] + [(r, -h) for r, h in reversed(slot)]
        p.append(geo.face("contact", [(x + r * u - h * v, y - 5.55, z + r * v + h * u) for r, h in q], (0, 1, 0), m["pit"]))
        p.append(geo.face("contactpin", [(x + r * u - h * v, y - 5.5, z + r * v + h * u) for r, h in ((4.2, -0.3), (5.1, -0.3), (5.1, 0.3), (4.2, 0.3))], (0, 1, 0), m["bright"]))
    return p


def openings():
    t = [geo.prism("t", [(SIO[0] + a, SIO[1] + b) for a, b in sio_shape()], "y", Y - 8, Y + 6, None)]
    t += [geo.cylinder("t", r, Y - 8, Y + 6, "y", None, q, 32) for r, q in ((8.9, MON), (5.7, TV), (9.0, PWR))]
    x, z, w, h = SWITCH
    t.append(geo.prism("t", geo.rrect(w, h, 0.4, 1, x, z), "y", Y - 8, Y + 6, None))
    a, b, c, d = BUS
    t.append(geo.prism("t", [(a + 1.8, -0.4), (b - 1.8, -0.4), (b - 1.8, d - 1.8), (a + 1.8, d - 1.8)], "y", Y - 8, Y + 6, None))
    return t


def dsub(yw, h, r=2.2):
    """Nine-pin outline, wide side up, as (y, z) round its middle."""
    p = geo.rrect(yw, h, r, 3)
    return [(a - math.copysign(1.5 * (0.5 - b / h), a), b) for a, b in p]


def controllers(m, panel):
    x = case.HW - 0.7
    geo.cut(panel, [geo.prism("t", geo.rrect(19.7, 10.4, 1.6, 3, y, z), "x", x - 8, x + 4, None) for y, z in JOY])
    # dark behind the hairlines at the panel's ends
    back = [(186.8, 23.0), (186.8, 5.8), (183.0, 1.8), (181.6, 1.8), (184.4, 6.0), (184.4, 23.0)]
    p = [geo.prism("fill_seam", back, "y", y - 1.0, y + 1.0, m["void"]) for y in case.PORTS[:2]]
    at = lambda s, q, xx: geo.yz([(q[0] + a, q[1] + b) for a, b in s], xx)  # noqa: E731
    for q in JOY:
        out, rim, inn = dsub(19.0, 10.0), dsub(17.6, 9.0), dsub(16.4, 7.9)
        p.append(geo.loft("djoy", [at(dsub(24, 14), q, x - 3.6), at(out, q, x - 3.6), at(out, q, x - 3.55), at(rim, q, x - 3.5), at(rim, q, x - 0.6), at(inn, q, x - 0.6), at(inn, q, x - 7.5)], m["socket"], False, False))
        p.append(geo.face("djoyfloor", at(inn, q, x - 7.4), (1, 0, 0), m["black"]))
        for n, zz in ((5, 1.42), (4, -1.42)):
            for i in range(n):
                p.append(geo.loft("pin", [geo.yz(geo.rrect(1.0, 1.0, 0.3, 1, q[0] + (i - (n - 1) / 2) * 2.77, q[1] + zz), xx) for xx in (x - 7.5, x - 5.6)], m["bright"], False, True))
    return p


def rear(m, arts, low):
    """Cuts the sockets into the lower half; returns what sits behind the openings and the sunk lettering."""
    a, b, c, d = BUS
    frame = geo.prism("busframe", [(a, c), (b, c), (b, d), (a, d)], "y", 192.0, Y + 2.6, m["case"])
    geo.bevel(frame, 0.35, 1)
    geo.cut(frame, [geo.box("t", (b - a - 3.6, 40, d - 1.8 + 0.4), ((a + b) / 2, 200, -0.4), None, 0)])
    geo.cut(low, openings())
    p = [frame, *sio_socket(m, *SIO, Y, flip=-1), *din(m, *MON, Y, range(180, 361, 45)), *din(m, *PWR, Y, range(135, 406, 45))]
    # aerial output: phono on the tin box of the modulator
    x, z = TV
    p.append(geo.box("modulator", (15, 1.0, 14), (x, Y - 4.4, z - 7), m["tin"], 0))
    p.append(geo.loft("sleeve", [circle(4.1, Y - 4, TV), circle(4.1, Y - 0.1, TV), circle(3.8, Y + 0.3, TV), circle(3.2, Y + 0.3, TV), circle(3.2, Y - 0.6, TV)], m["steel"], False, False))
    p.append(geo.cylinder("insul", 3.2, Y - 3, Y - 0.5, "y", m["red"], TV, 18))
    p.append(geo.cylinder("bore", 1.6, Y - 3, Y - 0.42, "y", m["void"], TV, 12))
    # rocker switch, pressed in at ON
    x, z, w, h = SWITCH
    rock = [(Y - 4, z - h / 2 + 0.3), (Y + 0.6, z - h / 2 + 0.3), (Y + 3.6, z - h / 2 + 2.0), (Y + 3.4, z - h / 2 + 4.6), (Y + 0.2, z + 0.5), (Y + 0.5, z + h / 2 - 0.3), (Y - 4, z + h / 2 - 0.3)]
    k = geo.prism("rocker", rock, "x", x - w / 2 + 0.3, x + w / 2 - 0.3, m["black"])
    geo.bevel(k, 0.3, 1, 40)
    p.append(k)
    # expansion connector: board edge with 25 contacts a side in a tin shield
    mid = (a + b) / 2
    shield = geo.box("shield", (75.0, 1.0, 12.6), (mid, Y - 5.0, 0.0), m["tin"], 0)
    geo.cut(shield, [geo.box("t", (66.0, 6, 3.4), (mid, Y - 5, 4.4), None, 0)])
    p += [shield, geo.box("board", (64.6, 14, 1.6), (mid, Y - 11.2, 5.3), m["board"], 0)]
    for s in (-1, 1):
        p.append(geo.box("fill_guide", (7.0, 1, 13), (mid + s * 40.8, Y - 7.0, 0.0), m["black"], 0))
        p += [geo.box("lug", (6.2, 1.3, 1.0), (mid + i * 6.4 - 9.6, Y - 4.0, 6.0 + s * 4.6), m["steel"], 0) for i in range(4)]
    for i in range(25):
        for zz in (5.27, 6.9):
            p.append(geo.face("way", [(mid + (i - 12) * 2.54 + u, Y - 7.4 + v, zz) for u, v in ((-0.8, -3), (0.8, -3), (0.8, 3), (-0.8, 3))], (0, 0, 1 if zz > 6 else -1), m["gold"]))
    p.append(geo.box("fill_shade", (344, 0.4, 28), (0, 191.4, 3.0), m["void"], 0))
    y = Y + 0.05
    for s, px, pz in (("PERIPHERAL", 139.4, 2.6), ("MONITOR", -11.4, 4.6), ("TVOUT", -63.2, 4.6), ("POWERIN", -134.4, 4.6), ("PON", -163.6, 28.4), ("POFF", -163.6, 3.4), ("PARALLEL", 49.1, 18.8)):
        p.append(mark(m, arts, s, arts["h"][s], (px, y, pz), LEFT))
    p.append(mark(m, arts, "CTRL", arts["h"]["CTRL"], (case.HW - 0.65, 110.9, 6.9), (0, 1, 0)))
    return p


def cover(m):
    """Loose cover of the expansion connector, with a latch notch at each end."""
    a, b, c, d = BUS
    y = Y + 2.7
    ob = geo.prism("cover", [(a + 0.2, c - 0.1), (b - 0.2, c - 0.1), (b - 0.2, d + 0.1), (a + 0.2, d + 0.1)], "y", y, y + 2.4, m["case"])
    geo.bevel(ob, 0.5, 1)
    geo.cut(ob, [geo.box("t", (5.0, 8, 4.0), (x, y, 3.6), None, 0) for x in (a + 1.0, b - 1.0)])
    p = [ob]
    for s, x in ((1, a + 1.0), (-1, b - 1.0)):
        p.append(geo.box("latch", (2.4, 2.0, 2.6), (x + s * 1.2, y - 0.4, 4.3), m["case"], 0.3, 1))
    return p


# --- plugs ---------------------------------------------------------------------------------

SIO_END, DIN_END, PHONO_END = 40.0, 40.0, 31.0


def sio_plug(m):
    """13-pin plug: a flat black block that narrows to the lead, one screw in its top."""
    def lp(w, h, y, r=1.4):
        return geo.xz(geo.rrect(w, h, r, 2), y)

    p = [geo.loft("sionose", [geo.xz(sio_mouth(-0.3), y) for y in (-9.5, 0.6)], m["cord"])]
    p.append(geo.loft("sioplug", [lp(33.0, 14.4, 0.4), lp(34.0, 15.4, 0.9), lp(34.0, 15.4, 19), lp(16.0, 14.0, 35.4), lp(15.0, 13.0, 36)], m["cord"]))
    p.append(geo.cylinder("sioscrew", 2.4, 7.5, 7.9, "z", m["steel"], (0, 14), 12))
    p.append(geo.box("sioslot", (3.4, 0.7, 0.1), (0, 14, 7.86), m["void"], 0))
    p.append(geo.loft("tail", [circle(r, y, (0, 0), 14) for r, y in ((4.6, 35.5), (4.4, 39), (3.3, SIO_END + 3))], m["cord"]))
    return p


def din_plug(m):
    p = [geo.loft("dinshell", [circle(6.6, -4.8), circle(6.6, 0.8)], m["tin"], True, False)]
    p.append(geo.loft("dinbody", [circle(r, y) for r, y in ((7.4, 0.2), (7.9, 0.7), (7.9, 17), (7.2, 19), (4.6, 21), (3.0, DIN_END))], m["cord"]))
    p += [geo.cylinder("rib", 5.0 - i * 0.3, 23 + i * 3.0, 24.8 + i * 3.0, "y", m["cord"], (0, 0), 10) for i in range(5)]
    return p


def phono_plug(m):
    p = [geo.loft("cup", [circle(4.25, -3.4), circle(4.25, 0.6), circle(4.7, 0.8), circle(4.7, 7), circle(3, 7)], m["steel"], False, False)]
    p.append(geo.loft("tail", [circle(r, y, (0, 0), 18) for r, y in ((5.2, 4.4), (5.6, 4.9), (5.6, 17), (5.0, 18), (3.6, 19), (2.4, PHONO_END))], m["cord"]))
    p += [geo.cylinder("rib", 6.0, 7.2 + i * 2.2, 8.2 + i * 2.2, "y", m["cord"], (0, 0), 12) for i in range(4)]
    return p


def shift(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


def lead(name, pts, r, mat, n=7):
    """Round lead through pts: a centripetal spline, with a ring only where it has turned enough, so short bends stay smooth."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        t1 = (b - a).length ** 0.5
        t2 = t1 + (c - b).length ** 0.5
        t3 = t2 + (d - c).length ** 0.5
        for i in range(24):
            t = t1 + (t2 - t1) * i / 24
            a1, a2, a3 = a.lerp(b, t / t1), b.lerp(c, (t - t1) / (t2 - t1)), c.lerp(d, (t - t2) / (t3 - t2))
            path.append(a1.lerp(a2, t / t2).lerp(a2.lerp(a3, (t - t1) / (t3 - t1)), (t - t1) / (t2 - t1)))
    path.append(p[-2])
    keep, turn, run = [path[0]], 0.0, 0.0
    for a, b, c in zip(path, path[1:], path[2:], strict=False):
        turn += (b - a).angle(c - b, 0.0)
        run += (b - a).length
        if run > 1.5 * r and (turn > 0.18 or run > 90):
            keep.append(b)
            turn = run = 0.0
    if (keep[-1] - path[-1]).length < 1.5 * r and len(keep) > 2:
        keep.pop()
    return geo.tube(name, [*keep, path[-1]], r, mat, n, 1)


def cables(m, at_pc, at_tv, at_fd, fd):
    """Every lead, each end seated: SIO to the drive, aerial, both power leads and the set's mains."""
    px, py, pz = at_pc
    tx, ty, _ = at_tv
    fx, fy, fz = at_fd
    p = []
    # peripheral lead: along behind the computer, between set and drive, into the drive's first socket
    x, y, z = px + SIO[0], py + Y, pz + SIO[1]
    p += shift(sio_plug(m), (x, y, z))
    gx, gy, gz = fx + fd.SIO1[0], fy + fd.SIO1[1], fz + fd.SIO1[2]
    p += shift(sio_plug(m), (gx, gy, gz))
    s, e = y + SIO_END, gy + SIO_END
    lane = (tx + 172 + fx - 96) / 2
    p.append(lead("siolead", [(x, s, z), (x - 2, s + 10, z - 3), (x - 13, s + 21, 7.0), (x - 30, s + 33, 3.7), (lane, s + 62, 3.5), (lane, ty + 60, 3.5), (lane, ty + 200, 3.5), (lane + 3, gy + 6, 3.5),
                                  (lane + 20, gy + 42, 3.5), (fx + fd.POWER[0], gy + 68, 3.5), (gx - 28, gy + 85, 4.4), (gx - 7, e + 27, gz - 9), (gx - 1, e + 12, gz - 3), (gx, e, gz)], 3.3, m["cord"]))  # fmt: skip
    # aerial lead: round the left of the set; reaches the socket from its +x side
    x, y, z = px + TV[0], py + Y, pz + TV[1]
    p += shift(phono_plug(m), (x, y, z))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay = ax + tx, ay + ty
    p += shift(tv.coax_plug(m), (ax, ay, az))
    s, e, w = y + PHONO_END - 2, ay + tv.PLUG_END - 2, tx - 172
    p.append(lead("aerial", [(x, s, z), (x - 1, s + 12, z - 3), (x - 9, s + 24, 7.0), (x - 30, s + 32, 2.6), (w + 10, s + 34, 2.4), (w - 22, ty + 40, 2.4), (w - 26, ty + 150, 2.4), (w - 18, ty + 250, 2.4), (w + 20, ty + 300, 2.4),
                                 (ax + 6, ty + 302, 2.8), (ax + 32, ty + 288, 16), (ax + 28, ty + 262, 46), (ax + 11, e + 26, az - 7), (ax + 2, e + 11, az - 1), (ax, e, az)], 2.3, m["cord"]))  # fmt: skip
    # low-voltage lead of the computer: away to the left, to a supply off the desk
    x, y, z = px + PWR[0], py + Y, pz + PWR[1]
    p += shift(din_plug(m), (x, y, z))
    s = y + DIN_END - 2
    p.append(lead("powerlead", [(x, s, z), (x - 1, s + 12, z - 3), (x - 10, s + 22, 7.5), (x - 32, s + 23, 3.2), (w, s + 10, 2.9), (w - 40, ty + 40, 2.9), (w - 44, ty + 180, 2.9), (w - 40, 330, 2.9)], 2.8, m["cord"]))
    # low-voltage lead of the drive: over the peripheral lead, then down to the desk
    x, y, z = fx + fd.POWER[0], fy + fd.POWER[1], fz + fd.POWER[2]
    p += shift(fd.barrel_plug(m), (x, y, z))
    s = y + fd.BARREL_END - 2
    p.append(lead("drivelead", [(x, s, z), (x, s + 14, z - 1.6), (x + 0.5, s + 41.5, 10.8), (x + 2, s + 55, 5.4), (x + 3, 330, 2.6)], 2.5, m["cord"]))
    c = tv.CORD
    p += shift(tv.mains(m, [(c[0] - 6, c[1] + 26, 10), (c[0] - 16, c[1] + 60, 3.4), (c[0] - 16, 330 - ty, 3.4)]), at_tv)
    return p
