"""Standard connectors that repeat unchanged from machine to machine, and nothing else: which
ones a panel has, where they sit and how they are mounted belongs to the machine, from its own
photos. Millimetres; every connector looks towards +Y with the panel face at `y`, +X is on the
viewer's left. Material keys used: steel (metal), dark, black, gold, print (opaque sheet).

Shell openings follow the D-subminiature standard (DIN 41652 / MIL-DTL-24308), IEC 60320 C13/C14,
ISO 8877 (RJ45) and the 9.5 mm mini-DIN. The holes and pins of a face are drawn by `face_art`
at 20 pixels a millimetre; the shell, the recess, the standoffs and the male pins are geometry.
"""

import math

import art
import geo
import pipeline as pl

PPM = 20
DSUB = {9: (16.9, 8.3, 24.99), 15: (25.2, 8.3, 33.32), 25: (38.9, 8.3, 47.04), 19: (30.4, 8.3, 38.5)}  # w, h, screws


# --- art stage -------------------------------------------------------------


def face_art(w, h, holes=(), slots=(), coax=(), bg=(29, 29, 32)):
    """Contact face, seen from the front. holes: (x, z, r); slots: (x, z, w, h, colour); mm from the middle."""
    k = PPM * 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)

    def disc(x, z, r, c):
        x, z = (x + w / 2) * k, (h / 2 - z) * k
        d.ellipse((x - r * k, z - r * k, x + r * k, z + r * k), fill=c)

    for x, z, r in holes:
        disc(x, z - 0.12, r + 0.16, (74, 74, 78))  # the lit lower lip of the hole
        disc(x, z, r, (5, 5, 6))
    for x, z, r in coax:
        disc(x, z, r + 0.25, (70, 70, 74))
        disc(x, z, r, (7, 7, 8))
        disc(x, z, r * 0.42, (150, 122, 62))
        disc(x, z, r * 0.22, (12, 11, 9))
    for x, z, sw, sh, c in slots:
        x, z = (x + w / 2) * k, (h / 2 - z) * k
        d.rectangle((x - sw * k / 2, z - sh * k / 2, x + sw * k / 2, z + sh * k / 2), fill=c)
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def rows(n, pitch=2.77, gap=2.84, r=0.62):
    """The two staggered rows of a D-sub: the longer one on top."""
    a, b = (n + 1) // 2, n // 2
    out = [((i - (a - 1) / 2) * pitch, gap / 2, r) for i in range(a)]
    return out + [((i - (b - 1) / 2) * pitch, -gap / 2, r) for i in range(b)]


def comb_art(w, h, n, pitch=1.27, gap=2.6):
    """High-density receptacle: a slot with a contact row above and below."""
    s = [(0, 0, w - 1.0, h - 1.2, (9, 9, 10))]
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        s += [(x, z, 0.55, 1.1, (124, 112, 84)) for z in (gap / 2, -gap / 2)]
    return face_art(w, h, slots=s)


def scsi50_art(w=32.4, h=6.2):
    """High-density 50-way SCSI socket: two rows of 25 contacts, 1.27 mm apart. Put it in the atlas for `scsi50`."""
    x = [(i - 12) * 1.27 for i in range(25)]
    return face_art(w, h, [(q, z, 0.42) for q in x for z in (0.4, -1.9)], [(q, z, 0.4, 0.4, (196, 188, 170)) for q in x for z in (0.4, -1.9)])


def minidin_art(d=9.0, pins=8):
    """Socket face: three rows, the key slot below."""
    r8 = [(-2.4, 1.7), (0, 1.9), (2.4, 1.7), (-3.3, -0.3), (0, -0.3), (3.3, -0.3), (-1.3, -2.5), (1.3, -2.5)]
    r6 = [(-1.3, 2.4), (1.3, 2.4), (-3.2, 0.1), (3.2, 0.1), (-2.1, -2.3), (2.1, -2.3)]
    im = [(x, z, 0.5) for x, z in (r8 if pins == 8 else r6)]
    key = [(0, 0.3, 1.5, 2.2, (6, 6, 7))] if pins == 6 else [(0, -4.0, 1.6, 1.0, (6, 6, 7))]
    return face_art(d, d, im, key)


# --- geometry --------------------------------------------------------------


