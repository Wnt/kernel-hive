"""Printed matter of the Oric Atmos and its mains adaptor (Pillow only; no photo is used).
Places in millimetres come from a camera fit over eight photos: oric.sources.md.
Case frame: x = 0 the middle, y = 0 the front edge, z = 0 the seam between the black and the red half.
"""

import math

import art
from machines import vt100_font as pen
from machines.spectrum_art import ink, outlines

SWATCH = {"void": "#050506", "black": "#151517", "soft": "#222224", "face": "#3a3a3e", "rubber": "#17171a", "plate_dark": "#141312", "gold": "#b99b55", "lead": "#1a1a1c",
          "stripe": "#c9c9c4", "nickel": "#b9b9b6", "screw": "#b4b4b2", "white": "#d6d0c0", "tin": "#a9a9a6"}  # fmt: skip
KEY, KEYRED = (30, 30, 32), (208, 44, 28)
CREAM = (238, 232, 206)
U = 19.05
QX, QY = -104.6, 87.8  # middle of the Q key
CAP_TOP = (5.9, 5.0)  # how much narrower a key's top is than its pitch

# what the VT100 pen lacks or draws in another way
G = {**pen.G,
     "1": (1.7, [[(0, 4.6), (1.5, 6), (1.5, 0)]]),
     "0": (4.2, [[(2.1, 3, 1.95, 3, 0, 360)], [(0.1, -0.2), (4.1, 6.2)]]),
     "¦": (0.2, [[(0.1, 6.4), (0.1, 3.8)], [(0.1, 2.2), (0.1, -0.4)]]),
     "^": (3.4, [[(0, 3.6), (1.7, 5.6), (3.4, 3.6)]]),
     "-": (3.4, [[(0, 3), (3.4, 3)]])}  # fmt: skip

SIGNS = dict(zip("1234567890-=\\[];'", "!@#$%^&*()\u00a3+¦{}:\"", strict=True)) | {",": "<", ".": ">", "/": "?"}
ROWS = ("1234567890-=\\", "QWERTYUIOP[]", "ASDFGHJKL;'", "ZXCVBNM,./")


def keys():
    """(name, left edge, right edge, row, tone, ledge): edges in key units from the middle of Q; row 1 at the rear.
    ledge: -1 or 1 for the side on which the wide keys have their lower step."""
    out = []
    for r, (row, x) in enumerate(zip(ROWS, (-1.0, -0.5, -0.25, 0.25), strict=True), 1):
        out += [(c, x + i, x + i + 1, r, "k", 0) for i, c in enumerate(row)]
    out += [("ESC", -1.5, -0.5, 2, "r", 0), ("DEL", 11.5, 12.5, 2, "r", 0), ("CTRL", -1.25, -0.25, 3, "r", 0), ("RETURN", 10.75, 12.25, 3, "r", -1),
            ("SHIFT", -1.25, 0.25, 4, "r", 1), ("SHIFT2", 10.25, 11.75, 4, "r", -1), ("left", -0.75, 0.25, 5, "r", 0), ("down", 0.25, 1.25, 5, "r", 0),
            ("SPACE", 1.25, 9.25, 5, "k", 0), ("up", 9.25, 10.25, 5, "r", 0), ("right", 10.25, 11.25, 5, "r", 0), ("FUNCT", 11.25, 12.25, 5, "r", 0)]  # fmt: skip
    return out


STEP = 0.2  # the raised part of a wide key is this much narrower than the key (units)


def cap_span(a, b, ledge):
    return (a + STEP * (ledge < 0), b - STEP * (ledge > 0))


def write(d, s, cx, base, cap, k, weight, gap=1.7):
    """vt100_font.draw with this machine's extra glyphs."""
    u = cap / 6
    x = cx - (sum(G[c][0] for c in s) + gap * (len(s) - 1)) * u / 2
    w = weight * k
    for c in s:
        adv, strokes = G[c]
        for st in strokes:
            p = [((x + a * u) * k, (base - b * u) * k) for a, b in pen.path(st)]
            d.line(p, fill=CREAM, width=max(1, round(w)), joint="curve")
            r = w * (0.85 if len(p) == 2 and math.dist(*p) < 0.05 * k else 0.5)
            for q in (p[0], p[-1]):
                d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=CREAM)
        x += (adv + gap) * u


