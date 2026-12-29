"""Top cover, side panels and the expansion base of the TDZ 2000. Tower frame of tdz2000_dim.py."""

import math

import geo

from machines import tdz2000_dim as dim
from machines import tdz2000_skirt as skirt
from machines.dl380g9_kit import rect, sheet
from machines.tdz2000_dim import BASE_H, CROWN, DEPTH, FRONT_TOP, HALF, REAR_TOP, SEAM, SIDE_TOP, grid, spread

R = 5.0


def cover_line(y, inset=0.0):
    """Section of the top cover at depth y: up the left side, over the arch, down the right side."""
    t = (y - SEAM) / (DEPTH - SEAM)
    corner = FRONT_TOP + (REAR_TOP - FRONT_TOP) * t - inset
    x = HALF - inset
    half = [(x, SIDE_TOP), (x, corner - R + 0.6)]
    half += [
        (x - R + R * math.cos(math.radians(a)), corner - R + (R + 1.25) * math.sin(math.radians(a)))
        for a in (18, 36, 54, 72, 90)
    ]
    half += [(q, corner + CROWN * (1 - (q / HALF) ** 2)) for q in (82, 66, 50, 34, 17)]
    return [(-a, b) for a, b in half] + [(0.0, corner + CROWN)] + half[::-1]


def cover(m):
    """The arched lid. At the rear it reaches over the sheet and ends in a lip to grip."""
    k = m["blue"]
    ys = [SEAM + 0.5, 150.0, 280.0, 400.0, DEPTH]
    rows = [[(x, y, z) for x, z in cover_line(y)] for y in ys]
    out = [grid("cover", rows, k, lambda p: (p.x * 0.6 if abs(p.x) > 96 else 0, 0, 60))]
    rim = [[(x, DEPTH, z) for x, z in cover_line(DEPTH)], [(x, DEPTH, z) for x, z in cover_line(DEPTH, 2.2)]]
    rim.append([(x, DEPTH - 40, z) for x, z in cover_line(DEPTH - 40, 2.2)])
    out.append(grid("cover_rim", rim, k, lambda p: (0, 1, 0) if p.y > DEPTH - 2 else (-p.x, 0, 500 - p.z), angle=25))
    foot = []
    for s in (-1, 1):
        a = [
            [(s * HALF, y, SIDE_TOP) for y in (SEAM + 0.5, DEPTH)],
            [(s * (HALF - 2.2), y, SIDE_TOP) for y in (SEAM + 0.5, DEPTH)],
        ]
        foot.append(grid("cover_foot", a, k, (0, 0, -1)))
        foot.append(
            sheet(
                "fill_seam",
                rect(SEAM - 4, DEPTH - 4, SIDE_TOP - 8, SIDE_TOP + 1.5),
                [],
                s * (HALF - 2.4),
                s * (HALF - 3),
                m["void"],
                "x",
                rim=False,
            )
        )
    return out + foot


def side(m, s):
    """Side panel of blue sheet with its part of the skirt; on the back edge a narrow fold."""
    x = s * HALF
    out = [sheet("side", rect(SEAM + 0.5, DEPTH - 2.0, 0.5, SIDE_TOP - 0.6), [], x, x - s * 1.5, m["blue"], "x")]
    fold = [[(x - s * q, DEPTH - 2.0, z) for z in (0.5, SIDE_TOP - 0.6)] for q in (0.0, 6.0)]
    out.append(grid("fold", fold, m["blue"], (0, 1, 0)))
    return out + skirt.side(m, s)


# --- expansion base -------------------------------------------------------------------------------------------

BLOCK, WIDE = 108.5, 212.0
FRONT = -18.0  # face of the middle block
CAP_Y, CAP_LONG = 14.0, 59.0  # joint of the shoulders' rounded front, and how far that front runs out from it
SHOULDER = 64.0


def shoulder(x0, x1, top, r, low=-BASE_H + 0.5, n=9):
    """Section of a shoulder: from the inner foot up, over the round and down the outside."""
    out = [(x0, low), (x0, top - 3.0), (x0 + 2.5, top)]
    out += [(x1 - r + r * math.cos(math.radians(a)), top - r + r * math.sin(math.radians(a))) for a in spread(90, 0, n)]
    return [*out, (x1, low)]