def rounded(poly, r, seg=2):
    """Round the corners of a convex or concave polygon of 2D points."""
    out = []
    n = len(poly)
    for i, p in enumerate(poly):
        a, b = poly[i - 1], poly[(i + 1) % n]
        va, vb = (a[0] - p[0], a[1] - p[1]), (b[0] - p[0], b[1] - p[1])
        la, lb = math.hypot(*va), math.hypot(*vb)
        ua, ub = (va[0] / la, va[1] / la), (vb[0] / lb, vb[1] / lb)
        half = math.acos(max(-1, min(1, ua[0] * ub[0] + ua[1] * ub[1]))) / 2
        t = min(r / math.tan(half), la * 0.45, lb * 0.45)
        s, e = (p[0] + ua[0] * t, p[1] + ua[1] * t), (p[0] + ub[0] * t, p[1] + ub[1] * t)
        for k in range(seg + 1):  # quadratic arc through the tangent points
            q = k / seg
            c = [(1 - q) ** 2 * s[j] + 2 * q * (1 - q) * p[j] + q * q * e[j] for j in (0, 1)]
            out.append(tuple(c))
    return out


def dshape(w, h, r=1.6, seg=2):
    k = h * math.tan(math.radians(10))
    return rounded([(w / 2, h / 2), (-w / 2, h / 2), (-w / 2 + k, -h / 2), (w / 2 - k, -h / 2)], r, seg)


def circle(r, n=16, cx=0.0, cz=0.0):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def at(pts, x, z):
    return [(px + x, pz + z) for px, pz in pts]


def turned(name, stations, mat, x=0.0, z=0.0, cap0=False, cap1=False):
    """Loops of equal length at given depths: [(points, y), ...]."""
    return geo.loft(name, [geo.xz(at(p, x, z), y) for p, y in stations], mat, cap0, cap1)


def plate(name, pts, x, z, y, mat, rect=None, size=None):
    """Flat face looking to +Y; `rect` maps the print sheet over a `size` box round the middle."""
    ob = geo.face(name, [(px, y, pz) for px, pz in at(pts, x, z)], (0, 1, 0), mat)
    if rect:
        lay = pl.layer(ob.data, "art").data
        u0, v0, u1, v1 = rect
        for lp in ob.data.loops:
            c = ob.data.vertices[lp.vertex_index].co
            u, v = 0.5 - (c.x - x) / size[0], 0.5 + (c.z - z) / size[1]
            lay[lp.index].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
    return ob


def standoff(m, x, z, y, ln=5.0, r=2.75, mat="steel"):
    """Hexagonal jack post with its threaded hole."""
    h, b = circle(r, 6), circle(1.35, 6)
    return turned("jack", [(h, y - 0.5), (h, y + ln - 0.4), (circle(r - 0.4, 6), y + ln), (b, y + ln), (b, y + ln - 2.5)],
                  m[mat], x, z, False, True)  # fmt: skip


