"""Printed matter of the Sun Blade 1000. Drawn after Sun's front and rear photos; no serial numbers."""

import art
import sun_mark
from machines import ultra80_art as ua
from machines import ultra80_desk as desk

GREY = (62, 60, 70)
ENGRAVED = (92, 104, 110)
SWATCH = {**ua.SWATCH, "blank": "#55524b"}


def badge(k=28):
    """SunBlade in yellow, 1000 in white, on the bezel's grey. 49 x 10.2 mm."""
    s = 2
    q = k * s
    im, d = ua.canvas(49, 10.2, q, bg=(110, 109, 103, 255))

    def word(st, x, y, mm, spec, col, squeeze):
        """`mm`: cap height."""
        f = art.font(spec, mm * 1.39 * q)
        b = f.getbbox(st)
        pic = art.Image.new("L", (b[2] + 8, b[3] + 8), 0)
        art.ImageDraw.Draw(pic).text((0, 0), st, font=f, fill=255)
        pic = pic.crop(pic.getbbox())
        pic = pic.resize((round(squeeze * q), pic.height), art.Image.LANCZOS)
        im.paste(col, (round(x * q), round(y * q) - pic.height), pic)

    word("SunBlade", 1.4, 7.7, 5.4, "Lato:black", (240, 176, 56), 30.4)
    word("1000", 33.8, 7.7, 4.0, "Lato:black", (240, 243, 246), 13.2)
    d.rectangle((0, 0, 49 * q - 1, 10.2 * q - 1), outline=(92, 91, 86, 255), width=round(0.25 * q))
    return im.resize((49 * k, round(10.2 * k)), art.Image.LANCZOS)


def disc(k=18):
    """Compact Disc mark on the tray, as it reads at this size: 'disc' in tall bars with the small word above."""
    s = 3
    q = k * s
    im, d = ua.canvas(13, 7, q, ENGRAVED)
    c = (*ENGRAVED, 255)
    d.text((6.8 * q, 1.1 * q), "COMPACT", font=art.font("Helvetica:bold", 1.7 * q), fill=c, anchor="mm")
    t = round(0.75 * q)
    d.arc((0.8 * q, 2.6 * q, 4.4 * q, 6.4 * q), 0, 360, fill=c, width=t)
    d.line((4.1 * q, 1.9 * q, 4.1 * q, 6.4 * q), fill=c, width=t)
    d.line((5.6 * q, 2.6 * q, 5.6 * q, 6.4 * q), fill=c, width=t)
    d.line([(9.0 * q, 2.9 * q), (7.0 * q, 2.9 * q), (7.0 * q, 4.4 * q), (8.8 * q, 4.4 * q), (8.8 * q, 6.0 * q), (6.8 * q, 6.0 * q)], fill=c, width=t)
    d.arc((9.6 * q, 2.6 * q, 12.8 * q, 6.4 * q), 50, 310, fill=c, width=t)
    return im.resize((13 * k, 7 * k), art.Image.LANCZOS)


def dvd(k=18):
    s = 3
    q = k * s
    im, d = ua.canvas(18, 8.2, q, ENGRAVED)
    c = (*ENGRAVED, 255)
    d.text((9 * q, 4.8 * q), "DVD", font=art.font("Helvetica:bold:italic", 6.0 * q), fill=c, anchor="ms")
    d.ellipse((0.8 * q, 5.4 * q, 17.2 * q, 7.8 * q), fill=c)
    d.ellipse((7.2 * q, 6.2 * q, 10.8 * q, 7.0 * q), fill=(*ENGRAVED, 0))
    return im.resize((18 * k, round(8.2 * k)), art.Image.LANCZOS)


