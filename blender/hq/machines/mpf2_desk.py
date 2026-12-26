"""What stands round the MPF-II: the FSK-MPF full-size keyboard, the PS-00A power supply, their plugs and the leads.
Sizes and the picture behind each: mpf2.sources.md."""

import math

import geo
from machines import mpf2_art as prints
from machines import mpf2_case as case
from machines import tv_fidelity14 as tv
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

X, UPY, UPZ, LEFT = (1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)

# --- keyboard: x = 0 the middle, y = 0 the front edge, z = 0 its underside before it is set on its feet -------------

KW, KD, KH = 286.0, 126.0, 17.0
PLATE = (0.0, 57.35, 272.6, 104.7)
TILT = math.degrees(math.atan2(4.6, 100))
FEET = 3.6
CORD = (-125.0, KD, 6.0)


def keyboard(m, arts):
    """(case and feet, keys and prints)."""
    def lp(i, z, r=4.2):
        return geo.xy(geo.rrect(KW - 2 * i, KD - 2 * i, max(r - i, 0.6), 4, 0, KD / 2), z)

    px, py, pw, pd = PLATE

    def rim(i, z, r=3.4):
        return geo.xy(geo.rrect(pw + 2 * i, pd + 2 * i, r + i, 4, px, py), z)

    low = geo.loft("kblow", [lp(3.4, 0), lp(2.2, 0.5), lp(1.6, 1.8), lp(1.0, 7.2), lp(1.4, 7.6)], m["case"], True, False)
    gap = geo.loft("kbgap", [lp(2.2, 7.0), lp(2.2, 9.0)], m["void"], False, False)
    top = geo.loft("kbtop", [lp(0.9, 8.2), lp(0.2, 8.2), lp(0, 8.6), lp(0, KH - 1.6), lp(0.35, KH - 0.6), lp(1.4, KH), rim(1.3, KH), rim(0.6, KH - 0.35), rim(0.1, KH - 1.0), rim(0, KH - 1.6)], m["case"], False, False)
    p = [low, gap, top, geo.prism("kbplate", geo.rrect(pw + 0.4, pd + 0.4, 3.5, 4, px, py), "z", KH - 2.4, KH - 1.2, m["brown"])]
    p.append(mark(m, arts, "fsk", arts["h"]["fsk"], (0, 66, -0.05), (-1, 0, 0), UPY))
    for x in (-126, 126):
        p.append(geo.cylinder("kbfoot", 7.6, -FEET, 0.3, "z", m["rubber"], (x, 18), 18, 1.0))
        dome = [geo.xy([(x + r * math.cos(math.pi * i / 9), 104 + r * math.sin(math.pi * i / 9)) for i in range(18)], z) for r, z in ((8.6, 0.2), (8.4, -4), (7, -7), (4.2, -8.3))]
        p.append(geo.loft("kbfoot", dome, m["rubber"], False, True))
        for y in (8, 117):
            p.append(geo.cylinder("screw", 2.7, -0.15, 0.5, "z", m["screw"], (x * 1.055, y), 10))
    x, y, z = CORD
    p.append(geo.box("cordhole", (9, 1.0, 6), (x, y - 0.2, z - 2.6), m["lead"], 0.4, 1))
    zp = KH - 1.2
    q = [mark(m, arts, "multitech", arts["h"]["multitech"], (-122.1, 115.6, KH + 0.04), X, UPY), mark(m, arts, "kbname", arts["h"]["kbname"], (-85.4, 114.55, KH + 0.04), X, UPY)]
    for i, (_, kx, ky, kw, _) in enumerate(prints.big_keys()):
        h = arts["h"][f"r{i}"]
        q.append(mark(m, arts, f"r{i}", h, (kx, ky + h / 2 - 7.05 + 0.27, zp + 0.05), X, UPY))

        def cap(e, zz, r=1.2, kw=kw, kx=kx, ky=ky):
            return geo.xy(geo.rrect(kw - e, 12.0 - e, r, 2, kx, ky), zz)

        q.append(geo.loft("rubberkey", [cap(-0.2, zp - 0.4), cap(0.1, zp + 3.0), cap(0.6, zp + 3.9), cap(1.6, zp + 4.2, 1.0)], m["maroon"], False, True))
        q.append(geo.decal("d_key", kw - 2.2, 9.8, (kx, ky, zp + 4.24), X, UPY, m["plate"], arts[f"b{i}"][0]))
    for o in [*p, *q]:
        geo.move(o, (0, 0, FEET), (TILT, 0, 0), (0, 18, -FEET))
    return p, q


