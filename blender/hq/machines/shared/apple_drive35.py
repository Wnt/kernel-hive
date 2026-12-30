"""Apple 3.5 Drive A9M0106. `drive(m, arts)`: x = 0 the middle, y = 0 the front, z = 0 the desk.
`EXIT` is where its own lead leaves the rear. Artwork: `prints(put)`. The plug is apple_rgb_a2m6014.dsub_plug(19).
Materials used: case, decal, plate, steel and the plain colours of iigs_art.SWATCH. Sources and grades: iigs/sources.md.
"""

import math

import geo
from commodore import plate
from machines.iigs import rear as ports
from machines.iigs import art as ia
from parts import mark

W, D, H = 120.7, 209.6, 54.0
Z0, SEAM = 4.0, 36.6
EXIT = (-41.0, D + 15.5, 27.0)
CHAIN = (18.0, 16.6)


def drive(m, arts):
    k, p = m["case"], []

    def lp(i, z, r=3.0):
        return geo.xy(geo.rrect(W - 2 * i, D - 2 * i, max(0.5, r - 0.6 * i), 3, 0, D / 2), z)

    low = geo.loft("low", [lp(2.0, Z0), lp(0.7, Z0 + 0.5), lp(0, Z0 + 1.8), lp(0, SEAM - 0.7), lp(0.6, SEAM - 0.2)], k)
    top = geo.loft("top", [lp(0.6, SEAM + 0.4), lp(0, SEAM + 0.9), *[lp(i, H - v) for i, v in reversed(geo.edge_arc(2.6, 3))]], k)
    p.append(geo.loft("seam", [lp(1.6, SEAM - 1), lp(1.6, SEAM + 1.4)], m["void"], False, False))
    geo.cut(top, [geo.box("g", (2.2, 170, 3), ((i - 4.5) * 9.7, 113.5, H - 1.0), None, 0) for i in range(10)], m["groove"])
    runs = [(44, 176), (44, 176), (37, 163), (21, 203), (21, 203)]  # grooves underneath stop at feet, screws and label
    under = [((i - 4.5) * 9.7, *runs[min(i, 9 - i)]) for i in range(10)] + [(s * 24.25, 177, 203) for s in (-1, 1)]
    geo.cut(low, [geo.box("g", (2.2, b - a, 3), (x, (a + b) / 2, Z0 - 2), None, 0) for x, a, b in under], m["groove"])
    # disk slot between the shells, with a slanted lower lip
    slot = geo.prism("slot", [(-2, SEAM - 3.6), (3.2, SEAM - 1.6), (9, SEAM - 1.6), (9, SEAM + 1.4), (-2, SEAM + 1.4)], "x", -47, 46.4, None)
    geo.cut(low, [slot], k)
    geo.cut(top, [geo.box("slot", (93.4, 9, 1.8), (-0.3, 2.5, SEAM + 0.1), None, 0)], k)
    # simply open: no flap; dark inside, 34 mm deep. The eject key has a pocket to move in
    for ob, z, h in ((low, SEAM - 1.7, 3.0), (top, SEAM - 0.6, 2.6)):
        geo.cut(ob, [geo.box("well", (92.6, 31, h), (-0.3, 18.5, z), None, 0), geo.box("pocket", (11.4, 12, h + (2.2 if ob is low else -0.1)), (55.2, 4, z - (2.2 if ob is low else 0)), None, 0)], m["void"])
    p.append(geo.box("mouth", (94, 1, 5), (-0.3, 34.2, SEAM - 2.2), m["void"], 0))
    p.append(geo.box("tab", (6.2, 4, 5.8), (-50.4, 1.94, SEAM - 3.4), k, 0.3, 1))
    p.append(mark(m, arts, "drv_one", 3.4, (-50.4, -0.13, SEAM - 0.4)))
    p.append(geo.box("eject", (10.8, 7.6, 5.2), (55.2, 2.3, SEAM - 3.6), k, 0.9, 2))
    p.append(geo.cylinder("pinhole", 0.95, -1.56, -1.2, "y", m["void"], (55.0, SEAM - 1.0), 10))
    n = 8.8 / 0.725
    p.append(mark(m, arts, "apple", n, (-42.4, -0.07, 13.4)))
    # rear: second drive's socket in a stepped recess
    x, z = CHAIN
    geo.cut(low, [geo.prism("r", geo.rrect(63, 17.6, 3, 3, x, z), "y", D - 7, D + 5, None)], k)
    p.append(geo.box("rfloor", (58, 0.6, 15), (x, D - 6.8, z - 7.4), k, 0))
    p += ports.move(ports.socket(m, arts, 19, False, "case"), (x, D - 6.4, z))
    p.append(mark(m, arts, "drv_disk", 6.4, (x, D + 0.07, 29.6), (-1, 0, 0)))
    loop = geo.box("loop", (21, 13.5, 9), (-19.6, D + 6.2, SEAM - 9.2), k, 0.9, 2)
    geo.cut(loop, [geo.box("h", (14, 7, 20), (-19.6, D + 5.4, 15), None, 0)], k)
    p.append(loop)
    p.append(mark(m, arts, "drv_chain", 5.6, (-19.6, D + 13.02, SEAM - 4.6), (-1, 0, 0)))
    x, z = EXIT[0], EXIT[2]
    boot = [geo.xz(geo.rrect(a, b, r, 3, x, z), y) for a, b, r, y in ((18, 18.4, 5, D - 1), (18, 18.4, 5, D + 12), (15.6, 16, 5, D + 14), (12, 12.4, 5, D + 14.6))]
    p.append(geo.loft("boot", boot, m["lead"]))
    p += [low, top]
    for sx in (-1, 1):
        for y in (30.5, 190):
            p.append(geo.box("foot", (11, 23, 4.8), (sx * 38.8, y, 0), m["foot"], 0.8, 1))
    for sx, y in ((-24.25, 30), (24.25, 30), (-24.25, 170), (24.25, 170)):
        p.append(ports.disc("hole", 4, Z0 - 0.1, m["groove"], (sx, y), 16))
        p.append(ports.disc("screw", 3.0, Z0 - 0.2, m["steel"], (sx, y), 14))
        p += [geo.decal("cross", w, h, (sx, y, Z0 - 0.24), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)) for w, h in ((3.4, 0.7), (0.7, 3.4))]
    p.append(plate(m, arts, "drv_label", 108, 15, (0, 11, Z0 - 0.08), (-1, 0, 0), (0, 1, 0)))
    for o in (low, top):
        geo.shade(o, math.radians(28))
    return p


