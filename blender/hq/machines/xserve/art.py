"""Artwork of the Xserve (Early 2008) and its desk set. Everything is drawn; no serial number, no name of a person.

`xs_sheet.png` holds plain colours and opaque faces, `xs_decals.png` the see-through prints, `xs_keys.png` the tops of the keys."""

import math
import os
import random

import art

from machines.g5 import art as ga
from machines.xserve import input as xi
from machines.xserve.icons import FONT
from machines.xserve.kit import SWATCH

SANS = "Lato"
INK = (84, 88, 91)
DARK = (52, 57, 62)
KEYS = (92, 96, 100)


@ga.small
def alert(s, ink):
    """Rounded triangle with an exclamation mark: the system identifier."""
    im, d, f = ga.pic(s, ink)
    p = [(s * 0.5, s * 0.14), (s * 0.92, s * 0.86), (s * 0.08, s * 0.86)]
    w = s * 0.105
    d.line([*p, p[0], p[1]], fill=f, width=round(w), joint="curve")
    d.rounded_rectangle((s * 0.46, s * 0.38, s * 0.54, s * 0.64), s * 0.03, fill=f)
    d.ellipse((s * 0.455, s * 0.69, s * 0.545, s * 0.78), fill=f)
    return im


def padlock(shut):
    @ga.small
    def fn(s, ink):
        im, d, f = ga.pic(s, ink)
        w = round(s * 0.11)
        d.rounded_rectangle((s * 0.2, s * 0.46, s * 0.8, s * 0.95), s * 0.05, fill=f)
        dx = 0 if shut else s * 0.0
        d.arc((s * 0.3 + dx, s * 0.06, s * 0.7 + dx, s * 0.5), 180, 360, fill=f, width=w)
        d.rectangle((s * 0.3, s * 0.26, s * 0.3 + w, s * (0.5 if shut else 0.34)), fill=f)
        d.rectangle((s * 0.7 - w, s * 0.26, s * 0.7, s * 0.5), fill=f)
        return im

    return fn


@ga.small
def phillips(s, ink):
    """Cross recess with its darker middle."""
    im, d, f = ga.pic(s, ink)
    w = s * 0.13
    for a in (45, 135):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        e = s * 0.44
        d.polygon(
            [
                (
                    s / 2 + c * e * u - q * w * v * (0.55 if abs(u) == 1 else 1),
                    s / 2 + q * e * u + c * w * v * (0.55 if abs(u) == 1 else 1),
                )
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ],
            fill=f,
        )
    d.ellipse((s * 0.36, s * 0.36, s * 0.64, s * 0.64), fill=f)
    return im


@ga.small
def serial(s, ink):
    """Up arrow, a curl and a down arrow."""
    im, d, f = ga.pic(s, ink)
    w = round(s * 0.075)
    for x, y0, y1, t in ((0.18, 0.62, 0.1, 1), (0.82, 0.38, 0.9, -1)):
        d.line((s * x, s * y0, s * x, s * y1), fill=f, width=w)
        d.line(
            [(s * (x - 0.13), s * (y1 + 0.15 * t)), (s * x, s * y1), (s * (x + 0.13), s * (y1 + 0.15 * t))],
            fill=f,
            width=w,
            joint="curve",
        )
    d.arc((s * 0.42, s * 0.2, s * 0.72, s * 0.62), 150, 290, fill=f, width=w)
    d.arc((s * 0.28, s * 0.42, s * 0.58, s * 0.84), -30, 110, fill=f, width=w)
    return im


def dot(rgb, n=48):
    im = art.Image.new("RGBA", (n * 4, n * 4), (*rgb, 0))
    art.ImageDraw.Draw(im).ellipse((4, 4, n * 4 - 5, n * 4 - 5), fill=(*rgb, 255))
    return im.resize((n, n), art.Image.LANCZOS)


