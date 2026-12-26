"""Apple Disk II (A2M0003). Own frame: front plane at y = 0, middle of the width at x = 0, feet on z = 0.

Sizes and sources: rows "Disk II" of apple2e.sources.md. `prints(put, stick, number)` draws the artwork (art
stage), `drive(m, arts, number)` gives {"cover": [...], "front": [...], "base": [...]}.
Materials: cream (painted steel), bface (black grained face), sheet (opaque prints and swatches), decal, steel.

How it opens: order 1 `cover`, 4 screws in the bottom lips, 240 mm forward off the base with the front fixed to the base.
"""

import art
import geo
from machines import apple2e_marks as mk
from parts import wide

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, D, H, FOOT = 155.0, 220.0, 96.0, 3.0
SLOTS = [113.6 + 10.22 * i for i in range(9)]
HINGE = (16.6, 71.5)  # y, z of the door's axle: it sits deep, so the open door lies half inside the drive
CORD = (-52.2, D - 12.0, 91.5)  # where the ribbon leaves, middle of its width


# --- art stage -------------------------------------------------------------


def warning(k=13):
    """Red rear label, 87.5 x 72.7 mm, without a serial number."""
    im = art.Image.new("RGB", (round(87.5 * k * 2), round(72.7 * k * 2)), (190, 30, 44))
    d, k2 = art.ImageDraw.Draw(im), k * 2
    cream, red = (229, 226, 214), (176, 34, 44)

    def r(x0, y0, x1, y1, rad, c):
        d.rounded_rectangle((x0 * k2, y0 * k2, x1 * k2, y1 * k2), rad * k2, fill=c)

    r(4.4, 6.1, 65.5, 33.4, 1.4, cream)
    mk.poly(d, [(64, 12), (72.6, 12), (72.6, 7.4), (74.2, 6.0), (75.6, 6.6), (81.6, 18.9), (81.6, 20.3), (75.4, 33.0), (73.8, 33.6), (72.6, 32.2), (72.6, 28), (64, 28)], k2, cream)
    for y0, y1 in ((4, 16.8), (23.2, 36)):  # the two round bites that make the arrow
        r(65.5, y0, 72.7, y1, 3.55, (190, 30, 44))
    r(64, 3.6, 74, 6.1, 0, (190, 30, 44))
    r(64, 33.4, 74, 36.4, 0, (190, 30, 44))
    for x, y, w, h, s, b in ((23.6, 14.8, 24, 4.0, "WARNING", ":bold"), (10.6, 20.2, 50.4, 3.6, "CONNECT THIS CABLE", ""),
                             (13.8, 25.7, 45, 3.6, "ONLY TO THE APPLE", ""), (9.0, 31.1, 53.6, 3.6, "DISK II INTERFACE CARD", "")):  # fmt: skip
        mk.txt(d, x * k2, y * k2, s, h * k2, red, "Helvetica" + b, fit=w * k2)
    mk.lockup(im, 11.6 * k2, 38.7 * k2, 3.55 * k2, cream, "apple computer inc.", 56.4 * k2)
    d.ellipse((20.2 * k2, 43.0 * k2, 23.4 * k2, 46.2 * k2), outline=cream, width=round(0.45 * k2))
    mk.txt(d, 21.05 * k2, 45.4 * k2, "R", 1.6 * k2, cream, "Helvetica:bold")
    for x, y, w, h, s in ((12.0, 50.7, 43.0, 2.7, "10260 BANDLEY DRIVE"), (12.0, 55.2, 62.6, 2.7, "CUPERTINO, CALIFORNIA  95014"),
                          (6.4, 69.9, 11.6, 2.6, "DISK II"), (54.0, 69.9, 25.6, 2.6, "MADE IN USA")):  # fmt: skip
        mk.txt(d, x * k2, y * k2, s, h * k2, cream, "Helvetica:bold", fit=w * k2)
    r(5.9, 57.8, 81.0, 66.0, 0.8, cream)
    mk.txt(d, 13.4 * k2, 61.4 * k2, "MODEL NO.: A2M0003", 2.3 * k2, red, fit=37.8 * k2)
    mk.txt(d, 13.4 * k2, 64.8 * k2, "SERIAL NO.:", 2.3 * k2, red, fit=21.6 * k2)
    return mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 3 * k)


