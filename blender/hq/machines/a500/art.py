"""Printed matter for the Amiga 500 set (Pillow only): badges, labels, sunk legends, keytops.

Everything is drawn; shapes traced from photos named in sources.md. Fonts as in c64/art.py:
Michroma for the wide Commodore lettering, Barlow for condensed gothic, Nimbus Sans for the keys.
"""

import math

import art
from machines.c64.art import face, word

INK, PLATE = (34, 38, 47), (114, 105, 99)
WHITE, GREY = (213, 204, 186), (143, 136, 126)  # the two keycap plastics
PPM = 9.0
SWATCH = {"black": "#1c1c1d", "void": "#060606", "socket": "#2b2b2d", "groove": "#8f8676", "red": "#9c2420",
          "white": "#d8d6cf", "yellow": "#c9a52c", "green": "#1d6b45", "gold": "#b09a5c", "lamp": "#f0322a",
          "dim": "#4b4c52", "button": "#aaa090", "mgroove": "#8b8375", "alu": "#d3d4cf", "insul": "#4a4846", "ledslot": "#2e2e31", "felt": "#d9d3c4", "ball": "#8f9294", "cable": "#1d1d1e",
          "seam": "#40392f", "lead": "#9d978a", "cream": "#bcb188", "rib": "#c2baa9"}  # fmt: skip


def emblem(d, x, y, s, ink):
    """The C= emblem, s high, upper left corner at x, y. Traced from the 1084-D type label."""
    r = s / 2
    cx, cy = x + r, y + r
    q, e = 0.5 * r, 0.35 * r
    a, b = math.degrees(math.acos(e / r)), math.degrees(math.acos(e / q))

    def arc(rad, p, z):
        return [(cx + rad * math.cos(math.radians(p + (z - p) * i / 40)), cy + rad * math.sin(math.radians(p + (z - p) * i / 40)))
                for i in range(41)]  # fmt: skip

    d.polygon(arc(r, a, 360 - a) + arc(q, 360 - b, b), fill=ink)
    for f in (-1, 1):
        d.polygon([(cx + 0.39 * r, cy + f * 0.05 * r), (cx + 0.39 * r, cy + f * 0.45 * r),
                   (cx + 1.22 * r, cy + f * 0.45 * r), (cx + 0.90 * r, cy + f * 0.05 * r)], fill=ink)  # fmt: skip


def fit(d, x, base, w, s, ink, h, font="Lato:black", stroke=0):
    """Text squeezed to exactly w wide, h = height of a capital, standing on `base`."""
    f = font_of(font, h / 0.72)
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=stroke, anchor="ls")
    im = art.Image.new("L", (x1 - x0, y1 - y0), 0)
    art.ImageDraw.Draw(im).text((-x0, -y0), s, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    im = im.resize((max(1, round(w)), im.height), art.Image.LANCZOS)
    d._image.paste(ink, (round(x), round(base + y0)), im)


def font_of(name, px):
    return face(name, px) if name.endswith(".ttf") else art.font(name, px)


BAR = "BarlowSemi-Medium.ttf"


def sheet(w, h, bg, k, ss=2):
    im = art.Image.new("RGB", (round(w * k) * ss, round(h * k) * ss), bg)
    return im, art.ImageDraw.Draw(im), k * ss


def done(im, ss=2):
    return im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS).convert("RGBA")


