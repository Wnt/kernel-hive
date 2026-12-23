"""Printed matter of the FM TOWNS set. All marks are drawn here: the FM TOWNS word mark, the 1989 Fujitsu mark with its
loop, the older Fujitsu block and the Compact Disc mark are outlines read off square-on photos (see fmtowns.sources.md).
Fonts, SIL OFL from github.com/google/fonts, looked up in $HQ_FONTS: M PLUS Rounded 1c Medium (key legends, kana) and
Zen Kaku Gothic New Medium (labels); Latin legends are Nimbus Sans, stretched as on the machine."""

import math
import os

import art

try:
    from PIL import ImageFilter
except ImportError:  # inside Blender only the swatches below are used
    ImageFilter = None

GREEN, PALE, INK = (22, 178, 116), (214, 216, 214), (38, 40, 46)
CAP = {"g": (88, 88, 86), "k": (36, 37, 39)}
SWATCH = {
    "smooth": "#5b5d63", "groove": "#1c1d1f", "dark": "#232427", "black": "#0e0e10", "void": "#050506", "drive": "#5a584e", "driveslot": "#2c2a25",
    "zinc": "#bcbdbc", "chassis": "#8f9493", "cream": "#d9cf9e", "red": "#a3202a", "brass": "#8f7d55", "flap": "#55554c", "blue": "#5b76b8", "lens": "#0d1410",
    "ledoff": "#3b3330", "white": "#c9cac8", "mouse": "#63635f", "mouseplug": "#595d60", "gliss": "#a9abb2", "feet": "#34363a",
}  # fmt: skip
GLOSSY = {"gblack": "#08080a", "gdark": "#1b1c1f", "lampon": "#4fe04a", "gsteel": "#8f8d86"}
SS = 3


def face(name, px):
    path = os.path.join(os.environ.get("HQ_FONTS", ""), name + ".ttf")
    if os.path.exists(path):
        return art.ImageFont.truetype(path, max(4, round(px)))
    return art.font({"MPLUSRounded1c-Medium": CJK, "ZenKakuGothicNew-Medium": CJK}.get(name, name), px)


KANA, GOTHIC, SANS, BOLD = "MPLUSRounded1c-Medium", "ZenKakuGothicNew-Medium", "Nimbus Sans", "Nimbus Sans:bold"
CJK = "WenQuanYi Zen Hei,Hiragino Sans GB"  # without $HQ_FONTS: Linux, macOS


def inked(mask, ink):
    im = art.Image.new("RGBA", mask.size, (*ink, 0))
    im.putalpha(mask)
    return im


def tight(im, pad=3):
    b = im.getbbox()
    return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), b[2] + pad, b[3] + pad))


def shrink(im, w, h):
    return im.resize((max(1, round(w)), max(1, round(h))), art.Image.LANCZOS)


def mask_line(s, font, cap, k, width=None, track=0.0):
    """One line of text as a mask: capitals `cap` mm high, `width` mm wide by stretching, k pixels a mm."""
    kk = k * SS
    f = face(font, 200)
    size = cap * kk * 200 / -f.getbbox("H", anchor="ls")[1]
    f = face(font, size)
    im = art.Image.new("L", (round(f.getlength(s) + (track * kk + 2) * len(s) + 40), round(size * 2)), 0)
    d, x = art.ImageDraw.Draw(im), 10
    for c in s if track else (s,):
        d.text((x, size * 1.4), c, font=f, fill=255, anchor="ls")
        x += f.getlength(c) + track * kk
    im = tight(im)
    return shrink(im, width * k if width else im.width / SS, im.height / SS)


def line(s, font, cap, k, ink, width=None, track=0.0):
    return inked(mask_line(s, font, cap, k, width, track), ink)


def emboss(mask, k):
    """Raised letters in the plastic's own colour: light from above, shade below."""
    pad = max(2, round(0.28 * k))
    big = art.Image.new("L", (mask.width + 2 * pad, mask.height + 2 * pad), 0)
    big.paste(mask, (pad, pad))
    import numpy as np

    a = np.asarray(big, "f4") / 255
    s = max(1, round(0.2 * k))
    up, low = np.clip(a - np.roll(a, s, 0), 0, 1), np.clip(np.roll(a, s, 0) - a, 0, 1)
    out = np.zeros((*a.shape, 4), "f4")
    out[..., :3] = np.where((up > low)[..., None], 172, 12)
    out[..., 3] = np.clip(np.maximum(up * 235, low * 250), 0, 255)
    return art.Image.fromarray(out.round().astype("uint8"), "RGBA")


