"""Printed matter of the GDM-20D11, drawn by tracing VCNET's rear and label photos. No serial number."""

import math

import art
import ports
import sgi_art

from machines.octane import art as octane_art

INK = (46, 48, 52)
CREAM = (206, 203, 192)
PATCH = {"dark": "#1a1b1d", "black": "#1d1e21", "ivory": "#d8d9d2", "cable": "#cfcbbf", "beige": "#b3ae9c", "steel": "#c4c4be", "gold": "#c99a34", "rim": "#6f6d66"}


def label():
    """The type plate, 231 x 75 mm on the rear."""
    k = 14
    im = art.Image.new("RGB", (231 * k, 75 * k), CREAM)
    d = art.ImageDraw.Draw(im)

    def say(s, x, y, size, anchor="ls", spec="Nimbus Sans"):
        d.text((x * k, y * k), s, font=art.font(spec, size * 1.38 * k), fill=INK, anchor=anchor)

    def line(*p, w=0.5):
        d.line([q * k for q in p], fill=INK, width=round(w * k))

    def wave(x, y):
        d.line([((x + 5.6 * i / 20) * k, (y - 1.1 * math.sin(2 * math.pi * i / 20)) * k) for i in range(21)], fill=INK, width=round(0.35 * k))

    say("MODEL : GDM-20D11", 4, 6.6, 2.7)
    say("COLOR GRAPHIC DISPLAY", 4, 11.4, 2.7)
    line(1.5, 13.4, 226, 13.4, w=0.7)
    for x0, x1 in ((4, 46), (47.6, 95)):
        d.rectangle((x0 * k, 14.6 * k, x1 * k, 35.4 * k), outline=INK, width=round(0.55 * k))
    say("100-120V", 5.2, 19.2, 2.4)
    wave(20.0, 18.0)
    say("50/60Hz  3.0A", 26.8, 19.2, 2.0)
    say("220-240V", 49.0, 19.2, 2.4)
    wave(64.6, 18.0)
    say("50-60Hz  1.6A", 71.0, 19.2, 2.3)
    d.ellipse((8.4 * k, 21.4 * k, 16.0 * k, 29.6 * k), outline=INK, width=round(0.35 * k))
    say("U", 11.0, 26.0, 3.0, "ms", "Nimbus Sans:bold")
    say("L", 13.4, 27.6, 3.0, "ms", "Nimbus Sans:bold")
    say("E73362", 12.0, 33.4, 1.6, "ms")
    for i, s in enumerate(("LISTED 13C1", "INFORMATION", "TECHNOLOGY", "EQUIPMENT")):
        say(s, 17.6, 23.0 + 2.3 * i, 1.4)
    csa(d, k, 37.6, 25.3, 4.1)
    say("LR56035", 37.4, 33.4, 1.6, "ms")
    d.rounded_rectangle((52 * k, 22 * k, 71 * k, 32 * k), radius=1.6 * k, outline=INK, width=round(0.3 * k))
    line(61.4, 22, 61.4, 32, w=0.3)
    d.polygon([(56.8 * k, 23.6 * k), (60 * k, 29.6 * k), (53.6 * k, 29.6 * k)], outline=INK, width=round(0.7 * k))
    say("ERGONOMIE", 62.0, 27.0, 1.15)
    say("GEPRÜFT", 62.0, 28.8, 1.15)
    gs(d, k, 73.6, 22.4, 11.0)
    for a in (0, 1.0):
        d.rounded_rectangle(((96.6 + a) * k, (15.0 + a) * k, (105.4 - a) * k, (22.6 - a) * k), radius=1.0 * k, outline=INK, width=round(0.35 * k))
    say("VCI", 101, 18.9, 2.5, "mm", "Nimbus Sans:italic")
    say("FCC ID: INZ20D11", 5.4, 41.4, 2.0)
    for i, s in enumerate(("This device complies with Part 15 of the FCC rules.", "Operation is subject to the following two conditions:(1)", "this device may not cause harmful interference, and (2)",
                           "this device must accept any interference received,", "including interference that may cause undesired operation.")):  # fmt: skip
        say(s, 5.4, 44.8 + 3.3 * i, 1.85)
    say("MANUFACTURED BY SONY CORP.", 5.4, 65.6, 2.1)
    x = 119
    for y, s, z in ((17.0, "Product complies with DHHS Rules-21CFR-Subchapter", 1.75), (20.3, "J-applicable at date of manufacture.", 1.75), (23.7, "SONY CORPORATION", 1.95),
                    (27.4, "7-35 Kitashinagawa 6-chome, Shinagawa-ku, Tokyo, 141 Japan", 1.3), (32.3, "INY MANUFACTURED :", 1.95), (39.0, "Product complies with radiation emitting devices", 1.8),
                    (42.2, "regulations applicable at date of manufacture.", 1.8), (45.6, "Ichinomiya, Japan", 1.8), (53.4, "Die in diesem Gerät entstehenden Röntgenstrahlen werden durch", 1.75),
                    (56.8, "die eigensichere Kathodenstrahlröhre ausreichend abgeschirmt.", 1.75), (65.6, "MADE IN JAPAN", 2.0), (70.2, "FABRIQUE AU JAPON", 2.0)):  # fmt: skip
        say(s, x, y, z)
    say("SCC-G17C-A", 219, 45.6, 1.9, "rs")
    d.rectangle((222.4 * k, 43.0 * k, 225.6 * k, 46.2 * k), outline=INK, width=round(0.3 * k))  # what stands in the box cannot be read
    say("4-041-833-21", 227, 71.8, 1.9, "rs")
    return im.resize((231 * 7, 75 * 7), art.Image.LANCZOS)


