"""Labels and prints on the metal parts inside the Apple IIGS (Pillow only), set anew from the wording in the photos.

Front of the power supply: `O/muu-sisalta-3` and `O/muu-sisalta-korttipaikat-1`; warning: E/237244553776 photo 08. No serial
numbers. The maker's name is in Cochin: Apple's own narrow Garamond is not at hand.
"""

import math
import random

import art
from apple_art import apple_mask
from machines.ibm5160_open_art import words

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

VIOLET, GREEN, ORANGE = (138, 40, 152), (60, 176, 74), (232, 112, 30)


def caution(w=117.0, h=60.0, k=8):
    """Warning on the lid of the supply: red on white; long side along the machine."""
    red, thin, paper = (214, 58, 62), (206, 128, 84), (238, 238, 236)
    im = Image.new("RGB", (round(w * k), round(h * k)), paper)
    d = ImageDraw.Draw(im)
    n = round(11.4 * k)
    im.paste(red, (round(11.8 * k), round(8 * k)), apple_mask(n))
    d.polygon(
        [
            (x * k, y * k)
            for x, y in (
                (14.4, 28),
                (20.6, 28),
                (20.6, 42.5),
                (26, 38.2),
                (29.6, 41.4),
                (17.5, 51.6),
                (5.4, 41.4),
                (9, 38.2),
                (14.4, 42.5),
            )
        ],
        fill=red,
    )
    d.rectangle((41 * k, 6.5 * k, 108 * k, 16.4 * k), outline=thin, width=3)
    d.text((74.5 * k, 11.4 * k), "CAUTION - WARNING", font=art.font("Nimbus Sans", 6.2 * k), fill=red, anchor="mm")
    for x, s in ((62, "\u26a1"), (87.5, "!")):
        d.polygon([(x * k, 19.4 * k), ((x + 5) * k, 28 * k), ((x - 5) * k, 28 * k)], fill=red)
        if s == "!":
            d.text((x * k, 24.9 * k), s, font=art.font("Nimbus Sans:bold", 6 * k), fill=paper, anchor="mm")
        else:
            d.line(
                [(q * k + x * k, y * k) for q, y in ((0.7, 21.8), (-0.8, 24.4), (0.8, 24.2), (-0.4, 27.2))],
                fill=paper,
                width=6,
            )
    text = ("Under no circumstances is this case to be opened. This power supply is not user", "serviceable. There are dangerous high voltages inside the power supply case. In",
            "the event of difficulty, notify Apple Computer, Inc. or your dealer for prompt", "service.", "", "Always turn the power off and wait for 10 seconds before removing or installing",
            "peripheral interface cards in the peripheral I/O slots. Failure to do so will result in", "damage to the Apple\u00ae IIGS and the interface card, and will void your warranty.")  # fmt: skip
    for i, s in enumerate(text):
        d.text((41.5 * k, (31 + 2.9 * i) * k), s, font=art.font("Nimbus Sans:italic", 2.05 * k), fill=thin)
    return im


def rating(w=36.0, h=56.0, k=8):
    """Rating plate under the supply."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (232, 232, 226))
    d = ImageDraw.Draw(im)
    ink, faint = (56, 56, 58), (176, 178, 176)
    d.line((0, 9 * k, w * k, 9 * k), fill=ink, width=2)
    rng = random.Random(699)
    for i in range(18):  # the small print cannot be read in any photo: grey lines
        y = 11.5 + 1.9 * i
        d.rectangle((3 * k, y * k, (3 + rng.uniform(9, 26)) * k, (y + 0.7) * k), fill=faint)
    d.rectangle((3 * k, 45 * k, 13 * k, 49 * k), outline=(190, 40, 40), width=3)
    d.text((8 * k, 47 * k), "ASTEC", font=art.font("Nimbus Sans:bold", 2.3 * k), fill=(190, 40, 40), anchor="mm")
    d.text((26 * k, 49 * k), "RU", font=art.font("Nimbus Sans:bold", 7 * k), fill=ink, anchor="mm")
    d.ellipse((16 * k, 45 * k, 21 * k, 50 * k), outline=ink, width=3)
    return im


def model_label(w=54.8, h=25.7, k=8):
    """White label on the front of the supply. The bars are invented and the serial number under them is left out."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (238, 238, 234))
    d = ImageDraw.Draw(im)
    ink = (52, 52, 56)
    t = art.text("MODEL NO.699-0126", "Courier New:bold", 4.0 * k * 1.37, ink, 1)
    t = t.resize((round(43 * k), t.height), Image.LANCZOS)
    im.paste(t, (round((w * k - t.width) / 2), round(4.6 * k - t.height / 2)), t)
    rng = random.Random(126)
    x = 8.0
    while x < 47.5:
        wide = rng.choice((0.45, 0.45, 1.1))
        d.rectangle((x * k, 9.4 * k, (x + wide) * k, 18.6 * k), fill=ink)
        x += wide + rng.choice((0.5, 0.5, 1.1))
    return im


