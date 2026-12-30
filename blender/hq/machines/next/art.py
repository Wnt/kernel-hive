"""Printed matter of the NeXTstation Color desk set, drawn with Pillow: the cube logo, the corner
label, rear legends, type labels, connector faces, the Sound Box perforation. Key legends: legends.py.

The cube logo is traced: HEX, INNER and the letter outlines below are corner points read off a nearly
straight close-up of the badge on the mouse (thousandths of its width, y down). The label text is
Helvetica, which NeXT used; wording and line breaks are the real ones. Serial numbers are left blank.
"""

import math
import random

import art
import ports

WHITE, CASE = (226, 226, 220), (43, 44, 47)
ORANGE, YELLOW, PINK, GREEN = (216, 58, 20), (228, 190, 28), (198, 30, 122), (6, 142, 82)
H, HB, JP = "Helvetica", "Helvetica:bold", "Hiragino Sans"
W4 = (*WHITE, 255)
SWATCH = {"dark": "#17181a", "black": "#08080a", "void": "#040405", "gold": "#c79a3a", "zinc": "#b9b6a4",
          "red": "#a3202a", "rubber": "#1b1b1d", "groove": "#0c0c0e", "smooth": "#232427", "plugb": "#1e1f21", "ptfe": "#d8d4c4", "dull": "#85837a", "wheel": "#4c4e53",
          "window": "#4a4b4e", "ball": "#8b8178", "glide": "#7d8396"}  # fmt: skip

# --- the cube, in thousandths of its width ----------------------------------------------------

HEX = [(654, 0), (1000, 602), (890, 947), (305, 1280), (0, 691), (57, 321)]
INNER = (382, 902)
_N = [(122, 359), (400, 416), (313, 246), (354, 224), (494, 469), (210, 415), (294, 576), (250, 598)]
_T = [[(533, 481), (783, 337), (806, 372), (553, 516)], [(671, 452), (707, 431), (825, 642), (780, 667)]]
_X = [[(272, 619), (663, 720), (652, 758), (266, 659)], [(492, 500), (533, 505), (439, 888), (388, 877)]]
_E = (576, 258, 152, 39)  # middle, outer radius, stroke


def _e_shape():
    """Outline of the e: bar and bowl are one stroke; the open end is cut square."""
    x, y, r, t = _E
    a0, a1, n = math.radians(-31), math.radians(-351), 40
    ring = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    outer = [(x + r * math.cos(a), y + r * math.sin(a)) for a in ring]
    inner = [(x + (r - t) * math.cos(a), y + (r - t) * math.sin(a)) for a in ring]
    c, s = math.cos(math.radians(-29)), math.sin(math.radians(-29))
    bar = ((-r + 14, -t / 2), (r - 6, -t / 2), (r + 1, 2), (r - 4, t / 2), (-r + 14, t / 2))
    return [outer + inner[::-1], [(x + u * c - v * s, y + u * s + v * c) for u, v in bar]]


def letters(d, k, o, inks):
    """N, e, T, X in the four inks; k = pixels a thousandth, o = the margin in pixels."""
    for shapes, c in zip(([_N], _e_shape(), _T, _X), inks, strict=True):
        for p in shapes:
            d.polygon([(a * k + o, b * k + o) for a, b in p], fill=c)


def _canvas(px, pad, ss, bg):
    k = px * ss / 1000
    im = art.Image.new("RGBA", (round((1000 + 2 * pad) * k), round((1280 + 2 * pad) * k)), bg)
    return im, art.ImageDraw.Draw(im), k, pad * k


def shrink(im, ss):
    return im.resize((round(im.width / ss), round(im.height / ss)), art.Image.LANCZOS)


def cube_colour(px=520):
    """The badge: three facets of glossy black and four coloured letters. Its box is the hexagon's."""
    im, d, k, o = _canvas(px, 0, 3, (14, 14, 16, 255))
    faces = (((HEX[5], HEX[0], HEX[1], INNER), (15, 15, 18)), ((HEX[5], INNER, HEX[3], HEX[4]), (32, 33, 39)), ((INNER, HEX[1], HEX[2], HEX[3]), (7, 7, 9)))  # fmt: skip
    for face, c in faces:
        d.polygon([(a * k, b * k) for a, b in face], fill=c)
    letters(d, k, o, (ORANGE, YELLOW, PINK, GREEN))
    return shrink(im, 3)


def cube_white(px, sign="®"):
    """Label version: white faces, black letters and edges, the mark sign at its right foot."""
    im, d, k, o = _canvas(px, 60, 4, (*WHITE, 0))
    q = [(a * k + o, b * k + o) for a, b in HEX]
    d.polygon(q, fill=W4)
    ink = (*CASE, 255)
    for j in (1, 3, 5):
        d.line((INNER[0] * k + o, INNER[1] * k + o, *q[j]), fill=ink, width=max(2, round(9 * k)))
    letters(d, k, o, (ink,) * 4)
    write(d, 1, 985 * k + o, 1190 * k + o, 130 * k, sign, H, W4, "mm")
    return shrink(im, 4)