def csa(d, k, x, y, r):
    """CSA mark: a heavy C that holds the letters S and A."""
    w = 0.21 * r
    d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 48, 312, fill=INK, width=round(0.24 * r * k))
    s = [(x - 0.02 * r, y - 0.40 * r), (x - 0.42 * r, y - 0.40 * r), (x - 0.42 * r, y - 0.02 * r), (x - 0.04 * r, y - 0.02 * r), (x - 0.04 * r, y + 0.40 * r), (x - 0.46 * r, y + 0.40 * r)]
    d.line([(a * k, b * k) for a, b in s], fill=INK, width=round(w * k), joint="curve")
    a = [(x + 0.18 * r, y + 0.52 * r), (x + 0.48 * r, y - 0.48 * r), (x + 0.62 * r, y - 0.48 * r), (x + 0.92 * r, y + 0.52 * r)]
    d.line([(p * k, q * k) for p, q in a], fill=INK, width=round(w * k), joint="curve")
    d.line(((x + 0.26 * r) * k, (y + 0.18 * r) * k, (x + 0.84 * r) * k, (y + 0.18 * r) * k), fill=INK, width=round(w * k))


def gs(d, k, x, y, h):
    """GS mark as on the plate: G and S locked together in a frame round at the right, a small triangle at the top, lines at the foot."""
    u = h / 11.0

    def p(*q):
        return [((x + a * u) * k, (y + b * u) * k) for a, b in q]

    thin, fat = round(0.25 * u * k), round(1.9 * u * k)
    arc = [(6.4 + 4.4 * math.sin(t), 5.5 - 5.3 * math.cos(t)) for t in [math.pi * i / 24 for i in range(25)]]
    d.line(p((0.2, 0.2), *arc, (4.2, 10.8)), fill=INK, width=thin, joint="curve")
    d.line(p((0.2, 0.2), (0.2, 6.4), *[(4.4 - 4.2 * math.cos(t), 6.4 + 4.4 * math.sin(t)) for t in (0.3, 0.6, 0.9, 1.2, 1.57)]), fill=INK, width=thin, joint="curve")
    d.polygon(p((2.6, 0.9), (3.5, 2.2), (1.7, 2.2)), outline=INK, width=thin)
    d.line(p((0.8, 2.9), (4.8, 2.9)), fill=INK, width=thin)
    g = [(5.2, 4.6), (3.6, 4.6)] + [(3.6 - 2.1 * math.sin(t), 6.9 - 2.3 * math.cos(t)) for t in [math.pi * i / 10 for i in range(1, 10)]] + [(3.6, 9.2), (4.5, 9.2), (4.5, 7.0), (3.2, 7.0)]
    d.line(p(*g), fill=INK, width=fat, joint="curve")
    s = [(8.7, 1.6), (7.6, 1.6)] + [(7.6 - 1.5 * math.sin(t), 3.0 - 1.4 * math.cos(t)) for t in [math.pi * i / 8 for i in range(1, 8)]] + [(8.0, 4.4)]
    s += [(8.0 + 1.5 * math.sin(t), 5.9 - 1.5 * math.cos(t)) for t in [math.pi * i / 8 for i in range(1, 8)]] + [(8.0, 7.4), (5.6, 7.4)]
    d.line(p(*s), fill=INK, width=round(1.6 * u * k), joint="curve")
    for i, (a, b) in enumerate(((5.8, 8.4), (5.8, 9.0), (5.8, 8.8))):
        d.line(p((a, 8.7 + 0.75 * i), (b, 8.7 + 0.75 * i)), fill=INK, width=thin)


