"""AppleColor RGB monitor A2M6014 (1986), the 12-inch analogue monitor of the Apple IIGS.
`monitor(m, arts)` gives (parts, glass) round its own origin: x = 0 the middle, y = 0 the front plane,
z = 0 the surface it stands on. `lead(m, arts)` is its DA-15 plug, `prints(put)` its artwork, `far(m)` the plain version.
Materials used: case, decal, plate, steel, screen, tube and the plain colours of iigs_art.SWATCH.
Sources and grades: iigs.sources.md.
"""

import math

import geo
from commodore import plate
from machines import iigs_rear as ports
from machines import iigs_art as ia
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, Z0, Z1 = 310.0, 10.0, 257.0  # front frame
YG, YS, YB = 102.0, 128.0, 307.0  # gap between the shells, end of the shoulder, rear wall
BW, BZ = 284.0, 222.0  # louvred body: width, roof
BOW, DROP = 66.0, 29.0  # the rear bulges this far and its roof falls this much
CZ = 132.0  # middle of the picture
RASTER, TUBE_R, APEX = (220.0, 157.0), 500.0, 12.0
LANDS = (194.9, 164.6, 144.5)
RGB, CORD = (56.4, 43.4), (102.4, 44.2)
CTL = (149.6, 174.2)  # the controls sit in scoops of the lands, right side
KNOBS = (19.6, 0.0, -19.6)
SLOTS = [210.0 - 10.08 * i for i in range(20)]


def bow(x):
    return YB + BOW * (1 - (2 * x / BW) ** 2)


def slab(w, z0, z1, r, y, seg=4):
    return geo.xz(geo.rrect(w, z1 - z0, r, seg, 0, (z0 + z1) / 2), y)


def monitor(m, arts):
    glass, edge = geo.crt_face(236, 176, TUBE_R, APEX, CZ, RASTER, m["screen"], m["tube"])
    return [edge, *front(m, arts), *body(m), *controls(m, arts), *bulge(m, arts), *rear(m, arts), *feet(m)], glass


def front(m, arts):
    k, p = m["case"], []
    cz, h = (Z0 + Z1) / 2, Z1 - Z0

    def lp(w, hh, r, y, c=cz):
        return geo.xz(geo.rrect_n(w, hh, r, 4, 8, 0, c), y)

    lip = [Vector((q.x, geo.tube_y(q.x, q.z, CZ, APEX, TUBE_R), q.z)) for q in lp(227, 166, 7, 0, CZ)]
    back = [Vector((q.x, geo.tube_y(q.x, q.z, CZ, APEX, TUBE_R) - 0.9, q.z)) for q in lp(228.6, 167.6, 7.6, 0, CZ)]
    b = [lip, back, lp(247.6, 186.6, 5.6, 1.6, CZ), lp(249.4, 188.4, 5.8, 0.4, CZ), lp(251.4, 190.4, 6.2, 0, CZ)]
    b += [lp(W - 2 * i, h - 2 * i, 9 - i * 0.7, v) for i, v in geo.edge_arc(4.0, 3)]
    b += [[Vector((q.x * 0.985, YG - 0.8, q.z)) for q in lp(W, h, 9, 0)], [Vector((q.x * 0.978, YG, q.z)) for q in lp(W, h - 1.6, 8.6, 0)]]
    ob = geo.loft("frame", b, k, False, False)
    geo.shade(ob, math.radians(24))
    p.append(ob)
    n = 9.9 / 0.725
    p.append(mark(m, arts, "apple", n, (-112.8, -0.07, 25.6)))
    ink = [(110.6, 20.2), (112.9, 20.2), (115.4, 31.8), (113.1, 31.8)]  # slanted lamp, sunk a little
    grow = [(110.2, 19.8), (113.2, 19.8), (115.8, 32.2), (112.8, 32.2)]
    p.append(geo.face("lampgap", geo.xz(grow, -0.03), (0, -1, 0), m["void"]))
    p.append(geo.face("lamp", geo.xz(ink, -0.06), (0, -1, 0), m["lamp"]))
    return p


