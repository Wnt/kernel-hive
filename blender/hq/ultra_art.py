"""Printed matter for the Ultra 20 set: mesh tile, badge, stickers, legends, Type 7 keys."""

import math

import art
import keyboard as kb
import sun

INK, SILVER, TEAL = (62, 63, 68), (214, 216, 218), (72, 104, 132)
GREY = (104, 106, 112)
FRONT = (-66.0, 352.0, 134.0, 13.0)  # left, bottom, width, height of the port icons, mm
IO = (59.0, 280.0, 38.0, 38.0)
IOTOP, IOLOW = (62.0, 219.0, 34.0, 38.0), (62.0, 158.0, 36.0, 52.0)  # centre x, bottom z, w, h
LEDS = (139.0, 5.6)
SLOTS = (17.4, 138.0)
SWATCH = {
    "slate": "#4c6076", "lime": "#8fd420", "green": "#a6d65c", "pink": "#d85f70", "blue": "#5b9cc8",
    "vga": "#3f56a8", "cream": "#dcd6c0", "led": "#4fae3c", "copper": "#a9682f", "yellow": "#d5c862",
    "kbled": "#5f7f58", "white": "#d9dadb",
}  # fmt: skip


def brand(px, ink, sub=True):
    """Diamond, italic 'Sun' and the small 'microsystems' under it."""
    logo = art.sun_logo(px, ink)
    f, t = art.font("P052:italic", px * 0.98), max(1, round(px * 0.012))  # the real cut is a little bolder
    x0, y0, x1, y1 = f.getbbox("Sun", stroke_width=t)
    word = art.Image.new("RGBA", (x1 - x0, y1 - y0), (*ink, 0))
    art.ImageDraw.Draw(word).text((-x0, -y0), "Sun", font=f, fill=(*ink, 255), stroke_width=t)
    word = word.resize((round(px * 1.42), round(px * 0.74)), art.Image.LANCZOS)
    im = art.Image.new("RGBA", (round(px * 2.62), px), (*ink, 0))
    im.paste(logo, (0, 0), logo)
    im.paste(word, (round(px * 1.12), 0 if sub else round(px * 0.12)), word)
    if sub:
        t = art.text("microsystems", "Lato:semibold", px * 0.25, ink, 2)
        t = t.resize((round(px * 1.3), round(px * 0.24)), art.Image.LANCZOS)
        im.paste(t, (round(px * 1.14), round(px * 0.76)), t)
    return im


def hex_tile(path, w=512, h=296):
    """One repeat (two columns) of the 5 mm flat-topped hexagon mesh: 8.66 x 5 mm."""
    ss = 3
    im = art.Image.new("L", (w * ss, h * ss), 255)
    d = art.ImageDraw.Draw(im)
    k = w * ss / 8.66
    flat = 4.12  # hole across the flats, mm
    r = flat / math.sqrt(3)
    for i in range(-1, 4):
        for j in range(-1, 3):
            cx, cy = i * 4.33, (j + 0.5 * (i % 2)) * 5.0
            pts = [(cx + r * math.cos(math.radians(60 * n)), cy + r * math.sin(math.radians(60 * n))) for n in range(6)]
            d.polygon([(x * k, y * k) for x, y in pts], fill=0)
    a = im.resize((w, h), art.Image.LANCZOS)
    out = art.Image.new("RGBA", (w, h), (255, 255, 255, 255))
    out.putalpha(a)
    out.save(path)