def caution():
    k = 20
    im = art.Image.new("RGB", (37 * k, 13 * k), (232, 204, 20))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(("CAUTION:See Instruction Manual", "for proper selection of the Power", "Supply Cord.")):
        d.text((1.5 * k, (3.9 + 3.1 * i) * k), s, font=art.font("Nimbus Sans:bold", 2.05 * k), fill=(30, 30, 24), anchor="ls")
    d.text((35.5 * k, 11.8 * k), "4-033-056-02", font=art.font("Nimbus Sans", 1.9 * k), fill=(30, 30, 24), anchor="rs")
    return im.resize((37 * 10, 13 * 10), art.Image.LANCZOS)


def spaced(s, ratio, px=120):
    """The name on the front: the narrow oblique capitals of the wordmark set wide, `ratio` times as long as a capital is high (F)."""
    f = art.font("Nimbus Sans Narrow:bold:oblique", px)
    x0, y0, x1, y1 = f.getbbox("S")
    cap = y1 - y0
    own = f.getlength(s)
    gap = (ratio * cap - own) / (len(s) - 1)
    im = art.Image.new("RGBA", (round(ratio * cap + cap * 0.3), round(cap * 1.45)), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    x = cap * 0.08
    for c in s:
        d.text((x, cap * 1.1), c, font=f, fill=(*INK, 255), anchor="ls")
        x += f.getlength(c) + gap
    return im.crop(im.getbbox())


def artwork(a):
    at, out = art.Atlas(1024, 512), {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("silicon", spaced("Silicon", 4.7))
    put("graphics", spaced("Graphics", 5.9))
    put("cross", art.Image.new("RGBA", (24, 24), (0, 0, 0, 0)))
    for s in ("AC IN", "SERVICE", "JANUARY,", "1995"):
        put(s, art.text(s, "Nimbus Sans", 60, (92, 92, 88) if "I" in s[:5] and s != "JANUARY," else INK, 2, 1.1))
    im = art.Image.new("RGBA", (192, 192), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.arc((40, 48, 152, 160), -55, 235, fill=(*INK, 255), width=16)
    d.line((96, 28, 96, 96), fill=(*INK, 255), width=16)
    put("power", im.resize((64, 64), art.Image.LANCZOS))
    at.im.save(f"{a}/mon_20d11_decals.png")
    sh = art.Atlas(2048, 768, (60, 60, 62, 255))
    for name, pic in (("label", label()), ("caution", caution()), ("mini", ports.minidin_art()), ("13w3", octane_art.face13w3())):
        out[name] = (sh.add(pic.convert("RGBA")), pic.width / pic.height)
    out["patch"] = {}
    for name, col in PATCH.items():
        q = sh.add(art.Image.new("RGBA", (10, 10), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][name] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    sh.im.convert("RGB").save(f"{a}/mon_20d11_print.png")
    sgi_art.specks(f"{a}/speck_gran.png", (226, 226, 226), [(118, 124, 142), (136, 134, 132), (104, 108, 128)], [(255, 255, 255), (250, 250, 240)], seed=9)
    return out