def shell(name, loops, k):
    ob = geo.loft(name, loops, k)
    geo.shade(ob, math.radians(26))
    return ob


def body(m):
    """Rear shell: shoulder behind the gap, then the louvred box."""
    k, p = m["case"], []
    p.append(geo.loft("gap", [slab(W - 11, Z0 + 2, Z1 - 2.4, 7, y) for y in (YG - 2, YG + 4)], m["void"], False, False))
    s = 152.6 * 2
    st = [(s - 1.4, Z1 - 0.8, 8, YG + 1.6), (s, Z1, 8, YG + 2.4), (s, Z1, 8, 113), (s - 1.6, Z1 - 0.9, 8, 115.4), (s - 5, Z1 - 5, 7, 117.4),
          (BW + 5, BZ + 6, 5, 124.4), (BW + 1.6, BZ + 1.8, 4, 126.6), (BW, BZ, 3.4, YS + 1.5)]  # fmt: skip
    sh = shell("shoulder", [slab(w, Z0, z, r, y) for w, z, r, y in st], k)
    for x in (-115, 115):
        geo.cut(sh, [geo.prism("sl", geo.rrect(9, 22, 4.4, 3, x, 243), "y", 116.5, 140, None)], k)
        p.append(geo.box("slback", (10, 1, 24), (x, 116.9, 231), k, 0))
        p.append(geo.cylinder("screw", 3.3, 117, 119, "y", m["steel"], (x, 238), 13, 0.5))
        p += [geo.box("cross", (a, 0.1, b), (x, 119.0, 238 - b / 2), m["void"], 0) for a, b in ((3.6, 0.8), (0.8, 3.6))]
    p.append(sh)
    ob = geo.loft("body", [slab(BW, Z0, BZ, 3.4, YS + 1), slab(BW, Z0, BZ, 3.4, YB)], k)
    geo.shade(ob, math.radians(26))
    tools = [geo.box("g", (5, 176.5, 2.7), (s * (BW / 2 + 0.6), 217.2, z - 1.35), None, 0) for s in (-1, 1) for z in SLOTS]
    geo.cut(ob, tools, m["groove"])
    x, (ya, yb) = BW / 2, CTL
    scoop = [(x + 1, ya - 9.6), (x + 1, yb + 9.6), (x - 2.2, yb + 0.6), (x - 2.2, ya - 0.6)]
    geo.cut(ob, [geo.prism("sc", scoop, "z", z - 3.7, z + 3.7, None) for z in LANDS], k)
    geo.cut(ob, [geo.box("t", (2.5, 200, 4), (i * 10.0, 230, BZ - 1.7), None, 0) for i in range(-13, 14)], m["groove"])
    geo.cut(ob, [geo.box("b", (BW - 6, 19, 46.5), (0, YB - 4.5, 13.5), None, 0)], m["black"])  # behind the connector wall
    p.append(ob)
    p.append(geo.box("under", (BW - 8, YB - 60, 1), (0, (YB + 60) / 2, Z0 + 0.6), k, 0))
    # the middle 23 are open: black strips just above the floors of the grooves
    p += [geo.box("open", (2.3, 170, 0.1), (i * 10.0, 220, BZ - 1.65), m["void"], 0) for i in range(-11, 12)]
    return p


