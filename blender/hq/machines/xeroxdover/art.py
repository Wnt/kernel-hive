"""Printed matter of the Xerox Dover: control console, lamps and keys, labels, boards, grilles and the flat colours of all small parts.

One opaque sheet, xdv_sheet.png. The words of the console are those of Dover's drawing 216478 and its wiring sheet; labels of the museum's
machine are repeated only as far as their words can be read. The two stickers with pieces of a shipping label are left out.
"""

import math
import random

import art
from machines.dialogue80.inart import fins, winding
from machines.ibm5160.open_art import COLOURS, mix, pack, ribbon, tracks

FACE = "Nimbus Sans"
MORE = {
    "chromate": (198, 172, 108), "chromlow": (166, 144, 90), "chromdark": (112, 98, 64), "panel": (56, 57, 62), "panelside": (40, 41, 45), "deckblack": (38, 39, 42), "boxblack": (30, 31, 35),
    "polyblack": (58, 59, 58), "mirror": (196, 202, 206), "rail": (206, 204, 194), "lidgrey": (200, 202, 198), "lidlow": (172, 174, 170), "lidjoint": (92, 94, 92), "lhblue": (112, 130, 158),
    "lhlow": (84, 100, 128), "knob": (44, 45, 46), "alu": (188, 190, 188), "steel": (150, 152, 150), "steeldark": (96, 98, 98), "cast": (150, 152, 146), "castdark": (92, 94, 90), "inner": (196, 194, 182),
    "innerlow": (148, 146, 136), "dark": (24, 24, 25), "tyre": (46, 30, 26), "rubber": (36, 36, 38), "drum": (86, 94, 88), "drumend": (166, 168, 166), "brass": (176, 150, 92), "motor": (58, 62, 66),
    "teflon": (120, 78, 50), "fuserred": (160, 62, 44), "belt": (120, 112, 92), "beltdark": (34, 34, 35), "paperwhite": (246, 245, 240), "foam": (74, 76, 70), "strut": (24, 26, 34), "rod": (206, 208, 208),
    "white": (238, 238, 232), "keywhite": (240, 240, 236), "keylow": (196, 196, 190), "orange": (206, 78, 44), "lensred": (104, 22, 20), "lensgreen": (24, 78, 48), "ledred": (110, 20, 24), "ledamber": (116, 74, 18),
    "lens": (150, 150, 146), "bracket": (152, 157, 147), "wiring": (30, 30, 32), "seam": (20, 20, 20), "tray": (170, 172, 168), "traylow": (140, 142, 138), "yellowfit": (214, 186, 40), "hose": (188, 180, 150),
    "tank": (96, 104, 96), "wpurple": (126, 72, 130),
}  # fmt: skip


def label(w, h, bg, k=8):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im), k


def words(im, k, x, y, s, mm, ink, bold=False, turn=0):
    """Words of `mm` cap height with their middle at x, y mm from the upper left corner."""
    t = art.text(s, FACE + (":bold" if bold else ""), mm * k * 1.39, ink, 2)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)


def console(lay, k=6):
    w, h = 318, lay.CONSOLE[5]
    im, d, _ = label(w, h, MORE["panel"], k)
    ink = (226, 226, 220)
    for i, (u, v) in enumerate(lay.METERS):
        words(im, k, u, h - v - 9.5, f"METER {i + 1}", 3.05, ink)
    laser = (lay.LEDS["lamp_laser_other"][0] + lay.LEDS["lamp_laser_power"][0]) / 2
    v = lay.TOGGLE[1]
    words(im, k, laser, h - v + 12.5, "LASER ON", 3.05, ink)
    words(im, k, lay.TOGGLE[0], h - v + 12.5, "LOCAL/REMOTE", 3.05, ink)
    for n, s in (("lamp_local", "LOCAL"), ("lamp_remote_normal", "REMOTE")):
        words(im, k, lay.LEDS[n][0] + (-1.5 if s == "LOCAL" else 3), h - v + 7.4, s, 2.0, ink)
    return im