def keytop(name, w, h, bg, ppm):
    k = ppm * 4
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    ways = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
    if name in ways:
        dx, dy = ways[name]
        s, t = 5.8, 1.25
        neck = (cx + dx * 0.35, cy + dy * 0.35)
        d.line([((cx - dx * s / 2) * k, (cy - dy * s / 2) * k), (neck[0] * k, neck[1] * k)], fill=CREAM, width=round(0.8 * k))
        d.polygon([(a * k, b * k) for a, b in ((cx + dx * s / 2, cy + dy * s / 2), (neck[0] - dy * t, neck[1] + dx * t), (neck[0] + dy * t, neck[1] - dx * t))], fill=CREAM)
    elif len(name) > 1:
        write(d, name.rstrip("2"), cx, cy + 0.95, 2.45, k, 0.42, 1.0 if name == "FUNCT" else 1.7)
    elif name.isalpha():
        write(d, name, cx, cy + 2.95, 5.7, k, 0.7)
    else:
        small = name in "1234567890"
        low = {"-": cy + 5.0, "=": cy + 5.2}.get(name, cy + (4.9 if small else 5.0))
        write(d, SIGNS[name], cx, cy - 1.7, 3.5, k, 0.62)
        write(d, name, cx, low, 4.4 if small or name in "-=" else 3.9, k, 0.7)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


# --- the badge ---------------------------------------------------------------------------

BADGE = (34.6, 17.1)


def badge():
    """ORIC with the red stroke, ATMOS 48K: traced in the units of a straight photo, plate 1205 x 600."""
    s, ox, oy = 3, 85, 88
    k = 34.6 * 24 / 1205  # to 24 pixels a mm
    im = art.Image.new("RGB", (1205 * s, 600 * s), (22, 21, 22))
    d = art.ImageDraw.Draw(im)
    white, red = (240, 240, 236), (226, 62, 34)
    X, Y = lambda x: (x - ox) * s, lambda y: (y - oy) * s
    poly = lambda c, *p: d.polygon([(X(x), Y(y)) for x, y in p], fill=c)  # noqa: E731
    disc = lambda c, x, y, r: d.ellipse((X(x - r), Y(y - r), X(x + r), Y(y + r)), fill=c)  # noqa: E731
    dark = (22, 21, 22)
    disc(white, 362, 304, 178)
    disc(dark, 362, 302, 109)
    # C: ring with a wedge out of its right side
    disc(white, 1056, 304, 178)
    disc(dark, 1056, 304, 111)
    poly(dark, (1056, 304), (1056 + 300, 304 - 218), (1056 + 300, 304 + 218))
    # R
    poly(white, (553, 137), (669, 137), (669, 340), (553, 340))
    disc(white, 669, 238.5, 101.5)
    poly(white, (553, 137), (624, 137), (624, 472), (553, 472))
    poly(white, (622, 325), (716, 322), (797, 472), (738, 472))
    poly(dark, (624, 338), (741, 474), (624, 474))
    poly(dark, (624, 203), (660, 203), (660, 288), (624, 288))
    disc(dark, 658, 245.5, 42.5)
    poly(white, (553, 137), (624, 137), (624, 472), (553, 472))
    poly(white, (789, 137), (859, 137), (859, 472), (789, 472))
    poly(red, (437, 129), (523, 129), (269, 482), (1226, 482), (1226, 546), (122, 546))
    for c, x, w in (("A", 215, 64), ("T", 380, 43), ("M", 545, 84), ("O", 730, 76), ("S", 895, 44), ("48K", 1106, 168)):
        f = art.font("URW Gothic:bold", 100 * s)
        x0, y0, x1, y1 = f.getbbox(c)
        t = art.Image.new("L", (x1 - x0, y1 - y0), 0)
        art.ImageDraw.Draw(t).text((-x0, -y0), c, font=f, fill=255)
        t = t.resize((round(w * s), round(66 * s)), art.Image.LANCZOS)
        im.paste(white, (round(X(x - w / 2)), Y(584)), t)
    return im.resize((round(1205 * k), round(600 * k)), art.Image.LANCZOS).convert("RGBA")


