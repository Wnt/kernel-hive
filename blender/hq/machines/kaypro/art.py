"""Artwork of the Kaypro II, drawn from measured outlines: side stripes and logo, panel print, legends.
Sources and sizes: sources.md. Millimetres, y down inside a picture."""

import art
import ports
from machines.vt100 import font as pen

BOLD = "Nimbus Sans:bold"
INK = (24, 26, 28)
BLUE = (31, 111, 178)
CAP, PAD, WHITE = (30, 31, 33), (44, 104, 156), (236, 234, 222)
PPM, SIDE_PPM = 15, 4.7
SIDE = (376.0, 153.0)  # the printed area of one side, from the rear edge and from the lower edge

# plain colours, folded into one opaque sheet
SWATCH = {
    "black": "#1b1c1e", "knob": "#232427", "cable": "#1d1e20", "red": "#c23a32", "lamp": "#7a1a18",
    "cordgrey": "#9a9d9f", "rubber": "#1e1f21", "beige": "#c8b999", "strap": "#33363a", "gold": "#b08d4a", "brass": "#a98f55",
    "clear": "#aeb2b4", "pale": "#b9b4a0", "dark": "#141517", "fuse": "#c9c6b8", "stop": "#6f5f58", "wire": "#a9abac",
}  # fmt: skip

# KAYPRO II as on the side of the case: corner points in the units of the measured photograph,
# 0-1739 along and 47 (top) - 247 (foot) down. Each letter: outline, then its counters.
LOGO = [
    [[(97, 47), (187, 47), (163, 128), (225, 47), (312, 47), (232, 148), (276, 247), (185, 247), (150, 150), (128, 247), (47, 247)]],
    [[(398, 47), (503, 47), (517, 247), (437, 247), (437, 230), (372, 230), (357, 247), (272, 247)],
     [(434, 118), (437, 186), (398, 186)]],
    [[(524, 47), (597, 47), (612, 98), (647, 47), (735, 47), (652, 148), (615, 247), (533, 247), (562, 150)]],
    [[(755, 47), (900, 47), (930, 54), (946, 72), (949, 100), (942, 145), (925, 172), (898, 186), (800, 186), (780, 247), (697, 247)],
     [(830, 84), (862, 84), (873, 92), (868, 125), (852, 144), (812, 144)]],
    [[(972, 47), (1120, 47), (1152, 53), (1170, 70), (1173, 100), (1163, 132), (1138, 146), (1101, 152), (1122, 172), (1127, 205),
      (1137, 247), (1053, 247), (1053, 200), (1040, 184), (1018, 184), (998, 247), (915, 247)],
     [(1048, 84), (1080, 84), (1091, 92), (1086, 122), (1070, 142), (1030, 142)]],
    [[(1238, 47), (1352, 47), (1380, 58), (1394, 78), (1392, 110), (1362, 208), (1340, 238), (1310, 249), (1200, 249), (1172, 242),
      (1156, 222), (1156, 190), (1184, 92), (1205, 60)],
     [(1280, 82), (1303, 82), (1313, 94), (1284, 200), (1268, 214), (1246, 214), (1237, 202), (1268, 96)]],
    [[(1507, 47), (1590, 47), (1533, 247), (1450, 247)]],
    [[(1608, 47), (1692, 47), (1637, 247), (1557, 247)]],
]  # fmt: skip
# height of the blue lines on the sides, and their width
LINES = [150.2, 122.4, 101.4, 87.1, 74.5, 64.8, 55.0, 47.3, 39.1, 31.1, 24.8, 18.6, 13.8, 9.3, 5.4, 1.8]
LW = 1.95


def logo(w, h, px):
    """White-on-black mask of the lettering, w x h pixels."""
    k = 4
    im = art.Image.new("L", (w * k, h * k), 0)
    d = art.ImageDraw.Draw(im)
    for letter in LOGO:
        for i, pts in enumerate(letter):
            p = [((x - 47) / 1645 * w * k, (y - 47) / 202 * h * k) for x, y in pts]
            d.polygon(p, fill=0 if i else 255)
    del d
    from PIL import ImageFilter

    im = im.filter(ImageFilter.GaussianBlur(px * k)).point(lambda v: 255 if v > 127 else 0)
    return im.resize((w, h), art.Image.LANCZOS)


