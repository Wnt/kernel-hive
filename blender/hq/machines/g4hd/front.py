"""Front of the Power Mac G4 (FW 800): loudspeaker in its well, the mirrored panel with two drive doors, power button and headphone jack,
four air intakes. Tower's own frame, as g4/shell.py.

SCALED from a photo laid flat with a camera solved from twelve known points of the shell; widths then stretched by 1.05, which makes the
expansion slots at the rear come out at their standard 20.32 mm. ESTIMATED: depths of the well, of the panel and of the intakes."""

import math

import geo
import ports

from machines.g4 import shell as sh

FY = -(sh.edge_y(0) - 1.2)  # the middle of the front is flat
FACE = FY + 0.9  # the mirror lies this deep in its opening
PANEL = (149.0, 110.5, 14.0, 216.5)  # width, height, corner, middle
DOORS = (138.0, 165.4, 207.0, 248.8, 11.5)  # width, foot, joint, top, corner
POWER_Z, JACK = 257.6, (57.0, 257.0)
SPEAKER = (330.0, 18.0)
INTAKES = [-43.8, -14.6, 14.6, 43.8]
INTAKE = (19.5, 35.5, 108.0)
circle = ports.circle


def skin(x, z):
    """|y| of the moulded face as it is meshed: straight between its rows, up to 0.4 mm outside the curve of g4/shell.py."""
    rz = sh._ridge(x)[1]
    rows = [r * rz for r in sh.ENDROWS]
    a = z - sh.MID
    i = min(len(rows) - 2, max(0, sum(r <= a for r in rows) - 1))
    lo, hi = rows[i], rows[i + 1]
    t = (a - lo) / (hi - lo)
    return sh.face("end", x, lo) * (1 - t) + sh.face("end", x, hi) * t


def on(x, z, h=0.0):
    return geo.Vector((x, -(skin(x, z) + h), z))


def y_at(z):
    return on(0, z).y


def _stadium(w, h, x, z, n=5):
    return geo.rrect(w, h, w / 2 - 0.01, n, x, z)


def openings(ob):
    """Everything that goes through the front moulding."""
    w, h, r, cz = PANEL
    cuts = [geo.prism("c", geo.rrect(w + 5.4, h + 5.4, r + 2.7, 6, 0, cz), "y", -240, -150, None)]
    cuts.append(geo.prism("c", circle(SPEAKER[1] + 2.6, 28, 0, SPEAKER[0]), "y", -240, -150, None))
    cuts += [
        geo.prism("c", _stadium(INTAKE[0] + 3.0, INTAKE[1] + 3.0, x, INTAKE[2]), "y", -240, -150, None) for x in INTAKES
    ]
    geo.cut(ob, cuts)


def _lip(name, m, big, small, z, depth, mat="groove"):
    """Soft edge of an opening: from the face inwards over a small round."""
    ob = geo.loft(
        name,
        [[on(*p, 0.0) for p in big], [on(*p, -1.4) for p in small], geo.xz(small, y_at(z) + depth)],
        m[mat],
        False,
        False,
    )
    if sum(q.normal.y * q.area for q in ob.data.polygons) > 0:  # it looks forward
        ob.data.flip_normals()
    geo.shade(ob, math.radians(50))
    return ob


def speaker(m):
    z, r = SPEAKER
    y = y_at(z)
    p = [_lip("f_spwell", m, circle(r + 2.6, 28, 0, z), circle(r, 28, 0, z), z, 9.4)]
    st = [(18.0, 9.2), (17.2, 8.2), (16.2, 7.8), (15.9, 9.0)]
    p.append(geo.loft("f_spring", [geo.xz(circle(a, 28, 0, z), y + d) for a, d in st], m["ring"], False, False))
    cone = [(15.9, 9.0), (13.2, 8.7), (10.9, 9.6)]
    p.append(geo.loft("f_cone", [geo.xz(circle(a, 28, 0, z), y + d) for a, d in cone], m["cone"], False, False))
    dome = [(10.9, 9.7), (10.6, 7.9), (9.6, 6.6), (7.6, 5.4), (5.0, 4.6), (2.6, 4.2), (0.5, 4.05)]
    ob = geo.loft("f_dome", [geo.xz(circle(a, 28, 0, z), y + d) for a, d in dome], m["mirror"], False, True)
    geo.shade(ob, math.radians(50))
    return [*p, ob]


def intakes(m):
    """Each is a bright steel duct that turns up behind its opening: slope below, dark above."""
    w, h, z = INTAKE
    y, out = y_at(z), []
    for x in INTAKES:
        out.append(_lip("f_intlip", m, _stadium(w + 3.0, h + 3.0, x, z), _stadium(w, h, x, z), z, 3.6))
        duct = [(3.4, 0), (9, 3), (17, 14), (24, 30)]
        ob = geo.loft(
            "f_duct",
            [geo.xz(_stadium(w + 0.1, h - 0.1 - up * 0.25, x, z + up * 0.72), y + d) for d, up in duct],
            m["duct"],
            False,
            False,
        )
        ob.data.flip_normals()
        geo.shade(ob, math.radians(70))
        out.append(ob)
        lid = geo.face("f_ductend", geo.xz(_stadium(w + 0.1, h - 7.7, x, z + 21.5), y + 23.8), (0, -1, 0), m["black"])
        out.append(lid)
    return out


