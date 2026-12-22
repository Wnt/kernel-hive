"""Printed matter of the DL380 Gen9 set. Everything is drawn; nothing is a photo. `decals` is see-through ink,
`print` is the opaque sheet: labels, connector faces and the plain-colour swatches."""

import math

import art

K = 20  # pixels a millimetre of the small prints
DARK, PALE = (36, 38, 42), (186, 188, 190)
GEO, GEOB = (
    "URW Gothic:book",
    "URW Gothic:style=Demi",
)  # HP set these legends in Futura; URW Gothic is the nearest free cut
SANS, SANSB = "Lato:medium", "Lato:bold"
SWATCH = {
    "white": (222, 223, 222), "ink": (34, 35, 38), "blue": (28, 62, 178), "usb3": (20, 84, 190), "maroon": (134, 34, 56),
    "led": (112, 232, 60), "off": (126, 128, 130), "uid": (70, 190, 232), "psublue": (32, 148, 206), "gold": (196, 160, 82),
    "tongue": (206, 206, 200), "black": (20, 20, 22), "red": (170, 42, 40), "yellow": (206, 180, 50), "wire": (40, 64, 130),
    "green": (46, 92, 66), "shadow": (10, 10, 11), "carrier": (43, 45, 48), "grey": (92, 95, 98),
}  # fmt: skip


def canvas(w, h, bg=None, k=K, ss=3):
    im = art.Image.new("RGBA", (round(w * k * ss), round(h * k * ss)), (*bg, 255) if bg else (0, 0, 0, 0))
    return im, art.ImageDraw.Draw(im), k * ss


def done(im, ss=3):
    return im.resize((round(im.width / ss), round(im.height / ss)), art.Image.LANCZOS)


def write(im, s, x, y, px, col, spec=GEOB, anchor="mm", squeeze=1.0):
    f = art.font(spec, px)
    if squeeze == 1.0:
        art.ImageDraw.Draw(im).text((x, y), s, font=f, fill=(*col, 255), anchor=anchor)
        return
    t = art.text(s, spec, px, col, 2)
    t = t.resize((round(t.width * squeeze), t.height), art.Image.LANCZOS)
    dx = {"l": 0, "m": t.width / 2, "r": t.width}[anchor[0]]
    im.alpha_composite(t, (round(x - dx), round(y - t.height / 2)))


# --- the HP mark: traced on a 1 px grid over the straight-on picture monitor/e-sarja-etu-suoraan ------------


def arc(cx, cy, rx, ry, a0, a1, n=8):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]  # fmt: skip


H_ = [(22.5, 122), (66.8, -5), (85, -5), (66.5, 49), (80, 49), *arc(80.5, 60, 11.2, 11, -90, 8, 8), (70, 122), (52.5, 122),
      (73.5, 61), (61.2, 61), (41, 122)]  # fmt: skip
P_ = [(63, 175), (106.6, 51), *arc(109.5, 52, 3, 3, 200, 270, 3), *arc(139.5, 60, 11.6, 11, -90, 12, 8), (131.5, 115),
      *arc(123.5, 113, 8, 9, 15, 90, 5), (99, 122), (81, 175)]  # fmt: skip
HOLE = [(120, 61), (132.5, 61), (115.5, 110), (103.5, 110)]


def hp_mark(h, col, letters=None):
    """The disc with the letters cut out, or filled with `letters`."""
    n = h * 4
    k, off = n / 159.0, (85.5 - 79.5, 84.5 - 79.5)
    mask = art.Image.new("L", (n, n), 0)
    d = art.ImageDraw.Draw(mask)
    d.ellipse((0, 0, n - 1, n - 1), fill=255)
    ring = mask.copy()

    def pts(p):
        return [((x - off[0]) * k, (y - off[1]) * k) for x, y in p]

    d.polygon(pts(H_), fill=0)
    d.polygon(pts(P_), fill=0)
    d.polygon(pts(HOLE), fill=255)
    im = art.Image.new("RGBA", (n, n), (*col, 0))
    if letters:
        im.paste(art.Image.new("RGBA", (n, n), (*letters, 255)), (0, 0), ring)
    im.paste(art.Image.new("RGBA", (n, n), (*col, 255)), (0, 0), mask)
    return im.resize((h, h), art.Image.LANCZOS)


