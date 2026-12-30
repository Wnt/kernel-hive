"""Printed matter of the IBM P260 display. Everything is drawn; nothing is a photo. Sources: sources.md."""

import art
from machines.ultra20 import ports_art as upa
from machines.p5550q.art import ibm

BLUE, PALE = (58, 100, 178), (176, 182, 188)
SWATCH = {
    "dark": (9, 9, 11),
    "black": (20, 21, 23),
    "button": (16, 17, 19),
    "white": (214, 218, 222),
    "lampoff": (74, 88, 76),
    "steel": (176, 178, 178),
    "gasket": (6, 6, 7),
}
VENT = (156.0, 78.0)


def vent(k=6):
    """Slots of the lower sides: thirteen columns of ten, dark on clear."""
    s = 4
    im = art.Image.new("RGBA", (round(VENT[0] * k * s), round(VENT[1] * k * s)), (10, 10, 12, 0))
    d = art.ImageDraw.Draw(im)
    w, h = VENT[0] / 13, VENT[1] / 10
    for i in range(13):
        for j in range(10):
            x, y = (i + 0.5) * w, (j + 0.5) * h
            box = [q * k * s for q in (x - 4.3, y - 2.1, x + 4.3, y + 2.1)]
            d.rounded_rectangle(box, 0.8 * k * s, fill=(7, 7, 9, 255))
    return im.resize((im.width // s, im.height // s), art.Image.LANCZOS)


def artwork(a):
    at, da = art.Atlas(1024, 512, (*SWATCH["black"], 255), 6), art.Atlas(2048, 1024, pad=6)
    out, spots = {}, {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        spots[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for n, pic in (("vga", upa.vga().rotate(90, expand=True)), ("dvi", upa.dvi())):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.convert("RGB").save(f"{a}/p260_print.png")
    name = art.text("P260", "Helvetica Neue:bold", 150, PALE, 4)
    for n, pic in (("ibm", ibm(BLUE, 760)), ("name", name), ("vent", vent())):
        out[n] = (da.add(pic), pic.width / pic.height)
    da.im.save(f"{a}/p260_decals.png")
    out["swatch"] = spots
    return out
