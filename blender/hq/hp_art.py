"""Printed matter for the HP set: badges, front and rear legends, key layout."""

import math

import art
import hp_ports as hpp
import keyboard as kb
from machines.b160l.layout import STATUS

GREY, INK = (98, 96, 92), (38, 38, 42)
MOULDED = (150, 146, 134)  # letters that only stand out of the plastic: c44, c02
NAVY, MAROON = (44, 48, 68), (92, 38, 48)
CTRL = (50.0, 7.0, 158.0, 23.0)  # x, z, width, height of the control legends, mm
MONBAR = (-176.0, 0.0, 340.0, 13.0)  # left end, -, width, legend height
KBTAG = (76.0, 17.0)
TOPCUT = (6.6, 5.0)
SANS, BOLD = "Nimbus Sans", "Nimbus Sans:bold"


def hp_logo(h, color):
    """Rounded plate, light disc, slanted hp whose stems run out of the disc."""
    ss = 4
    n = h * ss
    w = round(n * 1.42)
    im = art.Image.new("RGBA", (w, n), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, n - 1), n * 0.16, fill=(*color, 255))
    r, cx, cy = n * 0.4, w / 2, n / 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(236, 235, 230, 255))
    t = max(2, round(n * 0.075))
    sl = 0.32  # slant

    def stem(x, y0, y1):
        d.line((cx + (x - y0 * sl) * n, cy + y0 * n, cx + (x - y1 * sl) * n, cy + y1 * n), fill=(*color, 255), width=t)

    def arch(x, y0, y1, w):
        pts = []
        for i in range(13):
            a = math.pi * (1 - i / 12)
            yy = y0 + 0.09 - 0.09 * math.sin(a)
            pts.append((cx + (x + w / 2 + w / 2 * math.cos(a) - yy * sl) * n, cy + yy * n))
        d.line(pts, fill=(*color, 255), width=t, joint="curve")
        stem(x + w, y0 + 0.08, y1)

    stem(-0.2, -0.4, 0.2)
    arch(-0.2, -0.13, 0.2, 0.14)
    stem(0.07, -0.13, 0.42)
    arch(0.07, -0.13, 0.12, 0.15)
    d.line((cx + (0.07 - 0.17 * sl) * n, cy + 0.18 * n, cx + (0.18 - 0.17 * sl) * n, cy + 0.18 * n),
           fill=(*color, 255), width=t)  # fmt: skip
    return im.resize((round(w / ss), h), art.Image.LANCZOS)


def stretched(d_im, x, y, s, px, color, stretch=1.28, spec=BOLD):
    """Extended grotesque: Helvetica bold stretched, as on the badge."""
    t = art.text(s, spec, px, color, 2)
    t = t.resize((round(t.width * stretch), t.height), art.Image.LANCZOS)
    d_im.paste(t, (round(x), round(y)), t)
    return x + t.width


def plate(w_mm, h_mm, k, tint, model, right, squash=1.28):
    im = art.Image.new("RGB", (round(w_mm * k), round(h_mm * k)), (205, 204, 198))
    d = art.ImageDraw.Draw(im)
    d.rectangle((1, 1, im.width - 2, im.height - 2), outline=(150, 149, 145), width=2)
    h = im.height
    logo = hp_logo(round(h * 0.68), tint)
    im.paste(logo, (round(h * 0.16), round(h * 0.16)), logo)
    x = h * 0.24 + logo.width
    e = stretched(im, x, h * 0.17, "HEWLETT", h * 0.36, INK, squash)
    e = max(e, stretched(im, x, h * 0.53, "PACKARD", h * 0.36, INK, squash))
    right(im, e + h * 0.3, h, model)
    return im


def model_no(im, x, h, model):
    t = art.text(model, SANS, h * 0.42, INK, 2)
    im.paste(t, (round(x), round(h * 0.48)), t)