def fsk_plug(m, arts):
    """Moulded plug of the keyboard: faces +x, its shoulder at x = 0; the lead leaves at PLUG_END."""
    half = [(0, 13.0), (-18, 13.0), (-20.6, 11.6), (-23.0, 9.2), (-26.0, 7.9), (-45.0, 7.6)]
    pts = [*half, *[(x, -y) for x, y in reversed(half)]]
    p = [geo.prism("plug", pts, "z", -6.0, 6.0, m["lead"], 0.6, 2)]
    nose = geo.box("nose", (13, 22.6, 6.6), (2.5, 0, -3.3), m["black"], 0.3, 1)
    p.append(nose)
    p.append(geo.box("key", (5, 3.4, 1.2), (1.0, 0, 3.0), m["black"], 0.2, 1))
    p += [geo.box("rib", (0.75, 11.4, 0.9), (-27.6 - i * 1.35, 0, 5.7), m["lead"], 0.2, 1) for i in range(12)]
    p += [geo.box("rib", (1.3, 0.9, 8.6), (-28.2 - i * 2.5, s * 7.8, -4.3), m["lead"], 0.2, 1) for i in range(7) for s in (-1, 1)]
    p.append(mark(m, arts, "emboss", arts["h"]["emboss"], (-10.4, 0, 6.05), (0, -1, 0), (1, 0, 0)))
    return p


PLUG_END = -46.0


def dc_plug(m, arts):
    """Plug of the supply: faces -y, shoulder at y = 0; ribbed grip, stepped strain relief."""
    p = [geo.box("dcplug", (19.0, 21, 13.0), (0, 10.6, -6.5), m["lead"], 0.7, 2)]
    p.append(geo.box("dcnose", (17.0, 9, 9.0), (0, -2.6, -4.5), m["black"], 0.4, 1))
    p.append(geo.box("flange", (22.5, 1.8, 15.0), (0, 21.0, -7.5), m["lead"], 0.4, 1))
    p.append(mark(m, arts, "embossdc", 7.5, (0, 5.2, 6.56), LEFT, (0, -1, 0)))
    p += [geo.box("rib", (15.0, 0.9, 0.9), (0, 11.0 + i * 1.9, 6.2), m["lead"], 0.2, 1) for i in range(5)]
    for i in range(6):
        w = 11.0 - i * 0.7
        p.append(geo.box("relief", (w, 2.5, w * 0.9), (0, 23.5 + i * 3.4, -w * 0.45), m["lead"], 0.5, 1))
    p.append(geo.cylinder("relief", 3.5, 20, 42, "y", m["lead"], (0, 0), 12))
    return p


DC_END = 40.0

# --- power supply: lies flat, x = 0 the middle, y = 0 its front plate, PD the rear ------------------------------------

PW, PD, PH, PF = 90.0, 130.0, 55.0, 3.0
PSU_DC, PSU_AC, KNOB = (-38.0, 0.0, 28.0), (-24.0, PD, 48.0), (28.0, 37.0)


