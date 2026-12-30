"""Picture on the Cinema Display of the Xserve: the desktop of Mac OS X Server 10.5 with Server Admin and Server Preferences-like tools
in the Dock, 1680 x 1050. Our own drawing after the general look of the system; no bitmap of Apple's is used.
Run with the system Python: screen.py OUT.webp
"""

import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import art
from PIL import ImageChops, ImageFilter

from machines.g5 import art as ga

W, H = 1680, 1050
SANS = "Lucida Grande"
INK = (24, 25, 27)


def smooth(t):
    return t * t * (3 - 2 * t)


def backdrop():
    """Violet night sky with a soft bright veil and stars, in the manner of the system's own picture."""
    q = 4
    w, h = W // q, H // q
    im = art.Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            u, v = x / w, y / h
            a = math.exp(-(((v - 0.62 + 0.34 * u - 0.07 * math.sin(u * 5.2 + 0.6)) / 0.16) ** 2))
            b = math.exp(-(((v - 0.25 - 0.3 * u + 0.05 * math.sin(u * 7)) / 0.11) ** 2)) * 0.45
            c = math.exp(-((u - 0.72) ** 2 / 0.05 + (v - 0.36) ** 2 / 0.05))
            t = a * (0.35 + 0.5 * u) + b * u + 0.55 * c
            px[x, y] = (
                round(min(255, 22 + 128 * t + 50 * c)),
                round(min(255, 14 + 62 * t + 34 * c)),
                round(min(255, 52 + 122 * t + 34 * c)),
            )
    im = im.resize((W, H), art.Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    stars = art.Image.new("RGB", (W, H))
    d, rnd = art.ImageDraw.Draw(stars), random.Random(105)
    for _ in range(900):
        x, y, c = rnd.randrange(W), rnd.randrange(H), rnd.randint(40, 190)
        d.point((x, y), (c, c, min(255, c + 20)))
        if c > 175:
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(c, c, 255))
    return ImageChops.screen(im, stars)


class Desk:
    def __init__(self):
        self.im = backdrop().convert("RGBA")

    def layer(self):
        im = art.Image.new("RGBA", (W, H), (0, 0, 0, 0))
        return im, art.ImageDraw.Draw(im)

    def put(self, im, blur=0):
        self.im.alpha_composite(im.filter(ImageFilter.GaussianBlur(blur)) if blur else im)

    def text(self, x, y, s, px=13, fill=INK, anchor="ls", bold=False):
        d = art.ImageDraw.Draw(self.im)
        d.text((x, y), s, font=art.font(SANS + (":bold" if bold else ""), px), fill=fill, anchor=anchor)

    def grade(self, box, c0, c1, r=0, mask=None):
        """Upright gradient in a rounded box."""
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        g = art.Image.new("RGBA", (1, h))
        for y in range(h):
            g.putpixel((0, y), tuple(round(a + (b - a) * y / max(1, h - 1)) for a, b in zip(c0, c1, strict=True)))
        g = g.resize((w, h))
        if r:
            k = art.Image.new("L", (w * 4, h * 4), 0)
            art.ImageDraw.Draw(k).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), r * 4, fill=255)
            g.putalpha(ImageChops.multiply(g.getchannel("A"), k.resize((w, h), art.Image.LANCZOS)))
        self.im.alpha_composite(g, (x0, y0))


def window(s, x, y, w, h, title, tall=22):
    sh, d = s.layer()
    d.rounded_rectangle((x - 4, y + 8, x + w + 4, y + h + 18), 10, fill=(0, 0, 0, 120))
    s.put(sh, 16)
    s.grade((x, y, x + w, y + h), (237, 237, 237, 255), (237, 237, 237, 255), 5)
    s.grade((x, y, x + w, y + tall), (200, 200, 200, 255), (151, 151, 151, 255), 5)
    s.grade((x, y + 8, x + w, y + tall), (188, 188, 188, 255), (151, 151, 151, 255))
    d = art.ImageDraw.Draw(s.im)
    d.line((x, y + tall, x + w, y + tall), fill=(64, 64, 64))
    for i, c in enumerate(((236, 98, 90), (243, 190, 74), (130, 200, 84))):
        cx, cy = x + 14 + 21 * i, y + 11
        d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=tuple(round(v * 0.62) for v in c))
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=c)
        d.ellipse((cx - 3, cy - 5, cx + 3, cy - 1), fill=tuple(round(v + (255 - v) * 0.6) for v in c))
    s.text(x + w / 2, y + 16, title, 13, (30, 30, 30), "ms")


