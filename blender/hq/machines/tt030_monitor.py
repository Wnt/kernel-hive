"""Atari TTM194, 19 inch monochrome monitor. Own frame: x right, y = depth from the front, z above its own
foot. Outline and rear from the two line drawings of the owner's manual, front from Atari's own brochure
photographs; the profile from the side is ESTIMATED (tt030.sources.md, "Monitor")."""

import math

import geo
from machines.atarist_case import block, slab
from machines.atarist_ports import inlet_at, mark, pic
from machines.tt030_ports import dsub, screw

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, Z0, Z1, DEEP = 452.0, 52.0, 420.0, 381.0
CZ = (Z0 + Z1) / 2
RASTER = (360.0, 270.0)
RADIUS, APEX = 800.0, 13.0
OPEN = (384.0, 294.0)  # the window in the frame
STRIP = (189.0, 14.0, 28.0)  # half width, depth and lower edge of the control strip
LED = (112.0, STRIP[1] - 0.4, 40.0)
SEAM = 38.0
REARBOX = (330.0, 90.0, 340.0)
MAINS, VIDEO = (61.0, DEEP - 12.4, 126.0), (0.0, DEEP - 14.0, 126.0)


def bow(x, z):
    """The front of the frame bulges a little from side to side and top to bottom."""
    return 5.0 * (x / 226) ** 2 + 3.0 * ((z - CZ) / 184) ** 2


def glass(x, z):
    return geo.tube_y(x, z, CZ, APEX, RADIUS)


