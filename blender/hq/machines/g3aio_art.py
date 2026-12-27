"""Artwork of the Power Macintosh G3 All-in-One: badge, moulded marks, rating label, port faces, perforations. Drawn, not photographed."""

import os

import art
import ports
from apple_art import apple_mask, rainbow
from machines.quadra800_marks import SERIF, Label, din_face, icon, pressed, vivid

SWATCH = {"black": "#19191b", "void": "#060606", "gap": "#33312d", "gold": "#b8a06a", "white": "#e6e5e1", "red": "#a8201f", "yellow": "#d8b21e", "cable": "#b3b2ac", "cord": "#a9a8a3",
          "ledoff": "#3f4a2a", "foot": "#a8a59d", "iec": "#dcdcd8", "iecfloor": "#f2f2ee", "smoke": "#6a6660", "drive": "#2c2927", "traygrey": "#c9c7c0", "mist": "#b9b6ae", "shade": "#c4c1b6",
          "ball": "#6d6e70", "pad": "#d3cfbe", "mains": "#1b1b1c", "steel2": "#a3a5a2", "plain": "#b7bab2"}  # fmt: skip


def garamond(px, weight=500):
    """EB Garamond (SIL OFL) out of $HQ_FONTS, the nearest free face to Apple's narrow Garamond."""
    f = art.ImageFont.truetype(os.path.join(os.environ.get("HQ_FONTS", "."), "EBGaramond.ttf"), round(px))
    f.set_variation_by_axes([weight])
    return f


def perforation(w, h, dots, r, k, hole=(62, 57, 50), light=(246, 243, 234)):
    """Round holes in the case's own plastic: dark, with the lit lower lip of the wall. dots: (x, y) in mm from the upper left."""
    ss = 3
    im = art.Image.new("RGBA", (round(w * k * ss), round(h * k * ss)), (*hole, 0))
    d = art.ImageDraw.Draw(im)
    q = k * ss
    for x, y in dots:
        d.ellipse([v * q for v in (x - r * 1.1, y - r * 0.92, x + r * 1.1, y + r * 1.28)], fill=(*light, 130))
        d.ellipse([v * q for v in (x - r, y - r, x + r, y + r)], fill=(*hole, 255))
        d.pieslice([v * q for v in (x - r, y - r, x + r, y + r)], 30, 150, fill=(126, 120, 108, 255))
        d.ellipse([v * q for v in (x - r * 0.92, y - r, x + r * 0.92, y + r * 0.72)], fill=(*hole, 255))
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def side_holes():
    """26 x 13 holes of 4 mm, 7.95 mm apart: 206.8 x 104 mm."""
    return perforation(206.8, 104, [(4 + i * 7.95, 4 + j * 8.0) for i in range(26) for j in range(13)], 2.0, 5)


def grille():
    """15 x 49 holes of 1.5 mm, 2.5 mm apart: 37.4 x 122.4 mm."""
    return perforation(37.4, 122.4, [(1.2 + i * 2.5, 1.2 + j * 2.5) for i in range(15) for j in range(49)], 0.78, 8)


