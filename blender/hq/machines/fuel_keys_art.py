"""Print on the Fuel's slate keyboard (SGI 062-0046-001) and mouse (063-0009-002): white legends on dark keys, lamp signs, the two labels underneath.
Serial and approval numbers that belong to one unit are left out of the labels.
"""

import art
import keyboard as kb

from machines import fuel_marks as marks

TOPCUT = (6.2, 4.3)
FACE = "Helvetica Neue:medium"
KEYTONE = (47, 49, 57)
LEGEND = (224, 230, 236)
NAV, NUM = 297.2, 364.6  # left edges of the two right-hand blocks, from the photo


def tab_arrows(d, x, y, s, ink):
    """Two arrows against their stops."""
    w, p = s, max(2, round(s * 0.055))
    for row, way in ((0.0, -1), (0.46, 1)):
        yy = y + (row + 0.18) * s
        a, b = (x, x + w) if way < 0 else (x + w, x)
        d.line((a, yy - 0.17 * s, a, yy + 0.17 * s), fill=ink, width=p)
        d.line((a, yy, b, yy), fill=ink, width=p)
        t = a - way * 0.05 * s
        d.polygon([(t, yy), (t - way * 0.26 * s, yy - 0.12 * s), (t - way * 0.26 * s, yy + 0.12 * s)], fill=ink)


def shift_arrow(d, x, y, s, ink):
    p = [(0.5, 0), (1, 0.52), (0.74, 0.52), (0.74, 1), (0.26, 1), (0.26, 0.52), (0, 0.52)]
    q = [(x + a * s, y + b * s) for a, b in p]
    d.line([*q, q[0], q[1]], fill=ink, width=max(2, round(s * 0.09)), joint="curve")


def long_arrow(turn):
    def draw(d, x, y, s, ink):
        p = max(2, round(s * 0.07))
        if turn:
            d.line((x + s, y - 0.2 * s, x + s, y), fill=ink, width=p)
        d.line((x + 0.2 * s, y, x + s, y), fill=ink, width=p)
        d.polygon([(x, y), (x + 0.3 * s, y - 0.12 * s), (x + 0.3 * s, y + 0.12 * s)], fill=ink)

    return draw


def small_arrow(way):
    def draw(d, x, y, s, ink):
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        cx, cy, h, p = x + s / 2, y + s / 2, s / 2, max(2, round(s * 0.075))
        d.line((cx - dx * h, cy - dy * h, cx + dx * h * 0.6, cy + dy * h * 0.6), fill=ink, width=p)
        nx, ny = -dy * s * 0.16, dx * s * 0.16
        t = (cx + dx * h * 0.25, cy + dy * h * 0.25)
        d.polygon([(cx + dx * h, cy + dy * h), (t[0] + nx, t[1] + ny), (t[0] - nx, t[1] - ny)], fill=ink)

    return draw


