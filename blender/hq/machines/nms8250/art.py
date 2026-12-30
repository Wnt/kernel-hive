"""Printed matter of the Philips NMS 8250, its keyboard and the MSX mouse; the monitor's is in philips_cm8833_art
(Pillow only, no photo is used). The shield, the MSX badge and the jigsaw piece are traced shapes in their own units; lettering is Helvetica Neue, Times
and Avenir from macOS, else what fc-match gives."""

import math

import art
from machines.shared import philips_cm8833_art as cm
from machines.shared.philips_cm8833_art import (
    BLACK, canvas, curve, disc, done, drawn, face, PALE, relief, sheet, square_mark, stroke, word, wordmark, words
)

ORANGE = (208, 86, 42)
GREY = (168, 166, 160)
LIGHT, DARK = (158, 155, 143), (60, 61, 67)  # keycaps
# plain small parts share one atlas material and sample a flat patch each: fewer draws
SWATCH = {"black": "#1c1c1e", "void": "#060607", "rubber": "#141415", "plate": "#232329", "deckblack": "#1f1f23", "blue": "#2a72a6", "blueslot": "#0b1a2b",
          "yellow": "#d5a522", "white": "#d8d5cc", "gold": "#b4934f", "bone": "#dcdbd3", "olive": "#8f8a63", "oliveg": "#a19c84",
          "knob": "#85878a", "amber": "#5e4322", "ledge": "#484950", "contact": "#77736a", "lampgreen": "#1d2b1f", "capslens": "#3d2422", "lampoff": "#6d7f74", "cord": "#1a1a1b", "greyjack": "#b9b6ab",
          "drive": "#2b2c31", "drivelip": "#3a3b41", "ears": "#8a6a3e"}  # fmt: skip
GLOSS = {"stripblack": "#0b0b0d", "button": "#121215"}


# --- marks ---------------------------------------------------------------------


def msx(k, ink, w=12.4, two=True, letters=None):
    """MSX badge in the units it was traced in: box 678 x 300, letters left open (or in `letters`)."""
    full = (850 if two else 678) + 8
    s = w / 678
    im, d, u = canvas(full * s, 308 * s, k)
    q = lambda x, y: ((x - 23) * s * u, (y - 486) * s * u)  # noqa: E731
    lw = lambda v: v * s * u  # noqa: E731
    d.rounded_rectangle((*q(27, 490), *q(705, 790)), radius=lw(10), fill=255)
    t = art.Image.new("L", im.size, 0)
    e = art.ImageDraw.Draw(t)
    e.polygon([q(*p) for p in ((93, 740), (133, 543), (188, 543), (208, 618), (238, 543), (290, 543), (324, 740), (280, 740), (256, 682),
                               (234, 740), (184, 740), (165, 682), (146, 740))], fill=255)  # fmt: skip
    s_ = curve([(520, 568), (440, 568), (362, 568), (336, 592), (352, 622), (410, 638), (442, 666), (430, 702), (392, 715), (340, 715), (302, 715)])
    stroke(e, [q(*p) for p in s_], lw(50))
    e.polygon([q(*p) for p in ((492, 543), (556, 543), (640, 740), (572, 740))], fill=255)
    e.polygon([q(*p) for p in ((580, 543), (638, 543), (496, 740), (440, 740))], fill=255)
    im.paste(0, (0, 0), t)
    if two:
        f = face("bold", 197 * s * u * 100 / -face("bold", 100).getbbox("H", anchor="ls")[1])
        d.text(q(718, 788), "2", font=f, fill=255, anchor="ls")
    out = done(im, ink)
    if letters:
        base = done(t, letters)
        base.alpha_composite(out)
        return base
    return out


