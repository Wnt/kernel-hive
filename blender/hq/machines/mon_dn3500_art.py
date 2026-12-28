"""Printed matter of the Apollo 15-inch colour monitor: the white name label and the marks of the controls as the photo of a DN3000 shows
them, the letters R, G and B of figure 10-6, socket faces and plain colours. Runs in the system Python."""

import math

import art
import ports

BLUE, INK, WHITE = (38, 52, 112), (44, 44, 50), (222, 222, 216)
SWATCH = {
    "black": "#19191b", "void": "#060607", "dark": "#26272a", "seam": "#4f4a40", "rubber": "#18181a", "panel": "#47464a", "red": "#a5302a", "gone": "#1f1e1d",
    "gold": "#b7924a", "bluedark": "#363843", "lens": "#6d7a2c", "teflon": "#dcdad0",
}  # fmt: skip
FONT = "Helvetica"


def apollo(k=60):
    """The word in round small letters, all from circles and bars: (picture, its height with the leg of the p)."""
    r, w = 1.95, 0.72  # outer radius of the round letters, stroke
    up, leg = 5.8, 1.5
    step = (0, 4.55, 9.1, 13.3, 14.9, 16.4)
    im = art.Image.new("RGBA", (round(20.6 * k), round((up + leg + 0.2) * k)), (*BLUE, 0))
    d = art.ImageDraw.Draw(im)
    base = up

    def bowl(x):
        q = (x * k, (base - 2 * r) * k, (x + 2 * r) * k, base * k)
        d.ellipse(q, outline=(*BLUE, 255), width=round(w * k))

    def bar(x, top, low):
        d.rectangle((x * k, (base - top) * k, (x + w) * k, (base - low) * k), fill=(*BLUE, 255))

    bowl(step[0])
    bar(step[0] + 2 * r - w, 2 * r, 0)
    bowl(step[1])
    bar(step[1], 2 * r, -leg)
    bowl(step[2])
    bar(step[3], up - 0.1, 0)
    bar(step[4], up - 0.1, 0)
    bowl(step[5])
    return im


def label(w, h, k=32):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (238, 238, 238, 0))
    art.ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.0 * k, fill=(236, 236, 238, 255))
    word = apollo()
    s = 27.6 * k / word.width
    word = word.resize((round(word.width * s), round(word.height * s)), art.Image.LANCZOS)
    im.alpha_composite(word, (round((im.width - word.width) / 2), round(1.6 * k)))
    return im


def sun(k=64):
    """Ring with eight rays."""
    n = round(9.4 * k)
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    d, c = art.ImageDraw.Draw(im), n / 2
    d.ellipse((c - 2.35 * k, c - 2.35 * k, c + 2.35 * k, c + 2.35 * k), outline=(*INK, 255), width=round(0.55 * k))
    for i in range(8):
        a = math.pi * i / 4
        p = [(c + r * k * math.cos(a), c + r * k * math.sin(a)) for r in (3.2, 4.5)]
        d.line(p, fill=(*INK, 255), width=round(0.6 * k))
    return im.resize((n // 2, n // 2), art.Image.LANCZOS)


def half(k=64):
    """Ring whose left half is filled."""
    n = round(6.6 * k)
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    q = (0.2 * k, 0.2 * k, n - 0.2 * k, n - 0.2 * k)
    d.ellipse(q, outline=(*INK, 255), width=round(0.55 * k))
    d.pieslice(q, 90, 270, fill=(*INK, 255))
    return im.resize((n // 2, n // 2), art.Image.LANCZOS)


def ring(k=64):
    n = round(6.2 * k)
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    art.ImageDraw.Draw(im).ellipse(
        (0.2 * k, 0.2 * k, n - 0.2 * k, n - 0.2 * k), outline=(*INK, 255), width=round(0.6 * k)
    )
    return im.resize((n // 2, n // 2), art.Image.LANCZOS)


def cross(k=40):
    n = 4 * k
    im = art.Image.new("RGBA", (n, n), (20, 20, 20, 0))
    d = art.ImageDraw.Draw(im)
    for q in ((1.7, 0.4, 2.3, 3.6), (0.4, 1.7, 3.6, 2.3)):
        d.rectangle([v * k for v in q], fill=(16, 16, 17, 255))
    return im


def bnc():
    im = ports.face_art(8.8, 8.8, bg=(178, 170, 140))
    d, k = art.ImageDraw.Draw(im), ports.PPM
    for r, c in ((3.6, (120, 112, 86)), (2.5, (214, 212, 200)), (0.95, (150, 120, 52)), (0.45, (30, 24, 12))):
        d.ellipse(((4.4 - r) * k, (4.4 - r) * k, (4.4 + r) * k, (4.4 + r) * k), fill=c)
    return im


def art_all(a):
    from machines import mon_dn3500_dim as dim

    out = {"swatch": {}}
    dt = art.Atlas(1600, 1024, pad=6)
    pt = art.Atlas(512, 512, bg=(27, 27, 30, 255), pad=4)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("label", label(*dim.LABEL[2:]))
    put("sun", sun())
    put("half", half())
    put("ring", ring())
    put("cross", cross())
    for c in "RGB":
        put(c, art.text(c, FONT + ":style=Bold", 70, WHITE, 0))
    dt.im.save(f"{a}/dnmon_decals.png")
    put("bnc", bnc(), pt)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/dnmon_prints.png")
    return out
