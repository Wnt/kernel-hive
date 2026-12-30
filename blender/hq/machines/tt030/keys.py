"""The TT030's own keyboard: the key set of the 1040ST (same caps, atarist/keys.py) in a separate wedge with ten straight
function keys and a connector wing at each side. Own frame: x right, y = depth from the front edge, z above the desk."""

import math

import geo
from machines.atarist import case as st
from machines.atarist import keys as stk
from machines.atarist.case import bar, block, quads
from machines.atarist.ports import dee, mark
from machines.tt030.ports import jack
from machines.ultra20.ports import grow

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

W, DEEP, ZF, ZB, ZU = (
    484.0,
    171.2,
    15.5,
    45.6,
    30.7,
)  # width, depth, heights: front edge, rear edge, under the rear overhang
ANG = math.atan2(ZB - ZF, DEEP)
C, S = math.cos(ANG), math.sin(ANG)
WING = (94.5, 140.7, 6.0)  # y from, y to, how far it stands out
PORT_Y, PORT_Z = 118.0, 12.4
# sideways and up the slope: where the three blocks of keys stand compared with the 1040ST
SHIFT, RISE = ((80.0, 3.3), (143.0, -2.0), (999.0, -3.4)), 2.8
LEFT = stk.X0 + SHIFT[0][1]
FROW = (128.8, 141.8)


def deck(x, s, n=0.0):
    """s mm up the slope from the front edge, n above its surface."""
    return Vector((x, s * C - n * S, ZF + s * S + n * C))


def well(d=0.0):
    """Openings for the three blocks, (x, s) counter-clockwise, d mm wider all round."""
    u, t = stk.U, stk.TOP + RISE
    x0, x1 = LEFT - 0.9, LEFT + 15.5 * u + 0.9
    r = [t - i * u for i in range(6)]
    main = [(x0, r[4] - 0.8), (LEFT + 1.25 * u - 0.9, r[4] - 0.8), (LEFT + 1.25 * u - 0.9, r[5] - 0.8), (LEFT + 13.25 * u + 0.9, r[5] - 0.8), (LEFT + 13.25 * u + 0.9, r[4] - 0.8),
            (LEFT + 13.75 * u + 0.9, r[4] - 0.8), (LEFT + 13.75 * u + 0.9, r[3] - 0.8), (x1, r[3] - 0.8), (x1, r[0] + 0.8), (x0, r[0] + 0.8)]  # fmt: skip
    a, b = 81.6 + SHIFT[1][1], 145.6 + SHIFT[2][1]
    box = lambda p, q, lo: [  # noqa: E731
        (p - 0.9, r[lo] - 0.8),
        (q + 0.9, r[lo] - 0.8),
        (q + 0.9, r[0] + 0.8),
        (p - 0.9, r[0] + 0.8),
    ]
    out = [main, box(a, a + 3 * u, 3), box(b, b + 4 * u, 5)]
    return [grow(p, d) for p in out] if d else out


def caps(m, arts):
    """The 1040ST's caps, moved from its deck to this one."""
    ob = stk.caps(m, arts)
    for v in ob.data.vertices:
        x, y, z = v.co
        s, t = y * st.COS + (z - st.SEAM[0]) * st.SIN, -y * st.SIN + (z - st.SEAM[0]) * st.COS
        v.co = deck(x + next(d for edge, d in SHIFT if x < edge), s + RISE, t - 7.5)
    ob.data.update()
    return ob


def fkeys(m, arts):
    """Ten straight, rounded function keys in the shallow channel."""
    out, p = [], 15.5 * stk.U / 10
    s0, s1 = FROW
    arc = [
        (s0 + 0.7, -6.5),
        (s0 + 0.7, -1.4),
        (s0 + 1.5, 1.2),
        (s0 + 3.2, 3.0),
        (s0 + 5.6, 3.9),
        (s1 - 4.6, 3.8),
        (s1 - 2.6, 2.6),
        (s1 - 1.2, 0.4),
        (s1 - 0.7, -2.2),
        (s1 - 0.7, -6.5),
    ]
    for i in range(10):
        x = LEFT + p * i
        rows = [(0.55, 1.6), (0.95, 0.5), (1.6, 0.0), (p - 1.6, 0.0), (p - 0.95, 0.5), (p - 0.55, 1.6)]
        ob = geo.loft(
            "fkey",
            [
                [
                    deck(x + a, min(max(s, s0 + 0.7 + d * 0.5), s1 - 0.7 - d * 0.5), n - (d if n > -3 else 0))
                    for s, n in arc
                ]
                for a, d in rows
            ],
            m["fkey"],
        )
        out.append(ob)
        out.append(mark(m, arts, f"F{i + 1}", deck(x + 7.6, s0 + 7.0, 4.0), (1, 0, 0), deck(0, 1) - deck(0, 0)))
    return out


