"""The "Component Locator" label on the top cover of the rx2660, 356 x 212 mm. Layout and wording read from a straight-on photo of the
label; the small line pictures are redrawn by hand in simpler form. Nothing is a photo."""

import art

from machines.dl380g9_art import canvas, done, write

NAVY, BLUE, MAROON, GREY, LINE = (38, 37, 52), (92, 126, 192), (112, 38, 60), (152, 156, 170), (84, 88, 104)
PAPER, TINT, SHADE = (236, 236, 236), (176, 200, 232), (168, 172, 182)
BOLD = "Futura:bold"
W, H, K = 356, 212, 5.0

FANS = [(0.05 + 0.145 * i, v, 0.13, 0.062) for v in (0.07, 0.145) for i in range(4)]
FANS4 = [(0.68 + 0.145 * i, v, 0.13, 0.062) for v in (0.29, 0.36) for i in range(2)]


class Iso:
    """Line drawing on a tilted plane: u across the server, v from front to rear (0..1), w up in millimetres."""

    def __init__(self, d, q, at, across, back, tall=8.0, pen=0.32):
        self.d, self.q, self.at, self.a, self.b, self.t, self.pen = d, q, at, across, back, tall, max(1, round(pen * q))

    def p(self, u, v, w=0.0):
        return (
            (self.at[0] + u * self.a[0] + v * self.b[0]) * self.q,
            (self.at[1] + u * self.a[1] + v * self.b[1] - w) * self.q,
        )

    def poly(self, pts, fill=None, line=LINE):
        pts = [self.p(*p) for p in pts]
        if fill:
            self.d.polygon(pts, fill=(*fill, 255))
        if line:
            self.d.line([*pts, pts[0]], fill=(*line, 255), width=self.pen, joint="curve")

    def box(self, u, v, du, dv, w0, w1, fill=PAPER, line=LINE):
        """The three faces one sees: those whose edges run to the viewer (larger y on the paper)."""
        near = [(u, u + du)[self.a[1] > 0], (v, v + dv)[self.b[1] > 0]]
        self.poly([(near[0], v, w0), (near[0], v + dv, w0), (near[0], v + dv, w1), (near[0], v, w1)], fill, line)
        self.poly([(u, near[1], w0), (u + du, near[1], w0), (u + du, near[1], w1), (u, near[1], w1)], fill, line)
        self.poly([(u, v, w1), (u + du, v, w1), (u + du, v + dv, w1), (u, v + dv, w1)], fill, line)

    def fan(self, u, v, du, dv, fill):
        self.box(u, v, du, dv, self.t * 0.3, self.t * 0.95, fill)
        self.poly(
            [(u + du * a, v + dv * b, self.t * 0.95) for a, b in ((0.3, 0.2), (0.7, 0.2), (0.7, 0.8), (0.3, 0.8))], None
        )


def server(iso, hot=""):
    """The open server; `hot` names the part that is tinted."""
    t = iso.t

    def c(name):
        return TINT if name in hot else PAPER

    iso.box(0, 0, 1, 1, 0, t * 0.12, PAPER)
    order = [("supply", (0.02, 0.68, 0.2, 0.3)), ("supply", (0.22, 0.68, 0.2, 0.3)), ("io", (0.67, 0.46, 0.31, 0.5)), ("memory", (0.03, 0.28, 0.22, 0.2)),
             ("cpu", (0.29, 0.28, 0.17, 0.2)), ("cpu", (0.46, 0.28, 0.17, 0.2)), ("disk", (0.66, 0.02, 0.32, 0.2))]  # fmt: skip
    parts = [(n, b, "box") for n, b in order] + [("fan", b, "fan") for b in FANS + FANS4]
    depth = lambda b: (b[0] + b[2] / 2) * iso.a[1] + (b[1] + b[3] / 2) * iso.b[1]  # noqa: E731
    for n, b, kind in sorted(parts, key=lambda q: depth(q[1])):
        if kind == "fan":
            iso.fan(*b, c(n))
        elif n == "memory":
            for i in range(5):
                iso.box(
                    b[0] + i * 0.045, b[1], 0.012, b[3], 0, t * 0.6, c(n) if i != 2 else TINT if n in hot else PAPER
                )
        else:
            iso.box(*b, 0, t * (0.95 if n != "cpu" else 0.8), c(n))
    for u, v, du, dv in ((0, 0, 0.012, 1), (0.988, 0, 0.012, 1)):
        iso.box(u, v, du, dv, 0, t)


