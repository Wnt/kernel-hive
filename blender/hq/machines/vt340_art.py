"""Printed matter of the Videoton VT-340, all drawn: lamp plate, word marks, key legends, rear plate. Pillow only.
Traced by eye from the photos named in vt340.sources.md; no serial numbers."""

import math

import art
import keyboard as kb
from machines import vt100_font as vf
from machines.palm_art import face
from machines.vt100_art import canvas, put, word

U = kb.U
TOPCUT = (6.6, 5.2)
CAP = {"a": (212, 207, 184), "b": (110, 113, 111)}  # two mouldings: ivory and grey
INK, CREAM, BLACK = (34, 36, 40), (231, 220, 200), (24, 24, 26)
BOLD = "Helvetica:bold"
PLATE = (95.0, 161.0, 27.5, 223.5)  # x from the middle of the terminal, height up the sloping panel


# --- keys: x in key widths from the left edge of the switch frame, row 0 the space bar ----------------


def layout():
    """(x, row, width, legend lines, tone). Legends of the 1976 keyboard, the order of the left column as on two whole terminals."""
    out = []

    def run(x, r, tone, *legends):
        for s in legends:
            out.append((x, r, 1.0, s, tone))
            x += 1
        return x

    run(0, 6, "b", "OFF|LINE", "ON|LINE", "PRINT", "SEND")
    run(5, 6, "b", "MP|ON", "PAR|ERR", "ROLL", "UL", "CTRL|BLINK")
    run(11, 6, "b", "ERASE")
    run(13, 6, "b", "DL", "IL", "DC", "IC")
    x = run(0.5, 4, "a", "!~1", '"~2', "#~3", "$~4", "%~5", "&~6", "'~7", "(~8", ")~9", "0", "*~:", "=~-")
    run(x, 4, "b", "TAB")
    run(15.5, 4, "b", "HOME")
    run(0, 3, "b", "ALT|MODE")
    x = run(1, 3, "a", *"QWERTYUI", "_~O", "@~P")
    run(x, 3, "b", "LINE|FEED", "RE-|TURN", "ETX")
    run(0.25, 2, "b", "CTRL")
    x = run(1.25, 2, "a", *"ASDFGHJ", "[~K", "\\~L", "+~;")
    run(x, 2, "b", "DEL", "REPT")
    run(0.75, 1, "b", "SHIFT")
    x = run(1.75, 1, "a", *"ZXCVB", "^~N", "]~M", "<~,", ">~.", "?~/")
    run(x, 1, "b", "SHIFT", "SHIFT|LOCK")
    out.append((2.75, 0, 8.0, "", "a"))
    for x, r, way in ((15.5, 2, "u"), (15, 1, "l"), (16, 1, "r"), (15.5, 0, "d")):
        out.append((x, r, 1.0, "\u2192" + way, "b"))
    return out


def keys():
    """Key objects with y toward the typist, from the front edge of the frame."""
    out = []
    for x, r, w, s, tone in layout():
        mid = (w * U - TOPCUT[0]) / 2
        if s.startswith("\u2192"):
            items = [("a", s[1], mid, 6.6, 5.4)]
        elif "~" in s:
            a, b = s.split("~")
            items = [("w", a, mid, 5.0, 2.7), ("w", b, mid, 11.2, 4.6)]
        elif "|" in s:
            a, b = s.split("|")
            items = [("w", a, mid, 6.1, 2.75), ("w", b, mid, 10.1, 2.75)]
        elif len(s) == 1:
            items = [("w", s, mid, 9.6, 5.4)]
        elif s:
            cap = 4.2 if len(s) == 2 else 2.9
            items = [("w", s, mid, 8.4 if len(s) == 2 else 8.1, cap)]
        else:
            items = []
        out.append(kb.Key(x * U, -(r + 1) * U, w * U, U, items, tone, {6: 1, 4: 1, 3: 2, 2: 3, 1: 4, 0: 4}[r], 0.0 if w > 2 else 0.8))
    return out


