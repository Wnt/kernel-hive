"""Copper of the solder side of the Dragon 32's main board: a small router joins pads that are known with tracks that never cross.
ESTIMATE: which pad goes to which; the character (buses in parallel, tracks between pins) is from a photo of an older issue."""

import heapq
import math

STEP = 6.35  # px of dragon32_layout.py, a quarter of the pin pitch
W, H = 2400, 1700
NX, NY = int(W / STEP), int(H / STEP)
AROUND = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]


def inside(x, y, poly):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, [*poly[1:], poly[0]], strict=True):
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            hit = not hit
    return hit


class Router:
    def __init__(self, pads, pours, holes, outline):
        self.limit = 9000  # nodes looked at before a pair is given up
        self.owner = {}  # node -> pad whose surroundings it belongs to; -1 is closed to all
        self.pads = pads
        for i in range(NX):
            for j in range(NY):
                x, y = i * STEP, j * STEP
                if x < 18 or y < 18 or y > H - 18 or not inside(x, y, outline) or any(inside(x, y, p) for p in pours):
                    self.owner[i, j] = -1
        for p in pours:  # and a margin round every ground area
            for (ax, ay), (bx, by) in zip(p, [*p[1:], p[0]], strict=True):
                n = int(math.hypot(bx - ax, by - ay) / 5) + 1
                for q in range(n + 1):
                    self.close(ax + (bx - ax) * q / n, ay + (by - ay) * q / n, 10, -1)
        for x, y in holes:
            self.close(x, y, 38, -1)
        for n, (x, y, r) in enumerate(pads):
            self.close(x, y, r + 3.2, n)

    def close(self, x, y, r, who):
        for i in range(int((x - r) / STEP), int((x + r) / STEP) + 2):
            for j in range(int((y - r) / STEP), int((y + r) / STEP) + 2):
                if math.hypot(i * STEP - x, j * STEP - y) <= r:
                    self.owner[i, j] = who if self.owner.get((i, j), who) == who else -1

    def route(self, a, b):
        """Shortest way with few corners from pad a to pad b, or None."""
        (ax, ay, _), (bx, by, _) = self.pads[a], self.pads[b]
        s, t = (round(ax / STEP), round(ay / STEP)), (round(bx / STEP), round(by / STEP))
        ok = lambda n: self.owner.get(n, a) in (a, b) and 0 < n[0] < NX and 0 < n[1] < NY  # noqa: E731

        def far(n):
            dx, dy = abs(n[0] - t[0]), abs(n[1] - t[1])
            return max(dx, dy) + 0.414 * min(dx, dy)

        limit, heap, best, came = self.limit, [(far(s), 0.0, s, -1)], {(s, -1): 0.0}, {}
        while heap and limit:
            _, cost, n, d = heapq.heappop(heap)
            if n == t:
                key, out = (n, d), [n]
                while key in came:
                    key = came[key]
                    out.append(key[0])
                return out[::-1]
            if cost > best.get((n, d), 1e9):
                continue
            limit -= 1
            for e, (dx, dy) in enumerate(AROUND):
                turn = 0 if d < 0 else min((e - d) % 8, (d - e) % 8)
                m = (n[0] + dx, n[1] + dy)
                if turn > 1 or not ok(m):
                    continue
                c = cost + (1.414 if e % 2 else 1.0) + 1.2 * turn
                if c < best.get((m, e), 1e9) - 1e-9:
                    best[m, e] = c
                    came[m, e] = (n, d)
                    heapq.heappush(heap, (c + far(m), c, m, e))
        return None

    def lay(self, a, b):
        way = self.route(a, b)
        if not way:
            return None
        for i, j in way:  # one node between neighbours
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (i + dx, j + dy)
                    if self.owner.get(n) not in (a, b):
                        self.owner[n] = -1
        for n in way[1:-1]:
            self.owner[n] = -1
        (ax, ay, _), (bx, by, _) = self.pads[a], self.pads[b]
        pts = [(ax, ay), *((i * STEP, j * STEP) for i, j in way[1:-1]), (bx, by)]
        out = pts[:1]
        for p, q, r in zip(pts, pts[1:], pts[2:], strict=False):  # corners only
            if abs((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])) > 0.01:
                out.append(q)
        return [*out, pts[-1]]


def tracks(pads, chips, headers, pours, holes, outline):
    """pads: (x, y, radius); chips, headers: {name: [index of pad, pin 1 first]}. Returns polylines."""
    r, out, used = Router(pads, pours, holes, outline), [], set()

    def join(a, b):
        if a in used or b in used or a == b:
            return
        way = r.lay(a, b)
        if way:
            out.append(way)
            used.update((a, b))

    def bus(one, two):
        for a, b in zip(one, two, strict=False):
            join(a, b)

    def right(n):
        return c[n][len(c[n]) // 2 :][::-1] if n not in turned else c[n][: len(c[n]) // 2][::-1]

    def left(n):
        return c[n][: len(c[n]) // 2] if n not in turned else c[n][len(c[n]) // 2 :]

    c = {**chips, **headers}  # each row of pins read from the rear to the front
    turned = {n for n, g in c.items() if pads[g[0]][0] > pads[g[-1]][0]}
    bus(left("IC35")[::-1][:6], right("IC26")[::-1][:6])  # the long bundle along the front edge
    bus(c["PL1"][::-1], left("IC26")[::-1])
    bus(right("IC18")[::-1], left("IC19")[::-1])
    bus(right("IC12"), left("IC13"))
    bus(right("IC13"), left("IC16"))
    bus(right("IC16"), left("IC36"))
    bus(right("IC26"), left("IC14"))
    for row in (
        ("IC14", "IC27", "IC29", "IC31", "IC33", "IC34", "IC35"),
        ("IC28", "IC30", "IC32"),
        ("IC20", "IC21", "IC22", "IC23", "IC26"),
    ):
        for n, (one, two) in enumerate(zip(row, row[1:], strict=False)):
            bus(right(one)[n % 2 :], left(two)[1 - n % 2 :])
    for i in range(1, 9):  # address lines of the memory
        if f"IC{i + 35}" in c:
            bus(right(f"IC{i}")[4:], left(f"IC{i + 36}")[:4]) if f"IC{i + 36}" in c else None
    bus(c["IC15"][20:36], left("IC36")[3:] + left("IC37")[4:] + left("IC38")[4:])
    bus(c["IC15"][:16], right("IC22")[:3] + left("IC26")[:4] + right("IC23")[:3] + left("IC29")[:4])
    names = sorted(c)
    for n, one in enumerate(names):  # neighbours
        for two in names[n + 1 :]:
            if near(pads, c[one], c[two], 300):
                bus(c[one][::2], c[two][1::2])
    r.limit = 1500
    group = {i: n for n, g in c.items() for i in g}
    for a, (x, y, _) in enumerate(pads):  # what is left goes to a free pad close by
        if a in used:
            continue
        close = [b for b in range(len(pads)) if b not in used and 40 < math.hypot(pads[b][0] - x, pads[b][1] - y) < 260]
        close.sort(
            key=lambda b: math.hypot(pads[b][0] - x, pads[b][1] - y) + 200 * (group.get(a, a) == group.get(b, -1))
        )
        for b in close[:6]:
            join(a, b)
            if a in used:
                break
    return out


def near(pads, one, two, d):
    mid = [[sum(pads[i][k] for i in g) / len(g) for k in (0, 1)] for g in (one, two)]
    return math.hypot(mid[0][0] - mid[1][0], mid[0][1] - mid[1][1]) < d
