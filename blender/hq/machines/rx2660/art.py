"""Printed matter of the HP Integrity rx2660, all drawn: nothing is a photo. `rx_decals` is see-through ink, `rx_print` the opaque sheet with
labels, connector faces and plain colours. HP set the legends in Futura."""

import math

import art

from machines.dc5800.art import badge
from machines.dl380g9.art import canvas, done, lan, tri, usb, write
from machines.rx2660.art_label import label

FB, FM = "Futura:bold", "Futura:medium"
PALE, INK, FILM = (196, 196, 188), (36, 36, 38), (38, 35, 34)
PANEL, FRAME = (58, 60, 63), (150, 158, 160)
SWATCH = {
    "ink": INK, "black": (22, 23, 25), "shadow": (9, 9, 10), "gold": (196, 160, 82), "tongue": (30, 31, 34), "white": (222, 223, 222), "maroon": (88, 28, 40),
    "off": (112, 114, 110), "offdark": (52, 50, 46), "led": (124, 128, 120), "torx": (46, 46, 50), "green": (52, 82, 60), "yellow": (222, 190, 40), "grey": (104, 106, 104), "blue": (70, 110, 180),
}  # fmt: skip


def line(d, q, pts, col, w):
    d.line([(x * q, y * q) for x, y in pts], fill=(*col, 255), width=max(1, round(w * q)), joint="curve")


def screen_sign(d, q, x, y, s, col):
    d.rounded_rectangle(
        ((x - s * 0.55) * q, (y - s * 0.42) * q, (x + s * 0.55) * q, (y + s * 0.42) * q),
        0.12 * s * q,
        outline=(*col, 255),
        width=round(0.09 * s * q),
    )
    d.rounded_rectangle(
        ((x - s * 0.27) * q, (y - s * 0.17) * q, (x + s * 0.27) * q, (y + s * 0.17) * q),
        0.06 * s * q,
        outline=(*col, 255),
        width=round(0.08 * s * q),
    )


def serial_sign(d, q, x, y, s, col):
    for i, k in enumerate("IOIOI"):
        c = x + 0.62 * s * i
        if k == "I":
            line(d, q, [(c, y - s / 2), (c, y + s / 2)], col, 0.13 * s)
        else:
            d.ellipse(
                ((c - 0.42 * s) * q, (y - 0.5 * s) * q, (c + 0.42 * s) * q, (y + 0.5 * s) * q),
                outline=(*col, 255),
                width=round(0.12 * s * q),
            )


def perf(w, h, step=6.0, size=2.6, k=8):
    """A field of punched hexagons in staggered columns, dark, with the lit lower edge of each hole."""
    im, d, q = canvas(w, h, None, k)
    n = 0
    x = size
    while x < w - size:
        y = size + (step / 2 if n % 2 else 0)
        while y < h - size:
            for dy, c in ((0.35, (196, 200, 200, 255)), (0, (20, 20, 22, 255))):
                d.polygon(
                    [
                        (
                            (x + size * math.cos(math.radians(60 * i))) * q,
                            (y + dy + size * math.sin(math.radians(60 * i))) * q,
                        )
                        for i in range(6)
                    ],
                    fill=c,
                )
            y += step
        x += step * 0.88
        n += 1
    return done(im)