def ink(a):
    """Sheet of prints that lie straight on metal: {name: rect}, and its file. Black print, clear ground."""
    im = Image.new("RGBA", (1024, 256), (60, 60, 62, 0))
    rects = {}

    def put(name, pic, y):
        im.paste(pic, (4, y), pic)
        rects[name] = (4 / 1024, 1 - (y + pic.height) / 256, (4 + pic.width) / 1024, 1 - y / 256)

    k = 12  # maker's name: the apple and a narrow old-face line, 56 mm wide in all
    black = (44, 44, 48)
    name = Image.new("RGBA", (round(56 * k), round(8 * k)), (*black, 0))
    apple = apple_mask(round(6.2 * k))
    name.paste(Image.new("RGBA", apple.size, (*black, 255)), (0, round(0.4 * k)), apple)
    t = art.text("Apple Computer, Inc.", "Cochin:bold", 6.0 * k * 1.37, black, 1)
    t = t.resize((round(46.2 * k), t.height), Image.LANCZOS)
    name.paste(t, (round(9.4 * k), round(4.4 * k - t.height / 2)), t)
    put("maker", name, 4)
    grey = (122, 122, 118)  # raised letters of the rear strip
    band = Image.new("RGBA", (round(30 * k), round(6 * k)), (*grey, 0))
    for i, s in enumerate(("MADE IN", "SINGAPORE")):
        t = art.text(s, "Nimbus Sans", 2.0 * k * 1.37, grey, 1)
        band.paste(t, (round(15 * k - t.width / 2), round((1.6 + 2.8 * i) * k - t.height / 2)), t)
    put("strip", band.rotate(180), 120)
    im.save(f"{a}/iigs_ink.png")
    return rects


def battery(k=14):
    """Unrolled sleeve of the clock battery: violet with an orange and a green band."""
    w, h = 25.0, 14.4 * math.pi / 2
    im = Image.new("RGB", (round(w * k), round(h * k)), VIOLET)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 3.2 * k, h * k), fill=GREEN)
    d.rectangle((21.5 * k, 0, w * k, h * k), fill=ORANGE)
    for y in (0.25, 0.75):
        d.text(
            (12.4 * k, h * k * y - 1.5 * k),
            "TADIRAN",
            font=art.font("Nimbus Sans:bold", 3.0 * k),
            fill=(236, 226, 236),
            anchor="mm",
        )
        d.text(
            (12.4 * k, h * k * y + 1.6 * k),
            "LITHIUM 3.6V TL-5101",
            font=art.font("Nimbus Sans", 1.6 * k),
            fill=(236, 226, 236),
            anchor="mm",
        )
    return im


def magnet(k=10, r=11.5):
    im = Image.new("RGB", (round(2 * r * k),) * 2, (196, 192, 178))
    for i, s in enumerate(("KTC", "A0201", "8\u03a9 0.25W", "TAIWAN")):
        words(im, k, 2 * r, r, r + 5.4 - 3.6 * i, s, 2.4, (64, 58, 50))
    return im
