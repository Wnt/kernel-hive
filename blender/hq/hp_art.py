"""Printed matter for the HP set: badges, front and rear legends, key layout."""

import math

import art
import keyboard as kb

GREY, INK = (120, 118, 114), (38, 38, 42)
NAVY, MAROON = (44, 48, 68), (92, 38, 48)
CTRL = (50.0, 7.0, 154.0, 23.0)  # x, z, width, height of the control legends, mm
REAR = (64.0, 63.8, 232.0, 8.6)  # centre x, z, width, height of the port legends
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


def wide(d_im, x, y, s, px, color, stretch=1.28, spec=BOLD):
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
    e = wide(im, x, h * 0.17, "HEWLETT", h * 0.36, INK, squash)
    e = max(e, wide(im, x, h * 0.53, "PACKARD", h * 0.36, INK, squash))
    right(im, e + h * 0.3, h, model)
    return im


def visualize(im, x, h, model):
    a = wide(im, x, h * 0.15, "V", h * 0.44, NAVY, 1.4)
    b = wide(im, a - h * 0.05, h * 0.21, "ISUALIZE", h * 0.36, NAVY, 1.3)
    t = art.text(model, "Nimbus Sans", h * 0.33, (96, 100, 116), 2)
    t = t.resize((round(t.width * 1.35), t.height), art.Image.LANCZOS)
    im.paste(t, (round((x + b - t.width) / 2 + h * 0.2), round(h * 0.58)), t)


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

    for n, x in zip("4321", (92, 96.2, 100.4, 104.6), strict=True):
        txt(n, x, 27.6, 1.7)
    txt("Mute", 118.8, 27.7, 1.7)
    txt("Volume", 141.8, 27.2, 1.7)
    txt("Audio", 181.4, 26.8, 1.7)
    ln((168, 25.4), (168, 26.8), (177.4, 26.8))
    ln((185.4, 26.8), (194.6, 26.8), (194.6, 25.4))
    txt("Headset", 175, 13.6, 1.7)
    txt("Mic", 188, 13.2, 1.7)
    circ(166.6, 14, 1.6, 150, 390)
    d.ellipse((*P(164.6, 14), *P(165.6, 11.8)), fill=c)
    d.ellipse((*P(167.6, 14), *P(168.6, 11.8)), fill=c)
    d.ellipse((*P(191.6, 15.6), *P(193.4, 13)), outline=c, width=3)
    circ(192.5, 14, 1.7, 0, 180)
    ln((192.5, 12.3), (192.5, 11), (191.2, 11), (193.8, 11))
    # power off / on: a pushbutton out and in
    for x, up in ((58, 1.6), (72.6, 0)):
        ln((x - 2, 11), (x + 2, 11))
        ln((x - 1, 11), (x - 1, 11.8), (x + 1, 11.8), (x + 1, 11))
        if up:
            circ(x, 14.6, 1.1, -50, 230)
            ln((x, 14.6), (x, 16.2))
        else:
            ln((x, 13.4), (x, 15.8))
    # heart, diamond (bus), out and in arrows (LAN)
    circ(91.2, 15.2, 0.9, 170, 370)
    circ(92.8, 15.2, 0.9, 170, 370)
    ln((90.3, 15), (92, 12.8), (93.7, 15))
    ln((96.2, 16.2), (98, 14.5), (96.2, 12.8), (94.4, 14.5), (96.2, 16.2))
    for x, s in ((100.4, 1), (104.6, -1)):
        ln((x, 13), (x, 16.2))
        t = 16.2 if s > 0 else 13
        ln((x - 1, t - s), (x, t), (x + 1, t - s))
    for i in range(7):
        ln((99 + i * 1.1, 11.9), (99.5 + i * 1.1, 11.9))
    # speaker, level wedge
    for x, z in ((117.8, 14.4), (134, 13.6)):
        d.polygon([P(x, z - 0.6), P(x + 0.8, z - 0.6), P(x + 2, z - 1.6), P(x + 2, z + 1.6), P(x + 0.8, z + 0.6),
                   P(x, z + 0.6)], fill=c)  # fmt: skip
    circ(135.6, 13.6, 1.5, -45, 45)
    circ(135.6, 13.6, 2.5, -45, 45)
    d.polygon([P(144, 12.8), P(151.6, 12.8), P(151.6, 14.4)], fill=c)
    return im