def menubar(s):
    s.grade((0, 0, W, 22), (250, 250, 252, 214), (222, 222, 230, 196))
    a = ga.apple(17, (16, 16, 18))
    s.im.alpha_composite(a, (17, 2))
    x = 52
    for i, t in enumerate(("Server Admin", "File", "Edit", "Server", "View", "Window", "Help")):
        s.text(x, 16, t, 14, INK, bold=i == 0)
        x += art.font(SANS + (":bold" if i == 0 else ""), 14).getlength(t) + 20
    s.text(W - 42, 16, "Tue 10:24 AM", 14, INK, "rs")
    d = art.ImageDraw.Draw(s.im)
    d.ellipse((W - 28, 5, W - 19, 14), outline=INK, width=2)
    d.line((W - 20, 13, W - 15, 18), fill=INK, width=2)
    for i in range(3):  # sound
        d.arc((W - 178 - 4 * i, 11 - 4 - 3 * i, W - 164 + 4 * i, 11 + 4 + 3 * i), -48, 48, fill=INK, width=1)
    d.polygon([(W - 182, 9), (W - 178, 9), (W - 173, 5), (W - 173, 17), (W - 178, 13), (W - 182, 13)], fill=INK)


def bulb(d, x, y, c):
    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=tuple(round(v * 0.7) for v in c))
    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=c)
    d.ellipse((x - 2, y - 4, x + 2, y - 1), fill=(240, 255, 240))


def graph(s, box, base, amp, colour, seed, tick):
    """Dark panel with one running curve."""
    x0, y0, x1, y1 = box
    d = art.ImageDraw.Draw(s.im)
    d.rectangle(box, fill=(255, 255, 255), outline=(150, 150, 150))
    for i in range(1, 5):
        y = y0 + (y1 - y0) * i / 5
        d.line((x0 + 1, y, x1 - 1, y), fill=(222, 225, 229))
        s.text(x0 - 6, y + 4, tick[i - 1], 10, (90, 90, 90), "rs")
    for i in range(1, 12):
        x = x0 + (x1 - x0) * i / 12
        d.line((x, y0 + 1, x, y1 - 1), fill=(236, 238, 241))
    rnd, v, pts = random.Random(seed), base, []
    for x in range(x0 + 1, x1, 3):
        v += (base - v) * 0.12 + rnd.uniform(-1, 1) * amp * 0.35 + (amp if rnd.random() < 0.025 else 0)
        v = min(0.94, max(0.02, v))
        pts.append((x, y1 - 1 - v * (y1 - y0 - 4)))
    im, q = s.layer()
    q.polygon([(pts[0][0], y1 - 1), *pts, (pts[-1][0], y1 - 1)], fill=(*colour, 90))
    s.put(im)
    art.ImageDraw.Draw(s.im).line(pts, fill=colour, width=2, joint="curve")