# --- icons, on a 3x canvas ------------------------------------------------------------------------------------


def lan(d, x, y, s, col):
    """HP's network sign: a line with a node above it and two below."""
    q, w = s * 0.26, max(2, round(s * 0.09))
    d.line((x - s * 0.62, y, x + s * 0.62, y), fill=col, width=w)
    for u, v in ((0, -0.4), (-0.34, 0.4), (0.34, 0.4)):
        d.line((x + u * s, y, x + u * s, y + v * s), fill=col, width=w)
        d.rectangle((x + u * s - q / 2, y + v * s - q / 2, x + u * s + q / 2, y + v * s + q / 2), fill=col)
    for u in (-0.62, 0.62):
        d.ellipse((x + u * s - q * 0.4, y - q * 0.4, x + u * s + q * 0.4, y + q * 0.4), fill=col)


def usb(d, x, y, s, col):
    """The trident, pointing right; s is its length."""
    w = max(2, round(s * 0.045))
    r = s * 0.075
    d.ellipse((x - s / 2, y - r * 1.2, x - s / 2 + 2.4 * r, y + r * 1.2), fill=col)
    d.line((x - s / 2, y, x + s * 0.4, y), fill=col, width=w)
    d.polygon([(x + s / 2, y), (x + s * 0.36, y - r), (x + s * 0.36, y + r)], fill=col)
    d.line(
        [(x - s * 0.26, y), (x - s * 0.08, y - s * 0.17), (x + s * 0.1, y - s * 0.17)], fill=col, width=w, joint="curve"
    )
    d.ellipse((x + s * 0.1 - r, y - s * 0.17 - r, x + s * 0.1 + r, y - s * 0.17 + r), fill=col)
    d.line(
        [(x - s * 0.1, y), (x + s * 0.06, y + s * 0.17), (x + s * 0.2, y + s * 0.17)], fill=col, width=w, joint="curve"
    )
    d.rectangle((x + s * 0.2 - r, y + s * 0.17 - r, x + s * 0.2 + r, y + s * 0.17 + r), fill=col)


def tri(d, x, y, s, way, col):
    dx, dy = {"l": (-1, 0), "r": (1, 0), "d": (0, 1), "u": (0, -1)}[way]
    d.polygon([(x + dx * s / 2, y + dy * s / 2), (x - dx * s / 2 - dy * s / 2, y - dy * s / 2 + dx * s / 2),
               (x - dx * s / 2 + dy * s / 2, y - dy * s / 2 - dx * s / 2)], fill=col)  # fmt: skip


