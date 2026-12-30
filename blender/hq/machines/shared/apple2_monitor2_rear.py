"""Lower rear of the Apple Monitor II: mains entry, the raised field with three trimmers and the video input, warning label.

Read off a straight rear view (video i34CjTJsqqg 04m10s), scaled by the 251 mm opening. `prints(put, stick)` draws the
artwork, `lower(m, arts)` gives the parts in the monitor's own frame.
"""

import art
import geo
from machines.apple2e import marks as mk
from parts import mark

FOOT, BACK = 4.0, 209.0
R0, R1 = -154.0, 97.0
Y = BACK - 3.0  # the grey plate lies a little inside the case
MAINS = (66.3, 37.8 + FOOT)
ROW = (11.3, -14.7, -40.7, -66.8)  # three trimmers and the video input, x
LOW, SIGNS = 37.0 + FOOT, 58.0 + FOOT
CAUTION = (
    ("CAUTION\u2014WARNING", 27.0, 1),
    ("TO PREVENT ELECTRICAL SHOCK DO", 47.4, 0),
    ("NOT REMOVE COVER. NO USER-", 40.3, 0),
    ("SERVICEABLE PARTS INSIDE. REFER", 45.8, 0),
    ("SERVICING TO QUALIFIED SERVICE", 45.0, 0),
    ("PERSONNEL. THIS PRODUCT COMPLIES", 50.8, 0),
    ("WITH DHHS RULES 21 CFR SUB-", 39.8, 0),
    ("CHAPTER J APPLICABLE AT DATE OF", 46.2, 0),
    ("MANUFACTURE.", 20.6, 0),
    ("", 0, 0),
    ("AFIN D\u2019 EVITER TOUT RISQUE D\u2019", 40.4, 0),
    ("ELECTROCUTION, NE PAS FLEVER", 43.4, 0),
    ("L\u2019ARRIERE. AUCUNE PIECE REPARABLE", 50.0, 0),
    ("PAR L\u2019USAGER A L\u2019INTERIEUR. POUR", 46.4, 0),
    ("REPARATIONS, APPELLER UN", 37.2, 0),
    ("REPARATEUR QUALIFIE.", 30.4, 0),
)  # spelling as printed


def caution(k=11):
    """Green warning label, 67 x 59 mm."""
    q, ink = k * 2, (52, 70, 64)
    im = art.Image.new("RGB", (67 * q, 59 * q), (134, 170, 152))
    d = art.ImageDraw.Draw(im)
    y = 7.0
    for s, w, bold in CAUTION:
        if s:
            mk.txt(d, 3.4 * q, y * q, s, 1.85 * q, ink, "Helvetica:bold" if bold else "Helvetica", fit=w * q)
        else:
            d.line((3.4 * q, (y - 1.4) * q, 54.6 * q, (y - 1.4) * q), fill=ink, width=round(0.25 * q))
        y += 3.4 if bold else 2.56
    d.rectangle((7 * q, 52.6 * q, 10.4 * q, 56 * q), fill=ink)
    mk.txt(d, 7.9 * q, 55.4 * q, "S", 2.3 * q, (134, 170, 152), "Helvetica:bold")
    mk.txt(d, 41.6 * q, 55.4 * q, "P/N 825-0561-A", 1.5 * q, ink, fit=13.8 * q)
    return mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 1.6 * k)


def signs(moulded, put):
    """Five signs moulded into the plastic, each in a 12.4 mm square."""

    def line(d, q, *p, w=0.35):
        d.line([(x * q, y * q) for x, y in p], fill=255, width=round(w * q))

    def ring(d, q, x, y, r):
        d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), outline=255, width=round(0.35 * q))

    def tube(d, q, box=(1.6, 2.8, 10.8, 9.6)):
        d.rounded_rectangle([v * q for v in box], 1.7 * q, outline=255, width=round(0.35 * q))

    def mains(d, q):
        ring(d, q, 6.4, 6.0, 4.0)
        line(d, q, (3.6, 8.9), (1.7, 10.6))
        line(d, q, (6.8, 3.2), (5.4, 6.0), (7.2, 5.8), (6.0, 8.8))

    def height(d, q):
        tube(d, q)
        tube(d, q, (2.6, 2.8, 9.8, 7.4))

    def hold(d, q):
        tube(d, q)
        line(d, q, (6.4, 2.8), (5.4, 4.6), (7.0, 4.4), (6.2, 9.4))
        line(d, q, (5.2, 8.0), (6.2, 9.4), (7.4, 8.0))

    def light(d, q):
        import math

        ring(d, q, 6.2, 6.2, 3.2)
        for i in range(8):
            c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
            line(d, q, (6.2 + 4.1 * c, 6.2 + 4.1 * s), (6.2 + 5.1 * c, 6.2 + 5.1 * s))

    def video(d, q):
        tube(d, q, (1.9, 2.8, 11.0, 9.8))
        line(d, q, (0.8, 6.3), (4.6, 6.3))
        line(d, q, (4.6, 4.9), (6.9, 6.3), (4.6, 7.7), (4.6, 4.9))

    for n, f in (("mains", mains), ("height", height), ("hold", hold), ("light", light), ("video", video)):
        put("m2s_" + n, moulded(12.4, 12.4, f))


