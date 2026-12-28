"""The operator's chair, plan frame: round white seat on a black shell, oval back on one flat arm, four curved polished legs.

After IBM's press picture and nara-1 only: no maker's name or drawing was found, so its measures come from the two solved cameras.
"""

import math

import geo
from machines import desk_ibm3036_layout as lay
from machines.ibm7094_wire import W, smooth

SEAT_R, SEAT_Z = 240.0, 402.0
TURN = 182.0  # the back stands on the visitor's side: the sitter looks towards display A


def ring(r, z, n=40):
    return [geo.Vector((r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z)) for i in range(n)]


def strap(name, path, wide, thick, mat, n=0.0):
    """Flat bar along a path in the plane (r, z), standing in the direction +x."""
    path = [tuple(p) for p in smooth(path, 2)]
    loops = []
    for i, (r, z, w) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, nz = -(b[1] - a[1]) / d * thick / 2, (b[0] - a[0]) / d * thick / 2
        w = w * wide / 2
        e = 0.72
        loops.append(
            [
                geo.Vector(q)
                for q in (
                    (r + nx, -w * e, z + nz),
                    (r + nx, w * e, z + nz),
                    (r + nx * 0.4, w, z + nz * 0.4),
                    (r - nx * 0.4, w, z - nz * 0.4),
                    (r - nx, w * e, z - nz),
                    (r - nx, -w * e, z - nz),
                    (r - nx * 0.4, -w, z - nz * 0.4),
                    (r + nx * 0.4, -w, z + nz * 0.4),
                )
            ]
        )
    return geo.loft(name, loops, mat)


def chair(m, arts):
    k, w, c = m["black"], m["pad"], m["chrome"]
    out = []
    # seat: cushion with a full round edge on a thin shell
    out.append(
        geo.loft(
            "cushion",
            [
                ring(222, 388),
                ring(236, 392),
                ring(SEAT_R, 402),
                ring(238, 414),
                ring(226, 426),
                ring(196, 434),
                ring(120, 437),
                ring(40, 435),
            ],
            w,
            False,
            True,
        )
    )
    out.append(
        geo.loft(
            "seat_shell",
            [ring(70, 366), ring(150, 370), ring(210, 380), ring(230, 390), ring(222, 392)],
            k,
            True,
            False,
        )
    )

    # back: oval, a little hollow, shell outside and pad inside
    def oval(sx, sz, y, hollow, n=32):
        pts = []
        for i in range(n):
            a = math.tau * i / n
            x = sx * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a))
            z = sz * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))
            pts.append(geo.Vector((x, y - hollow * (x / 190) ** 2, 652 + z)))
        return pts

    hol = 46
    out.append(
        geo.loft(
            "back_shell",
            [oval(120, 66, 251, hol), oval(176, 105, 249, hol), oval(188, 115, 243, hol), oval(189, 116, 236, hol)],
            k,
            True,
            False,
        )
    )
    out.append(
        geo.loft(
            "back_pad",
            [
                oval(189, 116, 237, hol),
                oval(190, 117, 226, hol),
                oval(184, 111, 214, hol),
                oval(150, 84, 205, hol),
                oval(70, 38, 201, hol),
            ],
            w,
            False,
            True,
        )
    )
    arm = strap(
        "arm",
        [
            (20, 326, 0.9),
            (110, 330, 1),
            (200, 345, 1),
            (252, 384, 1),
            (268, 440, 1),
            (266, 520, 1),
            (260, 600, 1),
            (256, 668, 0.9),
        ],
        46,
        7,
        c,
    )
    out.append(geo.move(arm, rot=(0, 0, 90)))
    # column and spider
    q = W(arts["shut"], m["print"])
    q.at().tube(
        [(14, 150), (17, 156), (17, 236), (21, 240), (21, 262), (17, 266), (17, 330), (34, 340), (34, 362)],
        "chrome",
        "z",
        16,
    )
    q.tube([(22.4, 244), (22.4, 258)], "black", "z", 16)
    for i in range(4):
        a = strap("prong", [(17, 268, 0.6), (25, 306, 0.7), (52, 338, 0.8), (108, 358, 0.9), (180, 376, 1)], 32, 9, c)
        out.append(geo.move(a, rot=(0, 0, 90 * i + 45 - TURN)))
    for i in range(4):
        leg = strap(
            "leg",
            [
                (18, 238, 0.65),
                (24, 196, 0.7),
                (48, 154, 0.8),
                (98, 124, 0.9),
                (170, 104, 0.9),
                (250, 88, 0.85),
                (312, 77, 0.85),
                (328, 73, 0.7),
            ],
            36,
            12,
            c,
        )
        out.append(geo.move(leg, rot=(0, 0, 90 * i - TURN)))
        q.at(rz=90 * i - TURN)
        base = q.m.copy()
        q.put(base @ geo.Matrix.Translation((318, 0, 0)) @ geo.Matrix.Rotation(math.radians(35 + 70 * i), 4, "Z"))
        q.tube([(6, 48), (6, 76)], "steel", "z", 10)
        at = q.m.copy()
        for s in (-1, 1):
            q.put(at @ geo.Matrix.Translation((0, s * 11, 24)))
            q.tube([(19, -7), (23.8, -5), (23.8, 5), (19, 7)], "rubber", "y", 18)
            q.tube([(9, s * 7), (8, s * 8.5)] if s > 0 else [(8, -8.5), (9, -7)], "chrome", "y", 10)
        q.put(at)
        hood(q)
    out.append(q.out("column"))
    for o in out:
        geo.move(o, rot=(0, 0, TURN))
        geo.move(o, lay.CHAIR)
    return out


def hood(q):
    """Half round cover over the twin wheels."""
    n, r = 8, 27
    rows = []
    for y in (-20, 20):
        rows.append(
            q._add(
                [
                    (
                        r * math.cos(math.radians(205 - 230 * i / n)),
                        y,
                        24 + r * math.sin(math.radians(205 - 230 * i / n)),
                    )
                    for i in range(n + 1)
                ]
            )
        )
    a, b = rows
    for i in range(n):
        q.poly([a + i, a + i + 1, b + i + 1, b + i], "chrome")
    for s, f in ((a, -1), (b, 1)):
        p = [s + i for i in range(n + 1)]
        q.poly(p if f > 0 else p[::-1], "chrome")
