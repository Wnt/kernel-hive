"""Printed matter of the SGI O2. Sources in sources.md; letter shapes in marks.py."""

import math

import art
import keyboard as kb
import ports
from sgi_art import TOPCUT, cube_flat, rear_icon, specks, wordmark

from machines.o2 import keys as o2_keys, marks as o2_marks, under as o2_under

# plain colours that share one sheet: colour, roughness, metalness
SWATCH = {
    "blk": ((40, 40, 43), 0.55, 0), "blk2": ((23, 23, 25), 0.6, 0), "void": ((8, 8, 9), 0.9, 0), "zinc": ((198, 197, 190), 0.38, 0.6),
    "steel": ((196, 194, 188), 0.28, 0.95), "gold": ((206, 170, 88), 0.32, 0.9), "pale": ((205, 208, 212), 0.45, 0),
    "bead": ((132, 146, 158), 0.45, 0), "yellow": ((222, 186, 40), 0.45, 0), "white": ((228, 228, 224), 0.45, 0),
    "red": ((168, 34, 34), 0.45, 0), "lockpl": ((150, 156, 154), 0.45, 0.2), "lens": ((52, 56, 44), 0.2, 0), "kwell": ((62, 62, 64), 0.6, 0),
    "dark": ((26, 26, 28), 0.6, 0), "black": ((16, 16, 17), 0.6, 0), "bridge": ((190, 188, 180), 0.3, 0.9), "cool": ((92, 94, 92), 0.5, 0.6),
    "tray": ((222, 214, 198), 0.5, 0),
}  # fmt: skip
MM = 25


