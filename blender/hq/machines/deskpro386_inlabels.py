"""Labels inside the Compaq Deskpro 386s/20, set anew after photos M/10 to M/12 of listing 168783813808.
Lines that no photo shows sharply stand as grey bars of the same length; numbers of the single machine are left out.
Sources: deskpro386.sources.md, "Inside".
"""

import art
from machines import deskpro386_layout as lay
from machines import deskpro386_mark as mark
from machines.gateway_labels import HEAVY, SANS, Draft

Image, ImageDraw = art.Image, art.ImageDraw
INK = (24, 24, 26)


def left(p, a, h, s, mm, ink=INK, spec=SANS):
    p.d.text(p.xy(a, h), s, font=art.font(spec, mm * p.k * 1.37), fill=ink, anchor="ls")


def chips():
    """Every larger part of the board with its size, for the drawing on the label."""
    for a, h, ln, wide, _n, turn, *_ in lay.SOIC:
        yield (a, h, wide, ln) if turn else (a, h, ln, wide)
    for a, h, w, t, *_ in lay.QFP:
        yield a, h, w, t
    for a, h, s, *_ in lay.PLCC + lay.BUMPER:
        yield a, h, s, s
    for a, h, w, t, *_ in lay.OSC:
        yield a, h, w, t
    for a, h in lay.SOJ:
        yield a, h, 9.5, 24


