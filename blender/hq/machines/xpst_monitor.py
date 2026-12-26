"""Dell M770, 17-inch colour monitor. Local frame: x 0 in the middle, y 0 at the middle of the front, z 0 the desk.

The front was solved from four photos at once (xpst.sources.md): picture tube radius 930 mm, a third of
that curve top to bottom. Depth and the lower rear, which no photo shows, are estimates.
"""

import math

import geo
import ports
from commodore import rounded

from machines import xpst_live as live

W, H, Z0 = 410.0, 329.0, 71.0
D = 420.0
RADIUS, VERT, APEX, CZ = 930.0, 0.35, 8.0, 236.0
RASTER = (316.0, 237.0)
GW, GH = 327.0, 242.0
SEAM, STEP, CREASE = 52.0, 96.0, 250.0
TOP_R, TOP_C = 352.0, 374.0  # height of the top at the rear and at the crease
COLS, PITCH, BAR = 31, 7.8, 4.1
EXIT = (-92.0, D - 1, 128.0)  # signal cord at the rear, an estimate


def bow(x):
    return 6.0 * (x / (W / 2)) ** 2


def lp(w, h, r, y, zc, n=8, seg=4, follow=bow, x0=0.0):
    pts = geo.rrect_n(w, h, r, seg, n, x0, zc)
    return [geo.Vector((x, y + (follow(x) if follow is bow else follow(x, z)), z)) for x, z in pts]


def glass_y(x, z):
    return geo.tube_y(x, z, CZ, APEX, RADIUS, VERT)


def front(m):
    zc = Z0 + H / 2
    loops = [lp(GW - 1, GH - 1, 5, 3.0, CZ, follow=glass_y), lp(GW, GH, 5, -0.8, CZ, follow=glass_y),
             lp(GW + 15.5, GH + 15.5, 8, 1.0, CZ), lp(GW + 17.5, GH + 17.5, 9, 0.0, CZ)]  # fmt: skip
    r = 6.0
    for i, a in geo.edge_arc(r, 4):
        loops.append(lp(W - 2 * i, H - 2 * i, 11 - i * 0.8, a, zc))
    loops += [lp(W, H, 11, SEAM - 6, zc, follow=lambda x, z: 0), lp(W, H, 11, SEAM - 0.5, zc, follow=lambda x, z: 0),
              lp(W - 3, H - 3, 9.5, SEAM - 0.5, zc, follow=lambda x, z: 0)]  # fmt: skip
    ob = geo.loft("mfront", loops, m["mon"], False, False)
    geo.shade(ob, math.radians(30))
    return ob


def flat(w, z0, z1, r, y, n=2, seg=4):
    return [geo.Vector((x, y, z)) for x, z in geo.rrect_n(w, z1 - z0, r, seg, n, 0, (z0 + z1) / 2)]


def shell(m):
    """The ring behind the seam, the stepped-in middle and the tapering rear box."""
    mat = m["mon"]
    top = Z0 + H
    a = geo.loft("mring", [flat(W - 3, Z0 + 1.5, top - 1.5, 9.5, SEAM + 0.6), flat(W, Z0, top, 11, SEAM + 0.6), flat(W, Z0, top, 11, STEP - 5),
                           flat(W - 3, Z0 + 1.5, top - 1.5, 10, STEP - 1.5), flat(W - 10, Z0 + 5, top - 5, 9, STEP), flat(W - 40, Z0 + 12, top - 20, 8, STEP)], mat, False, False)  # fmt: skip
    geo.shade(a, math.radians(30))
    b = geo.loft("mmid", [flat(376, 80, 386, 9, STEP - 1), flat(364, 80, 383, 10, STEP + 14), flat(354, 80, 380, 11, STEP + 40), flat(349, 80, 377, 11, STEP + 82),
                          flat(348, 80, TOP_C, 11, CREASE)], mat, False, False)  # fmt: skip
    geo.shade(b, math.radians(30))
    r = 5.0
    back = [flat(348, 80, TOP_C, 11, CREASE)]
    for i, d in reversed(geo.edge_arc(r, 3)):
        back.append(flat(292 - 2 * i, 104 + i, TOP_R - i, 10 - i * 0.6, D - d))
    c = geo.loft("mback", back, mat, True, True)
    geo.shade(c, math.radians(30))
    j = geo.loft(
        "mjoint",
        [flat(W - 4, Z0 + 2, top - 2, 9, SEAM - 3), flat(W - 4, Z0 + 2, top - 2, 9, SEAM + 4)],
        m["dark"],
        False,
        False,
    )
    # plateau on the top, in front of the grille
    p = [
        [geo.Vector((x, y, z)) for x, y in geo.rrect(w, y1 - y0, q, 4, 0, (y0 + y1) / 2)]
        for w, y0, y1, q, z in ((262, 90, 262, 16, 372), (250, 90, 252, 15, 389), (246, 90, 249, 14, 391))
    ]
    t = geo.loft("mplat", p, mat, False, True)
    geo.shade(t, math.radians(35))
    return [a, b, c, j, t]


