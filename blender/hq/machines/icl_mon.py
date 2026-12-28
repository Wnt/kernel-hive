"""ICL Alfaskop colour display with a 14-inch tube, the console display beside the ICL TeamServer Hi.

One photo of the front (Museum of Technology, Helsinki) gives everything one sees there; the glass of a 14-inch tube, 270 mm wide, gives
the scale. Depth, sides, vents and rear are ESTIMATE and kept plain (icl_mon.sources.md).
Head frame: x 0 in the middle, y 0 the front, z 0 the lower edge of the case. `place` adds the foot and puts its middle at the origin.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from geo import Vector
from parts import mark

from machines import icl_mon_art as print_art
from machines import paint, place
from machines.dim8100_live import tag
from machines.dl380g9_kit import block
from machines.ibm_live import gather

ABOUT = {"lamp_monitor": {"on": "#66e04a"}}
W, H = 363.0, 311.0
GLASS = (273.0, 209.0, 6.0)  # visible outline and its corner
CZ = H - 143.0
STEP = (305.0, 234.0, CZ - 1.0)  # inner frame: width, height, middle
TUBE_RADIUS, APEX = 580.0, 7.0  # glass of an early 14-inch tube
PICTURE = (256.0, 192.0)
STRIP = 28.0  # height of the control strip
DEEP = 372.0
STAND, FOOT_Y = 76.0, 122.0
BOOT = (62.0, DEEP - 1.0, 62.0)  # where the video lead leaves the rear


def art(a):
    return print_art.artwork(a)


def ring(w, h, r, cz, y, seg=4, n=8):
    return [Vector((x, y(x, z) if callable(y) else y, z)) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]


def glass(x, z):
    return geo.tube_y(x, z, CZ, APEX, TUBE_RADIUS)


def bezel(m, arts):
    """Front moulding: funnel to the glass, sunk inner frame, rounded edge, the control strip under a dark joint."""
    k, zm = m["case"], H / 2
    gw, gh, gr = GLASS
    sw, sh, sz = STEP
    loops = [ring(gw, gh, gr, CZ, lambda x, z: glass(x, z) + 3), ring(gw, gh, gr, CZ, lambda x, z: glass(x, z) - 0.4), ring(gw + 1.6, gh + 1.6, gr + 0.8, CZ, lambda x, z: glass(x, z) - 1.0),
             ring(gw + 9, gh + 8, 4, CZ, 2.6), ring(sw - 2.4, sh - 2.4, 3.6, sz, 2.2), ring(sw - 1.0, sh - 1.0, 3.6, sz, 2.6), ring(sw, sh, 4, sz, 0.8), ring(sw + 1.4, sh + 1.4, 4.6, sz, 0)]  # fmt: skip
    loops += [ring(W - 2 * i, H - 2 * i, 8.5 - i, zm, a) for i, a in geo.edge_arc(3.0, 4)]
    loops += [ring(W, H, 8.5, zm, 44), ring(W - 2, H - 2, 7.5, zm, 45), ring(W - 22, H - 22, 6, zm, 45)]
    ob = geo.loft("bezel", loops, k, False, False)
    geo.shade(ob, math.radians(26))
    if sum(p.area * p.normal.y for p in ob.data.polygons if p.center.y < 3) > 0:
        ob.data.flip_normals()
    out = [ob, block("joint", -W / 2 - 0.05, W / 2 + 0.05, -0.12, 30, STRIP - 0.7, STRIP + 0.7, m["dark"])]
    right, top = W / 2, H
    out.append(block("patch", right - 88, right - 28, -0.35, 1, top - 24.5, top - 3.6, m["patch"]))
    out.append(mark(m, arts, "mark", 13.2, (right - 73.5, -0.45, top - 14.6)))
    out.append(mark(m, arts, "name", 11.4, (-W / 2 + 46, -0.12, 14.4)))
    for sign, x in (("contrast", 43.0), ("bright", 80.0)):
        out.append(mark(m, arts, sign, 6.4 if sign == "contrast" else 7.6, (x, -0.12, 20.2)))
        out.append(mark(m, arts, "wedge", 15.4, (x + 16.4, -0.12, 11.6)))
        wheel = geo.cylinder("wheel", 26, STRIP - 3.6, STRIP - 0.9, "z", m["wheel"], (x + 14.6, 24.4), 40, 0.4)
        out.append(wheel)
        out.append(block("wheelslot", x + 3.4, x + 25.8, -0.16, 1, STRIP - 4.2, STRIP - 0.5, m["dark"]))
    x0, x1 = right - 48.4, right - 1.6
    out.append(block("knobgap", x0 - 0.8, x1 + 0.8, -0.14, 1, 4.0, STRIP - 0.6, m["dark"]))
    out.append(block("power", x0, x1, -1.6, 4, 4.8, STRIP - 1.4, m["teal"], 0.7, 2))
    out.append(mark(m, arts, "mains", 4.4, (x0 + 25.6, -1.72, STRIP - 7.0)))
    out += tag("lamp_monitor", block("lamp", right - 60.6, right - 57.8, -0.5, 1, 15.6, 21.4, m["lens"], 0.4, 1))
    return out


def body(m, arts):
    """Housing behind the front: a shoulder and a box that narrows to the rear, slots in its top, a plain rear. ESTIMATE."""
    k = m["case"]

    def sec(w, z0, z1, r, y):
        return [Vector((x, y, z)) for x, z in geo.rrect_n(w, z1 - z0, r, 4, 1, 0, (z0 + z1) / 2)]

    loops = [
        sec(W - 16, 8, H - 8, 10, 44),
        sec(W - 18, 9, H - 9, 14, 150),
        sec(W - 30, 12, H - 17, 22, 168),
        sec(250, 26, 262, 16, DEEP - 4),
        sec(247, 27.5, 260.5, 15, DEEP - 1),
        sec(240, 31, 257, 13, DEEP),
    ]
    ob = geo.loft("housing", loops, k, False, True)
    slots = []
    for i in range(16):  # slots across the top, over the tube's neck, cut to the slope
        y = 196 + 9.5 * i
        z = H - 17 - (y - 168) * (H - 17 - 262) / (DEEP - 4 - 168)
        slots.append(geo.box("c", (150 - i * 2.2, 4.0, 16), (0, y, z - 7), None, 0))
    for i in range(9):  # and upright ones in the rear
        slots.append(geo.box("c", (4.2, 14, 46), (-96 + 9.5 * i, DEEP, 196), None, 0))
        slots.append(geo.box("c", (4.2, 14, 46), (96 - 9.5 * i, DEEP, 196), None, 0))
    geo.cut(ob, slots, m["void"])
    geo.shade(ob, math.radians(30))
    out = [ob]
    x, z = -58.0, 62.0
    out.append(geo.box("inletframe", (52, 3, 30), (x, DEEP - 1.2, z - 15), m["dark"], 0.8, 1))
    well = geo.prism(
        "inletwell",
        [(a + x, b + z) for a, b in ports.iec_outline(24.4, 16.6, 4)],
        "y",
        DEEP + 0.3,
        DEEP + 0.4,
        m["void"],
    )
    out += [
        well,
        *[
            geo.box("blade", (2.0, 0.8, 4.0), (x + dx, DEEP + 0.6, z + dz - 2), m["steel"], 0)
            for dx, dz in ((-7, 2), (7, 2), (0, -2.5))
        ],
    ]
    bx, by, bz = BOOT
    out.append(
        ports.grip(
            "boot",
            [(22, 18, 4, by - 2), (21, 17, 4, by + 5), (14, 13, 5, by + 7), *ports.relief(12, by + 7.2, by + 27, 4, 9)],
            m["cord"],
            bx,
            bz,
        )
    )
    for sx in (-104, 104):
        for sz in (46, 240):
            out.append(geo.cylinder("screwwell", 5, DEEP - 6, DEEP + 0.12, "y", m["dark"], (sx, sz), 16, 0))
            out.append(
                geo.decal("d_cross", 5, 5, (sx, DEEP + 0.2, sz), (-1, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0])
            )
    return out


def stand(m, n=56):
    """Round foot, slightly domed, and the square neck with its two cheeks."""
    r = 145.0

    def lp(q, z):
        return [
            Vector((q * math.cos(a), FOOT_Y + q * math.sin(a), z - STAND))
            for a in (2 * math.pi * i / n for i in range(n))
        ]

    foot = geo.loft(
        "foot",
        [
            lp(r - 2, 0),
            lp(r, 1.5),
            lp(r, 10.5),
            lp(r - 1, 12.4),
            lp(r - 3, 13.2),
            lp(r * 0.72, 17),
            lp(r * 0.45, 19.5),
            lp(r * 0.2, 20),
        ],
        m["case"],
    )
    geo.shade(foot, math.radians(32))
    neck = geo.box("neck", (88, 96, STAND - 16), (0, FOOT_Y, 17.5 - STAND), m["case"], 2.5, 2)
    out = [foot, neck]
    for s in (-1, 1):
        out.append(geo.box("cheek", (3.4, 104, 30), (s * 46.2, FOOT_Y, 17.0 - STAND), m["case"], 1.2, 2))
    out.append(geo.box("cradle", (150, 130, 8), (0, FOOT_Y + 6, -4.0), m["case"], 2, 1))
    out += [
        geo.cylinder(
            "pad", 9, -STAND - 0.0, 1 - STAND, "z", m["rubber"], (112 * math.cos(a), FOOT_Y + 112 * math.sin(a)), 12, 0
        )
        for a in (0.8, 2.34, 3.94, 5.48)
    ]
    return out


def materials(a):
    m = {
        "case": pl.material("case", "#272834", 0.5, normal=0.3, grain=a),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/icl_mon_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/icl_mon_plates.png"),
        "screen": pl.material("screen", "#1b1d1c", 0.2),
        "tube": pl.material("tube", "#1b1d1c", 0.2),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.PAINT.items()}


def far(m):
    k = m["case"]
    f = [
        ring(GLASS[0], GLASS[1], 10, CZ, lambda x, z: glass(x, z) - 0.4, 2, 2),
        ring(STEP[0], STEP[1], 4, STEP[2], 2.2, 2, 2),
        ring(STEP[0] + 1, STEP[1] + 1, 4, STEP[2], 0, 2, 2),
        ring(W - 4, H - 4, 7, H / 2, 0, 2, 2),
        ring(W, H, 8, H / 2, 2, 2, 2),
        ring(W, H, 8, H / 2, 45, 2, 2),
    ]
    out = [geo.loft("f", f, k, False, False)]

    def sec(w, z0, z1, r, y):
        return [Vector((x, y, z)) for x, z in geo.rrect(w, z1 - z0, r, 2, 0, (z0 + z1) / 2)]

    out.append(
        geo.loft(
            "f",
            [
                sec(W, 0, H, 8, 45),
                sec(W - 16, 8, H - 8, 10, 45.2),
                sec(W - 18, 9, H - 9, 14, 150),
                sec(W - 30, 12, H - 17, 22, 168),
                sec(250, 26, 262, 16, DEEP - 2),
                sec(240, 31, 257, 13, DEEP),
            ],
            k,
            False,
            True,
        )
    )
    foot = [
        [
            Vector((q * math.cos(a), FOOT_Y + q * math.sin(a), z - STAND))
            for a in (2 * math.pi * i / 28 for i in range(28))
        ]
        for q, z in ((145, 0), (145, 11), (142, 13), (60, 19))
    ]
    out.append(geo.loft("f", foot, k, False, True))
    out.append(geo.box("f", (95, 100, STAND - 14), (0, FOOT_Y, 15 - STAND), k, 0))
    return out


def build(a, arts):
    m = materials(a)
    picture, edge = geo.crt_face(
        GLASS[0] + 8, GLASS[1] + 8, TUBE_RADIUS, APEX, CZ, PICTURE, m["screen"], m["tube"], corner=3.0
    )
    parts = [*bezel(m, arts), *body(m, arts), edge]
    base = stand(m)
    cbm.swatch([*parts, *base], arts["swatch"], m["plate"])
    to = (0, -FOOT_Y, STAND)
    place([*parts, *base, picture], to)
    groups = {"monitor": parts + base}
    return {
        "groups": groups, "controls": gather(groups, ABOUT, {}), "glass": picture, "ground": paint(m["case"]), "noao": (),
        "far_size": 1024, "ao_size": {"monitor": (2048, 2048)}, "far": lambda: place(far(m), to),
    }  # fmt: skip


__all__ = ["BOOT", "FOOT_Y", "STAND", "art", "build"]
