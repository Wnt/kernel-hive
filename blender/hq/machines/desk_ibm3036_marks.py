"""Artwork of the IBM 3036 that one sees with everything shut: control panel, name bar, badge, keyboard, small prints."""

import keyboard as kb
from machines import ibm7094_ink as ink

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SANS, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
WHITE, FIELD, BLACK = "#e6e6e1", "#77786f", "#131314"
LIGHT, DARK = "#c9c8bf", "#3b3c3f"  # the two tones of the keys
SEAM, PW, PH = 185.0, 640.0, 262.0  # joint of the panel's door, size of the face


class P(ink.Pic):
    """Pic with the sans serif of the panel; y down, millimetres."""

    def say(self, x, y, s, cap, c=WHITE, bold=False, anchor="l", squeeze=1.0):
        import art

        f = art.font(BOLD if bold else SANS, cap * self.k / 0.72)
        t = Image.new("L", (round(f.getlength(s)) + 8, round(cap * self.k * 2)), 0)
        ImageDraw.Draw(t).text((4, t.height / 2), s, font=f, fill=255, anchor="lm")
        t = t.resize((max(1, round(t.width * squeeze)), t.height), Image.LANCZOS)
        px = x * self.k - {"l": 4, "m": t.width / 2, "r": t.width - 4}[anchor]
        self.im.paste(ink.rgb(c), (round(px), round(y * self.k - t.height / 2)), t)

    def ring(self, x, y, r, c, w=None):
        k = self.k
        b = [(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k]
        self.d.ellipse(b, fill=None if w else ink.rgb(c), outline=ink.rgb(c) if w else None, width=round((w or 1) * k))


def eight_bar(w, h, k, fg, bg):
    """IBM's logo of 1972: the three letters in eight bars."""
    ss = 4
    m = Image.new("L", (round(w * k * ss), round(h * k * ss)), 0)
    d = ImageDraw.Draw(m)
    W, H = m.size
    u = W / 21.0
    r = lambda x0, y0, x1, y1, f=255: d.rectangle((x0 * u, y0 * H, x1 * u, y1 * H), fill=f)  # noqa: E731
    r(0, 0, 4.7, 0.24), r(0, 0.76, 4.7, 1), r(1.3, 0, 3.4, 1)
    for i, spans in enumerate(
        (((5.5, 10.9),), ((5.5, 11.7),), ((6.7, 8.6), (10.0, 11.9)), ((6.7, 11.3),))
    ):  # B, bar by bar from both ends
        for x0, x1 in spans:
            r(x0, i / 8, x1, (i + 1) / 8), r(x0, 1 - (i + 1) / 8, x1, 1 - i / 8)
    (
        r(12.8, 0, 15.6, 0.24),
        r(18.2, 0, 21, 0.24),
        r(12.8, 0.76, 15.4, 1),
        r(18.4, 0.76, 21, 1),
        r(13.7, 0, 15.2, 1),
        r(18.6, 0, 20.1, 1),
    )
    d.polygon(
        [
            (14.2 * u, 0),
            (15.8 * u, 0),
            (16.9 * u, 0.62 * H),
            (18.0 * u, 0),
            (19.6 * u, 0),
            (17.4 * u, H),
            (16.4 * u, H),
        ],
        fill=255,
    )
    for i in range(7):
        y = (i + 1) / 8
        r(0, y - 0.022, 21, y + 0.022, 0)
    m = m.resize((round(w * k), round(h * k)), Image.LANCZOS)
    im = Image.new("RGB", m.size, ink.rgb(bg))
    im.paste(ink.rgb(fg), (0, 0), m)
    return im


def face(k=4.4):
    """Right part of the control panel, from the door's joint to the right edge. Words: guide GC20-1859-4, figure 20.10.1; places
    and capitals: the colour photo of a real one, squared up."""
    p = P(PW - SEAM, PH, k, BLACK)
    x = lambda v: v - SEAM  # noqa: E731

    def field(x0, y0, x1, y1, c=FIELD):
        p.rect(x(x0), y0, x(x1), y1, c)

    def say(a, y, s, cap=2.3, **kw):
        p.say(x(a), y, s, cap, **kw)

    for y in (35, 121):
        field(217, y, 269, y + 14, "#070708")
        for i in range(7):
            u = 219 + 7 * i
            last = i > 4
            field(u, y + 1.4, u + 6, y + 12.6, "#d9d8cf" if last else "#101011")
            say(u + 3, y + 7, "0" if i < 6 else "1", 6.2, c="#151516" if last else WHITE, anchor="m")
    say(323, 66.5, "Activate", 2.2)
    say(323, 70.5, "TP", 2.2)
    say(322, 102, "TOD Clock", 4.0, bold=True)
    field(322, 108, 362, 142)
    say(326, 112.5, "Secure")
    say(326, 137.5, "Enable Set")
    say(318, 191, "Alarm Volume", 4.0, bold=True)
    b = [(335 - 33, 222 - 33), (335 + 33, 222 + 33)]
    p.d.arc(
        [(b[0][0] - SEAM) * p.k, b[0][1] * p.k, (b[1][0] - SEAM) * p.k, b[1][1] * p.k],
        -62,
        12,
        fill=ink.rgb(WHITE),
        width=round(1.5 * p.k),
    )
    p.d.polygon(
        [((q - SEAM) * p.k, r * p.k) for q, r in ((364.6, 226), (370.6, 227.4), (366.0, 234))], fill=ink.rgb(WHITE)
    )
    say(362, 238.5, "Increase", 2.2)
    say(405, 28.5, "I/O Interface", 4.0, bold=True)
    say(404, 103, "Diagnostic On IMPL", 4.0, bold=True)
    for x0, c in ((404, "B"), (445.6, "A")):
        field(x0, 34, x0 + 40, 89)
        say(x0 + 8, 43, "Enable")
        say(x0 + 8, 46.8, f"Console {c}")
        say(x0 + 8, 77, "Disable")
        say(x0 + 8, 80.8, f"Console {c}")
        field(x0, 108, x0 + 40, 142)
        say(x0 + 10, 112.5, f"Enable {c}")
        say(x0 + 10, 137.5, f"Disable {c}")
    say(403, 191, "Operator Console On IMPL", 4.0, bold=True, squeeze=0.94)
    for x0, x1, xm in ((402, 481, 442), (520, 591, 556)):
        field(x0, 196, x1, 203.5)
        p.d.polygon(
            [
                ((q - SEAM) * p.k, r * p.k)
                for q, r in ((xm - 5.5, 203), (xm + 5.5, 203), (xm + 2.6, 208), (xm - 2.6, 208))
            ],
            fill=ink.rgb(FIELD),
        )
        field(xm - 0.8, 196, xm + 0.8, 203.5, BLACK)
    say(405, 199.8, "B", 2.6)
    say(478, 199.8, "A", 2.6, anchor="r")
    say(521, 190.5, "Power Select", 4.0, bold=True)
    say(523, 199.4, "Console", 2.5)
    say(588, 199.4, "System", 2.5, anchor="r")
    field(518, 33, 606, 89, "#1b1b1d")
    say(557, 40, "Unit", 4.0, bold=True)
    say(557, 46.5, "Emergency", 4.0, bold=True)
    say(557, 57, "Power Enable")
    say(557, 71, "Power Off")
    field(508, 106, 517, 170)
    say(512.5, 129, "1", 3.4, anchor="m")
    say(512.5, 159, "2", 3.4, anchor="m")
    field(521, 106, 550, 115.5)
    say(523, 109, "Power", 2.1)
    say(523, 112.6, "Sequence", 2.1)
    for y, a, b in ((106, "IMPL", "Pending"), (118, "Microcode", "Power Control"), (130, "Power Off", "Pending")):
        field(557, y, 591, y + 8.6)
        say(559, y + 2.5, a, 2.0)
        say(559, y + 6.1, b, 2.0)
    return p.done()


def button(w, h, c, words, k=5.0, tone="#1c1d1f"):
    p = P(w, h, k, c)
    p.rect(0, 0, w, 0.5, "#0d0d0e")
    for i, s in enumerate(words):
        p.say(3, 6.5 + 4.4 * i, s, 2.4, tone)
    return p.done()


def sign(k=3.4):
    """The bar over the panel: the 8-bar logo left, System/370 right."""
    p = P(369, 50, k, "#17181a")
    p.im.paste(eight_bar(84, 38, p.k, "#aeb1b2", "#17181a"), (round(27 * p.k), round(6.5 * p.k)))
    p.say(236, 36.5, "System", 9.5, "#c9cbcb", anchor="l")
    p.say(287, 25, "370", 30, "#d4d6d5", anchor="l", squeeze=0.98)
    return p.done()


def badge(k=7.0):
    """Plate on the door of frame 10: the logo; the two lines under it cannot be read in any photo and stay strokes."""
    p = P(50, 50, k, "#cfd0cb")
    p.im.paste(eight_bar(43, 18.5, p.k, "#83868a", "#cfd0cb"), (round(3.5 * p.k), round(6 * p.k)))
    for y, w in ((37, 8), (41.5, 15)):
        p.rect(4, y, 4 + w, y + 1.4, "#a5a7a6")
    return p.done()


def strokes(n, k=9.0):
    """Label beside an indicator of the display: `n` lines of words that no photo of ours shows sharp enough to read."""
    p = P(15, 3.2 * n, k, "#141416")
    for i in range(n):
        x = 0.5
        for w in ((3.6, 2.4, 4.4), (4.8, 5.2))[i % 2]:
            p.rect(x, 3.2 * i + 1, x + w, 3.2 * i + 2.3, "#b9bab4")
            x += w + 0.9
    return p.done()


def slots(k=4.0):
    """Five slots of the vent under the display, 34 mm."""
    p = P(34, 50, k, "#cfcdc2")
    for i in range(5):
        p.rect(6.8 * i + 1.7, 1, 6.8 * i + 5.1, 49, "#1c1c1c")
        p.rect(6.8 * i + 1.7, 45, 6.8 * i + 5.1, 49, "#5b5a55")
    return p.done()


# --- keyboard: GA22-7060-3 figure 4-2, 67 key places
U = kb.U
MAIN, LEFT, RIGHT = -146.0, -173.5, 117.0
ROWS = (
    (1, "=|1 <|2 ;|3 :|4 %|5 '|6 >|7 *|8 (|9 )|0 _|- +|&", "back"),
    (1, "tab Q W E R T Y U I O P ¢|@", "backtab"),
    (1.5, 'LOCK A S D F G H J K L !|$ "|#', "newline"),
    (2, "SHIFT Z X C V B N M ||, ¬|. ?|/", "SHIFT"),
)


def _legend(word, dark):
    """Items of keyboard.legends for one key; millimetres from the upper left corner of the key's top (12.9 x 14.7)."""
    two = {"SEL_FRAME": "SEL\nFRAME", "PFK_SEL": "PFK\nSEL", "KEYBD_RESET": "KEYBD\nRESET"}
    if word in ("back", "tab", "backtab", "newline", "up", "down", "left", "right"):
        return [("fn", 0, 0, 1, _arrow(word))]
    if word in two:
        return [("t", 1.0, 5.4, 2.0, two[word])]
    if "|" in word[1:] and len(word) == 3:
        return [("t", 4.4, 6.3, 3.0, word[0]), ("t", 4.4, 12.0, 3.0, word[2])]
    return [("t", 1.0 if dark else 4.4, 6.6, 2.1 if dark else 3.6, word)] if word else []


def _arrow(word):
    def draw(d, x, y, s, c):
        q = lambda pts, w=0.8: d.line([(a * s, b * s) for a, b in pts], fill=c, width=round(w * s))  # noqa: E731
        head = {
            "l": ((2.2, 7.2), (5.4, 5.4), (5.4, 9.0)),
            "r": ((10.6, 7.2), (7.4, 5.4), (7.4, 9.0)),
            "u": ((6.4, 3.0), (4.6, 6.2), (8.2, 6.2)),
            "d": ((6.4, 11.6), (4.6, 8.4), (8.2, 8.4)),
        }
        way = {
            "back": "l",
            "tab": "r",
            "backtab": "l",
            "newline": "l",
            "left": "l",
            "right": "r",
            "up": "u",
            "down": "d",
        }[word]
        d.polygon([(a * s, b * s) for a, b in head[way]], fill=c)
        q([(6.4, 4), (6.4, 10.6)] if way in "ud" else [(3.4, 7.2), (9.6, 7.2)])
        if word == "tab":
            q([(11.2, 4.8), (11.2, 9.6)])
        if word == "backtab":
            q([(1.6, 4.8), (1.6, 9.6)])
        if word == "newline":
            q([(9.6, 7.2), (9.6, 3.6)])

    return draw


def keys():
    """[(Key, tone)] in the plane of the key tops: y down from the upper edge of the first row, x from the middle."""
    out = []

    def add(x, r, w, word, tone, h=1.0):
        out.append((kb.Key(x, r * U, w * U, h * U, _legend(word, tone == "dark"), "a", min(r, 4)), tone))

    for r, word in enumerate(("CNCL", "SEL_FRAME", "PFK_SEL", "")):
        add(LEFT, r, 1, word, "dark")
    for r, (first, words, last) in enumerate(ROWS):
        ws = words.split(" ")
        x = MAIN
        for i, word in enumerate(ws):
            w = first if i == 0 else 1
            if r == 0 and i == 0:
                x += U * 0.5  # the photo shows a narrow 1 with a step at its left, where the figure draws one wide key
            add(x, r, w, word, "dark" if i == 0 and r else "light")
            x += w * U
        add(x, r, (MAIN + 13.5 * U - x) / U, last, "dark")
    add(MAIN, 4, 3, "KEYBD_RESET", "dark")
    add(MAIN + 3 * U, 4, 8, "", "dark")
    add(MAIN + 11 * U, 4, 2.5, "ENTER", "dark")
    for i, pair in enumerate((("START", "STOP"), ("", "IRPT"), ("up", "down"), ("left", "right"))):
        for j, word in enumerate(pair):
            add(RIGHT + j * U, i, 1, word, "dark" if i > 1 else "light")
            if i < 2 and word:
                out[-1][0].items = [("t", 0.9, 6.6, 2.0, word)]
    return out


TOP = (6.0, 4.4)


def key_tops(sheet, ppm=6.0):
    import art

    rects = []
    for i, (k, tone) in enumerate(keys()):
        bg, fg = (LIGHT, "#1e1f21") if tone == "light" else (DARK, "#dcdcd6")
        im = art.keytop(k.w - TOP[0], k.h - TOP[1], k.items, ink.rgb(fg), SANS, ppm, ink.rgb(bg)) if k.items else None
        rects.append(sheet.add(f"key_{i}", im, 0.5) if im else None)
    return rects
