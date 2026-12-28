"""Printed matter of the FLORA Prius 330J set, all drawn here: the maker's word, the small signs on the front, the rows of
holes, connector faces and the Japanese key legends. No serial numbers. Sources: prius330j.sources.md.
"""

import math

import art
import ports

INK = (74, 76, 82)
FAINT = (120, 122, 126)
KEY = (92, 94, 100)
LATIN = "Helvetica Neue"
KANA = "Hiragino Kaku Gothic ProN"
TOP = (6.0, 4.8)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#1c1d1f", "black": "#0f0f10", "void": "#060607", "gold": "#b39a5a", "well": "#1a1b1d", "wheel": "#77797b", "tray": "#303236",
          "rubber": "#2a2b2d", "lamp": "#33362f", "kledoff": "#565b50", "plum": "#6d2438", "plugblue": "#2d3f9a", "irda": "#17090d", "seam": "#6f6f68", "kwell": "#5c5c58",
          "purple": "#6f66ad", "mint": "#3d9c7d", "bright": "#c4c6c6", "beige": "#d9d5c6"}  # fmt: skip


def clear(w, h, k, ink=INK):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ink, 0))
    return im, art.ImageDraw.Draw(im)


def small(im, by=4):
    return im.resize((max(1, im.width // by), max(1, im.height // by)), art.Image.LANCZOS)


def hitachi(px, ink):
    """The maker's wide capitals, letter shapes after the word on the maker's own label and catalogue; px = letter height."""
    k = px * 4 / 10
    im = art.Image.new("L", (round(64.7 * k), round(10 * k)), 0)
    d = art.ImageDraw.Draw(im)

    def poly(pts, v=255):
        d.polygon([(x * k, y * k) for x, y in pts], fill=v)

    def bar(x0, y0, x1, y1):
        poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

    def h(x):
        bar(x, 0, x + 2.7, 10)
        bar(x + 8.1, 0, x + 10.8, 10)
        bar(x, 3.9, x + 10.8, 6.0)

    h(0)
    bar(12.5, 0, 15.2, 10)
    bar(16.3, 0, 26.3, 2.1)
    bar(19.95, 0, 22.65, 10)
    poly([(29.7, 0), (32.9, 0), (37.5, 10), (34.5, 10), (31.3, 2.3), (28.1, 10), (25.1, 10)])
    bar(28, 5.9, 34.6, 7.7)
    d.ellipse((37.6 * k, 0, 48.4 * k, 10 * k), fill=255)
    d.ellipse((40.4 * k, 2.0 * k, 45.7 * k, 8.0 * k), fill=0)
    d.rectangle((44.6 * k, 3.7 * k, 49 * k, 6.3 * k), fill=0)
    h(49.6)
    bar(62.0, 0, 64.7, 10)
    im = im.resize((im.width // 4, im.height // 4), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def sign(kind, ink=FAINT):
    """3 mm signs: beside the front lamps, on the power button and over the sockets."""
    k = 120
    im, d = clear(4, 4, k, ink)
    w = round(0.32 * k)

    def line(*p):
        d.line([(x * k, y * k) for x, y in p], fill=(*ink, 255), width=w, joint="curve")

    def ring(x0, y0, x1, y1, a=0, b=360):
        d.arc((x0 * k, y0 * k, x1 * k, y1 * k), a, b, fill=(*ink, 255), width=w)

    if kind == "power":
        ring(0.8, 0.9, 3.2, 3.3, -55, 235)
        line((2, 0.5), (2, 2.0))
    elif kind == "disk":
        ring(0.7, 0.6, 3.3, 1.6)
        ring(0.7, 2.4, 3.3, 3.4, 0, 180)
        line((0.84, 1.1), (0.84, 2.9))
        line((3.16, 1.1), (3.16, 2.9))
    elif kind == "sleep":
        d.ellipse((0.7 * k, 0.6 * k, 3.4 * k, 3.3 * k), fill=(*ink, 255))
        d.ellipse((1.5 * k, 0.2 * k, 3.9 * k, 2.6 * k), fill=(*ink, 0))
    elif kind == "cross":
        for q in ((1.65, 0.3, 2.35, 3.7), (0.3, 1.65, 3.7, 2.35)):
            d.rectangle([c * k for c in q], fill=(24, 24, 25, 255))
    return small(im, 6)


def holes(nx, nz, px, pz, r, ink=(22, 22, 24), k=16):
    im, d = clear(nx * px, nz * pz, k * 3, ink)
    for i in range(nx):
        for j in range(nz):
            x, y = (i + 0.5) * px, (j + 0.5) * pz
            d.ellipse([c * k * 3 for c in (x - r, y - r, x + r, y + r)], fill=(*ink, 255))
    return small(im, 3)


def squares(nx, nz, p, s, k=12):
    im, d = clear(nx * p, nz * p, k, (16, 17, 19))
    for i in range(nx):
        for j in range(nz):
            x, y = (i + 0.5) * p, (j + 0.5) * p
            d.rectangle([c * k for c in (x - s / 2, y - s / 2, x + s / 2, y + s / 2)], fill=(16, 17, 19, 255))
    return im


def vga():
    x = [(i - 2) * 2.3 for i in range(5)]
    return ports.face_art(
        16.8, 8.3, [(q + s, z, 0.55) for z, s in ((2, 0.6), (0, -0.55), (-2, 0.6)) for q in x], bg=(38, 54, 140)
    )


def dfp():
    """20 contacts of the digital flat panel port, in two rows on a tongue."""
    x = [(i - 4.5) * 1.27 for i in range(10)]
    return ports.face_art(
        18,
        5.2,
        slots=[(0, 0, 14.4, 1.7, (46, 46, 50)), *((q, z, 0.6, 0.7, (150, 128, 74)) for q in x for z in (0.95, -0.95))],
    )


def tinted(pic, c):
    return art.Image.blend(pic.convert("RGB"), art.Image.new("RGB", pic.size, c), 0.72)


# --- key legends ---------------------------------------------------------------


def jp(text):
    """A legend in the Japanese face, for art.keytop: x, y the left end of its base line, s the height of a character."""

    def draw(d, x, y, s, ink):
        f = art.font(KANA, s * 1.05)
        for i, line in enumerate(text.split("\n")):
            d.text((x, y + i * s * 1.18), line, font=f, fill=ink, anchor="ls")

    return draw


def backs(d, x, y, s, ink):
    """Arrow of the Return key: down and to the left."""
    w = max(1, round(s * 0.09))
    d.line([(x + s, y), (x + s, y + s * 0.62), (x + s * 0.3, y + s * 0.62)], fill=ink, width=w)
    d.polygon([(x, y + s * 0.62), (x + s * 0.4, y + s * 0.42), (x + s * 0.4, y + s * 0.82)], fill=ink)


def window(d, x, y, s, ink):
    """Four waving panes with a tail."""
    for i in (0, 1):
        for j in (0, 1):
            pts = []
            for u, v in ((0.03, 0.03), (0.35, 0.03), (0.35, 0.44), (0.03, 0.44)):
                u, v = u + i * 0.38, v + j * 0.5
                pts.append((x + s * (0.2 + u), y + s * (v + 0.07 * math.sin((u + 0.1) * 6.0))))
            d.polygon(pts, fill=ink)
    for j in range(4):
        d.line(
            (x, y + s * (0.12 + 0.24 * j), x + s * 0.14, y + s * (0.08 + 0.24 * j)),
            fill=ink,
            width=max(1, round(s * 0.09)),
        )


def menu(d, x, y, s, ink):
    w = max(1, round(s * 0.08))
    d.rectangle((x, y, x + s * 0.8, y + s), outline=ink, width=w)
    for q in (0.25, 0.5, 0.75):
        d.line((x + s * 0.18, y + q * s, x + s * 0.62, y + q * s), fill=ink, width=w)


def legend(code):
    """Items of one keycap. "2:s|d|k|t": shifted sign, sign, kana, small kana above it; "1:A|kana|t": a letter."""
    kind, _, rest = code.partition(":")
    if kind in "12" and rest:
        p = rest.split("|")
        out = []
        if kind == "2":
            s, c, k, *t = p
            out += [("t", 1.5, 5.0, 2.7, s)] if s else []
            out += [("t", 1.5, 11.8, 3.0, c)]
        else:
            c, k, *t = p
            out += [("t", 1.5, 5.4, 3.3, c)]
        out += [("fn", 7.6, 12.2, 3.2, jp(k))] if k else []
        out += [("fn", 7.9, 5.4, 2.7, jp(t[0]))] if t and t[0] else []
        return out
    if kind == "n":
        a, _, b = rest.partition("|")
        return [
            ("t", 1.7, 5.6, 3.3, a),
            *([("a", 1.9, 8.2, 3.6, b)] if b in ("l", "r", "u", "d") else [("t", 1.7, 11.4, 2.0, b)] if b else []),
        ]
    if kind == "a":
        return [("a", 2.0, 2.6, 4.6, rest)]
    if kind == "j":
        return [("fn", 1.5, 5.0, 2.7, jp(rest))]
    special = {"ENTER": [("t", 2.4, 5.4, 2.5, "Enter"), ("fn", 2.6, 8.4, 5.6, backs)], "WIN": [("fn", 2.4, 3.0, 6.0, window)], "MENU": [("fn", 3.2, 3.0, 5.6, menu)],
               "CAPS": [("t", 1.6, 4.8, 2.4, "Caps Lock"), ("fn", 1.6, 10.6, 2.6, jp("英数"))]}  # fmt: skip
    if code in special:
        return special[code]
    size = 2.0 if "\n" in code else 2.4
    return [("t", 1.6, 4.8, size, code)]


ROW1 = [
    "j:半角/\n全角",
    "2:!|1|ぬ",
    '2:"|2|ふ',
    "2:#|3|あ|ぁ",
    "2:$|4|う|ぅ",
    "2:%|5|え|ぇ",
    "2:&|6|お|ぉ",
    "2:'|7|や|ゃ",
    "2:(|8|ゆ|ゅ",
    "2:)|9|よ|ょ",
    "2:|0|わ|を",
    "2:=|-|ほ",
    "2:~|^|へ",
    "2:¦|¥|ー",
    "Back\nspace",
]
ROW2 = [
    "1:Q|た",
    "1:W|て",
    "1:E|い|ぃ",
    "1:R|す",
    "1:T|か",
    "1:Y|ん",
    "1:U|な",
    "1:I|に",
    "1:O|ら",
    "1:P|せ",
    "2:`|@|゛",
    "2:{|[|゜|「",
]
ROW3 = [
    "1:A|ち",
    "1:S|と",
    "1:D|し",
    "1:F|は",
    "1:G|き",
    "1:H|く",
    "1:J|ま",
    "1:K|の",
    "1:L|り",
    "2:+|;|れ",
    "2:*|:|け",
    "2:}|]|む|」",
]
ROW4 = [
    "1:Z|つ|っ",
    "1:X|さ",
    "1:C|そ",
    "1:V|ひ",
    "1:B|こ",
    "1:N|み",
    "1:M|も",
    "2:<|,|ね|、",
    "2:>|.|る|。",
    "2:?|/|め|・",
    "2:_|\\|ろ",
]
FRONTS = {"f_all": ("全候補", KANA), "f_roma": ("ローマ字", KANA), "f_sys": ("SysRq", LATIN), "f_brk": ("Break", LATIN)}


def artwork(a):
    from machines import prius330j_kbd as kbd

    import keyboard as kb

    out = {}
    at = art.Atlas(1024, 512, bg=(40, 40, 42, 255), pad=6)
    dt = art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas):
        if atlas is at:  # socket faces are drawn far finer than they show
            pic = pic.resize((round(pic.width * 130 / pic.height), 130), art.Image.LANCZOS)
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("vga", vga(), at)
    put("db25", ports.face_art(39.3, 8.4, ports.rows(25)), at)
    put("dfp", dfp(), at)
    face = ports.minidin_art(9.6, 6)
    put("kb", tinted(face, (112, 100, 178)), at)
    put("ms", tinted(face, (70, 160, 128)), at)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/pj_plates.png")
    put("speaker", holes(14, 10, 3.0, 3.0, 0.86), dt)
    put("vents", squares(18, 6, 3.1, 2.1), dt)
    put("perf", holes(48, 2, 4.6, 7.0, 0.62, (92, 92, 90), 8), dt)
    put("hitachi", hitachi(44, INK), dt)
    put("hitachi2", hitachi(30, FAINT), dt)
    for n in ("power", "disk", "sleep", "cross"):
        put(n, sign(n), dt)
    for n, (s, f) in FRONTS.items():
        put(n, art.text(s, f + (":medium" if f == LATIN else ""), 46, KEY), dt)
    for n, s in (("l_num", "Num Lock"), ("l_caps", "Caps Lock"), ("l_scroll", "Scroll Lock")):
        put(n, art.text(s, LATIN, 34, FAINT), dt)
    dt.im.save(f"{a}/pj_decals.png")
    caps = kbd.keys()[0]
    order = sorted(range(len(caps)), key=lambda i: -caps[i].h)  # shelves of like height waste no room
    made = kb.legends([caps[i] for i in order], f"{a}/pj_keys.png", KEY, LATIN, TOP, 7.8, (2048, 1024))
    out["keys"] = {"white": made["white"], "rects": [r for _, r in sorted(zip(order, made["rects"], strict=True))]}
    return out


__all__ = ["FRONTS", "SWATCH", "TOP", "artwork", "legend"]