def small(kind, k=24):
    """Eject sign of the drive; card with an arrow beside the reader."""
    s = 3
    q = k * s
    w, h = (4.0, 3.4) if kind == "eject" else (5.0, 7.6)
    im, d = ua.canvas(w, h, q, ENGRAVED)
    c, t = (*ENGRAVED, 255), round(0.28 * q)
    if kind == "eject":
        d.polygon([(0.6 * q, 2.2 * q), (2 * q, 0.5 * q), (3.4 * q, 2.2 * q)], fill=c)
        d.rectangle((0.6 * q, 2.6 * q, 3.4 * q, 3.1 * q), fill=c)
    else:
        d.polygon([(1.7 * q, 1.4 * q), (2.5 * q, 0.3 * q), (3.3 * q, 1.4 * q)], fill=c)
        d.rounded_rectangle((0.4 * q, 2.2 * q, 4.6 * q, 7.3 * q), 0.4 * q, outline=c, width=t)
        d.rectangle((2.0 * q, 3.4 * q, 3.0 * q, 4.4 * q), fill=c)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def usb_sign(d, x, y, q, c, r=1.0):
    """Trident lying on its side, 7 mm long at r = 1."""

    def p(a, b):
        return ((x + a * r) * q, (y + b * r) * q)

    t = round(0.3 * r * q)
    d.line([p(-3, 0), p(2.6, 0)], fill=c, width=t)
    d.polygon([p(2.5, -0.6), p(3.6, 0), p(2.5, 0.6)], fill=c)
    d.ellipse((*p(-3.6, -0.75), *p(-2.1, 0.75)), fill=c)
    d.line([p(-1.6, 0), p(-0.5, -1.4), p(0.8, -1.4)], fill=c, width=t)
    d.ellipse((*p(0.6, -1.9), *p(1.6, -0.9)), fill=c)
    d.line([p(-0.6, 0), p(0.5, 1.4), p(1.4, 1.4)], fill=c, width=t)
    d.rectangle((*p(1.3, 0.95), *p(2.2, 1.85)), fill=c)


def frame(kind, k=16):
    """Fine rule round a pair of ports, with the sign on a tab. usb 21 x 45.7 mm, fw 25.7 x 28.3 mm; places from the rear photo."""
    s = 2
    q = k * s
    w, h = (21.0, 45.7) if kind == "usb" else (25.7, 28.3)
    im, d = ua.canvas(w, h, q)
    c, t = (*ua.LEG, 255), round(0.28 * q)
    if kind == "usb":
        d.rectangle((0.2 * q, 5.4 * q, 20.8 * q, 45.5 * q), outline=c, width=t)
        d.line((5.6 * q, 5.4 * q, 16.6 * q, 5.4 * q), fill=(*ua.LEG, 0), width=2 * t)
        d.rectangle((5.5 * q, 0.2 * q, 16.7 * q, 6.0 * q), outline=c, width=t)
        usb_sign(d, 11.1, 3.0, q, c)
    else:
        d.rectangle((0.2 * q, 0.2 * q, 20.4 * q, 28.1 * q), outline=c, width=t)
        d.line((20.4 * q, 10.4 * q, 20.4 * q, 17.7 * q), fill=(*ua.LEG, 0), width=3 * t)
        d.rectangle((18.6 * q, 10.3 * q, 25.5 * q, 17.8 * q), outline=c, width=t)
        import math

        for i in range(3):  # IEEE 1394: three arms turned round a middle, each with its own end
            a = math.radians(-50 + 120 * i)
            x, y = 22.05 + 2.1 * math.cos(a), 14.05 + 2.1 * math.sin(a)
            d.arc((20.3 * q, 12.3 * q, 23.8 * q, 15.8 * q), -40 + 120 * i, 30 + 120 * i, fill=c, width=t)
            if i == 0:
                d.ellipse(((x - 0.75) * q, (y - 0.75) * q, (x + 0.75) * q, (y + 0.75) * q), fill=c)
            elif i == 1:
                d.rectangle(((x - 0.6) * q, (y - 0.6) * q, (x + 0.6) * q, (y + 0.6) * q), fill=c)
            else:
                d.polygon([((x - 0.8) * q, (y + 0.6) * q), (x * q, (y - 0.8) * q), ((x + 0.8) * q, (y + 0.6) * q)], fill=c)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def loop_sign(k=26):
    """Fibre Channel: two arrows past each other between two rules."""
    s = 3
    q = k * s
    im, d = ua.canvas(9, 7, q)
    c, t = (*ua.LEG, 255), round(0.3 * q)
    for y in (1.0, 6.0):
        d.line((1 * q, y * q, 8 * q, y * q), fill=c, width=t)
    d.line((1.6 * q, 2.9 * q, 4.4 * q, 2.9 * q), fill=c, width=t)
    d.polygon([(4.2 * q, 2.0 * q), (5.6 * q, 2.9 * q), (4.2 * q, 3.8 * q)], fill=c)
    d.line((4.8 * q, 4.4 * q, 7.4 * q, 4.4 * q), fill=c, width=t)
    d.polygon([(4.9 * q, 3.5 * q), (3.5 * q, 4.4 * q), (4.9 * q, 5.3 * q)], fill=c)
    return im.resize((9 * k, 7 * k), art.Image.LANCZOS)