def signs(put):
    def one(name, w, h, fn, k=K):
        im, d, q = canvas(w, h, None, k)
        fn(im, d, q)
        put(name, done(im))

    def usbsign(col, ss):
        def fn(im, d, q):
            usb(d, (6.0 if ss else 3.2) * q, 1.5 * q, 5.6 * q, (*col, 255))
            if ss:
                write(im, "SS", 1.15 * q, 1.5 * q, 2.3 * q, col, "Lato:bold:italic")

        return fn

    one("usb", 6.4, 3, usbsign(PALE, False))
    one("ss", 9.2, 3, usbsign(PALE, True))

    def screen(im, d, q):
        c = (*PALE, 255)
        w = round(0.42 * q)
        d.rounded_rectangle((1.4 * q, 0.4 * q, 5.0 * q, 3.0 * q), 0.6 * q, outline=c, width=w)
        for x in (0.45, 5.95):
            d.line((x * q, 0.4 * q, x * q, 3.0 * q), fill=c, width=w)

    one("screen", 6.4, 3.4, screen)

    def power(im, d, q):
        c = (*PALE, 255)
        d.arc((0.3 * q, 0.5 * q, 2.7 * q, 2.9 * q), -60, 240, fill=c, width=round(0.32 * q))
        d.line((1.5 * q, 0.2 * q, 1.5 * q, 1.5 * q), fill=c, width=round(0.32 * q))

    one("power", 3, 3.1, power, 30)
    one("health", 3.4, 3, lambda im, d, q: d.line([(0.1 * q, 1.6 * q), (1.0 * q, 1.6 * q), (1.35 * q, 2.6 * q), (1.75 * q, 0.3 * q),
        (2.1 * q, 1.6 * q), (3.3 * q, 1.6 * q)], fill=(*PALE, 255), width=round(0.32 * q), joint="curve"), 30)  # fmt: skip
    one("lanw", 3.4, 2.6, lambda im, d, q: lan(d, 1.7 * q, 1.3 * q, 2.4 * q, (*PALE, 255)), 30)
    one("uidw", 4, 2, lambda im, d, q: write(im, "UID", 2 * q, 1.05 * q, 2.0 * q, PALE), 30)

    def tab(im, d, q):  # pull tab: two rules and an i in a ring, lying down as on the machine
        c = (*PALE, 255)
        for a, b in ((0.4, 9.4), (15.7, 24.6)):
            d.line((2 * q, a * q, 2 * q, b * q), fill=c, width=round(0.45 * q))
        d.ellipse((0.5 * q, 11.0 * q, 3.5 * q, 14.0 * q), outline=c, width=round(0.32 * q))
        d.line((1.35 * q, 12.5 * q, 2.1 * q, 12.5 * q), fill=c, width=round(0.5 * q))
        d.ellipse((2.35 * q, 12.25 * q, 2.85 * q, 12.75 * q), fill=c)

    one("tab", 4, 25, tab)
    for i in range(8):
        one(f"bay{i + 1}", 4.6, 2.8, lambda im, d, q, i=i: (write(im, str(i + 1), 1.4 * q, 1.45 * q, 2.7 * q, (150, 152, 156)),
            tri(d, 3.6 * q, 1.5 * q, 1.25 * q, "d", (150, 152, 156, 255))))  # fmt: skip

    def spring(im, d, q):  # what shows of a cage's contact springs between two carriers
        for i in range(12):
            d.rounded_rectangle(
                (0.16 * q, (0.6 + 5.6 * i) * q, 0.5 * q, (3.9 + 5.6 * i) * q), 0.1 * q, fill=(168, 164, 150, 215)
            )

    one("spring", 0.7, 68, spring, 14)

    def torx(im, d, q):
        c = 1.5 * q
        p = [
            (c + r * q * math.cos(math.radians(30 * i)), c + r * q * math.sin(math.radians(30 * i)))
            for i in range(12)
            for r in [1.35 if i % 2 else 0.85]
        ]
        d.polygon(p, fill=(44, 45, 48, 235))

    one("torx", 3, 3, torx)

    def cross(im, d, q):
        for a in (0.45, 1.45):
            d.rounded_rectangle((a * q if a > 1 else 0.2 * q, 0.2 * q if a > 1 else 1.12 * q, (1.9 if a > 1 else 2.8) * q,
                                 (2.8 if a > 1 else 1.88) * q), 0.3 * q, fill=(48, 47, 45, 235))  # fmt: skip

    one("cross", 3, 3, cross)

    def dimple(im, d, q):
        d.ellipse((0.1 * q, 0.1 * q, 3.9 * q, 3.9 * q), fill=(120, 124, 128, 120))
        d.ellipse((1.0 * q, 1.0 * q, 3.0 * q, 3.0 * q), fill=(28, 29, 31, 255))

    one("dimple", 4, 4, dimple)

    def rivet(im, d, q):
        for r, c in ((1.95, (108, 112, 116, 150)), (1.35, (190, 194, 198, 200)), (0.6, (92, 95, 99, 220))):
            d.ellipse(((2 - r) * q, (2 - r) * q, (2 + r) * q, (2 + r) * q), fill=c)

    one("rivet", 4, 4, rivet)
    # rear legends
    c = (*DARK, 255)

    def slot(n, up):
        def fn(im, d, q):
            write(im, str(n), 1.3 * q, 1.5 * q, 2.7 * q, DARK)
            if up:
                d.polygon([(2.7 * q, 1.6 * q), (4.0 * q, 0.75 * q), (3.9 * q, 2.1 * q), (3.35 * q, 1.75 * q)], fill=c)
            else:
                tri(d, 3.4 * q, 1.5 * q, 1.2 * q, "r", c)

        return fn

    for n in range(1, 7):
        one(f"slot{n}", 4.4, 3, slot(n, n in (1, 4)))

    def port(n, way):
        def fn(im, d, q):
            tri(d, 1.6 * q, 0.9 * q, 1.3 * q, way, c)
            lan(d, 1.6 * q, 3.7 * q, 2.0 * q, c)
            write(im, n, 1.6 * q, 6.9 * q, 2.9 * q, DARK)

        return fn

    one("net4", 3.2, 8.6, port("4", "r"))
    one("net1", 3.2, 8.6, port("1", "l"))
    one("net1r", 3.2, 8.6, port("1", "r"))

    def last(im, d, q):
        tri(d, 0.9 * q, 1.6 * q, 1.3 * q, "l", c)
        lan(d, 3.4 * q, 1.6 * q, 2.0 * q, c)
        write(im, "4", 6.3 * q, 1.6 * q, 2.9 * q, DARK)

    one("net4l", 7.6, 3.2, last)
    one(
        "ilo",
        6.4,
        3,
        lambda im, d, q: (tri(d, 0.8 * q, 1.5 * q, 1.2 * q, "l", c), write(im, "iLO", 3.9 * q, 1.5 * q, 2.7 * q, DARK)),
    )
    one("uid", 4.8, 2.6, lambda im, d, q: write(im, "UID", 2.4 * q, 1.3 * q, 2.5 * q, DARK))

    def serial(im, d, q):
        for i, k in enumerate("IOIOI"):
            x = (0.4 + 1.25 * i) * q
            if k == "I":
                d.line((x, 0.3 * q, x, 2.1 * q), fill=c, width=round(0.3 * q))
            else:
                d.ellipse((x - 0.75 * q, 0.42 * q, x + 0.75 * q, 1.98 * q), outline=c, width=round(0.28 * q))

    one("serial", 5.8, 2.4, serial)
    for n in ("PS1", "PS2"):
        one(
            n,
            6.6,
            2.8,
            lambda im, d, q, n=n: (
                write(im, n, 2.3 * q, 1.4 * q, 2.6 * q, DARK),
                tri(d, 5.6 * q, 1.4 * q, 1.3 * q, "d", c),
            ),
        )

    def top(im, d, q):  # stamped outline letters of the filler plate
        f = art.font("Lato:bold", 7.4 * q)
        for dz, c in ((0.28, (70, 72, 75, 255)), (0, (240, 241, 243, 255))):
            t = art.Image.new("RGBA", im.size, (0, 0, 0, 0))
            e = art.ImageDraw.Draw(t)
            e.text(
                (0.5 * q, (4.1 + dz) * q),
                "TOP",
                font=f,
                fill=c,
                anchor="lm",
                stroke_width=round(0.26 * q),
                stroke_fill=c,
            )
            e.text((0.5 * q, (4.1 + dz) * q), "TOP", font=f, fill=(0, 0, 0, 0), anchor="lm")
            e.polygon(
                [(20 * q, (6.8 + dz) * q), (23.2 * q, (1.3 + dz) * q), (26.4 * q, (6.8 + dz) * q)],
                outline=c,
                width=round(0.45 * q),
            )
            im.alpha_composite(t)

    one("top", 27, 8, top)

    def contacts(im, d, q):  # the eight wires of an RJ-45, slanting up from the floor
        for i in range(8):
            x = (0.9 + 1.02 * i) * q
            d.line((x, 0, x, 6 * q), fill=(188, 154, 88, 255), width=round(0.4 * q))

    one("wires", 8.9, 6, contacts)

    def optical(im, d, q):
        g = (168, 172, 178, 255)
        d.rounded_rectangle((1.6 * q, 0.3 * q, 10.6 * q, 5.6 * q), 1 * q, outline=g, width=round(0.35 * q))
        d.rounded_rectangle((0.5 * q, 1.3 * q, 9.4 * q, 6.5 * q), 1 * q, fill=g)
        write(im, "RW", 4.9 * q, 3.95 * q, 4.6 * q, (30, 32, 36), "Inter:semibold")
        write(im, "DVD+R DL", 4.9 * q, 7.4 * q, 1.35 * q, g[:3], SANSB)
        write(im, "DVD", 22.6 * q, 1.7 * q, 3.7 * q, g[:3], "Lato:black:italic", squeeze=1.2)
        d.ellipse((18.6 * q, 3.1 * q, 26.6 * q, 4.3 * q), fill=g)
        d.ellipse((21.4 * q, 3.45 * q, 23.8 * q, 3.95 * q), fill=(24, 25, 28, 255))
        for a, b, y in ((19.8, 25.4, 4.9), (20.2, 25.0, 6.0), (19.0, 26.2, 7.2)):
            d.rectangle((a * q, y * q, b * q, (y + 0.72) * q), fill=g)
        write(im, "COMPACT", 42.6 * q, 0.75 * q, 1.15 * q, g[:3], SANSB, squeeze=1.15)
        f = art.font("Inter:extrabold", 5.2 * q)
        d.text(
            (39.6 * q, 3.7 * q),
            "disc",
            font=f,
            anchor="mm",
            fill=(0, 0, 0, 0),
            stroke_width=round(0.36 * q),
            stroke_fill=g,
        )
        d.text((39.6 * q, 3.7 * q), "disc", font=f, anchor="mm", fill=(24, 25, 28, 255))
        d.rounded_rectangle((34.0 * q, 6.4 * q, 45.2 * q, 7.9 * q), 0.4 * q, outline=g, width=round(0.2 * q))
        write(im, "ReWritable", 39.6 * q, 7.15 * q, 1.4 * q, g[:3], SANSB, squeeze=1.25)

    one("optical", 46, 8.2, optical, 18)
    one("mdisc", 7, 7.8, lambda im, d, q: (write(im, "M", 3.5 * q, 2.7 * q, 5.8 * q, PALE, "P052"),
        write(im, "DISC", 3.5 * q, 6.6 * q, 2.3 * q, PALE, "Lato")), 18)  # fmt: skip

    def latch(im, d, q):  # lock signs and the two warning triangles on the cover latch
        g = (206, 208, 210, 255)
        for x, y, shut in ((3.2, 9.6, False), (12.4, 2.6, True)):
            d.rectangle((x * q, y * q, (x + 3) * q, (y + 2.2) * q), fill=g)
            o = 0 if shut else 1.5
            d.arc(
                ((x + 0.4 + o) * q, (y - 1.9) * q, (x + 2.6 + o) * q, (y + 1.6) * q),
                180,
                360,
                fill=g,
                width=round(0.45 * q),
            )
        d.arc((6.0 * q, 4.4 * q, 17 * q, 15.4 * q), 195, 262, fill=g, width=round(0.5 * q))
        for y, s in ((22, "!"), (31.5, "z")):
            d.polygon(
                [(5.6 * q, (y + 6.4) * q), (14.4 * q, (y + 6.4) * q), (10 * q, (y - 1.2) * q)],
                outline=g,
                width=round(0.5 * q),
            )
            if s == "!":
                write(im, "!", 10 * q, (y + 3.6) * q, 5 * q, g[:3], SANSB)
            else:
                d.line(
                    [
                        (10.8 * q, (y + 1.2) * q),
                        (9.2 * q, (y + 3.6) * q),
                        (10.8 * q, (y + 3.6) * q),
                        (9.4 * q, (y + 5.8) * q),
                    ],
                    fill=g,
                    width=round(0.5 * q),
                )

    one("latch", 20, 39, latch, 12)


