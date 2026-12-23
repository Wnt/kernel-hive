"""Oric Atmos: sockets behind the openings of the rear, plugs and leads.
The sockets are drawn in the case frame of oric_case.py. Sources: oric.sources.md."""

import math

import geo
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


def din(m, at, angles, w):
    """Socket block: face with a ring groove, key way and slots for the contacts; angles in degrees from the key way, which is at the bottom."""
    x, z = at
    b = geo.box("din", (19.6, 12, 16.6), (x + w, FACE - 6, z - 8.6), m["face"], 0.3, 1)
    geo.cut(b, [geo.cylinder("t", 7.75, FACE - 1.2, FACE + 1, "y", None, at, 32)], m["void"])
    p = [b, geo.loft("core", [circle(r, y, at, 32) for r, y in ((6.95, FACE - 1.3), (6.95, FACE - 0.15), (6.8, FACE))], m["face"], False)]
    p.append(geo.box("way", (3.2, 0.1, 2.3), (x, FACE + 0.02, z - 7.4), m["void"], 0))
    for a in angles:
        t = math.radians(a - 90)
        c, s = math.cos(t), math.sin(t)
        q = lambda r, h: (x + r * c - h * s, z + r * s + h * c)  # noqa: E731
        slot = [q(3.4, -0.35), q(5.0, -0.85), q(6.0, -0.55), q(6.0, 0.55), q(5.0, 0.85), q(3.4, 0.35)]
        p.append(geo.face("slot", geo.xz(slot, FACE + 0.06), (0, 1, 0), m["void"]))
        p.append(geo.face("contact", geo.xz([q(4.3, -0.12), q(5.4, -0.12), q(5.4, 0.12), q(4.3, 0.12)], FACE + 0.1), (0, 1, 0), m["glint"]))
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
        p += din(m, at, a, 0.1 if at is RGB else -0.1)
    p.append(geo.box("joint", (0.7, 6, 16), ((RGB[0] + TAPE[0]) / 2, FACE - 3.5, RGB[1] - 8.4), m["void"], 0))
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


# --- leads ----------------------------------------------------------------------


def flat_lead(m, pts):
    """Twin low-voltage lead: a black and a white-striped core side by side."""
    p = [Vector(q) for q in pts]
    side = [Vector((-(d := p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).y, d.x, 0)).normalized() * 0.9 for i in range(len(p))]
    out = [geo.tube("twin", [q + s * k for q, s in zip(p, side, strict=True)], 1.0, m["lead"], 6, 6) for k in (-1, 1)]
    return [*out, geo.tube("twin", [q + s * 1.25 + Vector((0, 0, 0.42)) for q, s in zip(p, side, strict=True)], 0.62, m["stripe"], 3, 6)]


def cables(m, at_pc, at_tv):
    p, pc = [], case.matrix(at_pc)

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
    # low voltage: along the left side of the set to the rear edge of the desk; its adaptor hangs in a wall socket out of sight
    y = FACE + 1.2  # clear of the tongue
    p += plug(dc_plug(m), DC[0], y, DC[1])
    a, b = pc @ Vector((DC[0], y + DC_END - 2, DC[1])), pc @ Vector((DC[0], y + DC_END + 8, DC[1]))
    left = at_tv[0] - tv.W / 2 - 24
    p += flat_lead(m, [a, b, (b.x - 16, b.y + 13, 5), (b.x - 50, b.y + 22, 1.3), (left + 6, t - 24, 1.3), (left - 3, t + 60, 1.3), (left, t + 220, 1.3), (left + 5, 330, 1.3)])
    q = tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 12, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 10, 330 - t, 3.4)])
    for o in q:
        geo.move(o, at_tv)
    return p + q