def cube_mark():
    """Embossed cube on the plugs: outline and letters a shade lighter than the moulding."""
    c = (62, 63, 66, 255)
    im, d, k, o = _canvas(150, 20, 3, (62, 63, 66, 0))
    q = [(a * k + o, b * k + o) for a, b in HEX]
    d.line([*q, q[0], q[1]], fill=c, width=round(26 * k))
    letters(d, k, o, (c,) * 4)
    return shrink(im, 3)


# --- text -------------------------------------------------------------------------------------


def write(d, k, x, y, size, s, spec=H, ink=W4, anchor="ls"):
    d.text((x * k, y * k), s, font=art.font(spec, size * k), fill=ink, anchor=anchor)


def clear(w, h, k):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*WHITE, 0))
    return im, art.ImageDraw.Draw(im)


def block(d, k, x, y, size, lines, spec=H, lead=1.12, anchor="ls", first=None):
    """Lines of text; `first` is a bold word that opens the first one."""
    for i, s in enumerate(lines):
        xx = x
        if first and i == 0:
            write(d, k, x, y, size, first, HB)
            xx += d.textlength(first + " ", font=art.font(HB, size * k)) / k
        write(d, k, xx, y + i * size * lead, size, s, spec, anchor=anchor)


def triangle(d, k, x, y, s, bolt=False):
    """Warning triangle, side s, the middle of its foot at x, y."""
    h = s * 0.87
    p = [(x * k, (y - h) * k), ((x + s / 2) * k, y * k), ((x - s / 2) * k, y * k)]
    d.line([*p, p[0], p[1]], fill=W4, width=round(s * 0.09 * k), joint="curve")
    q = [(-0.055, -0.58), (0.055, -0.58), (0.025, -0.24), (-0.025, -0.24)]
    if bolt:
        q = [(0.04, -0.62), (-0.1, -0.32), (0.02, -0.34), (-0.05, -0.1), (0.12, -0.42), (0.0, -0.4)]
    else:
        d.ellipse([v * k for v in (x - 0.045 * s, y - 0.18 * s, x + 0.045 * s, y - 0.09 * s)], fill=W4)
    d.polygon([((x + a * s) * k, (y + b * s) * k) for a, b in q], fill=W4)


def ul(d, k, x, y, r):
    d.ellipse([v * k for v in (x - r, y - r, x + r, y + r)], outline=W4, width=max(1, round(0.13 * r * k)))
    write(d, k, x - 0.3 * r, y + 0.22 * r, 1.05 * r, "U", HB, anchor="ms")
    write(d, k, x + 0.34 * r, y + 0.62 * r, 1.05 * r, "L", HB, anchor="ms")
    write(d, k, x - 0.36 * r, y + 0.72 * r, 0.5 * r, "®", H, anchor="ms")


def csa(d, k, x, y, r):
    d.arc([v * k for v in (x - r, y - r, x + r, y + r)], 38, 322, fill=W4, width=max(1, round(0.26 * r * k)))
    write(d, k, x + 0.1 * r, y + 0.38 * r, 1.05 * r, "SA", HB, anchor="ms")
    write(d, k, x + 1.12 * r, y + 0.95 * r, 0.6 * r, "®", H, anchor="ms")


# --- port symbols -----------------------------------------------------------------------------

ICONS = {"scsi": (9.4, 9.4), "A": (7.2, 7.2), "B": (7.2, 7.2), "dsp": (23.6, 5.4), "screen": (8.0, 8.4), "paper": (15.4, 4.8), "net": (9.0, 5.4),
         "phones": (11, 8), "left": (9.4, 9), "right": (9.4, 9), "line": (6.2, 6), "cube": (11.6, 10.6), "keys": (18, 5.4), "mic": (5.4, 8), "cubemon": (7.4, 8)}  # fmt: skip