def signs(put):
    put("perf", perf(116, 126))
    put("vent", perf(156, 24))

    def one(name, w, h, fn, k=20):
        im, d, q = canvas(w, h, None, k)
        fn(im, d, q)
        put(name, done(im))

    def name(im, d, q):
        write(im, "HP Integrity", 7.5 * q, 1.9 * q, 2.85 * q, PALE, FM)
        write(im, "rx2660", 7.5 * q, 5.3 * q, 2.85 * q, PALE, FM)

    one("name", 15, 7.4, name, 44)
    for i in range(8):
        one(f"bay{i + 1}", 2.4, 3, lambda im, d, q, i=i: write(im, str(i + 1), 1.2 * q, 1.5 * q, 3.0 * q, PALE, FM), 30)
    one("uid", 4, 1.8, lambda im, d, q: write(im, "UID", 2 * q, 0.9 * q, 1.75 * q, PALE, FB), 34)
    one(
        "beat",
        4,
        2,
        lambda im, d, q: line(
            d, q, [(0.2, 1.2), (1.0, 1.2), (1.4, 1.9), (1.9, 0.2), (2.4, 1.6), (2.7, 1.2), (3.8, 1.2)], PALE, 0.24
        ),
        34,
    )

    def inside(im, d, q):  # a case with a cross: health of what is in it
        d.rectangle((0.2 * q, 0.2 * q, 3.2 * q, 3.2 * q), outline=(*PALE, 255), width=round(0.3 * q))
        line(d, q, [(0.9, 1.7), (2.5, 1.7)], PALE, 0.42)
        line(d, q, [(1.7, 0.9), (1.7, 2.5)], PALE, 0.42)

    one("inside", 3.4, 3.4, inside, 34)

    def outside(im, d, q):  # the same with its cords: health of what is plugged in
        d.rectangle((0.8 * q, 0.2 * q, 3.4 * q, 2.0 * q), outline=(*PALE, 255), width=round(0.28 * q))
        line(d, q, [(0.2, 2.6), (4.0, 2.6)], PALE, 0.28)
        line(d, q, [(2.1, 2.0), (2.1, 2.6)], PALE, 0.28)

    one("outside", 4.2, 3, outside, 34)
    one("net", 3.6, 2.4, lambda im, d, q: lan(d, 1.8 * q, 1.2 * q, 2.4 * q, (*PALE, 255)), 34)
    one("usb", 6, 2.6, lambda im, d, q: usb(d, 3 * q, 1.3 * q, 5.4 * q, (*PALE, 255)), 30)
    one("screen", 3.6, 2.8, lambda im, d, q: screen_sign(d, q, 1.8, 1.4, 3.0, PALE), 30)
    one(
        "eject",
        2.6,
        2.0,
        lambda im, d, q: (
            tri(d, 1.3 * q, 0.7 * q, 1.5 * q, "u", (*PALE, 255)),
            line(d, q, [(0.5, 1.7), (2.1, 1.7)], PALE, 0.3),
        ),
        30,
    )

    def power(im, d, q):
        d.arc((0.6 * q, 0.9 * q, 5.4 * q, 5.7 * q), -58, 238, fill=(*PALE, 255), width=round(0.42 * q))
        line(d, q, [(3, 0.4), (3, 3.2)], PALE, 0.42)

    one("power", 6, 6, power, 24)

    def dvd(im, d, q):
        g = (120, 112, 70)
        write(im, "DVD", 5.5 * q, 1.8 * q, 3.6 * q, g, "Lato:black:italic", squeeze=1.35)
        d.ellipse((0.8 * q, 3.5 * q, 10.2 * q, 4.7 * q), fill=(*g, 255))
        d.ellipse((4.4 * q, 3.8 * q, 6.6 * q, 4.35 * q), fill=(24, 25, 28, 255))
        write(im, "ROM", 5.5 * q, 5.6 * q, 1.4 * q, g, "Lato:bold", squeeze=1.3)

    one("dvd", 11, 6.4, dvd, 24)

    def chevrons(im, d, q):  # pressed into the latch of the cover: push this way
        for i in range(3):
            y = 5 + 6 * i
            for dy, c in ((0.7, (170, 172, 170)), (0, (40, 40, 42))):
                line(d, q, [(2, y + 3.6 + dy), (8, y + dy), (14, y + 3.6 + dy)], c, 0.8)

    one("chevrons", 16, 24, chevrons, 12)

    def torx(im, d, q):
        c = 1.5 * q
        d.polygon(
            [
                (
                    c + (1.35 if i % 2 else 0.85) * q * math.cos(math.radians(30 * i)),
                    c + (1.35 if i % 2 else 0.85) * q * math.sin(math.radians(30 * i)),
                )
                for i in range(12)
            ],
            fill=(44, 45, 48, 235),
        )

    one("torx", 3, 3, torx)

    def cross(im, d, q):
        for a, b in ((1.3, 0.32), (0.32, 1.3)):
            d.rounded_rectangle(
                ((1.5 - a) * q, (1.5 - b) * q, (1.5 + a) * q, (1.5 + b) * q), 0.2 * q, fill=(44, 43, 42, 240)
            )

    one("cross", 3, 3, cross)

    def dimple(im, d, q):
        d.ellipse((0.1 * q, 0.1 * q, 3.9 * q, 3.9 * q), fill=(120, 124, 128, 120))
        d.ellipse((1.0 * q, 1.0 * q, 3.0 * q, 3.0 * q), fill=(52, 53, 55, 255))

    one("dimple", 4, 4, dimple)

    def contacts(im, d, q):
        for i in range(8):
            x = 0.9 + 1.02 * i
            line(d, q, [(x, 0), (x, 6)], (188, 154, 88), 0.4)

    one("wires", 8.9, 6, contacts)


