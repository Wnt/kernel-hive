"""IBM PS/2 Model 77 system unit: front moulding, sheet cover, base, and the inserts behind the front.

Local frame: x 0 in the middle, y 0 the face of the front, z 0 the desk. `at(x, y)` turns a position
measured on the front (mm from its upper left corner, y down) into x and z. Sources: sources.md.
"""

import math

import geo

from machines.ibm5160 import art as ibm5160_art
from machines.ps2m77 import live
from ports import rounded as ports_round

W, D, H = 440.0, 394.0, 168.0
SEAM, T, SHEET = 19.0, 2.5, 0.7  # joint behind the front moulding, plastic wall, sheet metal
FOOT, FACE0, SKIRT = 5.0, 12.0, 16.0  # underside, lower edge of the face, lower edge of the sheet cover
HOOD0, HOOD1, PROUD = 17.0, 47.0, 9.0  # the projecting band: top, lower edge, how far that stands out
LEFT, RIGHT = (150.0, 301.5), (315.5, 424.5)  # the two openings
TOP, LOW = 15.0, 147.5


def at(x, y):
    return x - W / 2, H - y


def rect(x0, x1, y0, y1, r=0.8, seg=2):
    """Rounded rectangle from positions on the front."""
    (a, b), (c, d) = at(x0, y1), at(x1, y0)
    return geo.rrect(c - a, d - b, r, seg, (a + c) / 2, (b + d) / 2)


def hole(x0, x1, y0, y1, a, b, r=0.8, seg=2):
    return geo.prism("s", rect(x0, x1, y0, y1, r, seg), "y", a, b, None)


def outline(i, y, z0=FOOT, r=6.0):
    """Cross section of the case, i mm inside its outside."""
    h = H - z0
    return geo.xz(geo.rrect(W - 2 * i, h - 2 * i, max(r - i, 0.6), 5, 0, z0 + h / 2), y)


def bezel(m, arts):
    """Front moulding: a tray open to the rear with the two openings, the badge and the lock in it."""
    skin = m["cream"]
    r = 3.2
    loops = [outline(i, a, FACE0) for i, a in geo.edge_arc(r, 4)]
    loops += [outline(0, r + 5.5), outline(0, SEAM - 0.5), outline(0.5, SEAM), outline(T, SEAM), outline(T, 10.5), outline(T, T, FACE0)]
    ob = geo.loft("bezel", loops, skin)
    for a, b in (LEFT, RIGHT):
        geo.cut(ob, [hole(a, b, TOP, LOW, -9, 9, 1.2)], skin)
    lx, lz = at(48.5, 113)
    geo.cut(ob, [geo.cylinder("s", 12.4, -5, 6, "y", None, (lx, lz), 36)], skin)
    out = [ob]
    for a, b in (LEFT, RIGHT):  # the openings have a wall of their own
        rings = [geo.xz(rect(a - g, b + g, TOP - g, LOW + g, 1.2), y) for g, y in ((0, 0.25), (0, 8), (1.5, 8), (1.5, 0.25))]
        out.append(geo.loft("reveal", rings, skin, False, False, True))
    out += lock(m, lx, lz)
    out += pillar(m)
    for n, x, y, w, h in (("i_locked", 48, 91.5, 6.2, 8.6), ("i_unlocked", 68.5, 111, 8.7, 8.6)):
        cx, cz = at(x, y)
        out.append(geo.decal("d_" + n, w, h, (cx, -0.06, cz), (1, 0, 0), (0, 0, 1), m["decal"], arts[n][0]))
    neck = [geo.xz(geo.rrect(W - 5, H - 9, 4, 5, 0, 6 + (H - 9) / 2), y) for y in (SEAM - 1.2, SEAM + 2)]
    out.append(geo.loft("joint", neck, m["gap"], False, False))  # dark in the gap before the sheet cover
    return out + badge(m, arts, *at(47, 33))


def letters(m, w, mat, high=0.35, base=0.1):
    """Raised eight-bar IBM, top left corner at 0. The bars end square with rounded corners, also those of the M."""
    out = []
    p, h = w * 0.0527, w * 0.0335
    for r, bars in enumerate(ibm5160_art.LOGO):
        for a, b, c, e in bars:
            q = [((a + e) / 2, 0), ((b + c) / 2, 0), ((b + c) / 2, h), ((a + e) / 2, h)]
            pts = ports_round([(v * w / 1000, -(r * p) - u) for v, u in q], h * 0.36, 1)
            out.append(geo.loft("bar", [geo.xz(pts, -base), geo.xz(pts, -base - high)], mat))
    return geo.join(out, "ibm")