def icon(kind):
    """White port symbols of the slab and the Sound Box, traced from the rear photographs; millimetres."""
    ss, k = 2, 52
    im, d = clear(*ICONS[kind], k)

    def ln(pts, t, close=False):
        p = [(a * k, b * k) for a, b in pts]
        d.line(p + p[: 2 if close else 0], fill=W4, width=round(t * k), joint="curve")

    def rc(x0, y0, x1, y1, t=None):
        box = [v * k for v in (x0, y0, x1, y1)]
        if t:
            d.rectangle(box, outline=W4, width=round(t * k))
        else:
            d.rectangle(box, fill=W4)

    if kind == "scsi":
        ln([(3.9, 0.6), (7.3, 4.2), (4.5, 8.4), (0.6, 4.4)], 0.62, True)
        ln([(5.6, 4.2), (4.0, 2.4), (2.3, 4.4), (4.3, 6.6), (5.3, 5.2)], 0.42)
        ln([(5.0, 4.6), (9.2, 4.3)], 0.62)
    elif kind in "AB":
        d.ellipse([v * k for v in (0.3, 0.3, 6.9, 6.9)], outline=W4, width=round(0.72 * k))
        write(d, k, 3.6, 5.1, 4.2, kind, anchor="ms")
    elif kind == "dsp":
        ln([(0.9, 0.7), (7.3, 0.7), (4.1, 4.3)], 0.62, True)
        ln([(16.3, 4.5), (22.7, 4.5), (19.5, 0.9)], 0.62, True)
        write(d, k, 11.8, 4.5, 4.3, "DSP", anchor="ms")
    elif kind == "screen":
        rc(0.2, 0.2, 7.8, 6.9, 0.75)
        rc(1.35, 1.35, 6.65, 5.75, 0.32)
        ln([(1.7, 7.7), (6.3, 7.7)], 0.6)
        rc(3.1, 6.8, 4.9, 7.7)
    elif kind == "paper":
        rc(3.0, 0.3, 12.4, 4.4, 0.7)
        ln([(3.2, 1.65), (12.2, 1.65)], 0.45)
        ln([(0.2, 2.0), (3.2, 2.6)], 0.5)
        ln([(12.3, 2.6), (15.2, 2.0)], 0.5)
    elif kind == "net":
        ln([(0.2, 2.9), (3.6, 2.9), (3.6, 0.1)], 0.62)
        ln([(4.5, 0.1), (4.5, 2.9)], 0.42)
        ln([(5.4, 0.1), (5.4, 2.9), (8.8, 2.9)], 0.62)
        ln([(0.2, 3.95), (8.8, 3.95)], 0.42)
        ln([(0.2, 5.0), (8.8, 5.0)], 0.55)
    elif kind == "phones":
        d.arc([v * k for v in (1.5, 0.4, 9.5, 9.0)], 183, 357, fill=W4, width=round(0.7 * k))
        rc(0.3, 4.2, 2.5, 7.6, 0.55)
        rc(8.5, 4.2, 10.7, 7.6, 0.55)
    elif kind in ("left", "right"):
        d.arc([v * k for v in (1.6, 1.5, 8.6, 8.5)], -90, 155, fill=W4, width=round(0.62 * k))
        ln([(1.4, 1.8), (5.2, 1.8)], 0.62)
        d.polygon([(0.1 * k, 1.8 * k), (2.0 * k, 0.4 * k), (2.0 * k, 3.2 * k)], fill=W4)
        if kind == "right":
            im = im.transpose(art.Image.FLIP_LEFT_RIGHT)
        x = 5.1 if kind == "left" else 4.3
        write(art.ImageDraw.Draw(im), k, x, 6.4, 3.9, kind[0].upper(), HB, anchor="ms")
    elif kind == "line":
        write(d, k, 3.1, 2.4, 2.5, "LINE", HB, anchor="ms")
        write(d, k, 3.1, 5.4, 2.5, "OUT", HB, anchor="ms")
    elif kind == "cube":  # the NeXTcube stands for "computer"
        rc(0.3, 0.3, 11.3, 9.6, 0.5)
        for i in range(8):
            rc(3.1, 1.2 + i * 0.62, 8.3, 1.54 + i * 0.62)
        rc(0.9, 9.5, 2.5, 10.3)
        rc(9.1, 9.5, 10.7, 10.3)
    elif kind == "keys":
        rc(0.2, 0.2, 17.8, 5.2, 0.45)
        for i in range(5):
            rc(1.0, 0.95 + i * 0.72, 11.0, 1.37 + i * 0.72)
            rc(14.6, 0.95 + i * 0.72, 16.8, 1.37 + i * 0.72)
        for q in ((11.6, 0.95, 12.2, 2.2), (13.4, 0.95, 14.0, 2.2), (12.4, 2.6, 13.2, 3.2), (11.7, 3.5, 13.9, 4.25)):
            rc(*q)
    elif kind == "mic":
        d.rounded_rectangle([v * k for v in (1.6, 0.2, 3.8, 4.6)], 1.1 * k, outline=W4, width=round(0.45 * k))
        ln([(2.7, 1.2), (2.7, 3.6)], 0.5)
        d.arc([v * k for v in (0.5, 1.8, 4.9, 6.0)], 0, 180, fill=W4, width=round(0.5 * k))
        d.polygon([(2.7 * k, 6.0 * k), (4.0 * k, 7.6 * k), (1.4 * k, 7.6 * k)], fill=W4)
    elif kind == "cubemon":
        rc(0.2, 0.2, 7.2, 7.0, 0.5)
        rc(2.3, 0.9, 5.1, 3.6)
        rc(0.7, 7.0, 1.6, 7.7)
        rc(5.8, 7.0, 6.7, 7.7)
    return shrink(im, ss)


# --- slab --------------------------------------------------------------------------------------


def _stroke(d, k, pts, t, colour):
    """A pen line through pts (Catmull-Rom); colour(x) gives the ink along the word."""
    p = [pts[0], *pts, pts[-1]]
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1 : i + 3]
        for s in range(14):
            u = s / 14
            q = [0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * u**3) for j in (0, 1)]  # fmt: skip
            d.ellipse([(q[0] - t / 2) * k, (q[1] - t / 2) * k, (q[0] + t / 2) * k, (q[1] + t / 2) * k], fill=colour(q[0]))