# --- labels -----------------------------------------------------------------------------------


def put(im, s, font, cap, color, x, base, width, gap=0.0):
    """Text in pixels: left end x, foot at base, capitals `cap` high, `width` wide."""
    f = art.font(font, 200)
    n = cap * 4 / -f.getbbox("H", anchor="ls")[1]
    f = art.font(font, 200 * n)
    lay = sum(f.getlength(c) + gap * cap * 4 for c in s)
    t = art.Image.new("L", (round(lay + 40), round(cap * 8)), 0)
    d, q = art.ImageDraw.Draw(t), 10
    for c in s:
        d.text((q, cap * 6), c, font=f, fill=255, anchor="ls")
        q += f.getlength(c) + gap * cap * 4
    b = t.getbbox()
    t = t.crop(b).resize((max(1, round(width)), max(1, round((b[3] - b[1]) / 4))), art.Image.LANCZOS)
    im.paste(color, (round(x), round(base + (b[3] - cap * 6) / 4) - t.height), t)


ADAPTOR = (53.0, 34.7)


def adaptor_label():
    """Rating label of the mains adaptor, blue on silver; units are pixels of a straight photo, 21.2 a mm."""
    blue, sans = (40, 88, 168), "Nimbus Sans:bold"
    im = art.Image.new("RGB", (1125, 737), (206, 208, 206))
    d = art.ImageDraw.Draw(im)
    ox, oy = 80, 78
    put(im, "ORIC", "P052:bold", 118, blue, 118 - ox, 252 - oy, 412)
    rows = [("PRODUCTS", 566, 156, 292, 32), ("INTERNATIONAL LTD.", 566, 210, 588, 32), ("ASCOT, BERKS.", 566, 259, 372, 32), ("MAINS ADAPTOR", 448, 342, 404, 28),
            ("FOR INDOOR USE ONLY", 372, 390, 560, 28), ("INPUT:", 405, 437, 156, 28), ("220V", 594, 437, 112, 28), ("50Hz", 790, 437, 108, 28), ("OUTPUT:", 403, 484, 205, 28),
            ("9V", 629, 484, 58, 28), ("5.4VA", 776, 484, 128, 28), ("PRODUCED TO BS 415", 394, 530, 522, 28), ("DISCONNECT THE MAINS PLUG FROM", 220, 576, 866, 28),
            ("THE SUPPLY SOCKET WHEN NOT IN USE", 177, 622, 955, 28), ("MADE IN", 717, 713, 213, 28), ("UNITED KINGDOM", 609, 757, 428, 28), ("C", 1148, 773, 19, 17)]  # fmt: skip
    for s, x, base, w, cap in rows:
        put(im, s, sans, cap, blue, x - ox, base - oy, w, 0.12)
    for y in (283, 648):
        d.rectangle((0, y - oy - 6, 1125, y - oy + 5), fill=blue)
    # wave and direct current signs
    d.line([(715 - ox + 57 * i / 24, 425 - oy - 13 * math.sin(2 * math.pi * i / 24)) for i in range(25)], fill=blue, width=5, joint="curve")
    d.line((702 - ox, 463 - oy, 752 - ox, 463 - oy), fill=blue, width=5)
    for x in (702, 724, 746):
        d.rectangle((x - ox, 474 - oy, x + 7 - ox, 480 - oy), fill=blue)
    for x0, y0, x1, y1 in ((170, 681, 260, 765), (189, 698, 241, 746)):
        d.rectangle((x0 - ox, y0 - oy, x1 - ox, y1 - oy), outline=blue, width=4)
    d.line([(x - ox, y - oy) for x, y in ((305, 681), (393, 681), (393, 715), (380, 738), (350, 755), (318, 738), (305, 715), (305, 681))], fill=blue, width=4)
    for y in (698, 724):
        d.ellipse((335 - ox, y - 14 - oy, 365 - ox, y + 16 - oy), outline=blue, width=4)
    lens = art.Image.new("L", im.size, 0)
    e = art.ImageDraw.Draw(lens)
    e.ellipse((442 - ox, 680 - oy, 526 - ox, 762 - oy), fill=255)
    other = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(other).ellipse((488 - ox, 680 - oy, 572 - ox, 762 - oy), fill=255)
    from PIL import ImageChops

    im.paste(blue, (0, 0), ImageChops.multiply(lens, other))
    for x in (442, 488):
        d.ellipse((x - ox, 680 - oy, x + 84 - ox, 762 - oy), outline=blue, width=4)
    put(im, "T", sans, 22, blue, 460 - ox, 732 - oy, 20)
    put(im, "d", sans, 22, blue, 538 - ox, 732 - oy, 18)
    return im.convert("RGBA")