def meter(k=10):
    im, d, _ = label(38, 9.6, (20, 20, 21), k)
    for i, c in enumerate("000000"):
        d.rectangle(((3.2 + 5.4 * i) * k, 1.6 * k, (7.6 + 5.4 * i) * k, 8 * k), fill=(232, 230, 220))
        words(im, k, 5.4 + 5.4 * i, 4.8, c, 4.6, (24, 24, 24), True)
    return im


def power(k=10):
    im, d, _ = label(43.5, 21.7, MORE["keywhite"], k)
    d.rectangle((21.75 * k, 0, 43.5 * k, 21.7 * k), fill=MORE["orange"])
    d.line((21.75 * k, 0, 21.75 * k, 21.7 * k), fill=(60, 56, 52), width=5)
    for x, s in ((10.9, "ON"), (32.6, "OFF")):
        words(im, k, x, 7.6, "POWER", 3.05, (26, 26, 26))
        words(im, k, x, 14.2, s, 3.05, (26, 26, 26))
    return im


def key(s, w, h, k=10):
    im, _, _ = label(w, h, MORE["keywhite"], k)
    words(im, k, w / 2, h / 2, s, 3.05, (26, 26, 26))
    return im


def lens(s, colour, k=12):
    im, _, _ = label(41, 8.6, MORE["lens" + colour], k)
    words(im, k, 20.5, 4.3, s, 3.05, mix(MORE["lens" + colour], (0, 0, 0), 0.72), True)
    return im


def grille(w, h, pitch=5.0, r=1.6, bg=(200, 198, 186), k=4):
    im, d, _ = label(w, h, bg, k)
    y, odd = pitch / 2, 0
    while y < h - 1:
        x = pitch / 2 + odd * pitch / 2
        while x < w - 1:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(34, 34, 32))
            x += pitch
        y, odd = y + pitch * 0.87, 1 - odd
    return im


def lh_top(k=4):
    """Upper face of the logic power supply, its foot (the photo's lower end) at the bottom: long slots and a white label."""
    w, h = 106, 393
    im, d, _ = label(w, h, MORE["lhblue"], k)
    for i in range(16):
        x = 5 + 6.2 * i
        for j in range(4):
            a = 60 + 21 * j + (8 if i % 2 else 0)
            d.rounded_rectangle((x * k, a * k, (x + 2.2) * k, (a + 17) * k), 4, fill=(20, 22, 28))
    d.rectangle((20 * k, 14 * k, 90 * k, 44 * k), outline=(222, 226, 230), width=3)
    x0, y0 = 25, 160
    d.rectangle((x0 * k, y0 * k, (x0 + 60) * k, (y0 + 50) * k), fill=(232, 234, 232))
    words(im, k, x0 + 30, y0 + 28, "LH", 21, (40, 44, 58), True, 180)
    return im


def stop(k=9):
    im, d, _ = label(33, 58, (238, 238, 232), k)
    d.rectangle((3, 3, im.width - 4, im.height - 4), outline=(200, 40, 48), width=10)
    words(im, k, 13, 29, "STOP", 7, (24, 24, 24), True, 90)
    return im


def toner(k=9):
    im, d, _ = label(26, 38, (236, 236, 230), k)
    words(im, k, 9, 19, "TONER", 5.4, (30, 30, 30), False, 90)
    d.line((19 * k, 25 * k, 19 * k, 14 * k), fill=(30, 30, 30), width=8)
    d.polygon([(16.6 * k, 16 * k), (21.4 * k, 16 * k), (19 * k, 11 * k)], fill=(30, 30, 30))
    return im


def laser_label(k=9):
    """The caution on the cover of the slot head, page 143 of the binder."""
    im, d, _ = label(96, 72, (232, 186, 44), k)
    d.rectangle((6, 6, im.width - 7, im.height - 7), outline=(24, 24, 24), width=6)
    words(im, k, 48, 11, "CAUTION", 6.4, (20, 20, 20), True)
    rows = (
        "THE SLOT HEAD COVER IS",
        "TO BE REMOVED BY",
        "AUTHORIZED PERSONNEL",
        "ONLY.",
        "REMOVAL OF COVER CAN",
        "ALLOW EXPOSURE TO",
        "LASER RADIATION.",
    )
    for i, s in enumerate(rows):
        words(im, k, 48, 22 + 6.6 * i + (2 if i > 3 else 0), s, 3.3, (20, 20, 20))
    return im


