"""Printed matter of the GRAPHIC-2 console: name strip, the figures of the push buttons, keytops and plain colours. All drawn here."""

import art
import keyboard as kb
from art import Image
from machines import graphic2_layout as lay
from machines import graphic2_screen as picture
from machines import pdp7_art as dec

# colour, roughness, metalness
FLAT = {n: dec.FLAT[n] for n in ("p7_alu", "p7_edge", "p7_kick", "p7_dark", "p7_void", "p7_black", "p7_chrome", "p7_white", "p7_rubber", "p7_steel")} | {
    "g2_charcoal": ("#363539", 0.62, 0.0), "g2_plate": ("#d6d4cc", 0.5, 0.0), "g2_case": ("#c6c1b2", 0.5, 0.0), "g2_tip": ("#e2ded2", 0.4, 0.0), "g2_barrel": ("#c3c4c6", 0.32, 0.75), "g2_button": ("#a9a28d", 0.35, 0.0), "g2_lead": ("#232325", 0.55, 0.0),
    "g2_cast": ("#a8a8a4", 0.45, 0.4), "g2_glass": ("#30343a", 0.2, 0.0), "g2_neck": ("#8d9a94", 0.15, 0.0), "g2_shield": ("#2b2b2d", 0.5, 0.2), "g2_brass": ("#b99a4e", 0.35, 0.6), "g2_label": ("#c23a2c", 0.5, 0.0),
}  # fmt: skip
TOP = (6.2, 4.4)
SIZE = 2048  # square: the shade map would be packed in the proportions of this sheet


dec.GLYPH.setdefault("Y", (1.4, [[(0.16, 0), (0.7, 0.55)], [(1.24, 0), (0.7, 0.55)], [(0.7, 0.55), (0.7, 1)], [(0.0, 0), (0.42, 0)], [(0.98, 0), (1.4, 0)], [(0.45, 1), (0.95, 1)]]))  # fmt: skip
KEY, LEGEND = (92, 91, 86), (232, 229, 218)
NUMERALS = {
    "3": [[(0.05, 0.0), (0.95, 0.0), (1.12, 0.12), (1.12, 0.36), (0.98, 0.49), (1.16, 0.62), (1.16, 0.87), (0.96, 1.0), (0.12, 1.0),
           (0.0, 0.88), (0.0, 0.7), (0.3, 0.7), (0.3, 0.8), (0.82, 0.8), (0.82, 0.59), (0.42, 0.59), (0.42, 0.4), (0.8, 0.4), (0.8, 0.2),
           (0.32, 0.2), (0.32, 0.29), (0.02, 0.29), (0.02, 0.03)]],
    "4": [[(0.62, 0.0), (0.98, 0.0), (0.98, 0.58), (1.18, 0.58), (1.18, 0.76), (0.98, 0.76), (0.98, 0.84), (1.12, 0.84), (1.12, 1.0),
           (0.5, 1.0), (0.5, 0.84), (0.66, 0.84), (0.66, 0.76), (0.0, 0.76), (0.0, 0.58)], [(0.66, 0.24), (0.66, 0.58), (0.36, 0.58)]],
}  # fmt: skip


def strip(k=4.1):
    """The name strip of DEC's Type 343, after the one in the Computer History Museum: the company, and `PRECISION DISPLAY 343`."""
    q = 2 * k
    w, h = lay.IN, lay.STRIP1 - lay.RECESS1
    im = Image.new("RGB", (round(w * q), round(h * q)), (236, 234, 228))
    d = art.ImageDraw.Draw(im)
    for s, a, b in (("DIGITAL", 0.014, 0.170), ("EQUIPMENT", 0.202, 0.416), ("CORPORATION", 0.450, 0.710)):
        dec.slab(d, s, a * w * q, b * w * q, 5.0 * q, 5.0 * q, (52, 47, 44))
    x = 0.737 * w
    d.rectangle((x * q, 0, w * q, h * q), fill=(190, 98, 38))
    dec.slab(d, "PRECISION DISPLAY", (x + 6.5) * q, (w - 6.5) * q, 2.4 * q, 4.6 * q, (58, 28, 20), 0.18)
    d.rectangle((x * q, 9.0 * q, w * q, 10.4 * q), fill=(240, 226, 208))
    for i, c in enumerate("343"):
        dec.outline(d, NUMERALS[c], (w - 66.5 + 21.0 * i) * q, 16.0 * q, 15.5 * q, (246, 230, 206), round(0.9 * q))
    return im.resize((round(w * k), round(h * k)), Image.LANCZOS)