def pressed(draw, w, h, k=16, raised=False, dark=(84, 76, 62), light=(255, 251, 238), deep=0.13):
    """Lettering moulded in the case's own colour: only its lit and its shaded edges show."""
    ss = 3
    size = (round(w * k) * ss, round(h * k) * ss)
    mask = art.Image.new("L", size, 0)
    draw(art.ImageDraw.Draw(mask), k * ss)
    off = max(1, round(deep * k * ss))
    ch = art.Image.new("L", size, 0)
    up, down = ch.copy(), ch.copy()
    up.paste(mask, (-off // 2, -off))
    down.paste(mask, (off // 2, off))
    if raised:
        up, down = down, up
    from PIL import ImageChops

    lit, shade = ImageChops.subtract(down, mask), ImageChops.subtract(mask, down)
    face_ = mask.point(lambda v: v * 26 // 255)
    out = art.Image.new("RGBA", size, (*dark, 0))
    a = ImageChops.lighter(face_, shade.point(lambda v: v * 190 // 255))
    out.putalpha(a)
    hi = art.Image.new("RGBA", size, (*light, 0))
    hi.putalpha(lit.point(lambda v: v * 150 // 255))
    del up
    return art.Image.alpha_composite(out, hi).resize((size[0] // ss, size[1] // ss), art.Image.LANCZOS)


def legend(s, h, w=None, font="Michroma.ttf", raised=False, k=16):
    f = font_of(font, h / 0.72 * 100)
    n = (f.getbbox(s)[2] / 100 if w is None else w) + 1.2

    def draw(d, q):
        fit(d, 0.6 * q, (h + 0.6) * q, (n - 1.2) * q, s, 255, h * q, font, round(0.02 * h * q))

    return pressed(draw, n, h + 1.2, k, raised)


def printed(s, h, font, k=16):
    """Plain dark print, in a picture of the same size as that of `legend`."""
    f = font_of(font, h / 0.72 * 100)
    n = f.getbbox(s)[2] / 100 + 1.2
    im = art.Image.new("RGBA", (round(n * k) * 3, round((h + 1.2) * k) * 3), (*INK, 0))
    fit(art.ImageDraw.Draw(im), 0.6 * k * 3, (h + 0.6) * k * 3, (n - 1.2) * k * 3, s, (*INK, 255), h * k * 3, font)
    return im.resize((im.width // 3, im.height // 3), art.Image.LANCZOS)


def badge_case():
    im, d, k = sheet(15.4, 15.2, PLATE, 22)
    emblem(d, 2.2 * k, 2.1 * k, 10.9 * k, (246, 243, 234))
    return done(im)


def badge_monitor():
    im, d, k = sheet(66, 13, (118, 112, 103), 17)
    ink = (232, 230, 224)
    emblem(d, 2.9 * k, 2.5 * k, 5.0 * k, ink)
    fit(d, 9.6 * k, 7.0 * k, 31 * k, "Commodore", ink, 3.7 * k)
    word(d, 42.2 * k, 5.1 * k, 21 * k, "1084S", ink, 4.6 * k, 0.045)
    f = face("Michroma.ttf", 3.0 * k)
    n = "VIDEO MONITOR"
    step = 60.2 * k / (len(n) - 1)
    for i, c in enumerate(n):
        d.text((3.3 * k + 0.2 * k + i * step * 0.992, 11.3 * k), c, font=f, fill=(206, 203, 196), anchor="ms" if i else "ls")
    return done(im)


def type_label():
    """Type label of the monitor, 73 x 57 mm. No serial number."""
    im, d, k = sheet(73, 57, (176, 170, 158), 13)
    ink = (26, 25, 24)

    def t(x, y, s, h, w=None, font=BAR):
        f = font_of(font, h / 0.72 * k)
        fit(d, x * k, y * k, w * k if w else d.textlength(s, font=f), s, ink, h * k, font)

    emblem(d, 1.9 * k, 1.7 * k, 4.1 * k, ink)
    t(7.4, 5.2, "Commodore", 2.75, 25, "Lato:black")
    t(34.8, 5.2, "MODEL NO.1084S-D   120V~60Hz 1.0A", 2.2, 35.4)
    w = round(0.36 * k)
    d.rectangle((1.9 * k, 6.7 * k, 70.6 * k, 23.8 * k), outline=ink, width=w)
    d.line((1.9 * k, 18.8 * k, 70.6 * k, 18.8 * k), fill=ink, width=w)
    d.line((50 * k, 18.8 * k, 50 * k, 23.8 * k), fill=ink, width=w)
    for i, (s, n) in enumerate((("CERTIFIED TO COMPLY WITH THE LIMITS FOR A CLASS B COMPUTING", 66),
                                ("DEVICE PURSUANT TO SUBPART J OF PART 15 OF FCC RULES. SEE", 63.5),
                                ("INSTRUCTIONS IF INTERFERENCE TO RADIO RECEPTION IS SUSPECTED.", 65.4))):  # fmt: skip
        t(3.3, 10.7 + i * 3.05, s, 1.95, n)
    t(3.6, 22.3, "FCC ID: BR97NF1084S-D", 1.9, 22.4)
    t(33.5, 22.3, "MADE IN KOREA", 1.9, 15)
    t(51.8, 22.3, "DHHS CODE: G7NF", 1.9, 16.4)
    t(1.7, 33.0, "MANUFACTURED", 1.8, 14.7)
    t(21.8, 31.9, "OCTOBER, 1988", 2.7, 25, "Nimbus Sans")
    t(1.7, 42.4, "SERIAL NO.", 1.8, 10)
    t(1.7, 52.2, "COMMODORE BUSINESS MACHINES, INC.", 1.6, 43, "Nimbus Sans")
    t(1.7, 55.2, "West Chester, PA 19380", 1.6, 26, "Nimbus Sans")
    t(56, 28.6, "EDP Equip", 1.4, 7.5)
    d.ellipse((54.7 * k, 29.2 * k, 63.7 * k, 38.2 * k), outline=ink, width=round(0.32 * k))
    t(56.8, 34.8, "U", 3.4, 2.7)
    t(59.4, 36.6, "L", 3.4, 2.2)
    t(64.6, 34.2, "Listed", 1.4, 4.4)
    d.arc((54.6 * k, 40.6 * k, 63 * k, 49 * k), 40, 325, fill=ink, width=round(1.1 * k))
    t(56.7, 46.4, "SA", 3.1, 5.4)
    t(55, 52.2, "MADE IN KOREA", 1.6, 14.6)
    return done(im)


def mouse_label():
    """Label under the mouse, 47 x 14 mm; no serial number."""
    im, d, k = sheet(47, 14, (222, 217, 206), 14)
    ink = (92, 92, 94)
    emblem(d, 2.4 * k, 1.5 * k, 3.7 * k, ink)
    word(d, 7.6 * k, 3.4 * k, 27 * k, "commodore", ink, 3.1 * k)
    fit(d, 23.5 * k, 12.6 * k, 21.4 * k, "MADE IN MALAYSIA", ink, 1.6 * k, "Nimbus Sans")
    return done(im)


NOTICE = ("PRODUCT  CERTIFIED  TO  COMPLY  WITH  DHHS  RULES  21  CFR", "SUBCHAPTER  J  APPLICABLE  AT  DATE  OF  MANUFACTURE.",
          "CAUTION:  TO  PREVENT  ELECTRIC  SHOCK,  DO  NOT  REMOVE  BACK.", "NO  USER-SERVICEABLE  PARTS  INSIDE.     REFER  SERVICING  TO",
          "QUALIFIED  SERVICE  PERSONNEL.", "WARNING:  SHOCK  HAZARD\u2013DO  NOT  OPEN.", "AVIS:  RISQUE  DE  CHOC  ELECTRIQUE\u2013NE  PAS  OUVRIR.")  # fmt: skip
NOTICE_W = (114, 105, 114, 114.5, 58, 79, 95.5)


def notice():
    def draw(d, k):
        for i, (s, w) in enumerate(zip(NOTICE, NOTICE_W, strict=True)):
            fit(d, 1 * k, (3.6 + i * 4.62) * k, w * k, s, 255, 2.9 * k, BAR, round(0.09 * k))

    return pressed(draw, 118, 33, 11, True, deep=0.24)


def sticker():
    im, d, k = sheet(52, 24.5, (216, 215, 211), 14)
    ink = (52, 51, 54)
    fit(d, 18.4 * k, 5.8 * k, 19 * k, "WARNING", ink, 3.0 * k, "Nimbus Sans:bold")
    for i, (s, w) in enumerate((("TO PREVENT DAMAGE TURN", 43.7), ("POWER OFF BEFORE CON-", 43.7), ("NECTING   OR   REMOVING", 43.9), ("CABLES.", 14))):
        fit(d, 4 * k, (10.9 + i * 3.7) * k, w * k, s, ink, 2.2 * k, "Nimbus Sans")
    return done(im)


def case_label():
    """Under the computer, 46 x 34 mm; the serial field is left empty."""
    im, d, k = sheet(46, 34, (214, 211, 204), 13)
    ink = (52, 50, 48)

    def t(x, y, s, h, w):
        fit(d, x * k, y * k, w * k, s, ink, h * k, "Nimbus Sans")

    emblem(d, 8 * k, 1.1 * k, 3.6 * k, ink)
    word(d, 13.4 * k, 2.9 * k, 25 * k, "commodore", ink, 3.0 * k)
    for y in (5.4, 8.2, 10.8, 14.2, 22, 27.4):
        d.line((1 * k, y * k, 45 * k, y * k), fill=ink, width=round(0.14 * k))
    t(15, 7.6, "MODEL   A500", 1.5, 16)
    t(2, 10.2, "POWER 5VDC @4.5A  12VDC @1A  -12VDC @.1A", 1.2, 42)
    t(2, 13.2, "SERIAL  NO.", 1.6, 13)
    t(8, 16.7, "FCC  ID.  NO.  BR98YV-B52", 1.5, 30)
    t(16, 19, "MADE IN U.S.A.", 1.2, 14)
    t(3, 21.4, "Funkentstort n. DBP-Vfg. 1046/84", 1.3, 40)
    for i, (s, w) in enumerate((("Certified to comply with Class B limits,", 40), ("Part 15 of FCC Rules. See instructions", 40), ("if radio interference is suspected.", 32))):
        t(3, 23.7 + i * 1.6, s, 1.0, w)
    d.ellipse((2.4 * k, 28.2 * k, 7 * k, 32.8 * k), outline=ink, width=round(0.2 * k))
    t(3.6, 31.4, "UL", 1.6, 2.4)
    for i, s in enumerate(("ATTEMPTED REPAIR BY", "UNAUTHORIZED PERSONS", "VOIDS WARRANTY")):
        t(12, 29.4 + i * 1.7, s, 1.1, (21, 23, 17)[i])
    return done(im)


# --- keys -------------------------------------------------------------------

SANS, BOLD = "Nimbus Sans", "Nimbus Sans:bold"


def _a(d, k, x, y, solid):
    """The Amiga A: slanted serif letter, filled on the left key, outlined on the right one."""
    p = [(0, 0), (1.2, 0), (1.2, .35), (.95, .45), (1.4, 1.2), (2.35, 1.2), (2.3, .45), (2.0, .35), (2.0, 0), (3.7, 0), (3.7, .35),
         (3.4, .5), (3.15, 4.1), (2.7, 4.1), (.55, .55), (0, .35)]  # fmt: skip
    q = [((x + a) * k, (y - b) * k) for a, b in p]
    hole = [((x + a) * k, (y - b) * k) for a, b in ((1.68, 1.65), (2.38, 1.65), (2.42, 2.95))]
    if solid:
        d.polygon(q, fill=INK)
        d.polygon(hole, fill=GREY)
    else:
        for z in (q, hole):
            d.line([*z, z[0]], fill=INK, width=round(0.2 * k), joint="curve")


def _line(d, k, x0, y0, x1, y1, w=0.42, head=1.6):
    """Arrow with a solid head at x1, y1."""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    d.line((x0 * k, y0 * k, (x1 - ux) * k, (y1 - uy) * k), fill=INK, width=round(w * k))
    bx, by = x1 - ux * head, y1 - uy * head
    d.polygon([(x1 * k, y1 * k), ((bx - uy * head * 0.42) * k, (by + ux * head * 0.42) * k),
               ((bx + uy * head * 0.42) * k, (by - ux * head * 0.42) * k)], fill=INK)  # fmt: skip


def top_art(key, w, h):
    s, bg = key["top"], key["bg"]
    ss = 3
    k = PPM * ss
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)

    def t(x, y, txt, cap, font=SANS, anchor="ls", heavy=0.0):
        d.text((x * k, y * k), txt, font=art.font(font, cap / 0.72 * k), fill=INK, anchor=anchor,
               stroke_width=round(heavy * k), stroke_fill=INK)  # fmt: skip

    if s == "shift":
        p = [(1.4, 3.7), (3.6, 1.4), (5.8, 3.7), (4.6, 3.7), (4.6, 5.6), (2.6, 5.6), (2.6, 3.7)]
        d.line([(a * k, b * k) for a, b in [*p, p[0], p[1]]], fill=INK, width=round(0.42 * k), joint="curve")
    elif s == "tab":
        for y, a, b in ((2.8, 6.6, 1.7), (9.8, 1.4, 6.3)):
            _line(d, k, a, y, b, y)
            d.line(((b - 0.1 if b < a else b + 0.1) * k, (y - 1.3) * k, (b - 0.1 if b < a else b + 0.1) * k, (y + 1.3) * k), fill=INK, width=round(0.36 * k))
    elif s == "bksp":
        _line(d, k, 7.4, 2.7, 1.9, 2.7)
    elif s == "ret":
        x, y0, y1 = w - 9.6, 9.6, 23.2
        d.line((x * k, y0 * k, x * k, y1 * k), fill=INK, width=round(0.6 * k))
        d.line(((x + 0.3) * k, y1 * k, (x - 9) * k, y1 * k), fill=INK, width=round(0.6 * k))
        d.polygon([((x - 12) * k, y1 * k), ((x - 9.2) * k, (y1 - 1.2) * k), ((x - 9.2) * k, (y1 + 1.2) * k)], fill=INK)
    elif s in ("up", "down", "left", "right"):
        cx, cy = 5.6, 4.2
        dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[s]
        _line(d, k, cx - dx * 2.7, cy - dy * 2.7, cx + dx * 2.7, cy + dy * 2.7)
    elif s == "amiL":
        _a(d, k, 3.4, 5.4, True)
    elif s == "amiR":
        _a(d, k, 2.4, 5.4, False)
    elif s == "caps":
        d.ellipse(((w - 4.9) * k, 1.1 * k, (w - 2.1) * k, 3.9 * k), fill=(72, 70, 71))
        t(w / 2, 7.4, "Caps", 2.0, BOLD, "ms")
        t(w / 2, 11.2, "Lock", 2.0, BOLD, "ms")
    elif s == "Enter":
        for i, c in enumerate(s):
            t(3.2, 3.8 + i * 3.6, c, 1.9, BOLD, "ms")
    elif "\n" in s:
        a, b = s.split("\n")
        t(3.0, 4.2, a, 2.6, anchor="ms", heavy=0.075)
        t(3.0, 11.6, b, 2.6, anchor="ms", heavy=0.075)
    elif key.get("pad"):
        t(4.4, 5.0, s, 3.4, anchor="ms", heavy=0.075)
    elif len(s) == 1:
        t(1.9, 5.6, s, 4.0, heavy=0.085)
    else:
        t(1.6, 3.9, s, 2.2, BOLD, heavy=0.02)
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def front_art(key, w=13.4, h=4.6):
    ss = 3
    k = 11 * ss
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    s, cx = key["front"], w / 2
    if s in ("up", "down", "left", "right"):
        dx, dy = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}[s]
        q = 1.6 if dy else 2.4
        _line(d, k, cx - dx * q, 2.3 - dy * q, cx + dx * q, 2.3 + dy * q, 0.3, 1.2)
    else:
        d.text((cx * k, 3.3 * k), s, font=art.font("Nimbus Sans:italic", 2.1 / 0.72 * k), fill=INK, anchor="ms",
               stroke_width=round(0.05 * k), stroke_fill=INK)  # fmt: skip
    return im.resize((round(w * 11), round(h * 11)), art.Image.LANCZOS)


PORTS = {"1 JOYSTICK": 20.3, "2 JOYSTICK": 20.7, "R AUDIO": 14.9, "L AUDIO": 13.8, "DISK DRIVE": 20.3, "SERIAL PORT": 23.2,
         "PARALLEL PORT": 26.8, "POWER": 12, "RGB-VIDEO": 16.1, "MONO": 8.8}  # fmt: skip
ADJUST = ("VOLUME", "GREEN", "COLOR", "CONTRAST", "BRIGHTNESS", "H PHASE")
MONITOR = ("RIGHT", "LEFT", "VIDEO", "CHROMA", "RGB MODE", "DIGITAL", "ANALOG", "RGB INPUT", "V-HEIGHT")


def artwork(a, keys, size):
    """keys: dicts (top, front, bg, w); size(key) gives a keytop in mm."""
    out, at = {}, art.Atlas(2048, 2048, pad=5)

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    for name, make in (("type", type_label), ("under", case_label), ("bcase", badge_case), ("notice", notice), ("sticker", sticker),
                       ("bmon", badge_monitor), ("under_mouse", mouse_label)):  # fmt: skip
        put(name, make())
    for s, w in PORTS.items():
        put(s, legend(s, 2.3, w, "Nimbus Sans:bold", True, k=22))
    for s, w in (("PWR", 12.8), ("DRV", 10.4)):
        put(s, legend({"PWR": "POWER", "DRV": "DRIVE"}[s], 2.75, w, "Nimbus Sans"))
    put("BTN", legend("POWER", 2.0, 11, k=18))
    for s in ADJUST:
        put("a" + s, legend(s, 1.25, None, "Nimbus Sans", k=18))
    for s in MONITOR:
        put("m" + s, printed(s, 2.3, BAR))

    def em(d, k):
        emblem(d, 0.9 * k, 1.2 * k, 6.6 * k, 255)

    put("plug", pressed(em, 9, 9, raised=True))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    ka = art.Atlas(2048, 1536, bg=(*WHITE, 255), pad=4)
    blank = {}
    for c in (WHITE, GREY):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        blank[c] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    out["keys"] = [{"top": ka.add(top_art(k, *size(k))) if k["top"] else None,
                    "front": at.add(front_art(k)) if k.get("front") else None, "blank": blank[tuple(k["bg"])]} for k in keys]  # fmt: skip
    at.im.save(f"{a}/a500_decals.png")
    ka.im.convert("RGB").save(f"{a}/a500_keys.png")
    return out