# --- the opaque sheet ----------------------------------------------------------------------------------------


def badge():
    """15.1 x 27.8 mm: HP mark over the three lines, on the satin plate."""
    im, d, q = canvas(15.1, 27.8, (168, 167, 166))
    d.rounded_rectangle(
        (0.15 * q, 0.15 * q, 14.95 * q, 27.65 * q),
        1.5 * q,
        fill=(181, 180, 179),
        outline=(118, 117, 118),
        width=round(0.25 * q),
    )
    lg = hp_mark(round(9.0 * q), (40, 41, 46))
    im.alpha_composite(lg, (round(3.05 * q), round(3.4 * q)))
    for i, s in enumerate(("ProLiant", "DL380", "Gen9")):
        write(im, s, 7.55 * q, (17.6 + 3.45 * i) * q, 3.05 * q, (44, 45, 50), GEO)
        d.text(
            (7.55 * q, (17.6 + 3.45 * i) * q),
            s,
            font=art.font(GEO, 3.05 * q),
            fill=(44, 45, 50, 255),
            anchor="mm",
            stroke_width=round(0.05 * q),
            stroke_fill=(44, 45, 50, 255),
        )
    return done(im)


def xeon():
    """Intel's Xeon sticker of 2013, 10 x 14 mm, drawn freehand from the front photos."""
    im, d, q = canvas(10, 14, (0, 113, 190), 24)
    for i, c in enumerate(
        ((170, 150, 60), (190, 120, 60), (120, 160, 80), (200, 180, 90), (150, 90, 60), (110, 150, 120))
    ):
        d.rectangle((i * 1.7 * q, 0, (i + 1) * 1.7 * q, 1.7 * q), fill=(*c, 255))
    w = (244, 247, 250)
    d.ellipse((1.5 * q, 2.6 * q, 8.6 * q, 7.6 * q), outline=(*w, 255), width=round(0.36 * q))
    d.rectangle((5.6 * q, 2.3 * q, 7.0 * q, 3.2 * q), fill=(0, 113, 190, 255))
    write(im, "intel", 5.0 * q, 5.0 * q, 3.2 * q, w, "Lato:bold")
    write(im, "inside", 5.2 * q, 8.9 * q, 1.7 * q, (210, 226, 240), "Lato")
    write(im, "XEON", 5.0 * q, 11.8 * q, 2.0 * q, w, "Lato:bold", squeeze=1.1)
    return done(im)


