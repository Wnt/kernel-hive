"""Cables between the boards of card cage 2 and its connector panel: black vinyl sleeves and grey ribbons.

The heap on the panel is a mesh: each sleeve starts at a socket of the panel and lies there in folds. From the end of the folds to
the plug on the board the player draws a loose cable, so that the sleeve follows when the panel folds down. The plugs are one part;
they come off the boards and are laid on the panel. Sources: sources.md, "Inside"; routes and widths are an ESTIMATE."""

import math
import random

import openable as op

from machines.onyx import model as onyx
from machines.onyx import layout as lay
from machines.onyx import rear
from machines.onyx.boards import kit

W = 72.0  # width of a sleeve
FACE = rear.Y - 1.5  # depth of the panel's inner face
HINGE = 747.0
PLUG = 1080.0  # depth where a cable leaves its plug
# slot, height of the plug, then on the panel (x, distance from the hinge): folds from the loose end to the socket
SLEEVES = (
    (9, 1060, ((88, 112), (88, 196), (-28, 196), (-28, 67), (128, 67))),
    (11, 1040, ((8, 104), (8, 160), (94, 160), (94, 67), (-15, 67))),
    (13, 962, ((-58, 118), (-58, 204), (22, 204), (22, 67), (-66, 67))),
    (21, 970, ((-160, 160), (-160, 262), (-166, 98))),
    (11, 975, ((44, 126), (44, 190), (-33, 190))),
)
RIBBONS = ((541, 0.0), (509, 1.0), (596, -1.0))  # the three sockets at the panel's free edge


def rows(path, seed, n=9, m=6):
    """For each stretch rows of points across a flat sleeve that is folded over at each corner of its path, crumpled a little."""
    rng, out, side = random.Random(seed), [], 1.0
    d = [((b[0] - a[0]), (b[1] - a[1])) for a, b in zip(path, path[1:])]
    d = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in d]
    cut = [(-d[0][1], d[0][0])]  # the line across the sleeve at each corner, reaching from its middle to one edge
    for (ax, ay), (bx, by) in zip(d, d[1:]):
        nx, ny = -ay * side, ax * side
        lx, ly = ax + bx, ay + by
        q = math.hypot(lx, ly)
        if q < 0.1:  # folded straight back on itself
            cut.append((nx, ny))
        else:
            f = 1 / ((lx * nx + ly * ny) / q)
            cut.append((lx / q * f, ly / q * f))
            side = -side
    cut.append((-d[-1][1] * side, d[-1][0] * side))
    ph = [rng.uniform(0, 6.28) for _ in range(6)]
    total, run = len(path) - 1, 0.0
    for i, (a, b) in enumerate(zip(path, path[1:])):
        length, part = math.dist(a, b), []
        for j in range(n + 1):
            u = j / n
            c = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
            e = [cut[i][q] + (cut[i + 1][q] - cut[i][q]) * u for q in (0, 1)]
            row, lift = [], 25.0 - 11.0 * (i + u) / total
            calm = max(0.0, math.sin(math.pi * u)) ** 0.5
            for s in range(m + 1):
                t = 2 * s / m - 1
                v = run + length * u
                g = 1.9 * math.sin(0.085 * v + 2.1 * t + ph[0]) + 1.5 * math.sin(0.19 * v - 3.3 * t + ph[1])
                g += math.sin(5 * t + ph[2])
                wob = 2.5 * math.sin(0.06 * v + ph[3]) * calm
                row.append(
                    (
                        c[0] + e[0] * t * W / 2 + wob * d[i][1],
                        c[1] + e[1] * t * W / 2 + wob * d[i][0],
                        lift + g * (0.35 + 0.65 * calm),
                    )
                )
            part.append(row)
        out.append(part)  # each stretch has points of its own, so that a sleeve crossing itself unwraps apart
        run += length
    return out


def point(x, h, off):
    return x, FACE - off, HINGE + h


