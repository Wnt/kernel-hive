"""Art of the Iomega Jaz: marks on the front, print of the rear panel, labels of the cartridge, the smoky pane of the lid. Everything is drawn."""

import art
import ports

from machines import jaz1gb_marks as marks

RED, PALE, INK, WHITE = (214, 58, 62), (226, 230, 226), (13, 20, 18), (228, 231, 232)
BAND = (40, 74, 52)  # green strip of the cartridge label
SWATCH = {
    "dark": "#0b0c0c",
    "black": "#17181a",
    "button": "#232428",
    "cartridge": "#1b1b1e",
    "rubber": "#4a4644",
    "lampoff": "#474e48",
    "wheel": "#121314",
    "gold": "#b8954a",
    "cable": "#c9c6ba",
}
LABEL, TOP = (80.0, 8.6), (70.0, 56.0)  # labels of the cartridge: front and upper face
PANE = (58.4, 47.0)


def ink(d, loops, colour, k, at, scale=marks.SCALE, back=None):
    """Fill outlines, `at` = the point of the drawing that lands on 0,0; a loop inside another one is a hole in the colour `back`."""
    for i, loop in enumerate(loops):
        x, y = loop[0]
        inside = any(j != i and _in(x, y, q) for j, q in enumerate(loops))
        d.polygon(
            [((a - at[0]) / scale * k, (b - at[1]) / scale * k) for a, b in loop], fill=back if inside else colour
        )


