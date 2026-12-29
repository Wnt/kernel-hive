"""Display of the CBM 720: 12 inch green tube in a rounded cabinet of two halves on a ball foot that lets it turn and tilt.
Frame of cbm710_case. The profile (depth against height) and the widths come from the solved photographs, see cbm710.sources.md."""

import math

import geo
from machines import cbm610_case as low
from machines import cbm610_monitor as tubes
from machines import cbm710_case as case

try:
    from mathutils import Vector
except ImportError:
    Vector = None

Z0, Z1, SEAM = 157.0, 437.0, 193.0
H = Z1 - Z0
WALL = 2.8
WIDE = 189.0
RADIUS, APEX = 500.0, 0.0
GLASS, RASTER = (250.0, 190.0), (232.0, 174.0)  # the picture keeps the 4:3 of the station's 1024 x 768
TUBE = (0.0, 152.0, 309.0)  # middle of the glass
TILT = 8.0  # the tube leans back
OPEN = (323.0, 217.0, 199.0)  # mask: width at its foot, height, lower edge
LEFT = (-1, 0, 0)
PIN = (54.0, 203.0)
NOTCH = 364.0  # depth of the lower screws' seats


def wide(z):
    """Half the width of the cabinet at height z."""
    s = (z - Z0) / H
    return WIDE - 24 * s + 4.5 * s * (1 - s)


def front(z):
    d = z - 196
    return 87.5 + (0.02 * d + 0.0009 * d * d if d > 0 else 0.0004 * d * d)


def back(z):
    d = z - 215
    return 388.5 - 0.28 * d - 0.00123 * d * d if d > 0 else 388.5 + 0.1 * d


def outline(e, r=36.0, rise=0.0, lift=0.0):
    """Cross-section, `e` smaller all round, as (x, z); its flanks lean in, sides and top are gently bowed. rise: how far the floor
    has come up (towards the rear)."""
    r = max(r - e, 6)
    out = []
    for x, z in geo.rrect_n(2 * WIDE - 2 * e, H - 2 * e, r, 6, 6):
        z = z + H / 2 + Z0
        s = (z - Z0) / H
        x *= wide(z) / WIDE
        z += (
            3.0 * s * s * (1 - (x / 150) ** 2)
            + rise * (1 - s) ** 2
            + lift * s**3
            - 0.8 * (1 - (x / 170) ** 2) * (1 - s) ** 8
        )
        out.append((x, z))
    return out


def ring(e, depth, r=36.0, rise=0.0, lift=0.0):
    """depth: a number (that plane) or a function of z."""
    f = depth if callable(depth) else lambda z: depth
    return [Vector((x, f(z), z)) for x, z in outline(e, r, rise, lift)]


def rim(d, e):
    return ring(e, lambda z: front(z) + d)


ROUND = [
    (11.0, 1.0),
    (8.6, 2.2),
    (6.2, 4.6),
    (3.8, 8.6),
    (1.5, 14.6),
    (0.3, 22.0),
    (0.0, 32.0),
]  # inset, depth behind the front


def opening(e, d=0.0, r=12.0):
    """Edge of the black mask on the front, `e` smaller all round."""
    w, h, z0 = OPEN
    out = []
    for x, z in geo.rrect_n(w - 2 * e, h - 2 * e, max(r - e, 2), 6, 6):
        z += h / 2 + z0
        s = (z - z0) / h
        x *= (w / 2 - 15 * s + 16 * s * (1 - s)) / (w / 2)
        z += 4.0 * s * (1 - (x / 150) ** 2) - 2.0 * (1 - s) * (1 - (x / 170) ** 2)
        out.append(Vector((x, front(z) + d, z)))
    return out


def lean(ob):
    """From the tube's own frame (glass apex at the origin) into the cabinet."""
    return geo.move(geo.move(ob, (0, 0, 0), (-TILT, 0, 0)), TUBE)


def glass_loop(w, h, r, d, bow=4.0):
    out = []
    for x, z in geo.rrect_n(w, h, r, 6, 6):
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bow * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bow * (1 - (2 * x / w) ** 2), z)
        out.append(Vector((x, geo.tube_y(x, z, 0, APEX, RADIUS) + d, z)))
    return out


def lean_loop(lp):
    a = math.radians(-TILT)
    return [
        Vector((p.x, TUBE[1] + p.y * math.cos(a) - p.z * math.sin(a), TUBE[2] + p.y * math.sin(a) + p.z * math.cos(a)))
        for p in lp
    ]


def bezel(m):
    """Front half: a hollow moulding, its rim stepped in to the mask."""
    lips = [opening(0, 7), opening(0, 2.6), opening(-0.6, 1.5), opening(-2.2, 0.3)]
    outer = [rim(d, e) for e, d in ROUND]
    outer += [ring(0, SEAM - 0.5)]
    inner = [ring(WALL, SEAM - 0.5), *(rim(d + WALL + (3 if e > 9 else 0), e + WALL * 0.8) for e, d in ROUND[::-1][:6])]
    return geo.loft("front", outer + inner, m["case"], closed=True), geo.loft(
        "rim", [*lips, *outer[:1]], m["case"], False, False
    )


