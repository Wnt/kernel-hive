"""Printed matter of the Corsair 4000D Airflow set: sail mark, port icons, slot covers, connector faces, labels.
Everything is drawn; the photo behind each shape is named in c4000d.sources.md."""

import math

import art
from machines import c4000d_board as board
from machines import c4000d_k380 as k380
from machines import h500_desk_art as desk
from machines.a3000_art import face
from ultra_ports_art import Face, cross, dvi, rj45, rocker, usb_grip

SWATCH = {
    "black": "#1b1b1d", "deep": "#0c0c0d", "grey": "#4a4b4e", "lime": "#dfe32a", "white": "#d8d8d4", "red": "#a3202b", "copper": "#b4693f",
    "orange": "#cf6420", "yellow": "#d8b020", "blue": "#2f7fc0", "green": "#3f8f5a", "violet": "#6d5c9c", "steel": "#8d8f92", "pcb": "#16181a",
    "dred": "#5e161c", "armour": "#39393c", "pink": "#c86a86", "lgreen": "#7fb23c", "lblue": "#4f9bd0", "wire": "#141416", "void": "#050506", "dark": "#121214", "rubber": "#161618", "mid": "#77787c", "olive": "#6e6418", "silver": "#b9babb",
}  # fmt: skip

# --- the sail mark, traced from the front badge in Corsair's square-on picture, 6 px of it a pixel -------------

BODY = [(712, 636), (745, 655), (790, 690), (835, 728), (866, 762), (877, 795), (874, 820), (862, 846), (850, 832), (830, 824), (795, 820), (750, 823), (700, 834),
        (640, 852), (590, 872), (556, 887), (575, 860), (589, 825), (596, 780), (592, 745), (582, 714), (600, 728), (625, 740), (656, 751), (650, 678), (680, 695),
        (721, 713)]  # fmt: skip
SAILS = (
    [(597, 668), (620, 680), (643, 692), (650, 715), (652, 740), (630, 730), (612, 722), (607, 695)],
    [(659, 627), (685, 642), (708, 655), (718, 680), (722, 706), (700, 696), (680, 684), (672, 655)],
    [
        (730, 578),
        (765, 603),
        (800, 635),
        (822, 662),
        (830, 685),
        (828, 708),
        (800, 690),
        (770, 670),
        (752, 655),
        (749, 630),
        (741, 603),
    ],
)
GAPS = (
    [
        (644, 676),
        (653, 676),
        (663, 706),
        (669, 750),
        (664, 790),
        (648, 828),
        (645, 826),
        (655, 790),
        (658, 750),
        (654, 706),
    ],
    [
        (706, 630),
        (714, 632),
        (727, 662),
        (737, 705),
        (737, 745),
        (730, 780),
        (717, 811),
        (713, 809),
        (722, 775),
        (725, 740),
        (723, 705),
        (716, 662),
    ],
)
MARK = (322, 310)  # its box in those pixels


def curve(pts, per=6):
    """Closed curve that keeps the sharp corners (over 50 degrees) of its outline."""
    n, out = len(pts), []

    def sharp(i):
        a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
        t = math.atan2(b[1] - a[1], b[0] - a[0]) - math.atan2(c[1] - b[1], c[0] - b[0])
        return abs((t + math.pi) % (2 * math.pi) - math.pi) > math.radians(50)

    for i in range(n):
        b, c = pts[i], pts[(i + 1) % n]
        a = b if sharp(i) else pts[i - 1]
        d = c if sharp((i + 1) % n) else pts[(i + 2) % n]
        for s in range(per):
            t = s / per
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                    + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3) for k in (0, 1)))  # fmt: skip
    return out