def key_atlas(path):
    at = art.Atlas(2048, 1024, bg=(*CAP["a"], 255), pad=3)
    white = {}
    for t, c in CAP.items():
        b = at.add(art.Image.new("RGB", (20, 20), c))
        white[t] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) * 2
    rects = []
    for k in keys():
        ink = INK if k.tone == "a" else CREAM
        rects.append(at.add(narrow(k, ink)) if k.items else white[k.tone])
    at.im.convert("RGB").save(path)
    return {"white": white, "rects": rects}


def narrow(k, ink):
    """Words are set in a narrow engraving letter: drawn on a wider face and squeezed."""
    w, h = k.w - TOPCUT[0], k.h - TOPCUT[1]
    tight = 0.62 if any(i[0] == "w" and len(i[1]) > 2 for i in k.items) else 0.92
    items = [(i[0], i[1], i[2] / tight, *i[3:]) if i[0] == "w" else i for i in k.items]
    if k.items[0][0] == "a":
        return vf.face(w, h, items, 11, CAP[k.tone], ink)
    im = vf.face(w / tight, h, items, 11, CAP[k.tone], ink)
    return im.resize((round(w * 11), round(h * 11)), art.Image.LANCZOS)


# --- word marks -------------------------------------------------------------------------------------


def videoton(cap, ppm, ink, paper=None, squeeze=0.93):
    """VIDEO in outline and TON solid, one line."""
    ss = 4
    f = art.font(BOLD, cap * ppm * ss / 0.72)
    pen = max(2, round(0.055 * cap * ppm * ss))
    x, h = 6 * ss, round(cap * ppm * ss * 1.4)
    im = art.Image.new("RGBA", (round(cap * ppm * ss * 10), h), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    base = h * 0.86
    for i, c in enumerate("VIDEOTON"):
        if i < 5:
            m = art.Image.new("L", im.size, 0)
            q = art.ImageDraw.Draw(m)
            q.text((x, base), c, font=f, fill=255, anchor="ls")
            inner = m.filter(_shrink(pen))
            edge = _minus(m, inner)
            im.paste((*ink, 255), (0, 0), edge)
            if paper:
                im.paste((*paper, 255), (0, 0), inner)
        else:
            d.text((x, base), c, font=f, fill=(*ink, 255), anchor="ls")
        x += f.getlength(c) + 0.10 * cap * ppm * ss
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * squeeze / ss), round(im.height / ss)), art.Image.LANCZOS)


def _shrink(n):
    from PIL import ImageFilter

    return ImageFilter.MinFilter(2 * n + 1)


def _minus(a, b):
    from PIL import ImageChops

    return ImageChops.subtract(a, b)