def front_edge(z):
    """Distance of the sloping front edge of the hood from its rear edge."""
    return 332 + 41 * z / 203.2


def side(mirror):
    """Blue lines and the letters built on five of them; rear edge at the left, or at the right."""
    k = SIDE_PPM * 3
    w, h = round(SIDE[0] * k), round(SIDE[1] * k)
    m = art.Image.new("L", (w, h), 0)
    d = art.ImageDraw.Draw(m)

    def y(z):
        return (SIDE[1] - z) * k

    top, foot = LINES[6] + LW / 2, LINES[11] + LW / 2 + 1.3
    x0, x1 = 32.7, 302.6
    word = logo(round((x1 - x0) * k), round((top - foot) * k), 5)
    m.paste(word, (round((SIDE[0] - x1 if mirror else x0) * k), round(y(top))))
    for z in LINES[7:12]:  # a hairline of grey above each line that runs through the letters
        d.rectangle((0, y(z + LW / 2 + 1.25), w, y(z + LW / 2)), fill=0)
    for z in LINES:
        d.rectangle((0, y(z + LW / 2), w, y(z - LW / 2)), fill=255)
    a, b = front_edge(0) - 0.4, front_edge(SIDE[1]) - 0.4
    if mirror:
        d.polygon([(0, 0), ((SIDE[0] - b) * k, 0), ((SIDE[0] - a) * k, h), (0, h)], fill=0)
    else:
        d.polygon([(b * k, 0), (w, 0), (w, h), (a * k, h)], fill=0)
    del d
    out = art.Image.new("RGBA", (round(w / 3), round(h / 3)), (*BLUE, 0))
    out.putalpha(m.resize(out.size, art.Image.LANCZOS))
    return out


def inked(mask, ink):
    out = art.Image.new("RGBA", mask.size, (*ink, 0))
    out.putalpha(mask)
    return out


def words(s, w, cap, ink=INK, ppm=PPM):
    """One line of print, exactly w mm wide with capitals cap mm high."""
    t = art.text(s, BOLD, 220, ink, 0)
    c = art.text("H", BOLD, 220, ink, 0).height
    return t.resize((round(w * ppm), round(t.height * cap / c * ppm)), art.Image.LANCZOS)

SPACE = 0.3  # of the height of the letters, besides the gap on either side


def spaced(s, w, cap, ink, ppm, squeeze=0.93):
    """Medium-weight capitals of normal width, let out with even space between the letters until the line is w mm wide."""
    from PIL import ImageFilter

    glyphs = [None if c == " " else art.text(c, "Nimbus Sans", 220, ink, 0, squeeze) for c in s]
    k = art.text("H", "Nimbus Sans", 220, ink, 0).height / cap  # pixels to a millimetre
    fixed = sum(g.width for g in glyphs if g) + SPACE * k * cap * s.count(" ")
    gap = (w * k - fixed) / (len(s) - 1)
    im = art.Image.new("RGBA", (round(w * k), glyphs[0].height + 12), (*ink, 0))
    x = 0.0
    for g in glyphs:
        if g:
            im.alpha_composite(g, (round(x), 6))
        x += (g.width if g else SPACE * k * cap) + gap
    im.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(7)))
    return im.resize((round(w * ppm), round(im.height / k * ppm)), art.Image.LANCZOS)


def brushed(a):
    """Brushed aluminium, grain along x: a tone tile, and a normal and a roughness tile of its own."""
    import os

    import numpy as np

    rng, n = np.random.default_rng(3), 1024

    def streaks(n, reach):
        f = np.fft.fft2(rng.standard_normal((n, n)))
        kx, ky = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)
        v = np.fft.ifft2(f * np.exp(-((kx / reach) ** 2)) * (np.abs(ky) > 6)).real
        return v / v.std()

    v = np.clip(242 + 4.5 * streaks(n, 14) + 2.5 * streaks(n, 50), 190, 255).astype("uint8")
    art.Image.fromarray(np.dstack([v, v, v])).save(f"{a}/kay_brush.png")
    os.makedirs(f"{a}/brush", exist_ok=True)
    h = streaks(512, 7)
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.12
    nm = np.dstack([0 * h, dy, np.ones_like(h)])
    nm /= np.linalg.norm(nm, axis=2, keepdims=True)
    art.Image.fromarray(((nm * 0.5 + 0.5) * 255).round().astype("uint8")).save(f"{a}/brush/grain_n.png")
    g = np.clip(128 + 12 * h, 60, 200).astype("uint8")
    art.Image.fromarray(np.dstack([g * 0 + 255, g, g * 0])).save(f"{a}/brush/grain_r.png")


