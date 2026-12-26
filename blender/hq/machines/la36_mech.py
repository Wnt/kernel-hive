"""LA36 print mechanism and the paper: side plates, square feed shaft, tractors, knob, print bar, carriage with the
seven-solenoid head, ribbon reels, motors, belt. Laid out from the top view in the July 1975 manual, Figure 3-6."""

import math

import geo
import pipeline as pl
from machines import la36_art as la
from machines.la36_case import BASE, REAR, SHAFT, slab
from parts import mark

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

LOWER = (344.0, 783.5)
LEFT, RIGHT = -243.0, 250.0  # side plates
PIN = -185.0  # left feed pins, 2 1/8 in from the plate
PAPER_X = (PIN - 6.35, PIN - 6.35 + la.FORM)
FACE = 326.0  # front of the tractor covers
TRACTOR = (842.7, 774.0, 834.5, -8.8, 29.4)  # cover: top, foot, shoulder; inner and outer edge from the pins


def disc(name, r, z0, z1, x, y, mat, n=24, edge=0):
    return geo.cylinder(name, r, z0, z1, "z", mat, (x, y), n, edge)


def tractor(m, arts, x, s):
    """Pins at `x`; `s` = +1 when the wide side of its cover points to the right. The cover is one bent sheet, chromated yellow
    and hammered: its inner edge is folded back towards the paper, its outer shoulder is notched."""
    st, k, gold = m["steel"], m["ink"], m["gold"]
    a, b = sorted((x - s * 14, x + s * 31))
    top, low, step, inner, outer = TRACTOR
    nose = [(outer, step - 2.6), (outer - 1.4, step - 0.4), (outer - 4.6, step + 0.4), (outer - 7.6, step - 0.8)]
    line = [(inner, low), (outer, low), *nose, (outer - 10, step - 1), (outer - 10, top - 1.8), (outer - 11.8, top), (inner, top)]
    pts = [(x + s * q, z) for q, z in (line if s > 0 else reversed(line))]
    face = geo.prism("tractor", pts, "y", FACE, FACE + 1.4, gold)
    slot = geo.prism("s", geo.rrect(5.3, 38, 2.6, 4, x, 802.7), "y", FACE - 5, FACE + 5, None)
    geo.cut(face, [slot], m["dark"])
    mid = (top + low) / 2
    edge = [(low, -13.0), (mid - 12, -16.0), (mid + 12, -16.0), (top - 7, -14.2), (top - 1, -11.5)]
    fold = [[geo.Vector((x + s * inner, FACE + 0.2, z)), geo.Vector((x + s * q, FACE + 7, z)), geo.Vector((x + s * (q + 1.3), FACE + 7.6, z)), geo.Vector((x + s * (inner + 1.3), FACE + 1.4, z))] for z, q in edge]
    if s < 0:
        fold = [q[::-1] for q in fold]
    parts = [face, geo.loft("tractor", fold, m["goldfold"])]
    print_ = mark(m, arts, "tractor" if s > 0 else "tractor2", top - low, (x + s * (inner + outer) / 2, FACE - 0.12, mid))
    print_.name = "tractorface"
    parts.append(print_)
    # seen through the slot: the edge of the paper, its holes dark round the pins
    parts.append(slab("tractorback", x - 3.2, x + 3.2, FACE + 1.9, FACE + 2.4, 780, 826, m["white"]))
    for i in range(3):
        parts.append(geo.cylinder("pin", 1.9, FACE + 0.9, FACE + 4, "y", m["dark"], (x, 790 + 12.7 * i), 10))
    parts.append(geo.cylinder("tscrew", 3.4, FACE - 0.9, FACE + 0.5, "y", m["zinc"], (x + s, 836), 12))
    parts.append(geo.cylinder("tscrew", 1.7, FACE - 1.0, FACE + 0.5, "y", m["dark"], (x + s, 836), 6))
    lo, hi = sorted((x + s * 9, x + s * 29))
    parts.append(slab("tbody", lo, hi, FACE + 6, FACE + 30, 776, 832.5, k, 2, 2))
    parts.append(geo.cylinder("tbush", 11, hi if s > 0 else lo - 4, hi + 4 if s > 0 else lo, "x", m["zinc"], SHAFT, 16))
    side = b if s > 0 else a
    q = side + s * 4
    if s < 0:  # only the right one is moved by hand
        return parts
    parts.append(geo.cylinder("tstalk", 2.6, 778, 842, "z", st, (q, FACE + 5.5), 8))
    parts.append(geo.cylinder("tknob", 6, 838, 854, "z", k, (q, FACE + 5.5), 16, 1.0))
    clamp = sorted((side, side + s * 9))
    parts.append(slab("tclamp", clamp[0], clamp[1], FACE - 2, FACE + 26, 779, 788, st, 1.2, 1))
    return parts