def wing(m, s):
    k = m["blue"]

    def ring(y, q, dx=0.0):
        a = 1 - math.cos(q)
        pts = shoulder(BLOCK + 0.8, WIDE - 30.0 * a - dx, -1.0 - 74.0 * a - dx, SHOULDER - 26.0 * a)
        return [(s * x, y, z) for x, z in pts]

    out = [
        grid(
            "wing",
            [ring(y, 0) for y in (CAP_Y + 0.8, 250.0, DEPTH - 4.0)],
            k,
            lambda p: (s * 2, 0, 1 if p.z > -60 else 0),
        )
    ]
    end = ring(DEPTH - 4.0, 0)
    back = [[(x * 0.985 + s * 2.4, DEPTH, max(z - 3, -BASE_H + 0.5)) for x, _y, z in end]]
    out.append(grid("wing_edge", [end, *back], k, lambda p: (p.x, 40, 0)))
    poly = [(p[0], p[2]) for p in back[0]]
    out.append(sheet("wing_back", poly, [], DEPTH, DEPTH - 2, k, rim=False))
    joint = [ring(CAP_Y + 0.8, 0, 0.0), ring(CAP_Y + 0.8, 0, 1.2), ring(CAP_Y, 0, 1.2), ring(CAP_Y, 0, 0.0)]
    out.append(grid("wing_joint", joint, m["void"], lambda p: (p.x, 0, 40)))
    steps = [math.radians(a) for a in (0, 12, 24, 36, 48, 60, 70, 79, 86, 90)]
    rows = [ring(CAP_Y - CAP_LONG * math.sin(q), q) for q in steps]
    out.append(grid("wing_cap", rows, k, lambda p: (s * (abs(p.x) - 130), -50, 40), angle=60))
    out.append(sheet("wing_face", [(p[0], p[2]) for p in rows[-1]], [], CAP_Y - CAP_LONG, 0.0, k, rim=False))
    return out


def middle(m, arts):
    """Block between the shoulders with its tapering panel and plain oval."""
    k, low = m["blue"], -BASE_H + 0.5

    def taper(d, top, bottom):
        """The panel's outline grown by d: straight sides that lean in, an arched top."""
        a, b = 72.0 + d, 39.5 + d * 0.65
        xs = spread(-a, a, 12)
        return [(-b, bottom), (b, bottom), *[(x, top + 5.5 * (1 - (x / a) ** 2)) for x in xs[::-1]]]

    body = []
    for s in (-1, 1):  # face at each side of the panel, up to the groove
        pts = [(s * BLOCK, low), (s * BLOCK, -4.0), (s * 80.0, -4.0), (s * 45.4, low)]
        body.append(sheet("block", pts if s < 0 else pts[::-1], [], FRONT, 14.0, k))
        lip = [(s * BLOCK, low), (s * BLOCK, low + 9.5), (s * 48.6, low + 9.5), (s * 46.6, low)]
        body.append(geo.prism("ledge", lip, "y", FRONT - 9.0, FRONT + 2, k, 1.6, 2))
    panel = geo.prism("taper", taper(0.0, -14.0, low + 1.0), "y", FRONT - 2.5, 14.0, k, 1.8, 2)
    body += [panel, sheet("groove", rect(-90, 90, low, -2.0), [], 6.0, 7.0, m["void"], rim=False)]
    p = arts["swatch"]["oval"]
    body.append(dim.oval("base_oval", 0, -37.0, 43.5, 20.5, FRONT - 2.6, 5.0, m, (*p, *p), 4.0, 1.8, 40))
    halo = [(math.cos(math.pi * i / 20), math.sin(math.pi * i / 20)) for i in range(40)]
    rows = [
        [(a * c, FRONT - 2.4 - d, -37.0 + b * q) for c, q in halo]
        for a, b, d in ((47, 24, 0), (45.4, 22.4, 1.2), (43.0, 20.0, 1.2))
    ]
    body.append(grid("base_rim", rows, k, (0, -1, 0), True))
    return body


def base(m, arts):
    """The whole base. No picture shows its back or inside: a plain blue back is an estimate."""
    k = m["blue"]
    out = [*wing(m, -1), *wing(m, 1), *middle(m, arts)]
    out.append(sheet("base_top", rect(-BLOCK - 3, BLOCK + 3, -14.0, DEPTH - 1), [], -1.3, -3.0, k, "z", rim=False))
    out.append(
        sheet("base_back", rect(-BLOCK - 1, BLOCK + 1, -BASE_H + 0.5, -1.2), [], DEPTH - 1, DEPTH - 3, k, rim=False)
    )
    return out