def mask(m):
    """Black, with four sloping walls that run back to the glass."""
    lp = [opening(0.1, 5.0), opening(0.3, 1.9), opening(1.2, 1.7), opening(3.4, 3.4)]
    lp += [
        lean_loop(glass_loop(243 + 2 * g, 183 + 2 * g, 20 + g, d))
        for g, d in ((2.4, -4.6), (0.6, -2.6), (-0.4, -1.0), (-0.4, 0.8))
    ]
    ob = geo.loft("mask", lp, m["mask"], False, False)
    geo.shade(ob, math.radians(28))
    return ob


def tube(m):
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, 0, RASTER, m["screen"], m["tube"], 14)
    return lean(screen), lean(edge)


def shell_loops(d=0.0):
    """The rear half from the seam to its sloping back."""
    out = [ring(d + (0.35 if not d else 0), SEAM + (0.5 if not d else -4))]
    if not d:
        out.append(ring(0, SEAM + 1.2))
    end = 30.0
    for f in (0.35, 0.7, 1.0):
        out.append(
            ring(d + 9.0 * f**1.4, lambda z, f=f: SEAM + (back(z) - end - SEAM) * f, 36, 10 * f * f, 6.5 * f**1.4)
        )
    for t in (0.2, 0.4, 0.6, 0.8, 1.0):
        a = math.pi / 2 * t
        out.append(
            ring(
                d + 9.0 + (end - 4) * (1 - math.cos(a)),
                lambda z, a=a: back(z) - end + end * math.sin(a) - d,
                40,
                10,
                6.5,
            )
        )
    return out


SLOTS = [(i - 16.5) * 6.0 for i in range(34)]


def on_back(x, z, lift=0.0):
    """Point on the sloping back."""
    k = 0.28 + 0.00246 * (z - 215) if z > 215 else -0.1
    n = Vector((0, 1, k)).normalized()
    return Vector((x, back(z), z)) + n * lift


def pit(pts, d0, d1):
    """Tool for a recess in the sloping back: outline (x, z), from d0 (in) to d1 (out)."""
    return geo.loft("t", [[on_back(x, z, d) for x, z in pts] for d in (d0, d1)], None)


