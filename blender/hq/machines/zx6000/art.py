"""Printed matter of the HP Workstation zx6000, all drawn: nothing is a photo. `zx_decals` is see-through ink, `zx_print` the opaque
sheet with labels, connector faces, punched fields and plain colours. HP set the front in Futura and the rear in Helvetica.
"""

import math

import art
import ports
from machines.ultra20 import ports_art as faces

from machines.dc5800 import mark as hp
from machines.dc5800.art import poly
from machines.dl380g9.art import canvas, done, lan, tri, usb, write
from machines.rx2660.art import line, screen_sign, serial_sign

FB, FM, HV = "Futura:bold", "Futura:medium", "Helvetica Neue:style=Medium"
PALE, REAR = (188, 190, 190), (178, 180, 180)
SWATCH = {
    "ink": (26, 27, 29), "led": (104, 112, 104), "psuedge": (84, 86, 94), "grip": (92, 92, 156), "lever": (62, 68, 76), "maroon": (112, 34, 58), "pale": (214, 214, 206),
    "cream": (222, 204, 160), "keyblue": (54, 120, 206), "keydark": (34, 44, 96), "off": (120, 112, 104), "yellow": (218, 182, 30), "black": (22, 23, 25), "shadow": (10, 10, 11),
}  # fmt: skip


def badge():
    """HP's badge: silver plate, the disc in violet blue, 9.9 mm across."""
    w, h, k = 17.6, 12.0, 50
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (206, 208, 212))
    s = 9.9 / (2 * hp.DISC[2]) * k
    ox, oy = hp.DISC[0] - im.width / 2 / s, hp.DISC[1] - im.height / 2 / s
    d = art.ImageDraw.Draw(im)
    for p, c in (
        (hp.disc(96), (62, 60, 146)),
        *((b, (62, 60, 146)) for b in hp.BANDS),
        (hp.H, (212, 214, 218)),
        (hp.P, (212, 214, 218)),
        (hp.EYE, (62, 60, 146)),
    ):
        poly(d, p, s, ox, oy, c)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def itanium():
    """Intel's sticker for the Itanium 2, 19 x 24.4 mm: blue field with the swirl, black foot."""
    im, d, q = canvas(19, 24.4, (18, 18, 22), 24)
    w, blue = (232, 236, 244), (36, 92, 190)
    d.rectangle((0, 0, 19 * q, 18.6 * q), fill=(*blue, 255))
    d.ellipse((-6 * q, 16.2 * q, 25 * q, 24 * q), fill=(18, 18, 22, 255))
    for t0, t1, w0, w1 in ((-120, 30, 0.2, 0.9), (190, 40, 0.3, 1.0)):
        for i in range(260):
            f = i / 259
            t, r = math.radians(t0 + (t1 - t0) * f), (w0 + (w1 - w0) * f) / 2
            x, y = 9.4 + 7.4 * math.cos(t), 8.4 + 6.4 * math.sin(t)
            d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=(*w, 255))
    for s, y in (("intel", 6.8), ("inside", 10.6)):
        t = art.text(s, "Lucida Grande:style=Bold", 4.0 * q, w, 2).rotate(9, expand=True, resample=art.Image.BICUBIC)
        im.alpha_composite(t, (round(9.3 * q - t.width / 2), round(y * q - t.height / 2)))
    write(im, "ITANIUM", 7.6 * q, 21.8 * q, 3.2 * q, w, "Futura:medium")
    write(im, "2", 16.6 * q, 20.0 * q, 4.6 * q, w, "Futura:medium")
    return done(im)


def disk_label(s):
    """Purple writing on the black plate of a carrier; it reads with the carrier lying on its other side, so upside down here."""
    im, d, q = canvas(20.2, 4.4, (24, 23, 28), 26)
    d.rounded_rectangle((0.3 * q, 0.3 * q, 19.9 * q, 4.1 * q), 0.4 * q, fill=(46, 38, 74, 255))
    write(im, s, 10.1 * q, 2.25 * q, 2.75 * q, (164, 150, 214), FM)
    return done(im).rotate(180)


def punched(w, h, dx, dz, size, metal, hole, k=9):
    """Sheet with six-cornered holes in columns `dx` apart, each column shifted by half of `dz`."""
    im, d, q = canvas(w, h, metal, k)
    n = 0
    x = dx * 0.6
    while x < w - size * 0.3:
        z = dz * (0.35 + 0.5 * (n % 2))
        while z < h - size * 0.4:
            for oz, c in ((0.3, tuple(min(255, v + 34) for v in metal)), (0, hole)):
                d.polygon(
                    [
                        (
                            (x + size / 2 * math.cos(math.radians(60 * i))) * q,
                            (z + oz + size / 2 * math.sin(math.radians(60 * i))) * q,
                        )
                        for i in range(6)
                    ],
                    fill=(*c, 255),
                )
            z += dz
        x += dx
        n += 1
    return done(im)