# --- marks -----------------------------------------------------------------

FM = [
    [(37, 233), (185, 233), (185, 281), (161, 281), (152, 256), (101, 256), (101, 281), (124, 281), (124, 273), (138, 273), (138, 313), (124, 313), (124, 304), (101, 304), (101, 327), (113, 327), (113, 349), (45, 349), (45, 327), (58, 327), (58, 256), (37, 256)],
    [(195, 233), (247, 233), (287, 303), (322, 233), (375, 233), (375, 256), (362, 256), (366, 327), (380, 327), (380, 349), (313, 349), (313, 327), (327, 327), (322, 276), (289, 345), (282, 345), (244, 276), (244, 327), (262, 327), (262, 349), (202, 349), (202, 327), (215, 327), (212, 256), (195, 256)],
]  # fmt: skip
W = [(928, 91), (966, 91), (1018, 312), (1082, 91), (1127, 91), (1176, 312), (1239, 91), (1277, 91), (1209, 350), (1142, 350), (1102, 145), (1049, 350), (984, 350)]
N = [(1305, 91), (1395, 91), (1510, 322), (1510, 91), (1546, 91), (1546, 350), (1476, 350), (1340, 130), (1340, 350), (1305, 350)]
SUB = "FUJITSU FM SERIES PERSONAL COMPUTER"


def beads(d, pts, w):
    """Thick curve as overlapping discs, in pixels: a wide polyline would crack on its outer side."""
    r = w / 2
    for a, b in zip(pts, pts[1:], strict=False):
        n = max(1, math.ceil(math.dist(a, b) / 2))
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)


def towns(k, ink=GREEN, width=143.0, third=None):
    """The word mark in units of the side photo: 1790 wide from the F to the end of the sub line."""
    q = width * k * SS / 1790
    im = art.Image.new("L", (round(1800 * q), round((450 if third else 372) * q)), 0)
    d = art.ImageDraw.Draw(im)
    p = lambda pts: [((x - 34) * q, (y - 78) * q) for x, y in pts]  # noqa: E731
    box = lambda x0, y0, x1, y1: [*p([(x0, y0)])[0], *p([(x1, y1)])[0]]  # noqa: E731
    d.polygon(p([(401, 91), (653, 91), (653, 127), (546, 127), (546, 351), (509, 351), (509, 127), (401, 127)]), fill=255)
    d.ellipse(box(643, 82, 926, 357), fill=255)
    d.ellipse(box(679, 118, 890, 321), fill=0)
    for g in (W, N):
        d.polygon(p(g), fill=255)
    # S: one stroke 36 wide, a small bowl at the left and a large one at the right
    arc = lambda cx, cy, r, a, b: [(cx + r * math.cos(math.radians(a + (b - a) * i / 40)), cy - r * math.sin(math.radians(a + (b - a) * i / 40))) for i in range(41)]  # noqa: E731
    s = [(1822, 109), *arc(1629, 147, 38, 90, 270), *arc(1737, 258.5, 73.5, 90, -90), (1572, 332)]
    beads(d, p([(1804, 109), *s[1:-1], (1590, 332)]), 36 * q)
    for x0, x1, y in ((1790, 1822, 109), (1572, 1610, 332)):  # square ends
        d.rectangle(box(x0, y - 18, x1, y + 18), fill=255)
    d.rectangle(box(396, 212, 1840, 226.5), fill=0)
    for g in FM:
        d.polygon(p(g), fill=255)
    im = shrink(im, im.width / SS, im.height / SS)
    small = mask_line(SUB, SANS, 4.2 if width > 100 else 0.0262 * width, k, 1772 / 1790 * width, 0.25 * width / 143)
    im.paste(small, (round(14 * q / SS), round((396 - 78) * q / SS)))
    if third:
        t = mask_line(third, SANS, 0.0262 * width, k, 0.56 * width, 0.25 * width / 143)
        im.paste(t, (round(6 * q / SS), round((396 + 70 - 78) * q / SS)))
    return inked(im, ink)