def carrier_label():
    """Label face of a hot-plug drive carrier (11.4 x 9 mm), read with the carrier lying on its side."""
    im, d, q = canvas(9.0, 11.4, (24, 25, 28), 24)
    w = (226, 228, 230)
    for i, (s, z) in enumerate((("15K", 2.1), ("SAS", 2.1), ("146 GB", 1.9), ("653950", 1.75))):
        write(im, s, 4.5 * q, (1.5 + (0, 3.0, 5.2, 8.6)[i]) * q, z * q * 1.12, w, GEOB, squeeze=0.95)
    for y in (3.0, 8.35):
        d.line((0.4 * q, y * q, 8.6 * q, y * q), fill=(*w, 255), width=round(0.16 * q))
    return done(im).rotate(-90, expand=True)


def ring(lit=True):
    """Status ring of a carrier: four dark sectors round three green bars."""
    im, d, q = canvas(10, 10, (24, 25, 28), 24)
    d.ellipse((0.1 * q, 0.1 * q, 9.9 * q, 9.9 * q), fill=(26, 27, 29, 255))
    d.ellipse((0.35 * q, 0.35 * q, 9.65 * q, 9.65 * q), fill=(30, 31, 34, 255))
    for a in range(4):
        d.arc(
            (1.1 * q, 1.1 * q, 8.9 * q, 8.9 * q), 90 * a + 7, 90 * a + 83, fill=(54, 56, 60, 255), width=round(0.95 * q)
        )
    d.ellipse((2.6 * q, 2.6 * q, 7.4 * q, 7.4 * q), fill=(24, 25, 27, 255))
    for i in range(3):
        x = 3.75 + i * 1.05
        c = (128, 236, 70, 255) if lit else (74, 78, 74, 255)
        d.arc((x * q, 3.5 * q, (x + 2.6) * q, 6.5 * q), 140, 220, fill=c, width=round(0.5 * q))
    return done(im)