def fcc(k=12):
    """The two white bottom labels: 75 x 18 and 88 x 25 mm."""
    out = []
    for w, h in ((75, 18), (88, 25)):
        im = art.Image.new("RGB", (w * k * 2, h * k * 2), (226, 225, 222))
        d, q, ink = art.ImageDraw.Draw(im), k * 2, (38, 34, 74) if w == 75 else (34, 34, 38)
        if w == 75:
            d.rounded_rectangle((3 * q, 3.4 * q, 71 * q, 14.6 * q), 1.2 * q, outline=ink, width=round(0.5 * q))
            mk.txt(d, 12 * q, 8.3 * q, "APPLE COMPUTER, INC.", 3.2 * q, ink, "Futura", fit=50 * q)
            mk.txt(d, 12 * q, 13.2 * q, "FCC ID:  BCG9GRDISK2", 3.2 * q, ink, "Futura", fit=50 * q)
            mk.txt(d, 58.6 * q, 16.9 * q, "825-0201-A", 1.3 * q, ink, fit=10 * q)
        else:
            for i, s in enumerate(("\u201cCertified to comply with the limits for", "a Class B computing device pursuant", "to Subpart J of Part 15 of FCC Rules.",
                                   "See instructions if interference to radio", "reception is suspected.\u201d")):  # fmt: skip
                mk.txt(d, 3.6 * q, (4.6 + 3.95 * i) * q, s, 2.2 * q, ink, "Futura", fit=(50 if i == 4 else 80) * q)
            mk.txt(d, 67.6 * q, 22.6 * q, "825-0109-A", 1.7 * q, ink, fit=15 * q)
        out.append(mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 1.5 * k))
    return out


def prints(put, stick):
    """`put` takes see-through decals, `stick` opaque prints: (name, picture)."""
    stick("d2_warn", warning())
    for n, im in zip(("d2_fcc", "d2_cert"), fcc(), strict=True):
        stick(n, im)
    k = 40
    im = art.Image.new("RGBA", (round(mk.DISK2_MM[0] * k), round(mk.DISK2_MM[1] * k)), (*mk.WHITE, 0))
    d = art.ImageDraw.Draw(im)
    for q in mk.DISK2:
        d.polygon([((x - 120) / 995 * im.width, (y - 690) / 278 * im.height) for x, y in mk.soft(q)], fill=(*mk.WHITE, 255))
    put("d2_word", im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS))
    put("d2_apple", mk.rainbow(600, mk.DISK).crop((66, 30, 528, 564)))
    im = art.Image.new("RGBA", (round(17.2 * k), round(4.6 * k)), (*mk.WHITE, 0))
    d = art.ImageDraw.Draw(im)
    mk.txt(d, 0.2 * k, 3.7 * k, "IN USE", 2.5 * k, (*mk.WHITE, 255), "Futura", fit=10.0 * k)
    d.polygon([(12.6 * k, 0.1 * k), (17.0 * k, 2.25 * k), (12.8 * k, 4.4 * k)], fill=(*mk.WHITE, 255))
    put("d2_use", im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS))
    for n in "12":
        im = art.Image.new("RGB", (round(30.2 * k), round(29.2 * k)), (37, 38, 42))
        d = art.ImageDraw.Draw(im)
        mk.txt(d, 6.6 * k, 16.4 * k, "DRIVE", 2.9 * k, mk.WHITE, "Futura:bold", fit=10.4 * k)
        if n == "1":  # broad stem with a square flag
            d.polygon([((21.8 + a) * k, (12.0 + b) * k) for a, b in ((0, 0.6), (0.7, 0), (2.8, 0), (2.8, 7.5), (1.15, 7.5), (1.15, 1.7), (0, 1.7))], fill=mk.WHITE)
        else:
            mk.txt(d, 21.0 * k, 19.5 * k, n, 7.6 * k, mk.WHITE, "Futura:bold", fit=5.2 * k)
        stick("d2_no" + n, im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS))


# --- geometry --------------------------------------------------------------


def label(m, arts, name, w, h, r, at, right, up):
    """Opaque print with round corners."""
    from commodore import rounded

    return rounded({"plate": m["sheet"]}, arts, name, w, h, r, at, right, up)


def cover(m):
    """Sheet-steel wrap: top and sides in one, lips folded under, two shallow panels pressed in the top."""
    t, z0, z1, x = 1.4, FOOT, H, W / 2

    def ring(i, r):
        return geo.rrect(W - 2 * i, z1 - z0 - 2 * i, (3.2 - r, 3.6 - r, 3.6 - r, 3.2 - r), 4, 0, (z0 + z1) / 2)

    out, inn = ring(0, 0), ring(t, t)
    lip = x - 25  # the folded lips are 25 mm wide; between them the section is open
    # one open band: right lip - side - top - side - left lip, outside then back inside (rrect starts at the lower right)
    band = [(lip, z0), *out, (-lip, z0)] + [(lip, z0 + t), *inn, (-lip, z0 + t)][::-1]
    ob = geo.loft("cover", [geo.xz(band, 0.4), geo.xz(band, D)], m["cream"])
    w, low = 2.3, 63.6  # nine slots a side, over the edge and down the flank
    for s in (-1, 1):
        flank = [geo.prism("s", geo.rrect(2 * w, z1 + 6 - low, w, 2, y, (z1 + 6 + low) / 2), "x", s * (x - 5), s * (x + 5), None) for y in SLOTS]
        geo.cut(ob, flank, m["cream"])
        geo.cut(ob, [geo.prism("s", geo.rrect(20, 2 * w, w, 2, s * 76.4, y), "z", z1 - 5, z1 + 5, None) for y in SLOTS], m["cream"])
    for y0, y1, w in ((19.6, 90, 101), (114.5, 190, 105)):
        step = [geo.xy(geo.rrect(w - 2 * i, y1 - y0 - 2 * i, 5, 4, 0, (y0 + y1) / 2), z) for i, z in ((-0.6, z1 + 0.6), (0, z1), (0.7, z1 - 0.7))]
        geo.cut(ob, [geo.loft("s", step, None)], m["cream"])
    return ob