def badge(m, arts, x, z):
    """Moulded capsule with the blue bars and the pale model name, both raised and tilted 38 degrees."""
    def cap(i, y):
        return geo.xz(geo.rrect(35 - 2 * i, 24.2 - 2 * i, 12.05 - i, 14), y)

    plate = geo.loft("capsule", [cap(0, 0.3), cap(0, -1.85), cap(0.25, -2.1)], m["badge"], False, True)
    ob = letters(m, 24.0, m["blue"], 0.45, 2.1)
    geo.move(ob, (-15.95, 0, -3.3), (0, -38, 0))
    t = math.radians(38.0)
    r, u = geo.Vector((math.cos(t), 0, math.sin(t))), geo.Vector((-math.sin(t), 0, math.cos(t)))
    c = geo.Vector((-0.5, -2.18, -10.3)) + r * 10.0 + u * 1.75
    word = geo.decal("d_btext", 21, 4.7, c, r, u, m["decal"], arts["btext"][0])
    return [geo.move(o, (x, 0, z)) for o in (plate, ob, word)]


def lock(m, x, z):
    """Lock for a flat key: a plain steel disc that nearly fills its recess, the keyhole at three o'clock."""
    def ring(r, y, n=32):
        return [geo.Vector((x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n))) for i in range(n)]

    cone = geo.loft("lockwell", [ring(12.9, 1.2), ring(12.9, -0.02), ring(12.0, -0.02), ring(11.5, 0.6), ring(9.8, 3.4), ring(9.8, 6)], m["cream"], False, False)
    geo.shade(cone, math.radians(24))
    gap = geo.loft("lockgap", [ring(10.0, 4.6), ring(9.0, 4.6)], m["void"], False, False)
    disc = geo.loft("lockdisc", [ring(9.4, 5.5), ring(9.4, 2.9), ring(9.0, 2.5)], m["lock"], True, True)
    # the keyhole: a dark slot, wider at its middle, and the bright shutter in its lower half
    geo.cut(disc, [geo.prism("s", [(x + a, z + b) for a, b in ((0.9, -0.1), (8.3, -0.1), (8.3, 1.1), (6.2, 1.1), (6.2, 1.9), (3.4, 1.9), (3.4, 1.1), (0.9, 1.1))], "y", 0, 4.6, None)], m["void"])
    geo.cut(disc, [geo.prism("s", [(x + a, z + b) for a, b in ((3.4, -0.1), (4.2, -2.0), (7.0, -2.0), (7.8, -0.1))], "y", 0, 3.3, None)], m["stainless"])
    geo.shade(disc, math.radians(24))
    return [cone, gap, disc]


def pillar(m):
    """The bar between the openings carries the hood across."""
    (x0, z1), (x1, z0) = at(LEFT[1] + 0.1, HOOD0), at(RIGHT[0] - 0.1, HOOD1)
    prof = [(0.4, z1), (-PROUD, z0 + 0.5), (-PROUD + 0.5, z0), (0.4, z0)]
    return [geo.prism("pillarhood", prof, "x", x0, x1, m["cream"], 0.4, 1)]


def cover(m):
    """Sheet cover: a wrap open underneath, with the louvres of the left side."""
    w, z0 = W - 1.0, SKIRT
    h = H - 0.5 - z0 + 20
    skin = m["sheet"]

    def arch(i):
        pts = geo.rrect(w - 2 * i, h - 2 * i, 4.2 - i, 5, 0, z0 - 20 + h / 2)[6:18]
        return [(w / 2 - i, z0), *pts, (-w / 2 + i, z0)]

    ob = geo.prism("cover", arch(0) + arch(SHEET)[::-1], "y", SEAM + 0.8, D, skin)
    def slot(y, z):
        return [(y - 1.4, z - 11.5), (y + 1.4, z - 11.5), (y + 1.4, z + 11.5), (y - 1.4, z + 11.5)]

    slots = [geo.prism("s", slot(D - 25.4 - 86.5 * b - 6.3 * i, 138.5 - 48 * r), "x", -w / 2 - 4, -w / 2 + 6, None)
             for r in range(3) for b in range(4) for i in range(12)]  # fmt: skip
    geo.cut(ob, slots, m["louvre"])
    return [ob]


