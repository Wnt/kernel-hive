"""First picture of the GRAPHIC-2: a drawing of my own in the manner of Space Travel, the game of 1969 for which this display was used. Lines
and points only, as the vector display makes them; nothing is copied. Run by the art stage, which writes graphic2_screen.webp beside
this file. The emulator later puts its own picture in the same place."""

import math
import pathlib

import art

W, H = 1440, 1080
SS = 2
INK = (196, 232, 204)

# strokes of the vector letters on a grid 4 wide and 6 high
LETTERS = {
    "0": ["0,0 4,0 4,6 0,6 0,0"], "1": ["1,1 2,0 2,6"], "2": ["0,0 4,0 4,3 0,3 0,6 4,6"], "3": ["0,0 4,0 4,6 0,6", "1,3 4,3"], "4": ["0,0 0,3 4,3", "4,0 4,6"],
    "5": ["4,0 0,0 0,3 4,3 4,6 0,6"], "7": ["0,0 4,0 1,6"], "-": ["1,3 3,3"], "a": ["0,6 0,2 2,0 4,2 4,6", "0,4 4,4"], "e": ["4,0 0,0 0,6 4,6", "0,3 3,3"],
    "h": ["0,0 0,6", "4,0 4,6", "0,3 4,3"], "m": ["0,6 0,0 2,3 4,0 4,6"], "n": ["0,6 0,0 4,6 4,0"], "o": ["1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0"],
    "r": ["0,6 0,0 3,0 4,1 4,2 3,3 0,3", "2,3 4,6"], "t": ["0,0 4,0", "2,0 2,6"],
}  # fmt: skip


class Tube:
    def __init__(self):
        self.im = art.Image.new("L", (W * SS, H * SS), 0)
        self.d = art.ImageDraw.Draw(self.im)

    def line(self, pts, level=225, w=3.4):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=level, width=round(w * SS), joint="curve")
        for x, y in (pts[0], pts[-1]):  # the beam rests at the ends of a line
            self.dot(x, y, min(255, level + 40), w * 0.75)

    def dot(self, x, y, level=230, r=2.6):
        self.d.ellipse([(q + s * r) * SS for s in (-1, 1) for q in (x, y)], fill=level)

    def arc(self, x, y, r, a0, a1, level=200):
        n = max(8, round(abs(a1 - a0) / 7))
        t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
        self.line([(x + r * math.cos(q), y + r * math.sin(q)) for q in t], level)

    def text(self, s, x, y, k=4.4, level=230):
        for c in s:
            for stroke in LETTERS.get(c, ()):
                self.line(
                    [(x + float(a) * k, y + float(b) * k) for a, b in (p.split(",") for p in stroke.split())],
                    level,
                    2.9,
                )
            x += 6.2 * k


def draw():
    t = Tube()
    # the planet below, its dark side left out, a landing place and the moon above
    t.arc(620, 1290, 560, 212, 328, 210)
    for a, b in ((236, 26), (252, 40), (283, 30), (301, 22)):  # hills on the horizon
        q = math.radians(a)
        c, s = math.cos(q), math.sin(q)
        x, y = 620 + 560 * c, 1290 + 560 * s
        t.line([(x + s * b, y - c * b), (x + c * b * 0.6, y + s * b * 0.6), (x - s * b, y + c * b)], 150)
    t.text("earth", 556, 812)
    t.arc(1010, 300, 74, 0, 360, 200)
    t.text("moon", 962, 398)
    t.arc(395, 235, 15, 0, 360, 190)
    # ship, always in the middle, with its thrust
    x, y, q = 720, 540, math.radians(-38)
    turn = lambda a, b: (x + a * math.cos(q) - b * math.sin(q), y + a * math.sin(q) + b * math.cos(q))  # noqa: E731
    t.line([turn(26, 0), turn(-16, -13), turn(-8, 0), turn(-16, 13), turn(26, 0)], 255, 3.8)
    t.line([turn(-14, 0), turn(-44, 0)], 190)
    for i in range(1, 22):  # the way it has come, as points
        a = i / 21
        t.dot(720 - 300 * a - 30 * a * a, 540 + 40 * a + 200 * a * a, round(220 - 130 * a), 2.5)
    for px, py in (
        (250, 420),
        (330, 640),
        (505, 130),
        (690, 205),
        (850, 120),
        (1190, 520),
        (1130, 690),
        (560, 350),
        (905, 640),
        (1240, 330),
        (200, 560),
        (460, 480),
    ):
        t.dot(px, py, 170, 2.3)
    # scale and speed at the edge of the picture
    t.text("-04", 236, 742)
    t.text("0275", 1090, 800)
    core = t.im.resize((W, H), art.Image.LANCZOS)
    glow = blur(core)
    lit = art.Image.new("RGB", (W, H), (9, 13, 11))
    lit = add(add(lit, glow, 0.55), core, 1.0)
    out = pathlib.Path(__file__).with_name("graphic2_screen.webp")
    lit.save(out, quality=88, method=6)
    return out


def blur(im):
    from PIL import ImageFilter

    return im.filter(ImageFilter.GaussianBlur(5))


def add(im, light, k):
    from PIL import ImageChops

    return ImageChops.add(im, art.Image.merge("RGB", [light.point(lambda v, c=c: round(v * k * c / 255)) for c in INK]))