def controls(m, arts):
    """Power button, brightness and contrast on the lands below grooves 2, 5 and 7, right side."""
    k, p, x = m["case"], [], BW / 2
    for z, wheel, name in zip(LANDS, (False, True, True), ("power", "sun", "contrast"), strict=True):
        ya, yb = CTL
        p.append(geo.box("ctlgap", (1, yb - ya + 1.4, 8.6), (x - 2.45, (ya + yb) / 2, z - 4.3), m["void"], 0))
        if wheel:
            r = 21.0
            arc = [(x - 18.9 + r * math.cos(t), (ya + yb) / 2 + r * math.sin(t)) for t in [math.radians(a) for a in range(-35, 36, 7)]]
            p.append(geo.prism("wheel", [*arc, (x - 6, yb - 0.6), (x - 6, ya + 0.6)], "z", z - 3.6, z + 3.6, m["wheel"], 0.4, 1))
        else:
            p.append(geo.box("button", (5, yb - ya, 7.4), (x - 1.0, (ya + yb) / 2, z - 3.7), k, 0.7, 2))
        p.append(mark(m, arts, "mon_" + name, 7.4, (x + 0.07, 185.6, z), (0, 1, 0)))
    return p


def bulge(m, arts):
    """The bowed rear: roof sloping down to it, underside with the vent row, rating label."""
    k, p, n = m["case"], [], 24
    loops = []
    for i in range(n + 1):
        x = -BW / 2 + BW * i / n
        y = bow(x) + 1.2
        t = (y - YB) / BOW
        zt = BZ - DROP * t
        c = min(1.0, t * 3)
        prof = [(YB - 2, BZ - 3), (YB - 0.5, BZ), (y - 3.2 * c, zt + 0.6 * c), (y - 0.8 * c, zt - 0.8 * c - 0.05), (y, zt - 3.4), (y + 0.6 * c, 150), (y, 94), (y - 2.6 * c, 80), (y - 9 * c, 70.6), (y - 16 * c, 67.5 - 5 * (1 - c)), (YB - 2, 61)]
        loops.append([Vector((x, a, b)) for a, b in prof])
    ob = geo.loft("bulge", loops, k)
    tools = []
    a = math.atan2(DROP, BOW)
    for i in range(-12, 13):
        x = i * 10.0
        ln = bow(x) - YB - 6.5
        if ln < 5:
            continue
        t = geo.box("g", (2.5, ln + 2, 5), (0, ln / 2 - 1, -1.7), None, 0)
        tools.append(geo.move(t, (x, YB, BZ), (-math.degrees(a), 0, 0)))
        if abs(i) < 12:
            mid = Vector((x, YB + ln * 0.44, BZ - ln * 0.44 * math.tan(a) - 1.55))
            p.append(geo.decal("open", 2.3, ln * 0.84, mid, (1, 0, 0), (0, math.cos(a), -math.sin(a)), m["void"], (0, 0, 0, 0)))
    geo.cut(ob, tools, m["groove"])
    vents = [geo.box("v", (4.4, 17, 9), (-110.5 + i * 13, bow(-110.5 + i * 13) - 9.5, 65), None, 0) for i in range(18)]
    geo.cut(ob, vents, m["void"])
    geo.shade(ob, math.radians(24))
    p.append(ob)

    def at(u, v):
        x = -62.4 * u
        return (x, bow(x) + 1.95 - 0.35 * abs(2 * v), 147.4 + 91 * v)

    p.append(geo.wrap_decal("p_rating", at, m["plate"], arts["mon_label"][0], 6, 2))
    return p


