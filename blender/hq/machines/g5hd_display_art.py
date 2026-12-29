"""Artwork of the 30 inch Apple Cinema HD Display (A1083, 2004), its 150 W supply (A1098) and the plugs of its cable.

Everything is drawn. Two pictures: `g5hd_display_sheet.png`, plain colours; `g5hd_display_decals.png`, see-through prints."""

import art

from machines.g5_art import INK, apple, firewire, monitor, pic, power, sign, small, sun, usb

SANS = "Lato"
GREY = (150, 153, 157)
SWATCH = {
    "white": "#e9eae8", "pale": "#d5d8d9", "bright": "#f0f2f2", "sock": "#33363a", "dark": "#17191c", "black": "#0b0c0e", "tongue": "#d8d9d6",
    "tongue_d": "#26282b", "gold": "#b99a55", "cable": "#e4e5e2", "pad": "#a9b0b8", "gland": "#bfc3c5", "inlet": "#b4bac0", "led_off": "#c4c7c6",
}  # fmt: skip


def rows(lines, k, w, ink=GREY):
    """Centred rows on a strip `w` mm wide: (middle from the top mm, width mm or None, cap size mm, text)."""
    h = max(y for y, *_ in lines) + 2.2
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ink, 0))
    for y, wide, size, s in lines:
        p = art.text(s, SANS, round(size * k * 2), ink, 2)
        if wide:
            p = p.resize((round(wide * k), round(p.height * wide * k / p.width)), art.Image.LANCZOS)
        im.alpha_composite(p, (round((im.width - p.width) / 2), max(0, round(y * k - p.height / 2))))
    return im


def signs(k):
    """The framed ratings and the row of approval signs under the seam of the supply, 92 x 9 mm."""
    q = k * 3
    im = art.Image.new("RGBA", (92 * q, 9 * q), (*GREY, 0))
    d, f = art.ImageDraw.Draw(im), (*GREY, 255)

    def put(s, x, y, size, spec=SANS, wide=0):
        p = art.text(s, spec, round(size * q), GREY, 2)
        if wide:
            p = p.resize((round(wide * q), round(p.height * wide * q / p.width)), art.Image.LANCZOS)
        im.alpha_composite(p, (round(x * q), round(y * q - p.height / 2)))

    def line(pts, w=0.3):
        d.line([(x * q, y * q) for x, y in pts], fill=f, width=round(w * q), joint="curve")

    def ring(x, y, r, w):
        d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), outline=f, width=round(w * q))

    d.rounded_rectangle((0.2 * q, 1.0 * q, 51.6 * q, 6.2 * q), 0.5 * q, outline=f, width=round(0.22 * q))
    line([(2.4, 5.0), (4.0, 2.3), (5.7, 5.0), (2.4, 5.0), (4.0, 2.3)], 0.35)
    line([(6.4, 3.6), (8.0, 2.0), (9.6, 3.6), (8.0, 5.2), (6.4, 3.6)], 0.2)
    put("PS", 7.05, 3.1, 1.15)
    put("E", 7.65, 4.3, 1.15)
    put("Apple Japan   Input: AC 100-240V~2.5A  50-60 Hz", 11.9, 2.7, 1.95, wide=37.4)
    put("Output: 24.5V", 31.1, 4.6, 1.95, wide=10.6)
    put("6.1A", 46.0, 4.6, 1.95, wide=3.3)
    line([(42.2, 4.3), (45.2, 4.3)], 0.22)
    for i in range(3):
        line([(42.2 + i * 1.1, 4.9), (43.0 + i * 1.1, 4.9)], 0.22)
    # tick in a filled ring
    x, y = 57.2, 3.7
    d.ellipse(((x - 2.8) * q, (y - 2.6) * q, (x + 2.8) * q, (y + 2.6) * q), fill=f)
    d.line([((x - 1.0) * q, (y - 0.7) * q), (x * q, (y + 0.9) * q), ((x + 2.9) * q, (y - 1.9) * q)], fill=(*GREY, 0), width=round(0.8 * q), joint="curve")
    ring(64.6, 3.7, 2.6, 0.32)
    put("N", 63.0, 3.6, 4.0)
    # crossed-out bin
    line([(69.0, 1.4), (74.4, 6.2)], 0.4)
    line([(74.4, 1.4), (69.0, 6.2)], 0.4)
    line([(70.3, 2.2), (70.7, 5.6), (72.8, 5.6), (73.2, 2.2), (70.0, 2.2)], 0.22)
    d.arc((76.6 * q, 1.4 * q, 81.0 * q, 5.8 * q), 95, 265, fill=f, width=round(0.5 * q))
    d.arc((80.6 * q, 1.4 * q, 85.0 * q, 5.8 * q), 95, 265, fill=f, width=round(0.5 * q))
    line([(80.7, 3.6), (82.6, 3.6)], 0.5)
    ring(88.6, 3.5, 2.3, 0.45)
    put("SP", 87.0, 3.4, 2.5, "Lato:bold")
    put("C", 85.6, 6.4, 1.3)
    put("US", 90.2, 6.4, 1.3)
    return im.resize((92 * k, 9 * k), art.Image.LANCZOS)


@small
def dc(s, ink):
    """Direct current: a line over three dashes."""
    im, d, f = pic(s, ink)
    d.rectangle((s * 0.1, s * 0.36, s * 0.9, s * 0.45), fill=f)
    for i in range(3):
        d.rectangle((s * (0.1 + i * 0.3), s * 0.56, s * (0.3 + i * 0.3), s * 0.65), fill=f)
    return im


def artwork(a):
    """{name: (rect in the decal picture, width / height)} and the plain colours under "swatch"."""
    out = {}
    at = art.Atlas(128, 128, bg=(150, 152, 155, 255), pad=6)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/g5hd_display_sheet.png")
    text = rows([(2.6, 61, 3.6, "Cinema HD Display 150W Power Adapter"),
                 (6.1, 97, 1.9, "Designed by Apple in California   Assembled in China   Model No.: A1098   Apparaten skall anslutas till jordat uttag."),
                 (8.7, 96, 1.9, "CAUTION: For use with information technology equipment. ATTENTION: Pour matériel informatique technologie."),
                 (11.2, 47.5, 1.9, "TM and © 2005 Apple Computer, Inc. All rights reserved.")], 16, 98)  # fmt: skip
    prints = {
        "apple_rear": apple(420, (172, 172, 182)), "apple_front": apple(200, (196, 198, 200)), "apple_brick": apple(180, (212, 214, 215)),
        "adapter": text, "signs": signs(16), "firewire": firewire(96, INK), "usb": usb(96, INK), "power": power(96, INK), "sun": sun(96, INK),
        "plus": sign(True)(96, INK), "minus": sign(False)(96, INK), "monitor": monitor(96, INK), "dc": dc(96, INK),
    }  # fmt: skip
    sheet = art.Atlas(2048, 1024, pad=6)
    for n, p in sorted(prints.items(), key=lambda q: -q[1].height):
        out[n] = (sheet.add(p), p.width / p.height)
    sheet.im.save(f"{a}/g5hd_display_decals.png")
    return out