def supply(m, arts):
    z0 = PF

    def sec(i, r):
        return geo.rrect(PW - 2 * i, PH - 2 * i, r, 4, 0, z0 + PH / 2)

    sleeve = geo.loft("sleeve", [geo.xz(sec(i, r), y) for y, i, r in ((0, 1.0, 1.6), (0, 0.1, 2.5), (0.2, 0, 2.6), (PD - 0.2, 0, 2.6), (PD, 0.1, 2.5), (PD, 1.0, 1.6))], m["paint"], False, False)
    p = [sleeve]
    for a, b in ((0.7, 1.9), (PD - 1.9, PD - 0.7)):
        p.append(geo.loft("endplate", [geo.xz(sec(1.0, 1.5), y) for y in (a, b)], m["endblack"]))
    for x in (-34, 34):
        for y in (16, PD - 16):
            p.append(geo.cylinder("psufoot", 6.0, 0, PF + 0.2, "z", m["rubber"], (x, y), 14, 0.6))
    for s in (-1, 1):
        for y in (24, PD - 24):
            x = s * PW / 2
            p.append(geo.cylinder("screw", 3.1, min(x, x + s * 1.3), max(x, x + s * 1.3), "x", m["screw"], (y, z0 + 8), 14, 0.5))
            p += [geo.box("slot", (0.1, u, v), (x + s * 1.31, y, z0 + 8 - v / 2), m["void"], 0) for u, v in ((3.4, 0.7), (0.7, 3.4))]
    # front: lamp, mark, model
    y = 0.64
    dome = [geo.xz([(20 + r * math.cos(math.pi * i / 7), 39 + r * math.sin(math.pi * i / 7)) for i in range(14)], yy) for r, yy in ((2.3, 0.8), (2.2, -0.4), (1.5, -1.3), (0.5, -1.6))]
    p.append(geo.loft("psulamp", dome, m["lampoff"], False, True))
    p.append(mark(m, arts, "psu_front", arts["h"]["psu_front"], (19, y, 18.4), X, UPZ))
    p.append(mark(m, arts, "ps", arts["h"]["ps"], (-22, y, 9.4), X, UPZ))
    x, _, z = PSU_DC
    for i in range(6):
        w = 11.0 - i * 0.7
        p.append(geo.cylinder("relief", w / 2, 0.8 - (i + 1) * 4.1 + 1.6, 0.8 - i * 4.1, "y", m["lead"], (x, z), 14, 0.3))
    p.append(geo.cylinder("relief", 3.2, -25, 1, "y", m["lead"], (x, z), 12))
    # rear: rating, fuse cap, mains lead
    y = PD - 0.64
    p.append(mark(m, arts, "psu_rear", arts["h"]["psu_rear"], (-4.0, y, 25.2), LEFT, UPZ))
    x, z = KNOB
    p.append(geo.cylinder("fuse", 5.2, y - 0.5, y + 10.5, "y", m["nickel"], (x, z), 20, 0.7))
    p.append(geo.cylinder("fuse", 6.6, y - 0.5, y + 1.4, "y", m["black"], (x, z), 18, 0.3))
    x, _, z = PSU_AC
    p.append(geo.cylinder("grommet", 6.0, y - 0.5, y + 3.0, "y", m["rubber"], (x, z), 18, 0.7))
    return p


# --- leads --------------------------------------------------------------------------------------------------------------