def keys():
    """All 101 keys; origin at the top left corner of the ` key, y grows towards the typist."""
    u, out = kb.U, []

    def add(x, y, spec, **kw):
        out.extend(kb.row(x, y, spec, **kw)[0])

    def one(c):
        return [("t", 1.5, 5.4, 4.0, c)]

    def two(a, b):
        return [("t", 1.7, 4.6, 3.1, a), ("t", 1.7, 11.6, 3.1, b)]

    def word(s, x=1.6, y=8.6, size=2.6):
        return [("t", x, y, size, s)]

    def pair(a, b):
        return [("t", 1.6, 7.0, 2.6, a), ("t", 1.6, 10.1, 2.6, b)]

    nums = "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 _- +=".split()
    back = [("fn", 2.2, 7.3, 5.2, long_arrow(False)), ("t", 8.8, 8.5, 2.6, "Backspace")]
    add(0, 0, [*[(1, two(c[0], c[1])) for c in nums], (2, back)], row=1)
    tab = [("t", 1.6, 8.8, 2.6, "Tab"), ("fn", 9.8, 4.3, 6.4, tab_arrows)]
    mid = [(1, one(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]"))]
    add(0, u, [(1.5, tab), *mid, (1.5, two("¦", "\\"))], row=2)
    enter = [("fn", 2.0, 7.6, 7.4, long_arrow(True)), ("t", 11.2, 8.7, 2.6, "Enter")]
    home = [(1, one(c)) for c in "ASDFGHJKL"] + [(1, two(":", ";")), (1, two('"', "'"))]
    add(0, 2 * u, [(1.75, word("Caps Lock")), *home, (2.25, enter)], row=3)
    shift = [("fn", 1.9, 5.4, 4.2, shift_arrow), ("t", 7.6, 8.8, 2.6, "Shift")]
    low = [(1, one(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, shift), *low, (2.75, shift)], row=3)
    add(0, 4 * u, [(1.5, word("Ctrl")), (1.25, None), (1.5, word("Alt"))], row=4)
    out.append(kb.Key(4.25 * u, 4 * u, 6.5 * u, u, [], "a", 4, -0.7))
    add(10.75 * u, 4 * u, [(1.5, word("Alt")), (1.25, None), (1.5, word("Ctrl"))], row=4)
    add(NAV, 0, [(1, word("Insert")), (1, word("Home")), (1, pair("Page", "Up"))], row=1)
    add(NAV, u, [(1, word("Delete")), (1, word("End")), (1, pair("Page", "Down"))], row=2)
    add(NAV + u, 3 * u, [(1, [("fn", 1.7, 8.2, 4.6, small_arrow("u"))])], row=3)
    add(NAV, 4 * u, [(1, [("fn", 2.0, 8.6, 4.6, small_arrow(w))]) for w in "ldr"], row=4)
    add(NUM, 0, [(1, pair("Num", "Lock")), (1, word("/", 2.2, 8.6, 3.8)), (1, word("*", 2.2, 9.8, 4.4)), (1, word("–", 2.2, 8.0, 3.8))], row=1)

    def pad(c, below):
        more = [("fn", 1.8, 8.6, 4.6, small_arrow(below))] if len(below) == 1 else [("t", 1.7, 12.4, 2.5, below)] if below else []
        return one(c) + more

    add(NUM, u, [(1, pad("7", "Home")), (1, pad("8", "u")), (1, pad("9", "PgUp"))], row=2)
    add(NUM, 2 * u, [(1, pad("4", "l")), (1, pad("5", "")), (1, pad("6", "r"))], row=3)
    add(NUM, 3 * u, [(1, pad("1", "End")), (1, pad("2", "d")), (1, pad("3", "PgDn"))], row=3)
    add(NUM, 4 * u, [(2, pad("0", "Ins")), (1, pad(".", "Del"))], row=4)
    out.append(kb.Key(NUM + 3 * u, u, u, 2 * u, word("+", 2.0, 16.6, 4.0), "a", 2))
    out.append(kb.Key(NUM + 3 * u, 3 * u, u, 2 * u, word("Enter", 1.6, 18.0), "a", 3))
    fy = -1.5 * u
    add(0, fy, [(1, word("Esc"))], row=0)
    for k, x in enumerate((36.7, 123.3, 15 * u - 4 * u)):
        add(x, fy, [(1, word(f"F{4 * k + i}")) for i in range(1, 5)], row=0)
    prt = [("t", 1.4, 4.4, 2.5, "Print"), ("t", 1.4, 7.2, 2.5, "Screen"), ("t", 1.4, 11.6, 2.5, "SysRq")]
    scroll = [("t", 1.6, 6.0, 2.6, "Scroll"), ("t", 1.6, 8.9, 2.6, "Lock")]
    add(NAV, fy, [(1, prt), (1, scroll), (1, [("t", 1.6, 4.2, 2.6, "Pause"), ("t", 1.6, 11.2, 2.6, "Break")])], row=0)
    return out


def legends(a):
    """Like keyboard.legends, but light ink on the key's own dark colour."""
    ks = keys()
    at = art.Atlas(2048, 1024, bg=(*KEYTONE, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (12, 12), KEYTONE))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = [mid] * len(ks)
    for i in sorted(range(len(ks)), key=lambda i: -ks[i].h):
        k = ks[i]
        pic = k.items and art.keytop(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items, LEGEND, FACE, 7.8, KEYTONE)
        if pic:
            rects[i] = at.add(pic)
    at.im.convert("RGB").save(f"{a}/fuel_keys.png")
    return {"keys": {"white": mid, "rects": rects}}


def sign(what):
    from machines.fuel_art import Sign

    s = Sign(5.8, 5.8, 22, (205, 208, 208), 0.42)
    for x, y, a in ((1.2, 1.2, 180), (4.6, 1.2, 270), (4.6, 4.6, 0), (1.2, 4.6, 90)):
        s.arc(x, y, 0.9, a, a + 90)
    for a, b in (((1.2, 0.3), (4.6, 0.3)), ((1.2, 5.5), (4.6, 5.5)), ((0.3, 1.2), (0.3, 4.6)), ((5.5, 1.2), (5.5, 4.6))):
        s.line(a, b)
    if what == "num":
        s.line((2.4, 2.0), (3.0, 1.4), (3.0, 4.4), pen=0.5)
    elif what == "caps":
        s.line((1.9, 3.9), (2.9, 1.3), (3.9, 3.9), pen=0.46)
        s.line((2.25, 3.0), (3.55, 3.0), pen=0.42)
        s.line((1.6, 4.65), (4.2, 4.65), pen=0.26)
    else:
        s.poly((1.8, 1.6), (4.0, 1.6), (2.9, 3.6))
        s.line((1.5, 4.5), (4.3, 4.5), pen=0.3)
    return s.done()


def small_sgi(w, ppm, ink):
    from machines.fuel_art import polys

    q = w / 28.98
    return polys([[(x * q, y * q) for x, y in p] for p in marks.SGI], w, w * 0.8385, ppm, ink)


def decals(put):
    put("kb_sgi", small_sgi(16.4, 16, (208, 224, 232)))
    for w in ("num", "caps", "scroll"):
        put("lamp_" + w, sign(w))


def writer(im, k, ink):
    d = art.ImageDraw.Draw(im)

    def line(s, x, y, cap, spec="Helvetica", colour=ink):
        b = art.font(spec, 100).getbbox("H")
        d.text((x * k, y * k), s, font=art.font(spec, 100 * cap * k / (b[3] - b[1])), fill=colour, anchor="ls")

    return d, line


def keyboard_label(k=20):
    """62 x 34.5 mm. Serial number, bar code and approval numbers left blank."""
    from machines.fuel_art import Sign

    im = art.Image.new("RGB", (62 * k, round(34.5 * k)), (214, 212, 208))
    ink = (70, 70, 76)
    d, line = writer(im, k, ink)
    m = small_sgi(6.4, k, ink)
    im.paste(m, (2 * k, k), m)
    for i, (a, b) in enumerate((("SGI P/N.:", "062-0046-001"), ("DFE P/N.:", "99.P4381.011"), ("Model No.:", "6511-BN"), ("Serial No.:", ""))):
        line(a, 2, 8.4 + 2.7 * i, 1.5)
        line(b, 15, 8.4 + 2.7 * i, 1.5, "Helvetica:bold", (14, 14, 16))
    line("Rev.:", 30.5, 5.2, 1.5)
    line("A", 37.2, 5.1, 1.5, "Helvetica:bold", (14, 14, 16))
    d.rectangle((39.8 * k, 1.5 * k, 58.6 * k, 6.2 * k), outline=ink, width=3)
    line("FC", 40.8, 4.5, 2.2, "Helvetica:bold")
    line("Tested To Comply", 46.2, 3.3, 0.85)
    line("With FCC Standards", 46.2, 4.4, 0.85)
    line("FOR HOME OR OFFICE USE", 40.8, 5.8, 0.85)
    fcc = ("This device complies with part 15 of the", "FCC Rules. Operation is subject to the", "following two conditions: (1) this device", "may not cause harmful interference, and",
           "(2) this device must accept any interfer-", "ence received, including interference", "that may cause undesired operation.")  # fmt: skip
    for i, s in enumerate(fcc):
        line(s, 35.0, 7.4 + 1.05 * i, 0.68)
    line("Darfon Electronics Corp.", 1.8, 30.9, 1.2)
    line("Made in China", 1.8, 32.9, 1.2)
    s = Sign(5, 5, k, ink)
    s.disc(2.4, 2.4, 2.3)
    s.poly((1.5, 1.2), (2.3, 3.2), (4.9, 0.2), (3.8, -0.3), (2.5, 1.8), (2.2, 1.1), ink=0)
    p = s.done()
    im.paste(p, (34 * k, round(28.6 * k)), p)
    s = Sign(5.4, 4.4, k, ink, 0.6)
    s.arc(2.3, 2.2, 1.8, 95, 265)
    s.arc(5.1, 2.2, 1.8, 95, 265)
    s.line((3.4, 2.2), (4.8, 2.2))
    p = s.done()
    im.paste(p, (54 * k, 21 * k), p)
    d.rectangle((46.6 * k, 27.2 * k, 60.4 * k, 31.8 * k), outline=ink, width=2)
    d.line((54.4 * k, 27.2 * k, 54.4 * k, 31.8 * k), fill=ink, width=2)
    line("TÜV", 47.4, 30.0, 1.9)
    line("PRODUCT SERVICE", 47.2, 31.3, 0.5)
    line("EN 60950", 54.9, 29.9, 0.8)
    line("Rating    5V/0.3A", 48.2, 33.3, 1.0)
    d.line((52.0 * k, 32.7 * k, 53.2 * k, 32.7 * k), fill=ink, width=2)
    return im.resize((round(im.width * 0.45), round(im.height * 0.45)), art.Image.LANCZOS)


def mouse_label(k=20):
    """46 x 41 mm sheet; the outline is cut by the model. Serial number left out."""
    im = art.Image.new("RGB", (46 * k, 41 * k), (236, 238, 238))
    ink = (24, 28, 36)
    d, line = writer(im, k, ink)
    m = small_sgi(5.9, k, ink)
    im.paste(m, (5 * k, 9 * k), m)
    line("MODEL : M-S43", 5.0, 16.0, 1.05)
    line("SGI P/N: 063-0009-002", 5.4, 18.4, 1.0)
    line("Logitech P/N: 952782-0000", 5.4, 20.4, 1.0)
    d.rectangle((29.3 * k, 14.2 * k, 41.6 * k, 18 * k), outline=ink, width=3)
    line("FCC ID: DZL211106", 29.9, 15.8, 0.95)
    line("MADE IN CHINA", 29.9, 17.5, 0.95)
    line("CE", 34.6, 22.8, 2.6)
    line("Rating: 5V", 13.0, 30.6, 1.0)
    line("15 mA", 24.2, 30.6, 1.0)
    d.line((20.6 * k, 30.0 * k, 23.0 * k, 30.0 * k), fill=ink, width=3)
    return im.resize((round(im.width * 0.4), round(im.height * 0.4)), art.Image.LANCZOS)


def plates(sheet):
    sheet("kb_label", keyboard_label())
    sheet("mouse_label", mouse_label())