def arc(n=180):
    """Thin line under the lock from the open to the shut sign, 13.2 mm wide."""
    s = n * 4
    im = art.Image.new("RGBA", (s, s // 2), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.arc((8, -s // 2 + 8, s - 8, s // 2 - 8), 12, 168, fill=(*INK, 210), width=10)
    return im.resize((n, n // 2), art.Image.LANCZOS)


def spun(n=200):
    """Faint glints of a turned disc."""
    im = art.Image.new("RGBA", (n, n), (0, 0, 0, 0))
    px = im.load()
    for y in range(n):
        for x in range(n):
            dx, dy = x + 0.5 - n / 2, y + 0.5 - n / 2
            r, t = math.hypot(dx, dy) / (n / 2), math.atan2(dy, dx)
            if r < 1:
                w = math.cos(2 * t + 0.6) * 0.7 + math.cos(6 * t) * 0.3
                c = 255 if w > 0 else 60
                px[x, y] = (c, c, c, round(70 * abs(w) * min(1, (1 - r) * 12)))
    return im


def inlay(n=300):
    """Bright apple let into the bezel, a hairline of shade round it."""
    big = ga.apple(n, (70, 74, 78))
    small = ga.apple(round(n * 0.965), (226, 229, 232))
    out = big.copy()
    m = round(n * 0.0175)
    out.alpha_composite(small, (m, m))
    return out


def han(px):
    """Noto Sans JP of $HQ_FONTS at its regular weight."""
    f = art.ImageFont.truetype(f"{os.environ.get('HQ_FONTS', '')}/NotoSansJP.ttf", round(px))
    f.set_variation_by_axes([400])
    return f


def warning(k=26):
    """Clear label on the first drive module."""
    w, h = 44.0, 9.9
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle(
        (2, 2, im.width - 3, im.height - 3), k, fill=(120, 122, 124, 16), outline=(120, 122, 124, 90), width=2
    )
    rows = (("Lato", "Keyboard and mouse inactive when locked."), ("Lato", "Le clavier et la souris sont inactifs si le port est verrouill\u00e9."),
            ("Lato", "Tastatur und Maus sind bei gesperrtem Anschluss inaktiv."), ("jp", "\u30ed\u30c3\u30af\u3057\u305f\u72b6\u614b\u3067\u306f\u30ad\u30fc\u30dc\u30fc\u30c9\u3068\u30de\u30a6\u30b9\u306f\u52d5\u4f5c\u3057\u307e\u305b\u3093\u3002"))  # fmt: skip
    for i, (f, s) in enumerate(rows):
        d.text(
            (4.6 * k, (2.1 + 2.03 * i) * k),
            s,
            font=han(1.45 * k) if f == "jp" else art.font(f, 1.5 * k),
            fill=(70, 73, 76, 255),
            stroke_width=1,
            stroke_fill=(70, 73, 76, 255),
            anchor="lm",
        )
    lk = padlock(True)(round(1.9 * k), INK)
    im.alpha_composite(lk, (round(1.8 * k), round(1.1 * k)))
    return im


def tag(k=12):
    """Print of the system information tab: a grey field, blank bars instead of a serial number."""
    w, h = 36, 40
    im = art.Image.new("RGB", (w * k, h * k), SWATCH["tag"])
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * k - 1, h * k - 1), k, fill=(150, 154, 156, 255))
    rnd = random.Random(4)
    for y in (2.0, 9.5):
        d.rectangle((0, y * k, w * k, (y + 3.4) * k), fill=(240, 241, 242, 255))
        x = 2.0
        while x < w - 3:
            q = rnd.choice((0.2, 0.2, 0.4, 0.6))
            d.rectangle((x * k, (y + 0.5) * k, (x + q) * k, (y + 2.9) * k), fill=(40, 42, 44, 255))
            x += q + rnd.choice((0.3, 0.45))
    for i, s in enumerate(
        ("Serial No.:", "", "Ethernet ID", "", "Xserve (Early 2008)", "Model No. A1246", "Assembled in China")
    ):
        if s:
            d.text(
                (2 * k, (7.8 + 4.4 * i) * k),
                s,
                font=art.font("Lato:bold", 2.5 * k),
                fill=(245, 246, 247, 255),
                anchor="lm",
            )
    return im


# --- opaque sheet --------------------------------------------------------------


def knurl(w=150, h=130):
    """Diamond knurl, one tile that meets itself at both ends."""
    im = art.Image.new("RGB", (w, h))
    px = im.load()
    for y in range(h):
        for x in range(w):
            a, b = (x / w * 7 + y / h * 6.0) % 1, (x / w * 7 - y / h * 6.0) % 1
            t = min(1.0, 2.2 * min(a, 1 - a)) * min(1.0, 2.2 * min(b, 1 - b))
            lit = 0.5 + 0.5 * ((0.5 - a) + (b - 0.5))
            c = 78 + 120 * t * (0.55 + 0.6 * lit)
            if y < 5 or y > h - 6:
                c = 200
            c = min(255, c)
            px[x, y] = (round(c), round(c * 0.975), round(c * 0.92))
    return im


def curtain(w=1000, h=26):
    """Two rows of dark bristles that meet in the middle of the disc slot."""
    rnd = random.Random(2)
    im = art.Image.new("RGB", (w, h), (24, 25, 26))
    d = art.ImageDraw.Draw(im)
    for x in range(0, w, 3):
        c = rnd.randint(28, 52)
        d.line((x, 0, x + rnd.randint(-1, 1), h // 2 - 1), fill=(c, c, c))
        c = rnd.randint(34, 62)
        d.line((x + 1, h // 2 + 1, x + rnd.randint(-1, 2), h), fill=(c, c, c))
    d.line((0, h // 2, w, h // 2), fill=(7, 7, 8), width=2)
    return im


def drive_label(k=9, w=62, h=34):
    """Label of a Serial ATA drive module, without maker or number."""
    im = art.Image.new("RGB", (w * k, h * k), (238, 239, 238))
    d, f = art.ImageDraw.Draw(im), (40, 42, 46)
    d.rectangle((0, 0, w * k, 5 * k), fill=(70, 78, 86))
    d.text(
        (2 * k, 2.6 * k), "Apple Drive Module", font=art.font("Lato:bold", 3.2 * k), fill=(240, 242, 244), anchor="lm"
    )
    for i, s in enumerate(
        ("Serial ATA 3.0 Gb/s   7200 rpm", "1 TB   3.5 inch", "+5V 0.7A   +12V 0.9A", "Designed by Apple in California")
    ):
        d.text((2 * k, (9 + 4.6 * i) * k), s, font=art.font("Lato", 2.5 * k), fill=f, anchor="lm")
    rnd, x = random.Random(9), 2.0
    while x < 40:
        q = rnd.choice((0.25, 0.5, 0.75))
        d.rectangle((x * k, 27 * k, (x + q) * k, 32 * k), fill=f)
        x += q + rnd.choice((0.3, 0.6))
    return im


def dvi_pins(k=40, w=8.0, h=1.5):
    """Contacts on the tongue of the mini-DVI socket, 16 above and 16 below."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (226, 226, 222))
    d = art.ImageDraw.Draw(im)
    for i in range(16):
        x = (0.3 + i * 0.49) * k
        d.rectangle((x, 0, x + 0.26 * k, 0.42 * k), fill=(168, 136, 74))
        d.rectangle((x, (h - 0.42) * k, x + 0.26 * k, h * k), fill=(168, 136, 74))
    return im


def artwork(a):
    out = {}
    late = {False: [], True: []}

    def put(name, p, solid=False):
        late[solid].append((name, p))

    out["swatch"] = {}
    st = art.Atlas(1024, 1024, bg=(150, 152, 155, 255), pad=6)
    for n, p in (
        ("knurl", knurl()),
        ("curtain", curtain()),
        ("hddlabel", drive_label()),
        ("dvipins", dvi_pins()),
        ("tag", tag()),
    ):
        put(n, p, True)
    for name, p in sorted(late[True], key=lambda q: -q[1].height):
        out[name] = (st.add(p), p.width / p.height)
    for n, c in SWATCH.items():
        r = st.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    st.im.convert("RGB").save(f"{a}/xs_sheet.png")
    # display: the marks g5_display asks for
    put("apple_rear", ga.apple(360, (172, 172, 178)))
    put("apple_front", ga.apple(200, (196, 198, 200)))
    put("apple_white", ga.apple(240, (150, 153, 156)))
    put("mouse_apple", ga.apple(200, (150, 153, 156)))
    for n, f in (
        ("firewire", ga.firewire),
        ("usb", ga.usb),
        ("sun", ga.sun),
        ("plus", ga.sign(True)),
        ("minus", ga.sign(False)),
        ("display", ga.monitor),
        ("serial", serial),
    ):
        put(n, f(96, ga.INK))
    put("usb_grey", ga.usb(110, INK))
    put("ethernet_grey", ga.ethernet(96, INK))
    put("power", ga.power(120, DARK))
    put("alert", alert(120, DARK))
    put("alert_grey", alert(90, INK))
    put("locked", padlock(True)(72, INK))
    put("unlocked", padlock(False)(72, INK))
    put("phillips", phillips(72, (34, 34, 33)))
    put("greydot", dot(INK))
    put("arc", arc())
    put("spun", spun())
    put("apple_inlay", inlay())
    put("warning", warning())
    put("one", ga.numeral("1"))
    put("two", ga.numeral("2"))
    put("cinema", ga.lines([(3.0, "Cinema Display")], 24, ga.GREY))
    put("cinema_low", ga.lines([(3.0, "Designed by Apple in California   Model No. A1081")], 11, ga.GREY))
    put("cinema_low23", ga.lines([(3.0, "Designed by Apple in California   Model No. A1082")], 11, ga.GREY))
    dt = art.Atlas(2048, 1024, pad=6)
    for name, p in sorted(late[False], key=lambda q: -q[1].height):
        out[name] = (dt.add(p), p.width / p.height)
    dt.im.save(f"{a}/xs_decals.png")
    out["a1243"] = xi.kb.legends(xi.keys(), f"{a}/xs_keys.png", KEYS, FONT, (xi.CAP, xi.CAP), 9.5, (2048, 2048))
    return out


__all__ = ["SANS", "artwork"]