def spline(pts, per=14):
    p = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1 : i + 3]
        for j in range(per):
            t = j / per
            out.append(tuple(0.5 * (2 * b[n] + (c[n] - a[n]) * t + (2 * a[n] - 5 * b[n] + 4 * c[n] - e[n]) * t * t + (3 * b[n] - a[n] - 3 * c[n] + e[n]) * t**3) for n in (0, 1)))
    return [*out, pts[-1]]


def fujitsu(k, width, ink=PALE):
    """The mark of 1989 with the loop over the J and I, in units of the front photo (cap height 172)."""
    q = width * k * SS / 690
    im = art.Image.new("L", (round(700 * q), round(385 * q)), 0)
    d = art.ImageDraw.Draw(im)
    p = lambda pts: [((x - 106) * q, (y - 60) * q) for x, y in pts]  # noqa: E731

    def stroke(pts, w):
        beads(d, p(pts), w * q)

    d.polygon(p([(110, 203), (207, 203), (203, 223), (145, 223), (145, 270), (196, 270), (194, 288), (145, 288), (145, 378), (121, 378), (120, 230)]), fill=255)

    def bowl(x0, x1):
        d.polygon(p([(x0 - 5, 203), (x0 + 20, 203), (x0 + 22, 320)] + [(x0 + 22 + (x1 - x0 - 42) / 2 * (1 - math.cos(math.pi * i / 16)), 318 + 40 * math.sin(math.pi * i / 16)) for i in range(17)]
                    + [(x1 - 20, 203), (x1 + 2, 203), (x1, 330)] + [(x1 - (x1 - x0) / 2 * (1 - math.cos(math.pi * i / 16)), 326 + 53 * math.sin(math.pi * i / 16)) for i in range(17)] + [(x0, 326)]), fill=255)  # fmt: skip

    bowl(227, 334)
    bowl(690, 796)
    j = [(360, 200), (384, 200), (385, 340), (384, 376), (377, 403), (364, 424), (352, 437), (348, 430), (356, 408), (360, 380), (361, 340)]
    d.polygon(p(j), fill=255)
    d.polygon(p([(409, 203), (438, 203), (436, 378), (412, 378)]), fill=255)
    d.polygon(p([(450, 203), (566, 203), (563, 223), (520, 223), (519, 378), (495, 378), (494, 223), (447, 223)]), fill=255)
    ess = spline([(660, 214), (636, 208), (606, 214), (589, 236), (596, 262), (622, 284), (650, 307), (656, 337), (640, 361), (611, 370), (580, 362)])
    stroke(ess, 23)
    loop = spline([(369, 176), (341, 168), (333, 146), (348, 124), (374, 127), (396, 147), (424, 161), (452, 146), (464, 114), (452, 85), (424, 72), (400, 84), (387, 112), (383, 146), (369, 176)])
    stroke(loop, 13)
    return inked(shrink(im, im.width / SS, im.height / SS), ink)


def old_fujitsu(k, width=19.0, ink=(206, 206, 196)):
    """The older block on the keyboard: the name in slab letters between two bars."""
    q = width * k * SS / 715
    im = art.Image.new("L", (round(720 * q), round(268 * q)), 0)
    d = art.ImageDraw.Draw(im)
    for y0, y1, x in ((4, 72, 30), (190, 258, 2)):
        d.polygon([(x * q, y0 * q), ((x + 684) * q, y0 * q), ((x + 678) * q, y1 * q), ((x - 0) * q, y1 * q)], fill=255)
    im = shrink(im, im.width / SS, im.height / SS)
    t = mask_line("FUJITSU", "Besley" if os.path.exists(os.path.join(os.environ.get("HQ_FONTS", ""), "Besley.ttf")) else "P052:bold", 78 / 715 * width, k, 625 / 715 * width, 0.12)
    im.paste(t.filter(ImageFilter.MaxFilter(3)), (round(44 * q / SS), round(94 * q / SS)))
    return inked(im, ink)