WARRANTY = (129.0, 8.6)


def warranty():
    """Strip under the front edge; its number is left out."""
    k = 14.0
    w, h = (round(v * k) for v in WARRANTY)
    im = art.Image.new("RGB", (w, h), (214, 214, 204))
    d = art.ImageDraw.Draw(im)
    d.rectangle((round(0.782 * w), 0, w, h), fill=(150, 148, 146))
    black, f = (26, 26, 28), "Nimbus Sans:bold"
    rows = [("WARRANTY INVALID", 0.173, 0.40, 0.194, 1.75), ("IF THIS CASE IS OPENED", 0.381, 0.40, 0.212, 1.45), ("FOR SERVICE", 0.012, 0.84, 0.137, 1.75), ("RETURN TO:", 0.160, 0.84, 0.101, 1.45),
            ("ORIC P.I. LTD", 0.282, 0.84, 0.115, 1.45), ("PO BOX 162", 0.420, 0.84, 0.105, 1.45), ("CAMBRIDGE", 0.549, 0.84, 0.103, 1.45), ("CB4 1PH", 0.674, 0.84, 0.077, 1.45),
            ("SERIAL No:", 0.828, 0.36, 0.106, 1.3)]  # fmt: skip
    for s, x, y, wide, cap in rows:
        put(im, s, f, cap * k, black, x * w, y * h, wide * w, 0.06)
    return im.convert("RGBA")


# --- everything ----------------------------------------------------------------------

REAR_NAMES = (("POWER", -89.5, 10.7), ("EXPANSION", -59.8, 17.9), ("PRINTER", -17.1, 13.7), ("TAPE", 18.8, 7.9), ("RGB", 39.6, 6.1), ("UHF", 86.0, 6.3))


def artwork(a, tv):
    """All artwork; `tv` holds the television's pictures and colours: tv_fidelity14_art."""
    ppm = 11.0
    at = art.Atlas(2048, 1024, bg=(*KEY, 255), pad=5)
    out = {"keys": {}, "patch": {}, "swatch": {}}
    for t, c in (("k", KEY), ("r", KEYRED)):
        u0, v0, u1, v1 = at.add(art.Image.new("RGB", (24, 24), c))
        out["patch"][t] = [(u0 + u1) / 2, (v0 + v1) / 2] * 2
    for name, x0, x1, _, tone, ledge in keys():
        x0, x1 = cap_span(x0, x1, ledge)
        if name != "SPACE":
            out["keys"][name] = at.add(keytop(name, (x1 - x0) * U - CAP_TOP[0], U - CAP_TOP[1], KEY if tone == "k" else KEYRED, ppm))
    at.im.convert("RGB").save(f"{a}/oric_keys.png")

    pics = {**tv.pictures(), "badge": (badge(), BADGE[1]), "adaptor": (adaptor_label(), ADAPTOR[1]), "warranty": (warranty(), WARRANTY[1])}
    at = art.Atlas(2048, 2048)
    for n, c in {**SWATCH, **tv.SWATCH}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/oric_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}  # millimetres
    out["raised"] = {n: outlines(n, "reg", 2.6, w, 0.09) for n, _, w in REAR_NAMES}
    return out


__all__ = ["artwork", "cap_span", "ink", "keys"]