def disc(name, r, x, z, y, mat, n=14):
    ring = [(x + a, y, z + b) for a, b in geo.rrect(2 * r, 2 * r, r * 0.999, n // 4)]
    return geo.face(name, ring, (0, 1, 0), mat)


def lower(m, arts):
    g = m["grey"]
    p = [geo.box("rearplate", (R1 - R0 + 4, 2, 100.6), ((R0 + R1) / 2, Y - 1, FOOT + 14), g, 0)]
    x0, x1 = -84.8, 29.0  # raised field
    loops = [geo.xz(geo.rrect(x1 - x0 - 2 * i, 60 - 2 * i, 1.4, 2, (x0 + x1) / 2, FOOT + 48.4), Y + d) for i, d in ((0, -0.1), (0, 0.4), (0.4, 0.8))]
    p.append(geo.loft("field", loops, g, False, True))
    top = Y + 0.8
    for x, n in zip(ROW, ("height", "hold", "light", "video"), strict=True):
        p.append(geo.decal("d", 12.4, 12.4, (x, top + 0.08, SIGNS), (-1, 0, 0), (0, 0, 1), m["decal"], arts["m2s_" + n][0]))
    for x in ROW[:3]:
        p.append(disc("fill_hole", 5.0, x, LOW, top + 0.1, m["void"]))
        p.append(geo.cylinder("trimmer", 3.4, Y - 4, top + 5.5, "y", m["black"], (x, LOW), 14))
        p.append(geo.box("slit", (4.6, 0.5, 0.9), (x, top + 5.45, LOW - 0.45), m["void"], 0))
    p.append(disc("fill_hole", 5.9, ROW[3], LOW, top + 0.1, m["void"]))
    from ports import circle, turned  # phono jack: black collar, bare metal ring, dark core

    def rings(*q, n=16):
        return [(circle(r, n), top + d) for r, d in q]

    p.append(turned("m2collar", rings((5.3, -4), (5.3, 1.2), (4.9, 1.7), (4.0, 1.7)), m["black"], ROW[3], LOW, False, False))
    p.append(turned("m2jack", rings((4.0, 0), (4.0, 2.6), (3.1, 2.6), (3.1, 0.8)), m["zinc"], ROW[3], LOW, False, False))
    p.append(turned("m2core", rings((3.1, 0.8), (1.3, 0.8)), m["dark"], ROW[3], LOW, False, False))
    p.append(disc("fill_hole", 1.4, ROW[3], LOW, top + 0.6, m["void"]))
    x, z = MAINS
    p.append(geo.decal("d", 12.4, 12.4, (x, Y + 0.08, SIGNS + 0.6), (-1, 0, 0), (0, 0, 1), m["decal"], arts["m2s_mains"][0]))
    half = [(26, 0), (25.2, -3.4), (22.4, -5.2), (10.6, -11.6), (-10.6, -11.6), (-22.4, -5.2), (-25.2, -3.4), (-26, 0)]
    ring = half + [(-a, -b) for a, b in half[1:-1]]
    fl = geo.prism("inlet2", [(x + a, z + b) for a, b in ring], "y", Y - 0.5, Y + 2.6, m["black"])
    geo.bevel(fl, 0.8, 1, 30)
    p.append(fl)
    loops = [geo.xz(geo.rrect(17 - 2 * i, 17 - 2 * i, (8, 8, 2, 2), 3, x, z), Y + d) for i, d in ((0, 2.4), (0, 8), (1.4, 10), (4.6, 10.4))]
    p.append(geo.loft("gland", loops, m["black"], False, True))
    for s in (-1, 1):
        p.append(geo.cylinder("m2screw", 2.9, Y + 2, Y + 3.2, "y", m["dark"], (x + s * 20.6, z), 12))
        p.append(mark(m, arts, "cross", 4.2, (x + s * 20.6, Y + 3.3, z), (-1, 0, 0)))
    from machines.shared.disk2 import label

    p.append(label(m, arts, "m2_caution", 67, 59, 1.6, (-120.1, Y + 0.14, FOOT + 46.6), (-1, 0, 0), (0, 0, 1)))
    return p
