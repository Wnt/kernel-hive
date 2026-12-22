"""Oric Atmos: sockets behind the openings of the rear, the mains adaptor, plugs and leads.
The sockets are drawn in the case frame of oric_case.py. Sources: oric.sources.md."""

import math

import geo
from commodore import rounded
from machines import oric_art as prints
from machines import oric_case as case
from machines import tv_fidelity14 as tv
from machines.spectrum_ports import DC_END, PHONO_END, circle, dc_plug, phono_plug

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

UHF, RGB, TAPE = (87.6, -21.4), (41.8, -22.4), (21.9, -22.4)
PRINTER, EXPANSION, DC = (-17.1, 20, 33.0), (-60.1, 34, 50.8), (-90.2, -18.0)
ROW_Z, FACE = -18.1, 158.4
UHF_Y = 161.6


def din(m, at, angles):
    """Socket face: groove, key way and contacts; angles in degrees from the key way, which is at the bottom."""
    x, z = at
    p = [geo.loft("groove", [circle(r, FACE + 0.06, at, 28) for r in (7.75, 7.0)], m["void"], False, False)]
    p.append(geo.box("way", (3.0, 0.1, 2.2), (x, FACE + 0.02, z - 7.4), m["void"], 0))
    for a in angles:
        t = math.radians(a - 90)
        q = (x + 4.9 * math.cos(t), z + 4.9 * math.sin(t))
        p.append(geo.cylinder("hole", 1.15, FACE - 0.2, FACE + 0.06, "y", m["void"], q, 10))
        c = geo.box("contact", (0.42, 0.1, 1.2), (0, 0, -0.6), m["nickel"], 0)
        p.append(geo.move(c, (q[0], FACE + 0.06, q[1]), (0, -(a - 90) + 90, 0)))
    return p


