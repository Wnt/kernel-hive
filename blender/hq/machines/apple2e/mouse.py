"""Apple Mouse IIe (A2M2070): the shared mouse body with a lighter cord sleeve and its own underside.

Underside read off a straight photo (video -NN1C_JXUDQ 01m00s), scaled by the 62 mm width; the serial number is left out.
"""

import math

import apple
import art
import geo
from machines.apple2e import marks as mk
from machines.shared.disk2 import label

LN = 97.0
BALL = -9.0  # y of the ball's middle


def plate(k=17):
    """White label, 45.5 x 17.2 mm."""
    q, ink = k * 2, (40, 40, 40)
    im = art.Image.new("RGB", (round(45.5 * q), round(17.2 * q)), (214, 215, 206))
    d = art.ImageDraw.Draw(im)
    mk.paste_apple(im, round(1.8 * q), round(0.7 * q), round(3.4 * q), ink)
    mk.txt(d, 7.9 * q, 3.9 * q, "Apple\u00ae Mouse IIe", 1.75 * q, ink, "Garamond", fit=16.8 * q)
    for y, s, w in ((6.5, "Model No. A2M2070", 13.8), (8.8, "Serial No.", 6.8)):
        mk.txt(d, 7.9 * q, y * q, s, 1.25 * q, ink, "Helvetica:oblique", fit=w * q)
    d.rectangle((7.6 * q, 9.6 * q, 27 * q, 13.7 * q), outline=ink, width=round(0.18 * q))
    mk.txt(d, 9.0 * q, 11.4 * q, "FCC ID: BCG5K5A2M2070", 1.2 * q, ink, fit=16.8 * q)
    mk.txt(d, 9.0 * q, 13.2 * q, "Made in U.S.A.", 1.2 * q, ink, fit=9.8 * q)
    for i, (s, w) in enumerate((("Certified to comply with the", 13.4), ("limits for a Class B computing", 15.4), ("device pursuant to Subpart J", 14.4),
                                ("of Part 15 of FCC Rules. See", 14.2), ("instructions if interference to", 15.0), ("radio reception is suspected.", 14.0))):  # fmt: skip
        mk.txt(d, 28.0 * q, (3.5 + 1.62 * i) * q, s, 1.05 * q, ink, "Helvetica:oblique", fit=w * q)
    mk.txt(d, 38.4 * q, 14.0 * q, "825-1375-A", 0.95 * q, ink, "Helvetica:oblique", fit=5.2 * q)
    mk.txt(d, 7.6 * q, 15.9 * q, "Apple and the Apple logo are registered trademarks of Apple Computer, Inc.", 1.05 * q, ink, "Helvetica:oblique", fit=36 * q)
    return mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 1.2 * k)


def ring(k=7):
    """Ribbed locking ring, 40 mm across, with the hole for the ball."""
    q = k * 2
    n = 40 * q
    im = art.Image.new("RGB", (n, n), (132, 138, 130))
    d, c = art.ImageDraw.Draw(im), n / 2
    for i in range(40):
        a = i * 2 * math.pi / 40
        e = a + math.pi / 40
        d.polygon([(c + r * q * math.cos(b), c + r * q * math.sin(b)) for r, b in ((9.4, a), (18.2, a), (18.2, e), (9.4, e))], fill=(116, 122, 114))
    for r, ink, w in ((19.8, (96, 102, 95), 0.5), (9.4, (98, 103, 97), 0.4)):
        d.ellipse((c - r * q, c - r * q, c + r * q, c + r * q), outline=ink, width=round(w * q))
    d.ellipse((c - 8.2 * q, c - 8.2 * q, c + 8.2 * q, c + 8.2 * q), fill=(30, 28, 26))
    return im.resize((n // 2, n // 2), art.Image.LANCZOS)


def prints(put, stick):
    stick("ms_plate", plate())
    stick("ms_ring", ring())
    k = 9
    im = art.Image.new("RGBA", (56 * k, 84 * k), (92, 84, 66, 0))
    d, ink = art.ImageDraw.Draw(im), (92, 84, 66, 150)
    cx, cy = 28 * k, 50 * k
    d.arc((cx - 26 * k, cy - 26 * k, cx + 26 * k, cy + 26 * k), 0, 360, fill=ink, width=round(0.3 * k))
    d.ellipse((cx - 1.5 * k, cy - 24 * k, cx + 1.5 * k, cy - 21 * k), outline=ink, width=round(0.35 * k))
    d.line([(cx + 15.4 * k, cy - 17.4 * k), (cx + 13.8 * k, cy - 15 * k), (cx + 16 * k, cy - 13.6 * k)], fill=ink, width=round(0.4 * k))
    mk.txt(d, 15 * k, 4.0 * k, "Apple Computer, Inc.", 1.7 * k, ink, "Helvetica:bold", fit=26 * k)
    put("ms_signs", im)


def mouse(m, arts):
    p = [o for o in apple.mouse({**m, "cable": m["case"]}, arts)]
    keep = []
    for o in p:
        if o.name.startswith("relief"):
            import bpy

            bpy.data.objects.remove(o)
        else:
            keep.append(o)
    p = keep
    for o in p:  # the seam of this mouse lies lower than on the shared body
        n = o.name
        for v in o.data.vertices:
            z = v.co.z
            if n.startswith("mlow") and z > 3:
                v.co.z = 3 + (z - 3) * 0.42
            elif n.startswith("mgap"):
                v.co.z = z - 5.2
            elif n.startswith("mtop") and z < 13.5:
                v.co.z = z - 5.2
    for i in range(6):
        a = LN / 2 - 1 + 3.4 * i
        p.append(geo.cylinder("relief", 5.2 - 0.35 * i, a, a + 2.4, "y", m["case"], (0, 14), 12))
    p.append(geo.cylinder("collar", 6.4, LN / 2 - 2.5, LN / 2 + 1.0, "y", m["case"], (0, 14), 16, 0.5))  # where the lead leaves the body
    rt, up, z = (-1, 0, 0), (0, 1, 0), 0.94
    p.append(label(m, arts, "ms_plate", 45.5, 17.2, 1.2, (0, 25.5, z), rt, up))
    p.append(label(m, arts, "ms_ring", 40, 40, 19.9, (0, BALL, z), rt, up))
    p.append(geo.decal("d", 56, 84, (0, BALL + 8, 0.97), rt, up, m["decal"], arts["ms_signs"][0]))
    p.append(geo.loft("ball", [geo.xy(geo.rrect(2 * r, 2 * r, r * 0.99, 3, 0, BALL), q) for r, q in ((6.8, 1.0), (5.2, 0.6), (2.6, 0.3))], m["taupe"], True, True))
    for x in (-18.5, 18.5):
        p.append(geo.cylinder("pad", 1.9, 0.3, 1.2, "z", m["case"], (x, 37.5), 10))
    p.append(geo.cylinder("mscrew", 2.6, 0.8, 1.2, "z", m["black"], (0, -42), 12))
    return p
