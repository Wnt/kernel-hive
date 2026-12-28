"""How the tape of a 729 runs, after figure 35 of the CE manual 223-6988: from the file reel round a roller down the left column, over the
prolay idler, under the split guide, across the head, and the same way to the machine reel. The hall has the same rules in
spa/src/museum/hall/tapeRun.ts and moves the loops. Millimetres from the unit's middle and the floor, seen from the front, right half."""

import math

REEL = (146, 1485)
PACKS = (112, 88)  # radius of the tape on the file reel and on the machine reel
OUTER, IDLER, GUIDE = (157, 1313, 24), (108, 1286, 15), (75, 1315, 17)
HEAD = (30, 1301.5)
COLUMN = (123, 181)  # the two legs of the loop
SPAN = (1255, 178)  # top and bottom of a column
HOLES = tuple(SPAN[0] + (SPAN[1] - SPAN[0]) * i / 3 for i in (1, 2))  # of the switches that see where the loop is
REST = (0.36, 0.64)  # how far down the loops hang in the closed model, as shares of the column
WIDE, EDGE = 12.7, 2.4


def runs():
    """What the hall must know to draw the tape."""
    return {
        "reel": REEL, "packs": PACKS, "outer": OUTER, "idler": IDLER, "guide": GUIDE, "head": HEAD, "column": COLUMN, "span": SPAN, "wide": WIDE, "edge": EDGE,
    }  # fmt: skip


def half(pack, share):
    """Points from the head to a reel. A positive radius is passed with the circle on the left, a negative one with it on the right."""
    a, b = COLUMN
    r = (b - a) / 2
    low = SPAN[0] + (SPAN[1] - SPAN[0]) * share
    x, z, q = IDLER
    ring = [(*HEAD, 0), GUIDE, (x, z, -q), ((a + b) / 2, low + r, r), OUTER, (*REEL, -pack)]
    ways = []
    for (xa, za, ra), (xb, zb, rb) in zip(ring, ring[1:], strict=False):
        dx, dz = xb - xa, zb - za
        ways.append(math.atan2(dz, dx) + math.asin((ra - rb) / math.hypot(dx, dz)))
    out = [HEAD]
    for i, (x, z, r) in enumerate(ring[1:]):
        t = ways[i]
        turn = (ways[i + 1] - t) % math.tau if i + 1 < len(ways) else 0
        if r < 0 and turn:
            turn -= math.tau
        n = 1 + math.ceil(abs(turn) / 0.35)
        out += [(x + r * math.sin(t + turn * j / n), z - r * math.cos(t + turn * j / n)) for j in range(n + 1 if turn else 1)]
    return out


def path():
    """From the file reel to the machine reel."""
    left, right = (half(p, s) for p, s in zip(PACKS, REST, strict=True))
    return [(-x, z) for x, z in reversed(left)] + right