def panel(m, arts):
    """The mirrored plate round the doors, in the dark rim of its opening. (what stays, the upper door)"""
    w, h, r, cz = PANEL
    dw, z0, zm, z1, dr = DOORS
    y = FACE
    p = [
        _lip(
            "f_rim",
            m,
            geo.rrect(w + 5.4, h + 5.4, r + 2.7, 6, 0, cz),
            geo.rrect(w + 0.3, h + 0.3, r, 6, 0, cz),
            cz,
            5.0,
        )
    ]
    plate = geo.prism("f_mirror", geo.rrect(w, h, r, 6, 0, cz), "y", y, y + 2.2, m["mirror"], 0.45, 1)
    gap = 0.45
    cuts = [geo.prism("c", geo.rrect(dw + 2 * gap, z1 - z0 + 2 * gap, dr + gap, 5, 0, (z0 + z1) / 2), "y", y - 5, y + 9, None),
            geo.prism("c", circle(6.75, 28, 0, POWER_Z), "y", y - 5, y + 9, None), geo.prism("c", circle(3.7, 20, *JACK), "y", y - 5, y + 9, None)]  # fmt: skip
    geo.cut(plate, cuts, m["groove"])
    p.append(plate)
    low = geo.prism(
        "f_blank",
        geo.rrect(dw, zm - z0 - 0.3, [dr, 0.4, 0.4, dr], 5, 0, (z0 + zm - 0.3) / 2),
        "y",
        y,
        y + 2.2,
        m["mirror"],
        0.4,
        1,
    )
    p.append(low)
    for q in ((-dw / 2 - 2, -73.4, 165, 249), (73.4, dw / 2 + 2, 165, 249)):  # nothing shows through the gaps
        p.append(
            geo.box("f_behind", (abs(q[1] - q[0]), 0.8, q[3] - q[2]), ((q[0] + q[1]) / 2, y + 3.2, q[2]), m["black"], 0)
        )
    p.append(geo.box("f_behind", (150, 0.8, 42.5), (0, y + 3.2, 163.6), m["black"], 0))
    p.append(geo.box("f_behind", (150, 0.8, 21), (0, y + 3.2, 249.4), m["black"], 0))
    door = geo.prism(
        "f_door",
        geo.rrect(dw, z1 - zm - 0.3, [0.4, dr, dr, 0.4], 5, 0, (zm + z1 + 0.3) / 2),
        "y",
        y,
        y + 2.2,
        m["mirror"],
        0.4,
        1,
    )
    inner = geo.box("f_doorback", (dw - 5, 1.0, 34), (0, y + 2.6, zm + 3.4), m["sock"], 0)
    return p, [door, inner]


def button(m):
    """Power button of clear plastic over silver; its mark is the window of the lamp."""
    y = FACE

    def lp(r, d):
        return geo.xz(circle(r, 24, 0, POWER_Z), y - d)

    ob = geo.loft(
        "f_power", [lp(6.45, -2.4), lp(6.45, 0.1), lp(6.0, 0.55), lp(5.3, 0.55), lp(4.9, 0.3)], m["btn"], False, True
    )
    geo.shade(ob, math.radians(30))
    q = y - 0.36
    cz, r0, r1, n = POWER_Z - 0.35, 2.05, 2.95, 14
    arc = [math.radians(128 + 284 * i / n) for i in range(n + 1)]
    ring = [(r1 * math.cos(t), cz + r1 * math.sin(t)) for t in arc] + [
        (r0 * math.cos(t), cz + r0 * math.sin(t)) for t in reversed(arc)
    ]
    bar = geo.rrect(0.95, 3.5, 0.45, 3, 0, cz + 2.35)
    return [ob, *(geo.prism("f_powerlamp", s, "y", q, q + 0.5, m["lens"]) for s in (ring, bar))]


def jack(m, arts):
    x, z = JACK
    st = [(3.6, -1.5), (3.6, 0.25), (3.2, 0.5), (2.3, 0.4), (1.85, 0.0), (1.8, -7)]
    p = [geo.loft("f_jack", [geo.xz(circle(r, 14, x, z), FACE - d) for r, d in st], m["steel"], False, False),
         geo.face("f_jackin", geo.xz(circle(1.8, 14, x, z), FACE + 6.5), (0, -1, 0), m["black"])]  # fmt: skip
    rect, asp = arts["i_phones"]
    return [
        *p,
        geo.decal("d_phones", 2.9 * asp, 2.9, (x, FACE - 0.08, z + 6.0), (1, 0, 0), (0, 0, 1), m["decal"], rect),
    ]


def front(m, arts):
    stay, door = panel(m, arts)
    return speaker(m) + intakes(m) + stay + button(m) + jack(m, arts), door
