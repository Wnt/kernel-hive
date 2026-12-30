"""Drawing in millimetres for the IBM z14: a picture and, with every stroke, its map of roughness and metalness."""

import os

import art
from art import Image

FONTS = os.environ.get("HQ_FONTS", "")
SS = 2

# name: colour, roughness, metalness
C = {
    "steel": ((164, 161, 153), 0.36, 0.4), "steel2": ((136, 134, 128), 0.42, 0.4), "bright": ((205, 205, 202), 0.26, 0.55), "zinc": ((112, 128, 131), 0.42, 0.4),
    "black": ((27, 27, 29), 0.55, 0.0), "black2": ((40, 40, 43), 0.5, 0.0), "void": ((7, 7, 8), 0.9, 0.0), "dark": ((16, 16, 18), 0.7, 0.0), "grey": ((104, 104, 106), 0.5, 0.0),
    "blue": ((82, 104, 196), 0.42, 0.0), "blue2": ((58, 76, 158), 0.45, 0.0), "arrow": ((44, 98, 176), 0.45, 0.0), "white": ((226, 225, 218), 0.5, 0.0), "yellow": ((226, 188, 28), 0.45, 0.0),
    "red": ((196, 36, 48), 0.45, 0.0), "green": ((54, 158, 96), 0.45, 0.0), "ink": ((26, 26, 28), 0.55, 0.0), "pale": ((186, 186, 178), 0.5, 0.0), "gold": ((176, 150, 84), 0.4, 0.4),
}  # fmt: skip
# plain colours for wires, handles and frames
FLAT = {
    "zx_black": "black", "zx_black2": "black2", "zx_void": "void", "zx_steel": "steel", "zx_steel2": "steel2", "zx_bright": "bright", "zx_zinc": "zinc", "zx_blue": "blue", "zx_blue2": "blue2",
    "zx_white": "white", "zx_yellow": "yellow", "zx_red": "red", "zx_green": "green", "zx_grey": "grey", "zx_gold": "gold",
    "zx_foam": ((30, 30, 32), 0.92, 0.0), "zx_cord": ((22, 22, 24), 0.42, 0.0), "zx_aqua": ((62, 176, 172), 0.45, 0.0), "zx_orange": ((226, 104, 30), 0.45, 0.0), "zx_lilac": ((128, 126, 140), 0.45, 0.0),
    "zx_seam": ((150, 150, 150), 0.4, 0.2), "zx_deep": ((20, 20, 23), 0.6, 0.0), "zx_logo": ((62, 62, 66), 0.4, 0.0), "zx_lens": ((44, 58, 46), 0.25, 0.0), "zx_amber": ((96, 60, 24), 0.3, 0.0),
    "zx_trim": ((112, 110, 106), 0.36, 0.4), "zx_edge": ((58, 58, 62), 0.45, 0.0),
}  # fmt: skip


def look(c):
    return C[c] if isinstance(c, str) else c


def font(name, px):
    return art.ImageFont.truetype(f"{FONTS}/{name}", max(round(px), 4))