def admin(s):
    """Server Admin: servers and services at the left, processor and network graphs at the right."""
    x, y, w, h = 250, 96, 1010, 720
    window(s, x, y, w, h, "Server Admin: xserve.local: Graphs", 22)
    s.grade((x, y + 23, x + w, y + 78), (151, 151, 151, 255), (128, 128, 128, 255))
    d = art.ImageDraw.Draw(s.im)
    d.line((x, y + 78, x + w, y + 78), fill=(64, 64, 64))
    tabs = ("Overview", "Logs", "Graphs", "File Sharing", "Server Updates", "Certificates", "Access", "Settings")
    tx = x + 232
    for i, t in enumerate(tabs):
        tw = 92
        if i == 2:
            s.grade((tx, y + 24, tx + tw, y + 78), (108, 108, 108, 255), (92, 92, 92, 255))
        c = tx + tw / 2
        d = art.ImageDraw.Draw(s.im)
        d.rounded_rectangle(
            (c - 13, y + 30, c + 13, y + 56),
            5,
            fill=(
                (92, 132, 188),
                (170, 172, 176),
                (88, 158, 92),
                (110, 150, 205),
                (214, 150, 70),
                (222, 205, 140),
                (150, 126, 180),
                (140, 146, 152),
            )[i],
            outline=(60, 60, 60),
        )
        d.line([(c - 8, y + 49), (c - 3, y + 41), (c + 2, y + 45), (c + 8, y + 36)], fill=(250, 250, 250), width=2)
        s.text(c, y + 71, t, 11, (245, 245, 245) if i == 2 else (20, 20, 20), "ms")
        tx += tw + 3
    # source list
    d = art.ImageDraw.Draw(s.im)
    d.rectangle((x, y + 79, x + 224, y + h - 30), fill=(209, 215, 226))
    d.line((x + 224, y + 79, x + 224, y + h - 30), fill=(104, 104, 104))
    s.text(x + 12, y + 101, "SERVERS", 11, (96, 107, 124), bold=True)
    s.grade((x, y + 108, x + 224, y + 130), (92, 147, 214, 255), (36, 98, 178, 255))
    d = art.ImageDraw.Draw(s.im)
    d.polygon([(x + 12, y + 115), (x + 22, y + 115), (x + 17, y + 123)], fill=(240, 244, 250))
    d.rectangle((x + 30, y + 115, x + 50, y + 122), fill=(214, 218, 222), outline=(70, 80, 96))
    s.text(x + 58, y + 124, "xserve.local", 12, (255, 255, 255), bold=True)
    for i, (n, on) in enumerate(
        (
            ("AFP", 1),
            ("DHCP", 1),
            ("DNS", 1),
            ("Firewall", 1),
            ("FTP", 0),
            ("iCal", 1),
            ("iChat", 1),
            ("Mail", 1),
            ("MySQL", 0),
            ("NetBoot", 0),
            ("Open Directory", 1),
            ("QuickTime Streaming", 0),
            ("SMB", 1),
            ("Software Update", 1),
            ("Web", 1),
            ("Xgrid", 1),
        )
    ):
        yy = y + 146 + 23 * i
        if on:
            bulb(d, x + 42, yy, (84, 196, 72))
        else:
            d.ellipse((x + 37, yy - 5, x + 47, yy + 5), fill=(196, 200, 208), outline=(140, 146, 156))
        s.text(x + 58, yy + 4, n, 12, (20, 20, 22))
    # graphs
    gx0, gx1 = x + 286, x + w - 28
    s.text(gx0, y + 112, "CPU Usage (%)", 13, bold=True)
    graph(s, (gx0, y + 122, gx1, y + 322), 0.34, 0.2, (58, 120, 200), 3, ("80", "60", "40", "20"))
    s.text(gx0, y + 368, "Network Throughput (KB/s)", 13, bold=True)
    graph(s, (gx0, y + 378, gx1, y + 578), 0.24, 0.26, (70, 164, 76), 8, ("4000", "3000", "2000", "1000"))
    for yy in (y + 336, y + 592):
        for i, t in enumerate(("9:25", "9:40", "9:55", "10:10", "10:25")):
            s.text(gx0 + (gx1 - gx0) * i / 4, yy, t, 10, (90, 90, 90), "ms")
    s.text(x + 246, y + 632, "Show data for:", 12)
    s.grade((x + 342, y + 617, x + 480, y + 638), (254, 254, 254, 255), (214, 214, 214, 255), 5)
    s.text(x + 354, y + 632, "Past hour", 12)
    s.text(x + 463, y + 632, "\u25be", 12, anchor="ms")
    s.grade((x, y + h - 30, x + w, y + h), (190, 190, 190, 255), (150, 150, 150, 255), 5)
    d = art.ImageDraw.Draw(s.im)
    d.line((x, y + h - 30, x + w, y + h - 30), fill=(90, 90, 90))
    for i, t in enumerate(("+", "\u2212")):
        s.grade(
            (x + 10 + 30 * i, y + h - 25, x + 38 + 30 * i, y + h - 5), (250, 250, 250, 255), (206, 206, 206, 255), 4
        )
        s.text(x + 24 + 30 * i, y + h - 10, t, 14, (40, 40, 40), "ms")


def disk(s, x, y, name):
    """Hard disk icon with its name."""
    d = art.ImageDraw.Draw(s.im)
    d.polygon(
        [(x - 24, y + 10), (x - 17, y - 20), (x + 17, y - 20), (x + 24, y + 10)],
        fill=(206, 209, 213),
        outline=(120, 124, 130),
    )
    d.rounded_rectangle((x - 24, y + 9, x + 24, y + 22), 3, fill=(168, 172, 178), outline=(96, 100, 106))
    d.ellipse((x + 14, y + 13, x + 18, y + 17), fill=(90, 210, 90))
    a = ga.apple(22, (126, 131, 138))
    s.im.alpha_composite(a, (x - 11, y - 17))
    s.text(x + 1, y + 41, name, 12, (0, 0, 0), "ms", True)
    s.text(x, y + 40, name, 12, (255, 255, 255), "ms", True)