def dual_usb(k=20):
    """Two USB A sockets side by side as they stand on end, seen from outside. 14.6 x 12.6 mm."""
    w, h = 14.6, 12.6
    im, d = ua.canvas(w, h, k, bg=(16, 16, 18, 255))
    for x0 in (0.6, 7.9):
        d.rectangle((x0 * k, 0.5 * k, (x0 + 5.6) * k, 12.1 * k), fill=(8, 8, 9))
        for i in range(4):
            y = (2.4 + 2.55 * i) * k
            d.rectangle(((x0 + 1.4) * k, y - 0.5 * k, (x0 + 2.2) * k, y + 0.5 * k), fill=(178, 148, 78))
    d.rectangle((6.5 * k, 0, 7.7 * k, h * k), fill=(108, 110, 110))
    return im


def firewire(k=22):
    """Six-way IEEE 1394 socket lying as in the photo: the pointed end to the left. 12 x 7.4 mm."""
    im, d = ua.canvas(12, 7.4, k, bg=(14, 14, 16, 255))
    d.rounded_rectangle((3.0 * k, 2.5 * k, 10.4 * k, 4.9 * k), 0.2 * k, fill=(62, 62, 68))
    for y in (2.75, 4.65):
        for i in range(3):
            x = 4.4 + 2.2 * i
            d.rectangle(((x - 0.5) * k, (y - 0.3) * k, (x + 0.5) * k, (y + 0.3) * k), fill=(176, 160, 120))
    return im


def fibre(k=20):
    """Copper Fibre Channel socket on its end: a dark well, contacts along one side. 7 x 15.6 mm."""
    im, d = ua.canvas(7, 15.6, k, bg=(20, 20, 20, 255))
    d.rectangle((2.7 * k, 2.2 * k, 4.4 * k, 13.4 * k), fill=(50, 48, 42))
    for i in range(8):
        y = (3.2 + 1.3 * i) * k
        d.rectangle((4.4 * k, y - 0.3 * k, 5.2 * k, y + 0.3 * k), fill=(168, 146, 84))
    return im


def artwork(a):
    prints = {}

    def put(n, pic):
        prints[n] = pic

    ua.faces(put)
    put("badge", badge())
    put("label", ua.label(pn=""))
    put("usb2", dual_usb())
    put("fw", firewire())
    put("fc", fibre())
    decals = {"sun": sun_mark.brand(360, GREY), "logo": art.Image.new("RGBA", (64, 64), (*GREY, 255)), "side": ua.pressed(), "driven": ua.driven(ink=(236, 240, 250)), "rating": ua.rating()}
    decals |= {"disc": disc(), "dvd": dvd(), "eject": small("eject"), "cardin": small("card"), "fr_usb": frame("usb"), "fr_fw": frame("fw"), "i_fc": loop_sign()}
    more, flat, keys = desk.artwork(a, usb=True)
    decals |= more | {"osd": desk.controls(lamps=True)}
    prints |= flat
    decals |= {"i_" + n: ua.legend(n, ink=(104, 116, 122) if n == "power" else ua.LEG) for n in ua.ICONS if n not in ("kbd", "slash")}
    return ua.sheets(a, decals, prints, SWATCH, ("psu1", "psu2", "psu3", "fan1b", "fan2")) | {"type6": keys}