def warnings(put):
    y, k = (240, 200, 20), (28, 28, 30)
    im, d, q = canvas(62, 22, y, 14)
    d.rounded_rectangle((1.2 * q, 6.6 * q, 60.8 * q, 20.8 * q), 0.4 * q, fill=(*k, 255))
    d.rectangle((1.8 * q, 7.2 * q, 18.4 * q, 20.2 * q), fill=(236, 236, 232, 255))
    write(im, "WARNING:", 33.5 * q, 3.6 * q, 5.0 * q, k, GEOB)
    d.polygon([(15 * q, 5.6 * q), (19.6 * q, 5.6 * q), (17.3 * q, 1.5 * q)], outline=(*k, 255), width=round(0.4 * q))
    for s in (-1, 1):  # two people with a load between them
        x = 10.1 + s * 6
        d.ellipse(((x - 0.9) * q, 8.0 * q, (x + 0.9) * q, 9.8 * q), fill=(*k, 255))
        d.line(
            [
                (x * q, 10 * q),
                ((x + s * 0.7) * q, 14.8 * q),
                ((x - s * 1.2) * q, 16.6 * q),
                ((x + s * 0.3) * q, 19.4 * q),
            ],
            fill=(*k, 255),
            width=round(1.4 * q),
            joint="curve",
        )
        d.line(
            [(x * q, 11 * q), ((x - s * 1.4) * q, 13.4 * q), ((x - s * 3) * q, 13.4 * q)],
            fill=(*k, 255),
            width=round(0.8 * q),
        )
    d.rectangle((6.9 * q, 12.2 * q, 13.3 * q, 14.6 * q), outline=(*k, 255), width=round(0.35 * q))
    for i, s in enumerate(("Weight", "Minimum - 50 lbs (23 kg)", "Maximum - 80 lbs (37 kg)")):
        write(im, s, 20 * q, (9.4 + 4.3 * i) * q, 3.15 * q, (240, 240, 238), GEOB, "lm")
    put("weight", done(im))
    im, d, q = canvas(45, 20, y, 14)
    d.rectangle((1.2 * q, 6.4 * q, 43.8 * q, 18.8 * q), fill=(*k, 255))
    d.rectangle((1.2 * q, 6.4 * q, 15 * q, 18.8 * q), fill=(*y, 255))
    d.polygon([(2.4 * q, 18 * q), (13.8 * q, 18 * q), (8.1 * q, 7.6 * q)], outline=(*k, 255), width=round(0.8 * q))
    for x in (6.2, 8.1, 10):
        d.line(
            [(x * q, 16.4 * q), ((x - 0.6) * q, 14.8 * q), ((x + 0.5) * q, 13.4 * q), (x * q, 12.2 * q)],
            fill=(*k, 255),
            width=round(0.5 * q),
            joint="curve",
        )
    write(im, "WARNING:", 24 * q, 3.5 * q, 4.6 * q, k, GEOB)
    write(im, "Hot Surface", 29.4 * q, 12.6 * q, 4.0 * q, (240, 240, 238), GEOB)
    put("hot", done(im))