# --- the opaque sheet ----------------------------------------------------------------------------------------


def itanium():
    """Intel's Itanium 2 sticker of 2006, 11 x 14 mm: pale oval over the dark foot with the name."""
    im, d, q = canvas(11, 14, (70, 68, 62), 26)
    w, blue = (226, 230, 236), (60, 84, 140)
    d.rounded_rectangle((0, 0, 11 * q, 14 * q), 1.2 * q, fill=(92, 72, 74, 255))
    d.ellipse((0.3 * q, 0.4 * q, 10.7 * q, 8.6 * q), fill=(*w, 255))
    d.arc((1.0 * q, 1.0 * q, 10.0 * q, 8.0 * q), 40, 330, fill=(*blue, 255), width=round(0.45 * q))
    write(im, "intel", 5.5 * q, 4.5 * q, 3.4 * q, blue, "Lucida Grande")
    write(im, "Itanium 2", 5.5 * q, 10.3 * q, 2.1 * q, w, "Lucida Grande")
    write(im, "inside", 6.8 * q, 12.6 * q, 1.7 * q, w, "Lucida Grande")
    return done(im)


PX, PZ = (6.4, 56.4), (25.4, 82.6)  # diagnostic panel on the front


def fan_sign(d, q, x, y):
    for a in range(4):
        t = math.radians(45 + 90 * a)
        cx, cy = x + 0.72 * math.cos(t), y + 0.72 * math.sin(t)
        d.ellipse(((cx - 0.62) * q, (cy - 0.62) * q, (cx + 0.62) * q, (cy + 0.62) * q), fill=(168, 172, 172, 255))


