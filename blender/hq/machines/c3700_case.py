"""Case of the hp workstation c3700: the one-piece cover over the top and the right side, the panel on the left that opens, the blue
runners along the lower edges. The two long grooves and the lower edge come from the handbook's figure 1. Places: c3700_layout.
"""

import math

import geo

from machines import c3700_layout as lay
from machines import dl380g9_kit as kit
from machines.c3700_kit import strip
from machines.c3700_layout import HALF, REAR, TOP, seam

LOW = 14.2  # lower edge of the cover and of the left panel
FRONT = 22.6  # front edge of the two sides
SHEET = 1.0


def front_edge(x):
    """The top runs forward to the curved rear edge of the bezel."""
    return seam(x) + 0.7


def cover(m):
    """Top with its rounded right shoulder and the right side, one bent sheet; both faces."""
    k, n, r = m["case"], 16, 3.0
    out = []
    z = TOP - 0.4
    xs = [-HALF + 1.2 + (2 * HALF - 1.2 - r) * i / n for i in range(n + 1)]
    grooves = [kit.rect(x - 1.8, x + 1.8, 67.0, 462.0, 1.7, 2) for x in (-45.0, 44.5)]
    outer = [(x, front_edge(x)) for x in xs] + [(xs[-1], REAR), (xs[0], REAR)]
    out.append(kit.sheet("top", outer, grooves, z, z - SHEET, k, axis="z", rim=True))
    out += [kit.block("groove", x - 2.2, x + 2.2, 66, 463, z - 1.6, z - 1.2, k) for x in (-45.0, 44.5)]
    arc = [(HALF - r + r * math.sin(t), z - r + r * math.cos(t)) for t in (math.pi / 2 * i / 5 for i in range(6))]
    rows = [[geo.Vector((x, front_edge(x) if j == 0 else REAR, q)) for x, q in arc] for j in (0, 1)]
    out.append(strip("shoulder", rows, k, (1, 0, 1)))
    out.append(kit.sheet("right", kit.rect(FRONT, REAR, LOW, z - r), [], HALF, HALF - SHEET, k, axis="x"))
    # the sheet's inner faces and the turned-in rear edge
    out.append(
        kit.sheet(
            "coverin",
            kit.rect(FRONT, REAR, LOW, z - 1.4),
            [],
            HALF - SHEET,
            HALF - SHEET + 0.1,
            m["galv"],
            axis="x",
            rim=False,
        )
    )
    out.append(kit.sheet("coverin", outer, [], z - 1.9, z - 1.8, m["galv"], axis="z", rim=False))
    out.append(kit.block("hem", -HALF + 1.2, HALF - 1.0, REAR - 14, REAR, z - 2.4, z - 1.0, k))
    out.append(kit.block("hem", HALF - 2.4, HALF - 0.9, REAR - 14, REAR, LOW, z - 1.2, k))
    return out


def side(m, arts):
    """Left panel: outer sheet, folded edges, steel inside, two thumbscrews at the rear edge."""
    k, x, z1 = m["case"], -HALF, TOP - 0.6
    out = [
        kit.block("side", x, x + SHEET, FRONT, REAR, LOW, z1, k, 0.5, 1),
        kit.sheet(
            "sidein",
            kit.rect(FRONT + 1, REAR - 1, LOW + 1, z1 - 1),
            [],
            x + SHEET + 0.05,
            x + SHEET,
            m["galv"],
            axis="x",
            rim=False,
        ),
        kit.block("sidefold", x + 0.6, x + 9.0, FRONT + 0.4, FRONT + 1.6, LOW + 3, z1 - 3, m["galv"]),
        kit.block("sidefold", x + 0.6, x + 2.6, REAR - 14, REAR - 0.4, LOW + 0.4, z1 - 0.4, k),
        kit.block("sidefold", x + 0.6, x + 9.0, FRONT + 2, REAR - 4, LOW + 1, LOW + 2.2, m["galv"]),
    ]
    for sx, sz in lay.THUMBS:
        y = lay.R
        out.append(kit.block("ear", x + 1.2, sx + 6, y + 0.4, y + 1.6, sz - 9, sz + 9, m["galv"], 0.3))
        out.append(
            kit.turned(
                "thumb",
                [
                    (5.8, y + 1.6),
                    (5.8, y + 2.2),
                    (6.4, y + 2.4),
                    (6.4, y + 8.6),
                    (5.8, y + 9.2),
                    (2.6, y + 9.2),
                    (2.6, y + 8.2),
                ],
                m["steel"],
                sx,
                sz,
                22,
            )
        )
        r, asp = arts["cross"]
        out.append(geo.decal("d_cross", 4.4 * asp, 4.4, (sx, y + 8.35, sz), (-1, 0, 0), (0, 0, 1), m["decal"], r))
    return out


def runners(m):
    """Blue strips on which the machine stands, and the floor between them."""
    b = m["blue"]
    out = []
    for s in (-1, 1):
        a = s * HALF
        out.append(
            kit.block("runner", min(a, a - s * 14), max(a, a - s * 14), 23.0, REAR - 1.0, 0.2, LOW - 0.7, b, 0.9, 2)
        )
        out.append(
            kit.block(
                "runnerclip",
                min(a - s * 1, a - s * 11),
                max(a - s * 1, a - s * 11),
                REAR - 2,
                REAR + 6.0,
                1.0,
                13.0,
                b,
                0.9,
                2,
            )
        )
    out.append(kit.block("floor", -HALF + 1.2, HALF - 1.2, 10.0, REAR - 1, 13.0, 14.2, m["galv"]))
    return out


def far(m):
    """The whole machine as plain blocks for the far version."""
    n = 6
    pts = [(-HALF + 2 * HALF * i / n, lay.bow(-HALF + 2 * HALF * i / n)) for i in range(n + 1)]
    front = geo.prism("f", [*pts, (HALF, 22.3), (-HALF, 22.3)], "z", 2.7, TOP, m["bezel"])
    out = [front, geo.box("f", (2 * HALF, REAR - 22.3, TOP - 14), (0, (REAR + 22.3) / 2, 14), m["case"], 0)]
    out.append(geo.box("f", (2 * HALF, REAR - 23, 13.8), (0, (REAR + 23) / 2, 0.2), m["blue"], 0))
    x0, x1, z0, z1 = lay.DRIVES
    out.append(kit.block("f", x0, x1, -8.2, -7.6, z0, z1, m["blue"]))
    for q in (lay.CD, lay.BLANK):
        out.append(kit.block("f", q[0], q[1], -8.9, -8.2, q[2], q[3], m["beige"]))
    out.append(kit.block("f", -107, 107, REAR, REAR + 0.4, 18, 441, m["galv"]))
    return out