def rating():
    """Regulatory label of the side wall: real layout and wording of the English part, no serial or product number."""
    im, d, q = canvas(105, 44, (214, 214, 210), 9, 2)
    t = (52, 52, 54)
    im.alpha_composite(hp_mark(round(6 * q), t), (round(2 * q), round(1.6 * q)))
    rows = ("Hewlett-Packard Company", "REGULATORY MODEL NUMBER: HSTNS-2145", "ProLiant DL380 Gen9   Server", "CAN ICES-3(A)/NMB-3(A)",
            "Connect only to grounded outlet.", "INPUT:  50/60Hz  100-120/200-240V~", "Apparaten skall anslutas till jordat uttag.",
            "Laite on liitettava suojakoskettimilla varustettuun pistorasiaan.", "This device complies with Part 15 of the FCC Rules.")  # fmt: skip
    for i, s in enumerate(rows):
        write(
            im,
            s,
            (10 if i < 2 else 2) * q,
            (3 + 2.75 * i) * q,
            (2.4 if i == 0 else 1.85) * q,
            t,
            "Lato:bold" if i == 0 else "Lato:medium",
            "lm",
        )
    for i in range(7):  # approval marks as plain roundels and frames
        x = 4 + i * 8.4
        (d.ellipse if i % 2 else d.rectangle)(
            (x * q, 30 * q, (x + 5) * q, 35 * q), outline=(*t, 255), width=round(0.45 * q)
        )
    write(im, "CE", 69 * q, 32.4 * q, 6 * q, t, "Lato", squeeze=1.2)
    d.rectangle((66 * q, 2 * q, 103 * q, 15 * q), outline=(*t, 255), width=round(0.3 * q))
    d.rectangle((66 * q, 17 * q, 103 * q, 28 * q), outline=(*t, 255), width=round(0.3 * q))
    for a, b, n in ((3, 15, 6), (18, 28, 4)):
        for i in range(n):
            yy = a + 1 + (b - a) * i / n
            d.line((68 * q, yy * q, (100 - 7 * (i % 3)) * q, yy * q), fill=(*t, 255), width=round(0.5 * q))
    return done(im, 2)