def heap(m, arts):
    """The sleeves on the panel with their plugs, tags and leads."""
    k = kit(arts)
    u0, v0, u1, v1 = k.rects["sleeve"][0]
    for q, (_, _, path) in enumerate(SLEEVES):
        mm = 6
        k.at()
        for r, thick, flip in ((r, *t) for r in rows(path, q + 3, m=mm) for t in ((0.0, False), (0.7, True))):
            n = [k._add([point(p[0], p[1], p[2] - thick) for p in row]) for row in r]
            for a, b in zip(n, n[1:]):
                for s in range(mm):
                    lo, hi = v0 + (v1 - v0) * s / mm, v0 + (v1 - v0) * (s + 1) / mm
                    f, uv = [a + s, b + s, b + s + 1, a + s + 1], [(u0, lo), (u1, lo), (u1, hi), (u0, hi)]
                    p, q, w = (k.v[f[i]] for i in (0, 1, 3))
                    if ((q - p).cross(w - p).y > 0) != flip:  # after each fold the other side of the sleeve is up
                        f, uv = f[::-1], uv[::-1]
                    k.poly(f, uv)
        (x0, h0), (x1, h1) = path[-2:]
        along = abs(x1 - x0) > abs(h1 - h0)  # plug on the socket, as wide as the cable
        sx, sh = math.copysign(1, x1 - x0), math.copysign(1, h1 - h0)
        box = (x1 - 4, x1 + 16 * sx, h1 - 32, h1 + 32) if along else (x1 - 32, x1 + 32, h1 - 4, h1 + 16 * sh)
        k.block(*sorted(box[:2]), FACE - 20, FACE - 9, HINGE + min(box[2:]), HINGE + max(box[2:]), "chip")
    for x, h, turn in ((52, 178, 12), (-52, 84, -20), (-160, 214, 6)):  # white tags
        k.at(x, FACE - 31.4, HINGE + h, ry=turn).box(34, 0.8, 22, "label", floor=True)
    for i, c in enumerate(("wwhite", "worange", "wwhite", "worange", "wyellow")):  # plaited leads on top of the heap
        pts = []
        for j in range(25):
            u, a = j / 24, j * 1.7 + i * 1.257
            lift = 32.5 - 15 * max(0.0, abs(2 * u - 1) - 0.72) / 0.28
            h = 150 - 62 * math.sin(math.pi * u) + 10 * u + 2.2 * math.sin(a)
            pts.append(point(96 - 92 * u + 2.6 * math.sin(a), h, lift + 1.8 * math.cos(a)))
        k.at().lead(pts, 1.5, c, 4, 1)
    for px, bend in ((336, 14), (407, -10)):  # braided leads with white ends, to the boards behind the 9-way sockets
        x = rear.X(px)
        pts = [
            point(x - 34 + 34 * u + bend * math.sin(math.pi * u), 150 + 66 * u, 29 - 15 * u * u)
            for u in (i / 8 for i in range(9))
        ]
        k.at().lead(pts[:6], 4.2, "chip", 8, 1)
        k.at().lead(pts[5:], 4.6, "wwhite", 8, 1)
    return [k.make("bits_heap", m["inside"])]


def plugs(m, arts):
    """The ends that sit on the boards."""
    k = kit(arts)
    for slot, z, _ in SLEEVES:
        x = lay.slot_x(slot) - 5
        k.block(x - 5, x + 5, 1066.6, PLUG - 2, z - 27, z + 27, "chip")
        k.block(x - 3.4, x + 3.4, PLUG - 2, PLUG, z - 24, z + 24, "sleeve")
    x = lay.slot_x(13) - 4.8
    k.block(x - 5, x + 5, 1066.4, PLUG - 3, 1024, 1076, "chip")
    k.block(x - 5.4, x + 5.4, PLUG - 4, PLUG - 1, 1028, 1072, "plate")
    return [k.make("bits_plugs", m["inside"])]


def loose():
    """What the player draws: sleeves of side-by-side ribs with two white stitched edges, and the ribbons."""
    out, y0 = [], onyx.AT[1]

    def end(node, p, d, s):
        return op.end(node, (p[0], p[1] + y0, p[2]), d, s)

    for (slot, z, path), bow in zip(SLEEVES, (0.55, 0.2, -0.5, 0.7, 0.75)):
        a, b = (lay.slot_x(slot) - 5, PLUG, z), point(*path[0], 25.0)
        sa, sb, da, db = (
            (0.1 if slot == 21 else 0.45, 0, 0.9),
            (1, 0, 0),
            (bow, 0.24, -1),
            (0.3 if slot == 21 else -bow * 0.6, 0, -1),
        )  # slot 21 keeps clear of the post
        reach = [105, 125]
        out.append(
            {
                "wires": ["#19191b", "#151517"] * 12,
                "r": 0.6,
                "flat": True,
                "reach": reach,
                "a": end("cable_sleeves", a, da, [v * W / 24 for v in sa]),
                "b": end("panel_cage2_io", b, db, [v * W / 24 for v in sb]),
            }
        )
        for s in (-0.49, 0.49):
            e = [tuple(p[i] + s * W * d[i] for i in range(3)) for p, d in ((a, sa), (b, sb))]
            out.append(
                {
                    "wires": ["#b9b9b4"],
                    "r": 0.9,
                    "reach": reach,
                    "a": end("cable_sleeves", e[0], da, (0, 0, 1)),
                    "b": end("panel_cage2_io", e[1], db, (0, 0, 1)),
                }
            )
    grey, red = "#b4b6b4", "#a04a48"
    for px, s in RIBBONS:
        a, b = (lay.slot_x(13) - 4.8 + 2 * s, PLUG - 1, 1050), (rear.X(px), FACE - 15, rear.Z(334))
        loop = px == 509  # this one makes a wide bend first
        db = (1.0, -0.06, -0.55) if loop else (0.35 + 0.1 * s, -0.12, -1)
        out.append(
            {
                "wires": [red] + [grey] * 24,
                "r": 0.5,
                "flat": True,
                "reach": [150, 230 if loop else 190],
                "a": end("cable_sleeves", a, (-0.2 + 0.1 * s, 0.2, -1), (1.1, 0, 1.6)),
                "b": end("panel_cage2_io", b, db, (1.3, 0, 1.3)),
            }
        )
    return out