def signs(put):
    def one(name, w, h, fn, k=30):
        im, d, q = canvas(w, h, None, k)
        fn(im, d, q)
        put(name, done(im))

    def name(im, d, q):
        write(im, "hp", 3.6 * q, 1.95 * q, 3.55 * q, PALE, FB)
        write(im, "workstation zx6000", 6.6 * q, 1.95 * q, 3.45 * q, PALE, FM, "lm")

    one("name", 42.4, 3.9, name)

    def info(im, d, q):
        d.ellipse((0.3 * q, 0.3 * q, 4.7 * q, 4.7 * q), outline=(*PALE, 255), width=round(0.42 * q))
        write(im, "i", 2.5 * q, 2.5 * q, 3.4 * q, PALE, FB)

    one("info", 5, 5, info)

    def legend(im, d, q):  # x from -41.6 to 42.4
        for s, x in (("SCSI", -36.9), ("2", -26.4), ("1", 1.2), ("0", 28.8)):
            write(im, s, (x + 41.6) * q, 2.2 * q, 3.7 * q, PALE, FM)
        scsi_sign(d, q, 82.9, 2.2, 3.5, PALE)

    one("legend", 86, 4.4, legend, 20)

    def power(im, d, q):
        d.arc((0.7 * q, 0.9 * q, 4.7 * q, 4.9 * q), -56, 236, fill=(*PALE, 255), width=round(0.42 * q))
        line(d, q, [(2.7, 0.4), (2.7, 3.0)], PALE, 0.42)

    one("power", 5.4, 5.4, power)

    def strip(im, d, q):  # x from -41.2 to -17.2, z from 270 down to 186
        for s, x, z, a in (
            ("System", -30.4, 259.2, "mm"),
            ("LAN", -30.2, 244.4, "mm"),
            ("4", -26.4, 235.1, "lm"),
            ("3", -26.4, 224.9, "lm"),
            ("2", -26.4, 214.8, "lm"),
            ("1", -26.2, 204.8, "lm"),
        ):
            write(im, s, (x + 41.2) * q, (270 - z) * q, 3.3 * q, PALE, FM, a)
        cx, cz = 20.4, 270 - 192.6  # loudspeaker with an e in it, and its two waves
        p = [(-2.6, -1.3), (-0.9, -1.3), (0.9, -2.6), (0.9, 2.6), (-0.9, 1.3), (-2.6, 1.3), (-2.6, -1.3)]
        line(d, q, [(cx + a, cz + b) for a, b in p], PALE, 0.3)
        write(im, "e", (cx - 0.6) * q, cz * q, 2.4 * q, PALE, "Futura:style=Medium Italic")
        for r in (1.5, 2.5):
            d.arc(
                ((cx + 0.6 - r) * q, (cz - r) * q, (cx + 0.6 + r) * q, (cz + r) * q),
                -48,
                48,
                fill=(*PALE, 255),
                width=round(0.3 * q),
            )

    one("strip", 24, 84, strip, 20)

    def dvd(im, d, q):  # moulded into the bezel, so hardly lighter than it
        for o, g in ((0.18, (78, 80, 84)), (0, (16, 16, 18))):
            write(im, "DVD", 5.5 * q, (1.8 + o) * q, 3.6 * q, g, "Lato:black:italic", squeeze=1.35)
            d.ellipse((0.8 * q, (3.6 + o) * q, 10.2 * q, (4.8 + o) * q), fill=(*g, 255))
        d.ellipse((4.4 * q, 3.9 * q, 6.6 * q, 4.4 * q), fill=(48, 50, 54, 255))
        write(im, "ROM", 5.5 * q, 5.7 * q, 1.4 * q, (16, 16, 18), "Lato:bold", squeeze=1.3)

    one("dvd", 11, 6.6, dvd, 24)

    def torx(im, d, q):
        d.polygon(
            [
                (
                    (1.5 + (1.35 if i % 2 else 0.85) * math.cos(math.radians(30 * i))) * q,
                    (1.5 + (1.35 if i % 2 else 0.85) * math.sin(math.radians(30 * i))) * q,
                )
                for i in range(12)
            ],
            fill=(60, 60, 62, 235),
        )

    one("torx", 3, 3, torx)

    def dvisign(im, d, q):  # pressed into the bracket between the two sockets, with the numbers of the heads
        c = (120, 108, 104)
        d.rounded_rectangle((1.2 * q, 1.0 * q, 15.2 * q, 7.6 * q), 3.0 * q, outline=(*c, 255), width=round(0.35 * q))
        line(d, q, [(3.6, 5.6), (6.6, 5.6), (6.6, 3.0), (9.6, 3.0), (9.6, 5.6), (12.6, 5.6)], c, 0.4)
        write(im, "2", 17.6 * q, 1.5 * q, 2.4 * q, c, HV)
        write(im, "1", 0.8 * q, 1.5 * q, 2.4 * q, c, HV)

    one("dvisign", 18.6, 8.6, dvisign, 20)