SCRIPT = [[(2.9, -3.2), (1.9, -3.7), (0.7, -2.6), (0.2, -1.1), (0.9, -0.1), (2.3, -0.5), (3.5, -1.6)],
          [(5.2, -3.2), (4.0, -2.9), (3.3, -1.5), (3.7, -0.2), (4.9, -0.5), (5.7, -1.9), (5.2, -3.2), (6.4, -2.6)],
          [(6.4, -2.6), (8.3, -5.0), (8.7, -6.3), (8.0, -6.0), (7.0, -3.0), (6.8, -0.6), (7.6, -0.2), (8.8, -1.4)],
          [(10.5, -3.1), (9.3, -2.9), (8.6, -1.5), (9.0, -0.2), (10.2, -0.5), (11.0, -1.9), (10.5, -3.1), (11.7, -2.7)],
          [(11.7, -2.7), (12.5, -3.5), (12.4, -1.9), (12.0, -0.1)], [(12.2, -1.3), (13.0, -2.7), (14.3, -3.3), (15.2, -2.7)]]  # fmt: skip
SPECTRUM = ((0, (232, 62, 112)), (0.38, (242, 74, 60)), (0.62, (248, 180, 50)), (0.86, (240, 226, 90)), (1, (160, 200, 110)))
LEG = 39.0  # short sides of the corner label


def corner_label(k=26):
    """Triangular label on the lid: short sides along the front and right edges, words along the long side.
    The long side is the top of the picture, the corner points down."""
    ss, h = 2, LEG / math.sqrt(2)
    k *= ss
    im = art.Image.new("RGB", (round(2 * h * k), round(h * k)), (13, 13, 16))
    d = art.ImageDraw.Draw(im)
    e = 0.5 * k  # raised rim of the label
    d.line([(2.4 * e, e), (2 * h * k - 2.4 * e, e), (h * k, h * k - 1.5 * e), (2.4 * e, e)], fill=(66, 68, 73), width=round(0.35 * k), joint="curve")
    name = art.text("NeXTstation", "Futura:bold", 5.4 * k, WHITE, 0)
    w = 31.5 * k
    name = name.resize((round(w), round(4.5 * k)), art.Image.LANCZOS)
    im.paste(name, (round(h * k - w / 2), round(4.3 * k)), name)
    x, y = h - 5.6, 15.4  # brush word: c o l o r, base line at y

    def ink(at):
        u = max(0.0, min(1.0, (at - x) / 13.4))
        for (a, c), (b, e) in zip(SPECTRUM, SPECTRUM[1:], strict=False):
            if u <= b:
                q = (u - a) / (b - a)
                return tuple(round(c[i] + (e[i] - c[i]) * q) for i in range(3))

    for s in SCRIPT:
        _stroke(d, k, [(x + a * 0.88, y + b * 0.88) for a, b in s], 0.68, ink)
    return shrink(im, ss)


LEGAL = ("© 1991 NeXT Computer, Inc., Redwood City, California. All Rights Reserved.",
         "The NeXT logo is a registered trademark of NeXT Computer, Inc. in the U.S. and other countries.",
         "NeXT and NeXTstation are trademarks of NeXT Computer, Inc.",
         "Verified to comply with the requirements in Part 15 of FCC Rules for a Class A computing device.",
         "Operation of this equipment in a residential area may cause unacceptable interference to radio and TV",
         "reception requiring the operator to take whatever steps are necessary to correct the interference.",
         "Designed, Engineered, and Assembled in the U.S.A.")  # fmt: skip
VCCI = ("この装置は、商工業地域で使用されるべき第一種情報装置です。住宅地域又はその隣接した地域で使用するとラジオ、",
        "テレビジョン受信機等に受信障害を与えることがあります。")  # fmt: skip


def under_label(k=7):
    """Recessed label field below the slab, 148 x 110 mm; the serial strip stays empty."""
    im, d = clear(148, 110, k)
    cube = cube_white(round(14.8 * k))
    im.paste(cube, (round(67.0 * k), round(1.8 * k)), cube)
    write(d, k, 74, 26.6, 5.6, "NeXTstation™ Color", HB, anchor="ms")
    write(d, k, 74, 37.4, 2.5, "Model No: N1200", anchor="ms")
    write(d, k, 74, 39.9, 2.5, "Part No: 3005", anchor="ms")
    d.rectangle([v * k for v in (56.4, 41.8, 91.6, 49)], fill=W4)
    for i, s in enumerate(LEGAL):
        write(d, k, 74, 52.4 + 2.35 * i, 1.95, s, anchor="ms")
    for i, s in enumerate(VCCI):
        write(d, k, 74, 70.4 + 2.9 * i, 2.4, s, JP, anchor="ms")
    write(d, k, 74, 76.4, 1.8, "VCCI-1", anchor="ms")
    triangle(d, k, 9, 87, 7)
    block(d, k, 15, 81.4, 2.05, ("To prevent electrical", "shock, do not remove cover. No", "user-serviceable parts inside. Refer", "servicing to qualified personnel."), first="Warning:")  # fmt: skip
    block(d, k, 53, 81.4, 2.05, ("Pour éviter les chocs électriques,", "ne pas enlever le couvercle. Il n’y a pas de", "pièces de rechange a l’intérieur. Pour tout", "service, référez vous aux personnes qualifiées."), first="Attention:")  # fmt: skip
    block(d, k, 104, 81.4, 2.05, ("Vorsicht Spannung, Gerät", "nicht öffnen. Das Gerät ist von Laien", "nicht reparierbar. Bei Störungen oder", "Schäden Servicewerkstatt aufsuchen."), first="Warnung:")  # fmt: skip
    csa(d, k, 60, 95.6, 3.4)
    write(d, k, 60, 102.6, 1.7, "LR81104", anchor="ms")
    ul(d, k, 75, 95.6, 3.5)
    block(d, k, 72, 101.8, 1.7, ("LISTED EDP", "EQUIPMENT", "33Z4"))
    triangle(d, k, 93, 98, 6.6)
    write(d, k, 93, 100.6, 1.5, "TÜV Rheinland", anchor="ms")
    write(d, k, 93, 102.8, 1.6, "EN60950", anchor="ms")
    return im