def loop(w, h, r, y, cz=CZ, n=8, seg=6):
    return [Vector((x, y(x, z) if callable(y) else y, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def frame(m):
    h = Z1 - Z0
    f = lambda d: lambda x, z: bow(x, z) + d  # noqa: E731
    loops = [loop(W - 5, h - 5, 21, SEAM), loop(W, h, 24, SEAM)]
    for a in (0, 25, 50, 72, 90):
        t = math.radians(a)
        q, d = 6 * (1 - math.cos(t)), 7 * (1 - math.sin(t))
        loops.append(loop(W - 5 - 2 * q, h - 5 - 2 * q, 24 - q, f(d)))
    ow, oh = OPEN
    loops += [loop(401.6, 317.6, 27, f(0)), loop(401, 317, 26.6, f(1.3)), loop(398.6, 314.6, 25.6, f(1.3)), loop(398, 314, 25.4, f(0.1)), loop(394, 306, 24, f(1.6)),
              loop(ow + 2, oh + 2, 21, lambda x, z: glass(x, z) - 3.6), loop(ow, oh, 20, lambda x, z: glass(x, z) - 2.6), loop(ow - 1, oh - 1, 20, lambda x, z: glass(x, z) + 1.5)]  # fmt: skip
    return geo.loft("frame", loops, m["cab"], False, False)


def body(m):
    """Back shell: straight behind the seam, then drawn in to the square rear box."""
    h, (bw, b0, b1) = Z1 - Z0, REARBOX
    bh, bc = b1 - b0, (b0 + b1) / 2
    loops = [loop(W - 5, h - 5, 21, SEAM + 1.3), loop(W, h, 24, SEAM + 1.3), loop(W - 2, h - 2, 24, 90), loop(W - 7, h - 7, 25, 146, CZ), loop(W - 14, h - 14, 26, 158, CZ - 0.5),
             loop(bw + 84, bh + 24, 21, 326, bc), loop(bw + 6, bh + 5, 21, 334, bc), loop(bw, bh, 18, 338, bc), loop(bw - 3, bh - 3, 17, DEEP - 4, bc), loop(bw - 5, bh - 5, 16, DEEP - 1.2, bc), loop(bw - 9, bh - 9, 14, DEEP, bc)]  # fmt: skip
    ob = geo.loft("shell", loops, m["cab"], False, True)
    # upper row of slots: down the sloping back of the hood, cut to an even depth
    a, b = (158, Z1 - 7.5), (326, bc + (bh + 24) / 2)
    k = (b[1] - a[1]) / (b[0] - a[0])
    prof = [(y, a[1] + (y - a[0]) * k + d) for y, d in ((186, -6), (308, -6), (308, 9), (186, 9))]
    geo.cut(
        ob,
        [geo.prism("k", prof, "x", x - 4.3, x + 4.3, None) for x in (18.8 * (i - 9.5) for i in range(20))],
        m["void"],
    )
    geo.cut(
        ob,
        [slab(x - 3.1, x + 3.1, DEEP - 6, DEEP + 5, 282, 330) for x in (14.4 * (i - 9.5) for i in range(20))],
        m["void"],
    )
    geo.cut(ob, [geo.prism("k", geo.rrect(260, 51, 3, 3, 0, 126.5), "y", DEEP - 13, DEEP + 5, None)])
    geo.cut(
        ob,
        [geo.prism("k", geo.rrect(31.0, 22.0, 2.4, 3, MAINS[0], MAINS[2]), "y", DEEP - 40, DEEP - 5, None)],
        m["void"],
    )
    return ob


def rear(m, arts):
    out = [*inlet_at(m, *MAINS)]
    y = VIDEO[1]
    out += dsub(m, arts, "db9f", VIDEO[0], VIDEO[2], 16.9, 25.0, y + 1.1)
    pts = geo.xz(geo.rrect(100, 50.4, 2.4, 3, 0, 194), DEEP + 0.08)
    out.append(pic(m, arts, "ttmrating", pts, (0, DEEP + 0.08, 194), (-1, 0, 0), (0, 0, 1)))
    for x, z in ((-148, 104), (148, 104), (-148, 262), (148, 262)):
        out += screw(m, arts, x, z, DEEP - 0.1, 3.4)
    return out


def strip(m, arts):
    """Control strip under the frame: wheels on the left, name in the bowed middle, lamp and mains switch on the right."""
    hw, y, z0 = STRIP
    c = m["cab"]
    side = lambda d, yy: geo.xz([(-hw + d, z0 + d), (hw - d, z0 + d), (hw - d, Z0 + 1), (-hw + d, Z0 + 1)], yy)  # noqa: E731
    out = [geo.loft("strip", [side(1.6, y), side(0.4, y + 0.6), side(0, y + 1.8), side(0, 208), side(8, 220)], c)]
    n = 10
    plan = [(-95 + 190 * i / n, y - 1.6 - 5.4 * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    full = [(95, y + 4), (-95, y + 4), *plan]
    out.append(geo.loft("bow", [geo.xy(full, z0 - 1.6), geo.xy(full, Z0 - 0.4)], c))
    geo.bevel(out[-1], 0.5, 1, 40)
    rect, w, h = arts["p"]["ttmlogo"]
    front = lambda x: y - 1.6 - 5.4 * (1 - (x / 95) ** 2) - 0.12  # noqa: E731
    out.append(
        geo.wrap_decal("d_ttmlogo", lambda u, v: (3 + u * w, front(3 + u * w), 40.2 + v * h), m["decal"], rect, 6, 1)
    )
    # wheels: only the lower part shows under the frame
    for i, x in enumerate((-151.5, -103.5 - 9.0)):
        ring = lambda r, yy, x=x: [  # noqa: E731
            Vector(
                (
                    x + (r - 0.5 * (k % 2)) * math.cos(math.pi + math.pi * k / 40),
                    yy,
                    53.4 + (r - 0.5 * (k % 2)) * math.sin(math.pi + math.pi * k / 40),
                )
            )
            for k in range(41)
        ]
        out.append(
            geo.loft("wheel", [ring(16.4, y + 1), ring(16.4, y - 2.2), ring(15.4, y - 2.9)], m["dial"], False, True)
        )
        geo.shade(out[-1], math.radians(20))
        out.append(mark(m, arts, ("i_bright", "i_contrast")[i], (x, y - 0.08, 31.8), (1, 0, 0), (0, 0, 1)))
    x, _, z = LED
    dot = lambda r, yy: geo.xz(  # noqa: E731
        [(x + r * math.cos(k * math.tau / 16), z + r * math.sin(k * math.tau / 16)) for k in range(16)], yy
    )
    out.append(
        geo.loft(
            "led", [dot(2.4, y + 1), dot(2.4, y - 0.6), dot(1.9, y - 1.1), dot(1.0, y - 1.35)], m["lens"], False, True
        )
    )
    # rocker in its frame, thrown to 0
    sx, sz = 146.0, 41.6
    fr = lambda a, b, yy: geo.xz(geo.rrect(a, b, 1, 2, sx, sz), yy)  # noqa: E731
    out.append(
        geo.loft(
            "swframe",
            [
                fr(31, 15.4, y + 1),
                fr(31, 15.4, y - 1.1),
                fr(30.2, 14.6, y - 1.5),
                fr(26, 11.2, y - 1.5),
                fr(25.6, 10.8, y - 1.1),
                fr(25.6, 10.8, y + 4),
            ],
            m["swgrey"],
            False,
            False,
        )
    )
    prof = [
        (sx - 12.4, y + 6),
        (sx - 12.4, y - 3.4),
        (sx - 11.2, y - 3.8),
        (sx, y - 1.6),
        (sx + 12.4, y - 0.6),
        (sx + 12.4, y + 6),
    ]
    out.append(geo.loft("rocker", [geo.xy(prof, sz - 5.1), geo.xy(prof, sz + 5.1)], m["swgrey"]))
    out.append(block("fill_switch", sx - 13.4, sx + 13.4, y + 1.6, y + 2.6, sz - 6.4, sz + 6.4, m["void"]))
    slope = lambda a: y - 3.8 + 2.2 * (a - (sx - 11.2)) / 11.2 - 0.1 if a < sx else y - 1.6 + (a - sx) / 12.4 - 0.1  # noqa: E731
    out.append(mark(m, arts, "sw1", (sx - 6.6, slope(sx - 6.6), sz), (11.2, 2.2, 0), (0, 0, 1)))
    out.append(mark(m, arts, "sw0", (sx + 6.6, slope(sx + 6.6), sz), (12.4, 1.0, 0), (0, 0, 1)))
    return out


FOOT_Y = (33.0, 245.0)  # the plate of the tilt and swivel foot


def foot(m):
    y0, y1 = FOOT_Y
    c, n = m["cab"], 14
    mid = (y0 + y1) / 2

    def plan(d, z):
        hw, hd = 189 - d, (y1 - y0) / 2 - d
        lp = [(-hw + 2 * hw * i / n, -hd + 17 * (2 * i / n - 1) ** 2) for i in range(n + 1)]
        return [Vector((x, mid + y, z)) for x, y in [*lp, *((-a, -b) for a, b in lp)]]

    out = [
        geo.loft("plate", [plan(4, 0.6), plan(0.8, 0.6), plan(0, 1.6), plan(0, 7.0), plan(1.2, 8.4), plan(40, 11.6)], c)
    ]
    turn = lambda r, z: [  # noqa: E731
        Vector((r * math.cos(k * math.tau / 40), mid + 0.78 * r * math.sin(k * math.tau / 40), z)) for k in range(40)
    ]
    out.append(
        geo.loft(
            "dome",
            [turn(128, 9), turn(128, 12.6), turn(122, 15.4), turn(104, 21), turn(84, 25.4), turn(72, 28.6)],
            c,
            False,
            True,
        )
    )
    # the ribbed neck that shows from behind, between the plate and the cabinet
    line = []
    for i in range(16):
        for a, d in ((0.0, 0.0), (0.6, 0.0), (0.62, 3.0), (0.98, 3.0)):
            line.append((-75 + 150 * (i + a) / 16, 236 - d))
    prof = [(-94, 190), (94, 190), (94, 236), *line[::-1], (-94, 236)]
    out.append(geo.loft("neck", [geo.xy(prof, 9.0), geo.xy(prof, 56)], c))
    return out


def monitor(m, arts):
    screen, edge = geo.crt_face(
        OPEN[0] + 10, OPEN[1] + 10, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 16, corner=6.0
    )
    line = geo.loft(
        "seam",
        [loop(W - 1.6, Z1 - Z0 - 1.6, 23.2, SEAM - 0.6), loop(W - 1.6, Z1 - Z0 - 1.6, 23.2, SEAM + 1.9)],
        m["seam"],
        False,
        False,
    )
    return [frame(m), edge, line, body(m), *rear(m, arts), *strip(m, arts), *foot(m)], screen


def far(m):
    c, h, (bw, b0, b1) = m["cab"], Z1 - Z0, REARBOX
    k = {"n": 2, "seg": 2}
    a = [loop(OPEN[0] - 1, OPEN[1] - 1, 18, lambda x, z: glass(x, z) + 1.5, **k), loop(OPEN[0] + 2, OPEN[1] + 2, 20, lambda x, z: glass(x, z) - 3.4, **k), loop(398, 312, 25, lambda x, z: bow(x, z) + 0.3, **k),
         loop(W - 15, h - 15, 18, lambda x, z: bow(x, z) + 0.2, **k), loop(W - 4, h - 4, 22, lambda x, z: bow(x, z) + 6, **k), loop(W, h, 24, SEAM, **k), loop(W - 8, h - 8, 25, 150, **k),
         loop(bw + 80, b1 - b0 + 20, 22, 328, (b0 + b1) / 2, **k), loop(bw - 2, b1 - b0 - 2, 17, 340, (b0 + b1) / 2, **k), loop(bw - 8, b1 - b0 - 8, 14, DEEP, (b0 + b1) / 2, **k)]  # fmt: skip
    out = [geo.loft("f", a, c, False, True), block("f", -STRIP[0], STRIP[0], STRIP[1], 215, STRIP[2], Z0 + 2, c)]
    y = STRIP[1]
    bowed = [(-95, y + 3), (-95, y - 1.6), (-50, y - 5.5), (50, y - 5.5), (95, y - 1.6), (95, y + 3)]
    out.append(geo.loft("f", [geo.xy(bowed, 26.6), geo.xy(bowed, Z0)], c))
    y0, y1 = FOOT_Y
    plan = lambda d, z: [  # noqa: E731
        Vector((x, yy, z))
        for x, yy in (
            (-189 + d, y0 + 17 + d),
            (-90, y0 + 3 + d),
            (90, y0 + 3 + d),
            (189 - d, y0 + 17 + d),
            (189 - d, y1 - 17 - d),
            (90, y1 - 3 - d),
            (-90, y1 - 3 - d),
            (-189 + d, y1 - 17 - d),
        )
    ]
    out += [geo.loft("f", [plan(0, 0.5), plan(0, 8.6)], c), geo.loft("f", [[Vector((r * math.cos(i * math.tau / 12), 139 + 0.78 * r * math.sin(i * math.tau / 12), z)) for i in range(12)] for r, z in ((128, 8), (125, 14), (78, 28))], c, False, False),
            block("f", -94, 94, 190, 236, 8, 60, c)]  # fmt: skip
    return out


def far_lines(m):
    """Broad seams for the far version's texture; only for its bake."""
    h = Z1 - Z0
    f = lambda d: lambda x, z: bow(x, z) + d  # noqa: E731
    out = [
        geo.loft(
            "line",
            [loop(W + 0.2, h + 0.2, 24, SEAM - 0.7), loop(W + 0.2, h + 0.2, 24, SEAM + 2)],
            m["seam"],
            False,
            False,
        )
    ]
    return [
        *out,
        geo.loft("line", [loop(402.4, 318.4, 27, f(-0.12)), loop(399.4, 315.4, 26, f(-0.12))], m["seam"], False, False),
    ]