def knob(m):
    """Ribbed paper-advance knob, 51 mm, on the feed shaft outside the cover."""
    n = 28
    pts = []
    for i in range(n):
        for f, r in ((0.0, 25.6), (0.5, 25.6), (0.62, 23.6), (0.88, 23.6)):
            t = math.tau * (i + f) / n
            pts.append((SHAFT[0] + r * math.cos(t), SHAFT[1] + r * math.sin(t)))
    ob = geo.prism("knob", pts, "x", -340, -312.5, m["rubber"])
    cap = geo.cylinder("knobcap", 22.6, -342.4, -339, "x", m["rubber"], SHAFT, 40, 1.4)
    dish = geo.cylinder("knobhub", 9, -343.2, -342, "x", m["ink"], SHAFT, 24, 0.5)
    return [ob, cap, dish, geo.cylinder("knobshaft", 6.3, -314, LEFT, "x", m["steel"], SHAFT, 16)]


def coils(m, cx):
    """Seven solenoids of the print head, four above three (Figures 7-4 and 7-6 of the 1977 manual); their leads end in one row
    along the front edge of the board."""
    parts = [
        slab("headblock", cx - 27, cx + 27, 225, 231, 743, 764, m["zinc"], 1, 1),
        slab("headboard", cx - 60, cx + 60, 172, 218, 737, 739, m["green"]),
    ]
    for i in range(7):
        a = -17.25 + 5.75 * i
        t = math.radians(a)
        far, ln, h = (112, 30, 749.4) if i % 2 else (106, 32, 764.2)
        at = (cx + math.sin(t) * far, 312 - math.cos(t) * far, h)
        for n, r, y0, y1, mat, sides in (
            ("solenoid", 7.4, 0, ln, m["ink"], 14),
            ("coilend", 6.7, -1.2, 0, m["white"], 14),
            ("coilhole", 1.7, -1.5, -1.2, m["dark"], 8),
        ):
            parts.append(geo.move(geo.cylinder(n, r, y0, y1, "y", mat, (0, 0), sides), at, (0, 0, a)))
        for s in (0, 1):
            x = cx - 39 + 6 * (2 * i + s)
            top = (at[0] + 4 * s - 2, at[1] - 1.0, h - 4.5)
            parts.append(
                geo.tube(
                    "headwire",
                    [top, ((top[0] + x) / 2, 194 if i % 2 else 192, 743.5 if i % 2 else 752), (x, 177, 739.2)],
                    0.65,
                    m["white"],
                    4,
                    3,
                )
            )
    return parts


def chassis(m):
    """Ribbon chassis: one galvanised sheet. Middle plate with a front flange and two ears, and a folded channel along the rear
    from side plate to side plate, screwed to their rear edges (1977 manual, Figure 4 of the parts list, Figures 7-23 and 7-29)."""
    g = pl.material("galv", "#a4a8a9", 0.42, 0.55)
    x0, x1, r = -112.0, 117.0, 12.0
    arc = [(r * math.cos(math.radians(q)), r * math.sin(math.radians(q))) for q in (0, 30, 60, 90)]
    right = [(x1 + r - c, 460 - r + s) for c, s in arc]
    left = [(x0 - r + c, 460 - r + s) for c, s in reversed(arc)]
    top = [
        (x0, 351),
        (x1, 351),
        *right,
        (RIGHT - 1.8, 460),
        (RIGHT - 1.8, 472),
        (LEFT + 1.8, 472),
        (LEFT + 1.8, 460),
        *left,
    ]
    parts = [
        geo.prism("reelplate", top, "z", 797, 799, g),
        slab("reelplate", LEFT - 7, RIGHT + 7, 471, 472.6, 761, 799, g),
        slab("reelplate", LEFT + 1.8, RIGHT - 1.8, 462, 471, 761, 762.4, g),
    ]
    ears = [(x0, 767), (x1, 767), (x1, 811), (x1 - 13, 811), (x1 - 13, 799), (x0 + 13, 799), (x0 + 13, 811), (x0, 811)]
    parts.append(geo.prism("reelplate", ears, "y", 351, 352.6, g))
    for x in (LEFT - 3, RIGHT + 3):
        for h in (769, 790):
            parts.append(geo.cylinder("deckscrew", 3.0, 472.6, 474.4, "y", m["zinc"], (x, h), 10))
    return parts