def scsi_sign(d, q, x, y, s, col, w=0.32):
    """The SCSI diamond: a lozenge open on the right, with a smaller angle in it and a stroke out of it."""
    r = s / 2
    line(d, q, [(x + r * 0.45, y - r * 0.55), (x, y - r), (x - r, y), (x, y + r), (x + r * 0.45, y + r * 0.55)], col, w)
    line(d, q, [(x + r * 0.2, y - r * 0.42), (x - r * 0.36, y), (x + r * 0.2, y + r * 0.42)], col, w)
    line(d, q, [(x, y), (x + r * 1.05, y)], col, w)


def rear():
    """The legends of the rear wall, 280 x 84 mm, as (u, v) of rear.py; in two pictures."""
    im, d, q = canvas(280, 84, None, 9, 2)
    c, a4 = REAR, (*REAR, 255)

    def say(s, u, v, size=3.6, anchor="mm", turn=0):
        if turn:
            t = art.text(s, HV, size * q, c, 2)
            im.alpha_composite(t, (round(u * q - t.width / 2), round(v * q - t.height / 2)))
        else:
            write(im, s, u * q, v * q, size * q, c, HV, anchor)

    say("PWR", 11.6, 11.6, 3.0)
    say("2", 11.6, 15.4, 3.6)
    say("PWR", 86.4, 10.6, 3.0)
    say("1", 86.4, 14.4, 3.6)
    for y, s in ((41.5, "8.0A 100-127V"), (43.7, "3.9A 200-240V")):
        say(s, 23, y, 2.2, "lm")
        say("50/60 Hz", 39.6, y, 2.2, "lm")
        line(d, q, [(35.8 + 0.2 * i, y - 0.45 * math.sin(i * math.pi / 5)) for i in range(11)], c, 0.2)
    w = 0.32
    line(d, q, [(55.4, 46.4), (62.4, 41.4), (74.6, 41.4)], c, w)
    say("Management Card", 91.0, 41.5, 3.9)
    line(
        d,
        q,
        [(108.2, 41.0), (222.0, 40.0), (225.4, 41.2), (227.6, 44.0), (230.2, 45.6)][:3]
        + [
            (227.6, 43.6),
            (230.6 - 3, 53.0),
            (226.2, 55.6),
            (213.4, 62.8),
            (169, 63.0),
            (164.6, 61.5),
            (139, 61.6),
            (133.6, 63.4),
            (84.8, 63.6),
            (80.6, 67.6),
            (69.0, 67.6),
        ],
        c,
        w,
    )
    line(d, q, [(53.0, 49.8), (53.0, 64.0), (56.0, 66.6)], c, w)
    say("LAN 10/100", 71.3, 47.4, 3.5)
    lan(d, 57.8 * q, 53.3 * q, 5.4 * q, a4)
    line(d, q, [(80.6, 55.0), (84.4, 55.0)], c, w)
    say("Automatic Internal SCSI Termination", 50.4, 68.7, 2.55)
    scsi_sign(d, q, 37.4, 82.0, 4.6, c)
    say("SCSI  LVD/SE", 55.4, 81.9, 3.7)
    lan(d, 87.0 * q, 82.3 * q, 5.4 * q, a4)
    say("LAN Gb", 99.2, 82.4, 3.6)
    line(d, q, [(103.6, 71.2), (108.2, 71.2)], c, w)
    screen_sign(d, q, 110.4, 50.9, 4.6, c)
    say("VGA", 121.7, 49.4, 3.6)
    lan(d, 136.4 * q, 81.9 * q, 5.4 * q, a4)
    say("LAN 10/100", 150.0, 82.0, 3.6)
    say("MP", 147.3, 50.4, 2.7)
    say("RESET", 147.3, 58.6, 2.7)
    say("CONSOLE / REMOTE / UPS", 190.5, 48.7, 3.5)
    # locator: a lens over a bracket that joins the lamp and its key
    line(d, q, [(161.9, 77.4), (161.9, 81.8), (165.2, 81.8)], c, w)
    line(d, q, [(166.6, 81.8), (170.8, 81.8), (170.8, 77.4)], c, w)
    d.ellipse((165.6 * q, 78.3 * q, 168.4 * q, 81.1 * q), outline=a4, width=round(0.36 * q))
    line(d, q, [(166.0, 80.8), (164.8, 83.2)], c, 0.4)
    say("TOC", 178.8, 78.6, 2.7)
    # keyboard and mouse in brackets
    say("(", 188.6, 66.0, 3.2)
    say(")", 196.4, 66.0, 3.2)
    d.rectangle((189.6 * q, 64.9 * q, 195.4 * q, 67.4 * q), outline=a4, width=round(0.3 * q))
    d.rectangle((190.3 * q, 65.7 * q, 193.0 * q, 66.6 * q), outline=a4, width=round(0.24 * q))
    d.rectangle((193.6 * q, 65.7 * q, 194.8 * q, 66.6 * q), outline=a4, width=round(0.24 * q))
    line(d, q, [(192.5, 64.8), (192.5, 64.2), (194.2, 64.2), (194.2, 63.5)], c, 0.26)
    say("(", 211.0, 66.0, 3.2)
    say(")", 215.0, 66.0, 3.2)
    d.ellipse((211.9 * q, 64.4 * q, 214.1 * q, 67.4 * q), outline=a4, width=round(0.28 * q))
    line(d, q, [(211.9, 65.7), (214.1, 65.7)], c, 0.2)
    line(d, q, [(213, 63.4), (213, 65.7)], c, 0.22)
    line(d, q, [(182.6, 74.0), (182.6, 81.4), (202.6, 81.4)], c, w)
    usb(d, 208.4 * q, 81.2 * q, 7.2 * q, a4)
    say("USB", 217.4, 81.6, 3.7)
    line(d, q, [(223.6, 81.4), (243.8, 81.4), (243.8, 73.4)], c, w)
    say("CONSOLE", 268.8, 43.5, 3.6)
    line(d, q, [(271.4, 40.6), (279.4, 40.6), (279.4, 62.6), (272.8, 62.6)], c, w)
    for v, s in ((60.0, "SERIAL A"), (79.2, "SERIAL B")):
        say(s, 269.2, v, 3.6)
        o = [(248.4, -1.8), (258.2, -1.8), (257.0, 1.8), (249.6, 1.8), (248.4, -1.8)]
        line(d, q, [(a, v + 0.3 + b) for a, b in o], c, 0.28)
        serial_sign(d, q, 250.7, v + 0.3, 2.1, c)
    # padlock beside the lock, the arrow that opens it
    d.rectangle((182.4 * q, 20.4 * q, 185.2 * q, 22.6 * q), outline=a4, width=round(0.3 * q))
    d.arc((182.9 * q, 18.4 * q, 184.7 * q, 21.8 * q), 180, 360, fill=a4, width=round(0.3 * q))
    tri(d, 180.2 * q, 14.2 * q, 1.5 * q, "d", a4)
    line(d, q, [(211.4, 12.2), (211.4, 14.0), (233.4, 14.0), (233.4, 12.2)], c, w)
    im = done(im, 2)
    half = im.width // 2
    return im.crop((0, 0, half, im.height)), im.crop((half, 0, im.width, im.height))