def rear(m, arts):
    k, p = m["case"], []
    zc = (Z0 + 66) / 2
    wall = geo.prism("wall", geo.rrect(BW, 66 - Z0, (3.4, 0.1, 0.1, 3.4), 3, 0, zc), "y", YB - 3, YB + 0.05, k)
    x, z = RGB
    from machines.iigs_rear import lobes

    def hole(pts, a=0.0, b=0.0):
        return geo.prism("h", [(u + a, v + b) for u, v in pts], "y", YB - 9, YB + 5, None)

    geo.cut(wall, [hole(lobes(15), x, z), hole(geo.rrect(62, 38, 2, 2, 0, 40)), hole(geo.rrect(23.4, 6.4, 0.8, 1, -108.4, 44.6)), hole(geo.rrect(29.8, 23.4, 4.6, 3, *CORD))], k)
    p.append(wall)
    q = [geo.box("shield", (43, 1, 14), (0, -1.4, -7), m["black"], 0), *ports.socket(m, 15, False)]
    p += ports.move(q, (x, YB - 6.4, z))
    # recess of the three picture knobs
    ring = [geo.xz(geo.rrect(62 - d, 38 - d, 2, 2, 0, 40), y) for d, y in ((-0.6, YB - 0.4), (0, YB), (3, YB - 12))]
    p.append(geo.loft("well", list(reversed(ring)), k, True, False))
    for kx, name in zip(KNOBS, ("vsize", "vhold", "hhold"), strict=True):
        p.append(geo.cylinder("knobgap", 5.7, YB - 12, YB - 11.9, "y", m["void"], (kx, 48), 20))
        p.append(geo.cylinder("knob", 4.9, YB - 12, YB - 1.5, "y", k, (kx, 48), 14, 0.7))
        p.append(mark(m, arts, "mon_" + name, 9.2, (kx, YB - 11.93, 30.6), (-1, 0, 0)))
    p.append(geo.box("lockback", (26, 1, 9), (-108.4, YB - 8, 40), m["void"], 0))
    p.append(geo.box("lockbar", (24, 2, 2.4), (-108.4, YB - 5, 41.4), k, 0))
    # fixed mains lead in a loose plate
    x, z = CORD
    p.append(geo.box("cordgap", (32, 1, 26), (x, YB - 3.4, z - 13), m["void"], 0))
    p.append(geo.prism("cordplate", geo.rrect(27.8, 21.4, 3.8, 3, x, z), "y", YB - 3, YB + 0.7, k, 0.5, 1))
    p.append(geo.cylinder("cordneck", 6.0, YB, YB + 8, "y", m["cable"], (x, z), 16, 1.2))
    for n, ax, az, h in (("i_wave", 103, 25, 7), ("i_rgb", 56.6, 26.2, 9.4), ("mon_chain2", -108.6, 26, 8.6)):
        p.append(mark(m, arts, n, h, (ax, YB + 0.1, az), (-1, 0, 0)))
    return p


def feet(m):
    k = m["case"]
    p = [geo.box("plinth", (232, 60, 10.6), (0, 52, 0.2), k, 1, 1)]
    for s in (-1, 1):
        p.append(geo.box("foot", (15.6, 14, 10.4), (s * 131, 296, 0), k, 0.8, 1))
        p.append(geo.box("pad", (24, 12, 1), (s * 98, 34, 0), m["pad"], 0))
    return p


# --- video lead -------------------------------------------------------------------------------


def dsub_plug(m, arts, pins, mark_name, k=None):
    """Apple's moulded D-sub plug, also for 19 pins: seated on a socket whose face plane is y = 0. Framed picture
    and 4 ribs on top, long thumbscrews in half-round channels. Returns (parts, y where the lead starts)."""
    k = k or m["lead"]
    w, s, _f, _n = ports.DSUB[pins]
    p = [geo.loft("skirt", [geo.xz(ports.dee(w + 1.7, 10.1), y) for y in (3.0, 8.4)], m["steel"], False, False)]
    a = w + 3.4

    def lp(ww, h, y, r=2.4):
        return geo.xz(geo.rrect(ww, h, r, 3), y)

    p.append(geo.box("lip", (s + 11, 2.6, 13), (0, 8.8, -6.5), k, 0.5, 1))
    ob = geo.loft("hood", [lp(a, 15, 9.8), lp(a, 15.4, 11), lp(a, 15.4, 38), lp(a - 2.4, 14.4, 41.6), lp(a - 7, 12, 43)], k)
    p.append(ob)
    geo.cut(ob, [geo.box("rib", (12.6, 0.9, 2), (0, 31 + i * 2.4, 7.2), None, 0) for i in range(4)], m["leadline"])
    p.append(mark(m, arts, mark_name, 14.2, (0, 21.2, 7.77), (-1, 0, 0), (0, -1, 0)))
    for q in (-1, 1):
        x = q * s / 2
        p.append(geo.cylinder("channel", 4.7, 9.8, 26.6, "y", k, (x, 0), 12))
        p.append(geo.cylinder("pin", 1.4, 4.6, 28.4, "y", m["steel"], (x, 0), 8))
        p.append(geo.cylinder("thumb", 4.7, 28.0, 45.6, "y", k, (x, 0), 13, 0.9))
    p.append(geo.cylinder("neck", 6.0, 42, 56, "y", k, (0, 0), 13, 1.0))
    return p, 55.0


