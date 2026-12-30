"""Printed matter inside the Macintosh 128K on one sheet. Labels are redrawn from video stills; serial numbers are left out."""

import art
from machines.indy.inside_art import galvanised
from machines.lisa import inside_art as li
from machines.mac128k import board_art as board

SIZE = (4096, 2048)
MARKS = (512, 256)
COLOURS = li.COLOURS | {
    "amber": (board.AMBER, 0), "capred": ((186, 40, 44), 0), "capnavy": ((40, 42, 104), 0), "filmred": ((140, 50, 34), 0), "grey": ((128, 128, 128), 0), "pink": ((206, 160, 150), 0),
    "yoke": ((186, 96, 34), 90), "ferrite": ((58, 58, 62), 0), "sleeve": ((22, 22, 24), 0), "orangelead": ((206, 100, 36), 0), "card": ((226, 224, 214), 0), "glass": ((150, 156, 154), 60),
}  # fmt: skip


def tube_label():
    im = art.Image.new("RGB", (760, 400), (232, 226, 206))
    d = art.ImageDraw.Draw(im)
    ink, red = (50, 46, 44), (208, 74, 42)
    f = li._font
    d.text((70, 36), "SAMSUNG", font=f(46), fill=red)
    d.text((70, 88), "ELECTRON DEVICES", font=f(19, False), fill=ink)
    for i in range(5):
        d.ellipse((24 + (i % 2) * 18, 36 + i * 9, 36 + (i % 2) * 18, 48 + i * 9), fill=red)
    d.line((390, 0, 390, 230), fill=ink, width=3)
    d.line((390, 110, 760, 110), fill=ink, width=3)
    d.text((404, 14), "TYPE", font=f(20, False), fill=ink)
    d.text((500, 40), "10ATY4N", font=f(44, False), fill=ink)
    d.text((404, 124), "SER NO.", font=f(20, False), fill=ink)
    d.text((40, 130), "UR", font=f(52), fill=red)
    d.text((230, 130), "SA", font=f(52), fill=red)
    d.text((40, 196), "MADE IN KOREA", font=f(20, False), fill=ink)
    d.rectangle((0, 232, 760, 400), fill=red)
    rows = (
        "WARNING: THIS PICTURE TUBE EMPLOYS INTEGRAL IM-",
        "PLOSION PROTECTION. REPLACE WITH A PICTURE TUBE OF",
        "THE SAME TYPE NUMBER FOR CONTINUED SAFETY.",
    )
    for i, s in enumerate(rows):
        d.text((20, 252 + i * 46), s, font=f(23), fill=(240, 232, 214))
    return im


def high_voltage():
    im = art.Image.new("RGB", (460, 170), (228, 222, 200))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(("WARNING", "HIGH VOLTAGE")):
        d.text((230, 50 + i * 68), s, font=li._font(54), fill=(200, 70, 44), anchor="mm")
    return im


def flyback_label():
    im = art.Image.new("RGB", (260, 100), (214, 208, 184))
    d = art.ImageDraw.Draw(im)
    d.text((130, 38), "157-0026-B", font=li._font(38, False), fill=(60, 56, 50), anchor="mm")
    return im


def drive_label():
    im = art.Image.new("RGB", (420, 130), (28, 28, 30))
    d = art.ImageDraw.Draw(im)
    pale = (214, 214, 208)
    d.text((14, 8), "SONY", font=art.font("Nimbus Roman:bold", 40), fill=pale)
    d.text((170, 14), "MODEL OA-D34V-22", font=li._font(24), fill=pale)
    d.line((0, 52, 420, 52), fill=pale, width=2)
    d.rectangle((14, 60, 220, 88), fill=(196, 190, 170))
    d.text((290, 62), "UR", font=li._font(50), fill=pale)
    d.text((14, 98), "Sony Corporation  Made in Japan", font=li._font(16, False), fill=pale)
    return im


def marks(a):
    at = art.Atlas(*MARKS)
    oval = art.Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(oval)
    d.ellipse((2, 2, 237, 237), fill=(222, 206, 160, 255))
    li.bolt(d, 120, 116, 156)
    out = {"mark_danger": at.add(oval)}
    at.im.save(f"{a}/mac_marks.png")
    return out


def artwork(a):
    galvanised(f"{a}/galv.png")
    at = art.Atlas(*SIZE, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}
    pics = {"logic": board.logic(), "analog": board.analog(), "shield": board.shield(), "logic_under": board.logic_under(), "analog_under": board.analog_under(), "tube_label": tube_label(),
            "drive_label": drive_label(), "high_voltage": high_voltage(), "flyback_label": flyback_label(), "ribbon": li.ribbon()}  # fmt: skip
    for name, v in pics.items():
        pic, metal = v if isinstance(v, tuple) else (v, None)
        out[name] = r = at.add(pic.convert("RGBA"))
        if metal:
            shine.paste(metal, (round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])))
    for name, (c, gloss) in COLOURS.items():
        r = at.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        x, y = round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / SIZE[0], 6 / SIZE[1]
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    at.im.convert("RGB").save(f"{a}/mac_inside.png")
    half = shine.resize((SIZE[0] // 2, SIZE[1] // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/mac_shine.png")
    return {"inside": out | marks(a)}
