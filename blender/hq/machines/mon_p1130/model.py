"""hp p1130, a 21-inch flat-faced Trinitron display of 2001 (P4819A), beside the hp workstation c3700.

Front: one photo straightened with the four corners of the glass; the size of the glass is that of the sister tube in mon_gdm5411.
Outer size from HP's manual. Rear housing after the manual's angle drawing, its connectors after the sister display: ESTIMATE.
Head frame: x 0 in the middle, y 0 the front, z 0 the desk; `build` puts the middle of the foot at the origin.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from geo import Vector

from machines.mon_p1130 import art as print_art
from machines import paint, place
from machines.deskproen.kit import cling, tree
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

VIEW, PICTURE = (403.8, 302.2), (388.0, 291.0)
LOW, HIGH = 148.0, 450.2  # lower and upper edge of the glass
CZ = (LOW + HIGH) / 2
W, TOP = 248.5, 502.0
SEAM, DEEP = 80.0, 490.0
FOOT_Y = 205.0
VIDEO = (28.0, 446.0, 128.0)  # input 1, face of its plate in the head frame
ABOUT = {"lamp_monitor": {"on": "#63e04c", "amber": "#ffa31a"}}


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "mon": pl.material("mon", "#a9acb4", 0.4, 0.4, normal=0.12, grain=a),
        "back": pl.material("back", "#a6a8ac", 0.55, normal=0.35, grain=a),
        "stand": pl.material("stand", "#1d1e22", 0.4, normal=0.15, grain=a),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/p1130_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/p1130_print.png"),
        "screen": pl.material("screen", "#181a1a", 0.12),
        "tube": pl.material("tube", "#111213", 0.12),
    }
    for n, c in print_art.SWATCH.items():
        m[n] = pl.material(n, "#%02x%02x%02x" % c, 0.5)
    return m


def block(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def front(m):
    """Curved top band, two pillars, the lower panel between them, and the ring round the glass."""
    k, g = m["mon"], VIEW[0] / 2
    r = 27.0
    prof = [(SEAM, HIGH + 0.8), (0.8, HIGH + 0.8), (0.0, HIGH + 1.6), (0.0, 470.0)]
    prof += [(r - r * math.cos(t), TOP - r + r * math.sin(t)) for t in (math.pi / 2 * i / 8 for i in range(9))]
    band = geo.prism("band", [*prof, (SEAM, TOP)], "x", -W, W, k)
    geo.bevel(band, 3.0, 3, 50)
    out = [band]
    for s in (-1, 1):
        a, b = sorted((s * (g + 1.0), s * W))
        out.append(block("pillar", a, b, 0.6, SEAM, 93.0, HIGH, k, 2.4, 3))
        # inner wall beside the glass
        a, b = sorted((s * (g - 0.2), s * (g + 1.4)))
        out.append(block("jamb", a, b, 2.2, 14, LOW, HIGH + 1, m["dark"]))
    q = [(-g - 0.2, LOW - 1.0), (-213.0, 87.0), (213.0, 87.0), (g + 0.2, LOW - 1.0)]
    low = geo.prism("lowpanel", q, "y", -4.0, 40.0, k)
    geo.bevel(low, 1.6, 2, 40)
    out.append(low)
    out.append(block("sill", -g, g, 0.0, 14, LOW - 1.4, LOW, m["dark"]))
    out.append(block("sill", -g, g, 2.0, 14, HIGH, HIGH + 1.2, m["dark"]))
    out.append(block("gap", -W + 3, W - 3, 6.0, 9.0, HIGH - 4, HIGH + 3, m["dark"]))
    return out


def chin(m, arts):
    """Bowed strip below the panel with its row of buttons, lamp and power button."""
    k = m["mon"]
    n = 28
    pts = []
    for i in range(n + 1):
        x = -200 + 400 * i / n
        u = abs(x) / 200
        pts.append((x, 60.0 + 26.0 * max(0.0, (u - 0.38) / 0.62) ** 1.9))
    ob = geo.prism("chin", [*pts, (200, 87.6), (-200, 87.6)], "y", -1.0, 70.0, k)
    geo.bevel(ob, 1.4, 2, 50)
    out = [ob]
    y, z = -1.0, 74.6

    def lozenge(name, x0, x1, h, rad, y0, y1, mat, edge=0.5):
        c = (x0 + x1) / 2
        rings = [
            geo.xz(geo.rrect(x1 - x0 - 2 * e, h - 2 * e, rad - e, 5, c, z), q)
            for e, q in ((0, y0), (0, y1 + edge), (edge, y1))
        ]
        o = geo.loft(name, rings, mat, False, True)
        geo.shade(o, math.radians(40))
        return o

    out.append(lozenge("rim", -92.6, 53.0, 14.2, 7.0, y + 1, y - 1.1, m["buttonrim"], 0.9))
    out.append(lozenge("well", -90.6, 51.0, 10.6, 5.2, y, y - 1.16, m["dark"], 0.02))
    out.append(lozenge("bar", -69.4, -47.6, 9.4, 0.6, y, y - 1.7, k))
    marks = [(-90.0, -70.2, 4.7)] + [(-46.8 + 19.5 * i, -28.0 + 19.5 * i, 1.2 if i < 4 else 4.7) for i in range(5)]
    for a, b, rr in marks:
        out.append(lozenge("key", a, b, 9.4, rr, y, y - 2.6, k, 0.9))
    n = 28
    ring = [
        (9.4, y + 1),
        (9.4, y - 0.8),
        (8.7, y - 1.4),
        (8.1, y - 1.4),
        (8.1, y - 0.6),
        (7.5, y - 0.6),
        (7.5, y - 2.2),
        (6.7, y - 2.8),
        (3.0, y - 2.4),
        (0.3, y - 2.3),
    ]
    px, pz = 104.0, 76.4
    loops = [
        [Vector((px + r * math.cos(2 * math.pi * i / n), q, pz + r * math.sin(2 * math.pi * i / n))) for i in range(n)]
        for r, q in ring
    ]
    out.append(geo.loft("power", loops, m["button"], False, True))
    geo.shade(out[-1], math.radians(40))
    out += tag("lamp_monitor", block("lamp", 88.6, 94.2, y - 0.7, y + 1, 74.6, 78.0, m["lampoff"], 0.4, 1))
    for name_, w, x, zz, yy in (("signs", 96.0, -45.6, 65.0, y - 0.1), ("power", 8.4, px, pz, y - 2.62)):
        rect, asp = arts[name_]
        out.append(geo.decal("d_" + name_, w, w / asp, (x, yy, zz), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    for name_, w, x, zz, yy, mat in (
        ("tile", 22.4, 0.0, 470.0 + 0.4, -0.12, "print"),
        ("name", 29.0, 1.0, 124.0, -4.12, "decal"),
        ("trinitron", 28.6, 186.0, 125.4, -4.12, "decal"),
    ):
        rect, asp = arts[name_]
        out.append(geo.decal("p_" + name_, w, w / asp, (x, yy, zz), (1, 0, 0), (0, 0, 1), m[mat], rect))
    return out


# (y, half width, lower edge, upper edge, corner)
BODY = [(SEAM + 1.2, 244.0, 91.0, 499.0, 14), (SEAM + 1.2, 248.0, 88.0, 501.6, 16), (124.0, 246.0, 88.0, 500.6, 18), (168.0, 236.0, 96.0, 496.0, 26), (215.0, 224.0, 112.0, 484.0, 32), (270.0, 210.0, 134.0, 466.0, 34),
        (340.0, 194.0, 162.0, 443.0, 34), (410.0, 180.0, 190.0, 423.0, 34), (452.0, 171.0, 208.0, 410.0, 34), (474.0, 164.0, 219.0, 400.0, 32), (484.0, 157.0, 227.0, 392.0, 28), (488.5, 151.0, 233.0, 386.0, 24), (DEEP, 143.0, 241.0, 378.0, 18)]  # fmt: skip


def ring(y, w, z0, z1, r, seg=6, n=5):
    return [Vector((x, y, z)) for x, z in geo.rrect_n(2 * w, z1 - z0, [r] * 4, seg, n, 0, (z0 + z1) / 2)]


def back(m, arts):
    k = m["back"]
    ob = geo.loft("body", [ring(*q) for q in BODY], k, False, True)
    geo.shade(ob, math.radians(75))
    out = [
        ob,
        geo.loft(
            "seam",
            [ring(SEAM - 1, 246.5, 90.0, 500.0, 15), ring(SEAM + 3, 246.5, 90.0, 500.0, 15)],
            m["dark"],
            False,
            False,
        ),
    ]
    t = tree(ob)
    out.append(
        cling(t, m, arts, "venttop", 276.0, (0, 330, 700), (-1, 0, 0), (0, -1, 0), (0, 0, -1), 14, 6, 0.35, 74 * 1.7)
    )
    for s in (-1, 1):
        for y, z in ((300, 256), (262, 386)):
            out.append(
                cling(
                    t, m, arts, "ventside", 150.0, (s * 400, y, z), (0, s, 0), (0, 0, 1), (-s, 0, 0), 8, 6, 0.35, 74.0
                )
            )
    # lower box with the connectors, set back under the slope of the housing
    x, y1, z0, z1 = 118.0, VIDEO[1], 92.0, 214.0
    neck = block("neck", -x, x, 150, y1, z0, z1, k, 4.0, 3)
    geo.apply_mods(neck)
    geo.cut(neck, [block("c", 64.0, 92.0, y1 - 14, y1 + 5, 121.5, 142.5, None)], m["dark"])
    out.append(neck)
    return out + sockets(m, arts)


def sockets(m, arts):
    """Two 15-way video inputs and the mains inlet: places are an estimate."""
    x, y, z = VIDEO
    out = [geo.prism("plate", geo.rrect(96, 26, 1.5, 2, x - 24, z), "y", y - 0.5, y + 0.6, m["steel"])]
    for q in (x, x - 48.0):
        out += ports.dsub(m, arts, 9, q, z, y + 0.6, "vga", size=(16.9, 8.3, 24.99))
    ix, iz = 78.0, 132.0
    hole = ports.at(ports.iec_outline(24.2, 17.0, 5.2, 1.4), ix, iz)
    shell = block("inlet", ix - 15.5, ix + 15.5, y - 4, y + 2.0, iz - 12, iz + 12, m["black"], 1.0, 2)
    geo.cut(shell, [geo.prism("c", hole, "y", y - 10, y + 6, None)], m["black"])
    well = geo.loft("inletwell", [geo.xz(hole, y + 0.6), geo.xz(hole, y - 12)], m["dark"], False, True)
    return [*out, shell, well, *ports.blades(m, ix, iz, y + 0.4)]


def stand(m, light=False):
    k, n = m["stand"], 16 if light else 48
    prof = [(136, 0.0), (138.5, 1.6), (138.5, 5.0), (134, 8.4), (112, 17), (88, 28), (74, 40), (70, 52), (70, 96)]
    prof = prof[2::2] if light else prof
    loops = [
        [
            Vector((1.06 * r * math.cos(t), FOOT_Y + r * math.sin(t), z if i or not light else 0.0))
            for t in (2 * math.pi * j / n for j in range(n))
        ]
        for i, (r, z) in enumerate(prof)
    ]
    ob = geo.loft("foot", loops, k, True, False)
    geo.shade(ob, math.radians(35))
    return [ob]


def far(m):
    k = m["mon"]
    g = VIEW[0] / 2
    a = [Vector((x, 1.0, z)) for x, z in geo.rrect(2 * g, VIEW[1], 1, 1, 0, CZ)]
    b = [Vector((x, 0.0, z)) for x, z in geo.rrect(2 * W, TOP - 88, 6, 1, 0, (TOP + 88) / 2)]
    c = [Vector((x, SEAM, z)) for x, z in geo.rrect(2 * W, TOP - 88, 6, 1, 0, (TOP + 88) / 2)]
    rear = [
        [Vector((x, y, z)) for x, z in geo.rrect(2 * w, z1 - z0, r, 1, 0, (z0 + z1) / 2)]
        for y, w, z0, z1, r in (BODY[3], BODY[6], BODY[9], BODY[12])
    ]
    out = [geo.loft("f", [a, b, c, *rear], k, False, True)]
    out.append(geo.prism("f", [(-200, 86), (-110, 62), (110, 62), (200, 86)], "y", -1, 60, k))
    out.append(block("f", -118, 118, 150, VIDEO[1], 92, 214, m["back"]))
    return out + stand(m, True)


def build(a, arts):
    m = materials(a)
    glass, edge = geo.crt_face(VIEW[0], VIEW[1], None, 7.0, CZ, PICTURE, m["screen"], m["tube"], corner=0)
    parts = [*front(m), *chin(m, arts), *back(m, arts), edge]
    base = stand(m)
    cbm.swatch(parts, arts["swatch"], m["print"])
    to = (0, -FOOT_Y, 0)
    place([*parts, *base, glass], to)
    groups = {"monitor": parts, "stand": base}
    return {
        "groups": groups, "controls": gather(groups, ABOUT, {}), "glass": glass, "ground": paint(m["mon"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048), "stand": (1024, 1024)},
        "far": lambda: place(far(m), to),
    }  # fmt: skip