def smooth(pts, per=24):
    """Points along a Catmull-Rom curve, evenly spaced."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    out.append(p[-2])
    return out


def coil(m, pts, rad, wire, turns, step=18, n=7):
    """Curly cord round the curve `pts`, its axis at height rad + wire. Returns the mesh and its two ends."""
    path = smooth(pts)
    far = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        far.append(far[-1] + (b - a).length)
    out, k = [], 0
    total = turns * step
    for i in range(total + 1):
        s = far[-1] * i / total
        while k < len(far) - 2 and far[k + 1] < s:
            k += 1
        q = path[k].lerp(path[k + 1], (s - far[k]) / max(far[k + 1] - far[k], 1e-6))
        d = (path[min(k + 2, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        side = Vector((-d.y, d.x, 0)).normalized()
        a = 2 * math.pi * i / step - math.pi / 2
        out.append(q + side * rad * math.cos(a) + Vector((0, 0, rad * math.sin(a))))
    return geo.tube("coil", out, wire, m["lead"], n, 1), out[0], out[-1]


def lead(m, pts, rad, n=8, turn=8.0):
    """Lead through `pts`: a centripetal curve, free of kinks where a short span meets a long one, with rings only where it bends."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        t0, t1 = 0.0, (b - a).length ** 0.5
        t2 = t1 + (c - b).length ** 0.5
        t3 = t2 + (d - c).length ** 0.5
        for i in range(20):
            t = t1 + (t2 - t1) * i / 20
            q = [a.lerp(b, (t - t0) / (t1 - t0)), b.lerp(c, (t - t1) / (t2 - t1)), c.lerp(d, (t - t2) / (t3 - t2))]
            r = [q[0].lerp(q[1], (t - t0) / (t2 - t0)), q[1].lerp(q[2], (t - t1) / (t3 - t1))]
            path.append(r[0].lerp(r[1], (t - t1) / (t2 - t1)))
    path.append(p[-2])
    keep, last = [path[0]], path[1] - path[0]
    for i in range(1, len(path) - 1):
        way = path[i + 1] - path[i]
        if (way.angle(last) > math.radians(turn) and (path[i] - keep[-1]).length > 1.5) or (path[i] - keep[-1]).length > 70:
            keep.append(path[i])
            last = way
    return geo.tube("lead", [*keep, path[-1]], rad, m["lead"], n, 1)