def front(m, arts, number):
    """Black moulded face, 1.5 mm behind the edge of the cover."""
    from commodore import paint

    f, x = 1.6, W / 2 - 1.9
    z0, z1 = 5.4, H - 1.6
    body = [(f + 13, z0), (f, z0), (f, 49.9), (f - 1.0, 50.6), (f - 1.0, 52.6), (f + 4.6, 56.2), (f + 12, 56.2), (f + 12, 60.6), (f + 3.6, 60.6), (f - 1.0, 63.2), (f - 1.0, 65.8), (f, 66.4), (f, z1), (f + 13, z1)]
    face = geo.prism("face", body, "x", -x, x, m["bface"])
    p = [face]
    for s in (-1, 1):  # the bevelled pocket ends short of the edges
        end = [(f + 8, 50.2), (f - 0.6, 50.2), (f - 1.0, 50.6), (f - 1.0, 65.8), (f + 8, 65.8)]
        a, b = sorted((s * x, s * 69.6))
        p.append(geo.prism("cheek", end, "x", a, b, m["bface"], 0.3, 1))
    # finger recess under the door
    geo.cut(face, [geo.box("s", (39.0, 30, 41), (-0.9, f + 14.6, 25), None, 1.2, 2)], m["bface"])
    paint(face, m["black"], lambda q: q.center.z < 49.8)  # smooth below the slot, crackled above
    paint(face, m["void"], lambda q: q.center.y > f + 6 and 55.8 < q.center.z < 61)  # the slit itself
    curve = [(f + 0.3, 25), (f + 6, 26.4), (f + 12, 30), (f + 17, 35.6), (f + 20, 42)]
    p.append(geo.prism("ramp", [*curve, (f + 24, 42), (f + 24, 23.6), (f + 0.3, 23.6)], "x", -20.4, 18.6, m["bface"]))
    for x0, x1 in ((-22.4, -20.4), (18.6, 20.6)):
        p.append(geo.box("jamb", (x1 - x0, 11.6, 69), ((x0 + x1) / 2, f + 18.4, 24), m["black"], 0))
    p.append(geo.box("throat", (44, 1, 30), (-0.9, f + 24.5, 24), m["void"], 0))
    # door, hinged at the top, with the crease that runs on from the face
    door = [(f + 6, 88.4), (f + 0.4, 88.4), (f - 0.5, 87.5), (f - 0.5, 66.6), (f - 1.5, 65.8), (f - 1.5, 51.2), (f - 0.8, 50.4), (f + 6, 50.4)]
    geo.cut(face, [geo.box("s", (40.2, 5, 40), (-0.9, f + 0.9, 49.6), None, 0)], m["void"])
    room = geo.cylinder("s", 22.7, -21, 19.2, "x", None, HINGE, 48)  # what the door sweeps as it turns
    geo.cut(face, [geo.box("s", (40.2, 30, 38.9), (-0.9, f + 10, 49.6), None, 0)], m["void"])
    geo.cut(face, [room], m["void"])
    p.append(geo.prism("door", door, "x", -20.0, 18.2, m["bface"], 0.5, 2))
    hy, hz = HINGE
    for x0, x1 in ((-19.4, -17.6), (15.8, 17.6)):  # the arms that carry it
        p.append(geo.prism("doorarm", [(f + 5, 61), (hy + 3, 67), (hy + 4, 75), (f + 5, 84)], "x", x0, x1, m["black"]))
    p += [geo.cylinder("doorarm", 1.5, x0, x1, "x", m["groove"], (hy, hz), 8) for x0, x1 in ((-20.0, -17.0), (15.2, 18.2))]
    for cx in (-26.4, 25.2):  # disk guides seen through the slot
        p.append(geo.box("guide", (4.6, 3, 2.6), (cx, f + 6.0, 58.0), m["bface"], 0.3, 1))
    led = [(q, y) for q, y in ((3.2, f + 0.2), (3.2, f - 0.5), (2.9, f - 0.9), (2.4, f - 0.9), (2.3, f + 0.4))]
    lx, lz = -44.6, 30.6
    p.append(geo.loft("ledring", [geo.xz(geo.rrect(2 * q, 2 * q, q, 5, lx, lz), y) for q, y in led], m["black"], False, False))
    dome = [(2.3, f + 0.2), (2.25, f - 1.0), (1.7, f - 2.1), (0.8, f - 2.6)]
    p.append(geo.loft("led", [geo.xz(geo.rrect(2 * q, 2 * q, q, 4, lx, lz), y) for q, y in dome], m["red"], False, True))
    y = f - 0.06
    p.append(wide(m, arts, "d2_use", 17.2, (-60.6, y, 30.5)))
    p.append(wide(m, arts, "d2_word", mk.DISK2_MM[0], (-55.8, y, 16.7)))
    p.append(wide(m, arts, "d2_apple", 23.8, (46.8, y, 26.3)))
    p.append(geo.decal("no", 29.0, 26.6, (60.6, f - 0.12, 80.6), (1, 0, 0), (0, 0, 1), m["sheet"], arts["d2_no" + str(number)][0]))
    return p