def nls():
    """The ring with N, L and S grown into it, measured on ebay 267699528229/12."""
    n = 640
    im = art.Image.new("L", (n + 20, n + 20), 0)
    d = art.ImageDraw.Draw(im)
    o = n / 2 + 10

    def p(*pts):
        return [(x - 1350 + o, y - 420 + o) for x, y in pts]

    d.ellipse((10, 10, n + 10, n + 10), outline=255, width=43)
    d.line(p((1330, 120), (1338, 500)), fill=255, width=42)
    d.line(p((1318, 502), (1447, 502)), fill=255, width=32)
    d.polygon(p((1125, 326), (1172, 326), (1238, 428), (1238, 326), (1280, 326), (1280, 522), (1236, 522), (1167, 418), (1172, 650), (1130, 610)), fill=255)
    d.line(p((1640, 333), (1510, 333)), fill=255, width=34)
    d.line(p((1488, 352), (1570, 478)), fill=255, width=38)
    d.line(p((1478, 500), (1560, 500)), fill=255, width=32)
    for x, y, r in ((1498, 348, 31), (1566, 488, 27)):
        d.ellipse((x - 1350 + o - r, y - 420 + o - r, x - 1350 + o + r, y - 420 + o + r), fill=255)
    return inked(im.resize((210, 210), art.Image.LANCZOS), INK)


FCC = ["   THIS EQUIPMENT HAS NOT BEEN TESTED TO", "SHOW COMPLIANCE WITH NEW FCC RULES (47", "CFR PART 15) DESIGNED TO LIMIT INTERFERENCE",
       "TO RADIO AND TV RECEPTION. OPERATION OF", "THIS EQUIPMENT IN A RESIDENTIAL AREA IS LIKE-", "LY TO CAUSE UNACCEPTABLE INTERFERENCE TO",
       "RADIO COMMUNICATION REQUIRING THE OPERA-", "TOR TO TAKE WHATEVER STEPS ARE NECESSARY", "TO CORRECT THE INTERFERENCE."]  # fmt: skip


def fcc(w=72.0, h=30.4):
    k = PPM * 3
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (226, 227, 231))
    d = art.ImageDraw.Draw(im)
    d.rectangle((1.4 * k, 1.1 * k, (w - 1.4) * k, (h - 1.1) * k), outline=(60, 66, 96), width=round(0.28 * k))
    f = art.font("Nimbus Sans", 2.72 * k)
    for i, s in enumerate(FCC):
        lead = 3.4 if s[0] == " " else 0.0
        toks = s.split()
        ws = [f.getlength(t) for t in toks]
        room = (w - 5.4 - lead) * k
        gap = (room - sum(ws)) / (len(toks) - 1) if i < len(FCC) - 1 else 0.75 * k
        sq = min(1.0, (room - 0.6 * k * (len(toks) - 1)) / sum(ws))
        x, base = (2.7 + lead) * k, (4.5 + i * 3.03) * k
        for t, tw in zip(toks, ws, strict=True):
            if sq < 1:
                g = art.text(t, "Nimbus Sans", 2.72 * k, (72, 76, 100), 0, sq)
                im.paste(g, (round(x), round(base - f.getbbox("H", anchor="ls")[1] * -1 - (0 if "(" not in t and ")" not in t else 0.1 * k))), g)
                x += tw * sq + 0.6 * k
            else:
                d.text((x, base), t, font=f, fill=(72, 76, 100), anchor="ls")
                x += tw + gap
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def cross():
    k = 8
    im = art.Image.new("L", (12 * k, 12 * k), 0)
    d = art.ImageDraw.Draw(im)
    a, b = 6 * k, 1.3 * k
    d.polygon([(a - b, k), (a + b, k), (a + b, a - b), (11 * k, a - b), (11 * k, a + b), (a + b, a + b), (a + b, 11 * k), (a - b, 11 * k), (a - b, a + b), (k, a + b),
               (k, a - b), (a - b, a - b)], fill=255)  # fmt: skip
    del d
    return inked(im.resize((48, 48), art.Image.LANCZOS), (16, 16, 17))