def _in(x, y, loop):
    hit = False
    for (a, b), (c, e) in zip(loop, loop[1:] + loop[:1], strict=True):
        if (b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a:
            hit = not hit
    return hit


def sheet(w, h, k, colour):
    s = k * 4
    im = art.Image.new("RGBA", (round(w * s), round(h * s)), colour)
    return im, art.ImageDraw.Draw(im), s


def small(im, k):
    return im.resize((im.width // 4, im.height // 4), art.Image.LANCZOS)


NAME_AT, NAME = (283.0, 227.0), (24.2, 7.4)  # origin in the drawing, size in mm
EYE_AT, EYE = (134.2, 223.4), (4.9, 7.8)


def name(k=30):
    """iomega in red, jaz and 1GB in white, with the thin corner line."""
    im, d, s = sheet(*NAME, k, (*PALE, 0))
    clear = (*PALE, 0)
    ink(d, marks.IOMEGA, (*RED, 255), s, NAME_AT, back=(*RED, 0))
    ink(d, marks.JAZ, (*PALE, 255), s, NAME_AT, back=clear)
    ink(d, marks.GB, (*PALE, 255), s, NAME_AT, back=clear)
    top = [((a - NAME_AT[0]) / marks.SCALE * s, (b - NAME_AT[1]) / marks.SCALE * s) for a, b in marks.CORNER[0]]
    x0, y0, x1, y1 = min(p[0] for p in top), min(p[1] for p in top), max(p[0] for p in top), max(p[1] for p in top)
    w = round(0.18 * s)
    d.line([(x1, y0), (x0, y0), (x0, y1)], fill=(*PALE, 255), width=w)
    return small(im, k)


def eye(k=30, back=(0, 0, 0, 0)):
    """The red i: a dot over a box with a figure one cut out of it."""
    im, d, s = sheet(*EYE, k, back if back[3] else (*RED, 0))
    ink(d, marks.EYE, (*RED, 255), s, EYE_AT)
    ink(d, marks.EYE_ONE, back if back[3] else (*RED, 0), s, EYE_AT)
    return small(im, k)


def front_label(k=16):
    """Label on the narrow side of the cartridge: red i, four lines to write on, jaz."""
    w, h = LABEL
    im, d, s = sheet(w, h, k, (*WHITE, 255))
    ink(d, marks.EYE, (*RED, 255), s, (134.2 - 4.2, 223.4 - 1.6))
    ink(d, marks.EYE_ONE, (*WHITE, 255), s, (134.2 - 4.2, 223.4 - 1.6))
    for i in range(4):
        y = (2.0 + 1.6 * i) * s
        d.line([(8.4 * s, y), (68.0 * s, y)], fill=(120, 124, 130, 255), width=round(0.12 * s))
    ink(d, marks.JAZ, (30, 31, 34, 255), s, (305.3 - 69.6 * 1.9, 227.5 - 2.0), 1.9, (*WHITE, 255))
    return small(im, k).convert("RGB")


def top_label(k=9):
    """Upper label: a green strip with jaz in a white box and 1GB in a red one, below it lines on white. Read from the front of the drive."""
    w, h = TOP
    im, d, s = sheet(w, h, k, (*WHITE, 255))
    d.rectangle((0, 0, w * s, 13 * s), fill=(*BAND, 255))
    d.rectangle((6 * s, 1.6 * s, 27.4 * s, 12 * s), fill=(24, 25, 27, 255))
    d.rectangle((6.5 * s, 2.1 * s, 26.9 * s, 11.5 * s), fill=(*WHITE, 255))
    ink(d, marks.JAZ, (24, 25, 27, 255), s, (305.3 - 8.2 * 0.83, 227.5 - 2.6 * 0.83 + 1.2), 0.83, (*WHITE, 255))
    d.rectangle((28.2 * s, 2.1 * s, 33.0 * s, 11.5 * s), fill=(*RED, 255))
    ink(d, marks.GB, (*WHITE, 255), s, (320.7 - 29.0 * 0.95, 229.6 - 2.8 * 0.95), 0.95, (*RED, 255))
    for i in range(5):
        y = (19 + 5.4 * i) * s
        d.line([(12 * s, y), (60 * s, y)], fill=(70, 72, 76, 255), width=round(0.25 * s))
    return small(im, k).convert("RGB")


def pane(k=6):
    """Smoky see-through pane of the lid, with its clipped rear corners (jaz1gb.WINDOW)."""
    from machines import jaz1gb as jaz

    w, h = PANE
    x0, y1 = min(p[0] for p in jaz.WINDOW) + 0.05, max(p[1] for p in jaz.WINDOW) - 0.05
    im, d, s = sheet(w, h, k, (92, 80, 84, 0))
    d.polygon([((x - x0) * s, (y1 - y) * s) for x, y in jaz.WINDOW], fill=(92, 80, 84, 112))
    return small(im, k)


def moulded(s, mm, k=18, font="Helvetica Neue"):
    """Letters raised from the rear panel, in its own colour: only their shade is drawn."""
    return art.text(s, font, mm * k * 1.38, INK, 4)


def term_sign(k=18):
    """The small arrow over "Term": a line that ends at a bar."""
    im = art.Image.new("RGBA", (8 * k, 3 * k), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.line([(0.4 * k, 1.5 * k), (7.0 * k, 1.5 * k)], fill=(*INK, 255), width=round(0.35 * k))
    d.line([(7.3 * k, 0.2 * k), (7.3 * k, 2.8 * k)], fill=(*INK, 255), width=round(0.4 * k))
    return im


def digit(k=20):
    im = art.Image.new("RGB", (4 * k, 5 * k), (14, 15, 16))
    d = art.ImageDraw.Draw(im)
    d.text(
        (2 * k, 4.0 * k), "4", font=art.font("Helvetica Neue:bold", 3.0 * k * 1.38), fill=(226, 228, 228), anchor="ms"
    )
    return im


def power_face():
    """Socket of the supply: five contacts round a square key."""
    holes = [(-2.4, 1.8), (2.4, 1.8), (-2.6, -1.0), (2.6, -1.0), (0, -2.6)]
    return ports.face_art(
        9.6,
        9.6,
        slots=[(x, z, 1.5, 1.7, (4, 4, 5)) for x, z in holes]
        + [(0, 0.6, 1.5, 2.2, (4, 4, 5)), (0, 4.2, 2.2, 1.2, (4, 4, 5))],
    )


def artwork(a):
    out = {"swatch": {}}
    pt, dt = art.Atlas(2048, 1024, (24, 25, 26, 255), 5), art.Atlas(1024, 1024, pad=6)
    for n, pic in (
        ("label", front_label()),
        ("top", top_label()),
        ("scsi50", ports.scsi50_art()),
        ("digit", digit()),
        ("power", power_face()),
    ):
        out[n] = (pt.add(pic), pic.width / pic.height)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/jaz_print.png")
    pics = {
        "name": name(),
        "eye": eye(),
        "term_sign": term_sign(),
        "idtext": moulded("SCSI ID", 2.0),
        "term": moulded("Term", 2.2),
    }
    pics |= {
        "pwr": moulded("PWR", 2.2),
        "on": moulded("I", 1.8),
        "off": moulded("O", 1.8),
        "ways": moulded("I A O", 1.3),
    }
    for n, pic in pics.items():
        out[n] = (dt.add(pic), pic.width / pic.height)
    dt.im.save(f"{a}/jaz_decals.png")
    pic = pane()
    pic.save(f"{a}/jaz_pane.png")
    out["pane"] = ((0, 0, 1, 1), pic.width / pic.height)
    return out