def panel():
    """The diagnostic panel: frames, legends and dark lamp windows; positions in mm from the squared-up front photo."""
    w, h = PX[1] - PX[0], PZ[1] - PZ[0]
    im, d, q = canvas(w, h, PANEL, 16)

    def box(x0, x1, z0, z1, fill=(30, 32, 35)):
        d.rounded_rectangle(
            ((x0 - PX[0]) * q, (PZ[1] - z1) * q, (x1 - PX[0]) * q, (PZ[1] - z0) * q),
            0.4 * q,
            fill=(*fill, 255) if fill else None,
            outline=(*FRAME, 255),
            width=round(0.3 * q),
        )

    def lamp(x, z):
        d.rectangle(
            ((x - 0.7 - PX[0]) * q, (PZ[1] - z - 0.7) * q, (x + 0.7 - PX[0]) * q, (PZ[1] - z + 0.7) * q),
            fill=(74, 66, 50, 255),
            outline=(18, 18, 20, 255),
            width=round(0.12 * q),
        )

    def marks(at):
        for x, z in at:
            d.rectangle(
                ((x - 0.5 - PX[0]) * q, (PZ[1] - z - 0.45) * q, (x + 0.5 - PX[0]) * q, (PZ[1] - z + 0.45) * q),
                fill=(118, 122, 122, 255),
            )

    def say(s, x, z, size):
        t = art.text(s, FB, size * q, (164, 168, 168), 2)
        im.alpha_composite(t, (round((x - PX[0]) * q - t.width / 2), round((PZ[1] - z) * q - t.height / 2)))

    d.rounded_rectangle(
        (0.5 * q, 0.5 * q, (w - 0.5) * q, (h - 0.5) * q), 0.8 * q, outline=(86, 88, 90, 255), width=round(0.25 * q)
    )
    for x0, x1 in ((9.5, 18.5), (20.3, 29.0)):
        c = (x0 + x1) / 2
        box(x0, x1, 64.3, 79.6)
        lamp(c, 78.2)
        fan_sign(d, q, c + 0.2 - PX[0], PZ[1] - 74.6)
        say("POWER", c, 70.0, 1.75)
        say("SUPPLY", c, 67.3, 1.75)
    box(31.0, 37.2, 64.3, 79.6)
    lamp(34.1, 78.0)
    marks([(34.1, 75.0 - 2.5 * i) for i in range(3)])  # words the photo does not resolve stay plain marks
    box(39.4, 53.2, 58.6, 79.8)
    lamp(41.4, 77.6)
    say("I/O RISER", 47.8, 77.6, 1.75)
    for i in range(3):
        x = 45.4 + 2.15 * i
        box(x, x + 1.3, 61.6, 72.0, (96, 96, 90))
        say(str(i + 1), x + 0.65, 74.0, 1.6)
    marks([(42.4, 64.6 + 1.5 * i) for i in range(4)])
    say("DIMMS", 13.8, 62.4, 1.8)
    for i in range(8):
        x, z = (10.6 + 2.0 * i, 45.4) if i < 4 else (18.9 + 2.0 * (i - 4), 48.8)
        box(x, x + 1.35, z, z + 10.2, (88, 88, 84))
    box(31.0, 34.0, 46.4, 62.4)
    box(34.0, 37.2, 46.4, 62.4)
    marks([(x, 53.6 + 1.3 * i) for x in (32.5, 35.6) for i in range(5)])
    lamp(32.5, 48.0)
    lamp(35.6, 48.0)
    for x0 in (23.0, 30.1):
        box(x0, x0 + 7.1, 38.2, 45.0)
        say("PROC", x0 + 3.6, 43.6, 1.5)
        lamp(x0 + 1.8, 40.4)
        c = ((x0 + 5.0 - PX[0]) * q, (PZ[1] - 40.4) * q)
        d.ellipse(
            (c[0] - 1.3 * q, c[1] - 1.3 * q, c[0] + 1.3 * q, c[1] + 1.3 * q),
            outline=(200, 202, 200, 255),
            width=round(0.65 * q),
        )
    for x0, z1, n in ((8.6, 36.6, 4), (39.2, 56.2, 2)):
        for i in range(n):
            for j in range(2):
                x, z = x0 + 7.15 * i, z1 - 4.5 * (j + 1)
                box(x, x + 7.15, z, z + 4.5)
                lamp(x + 1.9, z + 2.25)
                fan_sign(d, q, x + 5.0 - PX[0], PZ[1] - z - 2.25)
    return done(im)


def disk_label():
    """Label plate of the 72 GB SAS carrier, 13.6 x 13.4 mm, as it reads with the carrier upright: text runs up."""
    im, d, q = canvas(13.4, 13.6, (24, 24, 27), 26)
    d.rectangle((0.6 * q, 0.7 * q, 12.8 * q, 3.7 * q), fill=(232, 232, 236, 255))
    d.rectangle((0.6 * q, 3.7 * q, 12.8 * q, 6.9 * q), fill=(76, 60, 142, 255))
    write(im, "1 port 10k", 6.7 * q, 2.2 * q, 2.3 * q, (30, 30, 34), FM)
    write(im, "serial scsi", 6.7 * q, 5.2 * q, 2.4 * q, (232, 230, 240), FM)
    write(im, "72 GB", 6.7 * q, 8.9 * q, 3.0 * q, (230, 230, 232), FM)
    write(im, "376597-001", 6.7 * q, 12.0 * q, 1.5 * q, (180, 180, 184), FM)
    return done(im).rotate(90, expand=True)