def system_label(k=8):
    """Drawing of the board and table of its switches: 170 x 109 mm on the plate over the diskette drive. The photo has SWTCH."""
    from PIL import ImageFilter

    p = Draft(0, 0, 170, 109, k, (232, 231, 226))
    x0, y0, x1, y1 = *p.xy(4.5, 104.5), *p.xy(165.5, 4)
    p.d.rounded_rectangle((x0, y0, x1, y1), 7 * k, outline=INK, width=2)
    p.words(37, 99.6, "Compaq Personal Computer", 2.5, INK, 0, HEAVY)
    p.words(37, 95.3, "System Board", 2.5, INK, 0, HEAVY)
    left(p, 9, 7.6, "122128-002", 2.0)
    # the board turned round: rear edge below, as one sees it from behind
    s, a1, h1 = 0.216, 66.0, 90.0

    def q(a, h):
        return p.xy(a1 - a * s, h1 - h * s)

    p.d.line([q(*c) for c in (*lay.OUTLINE, lay.OUTLINE[0])], fill=INK, width=4)
    for a, h, w, t in chips():
        p.d.rectangle((*q(a + w / 2, h - t / 2), *q(a - w / 2, h + t / 2)), outline=INK, width=2)
    for a in lay.ISA_A:
        for u, v in (lay.ISA8, lay.ISA16):
            p.d.rectangle((*q(a + 3.5, u), *q(a - 3.5, v)), fill=INK)
    p.d.rectangle((*q(lay.SHORT[0] + 3.5, lay.SHORT[1]), *q(lay.SHORT[0] - 3.5, lay.SHORT[2])), fill=INK)
    for a, n in zip(lay.SIMM_A, ("J3", "J2", "J1"), strict=True):
        p.d.rectangle((*q(a + 3.2, 16), *q(a - 3.2, 128)), outline=INK, width=2)
        p.words(a1 - a * s, h1 - 137 * s, n, 1.5, INK)
    a, h, ln, w = lay.MEMSLOT
    p.d.rectangle((*q(a + w / 2, h - ln / 2), *q(a - w / 2, h + ln / 2)), outline=INK, width=2)
    p.words(a1 - a * s, h1 - 137 * s, "J4", 1.5, INK)
    for a, h, w in (lay.ROM, lay.FPU):
        for g in (0, 2.4):
            p.d.rectangle((*q(a + w / 2 - g, h - w / 2 + g), *q(a - w / 2 + g, h + w / 2 - g)), outline=INK, width=2)
    for h, n in (*lay.HEADERS, (276, 22)):
        p.d.rectangle((*q(264, h - n * 1.4), *q(254, h + n * 1.4)), outline=INK, width=2)
    for key, w in (("vga", 26), ("serial", 26), ("printer", 48), ("mouse", 13), ("keyboard", 13)):
        p.d.rectangle((*q(lay.PORT_A[key] + w / 2, 321), *q(lay.PORT_A[key] - w / 2, 337)), outline=INK, width=2)
    # the switch, enlarged
    (x, y), r = q(*lay.SWITCH), 6.0 * k
    p.d.rectangle((x - 2 * k, y - k, x + 2 * k, y + k), fill=INK)
    p.d.ellipse((x - r, y - r, x + r, y + r), outline=INK, width=2)
    cx, cy = p.xy(91, 52)
    p.d.line((x + r * 0.62, y - r * 0.78, cx - 7.6 * k, cy + 9.2 * k), fill=INK, width=2)
    p.d.ellipse((cx - 12 * k, cy - 12 * k, cx + 12 * k, cy + 12 * k), outline=INK, width=2)
    p.words(91, 58.4, "SW1", 2.7, INK, 0, HEAVY)
    p.d.rounded_rectangle((cx - 8.6 * k, cy - 3.2 * k, cx + 8.6 * k, cy + 6 * k), k, outline=INK, width=3)
    for i in range(6):
        u = cx + (i - 2.5) * 2.6 * k
        p.d.rectangle((u - 0.8 * k, cy - 0.8 * k, u + 0.8 * k, cy + 4.6 * k), outline=INK, width=2)
        p.d.rectangle((u - 0.8 * k, cy - 0.8 * k, u + 0.8 * k, cy + 1.4 * k), fill=INK)
        p.words(91 + (i - 2.5) * 2.6, 54, str(i + 1), 1.1, INK)
    # the warning
    p.d.rounded_rectangle((*p.xy(76, 101.6), *p.xy(106, 83)), 2 * k, outline=INK, width=2)
    p.words(91, 98.4, "CAUTION", 2.1, INK)
    p.d.line((*p.xy(78, 96.2), *p.xy(104, 96.2)), fill=INK, width=2)
    for i, w in enumerate(("Do not operate the", "computer", "with the system unit", "cover removed.")):
        p.words(91, 93.8 - 2.8 * i, w, 1.6, INK)
    # the table
    p.words(131, 100, "SWTCH SETTINGS", 2.3, INK, 0, HEAVY)
    left(p, 116.4, 93.8, "SW1", 1.9, INK, HEAVY)
    left(p, 127.4, 93.8, "Function", 1.9, INK, HEAVY)
    names = ("Integrated VGA", "ROM-resident SETUP", "External boot", "Power-on password", "Reserved", "Diskette write")
    for i, n in enumerate((*names, "")):
        h = 91.6 - 12.5 * i
        p.d.line((*p.xy(113, h), *p.xy(156, h)), fill=INK, width=3)
        if not n:
            break
        left(p, 117.5, h - 4.4, f"{i + 1}.", 1.9)
        left(p, 127.4, h - 4.4, n, 1.9)
        p.dot(118.6, h - 6.5, 0.6, INK)
        for j, (s1, s2) in enumerate((("On", "Enable"), ("Off", "Disable"))):
            left(p, 122.2, h - 7.2 - 2.7 * j, s1, 1.9)
            left(p, 127.4, h - 7.2 - 2.7 * j, s2, 1.9)
    p.dot(119.6, 14.6, 0.6, INK)
    left(p, 121.4, 13.8, "= Denotes factory settings", 1.8)
    x, y = p.xy(135, 11.4)
    logo = mark.mask(p.im.size, mark.COMPAQ, x, y, 3.2 * k)
    p.im.paste(Image.new("RGB", p.im.size, INK), (0, 0), logo)
    p.d.line((*p.xy(113, 6.8), *p.xy(155, 6.8)), fill=INK, width=5)
    return Image.blend(
        p.im, p.im.filter(ImageFilter.MinFilter(3)), 0.8
    )  # the print of the photo is heavier than the font