def slab_power(k=26):
    im, d = clear(18.5, 9.6, k)
    block(d, k, 0.3, 2.6, 2.5, ("100-240 VAC", "50-60Hz", "2.5A 150 watts"), "Helvetica:oblique", 1.24)
    return im


def slab_warning(k=26):
    im, d = clear(29, 15.6, k)
    triangle(d, k, 3.0, 3.6, 3.9)
    triangle(d, k, 25.2, 3.6, 3.9, True)
    write(d, k, 14.1, 3.3, 2.3, "WARNING:", "Helvetica:oblique", anchor="ms")
    lines = ("To prevent electrical", "shock, do not remove", "cover. No user-service-", "able parts inside. Refer", "servicing to qualified", "service personnel.")  # fmt: skip
    block(d, k, 14.1, 6.1, 1.95, lines, H, 0.915, "ms")
    return im


# --- display -----------------------------------------------------------------------------------

LABEL = (280.0, 82.0)  # the printed field between the rib rows; millimetres from its top left
CUTS = {"m_volt1": (12, 5.5, 32.2, 15), "m_volt2": (46.2, 5.5, 63, 15), "m_fuse1": (6, 22, 28.6, 43), "m_fuse2": (48.4, 22, 70, 43),
        "m_copy": (55.8, 45.6, 92.4, 71), "m_amps": (18, 74.6, 46, 81.8), "m_side": (1.6, 55, 6.4, 74), "m_rev": (76, 2.6, 95.6, 19.8), "m_title": (99.6, 22, 176, 45.6),
        "m_right": (188.4, 6.4, 277.6, 41.2), "m_marks": (188.4, 49.4, 277.8, 79.4)}  # fmt: skip