def case(m, arts):
    c, hw = m["case"], W / 2
    line = lambda y, d: ZF + y * (ZB - ZF) / DEEP - d  # noqa: E731
    top = [
        (0.3, 9.1),
        (3, 9.3),
        (DEEP - 3, line(DEEP - 3, 12.7)),
        (DEEP - 0.3, line(DEEP, 12.7)),
        (DEEP, ZB - 1.6),
        (DEEP - 1.6, ZB - 0.1),
        (1.4, ZF + 0.1),
        (0, ZF - 1.2),
    ]
    upper = bar("kcase", top, hw, c, 1.6, 3)
    ks = [geo.loft("k", [[deck(x, s, -12) for x, s in p], [deck(x, s, 6) for x, s in p]], None) for p in well()]
    geo.cut(upper, ks)
    # the channel of the function keys: two shallow slopes with an upright end
    a, b = LEFT - 1.0, LEFT + 15.5 * stk.U + 1.0
    prof = [(120.6, 0.0), (FROW[0], -1.6), (FROW[1], -1.6), (169.0, 0.0), (169.0, 6), (120.6, 6)]
    geo.cut(upper, [geo.loft("k", [[deck(x, s, n) for s, n in prof] for x in (a, b)], None)])
    slot = [(a + 0.2, FROW[0]), (b - 0.2, FROW[0]), (b - 0.2, FROW[1]), (a + 0.2, FROW[1])]
    geo.cut(upper, [geo.loft("k", [[deck(x, s, -9) for x, s in slot], [deck(x, s, 4) for x, s in slot]], None)])
    # tray, and behind it the overhang under which the coiled lead goes in
    lower = bar(
        "kbase",
        [(1.6, 3.0), (WING[1], 3.0), (WING[1], line(WING[1], 13.2)), (0.6, 8.6), (0.6, 4.2)],
        hw - 0.4,
        c,
        1.2,
        2,
    )
    back = bar(
        "kbase",
        [
            (WING[1] - 3, line(WING[1], 13.4) - 1.2),
            (DEEP - 1.2, ZU),
            (DEEP - 1.0, line(DEEP, 13.2)),
            (WING[1] - 3, line(WING[1] - 3, 13.2)),
        ],
        hw - 0.4,
        c,
        1.0,
        2,
    )
    joint = bar(
        "kseam",
        [(1.4, 8.2), (DEEP - 1.8, line(DEEP, 13.8)), (DEEP - 1.8, line(DEEP, 11.8)), (1.4, 10)],
        hw - 1.4,
        m["seam"],
        0.5,
        1,
    )
    out = [upper, lower, back, joint]
    for s in (-1, 1):
        y0, y1, w = WING
        prof = [(y0, 0.4), (y1 - 0.6, 0.4), (y1, 1.0), (y1, 25.6), (y1 - 1.4, 27.2), (y0 + 5.0, 21.4), (y0, 19.4)]
        x = lambda d, s=s: s * (hw + w - d)  # noqa: E731
        shrink = lambda d, prof=prof, y0=y0, y1=y1: [  # noqa: E731
            (min(max(y, y0 + d), y1 - d), max(0.4, z - (d if z > 5 else 0))) for y, z in prof
        ]
        wing = geo.loft(
            "wing",
            [geo.yz(prof, s * (hw - 3)), geo.yz(prof, x(1.0)), geo.yz(shrink(0.4), x(0.3)), geo.yz(shrink(1.0), x(0))],
            c,
        )
        geo.cut(wing, [geo.box("k", (11, 20.4, 11.8), (s * (hw + w), PORT_Y, PORT_Z - 5.9), None, 0.6, 1)], m["socket"])
        gap = [geo.box("k", (0.9, WING[1] - WING[0] + 4, 0.5), (s * (hw + w), (y0 + y1) / 2, PORT_Z), None, 0)]
        geo.cut(wing, gap, m["seam"])  # the wing has an upper and a lower half as well
        out.append(wing)
        out += port(m, arts, s, hw + w)
    for x, y in ((-200, 14), (200, 14), (-200, 126), (200, 126)):
        ring = lambda q, z, x=x, y=y: [  # noqa: E731
            Vector((x + q * math.cos(i * math.tau / 16), y + q * math.sin(i * math.tau / 16), z)) for i in range(16)
        ]
        out.append(geo.loft("kfoot", [ring(6, 3.2), ring(6, 0.6), ring(5.2, 0)], m["rubber"], False, True))
    up = deck(0, 1) - deck(0, 0)
    out.append(mark(m, arts, "i_fuji", deck(214.6, 125.6, 0.06), (1, 0, 0), up, 0.72))
    # jack of the coiled lead in the wall behind the left wing
    out.append(block("kjack", -196, -181, WING[1] - 1, WING[1] + 0.3, 8, 21, m["socket"]))
    return out


