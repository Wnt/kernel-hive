"""Pictures for the insides of the IBM z14: the processor drawer from above after IBM's photograph, the rest plain. All drawn here."""

import random

from art import Image

from machines import ibmz14_inpic as inpic
from machines.ibmz14_art import pack
from machines.ibmz14_pic import Pic, look

SIZE = (2560, 4096)
FLAT = {
    "in_pcb": ((14, 84, 56), 0.45, 0.0),
    "in_copper": ((196, 122, 82), 0.32, 0.45),
    "in_black": ((24, 24, 26), 0.5, 0.0),
    "in_black2": ((40, 40, 44), 0.5, 0.0),
    "in_white": ((228, 228, 222), 0.5, 0.0),
    "in_blue": ((92, 142, 222), 0.42, 0.0),
    "in_blue2": ((62, 104, 184), 0.45, 0.0),
    "in_alu": ((206, 208, 208), 0.32, 0.45),
    "in_alu2": ((170, 173, 174), 0.4, 0.45),
    "in_zinc": ((160, 174, 178), 0.42, 0.35),
    "in_bright": "bright",
    "in_tin": ((186, 184, 172), 0.35, 0.3),
    "in_gold": ((196, 166, 92), 0.35, 0.4),
    "in_die": ((176, 128, 82), 0.12, 0.7),
    "in_cap": ((198, 180, 160), 0.5, 0.15),
    "in_hose": ((38, 38, 42), 0.6, 0.0),
    "in_foam": ((44, 43, 50), 0.95, 0.0),
    "in_core": ((74, 76, 82), 0.5, 0.1),
    "in_beige": ((176, 146, 106), 0.5, 0.0),
    "in_yellow": "yellow",
    "in_red": "red",
    "in_olive": ((84, 92, 44), 0.45, 0.0),
    "in_steel": "steel",
    "in_dark": "dark",
}
LID, FLANK, FINS, TOP = (616, 520), (520, 289), (620, 520), (492, 480)


def lid(k):
    p = Pic(*LID, k, "steel")
    rnd = random.Random(3)
    for x in (10, 208, 408, 606):
        for z in (12, 180, 340, 508):
            p.screw(x, z, 2.6, "steel2")
    for i in range(14):
        x = rnd.uniform(40, 560)
        p.disc(x, rnd.uniform(30, 480), 1.5, "steel2")
    return p


def flank(k):
    p = Pic(*FLANK, k, "steel")
    p.box(20, 236, 300, 262, "steel2", 12)
    p.box(24, 240, 296, 258, "steel", 9)
    for x, z in ((60, 60), (200, 150), (330, 60), (420, 230), (470, 120), (480, 30)):
        p.disc(x, z, 7, "steel2", "bright", 1)
    return p


def fins(k):
    """The heat exchanger: fine upright fins between the bends of its pipes."""
    w, h = FINS
    p = Pic(w, h, k, "dark")
    for i in range(int((w - 60) / 3)):
        p.box(30 + i * 3, 10, 31.4 + i * 3, h - 10, "steel2")
    for j in range(12):
        z = 30 + j * 40
        p.box(28, z, w - 28, z + 5, ((150, 96, 66), 0.4, 0.4))
    p.box(0, 0, 30, h, "steel")
    p.box(w - 30, 0, w, h, "steel")
    p.box(0, 0, w, 12, "steel")
    p.box(0, h - 12, w, h, "steel")
    return p


def top(k):
    w, h = TOP
    p = Pic(w, h, k, ((54, 54, 57), 0.5, 0.1))
    p.honey(30, 300, w - 30, 440, 9, 3)
    for x in (12, w - 12):
        for z in (14, h / 2, h - 14):
            p.screw(x, z, 3)
    p.box(160, 60, 330, 170, "white")
    p.bars(170, 140, 320, 160, 9)
    p.print_lines(170, 68, 320, 132, 7)
    return p


def artwork(a):
    made = {
        **inpic.pictures(),
        "lid": lid(1.1),
        "flank": flank(1.1),
        "fins": fins(1.7),
        "top": top(1.1),
    }
    done = sorted(((n, *p.done()) for n, p in made.items()), key=lambda t: -t[1].height)
    w, hh = SIZE
    used, spots = pack([t[1].size for t in done], w)
    if used > hh - 32:
        raise ValueError(f"inside atlas full: {used}")
    hh = -(-(used + 40) // 128) * 128
    sheet, shine, out, flat = Image.new("RGB", (w, hh), (30, 30, 32)), Image.new("RGB", (w, hh), (255, 140, 0)), {}, {}
    for (n, im, sh), (x, y) in zip(done, spots):
        sheet.paste(im, (x, y))
        shine.paste(sh, (x, y))
        out[n] = (x / w, 1 - (y + im.height) / hh, (x + im.width) / w, 1 - y / hh)
    for i, (n, c) in enumerate(FLAT.items()):
        c, r, m = look(c)
        x, y = 4 + 28 * i, hh - 28
        sheet.paste(c, (x, y, x + 24, y + 24))
        shine.paste((255, round(r * 255), round(m * 255)), (x, y, x + 24, y + 24))
        flat[n] = ((x + 12) / w, 1 - (y + 12) / hh)
    print("[hq] ibmz14 inside atlas", w, hh)
    sheet.save(f"{a}/ibmz14_inside.png")
    shine.resize((w // 2, hh // 2), Image.LANCZOS).save(f"{a}/ibmz14_inside_shine.png")
    return {"z14_in": out, "z14_in_flat": flat}