def smoke_apple(n=380):
    """The apple in the side: grey plastic behind a sunk edge."""
    from PIL import ImageChops, ImageFilter

    ss = apple_mask(n)
    x0, y0, x1, y1 = ss.getbbox()
    pad = 8
    m = art.Image.new("L", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), 0)
    m.paste(ss.crop((x0, y0, x1, y1)), (pad, pad))
    base = art.Image.new("RGB", m.size, (148, 148, 148))
    edge = ImageChops.subtract(m, ImageChops.offset(m.filter(ImageFilter.MinFilter(5)), 0, 5)).filter(
        ImageFilter.GaussianBlur(1.6)
    )
    base.paste((92, 91, 88), (0, 0), edge)
    out = base.convert("RGBA")
    rim = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(7)), m)
    light = art.Image.new("RGBA", m.size, (250, 247, 238, 0))
    light.putalpha(rim.point(lambda v: v * 5 // 10))
    out.putalpha(m)
    return art.Image.alpha_composite(light, out)


def badge():
    """Power Macintosh G3 on its plate, 42.4 x 13.4 mm, the two lower corners round."""
    k, w, h = 18, 42.4, 13.4
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    r = 3.0 * k
    box = (3, 3, im.width - 4, im.height - 4)
    d.rounded_rectangle(box, r, fill=(150, 146, 137, 255), corners=(False, False, True, True))
    d.rounded_rectangle(
        (box[0] + 7, box[1] + 9, box[2] - 6, box[3] - 5),
        r - 7,
        fill=(226, 224, 216, 255),
        corners=(False, False, True, True),
    )
    f = garamond(5.3 * k)
    s = "Power Macintosh G3"
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    t = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(t).text((-x0, -y0), s, font=f, fill=255, anchor="ls")
    t = t.resize((round(37.2 * k), round(t.height * 1.0)), art.Image.LANCZOS)
    im.paste((52, 50, 48, 255), (round((im.width - t.width) / 2), round(8.9 * k + y0)), t)
    return im


def zip_word():
    """zip in the maker's round lower-case letters, raised in the case's colour."""

    def draw(d, q):
        w = max(1, round(0.75 * q))
        d.line(
            [(0.7 * q, 1.6 * q), (3.3 * q, 1.6 * q), (0.7 * q, 4.6 * q), (3.4 * q, 4.6 * q)],
            fill=255,
            width=w,
            joint="curve",
        )
        d.line([(4.6 * q, 1.4 * q), (4.6 * q, 4.9 * q)], fill=255, width=w)
        d.ellipse((4.2 * q, 0.2 * q, 5.0 * q, 1.0 * q), fill=255)
        d.line([(6.1 * q, 1.4 * q), (6.1 * q, 6.3 * q)], fill=255, width=w)
        d.arc((5.75 * q, 1.25 * q, 9.3 * q, 4.95 * q), 0, 360, fill=255, width=w)

    return pressed(draw, 10, 6.8, 26, 0.12, (128, 122, 112))


def eject_mark():
    def draw(d, q):
        w = max(1, round(0.4 * q))
        d.line(
            [(0.6 * q, 3.6 * q), (3.2 * q, 0.9 * q), (5.8 * q, 3.6 * q), (0.6 * q, 3.6 * q)],
            fill=255,
            width=w,
            joint="curve",
        )
        d.rectangle((0.6 * q, 4.4 * q, 5.8 * q, 5.4 * q), outline=255, width=w)

    return pressed(draw, 6.4, 6.0, 24)


def mic_slot():
    """Shallow scoop over the microphone hole: dark above, lit below."""
    k, w, h = 16, 20.0, 3.4
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (110, 104, 94, 0))
    px = im.load()
    for x in range(im.width):
        e = max(0.0, 1 - abs(2 * x / im.width - 1) ** 3)
        for y in range(im.height):
            t = y / im.height
            if t < 0.72:
                px[x, y] = (112, 106, 96, round(150 * e * (t / 0.72) ** 1.5))
            elif t < 0.94:
                px[x, y] = (255, 253, 246, round(210 * e))
    return im


def rating():
    """White label, 113 x 52 mm. The words are Apple's; no serial number."""
    a = Label(113, 52, 8, (232, 232, 233), (48, 48, 52))
    a.apple(4.6, 3.6, 6.4)
    a.lines(15.4, 6.8, 3.9, 2.3, (("Apple Computer, Inc.", 30), ("Cupertino, California 95014", 34)), SERIF)
    s = "Nimbus Sans Narrow"
    a.lines(15.4, 14.8, 2.8, 1.75, (("Assembled in U.S.A.", 19.6), ("Model Number: M4787", 23)), s)
    a.lines(15.4, 21.4, 2.8, 1.75, (("AC 100\u2013240V ~", 15.6), ("50\u201360 Hz, 4.0\u20132.0A", 20.6)), s)
    rows = (("This product complies with DHHS Rules,", 32.6), ("21 CFR, Subchapter J.", 18), ("Apparaten skall anslutas till jordat n\u00e4tuttag.", 35), ("This product complies with the requirements of", 38), ("European Directives 73/23/EEC and 89/336/EEC.", 39),
            ("Complies with the Canadian ICES-003 Class B", 37), ("specifications.", 11.4), ("Die in diesem Ger\u00e4t entstehende", 26), ("R\u00f6ntgenstrahlung ist nach R\u00f6V \u00a75(4) durch die", 37.4), ("eigensichere Kathodenstrahlr\u00f6hre ausreichend", 37), ("abgeschirmt. Beschleunigungsspannung", 32), ("maximal 25kV.", 11.6))  # fmt: skip
    a.lines(15.4, 28.0, 1.96, 1.2, rows, s)
    bold = "Nimbus Sans:bold"
    a.text(57.4, 9.6, "FC", 5.4, 7.4, bold)
    a.lines(68, 6.2, 2.4, 1.5, (("Tested to comply", 14.6), ("with FCC standards", 16)), s)
    a.text(57.4, 12.4, "FOR HOME OR OFFICE USE", 1.5, 24, s)
    a.round_mark(91.6, 7.0, 3.6, "UL", 3.0)
    a.lines(
        97.4, 5.2, 1.9, 1.2, (("LISTED 5999", 9.4), ("Info. Tech. Equip.", 13), ("E82982", 6), ("DHHS Code: GG", 12)), s
    )
    a.text(57.4, 18.6, "CE", 3.8, 6.4)
    for x, t in ((68, "N"), (83.4, "S")):
        a.round_mark(x, 16.8, 2.2, t, 2.2)
    a.box(72.4, 15.0, 79.4, 18.6)
    a.text(73.4, 17.8, "VCI", 1.8, 5)
    a.round_mark(91.4, 16.6, 3.0, "SA", 2.4)
    a.text(98, 17.4, "LR53545", 1.5, 7.6, s)
    k = a.k
    a.d.rounded_rectangle([v * k for v in (57.6, 21.8, 109.6, 45.8)], 4.4 * k, fill=(70, 72, 78))
    a.d.rounded_rectangle([v * k for v in (61.2, 25.2, 106.0, 42.4)], 2.4 * k, fill=(232, 232, 233))
    a.text(64.0, 35.4, "CLASS 1 LASER PRODUCT", 2.9, 39.4, bold)
    a.lines(
        61,
        48.4,
        1.9,
        1.15,
        (
            ("\u00a9 1998 Apple Computer, Inc. All rights reserved.", 32),
            ("Reg. TMs in the U.S.A. and other countries.", 29),
        ),
        s,
    )
    a.text(101, 50.3, "825-4227-A", 1.15, 8, s)
    return a.done()


def barcode():
    """The label for the serial number, which is left out: 58 x 19 mm."""
    a = Label(58, 19, 7, (222, 220, 205), (40, 40, 40))
    x, n = 5.0, 7
    while x < 52:
        n = (n * 1103515245 + 12345) % 2147483648
        w = 0.28 * (1 + (n >> 16) % 3)
        a.d.rectangle([v * a.k for v in (x, 4.0, x + w, 13.0)], fill=a.ink)
        x += w + 0.28 * (1 + (n >> 20) % 2)
    a.text(5, 16.6, "Serial#", 1.7, 8.6)
    return a.done()


def card_face():
    """Print on the plate of the audio and video card, 40 x 104 mm."""
    a = Label(40, 104, 7, (230, 230, 229), (52, 52, 56))
    s = "Nimbus Sans:italic"
    a.text(34.2, 9.6, "R", 2.4, font=s)
    a.text(34.4, 25.0, "L", 2.4, font=s)
    a.text(3.8, 49.6, "OUT", 2.4, 5.4, s)
    a.text(20.6, 49.6, "IN", 2.4, 3.0, s)
    a.box(0.4, 75.6, 29.4, 89.4, 0.2)
    a.d.rectangle([v * a.k for v in (8.4, 81.2, 20.4, 83.6)], fill=(20, 20, 20))
    from machines.quadra800_marks import draw_icon

    layer = art.Image.new("L", a.im.size, 0)
    d = art.ImageDraw.Draw(layer)
    for kind, x, y, z in (
        ("speaker", 32.4, 14.2, 5.0),
        ("speaker", 18.4, 90.6, 4.6),
        ("mic", 31.6, 89.6, 5.0),
        ("modem", 31.6, 78.6, 5.0),
    ):
        draw_icon(d, a.k, kind, z, 0.45, x, y)
    for y, t in ((36.6, ""), (45.6, "S")):  # camera marks beside the two kinds of video socket
        d.rectangle(
            [v * a.k for v in (31.8, y, 36.0, y + 2.8)], fill=0 if t else 255, outline=255, width=round(0.35 * a.k)
        )
        d.polygon([(v * a.k, w * a.k) for v, w in ((36.0, y + 1.4), (38.0, y), (38.0, y + 2.8))], fill=255)
        if t:
            d.text(
                (33.0 * a.k, (y + 2.5) * a.k), t, font=art.font("Nimbus Sans:bold", 2.6 * a.k), fill=255, anchor="ls"
            )
    a.im.paste(a.ink, (0, 0), layer)
    return a.done()


def cross():
    im = art.Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for b in ((26, 6, 38, 58), (6, 26, 58, 38)):
        d.rectangle(b, fill=(26, 26, 27, 255))
    return im


def stronger(im, k=1.7):
    """Moulded marks read deeper in photographs than one shade of grey does."""
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: min(255, round(v * k))))
    return im


def prints(put):
    put("apple", vivid(rainbow(360)))
    put("mic", mic_slot())
    put("sideapple", smoke_apple())
    put("sideholes", side_holes())
    put("grille", grille())
    put("badge", badge())
    put("f_phones", stronger(icon("phones", 5.2, 0.46)))
    put("f_speaker", stronger(icon("speaker", 5.0, 0.44)))
    put("f_zip", stronger(zip_word()))
    put("f_eject", stronger(eject_mark()))
    for n in ("scsi", "adb", "ether", "video", "printer", "modem", "chain"):
        put("r_" + n, stronger(icon(n, 4.8, 0.46), 2.2))
    put("rating", rating())
    put("barcode", barcode())
    put("cardface", card_face())
    put("cross", cross())
    put("din8", din_face(8))
    put("din4", din_face(4))
    put("din4d", din_face(4, (40, 40, 42)))
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)).convert("RGBA"))
    put("db15", ports.face_art(25.6, 8.7, ports.rows(15)).convert("RGBA"))