def base(m, arts):
    """Bottom plate that turns up at the rear, set 12 mm inside the cover; feet, labels, screws."""
    z, y1, x = FOOT + 1.5, D - 12, W / 2 - 1.6
    prof = [(1.6, 5.2), (1.6, FOOT), (8, FOOT), (9, z), (y1 - 1.6, z), (y1, z + 1.6), (y1, 90.2), (y1 - 1.3, 90.2), (y1 - 1.3, z + 2.2), (y1 - 2.2, z + 1.3), (9, z + 1.3)]
    plate = geo.prism("base", prof, "x", -51.4, 51.4, m["cream"])
    wings = [geo.box("wing", (x - 51.4 + 0.02, 1.3, 85), (s * (x + 51.4) / 2, y1 - 0.65, z + 0.6), m["cream"], 0) for s in (-1, 1)]
    p = [plate, *wings]
    for cx, cy in ((-41, 35), (38, 33), (-40, 190), (39, 190)):
        a = [geo.xy(geo.rrect(q, q, 0.6, 1, cx, cy), h) for q, h in ((20.4, z + 0.1), (20.4, z - 1.2), (13.5, 0.0))]
        p.append(geo.loft("foot", a, m["rubber"]))
    zb = z - 0.05
    for n, w, h, cy in (("d2_fcc", 75, 18, 92), ("d2_cert", 88, 25, 114.5)):
        p.append(label(m, arts, n, w, h, 1.4, (0, cy, zb), (1, 0, 0), (0, -1, 0)))
    p.append(label(m, arts, "d2_warn", 87.5, 72.7, 2.6, (22.4, y1 + 0.06, 53.2), (-1, 0, 0), (0, 0, 1)))
    return p


def screws(m):
    """Four Phillips screws in the lips of the cover, looking down."""
    p = []
    for cx, cy in ((-67, 29), (68, 28), (-66, 160), (67, 161)):
        a = [geo.xy(geo.rrect(2 * q, 2 * q, q, 3, cx, cy), h) for q, h in ((3.0, FOOT + 0.1), (3.0, FOOT - 0.5), (1.8, FOOT - 1.3))]
        p.append(geo.loft("scr", a, m["steel"]))
        for w, h in ((3.2, 0.8), (0.8, 3.2)):
            p.append(geo.face("cross", [(cx + sx * w / 2, cy + sy * h / 2, FOOT - 1.34) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, -1), m["void"]))
    return p


def drive(m, arts, number):
    """The dark well behind the door shows the ends of the load arm and the bed: seen from above in 128254413416/03, depth ESTIMATE."""
    fill = [geo.box("fill_drive", (147, 176, 86.6), (0, 118, 6.4), m["void"], 0)]
    geo.cut(fill[0], [geo.box("s", (39, 50, 38), (-0.9, 45, 54), None, 0)], m["void"])
    fill.append(geo.box("fill_roof", (43, 17, 0.4), (-0.9, 21.6, 94.1), m["void"], 0))
    fill.append(geo.box("fill_bed", (38.8, 34, 1.4), (-0.9, 52.8, 54), m["groove"], 0))
    fill += [geo.box("fill_arm", (3.2, 34, 5), (x - 0.9, 52.9, 66), m["groove"], 0.4, 1) for x in (-9.4, 9.4)]
    return {"cover": [cover(m), *screws(m)], "front": front(m, arts, number), "base": [*base(m, arts), *fill]}
