"""IBM 5160 system unit: front moulding, sheet cover, base, drive fronts.

Local frame: x 0 in the middle, y 0 at the foot of the front, z 0 the desk. `zc` in the notes is the
height above the lower edge of the cover, `u` the distance from the left edge of a face as photographed.
Sizes and sources: ibm5160.sources.md.
"""

import math

import geo
from commodore import plate

from machines import ibm5160_live as live

W, D, H = 500.0, 410.0, 142.0
Z0, SEAM, T = 9.0, 38.0, 2.5  # lower edge of the case, joint behind the front moulding, plastic wall
LEAN = 21.0 / 133.0
U0 = -W / 2
FD, HD = (U0 + 160.5, 34.2, 36.6), (U0 + 316.5, 34.2, 36.6)  # lower left corners of the two drive fronts


def lean(z):
    return max(0.0, z - Z0) * LEAN


def outline(w, h, r, seg=5, z0=Z0):
    return geo.rrect(w, h, r, seg, 0, z0 + h / 2)


def bezel(m, arts):
    """Front moulding: a tray open to the rear, with its slots and the drive opening through it."""
    h = H - Z0 + 1.0

    def lp(i, y, lead=True, r=11.0):
        return [
            geo.Vector((x, (lean(z) if lead else 0) + y, z))
            for x, z in outline(W - 2 * i, h - 2 * i, max(r - i, 1), 5, Z0 - 0.5 + i)
        ]

    loops = [lp(i, a) for i, a in geo.edge_arc(4.5, 4)]
    loops += [lp(0, SEAM - 0.5, False), lp(0.5, SEAM, False), lp(T, SEAM, False), lp(T, T), lp(T + 3, T)]
    ob = geo.loft("bezel", loops, m["cream"])
    slots = [
        geo.prism("s", geo.rrect(3.0, 37.5, 1.49, 3, U0 + 19.5 + 7.606 * i, Z0 + 41.7), "y", -5, 22, None)
        for i in range(17)
    ]
    geo.cut(ob, slots, m["cream"])
    # the funnel round the drives is a sleeve set in a hole of the same outline
    x0, x1, z0, z1 = U0 + 158, U0 + 478, Z0 + 15.6, Z0 + 118.4

    def ring(g, y, k, lead, r=6.0):
        """k 0 at the face, 1 at the drives; g grows the outline."""
        a, b = x0 + 3 * k - g, x1 - 7 * k + g
        c, d = z0 + 11.4 * k - g, z1 - 4.2 * k + g
        return [
            geo.Vector((x, y + (lean(z) if lead else 0), z))
            for x, z in geo.rrect(b - a, d - c, max(r - 4 * k + g, 0.8), 4, (a + b) / 2, (c + d) / 2)
        ]

    hole = geo.loft("s", [ring(1.0, -8, 0, True), ring(1.0, 8, 0, True)], None)
    geo.cut(ob, [hole], m["cream"])
    lip = [ring(1.0, 0.02, 0, True), ring(0.55, 0.12, 0, True), ring(0.15, 0.5, 0, True), ring(0, 1.1, 0.02, True),
           ring(0, 33.5, 1, False), ring(2.0, 33.5, 1, False), ring(2.0, 4, 0.1, True), ring(1.0, 3, 0, True)]  # fmt: skip
    sleeve = geo.loft("funnel", lip, m["cream"], False, False, True)
    geo.shade(sleeve, math.radians(24))
    up = geo.Vector((0, LEAN, 1)).normalized()
    n = geo.Vector((0, -up.z, up.y))
    zb = Z0 + 84.5
    at = geo.Vector((U0 + 39, lean(zb), zb))
    seat = geo.box("seat", (27.2, 1.4, 28.2), (0, 0, -14.1), m["cream"], 0.5, 2)
    geo.move(seat, at + n * -0.55, (-math.degrees(math.atan(LEAN)), 0, 0))
    return [ob, sleeve, seat, plate(m, arts, "bxt", 26, 27, at + n * 0.2, (1, 0, 0), up)]