def front(iso, hot=""):
    """The shut server from the front left: face with grille, drive and disks, plain top."""
    t = iso.t
    iso.box(0, 0, 1, 1, 0, t)
    for i in range(9):
        w = t * (0.32 + 0.066 * i)
        iso.poly([(0.05, 0, w), (0.46, 0, w)], None, GREY)
    iso.poly(
        [(0.05, 0, t * 0.05), (0.34, 0, t * 0.05), (0.34, 0, t * 0.22), (0.05, 0, t * 0.22)],
        TINT if "dvd" in hot else None,
    )
    iso.poly([(0.51, 0, t * 0.3), (0.61, 0, t * 0.3), (0.61, 0, t * 0.94), (0.51, 0, t * 0.94)], GREY)
    for i in range(8):
        u = 0.65 + 0.037 * i
        iso.poly(
            [(u, 0, t * 0.06), (u + 0.031, 0, t * 0.06), (u + 0.031, 0, t * 0.93), (u, 0, t * 0.93)],
            TINT if "disk" in hot and i == 0 else PAPER,
        )
        iso.poly(
            [(u + 0.006, 0, t * 0.2), (u + 0.025, 0, t * 0.2), (u + 0.025, 0, t * 0.8), (u + 0.006, 0, t * 0.8)],
            None,
            GREY,
        )


def arrow(d, q, x, y, dx, dy, s, n=None):
    """Broad outlined arrow from (x, y), with its number."""
    ln = (dx * dx + dy * dy) ** 0.5
    ex, ey = dx / ln, dy / ln
    nx, ny = -ey, ex
    pts = [(0, 1.5), (0.6, 1.5), (0.6, 2.8), (1, 0), (0.6, -2.8), (0.6, -1.5), (0, -1.5)]
    p = [((x + ex * a * s + nx * b) * q, (y + ey * a * s + ny * b) * q) for a, b in pts]
    d.polygon(p, fill=(250, 250, 250, 255))
    d.line([*p, p[0]], fill=(40, 42, 56, 255), width=round(0.4 * q), joint="curve")
    if n:
        d.text(
            ((x + ex * s * 0.36) * q, (y + ey * s * 0.36) * q),
            str(n),
            font=art.font(BOLD, 2.6 * q),
            fill=(40, 42, 56, 255),
            anchor="mm",
        )


def tool(d, q, x, y, a, b=None):
    d.ellipse(
        ((x - 6) * q, (y - 6) * q, (x + 6) * q, (y + 6) * q),
        fill=(*GREY, 255),
        outline=(*NAVY, 255),
        width=round(0.5 * q),
    )
    d.regular_polygon((x * q, y * q, 4.6 * q), 6, fill=(250, 250, 250, 255), outline=(*NAVY, 255))
    for s, dy in ((a, 0 if not b else -1.1), (b, 1.4)):
        if s:
            d.text((x * q, (y + dy) * q), s, font=art.font(BOLD, 2.4 * q), fill=(*NAVY, 255), anchor="mm")


def card(im, q, x, y, w, h, title, col, draw):
    """One framed step: heading in its colour, the picture under it."""
    pic = art.Image.new("RGBA", (round(w * q), round(h * q)), (*PAPER, 255))
    draw(art.ImageDraw.Draw(pic), q)
    d = art.ImageDraw.Draw(pic)
    d.rectangle((0, 0, w * q, 7.8 * q), fill=(*col, 255))
    d.text((5.2 * q, 4.1 * q), title, font=art.font(BOLD, 5.4 * q), fill=(246, 246, 246, 255), anchor="lm")
    mask = art.Image.new("L", pic.size, 0)
    art.ImageDraw.Draw(mask).rounded_rectangle((0, 0, pic.width - 1, pic.height - 1), 2.6 * q, fill=255)
    im.paste(pic, (round(x * q), round(y * q)), mask)
    art.ImageDraw.Draw(im).rounded_rectangle(
        (x * q, y * q, (x + w) * q, (y + h) * q), 2.6 * q, outline=(*NAVY, 255), width=round(0.6 * q)
    )