def display_label(k=15):
    """The printed field at the rear of the N4001, cut up by CUTS so that nothing covers a socket."""
    im, d = clear(*LABEL, k)
    s = 1.95
    block(d, k, 31.5, 8.6, s, ("115V", "", "3.2A SB-125V"), H, 1.2, "rs")
    write(d, k, 29.2, 8.6 + s * 1.2, s, "100-120V", anchor="rs")
    write(d, k, 31.5, 9.0 + s * 1.2, 1.4, "AC", anchor="rs")
    block(d, k, 46.8, 8.6, s, ("230V", "200-240V", "T1.6A-250V"), H, 1.2)
    write(d, k, 55.7, 9.0 + s * 1.2, 1.4, "AC")
    for y, head, rest in ((24.8, "Warning:", ("Replace with same", "type fuse only.")), (33.3, "Attention:", ("Remplacer par", "un fusible de", "meme type."))):
        write(d, k, 28, y, s, head, HB, anchor="rs")
        block(d, k, 28, y + 2.3, s, rest, H, 1.18, "rs")
    block(d, k, 49, 24.8, s, ("Disconnect power", "before changing", "fuse."), H, 1.18)
    block(d, k, 49, 33.3, s, ("Couper le courant", "avant remplacer le", "fusible."), H, 1.18)
    block(d, k, 56.4, 48.0, 1.85, ("© 1991 NeXT Computer, Inc.,", "Redwood City, California. All", "Rights Reserved. The NeXT logo", "is a registered trademark of NeXT", "Computer, Inc. in the U.S. and", "other countries. NeXT is a", "trademark of NeXT Computer, Inc."), H, 1.2)  # fmt: skip
    block(d, k, 56.4, 66.4, 1.85, ("FIMI Philips. Made in Saronno,", "Italy. Fabriqué à Saronno, Italie.", "Fabbricato a Saronno, Italia."), H, 1.2)
    block(d, k, 18.5, 77.0, 1.95, ("~ 100-120/200-240 VAC", "2.2/1.1 A", "50/60 Hz"))
    write(d, k, 95, 4.6, 1.75, "Rev:", anchor="rs")
    block(d, k, 95, 16.4, 1.75, ("Date of", "Manufacture:"), H, 1.15, "rs")
    cube = cube_white(round(15.4 * k))
    im.paste(cube, (round(100.4 * k), round(22.6 * k)), cube)
    for y, size, w, s1 in ((30.4, 6.1, 48.6, "MegaPixel 17-inch"), (36.9, 6.1, 36.4, "Color Display"), (41.9, 3.4, 28.4, "Model No: N4001")):
        t = art.text(s1, HB, size * k, WHITE, 0)  # set closer than the font at hand
        t = t.resize((round(w * k), t.height), art.Image.LANCZOS)
        drop = 0.27 * size if "p" in s1 else 0
        im.paste(t, (round(121.2 * k), round((y + drop) * k) - t.height), t)
    side = art.text("206 0884 2", H, 2.9 * k, WHITE, 0).rotate(90, expand=True)
    im.paste(side, (round(2.4 * k), round(56 * k)), side)
    x = 189
    block(d, k, x, 9.0, 1.72, ("This equipment has been tested with a Class A computing device and has been found to", "comply with Part 15 of FCC Rules. See Owner’s manual. Operation of this equipment in a", "residential area may cause unacceptable interference to radio and TV reception requiring", "the operator to take whatever steps are necessary to correct the interference."), H, 1.14)  # fmt: skip
    block(d, k, x, 18.4, 1.72, ("This product complies with DHHS Rules 21 CFR Subchapter J applicable at the date of", "manufacture."), H, 1.14)  # fmt: skip
    block(d, k, x, 24.0, 1.72, ("Die in diesem Gerät entstehende Röntgenstrahlung ist ausreichend abgeschirmt.", "Beschleunigungsspannung maximal 29.0 Kv, By 447/89/Rö."), H, 1.14)  # fmt: skip
    block(d, k, x, 30.4, 2.1, ("この装置は、商工業地域で使用されるべき第一種情報装置です。", "住宅地域又はその隣接した地域で使用するとラジオ、", "テレビジョン受信機等に受信障害を与えることがあります。 VCCI-1"), JP, 1.5)  # fmt: skip
    ul(d, k, x + 3.4, 54, 3.3)
    block(d, k, x + 8.2, 52.2, 1.6, ("18C9", "LISTED", "EDP Equip"), H, 1.2)
    csa(d, k, x + 3.2, 63.6, 2.9)
    write(d, k, x + 8.2, 64, 1.6, "LR49394")
    dark = (*CASE, 255)
    d.rectangle([v * k for v in (x + 0.2, 70.4, x + 16.4, 78.4)], outline=W4, width=round(0.3 * k))
    d.rectangle([v * k for v in (x + 0.2, 70.4, x + 8.2, 78.4)], fill=W4)
    write(d, k, x + 4.2, 73.8, 3.0, "TÜV", HB, dark, "ms")
    write(d, k, x + 4.2, 75.9, 1.25, "PRODUCT", HB, dark, "ms")
    write(d, k, x + 4.2, 77.4, 1.25, "SERVICE", HB, dark, "ms")
    d.ellipse([v * k for v in (x + 9.2, 71.2, x + 15.6, 77.6)], fill=W4)
    d.line([v * k for v in (x + 10.6, 76.2, x + 14.2, 72.6)], fill=dark, width=round(0.7 * k))
    triangle(d, k, 219.6, 56.4, 6.0)
    block(d, k, 225, 51.8, 1.72, ("To prevent electrical shock, do not", "remove cover. No user-serviceable parts inside.", "Refer servicing to qualified personnel."), H, 1.16, first="Warning:")  # fmt: skip
    block(d, k, 225, 61.0, 1.72, ("Pour éviter les chocs électriques, ne", "pas enlever le couvercle. Il n’y a pas de pièces de", "rechange a l’intérieur. Pour tout service, référez", "vous aux personnes qualifiées."), H, 1.16, first="Attention:")  # fmt: skip
    block(d, k, 225, 71.6, 1.72, ("Vorsicht Spannung, Gerät nicht öffnen.", "Das Gerät ist von Laien nicht reparierbar.", "Bei Störungen oder Schäden Servicewerkstatt", "aufsuchen."), H, 1.16, first="Warnung:")  # fmt: skip
    return im


def sticker(k=15):
    """White strip with bar codes, 79 x 17 mm. Bars and the date only: its numbers are left out."""
    im = art.Image.new("RGB", (79 * k, 17 * k), (222, 219, 208))
    d = art.ImageDraw.Draw(im)
    rnd, ink = random.Random(4001), (30, 30, 32)
    for x, y, x1 in ((6, 4.2, 41), (58, 4.2, 75), (34, 11.2, 75)):
        while x < x1:
            w = rnd.choice((0.22, 0.22, 0.5))
            d.rectangle([v * k for v in (x, y, x + w, y + 3.8)], fill=ink)
            x += w + rnd.choice((0.28, 0.28, 0.6))
    write(d, k, 5.4, 15.2, 2.7, "JUNE 1991", "Courier New", ink)
    return im


def perforated(k=9):
    """Zinc-plated perforated steel that shows between the ribs, 60 x 60 mm."""
    q = k * 2
    im = art.Image.new("RGB", (60 * q, 60 * q), (166, 160, 136))
    d = art.ImageDraw.Draw(im)
    for j in range(16):
        for i in range(-1, 17):
            x, y, r = (i + 0.5 * (j % 2) + 0.25) * 3.75, (j + 0.5) * 3.75, 1.22
            d.ellipse([v * q for v in (x - r, y - r, x + r, y + r)], fill=(18, 18, 18))
    return shrink(im, 2)