def compact_disc(k, width=21.6, ink=PALE):
    q = width * k * SS / 680
    im = art.Image.new("L", (round(690 * q), round(310 * q)), 0)
    d = art.ImageDraw.Draw(im)
    p = lambda pts: [((x - 86) * q, (y - 594) * q) for x, y in pts]  # noqa: E731
    shapes = [
        [(190, 600), (265, 600), (268, 885), (125, 885), (96, 858), (92, 704), (116, 680), (190, 680)],
        [(152, 722), (168, 704), (186, 704), (200, 722), (200, 838), (186, 854), (168, 854), (152, 838)],
        [(300, 683), (375, 683), (375, 888), (300, 888)],
        [(425, 685), (555, 685), (555, 745), (472, 746), (466, 756), (472, 768), (548, 772), (571, 794), (571, 872), (552, 892), (400, 892), (400, 835), (506, 835), (512, 826), (504, 818), (418, 814), (395, 790), (395, 712)],
        [(612, 687), (738, 687), (760, 708), (760, 780), (697, 780), (697, 748), (686, 740), (664, 740), (653, 750), (653, 828), (664, 840), (686, 840), (697, 830), (697, 803), (762, 803), (762, 874), (742, 896), (610, 896), (588, 874), (588, 710)],
    ]  # fmt: skip
    for s in shapes:
        s = p(s)
        d.line([*s, s[0], s[1]], fill=255, width=max(2, round(9.5 * q)), joint="curve")
    im = shrink(im, im.width / SS, im.height / SS)
    t = mask_line("COMPACT", BOLD, 54 / 680 * width, k, 468 / 680 * width, 0.05)
    im.paste(t, (round((287 - 86) * q / SS), round((612 - 594) * q / SS)))
    return inked(im, ink)