def bars(p, rng, a, h, w, n, step, t, ink):
    """Lines of small print that cannot be read in the photo."""
    for i in range(n):
        x, end = a, a + w * (1 if i < n - 1 else 0.55)
        while x < end:
            ln = min(rng.uniform(1.4, 5.0), end - x)
            p.rect(x + ln / 2, h - i * step, ln, t, ink)
            x += ln + 0.8


def yellow_label(rng, k=8):
    """Yellow warning in four languages on the left wall: 62 x 44 mm."""
    p = Draft(0, 0, 62, 44, k, (24, 24, 26))
    p.rect(31, 22, 59.4, 41.4, (246, 214, 14))
    for i, s in enumerate(("CAUTION", "ADVARSEL", "VAROITUS", "VARNING")):
        h = 39.6 - 10 * i
        p.words(31, h, s, 2.6, INK, 0, HEAVY)
        bars(p, rng, 5, h - 3.2, 52, 3, 1.7, 0.62, (120, 106, 24))
    return p.im


def supply_label(rng, k=7):
    """Pale blue warning on the side of the power supply; only the start of each line shows."""
    p = Draft(0, 0, 92, 70, k, (198, 208, 218))
    for h, s, rows in ((61, "CAUTION!", ("Do not remove this",)), (32, "ATTENTION!", ("Ne retirer ce",))):
        left(p, 8, h, s, 4.0, INK, HEAVY)
        for i, w in enumerate(rows):
            left(p, 8, h - 6 - 4.6 * i, w, 2.6)
        x = 8 + p.d.textlength(rows[0], font=art.font(SANS, 2.6 * k * 1.37)) / k + 1.2
        bars(p, rng, x, h - 5.1, 80 - x, 1, 4.6, 1.2, (104, 110, 118))
        bars(p, rng, 8, h - 9.7, 72, 3, 4.6, 1.2, (104, 110, 118))
    return p.im


def rev_strip(k=8):
    """White strip along the left edge of the board, 6 x 320 mm, with the board's number."""
    p = Draft(0, 0, 320, 6, k, (226, 226, 220))
    p.words(320 - 296 + 24, 3, "112684-003 REV. N", 3.4, INK, 0, HEAVY)
    for h in (311.5, 163, 60.6):  # joints between the pieces
        p.rect(320 - h, 3, 1.2, 6, (70, 72, 70))
    return p.im


def holes(kind, w, h, k=5):
    """Punched sheet of the power supply's top: round holes on the left, upright slots on the right."""
    p = Draft(0, 0, w, h, k, (160, 165, 167))
    dark = (26, 27, 29)
    if kind == "round":
        for j in range(int(h / 3.7)):
            for i in range(int((w - 1) / 4.3)):
                p.dot(2.6 + 4.3 * i + 2.15 * (j % 2), 2.4 + 3.7 * j, 1.45, dark)
    else:
        for i in range(int(w / 4.6)):
            for j in range(int(h / 13.0) + 1):
                a, y = 2.6 + 4.6 * i, 5.6 + 13.0 * j - 6.5 * (i % 2)
                p.d.rounded_rectangle((*p.xy(a - 1.2, y + 4.9), *p.xy(a + 1.2, y - 4.9)), 1.2 * k, fill=dark)
    return p.im


def cone(k=6):
    """Loudspeaker seen from the front."""
    n = 54 * k
    im = Image.new("RGB", (n, n), (70, 62, 54))
    d = ImageDraw.Draw(im)
    for r, c in (
        (26.6, (120, 100, 80)),
        (25, (84, 66, 50)),
        (22, (96, 76, 58)),
        (18, (88, 68, 52)),
        (13, (98, 78, 60)),
        (8, (74, 58, 44)),
    ):
        d.ellipse((n / 2 - r * k, n / 2 - r * k, n / 2 + r * k, n / 2 + r * k), fill=c)
    return im