def base(m):
    """Base tray: the strip that shows below the cover, its rear ledge with the turned-up corners, the feet."""
    skin, x = m["cream"], W / 2 - 1.0
    y0, y1 = SEAM + 1.0, D
    out = [geo.box("tray", (2 * x - 2, y1 - y0 - 6, 1.0), (0, (y0 + y1) / 2 - 2, FOOT), m["steelgrey"], 0)]
    for s in (-1, 1):
        out.append(geo.box("skirt", (1.6, y1 - y0, SKIRT - FOOT - 0.6), (s * (x - 0.8), (y0 + y1) / 2, FOOT), skin, 0.5, 1))
        for y in (40, D - 45):
            out.append(geo.cylinder("foot", 9.5, 0, FOOT + 0.4, "z", m["dark"], (s * 185, y), 14))
    return out


# --- what stays on the frame behind the front moulding ------------------------------------------


def wedge(x0, x1, mat, name, g=0.6):
    """A piece of the projecting band."""
    (a, z1), (b, z0) = at(x0 + g, HOOD0 - 1), at(x1 - g, HOOD1)
    prof = [(9, z1), (0.2, z1), (-0.2, z1 - 0.4), (-PROUD, z0 + 0.6), (-PROUD + 0.5, z0), (9, z0)]
    return geo.prism(name, prof, "x", a, b, mat, 0.35, 1)


def face_y(y):
    """Depth of the band's face at height y."""
    return -PROUD * min(1.0, max(0.0, (y - HOOD0 + 1) / (HOOD1 - HOOD0 + 1)))