def controls():
    """Everything moulded or printed round the front controls, in millimetres."""
    k = 9
    x0, z0, w, h = CTRL
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*GREY, 0))
    d = art.ImageDraw.Draw(im)
    c = (*GREY, 255)

    def P(x, z):
        return (x - x0) * k, (z0 + h - z) * k

    def txt(s, x, z, mm, spec=BOLD):
        d.text(P(x, z), s, font=art.font(spec, mm * k * 1.36), fill=c, anchor="mm")

    def ln(*pts, t=0.35):
        d.line([P(*q) for q in pts], fill=c, width=round(t * k), joint="curve")

    def circ(x, z, r, a=0, b=360, t=0.35):
        (u, v), q = P(x, z), r * k
        d.arc((u - q, v - q, u + q, v + q), a, b, fill=c, width=round(t * k))

    for n, x in zip("4321", STATUS.values(), strict=True):
        txt(n, x, 26.5, 1.7)
    txt("Mute", 123.7, 26.6, 1.7)
    txt("Volume", 148.3, 26.6, 1.7)
    txt("Audio", 188.8, 26.7, 1.7)
    ln((175.1, 25.2), (175.1, 26.8), (184.4, 26.8))
    ln((193.2, 26.8), (203.1, 26.8), (203.1, 25.2))
    txt("Headset", 183, 12.4, 1.7)
    txt("Mic", 197.7, 12.3, 1.7)
    circ(174.7, 12.8, 1.6, 150, 390)
    d.ellipse((*P(172.7, 12.8), *P(173.7, 10.6)), fill=c)
    d.ellipse((*P(175.7, 12.8), *P(176.7, 10.6)), fill=c)
    d.ellipse((*P(202.1, 14.4), *P(203.9, 11.8)), outline=c, width=3)
    circ(203, 12.8, 1.7, 0, 180)
    ln((203, 11.1), (203, 9.8), (201.7, 9.8), (204.3, 9.8))
    # power off / on: a pushbutton out and in
    for x, up in ((53.8, 1.6), (72.6, 0)):
        ln((x - 2, 11), (x + 2, 11))
        ln((x - 1, 11), (x - 1, 11.8), (x + 1, 11.8), (x + 1, 11))
        if up:
            circ(x, 14.6, 1.1, -50, 230)
            ln((x, 14.6), (x, 16.2))
        else:
            ln((x, 13.4), (x, 15.8))
    # heart, diamond (bus), out and in arrows (LAN)
    hx, dx, out, back = STATUS.values()
    circ(hx - 0.8, 14.3, 0.9, 170, 370)
    circ(hx + 0.8, 14.3, 0.9, 170, 370)
    ln((hx - 1.7, 14.1), (hx, 11.7), (hx + 1.7, 14.1))
    ln((dx, 15.1), (dx + 1.8, 13.4), (dx, 11.7), (dx - 1.8, 13.4), (dx, 15.1))
    for x, s in ((out, 1), (back, -1)):
        ln((x, 11.9), (x, 15.1))
        t = 15.1 if s > 0 else 11.9
        ln((x - 1, t - s), (x, t), (x + 1, t - s))
    for i in range(7):
        ln((101.5 + i * 1.3, 11.0), (102.1 + i * 1.3, 11.0))
    # speaker, level wedge
    for x, z in ((122.7, 13.2), (139.2, 13.2)):
        d.polygon([P(x, z - 0.6), P(x + 0.8, z - 0.6), P(x + 2, z - 1.6), P(x + 2, z + 1.6), P(x + 0.8, z + 0.6),
                   P(x, z + 0.6)], fill=c)  # fmt: skip
    circ(140.8, 13.2, 1.5, -45, 45)
    circ(140.8, 13.2, 2.5, -45, 45)
    d.polygon([P(148.8, 12.3), P(157, 12.3), P(157, 13.9)], fill=c)
    return im


