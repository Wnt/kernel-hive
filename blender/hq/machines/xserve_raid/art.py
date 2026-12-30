"""Artwork of the Xserve RAID. Everything is drawn; no label carries a serial number, a maker's number or a sentence nobody could read in a source.

`raid_sheet.png` holds plain colours and opaque faces, `raid_decals.png` the see-through prints."""

import math

import art

from machines.g5 import art as ga
from machines.xserve import art as xa
from machines.xserve_raid.kit import SWATCH

INK, DARK = xa.INK, xa.DARK


@ga.small
def bolt(s, ink):
    im, d, f = ga.pic(s, ink)
    p = ((0.62, 0.04), (0.26, 0.54), (0.47, 0.54), (0.36, 0.96), (0.76, 0.42), (0.54, 0.42))
    d.polygon([(s * x, s * y) for x, y in p], fill=f)
    return im


@ga.small
def fan(s, ink):
    """Four blades round a hub."""
    im, d, f = ga.pic(s, ink)
    for i in range(4):
        a = math.pi / 2 * i + 0.5
        x, y = s * (0.5 + 0.27 * math.cos(a)), s * (0.5 + 0.27 * math.sin(a))
        d.ellipse((x - s * 0.19, y - s * 0.19, x + s * 0.19, y + s * 0.19), fill=f)
    d.ellipse((s * 0.36, s * 0.36, s * 0.64, s * 0.64), fill=(0, 0, 0, 0))
    d.ellipse((s * 0.42, s * 0.42, s * 0.58, s * 0.58), fill=f)
    return im


@ga.small
def heat(s, ink):
    """Thermometer."""
    im, d, f = ga.pic(s, ink)
    d.rounded_rectangle((s * 0.4, s * 0.04, s * 0.6, s * 0.72), s * 0.1, fill=f)
    d.ellipse((s * 0.3, s * 0.58, s * 0.7, s * 0.97), fill=f)
    return im


@ga.small
def chip(s, ink):
    im, d, f = ga.pic(s, ink)
    d.rectangle((s * 0.26, s * 0.26, s * 0.74, s * 0.74), fill=f)
    for k in (0.34, 0.5, 0.66):
        d.rectangle((s * (k - 0.04), s * 0.08, s * (k + 0.04), s * 0.92), fill=f)
        d.rectangle((s * 0.08, s * (k - 0.04), s * 0.92, s * (k + 0.04)), fill=f)
    return im


@ga.small
def mute(s, ink):
    """Loudspeaker, struck through."""
    im, d, f = ga.pic(s, ink)
    d.polygon(
        [(s * x, s * y) for x, y in ((0.2, 0.38), (0.38, 0.38), (0.62, 0.16), (0.62, 0.84), (0.38, 0.62), (0.2, 0.62))],
        fill=f,
    )
    return im


@ga.small
def fibre(s, ink):
    """Two arrows, one each way: the sign of the Fibre Channel port."""
    im, d, f = ga.pic(s, ink)
    w = round(s * 0.09)
    for y, t in ((0.36, 1), (0.64, -1)):
        a, b = (0.12, 0.88) if t > 0 else (0.88, 0.12)
        d.line((s * a, s * y, s * b, s * y), fill=f, width=w)
        d.line([(s * (b - 0.2 * t), s * (y - 0.16)), (s * b, s * y)], fill=f, width=w)
    return im


@ga.small
def ups(s, ink):
    """Battery box with its two poles."""
    im, d, f = ga.pic(s, ink)
    w = round(s * 0.09)
    d.rectangle((s * 0.12, s * 0.3, s * 0.88, s * 0.84), outline=f, width=w)
    for x in (0.28, 0.72):
        d.rectangle((s * (x - 0.07), s * 0.16, s * (x + 0.07), s * 0.3), fill=f)
    d.line((s * 0.22, s * 0.56, s * 0.42, s * 0.56), fill=f, width=w)
    d.line((s * 0.58, s * 0.56, s * 0.78, s * 0.56), fill=f, width=w)
    d.line((s * 0.68, s * 0.46, s * 0.68, s * 0.66), fill=f, width=w)
    return im