# --- artwork ----------------------------------------------------------------------------------


def label():
    """Rating label, 62.4 x 91 mm: text as on the machine, without the number and the date."""
    a = ia.Label(62.4, 91, 11, (232, 232, 229), (52, 53, 62))
    n, bn = ia.NARROW, ia.NBOLD
    a.apple(1.6, 2.4, 5.6)
    a.text(8.8, 6.8, "AppleColor", 2.6, 18.6, "Nimbus Roman:bold")
    a.text(27.6, 5.0, "TM", 0.8, 1.7, "Nimbus Sans")
    a.text(30.2, 6.8, "RGB Monitor", 2.6, 21.2, "Nimbus Roman:bold")
    a.text(8.8, 11.4, "Apple Computer, Inc.", 1.8, 22, "Nimbus Roman:bold")
    a.text(8.8, 14.6, "Cupertino, California 95014", 1.8, 26, ia.SERIF)
    a.text(8.9, 19.2, "Model No.: A2M6014", 1.7, 18.6, n)
    a.text(8.9, 22.6, "Serial No.:", 1.7, 8.8, n)
    a.text(8.9, 26.2, "Manufactured:", 1.7, 12, n)
    a.text(24.6, 29.6, "M1NS", 1.7, 5.6, n)
    a.ul(44, 20.8, 3.4)
    for i, s in enumerate(("Listed", "E.D.P.", "Equipment")):
        a.text(49, 18.8 + i * 2.4, s, 1.6, None, n)
    a.text(40.4, 27, "72L7", 1.6, 4.4, n)
    a.text(40.4, 29.6, "E88086", 1.6, 6.6, n)
    a.box(8.9, 32.4, 22.6, 35.6, fill=a.ink)
    a.text(10.2, 34.8, "CAUTION", 1.6, 11, "Nimbus Sans:bold", (222, 222, 219))
    a.text(12.4, 38.6, "Warning", 1.5, 6.6, n)
    k = a.k
    for x in (12, 20):
        a.d.polygon([((x + q) * k, v * k) for q, v in ((0, 39.6), (2.8, 44.2), (-2.8, 44.2))], fill=a.ink)
        a.d.line([(x * k, 41.2 * k), (x * k, 42.8 * k)], fill=(222, 222, 219), width=round(0.4 * k))
    a.d.ellipse([v * k for v in (40.6, 32.4, 47.4, 39.2)], outline=a.ink, width=round(0.8 * k))
    a.text(41.7, 37.2, "SA", 2.8, 4.8, "Nimbus Sans:bold")
    a.text(40.6, 42, "LR56602", 1.3, 6.6, n)
    for i, s in enumerate(("120 V ~", "50/60 Hz", "1A")):
        a.text(49, 34.2 + i * 2.4, s, 1.6, None, n)
    y = 47.6
    for s, w in (("To prevent electrical shock do not remove cover. No", 48.6), ("user-serviceable parts inside. Refer servicing to", 45), ("qualified service personnel. This product complies", 47.6),
                 ("with DHHS rules 21 CFR Subchapter J applicable at", 48.6), ("date of manufacture.", 19), (None, 0), ("Afin d'eviter tout risque d'electrocution, ne pas lever", 49),
                 ("l'arriere. Aucune piece reparable par l'usager a", 43.6), ("l'interieur. Pour reparations, appeler un reparateur", 47.4), ("qualifie.", 7)):  # fmt: skip
        if s:
            a.text(8.9, y, s, 1.35, w, n)
        y += 2.36 if s else 1.3
    a.box(8.9, 70.8, 37, 77.6)
    a.text(10, 73.8, "FCC ID: BCG9J5A2M6014", 1.7, 26, bn)
    a.text(10, 76.7, "MADE IN JAPAN", 1.7, 16.4, bn)
    for i, (s, w) in enumerate((("Certified to comply with the limits for a Class B computing", 48.6), ("device pursuant to Subpart J of Part 15 of FCC Rules. See", 47.8),
                                ("instructions if interference to radio reception is suspected.", 47.4))):  # fmt: skip
        a.text(8.9, 80.6 + i * 2.2, s, 1.25, w, n)
    a.text(8.9, 87.6, "Apple, the Apple logo are trademarks", 1.0, 26, n)
    a.text(8.9, 89.2, "of Apple Computer, Inc.", 1.0, 16, n)
    a.text(50, 89.0, "825-1323-A", 1.2, 8, n)
    return a.done()