def polygons(loops, box, ink, ss=2):
    """Traced outlines (1/25 mm) as a picture of `box`; a loop that turns the other way is a hole."""
    x0, y0, x1, y1 = box
    im = art.Image.new("L", ((x1 - x0) * ss * 2, (y1 - y0) * ss * 2), 0)
    d = art.ImageDraw.Draw(im)

    def area(c):
        return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, [*c[1:], c[0]], strict=True))

    loops = sorted(loops, key=lambda c: -abs(area(c)))
    way = area(loops[0]) > 0
    for c in loops:
        d.polygon([((x - x0) * ss * 2, (y - y0) * ss * 2) for x, y in c], fill=255 if (area(c) > 0) == way else 0)
    out = art.Image.new("RGBA", ((x1 - x0) * ss, (y1 - y0) * ss), (*ink, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


def badge():
    """The O2 badge: near-black oval behind the traced mark."""
    box = (268, 145, 1112, 610)
    mark = polygons(o2_marks.O2, box, (236, 238, 238))
    w, h = mark.size
    oval = art.Image.new("L", (w, h), 0)
    d = art.ImageDraw.Draw(oval)
    pts = []
    for i in range(120):
        a = 2 * math.pi * i / 120
        x, y, t = 410 * math.cos(a), 208 * math.sin(a), math.radians(6)
        pts.append((w / 2 + 2 * (x * math.cos(t) - y * math.sin(t)), h / 2 + 2 * (x * math.sin(t) + y * math.cos(t))))
    d.polygon(pts, fill=255)
    im = art.Image.new("RGBA", (w, h), (17, 17, 18, 0))
    im.putalpha(oval)
    im.alpha_composite(mark)
    return im


def lines(rows, spec, px, ink, lead=1.2):
    pics = [art.text(r, spec, px, ink, 3) for r in rows]
    w = max(p.width for p in pics)
    im = art.Image.new("RGBA", (w, round(px * lead * len(rows)) + 8), (*ink, 0))
    for i, p in enumerate(pics):
        im.alpha_composite(p, ((w - p.width) // 2, round(i * px * lead)))
    return im


def pressed(im, ink):
    """Take an icon's shape in the tone a pressed sign has on its panel."""
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im.getchannel("A"))
    return out


def sunk(im, d=2):
    """A sign pressed into the blue skin: the wall under the light goes dark, the wall that faces it is lit, the floor keeps the colour."""
    from PIL import ImageChops as chops  # the drawings are made outside Blender

    a = im.getchannel("A")
    up, down = chops.offset(a, d, d), chops.offset(a, -d, -d)
    dark, light = chops.subtract(a, up), chops.subtract(a, down)
    out = art.Image.new("RGBA", im.size, (20, 34, 52, 0))
    out.paste((104, 134, 164, 255), (0, 0), light)
    out.paste((14, 26, 42, 255), (0, 0), dark)
    out.putalpha(chops.add(chops.add(dark, light), a.point(lambda v: v * 110 // 255)))
    return out


def av_sign(kind, ink):
    """Signs pressed under the side sockets: S-video plug, camera, (L), (R), microphone, headphones."""
    n = 256
    im = art.Image.new("RGBA", (n, n), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    f, w = (*ink, 255), 13
    if kind in "LR":
        d.text((n / 2, n / 2), f"{kind}", font=art.font("Nimbus Sans", 120), fill=f, anchor="mm")
        for i in range(3):
            q = 74 + 24 * i
            for a in (-42, 138):
                d.arc((n / 2 - q, n / 2 - q, n / 2 + q, n / 2 + q), a, a + 84, fill=f, width=w - 3)
    elif kind in ("svid", "cam"):
        d.ellipse((38, 22, 122, 106), outline=f, width=w)
        d.ellipse((134, 22, 218, 106), outline=f, width=w)
        d.rounded_rectangle((54, 96, 202, 196), 12, outline=f, width=w)
        d.line((40, 232, 216, 232), fill=f, width=w)
        if kind == "svid":
            for x, y in ((104, 128), (152, 128), (104, 166), (152, 166)):
                d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=f)
        else:
            d.ellipse((120, 138, 136, 154), fill=f)
    return im.resize((96, 96), art.Image.LANCZOS)


def keyplate():
    """The pale plate over the number pad: Silicon [cube] Graphics and three lock signs."""
    k, w, h = 16, 75, 20
    ink = (50, 54, 62)
    im = art.Image.new("RGBA", (w * k, h * k), (205, 210, 218, 255))
    y = round(7.4 * k)
    a, b, c = wordmark("Silicon", 74, ink, "Bold", 0.05), cube_flat(round(9.4 * k), ink), wordmark("Graphics", 74, ink, "Bold", 0.05)
    mid = round(37.6 * k)
    im.alpha_composite(b, (mid - b.width // 2, y - b.height // 2))
    im.alpha_composite(a, (mid - b.width // 2 - a.width - 12, y - a.height // 2))
    im.alpha_composite(c, (mid + b.width // 2 + 12, y - c.height // 2))
    d = art.ImageDraw.Draw(im)
    for x, s in ((14.3, "1"), (38.8, "A"), (62, "↓")):
        x, y = x * k, 16.1 * k
        if s == "↓":
            d.line((x - 12, y - 14, x - 12, y + 12), fill=ink, width=5)
            d.line((x - 22, y + 2, x - 12, y + 13, x - 2, y + 2), fill=ink, width=5)
        else:
            d.text((x - 12, y), s, font=art.font("Nimbus Sans:bold", 34), fill=ink, anchor="mm")
        d.rectangle((x + 8, y - 4, x + 32, y + 14), fill=ink)
        d.arc((x + 11, y - 17, x + 29, y + 7), 180, 360, fill=ink, width=5)
    return im


def barcode():
    """Label under the bays. The number under the bars is left out."""
    im = art.Image.new("RGBA", (910, 176), (226, 228, 226, 255))
    d = art.ImageDraw.Draw(im)
    x = 260
    while x < 690:
        w = 4 + (x * 7919) % 9
        d.rectangle((x, 36, x + w, 112), fill=(40, 40, 44, 255))
        x += w + 5 + (x * 104729) % 8
    return im


def adapter():
    """Bracket of the flat panel adapter: 66.7 x 12.5 mm, read with the module on its side."""
    k = 16
    im = art.Image.new("RGBA", (round(66.7 * k), round(12.5 * k)), (176, 178, 184, 255))
    d = art.ImageDraw.Draw(im)
    ink = (34, 34, 40)
    for i, s in enumerate(("Flat Panel", "Monitor")):
        d.text((12.0 * k, (2.1 + 2.6 * i) * k), s, font=art.font("Nimbus Sans", 45), fill=ink, anchor="mm")
    d.rounded_rectangle((9.0 * k, 6.6 * k, 15.0 * k, 10.0 * k), 8, outline=ink, width=7)
    d.line((12 * k, 10.0 * k, 12 * k, 11.0 * k), fill=ink, width=14)
    d.line((10.2 * k, 11.1 * k, 13.8 * k, 11.1 * k), fill=ink, width=7)
    return im


def hd(n, pitch, w, h, gap):
    """Ribbon-type high-density socket: a tongue with contacts above and below."""
    s = [(0, 0, w - 1.2, gap - 0.7, (34, 34, 36))]
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        s += [(x, z, pitch * 0.4, 0.8, (104, 102, 98)) for z in (gap / 2, -gap / 2)]
    return ports.face_art(w, h, slots=s, bg=(12, 12, 13))


def vga():
    x3 = [(i - 2) * 2.29 for i in range(5)]
    return ports.face_art(17.3, 8.7, [(x + d, z, 0.62) for z, d in ((1.98, 0.35), (0, -0.8), (-1.98, 0.35)) for x in x3], bg=(104, 104, 108))


def artwork(a):
    at = art.Atlas(2048, 1536)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    white = (232, 235, 235)
    put("word", polygons(o2_marks.WORD, (60, 650, 1310, 840), white, 1))
    put("badge", badge().resize((844, 465), art.Image.LANCZOS))
    blk, blue = (84, 84, 88), (66, 112, 150)
    for k in "screen mouse keys 1 2 net par scsi cam phones mic".split():
        put("r_" + k, pressed(rear_icon(k), blk))
    disk = art.Image.new("RGBA", (128, 128), (*blk, 0))
    art.ImageDraw.Draw(disk).rounded_rectangle((8, 34, 120, 94), 10, outline=(*blk, 255), width=8)
    put("r_disk", disk)
    for k in ("svid", "cam", "L", "R"):
        put("s_" + k, sunk(av_sign(k, blue)))
    for k in ("phones", "mic"):
        put("s_" + k, sunk(rear_icon(k).resize((96, 96), art.Image.LANCZOS)))
    for k in ("in", "out"):
        put("s_" + k, sunk(lines((k.upper(),), "Nimbus Sans", 60, blue)))
    rate = lines(("100-240V~", "2.5A-1.0A", "50/60 Hz", "245W"), "Nimbus Sans", 40, blue, 1.25)
    box = art.Image.new("RGBA", (380, 234), (*blue, 0))
    art.ImageDraw.Draw(box).rounded_rectangle((3, 3, 376, 230), 16, outline=(*blue, 255), width=4)
    box.alpha_composite(rate, ((380 - rate.width) // 2, 18))
    put("rate", sunk(box))
    power = art.Image.new("RGBA", (96, 96), (*blue, 0))
    d = art.ImageDraw.Draw(power)
    d.ellipse((8, 8, 88, 88), outline=(*blue, 255), width=6)
    d.line((48, 26, 48, 68), fill=(*blue, 255), width=8)
    put("power", sunk(power))
    for s, y in (("up", 1), ("down", -1)):
        im = art.Image.new("RGBA", (96, 96), (*blue, 0))
        art.ImageDraw.Draw(im).polygon([(48, 48 - 32 * y), (16, 48 + 26 * y), (80, 48 + 26 * y)], outline=(*blue, 255), width=6)
        put(s, sunk(im))
    cross = art.Image.new("RGBA", (64, 64), (12, 12, 13, 0))
    d = art.ImageDraw.Draw(cross)
    d.rectangle((26, 6, 38, 58), fill=(12, 12, 13, 255))
    d.rectangle((6, 26, 58, 38), fill=(12, 12, 13, 255))
    put("cross", cross)
    for n, pic in o2_under.artwork(polygons).items():
        put(n, pic)
    at.im.save(f"{a}/o2_decals.png")

    sheet = art.Atlas(2048, 1024, (24, 24, 26, 255))
    shine = art.Image.new("RGB", (2048, 1024), (0, 140, 0))

    def solid(name, pic, rough=0.5, metal=0.0):
        r = sheet.add(pic)
        x, y = round(r[0] * 2048), round((1 - r[3]) * 1024)
        shine.paste((0, round(rough * 255), round(metal * 255)), (x - 2, y - 2, x + pic.width + 2, y + pic.height + 2))
        out[name] = (r, pic.width / pic.height)

    out["swatch"] = {}
    for n, (c, rough, metal) in SWATCH.items():
        solid(n, art.Image.new("RGB", (16, 16), c), rough, metal)
        r = out.pop(n)[0]
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    solid("hd68", hd(34, 1.27, 46.6, 5.6, 3.0))
    solid("mdr36", hd(18, 1.27, 25.6, 5.4, 2.8))
    solid("cam68", hd(34, 0.8, 28.8, 4.6, 2.2))
    solid("vga15", vga())
    holes = [(-1.3, 2.7), (1.3, 2.7), (-3.1, 0.3), (3.1, 0.3), (-2.2, -2.4), (2.2, -2.4)]
    solid("minidin", ports.face_art(9.6, 9.6, [(x, z, 0.62) for x, z in holes], [(0, -0.6, 1.7, 2.6, (6, 6, 7))], bg=(74, 74, 78)))
    solid("svideo", ports.face_art(9.6, 9.6, [(-1.7, 1.6, 0.5), (1.7, 1.6, 0.5), (-2.1, -0.9, 0.5), (2.1, -0.9, 0.5)], [(0, -3.0, 2.0, 1.0, (6, 6, 7))]))
    solid("adapter", adapter(), 0.45, 0.2)
    solid("barcode", barcode(), 0.5)
    solid("keyplate", keyplate(), 0.4)
    sheet.im.convert("RGB").save(f"{a}/o2_sheet.png")
    shine.resize((1024, 512), art.Image.BOX).save(f"{a}/o2_sheet_shine.png")  # o2_shine.png belongs to the insides
    specks(f"{a}/speck_gran.png", (226, 226, 226), [(96, 104, 128), (120, 118, 116), (80, 84, 110)],
           [(255, 255, 255), (250, 250, 240)], seed=9)  # fmt: skip
    out["keys"] = kb.legends(o2_keys.layout(), f"{a}/o2_keys.png", (40, 42, 48), "Helvetica Neue:style=Medium", TOPCUT)
    return out