def port(m, arts, s, x):
    """Male DE-9 in the wing's opening, wide side up."""
    o = Vector((s * (x - 6.6), PORT_Y, PORT_Z))
    # the pattern is made facing the rear and turned to the side
    parts = [
        geo.loft(
            "db9s",
            [
                geo.xz(q, d)
                for q, d in (
                    (dee(0, 0, 18.1, 9.1, 2.6), 0),
                    (dee(0, 0, 18.1, 9.1, 2.6), 6.0),
                    (dee(0, 0, 16.9, 7.9, 2.2), 6.0),
                    (dee(0, 0, 16.9, 7.9, 2.2), 0.6),
                )
            ],
            m["socket"],
            False,
            True,
        )
    ]
    for n, dz in ((5, 1.42), (4, -1.42)):
        parts += [
            geo.box("pin", (1.0, 4.4, 1.0), ((i - (n - 1) / 2) * 2.77, 2.9, dz - 0.5), m["pin"], 0.3, 1)
            for i in range(n)
        ]
    del arts
    for p in parts:
        geo.move(p, o, (0, 0, -90 * s))
    return parts


def plate(m):
    """What shows between the caps and between the function keys."""
    out = []
    for pts in well(0.6)[1:]:
        out.append(quads("keyplate", [[deck(x, s, -4.8) for x, s in pts]], m["galv"]))
    out.append(quads("keyplate", [[deck(x, s, -4.8) for x, s in well()[0]]], m["galv"]))
    a, b = LEFT - 1, LEFT + 15.5 * stk.U + 1
    out.append(
        quads(
            "fill_fkeys",
            [
                [
                    deck(x, s, -5.8)
                    for x, s in ((a, FROW[0] - 0.5), (b, FROW[0] - 0.5), (b, FROW[1] + 0.5), (a, FROW[1] + 0.5))
                ]
            ],
            m["void"],
        )
    )
    for ob in out:
        if ob.data.polygons[0].normal.z < 0:
            ob.data.flip_normals()
    return out


def far(m):
    c, hw = m["case"], W / 2
    out = [geo.prism("f", [(0, 1), (WING[1], 1), (WING[1], 26), (DEEP, ZU), (DEEP, ZB), (0, ZF)], "x", -hw, hw, c)]
    for s in (-1, 1):
        out.append(
            geo.prism(
                "f",
                [(WING[0], 0.5), (WING[1], 0.5), (WING[1], 27), (WING[0], 20)],
                "x",
                *sorted((s * (hw - 1), s * (hw + WING[2]))),
                c,
            )
        )
    for p in well(-1.5):
        inner = [(x, s) for x, s in grow(p, -2.0)]
        out.append(
            geo.loft(
                "f", [[deck(x, s, -0.5) for x, s in p], [deck(x, s, 7.4) for x, s in inner]], m["key"], False, True
            )
        )
    a, b = LEFT + 0.8, LEFT + 15.5 * stk.U - 0.8
    out.append(
        geo.loft(
            "f",
            [
                [
                    deck(x, s, n)
                    for s, n in ((FROW[0] + 1, -1), (FROW[0] + 4, 3.8), (FROW[1] - 4, 3.8), (FROW[1] - 1, -1))
                ]
                for x in (a, b)
            ],
            c,
        )
    )
    return out


__all__ = ["bpy", "jack"]
