"""FM TOWNS Model 2F, the rear: expansion slots, the zinc connector plate, sound sockets, fan louvre and mains sockets.

Same local frame as fmtowns_tower. Positions are written in u, the viewer's right when standing behind, so x = -u.
"""

import math

import geo
import ports

from machines import fmtowns_tower as tw
from machines.fmtowns_tower import D, dec

DEEP = 8.0  # the steel lies this far behind the plastic
ZINC = D - DEEP
RGB, FDD, PRN, COM, SCSI = (25.5, 241.2), (48.4, 261.7), (51.0, 200.6), (48.8, 139.8), (50.3, 68.0)
OUTLET = (0.4, 25.0)
CORD = (25.6, 28.4)  # x, z of the fixed mains cord, above the earth screw
A1 = [(14.3, 216), (36.8, 216), (36.8, 173), (62.4, 173), (62.7, 290.4), (37.7, 290.4), (37.7, 268.8), (14.3, 268.8)]
A2 = [(36.8, 110), (62.2, 110), (62.2, 170), (36.8, 170)]
A3 = [(36.8, 17), (62.0, 17), (62.0, 107), (36.8, 107)]
SLOTS = [(-63.3, 155), (9.3, 155), (9.3, 300.8), (-63.3, 300.8)]


def mirror(pts):
    return [(-u, z) for u, z in pts]


def quarter(objs, x, z, turn=90):
    """Stand a connector made lying at (0, 0) upright at (x, z): the long side of its D comes to the left seen from behind, with turn=-90 to the right."""
    return [geo.move(o, (x, 0, z), (0, turn, 0)) for o in objs]


