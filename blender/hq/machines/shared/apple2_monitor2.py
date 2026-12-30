"""Apple Monitor II (A2M2010), 12 in green monochrome. Own frame: front of the case at y = 0, middle of the
width at x = 0, feet on z = 0. Sizes and sources: rows "Monitor II" of apple2e/sources.md.

`prints(put, stick)` draws the artwork (art stage); `monitor(m, arts)` gives (parts, glass). CORD is where the
captive mains lead leaves, VIDEO the face of the video input. Materials: case (beige), taupe (tilting bezel), grey (rear housing),
sheet (opaque prints and swatches), decal, screen, tube.
"""

import math

import art
import geo
from commodore import bowed
from machines.apple2e import marks as mk
from machines.shared import apple2_monitor2_rear as low
from machines.shared.disk2 import label

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, FOOT = 376.0, 274.0, 4.0
SEAM, TOP, KNEE, BACK = 28.0, 143.0, 138.0, 209.0  # depth of the seam, end of the flat top, height and depth of the knee
CX, CZ = -15.5, 136.5 + FOOT  # middle of the tube
OPEN = (252.0, 193.0, 14.0, 4.0)  # tube opening: w, h, corner radius, bow of the sides
RADIUS, APEX = 430.0, 3.0  # the glass
RASTER = (239.0, 179.0)
CORD = (low.MAINS[0], BACK + 5.5, low.MAINS[1])
VIDEO = (low.ROW[3], BACK - 1.0, low.LOW)  # face of the video input
R0, R1 = -154.0, 97.0  # rear opening, x


# --- art stage -------------------------------------------------------------


def rating(k=14):
    """Green and black rear label, 93 x 44 mm, without its serial number."""
    q = k * 2
    im = art.Image.new("RGB", (93 * q, 44 * q), (119, 160, 137))
    d, ink = art.ImageDraw.Draw(im), (30, 38, 36)
    d.rectangle((0, 0, 93 * q, 9.4 * q), fill=(22, 24, 22))
    mk.lockup(im, 5.2 * q, 4.0 * q, 3.0 * q, (176, 180, 174), "apple computer", 35 * q)
    d.line((37 * q, 9.4 * q, 37 * q, 44 * q), fill=ink, width=round(0.35 * q))
    for y, s, w in ((14.2, "Model A2M2010", 21.6), (20.2, "Green Phosphor", 22.8), (26.1, "Rating: 120 VAC", 22.0),
                    (29.1, "60 Hz, 0.3A", 15.4), (34.9, "Serial No:", 13.8), (42.2, "P/N 825-0560-B", 17.2)):  # fmt: skip
        mk.txt(d, 5.0 * q, y * q, s, (1.7 if y > 40 else 2.05) * q, ink, fit=w * q)
    d.rectangle((41.4 * q, 11.6 * q, 86.6 * q, 19.4 * q), outline=ink, width=round(0.35 * q))
    mk.txt(d, 45.8 * q, 15.2 * q, "FCC ID: BCG7Y6MONITOR II", 2.05 * q, ink, "Helvetica:bold", fit=36.6 * q)
    mk.txt(d, 53.8 * q, 18.0 * q, "MADE IN KOREA", 2.0 * q, ink, fit=21.6 * q)
    for i, (s, w) in enumerate((("Certified to comply with the limits for a", 45.6), ("Class B computing device pursuant to", 45.8),
                                ("Subpart J of Part 15 of FCC rules.", 40.8), ("See instructions if interference to", 40.2), ("radio reception is suspected.", 35.2))):  # fmt: skip
        mk.txt(d, 41.2 * q, (21.4 + 2.72 * i) * q, s, 1.85 * q, ink, fit=w * q)
    for y, s, w in ((36.4, "Apple Computer", 15.2), (38.8, "20525 Mariani Ave.", 18.0), (41.5, "Cupertino, CA 95014", 19.6)):
        mk.txt(d, 41.6 * q, y * q, s, 1.55 * q, ink, fit=w * q)
    mk.txt(d, 75.4 * q, 33.9 * q, "EDP EQUIPMENT", 1.4 * q, ink, fit=16.2 * q)
    mk.ul(d, 85 * q, 37.8 * q, 3.1 * q, ink)
    mk.txt(d, 80.4 * q, 43.0 * q, "LISTED 45J4", 1.4 * q, ink, fit=10.4 * q)
    d.rectangle((29.8 * q, 38.6 * q, 33.6 * q, 42.4 * q), fill=ink)
    mk.txt(d, 30.8 * q, 41.8 * q, "S", 2.6 * q, (119, 160, 137), "Helvetica:bold")
    return mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 1.8 * k)