def mechanism(m):
    st, k, z = m["steel"], m["ink"], m["zinc"]
    side = [(212, 700), (212, 735), (300, 748), (322, 812), (330, 836), (356, 836), (366, 822), (470, 822), (470, 700)]
    parts = []
    for x in (LEFT, RIGHT):
        parts.append(geo.prism("sideplate", side, "x", x - 1.2, x + 1.2, z))
    a = math.tau / 8
    parts.append(
        geo.prism(
            "feedshaft",
            [
                (SHAFT[0] + 5.2 * math.cos(a + i * math.tau / 4), SHAFT[1] + 5.2 * math.sin(a + i * math.tau / 4))
                for i in range(4)
            ],
            "x",
            LEFT,
            RIGHT + 8,
            st,
        )
    )
    parts.append(geo.cylinder("guideshaft", 4.8, LEFT, RIGHT, "x", st, LOWER, 16))
    # print bar: a wide bright channel right behind the paper
    parts.append(slab("printbar", LEFT, RIGHT, 316, 350, 738, 766, st, 2, 2))
    parts.append(geo.cylinder("rail", 6.3, LEFT, RIGHT, "x", st, (298, 742), 16))
    parts.append(slab("belt", -273, 291, 232, 238, 738, 748, m["rubber"]))
    for x in (-273, 291):
        parts.append(disc("pulley", 17, 736, 750, x, 235, m["white"], 24))
    # carriage
    cx = -6.0
    parts.append(slab("carriage", cx - 33, cx + 33, 246, 306, 732, 756, k, 2, 1))
    parts.append(
        geo.loft(
            "headplate",
            [[geo.Vector((cx + a, y, h)) for a, y in ((-9, 312), (9, 312), (24, 236), (-24, 236))] for h in (756, 764)],
            z,
        )
    )
    parts += coils(m, cx)
    for x in (cx - 33, cx + 33):
        parts.append(disc("roller", 7.5, 756, 776, x, 296, k, 14, 0.8))
    parts.append(slab("flex", cx + 40, 285, 178, 216, 736, 736.6, m["grey"]))
    # ribbon
    parts += chassis(m)
    for x in (-49, 53):
        parts.append(disc("reel", 41, 817.5, 820, x, 411, k, 32))
        parts.append(disc("ribbonroll", 33, 803, 818, x, 411, m["dark"], 24))
        parts.append(disc("reel", 41, 801, 803.5, x, 411, k, 32))
        parts.append(disc("reelhub", 5, 819, 825, x, 411, m["white"], 12))
    for x in (-100, 104):
        parts.append(disc("roller", 8, 799, 820, x, 449, k, 18))
    rib = [((-86, 429), (-107, 447)), ((-107, 452), (-232, 458)), ((-232, 458), (-236, 300)), ((-236, 300), (cx - 40, 294)), ((cx - 40, 294), (cx - 8, 312.6)), ((cx - 8, 312.6), (cx + 8, 312.6)),
           ((cx + 8, 312.6), (cx + 40, 294)), ((cx + 40, 294), (243, 300)), ((243, 300), (239, 458)), ((239, 458), (111, 452)), ((111, 447), (90, 429))]  # fmt: skip
    for i, ((x0, y0), (x1, y1)) in enumerate(rib):
        h0 = 804 if i in (0, 1, 9, 10) else 760
        h1 = 760 if 1 <= i <= 8 else 804
        parts.append(geo.loft("ribbon", [[geo.Vector((x0, y0, h0)), geo.Vector((x0, y0, h0 + 12.7)), geo.Vector((x0 + 0.1, y0 + 0.3, h0 + 12.7)), geo.Vector((x0 + 0.1, y0 + 0.3, h0))],
                                         [geo.Vector((x1, y1, h1)), geo.Vector((x1, y1, h1 + 12.7)), geo.Vector((x1 + 0.1, y1 + 0.3, h1 + 12.7)), geo.Vector((x1 + 0.1, y1 + 0.3, h1))]], m["dark"]))  # fmt: skip
    # motors
    parts.append(geo.cylinder("stepper", 34, -238, -196, "x", st, (413, 782), 32, 1.5))
    parts.append(geo.cylinder("servo", 27, 268, 372, "y", k, (291, 722), 28, 1.5))
    parts.append(slab("fill_well", -326, 326, 190, 560, BASE - 2, BASE + 1, m["dark"]))
    return parts