def star(d, x, y, r, q, u):
    pts = []
    for i in range(8):
        a, rr = math.pi / 4 * i, r if i % 2 == 0 else r * 0.17
        pts.append(q(x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=255)


def shield(w, k, ink):
    """Philips shield, 550 x 750 units: word, waves and four stars in a circle."""
    s = w / 550
    im, d, u = canvas(w + 0.1, 752 * s, k)
    q = lambda x, y: (x * s * u, y * s * u)  # noqa: E731
    lw = lambda v: max(1, round(v * s * u))  # noqa: E731
    d.rounded_rectangle((*q(1, 1), *q(549, 749)), radius=273 * s * u, fill=255, corners=(False, False, True, True))
    d.rounded_rectangle((*q(18, 18), *q(532, 732)), radius=257 * s * u, fill=0, corners=(False, False, True, True))
    word(d, *q(40, 72), 90 * s * u)
    cx, cy, r = 275, 468, 238
    d.ellipse((*q(cx - r, cy - r), *q(cx + r, cy + r)), fill=255)
    d.ellipse((*q(cx - r + 16, cy - r + 16), *q(cx + r - 16, cy + r - 16)), fill=0)
    inner = art.Image.new("L", im.size, 0)
    e = art.ImageDraw.Draw(inner)
    for dy in (-34, 0, 34):
        pts = [q(x, 470 + dy - 17 * math.sin(2 * math.pi * (x - 47) / 232)) for x in range(30, 522, 6)]
        e.line(pts, fill=255, width=lw(17), joint="curve")
    for x, y, a in ((163, 358, 98), (224, 298, 72), (384, 590, 98), (322, 650, 72)):
        star(e, x, y, a, q, u)
        e.line([q(x - a * 1.3, y), q(x + a * 0.7, y)] if x < 275 else [q(x - a * 0.7, y), q(x + a * 1.3, y)], fill=255, width=lw(9))
        e.line([q(x, y - a * 1.3), q(x, y + a * 0.7)] if x < 275 else [q(x, y - a * 0.7), q(x, y + a * 1.3)], fill=255, width=lw(9))
    clip = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(clip).ellipse((*q(cx - r + 8, cy - r + 8), *q(cx + r - 8, cy + r - 8)), fill=255)
    im.paste(255, (0, 0), _mul(inner, clip))
    return done(im, ink)


def _mul(a, b):
    from PIL import ImageChops

    return ImageChops.multiply(a, b)


def jigsaw(w, k, ink):
    """The New Media Systems jigsaw piece: a knob to the left, a socket in the top."""
    s = w / 270
    im, d, u = canvas(w, 204 * s, k)
    q = lambda x, y: ((x - 1580) * s * u, (y - 1349) * s * u)  # noqa: E731
    d.polygon([q(*p) for p in ((1655, 1356), (1712, 1352), (1785, 1352), (1848, 1357), (1846, 1552), (1650, 1552), (1662, 1484), (1662, 1418))], fill=255)
    disc(d, *q(1616, 1450), 36 * s * u)
    d.polygon([q(*p) for p in ((1630, 1417), (1664, 1410), (1664, 1492), (1630, 1483))], fill=255)
    disc(d, *q(1748, 1388), 38 * s * u, 0)
    d.polygon([q(*p) for p in ((1712, 1345), (1786, 1345), (1778, 1366), (1784, 1380), (1712, 1380), (1720, 1366))], fill=0)
    return done(im, ink)


def newmedia(w, k, ink):
    """Bold serif words set close together, stretched to w mm."""
    ss = 4
    cap = w * 0.098 * k * ss
    f = face("serif", cap * 100 / -face("serif", 100).getbbox("H", anchor="ls")[1])
    parts, gap = ("New", "Media", "Systems"), cap * 0.3
    ln = sum(f.getlength(s) for s in parts) + 2 * gap
    im = art.Image.new("L", (round(ln), round(cap * 1.6)), 0)
    d, x = art.ImageDraw.Draw(im), 0
    for s in parts:
        d.text((x, cap * 1.12), s, font=f, fill=255, anchor="ls")
        x += f.getlength(s) + gap
    return cm.inked(im.resize((round(w * k), round(im.height / ss)), art.Image.LANCZOS), ink)


# --- labels ----------------------------------------------------------------------


def rating_pc(k):
    """Type label on the rear, 60 x 30 mm; the serial number is left blank."""
    im, d, u, t, end = sheet(60, 30, k, (222, 220, 213))
    t(10, 4.6, "TYPE", 2.7, "med")
    t(26.8, 4.6, "NMS8250/00", 2.7, "med", width=22.8)
    t(3.6, 8.6, "220V", 2.7, "med")
    d.line([(12.4 * u, 7.6 * u), (13.4 * u, 6.8 * u), (14.4 * u, 7.4 * u), (15.4 * u, 6.7 * u)], fill=BLACK, width=round(0.3 * u))
    t(26.8, 8.6, "50Hz", 2.7, "med")
    t(48, 8.6, "30W", 2.7, "med")
    word(art.ImageDraw.Draw(im), 19 * u, 9.4 * u, 4.0 * u, BLACK, (222, 220, 213))
    square_mark(d, u, 50.4, 14.4, 5.2)
    t(15.8, 23.8, "Made   in   Japan", 2.6, "med", width=27)
    t(3.8, 28.6, "Nr. F F 0 0 7", 2.9, "reg")
    return end()


def mouse_label(k):
    """Type label under the mouse, 45 x 17.6 mm; the serial number is left blank."""
    im, d, u, t, end = sheet(45, 17.6, k, (222, 222, 220))
    word(art.ImageDraw.Draw(im), 4 * u, 1.7 * u, 2.7 * u, BLACK, (222, 222, 220))
    for y, s, h in ((7.6, "NMS 1140/00", 2.3), (10.6, "8622 521 40009", 2.3), (13.5, "No.", 2.3), (16.0, "Made in Taiwan/Fabrique en Taiwan", 1.7)):
        t(4, y, s, h, "med")
    out = end().convert("RGBA")
    mark = shield(3.4, k, BLACK)
    out.alpha_composite(mark, (round(38 * k), round(1.8 * k)))
    return out


# --- keycaps ---------------------------------------------------------------------

PPM = 11.0


def keytop(w, h, spec, tone):
    """Top of a cap, w x h mm. spec: list of (kind, x, y, size, value) with x, y the middle in mm, y down."""
    ss = 3
    u = PPM * ss
    im = art.Image.new("RGB", (round(w * u), round(h * u)), DARK if tone == "d" else LIGHT)
    d = art.ImageDraw.Draw(im)
    ink = (226, 226, 222) if tone == "d" else (255, 255, 252)
    lw = round((0.42 if tone == "d" else 0.52) * u)
    for kind, x, y, s, v in spec:
        if kind == "t":  # value: string, or (string, width in mm)
            v, wide = v if isinstance(v, tuple) else (v, None)
            f = face("reg", s * u * 100 / -face("reg", 100).getbbox("H", anchor="ls")[1])
            m = art.Image.new("L", (round(f.getlength(v) + 0.4 * s * u), round(2.0 * s * u)), 0)
            art.ImageDraw.Draw(m).text((m.width / 2, 1.5 * s * u), v, font=f, fill=255, anchor="ms", stroke_width=round((0.035 if tone == "d" else 0.05) * u), stroke_fill=255)
            wide = wide * u * m.width / f.getlength(v) if wide else m.width * 1.16
            m = m.resize((max(1, round(wide)), m.height), art.Image.LANCZOS)
            im.paste(ink, (round(x * u - m.width / 2), round(y * u - 1.0 * s * u)), m)
        elif kind == "tri":  # outlined triangle
            r = s * u / 2
            pts = {"l": ((-0.8, 0), (0.7, -1), (0.7, 1)), "r": ((0.8, 0), (-0.7, -1), (-0.7, 1)), "u": ((0, -0.8), (1.1, 0.7), (-1.1, 0.7)),
                   "d": ((0, 0.8), (1.1, -0.7), (-1.1, -0.7))}[v]  # fmt: skip
            p = [(x * u + a * r, y * u + b * r) for a, b in pts]
            d.line([*p, p[0], p[1]], fill=ink, width=lw, joint="curve")
        elif kind == "arr":
            art.arrow(d, (x - s / 2) * u, (y - s / 2) * u, s * u, v, ink, lw)
        elif kind == "ring":
            d.ellipse(((x - s / 2) * u, (y - s / 2) * u, (x + s / 2) * u, (y + s / 2) * u), outline=ink, width=lw)
        elif kind == "ln":
            d.line([(a * u, b * u) for a, b in v], fill=ink, width=lw, joint="curve")
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


# --- atlas -----------------------------------------------------------------------


def prints(a):
    """Every printed mark into one atlas: name -> (rect, width in mm, height in mm)."""
    out, pics = {}, []

    def put(name, pic, k):
        pics.append((name, pic, pic.width / k, pic.height / k))

    k = 16
    put("philips", wordmark(5.7, k, PALE), k)
    put("philips_kb", wordmark(5.2, k, PALE), k)
    put("philips_mouse", wordmark(4.0, 16, PALE), 16)
    put("msx2", msx(24, PALE), 24)
    put("msx_mouse", msx(20, PALE, 10.2, False), 20)
    put("shield", shield(8.2, 28, PALE), 28)
    put("jigsaw", jigsaw(10.4, 24, ORANGE), 24)
    put("newmedia", newmedia(34.2, 24, ORANGE), 24)
    put("nms", words([[("lightit", "NMS "), ("boldit", "8250")]], 4.0, k, PALE, 22.6), k)
    put("specs", words([[("lightit", s)] for s in ("64 K ROM", "256 K RAM", "DOUBLE SIDED", "720 K DISK DRIVE")], 2.55, 24, PALE, 25.4, 1.41), 24)
    for n, s, w in (("power", "POWER", 12.0), ("reset", "RESET", 10.6)):
        put(n, words([[("reg", s)]], 2.35, 24, GREY, w), 24)
    put("tri_up", drawn(3.4, 1.8, 24, GREY, lambda d, u: d.polygon([(0, 1.7 * u), (1.7 * u, 0), (3.4 * u, 1.7 * u)], fill=255)), 24)
    put("tri_dn", drawn(3.4, 1.8, 24, GREY, lambda d, u: d.polygon([(0, 0), (3.4 * u, 0), (1.7 * u, 1.7 * u)], fill=255)), 24)
    # rear of the computer; s: text, cap height, width
    for n, s, w in (("r_tv", "TV  UHF   36(PAL)", 28.4), ("r_lum", "LUMINANCE", 18.6), ("r_video", "VIDEO", 9.4), ("r_audio", "AUDIO", 9.7),
                    ("r_av", "AUDIO / VIDEO  OUT", 32.8), ("r_rec", "REC/MAG", 15.8), ("r_hand", "HAND CONTROL /MANETTES", 43.5),
                    ("r_print", "PRINTER/IMPRIMANTE", 33.0), ("r_key", "KEY BOARD /CLAVIER", 32.8), ("r_1", "1", 0.9), ("r_2", "2", 1.6)):  # fmt: skip
        put(n, words([[("reg", s)]], 2.45, k, PALE, w), k)
    box = lambda d, u, w, h, r, lw: d.rounded_rectangle((0.2 * u, 0.2 * u, (w - 0.2) * u, (h - 0.2) * u), radius=r * u, outline=255, width=round(lw * u))  # noqa: E731

    def aerial(d, u):
        box(d, u, 5.4, 4.0, 0.3, 0.42)
        d.polygon([(1.7 * u, 0.9 * u), (3.7 * u, 0.9 * u), (2.7 * u, 2.1 * u)], outline=255, width=round(0.3 * u))
        d.line([(2.7 * u, 0.9 * u), (2.7 * u, 3.3 * u)], fill=255, width=round(0.36 * u))

    put("r_aerial", drawn(5.4, 4.0, 24, PALE, aerial), 24)

    def tape(d, u):
        for x in (1.6, 5.4):
            d.ellipse(((x - 1.3) * u, 0.2 * u, (x + 1.3) * u, 2.8 * u), outline=255, width=round(0.45 * u))
        d.line([(0.6 * u, 2.75 * u), (6.4 * u, 2.75 * u)], fill=255, width=round(0.45 * u))

    put("r_tape", drawn(7.0, 3.1, 24, PALE, tape), 24)
    put("r_bracket", drawn(33.0, 1.8, k, PALE, lambda d, u: d.line([(0.25 * u, 1.8 * u), (0.25 * u, 0.25 * u), (32.75 * u, 0.25 * u), (32.75 * u, 1.8 * u)],
                                                                   fill=255, width=round(0.36 * u))), k)  # fmt: skip
    put("rating_pc", rating_pc(13), 13)
    put("mouse_label", mouse_label(12), 12)
    def pierced(d, u):  # one field of the bottom sheet's perforation
        for r in range(10):
            for i in range(9 if r % 2 else 8):
                x, y = 2 + 8.1 * i + (0 if r % 2 else 4.05), 2 + 4.05 * r
                d.ellipse(((x - 1.9) * u, (y - 1.6) * u, (x + 1.9) * u, (y + 1.6) * u), fill=255)

    put("pierced", drawn(68.8, 40.5, 7, (9, 9, 10), pierced), 7)
    for n in "12":  # embossed, in a thin embossed box
        pic = art.Image.new("RGBA", (20 * 16, 7 * 16), (*PALE, 0))
        t = words([[("reg", f"SLOT  {n}")]], 2.8, 16, PALE, 15.6)
        pic.alpha_composite(t, ((pic.width - t.width) // 2, (pic.height - t.height) // 2))
        art.ImageDraw.Draw(pic).rectangle((2, 2, pic.width - 4, pic.height - 4), outline=(*PALE, 255), width=4)
        put("slot" + n, relief(pic, (34, 34, 38), (10, 10, 12), (104, 104, 110)), 16)
    cm.monitor_prints(put)
    at = art.Atlas(2048, 2048, pad=3)
    for name, pic, w, h in sorted(pics, key=lambda p: -p[1].height):
        out[name] = (at.add(pic), w, h)
    sw = {}
    for n, c in {**SWATCH, **GLOSS}.items():
        r = at.add(art.Image.new("RGBA", (16, 16), (*(int(c[i : i + 2], 16) for i in (1, 3, 5)), 255)))
        sw[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["swatch"] = sw
    at.im.save(f"{a}/nms8250_prints.png")
    return out


def artwork(a, keys, top):
    out = {"p": prints(a)}
    ka = art.Atlas(2048, 1536, bg=(*LIGHT, 255), pad=4)
    blank = {}
    for n, c in (("l", LIGHT), ("d", DARK)):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    rects = {}
    for i, q in sorted(enumerate(keys), key=lambda e: -e[1]["h"]):  # tall ones first: full shelves
        rects[i] = ka.add(keytop(*top(q), q["art"], q["tone"])) if q["art"] else (*blank[q["tone"]], *blank[q["tone"]])
    out["keys"] = [rects[i] for i in range(len(keys))]
    out["blank"] = blank
    ka.im.convert("RGB").save(f"{a}/nms8250_keys.png")
    return out