class Sheet:
    """Drawing in millimetres, z up, optionally mirrored for a rear panel."""

    def __init__(self, x0, z0, w, h, k, ink, flip=False):
        self.x0, self.z0, self.w, self.h, self.k, self.flip = x0, z0, w, h, k, flip
        self.im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ink, 0))
        self.d = art.ImageDraw.Draw(self.im)
        self.c = (*ink, 255)

    def p(self, x, z):
        u = self.x0 + self.w - x if self.flip else x - self.x0
        return u * self.k, (self.z0 + self.h - z) * self.k

    def line(self, *pts, t=0.35):
        self.d.line([self.p(*q) for q in pts], fill=self.c, width=max(1, round(t * self.k)), joint="curve")

    def arc(self, x, z, r, a=0, b=360, t=0.35):
        u, v = self.p(x, z)
        q = r * self.k
        self.d.arc((u - q, v - q, u + q, v + q), a, b, fill=self.c, width=max(1, round(t * self.k)))

    def dot(self, x, z, r):
        u, v = self.p(x, z)
        q = r * self.k
        self.d.ellipse((u - q, v - q, u + q, v + q), fill=self.c)

    def poly(self, *pts):
        self.d.polygon([self.p(*q) for q in pts], fill=self.c)

    def text(self, s, x, z, mm, spec="Lato:bold"):
        self.d.text(self.p(x, z), s, font=art.font(spec, mm * self.k * 1.36), fill=self.c, anchor="mm")

    def rect(self, x, z, w, h, r=0.4, t=0.3):
        (u, v), k = self.p(x, z), self.k
        self.d.rounded_rectangle((u - w * k / 2, v - h * k / 2, u + w * k / 2, v + h * k / 2), r * k,
                                 outline=self.c, width=max(1, round(t * k)))  # fmt: skip

    def usb(self, x, z, s=1.0):
        f = -1 if self.flip else 1
        self.dot(x - f * 3 * s, z, 0.65 * s)
        self.line((x - f * 3 * s, z), (x + f * 2.4 * s, z), t=0.28)
        self.poly((x + f * 2.2 * s, z + 0.6 * s), (x + f * 3.4 * s, z), (x + f * 2.2 * s, z - 0.6 * s))
        self.line((x - f * 1.7 * s, z), (x - f * 0.5 * s, z + 1.2 * s), (x + f * 0.7 * s, z + 1.2 * s), t=0.28)
        self.line((x - f * 0.8 * s, z), (x + f * 0.4 * s, z - 1.2 * s), (x + f * 1.4 * s, z - 1.2 * s), t=0.28)
        self.dot(x + f * 0.9 * s, z + 1.2 * s, 0.42 * s)
        self.dot(x + f * 1.6 * s, z - 1.2 * s, 0.42 * s)

    def mic(self, x, z):
        self.line((x, z + 1.4), (x, z + 0.2), t=1.3)
        self.arc(x, z + 0.4, 1.4, 0, 180, 0.28)
        self.line((x, z - 1), (x, z - 2.2), t=0.28)
        self.line((x - 0.9, z - 2.2), (x + 0.9, z - 2.2), t=0.28)

    def port(self, x, z, out):
        """Circle with an arrow through it: line out / line in."""
        self.arc(x, z, 1.7, 40 if out else 220, 320 if out else 500, 0.3)
        f = -1
        a = x if out else x - f * 3.4
        self.line((a, z), (a + f * 3.4, z), t=0.3)
        e = a + f * 3.6
        self.line((e - f * 1, z + 0.9), (e, z), (e - f * 1, z - 0.9), t=0.3)


def front_icons():
    s = Sheet(*FRONT, 12, GREY)
    z = 360.4
    s.arc(-62.2, z - 0.2, 1.8, -50, 230, 0.32)
    s.line((-62.2, z), (-62.2, z + 2.2), t=0.32)
    s.rect(-51, z, 3.9, 4, 0.3, 0.28)
    s.text("OK", -51, z, 1.9, "Lato:black")
    for a, b, c in ((-34.6, -24.8, -14.9), (8.3, 19.3, 30.2)):
        for e, f in ((a, b - 4.6), (c, b + 4.6)):
            s.line((e, z - 3.4), (e, z - 0.4), (e + math.copysign(0.5, f - e), z), (f, z), t=0.3)
    s.usb(19.3, z)
    x = -24.8  # FireWire: a trefoil with a round body
    s.arc(x + 0.1, z - 0.5, 1.2, 0, 360, 0.45)
    for q in (-1, 1):
        s.line((x + q * 0.9, z + 0.4), (x + q * 2.1, z + 1.5), t=0.9)
        s.arc(x + q * 1.4, z + 0.4, 1.6, 200 if q < 0 else -90, 290 if q < 0 else -10, 0.25)
    s.line((x - 1.1, z - 2.2), (x + 1.2, z - 2.2), t=0.5)
    s.mic(48.4, z)
    x = 61.4
    s.arc(x, z + 0.4, 1.6, 180, 360, 0.3)
    for q in (-1, 1):
        s.line((x + q * 1.6, z + 0.5), (x + q * 1.3, z - 1.6), t=0.35)
        s.line((x + q * 1.2, z - 0.8), (x + q * 1.0, z - 2.0), t=0.8)
    return s.im