def controls(kind, k=20):
    """Moulded signs of the control strip, drawn as dark as their relief looks."""
    ink = (12, 12, 14, 255)
    im = art.Image.new("RGBA", (12 * k, 10 * k), (*ink[:3], 0))
    d = art.ImageDraw.Draw(im)
    t = round(0.45 * k)

    def ln(*v):
        d.line([q * k for q in v], fill=ink, width=t)

    if kind == "power":
        d.rounded_rectangle([v * k for v in (2.4, 1.6, 9.4, 8.4)], 1.6 * k, outline=ink, width=t)
        ln(5.9, 3.2, 5.9, 6.8)
        ln(5.9, 5, 7.8, 5)
        return im
    if kind == "contrast":
        d.ellipse([v * k for v in (4, 0.6, 8.4, 5)], outline=ink, width=t)
        ln(5.6, 1.5, 5.6, 4.1)  # a D inside the ring
        d.arc([v * k for v in (4.5, 1.5, 7.4, 4.1)], -90, 90, fill=ink, width=t)
    else:
        d.ellipse([v * k for v in (4.9, 1.5, 7.5, 4.1)], outline=ink, width=t)
        for i in range(8):
            a = math.pi * i / 4
            ln(*(v for r in (1.8, 2.7) for v in (6.2 + r * math.cos(a), 2.8 + r * math.sin(a))))
    ln(0.6, 7.4, 3, 7.4)
    ln(1.8, 6.2, 1.8, 8.6)
    ln(9.2, 7.4, 11.4, 7.4)
    return im


# --- Sound Box ---------------------------------------------------------------------------------

GRILLE = (142.0, 76.0)
PITCH = 3.175  # 1/8 inch; the face is 155 mm square by it
# columns out from the middle, row by row: a run a-b or single holes; read off a squared-up photograph of the face
FIELD = """0-1 4 6 8 10 12 15|0-1 3 5 7 9 11 13|0-1 3-14 17|3-13 15|0-16 19|0-15 17|0-18 21|0-17 19|0-20|0-19 21|0-20|0-19 21|0-20|0-19 21
0-20|0-17 19|0-18 21|0-15 17|0-16 19|0-13 15|0-14 17|1 3 5 7 9 11 13|0 2 4 6 8 10 12 15"""


def grille_holes():
    """(x, y) of every hole, millimetres from the middle of the field, y down. The three short runs at the top
    in the middle are the nine holes before the microphone."""
    out = set()
    for j, row in enumerate(FIELD.replace("\n", "|").split("|")):
        for part in row.split():
            a, _, b = part.partition("-")
            out |= {(s * i * PITCH, (j - 11) * PITCH) for i in range(int(a), int(b or a) + 1) for s in (-1, 1)}
    return sorted(out)


def grille(k=14):
    q = k * 2
    im, d = clear(*GRILLE, q)
    im.paste((4, 4, 5, 0), (0, 0, *im.size))
    r = 0.98
    for x, y in grille_holes():
        x, y = x + GRILLE[0] / 2, y + GRILLE[1] / 2
        d.ellipse([v * q for v in (x - r, y - r + 0.16, x + r, y + r + 0.16)], fill=(50, 52, 57, 255))
        d.ellipse([v * q for v in (x - r, y - r, x + r, y + r)], fill=(4, 4, 5, 255))
    return shrink(im, 2)


def sound_label(k=7):
    """Label under the Sound Box, 96 x 78 mm; the serial strip stays empty."""
    im, d = clear(96, 78, k)
    cube = cube_white(round(13 * k))
    im.paste(cube, (round(40.6 * k), round(3 * k)), cube)
    write(d, k, 48, 25, 5.4, "Sound Box", HB, anchor="ms")
    write(d, k, 48, 31, 2.4, "Model No: N4004", anchor="ms")
    write(d, k, 48, 33.6, 2.4, "Part No: 1974", anchor="ms")
    d.rectangle([v * k for v in (31, 35.2, 65, 41)], fill=W4)
    lines = (LEGAL[0], "The NeXT logo is a registered trademark of NeXT Computer, Inc. in the U.S. and", "other countries. NeXT is a trademark of NeXT Computer, Inc.",
             "Verified to comply with the requirements in Part 15 of FCC Rules for a Class A", "computing device. Operation of this equipment in a residential area may cause",
             "unacceptable interference to radio and TV reception requiring the operator to take", "whatever steps are necessary to correct the interference.", "Made in the U.S.A.")  # fmt: skip
    block(d, k, 48, 44, 1.75, lines, H, 1.23, "ms")
    jp = ("この装置は、商工業地域で使用されるべき第一種情報装置です。", "住宅地域又はその隣接した地域で使用するとラジオ、", "テレビジョン受信機等に受信障害を与えることがあります。")
    block(d, k, 48, 62.0, 2.2, jp, JP, 1.26, "ms")
    write(d, k, 48, 69.6, 1.75, "VCCI-1", anchor="ms")
    write(d, k, 48, 71.9, 1.75, "Listed accessory for use with NeXT listed computers Model N1200 and N1000A.", anchor="ms")
    ul(d, k, 34, 75.4, 2.3)
    block(d, k, 37.6, 74.4, 1.3, ("33Z4", "LISTED EDP", "EQUIPMENT"), H, 1.15)
    csa(d, k, 57, 75.4, 2.1)
    write(d, k, 61, 76.2, 1.3, "LR81104")
    return im