def vt_sign(h, ppm):
    """The square sign: VT over TV, white in black above, black on the plate below."""
    s = round(h * ppm * 4)
    im = art.Image.new("RGBA", (s, s), (*BLACK, 0))
    d = art.ImageDraw.Draw(im)
    f = art.font(BOLD, s * 0.62)
    d.rectangle((0, 0, s, s * 0.5), fill=(*BLACK, 255))
    d.rectangle((0, s * 0.5, s * 0.16, s), fill=(*BLACK, 0))
    white = (226, 226, 222, 255)
    d.text((s * 0.27, s * 0.47), "V", font=f, fill=white, anchor="ms")
    d.text((s * 0.73, s * 0.47), "T", font=f, fill=white, anchor="ms")
    d.text((s * 0.27, s * 0.99), "T", font=f, fill=(*BLACK, 255), anchor="ms")
    d.rectangle((s * 0.5, s * 0.5, s, s), fill=(*BLACK, 255))
    d.text((s * 0.75, s * 0.97), "V", font=f, fill=white, anchor="ms")
    return im.resize((s // 4, s // 4), art.Image.LANCZOS)


def stretch(s, cap, width, ppm, ink, spec=BOLD):
    """A line of capitals `cap` high, set to `width` mm: for the extended letters of COMPUTER and EC 7168."""
    f = face("Michroma.ttf", cap * ppm * 4 / 0.72) if spec == "Michroma" else art.font(spec, cap * ppm * 4 / 0.72)
    x0, y0, x1, y1 = f.getbbox(s)
    im = art.Image.new("RGBA", (x1 - x0, y1 - y0), (*ink, 0))
    art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=(*ink, 255), stroke_width=round(0.05 * cap * ppm * 4) if spec == "Michroma" else 0)
    return im.resize((round(width * ppm), round(cap * ppm)), art.Image.LANCZOS)


def lamp_plate(ppm=9.5):
    """Print on the pale plate at the right of the tube."""
    x0, x1, q0, q1 = PLATE
    im = canvas(x1 - x0, q1 - q0, ppm)
    d = art.ImageDraw.Draw(im)

    def at(x, q):
        return x - x0, q1 - q

    def put_at(pic, x, q):
        put(im, pic, *at(x, q), ppm, "c")

    def words(s, x, q):
        for i, t in enumerate(s.split("|")):
            put_at(word(t, 2.9, ppm, BLACK, "Helvetica Neue:medium", 0.84), x, q - 5.2 * i)

    for (a, b), q in ((("MP|OFF", "PAR|ERR"), 186.0), (("PRINT", "SEND"), 154.5), (("ON|LINE", "OFF|LINE"), 123.4)):
        words(a, 116.6, q)
        words(b, 140.2, q)
    # brightness: a widening arc over the knob and a small sun beside it
    k = ppm
    cx, cy = at(127.5, 97.0)
    arc = [(cx + r * math.cos(math.radians(t)), cy - r * math.sin(math.radians(t))) for t, r in [(115 - 2.2 * i, 16.6) for i in range(20)]]
    back = [(cx + r * math.cos(math.radians(t)), cy - r * math.sin(math.radians(t))) for t, r in [(73 + 2.2 * i, 14.6 + 1.6 * i / 19) for i in range(20)]]
    d.polygon([(x * k, y * k) for x, y in arc + back], fill=(*BLACK, 255))
    cx, cy = at(146.5, 100.0)
    d.ellipse([(cx - 1.4) * k, (cy - 1.4) * k, (cx + 1.4) * k, (cy + 1.4) * k], outline=(*BLACK, 255), width=round(0.35 * k))
    for i in range(8):
        c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        d.line([((cx + 2.0 * c) * k, (cy + 2.0 * s) * k), ((cx + 3.3 * c) * k, (cy + 3.3 * s) * k)], fill=(*BLACK, 255), width=round(0.4 * k))
    put_at(stretch("~", 1.5, 6.0, ppm, BLACK), 107.0, 67.0)
    put_at(word("ON", 2.8, ppm, BLACK, "Helvetica Neue:medium", 0.84), 148.0, 78.4)
    put_at(word("OFF", 2.8, ppm, BLACK, "Helvetica Neue:medium", 0.84), 148.6, 58.8)
    # the button seen from the side: pressed in, and standing out
    x, y = at(148.0, 72.2)
    d.polygon([(a * k, b * k) for a, b in ((x - 4.6, y + 0.9), (x - 3.0, y - 0.8), (x + 3.0, y - 0.8), (x + 4.6, y + 0.9))], fill=(*BLACK, 255))
    x, y = at(148.0, 64.6)
    d.line([(a * k, b * k) for a, b in ((x - 4.6, y + 1.6), (x - 3.0, y + 1.6), (x - 3.0, y - 1.6), (x + 3.0, y - 1.6), (x + 3.0, y + 1.6), (x + 4.6, y + 1.6))], fill=(*BLACK, 255), width=round(0.6 * k))
    d.line([(a * k, b * k) for a, b in ((x - 3, y + 1.6), (x + 3, y + 1.6))], fill=(*BLACK, 255), width=round(0.4 * k))
    put_at(vt_sign(10.2, ppm), 109.2, 46.8)
    mark = videoton(5.0, ppm, BLACK)
    mark = mark.resize((round(30.8 * ppm), round(5.4 * ppm)), art.Image.LANCZOS)
    put_at(mark, 131.0, 49.2)
    put_at(stretch("COMPUTER", 3.2, 30.8, ppm, BLACK, "Michroma"), 131.0, 43.3)
    put_at(stretch("EC 7168", 5.0, 42.5, ppm, BLACK), 125.2, 35.8)
    return im


def badge(ppm=22):
    """Name plate on the keyboard: silver frame and letters on black, 41.6 x 9.2 mm."""
    silver, dark = (190, 188, 182), (26, 27, 31)
    im = canvas(41.6, 9.2, ppm, (*silver, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0.9 * ppm, 0.9 * ppm, 40.7 * ppm, 8.3 * ppm), fill=(*dark, 255))
    name = videoton(5.2, ppm, silver)
    put(im, name.resize((round(36.6 * ppm), round(5.4 * ppm)), art.Image.LANCZOS), 20.8, 4.6, ppm, "c")
    return im


def power(ppm=18):
    im = canvas(24, 11.6, ppm)
    put(im, stretch("POWER", 3.4, 17.0, ppm, (3, 20, 17)), 12, 5.8, ppm, "c")
    return im


def type_plate(ppm=12):
    """Silver plate: maker and type as on the keyboard's own plate, the number left out."""
    im = canvas(60, 16, ppm, (182, 184, 184, 255))
    d = art.ImageDraw.Draw(im)
    name = videoton(4.0, ppm, BLACK)
    put(im, name.resize((round(25 * ppm), round(4.3 * ppm)), art.Image.LANCZOS), 15.0, 5.0, ppm, "c")
    put(im, stretch("COMPUTER", 2.6, 25, ppm, BLACK, "Michroma"), 15.0, 11.2, ppm, "c")
    d.line((30 * ppm, 0, 30 * ppm, 16 * ppm), fill=(*BLACK, 255), width=4)
    put(im, word("TYP:", 2.2, ppm, BLACK, BOLD), 32, 5.0, ppm)
    put(im, word("N\u00b0", 2.2, ppm, BLACK, BOLD), 32, 11.2, ppm)
    d.rectangle((41 * ppm, 1.8 * ppm, 58 * ppm, 7.4 * ppm), outline=(*BLACK, 255), width=2)
    d.rectangle((41 * ppm, 8.6 * ppm, 58 * ppm, 14.2 * ppm), outline=(*BLACK, 255), width=2)
    return im


def socket_words(ppm=12):
    im = canvas(330, 7, ppm)
    for s, x in (("KEYBOARD", 16), ("LINE", 145), ("220 V  50 Hz", 283)):
        put(im, word(s, 3.0, ppm, (206, 206, 200)), x, 3.5, ppm, "c")
    return im


def contacts(ppm=14):
    """Mating face of the 36-way ribbon socket: two rows of eighteen."""
    im = canvas(56, 9, ppm, (32, 66, 140, 255))
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.5 * ppm, 3.3 * ppm, 54.5 * ppm, 5.7 * ppm), fill=(10, 12, 20, 255))
    for i in range(18):
        x = 28 + (i - 8.5) * 2.16 * 1.38
        for y0, y1 in ((2.2, 3.7), (5.3, 6.8)):
            d.rectangle(((x - 0.55) * ppm, y0 * ppm, (x + 0.55) * ppm, y1 * ppm), fill=(206, 168, 84, 255))
    return im


def pins25(ppm=14):
    im = canvas(39, 8.4, ppm, (22, 24, 28, 255))
    d = art.ImageDraw.Draw(im)
    for n, y in ((13, 2.8), (12, 5.6)):
        for i in range(n):
            x = 19.5 + (i - (n - 1) / 2) * 2.76
            d.ellipse(((x - 0.6) * ppm, (y - 0.6) * ppm, (x + 0.6) * ppm, (y + 0.6) * ppm), fill=(190, 160, 90, 255))
    return im


def artwork(a):
    at = art.Atlas(2048, 2560)
    out = {}

    def add(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    for name, fn in (("badge", badge), ("power", power), ("pins25", pins25), ("type", type_plate), ("contacts", contacts)):
        add(name, fn())
    add("sockets", socket_words(6.1))
    add("plate", lamp_plate())
    at.im.save(f"{a}/vt340_decals.png")
    out["keys"] = key_atlas(f"{a}/vt340_keys.png")
    return out