def io_top():
    cx, z0, w, h = IOTOP
    s = Sheet(cx - w / 2, z0, w, h, 10, GREY, True)
    s.line((74, 252), (54, 252), (53, 251), (53, 246), t=0.3)
    s.line((74, 225.6), (54, 225.6), (53, 226.6), (53, 231), t=0.3)
    s.rect(54.6, 242.6, 5.4, 3.8, 1.2, 0.3)
    s.line((55, 242.6), (49.6, 242.6), t=0.3)
    s.line((50.6, 243.5), (49.5, 242.6), (50.6, 241.7), t=0.3)
    s.text("ANALOG", 53, 237.8, 1.9)
    s.text("(HD 15)", 53, 233.8, 1.9)
    return s.im


def io_low():
    cx, z0, w, h = IOLOW
    s = Sheet(cx - w / 2, z0, w, h, 10, GREY, True)
    s.port(72.6, 206.6, True)
    s.port(60.4, 206.6, False)
    s.mic(47.2, 207)
    s.rect(69, 184, 15.8, 6, 0.8)
    s.usb(69, 184, 0.9)
    s.rect(53.8, 184, 11, 6, 0.8)
    for q in (-1, 1):
        s.line((53.8 + q * 1.6, 185.2), (53.8 + q * 2.8, 184), (53.8 + q * 1.6, 182.8), t=0.35)
    for q in (-1, 0, 1):
        s.dot(53.8 + q, 184, 0.28)
    s.rect(58.2, 171.6, 10, 13.4, 0.8)
    s.usb(57, 171.6, 0.9)
    return s.im


def slot_strip():
    w, h = SLOTS
    k = 5
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (168, 169, 173))
    d = art.ImageDraw.Draw(im)
    f = art.font("Lato:bold", 3.3 * k)
    names = ("PCI-E 1", "PCI 1", "PCI 2", "PCI 3", "PCI 4", "PCI-E 2", "PCI-E 3")
    for i, s in enumerate(names):
        a, b = s.split()
        dark = "E" in a
        y = (1.6 + i * 20.3) * k
        box = (-0.5 * k, y, 13.6 * k, y + 12.6 * k)
        d.rounded_rectangle(box, 1.6 * k, fill=(104, 107, 113) if dark else None, outline=(118, 120, 126), width=2)
        c = (180, 182, 186) if dark else (104, 106, 112)
        d.text((6.6 * k, y + 4 * k), a, font=f, fill=c, anchor="mm")
        d.text((6.6 * k, y + 8.7 * k), b, font=f, fill=c, anchor="mm")
    return im