def wedge(name, pts, y0, y1, mat, spread=1.4):
    """Sloping lining of a hole in the plastic: wider at the outer face."""
    cx, cz = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2, (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    outer = [(x + math.copysign(spread, x - cx), z + math.copysign(spread, z - cz)) for x, z in pts]
    return tw.flip(geo.loft(name, [geo.xz(outer, y1), geo.xz(pts, y1 - 2.2), geo.xz(pts, y0)], mat, False, False))


def slots(m, arts):
    out = []
    for i, (u0, u1, raised) in enumerate(((-59.9, -38.4, 0), (-36.0, -17.9, 1), (-15.7, 8.7, 0))):
        c, w = -(u0 + u1) / 2, u1 - u0
        if raised:
            out.append(geo.box("slotplate", (w, 1.2, 145), (c, ZINC - 2.2, 155.5), m["zinc"], 0.3, 1))
            out.append(geo.box("slotplate", (w + 3.6, 5.0, 119), (c, ZINC + 1.0, 167), m["zinc"], 0.7, 2))
        else:
            out.append(geo.box("slotplate", (w, 3.0, 145), (c, ZINC - 0.9, 155.5), m["zinc"], 0.4, 1))
        y = ZINC + (-1.6 if raised else 0.6)
        for z in (293.0, 159.4):
            out += ports.screw(m, arts, c, z, y, 3.3, 2.0, "white", 10)
        out.append(dec(m, arts, "e_" + "321"[i], (c, D + 0.05, 306.0), (-1, 0, 0)))
    # earth springs: a strip with notches along the outer plate, bright tabs between the other two
    flat = lambda n, u, w, z, h, y, mat: geo.face(n, [(-u + a * w / 2, y, z + b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 1, 0), m[mat])  # noqa: E731
    out.append(geo.box("springstrip", (3.4, 3.4, 145), (61.6, ZINC - 0.9, 155.5), m["zinc"], 0))
    for i in range(13):
        out.append(flat("notch", -61.4, 3.4, 166 + 10.3 * i, 1.7, ZINC + 0.9, "black"))
    for i in range(12):
        out.append(flat("tab", -15.5, 2.6, 170 + 10.3 * i, 7.0, ZINC + 3.6, "white"))
    return out


def rgb(m, arts):
    x, z = -RGB[0], RGB[1]
    return quarter(ports.dsub(m, arts, 15, 0, 0, ZINC, "da15"), x, z)


def com(m, arts):
    return quarter(ports.dsub(m, arts, 25, 0, 0, ZINC, "db25"), -COM[0], COM[1], -90)


def bail(m, x, z, w=7.0, h=13.0, out=11.0):
    """Sprung wire clip of a ribbon connector: an angular diamond that hangs down from its hinge at height z."""
    y = lambda q: ZINC + q  # noqa: E731
    pts = [(x - 2.2, y(1), z), (x - 2.4, y(out - 3), z - 1.5), (x - w, y(out), z - h * 0.45), (x - w + 0.5, y(out), z - h * 0.55), (x - 1, y(out + 1), z - h),
           (x + 1, y(out + 1), z - h), (x + w - 0.5, y(out), z - h * 0.55), (x + w, y(out), z - h * 0.45), (x + 2.4, y(out - 3), z - 1.5), (x + 2.2, y(1), z)]  # fmt: skip
    return geo.tube("bail", pts, 0.6, m["steel"], 5, 1)


def printer(m, arts):
    """24-way ribbon connector with wire clips."""
    w, h = 35.0, 9.2
    o = lambda g: ports.dshape(w + 2 * g, h + 2 * g, 2.0 + g)  # noqa: E731
    shell = ports.turned("prn", [(o(3.2), ZINC), (o(1.4), ZINC + 1.4), (o(1.4), ZINC + 9.5), (o(0.5), ZINC + 9.5), (o(0), ZINC + 8.8)], m["steel"])
    face = ports.plate("prnface", o(0), 0, 0, ZINC + 8.8, m["plate"], arts["printer"][0], (35.2, 9.4))
    x, z = -PRN[0], PRN[1]
    lugs = [geo.box("prnlug", (7, 5, 48), (x, ZINC + 2.4, z - 24), m["steel"], 0.6, 1)]
    return [*quarter([shell, face], x, z, -90), bail(m, x, z + 23.6), bail(m, x, z - 20.4, h=11.0, out=9.0), *lugs]


def fdd(m, arts):
    """External diskette connector: a flat steel plate with a sharp-cornered black D nearly flush in it, two rows of
    contacts, a screw above and below, all inside a steel latch frame whose ends are pairs of hooks."""
    x, z = -FDD[0], FDD[1]
    top = ZINC + 6.0
    o = lambda g: ports.dshape(36 + 2 * g, 7.5 + 2 * g, 0.8 + g)  # noqa: E731
    lip = ports.turned("fddlip", [(o(0.7), top - 0.1), (o(0.5), top + 0.5), (o(0), top + 0.5), (o(0), top + 0.15)], m["steel"])
    face = ports.plate("fddface", o(0), 0, 0, top + 0.2, m["plate"], arts["fdd"][0], (36.2, 7.7))
    out = [*quarter([lip, face], x, z, -90), geo.box("fddplate", (12.6, 6, 53), (x, ZINC + 3.0, z - 26.5), m["steel"], 0.3, 1)]
    for s in (-1, 1):
        out += ports.screw(m, arts, x, z + s * 22.8, top, 1.9, 1.0, "white", 10)
        out.append(geo.box("rail", (1.1, 9.5, 55), (x + s * 7.6, ZINC + 4.75, z - 27.5), m["steel"], 0.2, 1))
        for q in (-1, 1):
            out.append(geo.box("hook", (6.0, 2.2, 2.4), (x + q * 5.1, ZINC + 8.4, z + s * 26.2 - 1.2), m["steel"], 0.4, 1))
    return out


def scsi(m, arts):
    """The terminator block sits on the SCSI socket; clips at its head."""
    x = -SCSI[0]
    y = lambda q: ZINC + q  # noqa: E731
    out = [geo.box("term", (19.4, 26, 65), (x, y(17), 29.5), m["gsteel"], 1.0, 2), geo.box("termhead", (18.0, 20, 12.5), (x, y(12), 93), m["gsteel"], 0.8, 1),
           geo.box("termrim", (20.4, 5, 1.6), (x, y(28.4), 91.4), m["gsteel"], 0.4, 1), geo.box("termnose", (12, 8, 70), (x, y(3.4), 31), m["steel"], 0.6, 1)]  # fmt: skip
    out += [bail(m, x, 105.5, 6.4, 8.0, 14.0)]
    out.append(dec(m, arts, "e_D40L-7001-0001", (x, y(30.05), 61.5), (0, 0, 1), (1, 0, 0)))
    return out


def sound(m, arts):
    out = []
    for z, c in ((57.9, "cream"), (42.2, "red"), (27.2, "cream"), (12.4, "red")):
        st = [(4.0, -7), (4.0, 0.2), (3.5, 0.7), (2.0, 0.7), (1.9, 0.2), (1.9, -4)]
        ring = [(5.4, -7), (5.4, -2.2), (4.7, -1.8), (4.1, -1.8)]
        out.append(ports.turned("rca", [(ports.circle(r, 14), D + y) for r, y in ring], m["gsteel"], -25.2, z))
        out.append(ports.turned("rcashell", [(ports.circle(r, 12), D + y) for r, y in st], m[c], -25.2, z))
        out.append(ports.plate("rcahole", ports.circle(2.0, 10), -25.2, z, D - 3.6, m["void"]))
    return out


def mains(m, arts):
    """Outlet for the monitor and the fixed cord beside it, both behind one opening."""
    x, z = -OUTLET[0], OUTLET[1]
    block = geo.box("outlet", (27, 14, 27.4), (x, D - 10.4, z - 13.7), m["black"], 0.8, 1)
    pins = [geo.box("t", (2.0, 12, h), (x + dx, D - 5, z - h / 2 + 1.5), None, 0) for dx, h in ((-6.3, 7.4), (6.3, 8.6))]
    earth = geo.cylinder("t", 2.5, D - 12, D + 2, "y", None, (x, z - 7.6), 12)
    geo.cut(block, [*pins, earth], m["void"])
    grommet = ports.grip("grommet", [(14, 17, 2, D - 9), (14, 17, 2, D - 1), (12, 13, 5, D + 1.5), *ports.relief(10.5, D + 1.6, D + 25, 3, 8.6)], m["black"], *CORD)
    sheet = geo.box("cordplate", (23.6, 1, 30), (24.8, D - 8.4, 9), m["zinc"], 0)
    stud = ports.screw(m, arts, 23.8, 14.4, D - 7.9, 3.2, 2.2, "steel", 12)
    return [block, grommet, sheet, *stud, dec(m, arts, "e_earth", (43.6, D + 0.05, 14.2), (-1, 0, 0), w=5), dec(m, arts, "e_AC100V 5A", (47.8, D + 0.05, 32.4), (-1, 0, 0))]


def rear(m, arts, ob):
    """Cuts the rear moulding `ob` and returns everything mounted in it."""
    # openings in the moulding, one call each group so that cutters never touch
    hole = lambda pts: geo.prism("t", mirror(pts), "y", D - 14, D + 5, None)  # noqa: E731
    vents = []
    rows = [(139.0, -55.2, 2.3)] + [(131.9 - 7.09 * i, -66.7, 13.7) for i in range(9)] + [(68.2, -52.0, 2.3)]
    for z, u0, u1 in rows:
        for a, b in ((u0, -28.1), (-24.6, u1)):
            vents.append(geo.prism("t", geo.rrect(b - a, 3.6, 1.7, 2, -(a + b) / 2, z), "y", D - 9, D + 5, None))
    round_holes = [geo.cylinder("t", 6.4, D - 9, D + 5, "y", None, (-25.2, z), 20) for z in (57.9, 42.2, 27.2, 12.4)]
    mainshole = geo.box("t", (46.0, 30, 28.8), (12.2, D, 9.7), None, 0)
    geo.cut(ob, [hole(SLOTS), hole(A1), hole(A2), hole(A3), *vents, *round_holes, mainshole], m["dark"])
    p = [wedge("rim", mirror(q)[::-1], ZINC, D + 0.02, m["body"], 0.9) for q in (A1, A2, A3)]
    p.append(wedge("rim", mirror(SLOTS)[::-1], ZINC - 4, D + 0.02, m["body"], 0.8))
    p.append(geo.box("zincplate", (52, 1.2, 282), (-39.4, ZINC - 0.6, 14), m["zinc"], 0))
    p.append(geo.box("slotback", (75, 1, 149), (27, ZINC - 4.4, 153.6), m["black"], 0))
    p.append(geo.box("fanback", (86, 1, 82), (26.6, D - 13, 64), m["void"], 0))
    p.append(geo.cylinder("fanhub", 19, D - 13, D - 8, "y", m["chassis"], (26.3, 104), 24, 0.6))
    for i in range(7):  # blades catch a little light through the louvre
        blade = geo.box("fanblade", (13, 0.8, 18), (26.3, D - 9.4, 122), m["dark"], 0)
        p.append(geo.move(blade, rot=(0, 360 / 7 * i, 0), about=(26.3, 0, 104)))
    p.append(geo.box("jackback", (15, 1, 62), (-25.2, D - 7.5, 5), m["black"], 0))
    p.append(geo.box("mainsback", (60, 1, 34), (20, D - 15, 6), m["void"], 0))
    p += slots(m, arts) + rgb(m, arts) + com(m, arts) + printer(m, arts) + fdd(m, arts) + scsi(m, arts) + sound(m, arts) + mains(m, arts)
    p.append(geo.box("fill_rear", (140, 1, 280), (0, 372, 16), m["void"], 0))
    lab = lambda n, u, z, up=0: dec(m, arts, n, (-u, D + 0.06, z), (-1, 0, 0))  # noqa: E731
    p += [lab("export", 41.1, 305.2), lab("approval", -52.3, 53.4), lab("rating", -13.4, 53.4)]
    p += [lab("e_ANALOG", 25.0, 277.5), lab("e_RGB", 27.4, 273.2), lab("e_EXT-FDD", 49.6, 294.4), lab("e_PRINTER", 24.5, 200.6), lab("e_RS-232C", 24.3, 141.9), lab("e_SCSI", 25, 94.4)]
    p += [lab("e_AUDIO", 25.3, 73.9), lab("e_IN", 25.3, 69.8), lab("e_OUT", 25.3, 35.0), lab("e_L", 16.6, 57.9), lab("e_R", 16.6, 42.2), lab("e_L", 16.6, 27.2), lab("e_R", 16.6, 12.4)]
    return p