def dock(s):
    """Shelf in perspective with icons of plain shapes."""
    n, step = 13, 66
    w = n * step + 46
    x0, y = (W - w) // 2, H - 58
    im, d = s.layer()
    d.polygon([(x0 + 26, y), (x0 + w - 26, y), (x0 + w, H - 8), (x0, H - 8)], fill=(214, 220, 232, 122))
    d.rectangle((x0, H - 8, x0 + w, H - 4), fill=(236, 240, 247, 196))
    d.line((x0 + 26, y, x0 + w - 26, y), fill=(255, 255, 255, 130))
    s.put(im)
    colours = (
        (76, 142, 214),
        (96, 160, 220),
        (214, 218, 224),
        (62, 98, 158),
        (122, 170, 92),
        (150, 104, 186),
        (218, 146, 62),
        (88, 92, 100),
        (196, 74, 70),
        (78, 170, 176),
        (206, 190, 96),
        (120, 126, 136),
        (222, 226, 230),
    )
    for i, c in enumerate(colours):
        x = x0 + 23 + step * i + (14 if i == n - 1 else 0)
        c1 = tuple(round(v * 0.62) for v in c)
        lt = tuple(round(v + (255 - v) * 0.35) for v in c)
        yy = H - 74
        s.grade((x + 6, yy, x + 60, yy + 54), (*lt, 255), (*c1, 255), 12 if i not in (2, 8) else 27)
        s.grade((x + 9, yy + 2, x + 57, yy + 24), (255, 255, 255, 150), (255, 255, 255, 30), 10)
        d = art.ImageDraw.Draw(s.im)
        cx, cy, f = x + 33, yy + 28, (250, 251, 252)
        k = i % 6
        if i == 0:  # two halves of a face
            d.rectangle((cx, yy + 4, cx + 22, yy + 50), fill=(200, 214, 232))
            for q in (-9, 9):
                d.line((cx + q, cy - 10, cx + q, cy - 3), fill=(20, 34, 60), width=3)
            d.arc((cx - 15, cy - 12, cx + 15, cy + 14), 25, 155, fill=(20, 34, 60), width=2)
        elif k == 1:
            d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), outline=f, width=3)
            d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=f)
        elif k == 2:
            d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(66, 132, 200))
            d.polygon([(cx - 10, cy + 10), (cx + 3, cy + 3), (cx - 3, cy - 3)], fill=(240, 240, 240))
            d.polygon([(cx + 10, cy - 10), (cx + 3, cy + 3), (cx - 3, cy - 3)], fill=(214, 60, 52))
        elif k == 3:
            for q in range(3):
                d.rectangle((cx - 17, cy - 15 + 11 * q, cx + 17, cy - 7 + 11 * q), outline=f, width=2)
        elif k == 4:
            d.line(
                [(cx - 17, cy + 11), (cx - 7, cy - 6), (cx + 3, cy + 3), (cx + 17, cy - 13)],
                fill=f,
                width=4,
                joint="curve",
            )
        elif k == 5:
            for q in (-10, 10):
                d.ellipse((cx + q - 6, cy - 12, cx + q + 6, cy), fill=f)
                d.chord((cx + q - 10, cy + 2, cx + q + 10, cy + 22), 180, 360, fill=f)
        else:
            d.rectangle((cx - 12, cy - 12, cx + 12, cy + 14), outline=f, width=3)
            d.line((cx - 16, cy - 15, cx + 16, cy - 15), fill=f, width=3)
        if i in (0, 3, 4):
            im, d = s.layer()
            d.ellipse((cx - 5, H - 10, cx + 5, H - 3), fill=(190, 226, 255, 255))
            s.put(im, 1)


def main(out):
    s = Desk()
    menubar(s)
    disk(s, W - 62, 72, "Server HD")
    disk(s, W - 62, 170, "Data")
    admin(s)
    dock(s)
    s.im.convert("RGB").save(out, quality=90, method=6)


if __name__ == "__main__":
    main(sys.argv[1])
