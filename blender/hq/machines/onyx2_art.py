"""Printed matter of the SGI Onyx2 rack, drawn after the photos and figures in onyx2.sources.md."""

import math

import art
import ports as pt
import sgi_art

from machines import onyx_art as old

WHITE = (236, 236, 232)
Sheet, simple = old.Sheet, old.simple


def name_plate():
    """ONYX2 with its large O: a ring with a slanted oval opening, the other letters two thirds as high and widely spaced."""
    k = 10
    s = Sheet(100, 22, k)
    q = s.k

    def oval(cx, cy, a, b, rot, fill):
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            x, y = a * math.cos(t), b * math.sin(t)
            pts.append(((cx + x * math.cos(rot) - y * math.sin(rot)) * q, (cy + x * math.sin(rot) + y * math.cos(rot)) * q))
        s.d.polygon(pts, fill=fill)

    oval(13, 11, 11.6, 8.6, 0, (*WHITE, 255))
    oval(12.6, 10.8, 6.6, 3.9, -0.35, (*WHITE, 0))
    f = art.font("Helvetica Neue:style=Bold", 11.8 * q * 1.38)
    x = 34.5
    for c in "NYX2":
        s.d.text((x * q, 16.6 * q), c, font=f, fill=(*WHITE, 255), anchor="ms")
        x += 18.6
    return s.done()


def mmsc():
    """What the console shows: the cube, as in figure 2-10, between the two blue bars of the photo; their small print is left out."""
    im = art.Image.new("RGBA", (616, 416), (12, 14, 18, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 0, 616, 40), fill=(38, 92, 176, 255))
    d.rectangle((0, 376, 616, 416), fill=(38, 92, 176, 255))
    c = sgi_art.cube_flat(250, (226, 232, 240))
    im.paste(c, (183, 83), c)
    return im


def msc():
    """Legends of a module's controller, from the photo and figure 5-9: words on the photo, symbols of the lamps left as marks."""
    s = Sheet(54, 129, 10)
    w = (222, 222, 218, 255)

    def t(x, y, v, mm=2.4):
        s.text(v, x, y, mm, "Helvetica:bold", "lm", w)

    for x, y, v in ((14, 14, "Reset"), (38, 14, "NMI"), (14, 25, "DC"), (14, 33, "Fan"), (38, 25, "Temp"), (38, 33, "Hot")):
        t(x, y, v)
    for y, v in ((64, "Standby"), (75, "On"), (88, "Diagnostic")):
        t(33, y, v, 2.1)
    t(33, 104, "Diagnostic", 2.0)
    t(33, 107.5, "Port", 2.0)
    s.d.ellipse([v * s.k for v in (20.6 - 13, 75 - 13, 20.6 + 13, 75 + 13)], outline=w, width=round(0.3 * s.k))
    return s.done()


def io6g():
    """Lettering of the I/O panel from figure 2-7, in its 228 x 490 units, 85 x 113 mm on the machine."""
    s = Sheet(228, 490, 3)
    ink = (28, 28, 30, 255)
    for x, y, v, mm in ((17, 92, "Video", 8), (17, 103, "Sync", 8), (35, 216, "tty_4", 9), (86, 216, "tty_3", 9), (137, 216, "tty_2", 9), (188, 216, "tty_1", 9), (152, 395, "1", 7), (167, 395, "2", 7), (183, 395, "3", 7), (198, 395, "4", 7),
                        (140, 424, "LEDs", 6.4), (140, 432, "1 = SCSI", 6.4), (140, 440, "2 = 100Mb/s", 6.4), (140, 448, "3 = DUP", 6.4), (140, 456, "4 = Link", 6.4)):  # fmt: skip
        s.text(v, x, y, mm, "Helvetica", "mm", ink)
    for x in (18, 126):  # keyboards and mice
        s.d.rectangle([v * s.k for v in (x, 315, x + 20, 324)], outline=ink, width=3)
    for x in (92, 200):
        s.d.rounded_rectangle([v * s.k for v in (x, 312, x + 15, 325)], 5 * s.k, outline=ink, width=3)
    for x, y in ((19, 366), (112, 366), (19, 406), (112, 406)):  # sound
        for r in (3, 6):
            s.d.arc([v * s.k for v in (x - r, y - r, x + r, y + r)], 120, 240, ink, 3)
            s.d.arc([v * s.k for v in (x - r, y - r, x + r, y + r)], -60, 60, ink, 3)
    return s.done()


def holes():
    """A length of the rails with their square openings, 15.9 and 12.7 mm apart as on every 19 inch rack."""
    s = Sheet(8, 178, 6)
    z = 3
    for i in range(12):
        for d in (3.2, 15.9 + 3.2, 31.8 + 3.2):
            y = i * 44.45 + d
            if y < 175:
                s.d.rounded_rectangle([v * s.k for v in (1.2, y, 6.8, y + 5.6)], 0.8 * s.k, fill=(24, 24, 26, 255))
    assert z
    return s.done()


def rating():
    """Rating label under the graphics boards: maker's cube and name; its small print cannot be read and is drawn as marks."""
    import random

    s, r = Sheet(150, 20, 6, (232, 232, 228, 255)), random.Random(7)
    c = sgi_art.cube_flat(round(11 * s.k), (30, 30, 32))
    s.im.paste(c, (round(4 * s.k), round(4.5 * s.k)), c)
    s.text("SiliconGraphics", 18, 5, 3.0, "Helvetica:bold", "lm")
    for y in (9.5, 13, 16.5):
        x = 18
        while x < 142:
            w = r.uniform(3, 9)
            s.d.rectangle([v * s.k for v in (x, y, min(x + w, 144), y + 1.2)], fill=(120, 120, 122, 255))
            x += w + 1.4
    return s.done()


def artwork(a):
    old.tiles(a)
    out = {}
    prints, decals = art.Atlas(1400, 900, (30, 30, 32, 255)), art.Atlas(3000, 2400)

    def put(atlas, name, im):
        out[name] = (atlas.add(im.convert("RGBA")), im.width / im.height)

    put(prints, "mmsc", mmsc())
    out["patch"] = {}
    for n, col in old.PATCH.items():
        q = prints.add(art.Image.new("RGBA", (12, 12), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    put(decals, "holes", holes())
    put(decals, "io6g", io6g())
    put(decals, "msc", msc())
    put(decals, "onyx2", name_plate())
    put(decals, "cube", sgi_art.cube_flat(260, WHITE))
    put(decals, "sgi_word", sgi_art.wordmark("SiliconGraphics", 150, WHITE))
    put(decals, "13w3", old.w3())
    put(decals, "rating", rating())
    put(decals, "cross", old.cross())
    for n, t, w in (("menu", "Menu / Cancel", 27), ("execute", "Execute", 15)):
        f = Sheet(w, 4, 14)
        f.text(t, w / 2, 2, 2.9, "Helvetica:bold", "mm", (*WHITE, 255))
        put(decals, n, f.done())
    for n, t, w in (("ge", "GE", 8), ("rm", "RM/TM", 13), ("dg", "DG5-2", 12), ("node", "NODE", 16), ("ktown", "KTOWN", 13), ("xtown", "XTOWN", 13)):
        put(decals, n, simple((t,), w, 4, 2.6))
    prints.im.convert("RGB").save(f"{a}/onyx2_prints.png")
    decals.im.save(f"{a}/onyx2_decals.png")
    return out


__all__ = ["artwork", "pt"]