def cover(m, arts):
    """Sheet cover: a wrap with 22 mm turned in underneath, notched for the power switch."""
    w, z0, z1 = 496.0, Z0, H - 0.6
    zc = (z0 + z1) / 2
    a = [(w / 2 - 24, z0), *geo.rrect(w, z1 - z0, 10, 6, 0, zc), (-w / 2 + 24, z0)]
    b = [(w / 2 - 24, z0 + 1), *geo.rrect(w - 2, z1 - z0 - 2, 9, 6, 0, zc), (-w / 2 + 24, z0 + 1)]
    ob = geo.prism("cover", a + b[::-1], "y", SEAM + 0.9, D, m["grey"])
    geo.cut(ob, [geo.box("s", (20, 80, 57.4), (w / 2, D - 55.2 + 40, Z0 + 21.4), None, 0)], m["grey"])
    neck = [
        geo.xz(outline(w - 2 * i, H - Z0 - 0.6 - 2 * i, 9, 5, Z0 + i), y)
        for i, y in ((1.6, SEAM - 0.6), (1.6, SEAM + 1.4))
    ]
    joint = geo.loft("joint", neck, m["dark"], False, False)
    rect = arts["perf"][0]
    strip = geo.decal("perf", 226, 16, (-w / 2 + 14, 200, z0 - 0.05), (0, -1, 0), (-1, 0, 0), m["decal"], rect)
    return [ob, joint, strip]


def base(m):
    """Base pan with its turned-up front lip, its openings and the four cork pads."""
    out = [geo.box("pan", (432, D - SEAM - 12, 1.2), (0, (D + SEAM) / 2, 3.2), m["black"], 0),
           geo.box("panlip", (432, 1.2, 10), (0, SEAM + 6.5, 3.2), m["black"], 0),
           geo.box("panrail", (1.2, D - SEAM - 12, 12), (-215.4, (D + SEAM) / 2, 3.2), m["black"], 0),
           geo.box("panrail", (1.2, D - SEAM - 12, 12), (215.4, (D + SEAM) / 2, 3.2), m["black"], 0)]  # fmt: skip
    for x, y in ((-172, 89), (162, 92), (-186, 366), (185, 368)):
        out.append(geo.cylinder("pad", 21, 0, 3.4, "z", m["cork"], (x, y), 28))
    # grommet of the round hole, and two slots with a tab of the power supply showing in each
    out += [geo.cylinder("grommet", 20, 2.2, 3.3, "z", m["black"], (68, 173), 24, 0.6),
            geo.cylinder("panhole", 14, 2.1, 2.3, "z", m["void"], (68, 173), 20)]  # fmt: skip
    for x in (70.6, 183):
        out += [
            geo.box("panslot", (34, 17, 0.4), (x, 272, 3.0), m["void"], 0),
            geo.box("pantab", (29, 8, 0.4), (x, 275, 2.9), m["bracket"], 0),
        ]
    return out


# --- drive fronts: origin at the lower left corner of the 149 x 85.5 face, which looks to -y -----


def diskette(m, arts):
    w, h = 149.0, 85.5
    k = m["drive"]
    ob = geo.box("fd", (w, 14, h), (w / 2, 7, 0), k, 1.6, 2)
    band = geo.prism(
        "band",
        [(0, 40.5), (0, 55.5), (-2.0, 55.2), (-2.0, 52.8), (-0.2, 51.4), (-0.2, 46.4), (-2.0, 44.4)],
        "x",
        0.4,
        w - 0.4,
        k,
    )
    geo.cut(ob, [geo.box("s", (136, 40, 4), (74, 0, 46.9), None, 0)], m["void"])
    geo.cut(band, [geo.box("s", (136, 40, 4), (74, 0, 46.9), None, 0)], m["void"])
    geo.cut(band, [geo.box("s", (40, 40, 59), (73.5, 0, 19), None, 0)], k)
    # finger well below, and above it the opening through the front that the load lever covers
    well = [(-11, 19), (11, 19), (11, 41.9), (18, 41.9), (18, 78), (-11, 78)]
    geo.cut(ob, [geo.prism("s", well, "x", 53.5, 93.5, None)], k)
    pocket = geo.prism("pocket", [(11, 42), (9.8, 42), (0.8, 19.4), (0.8, 18.8), (11, 18.8)], "x", 53.6, 93.4, k)
    out = [ob, band, pocket, *live.lever(m, arts), *live.room(m)]
    for x in (47.5, 101):
        out.append(geo.box("bail", (4, 1.4, 0.7), (x, 2, 48.8), m["steel"], 0))
    out += [
        geo.cylinder("ledgap", 4.1, -0.06, 1, "y", m["void"], (32.5, 26), 20),
        geo.cylinder("ledr", 3.6, -0.5, 1, "y", k, (32.5, 26), 20, 0.3),
        *live.mark("lamp_fd0", live.dome("led", 2.4, 32.5, 26, -1.0, m["led"])),
    ]
    return out + moulded(m, arts, 16.2, 72.2)