def clear():
    """Clear telephone plug: mostly see-through, brighter along the edges."""
    im = art.Image.new("RGBA", (64, 64), (205, 210, 212, 70))
    art.ImageDraw.Draw(im).rectangle((0, 0, 63, 63), outline=(232, 236, 238, 190), width=5)
    return im


def fuse():
    """Cap of the fuse holder: FUSE moulded twice round the slot."""
    n = 200
    im = art.Image.new("RGB", (n, n), (201, 198, 184))
    d = art.ImageDraw.Draw(im)
    f = art.font(BOLD, 34)
    d.text((n / 2, 42), "FUSE", font=f, fill=(160, 156, 142), anchor="mm")
    t = art.Image.new("RGB", (n, 60), (201, 198, 184))
    art.ImageDraw.Draw(t).text((n / 2, 30), "FUSE", font=f, fill=(160, 156, 142), anchor="mm")
    im.paste(t.rotate(180), (0, 128))
    d.rounded_rectangle((36, 92, 164, 106), 5, fill=(30, 28, 26))
    return im


def disc():
    """Spun aluminium top of the knob: two bright fans of light."""
    import math

    n = 160
    im = art.Image.new("RGB", (n, n))
    px = im.load()
    for j in range(n):
        for i in range(n):
            a = math.atan2(j - n / 2, i - n / 2)
            v = 150 + 70 * abs(math.cos(a - 0.7)) ** 6
            px[i, j] = (int(v), int(v), int(v * 0.98))
    return im


# --- keys ----------------------------------------------------------------------


def keytop(w, h, s, bg):
    """Legends stand high on the top of the cap: two rows for doubled keys, small capitals for words."""
    wide = 1.18  # these legends are wider than the pen alphabet
    w0, w = w, w / wide
    c = w / 2

    def fit(t, cap):
        return min(cap, (w - 1.8) * 6 / pen.width(t))

    if s in ("^u", "^d", "^l", "^r"):
        items = [("a", s[1], c, h * 0.5, 4.8)]
    elif s == "":
        items = []
    elif "\n" in s and len(s) > 3:
        a, b = s.split("\n")
        q = min(fit(a, 2.6), fit(b, 2.6))
        items = [("w", a, c, h * 0.44, q), ("w", b, c, h * 0.44 + q + 1.2, q)]
        if s == "BELL\nG":
            items = [("w", "BELL", c, h * 0.24, 2.0), ("w", "G", c, h * 0.84, 4.9)]
    elif "\n" in s:
        a, b = s.split("\n")
        b = "_" if b == "-" else b  # both strokes are long on that key
        items = [("w", a, c, h * 0.43, 4.3), ("w", b, c, h * 0.87, 4.3)]
    elif len(s) > 1:
        q = fit(s, 2.8)
        items = [("w", s, c, h * 0.5 + q / 2, q)]
    else:
        items = [("w", s, c, h * 0.5 + 2.6, 5.2)]
    im = pen.face(w, h, items, 14, bg, WHITE)
    return im.resize((round(w0 * 10), round(h * 10)), art.Image.LANCZOS)