def path_points():
    """The paper seen from the side, (y, z), from the stack on the floor to its end behind the machine."""
    feed = [
        (262, 58),
        (318, 60),
        (338, 74),
        (346, 110),
        (347, 250),
        (346, 480),
        (343, 620),
        (338, 672),
        (333, 730),
        (331.2, 768),
    ]
    out = [(330.8, 800), (331.4, 830), (335, 844), (343, 849), (358, 849.6), (380, 848.7), (420, 848.4), (470, 848.4), (479, 845), (490, 822), (508, 800), (535, 792), (580, 791.5), (606, 787), (621, 768), (627, 730),
           (629, 660), (631, 590), (637, 520)]  # fmt: skip
    return feed, out


def smooth(pts, per=3):
    p = [geo.Vector((0, *q)) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [(q.y, q.z) for q in [*out, p[-2]]]


def web(name, pts, mat, spans):
    """Two-sided sheet along `pts`. spans = [(length, rect)]: which picture covers which stretch."""
    x0, x1 = PAPER_X
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("art")
    # cut the path where a picture ends, so that no face spans two
    stops, s = [0.0], 0.0
    for n, _ in spans:
        s += n
        stops.append(s)
    path, s = [(pts[0], 0.0)], 0.0
    for a, b in zip(pts, pts[1:], strict=False):
        n = math.dist(a, b)
        for q in sorted(q for q in stops if s + 0.01 < q < s + n - 0.01):
            f = (q - s) / n
            path.append(((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), q))
        s += n
        path.append((b, s))
    for ((ya, za), sa), ((yb, zb), sb) in zip(path, path[1:], strict=False):
        mid = (sa + sb) / 2
        i = max(j for j, q in enumerate(stops[:-1]) if q <= mid)
        n, (u0, v0, u1, v1) = spans[i]
        fa, fb = ((q - stops[i]) / n for q in (sa, sb))
        va, vb = v0 + (v1 - v0) * fa, v0 + (v1 - v0) * fb
        ny, nz = -(zb - za), yb - ya
        k = 0.35 / max(1e-6, math.hypot(ny, nz))
        for off, flip in ((0, False), (k, True)):
            dy, dz = -ny * off, -nz * off
            q = [
                ((x0, ya + dy, za + dz), (u0, va)),
                ((x1, ya + dy, za + dz), (u1, va)),
                ((x1, yb + dy, zb + dz), (u1, vb)),
                ((x0, yb + dy, zb + dz), (u0, vb)),
            ]
            if flip:
                q.reverse()
            f = bm.faces.new([bm.verts.new(p) for p, _ in q])
            for lp, (_, t) in zip(f.loops, q, strict=True):
                lp[uv].uv = t
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob, math.radians(50))
    return ob


def length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:], strict=False))