def ports():
    k = 7
    cx, _, w, h = REAR
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    c = (*INK, 255)

    def txt(s, x, row, mm=2.0, a="mm"):
        d.text(((cx + w / 2 - x) * k, (2.4 + 3.8 * row) * k), s, font=art.font(SANS, mm * k * 1.36), fill=c, anchor=a)

    for s, x, row in (("Line In", 158, 0), ("Line Out", 142, 0), ("Audio", 126, 0), ("Parallel", 125, 1),
                      ("Monitor", 92, 0.6), ("TOC", 75, 0.6), ("Mouse", 54, 0), ("Keyboard", 51, 1),
                      ("LAN", 20, 0), ("LAN-TP", 38, 1), ("LAN-AUI", 3, 1), ("Serial", -46, 0.6)):  # fmt: skip
        txt(s, x, row)
    for x, row, ww in ((150, 0, 1.6), (62, 0, 1.6), (62, 1, 1.6), (147, 1, 11), (103, 0.6, 4), (-36, 0.6, 4)):
        u, v = (cx + w / 2 - x) * k, (2.4 + 3.8 * row) * k
        d.rounded_rectangle((u - ww * k / 2, v - 0.9 * k, u + ww * k / 2, v + 0.9 * k), k * 0.8, fill=c)
    return im


def monitor_bar():
    k = 5.8
    im = art.Image.new("RGBA", (round(MONBAR[2] * k), round(MONBAR[3] * k)), (*GREY, 0))
    d = art.ImageDraw.Draw(im)
    f = art.font(BOLD, 1.75 * k * 1.36)
    for s, x in (("RESET", 15), ("CTRL", 30.4), ("C.TEMP", 58), ("CONV", 71), ("GEOM", 84), ("SIZE", 97),
                 ("CENT", 110), ("SELECT", 146)):  # fmt: skip
        d.text((x * k, 1.6 * k), s, font=f, fill=(*GREY, 255), anchor="mt")
    d.text((279 * k, 5.6 * k), "POWER\nSAVING", font=f, fill=(*GREY, 255), anchor="mm", align="center")
    for x in (190.5, 242):
        d.ellipse(((x - 1) * k, 1.6 * k, (x + 1) * k, 3.6 * k), outline=(*GREY, 255), width=2)
    x, y = 324 * k, 5.8 * k
    d.arc((x - 9, y - 9, x + 9, y + 9), -50, 230, fill=(*GREY, 255), width=3)
    d.line((x, y - 12, x, y - 1), fill=(*GREY, 255), width=3)
    return im


def rating():
    im = art.Image.new("RGBA", (150, 340), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    c = (*INK, 255)
    d.rounded_rectangle((2, 2, 147, 337), 8, outline=c, width=3)
    for y in (60, 130, 190, 264):
        d.line((2, y, 147, y), fill=c, width=3)
    d.line((78, 130, 78, 337), fill=c, width=3)
    for s, x, y, px in (("~AC LINE", 75, 32, 27), ("50-60Hz", 75, 80, 21), ("300W MAX", 75, 108, 21),
                        ("~ACV", 40, 160, 20), ("A MAX", 113, 160, 18), ("100-120", 40, 228, 17), ("5.0 A", 113, 228, 19),
                        ("220-240", 40, 300, 17), ("3.0 A", 113, 300, 19)):  # fmt: skip
        d.text((x, y), s, font=art.font(SANS, px), fill=c, anchor="mm")
    return im


def esd():
    im = art.Image.new("RGBA", (190, 150), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.polygon([(50, 2), (92, 72), (8, 72)], fill=(*INK, 255))
    d.line((30, 66, 62, 34), fill=(205, 201, 191, 255), width=8)
    d.multiline_text(
        (4, 80), "ELECTROSTATIC\nSENSITIVE\nDEVICES INSIDE", font=art.font(SANS, 20), fill=(*INK, 255), spacing=2
    )
    return im


def artwork(a, model="B160L"):
    at = art.Atlas(2048, 1024)
    out = {}

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("bar", monitor_bar())
    put("rear", ports())
    put("ctl", controls())
    put("ac", rating())
    put("esd", esd())
    for s in "12":
        put(s, art.text(s, BOLD, 60, INK, 2))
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
    put("hplogo", hp_logo(80, NAVY))
    at.im.save(f"{a}/hp_decals.png")

    pa = art.Atlas(1536, 512, (205, 204, 198, 255))
    put("bunit", plate(71, 10.2, 18, NAVY, model, visualize), pa)
    put("bmon", plate(61.5, 12.6, 14, MAROON, "A4033A", model_no, 1.0), pa)
    sticker = art.Image.new("RGB", (500, 95), (232, 122, 62))
    art.ImageDraw.Draw(sticker).text(
        (250, 48), "ULTRA WIDE-SE SCSI", font=art.font(SANS, 40), fill=(90, 50, 40), anchor="mm"
    )
    put("wide", sticker, pa)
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