def monitor_bar():
    k = 5.8
    im = art.Image.new("RGBA", (round(MONBAR[2] * k), round(MONBAR[3] * k)), (*GREY, 0))
    d = art.ImageDraw.Draw(im)
    f = art.font(BOLD, 1.75 * k * 1.36)
    for s, x in (("RESET", 15), ("CTRL", 30.4), ("C.TEMP", 58), ("CONV", 71), ("GEOM", 84), ("SIZE", 97),
                 ("CENT", 110), ("SELECT", 146)):  # fmt: skip
        d.text((x * k, 9.8 * k), s, font=f, fill=(*MOULDED, 255), anchor="mt")
    d.text((279 * k, 5.6 * k), "POWER\nSAVING", font=f, fill=(*MOULDED, 255), anchor="mm", align="center")
    for x in (190.5, 242):
        d.ellipse(((x - 1) * k, 10.2 * k, (x + 1) * k, 12.2 * k), outline=(*MOULDED, 255), width=2)
    x, y = 324 * k, 5.8 * k
    d.arc((x - 9, y - 9, x + 9, y + 9), -50, 230, fill=(*GREY, 255), width=3)
    d.line((x, y - 12, x, y - 1), fill=(*GREY, 255), width=3)
    return im


def artwork(a, model="B160L"):
    at = art.Atlas(2048, 2048)
    out = {}

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("bar", monitor_bar())
    put("ctl", controls())
    tag = art.Image.new("RGBA", (round(KBTAG[0] * 8), round(KBTAG[1] * 8)), (*GREY, 0))
    d = art.ImageDraw.Draw(tag)
    d.rounded_rectangle((2, 2, tag.width - 3, tag.height - 3), 6, outline=(*GREY, 210), width=3)
    logo = hp_logo(52, (150, 149, 145))
    tag.paste(logo, (130, 42), logo)
    for i, s in enumerate(("HEWLETT", "PACKARD")):
        t = art.text(s, BOLD, 27, (150, 149, 145), 2)
        t = t.resize((round(t.width * 1.28), t.height), art.Image.LANCZOS)
        tag.paste(t, (216, 42 + i * 27), t)
    put("kbtag", tag)
    disc = art.Image.new("RGBA", (190, 100), (*GREY, 0))
    d = art.ImageDraw.Draw(disc)
    f = (138, 134, 121, 255)
    d.text((95, 14), "COMPACT", font=art.font(BOLD, 30), fill=f, anchor="mm")
    d.text((95, 62), "disc", font=art.font("Nimbus Sans:bold", 88), fill=f, anchor="mm")
    put("disc", disc)
    ej = art.Image.new("RGBA", (120, 70), (*GREY, 0))
    art.ImageDraw.Draw(ej).polygon([(60, 6), (112, 62), (8, 62)], outline=(112, 109, 98, 255), width=5)
    put("eject", ej)
    # raised marks on the CD-ROM drive: headphones by the socket, wedge over the thumbwheel
    hd = art.Image.new("RGBA", (120, 140), (*GREY, 0))
    d = art.ImageDraw.Draw(hd)
    edge = (112, 109, 98, 255)
    d.arc((18, 10, 102, 110), 160, 20, fill=edge, width=6)
    for x in (14, 78):
        d.rounded_rectangle((x, 76, x + 28, 128), 12, outline=edge, width=6)
    put("phones", hd)
    wd = art.Image.new("RGBA", (240, 60), (*GREY, 0))
    art.ImageDraw.Draw(wd).polygon([(6, 54), (234, 6), (234, 54)], outline=edge, width=6)
    put("wedge", wd)
    put("hplogo", hp_logo(80, NAVY))
    pa = art.Atlas(2048, 2048, (205, 204, 198, 255), 6)
    hpp.prints(put, lambda n, pic: put(n, pic.convert("RGBA"), pa), hp_logo, model)
    put("bmon", plate(61.5, 12.6, 14, MAROON, "A4033A", model_no, 1.0), pa)
    out["swatch"] = {}
    for n, c in hpp.SWATCH.items():
        r = pa.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/hp_decals.png")
    pa.im.convert("RGB").save(f"{a}/hp_badge.png")
    out["keys"] = kb.legends(enhanced_keys(), f"{a}/hpkeys.png", (74, 72, 70), "Nimbus Sans", TOPCUT)
    return out


