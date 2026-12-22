"""ZX Spectrum: what is behind the openings of the rear, the plugs, the UK 1400 power supply and the leads."""

import math

import geo
from commodore import rounded
from machines import spectrum_case as case
from machines import tv_fidelity14 as tv
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LEFT = (-1, 0, 0)
DC, MIC, EAR, TV = (97.6, 12.9), (-32.8, 10.9), (-47.5, 10.7), (-93.4, 15.0)
DC_Y, TV_Y = 140.6, 143.0  # faces the plugs push against
RY = case.D + 0.06


def circle(r, y, at=(0, 0), n=20):
    return geo.xz([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def bored(name, r, y0, y1, at, mat, void, n=20):
    """Black bore in a face at y1, back to y0."""
    return [geo.loft(name, [circle(r, y1 + 0.05, at, n), circle(r, y0, at, n)], void, False, False), geo.cylinder(name, r, y0 - 0.2, y0, "y", mat, at, n)]


def jack(m, at, x0, x1, z0, z1, r, y=140.6, rim=0.9):
    """Moulded socket block with a round mouth."""
    b = geo.box("jack", (x1 - x0, 13, z1 - z0), ((x0 + x1) / 2, y - 6.5, z0), m["soft"], 0.4, 1)
    geo.cut(b, [geo.cylinder("t", r, y - 2.6, y + 2, "y", None, at, 24)], m["void"])
    ring = [circle(r + rim, y, at), circle(r + rim, y + 0.5, at), circle(r + 0.05, y + 0.5, at), circle(r + 0.05, y - 0.6, at)]
    return [b, geo.loft("collar", ring, m["black"], False, False)]


def rear(m, arts):
    p = jack(m, DC, 93.0, 102.5, 6.4, 18.6, 3.0, DC_Y)
    p.append(geo.cylinder("pin", 1.0, DC_Y - 3, DC_Y - 0.9, "y", m["nickel"], DC, 10, 0.3))
    for at in (MIC, EAR):
        p += jack(m, at, at[0] - 5.4, at[0] + 5.4, 6.7, 16.4, 1.85, rim=1.5)
        p.append(geo.box("spring", (0.7, 4, 1.6), (at[0] - 1.5, 137.2, at[1] - 0.8), m["nickel"], 0))
    # aerial socket: phono, on the tin face of the modulator
    x, z = TV
    p.append(geo.box("modulator", (22, 1.0, 17), (x, 138.6, 7.0), m["soft"], 0))
    y = 139.1
    p.append(geo.loft("sleeve", [circle(4.1, y, TV), circle(4.1, TV_Y - 0.4, TV), circle(3.8, TV_Y, TV), circle(3.2, TV_Y, TV), circle(3.2, TV_Y - 0.6, TV)], m["nickel"], False, False))
    p.append(geo.cylinder("insul", 3.2, y, TV_Y - 0.5, "y", m["white"], TV, 18))
    p.append(geo.cylinder("bore", 1.6, y, TV_Y - 0.42, "y", m["void"], TV, 12))
    # edge connector: the board's edge, 28 ways each side less the key at place 5
    x0, x1 = 7.6, 82.4
    b = geo.box("fill_board", (208, 128, 1.6), (0, 76.2, 5.0), m["void"], 0)
    edge = geo.box("board", (x1 - x0, 12, 1.6), ((x0 + x1) / 2, 136.4, 5.0), m["board"], 0)
    pitch, first = 2.54, 80.0
    key = first - 2.54 * 23.4
    geo.cut(edge, [geo.box("t", (1.5, 9, 4), (key, 140, 4), None, 0)], m["board"])
    p += [edge, b]
    p.append(geo.box("fill_shade", (206, 0.4, 12.5), (0, 133.5, 6.7), m["void"], 0))  # the dark of the case behind the openings
    p.append(geo.box("fill_shade", (x1 - x0, 0.4, 2.6), ((x0 + x1) / 2, 139.2, 2.4), m["void"], 0))
    for i in range(28):
        cx = first - 0.9 - i * pitch
        if abs(cx - key) < 1.2 or cx < x0 + 1:
            continue
        for zz in (4.96, 6.6):
            p.append(geo.box("way", (1.6, 8.4, 0.04), (cx, 138.0, zz), m["gold"], 0))
    for cx in (17.5, 66.5):  # two small striped resistors lie behind the slot, their leads bent down to the board
        p.append(geo.cylinder("fill_res", 1.0, cx - 2.9, cx + 2.9, "x", m["res"], (136.5, 8.7), 10, 0.4))
        p += [geo.cylinder("fill_ring", 1.05, cx + d - 0.35, cx + d + 0.35, "x", m[c], (136.5, 8.7), 10) for d, c in ((-1.9, "red"), (-0.7, "black"), (0.5, "red"), (1.8, "tan"))]
        p.append(geo.tube("fill_wire", [(cx - 5.4, 136.5, 6.6), (cx - 5.2, 136.5, 8.4), (cx - 4.4, 136.5, 8.7), (cx + 4.4, 136.5, 8.7), (cx + 5.2, 136.5, 8.4), (cx + 5.4, 136.5, 6.6)], 0.28, m["nickel"], 5, 2))
    # red print over the openings
    for s, cx, cz in (("9V DC", 98.2, 21.2), ("MIC", -31.5, 20.4), ("EAR", -46.9, 20.4), ("TV", -92.2, 25.4)):
        if s != "TV":
            p.append(mark(m, arts, s, arts["h"][s], (cx, RY, cz), LEFT))
            continue
        (u0, v0, u1, v1), asp = arts[s]  # this one bends over the rounded edge: a lower and an upper half
        h, mid = arts["h"][s] / 2, (v0 + v1) / 2
        p.append(geo.decal("d_TV", 2 * h * asp, h, (cx, RY, cz - h / 2), LEFT, (0, 0, 1), m["decal"], (u0, v0, u1, mid)))
        fall = 0.38
        p.append(geo.decal("d_TV", 2 * h * asp, h, (cx, RY - fall / 2, cz + h / 2), LEFT, (0, -fall, h), m["decal"], (u0, mid, u1, v1)))
    return p


def underside(m, arts):
    up, left = (0, 1, 0), LEFT
    p = [mark(m, arts, "under", 23.0, (-69.5, 112.4, -0.05), left, up)]
    p.append(rounded(m, arts, "48K", 22.5, 15, 1.6, (-1.8, 120.5, -0.06), left, up))
    return p


# --- plugs, facing +y from the face they push against --------------------------------------

PHONO_END, DC_END = 31.0, 33.0


def cone(mat, stations, n=16):
    return geo.loft("tail", [circle(r, y, (0, 0), n) for r, y in stations], mat)


def phono_plug(m):
    p = [geo.loft("cup", [circle(4.25, -2.6), circle(4.25, 0.2), circle(4.75, 0.4), circle(4.75, 7), circle(3, 7)], m["tvnickel"], False, False)]
    p.append(cone(m["lead"], [(5.2, 5.4), (5.6, 5.9), (5.6, 17), (5.0, 18), (3.6, 19), (2.4, PHONO_END)]))
    p += [geo.cylinder("rib", 6.0, 7.2 + i * 2.2, 8.2 + i * 2.2, "y", m["lead"], (0, 0), 16) for i in range(4)]
    return p


def dc_plug(m):
    p = [geo.loft("barrel", [circle(2.75, 3.6), circle(2.75, -8.6), circle(2.5, -9.0), circle(1.2, -9.0), circle(1.2, -6)], m["tvnickel"], False, False)]
    p.append(cone(m["lead"], [(4.3, 0.4), (4.7, 0.9), (4.7, 14), (4.2, 15), (3.6, 15.4), (2.6, DC_END)]))
    p += [geo.cylinder("rib", 4.3 - i * 0.24, 17.0 + i * 2.6, 18.4 + i * 2.6, "y", m["lead"], (0, 0), 12) for i in range(5)]
    return p


def shift(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


# --- power supply -----------------------------------------------------------------------------

PW, PD, PH = 75.0, 108.0, 52.0  # its foot and height
PSU_DC = (PW / 2 - 1.2, -PD / 2 + 9.0, 9.0)
PSU_AC = (4.0, PD / 2 - 1.2, 10.0)


def supply(m, arts):
    """UK 1400; the end with the mark is the rear (+y), the low-voltage lead leaves on the right near the front."""
    def lp(i, z, r=5.0):
        return geo.xy(geo.rrect(PW - 2 * i, PD - 2 * i, max(r - i * 0.3, 1), 4), z)

    up = [lp(2.8 + i, PH - 3 + 3 - v) for i, v in reversed(geo.edge_arc(3.0, 4))]
    body = geo.loft("psu", [lp(0.6, 15.3), *up], m["case"])
    low = geo.loft("psulow", [lp(1.2, 1.6), lp(0.3, 2.4), lp(0, 4), lp(0.3, 14.9)], m["case"])
    gap = geo.loft("psugap", [lp(1.2, 14), lp(1.2, 16)], m["void"], False, False)
    p = [body, low, gap]
    for x in (-24, 24):
        for y in (-41, 29):
            p.append(geo.box("pad", (13, 9, 1.8), (x, y, 0), m["rubber"], 0.3, 1))
    s = 58.0 / 84.15
    z = PH + 0.18
    p.append(case.raised("psusinclair", [[(x * s, y * s) for x, y in q] for q in arts["sinclair"]], (-29.0, 36.5, z), 0.6, m["case"], m["case"]))
    h, asp = arts["h"]["psu"], arts["psu"][1]
    p.append(mark(m, arts, "psu", 3.2, (-29.0 + h * asp / 2, 29.6, PH + 0.06), (1, 0, 0), (0, 1, 0)))
    p.append(rounded(m, arts, "psulabel", 36, 26, 2.0, (12.5, -34.5, PH + 0.08), (1, 0, 0), (0, 1, 0)))
    x, y, z = PSU_DC
    for i in range(5):
        p.append(geo.cylinder("relief", 3.6 - i * 0.28, x + i * 2.7, x + 1.7 + i * 2.7, "x", m["lead"], (y, z), 12))
    p.append(geo.cylinder("relief", 2.0, x, x + 14, "x", m["lead"], (y, z), 10))
    x, y, z = PSU_AC
    for i in range(6):
        p.append(geo.cylinder("relief", 5.0 - i * 0.24, y + i * 3.4, y + 2.2 + i * 3.4, "y", m["lead"], (x, z), 14))
    p.append(geo.cylinder("relief", 3.6, y, y + 21, "y", m["lead"], (x, z), 12))
    return p


def flat_lead(m, pts):
    """Flat black low-voltage lead: two cores moulded side by side, one with a thin dull red stripe."""
    p = [Vector(q) for q in pts]
    side = []
    for i, q in enumerate(p):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        side.append(Vector((-d.y, d.x, 0)).normalized() * 0.95)
    cores = [geo.tube("twin", [q + s * k for q, s in zip(p, side, strict=True)], 1.05, m["lead"], 7, 6) for k in (-1, 1)]
    up = Vector((0, 0, 0.86))
    return [*cores, geo.tube("stripe", [q + s * 0.95 + up for q, s in zip(p, side, strict=True)], 0.34, m["leadred"], 4, 6)]


def cables(m, at_pc, at_tv, at_psu):
    p = []
    # aerial lead: phono at the computer, coaxial plug in the set
    x, y, z = at_pc[0] + TV[0], at_pc[1] + TV_Y, at_pc[2] + TV[1]
    p += shift(phono_plug(m), (x, y, z))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    p += shift(tv.coax_plug(m), (ax, ay, az))
    s, e = y + PHONO_END - 2, ay + tv.PLUG_END - 2
    p.append(geo.tube("aerial", [(x, s, z), (x - 1, s + 13, z - 4), (x - 22, s + 27, 3.4), (x - 70, s + 30, 2.4), (-203, at_tv[1] + 36, 2.4), (-214, at_tv[1] + 130, 2.4),
                                 (-206, at_tv[1] + 236, 2.4), (-168, at_tv[1] + 290, 2.4), (-104, at_tv[1] + 298, 2.6), (ax + 30, at_tv[1] + 288, 16), (ax + 28, at_tv[1] + 262, 46), (ax + 13, at_tv[1] + 238, 65), (ax + 2, e + 9, az), (ax, e, az)],
                      2.3, m["lead"], 8, 6))  # fmt: skip
    # low voltage: out of the supply on its right, round its front, into the rear of the computer
    x, y, z = at_pc[0] + DC[0], at_pc[1] + DC_Y, at_pc[2] + DC[1]
    p += shift(dc_plug(m), (x, y, z))
    sx, sy, sz = at_psu[0] + PSU_DC[0], at_psu[1] + PSU_DC[1], PSU_DC[2]
    e = y + DC_END - 2
    p += flat_lead(m, [(x, e, z), (x + 2, e + 9, z - 4), (x + 20, e + 14, 2.2), (x + 58, e + 2, 1.3), (sx - 60, sy - 40, 1.3), (sx - 10, sy - 46, 1.3), (sx + 24, sy - 28, 1.6),
                       (sx + 30, sy - 8, 5), (sx + 13, sy, sz)])  # fmt: skip
    # mains of the supply and of the set, over the rear edge of the desk
    sx, sy, sz = at_psu[0] + PSU_AC[0], at_psu[1] + PSU_AC[1], PSU_AC[2]
    p.append(geo.tube("psumains", [(sx, sy + 19, sz), (sx + 2, sy + 40, 5), (sx + 8, sy + 90, 3.2), (sx - 2, sy + 180, 3.2), (sx - 6, 330, 3.2)], 3.0, m["lead"], 8, 5))
    p += shift(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 330 - at_tv[1], 3.4)]), at_tv)
    return p