def slab123():
    """Black label beside the I/O slots, 18 x 52 mm: slot numbers and the white address sticker (no real address on it)."""
    im, d, q = canvas(18, 52, FILM, 15)
    for n, y in (("1", 5.2), ("2", 24.4), ("3", 43.0)):
        write(im, n, 3.6 * q, y * q, 5.4 * q, (236, 236, 236), FB)
    pic, e, p = canvas(49, 10, (228, 228, 224), 15)
    write(pic, "MP MAC ADDRESS", 9.2 * p, 1.9 * p, 1.9 * p, INK, "Lato:bold")
    write(pic, "00000000", 38 * p, 1.9 * p, 1.9 * p, INK, "Lato:bold")
    x = 1.6
    for i in range(62):  # bars that code nothing
        w = 0.25 + 0.22 * ((i * 7) % 3)
        e.rectangle((x * p, 3.6 * p, (x + w) * p, 8.8 * p), fill=(*INK, 255))
        x += w + 0.26 + 0.12 * ((i * 5) % 3)
        if x > 47:
            break
    im.paste(pic.rotate(90, expand=True), (round(7.0 * q), round(1.5 * q)))
    return done(im)


def slab_power():
    """Black label between card slot and supplies, 13.4 x 42 mm."""
    im, d, q = canvas(13.4, 42, FILM, 18)
    w = (236, 236, 236)
    rows = (
        ("System", 2.4, 2.1),
        ("Input Power", 4.9, 2.0),
        ("100-127 V", 15.6, 2.1),
        ("10 A", 18.1, 2.1),
        ("200-240 V", 21.0, 2.1),
        ("7 A", 23.5, 2.1),
        ("50/60Hz", 26.2, 2.1),
    )
    for s, y, z in rows:
        write(im, s, 6.7 * q, y * q, z * q, w, FB)
    write(im, "\u8f93\u5165\u529f\u7387", 6.7 * q, 9.9 * q, 2.5 * q, w, "Hiragino Sans GB:bold")
    write(im, "2", 3.3 * q, 36.0 * q, 6.4 * q, w, FB)
    write(im, "1", 10.0 * q, 36.0 * q, 6.4 * q, w, FB)
    line(d, q, [(6.7, 41.4), (6.7, 33.2), (4.6, 31.0), (0.8, 31.0)], w, 0.4)
    line(d, q, [(6.7, 33.2), (8.8, 31.0), (12.6, 31.0)], w, 0.4)
    return done(im)


FILM_U = (-68.0, 212.0)  # the printed band under the sockets, from behind