def sail(px, ink):
    """The mark, `px` wide."""
    ss = 4
    k = px * ss / MARK[0]
    im = art.Image.new("L", (round(MARK[0] * k), round(MARK[1] * k)), 0)
    d = art.ImageDraw.Draw(im)

    def put(pts, v):
        d.polygon([((x - 555.5) * k, (y - 577.5) * k) for x, y in curve(pts)], fill=v)

    put(BODY, 255)
    for g in GAPS:
        put(g, 0)
    for s in SAILS:
        put(s, 255)
    out = art.Image.new("RGBA", (px, round(MARK[1] / MARK[0] * px)), (*ink, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def spaced(s, mm, gap, ink, k, spec="Inter Medium"):
    """Letter-spaced line, `mm` capitals and `gap` mm between the letters' boxes; tight box, no padding."""
    f = art.font(spec, mm * k * 1.375)
    w = [f.getlength(c) for c in s]
    im = art.Image.new("RGBA", (round(sum(w) + gap * k * (len(s) - 1)) + 4, round(mm * k * 1.25)), (*ink, 0))
    d, x = art.ImageDraw.Draw(im), 2
    for c, q in zip(s, w, strict=True):
        d.text((x, im.height * 0.9), c, font=f, fill=(*ink, 255), anchor="ls")
        x += q + gap * k
    return im


# --- triangle punching ----------------------------------------------------------------------------------------


def triangles(rows, n, s, h, first=0):
    """Horizontal rows of `n` alternating triangles: (centre x, base z, apex z); row 0 on top, z down."""
    for r in range(rows):
        for i in range(n):
            up = (i + r + first) % 2 == 0
            yield i, r, (i + 1) * s / 2, ((r + 1) * h, r * h) if up else (r * h, (r + 1) * h)


def tri(d, k, cx, base, apex, s, inset, rad, ink, swap=False, at=(0, 0)):
    """One punched hole: the cell shrunk by `inset`, corners rounded by `rad` (mm)."""
    cz = base + (apex - base) / 3
    r = 2 * abs(apex - base) / 3 - 2 * (inset + rad)
    up = 1 if apex > base else -1
    c = [(cx, cz + up * r), (cx - r * 0.866, cz - up * r / 2), (cx + r * 0.866, cz - up * r / 2)]
    if swap:
        c = [(b, a) for a, b in c]
    c = [((a + at[0]) * k, (b + at[1]) * k) for a, b in c]
    d.polygon(c, fill=ink)
    q = rad * k
    for i, a in enumerate(c):
        d.ellipse((a[0] - q, a[1] - q, a[0] + q, a[1] + q), fill=ink)
        d.line((*a, *c[i - 1]), fill=ink, width=round(2 * q))


STEEL = (38, 38, 40)


def cover(w, h, k, rows, n, s, hh, x0, y0, tall=False):
    """Slot cover with open holes: transparent where the punch went through."""
    ss = 2
    im = art.Image.new("RGBA", (round(w * k * ss), round(h * k * ss)), (*STEEL, 255))
    d = art.ImageDraw.Draw(im)
    for _i, r, cx, (b, a) in triangles(rows, n, s, hh, 0):
        if tall:
            tri(d, k * ss, cx, b, a, s, 0.75, 0.45, (8, 8, 9, 0), True, (x0, y0))
        else:
            tri(d, k * ss, cx, b, a, s, 0.75, 0.45, (8, 8, 9, 0), False, (x0, y0))
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


ROOF = (355.0, 206.0)  # recess for the filter: depth, width


def roof():
    """Punched roof under the dust filter, seen from above, front edge to the left, glass side on top."""
    k, ss = 4, 2
    im = art.Image.new("RGB", (round(ROOF[0] * k * ss), round(ROOF[1] * k * ss)), (24, 24, 26))
    d = art.ImageDraw.Draw(im)
    s, h = 12.0, 10.4
    rim = 24
    for i, r, cx, (b, a) in triangles(18, 56, s, h, 1):
        x = 6 + cx
        if x + s / 2 > ROOF[0] - 5:
            continue
        slots = [m + 51 / 2 - 44 for m in (72, 195, 317)]
        if r == 0 and any(abs(x - c) < rim + 7 for c in slots):
            continue
        if 9 <= r <= 12 and any(abs(x - c) < rim + (3 if r in (10, 11) else 6) for c in slots):
            continue
        tri(d, k * ss, x, 9.6 + b, 9.6 + a, s, 0.95, 0.6, (7, 7, 8))
    for x in (71, 194, 316):
        for v in (8.6, 114.5, 135):
            c = x + 23.5 - 44
            for q, col in ((4.6, (44, 44, 47)), (3.6, (22, 22, 24)), (2.5, (6, 6, 7))):
                d.rounded_rectangle(
                    ((c - 17 - q) * k * ss, (v - q) * k * ss, (c + 17 + q) * k * ss, (v + q) * k * ss),
                    q * k * ss,
                    fill=col,
                )
    return im.resize((round(ROOF[0] * k), round(ROOF[1] * k)), art.Image.LANCZOS)


def filter_tile(path, n=128):
    """One repeat of the magnetic filter's fine triangle net: 3.46 x 2.0 mm (pitch 2.0 read off the tab close-up)."""
    ss = 4
    w, h = round(n * math.sqrt(3)) * ss, n * ss
    im = art.Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = art.ImageDraw.Draw(im)
    s, hh, k = 2.0, math.sqrt(3), n * ss / 2.0
    for c in range(-1, 3):
        for r in range(-2, 5):
            right = (c + r) % 2 == 0
            z = r * s / 2
            b, a = (c * hh, (c + 1) * hh) if right else ((c + 1) * hh, c * hh)
            tri(d, k, z, b, a, s, 0.19, 0.16, (255, 255, 255, 0), True)
    im.resize((w // ss, h // ss), art.Image.LANCZOS).save(path)


def lattice(path, n=512):
    """One repeat of the punched steel's triangles, 20.78 x 12 mm on the front, white where there is metal."""
    ss = 3
    im = art.Image.new("RGBA", (2 * n * ss, n * ss), (255, 255, 255, 255))
    d = art.ImageDraw.Draw(im)
    s, h = 12.0, 12.0 * math.sqrt(3) / 2
    k = n * ss / s
    for r in range(-1, 3):
        for base, apex, z in ((0, h, r * s), (h, 0, (r + 0.5) * s), (h, 2 * h, (r + 0.5) * s), (2 * h, h, r * s)):
            tri(d, k, z, base, apex, s, 0.95, 0.8, (255, 255, 255, 0), True)
    im = im.crop((0, 0, round(2 * h * k), n * ss))
    im.resize((2 * n, n), art.Image.LANCZOS).save(path)


# --- top panel ------------------------------------------------------------------------------------------------

TOP = (96.0, 26.0)  # mm of the printed strip; x from the glass side, z towards the rear
GREY = (92, 96, 103)


def usb_mark(f, x, z, c, s=1.0):
    f.dot(x - 3.1 * s, z, 0.72 * s, c)
    f.line([(x - 3.1 * s, z), (x + 2.6 * s, z)], c, 0.32 * s)
    f.poly([(x + 2.4 * s, z + 0.6 * s), (x + 3.7 * s, z), (x + 2.4 * s, z - 0.6 * s)], c)
    f.line([(x - 1.9 * s, z), (x - 0.7 * s, z + 1.25 * s), (x + 1.0 * s, z + 1.25 * s)], c, 0.32 * s)
    f.dot(x + 1.3 * s, z + 1.25 * s, 0.55 * s, c)
    f.line([(x - 1.0 * s, z), (x + 0.2 * s, z - 1.25 * s), (x + 1.4 * s, z - 1.25 * s)], c, 0.32 * s)
    f.box(x + 1.7 * s, z - 1.25 * s, 1.0 * s, 1.0 * s, c)


def arc(f, x, z, r, a, b, c, t):
    """Arc in degrees, counter-clockwise from +x as the viewer sees it."""
    f.line(
        [
            (x + r * math.cos(math.radians(a + (b - a) * i / 28)), z + r * math.sin(math.radians(a + (b - a) * i / 28)))
            for i in range(29)
        ],
        c,
        t,
    )


def icons():
    """Legends in front of the ports, 76 x 6 mm; their x are the ports' own."""
    f = Face(76, 6, (*GREY, 0), 22)
    c = (*GREY, 255)
    usb_mark(f, -11.3, 0, c)
    usb_mark(f, 2.9, 0, c)
    x = 16.8
    f.line([(x - 3.6, -1.9), (x - 1.7, 0.9)], c, 0.85)  # microphone
    f.dot(x - 1.35, 1.35, 0.85, c)
    f.line([(x - 0.6, -2.0), (x + 0.6, 2.0)], c, 0.32)
    arc(f, x + 2.7, 0.1, 1.75, -48, 228, c, 0.34)
    for q in (-1, 1):
        f.line([(x + 2.7 + q * 1.35, -1.5), (x + 2.7 + q * 0.95, -2.0)], c, 0.62)
    x = 32.0
    arc(f, x, 0, 1.7, -110, 165, c, 0.36)
    f.poly([(x - 2.6, 0.75), (x - 0.75, 0.75), (x - 1.75, -0.75)], c)
    return f.done()


def power():
    f = Face(8, 8, (112, 116, 122, 0), 24)
    c = (112, 116, 122, 255)
    arc(f, 0, -0.3, 2.65, 125, 415, c, 0.72)
    f.line([(0, 0.3), (0, 3.3)], c, 0.8)
    return f.done()


# --- rear -----------------------------------------------------------------------------------------------------


def label():
    """Compliance strip under the fan: layout as on the photographed case, no serial number."""
    f = Face(84, 9.2, (*STEEL, 0), 16)
    f.box(-29, 0, 26, 9, (226, 226, 222, 255), 0.2)
    seed, x = 11, -40.0
    while x < -18.4:
        seed = (seed * 73 + 41) % 1009
        b = 0.18 + 0.16 * (seed % 4)
        f.box(x + b / 2, 1.9, b, 3.4, (24, 24, 25, 255))
        x += b + 0.22 + 0.1 * (seed // 7 % 3)
    f.text("MADE IN CHINA", -29, -2.9, 1.5, (24, 24, 25, 255), "Lato:medium")
    f.box(13, 0, 56, 9, (13, 13, 14, 255), 0.2)
    f.dot(-10.6, 0, 3.3, (70, 170, 120, 255))
    f.text("e", -10.6, 0, 3.4, (13, 60, 40, 255), "Lato:black")
    w = (222, 222, 220, 255)
    f.line([(-5.6, 2.2), (-2.4, -1.8)], w, 0.3)
    f.line([(-2.4, 2.2), (-5.6, -1.8)], w, 0.3)
    f.line([(-5.2, 1.4), (-4.8, -1.4), (-3.2, -1.4), (-2.8, 1.4)], w, 0.3)
    f.box(-4, -3.1, 3.4, 0.8, w)
    f.text("UK", 1.0, 1.5, 2.5, w, "Lato:bold")
    f.text("CA", 1.0, -1.7, 2.5, w, "Lato:bold")
    arc(f, 7.0, 0, 2.6, 80, 280, w, 0.55)
    arc(f, 12.2, 0, 2.6, 80, 280, w, 0.55)
    f.line([(9.7, 0), (11.6, 0)], w, 0.55)
    for i, s in enumerate(
        ("Corsair Components Limited", "Winnersh Triangle, Wokingham, UK", "Corsair Memory, BV", "Almere, Netherlands")
    ):
        f.d.text(
            f.q(15.6, 2.8 - 1.75 * i),
            s,
            font=art.font("Lato:medium" if i % 2 else "Lato:bold", 1.0 * f.k * 2.7),
            fill=w,
            anchor="lm",
        )
    return f.done()


PSU = (149.6, 77.0)


def psu():
    """Rear of the RM850, seen through the case's opening. Laid out in the pixels of Corsair's straight picture (fan up, 9.57 a millimetre,
    outline 35..1470 by 338..1160), then given half a turn, because here the fan looks down. The inlet's hole is left open."""
    k, ss, u = 7, 2, 9.57
    q = k * ss / u
    im = art.Image.new("RGBA", (round(1435 * q), round(822 * q)), (30, 30, 32, 255))
    d = art.ImageDraw.Draw(im)

    def at(x, y):
        return (x - 35) * q, (y - 338) * q

    def solid(x, y):
        if 358 < x < 497 and y > 765 or 968 < x < 1160 and 612 < y < 865 or x > 1145 and 598 < y < 965:
            return True  # label, switch, inlet
        if abs(x - 1288) < 70 + max(0, 45 - abs(y - 770) * 0.12) and 530 < y < 1030:
            return True
        return any(math.hypot(x - a, y - b) < 48 for a, b in ((88, 388), (1415, 390), (88, 1005), (1185, 1098)))

    for j in range(23):
        for i in range(37):
            x, y = 88 + 37.3 * i + (18.6 if j % 2 else 0), 381 + 33.45 * j
            if x > 1420 or solid(x, y):
                continue
            for r, c in ((18.6, (62, 62, 65, 255)), (16.2, (20, 20, 21, 0))):
                a = [math.radians(30 + 60 * n) for n in range(6)]
                d.polygon([at(x + r * math.cos(t), y + r * math.sin(t)) for t in a], fill=c)
    d.rectangle([*at(1201, 648), *at(1375, 893)], fill=(20, 20, 21, 0))
    d.rounded_rectangle([*at(378, 783), *at(472, 1096)], 8 * q, fill=(58, 58, 61, 255))
    d.rounded_rectangle([*at(382, 787), *at(468, 1092)], 8 * q, fill=(12, 7, 10, 255))
    f = face("LeagueGothic.ttf", 200)
    x0, y0, x1, y1 = f.getbbox("RM850")
    t = art.Image.new("RGBA", (x1 - x0, y1 - y0), (238, 238, 236, 0))
    art.ImageDraw.Draw(t).text((-x0, -y0), "RM850", font=f, fill=(238, 238, 236, 255))
    t = t.resize((round(140 * q), round(43 * q)), art.Image.LANCZOS).rotate(90, expand=True)
    im.alpha_composite(t, tuple(round(v) for v in at(400, 872)))
    im = im.rotate(180)
    x, y = (
        0.2 * k * ss,
        5.5 * k * ss,
    )  # corner of the picture's window: rx 38.2, dz 352.9; the supply's own is 38, 347.4
    im = im.crop((round(x), round(y), round(x + PSU[0] * k * ss), round(y + PSU[1] * k * ss)))
    return im.resize((round(PSU[0] * k), round(PSU[1] * k)), art.Image.LANCZOS)


BRACKET = (99.0, 38.0)


def bracket(ports):
    """GTX 980 bracket: triangular air holes wherever no port sits. The split of ports is ESTIMATED. `ports`: (x, y, w, h) from the board end and the top."""
    k, ss = 10, 2
    im = art.Image.new("RGBA", (round(BRACKET[0] * k * ss), round(BRACKET[1] * k * ss)), (62, 60, 59, 255))
    d = art.ImageDraw.Draw(im)
    s, h = 7.6, 6.2
    for _i, r, cx, (b, a) in triangles(2, 14, s, h, 0):
        if 4 + cx < 54:
            tri(d, k * ss, 4 + cx, 22.0 + b, 22.0 + a, s, 0.55, 0.4, (10, 10, 11, 0))
    for x, y, w, h in ports:
        d.rectangle(
            ((x - w / 2) * k * ss, (y - h / 2) * k * ss, (x + w / 2) * k * ss, (y + h / 2) * k * ss),
            fill=(10, 10, 11, 0),
        )
    return im.resize((round(BRACKET[0] * k), round(BRACKET[1] * k)), art.Image.LANCZOS)


SHIELD = (44.4, 158.4)


def shield(jacks, ports):
    """I/O shield seen from behind, its openings cut out. `ports`: (x, z, w, h) of each, mm from the middle."""
    f = Face(*SHIELD, (40, 40, 43, 255), 6)
    f.box(0, 0, SHIELD[0] - 2, SHIELD[1] - 2, (50, 50, 54, 255), 1)
    for x, z, w, h in ports:
        f.box(x, z, w + 1.4, h + 1.4, (78, 78, 83, 255), 0.5)
    for x, z, w, h in ports:
        f.box(x, z, w, h, (10, 10, 11, 0), 0.4)
    for x, z in jacks:
        f.dot(x, z, 5.0, (78, 78, 83, 255))
        f.dot(x, z, 4.2, (10, 10, 11, 0))
    return f.done()


def usb_face(tongue, bg):
    """USB A receptacle standing on its end, the tongue to the viewer's left (board side)."""
    f = Face(5.0, 12.4, bg)
    f.box(-1.0, 0, 1.9, 11.2, tongue, 0.2)
    for z in (3.5, 1.25, -1.25, -3.5):
        f.box(0.3, z, 0.7, 1.1, (176, 146, 84), 0.1)
    return f.done()


def slot_face(w, h, tongue):
    """HDMI / DisplayPort receptacle: dark well, thin tongue with gilt contacts."""
    f = Face(w, h, (16, 16, 18))
    f.box(0, 0.15 * h, w * 0.78, h * 0.26, tongue)
    n = 10
    for i in range(n):
        f.box((i - (n - 1) / 2) * w * 0.074, 0.02 * h, w * 0.035, h * 0.1, (150, 126, 70))
    return f.done()


def optical():
    f = Face(8.4, 8.4, (18, 18, 20))
    f.box(0, 0, 6.6, 6.6, (30, 30, 33), 0.4)
    f.line([(-3.1, 0), (3.1, 0)], (10, 10, 11), 0.2)
    f.dot(0, 0, 0.8, (96, 22, 24))
    return f.done()


def fan_hub():
    """Rear label of the AirGuide fan: black half with the mark, white half with the rating."""
    f = Face(40, 40, (20, 20, 21), 9)
    f.dot(0, 0, 19.8, (22, 22, 23))
    f.d.pieslice((*f.q(-19.6, 19.6), *f.q(19.6, -19.6)), 0, 180, fill=(222, 222, 220))
    c = (40, 40, 42)
    f.text("12V  0.30A", 0, -3.2, 2.0, c)
    f.text("DC BRUSHLESS FAN", 0, -7.4, 1.35, c)
    f.text("CE", 0, -11.4, 3.0, c, "Lato:black")
    f.text("MADE IN CHINA", 0, -15.0, 1.1, c)
    b = sail(18 * 18, (222, 222, 220))
    f.im.paste(b, (round(f.q(-9, 0)[0]), round(f.q(0, 17.0)[1])), b)
    return f.done()


def hub_plain():
    f = Face(40, 40, (24, 24, 25), 6)
    f.dot(0, 0, 19.6, (27, 27, 28))
    f.dot(0, 0, 1.5, (46, 46, 48))
    return f.done()


def tab():
    """The filter's lime pull tab, 26 x 11 mm."""
    k = 24
    im = art.Image.new("RGB", (26 * k, 11 * k), (222, 226, 48))
    t = spaced("CORSAIR", 2.0, 0.95, (38, 40, 20), k)
    im.paste(t, ((im.width - t.width) // 2, round(6.2 * k)), t)
    return im


def turned(im, deg):
    return im.rotate(deg, expand=True)


def artwork(a, jacks, ports, card):
    filter_tile(f"{a}/c4_filter.png")
    lattice(f"{a}/c4_lattice.png")
    out, clear, solid = {}, [], []

    def put(name, pic, pile=clear):
        pile.append((name, pic))

    def pack(pile, bg=(0, 0, 0, 0), n=2048, pad=4):
        """Tallest first, each at the lowest free place under the skyline."""
        im = art.Image.new("RGBA", (n, n), bg)
        sky = [0] * (n // 4)
        for name, pic in sorted(pile, key=lambda q: -q[1].height):
            w = -(-(pic.width + pad) // 4)
            z, i = min((max(sky[i : i + w]), i) for i in range(len(sky) - w + 1))
            if z + pic.height + pad > n:
                raise ValueError(f"no room for {name}")
            sky[i : i + w] = [z + pic.height + pad] * w
            x = i * 4 + pad // 2
            z += pad // 2
            im.paste(pic, (x, z))
            out[name] = ((x / n, 1 - (z + pic.height) / n, (x + pic.width) / n, 1 - z / n), pic.width / pic.height)
        return im

    put("psu", psu())
    put("shield", shield(jacks, ports))
    put("sail", sail(320, (124, 129, 133)))
    put("bracket", bracket(card))
    put("cover", cover(99, 18.4, 12, 2, 21, 7.9, 6.6, 4.5, 2.6))
    put("vcover", cover(14, 96, 8, 2, 22, 8.0, 6.0, 1.0, 4.0, True))
    put("icons", icons())
    put("power", power())
    put("label", label())
    put("corsair", turned(spaced("CORSAIR", 2.6, 3.0, (150, 152, 154), 22), -90))
    put("4000d", turned(spaced("//4000D", 3.0, 3.0, (112, 114, 116), 20), -90))
    grip = usb_grip()  # moulded in black here, so only a shade off the plug
    r, g, b, alpha = grip.split()
    put("grip", art.Image.merge("RGBA", [q.point(lambda v: v * 0.36) for q in (r, g, b)] + [alpha]))
    put("swi", turned(rocker("I"), 90))
    put("swo", rocker("O"))
    k380.picture(a)
    mates = desk.extra(a)  # the same monitor and mouse as beside the H500
    for name, pic in mates["clear"].items():
        q = {"hpblack": 0.45, "logi": 0.6, "mvent": 0.6, "mbtn": 0.7}.get(name, 1)
        put(name, pic.resize((round(pic.width * q), round(pic.height * q)), art.Image.LANCZOS))
    board.decals(put, sail)
    pack(clear).save(f"{a}/c4_decals.png")

    for name, pic in (("roof", roof()), ("fanlbl", fan_hub()), ("hub", hub_plain()), ("tab", tab()), ("cross", cross()),
                      ("dvi", dvi()), ("rj", rj45()), ("usb3", usb_face((38, 92, 176), (22, 22, 26))), ("usb2", usb_face((28, 28, 31), (12, 12, 13))),
                      ("usbtop", usb_face((190, 172, 34), (44, 40, 12))), ("hdmi", slot_face(13.9, 4.4, (30, 30, 33))), ("dp", slot_face(15.9, 4.7, (30, 30, 33))),
                      ("opt", optical())):  # fmt: skip
        put(name, pic.convert("RGB"), solid)
    for name, pic in mates["solid"].items():
        put(name, pic.convert("RGB"), solid)
    for name, c in SWATCH.items():
        put("sw_" + name, art.Image.new("RGB", (16, 16), c), solid)
    pack(solid, (120, 120, 122, 255)).convert("RGB").save(f"{a}/c4_print.png")
    board.sheet(a, out)
    return out