def faces(put):
    """Mating faces of the connectors."""

    def vga(k=26):
        im = art.Image.new("RGB", (round(17.3 * k), round(8.7 * k)), (26, 84, 200))
        d = art.ImageDraw.Draw(im)
        for r, (z, off, n) in enumerate(((2.0, 0, 5), (0, 1.1, 5), (-2.0, 0, 5))):
            for i in range(n):
                x = (8.65 + (i - 2) * 2.29 + (off if r == 1 else 0) - 0.4) * k
                y = (4.35 - z) * k
                d.ellipse((x - 0.62 * k, y - 0.62 * k, x + 0.62 * k, y + 0.62 * k), fill=(60, 116, 220))
                d.ellipse((x - 0.5 * k, y - 0.5 * k, x + 0.5 * k, y + 0.5 * k), fill=(8, 14, 40))
        return im

    put("vga", vga())
    im, d, q = canvas(20.6, 20.6, (30, 31, 34), 14)  # fan hub of the 500 W supply
    d.pieslice((0, 0, 20.6 * q, 20.6 * q), 180, 360, fill=(32, 148, 206, 255))
    d.ellipse((0.1 * q, 0.1 * q, 20.5 * q, 20.5 * q), outline=(205, 208, 212, 255), width=round(0.45 * q))
    write(im, "500W", 10.3 * q, 5.7 * q, 4.9 * q, (24, 30, 40), "Lato:bold")
    write(im, "94%", 10.3 * q, 15.6 * q, 4.0 * q, (60, 170, 225), GEOB)
    put("hub", done(im))
    im, d, q = canvas(14, 14, (12, 12, 13), 12)  # what one makes out of the slots beside a carrier's neck
    for i in range(3):
        for j in range(5):
            x, z = 2.4 + i * 4.6 + (j % 2) * 2.3, 1.4 + j * 2.8
            d.polygon([(x * q + 1.15 * q * math.cos(math.radians(60 * n)), z * q + 1.15 * q * math.sin(math.radians(60 * n))) for n in range(6)],
                      outline=(66, 66, 69, 255), width=round(0.32 * q))  # fmt: skip
    put("weave", done(im))


def artwork(a, more=()):
    """`more`: functions (put, dec) that add their prints, see dl380g9_art_desk."""
    out, sheets = (
        {},
        {
            "dl_decals": ({}, art.Atlas(2048, 2048, pad=5)),
            "dl_print": ({}, art.Atlas(2048, 1536, bg=(30, 31, 33, 255), pad=5)),
        },
    )
    dec, put = (sheets[n][0].__setitem__ for n in ("dl_decals", "dl_print"))
    put("rating", rating())
    put("badge", badge())
    put("xeon", xeon())
    put("carrier", carrier_label())
    put("ring", ring())
    warnings(put)
    faces(put)
    signs(dec)
    for fn in more:
        fn(put, dec)
    for n, c in SWATCH.items():
        put("sw_" + n, art.Image.new("RGB", (14, 14), c))
    for name, (pics, at) in sheets.items():
        for n in sorted(pics, key=lambda n: -pics[n].height):  # the atlas fills shelves: tall ones first
            out[n] = (at.add(pics[n].convert("RGBA")), pics[n].width / pics[n].height)
        (at.im if name == "dl_decals" else at.im.convert("RGB")).save(f"{a}/{name}.png")
    return out


__all__ = ["artwork"]