def artwork(a):
    dec, pics = {}, {}
    signs(dec.__setitem__)
    dec["rear1"], dec["rear2"] = rear()
    pics["badge"], pics["itanium"] = badge(), itanium()
    pics["disk0"], pics["disk1"] = disk_label("73G 320 15K"), disk_label("146G 320 10K")
    pics["psu"] = punched(48.2, 125, 3.2, 6.8, 4.3, (25, 26, 29), (5, 5, 6))
    pics["shield"] = punched(19.4, 90.7, 3.45, 4.1, 3.7, (108, 104, 95), (10, 10, 10), 12)
    pics["scsi68"] = ports.comb_art(45.4, 6.2, 34)
    pics["minidin"] = ports.minidin_art(9.6, 6)
    pics["dvi"] = faces.dvi()
    for n, c in SWATCH.items():
        pics["sw_" + n] = art.Image.new("RGB", (14, 14), c)
    out = {}
    for name, sheet, at in (
        ("zx_decals", dec, art.Atlas(2048, 3072, pad=5)),
        ("zx_print", pics, art.Atlas(2048, 2048, bg=(38, 38, 40, 255), pad=5)),
    ):
        for n in sorted(sheet, key=lambda n: -sheet[n].height):
            out[n] = (at.add(sheet[n].convert("RGBA")), sheet[n].width / sheet[n].height)
        (at.im if name == "zx_decals" else at.im.convert("RGB")).save(f"{a}/{name}.png")
    return out


__all__ = ["artwork"]