def paper(m, arts):
    feed, out = path_points()
    line = smooth([*feed, *out])
    at = min(range(len(line)), key=lambda i: math.dist(line[i], feed[-1]))
    low, high = line[: at + 1], line[at:]
    r = arts["paper"]
    n = length(low)
    spans = []
    while n > 0:
        spans.insert(0, (min(n, la.BLANK), part_of(r["blank"], min(n, la.BLANK) / la.BLANK)))
        n -= la.BLANK
    first = [web("paper", low, m["paper"], spans)]
    # torn at the top of the tractors: what lies on the beam comes away before the cover opens
    tear = next(i for i, q in enumerate(high) if q[0] > 344)
    near, high = high[: tear + 1], high[tear:]
    a = length(near)
    u0, v0, u1, v1 = r["printed"]
    v = v0 + (v1 - v0) * a / la.PRINTED
    first.append(web("paper", near, m["paper"], [(a, (u0, v0, u1, v))]))
    n = length(high)
    spans = [(la.PRINTED - a, (u0, v, u1, v1))]
    n -= la.PRINTED - a
    while n > 0:
        spans.append((min(n, la.BLANK), part_of(r["blank"], min(n, la.BLANK) / la.BLANK, True)))
        n -= la.BLANK
    second = [web("paper", high, m["paper"], spans)]
    # supply: fan-folded stack on the floor, its folds slightly out of line
    f, b, h, z = [], [], 3.4, 0.4
    for i in range(16):
        d = 1.3 * math.sin(i * 2.4)
        f += [(200 + d, z), (198.6 + d, z + h / 2)]
        b += [(478.4 + d, z), (479.8 + d, z + h / 2)]
        z += h
    stack = geo.prism("stack", [*f, (200, z), (478, z), *reversed(b)], "x", *PAPER_X, m["sheet"])
    # the sheet on top of the stack shows its rules and holes
    u0, v0, u1, v1 = r["blank"]
    top = web(
        "paper",
        [(200.5, z + 0.5), (262, z + 0.7)],
        m["paper"],
        [(61.5, (u0, v0, u1, v0 + (v1 - v0) * 61.5 / la.BLANK))],
    )
    return [*first, stack, top], second


def part_of(rect, f, start=False):
    """The last (or first) fraction of a picture, up the sheet."""
    u0, v0, u1, v1 = rect
    return (u0, v0, u1, v0 + (v1 - v0) * f) if start else (u0, v1 - (v1 - v0) * f, u1, v1)


def cords(m):
    """Mains cord with its plug and the grey interface cable, both through the plate under the cabinet."""
    g, k = m["grey"], m["rubber"]
    parts = [
        geo.tube(
            "cord",
            [
                (-243, 491, 312),
                (-243, 492, 280),
                (-238, 505, 160),
                (-226, 540, 40),
                (-205, 590, 8),
                (-150, 680, 4.4),
                (-90, 740, 4.4),
                (-40, 760, 4.4),
            ],
            4.0,
            k,
            8,
            5,
        )
    ]
    parts.append(
        geo.tube(
            "cable",
            [
                (-210, 491, 312),
                (-209, 492, 275),
                (-196, 510, 150),
                (-160, 550, 34),
                (-110, 600, 5.5),
                (0, 660, 3.6),
                (120, 690, 3.6),
                (220, 730, 3.6),
            ],
            3.4,
            g,
            8,
            5,
        )
    )
    x, y, r = -40.0, 760.0, 4.4
    q = [(x - 2, 9, 9), (x + 6, 15, 12), (x + 26, 25, 21), (x + 36, 27, 23), (x + 38, 26, 22)]
    parts.append(
        geo.loft("plug", [geo.yz(geo.rrect(w, h, min(w, h) * 0.32, 3, y, max(h / 2, r)), a) for a, w, h in q], k)
    )
    for s in (-1, 1):
        parts.append(slab("blade", x + 37, x + 54, y + s * 6.4 - 0.8, y + s * 6.4 + 0.8, 11, 18, m["prong"]))
    parts.append(geo.cylinder("earth", 2.4, x + 37, x + 56, "x", m["steel"], (y, 6), 10, 0.8))
    parts.append(slab("hood", 218, 262, 720, 740, 0.4, 14, g, 2, 2))
    parts.append(slab("hoodpins", 261, 267, 723, 737, 3, 11, m["steel"], 0.6, 1))
    return parts


__all__ = ["REAR", "cords", "knob", "mechanism", "paper", "pl", "tractor"]