def moulded(w, h, draw, k=16):
    """A sign moulded into the plastic: a thin dark line with a light one just below it."""
    q = k * 2
    m = art.Image.new("L", (round(w * q), round(h * q)), 0)
    d = art.ImageDraw.Draw(m)
    d.rounded_rectangle((0.3 * q, 0.3 * q, (w - 0.3) * q, (h - 0.5) * q), 1.0 * q, outline=255, width=round(0.35 * q))
    draw(d, q)
    m = m.resize((m.width // 2, m.height // 2), art.Image.LANCZOS)
    out = art.Image.new("RGBA", m.size, (236, 228, 205, 0))
    low = art.Image.new("L", m.size, 0)
    low.paste(m, (0, round(0.32 * k)))
    out.putalpha(low.point(lambda v: v * 7 // 10))
    dark = art.Image.new("RGBA", m.size, (84, 74, 56, 0))
    dark.putalpha(m.point(lambda v: v * 7 // 10))
    return art.Image.alpha_composite(out, dark)


def prints(put, stick):
    stick("m2_label", rating())
    stick("m2_caution", low.caution())
    low.signs(moulded, put)
    im = art.Image.new("RGB", (660, 528), (196, 194, 188))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 659, 527), 58, outline=(66, 60, 48), width=17)  # the plate lies a little below the case
    pic = mk.rainbow(1100).resize((590, 520), art.Image.LANCZOS)  # a little broader than on the Disk II, as photographed
    im.paste(pic, (330 - 292, 264 - 256), pic)
    stick("m2_badge", mk.corners(im.resize((330, 264), art.Image.LANCZOS), 30))

    def line(d, q, *p, w=0.35):
        d.line([(x * q, y * q) for x, y in p], fill=255, width=round(w * q))

    def tilt(way):
        def f(d, q):
            line(d, q, (3.2, 2.2), (11, 2.2))
            y0, y1 = (6.4, 3.4) if way == "up" else (3.4, 6.2)
            line(d, q, (4.6, y0), (7.1, y1), (9.6, y0))
        return f

    def power(d, q):
        d.ellipse((2.0 * q, 1.7 * q, 12.2 * q, 11.9 * q), outline=255, width=round(0.35 * q))
        d.rectangle((6.5 * q, 4.2 * q, 7.7 * q, 9.6 * q), outline=255, width=round(0.3 * q))

    def contrast(d, q):
        d.ellipse((2.0 * q, 1.7 * q, 12.2 * q, 11.9 * q), outline=255, width=round(0.35 * q))
        d.arc((3.3 * q, 3.0 * q, 10.9 * q, 10.6 * q), 90, 270, fill=255, width=round(0.35 * q))
        line(d, q, (7.1, 3.0), (7.1, 10.6))

    put("m2_up", moulded(14.2, 8.0, tilt("up")))
    put("m2_down", moulded(14.2, 8.0, tilt("down")))
    put("m2_power", moulded(14.2, 13.6, power))
    put("m2_contrast", moulded(14.2, 13.6, contrast))


# --- geometry --------------------------------------------------------------


def frame(m):
    """Front moulding: 28 mm deep, open round the tilting bezel, with the seam of the control strip."""
    z = FOOT + H / 2

    def lp(i, y, r):
        return geo.xz(geo.rrect(W - 2 * i, H - 2 * i, max(r - i * 0.4, 0.6), 5, 0, z), y)

    x0, x1, z0, z1 = -170.4, 135.2, 18.2 + FOOT, 258.4 + FOOT

    def op(i, y):
        return geo.xz(geo.rrect(x1 - x0 + 2 * i, z1 - z0 + 2 * i, 3 + i, 5, (x0 + x1) / 2, (z0 + z1) / 2), y)

    loops = [lp(2.4, SEAM, 5), lp(0.6, SEAM, 5), lp(0, SEAM - 0.6, 5)]
    loops += [lp(i, y, 5) for i, y in reversed(geo.edge_arc(2.4, 3))] + [op(3.2, 0), op(0.8, 1.6), op(0, 2.6), op(0, 26)]
    p = [geo.loft("frame", loops, m["case"], closed=True)]
    # seam of the control strip: one groove down the front and over the top
    t = FOOT + H
    for d, w, mat in ((0.35, 0.75, m["case"]), (1.4, 0.35, m["groove"])):  # eased edges, then the groove itself
        path = [(-3, FOOT - 3), (d, FOOT - 3), (d, t - 3.4), (d + 0.6, t - 2.1), (d + 1.9, t - d), (SEAM + 3, t - d), (SEAM + 3, t + 3), (-3, t + 3)]
        geo.cut(p[0], [geo.prism("s", path, "x", 154.6 - w, 154.6 + w, None)], mat)
    return p


def notch(m, ob):
    """Push switch in its notch at the top right corner; a green lamp shows on the back wall just above it."""
    z = FOOT + H
    x0, x1 = 160.2, 184.2
    y1 = 15.8
    p = []
    p.append(geo.box("push", (20.6, 8.4, 6.8), (170.4, 6.4, z - 10.4), m["taupe"], 0.8, 2))
    p.append(geo.box("lamp", (6.4, 0.8, 2.6), (169.0, y1 - 0.2, z - 6.6), m["lamp"], 0.2, 1))
    geo.cut(ob, [geo.box("s", (x1 - x0, y1 + 10, 14), ((x0 + x1) / 2, y1 / 2 - 5, z - 10.4), None, 0)], m["case"])
    return p


def bezel(m, arts):
    """Tilting taupe moulding. Its inner lip runs back to the curved glass, so no gap opens at the corners."""
    w, h, r, bow = OPEN
    p = []

    def lip(dy, grow=0.0):
        q = bowed(w + grow, h + grow, r, 0, CZ, bow, 8, 8)
        return [Vector((a.x + CX, geo.tube_y(a.x, a.z, CZ, APEX, RADIUS) + dy, a.z)) for a in q]

    def ring(rw, rh, rr, y, cz=136.0 + FOOT, cx=CX):
        return [Vector((a.x + cx, a.y, a.z)) for a in bowed(rw, rh, rr, y, cz, 0, 8, 8)]

    loops = [lip(1.0), lip(-1.6), lip(-2.2, 1.2)]
    loops += [ring(280, 206.5, 5, 0.6), ring(281.6, 208, 5.6, 0.0)]
    loops += [ring(293.4, 231.0, 3.5, 0.0, 137 + FOOT), ring(296.4, 234.4, 4.4, 1.2, 137 + FOOT), ring(297.4, 236, 5, 3.4, 137 + FOOT), ring(297.4, 236, 5, 26, 137 + FOOT)]
    ob = geo.loft("bezel", loops, m["taupe"], False, False)
    geo.shade(ob, math.radians(28))
    p.append(ob)
    for x0, x1, z0, z1 in ((-184, -160, 6, 262), (128, 184, 6, 262), (-160, 128, 250, 262), (-160, 128, 6, 22)):  # shade behind the gap round it
        p.append(geo.face("fill_gap", [(x0, 24.5, FOOT + z0), (x1, 24.5, FOOT + z0), (x1, 24.5, FOOT + z1), (x0, 24.5, FOOT + z1)], (0, -1, 0), m["void"]))
    for n, z in (("m2_up", 246.9), ("m2_down", 25.6)):
        p.append(geo.decal("d", 14.2, 8.0, (-14.8, -0.06, z + FOOT), (1, 0, 0), (0, 0, 1), m["decal"], arts[n][0]))
    def rim(dw, r, d):
        return [Vector((a.x + CX, geo.tube_y(a.x, a.z, CZ, APEX, RADIUS) + d, a.z)) for a in bowed(w - dw, h - dw, r, 0, CZ, bow, 8, 8)]

    p.append(geo.loft("mask", [rim(-1.4, 14, -0.5), rim(4.4, 17, -0.45)], m["void"], False, False))  # dark edge of the glass
    glass, edge = geo.crt_face(w + 26, h + 26, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 16, corner=11)
    for o in (glass, edge):
        geo.move(o, (CX, 0, 0))
    p.append(edge)
    return p, glass


def shell(m):
    """Rear case: flat top, slope down to the knee, upright lower back with a big opening for the grey housing."""
    f, y0 = FOOT, SEAM + 1.0
    prof = [(y0, f), (y0, f + H), (TOP, f + H), (BACK, f + KNEE), (BACK, f)]
    ob = geo.prism("shell", prof, "x", -W / 2, W / 2, m["case"])
    geo.bevel(ob, 4.0, 4, 20)
    inner = [(y0 + 3, f + 3), (y0 + 3, f + H - 3), (TOP - 2, f + H - 3), (BACK - 3, f + KNEE - 1), (BACK - 3, f + 3)]
    geo.cut(ob, [geo.prism("s", inner, "x", -W / 2 + 3, W / 2 - 3, None)], m["grey"])
    geo.cut(ob, [geo.box("s", (300, 20, 240), (CX, SEAM + 2, CZ - 120), None, 0)], m["grey"])  # the tube reaches through its front
    hole = geo.rrect(R1 - R0, 254 - 17, 4, 4, (R0 + R1) / 2, f + (254 + 17) / 2)
    geo.cut(ob, [geo.prism("s", hole, "y", 100, 260, None)], m["case"])
    neck = [geo.xz(geo.rrect(W - 5, H - 5, 4, 5, 0, f + H / 2), y) for y in (SEAM - 3, SEAM + 4)]
    return [ob, geo.loft("neck", neck, m["neck"], False, False)]


def housing(m, arts):
    """Grey rear housing: slotted wall behind the opening and the box that tilts with the tube."""
    f, p = FOOT, []
    n = Vector((0, H - KNEE, BACK - TOP)).normalized()
    down = Vector((0, BACK - TOP, KNEE - H)).normalized()
    o = Vector((0, TOP, f + H)) - n * 17

    def on(x, z, d=0.0):
        """Point of the slotted wall at height z."""
        t = (f + z - o.z) / down.z
        return Vector((x, 0, 0)) + o + down * t + n * d

    a, b = R0 + 0.6, R1 - 0.6
    wall = geo.hull("wall", [on(a, 262), on(b, 262), on(b, 113), on(a, 113)], [on(a, 262, -2), on(b, 262, -2), on(b, 113, -2), on(a, 113, -2)], m["grey"])
    slots = []
    for xs in ([79.8 - 6.58 * i for i in range(10)], [-73.4 - 6.8 * i for i in range(10)]):
        for x in xs:
            c = []
            for d in (4, -6):
                c.append([on(x + u, 227, d) + down * v for u, v in geo.rrect(3.5, 43, 1.7, 3)])
            slots.append(geo.loft("s", c, None))
    geo.cut(wall, slots, m["grey"])
    grip = [[on(x, 227, d) + down * v for x, v in ((48, -31), (-52, -31), (-52, -60), (48, -60))] for d in (4, -6)]
    geo.cut(wall, [geo.loft("s", grip, None)], m["grey"])  # finger grip at the top
    p.append(geo.face("gripback", [on(x, 227, -4) + down * v for x, v in ((50, -29), (-54, -29), (-54, -38), (50, -38))], n, m["grey"]))
    for x in (78, -129):  # deep screw holes
        p.append(geo.face("fill_screw", [on(x + u, 227, 0.1) + down * (v - 29.5) for u, v in geo.rrect(8.4, 8.4, 4.1, 3)], n, m["void"]))
    p.append(wall)
    for u0, u1 in ((a, -71.0), (18.0, b)):  # close behind the slots, so that the far version finds it
        p.append(geo.face("fill_vent", [on(u0, 262, -3.4), on(u1, 262, -3.4), on(u1, 198, -3.4), on(u0, 198, -3.4)], n, m["void"]))
    p += low.lower(m, arts)
    for x, s in ((a, 1), (b, -1)):  # cheeks between the wall and the edge of the opening
        p.append(geo.face("cheek", [on(x, 262), on(x, 138), on(x, 138, 15), on(x, 262, 15)], (s, 0, 0), m["grey"]))
        p.append(geo.face("cheek", [(x, 150, f + 96), (x, BACK - 1, f + 96), (x, BACK - 1, f + 142), (x, 150, f + 142)], (s, 0, 0), m["grey"]))
    x0, x1 = -142.0, 86.5
    y = [150.0, 313.0, 316.0]
    lo = [[(a + 2, y[0], 66), (b - 2, y[0], 66), (b - 2, y[0], 198), (a + 2, y[0], 198)], [(x0, y[2], 93.5), (x1, y[2], 93.5), (x1, y[1], 175), (x0, y[1], 175)]]
    box = geo.loft("housing", [[Vector((q[0], q[1], q[2] + f)) for q in r] for r in lo], m["grey"])
    geo.bevel(box, 2.4, 3, 30)
    p.append(box)
    tilt = Vector((0, y[1] - y[2], 175 - 93.5)).normalized()
    c = Vector((-2.2, 314.7, 128.6 + f)) + Vector((0, 1, 0)) * 0.12
    p.append(label(m, arts, "m2_badge", 19.6, 15.7, 1.6, c, (-1, 0, 0), tilt))
    c = on((18.1 - 74.9) / 2, 226.6, 0.12)
    p.append(label(m, arts, "m2_label", 93, 44, 1.8, c, (-1, 0, 0), -down))
    return p


def side(m, ob):
    """Contrast wheel: a bowed roller nearly filling an opening that runs from the seam forward, in a shallow field."""
    x, z = W / 2, FOOT + 131.4
    geo.cut(ob, [geo.box("s", (4, 24, 22.6), (x + 1.2, 18.2, z - 11.3), None, 0)], m["case"])
    geo.cut(ob, [geo.box("s", (20, 22, 18.8), (x, 20.4, z - 9.4), None, 0)], m["void"])
    r = 22.0
    arc = [(x + 0.5 - r + r * math.cos(q), z + r * math.sin(q)) for q in (math.asin(8.7 / r) * k / 6 for k in range(-6, 7))]
    ob = geo.prism("wheel", [*arc, (x - 6, z + 8.7), (x - 6, z - 8.7)], "y", 10.2, 27.2, m["taupe"])
    geo.shade(ob, math.radians(20))
    return [ob]


def monitor(m, arts):
    p = frame(m)
    p += notch(m, p[0])
    bez, glass = bezel(m, arts)
    p += bez + shell(m) + housing(m, arts) + side(m, p[0])
    for n, z in (("m2_power", 254.6), ("m2_contrast", 137.4)):
        p.append(geo.decal("d", 14.2, 13.6, (172.8, -0.06, z + FOOT), (1, 0, 0), (0, 0, 1), m["decal"], arts[n][0]))
    p.append(label(m, arts, "m2_badge", 19.4, 15.6, 1.6, (172.6, -0.08, 23.4 + FOOT), (1, 0, 0), (0, 0, 1)))
    for x in (-150, -90, 90, 150):
        for y in (30, 180):
            p.append(geo.cylinder("foot", 9, 0, FOOT + 0.4, "z", m["rubber"], (x, y), 12))
    return p, glass


def far(mat):
    """Silhouette solids. The front lies 1 mm back, or the signs would take their ground colour from it."""
    f = FOOT
    body = geo.prism("f", [(1, f), (1, f + H), (TOP, f + H), (BACK, f + KNEE), (BACK, f)], "x", -W / 2, W / 2, mat)
    r = [geo.xz(geo.rrect(a, b, c, 3, CX, CZ), y) for a, b, c, y in ((281, 208, 5, -2), (258, 199, 14, 12), (258, 199, 14, 34))]
    geo.cut(body, [geo.loft("s", r, None)], mat)
    lo = [[(R0, 150, 58 + f), (R1, 150, 58 + f), (R1, 150, 198 + f), (R0, 150, 198 + f)], [(-142, 316, 93 + f), (86, 316, 93 + f), (86, 313, 175 + f), (-142, 313, 175 + f)]]
    return [body, geo.loft("f", [[Vector(q) for q in r] for r in lo], mat)]
