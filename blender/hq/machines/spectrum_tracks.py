"""Tracks of the ZX Spectrum's main board: a small router that lays them between the real leads of spectrum_layout.py."""

import heapq
import random

import art
from machines import spectrum_layout as lay

TIN = (204, 206, 200)


CELL = 6.6  # mm / 10: track and gap


def solder_points(dot, rim, grow):
    for x, y, r in lay.pads():
        dot(x, y, r - 2 + grow, rim)
        dot(x - 0.8, y - 0.8, r - 2.6, TIN)


def route(im, k, ground, seed, nets, level, track, via):
    """Fill the free mask with tracks between leads and vias that keep clear of everything drawn so far. The real ones could
    not be followed one by one in the photos; density, pitch and main direction (`level` on top, upright below) are theirs."""
    rnd = random.Random(seed)
    nx, ny = int(lay.W / CELL), int(lay.H / CELL)
    small = im.resize((nx * 3, ny * 3), art.Image.NEAREST).load()
    taken = [
        [any(small[3 * i + u, 3 * j + v] != ground for u in range(3) for v in range(3)) for i in range(nx)]
        for j in range(ny)
    ]
    for q in range(nx):
        for j in (0, 1, ny - 2, ny - 1):
            taken[j][q] = True
    for x, y in [*lay.HOLES, lay.SCREW, lay.SIDE_HOLE]:
        for j in range(ny):
            for i in range(nx):
                taken[j][i] |= abs(i * CELL - x) < 40 and abs(j * CELL - y) < 40
    sx, sy = lay.SPEAKER
    for j in range(ny):
        for i in range(nx):
            taken[j][i] |= (i * CELL - sx) ** 2 + (j * CELL - sy) ** 2 < (142 if level else 90) ** 2
    ends = [(round(x / CELL), round(y / CELL), False) for x, y, _ in lay.pads()]
    free = [(i, j) for j in range(18, ny - 8) for i in range(4, nx - 4) if not taken[j][i]]
    ends += [(*rnd.choice(free), True) for _ in range(nets)]
    steps = [
        (dx, dy, (1.0 if (dy == 0) == level else 1.9) if dx * dy == 0 else 1.7)
        for dx in (-1, 0, 1)
        for dy in (-1, 0, 1)
        if dx or dy
    ]
    done = 0
    for _ in range(nets * 3):
        a = rnd.choice(ends)
        far, near = rnd.randrange(8, 75), rnd.randrange(0, 22)
        lim = (far, near) if level else (near, far)
        near_by = [
            e
            for e in ends
            if e != a
            and abs(e[0] - a[0]) <= lim[0]
            and abs(e[1] - a[1]) <= lim[1]
            and abs(e[0] - a[0]) + abs(e[1] - a[1]) > 5
        ]
        if not near_by or done >= nets:
            continue
        b = rnd.choice(near_by)
        way = find(taken, a[:2], b[:2], steps, nx, ny)
        if not way:
            continue
        done += 1
        for i, j in way[2:-2]:
            taken[j][i] = True
        pts = [
            q
            for n, q in enumerate(way)
            if n in (0, len(way) - 1)
            or (q[0] - way[n - 1][0], q[1] - way[n - 1][1]) != (way[n + 1][0] - q[0], way[n + 1][1] - q[1])
        ]
        track([(i * CELL, j * CELL) for i, j in pts])
        for i, j, made in (a, b):
            if made:
                via(i * CELL, j * CELL)
                for u in (-1, 0, 1):
                    for v in (-1, 0, 1):
                        taken[j + v][i + u] = True


def find(taken, a, b, steps, nx, ny, most=2600):
    heap, cost, back = [(0, a, (0, 0))], {a: 0}, {}
    while heap and len(cost) < most:
        _, q, was = heapq.heappop(heap)
        if q == b:
            out = [q]
            while q != a:
                q = back[q]
                out.append(q)
            return out[::-1]
        for dx, dy, c in steps:
            n = (q[0] + dx, q[1] + dy)
            if not (0 < n[0] < nx - 1 and 0 < n[1] < ny - 1):
                continue
            home = max(abs(n[0] - a[0]), abs(n[1] - a[1])) < 3 or max(abs(n[0] - b[0]), abs(n[1] - b[1])) < 3
            if taken[n[1]][n[0]] and not home:
                continue
            g = cost[q] + c + 0.6 * ((dx, dy) != was)
            if g < cost.get(n, 1e9):
                cost[n], back[n] = g, q
                heapq.heappush(heap, (g + max(abs(n[0] - b[0]), abs(n[1] - b[1])), n, (dx, dy)))
    return None
