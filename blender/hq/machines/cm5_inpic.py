"""Pictures drawn in millimetres, each with its map of roughness and metalness, for the inside of the CM-5."""

import os

from art import Image, ImageDraw, ImageFont

SS = 2
SCALE = 0.875  # of the sharpness that every picture asks for: the sheet has to stay small enough for a phone
FACE = "BarlowSemi-Medium.ttf"

# colour, roughness, metalness
LOOK = {
    "zinc": ((138, 141, 139), 0.5, 0.35), "steel": ((128, 131, 130), 0.42, 0.45), "bright": ((206, 207, 204), 0.28, 0.55), "tin": ((190, 191, 186), 0.34, 0.4), "copper": ((178, 108, 62), 0.34, 0.6), "gold": ((206, 168, 82), 0.3, 0.55),
    "black": ((27, 27, 29), 0.55, 0), "dark": ((40, 41, 43), 0.6, 0), "case": ((62, 62, 66), 0.5, 0), "void": ((8, 8, 9), 0.9, 0), "chip": ((36, 36, 39), 0.5, 0), "chip2": ((96, 98, 102), 0.5, 0), "white": ((224, 222, 212), 0.5, 0), "ink": ((212, 216, 206), 0.5, 0),
    "brown": ((98, 58, 42), 0.55, 0), "brown2": ((64, 39, 31), 0.6, 0), "socket": ((78, 58, 50), 0.55, 0), "foam": ((74, 68, 60), 0.95, 0), "red": ((186, 34, 28), 0.35, 0), "lens": ((196, 40, 34), 0.25, 0), "green": ((38, 58, 46), 0.45, 0),
    "tantal": ((226, 164, 62), 0.45, 0), "orange": ((222, 78, 36), 0.45, 0), "pale": ((222, 208, 160), 0.45, 0), "blue": ((58, 112, 170), 0.45, 0), "pico": ((112, 114, 118), 0.5, 0), "amber": ((178, 178, 60), 0.35, 0), "ceramic": ((92, 82, 90), 0.42, 0),
    "cap": ((178, 146, 108), 0.5, 0), "res": ((34, 34, 38), 0.45, 0), "grey": ((104, 104, 106), 0.5, 0), "paper": ((222, 220, 208), 0.6, 0), "cream": ((214, 206, 184), 0.5, 0), "yellow": ((222, 186, 40), 0.45, 0),
    "wire_k": ((24, 24, 26), 0.45, 0), "wire_w": ((216, 216, 210), 0.45, 0), "wire_g": ((36, 122, 66), 0.45, 0), "wire_r": ((178, 34, 30), 0.45, 0), "wire_b": ((40, 72, 150), 0.45, 0), "cable": ((134, 136, 138), 0.5, 0), "wrap": ((226, 214, 206), 0.4, 0),
    "alu": ((156, 158, 160), 0.32, 0.6), "plate": ((132, 135, 134), 0.45, 0.35), "guide": ((94, 104, 100), 0.45, 0.2),
}  # fmt: skip


def look(c):
    return LOOK[c] if isinstance(c, str) else c


class Pic:
    """w x h mm, k pixels a millimetre; x to the right, y upwards from the lower edge."""

    def __init__(self, w, h, k, ground="black"):
        k *= SCALE
        self.w, self.h, self.k, self.q = w, h, k, k * SS
        size = (round(w * self.q), round(h * self.q))
        c, r, m = look(ground)
        self.im, self.sh = Image.new("RGB", size, c), Image.new("RGB", size, (255, round(r * 255), round(m * 255)))
        self.d, self.g = ImageDraw.Draw(self.im), ImageDraw.Draw(self.sh)

    def px(self, pts):
        return [(x * self.q, (self.h - y) * self.q) for x, y in pts]

    def poly(self, pts, c):
        c, r, m = look(c)
        p = self.px(pts)
        self.d.polygon(p, fill=c)
        self.g.polygon(p, fill=(255, round(r * 255), round(m * 255)))

    def box(self, x0, y0, x1, y1, c, r=0.0):
        col, ro, me = look(c)
        (a, b), (e, f) = self.px([(x0, y1), (x1, y0)])
        e, f = max(e, a + 1), max(f, b + 1)
        for d, fill in ((self.d, col), (self.g, (255, round(ro * 255), round(me * 255)))):
            if r:
                d.rounded_rectangle((a, b, e, f), r * self.q, fill=fill)
            else:
                d.rectangle((a, b, e, f), fill=fill)

    def rect(self, x, y, w, h, c, r=0.0):
        self.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2, c, r)

    def disc(self, x, y, r, c):
        self.box(x - r, y - r, x + r, y + r, c, r)

    def line(self, pts, c, wide):
        col, r, m = look(c)
        p, w = self.px(pts), max(1, round(wide * self.q))
        self.d.line(p, fill=col, width=w, joint="curve")
        self.g.line(p, fill=(255, round(r * 255), round(m * 255)), width=w, joint="curve")

    def frame(self, x0, y0, x1, y1, c="ink", wide=0.3):
        self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], c, wide)

    def text(self, s, x, y, size, c="ink", turn=0):
        f = ImageFont.truetype(f"{os.environ.get('HQ_FONTS', '')}/{FACE}", max(4, round(size * 1.43 * self.q)))
        b = f.getbbox(s)
        t = Image.new("L", (b[2] - b[0] + 4, b[3] - b[1] + 4), 0)
        ImageDraw.Draw(t).text((2 - b[0], 2 - b[1]), s, font=f, fill=255)
        t = t.rotate(turn, expand=True)
        self.im.paste(look(c)[0], (round(x * self.q - t.width / 2), round((self.h - y) * self.q - t.height / 2)), t)

    def done(self):
        size = (round(self.w * self.k), round(self.h * self.k))
        return self.im.resize(size, Image.LANCZOS), self.sh.resize(size, Image.LANCZOS)