def close(ob, lp):
    """Cap a loft's last loop with strips between its two sides, so that a cap curved in height stays smooth."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    at = [min(bm.verts, key=lambda v, p=p: (v.co - p).length_squared) for p in lp]
    n = len(lp)
    twin = [min(range(n), key=lambda j, p=p: (lp[j].x + p.x) ** 2 + (lp[j].z - p.z) ** 2) for p in lp]
    done = set()
    for i in range(n):
        j = (i + 1) % n
        quad = [at[i], at[j], at[twin[j]], at[twin[i]]]
        key = frozenset(quad)
        if len(key) > 2 and key not in done:
            done.add(key)
            f = bm.faces.new(list(dict.fromkeys(quad)))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def hollow(d, mat):
    lp = shell_loops(d)
    return close(geo.loft("mshell", lp, mat, True, False), lp[-1])


def shell(m, arts):
    ob = hollow(0.0, m["case"])
    geo.cut(ob, [hollow(WALL, None)])
    geo.cut(ob, [pit(geo.rrect(209, 49, 2.5, 2, 0, 368), -1.2, 12)])
    tools = []
    for i, x in enumerate(SLOTS):
        short = i < 4 or i > 29
        z0, z1 = 346.2, 375.5 if short else 389.8
        k = 1 + (368 - z0) * 0.0006
        tools.append(
            pit(
                [
                    (x * (k if z < 360 else 1 / k) + dx, z)
                    for dx, z in geo.rrect(3.4, z1 - z0, 0.9, 1, 0, (z0 + z1) / 2)
                ],
                -22,
                14,
            )
        )
    geo.cut(ob, tools)
    geo.cut(
        ob,
        [
            pit(
                [
                    (PIN[0] + 5.2 * math.cos(math.tau * i / 20), PIN[1] + 5.2 * math.sin(math.tau * i / 20))
                    for i in range(20)
                ],
                -30,
                20,
            )
        ],
    )
    for s in (-1, 1):  # the lower screws sit in notches that run out below
        geo.cut(ob, [geo.prism("t", geo.rrect(13.0, 24, [0.5, 5, 5, 0.5], 3, s * 119.5, 177), "y", NOTCH, 420, None)])
    geo.cut(ob, [case.dish(70, 120, 200)])
    geo.shade(ob, math.radians(26))
    o = [ob, hump(m)]
    for x, z, d in ((-88, 383.8, -1.0), (88, 383.8, -1.0)):
        o += screw(m, on_back(x, z, d))
    for x in (-119.5, 119.5):
        o.append(geo.box("mshell_seat", (19, 2.6, 13), (x, NOTCH - 1.3, 176.5), m["case"], 0.0))
        o += screw(m, (x, NOTCH, 181.5))
    o.append(
        geo.decal("p_volts", 64, 26, hump_at(0.0, 0.42, -0.25), LEFT, hump_up(), m["plate"], arts["label_volts"][0])
    )
    c = on_back(*PIN)

    def turn(r, d):
        return [
            Vector((c.x + r * math.cos(math.tau * i / 14), c.y + d, c.z + r * math.sin(math.tau * i / 14)))
            for i in range(14)
        ]

    o.append(geo.loft("pin", [turn(2.9, -24), turn(2.9, 5.6), turn(2.3, 6.4)], m["white"]))
    o.append(geo.loft("seam", [ring(1.0, SEAM - 1.2), ring(1.0, SEAM + 1.6)], m["void"], False, False))
    o.append(
        geo.face(
            "fill_monitor",
            [on_back(x, z, -13) for x, z in ((-125, 332), (125, 332), (125, 397), (-125, 397))],
            (0, 1, 0.5),
            m["void"],
        )
    )
    return o


# the hump over the neck of the tube: half width, lower and upper edge where it leaves the back, and at its end
ROOT, END = (91.0, 230.0, 333.0), (81.0, 251.0, 300.5)
FACE = ((431.5, 299.0), (442.5, 265.0))  # its end face: y and z of the upper and the lower edge


def face_y(z):
    (ya, za), (yb, zb) = FACE
    q = (za - z) / (za - zb)
    return ya + (yb - ya) * min(q, 1.0) - max(q - 1, 0) * 13


def hump_loop(t, e, d):
    """t: 0 on the back .. 1 at the end; e: smaller all round; d: along y."""
    w, z0, z1 = (a + (b - a) * t for a, b in zip(ROOT, END, strict=True))
    out = []
    for x, z in geo.rrect(2 * (w - e), z1 - z0 - 2 * e, max(25 - 3 * t - e, 7), 6, 0, (z0 + z1) / 2):
        a, b = back(z) + 7, face_y(z)
        out.append(Vector((x, a + (b - a) * t + d, z)))
    return out


def hump(m):
    lp = [
        hump_loop(0, -8, -11),
        hump_loop(0, -5.5, -6.0),
        hump_loop(0, -2.2, -3.6),
        hump_loop(0, 0, 1.0),
        hump_loop(0.5, 0, 0),
    ]
    r = 13.0
    for i in range(6):
        a = math.pi / 2 * i / 5
        lp.append(hump_loop(1 - r * (1 - math.sin(a)) / 63, r * 0.85 * (1 - math.cos(a)), 0))
    ob = geo.loft("mshell_hump", lp, m["case"])
    u, n = hump_up(), hump_at(0, 0, 1) - hump_at(0, 0, 0)
    c = hump_at(0, 0.42, 0)
    geo.cut(
        ob,
        [
            geo.loft(
                "t",
                [[c + Vector((x, 0, 0)) + u * z + n * d for x, z in geo.rrect(90, 27.5, 1.5, 2)] for d in (-0.5, 6)],
                None,
            )
        ],
    )
    geo.shade(ob, math.radians(55))
    return ob


def hump_up():
    (ya, za), (yb, zb) = FACE
    return Vector((0, ya - yb, za - zb)).normalized()


def hump_at(x, t, lift):
    (ya, za), (yb, zb) = FACE
    u = hump_up()
    return Vector((x, yb + (ya - yb) * t, zb + (za - zb) * t)) + Vector((0, u.z, -u.y)) * lift


def screw(m, p, r=3.6):
    return low.screw(m, tuple(p), "+y", r)


def foot(m):
    """Cream collar that turns on the hood and runs up into the cabinet's underside, and the black ball dish within."""
    x, y = case.AXIS

    def ringz(r, z, n=40):
        return [Vector((x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z)) for i in range(n)]

    top = case.TOP
    a = geo.loft("neck", [ringz(83.6, top - 0.9), ringz(83.6, top + 26)], m["case"], False, False)
    b = geo.loft("ball", [ringz(83.6, top + 26), ringz(70, top + 21), ringz(48, top + 17)], m["black"], False, False)
    return [a, b]


def far(m):
    k = m["case"]
    pick = lambda lp: [lp[i] for i in range(0, len(lp), len(lp) // 16)][:16]  # noqa: E731
    lp = [pick(rim(2, 18)), pick(rim(9, 4)), pick(ring(0, SEAM)), pick(shell_loops()[4]), pick(shell_loops()[-1])]
    o = [geo.loft("f", lp, k, False)]
    f = [pick(opening(-1, 3)), pick(lean_loop(glass_loop(243, 183, 20, -3)))]
    # both rings are walked from the same corner, so the mask closes on the front
    o.append(geo.loft("f", [lp[0], *f], k, False, False))
    lp = [hump_loop(0, 0, -9), hump_loop(1, 8, -4)]
    o.append(geo.loft("f", [[p for i, p in enumerate(q) if i % 7 in (0, 3)] for q in lp], k, False))
    o.append(geo.cylinder("f", 82, case.TOP - 1, case.TOP + 19, "z", k, case.AXIS, 14))
    return o


__all__ = ["bezel", "far", "foot", "mask", "shell", "tube", "tubes"]