def ribs(k=2):
    """The upper panel's fine ribs, across."""
    w, h = lay.IN - 2, lay.UP1 - lay.STRIP1 - 2
    base = dec.rgb(FLAT["g2_charcoal"][0])
    im = Image.new("RGB", (4, round(h * k)))
    for y in range(im.height):
        t = (y / k / lay.RIB) % 1
        g = 1.22 if t < 0.35 else 0.62 if t > 0.72 else 1.0
        im.paste(tuple(min(255, round(c * g)) for c in base), (0, y, 4, y + 1))
    return im.resize((round(w * k), im.height))


def figure(i, k=16):
    im = Image.new("RGB", (6 * k, 6 * k), dec.rgb(FLAT["g2_case"][0]))
    art.ImageDraw.Draw(im).text(
        (3 * k, 3 * k), str(i), font=dec.font("Barlow-Medium.ttf", 6 * k), fill=(52, 50, 46), anchor="mm"
    )
    return im


def danger(k=8):
    """The label on the tube of DEC's Type 340, figure 4-2 of its manual."""
    im = Image.new("RGB", (70 * k, 18 * k), (226, 222, 208))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(("DANGER", "HIGH VOLTAGE")):
        d.text(
            (35 * k, (5 + 8.4 * i) * k),
            s,
            font=dec.font("BarlowSemi-Medium.ttf", 8.5 * k),
            fill=(178, 34, 28),
            anchor="mm",
        )
    return im


def keys():
    out = []
    for (low, up), x, y, w in lay.keyrows():
        tw = w - TOP[0]
        if up:
            items = [("t", tw / 2 - 1.2, 6.0, 3.1, up), ("t", tw / 2 - 1.2, 12.2, 3.1, low)]
        elif len(low) > 1:
            items = [("t", 1.4, 6.4 if "\n" in low else 8.0, 1.75, low)]
        else:
            items = [("t", tw / 2 - 1.4, 9.2, 3.7, low)] if low else ()
        out.append(kb.Key(x, y, w, lay.U, items, row=2, dish=0.0 if w > 100 else 0.7))
    return out


def turn_over(path):
    """`legends` prints dark on white; these keys are dark with light signs, as on a Teletype Model 33."""
    im = Image.open(path).convert("L")
    Image.merge(
        "RGB", [im.point([round(b + (a - b) * v / 255) for v in range(256)]) for a, b in zip(KEY, LEGEND, strict=True)]
    ).save(path)


def artwork(a):
    picture.draw()
    sheet = Image.new("RGB", (SIZE, SIZE), (90, 90, 90))
    shine = Image.new("RGB", (SIZE, SIZE), (255, 128, 0))
    out, at = {}, [4, 4]

    def add(n, im, rough, metal):
        x, y = at
        sheet.paste(im, (x, y))
        shine.paste((255, round(rough * 255), round(metal * 255)), (x, y, x + im.width, y + im.height))
        out[n] = (x / SIZE, 1 - (y + im.height) / SIZE, (x + im.width) / SIZE, 1 - y / SIZE)
        at[0] += im.width + 8

    add("strip", strip(), 0.35, 0.0)
    at[:] = [4, 180]
    for i in range(8):
        add(f"figure_{i}", figure(i), 0.5, 0.0)
    add("danger", danger(), 0.5, 0.0)
    at[:] = [4, 360]
    add("ribs", ribs(), 0.62, 0.0)
    at[:] = [4, 300]
    flat = {}
    for n, (c, rough, metal) in FLAT.items():
        add(n, Image.new("RGB", (40, 40), dec.rgb(c)), rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/graphic2_print.png")
    shine.save(f"{a}/graphic2_shine.png")
    caps = kb.legends(keys(), f"{a}/graphic2_keys.png", (44, 42, 40), "Helvetica:bold", TOP, 8, (1024, 1024))
    turn_over(f"{a}/graphic2_keys.png")
    return out | {"flat": flat, "caps": caps}