def round_text(k, r=46.6, cap=2.65, a0=-79.6, a1=-14.0, s="FUJITSU PERSONAL COMPUTER", ink=PALE):
    """The words on the black ring, reading outwards from below: a square picture of half side `r` + 4."""
    half = r + 4
    kk = k * 2
    im = art.Image.new("L", (round(2 * half * kk),) * 2, 0)
    f = face(SANS, 400)
    size = cap * kk * 400 / -f.getbbox("H", anchor="ls")[1]
    f = face(SANS, size)
    wide = [f.getlength(c) for c in s]
    total = sum(wide)
    x = 0
    for c, w in zip(s, wide, strict=True):
        a = math.radians(a0 + (a1 - a0) * (x + w / 2) / total)
        x += w
        g = art.Image.new("L", (round(size * 1.6),) * 2, 0)
        art.ImageDraw.Draw(g).text((size * 0.8, size * 0.8 + cap * kk / 2), c, font=f, fill=255, anchor="ms")
        g = g.resize((round(g.width * 1.04), g.height)).rotate(math.degrees(a) + 90, art.Image.BICUBIC, expand=True)
        cx, cy = half * kk + r * kk * math.cos(a), half * kk - r * kk * math.sin(a)
        im.paste(255, (round(cx - g.width / 2), round(cy - g.height / 2)), g)
    im = shrink(im, im.width / 2, im.height / 2)
    return inked(im.crop((im.width // 2, im.height // 2, im.width, im.height)), ink)


# --- labels ----------------------------------------------------------------


def label_text(d, k, x, y, s, size, width=None, font=GOTHIC, ink=INK):
    kk = k * SS
    f = face(font, size * kk)
    if width:
        f = face(font, size * kk * min(1.0, width * kk / f.getlength(s)))
    d.text((x * kk, y * kk), s, font=f, fill=ink, anchor="ls")


def sheet(w, h, k, bg):
    im = art.Image.new("RGB", (round(w * k * SS), round(h * k * SS)), bg)
    return im, art.ImageDraw.Draw(im)


def export_label(k=16, w=53.6, h=13.2):
    im, d = sheet(w, h, k, (201, 192, 188))
    rows = ["　本製品は、「外国為替及び外国貿易管理法」に基づく戦略", "物資等（または特定技術）に該当します。　従って、本製品", "またはその一部を輸出する場合には、同法に基づく許可が", "必要とされます。"]
    for i, s in enumerate(rows):
        label_text(d, k, 4.2, 3.0 + 2.45 * i, s, 1.85, 46.6)
    label_text(d, k, 32.6, 11.9, "富士通株式会社", 2.25, 16.6)
    return shrink(im, w * k, h * k)


def rating_label(k=16, w=46.4, h=19.6):
    im, d = sheet(w, h, k, (188, 188, 176))
    label_text(d, k, 1.2, 3.6, "FM TOWNS  モデル2F", 2.6)
    label_text(d, k, 1.2, 6.4, "MODEL   FMTOWNS-2F", 2.2)
    label_text(d, k, 1.2, 9.2, "AC100V  50/60Hz", 2.2)
    label_text(d, k, 27.0, 12.6, "MADE  IN  JAPAN", 2.0)
    q = k * SS
    d.rectangle((0.7 * q, 14.0 * q, (w - 0.7) * q, (h - 0.7) * q), fill=INK)
    label_text(d, k, 11.2, 18.2, "FUJITSU  LIMITED", 3.3, 25, SANS, (206, 206, 196))
    for g in (0, 1.0):
        d.rounded_rectangle(((35.4 + g) * q, (2.0 + g * 0.8) * q, (44.8 - g) * q, (9.2 - g * 0.8) * q), 0.9 * q, outline=INK, width=round(0.32 * q))
    label_text(d, k, 36.9, 6.8, "V", 3.1, None, "Nimbus Sans:italic")
    label_text(d, k, 42.3, 6.8, "I", 3.1, None, "Nimbus Sans:italic")
    for r in (0.6, 1.3):
        d.arc(((40.6 - r) * q, (5.6 - r) * q, (40.6 + r) * q, (5.6 + r) * q), 50, 310, fill=INK, width=round(0.3 * q))
    return shrink(im, w * k, h * k)


def approval_label(k=12, w=31.4, h=19.6):
    """Its small print cannot be read in any photo: grey lines stand for it."""
    im, d = sheet(w, h, k, (180, 182, 176))
    q = k * SS
    for y, x0, x1 in ((2.2, 1.4, 9), (4.4, 6, 24), (6.6, 1.4, 11), (8.8, 6, 25), (13.0, 11, 26), (16.8, 13, 29)):
        x = x0
        while x < x1:
            d.rectangle((x * q, (y - 1.2) * q, (x + 0.75) * q, y * q), fill=(112, 114, 112))
            x += 1.25
    d.ellipse((2.0 * q, 10.6 * q, 9.6 * q, 18.2 * q), outline=INK, width=round(0.4 * q))
    d.arc((3.8 * q, 12.4 * q, 7.8 * q, 16.4 * q), 40, 300, fill=INK, width=round(0.35 * q))
    return shrink(im, w * k, h * k)


def mouse_label(k=14, w=37.0, h=15.0):
    im, d = sheet(w, h, k, (206, 207, 210))
    label_text(d, k, 1.6, 4.4, "TOWNS マウス FMT-MO103", 3.1, 33)
    label_text(d, k, 1.6, 13.4, "FUJITSU LIMITED", 2.3, 15.5)
    label_text(d, k, 22.2, 13.4, "MADE IN JAPAN", 1.8, 12.6)
    return shrink(im, w * k, h * k)


def monitor_label(k=12, w=60.0, h=26.0):
    im, d = sheet(w, h, k, (188, 188, 178))
    label_text(d, k, 2, 5.6, "FM TOWNS  カラーCRTディスプレイ-14", 3.4, 56)
    label_text(d, k, 2, 10.6, "AC100V  50/60Hz   90W", 3.0)
    q = k * SS
    d.rectangle((1 * q, 18.4 * q, 59 * q, 25 * q), fill=INK)
    label_text(d, k, 15, 23.4, "FUJITSU  LIMITED", 4.0, 30, SANS, (206, 206, 196))
    return shrink(im, w * k, h * k)


# --- connector faces -------------------------------------------------------


def contacts(w, h, rows, bg, slot, tooth=(126, 110, 62), k=24):
    """Mating face of a ribbon connector lying down: `slot` (w, h, colour) with a row of contacts on either side."""
    im = art.Image.new("RGB", (round(w * k * 2), round(h * k * 2)), bg)
    d = art.ImageDraw.Draw(im)
    q = k * 2
    at = lambda x, z: ((x + w / 2) * q, (h / 2 - z) * q)  # noqa: E731
    sw, sh, sc = slot
    d.rounded_rectangle((*at(-sw / 2, sh / 2), *at(sw / 2, -sh / 2)), 0.5 * q, fill=sc)
    n, pitch, z, tw, th = rows
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        for s in (-1, 1):
            d.rectangle((*at(x - tw / 2, s * z + th / 2), *at(x + tw / 2, s * z - th / 2)), fill=tooth)
    return shrink(im, w * k, h * k)


def perforated(k=8, w=63.0, h=74.8):
    """A quarter of a louvre in the monitor's top: rows of short slits."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (74, 76, 80))
    d = art.ImageDraw.Draw(im)
    y, odd = 0.4, 0
    while y < h - 0.5:
        x = 0.5 + 1.5 * odd - 1.5
        while x < w - 0.2:
            d.rounded_rectangle((x * k, y * k, (x + 1.9) * k, (y + 0.95) * k), 0.45 * k, fill=(12, 12, 13))
            x += 3.0
        y, odd = y + 1.7, 1 - odd
    import numpy as np

    return art.Image.fromarray(np.pad(np.asarray(im), ((12, 12), (12, 12), (0, 0)), mode="wrap"))


# --- keyboard --------------------------------------------------------------


def key_arrow(d, k, cx, cy, way, ink, ln=6.6):
    dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
    a, b = (cx - dx * ln / 2, cy - dy * ln / 2), (cx + dx * ln / 2, cy + dy * ln / 2)
    d.line([(a[0] * k, a[1] * k), (b[0] * k, b[1] * k)], fill=ink, width=round(0.5 * k))
    for s in (-1, 1):
        c = (b[0] - dx * 1.7 - dy * s * 1.25, b[1] - dy * 1.7 - dx * s * 1.25)
        d.line([(b[0] * k, b[1] * k), (c[0] * k, c[1] * k)], fill=ink, width=round(0.5 * k))


def hollow(d, k, cx, cy, bent, ink):
    """Outlined arrow: backspace, or the Enter keys with their upward shaft."""
    if bent:
        o = [(-3.2, 1.5), (-0.9, 0.2), (-0.9, 1.0), (1.4, 1.0), (1.4, -3.6), (2.7, -3.6), (2.7, 1.1), (1.8, 2.0), (-0.9, 2.0), (-0.9, 2.8)]
    else:
        o = [(-3.2, 0), (-0.9, -1.35), (-0.9, -0.55), (3.0, -0.55), (3.0, 0.55), (-0.9, 0.55), (-0.9, 1.35)]
    p = [((cx + x) * k, (cy + y) * k) for x, y in o]
    d.line([*p, p[0], p[1]], fill=ink, width=round(0.36 * k), joint="curve")


def keytop(w, h, spec, tone, k=11):
    """One keycap face. spec: {'tl','ml','tr','br': legend}, {'c': 'line\\nline'} or {'arrow'|'enter'|'back': ...}."""
    kk = k * SS
    im = art.Image.new("RGB", (round(w * kk), round(h * kk)), CAP[tone])
    d = art.ImageDraw.Draw(im)
    ink = (222, 222, 216)

    def text(s, x, y, size, font=KANA, wide=1.0):
        f = face(font, size * kk)
        x0, y0, x1, y1 = f.getbbox(s)
        g = art.Image.new("L", (x1 - x0 + 4, y1 - y0 + 4), 0)
        art.ImageDraw.Draw(g).text((2 - x0, 2 - y0), s, font=f, fill=255)
        g = g.resize((max(1, round(g.width * wide)), g.height), art.Image.LANCZOS)
        im.paste(ink, (round(x * kk - g.width / 2), round(y * kk - g.height / 2)), g)

    if "c" in spec:
        rows = spec["c"].split("\n")
        latin = all(ord(c) < 128 for c in spec["c"])
        size = 1.14 * spec.get("size", 2.95 if latin else 3.1)
        for i, s in enumerate(rows):
            text(s, w / 2, h * 0.47 + (i - (len(rows) - 1) / 2) * 3.9, size, KANA, spec.get("wide", 1.15 if latin else 1.0))
    elif "n" in spec:
        text(spec["n"], w / 2, h / 2, 6.4, KANA, 1.12)
    elif "arrow" in spec:
        key_arrow(d, kk, w / 2, h / 2, spec["arrow"], ink)
    elif "enter" in spec or "back" in spec:
        hollow(d, kk, w / 2 + spec.get("dx", 0), h / 2, "enter" in spec, ink)
    else:
        x0, x1 = w / 2 - 2.7, w / 2 + 2.6
        for key, (x, y, size, wide) in {"tl": (x0 + 1.6, 2.3, 3.2, 1.0), "ml": (x0 - 0.5, h * 0.55, 4.7, 1.08), "one": (x0 - 0.4, h * 0.46, 5.0, 1.12), "tr": (x1 + 0.4, 3.0, 3.1, 1.0), "br": (x1 + 0.2, h * 0.67, 4.4, 1.0)}.items():
            if key in spec:
                s = spec[key]
                text(s, x, y, size * (0.9 if s in "ゃゅょぁぅぇぉっ" else 1), KANA, wide)
    return shrink(im, w * k, h * k)


# --- the atlas -------------------------------------------------------------


def artwork(a, keys, top):
    pics, out = [], {}

    def put(name, pic, k):
        pics.append((name, pic.convert("RGBA"), pic.width / k, pic.height / k))

    put("towns", towns(15), 15)
    put("townskb", towns(26, width=43.0, third="KEYBOARD FMT-KB105"), 26)
    put("townsmon", towns(26, width=41.0), 26)
    put("fujitsu", fujitsu(26, 17.4), 26)
    put("oldfujitsu", old_fujitsu(22), 22)
    put("cd", compact_disc(24), 24)
    put("ring", round_text(16), 16)
    k = 24
    for s, cap, w in (("OPEN", 2.05, 10.2), ("VOLUME", 1.85, 15.6), ("POWER", 1.85, 14.0), ("MIN", 1.6, 6.0), ("MAX", 1.6, 7.4), ("KEYBOARD", 1.9, 20.4), ("MIC", 1.6, 6.3), ("PHONES", 1.6, 13.2), ("PAD & MOUSE", 1.95, 26.4)):
        put("t_" + s, line(s, SANS, cap, k, PALE, w, 0.12), k)
    put("t_0", line("0", SANS, 2.9, k, PALE), k)
    put("t_1", line("1", SANS, 2.9, k, PALE), k)
    for s, w in (("CLS", 6.4), ("EL", 4.2), ("DUP", 6.2)):
        put("f_" + s, line(s, KANA, 1.9, k, PALE, w), k)
    put("f_roma", line("ローマ字", KANA, 2.1, k, PALE, 11.4), k)
    k = 20
    for s, cap, w in (("EXT-FDD", 2.3, 15.0), ("ANALOG", 2.3, 14.4), ("RGB", 2.3, 7.6), ("PRINTER", 2.3, 14.6), ("RS-232C", 2.3, 14.6), ("SCSI", 2.3, 8.2), ("AUDIO", 2.3, 11.0), ("IN", 2.3, 3.8), ("OUT", 2.3, 7.0),
                      ("AC100V 5A", 2.3, 18.0), ("1", 2.7, None), ("2", 2.7, None), ("3", 2.7, None), ("L", 2.3, None), ("R", 2.3, None), ("RESET", 1.7, 8.8), ("PUSH", 1.8, 8.4), ("VIDEO IN", 2.6, 16), ("D40L-7001-0001", 3.6, 43.0)):  # fmt: skip
        put("e_" + s, emboss(mask_line(s, SANS, cap, k, w, 0.1), k), k)
    earth = art.Image.new("L", (150, 150), 0)
    d = art.ImageDraw.Draw(earth)
    for q in ((75, 5, 75, 70), (10, 70, 140, 70), (35, 98, 115, 98), (56, 126, 94, 126)):
        d.line(q, fill=255, width=9)
    put("e_earth", emboss(shrink(earth, 115, 115), 20), 20)
    chev = art.Image.new("L", (300, 90), 0)
    art.ImageDraw.Draw(chev).line([(10, 15), (150, 75), (290, 15)], fill=255, width=11, joint="curve")
    put("e_chev", emboss(shrink(chev, 200, 60), 20), 20)
    small = art.Image.new("L", (200, 110), 0)
    art.ImageDraw.Draw(small).line([(14, 14), (100, 92), (186, 14)], fill=255, width=22, joint="curve")
    put("chev", inked(shrink(small, 100, 55), PALE), 24)
    tri = art.Image.new("L", (120, 90), 0)
    art.ImageDraw.Draw(tri).polygon([(4, 45), (116, 6), (116, 84)], fill=255)
    put("tri", inked(shrink(tri, 60, 45), (92, 128, 214)), 24)
    frame = art.Image.new("L", (17 * 24, 6 * 24), 0)
    art.ImageDraw.Draw(frame).rectangle((3, 3, 17 * 24 - 4, 6 * 24 - 4), outline=255, width=4)
    put("cdwin", inked(frame, (44, 45, 49)), 24)
    signs = {n: art.Image.new("L", (160, 160), 0) for n in ("turn", "sun", "half")}  # moulded over the display's knobs
    d = art.ImageDraw.Draw(signs["turn"])
    d.ellipse((38, 38, 122, 122), outline=255, width=9)
    d.rectangle((70, 30, 90, 60), fill=0)
    d.rectangle((70, 100, 90, 130), fill=0)
    d.polygon([(66, 26), (66, 62), (92, 44)], fill=255)
    d.polygon([(94, 98), (94, 134), (68, 116)], fill=255)
    d = art.ImageDraw.Draw(signs["sun"])
    d.ellipse((50, 50, 110, 110), outline=255, width=9)
    for i in range(8):
        c, q = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        d.line((80 + 44 * c, 80 + 44 * q, 80 + 62 * c, 80 + 62 * q), fill=255, width=9)
    d = art.ImageDraw.Draw(signs["half"])
    d.ellipse((42, 42, 118, 118), outline=255, width=9)
    d.pieslice((42, 42, 118, 118), 270, 90, fill=255)
    for n, im in signs.items():
        put("e_" + n, emboss(shrink(im, 150, 150), 20), 20)
    put("e_oldfujitsu", emboss(old_fujitsu(22).getchannel("A"), 22), 22)
    put("export", export_label(), 16)
    put("rating", rating_label(), 16)
    put("approval", approval_label(), 12)
    put("mouselabel", mouse_label(), 14)
    put("monlabel", monitor_label(), 12)
    put("printer", contacts(35.2, 9.4, (12, 2.16, 2.55, 0.9, 1.9), (24, 24, 26), (30.0, 4.4, (6, 6, 7))), 24)
    put("fdd", contacts(36.0, 7.5, (25, 1.27, 1.85, 0.6, 0.75), (20, 20, 22), (33.6, 2.4, (5, 5, 6)), (176, 150, 84)), 24)
    put("louvre", perforated(), 8)
    import ports

    put("da15", ports.face_art(25.6, 8.7, coax=ports.rows(15), bg=(92, 95, 102)), ports.PPM)
    put("db25", ports.face_art(39.3, 8.7, coax=ports.rows(25), bg=(92, 95, 102)), ports.PPM)
    put("minidin", ports.minidin_art(), ports.PPM)
    put("cross", cross(), 30)
    smoke = art.Image.new("RGBA", (32, 32), (6, 6, 8, 222))
    put("smoke", smoke, 32)

    at = art.Atlas(4096, 2048, pad=5)
    for name, pic, w, h in sorted(pics, key=lambda p: -p[1].height):
        r = at.add(pic)
        if name == "louvre":  # tiled: keep the filter off the empty border
            r = (r[0] + 12 / 4096, r[1] + 12 / 2048, r[2] - 12 / 4096, r[3] - 12 / 2048)
        out[name] = (r, w, h)
    out["swatch"] = {}
    for n, c in {**SWATCH, **GLOSSY}.items():
        r = at.add(art.Image.new("RGBA", (16, 16), (*(int(c[i : i + 2], 16) for i in (1, 3, 5)), 255)))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/fmt_prints.png")

    ka = art.Atlas(2048, 2048, bg=(*CAP["k"], 255), pad=4)
    out["capblank"] = {}
    for n, c in CAP.items():
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        out["capblank"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    order = sorted(range(len(keys)), key=lambda i: -top(keys[i])[1])
    rects = {i: ka.add(keytop(*top(keys[i]), keys[i]["legend"], keys[i]["tone"])) for i in order if keys[i]["legend"]}
    out["keys"] = [rects.get(i) for i in range(len(keys))]
    ka.im.convert("RGB").save(f"{a}/fmt_keys.png")
    return out


def cross(px=90):
    im = art.Image.new("RGBA", (px, px), (20, 18, 14, 0))
    d = art.ImageDraw.Draw(im)
    c, w, r = px / 2, px * 0.09, px * 0.46
    d.polygon([(c - w, c - r), (c + w, c - r), (c + w, c - w), (c + r, c - w), (c + r, c + w), (c + w, c + w), (c + w, c + r), (c - w, c + r), (c - w, c + w), (c - r, c + w), (c - r, c - w), (c - w, c - w)], fill=(24, 21, 16, 235))
    return im.rotate(28, art.Image.BICUBIC)