def cell(n=110):
    """Outline of a battery lying down."""
    im = art.Image.new("RGBA", (n * 8, n * 4), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.rectangle((40, 60, n * 8 - 120, n * 4 - 60), outline=(*INK, 255), width=42)
    d.rectangle((n * 8 - 120, 150, n * 8 - 60, n * 4 - 150), fill=(*INK, 255))
    return im.resize((n * 2, n), art.Image.LANCZOS)


def grille(k=9, w=23.2, h=103.0):
    """Two rows of slots in the mouth of the carrier; upright as the module stands."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (58, 63, 67))
    d = art.ImageDraw.Draw(im)
    for i in range(19):
        z = 6.0 + 5.0 * i
        for x in (4.2, 12.6):
            box = (x * k, z * k, (x + 6.4) * k, (z + 2.2) * k)
            d.rounded_rectangle((box[0], box[1] + 3, box[2], box[3] + 3), k, fill=(92, 98, 103))
            d.rounded_rectangle(box, k, fill=(8, 9, 10))
    return im


def perf(k=6, w=147.0, h=101.6):
    """Tin side of the module with its field of round holes."""
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (189, 193, 194))
    d = art.ImageDraw.Draw(im)
    for j in range(11):
        for i in range(13):
            x, y = 24 + 8.4 * i + (4.2 if j % 2 else 0), 14 + 7.3 * j
            if x > w - 14:
                continue
            r = 2.4
            d.ellipse(((x - r) * k, (y - r) * k + 3, (x + r) * k, (y + r) * k + 3), fill=(232, 235, 236))
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(24, 26, 28))
    for x, y in ((8, 8), (8, 93), (139, 8), (139, 93)):
        d.ellipse(
            ((x - 2.6) * k, (y - 2.6) * k, (x + 2.6) * k, (y + 2.6) * k),
            fill=(150, 153, 154),
            outline=(90, 92, 93),
            width=2,
        )
    return im


def warn(k=14, w=21, h=23):
    """Yellow warning label. The photos do not let one read it, so its lines are bars."""
    im = art.Image.new("RGB", (w * k, h * k), (236, 214, 62))
    d, f = art.ImageDraw.Draw(im), (52, 48, 26)
    d.rectangle((3, 3, w * k - 4, h * k - 4), outline=f, width=3)
    d.polygon([(4.6 * k, 1.8 * k), (7.8 * k, 7.0 * k), (1.4 * k, 7.0 * k)], outline=f, width=6)
    d.rectangle((4.45 * k, 3.6 * k, 4.8 * k, 5.4 * k), fill=f)
    d.rectangle((4.45 * k, 5.8 * k, 4.8 * k, 6.2 * k), fill=f)
    for i in range(3):
        d.rectangle((9.6 * k, (2.2 + 1.7 * i) * k, (19.2 - 2.4 * (i == 2)) * k, (2.9 + 1.7 * i) * k), fill=(96, 88, 40))
    for i in range(9):
        d.rectangle((1.6 * k, (8.6 + 1.5 * i) * k, (19.2 - (i * 37 % 5)) * k, (9.1 + 1.5 * i) * k), fill=(104, 96, 46))
    return im


def drive_label(k=9, w=60, h=34):
    """Label of an Ultra ATA drive module, without maker or number."""
    im = art.Image.new("RGB", (w * k, h * k), (238, 239, 238))
    d, f = art.ImageDraw.Draw(im), (40, 42, 46)
    d.rectangle((0, 0, w * k, 5 * k), fill=(70, 78, 86))
    d.text(
        (2 * k, 2.6 * k), "Apple Drive Module", font=art.font("Lato:bold", 3.2 * k), fill=(240, 242, 244), anchor="lm"
    )
    for i, s in enumerate(("250 GB", "Ultra ATA   7200 rpm", "3.5 inch")):
        d.text((2 * k, (9.4 + 5.0 * i) * k), s, font=art.font("Lato", 2.8 * k), fill=f, anchor="lm")
    x = 2.0
    for i in range(46):
        q = (0.25, 0.5, 0.75)[i * 7 % 3]
        d.rectangle((x * k, 26 * k, (x + q) * k, 31.5 * k), fill=f)
        x += q + (0.3, 0.6)[i * 5 % 2]
    return im


def artwork(a):
    out, st = {"swatch": {}}, art.Atlas(2048, 1024, bg=(150, 152, 155, 255), pad=6)
    for name, p in (
        ("grille", grille()),
        ("perf", perf()),
        ("hddlabel", drive_label()),
        ("warn", warn()),
    ):
        out[name] = (st.add(p), p.width / p.height)
    for n, c in SWATCH.items():
        r = st.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    st.im.convert("RGB").save(f"{a}/raid_sheet.png")
    prints = [("alert", xa.alert(120, DARK)), ("mute", mute(110, DARK)), ("power", ga.power(120, DARK)), ("locked", xa.padlock(True)(72, INK)), ("unlocked", xa.padlock(False)(72, INK)),
              ("phillips", xa.phillips(72, (34, 34, 33))), ("greydot", xa.dot(INK)), ("arc", xa.arc()), ("spun", xa.spun()), ("apple_inlay", ga.apple(300, (74, 78, 82))), ("cell", cell())]  # fmt: skip
    prints += [
        (n, f(84, INK))
        for n, f in (
            ("bolt", bolt),
            ("fan", fan),
            ("heat", heat),
            ("chip", chip),
            ("fibre", fibre),
            ("ups", ups),
            ("ethernet", ga.ethernet),
        )
    ]
    prints += [(f"n{i}", art.text(str(i), "Lato:bold", 56, INK, 2)) for i in range(1, 15)]
    dt = art.Atlas(1024, 1024, pad=6)
    for name, p in sorted(prints, key=lambda q: -q[1].height):
        out[name] = (dt.add(p), p.width / p.height)
    dt.im.save(f"{a}/raid_decals.png")
    return out


__all__ = ["artwork"]