def header(m, at):
    """Shrouded pin header; the slot in its wall is on the lower side of the machine."""
    x, n, w = at
    b = geo.box("header", (w, 9.4, 8.9), (x, FACE - 4.7, ROW_Z - 4.45), m["black"], 0.25, 1)
    geo.cut(b, [geo.box("t", (w - 2.2, 9, 6.7), (x, FACE - 2.4, ROW_Z - 3.35), None, 0)], m["soft"])
    geo.cut(b, [geo.box("t", (4.4, 9.4, 2), (x, FACE - 2.4, ROW_Z - 5.0), None, 0)], m["black"])
    p = [b]
    for i in range(n // 2):
        for s in (-1, 1):
            o = geo.box("pin", (0.64, 5.4, 0.64), (x + (i - (n / 2 - 1) / 2) * 2.54, FACE - 4.3, ROW_Z + s * 1.27 - 0.32), m["gold"], 0)
            p.append(o)
    return p


def rear(m):
    p = []
    for at, a in ((RGB, (90, 135, 180, 225, 270)), (TAPE, (45, 90, 135, 180, 225, 270, 315))):
        p.append(geo.box("din", (19.6, 12, 16.6), (at[0] + (0.1 if at is RGB else -0.1), FACE - 6, at[1] - 8.6), m["face"], 0.3, 1))
        p += din(m, at, a)
    for h in (PRINTER, EXPANSION):
        p += header(m, h)
    x, z = DC
    b = geo.box("jack", (8.8, 12, 9.4), (x, FACE - 6, z - 4.7), m["soft"], 0.3, 1)
    geo.cut(b, [geo.cylinder("t", 3.1, FACE - 9, FACE + 1, "y", None, DC, 24)], m["void"])
    p += [b, geo.cylinder("pin", 1.05, FACE - 9.2, FACE - 0.8, "y", m["nickel"], DC, 12, 0.3)]
    # aerial socket on the tin box of the modulator
    x, z = UHF
    p.append(geo.box("modulator", (15, 1, 14.5), (x, 155.4, -29.3), m["tin"], 0))
    y = 156.3
    p.append(geo.loft("flange", [circle(5.3, y, UHF, 28), circle(5.3, y + 0.6, UHF, 28), circle(4.1, y + 0.6, UHF, 28)], m["nickel"], False, False))
    p.append(geo.loft("sleeve", [circle(4.1, y, UHF, 28), circle(4.1, UHF_Y - 0.4, UHF, 28), circle(3.8, UHF_Y, UHF, 28), circle(3.2, UHF_Y, UHF, 28), circle(3.2, UHF_Y - 0.6, UHF, 28)], m["nickel"], False, False))
    p.append(geo.cylinder("insul", 3.2, y, UHF_Y - 0.5, "y", m["white"], UHF, 28))
    p.append(geo.cylinder("bore", 1.6, y, UHF_Y - 0.42, "y", m["void"], UHF, 28))
    # stand-ins for the board: it hangs from the upper half with its parts downwards
    p.append(geo.box("fill_board", (196, 120, 1.6), (0, 92, -13.6), m["void"], 0))
    p.append(geo.box("fill_shade", (200, 0.4, 24), (0, 149, -36), m["void"], 0))
    return p


# --- mains adaptor ----------------------------------------------------------------------

AH, SEAM, DEEP = 97.0, 43.5, 58.0
LEAN = 7.5  # the front falls back by this much towards the top
OUT = (14.0, 47.5, 0.0)  # where its lead leaves


def half(z, back):
    """Half width of the adaptor, narrower towards the foot."""
    return (33.2 if back else 31.8) + (38.0 - 33.2) * z / AH


def front(z):
    return LEAN * z / AH


def adaptor(m, arts):
    """Upright, label to the front (-y), foot at z = 0."""
    def lp(i, y, z0, z1, back, r=4.0):
        pts = geo.rrect(2, z1 - z0 - 2 * i, 0.01, 1, 0, (z0 + z1) / 2)
        pts = geo.rrect(60, z1 - z0 - 2 * i, r, 4, 0, (z0 + z1) / 2)
        return [Vector((x / 30 * (half(z, back) - i), y(z) if callable(y) else y, z)) for x, z in pts]

    f = [lp(3.2 * (1 - math.sin(a)), lambda z, a=a: front(z) + 3.2 * (1 - math.cos(a)), 7.5, 92.5, False) for a in (0, 0.4, 0.8, 1.2, math.pi / 2)]
    body = geo.loft("adaptor", [*f, lp(0, 24, 2.6, 95.6, True), lp(0, SEAM - 0.3, 0.6, 96.6, True)], m["case"])
    back = geo.loft("adaptorback", [lp(0, SEAM + 0.3, 0.6, 96.6, True), lp(0, DEEP - 1.5, 0.3, AH, True), lp(1.5, DEEP, 0.3, AH, True)], m["case"])
    gap = geo.loft("gap", [lp(1.0, SEAM - 1, 0.6, 96.6, True), lp(1.0, SEAM + 1, 0.6, 96.6, True)], m["void"], False, False)
    for s in (-1, 1):  # three cooling grooves on each flank, near the foot
        geo.cut(body, [geo.box("t", (5, 42, 4.6), (s * (half(z, True) + 0.4), 18, z), None, 0) for z in (9.0, 15.8, 22.6)], m["case"])
    geo.shade(body, math.radians(35))
    p = [body, back, gap]
    mid, t = 64.0, math.atan(LEAN / AH)
    up = (0, math.sin(t), math.cos(t))
    p.append(rounded(m, arts, "adaptor", *prints.ADAPTOR, 0.5, (0, front(mid) - 0.12, mid), (1, 0, 0), up))
    # the plug, moulded in one with the back, and its two pins
    p.append(geo.box("euro", (34, 13, 14), (0, DEEP + 6, 56), m["black"], 1.6, 2))
    for s in (-1, 1):
        p.append(geo.cylinder("sleeve", 1.9, DEEP + 12, DEEP + 22.5, "y", m["black"], (s * 9.5, 63), 12))
        p.append(geo.cylinder("prong", 2.0, DEEP + 22.5, DEEP + 31.5, "y", m["nickel"], (s * 9.3, 63), 12, 0.8))
    x, y, _ = OUT
    for i in range(6):
        p.append(geo.cylinder("relief", 3.3 - i * 0.2, -3.4 - i * 2.6, -1.6 - i * 2.6, "z", m["lead"], (x, y), 12))
    p.append(geo.cylinder("relief", 2.1, -19, 1, "z", m["lead"], (x, y), 10))
    return p


def lying(loc):
    """On its flank, foot to the right, label to the viewer, so that the pins point away and the lead runs free."""
    t = Matrix.Rotation(math.radians(-90) + math.atan((38.0 - 33.2) / AH), 4, "Y")
    low = min((t @ Vector((-half(z, True), 0, z))).z for z in (0.6, AH))
    return Matrix.Translation(Vector((loc[0], loc[1], loc[2] - low))) @ t


def flat_lead(m, pts):
    """Twin low-voltage lead: a black and a white-striped core side by side."""
    p = [Vector(q) for q in pts]
    side = [Vector((-(d := p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).y, d.x, 0)).normalized() * 0.9 for i in range(len(p))]
    out = [geo.tube("twin", [q + s * k for q, s in zip(p, side, strict=True)], 1.0, m["lead"], 6, 6) for k in (-1, 1)]
    return [*out, geo.tube("twin", [q + s * 1.25 + Vector((0, 0, 0.42)) for q, s in zip(p, side, strict=True)], 0.62, m["stripe"], 3, 6)]


def cables(m, at_pc, at_tv, at_psu):
    p, pc, psu = [], case.matrix(at_pc), lying(at_psu)

    def plug(parts, x, y, z):
        for o in parts:
            o.data.transform(pc @ Matrix.Translation(Vector((x, y, z))))
        return parts

    # aerial lead: phono plug in the computer, coaxial plug in the set, round its right side
    p += plug(phono_plug(m), UHF[0], UHF_Y, UHF[1])
    a, b = pc @ Vector((UHF[0], UHF_Y + PHONO_END - 2, UHF[1])), pc @ Vector((UHF[0], UHF_Y + PHONO_END + 12, UHF[1]))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    q = tv.coax_plug(m)
    for o in q:
        geo.move(o, (ax, ay, az))
    p += q
    e, t = ay + tv.PLUG_END - 2, at_tv[1]
    p.append(geo.tube("aerial", [a, b, (b.x + 22, b.y + 13, 6), (b.x + 64, b.y + 18, 2.4), (199, t + 24, 2.4), (212, t + 120, 2.4), (206, t + 226, 2.6), (174, t + 276, 5.5), (138, t + 288, 9.4), (96, t + 292, 5.0), (20, t + 296, 2.6),
                                 (ax + 60, t + 294, 4), (ax + 26, t + 284, 22), (ax + 12, t + 262, 50), (ax + 2, e + 11, az - 2), (ax, e, az)], 2.4, m["lead"], 8, 6))  # fmt: skip
    # low voltage
    p += plug(dc_plug(m), DC[0], FACE, DC[1])
    a, b = pc @ Vector((DC[0], FACE + DC_END - 2, DC[1])), pc @ Vector((DC[0], FACE + DC_END + 8, DC[1]))
    s, w = psu @ Vector((OUT[0], OUT[1], -17.5)), psu @ Vector((OUT[0], OUT[1], -30))
    p += flat_lead(m, [s, (w.x, w.y, w.z - 3), (w.x + 14, w.y - 10, 14), (w.x + 22, w.y - 32, 1.4), (w.x + 4, w.y - 62, 1.3), (w.x + 12, b.y - 6, 1.3), ((w.x + b.x) / 2 + 12, b.y + 22, 1.3), (b.x - 16, b.y + 14, 5), b, a])
    q = tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 12, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 10, 330 - t, 3.4)])
    for o in q:
        geo.move(o, at_tv)
    return p + q