class Pic:
    """w x h mm at k pixels a millimetre; x to the right, z upwards from the lower edge."""

    def __init__(self, w, h, k, ground="black"):
        self.w, self.h, self.k, self.q = w, h, k, k * SS
        size = (round(w * self.q), round(h * self.q))
        c, r, m = look(ground)
        self.im, self.sh = Image.new("RGB", size, c), Image.new("RGB", size, (255, round(r * 255), round(m * 255)))
        self.d, self.g = art.ImageDraw.Draw(self.im), art.ImageDraw.Draw(self.sh)

    def _px(self, pts):
        return [(x * self.q, (self.h - z) * self.q) for x, z in pts]

    def poly(self, pts, c):
        c, r, m = look(c)
        p = self._px(pts)
        self.d.polygon(p, fill=c)
        self.g.polygon(p, fill=(255, round(r * 255), round(m * 255)))

    def box(self, x0, z0, x1, z1, c, r=0.0, line=None, wide=0.6):
        col, ro, me = look(c)
        (a, b), (e, f) = self._px([(x0, z1), (x1, z0)])
        if e - a < 1 or f - b < 1:
            e, f = max(e, a + 1), max(f, b + 1)
        self.d.rounded_rectangle((a, b, e, f), r * self.q, fill=col)
        self.g.rounded_rectangle((a, b, e, f), r * self.q, fill=(255, round(ro * 255), round(me * 255)))
        if line:
            self.d.rounded_rectangle(
                (a, b, e, f), r * self.q, outline=look(line)[0], width=max(1, round(wide * self.q))
            )

    def disc(self, x, z, r, c, line=None, wide=0.6):
        self.box(x - r, z - r, x + r, z + r, c, r, line, wide)

    def screw(self, x, z, r=3.0, c="bright"):
        self.disc(x, z, r + 0.8, "steel2")
        self.disc(x, z, r, c)
        self.disc(x, z, r * 0.45, "dark")

    def line(self, pts, c, wide):
        col, r, m = look(c)
        p = self._px(pts)
        w = max(1, round(wide * self.q))
        self.d.line(p, fill=col, width=w, joint="curve")
        self.g.line(p, fill=(255, round(r * 255), round(m * 255)), width=w, joint="curve")

    def text(self, s, x, z, size, c="white", face="BarlowSemi-Medium.ttf", a="mm", turn=0):
        col = look(c)[0]
        f = font(face, size * 1.43 * self.q)
        if not turn:
            self.d.text((x * self.q, (self.h - z) * self.q), s, font=f, fill=col, anchor=a)
            return
        b = f.getbbox(s)
        t = Image.new("L", (b[2] - b[0] + 4, b[3] - b[1] + 4), 0)
        art.ImageDraw.Draw(t).text((2 - b[0], 2 - b[1]), s, font=f, fill=255)
        t = t.rotate(turn, expand=True)
        self.im.paste(col, (round(x * self.q - t.width / 2), round((self.h - z) * self.q - t.height / 2)), t)

    def grid(self, x0, z0, x1, z1, px, pz, hx, hz, c="void", r=0.0):
        """Perforation: holes hx x hz on a px x pz pitch."""
        nx, nz = max(1, int((x1 - x0) / px)), max(1, int((z1 - z0) / pz))
        ox, oz = x0 + (x1 - x0 - (nx - 1) * px) / 2, z0 + (z1 - z0 - (nz - 1) * pz) / 2
        for i in range(nx):
            for j in range(nz):
                x, z = ox + i * px, oz + j * pz
                self.box(x - hx / 2, z - hz / 2, x + hx / 2, z + hz / 2, c, r)

    def honey(self, x0, z0, x1, z1, p, r, c="void"):
        """Round holes, every other row shifted by half."""
        j, z = 0, z0 + p / 2
        while z < z1:
            x = x0 + p / 2 + (p / 2 if j % 2 else 0)
            while x < x1:
                self.disc(x, z, r, c)
                x += p
            j, z = j + 1, z + p * 0.87

    def print_lines(self, x0, z0, x1, z1, n, c="grey", seed=1, wide=0.7):
        """Small print too small to read in any picture: grey rows, no words."""
        import random

        rnd = random.Random(seed)
        for i in range(n):
            z = z1 - (i + 0.5) * (z1 - z0) / n
            x = x0
            while x < x1 - 2:
                e = min(x1, x + rnd.uniform(3, 11))
                self.box(x, z - wide / 2, e, z + wide / 2, c)
                x = e + 1.2

    def bars(self, x0, z0, x1, z1, seed=2, c="ink"):
        import random

        rnd, x = random.Random(seed), x0
        while x < x1:
            w = rnd.choice((0.4, 0.4, 0.8, 1.2))
            self.box(x, z0, min(x + w, x1), z1, c)
            x += w + rnd.choice((0.5, 0.9))

    def warn(self, x, z, s):
        """Yellow triangle with a dark rim."""
        self.poly([(x - s / 2, z - s * 0.4), (x + s / 2, z - s * 0.4), (x, z + s * 0.47)], "ink")
        self.poly([(x - s * 0.38, z - s * 0.33), (x + s * 0.38, z - s * 0.33), (x, z + s * 0.33)], "yellow")
        self.line([(x, z + s * 0.12), (x, z - s * 0.12)], "ink", s * 0.07)
        self.disc(x, z - s * 0.23, s * 0.045, "ink")

    def ibm(self, x, z, h, c="white"):
        """The striped mark, x and z its lower left corner."""
        for p in ibm_bars():
            self.poly([(x + u * h, z + v * h) for u, v in p], c)

    def done(self):
        size = (round(self.w * self.k), round(self.h * self.k))
        return self.im.resize(size, Image.LANCZOS), self.sh.resize(size, Image.LANCZOS)


def ibm_bars():
    """The eight-bar IBM mark as convex pieces, one unit high and 2.5 wide."""
    rows = [
        [(0, 194), (222, 440), (512, 663), (849, 1000)], [(0, 194), (222, 482), (512, 677), (835, 1000)], [(56, 139), (278, 361), (416, 494), (567, 692), (820, 945)],
        [(56, 139), (278, 466), (567, 706), (806, 945)], [(56, 139), (278, 466), (567, 650), (658, 854), (862, 945)], [(56, 139), (278, 361), (416, 494), (567, 650), (690, 822), (862, 945)],
        [(0, 194), (222, 482), (512, 650), (706, 806), (862, 1000)], [(0, 194), (222, 440), (512, 650), (722, 790), (862, 1000)],
    ]  # fmt: skip
    slant = {(0, 663): 5, (1, 677): 5, (2, 692): 5, (3, 706): 5, (0, 849): -5, (1, 835): -5, (2, 820): -5, (3, 806): -5, (4, 658): 5, (5, 690): 5, (6, 706): 5, (7, 722): 16,
             (4, 854): -5, (5, 822): -5, (6, 806): -5, (7, 790): -16, (0, 440): 24, (1, 482): 8, (6, 482): -8, (7, 440): -24, (3, 466): -12, (4, 466): 12}  # fmt: skip
    out = []
    pitch, bar = 1 / 7.56, 0.56 / 7.56
    for i, row in enumerate(rows):
        t = 1 - i * pitch
        b = t - bar
        for x0, x1 in row:
            s0, s1 = slant.get((i, x0), 0), slant.get((i, x1), 0)
            out.append([(x / 400, v) for x, v in ((x0 + s0, b), (x1 + s1, b), (x1, t), (x0, t))])
    return out