def topz(y):
    return TOP_C + (TOP_R - TOP_C) * (y - CREASE) / (D - CREASE)


def grille(m, back):
    """Slots over the top and down the rear edge: long ribs, sunken cross bars, dark behind."""
    mat = m["mon"]
    y0, z1 = 268.0, TOP_R - 37.5
    wide = COLS * PITCH + BAR
    deep = 14.0
    pocket = [
        (y0, topz(y0) + 5),
        (y0, topz(y0) - deep),
        (D - deep, topz(D) - deep),
        (D - deep, z1),
        (D + 5, z1),
        (D + 5, topz(D) + 5),
    ]
    geo.cut(back, [geo.prism("c", pocket, "x", -wide / 2 + BAR, wide / 2 - BAR, None)], mat)
    out, t = [], 3.4
    out.append(geo.box("deep", (wide - 2 * BAR, 0.4, 34), (0, D - deep + 1, z1 + 0.4), m["void"], 0))
    f = [
        (y0 + 0.4, topz(y0) - deep + 1.2),
        (y0 + 0.4, topz(y0) - deep + 0.6),
        (D - deep, topz(D) - deep + 0.6),
        (D - deep, topz(D) - deep + 1.2),
    ]
    out.append(geo.prism("deep", f, "x", -wide / 2 + BAR, wide / 2 - BAR, m["void"]))
    e = 1.4
    rib = [
        (y0 - 1, topz(y0 - 1)),
        (y0 - 1, topz(y0) - t),
        (D - t, topz(D) - t),
        (D - t, z1 - 1),
        (D, z1 - 1),
        (D, topz(D) - e),
        (D - e, topz(D)),
    ]
    for i in range(1, COLS):
        x = -wide / 2 + BAR / 2 + i * PITCH
        out.append(geo.prism("rib", rib, "x", x - BAR / 2, x + BAR / 2, mat))
    a = math.degrees(math.atan2(TOP_R - TOP_C, D - CREASE))
    for i in range(20):
        y = y0 + 6 + 7.4 * i
        bar = geo.box("bar", (wide - 2 * BAR, 4.0, 2.0), (0, y, topz(y) - 3.9), mat, 0)
        geo.move(bar, (0, 0, 0), (a, 0, 0), (0, y, topz(y)))
        out.append(bar)
    for i in range(5):
        out.append(geo.box("bar", (wide - 2 * BAR, 2.0, 3.5), (0, D - 2.9, z1 + 7.4 * i + 3.6), mat, 0))
    for i in range(13, 16):  # three blind columns left of the middle, seen from behind right of it
        x = -(-wide / 2 + BAR + (i + 0.5) * PITCH - BAR / 2)
        out.append(geo.box("blind", (PITCH - BAR + 0.4, 1.2, 36), (x, D - 2.4, z1), mat, 0))
    return out


def rear(m, arts, back):
    y, left, up = D + 0.06, (-1, 0, 0), (0, 0, 1)
    r, asp = arts["dell"]
    out = [geo.decal("d_dell", 44.5, 44.5 / asp, (0, y, 298.5), left, up, m["decal"], r)]
    # the label has round corners and lies in a square-cornered recess of the case
    geo.cut(back, [geo.box("c", (142, 4, 75.4), (0, D + 1.4, 244 - 37.7), None, 0)], m["mon"])
    out.append(rounded(m, arts, "rating", 140, 73, 3.5, (0, D - 0.55, 244), left, up))
    # mains inlet and the cord's relief: not in any photo
    ob = geo.loft("iec", [geo.xz(ports.at(q, 84, 132), yy) for q, yy in ((ports.iec_outline(31, 24, 6), y - 0.5), (ports.iec_outline(31, 24, 6), y + 0.8), (ports.iec_outline(24.4, 17.4, 5), y + 0.8), (ports.iec_outline(24.4, 17.4, 5), y + 0.3))], m["dark"], False, True)  # fmt: skip
    out.append(ob)
    for dx, dz in ((-7, 2.0), (7, 2.0), (0, -2.0)):
        out.append(geo.box("blade", (2.0, 1.2, 4.0), (84 + dx, y + 0.7, 132 + dz - 2), m["steelp"], 0))
    out.append(
        ports.grip(
            "mrelief",
            [(17, 17, 8, D - 1), (16, 16, 8, D + 3), *ports.relief(12.5, D + 3, D + 24, 4, 9.5)],
            m["cable"],
            EXIT[0],
            EXIT[2],
        )
    )
    return out


