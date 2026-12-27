"""The rear of the frames as the open Deep Blue shows it: backs of the drawers, the shelves behind them, 48 volt and data cables in bundles down both
sides, and the empty place of the node that comes out. In the frame of the rear x runs from the middle to the right, y from the rear plane inwards, z from
the floor. The closed machine keeps the plain version of deepblue_units.py. Sources: deepblue.sources.md, "Rear"."""

import math

from geo import Matrix, Vector

from machines import deepblue_inrart as pic
from machines import deepblue_layout as lay
from machines import deepblue_units as unit
from machines.deepblue_inkit import SLOT, lean

D = lay.BACK
TOP = lay.SWITCH_Z + 41  # middle of the switch jacks
DATA, LEAD = 5.2, 4.2  # radius of a data cable and of a 48 volt lead
OUT = 16.0  # depth of the cords of the node that comes apart: outside all others


class Nothing:
    """Takes the place of a sheet for the rear faces that are drawn here."""

    def front(self, *_):
        pass


def stock(on, frame, apart=None):
    unit.stock(lambda key, rear: Nothing() if rear else on(key), frame, apart)


# --- cables -----------------------------------------------------------------------------------------------------------------------
def curve(pts, tol=1.3, per=10, soft=14):
    """Smooth way through the points with as few corners as the bend needs."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    way = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        k = (c - b).length * 0.5  # tangents no longer than the piece, so that uneven steps do not swing out
        u, v = (c - a).normalized() * k * 1.7, (d - b).normalized() * k * 1.7
        for s in range(per):
            t = s / per
            way.append(
                b * (2 * t**3 - 3 * t * t + 1)
                + u * (t**3 - 2 * t * t + t)
                + c * (3 * t * t - 2 * t**3)
                + v * (t**3 - t * t)
            )
    way.append(p[-2])

    # even steps, then rounded off: a cable has no corners
    long = sum((q - p).length for p, q in zip(way, way[1:]))
    n = max(8, round(long / 7))
    step, out, d, k = long / n, [way[0]], 0.0, 0
    for i in range(1, n):
        while d + (way[k + 1] - way[k]).length < i * step:
            d, k = d + (way[k + 1] - way[k]).length, k + 1
        out.append(way[k].lerp(way[k + 1], (i * step - d) / (way[k + 1] - way[k]).length))
    out.append(way[-1])
    for _ in range(soft):
        out = [out[0], *[(a + b * 2 + c) / 4 for a, b, c in zip(out, out[1:], out[2:])], out[-1]]
    return lean(out, tol)


def hose(s, way, r, col, n=6):
    """Round cable along a way; its ring is carried from bend to bend without a twist."""
    way = [Vector(p) for p in way]
    side, rings = None, []
    for i, p in enumerate(way):
        a = (p - way[i - 1]).normalized() if i else None
        b = (way[i + 1] - p).normalized() if i + 1 < len(way) else None
        d = (a or b) if not (a and b) else (a + b).normalized()
        if side is None:
            side = d.orthogonal()
        side = (side - d * side.dot(d)).normalized()
        up = d.cross(side)
        rings.append(
            s._add([p + (side * math.cos(math.tau * k / n) + up * math.sin(math.tau * k / n)) * r for k in range(n)])
        )
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            s.poly([a + i, a + j, b + j, b + i], col)


def part(way, a, b):
    """The piece of a way between two lengths; negative ones count from its end."""
    long = sum((q - p).length for p, q in zip(way, way[1:]))
    a, b = (a + long if a < 0 else a), (b + long if b < 0 else b)
    out, d = [], 0.0
    for p, q in zip(way, way[1:]):
        n = (q - p).length
        if d + n > a and d < b:
            s, e = max(0.0, (a - d) / n), min(1.0, (b - d) / n)
            if not out:
                out.append(p.lerp(q, s))
            out.append(p.lerp(q, e))
        d += n
    return out


def cable(s, pts, r, sleeves=(), n=6, tol=2.3):
    """Black cable; sleeves = (from, to, colour) in mm along it."""
    way = curve(pts, tol)
    hose(s, way, r, "cable", n)
    for a, b, col in sleeves:
        hose(s, part(way, a, b), r + 1.0, col, n)
    return way


def stub(s, x, y, z, r, a, b, col, axis="y", n=8):
    """Short round piece along an axis from a to b, closed at a only: the far end sits in something."""
    old = s.m
    s.m = old @ Matrix.Translation({"y": (x, 0, z), "x": (0, y, z), "z": (x, y, 0)}[axis])
    put = {"y": lambda c, q, d: (q, d, c), "x": lambda c, q, d: (d, c, q), "z": lambda c, q, d: (c, q, d)}[axis]
    k = [
        s._add([put(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), d) for i in range(n)])
        for d in (a, b)
    ]
    up = a < b
    for i in range(n):
        j = (i + 1) % n
        q = [k[0] + i, k[0] + j, k[1] + j, k[1] + i]
        s.poly(q if up else q[::-1], col)
    cap = [k[0] + i for i in range(n)]
    s.poly(cap[::-1] if up else cap, col)
    s.m = old


def ring(s, p, d, r, wide, col, n=10, knob=False, loose=True):
    """Cable tie or band round a bundle at p that runs along d."""
    p, d = Vector(p), Vector(d).normalized()
    side = d.orthogonal().normalized()
    up = d.cross(side)
    ends = [
        [p + d * q + (side * math.cos(math.tau * k / n) + up * math.sin(math.tau * k / n)) * r for k in range(n)]
        for q in (-wide / 2, wide / 2)
    ]
    k = [s._add(e) for e in ends]
    for i in range(n):
        j = (i + 1) % n
        s.poly([k[0] + i, k[0] + j, k[1] + j, k[1] + i], col)
    if loose:  # its rim shows round the cables
        s.poly([k[0] + i for i in reversed(range(n))], col)
        s.poly([k[1] + i for i in range(n)], col)
    if knob:
        old = s.m
        s.m = old @ Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        s.box(5, 5.6, 4.6, col, 0, -r - 1.6, -2.3)
        s.quad([(-1.2, -r - 13, 0), (1.2, -r - 13, 0), (1.2, -r - 3, 0.8), (-1.2, -r - 3, 0.8)], s.spot(col))
        s.m = old


def tied(s, p, d, r, loose=False):
    ring(s, p, d, r, 3.0, "tie", 10 if loose else 6, True, loose)


def tag(s, x, y, z, turn=0.0):
    """Paper tag that hangs from its cable."""
    old = s.m
    s.m = old @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(0.12, 4, "X")
    s.quad([(-16, 0, -46), (16, 0, -46), (16, 0, 0), (-16, 0, 0)], "tag")
    n = s._add([(16, 0.3, -46), (-16, 0.3, -46), (-16, 0.3, 0), (16, 0.3, 0)])
    s.poly([n, n + 1, n + 2, n + 3], "paper")
    s.m = old


def thumbs(s, *at, y0, y1, r=4.0):
    for x, z in at:
        stub(s, x, 0, z, r, y0, y1, "hood2", "y", 6)
        s.front(x - r * 0.8, x + r * 0.8, z - 0.5, z + 0.5, y0 - 0.1, s.spot("grey"))


def lump(s, x0, x1, y0, y1, z0, z1, col):
    """Box without its far side, which stands against something."""
    n = s._add([(x, y, z) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
    s.poly([n, n + 1, n + 2, n + 3], col)
    for i in range(4):
        j = (i + 1) % 4
        s.poly([n + j, n + i, n + 4 + i, n + 4 + j], col)


def data_hood(s, x, y, z):
    """Latching plug of a data cable: square blue-grey hood with a pale latch, the cable leaves it below."""
    a = 7.0
    for q, w in ((0, "hood"), (1, "hood")):
        lump(s, x - a + q * 0.8, x + a - q * 0.8, y - 46 + q * 34, y - 12 + q * 12, z - 25 + q * 2, z + 25 - q * 2, w)
    lump(s, x - 4.4, x + 4.4, y - 41, y - 16, z + 25, z + 27.4, "latch")
    s.front(x - 5, x + 5, z - 2, z + 20, y - 46.2, s.spot("hood2"))
    stub(s, x, 0, z - 15, DATA + 1.5, y - 53, y - 46, "hood2", "y", 8)
    return (x, y - 50, z - 15)


def lead_hood(s, x, y, z, upright, two=False):
    """Moulded hood of a 48 volt lead: ribbed sides, two thumbscrews."""
    w, h = (8.4, 23) if upright else (23, 8.4)
    lump(s, x - w, x + w, y - 33, y - 2, z - h, z + h, "hood2")
    if upright:
        for q in (-1, 1):
            c = [
                (x + q * (w + 0.1), y - 33, z - h),
                (x + q * (w + 0.1), y - 2, z - h),
                (x + q * (w + 0.1), y - 2, z + h),
                (x + q * (w + 0.1), y - 33, z + h),
            ]
            s.quad(c if q > 0 else [c[1], c[0], c[3], c[2]], "ribs")
        thumbs(s, (x, z - 17), (x, z + 17), y0=y - 40, y1=y - 33)
    else:
        s.quad(
            [
                (x - w, y - 33, z + h + 0.1),
                (x + w, y - 33, z + h + 0.1),
                (x + w, y - 2, z + h + 0.1),
                (x - w, y - 2, z + h + 0.1),
            ],
            "ribs",
        )
        thumbs(s, (x - 17, z), (x + 17, z), y0=y - 40, y1=y - 33)
    for q in (-6, 6) if two else (0,):
        stub(s, x, 0, z + q, LEAD + 1.6, y - 39, y - 33, "hood2", "y", 8)


def switch_box(s, x, z):
    """In-line breaker of a 48 volt lead under the shelf: box, round cap with a ribbed slide, blank label, a collar at each end. z = its top."""
    lump(s, x - 54, x + 54, 168, 224, z - 40, z, "hood2")
    cap = [(-37, 168), (-33, 156), (-22, 148), (0, 144.5), (22, 148), (33, 156), (37, 168)]
    u0, v0, u1, v1 = s.rects["breaker"][0]
    for (a, b), (c, d) in zip(cap, cap[1:]):
        n = s._add([(x + a, b, z - 36), (x + c, d, z - 36), (x + c, d, z - 4), (x + a, b, z - 4)])
        f, g = u0 + (u1 - u0) * (a + 55) / 110, u0 + (u1 - u0) * (c + 55) / 110
        e, h = v0 + (v1 - v0) * 0.09, v0 + (v1 - v0) * 0.91
        s.poly([n, n + 1, n + 2, n + 3], [(f, e), (g, e), (g, h), (f, h)])
    for q, way in ((z - 4, 1), (z - 36, -1)):
        n = s._add([(x + a, b, q) for a, b in cap][::way])
        s.poly(list(range(n, n + len(cap))), "hood2")
    for q in (-1, 1):
        stub(s, 0, 196, z - 20, 7.4, x + q * 62, x + q * 54, "hood2", "x")
        for w in (z - 35, z - 5):
            stub(s, x + q * 48, 0, w, 2.2, 167.2, 168, "grey", "y", 5)


def place(i, kind, x):
    """Side of the frame that the leads of a node go down on: 48 volts at its own side, data by row (volume 3, table 1-6)."""
    own = 1 if x < 0 or kind == "wide" and i % 2 else -1
    return own, 1 if i % 2 == 0 else -1


def cables(sheet, frame, apart=None):
    s = sheet("cables").face(frame, True)
    jack = {n: j for j, n in pic.JACKS.items()}
    lots = {}
    for slot, kind, x, z in lay.nodes(frame):
        i = lay.ROWS.index(z)
        s = sheet("cord" if slot == apart else "cables").face(frame, True)
        own, side = place(i, kind, x)
        out = slot == apart
        c = -x + (8 if x > 0 else -8) if kind == "thin" else 0.0
        sw, pw, bnc = (c + 8, c - 107, c + 112) if kind == "thin" else (-26, 178, 218)
        # --- data: node, loop, along the shelf, down the side, jack
        k = lots.setdefault(("data", side), 0)
        lots["data", side] += 0 if out else 1
        h = data_hood(s, sw, D, z + 66)
        run = side * (270 if out else 284 + 10.4 * (k % 2))
        deep = OUT + 18 if out else 74 + 10.4 * (k // 2)
        j = pic.jack_x(jack[slot if slot in jack else 1])
        e = data_hood(s, j, 120, TOP)
        far = abs(j - run)
        low = TOP - 62 - 0.27 * far - 7 * (slot % 4)
        flat = OUT if out else 25 + 5.2 * (slot % 4)
        mid = (j + run) / 2
        bow = 22 if side * sw < 200 else 6
        beside = (
            apart is not None and slot == apart + 1
        )  # hangs over the edge of the shelf, clear of the cords that come off
        lie = z - 13 if beside else z + 9
        way = cable(
            s,
            [h, (h[0] + side * 2, h[1] - 20, h[2] - 8), (h[0] + side * bow, 150, z + 22), (h[0] + side * (bow + 34), 137 if beside else 145, lie), ((h[0] + run) / 2 + side * 22, 90 if out else 137 if beside else 143, lie), (run - side * 16, 118 if not out else 52, lie - 17),
             (run, deep, z - 60), *([(run, deep, (z + 560) / 2)] if z > 800 else []), *([(run, deep, 570)] if z > 600 else []), (run - side * 3, (deep + flat) / 2 + 6, 480), (run - side * 24, flat + 4, 405),
             (mid + side * far * 0.16, flat, low), (j + side * min(20, far * 0.12), flat + 1, TOP - 58), (e[0] + side * 1.5, e[1] - 14, e[2] - 14), e],
            DATA,
            ((58, 82, "white" if slot % 3 else "lilac"), (-118, -94, "lilac" if slot % 3 == 1 else "white"), (-190, -160, "paper")),
        )  # fmt: skip
        if slot % 2 == 0 and not out:
            p = part(way, 165, 170)[0]
            tag(s, p.x, p.y - DATA - 0.8, p.z - 2, 0.1)
        if slot % 4 == 1 and far > 180:  # a flag and a band where the cables hang before the power unit
            p, q = part(way, -300, -290)[:2]
            tag(s, p.x, p.y - DATA - 0.8, p.z + 4, 0.2 * side)
            ring(s, part(way, -345, -340)[0], q - p, 9.5, 15, "band", 9)
        # --- 48 volts: plug at the node, loop to the box under the shelf above, from there down the side to the power unit
        k = lots.setdefault(("lead", own), 0)
        lots["lead", own] += 1
        bx, bz = (c + (26 if own > 0 else -20), z + 174) if kind == "thin" else (own * 150, z + 174)
        if out:
            bz -= 2
        switch_box(s, bx, bz)
        lead_hood(s, pw, D, z + 18, False)
        a, b = bx + own * 62, bx - own * 62
        cable(s, [(b, 196, bz - 20), (b - own * 16, 190, bz - 23), (b - own * 34, 174, z + 104), (b - own * 26, 160, z + 58), ((pw + b) / 2, 158, z + 20), (pw + (14 if pw < b else -14), 172, z + 12), (pw, 200, z + 18), (pw, 207, z + 18)], LEAD, n=5, tol=0.7)  # fmt: skip
        n = k % 8
        run = own * (274 if out else 281 + 9 * (n % 2))
        deep = OUT if out else 120 + 9 * (n // 2)
        flat = OUT if out else 27 + 8.6 * (n % 2)
        name = ("J1 J2 J3 J4" if own > 0 else "J21 J22 J23 J24").split()[n // 2]
        jx, jz = pic.SUPPLY[name] - lay.POWER[0] / 2, lay.POWER_Z + 60 + (6 if n % 2 else -6)
        lie = lay.POWER_Z + 16 + 8.6 * (n // 2)
        way = cable(
            s,
            [(a, 196, bz - 20), (a + own * 14, 188 if not out else 150, bz - 23), (run - own * 5, (deep + 170) / 2, bz - 62), (run, deep, bz - 130 if z > 600 else 545), *([(run, deep, (bz + 480) / 2 - 20)] if z > 900 else []), *([(run, deep, 560)] if z > 750 else []),
             (run, (deep + flat) / 2, 465), (run - own * 2, flat, 395), (run - own * 4, flat, 260), (run - own * 34, flat, lie + 8), ((run + jx) / 2, flat, lie), (jx + own * 30, flat - 6 if not out else flat, lie + 12), (jx + own * 6, 18, jz - 6), (jx, 24, jz)],
            LEAD,
            ((-96, -76, "white"),) if n % 2 else (),
            n=5,
            tol=1.9,
        )  # fmt: skip
        if out:  # it parts from the hood it shares at a moulded joint
            stub(s, jx, 0, jz, LEAD + 2.6, -4, 21, "hood2", "y", 8)
        for q in (a, b) if kind == "thin" or own else ():
            tied(s, (q + (6 if q > bx else -6), 196, bz - 20), (1, 0, 0), LEAD + 1)
        # --- Ethernet tee
        stub(s, bnc, 0, z + 25, 5.6, D - 13, D, "bright", "y", 6)
        for q in (-1, 1):
            stub(s, 0, D - 19, z + 25, 4.6, bnc + q * 15, bnc, "bright", "x", 6)
        stub(s, bnc, 0, z + 25, 4.6, D - 24, D - 13, "bright", "y", 6)
    s = sheet("cables").face(frame, True)
    ends = [
        (-x + (8 if x > 0 else -8) + 112 if kind == "thin" else 218, z + 25) for slot, kind, x, z in lay.nodes(frame)
    ]
    for (a, z0), (b, z1) in zip(ends, ends[1:]):  # thin coaxial cable from tee to tee
        q, w = (1, 1) if b > a else (-1, -1)
        if abs(z0 - z1) < 1:
            pts = [
                (a - q * -15, D - 19, z0),
                (a + q * 40, D - 34, z0 + 6),
                ((a + b) / 2, D - 54, z0 + 26),
                (b - q * 40, D - 34, z1 + 6),
                (b - q * 15, D - 19, z1),
            ]
        else:
            q = 1 if a >= b else -1
            m = max(a, b) + 34 if a >= b else a + 20
            pts = [
                (a + q * 15, D - 19, z0),
                (min(m, 268), D - 52, z0 - 8),
                (min(m, 268), 142, z0 - 40),
                (min(m, 262) - 10, 146, z1 + 60),
                (b + q * 30, D - 32, z1 + 8),
                (b + q * 15, D - 19, z1),
            ]
        cable(s, pts, 2.6, n=4, tol=1.6)
    bundles(s, lots)
    supply(s, frame)


def bundles(s, lots):
    """Ties and hook-and-loop bands round the bundles, the plates they hang on."""
    for side in (-1, 1):
        for i, z in enumerate((590, 735, 905, 1090, 1262, 1440, 1610)):
            left = [r for r in lay.ROWS if r - 60 > z]
            nd = sum(1 for r in left for _ in (0, 1) if (lay.ROWS.index(r) % 2 == 0) == (side > 0))
            if nd > 1:
                m = (nd + 1) // 2
                c = (side * 289.2, 74 + 10.4 * (m - 1) / 2, z)
                ring(s, c, (0, 0, 1), max(11.6, 5.4 * m + 3), 15, "band", 12) if i % 2 else tied(
                    s, c, (0, 0, 1), max(11.6, 5.4 * m + 2), True
                )
            nl = len(left)
            if nl > 1:
                m = (nl + 1) // 2
                c = (side * 285.5, 120 + 9 * (m - 1) / 2, z + 48)
                tied(s, c, (0, 0, 1), max(10.4, 4.7 * m + 1.6), True)
        s.block(*sorted((side * 340, side * 343)), 64, 168, 540, 1900, "rack")  # IBM's plate for the bands
        for z in range(600, 1900, 180):
            s.block(*sorted((side * 331, side * 340)), 96, 122, z, z + 34, "trim")
        for x in (150, 238):  # the leads along the foot
            tied(s, (side * x - 20, 33, lay.POWER_Z + 30), (1, 0, 0.0), 19, True)


def supply(s, frame):
    """Hoods at the power unit, the mains cord with its plug, a grey lead to the switch, earth straps, the yellow label on the ledge."""
    z = lay.POWER_Z + 60
    for n, x in pic.SUPPLY.items():
        x -= lay.POWER[0] / 2
        if n in ("J7", "J8"):
            lead_hood(s, x, 60, z, True)
        elif n != "J5":
            lead_hood(s, x, 60, z, True, True)
    x7, x8 = (pic.SUPPLY[n] - lay.POWER[0] / 2 for n in ("J7", "J8"))
    j2, j1 = 15 - lay.SWITCH[0] / 2, 33 - lay.SWITCH[0] / 2
    lead_hood(s, j2, 120, TOP + 1, True)
    lead_hood(s, j1 + 1, 120, TOP + 1, True)
    grey = curve(
        [
            (x7, 21, z),
            (x7 - 4, 12, z + 6),
            (x7 - 14, 11, z + 60),
            (-286, 16, 330),
            (-292, 40, 420),
            (j2, 70, TOP - 6),
            (j2, 81, TOP + 1),
        ]
    )
    hose(s, grey, 4.6, "pale")
    hose(s, part(grey, 60, 86), 5.6, "white")
    cable(
        s,
        [
            (x8, 21, z),
            (x8, 10, z + 8),
            (x8 - 6, 9, z + 70),
            (-262, 14, 350),
            (-268, 50, 430),
            (j1 + 1, 72, TOP - 4),
            (j1 + 1, 81, TOP + 1),
        ],
        3.4,
    )
    # mains: moulded plug in its frame, thick cord down through the floor
    z = lay.POWER_Z
    s.block(98, 160, 26, 60, z + 72, z + 128, "hood2")
    s.block(106, 152, 12, 26, z + 80, z + 120, "hood2")
    for q in (-1, 1):
        s.block(129 + q * 36 - 2, 129 + q * 36 + 2, 22, 60, z + 60, z + 140, "bright")
    s.block(95, 163, 22, 24, z + 136, z + 140, "bright")
    stub(s, 129, 26, 0, 13, z + 62, z + 82, "hood2", "z", 12)
    way = curve(
        [
            (129, 26, z + 64),
            (129, 22, z + 30),
            (131, 8, z - 20),
            (136, 12, 90),
            (140, 60, 24),
            (150, 200, 12),
            (150, 420, 12),
        ]
    )
    hose(s, way, 10, "cable", 9)
    for x in (-218, 176):  # RF shunts
        s.block(x - 17, x + 17, 6, 62, z + 267.4, z + 269.4, "zinc2")
        s.block(x - 6, x + 6, 36, 52, z + 269.4, z + 269.6, "void")
        stub(s, x, 18, 0, 5, z + 273, z + 269.4, "steel2", "z", 6)
    s.quad([(-120, 3, 150.6), (100, 3, 150.6), (100, 36, 150.6), (-120, 36, 150.6)], "warning")
    s.block(-303, 303, 1, 3.4, 150, 154, "rack")


# --- backs and shelves ------------------------------------------------------------------------------------------------------------
def shelf(s, z):
    """Sheet that stands out behind a drawer, round corners, black trim along its edge."""
    y0, w, h = 157.0, 580.0, 82.0
    old = s.inset(-w / 2, y0, z)
    line = [
        (0, h),
        (0, 26),
        (2.4, 14),
        (8, 6),
        (15, 2),
        (26, 0),
        (w - 26, 0),
        (w - 15, 2),
        (w - 8, 6),
        (w - 2.4, 14),
        (w, 26),
        (w, h),
    ]
    s.plate_uv("shelf", w, h, line, 0)
    n = s._add([(u, v, -1.6) for u, v in reversed(line)])
    s.poly(list(range(n, n + len(line))), "zinc2")
    for (a, b), (c, d) in zip(line, line[1:]):
        n = s._add([(a, b, -4.4), (c, d, -4.4), (c, d, 1.4), (a, b, 1.4)])
        s.poly([n, n + 1, n + 2, n + 3], "trim")
    s.m = old


def on_shelf(s, z, seed):
    """Ends of the ties in the slots of a shelf."""
    for i in range(5):
        if (seed * 3 + i * 5) % 7 < 4:
            x, y = -230 + 115 * i, 179 + 14 * ((seed + i) % 3)
            s.box(7, 4.6, 5, "tie", x + 9 * ((seed + i) % 3 - 1), y, z + 0.1)


def backs(sheet, frame, apart, node=None):
    s = sheet.face(frame, True)
    for i, z in enumerate(lay.ROWS):
        shelf(s, z + 0.4)
        on_shelf(s, z + 0.4, i)
        s.front(-288, 288, z + 164.4, z + 177.4, D + 1, "weave")
        s.front(-3.2, 3.2, z + 3, z + 164.4, D + 1.6, s.spot("nickel"))
        for q in (-1, 1):
            a, b = sorted((q * 287, q * 305))
            u0, v0, u1, v1 = s.rects["rail"][0]
            s.front(a, b, z - 0.6, z + 177.2, D - 8, (u0, v0, u1, v1) if q > 0 else (u1, v0, u0, v1))
            s.block(a, b, D - 7.6, D + 4, z - 0.6, z + 177.2, "zinc2")
    for slot, kind, x, z in lay.nodes(frame):
        back(node if slot == apart else sheet, frame, kind, x, z)
    s = sheet.face(frame, True)
    w, h = lay.SWITCH
    s.front(-w / 2, w / 2, lay.SWITCH_Z, lay.SWITCH_Z + h, 119.6, "r_switch")
    w, h = lay.POWER
    s.front(-w / 2, w / 2, lay.POWER_Z, lay.POWER_Z + h, 59.6, "r_power")


def back(s, frame, kind, x, z):
    """Printed rear of a node with its connectors standing out."""
    s = s.face(frame, True)
    if kind == "wide":
        bx, by, _ = lay.WIDE_BODY
        s.front(-bx / 2, bx / 2, z + 3, z + 3 + by, D - 0.4, "r_wide")
        return
    bx, by, _ = lay.BODY
    c = -x + (8 if x > 0 else -8)
    s.front(c - bx / 2, c + bx / 2, z + 6, z + 6 + by, D - 0.4, "r_thin")
    a, f = c - bx / 2, z + 6
    s.sides(c - bx / 2 - 0.4, c + bx / 2 + 0.4, D - 2, D, f + by - 4, f + by, "zinc")
    s.block(c - bx / 2, c + bx / 2, D - 3, D - 0.4, f - 1.5, f + 1, "zinc2")
    for q in (78, 99.2, 120.4, 141.6):  # thumbscrews of the four brackets
        stub(s, a + q + 9, 0, f + 16, 4, D - 5, D, "bright", "y", 6)
    stub(s, a + 18, 0, f + 42, 4, D - 6, D, "bright", "y", 6)


# --- the place of the node ----------------------------------------------------------------------------------------------------------
def bay(s, z):
    """Empty half of a drawer: bright floor with a runner, wall, double lip in front, the opening at the rear with its woven gasket. Seen from the front."""
    s.face("left")
    y1 = lay.DEEP - D - 1
    x0, x1 = -302.0, -2.0
    n = s._add([(x0, 1, z + 2), (x1, 1, z + 2), (x1, 641, z + 2), (x0, 641, z + 2)])
    u0, v0, u1, v1 = s.rects["bay"][0]
    s.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    s.block(x0, x1, 641, y1, z, z + 2, "zinc")
    s.block(x0, 300, -4, 1, z - 5, z - 1.6, "bright")
    s.block(x0, 0, -2, 1, z - 0.6, z + 2.4, "bright")
    sheeted(s, [(x0 + 0.4, 1, z + 2), (x0 + 0.4, y1, z + 2), (x0 + 0.4, y1, z + 176), (x0 + 0.4, 1, z + 176)], 1)
    sheeted(s, [(x0, 40, z + 175.6), (x0, y1, z + 175.6), (x1, y1, z + 175.6), (x1, 40, z + 175.6)], 1)
    s.block(-4, -1.6, 6, y1, z + 2, z + 26, "zinc")  # runner between the two nodes, its rounded front end
    s.rod(0, 6, z + 14, 12, -4, -1.6, "zinc", "x", 14)
    s.block(x0 + 0.4, x0 + 2, 4, 620, z + 2, z + 24, "zinc")
    s.block(-160, -128, 8, 30, z + 168, z + 175.4, "latch")
    s.block(-150, -138, 2, 8, z + 169, z + 173, "latch")
    a, b = x0 + 12, x1 - 6  # tie frame round the opening
    for q0, q1, w0, w1 in (
        (x0, x1, z + 2, z + 9),
        (x0, x1, z + 163, z + 175),
        (x0, a, z + 9, z + 163),
        (b, x1, z + 9, z + 163),
    ):
        s.block(q0, q1, y1 - 2, y1 - 1, w0, w1, "nickel")
    for w in (z + 9, z + 160):
        s.front(a, b, w, w + 5, y1 - 4, "weave")
    for q0, q1 in ((a, a + 5), (b - 5, b)):
        r = s.rects["weave"][0]
        n = s._add([(q0, y1 - 4, z + 9), (q1, y1 - 4, z + 9), (q1, y1 - 4, z + 163), (q0, y1 - 4, z + 163)])
        s.poly(
            [n, n + 1, n + 2, n + 3],
            [(r[0], r[3]), (r[0], r[1]), (r[2] * 0.27 + r[0] * 0.73, r[1]), (r[2] * 0.27 + r[0] * 0.73, r[3])],
        )


def sheeted(s, q, tiles=1):
    """Flat sheet with the picture of plated steel, first side along its length."""
    n = s._add(q)
    u0, v0, u1, v1 = s.rects["sheet"][0]
    s.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def screws(s, frame, apart=None):
    """Captive screws of the thin nodes, standing out of their faces: large ones to the frame, small ones to the node (volume 3, figure 3-3)."""
    w, h = lay.THIN
    for slot, kind, x, z in lay.nodes(frame):
        if (
            kind == "thin"
        ):  # bright knob at the breaker, as in IBM's film; it covers the grey block of the closed machine
            t = apart if apart and slot == SLOT and frame == "left" else s
            t.face(frame)
            k = x + (44 if x > 0 else 60)
            stub(t, k, 0, z + 135, 6.3, -lay.FACE - 7, -lay.FACE, "bright", "y", 10)
            stub(t, k, 0, z + 135, 4.6, -lay.FACE - 13, -lay.FACE - 7, "bright", "y", 8)
        s.face(frame)
        for q in (32, h - 43):
            for a in (-w / 2 + 9, w / 2 - 9) if kind == "thin" else (-lay.PANEL[0] / 2 + 9, lay.PANEL[0] / 2 - 9):
                if kind == "thin" and (a > 0) != (x > 0):
                    continue
                if slot == SLOT and frame == "left":
                    continue
                stub(s, x + a, 0, z + q, 5.4, -lay.FACE - 5, -lay.FACE, "steel2", "y", 9)
                s.front(x + a - 4, x + a + 4, z + q - 0.6, z + q + 0.6, -lay.FACE - 5.1, s.spot("dark"))
