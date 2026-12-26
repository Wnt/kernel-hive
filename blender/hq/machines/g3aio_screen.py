"""First picture of the Power Macintosh G3 All-in-One: the desktop of Mac OS 8.1 just after starting, 800 x 600. Drawn here from
descriptions and photographs of the system: Platinum windows, icons and pattern are my own drawing, none of it is a copied bitmap.
Run by the art stage, which writes g3aio_screen.webp beside this file."""

import pathlib

import art

W, H = 800, 600
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
GREY, LIGHT, DARK, MID = (221, 221, 221), (238, 238, 238), (136, 136, 136), (187, 187, 187)
BLUE, PALE = (102, 102, 153), (204, 204, 255)
CHICAGO, GENEVA = "Nimbus Sans:bold", "Nimbus Sans"


def _pattern(im):
    """A calm blue-green ground with a faint weave, as the default desktop pictures of the time."""
    px = im.load()
    for y in range(H):
        for x in range(W):
            k = ((x // 2 + y // 2) % 4 == 0) * 6 + ((x - y) % 16 < 2) * 5
            px[x, y] = (86 + k, 118 + k, 150 + k)


class Desk:
    def __init__(self):
        self.im = art.Image.new("RGB", (W, H))
        _pattern(self.im)
        self.d = art.ImageDraw.Draw(self.im)

    def text(self, x, y, s, px=12, font=GENEVA, ink=BLACK, anchor="ls"):
        self.d.text((x, y), s, font=art.font(font, px), fill=ink, anchor=anchor)

    def frame(self, x0, y0, x1, y1, fill=GREY):
        d = self.d
        d.rectangle((x0, y0, x1, y1), fill=fill, outline=BLACK)
        d.line((x0 + 1, y1 - 1, x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=WHITE)
        d.line((x0 + 2, y1 - 1, x1 - 1, y1 - 1, x1 - 1, y0 + 2), fill=DARK)

    def menu(self):
        d = self.d
        d.rectangle((0, 0, W, 19), fill=GREY)
        d.line((0, 0, W, 0), fill=WHITE)
        d.line((0, 19, W, 19), fill=DARK)
        d.line((0, 20, W, 20), fill=BLACK)
        from apple_art import rainbow

        a = rainbow(15)
        self.im.paste(a, (14, 2), a)
        x = 40
        for w in ("File", "Edit", "View", "Special", "Help"):
            self.text(x, 14, w, 13, CHICAGO)
            x += art.font(CHICAGO, 13).getlength(w) + 16
        self.text(W - 112, 14, "9:41 AM", 12, CHICAGO, anchor="rs")
        d.line((W - 104, 3, W - 104, 16), fill=DARK)
        d.line((W - 103, 3, W - 103, 16), fill=WHITE)
        self.face(W - 94, 3, 13)
        self.text(W - 74, 14, "Finder", 13, CHICAGO)

    def face(self, x, y, s):
        """The two-tone smiling face of the Finder."""
        d = self.d
        d.rectangle((x, y, x + s, y + s), fill=PALE, outline=BLACK)
        d.rectangle((x + 1, y + 1, x + s // 2, y + s - 1), fill=BLUE)
        for ex in (0.27, 0.73):
            d.line((x + ex * s, y + 0.25 * s, x + ex * s, y + 0.42 * s), fill=BLACK)
        d.arc((x + 0.2 * s, y + 0.4 * s, x + 0.8 * s, y + 0.86 * s), 20, 160, fill=BLACK)

    def label(self, cx, y, s, on=False):
        w = art.font(GENEVA, 11).getlength(s)
        self.d.rectangle((cx - w / 2 - 3, y - 10, cx + w / 2 + 3, y + 3), fill=BLACK if on else WHITE)
        self.text(cx, y, s, 11, ink=WHITE if on else BLACK, anchor="ms")

    def disk(self, cx, y, s):
        d = self.d
        d.polygon([(cx - 16, y + 12), (cx - 10, y + 6), (cx + 18, y + 6), (cx + 12, y + 12)], fill=LIGHT, outline=BLACK)
        d.rectangle((cx - 16, y + 12, cx + 12, y + 24), fill=MID, outline=BLACK)
        d.polygon([(cx + 12, y + 12), (cx + 18, y + 6), (cx + 18, y + 18), (cx + 12, y + 24)], fill=DARK, outline=BLACK)
        d.rectangle((cx + 5, y + 19, cx + 8, y + 21), fill=(90, 200, 90))
        d.line((cx - 13, y + 17, cx + 2, y + 17), fill=WHITE)
        self.label(cx, y + 38, s)

    def folder(self, cx, y, s, mark=None):
        d = self.d
        d.polygon(
            [
                (cx - 15, y + 26),
                (cx - 15, y + 6),
                (cx - 13, y + 3),
                (cx - 4, y + 3),
                (cx - 2, y + 6),
                (cx + 14, y + 6),
                (cx + 14, y + 26),
            ],
            fill=(170, 170, 238),
            outline=BLACK,
        )
        d.line((cx - 14, y + 9, cx + 13, y + 9), fill=(204, 204, 255))
        d.line((cx - 14, y + 25, cx + 13, y + 25), fill=(119, 119, 187))
        if mark == "system":
            self.face(cx - 6, y + 11, 12)
        elif mark == "apps":
            d.polygon([(cx, y + 11), (cx + 6, y + 23), (cx - 6, y + 23)], outline=BLACK, fill=WHITE)
        elif mark == "net":
            d.ellipse((cx - 6, y + 11, cx + 6, y + 23), outline=BLACK, fill=(150, 200, 230))
            d.line((cx, y + 11, cx, y + 23), fill=BLACK)
            d.line((cx - 6, y + 17, cx + 6, y + 17), fill=BLACK)
        self.text(cx, y + 39, s, 10, anchor="ms")

    def trash(self, cx, y):
        d = self.d
        d.polygon([(cx - 10, y + 7), (cx + 10, y + 7), (cx + 8, y + 30), (cx - 8, y + 30)], fill=MID, outline=BLACK)
        d.ellipse((cx - 12, y + 2, cx + 12, y + 9), fill=LIGHT, outline=BLACK)
        for x in (-5, 0, 5):
            d.line((cx + x, y + 11, cx + x * 0.8, y + 28), fill=DARK)
        d.rectangle((cx - 3, y, cx + 3, y + 2), fill=MID, outline=BLACK)
        self.label(cx, y + 43, "Trash")

    def window(self, x0, y0, x1, y1, title, info):
        d = self.d
        self.d.rectangle((x0 + 2, y0 + 2, x1 + 1, y1 + 1), fill=(40, 52, 66))
        self.frame(x0, y0, x1, y1)
        for i in range(6):  # ribs of the title bar
            y = y0 + 5 + i * 2
            d.line((x0 + 22, y, x1 - 42, y), fill=WHITE if i % 1 else LIGHT)
            d.line((x0 + 22, y + 1, x1 - 42, y + 1), fill=DARK)
        w = art.font(CHICAGO, 13).getlength(title)
        cx = (x0 + x1) / 2
        d.rectangle((cx - w / 2 - 20, y0 + 3, cx + w / 2 + 8, y0 + 18), fill=GREY)
        d.rectangle((cx - w / 2 - 15, y0 + 7, cx - w / 2 - 3, y0 + 15), fill=MID, outline=BLACK)
        self.text(cx, y0 + 16, title, 13, CHICAGO, anchor="ms")
        for bx in (x0 + 6, x1 - 34, x1 - 18):
            d.rectangle((bx, y0 + 5, bx + 11, y0 + 16), fill=MID, outline=BLACK)
            d.line((bx + 2, y0 + 14, bx + 2, y0 + 7, bx + 9, y0 + 7), fill=WHITE)
        d.line((x1 - 34, y0 + 9, x1 - 26, y0 + 9), fill=BLACK)
        d.rectangle((x1 - 18, y0 + 8, x1 - 10, y0 + 13), outline=BLACK)
        self.text(cx, y0 + 33, info, 10, anchor="ms")
        ix0, iy0, ix1, iy1 = x0 + 6, y0 + 39, x1 - 22, y1 - 22
        d.rectangle((ix0, iy0, ix1, iy1), fill=WHITE, outline=BLACK)
        # scroll bars
        d.rectangle((ix1, iy0, ix1 + 15, iy1), fill=LIGHT, outline=BLACK)
        d.rectangle((ix0, iy1, ix1, iy1 + 15), fill=LIGHT, outline=BLACK)
        for ax, ay, pts in (
            (ix1, iy1 - 15, ((4, 6), (12, 6), (8, 10))),
            (ix1, iy1 - 30, ((4, 10), (12, 10), (8, 6))),
            (ix1 - 15, iy1, ((6, 4), (6, 12), (10, 8))),
            (ix1 - 30, iy1, ((10, 4), (10, 12), (6, 8))),
        ):
            self.frame(ax, ay, ax + 15, ay + 15)
            d.polygon([(ax + px, ay + py) for px, py in pts], fill=DARK)
        for i in range(3):
            d.line((x1 - 14 + i * 4, y1 - 5, x1 - 5, y1 - 14 + i * 4), fill=DARK)

    def strip(self):
        """The control strip, folded out at the lower left."""
        y0, y1 = H - 30, H - 6
        self.frame(-2, y0, 168, y1)
        d = self.d
        for i in range(5):
            x = 14 + i * 29
            self.frame(x, y0 + 2, x + 27, y1 - 2)
        d.rectangle((20, y0 + 8, 31, y0 + 16), fill=(120, 170, 210), outline=BLACK)
        d.polygon([(50, y0 + 10), (53, y0 + 10), (57, y0 + 6), (57, y0 + 18), (53, y0 + 14), (50, y0 + 14)], fill=BLACK)
        for r in (4, 7):
            d.arc((56 - r + 3, y0 + 12 - r, 56 + r + 3, y0 + 12 + r), -45, 45, fill=BLACK)
        d.rectangle((78, y0 + 7, 90, y0 + 17), outline=BLACK, fill=WHITE)
        d.ellipse((108, y0 + 6, 119, y0 + 17), outline=BLACK, fill=LIGHT)
        d.ellipse((112, y0 + 10, 115, y0 + 13), fill=BLACK)
        d.rectangle((136, y0 + 6, 146, y0 + 11), outline=BLACK, fill=WHITE)
        d.rectangle((134, y0 + 11, 148, y0 + 17), outline=BLACK, fill=MID)


def picture():
    k = Desk()
    k.menu()
    k.disk(756, 36, "Macintosh HD")
    for i, (kind, s) in enumerate((("folder", "Browse the Internet"), ("folder", "Mail"))):
        del kind
        k.d.rectangle((742, 104 + i * 60, 770, 126 + i * 60), fill=(238, 238, 204), outline=BLACK)
        if i:
            k.d.line((742, 164, 756, 177, 770, 164), fill=BLACK)
        else:
            k.d.ellipse((748, 107, 764, 123), fill=(120, 170, 220), outline=BLACK)
            k.d.line((748, 115, 764, 115), fill=BLACK)
            k.d.line((756, 107, 756, 123), fill=BLACK)
        k.label(748 if not i else 756, 141 + i * 60, s)
    k.trash(756, 540)
    k.window(70, 64, 508, 356, "Macintosh HD", "8 items, 3.4 GB available")
    names = [
        ("System Folder", "system"),
        ("Applications", "apps"),
        ("Internet", "net"),
        ("Assistants", None),
        ("Apple Extras", None),
        ("QuickTime Folder", None),
        ("Web Pages", None),
        ("Documents", None),
    ]
    for i, (n, mk) in enumerate(names):
        k.folder(132 + (i % 4) * 96, 122 + (i // 4) * 74, n, mk)
    k.strip()
    d = k.d  # arrow pointer
    x, y = 566, 300
    d.polygon(
        [(x, y), (x, y + 15), (x + 4, y + 11), (x + 7, y + 17), (x + 9, y + 16), (x + 6, y + 10), (x + 11, y + 10)],
        fill=BLACK,
        outline=WHITE,
    )
    for cx, cy in (
        (0, 0),
        (W - 1, 0),
        (0, H - 1),
        (W - 1, H - 1),
    ):  # the system rounds the corners of the screen itself
        for i in range(5):
            for j in range(5 - i - (i > 0)):
                d.point((cx + (i if cx == 0 else -i), cy + (j if cy == 0 else -j)), fill=BLACK)
    return k.im


def save():
    picture().resize((W * 2, H * 2), art.Image.LANCZOS).save(
        pathlib.Path(__file__).with_name("g3aio_screen.webp"), quality=90
    )