# --- connector faces -----------------------------------------------------------------------------


def cross():
    im = art.Image.new("RGBA", (64, 64), (8, 8, 9, 0))
    d = art.ImageDraw.Draw(im)
    d.rectangle((27, 8, 37, 56), fill=(8, 8, 9, 255))
    d.rectangle((8, 27, 56, 37), fill=(8, 8, 9, 255))
    return im


def pins_13w3(teal=False):
    """Female 13W3 face as seen from behind the machine: one coax, ten contacts in two rows, two coax."""
    p = [((i - 2) * 2.77 - 2.4, 1.42, 0.62) for i in range(5)] + [((i - 2) * 2.77 - 3.8, -1.42, 0.62) for i in range(5)]
    im = ports.face_art(39.3, 8.7, p, bg=(31, 143, 134) if teal else (29, 29, 32))
    d = art.ImageDraw.Draw(im)
    k = ports.PPM
    for x in (-14.2, 8.6, 15.0):
        for r, c in ((2.75, (206, 160, 64)), (2.1, (70, 52, 22)), (1.75, (12, 11, 9)), (0.75, (206, 160, 64)), (0.36, (16, 14, 10))):
            d.ellipse([v * k for v in (x + 19.65 - r, 4.35 - r, x + 19.65 + r, 4.35 + r)], fill=c)
    return im


def socket_face(w, h, points, r=0.56):
    """Contact face of a D-sub or mini-DIN socket: holes with a pale rim, the contact glinting in each."""
    im = art.Image.new("RGB", (round(w * 40), round(h * 40)), (34, 34, 37))
    d = art.ImageDraw.Draw(im)
    for x, z in points:
        for q, c in ((r + 0.17, (112, 112, 116)), (r, (5, 5, 6)), (r * 0.5, (172, 156, 116))):
            d.ellipse([v * 40 for v in (x + w / 2 - q, h / 2 - z - q, x + w / 2 + q, h / 2 - z + q)], fill=c)
    return im.resize((round(w * 20), round(h * 20)), art.Image.LANCZOS)


DIN8 = [(-2.4, 1.7), (0, 1.9), (2.4, 1.7), (-3.3, -0.3), (0, -0.3), (3.3, -0.3), (-1.3, -2.5), (1.3, -2.5)]
DIN6 = [(-1.3, 2.4), (1.3, 2.4), (-3.2, 0.1), (3.2, 0.1), (-2.1, -2.3), (2.1, -2.3)]


def artwork(a):
    from machines.next import kbd as next_kbd, legends as next_legends, under as next_under

    out = {}
    at = art.Atlas(2048, 2048, bg=(*CASE, 255), pad=6)
    dt = art.Atlas(4096, 3072, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic.convert("RGBA")), pic.width / pic.height)

    for n, pic in (("cube", cube_colour()), ("corner", corner_label()), ("sticker", sticker()), ("perf", perforated()), ("w3", pins_13w3()), ("w3teal", pins_13w3(True)),
                   ("hd50", ports.comb_art(37.0, 6.2, 25, 1.27, 2.2)), ("md8", socket_face(9.0, 9.0, DIN8)), ("md6", socket_face(9.0, 9.0, DIN6))):  # fmt: skip
        put(n, pic)
    for n in (9, 15, 19):
        put(f"dsub{n}", socket_face(ports.DSUB[n][0] + 0.4, 8.7, [p[:2] for p in ports.rows(n)]))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/next_plates.png")

    loose = {}  # decals, packed tallest first
    loose["grille"] = grille()
    label = display_label()
    for n, box in CUTS.items():
        loose[n] = label.crop([round(v * 15) for v in box])
    for n, pic in (("under", under_label()), ("sound", sound_label()), ("volts", slab_power()), ("warn", slab_warning()), ("kbdlabel", next_under.keyboard_label()), ("mlabel", next_under.mouse_label()), ("mscrew", next_under.sunk_screw()), ("cross", cross()), ("plugmark", cube_mark())):
        loose[n] = pic
    for n in ICONS:
        loose["i_" + n] = icon(n)
    for n in ("power", "contrast", "bright"):
        loose["c_" + n] = controls(n)
    for n in ("Undo", "Cut", "Copy", "Paste", "AlphaLock", "Enter", "Mute"):
        loose["g_" + n] = art.text(n, H, 46, next_legends.KEYGREEN, 4)
    for n, pic in sorted(loose.items(), key=lambda kv: -kv[1].height):
        put(n, pic, dt)
    dt.im.save(f"{a}/next_decals.png")
    out["keyart"] = next_legends.key_atlas(next_kbd.layout(), f"{a}/next_keys.png", next_kbd.TOP)
    return out