def view(hot, see, across, back, tall, extra=(), reverse=True):
    """The open server round the place `see` (u, v); from behind when `reverse`."""
    at = [c - see[0] * a - see[1] * b for c, a, b in zip((26, 26), across, back, strict=True)]

    def draw(d, q):
        server(Iso(d, q, at, across, back, tall), hot)
        for a in extra:
            (tool if isinstance(a[-1], str) else arrow)(d, q, *a)
        if reverse:
            d.text(
                (3.4 * q, 39.6 * q), "Reverse View", font=art.font(BOLD, 4.0 * q), fill=(40, 42, 56, 255), anchor="lm"
            )

    return draw


def latch(d, q):
    d.polygon(
        [(x * q, y * q) for x, y in ((12, 30), (26, 21), (30, 24), (16, 33))], fill=(*GREY, 255), outline=(*LINE, 255)
    )
    for x, y, dx, dy, n in ((20, 24, -4, -6, 2), (27, 24, 7, -4, 1), (24, 29, 8, 3, 3), (34, 18, 0, -7, 4)):
        arrow(d, q, x, y, dx, dy, 7.5, n)
    tool(d, q, 42, 34, "T-15")


def dvd(d, q):
    front(Iso(d, q, (16, 25), (62, 32), (60, -26), 17), "dvd")
    arrow(d, q, 9, 30, 8, -5, 8, 1)
    arrow(d, q, 30, 38, -8, -3, 8, 2)


def storage(d, q):
    front(Iso(d, q, (-46, 0), (88, 35), (60, -22), 28), "disk")
    for x, y, dx, dy, n in ((17, 25, -3, -7, 2), (14, 28, 0, 8, 1), (12, 26, -8, 3, 3)):
        arrow(d, q, x, y, dx, dy, 7.5, n)


def fan(d, q):
    i = Iso(d, q, (4, 26), (70, 34), (66, -30), 16)
    server(i, "fan")
    i.poly([(0, 0, 0), (1, 0, 0), (1, 0, 16), (0, 0, 16)], PAPER)
    for k in range(9):
        i.poly([(0.06, 0, 3 + 1.3 * k), (0.6, 0, 3 + 1.3 * k)], None, GREY)
    arrow(d, q, 23, 20, 0, -8, 8, 2)


def assembly(d, q):
    server(Iso(d, q, (-26, 36), (62, 30), (78, -36), 13), "io")
    for i, s in enumerate(("See instructions on", "top of", "I/O Assembly")):
        d.text(
            (25.6 * q, (17 + 7 * i) * q),
            s,
            font=art.font(BOLD, 4.3 * q),
            fill=(40, 42, 56, 255),
            anchor="mm",
            stroke_width=round(0.5 * q),
            stroke_fill=(226, 230, 238, 255),
        )


def slots(im, q, x, y, w, h):
    d = art.ImageDraw.Draw(im)

    def put(s, a, b, z, c=NAVY):
        d.text(((x + a) * q, (y + b) * q), s, font=art.font(BOLD, z * q), fill=(*c, 255), anchor="mm")

    d.rounded_rectangle(
        (x * q, y * q, (x + w) * q, (y + h) * q), 2 * q, fill=(*PAPER, 255), outline=(*NAVY, 255), width=round(0.6 * q)
    )
    d.rectangle((x * q, y * q, (x + w) * q, (y + 11) * q), fill=(*BLUE, 255))
    for a in (6, 28):
        d.line(((x + a) * q, y * q, (x + a) * q, (y + h) * q), fill=(*NAVY, 255), width=round(0.5 * q))
    white = (244, 246, 250)
    put("PCI-X", 17, 4, 3.6, white)
    put("PCI-X/", 39, 3.4, 3.6, white)
    put("PCI-E", 39, 7.6, 3.6, white)
    rows = (
        ("1", "PCI-X", "64/266", "PCI-E", "x8"),
        ("2", "PCI-X", "64/133", "PCI-E", "x8"),
        ("3", "PCI-X", "64/266", "PCI-X", "64/133"),
    )
    for i, (n, a, b, c, e) in enumerate(rows):
        z = 15.4 + 10 * i
        put(n, 3, z + 1.4, 3.8)
        for s, u, v in ((a, 17, z), (b, 17, z + 3.8), (c, 39, z), (e, 39, z + 3.8)):
            put(s, u, v, 3.5)