def drive(m, arts):
    """Front of the diskette drive: slot with its wide notch, scoop, blue eject button, lamp."""
    k = m["cream"]
    ob = wedge(LEFT[0], LEFT[1], k, "fdfront")
    geo.cut(ob, [hole(178.5, 270.5, 25.2, 30.6, -14, 5, 0.4, 1)], m["void"])
    geo.cut(ob, [hole(208.5, 242.0, 19.8, 31.6, -14, 5, 1.2, 2)], m["void"])
    geo.cut(ob, [live.block(at, live.ROOM, 4.9, 12)], m["void"])  # room for the flap
    # the lower lip of the slot is cut back, the scoop slopes out from there to the lower edge
    (x0, z1), (x1, z0) = at(208.5, 31.0), at(242.0, 49)
    geo.cut(ob, [geo.prism("s", [(-14, z1 + 0.2), (1.5, z1 + 0.2), (1.5, z1 - 0.5), (-6.4, z0 + 3.0), (-6.4, z0), (-14, z0)], "x", x0, x1, None)], k)
    (x0, z1), (x1, z0) = at(245.5, 33.4), at(265.8, 50)
    geo.cut(ob, [geo.prism("s", geo.rrect(x1 - x0, z1 - z0, 0.8, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", -14, 4, None)], k)
    out = [ob, *live.flap(at, m), *live.room(at, m, 9)]
    (x0, z1), (x1, z0) = at(248.5, 34.6), at(263.4, 46)
    out.append(geo.box("ejwell", (x1 - x0, 1, z1 - z0), ((x0 + x1) / 2, 3.2, z0), m["void"], 0))
    (x0, z1), (x1, z0) = at(250.2, 35.8), at(263.0, 42.8)
    eject = geo.box("eject", (x1 - x0, 12.5, z1 - z0), ((x0 + x1) / 2, -2.6, z0), m["eject"], 0.5, 2)
    out += live.tag("button_fd0", eject, geo.decal("d_mb288", 6.4, 2.5, ((x0 + x1) / 2, -8.9, z0 + 3.6), (1, 0, 0), (0, 0, 1), m["decal"], arts["mb288"][0]))
    out.append(geo.box("ejlip", (20.2, 2.4, 1.6), (at(255.6, 0)[0], -0.4, at(0, 47)[1]), k, 0.2, 1))
    # drive lamp: a small window sloping in at the bottom
    y = face_y(41)
    (x0, z1), (x1, z0) = at(189.2, 38.9), at(195.0, 43.0)
    geo.cut(ob, [geo.box("s", (x1 - x0, 3.2, z1 - z0 - 0.8), ((x0 + x1) / 2, y + 0.4, z0 + 0.8), None, 0)], k)
    out += live.tag("lamp_fd0", geo.box("fdlamp", (x1 - x0, 1, 2.6), ((x0 + x1) / 2, y + 1.4, z0 + 1.2), m["lampoff"], 0))
    return out


def grille(m, x0, x1, y0, y1, first, n):
    """Panel with tall slots, round above, their lower ends scooped out towards the front."""
    k = m["cream"]
    (a, z1), (b, z0) = at(x0, y0), at(x1, y1)
    ob = geo.box("grille", (b - a, 8, z1 - z0), ((a + b) / 2, 4.6, z0), k, 0.8, 2)
    pitch = 6.17
    cut, scoop = [], []
    for i in range(n):
        x, top = at(first + pitch * i, 103.8)
        low = at(0, 139.6)[1]
        cut.append(geo.prism("s", geo.rrect(2.8, top - low, 1.39, 2, x, (top + low) / 2), "y", -3, 12, None))
        scoop.append(geo.hull("s", [(x - 1.38, 0, low - 1.6), (x + 1.38, 0, low - 1.6), (x + 1.38, 0, low + 4), (x - 1.38, 0, low + 4)],
                              [(x - 1.38, 6, low + 3), (x + 1.38, 6, low + 3), (x + 1.38, 6, low + 4), (x - 1.38, 6, low + 4)], None))  # fmt: skip
    geo.cut(ob, cut, k)
    geo.cut(ob, scoop, k)
    return ob


def slab(m, x0, x1, y0, y1, name="blank", y=1.0):
    (a, z1), (b, z0) = at(x0, y0), at(x1, y1)
    return geo.box(name, (b - a, 7, z1 - z0), ((a + b) / 2, y + 3.5, z0), m["cream"], 0.7, 2)


def controls(m, arts):
    """Strip with the small holes and the panel with two lamps and the power button."""
    k = m["cream"]
    strip = slab(m, 316.3, 423.7, 47.4, 63.6, "strip", 1.4)
    geo.cut(strip, [hole(322.4 + 6.17 * i, 325.6 + 6.17 * i, 45.0, 57.4, -4, 9, 1.5, 2) for i in range(16)], k)
    pan = slab(m, 316.3, 423.7, 64.2, 98.2, "cpanel")
    geo.cut(pan, [hole(400.5, 420.6, 67.4, 93.6, -4, 6.8, 0.8)], k)
    out = [strip, pan]
    for x, name, lamp in ((366, "i_disk", "lamp_hd"), (387.5, "i_power", "lamp_power")):
        geo.cut(pan, [hole(x - 3.1, x + 3.1, 74.4, 78.6, -4, 3.0, 0.1, 1)], k)
        cx, z = at(x, 78.4)
        out.append(geo.prism("lampsill", [(1.05, z - 0.1), (2.9, z - 0.1), (2.9, z + 0.8)], "x", cx - 3.05, cx + 3.05, k))
        out += live.tag(lamp, geo.box("lamp", (6.0, 0.6, 2.7), (cx, 2.8, z + 1.3), m["lampoff"], 0))
        w, h = (5.0, 6.0) if name == "i_disk" else (6.3, 7.0)
        out.append(geo.decal("d_" + name, w, h, (cx, 0.94, at(0, 69.6)[1]), (1, 0, 0), (0, 0, 1), m["decal"], arts[name][0]))
    out.append(button(m))
    return out


def button(m):
    """White power button, 18.4 x 21.4 mm, with a cylindrical dish."""
    cx, cz = at(410.6, 79.4)
    w, h = 18.4, 21.4

    def ring(i, y, dish=0.0):
        pts = geo.rrect_n(w - 2 * i, h - 2 * i, 1.0, 2, 6, cx, cz)
        return [geo.Vector((x, y + dish * (1 - ((z - cz) / (h / 2 - 1)) ** 2), z)) for x, z in pts]

    ob = geo.loft("button", [ring(0, 6), ring(0, -0.2), ring(0.3, -0.8), ring(1.0, -1.0), ring(1.2, -1.0, 1.5), ring(7, -1.0, 1.5)], m["white"], False, True)
    geo.shade(ob, math.radians(40))
    return ob


def inserts(m, arts):
    out = drive(m, arts)
    out.append(slab(m, 150.9, 300.6, 46.6, 96.4))
    out.append(grille(m, 150.9, 300.6, 97.4, 146.4, 158.0, 23))
    out.append(wedge(RIGHT[0], RIGHT[1], m["cream"], "rblank"))
    out += controls(m, arts)
    out.append(grille(m, 316.3, 423.7, 99.2, 146.4, 324.0, 16))
    for a, b in (LEFT, RIGHT):  # dark behind the slots until the insides are modelled
        (x0, z1), (x1, z0) = at(a - 4, TOP - 4), at(b + 4, LOW + 4)
        out.append(geo.box("fill_front", (x1 - x0, 2, z1 - z0), ((x0 + x1) / 2, 13, z0), m["void"], 0))
        if a == LEFT[0]:  # open where a diskette goes in
            geo.cut(out[-1], [live.block(at, live.ROOM, 10, 16)], m["void"])
    out.append(geo.box("fill_vents", (1, D - 60, 134), (-W / 2 + 4.5, D / 2 + 10, 20), m["gap"], 0))  # dark behind the louvres, likewise
    return out


def framefront(m):
    """Steel front wall of the frame, folded back at the top, with the opening behind the drives."""
    ob = geo.prism("framefront", geo.rrect(424, 148, 1.5, 1, 0, 81), "y", 17.5, 18.5, m["steelgrey"])
    cuts = []
    for a, b in (LEFT, RIGHT):
        (x0, z1), (x1, z0) = at(a - 2, TOP), at(b, LOW)
        cuts.append(geo.box("s", (x1 - x0, 9, z1 - z0), ((x0 + x1) / 2, 18, z0), None, 0))
    (x, z) = at(48.5, 113)
    cuts.append(geo.cylinder("s", 14, 10, 30, "y", None, (x, z), 24))
    geo.cut(ob, cuts, m["steelgrey"])
    return [ob, geo.box("framefold", (424, 12, 1), (0, 24, 154), m["steelgrey"], 0)]


def far(mat):
    """Silhouette solid for the far version, with the projecting band."""
    def lp(w, z0, z1, r, y):
        return geo.xz(geo.rrect(w, z1 - z0, r, 2, 0, (z0 + z1) / 2), y)

    box = geo.loft("f", [lp(W - 5, FACE0 + 3, H - 3, 4, 0), lp(W, FOOT, H, 6, 4), lp(W, FOOT, H, 6, D - 1)], mat)
    (a, z1), (b, z0) = at(LEFT[0] + 0.6, HOOD0), at(RIGHT[1] - 0.6, HOOD1)
    hood = geo.prism("f", [(2, z1), (0, z1), (-PROUD, z0), (2, z0)], "x", a, b, mat)
    win = geo.prism("s", geo.rrect(94, 100, 1, 1, -140, 101), "y", D - 20, D + 9, None)
    notch = geo.prism("s", [(70, 21), (70, 37.5), (-197, 37.5), (-197, 21)], "y", D - 10, D + 9, None)
    geo.cut(box, [win, notch], mat)
    x, z = at(47, 33)
    badge = geo.prism("f", geo.rrect(35.4, 24.6, 12.2, 2, x, z), "y", -2.4, 1, mat)
    (x0, z1), (x1, z0) = at(250.2, 35.8), at(263.0, 42.8)
    eject = geo.box("f", (x1 - x0, 6, z1 - z0), ((x0 + x1) / 2, -6, z0), mat, 0)
    return [box, hood, badge, eject, geo.box("f", (400, 340, 6), (0, 200, 0), mat, 0)]


def vent_cover(mat):
    """Far bake only: a dark strip on every louvre, which is narrower than the bake can see into."""
    return [geo.box("strip", (0.3, 3.5, 23), (-W / 2 + 0.3, D - 25.4 - 86.5 * b - 6.3 * i, 127.0 - 48 * r), mat, 0)
            for r in range(3) for b in range(4) for i in range(12)]