def shift(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


def phono_plug(m):
    """Red phono plug pushed home, facing -y from the end of the socket."""
    def c(r, y, n=16):
        return geo.xz([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)

    p = [geo.loft("cup", [c(4.3, -6.4), c(4.3, 0.2), c(4.8, 0.4), c(4.8, 6), c(3, 6)], m["nickel"], False, False)]
    p.append(geo.loft("grip", [c(5.2, 0.6), c(5.6, 1.1), c(5.6, 14), c(5.0, 15.5), c(3.4, 17), c(2.4, 28)], m["red"]))
    return [*p, *(geo.cylinder("rib", 5.95, 3.0 + i * 2.2, 4.0 + i * 2.2, "y", m["red"], (0, 0), 16) for i in range(4))]


def cables(m, arts, at_pc, at_tv, at_kb, at_psu):
    p = []
    cx, cy, cz = at_pc
    # keyboard: curly cord, then a plain end to the plug in the left side
    x, y, z = at_kb[0] + CORD[0], at_kb[1] + CORD[1], CORD[2] + FEET + 5.0
    w, r = 2.45, 5.9
    h = r + w + 0.2
    c, a, b = coil(m, [(x - 3, y + 26, h + 1), (x - 12, y + 52, h), (x - 27, y + 92, h), (x - 33, y + 132, h), (x - 29, y + 172, h), (x - 9, y + 207, h), (x + 18, y + 218, h)], r, w, 34)
    p.append(c)
    p.append(lead(m, [(x, y - 1, z), (x, y + 7, z), (x - 2, y + 15, z - 5), a], w))
    px, py, pz = cx - case.W / 2 - 1.0, cy + case.KEYB, cz + case.ZH
    p += shift(fsk_plug(m, arts), (px, py, pz))
    e = px + PLUG_END
    p.append(lead(m, [b, (x + 28, y + 215, 4.5), (x + 32, y + 196, 2.6), (x + 17, y + 172, 2.6), (x - 2, y + 153, 2.6), (x - 14, y + 133, 2.6), (x - 14, y + 115, 2.8), (e - 21, py + 3, 4.2), (e - 9, py, 7.6), (e + 2, py, pz)], w))
    # aerial lead: phono at the computer, coaxial plug in the set
    x, y, z = cx + case.TV, cy + case.PHONO_FACE, cz + case.ZTV
    p += shift(phono_plug(m), (x, y, z))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    p += shift(tv.coax_plug(m), (ax, ay, az))
    s, e, ty = y + 27, ay + tv.PLUG_END - 2, at_tv[1]
    p.append(lead(m, [(x, s, z), (x - 3, s + 11, z - 5), (x - 22, s + 22, 3.4), (x - 80, s + 23, 2.4), (-198, ty - 30, 2.4), (-216, ty + 40, 2.4), (-214, ty + 130, 2.4), (-206, ty + 236, 2.4),
                                 (-168, ty + 290, 2.4), (-104, ty + 298, 2.6), (ax + 30, ty + 288, 16), (ax + 28, ty + 262, 46), (ax + 13, ty + 238, 65), (ax + 2, e + 9, az), (ax, e, az)], 2.3))  # fmt: skip
    # supply: out of its front plate, back between it and the computer, into the rear
    x, y, z = cx + case.POWER, cy + case.POWER_FACE, cz + case.ZP
    p += shift(dc_plug(m, arts), (x, y, z))
    sx, sy, sz = (at_psu[i] + PSU_DC[i] for i in range(3))
    e, w = y + DC_END, 3.0
    g = (cx + case.W / 2 + at_psu[0] - PW / 2) / 2  # middle of the gap
    p.append(lead(m, [(x, e - 2, z), (x + 1, e + 8, z - 0.6), (x + 8, e + 19, z - 4), (x + 19, e + 21, z - 8.5), (x + 31, e + 9, w + 1.5), (g, e - 22, w + 0.2), (g, cy + 120, w + 0.2), (g, sy - 6, w + 0.2), (g + 2, sy - 34, w + 0.4),
                                 (sx - 7, sy - 46, 7), (sx + 0.5, sy - 34, 20), (sx, sy - 18, sz)], w))  # fmt: skip
    # mains of the supply and of the set, over the rear edge of the desk
    sx, sy, sz = (at_psu[i] + PSU_AC[i] for i in range(3))
    p.append(lead(m, [(sx, sy, sz), (sx + 1, sy + 12, sz - 1), (sx + 5, sy + 28, sz - 9), (sx + 13, sy + 46, 26), (sx + 24, sy + 66, 11), (sx + 35, sy + 90, 4.2),
                                   (sx + 44, sy + 125, 3.2), (sx + 48, at_tv[1] + 100, 3.2), (sx + 44, 340, 3.2)], 3.0))
    p += shift(tv.mains(m, [(tv.CORD[0] + dx, tv.CORD[1] + dy, h) for dx, dy, h in ((1, 22, 19), (4, 36, 11), (9, 54, 5.2), (13, 76, 3.4), (13, 126, 3.4))]), at_tv)
    return p


# --- plain versions ------------------------------------------------------------------------------------------------------


def far_keyboard(m):
    k = m["case"]
    out = [geo.loft("f", [geo.xy(geo.rrect(KW - i, KD - i, 4, 1, 0, KD / 2), z) for i, z in ((3, 0), (0, 2), (0, KH - 1), (2, KH))], k)]
    for y in (prints.R1, prints.R2, prints.R3, prints.R4, prints.R5):
        row = [(x - w / 2, x + w / 2) for _, x, ky, w, _ in prints.big_keys() if ky == y]
        x0, x1 = min(a for a, _ in row), max(b for _, b in row)
        out.append(geo.box("f", (x1 - x0, 11.4, 3.0), ((x0 + x1) / 2, y, KH), k, 0))
    for o in out:
        geo.move(o, (0, 0, FEET), (TILT, 0, 0), (0, 18, -FEET))
    return out


def far_supply(m):
    return [geo.box("f", (PW, PD, PH), (0, PD / 2, PF), m["case"], 2.0, 1)]