def framed(kind, s=11.0):
    """Picture in a double square, as on Apple's moulded plugs."""
    from apple_art import apple_mask
    from machines.iigs_art import pressed

    def draw(d, q):
        w = max(1, round(0.35 * q))
        d.rectangle([v * q for v in (0.6, 0.6, s + 0.6, s + 0.6)], outline=255, width=w)
        d.rectangle([v * q for v in (1.9, 1.9, s - 0.7, s - 0.7)], outline=255, width=w)
        n = s - 5
        if kind == "apple":
            from PIL import ImageChops, ImageFilter

            a = apple_mask(round(n * q))
            d._image.paste(ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(max(3, round(0.4 * q) | 1)))), (round(3.1 * q), round(3.1 * q)))
        else:
            c = s / 2 + 0.6
            d.ellipse([v * q for v in (c - 1, c - 1.4, c + 1, c + 0.6)], outline=255, width=w)
            d.line([v * q for v in (c, c + 0.6, c, c + 3)], fill=255, width=w)

    return pressed(draw, s + 1.2, s + 1.2, 16)


def prints(put):
    for n, s, w in (("power", 6.0, 0.4), ("sun", 6.2, 0.4), ("contrast", 6.0, 0.4), ("vsize", 8.0, 0.35), ("vhold", 8.0, 0.35), ("hhold", 8.0, 0.35), ("chain2", 7.4, 0.4)):
        put("mon_" + n, ia.icon(n, s, w))
    put("mon_label", label())
    put("plug_apple", framed("apple"))


# --- plain version ------------------------------------------------------------------------------


def far(m):
    k = m["case"]
    f = [geo.xz(geo.rrect_n(227, 166, 5, 1, 4, 0, CZ), 0), geo.xz(geo.rrect_n(249, 188, 5, 1, 4, 0, CZ), 0.6), geo.xz(geo.rrect_n(W, Z1 - Z0, 8, 1, 4, 0, (Z0 + Z1) / 2), 0)]
    for v in f[0]:
        v.y = geo.tube_y(v.x, v.z, CZ, APEX, TUBE_R)
    f.append(geo.xz(geo.rrect_n(305, Z1 - Z0, 8, 1, 4, 0, (Z0 + Z1) / 2), 115))
    out = [geo.loft("f", f, k, False, True), geo.loft("f", [slab(BW, Z0, BZ, 3, y, 1) for y in (110, YB)], k), geo.box("f", (232, 60, 11), (0, 52, 0), k, 0)]
    lo = []
    for i in range(9):
        x = -BW / 2 + BW * i / 8
        y = bow(x) + 1
        lo.append([Vector((x, a, b)) for a, b in ((YB - 2, BZ), (y, BZ - DROP * (y - YB) / BOW), (y, 80), (y - 9 * (y - YB) / BOW, 68), (YB - 2, 61))])
    out.append(geo.loft("f", lo, k))
    return out


__all__ = ["CORD", "RGB", "YB", "dsub_plug", "far", "framed", "monitor", "plate", "prints"]