def moulded(m, arts, x, z):
    return [plate(m, arts, "fdlogo", 19.5, 8.5, (x, -0.06, z))]


def fixed_disk(m, arts):
    """Smooth black front; a row of openings with three slits each, the lamp in the second one."""
    w, h = 149.0, 85.5
    k = m["drive"]
    ob = geo.box("hd", (w, 14, h), (w / 2, 7, 0), k, 1.6, 2)
    z0, z1 = 18.4, 24.4
    edges = [4.2, 26.0, 36.0, *(36 + (143.6 - 36) * i / 10 for i in range(1, 11))]
    cells = [
        geo.box("s", (b - a - 1.0, 24, z1 - z0), ((a + b) / 2, 0, z0), None, 0)
        for a, b in zip(edges, edges[1:], strict=False)
    ]
    geo.cut(ob, cells, m["void"])
    out = [ob]
    for i in (1, 2):
        out.append(geo.box("slat", (139.4, 3, 0.95), (73.9, 1.7, z0 - 0.47 + 2.0 * i), k, 0))
    out += [geo.box("ledb", (9.4, 4, z1 - z0 + 0.2), (31, 1.9, z0 - 0.1), k, 0.2, 1),
            geo.box("ledf", (7.6, 1.2, 4.4), (31, 0.2, 19.2), m["ledrim"], 0.3, 1),
            *live.mark("lamp_hd", geo.box("led", (6.6, 1.2, 3.4), (31, 0.0, 19.7), m["hdled"], 0.3, 1))]  # fmt: skip
    return out + moulded(m, arts, 17.5, 72.2)


def drives(m, arts):
    """Both drive fronts, standing upright behind the opening."""
    out = []
    for parts, at in ((diskette(m, arts), FD), (fixed_disk(m, arts), HD)):
        for p in parts:
            geo.move(p, at)
        out += parts
    # close behind the front slots, leaning with the face, so that the far bake reaches it
    a, b = (lean(27) + 4, 27), (lean(75) + 4, 75)
    out.append(geo.prism("fill_vents", [a, b, (b[0] + 1, b[1]), (a[0] + 1, a[1])], "x", U0 + 14, U0 + 147, m["void"]))
    out.append(live.recess(geo.box("fill_drives", (318, 10, 92), (U0 + 315.5, 46, 33), m["void"], 0), *FD))
    return out


def seam_cover(mat):
    """Far bake only: closes the gap behind the front moulding, too narrow for the far texture."""
    lps = [geo.xz(outline(W + 0.3, H - Z0 + 0.3, 10, 5), y) for y in (SEAM - 1.5, SEAM + 1.6)]
    return geo.loft("cover", lps, mat, False, False)


def vent_cover(face, half, dark):
    """Far bake only. The slots are about one pixel of the far texture wide and would come out thick
    and thin by chance: each becomes a narrow dark bar with half-dark flanks, on a closed face."""

    def bar(x0, x1, z0, z1, out, mat):
        pts = [[geo.Vector((x, lean(z) - out, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]]
        return geo.loft("cover", [*pts, [p + geo.Vector((0, 0.05, 0)) for p in pts[0]]], mat)

    a, b = Z0 + 41.7 - 18.75, Z0 + 41.7 + 18.75
    obs = [bar(U0 + 16, U0 + 145, a - 2, b + 2, 0.1, face)]
    for i in range(17):
        x = U0 + 19.5 + 7.606 * i
        obs += [bar(x - 2.05, x + 2.05, a, b, 0.2, half), bar(x - 0.65, x + 0.65, a, b, 0.3, dark)]
    return obs
