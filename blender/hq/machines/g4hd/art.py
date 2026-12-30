"""Artwork of the Power Mac G4 (FW 800) and its desk set. Everything is drawn: wording and marks from the measured places of the rear,
the apple from the shared traced outline. The configuration label carries no serial number and no Ethernet address.

`g4hd_sheet.png` holds plain colours and opaque faces, `g4hd_decals.png` the see-through prints."""

import apple_art
import art

from machines.shared import apple_pro_input as pro
from machines.shared import cinema23_art as ca
from machines.g4 import art as g4a
from machines.g5 import art as ga

INK = (222, 226, 226)  # the pale print on the grey rear
SANS = "Lato"
SWATCH = {
    "rim": "#97a1ac", "boss": "#8e98a3", "latch": "#959b9f", "ring": "#d3d8da", "btn": "#aeb2b4", "groove": "#687380", "lens": "#4a4f54",
    "cone": "#b8b2a3", "liner": "#d5d7d3", "pale": "#b9bcb9", "tongue": "#e6e6e2", "tongue_d": "#26282b", "dark": "#1b1d21", "black": "#0c0d0f",
    "sock": "#33363a", "gold": "#b59a55", "white": "#dfe0dc", "beige": "#c9c6b4", "beigelo": "#8f8a78", "beigetray": "#c3bfae", "hollow": "#101113",
    "greylo": "#5f666a",
}  # fmt: skip


def apple(n=620):
    """The see-through apple of the side panels: grey glass in a darker bevelled outline."""
    from PIL import ImageFilter

    pad, line, glow = 0.05, (104, 114, 130), (164, 173, 184)
    big = art.Image.new("L", (round(n * (1 + 2 * pad)),) * 2, 0)
    big.paste(apple_art.apple_mask(n), (round(n * pad),) * 2)
    w = max(3, int(n * 0.018) | 1)
    grown = big.filter(ImageFilter.MaxFilter(w))
    outer = grown.filter(ImageFilter.MaxFilter(w))
    im = art.Image.new("RGBA", big.size, (*line, 0))
    im.paste((*glow, 255), (0, 0), outer)
    im.paste((*line, 255), (0, 0), grown)
    core = big.filter(ImageFilter.MinFilter(w))
    glass = art.Image.new("RGBA", big.size)
    d = art.ImageDraw.Draw(glass)
    for y in range(big.height):  # it catches the light in the upper half and again near the foot
        t = y / big.height
        k = round(142 + 26 * max(0.0, 1 - abs(t - 0.42) / 0.3) + 30 * max(0.0, (t - 0.72) / 0.28))
        d.line((0, y, big.width, y), fill=(k, k + 4, k + 9, 255))
    im.paste(glass, (0, 0), core)
    im.putalpha(outer)
    return im


def wording(k=16):
    """Name, small print and approval marks above the ports: 36 x 33 mm."""
    im = art.Image.new("RGBA", (36 * k, 33 * k), (*INK, 0))
    d = art.ImageDraw.Draw(im)

    def put(p, x, y):
        im.alpha_composite(p, (round(x * k), round(y * k)))

    put(art.text("Power Mac G4", SANS, round(5.4 * k), INK, 0, 0.93), 0.4, 0)
    rows = ["Designed by Apple in California", "Model Number: M8570", "100–120V~/200–240V~", "6.5A/3.5A, 50–60 Hz", "Agency approvals inside door",
            "TM and © 2003 Apple Computer, Inc.", "All rights reserved"]  # fmt: skip
    for i, s in enumerate(rows):
        put(art.text(s, SANS, round(2.05 * k), INK, 0), 0.4, 8.0 + 2.42 * i)
    put(art.text("FC", "Nimbus Sans:bold", round(5.0 * k), INK, 0), 0.2, 26.8)
    d.arc((3.3 * k, 27.3 * k, 6.5 * k, 30.7 * k), 40, 320, fill=INK, width=round(0.5 * k))
    for i, s in enumerate(("Tested to comply", "with FCC standards")):
        put(art.text(s, SANS, round(0.98 * k), INK, 0), 6.7, 27.6 + 1.3 * i)
    put(art.text("FOR HOME OR OFFICE USE", SANS, round(1.05 * k), INK, 0), 0.4, 31.2)
    d.polygon([(17.6 * k, 27.0 * k), (20.6 * k, 31.2 * k), (14.8 * k, 31.2 * k)], outline=INK, width=round(0.5 * k))
    d.arc((16.6 * k, 28.9 * k, 18.8 * k, 31.1 * k), 90, 330, fill=INK, width=round(0.45 * k))
    d.rounded_rectangle((21.8 * k, 27.1 * k, 27.0 * k, 31.2 * k), 0.4 * k, outline=INK, width=round(0.35 * k))
    for x in (22.6, 24.7):
        d.arc((x * k, 28.0 * k, (x + 1.7) * k, 30.3 * k), 30, 300, fill=INK, width=round(0.35 * k))
    for x in (28.4, 32.2):  # C and E of the European mark, drawn as arcs
        d.arc((x * k, 27.0 * k, (x + 4.4) * k, 31.4 * k), 90, 270, fill=INK, width=round(0.6 * k))
    d.line((32.6 * k, 29.2 * k, 34.2 * k, 29.2 * k), fill=INK, width=round(0.6 * k))
    return im