def swap(im, q, x, y, w, h):
    pic = art.Image.new("RGBA", (round(w * q), round(h * q)), (*MAROON, 255))
    d = art.ImageDraw.Draw(pic)
    d.rectangle((0, h * 0.44 * q, w * q, h * q), fill=(*BLUE, 255))
    text = (("Hot Swap Components", 5, 3.75), ("Can be removed and replaced", 9, 2.7), ("while the system is running.", 12.6, 2.7), ("Cold Swap Components", 23, 3.75),
            ("Should only be removed and replaced", 27.4, 2.45), ("after the system is turned off", 31, 2.5), ("and all power cords removed.", 34.6, 2.5))  # fmt: skip
    for s, v, z in text:
        d.text(
            (w / 2 * q, v * q),
            s,
            font=art.font(BOLD if z > 3 else "Futura:medium", z * q),
            fill=(240, 236, 240, 255),
            anchor="mm",
        )
    mask = art.Image.new("L", pic.size, 0)
    art.ImageDraw.Draw(mask).rounded_rectangle((0, 0, pic.width - 1, pic.height - 1), 2.4 * q, fill=255)
    im.paste(pic, (round(x * q), round(y * q)), mask)


def label():
    im, d, q = canvas(W, H, PAPER, K, 2)
    d.rectangle((0, 0, W * q, 16.4 * q), fill=(*NAVY, 255))
    write(im, "Component Locator", 177 * q, 8.6 * q, 8.6 * q, (244, 244, 246), BOLD)
    for x in (229, 286):  # grey ties between two cards that belong together
        y = 26 if x == 229 else 160
        d.rectangle((x * q, y * q, (x + 10) * q, (y + 41) * q), fill=(*GREY, 255))
    pen = round(1.0 * q)
    for way in (((156, 68), (121, 88), (152, 105)), ((181, 68), (139, 91), (181, 111)), ((316, 66), (256, 99), (214, 79), (202, 86)), ((73, 160), (146, 121)),
                ((148, 161), (123, 148), (160, 128)), ((196, 160), (226, 143), (192, 124)), ((276, 160), (189, 112))):  # fmt: skip
        d.line([(x * q, y * q) for x, y in way], fill=(74, 76, 96, 255), width=pen, joint="curve")
    server(Iso(d, q, (130, 113), (35.7, 16.8), (50, -27.5), 8, 0.22))
    rev = ((-66, -30), (-84, 40), 11)  # from behind
    cards = (
        (10, "Top Cover", NAVY, latch),
        (
            66,
            "Air Baffle",
            NAVY,
            view("cpu", (0.44, 0.42), *rev, ((24, 24, 0, -8, 8, 2), (32, 22, 6, -7, 8, 1), (42, 35, "2.5", "mm"))),
        ),
        (
            123,
            "Memory",
            BLUE,
            view(
                "memory",
                (0.16, 0.36),
                (76, 34),
                (92, -46),
                13,
                ((27, 24, 0, -8, 8, 2), (40, 20, 6, -7, 8, 1), (14, 34, -8, 0, 8, 1)),
                False,
            ),
        ),
        (
            180,
            "Processor (1)",
            BLUE,
            view("cpu", (0.44, 0.42), (-84, -38), (-106, 50), 14, ((17, 28, 5, -7, 8, 1), (27, 22, 5, -7, 8, 2))),
        ),
        (
            237,
            "Processor (2)",
            BLUE,
            view(
                "cpu",
                (0.36, 0.4),
                (-84, -38),
                (-106, 50),
                14,
                ((16, 24, -2, -8, 8, 5), (28, 20, 8, -1, 8, 4), (42, 35, "2.5", "mm")),
            ),
        ),
        (
            295,
            "Power Supply",
            MAROON,
            view("supply", (0.16, 0.92), (-84, -38), (-106, 50), 18, ((29, 12, 0, 8, 8, 1), (18, 26, -8, 2, 8, 2))),
        ),
    )
    for x, s, c, fn in cards:
        card(im, q, x, 26, 50, 43, s, c, fn)
    swap(im, q, 11, 161, 49, 40)
    for x, s, c, fn in (
        (66, "DVD", BLUE, dvd),
        (123, "Storage", MAROON, storage),
        (180, "Fan", MAROON, fan),
        (237, "I/O Assembly", BLUE, assembly),
    ):
        card(im, q, x, 160, 50, 41, s, c, fn)
    slots(im, q, 295, 159, 50, 42)
    s = "For detailed instructions, see the Operation and Maintenance Guide on your Product CD or www.hp.com/support/itaniumservers"
    write(im, s, 177 * q, 206.5 * q, 2.7 * q, (70, 72, 84), "Futura:medium")
    return done(im, 2)


__all__ = ["label"]
