"""Printed matter of the GRAPHIC-2 console: name strip, the figures of the push buttons, keytops and plain colours. All drawn here."""

import art
import keyboard as kb
from art import Image
from machines import graphic2_layout as lay
from machines import graphic2_screen as picture
from machines import pdp7_art as dec

# colour, roughness, metalness
FLAT = {n: dec.FLAT[n] for n in ("p7_alu", "p7_edge", "p7_kick", "p7_dark", "p7_void", "p7_black", "p7_chrome", "p7_white", "p7_rubber", "p7_steel")} | {
    "g2_charcoal": ("#3b3836", 0.6, 0.0), "g2_plate": ("#d6d4cc", 0.5, 0.0), "g2_case": ("#4a4b4c", 0.5, 0.0), "g2_button": ("#a9a28d", 0.35, 0.0), "g2_lead": ("#232325", 0.55, 0.0),
    "g2_cast": ("#a8a8a4", 0.45, 0.4), "g2_glass": ("#30343a", 0.2, 0.0), "g2_neck": ("#8d9a94", 0.15, 0.0), "g2_shield": ("#2b2b2d", 0.5, 0.2), "g2_brass": ("#b99a4e", 0.35, 0.6), "g2_label": ("#c23a2c", 0.5, 0.0),
}  # fmt: skip
TOP = (6.2, 4.4)
SIZE = 2048  # square: the shade map would be packed in the proportions of this sheet


def strip(k=4.1):
    """The company's name as on the PDP-7; what the 340 has in the coloured field at the right cannot be read, so it stays empty."""
    im = dec.strip(lay.IN, lay.STRIP1 - lay.RECESS1, k)
    x = round(0.777 * im.width)
    im.paste((190, 92, 38), (x, 0, im.width, im.height))
    return im


def figure(i, k=16):
    im = Image.new("RGB", (6 * k, 6 * k), dec.rgb(FLAT["g2_case"][0]))
    art.ImageDraw.Draw(im).text(
        (3 * k, 3 * k), str(i), font=dec.font("Barlow-Medium.ttf", 6 * k), fill=(226, 224, 214), anchor="mm"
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
    at[:] = [4, 300]
    flat = {}
    for n, (c, rough, metal) in FLAT.items():
        add(n, Image.new("RGB", (40, 40), dec.rgb(c)), rough, metal)
        u0, v0, u1, v1 = out.pop(n)
        flat[n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    sheet.save(f"{a}/graphic2_print.png")
    shine.save(f"{a}/graphic2_shine.png")
    caps = kb.legends(keys(), f"{a}/graphic2_keys.png", (44, 42, 40), "Helvetica:bold", TOP, 8, (1024, 1024))
    return out | {"flat": flat, "caps": caps}