def label(k=12):
    """Configuration label, read from the right-hand side of the machine. Neutral bars, no numbers."""
    w, h = 54.0, 13.6
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (221, 223, 220))
    d = art.ImageDraw.Draw(im)
    ink = (30, 32, 36)
    seed = 23
    for y in (1.4, 5.2):
        x = 3.0
        while x < 37:
            seed = (seed * 1103515245 + 12345) % 2**31
            b = (0.2, 0.4)[seed >> 16 & 1]
            d.rectangle((x * k, y * k, (x + b) * k, (y + 2.3) * k), fill=ink)
            x += b + (0.22, 0.42)[seed >> 18 & 1]
    for y, s in ((8.3, "DUAL 1.42GHZ/2MB L3/SUPERDRIVE"), (10.7, "512MB DDR SDRAM/HD 120GB/56K")):
        im.paste(p := art.text(s, "Nimbus Mono PS:bold", round(2.1 * k), ink, 0), (round(3 * k), round(y * k)), p)
    im.paste(
        p := art.text("Power Mac G4", "Nimbus Mono PS:bold", round(1.9 * k), ink, 0),
        (round(38.0 * k), round(2.6 * k)),
        p,
    )
    return im.rotate(-90, expand=True)


def cover(k=10):
    """Slot cover: three rows of round holes under four short slits. 92 x 19.6 mm, seen from behind."""
    w, h = 92.0, 19.6
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (150, 155, 156))
    d = art.ImageDraw.Draw(im)
    for j, n in ((0, 12), (1, 13), (2, 12)):
        for i in range(n):
            x, y = 6.0 + 6.4 * i + (3.2 if j != 1 else 0), 7.6 + 5.2 * j
            r = 2.55
            d.ellipse(
                ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k),
                fill=(14, 15, 17),
                outline=(112, 117, 119),
                width=round(0.25 * k),
            )
    d.rectangle((0, 5.6 * k, w * k, 6.3 * k), fill=(140, 145, 146))
    d.rectangle((0, 0, w * k, 5.7 * k), fill=(158, 163, 164))
    for i in range(8):
        x = 8 + 9.9 * i
        d.rounded_rectangle((x * k, 2.4 * k, (x + 4.2) * k, 4.0 * k), 0.8 * k, fill=(16, 17, 19))
    return im


def digit(n, k=16):
    im = art.Image.new("RGBA", (5 * k, 5 * k), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((0.3 * k, 0.3 * k, 4.7 * k, 4.7 * k), outline=(*INK, 255), width=round(0.3 * k))
    t = art.text(n, SANS + ":bold", round(3.4 * k), INK, 0)
    im.alpha_composite(t, ((im.width - t.width) // 2, (im.height - t.height) // 2))
    return im


def wave(s, ink):
    """Sound leaving a loudspeaker, for line out; `line_in` is a circle between two wedges."""
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    pro._speaker(3)(art.ImageDraw.Draw(im), 0, 0, s * 0.92, (*ink, 255))
    return im


def line_in(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    c, f, w = s / 2, (*ink, 255), round(s * 0.07)
    d.ellipse((c - s * 0.2, c - s * 0.2, c + s * 0.2, c + s * 0.2), outline=f, width=w)
    for q in (-1, 1):
        d.polygon([(c + q * s * 0.12, c), (c + q * s * 0.46, c - s * 0.26), (c + q * s * 0.46, c + s * 0.26)], fill=f)
    return im


def ball(s, ink):
    """Apple Speaker mini-jack: a round loudspeaker with three waves."""
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    f, w = (*ink, 255), round(s * 0.075)
    d.ellipse((s * 0.06, s * 0.5, s * 0.46, s * 0.9), outline=f, width=w)
    for r in (0.34, 0.5, 0.66):
        d.arc((s * (0.26 - r), s * (0.7 - r), s * (0.26 + r), s * (0.7 + r)), -75, -15, fill=f, width=w)
    return im


def phones(s, ink):
    im = art.Image.new("RGBA", (s, s), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    f = (*ink, 255)
    d.arc((s * 0.14, s * 0.1, s * 0.86, s * 0.86), 180, 360, fill=f, width=round(s * 0.09))
    for x in (0.1, 0.72):
        d.rounded_rectangle((s * x, s * 0.46, s * (x + 0.18), s * 0.86), s * 0.07, fill=f)
    return im


def artwork(a, outline):
    out, solid, clear = {"swatch": {}}, [], []

    def put(name, p):
        clear.append((name, p))

    solid += [("dvi", ga.dvi()), ("cover", cover()), ("conf", label()), ("under", g4a.under(2))]
    ca.prints(lambda n, p: solid.append((n, p)), put)
    st = art.Atlas(2048, 2048, bg=(150, 152, 155, 255), pad=6)
    for name, p in sorted(solid, key=lambda q: -q[1].height):
        out[name] = (st.add(p), p.width / p.height)
    for n, c in (SWATCH | pro.SWATCH | ca.SWATCH).items():
        r = st.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    print("[art] sheet filled to", st.y + st.shelf, "of", st.im.height)
    st.im.convert("RGB").save(f"{a}/g4hd_sheet.png")
    put("apple_side", apple())
    put("wording", wording())
    for n in "12345":
        put("slot" + n, digit(n))
    for n, f in (("i_usb", g4a.usb), ("i_fw", g4a.firewire), ("i_net", g4a.ethernet), ("i_tel", g4a.phone), ("i_out", wave), ("i_in", line_in),
                 ("i_ball", ball)):  # fmt: skip
        put(n, f(88, INK))
    put("i_phones", phones(64, (196, 200, 202)))
    put("cross", g4a.cross())
    pro.prints(put)
    dt = art.Atlas(2048, 2176, pad=6)
    for name, p in sorted(clear, key=lambda q: -q[1].height):
        out[name] = (dt.add(p), p.width / p.height)
    print("[art] decals filled to", dt.y + dt.shelf, "of", dt.im.height)
    dt.im.save(f"{a}/g4hd_decals.png")
    pro.ramp(a)
    out["prokey"] = pro.legends(a)
    out["c23"] = ca.glass(a, outline)
    return out


__all__ = ["artwork"]