def legends(keys, top, path):
    """keys: (name, w, h, pad?). Every cap has its own colour in the sheet, so all are one material."""
    pen.G["1"] = (1.3, [[(0, 4.7), (1.2, 6), (1.2, 0)]])  # this keyboard's 1 has a flag; the VT100's is a bar
    pen.G["^"] = (4.2, [[(0, 2.4), (2.1, 6), (4.2, 2.4)]])
    at = art.Atlas(2048, 1024, bg=(*CAP, 255), pad=4)
    mid = {}
    for n, c in (("cap", CAP), ("pad", PAD)):
        r = at.add(art.Image.new("RGB", (24, 24), c))
        mid[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    rects = []
    for s, w, h, pad in keys:
        bg = PAD if pad else CAP
        rects.append(at.add(keytop(w - top[0], h - top[1], s, bg)) if s else mid["pad" if pad else "cap"])
    at.im.convert("RGB").save(path)
    return {"rects": rects, **mid}


# --- all sheets ----------------------------------------------------------------


def artwork(a):
    from machines.kaypro import keys as kaypro_keys

    out = {}
    at = art.Atlas(2048, 2048, pad=5)

    def put(name, im):
        out[name] = (at.add(im), im.width / im.height)

    put("side_l", side(False))
    put("side_r", side(True))
    n = (round(74 * PPM), round(9.8 * PPM))
    put("badge", inked(logo(*n, 2), (22, 22, 24)))
    off = (222, 220, 210)
    put("t_a", spaced("DRIVE A", 13.0, 2.4, off, 24))
    put("t_b", spaced("DRIVE B", 13.0, 2.4, off, 24))
    put("t_p", spaced("POWER", 11.6, 2.4, off, 24))
    for name, s, w in (("j4", "J4 SERIAL I/O", 22.6), ("j3", "J3", 3.9), ("kb", "KEYBOARD", 17.4), ("j2", "J2 PRINTER OUTPUT", 33.4), ("reset", "RESET", 10.4),
                       ("on", "ON", 4.7), ("off", "OFF", 6.2), ("f1", "F1", 3.5), ("f2", "2A", 4.0), ("bright", "BRIGHTNESS", 20.0)):  # fmt: skip
        put(name, words(s, w, 2.35))
    for c in "POWER":
        put("v_" + c, words(c, {"W": 2.9, "O": 2.3}.get(c, 1.9), 2.35))
    put("serial", words("SERIAL NO.", 22.7, 2.7))
    put("maker", words("NON-LINEAR SYSTEMS, INC.", 52.4, 2.7))
    put("street", words("533 STEVENS AVE.", 36.0, 2.7))
    put("town", words("SOLANA BEACH, CA 92075 USA", 57.6, 2.7))
    box = art.Image.new("RGBA", (round(37.6 * PPM), round(6.9 * PPM)), (*INK, 0))
    art.ImageDraw.Draw(box).rectangle((0, 0, box.width - 1, box.height - 1), outline=(*INK, 255), width=round(0.55 * PPM))
    put("box", box)
    put("nls", nls())
    put("cross", cross())
    put("clear", clear())
    put("cream", art.Image.new("RGBA", (24, 24), (228, 223, 196, 255)))
    brushed(a)
    at.im.save(f"{a}/kay_decals.png")

    sheet = art.Atlas(1400, 1024, bg=(27, 28, 30, 255), pad=4)

    def lay(name, im):
        out[name] = (sheet.add(im), im.width / im.height)

    lay("fcc", fcc())
    lay("db25", ports.face_art(39.3, 8.7, ports.rows(25), bg=(50, 52, 56)))
    pins = [((i - 8.5) * 2.16, s * 1.75, 0.9, 1.1, (128, 98, 54)) for i in range(18) for s in (1, -1)]
    lay("cen", ports.face_art(44, 7.6, slots=[(0, 0, 43, 3.0, (12, 12, 13)), *pins], bg=(38, 34, 30)))
    lay("fuse", fuse())
    lay("disc", disc())
    out["swatch"] = {}
    for n_, c in SWATCH.items():
        r = sheet.add(art.Image.new("RGB", (16, 16), c))
        out["swatch"][n_] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    sheet.im.convert("RGB").save(f"{a}/kay_plates.png")

    caps = [(k.name, k.w, k.h, k.pad) for k in kaypro_keys.layout()]
    out["keys"] = legends(caps, kaypro_keys.TOP, f"{a}/kay_keys.png")
    ret = keytop(1.75 * 19.05 - kaypro_keys.TOP[0], 19.05 - kaypro_keys.TOP[1], "RETURN", CAP)
    return out | {"ret": ret_sheet(a, ret)}


def ret_sheet(a, im):
    """RETURN is an L-shaped cap with a print of its own, placed in the free foot of the key sheet."""
    path = f"{a}/kay_keys.png"
    sheet = art.Image.open(path).convert("RGB")
    W, H = sheet.size
    x, y = W - im.width - 6, H - im.height - 6
    sheet.paste(im, (x, y))
    sheet.save(path)
    return (x / W, 1 - (y + im.height) / H, (x + im.width) / W, 1 - y / H)