def label():
    """The strip along the front edge underneath, without the number."""
    a = ia.Label(108, 15, 10, (214, 212, 206))
    n = ia.NARROW
    a.apple(2, 2.0, 5.6)
    a.text(9, 4.6, "Apple\u00ae", 2.6, 9.6, ia.SERIF)
    a.text(12, 7.8, "3.5 Drive", 2.6, 13, ia.SERIF)
    a.text(12, 11.0, "Apple Computer, Inc.", 1.5, 16, n)
    a.text(12, 13.2, "Cupertino, California 95014", 1.5, 20, n)
    for x in (37, 68):
        a.d.line([(x * a.k, 1 * a.k), (x * a.k, 14 * a.k)], fill=a.ink, width=round(0.25 * a.k))
    for i, s in enumerate(("Certified to comply with the limits", "for a Class B computing device", "pursuant to Subpart J of Part 15", "of FCC Rules. See instructions if", "interference to radio reception", "is suspected.")):
        a.text(38.4, 2.6 + i * 1.7, s, 1.1, None, n)
    a.text(38.4, 13.4, "Model No. A9M0106", 1.3, 17, ia.NBOLD)
    a.box(69.4, 1.4, 98, 6.4)
    a.text(70.4, 5.4, "Made in Japan", 1.5, 11, n)
    a.text(69.6, 12.6, "Serial No.", 1.4, 8, n)
    a.box(101.6, 0.6, 107.4, 14.4, fill=(108, 108, 118))
    return a.done()


def prints(put):
    from machines.shared.apple_rgb_a2m6014 import framed

    put("drv_one", ia.printed("bar", 48, (70, 68, 72)))
    put("drv_disk", ia.icon("disk", 5.0, 0.4, fill=190))
    put("drv_chain", ia.icon("chain", 4.4, 0.45))
    put("drv_label", label())
    put("plug_disk", framed("disk"))


def far(m):
    return [geo.box("f", (W, D, H - Z0), (0, D / 2, Z0), m["case"], 1.5, 1)]