def card(k=6):
    """Cream instruction card on the toner cover: its words cannot be read, so it has none."""
    im, d, _ = label(78, 110, (226, 218, 188), k)
    d.rectangle((4, 4, im.width - 5, im.height - 5), outline=(178, 168, 140), width=2)
    return im


def board(b, back, k=3.4):
    base, copper = (30, 100, 68), (92, 156, 112)
    if back:
        base = mix(base, (0, 0, 0), 0.12)
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng, pins = art.ImageDraw.Draw(im), random.Random("xdv" + str(back)), list(b.pins())
    tracks(d, rng, pins, b.w, b.h, k, base, copper, 330)
    for x, y in pins:
        r = 0.8 * k
        d.ellipse((x * k - r, (b.h - y) * k - r, x * k + r, (b.h - y) * k + r), fill=(200, 202, 194))
    return im.transpose(art.Image.FLIP_LEFT_RIGHT) if back else im


def relay_back(k=2.6):
    """Solder side of the Relay Module, which looks at the visitor: rows of joints and white marks."""
    im, d, _ = label(338, 150, (22, 96, 66), k)
    rng = random.Random("relay")
    for _ in range(90):
        x, y, n = rng.uniform(20, 310), rng.uniform(15, 135), rng.uniform(20, 70)
        d.line([(x * k, y * k), ((x + n) * k, y * k), ((x + n + 8) * k, (y + 8) * k)], fill=(54, 128, 90), width=3)
    for j in range(5):
        for i in range(22):
            x, y = 42 + 12.4 * i, 26 + 24 * j
            for dx in (0, 5):
                d.ellipse(((x + dx - 0.9) * k, (y - 0.9) * k, (x + dx + 0.9) * k, (y + 0.9) * k), fill=(206, 208, 200))
    return im


def pile(w=280, h=120, k=3, seed=5):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), MORE["paperwhite"])
    d, rng = art.ImageDraw.Draw(im), random.Random(seed)
    for y in range(im.height):
        d.line((0, y, im.width, y), fill=mix(MORE["paperwhite"], (160, 156, 146), rng.uniform(0.0, 0.45)), width=1)
    return im


def tray_floor(w, h, k=3):
    """Sheet steel of the receiving tray's floor with its row of holes."""
    im, d, _ = label(w, h, MORE["tray"], k)
    for i in range(6):
        for y in (46, 150):
            x = w * (i + 0.5) / 6
            d.ellipse(((x - 6) * k, (y - 6) * k, (x + 6) * k, (y + 6) * k), fill=(48, 49, 48))
    return im


def fan(k=6):
    """Round mesh of the power supply's fan."""
    im = grille(62, 62, 3.4, 1.25, (70, 76, 84), k)
    return im


def artwork(a, lay):
    b = lay.card()
    pics = {
        "console": console(lay), "meter": meter(), "power": power(), "start": key("START PRINT", 42.4, 40.3), "stopkey": key("STOP PRINT", 42.4, 19.6),
        "xdv": board(b, False), "xdv_b": board(b, True, 2.4), "relay": relay_back(), "lh": lh_top(), "fan": fan(), "stop": stop(), "toner": toner(), "card": card(), "laser": laser_label(),
        "pile": pile(), "floor": tray_floor(380, 236), "vent": grille(260, 180), "copper": winding((176, 96, 50), 5), "fins": fins(5), "ribbon": ribbon(),
    }  # fmt: skip
    pics |= {n: lens(s, c) for n, (_, _, s, c) in lay.LAMPS.items()}
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE).items()}
    from machines.dialogue80.inart import dip_top

    pics |= {f"ic::{n}:chip": dip_top("", n, 7.62, "chip") for n in (14, 16)}
    w = 3072
    at, used = pack(pics, w, 4096)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (70, 70, 68))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p.getpixel((0, 0)), (x - 3, y - 3, x + p.width + 3, y + p.height + 3))
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/xdv_sheet.png")
    art.Image.new("RGB", (16, 16), (255, 255, 255)).save(f"{a}/xdv_paper.png")
    print("[hq] xdv_sheet", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