def button(m, x, z, r, y, ring=0.9):
    """Round push button standing in a dark ring."""
    out = [geo.cylinder("bring", r + ring, y - 0.15, y + 1, "y", m["groove"], (x, z), 20)]
    n = 20
    loops = [
        geo.xz(ports.circle(q, n, x, z), yy)
        for q, yy in ((r, y + 0.5), (r, y - 1.2), (r - 0.5, y - 1.7), (r * 0.5, y - 1.95))
    ]
    b = geo.loft("btn", loops, m["mon"], False, True)
    if b.data.polygons[-1].normal.y > 0:
        b.data.flip_normals()
    geo.shade(b, math.radians(40))
    return [*out, b]


def pod(m, arts):
    """Control strip under the front, swivel neck and base."""
    mat, y = m["mon"], 12.0
    prof = [
        (y, Z0 + 2),
        (y, 45.5),
        (y - 1.6, 44.6),
        (y - 2.4, 43),
        (y + 1.5, 35.5),
        (y + 5, 34),
        (212, 34),
        (232, 48),
        (232, Z0 + 12),
        (y, Z0 + 12),
    ]
    out = [geo.prism("pod", prof, "x", -138, 142, mat, 1.6, 2)]
    for x, n in zip((-84.7, -67.3, -49.7, -32.0, -14.0), ("menu", "ok", "minus", "plus", "enter"), strict=True):
        out += button(m, x, 54, 4.0, y)
        out.append(geo.decal("d_o" + n, 5.6, 5.6, (x, y - 2.0, 54), (1, 0, 0), (0, 0, 1), m["decal"], arts["o" + n][0]))
    out += live.tag("lamp_monitor", geo.cylinder("lamp", 1.5, y - 0.4, y + 1, "y", m["dark"], (88.4, 54.5), 12))
    out += button(m, 106.6, 54, 9.3, y - 0.6, 0.7)
    out.append(geo.decal("d_pow", 11, 11, (106.6, y - 2.62, 54), (1, 0, 0), (0, 0, 1), m["decal"], arts["bigpower"][0]))
    r, asp = arts["dell"]
    out.append(geo.decal("d_dell", 31, 31 / asp, (0, -0.08, 85.5), (1, 0, 0), (0, 0, 1), m["decal"], r))

    def ring(q, z, n=44):
        return [
            geo.Vector((q * math.cos(2 * math.pi * i / n), 131 + q * math.sin(2 * math.pi * i / n), z))
            for i in range(n)
        ]

    b = geo.loft(
        "mbase",
        [
            ring(112, 0),
            ring(114, 1.5),
            ring(114, 6),
            ring(112.5, 8.5),
            ring(104, 11.5),
            ring(80, 17),
            ring(76, 20),
            ring(76, 36),
        ],
        mat,
        True,
        False,
    )
    geo.shade(b, math.radians(28))
    return [*out, b]


def slits(m):
    """Low side vents, seen as dark lines behind the step."""
    out = []
    for s in (-1, 1):
        for i in range(5):
            z = 104 + 7.0 * i
            pts = [geo.Vector((s * (177.4 - 0.029 * (y - 136)), y, z)) for y in (150, 178, 206, 234)]
            q = geo.tube("slit", pts, 1.15, m["void"], 4, 1)
            out.append(q)
    return out


def monitor(m, arts):
    f = front(m)
    parts = shell(m)
    parts += grille(m, parts[2]) + rear(m, arts, parts[2]) + pod(m, arts) + slits(m)
    glass, rim = geo.crt_face(GW + 1, GH + 1, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 14, VERT, 3.0)
    return [f, *parts, rim], glass


def far(mat):
    zc = Z0 + H / 2

    def f(w, z0, z1, y):
        return geo.xz(geo.rrect(w, z1 - z0, 9, 1, 0, (z0 + z1) / 2), y)

    top = Z0 + H
    out = [
        geo.loft(
            "f",
            [
                f(W - 6, Z0 + 3, top - 3, 5.5),
                f(W, Z0, top, 11),
                f(W, Z0, top, STEP),
                f(362, 80, 385, STEP + 2),
                f(348, 80, TOP_C, CREASE),
                f(292, 104, TOP_R, D),
            ],
            mat,
        )
    ]
    hole = geo.hull("s", [(-172, -9, zc - 129), (172, -9, zc - 129), (172, -9, zc + 132), (-172, -9, zc + 132)],
                    [(-163, 26, CZ - 121), (163, 26, CZ - 121), (163, 26, CZ + 121), (-163, 26, CZ + 121)], None)  # fmt: skip
    geo.cut(out[0], [hole], mat)
    out.append(geo.box("f", (246, 160, 18), (0, 171, 373), mat, 0))
    out.append(geo.box("f", (280, 214, 50), (2, 119, 32), mat, 0))
    out.append(geo.cylinder("f", 114, 0, 10, "z", mat, (0, 131), 12))
    out.append(geo.cylinder("f", 78, 8, 36, "z", mat, (0, 131), 8))
    return out


__all__ = ["far", "monitor"]