def screw(m, arts, x, z, y, r=3.2, h=1.8, mat="steel", n=14):
    """Cross-head screw."""
    ob = turned("screw", [(circle(r, n), y), (circle(r, n), y + h * 0.5), (circle(r * 0.8, n), y + h * 0.9),
                          (circle(r * 0.45, n), y + h)], m[mat], x, z, False, True)  # fmt: skip
    rect = arts["cross"][0]
    return [ob, geo.decal("d_cross", r * 1.3, r * 1.3, (x, y + h + 0.05, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect)]


def dshell(m, w, h, x, z, y, ln=5.8, wall=0.6, lip=1.5):
    """Drawn steel shell with its flared root."""
    o = [(dshape(w + 2 * wall + 2 * lip, h + 2 * wall + 2 * lip, 2.6), y), (dshape(w + 2 * wall, h + 2 * wall, 2), y + lip)]
    o += [(dshape(w + 2 * wall, h + 2 * wall, 2), y + ln), (dshape(w, h), y + ln), (dshape(w, h), y - 0.5)]
    return turned("dshell", o, m["steel"], x, z)


def dsub(m, arts, pins, x, z, y, art_name=None, male=False, posts=True, flip=1, size=None):
    """D-sub on a steel flange. Female by default; the face print is named `art_name`."""
    w, h, screws = size or DSUB[pins]
    p = [dshell(m, w, h, x, z, y)]
    face = dshape(w + 0.1, h + 0.1)
    if male:
        p.append(plate("dface", face, x, z, y + 0.5, m["dark"]))
        for px, pz, _r in rows(pins):
            pin = circle(0.5, 6)
            p.append(turned("pin", [(pin, y), (pin, y + 4.6), (circle(0.2, 6), y + 5.2)], m["gold"], x + px, z + pz, False, True))
    else:
        p.append(plate("dface", face, x, z, y + 5.1, m["print"], arts[art_name][0], (w + 0.4, h + 0.4)))
    if posts:
        p += [standoff(m, x + s * screws / 2, z, y) for s in (-1, 1)]
    return p


def scsi50(m, rect, x, z, y, metal="steel"):
    """High-density 50-way SCSI socket with its two spring latches; `rect` is where `scsi50_art` went."""
    f = dshape(32.2, 5.8, 0.8)
    o, q = dshape(34.0, 7.6, 1.2), dshape(35.6, 8.6, 1.4)
    out = [turned("hdshell", [(q, y - 0.4), (q, y + 0.5), (o, y + 0.7), (o, y + 5.2), (f, y + 5.2), (f, y + 0.5)], m[metal], x, z)]
    out.append(plate("hdface", f, x, z, y + 4.4, m["print"], rect, (32.4, 6.2)))
    for s in (-1, 1):
        a = x + s * 19.6
        out.append(geo.box("latch", (3, 6.4, 9.2), (a, y + 3.2, z), m[metal], 0.5, 1))
        for k in (-3.6, 3.6):
            out.append(geo.box("latch", (5.2, 1.2, 2.0), (a + s * 2.6, y + 0.4, z + k), m[metal], 0.3, 1))
        out.append(geo.cylinder("latch", 1.3, y - 0.5, y + 1.5, "y", m["dark"], (a + s * 3.2, z), 10, 0.3))
    return out


def minidin(m, arts, x, z, y, name="minidin", r=4.75, ln=1.0):
    ring = [(circle(r + 1.0, 20), y - 1), (circle(r + 1.0, 20), y + ln), (circle(r, 20), y + ln), (circle(r, 20), y - 3)]
    return [turned("mdring", ring, m["steel"], x, z),
            plate("mdface", circle(r, 20), x, z, y - 0.8, m["print"], arts[name][0], (9.6, 9.6))]  # fmt: skip


def jack(m, x, z, y, r=3.6, bore=1.8, ln=2.2, mat="steel"):
    """3.5 mm audio jack with its turned collar."""
    s = [(circle(r, 16), y), (circle(r, 16), y + ln - 0.5), (circle(r - 0.5, 16), y + ln), (circle(bore + 0.4, 16), y + ln)]
    s += [(circle(bore, 16), y + ln - 0.4), (circle(bore, 16), y - 1.5)]
    return [turned("ajack", s, m[mat], x, z), plate("ahole", circle(bore, 16), x, z, y - 1.4, m["black"])]


def rj45(m, x, z, y, w=15.6, h=13.4, mat="steel", up=False):
    """8P8C jack, latch slot down unless `up`: housing, stepped opening, eight gilt contacts."""
    f = -1 if up else 1
    body = geo.box("rj", (w, 12, h), (x, y - 5.5, z - h / 2), m[mat], 0.4, 1)
    o = [(-5.9, 3.4), (5.9, 3.4), (5.9, -3.0), (3.0, -3.0), (3.0, -4.3), (1.6, -4.3), (1.6, -5.4)]
    o += [(-1.6, -5.4), (-1.6, -4.3), (-3.0, -4.3), (-3.0, -3.0), (-5.9, -3.0)]
    pts = [(px + x, f * (pz + 0.9) + z) for px, pz in o]
    geo.cut(body, [geo.prism("c", pts, "y", y - 10.5, y + 3, None)], m["black"])
    out = [body]
    for i in range(8):
        cx = x + (i - 3.5) * 1.02
        out.append(geo.box("rjc", (0.45, 7, 0.4), (cx, y - 5.2, z + f * 2.9 - 0.2), m["gold"], 0))
    return out


def iec_outline(w, h, chamfer, r=1.6, down=True):
    """Appliance coupler: rectangle with two chamfered corners, at the bottom when `down`."""
    s = -1 if down else 1
    p = [(w / 2, -s * h / 2), (-w / 2, -s * h / 2), (-w / 2, s * (h / 2 - chamfer)), (-w / 2 + chamfer, s * h / 2)]
    p += [(w / 2 - chamfer, s * h / 2), (w / 2, s * (h / 2 - chamfer))]
    return rounded(p, r, 2)


def blades(m, x, z, y, down=True):
    """The three pins of a C14 inlet; the earth pin is on the chamfered side."""
    s = -1 if down else 1
    out = []
    for dx, dz, ln in ((-7, -s * 2.0, 15), (7, -s * 2.0, 15), (0, s * 2.0, 17)):
        out.append(geo.box("blade", (2.0, ln, 4.0), (x + dx, y - 17 + ln / 2, z + dz - 2.0), m["steel"], 0.5, 1))
    return out



def grip(name, stations, mat, x=0.0, z=0.0, cap=True):
    """Moulded plug body: (width, height, radius, y) stations, rounded section."""
    loops = [geo.xz(geo.rrect(w, h, min(r, w * 0.49, h * 0.49), 2, x, z), y) for w, h, r, y in stations]
    ob = geo.loft(name, loops, mat, True, cap)
    geo.shade(ob, math.radians(38))
    return ob


def relief(d, y0, y1, ribs=4, d1=None):
    """Stations of a ribbed strain relief tapering to d1."""
    d1 = d1 or d * 0.8
    out = []
    step = (y1 - y0) / ribs
    for i in range(ribs):
        q = d + (d1 - d) * i / ribs
        y = y0 + i * step
        out += [(q, q, q, y), (q, q, q, y + step * 0.62), (q * 0.88, q * 0.88, q, y + step * 0.66), (q * 0.88, q * 0.88, q, y + step * 0.98)]
    return out


def iec_plug(m, x, z, y, male=False, mat="black"):
    """C13 cord connector (or the C14 cord plug), seated: the grip outside the recess. Cord leaves at y + 58."""
    w, h = (27, 21) if male else (23.5, 16.5)
    s = [(w, h, 3, y - 6), (w, h, 3, y + 3), (w + 1.5, h + 3, 4, y + 3.2), (w + 1.5, h + 3, 4, y + 17)]
    s += [(w - 2, h + 1, 5, y + 22), (16, 15, 6, y + 34), (12.5, 12.5, 6, y + 37)] + relief(10.5, y + 37.2, y + 58, 4, 8.4)
    return grip("iecplug", s, m[mat], x, z)


def minidin_plug(m, x, z, y, mat="cable", grip_mm=22):
    """Moulded mini-DIN plug: collar, squarish body, short relief. Cord leaves at y + grip_mm + 10."""
    s = [(10.5, 10.5, 5.2, y), (10.5, 10.5, 5.2, y + 3.4), (12.6, 11.4, 2.6, y + 4), (12.6, 11.4, 2.6, y + grip_mm)]
    s += [(9.6, 9.0, 3, y + grip_mm + 1.6)] + relief(7.8, y + grip_mm + 1.8, y + grip_mm + 10, 2, 6.6)
    tip = turned("mdtip", [(circle(4.6, 14), y - 1.0), (circle(4.6, 14), y + 0.4)], m["steel"], x, z)
    return [grip("mdplug", s, m[mat], x, z), tip]


def dsub_plug(m, x, z, y, w, h, ln, mat="cable", screws=47.04, cord=9.0, thumb=2.4, out=18):
    """Moulded D-sub plug: steel nose, body, two thumbscrews, relief. Cord leaves at y + ln + 16."""
    s = [(w, h, 1.6, y + 5.6), (w, h, 1.6, y + ln - 2), (w - 3, h - 2, 1.8, y + ln)]
    p = [grip("dplug", s, m[mat], x, z)]
    p.append(grip("drelief", relief(cord + 4, y + ln - 0.5, y + ln + 16, 3, cord + 1), m[mat], x, z))
    p.append(geo.box("dnose", (w - 1, 5.6, h - 1.2), (x, y + 2.9, z - (h - 1.2) / 2), m["steel"], 0.6, 1))
    for q in (-1, 1):
        c = [(pt, yy) for pt, yy in ((circle(thumb, 10), y + ln - 1), (circle(thumb, 10), y + ln + out - 0.6), (circle(thumb - 0.6, 10), y + ln + out))]
        p.append(turned("dthumb", c, m[mat], x + q * screws / 2, z, False, True))
    return p
