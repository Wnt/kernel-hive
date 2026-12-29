"""The TDZ 2000 from a distance: few faces under the baked picture of the near model."""

import math

import geo

from machines import tdz2000_case as case
from machines import tdz2000_dim as dim
from machines import tdz2000_skirt as skirt
from machines.tdz2000_dim import AT, DEPTH, HALF, grid, spread


def far(m):
    k = m["blue"]
    low = -dim.BASE_H + 0.5
    out = []
    line = [(-HALF, 1.0), *[(x, dim.arch(x)) for x in spread(-HALF, HALF, 6)], (HALF, 1.0)]
    back = [
        (-HALF, 1.0),
        *[(x, dim.REAR_TOP + 13 * (1 - (x / HALF) ** 2)) for x in spread(-HALF, HALF, 6)],
        (HALF, 1.0),
    ]
    out.append(
        geo.loft(
            "body",
            [geo.xz([(x * 0.96, z - 4) for x, z in line], 0.0), geo.xz(line, 5.0), geo.xz(back, DEPTH)],
            k,
            True,
            False,
        )
    )
    out.append(geo.face("back", geo.xz(back, dim.REAR), (0, 1, 0), k))
    cols = [-1.0, -0.95, -0.6, 0.0, 0.6, 0.95, 1.0]
    rows = [
        [(c * dim.waist(z), -(dim.swell(z) + 2 * (1 - c * c)) * (abs(c) < 0.99), z) for c in cols]
        for z in (62, 100, 150, 210, 260, 318)
    ]
    out.append(grid("panel", rows, k, (0, -1, 0)))
    rows = [
        [(c * 68, -(dim.swell(z) + 2 * (1 - c * c)) * (abs(c) < 0.99), z) for c in cols] for z in (318, 360, 400, 440)
    ]
    out.append(grid("panel", rows, k, (0, -1, 0)))
    ring = [(math.cos(math.pi * i / 9), math.sin(math.pi * i / 9)) for i in range(18)]
    x, z, a, b = dim.OVAL
    out.append(
        geo.loft("oval", [geo.xz([(x + a * c, z + b * s) for c, s in ring], y) for y in (0.0, -5.0)], k, False, True)
    )
    pick = [skirt.SECTION[i] for i in (0, 2, 4, 8)]
    front = [skirt.path(q, True)[::2] for q in pick]
    out.append(grid("skirt", front, k, lambda p: (p.x if abs(p.x) > 90 else 0, -30.0 if p.y < 0 else 0, 8)))
    for s in (-1, 1):
        rows = [[(s * x, y, z) for x, y, z in skirt.path(q, False)[::3]] for q in pick]
        rows.append([(s * 104.0, y, 0.0) for _x, y, _z in rows[-1]])
        out.append(grid("skirt", rows, k, (s, 0, 0.15)))

        def ring_at(y, q, s=s):
            u = 1 - math.cos(q)
            pts = case.shoulder(case.BLOCK, case.WIDE - 30 * u, -1.0 - 74.0 * u, case.SHOULDER - 26 * u, low, 4)
            return [(s * p, y, z) for p, z in pts]

        steps = [math.radians(q) for q in (0, 25, 50, 72, 90)]
        rows = [ring_at(DEPTH, 0), *[ring_at(case.CAP_Y - case.CAP_LONG * math.sin(q), q) for q in steps]]
        out.append(grid("wing", rows, k, lambda p, s=s: (s * (abs(p.x) - 130), -10, 40), angle=50))
        out.append(geo.face("wing_face", rows[-1], (0, -1, 0), k))
        out.append(geo.face("wing_back", rows[0], (0, 1, 0), k))
    box = [(-case.BLOCK, low), (case.BLOCK, low), (case.BLOCK, -1.0), (-case.BLOCK, -1.0)]
    out.append(geo.prism("block", box, "y", case.FRONT, DEPTH, k))
    for ob in out:
        geo.move(ob, AT)
    return out