def label():
    """Asset label. The numbers of the photographed machine are left out."""
    im = art.Image.new("RGB", (400, 316), (232, 232, 230))
    d = art.ImageDraw.Draw(im)
    f = art.font("Lato:medium", 28)
    seed = 9
    for y, s, w in ((8, "SunSN:", 310), (90, "SunPN: 380-1227-01", 340), (178, "MAC ID:", 360)):
        x = 26
        while x < w:
            seed = (seed * 73 + 41) % 1009
            b = 1 + seed % 5
            d.rectangle((x, y, x + b, y + 42), fill=(60, 58, 60))
            x += b + 2 + (seed // 7) % 5
        d.text((26, y + 45), s, font=f, fill=(60, 60, 62))
    d.text((26, 274), "ASSEMBLED IN CHINA", font=art.font("Lato:medium", 24), fill=(60, 60, 62))
    return im


def badge():
    im = art.Image.new("RGB", (900, 460), (76, 96, 118))
    d = art.ImageDraw.Draw(im)
    for i in range(460):
        q = i / 460
        d.line((0, i, 900, i), fill=(round(84 - 12 * q), round(105 - 14 * q), round(127 - 15 * q)))
    dark = brand(268, (44, 57, 72))
    im.paste(dark, (105, 75), dark)
    lit = brand(268, (206, 208, 210))
    im.paste(lit, (100, 70), lit)
    return im


def opteron():
    im = art.Image.new("RGB", (240, 300), (226, 228, 228))
    d = art.ImageDraw.Draw(im)
    d.rectangle((8, 8, 231, 291), fill=(34, 38, 40))
    d.rectangle((8, 234, 231, 291), fill=(28, 112, 72))
    f = art.font("Lato:black", 52)
    d.text((16, 44), "AMD", font=f, fill=(235, 238, 238), anchor="lm")
    d.polygon([(160, 20), (216, 20), (216, 76), (198, 58), (198, 38), (178, 38)], fill=(40, 150, 92))
    d.polygon([(160, 44), (160, 72), (188, 72), (174, 58)], fill=(40, 150, 92))
    d.arc((14, 90, 226, 222), 150, 480, fill=(235, 238, 238), width=9)
    t = art.text("64", "Lato:black:italic", 120, (240, 242, 242), 2)
    t = t.resize((150, 92), art.Image.LANCZOS)
    im.paste(t, (46, 110), t)
    d.text((120, 262), "Opteron", font=art.font("Lato:bold", 44), fill=(235, 240, 238), anchor="mm")
    return im


def nameplate():
    im = art.Image.new("RGB", (900, 116), (164, 165, 166))
    d = art.ImageDraw.Draw(im)
    d.line((0, 3, 900, 3), fill=(200, 201, 202), width=6)
    d.text((450, 58), "Ultra 20", font=art.font("Lato:medium", 82), fill=(92, 93, 95), anchor="mm")
    return im


def leds():
    k = 11
    im = art.Image.new("RGB", (round(LEDS[0] * k), round(LEDS[1] * k)), (171, 181, 193))
    d = art.ImageDraw.Draw(im)
    f = art.font("Lato:bold", 2.0 * k * 1.36)
    y = im.height / 2
    d.text((2.4 * k, y), "UNIX Keyboard", font=f, fill=(48, 56, 68), anchor="lm")
    for s, x in (("Num Lock", 68), ("Caps Lock", 86.5), ("Scroll Lock", 105), ("Compose", 123)):
        d.ellipse(((x - 0.9) * k, y - 0.9 * k, (x + 0.9) * k, y + 0.9 * k), fill=(70, 96, 72))
        d.text(((x + 2.4) * k, y), s, font=f, fill=(48, 56, 68), anchor="lm")
    return im


def osd():
    """Button strip under the screen; 111 x 9 mm."""
    k = 10
    im = art.Image.new("RGBA", (111 * k, 9 * k), (*GREY, 0))
    d = art.ImageDraw.Draw(im)
    f, c = art.font("Lato:bold", 1.9 * k * 1.36), (*GREY, 255)
    for s, x in (("MENU/EXIT", 14), ("SELECT/1↔2", 48), ("RESET", 72)):
        d.text((x * k, 4.5 * k), s, font=f, fill=c, anchor="mm")
    x, y, r = 101 * k, 4.7 * k, 1.5 * k
    d.arc((x - r, y - r, x + r, y + r), -50, 230, fill=c, width=5)
    d.line((x, y - 1.8 * k, x, y), fill=c, width=5)
    return im


def type7_keys():
    """The Type 5 UNIX layout with the status lights moved off the keys to the strip."""
    keys = sun.type5_keys()
    for k in keys:
        if any(i[0] == "t" and len(str(i[4])) > 2 for i in k.items):
            k.items = [i for i in k.items if not (i[0] == "dot" and i[3] > 1)]
        if k.y < 0:
            k.y = -kb.U - 4.8
    return keys


def artwork(a):
    hex_tile(f"{a}/u20_mesh.png")
    at, out = art.Atlas(2048, 1024), {}

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    io = art.Image.new("RGBA", (480, 250), (*GREY, 0))
    b = brand(170, GREY)
    io.paste(b, (18, 0), b)
    art.ImageDraw.Draw(io).text((240, 216), "www.sun.com", font=art.font("Lato:bold", 44), fill=(*GREY, 255), anchor="mm")
    for name, pic in (("side", brand(440, INK)), ("iolow", io_low()), ("iotop", io_top()), ("front", front_icons()),
                      ("teal", brand(150, TEAL)), ("osd", osd()), ("ioname", io),
                      ("violet", brand(150, (84, 88, 160)))):  # fmt: skip
        put(name, pic)
    at.im.save(f"{a}/u20_decals.png")
    pr = art.Atlas(2048, 1024, (200, 200, 200, 255))
    for name, pic in (("slots", slot_strip()), ("badge", badge().resize((720, 368), art.Image.LANCZOS)),
                      ("name", nameplate().resize((720, 93), art.Image.LANCZOS)), ("label", label()),
                      ("leds", leds()), ("opteron", opteron())):  # fmt: skip
        put(name, pic, pr)
    for name, c in SWATCH.items():
        put("sw_" + name, art.Image.new("RGB", (16, 16), c), pr)
    pr.im.convert("RGB").save(f"{a}/u20_print.png")
    out["type7"] = kb.legends(type7_keys(), f"{a}/type7.png", (52, 54, 58), "Lato:medium", sun.TOPCUT)
    return out