def enhanced_keys():
    """101-key layout with the wide-gapped bottom row. Origin: top left of the digit row."""
    u, s = kb.U, 2.1
    keys = []

    def add(x, y, spec, **kw):
        keys.extend(kb.row(x * u, y * u, spec, **kw)[0])

    def al(c):
        return [("t", 1.6, 4.8, 3.2, c)]

    def two(p):
        return [("t", 1.7, 4.4, 2.7, p[0]), ("t", 1.7, 10.4, 2.7, p[1])]

    def word(t, y=4.6):
        return [("t", 1.3, y, s, t)]

    def arr(w, x=1.6, y=2.0):
        return ("a", x, y, 4.0, w)

    bump = [("dot", 5.0, 12.0, 0.8, 0), ("dot", 5.8, 12.0, 0.8, 0)]
    add(
        0,
        0,
        [(1, two(c)) for c in "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 _- +=".split()]
        + [(2, [*word("Backspace"), arr("l", 1.6, 7)])],
        row=1,
    )
    row = [(1, al(c)) for c in "QWERTYUIOP"] + [(1, two("{[")), (1, two("}]")), (1.5, two("|\\"))]
    add(0, 1, [(1.5, [*word("Tab"), arr("l", 1.6, 6.4), arr("r", 7, 8)]), *row], row=2)
    row = [(1, al(c) + (bump if c in "FJ" else [])) for c in "ASDFGHJKL"] + [(1, two(":;")), (1, two("\"'"))]
    add(0, 2, [(1.75, word("Caps Lock")), *row, (2.25, [*word("Enter"), arr("l", 1.6, 7)])], row=3)
    row = [(1, al(c)) for c in "ZXCVBNM"] + [(1, two("<,")), (1, two(">.")), (1, two("?/"))]
    shift = [*word("Shift"), arr("u", 1.6, 7)]
    add(0, 3, [(2.25, shift), *row, (2.75, shift)], row=3)
    add(0, 4, [(1.5, word("Ctrl")), (1, None), (1.5, word("Alt"))], row=4)
    keys.append(kb.Key(4 * u, 4 * u, 7 * u, u, [], "a", 4, -0.7))
    add(11, 4, [(1.5, word("Alt")), (1, None), (1.5, word("Ctrl"))], row=4)
    nav, num = 15.25, 18.5
    add(nav, 0, [(1, word(w)) for w in ("Insert", "Home", "Page\nUp")], row=1)
    add(nav, 1, [(1, word(w)) for w in ("Delete", "End", "Page\nDown")], row=2)
    add(nav + 1, 3, [(1, [arr("u")])], row=3)
    add(nav, 4, [(1, [arr(w)]) for w in "ldr"], row=4)
    ops = [(1, [("t", 1.8, 5, 3.4, c)]) for c in "/*-"]
    add(num, 0, [(1, word("Num\nLock")), *ops], row=1)

    def pad(c, w):
        return al(c) + ([arr(w, 1.6, 7.4)] if len(w) == 1 else [("t", 1.6, 11.6, s, w)])

    for i, r in enumerate((("7Home", "8u", "9PgUp"), ("4l", "5", "6r"), ("1End", "2d", "3PgDn"))):
        add(num, i + 1, [(1, pad(c[0], c[1:]) if len(c) > 1 else al(c) + bump) for c in r], row=2 + (i > 0))
    add(num, 4, [(2, pad("0", "Ins")), (1, pad(".", "Del"))], row=4)
    keys.append(kb.Key((num + 3) * u, u, u, 2 * u, [("t", 1.8, 5, 3.4, "+")], "a", 2))
    keys.append(kb.Key((num + 3) * u, 3 * u, u, 2 * u, word("Enter"), "a", 3))
    fy = -1.55
    add(0, fy, [(1, word("Esc"))], row=0)
    for g, x in enumerate((2, 6.5, 11)):
        add(x, fy, [(1, word(f"F{g * 4 + i + 1}")) for i in range(4)], row=0)
    add(nav, fy, [(1, word(w)) for w in ("Print\nScreen", "Scroll\nLock", "Pause")], row=0)
    return keys