def bands():
    """The black band along the foot of the rear wall, 280 x 8 mm, in two pictures; u is measured from behind."""
    k, h, w = 12, 8.0, (232, 230, 224)
    im, d, q = canvas(FILM_U[1] - FILM_U[0], h, FILM, k, 2)

    def say(s, u, y, size=3.5, anchor="mm"):
        write(im, s, (u - FILM_U[0]) * q, y * q, size * q, w, FM, anchor)

    def at(u):
        return u - FILM_U[0]

    say("2", -64.4, 1.9, 2.7)
    say("1", -64.4, 5.7, 2.7)
    line(d, q, [(at(-62.6), 0.4), (at(-62.6), 3.0), (at(-63.6), 3.9), (at(-66.6), 3.9)], w, 0.3)
    line(d, q, [(at(-62.6), 7.6), (at(-62.6), 4.8), (at(-63.6), 3.9)], w, 0.3)
    for u in (-57.4, -52.0):
        c = (*w, 255)
        d.rectangle((at(u - 1.5) * q, 1.0 * q, at(u + 1.5) * q, 3.4 * q), outline=c, width=round(0.35 * q))
        line(d, q, [(at(u), 3.4), (at(u), 5.0)], w, 0.35)
    line(d, q, [(at(-60.0), 5.0), (at(-49.4), 5.0)], w, 0.35)
    say("Gb", -45.6, 4.0, 3.6)
    say("Auxiliary", 24.2, 4.2)
    serial_sign(d, q, at(33.6), 4.2, 2.6, w)
    say("VGA", 70.6, 4.0)
    screen_sign(d, q, at(77.8), 4.0, 3.8, w)
    say("USB", 94.4, 4.0)
    usb(d, at(118.4) * q, 4.0 * q, 6.2 * q, (*w, 255))
    say("Console", 136.0, 4.0)
    serial_sign(d, q, at(144.4), 4.0, 2.6, w)
    say("MP LAN", 168.6, 4.0)
    line(d, q, [(at(176.6), 4.0), (at(189.0), 4.0)], w, 0.22)
    for i in (0, 1.6):
        line(d, q, [(at(191.2 + i), 5.6), (at(193.0 + i), 2.4)], w, 0.4)
    say("UID", 203.4, 4.0)
    im = done(im, 2)
    half = im.width // 2
    return im.crop((0, 0, half, im.height)), im.crop((half, 0, im.width, im.height))


def warning(w, h):
    im, d, q = canvas(w, h, (226, 196, 40), 20)
    d.polygon(
        [(0.3 * q, (h - 0.3) * q), ((w - 0.3) * q, (h - 0.3) * q), (w / 2 * q, 0.3 * q)],
        outline=(*INK, 255),
        width=round(0.35 * q),
    )
    for x in (-0.8, 0, 0.8):
        line(d, q, [(w / 2 + x, h - 1.0), (w / 2 + x - 0.3, h - 1.8), (w / 2 + x + 0.3, h - 2.6)], INK, 0.25)
    return done(im)


def vga_face():
    """High-density 15-way face: three rows of five holes in blue."""
    k = 26
    im = art.Image.new("RGB", (round(17.3 * k), round(8.7 * k)), (40, 62, 150))
    d = art.ImageDraw.Draw(im)
    for r, z in enumerate((2.0, 0, -2.0)):
        for i in range(5):
            x, y = (8.65 + (i - 2) * 2.29 + (1.1 if r == 1 else 0) - 0.4) * k, (4.35 - z) * k
            for g, c in ((0.62, (78, 100, 190)), (0.5, (10, 14, 40))):
                d.ellipse((x - g * k, y - g * k, x + g * k, y + g * k), fill=c)
    return im


def artwork(a):
    out = {}
    sheets = {
        "rx_decals": ({}, art.Atlas(2048, 2048, pad=5)),
        "rx_print": ({}, art.Atlas(2048, 2560, bg=(38, 38, 40, 255), pad=5)),
    }
    dec, put = (sheets[n][0].__setitem__ for n in ("rx_decals", "rx_print"))
    signs(dec)
    one, two = bands()
    for n, p in (("label", label()), ("panel", panel()), ("itanium", itanium()), ("badge", badge()), ("disklabel", disk_label()), ("slab123", slab123()),
                 ("slabpower", slab_power()), ("band1", one), ("band2", two), ("hot", warning(7, 6)), ("vga", vga_face())):  # fmt: skip
        put(n, p)
    for n, c in SWATCH.items():
        put("sw_" + n, art.Image.new("RGB", (14, 14), c))
    for name, (pics, at) in sheets.items():
        for n in sorted(pics, key=lambda n: -pics[n].height):
            out[n] = (at.add(pics[n].convert("RGBA")), pics[n].width / pics[n].height)
        (at.im if name == "rx_decals" else at.im.convert("RGB")).save(f"{a}/{name}.png")
    return out


__all__ = ["FILM_U", "PX", "PZ", "artwork"]
