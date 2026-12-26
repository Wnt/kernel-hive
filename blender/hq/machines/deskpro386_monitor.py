"""Compaq 420SC, 14 in VGA colour display on its tilt stand.

Local frame: x 0 in the middle, y 0 the front face, z 0 the foot of the stand. Heights measured on the front
photo run from the lower edge of the body, which stands LIFT above the foot. Sources: deskpro386.sources.md.
"""

import math

import commodore as cbm
import geo
import ports
from commodore import plate

from machines import deskpro386_live as live
from machines import deskpro386_unit as unit

LIFT = 48.0
W, H, D = 350.0, 309.0, 370.0
SEAM, STEP = 20.0, 154.0  # where the case behind the front starts; end of the wide part
# picture tube: visible glass, its radius, the lit picture (deskpro386.sources.md, "Picture tube")
GLASS, RADIUS, RASTER = (285.0, 217.0), 580.0, (252.0, 189.0)
SEEN, BOW = (273.4, 205.6), (1.5, 1.8)  # opening of the surround at its corners, bulge of its sides
CZ, APEX = LIFT + 166.5, -5.0
SUR = (295.0, 231.0)  # outline of the darker surround


def Z(z):
    return LIFT + z


def bow(w, h, r, bx, bz, y=None, cz=CZ, seg=4, n=10):
    """Rounded rectangle with bulging sides; without y its points lie on the face of the tube."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        fx, fz = 1 - min(1, abs(2 * z / h)) ** 2, 1 - min(1, abs(2 * x / w)) ** 2
        if abs(x) - w / 2 > abs(z) - h / 2:
            x += math.copysign(bx * fx, x)
        else:
            z += math.copysign(bz * fz, z)
        out.append(geo.Vector((x, geo.tube_y(x, z, 0, APEX, RADIUS) if y is None else y, cz + z)))
    return out


def ring(q, inset=0.0, y=None):
    """Front outline at turn q of the edge: 0 the face, 1 the side. Upright edges broadly round (9), the top nearly sharp, the bottom a flat slope."""
    side = geo.rrect(W - 2 * inset, H - 2 * inset, max(3.5 - inset, 0.6), 5, 0, Z(H / 2))
    face = geo.rrect(W - 18, H - 9, 1.6, 5, 0, Z(H / 2 + 2.0))
    n = [unit.upright(k, 5) for k in range(len(side))]
    out = unit.rolled(
        side, face, [9 + (-6.5 if v > 0 else -1.5) * v * v for v in n], q, [v * v if v < 0 else 0 for v in n]
    )
    return out if y is None else unit.flat(out, y)


def slab(x0, x1, z0, z1, r, ys, grow, seg=5):
    lps = [
        geo.xz(geo.rrect(x1 - x0 + 2 * g, z1 - z0 + 2 * g, r + g, seg, (x0 + x1) / 2, Z((z0 + z1) / 2)), y)
        for y, g in zip(ys, grow, strict=True)
    ]
    return geo.loft("s", lps, None)


def front(m, arts):
    k = m["mon"]
    loops = [ring(q / 5) for q in range(6)]
    loops += [ring(1, 0, SEAM - 1.6), ring(1, 0.25, SEAM - 1.3), ring(1, 3, SEAM - 1.3), ring(1, 3, 12)]
    ob = geo.loft("mfront", loops, k)
    geo.cut(
        ob,
        [
            geo.loft(
                "s",
                [
                    bow(SUR[0] + 2 * g, SUR[1] + 2 * g, 6 + g, 0.4, 3.6, y)
                    for g, y in ((0.7, -3), (0.7, 0), (0, 0.7), (0, 60))
                ],
                None,
            )
        ],
        k,
    )
    geo.cut(ob, [slab(-146, -85, 18, 38, 9.9, (-3, 0, 0.9, 1.6), (0.5, 0.5, 0, -0.6), 7)], k)
    geo.cut(ob, [slab(101.5, 147, 13.5, 37.5, 5, (-3, 0, 0.7, 2.6), (0.6, 0.6, 0, 0))], k)
    out = [ob]
    # surround: flat band, then a steep wall back to the glass, whose face it follows
    t = m["trim"]
    a = bow(SUR[0] - 1.2, SUR[1] - 1.2, 5.4, 0.4, 3.6, 1.3)
    deep = bow(SEEN[0], SEEN[1], 3, *BOW)

    def out_by(g, y):
        return bow(SEEN[0] + 2 * g, SEEN[1] + 2 * g, 3 + g * 0.6, BOW[0] - g * 0.1, BOW[1] + g * 0.15, y)

    lip = [p + geo.Vector((0, -0.2, 0)) for p in deep]
    behind = [geo.Vector((p.x, p.y + 6, p.z)) for p in deep]
    ridge = [out_by(g, y) for g, y in ((5.9, 1.25), (5.5, 0.55), (4.9, 0.2), (4.3, 0.45), (3.9, 1.4))]
    s = geo.loft(
        "surround",
        [
            [p + geo.Vector((0, 8, 0)) for p in a],
            [p + geo.Vector((0, 0.4, 0)) for p in a],
            bow(SUR[0] - 2.2, SUR[1] - 2.2, 5.0, 0.4, 3.6, 1.3),
            *ridge,
            lip,
            behind,
        ],
        t,
        False,
        False,
    )
    geo.shade(s, math.radians(38))
    out.append(
        geo.loft("mgap", [bow(SUR[0] + g, SUR[1] + g, 6, 0.4, 3.6, 3.6) for g in (0.6, -4)], m["void"], False, False)
    )
    out.append(s)
    glass, rim = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], corner=3.0)
    # badge
    ins = geo.loft(
        "mbadge",
        [
            geo.xz(geo.rrect(55 - 2 * i, 14.6 - 2 * i, 7.2 - i, 7, -115.5, Z(27.8)), y)
            for i, y in ((0, 2), (0, 0.9), (0.4, 0.55))
        ],
        k,
        False,
        True,
    )
    out += [
        ins,
        cbm.rounded(
            m | {"plate": m["badge"]}, arts, "small", 54, 13.8, 6.8, (-115.5, 0.5, Z(27.8)), (1, 0, 0), (0, 0, 1)
        ),
    ]
    out += switch(m, arts)
    for n, x, w in (("s_sun", 36.5, 8), ("s_contrast", 78.5, 6)):
        out.append(geo.decal("sign", w, w, (x, -0.05, Z(17.2)), (1, 0, 0), (0, 0, 1), m["decal"], arts[n][0]))
    # two milled wheels in a shallow notch under the edge: from the front only the lowest millimetre of each shows
    geo.cut(ob, [geo.box("s", (80.4, 40, 4), (57.2, 5, Z(-2.2)), None, 0)], k)
    for x, y, low in ((32.0, 12.5, 0.5), (78.0, 12.5, 1.5)):
        arc = [
            (x + r * math.sin(a), Z(35 - low - r * math.cos(a)))
            for r, a in ((35 - 0.7 * (i % 2), math.radians(-23 + i)) for i in range(47))
        ]
        out.append(geo.prism("wheel", arc, "y", y - 2.5, y + 2.5, m["trim"]))
    return out, glass, rim


def switch(m, arts):
    cx, cz = 133.2, Z(26.2)

    def lp(w, h, r, y, tilt=0.0):
        return [geo.Vector((x, y + (x - cx) * tilt, z)) for x, z in geo.rrect(w, h, r, 5, cx, cz)]

    frame = geo.loft(
        "swframe",
        [
            lp(28, 24.5, 5.4, 4),
            lp(28, 24.5, 5.4, 0),
            lp(26.4, 22.9, 4.8, -0.9),
            lp(24.4, 20.9, 4.2, -0.9),
            lp(23.8, 20.3, 4, 3.5),
        ],
        m["black"],
        False,
        True,
    )
    rock = unit.rocker(m, arts, cx, -2.2, cz, 22.4, 18.4, 17, 5.1)
    q = [(0, 2.8), (0, 1.9), (0.25, 1.6)]
    lamp = geo.loft(
        "lamp",
        [geo.xz(geo.rrect(7 - 2 * i, 2.1 - 2 * i, 1 - i, 3, 107.5, Z(18.6)), y) for i, y in q],
        m["led"],
        False,
        True,
    )
    return [frame, *rock, *live.tag("lamp_monitor", lamp)]


def body(m, arts):
    """Wide part, then the hump whose top falls and whose sides draw in, with the rear on it."""
    k = m["mon"]

    def lp(w, z0, z1, y, r=7.0, i=0.0):
        return geo.xz(geo.rrect(w - 2 * i, z1 - z0 - 2 * i, max(r - i, 0.8), 5, 0, Z((z0 + z1) / 2)), y)

    wide = [lp(W, 0, H, SEAM, 3.5, 2.4), lp(W, 0, H, SEAM, 3.5, 0.25), lp(W, 0, H, SEAM + 0.3, 3.5)]
    wide += [lp(W - 2, 4, H - 1, STEP - a, 5, i) for i, a in reversed(geo.edge_arc(5, 4))]
    ob = geo.loft("mbody", wide, k, False, True)
    geo.shade(ob, math.radians(28))
    joint = geo.loft(
        "joint",
        [
            lp(W - 2 * i, i, H - i, y, 3)
            for y, i in ((SEAM - 3, 0.5), (SEAM + 1, 0.5), (SEAM + 1, 2.4), (SEAM - 3, 2.4))
        ],
        m["void"],
        False,
        False,
        True,
    )
    hump = [lp(348, 52, 274, STEP - 2, 9), lp(300, 55, 241, D - 5, 8)]
    hump += [lp(300, 55, 241, D - a, 8, i) for i, a in reversed(geo.edge_arc(5, 4)[:-1])]
    h = geo.loft("hump", hump, k, True, True)
    geo.shade(h, math.radians(28))
    foot = geo.loft(
        "bodyfoot", [lp(322, 20, 60, STEP - 2, 6), lp(306, 30, 60, D - 92, 6), lp(302, 34, 60, D - 87, 6)], k
    )
    return [ob, joint, h, foot, *rear(m, arts, h)]


def rear(m, arts, h):
    """Four groups of nine ribbed channels with their holes, the label, the strip with inlet and cable hole."""
    k, out, y = m["mon"], [], D
    pitch, z0 = 6.6, 147.0
    xs = [(g * 11 + i - 4) * pitch for g in (-1.5, -0.5, 0.5, 1.5) for i in range(9)]
    blind = [
        (g * 11 + i) * pitch for g in (-1, 0, 1) for i in (-0.5, 0.5)
    ]  # two channels without holes between the groups
    geo.cut(h, [geo.box("s", (4.0, 4.4, 88), (x, y, Z(z0)), None, 0) for x in xs + blind], k)
    geo.cut(
        h,
        [geo.box("s", (2.6, 14, 3.8), (x, y, Z(z0 + 2.0 + 12.4 * j)), None, 0) for x in xs for j in range(7)],
        m["void"],
    )
    geo.cut(h, [geo.box("s", (142.5, 3.2, 49), (0, y, Z(94.5)), None, 0)], k)
    # the strip with the sockets lies deeper than the label, between two ledges
    geo.cut(
        h,
        [
            geo.prism(
                "s", [(y + 3, Z(90.5)), (y - 2.2, Z(90.5)), (y - 2.2, Z(63.5)), (y + 3, Z(60.5))], "x", -160, 160, None
            )
        ],
        k,
    )
    r, u = (-1, 0, 0), (0, 0, 1)
    out.append(plate(m, arts, "monlabel", 141, 47.5, (0, y - 1.54, Z(119)), r, u))
    # inlet and cable hole lie on the viewer's left of the label's middle
    ix, cx, zc = 96.0, 37.5, 77.0
    y -= 2.2
    geo.cut(
        h,
        [
            slab(ix - 13.8, ix + 13.8, zc - 9.8, zc + 9.8, 2, (y - 18, y + 3), (0, 0)),
            slab(cx - 17, cx + 17, zc - 10.6, zc + 10.6, 3, (y - 6, y - 0.8, y + 3), (0, 0, 1.6)),
        ],
        k,
    )
    o = lambda w, hh, c: ports.iec_outline(w, hh, c)  # noqa: E731
    lps = [
        (o(27.4, 19.4, 5.4), y - 4),
        (o(27.4, 19.4, 5.4), y - 0.8),
        (o(24.4, 16.4, 5.0), y - 0.6),
        (o(24.2, 16.2, 5.0), y - 16),
    ]
    out += [
        ports.turned("inlet", lps, m["black"], ix, Z(zc)),
        ports.plate("inletfloor", o(24.4, 16.4, 5), ix, Z(zc), y - 15.9, m["black"]),
    ]
    out += ports.blades(m, ix, Z(zc), y, True)
    out.append(geo.box("cableplate", (33.6, 0.4, 20.8), (cx, y - 5.7, Z(zc - 10.4)), m["zinc"], 0))
    out.append(ports.plate("cablehole", ports.circle(5.6, 20), cx, Z(zc + 1.5), y - 5.4, m["void"]))
    out.append(cbm.rounded(m, arts, "warning", 45, 24.5, 2, (-17.8, y + 0.08, Z(zc - 1)), r, u))
    return out


EXIT = (37.5, D - 8.2, Z(78.5))  # where the video cable leaves


def stand(m):
    k, cy = m["mon"], 112.0

    def disc(r, z, n=44):
        return geo.xy(
            [(r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z
        )

    def sq(i, z, r=5.0):
        return geo.xy(geo.rrect(237 - 2 * i, 210 - 2 * i, max(r - i * 0.3, 1), 3, 0, cy), z)

    base = geo.loft("base", [sq(1, 0), sq(0, 0.8), sq(0, 12), sq(0.7, 13.6), sq(2.2, 14.6), sq(30, 17.5)], k)
    collar = geo.loft(
        "collar", [disc(66, 14), disc(65, 20), disc(62.6, 37), disc(62, 38.5), disc(59, 38.8)], k, False, True
    )
    neck = geo.loft("neck", [disc(55, 38), disc(55, 41)], m["dark"], False, False)
    ball = geo.loft("ball", [disc(56, 40.4), disc(63, 41), disc(64, 45), disc(64, 53)], k, True, True)
    geo.shade(collar, math.radians(30))
    return [base, collar, neck, ball]


def monitor(m, arts):
    """Objects of the display, the border of the tube last; the picture."""
    parts, glass, rim = front(m, arts)
    return [*parts, *body(m, arts), *stand(m), rim], glass


def far(mat):
    def lp(w, z0, z1, y, r=7.0):
        return geo.xz(geo.rrect(w, z1 - z0, r, 1, 0, Z((z0 + z1) / 2)), y)

    ob = geo.loft("f", [lp(334, 5, H - 1.5, 0, 2), lp(W, 0, H, 7, 3.5), lp(W, 0, H, STEP, 3.5)], mat)
    e = [bow(SEEN[0] + 2 * g, SEEN[1] + 2 * g, 3, *BOW, seg=1, n=6) for g in (4.6, 0.0)]
    top = [[geo.Vector((p.x, y, p.z)) for p in e[0]] for y in (-4, 0.6)]
    geo.cut(
        ob,
        [
            geo.loft(
                "s",
                [*top, [p + geo.Vector((0, -0.3, 0)) for p in e[1]], [p + geo.Vector((0, 14, 0)) for p in e[1]]],
                None,
            )
        ],
        mat,
    )
    hump = geo.loft("f", [lp(348, 52, 274, STEP - 1), lp(300, 55, 241, D)], mat)
    base = geo.box("f", (237, 210, 15), (0, 112, 0), mat, 0)
    neck = geo.cylinder("f", 64, 14, LIFT + 1, "z", mat, (0, 112), 12)
    chin = geo.hull(
        "f",
        [(-161, STEP - 2, Z(20)), (161, STEP - 2, Z(20)), (161, STEP - 2, Z(60)), (-161, STEP - 2, Z(60))],
        [(-151, D - 87, Z(34)), (151, D - 87, Z(34)), (151, D - 87, Z(60)), (-151, D - 87, Z(60))],
        mat,
    )
    unit.shed(ob, lambda c, v: v.y < -0.99 and c.y > 20)  # the floor of the opening lies behind the glass
    unit.shed(hump, lambda c, v: v.y < -0.9)
    unit.shed(base, lambda c, v: v.z < -0.9)
    unit.shed(neck, lambda c, v: abs(v.z) > 0.9)
    unit.shed(chin, lambda c, v: v.y < -0.9 or v.z > 0.9)
    return [ob, hump, base, neck, chin]
