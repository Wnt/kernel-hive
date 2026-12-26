"""Printed matter of the Silicon Graphics Indigo2 set. Everything is drawn here; nothing is a photo. `print` is the opaque sheet: the
two labels at the rear, connector faces and the plain colours; `decals` is see-through ink. Serial number, network address, bar codes
and the maker's street address of the photographed machine are left out. Sources: indigo2.sources.md.
"""

import art
import ports as pt
import sgi_art
from machines.dl380g9_art import canvas, done, write
from machines.ibm5160_open_art import pack

SANS, BOLD, NARROW = "Nimbus Sans", "Nimbus Sans:bold", "Nimbus Sans Narrow:bold:oblique"
INK = (32, 31, 36)
CREAM = (222, 208, 176)
SILVER = (214, 212, 206)
SWATCH = {
    "dark": (15, 16, 18), "black": (30, 30, 33), "gold": (190, 156, 86), "rubber": (34, 34, 36), "drive": (36, 41, 48), "drivedoor": (30, 35, 42), "blank": (23, 25, 29),
    "wheel": (176, 178, 170), "cdoff": (44, 47, 46), "pipe": (58, 82, 70), "sled": (222, 186, 32), "fan": (24, 25, 28), "slot": (190, 186, 152), "badgeblue": (62, 40, 140), "badgewhite": (222, 214, 204), "badgeink": (22, 20, 30),
    "tray": (32, 33, 36), "white": (226, 224, 216), "platter": (196, 198, 200), "diskface": (26, 27, 30), "hdoff": (36, 62, 42), "copper": (150, 142, 120),
}  # fmt: skip

# INDIGO and the raised 2 as brushed on the door, outlined from the close photo; x to the right, y down, 0.0506 mm to the unit
LETTERS = (
    ((75, 235), (83, 195), (103, 140), (128, 98), (150, 86), (175, 88), (190, 108), (175, 128), (150, 165), (125, 205), (103, 238), (85, 250)),
    ((267, 238), (290, 200), (310, 155), (325, 118), (340, 100), (365, 103), (385, 125), (410, 160), (432, 185), (455, 200), (468, 165),
     (490, 130), (515, 110), (533, 113), (525, 130), (500, 158), (480, 190), (465, 225), (455, 242), (432, 243), (410, 215), (385, 175),
     (355, 148), (340, 155), (318, 190), (295, 220), (278, 240)),
    ((665, 258), (678, 235), (690, 200), (700, 150), (708, 130), (687, 118), (700, 105), (740, 98), (790, 100), (840, 118), (862, 145),
     (862, 170), (845, 200), (810, 228), (760, 250), (710, 265), (680, 266)),
    ((977, 250), (988, 205), (1005, 165), (1028, 120), (1050, 100), (1075, 97), (1097, 120), (1085, 135), (1060, 165), (1035, 200),
     (1015, 235), (998, 253)),
    ((1378, 125), (1365, 108), (1335, 100), (1300, 108), (1255, 135), (1215, 170), (1190, 205), (1195, 235), (1215, 243), (1245, 235),
     (1290, 205), (1305, 208), (1300, 235), (1275, 275), (1240, 315), (1240, 327), (1260, 322), (1295, 290), (1325, 250), (1345, 222),
     (1362, 198), (1352, 182), (1325, 182), (1285, 195), (1255, 208), (1245, 200), (1250, 185), (1285, 152), (1325, 128), (1350, 118)),
    ((1475, 215), (1485, 180), (1510, 145), (1545, 118), (1580, 105), (1590, 92), (1620, 95), (1650, 115), (1662, 145), (1655, 180),
     (1630, 210), (1590, 235), (1545, 250), (1505, 248), (1482, 235)),
    ((1880, 80), (1895, 65), (1935, 58), (1962, 65), (1965, 85), (1950, 105), (1915, 125), (1885, 140), (1930, 137), (1975, 135),
     (1975, 145), (1930, 152), (1870, 158), (1830, 162), (1828, 148), (1850, 132), (1890, 112), (1918, 95), (1922, 80), (1905, 76)),
)  # fmt: skip
HOLES = (
    ((690, 245), (700, 215), (725, 170), (745, 135), (770, 115), (795, 118), (815, 135), (812, 170), (795, 200), (760, 228), (715, 243)),
    ((1512, 215), (1525, 185), (1550, 150), (1585, 122), (1605, 115), (1622, 135), (1622, 165), (1605, 195), (1575, 220), (1540, 232),
     (1518, 228)),
)  # fmt: skip


def brush(colour, w=1200):
    x0, x1, y0, y1 = 70, 1980, 50, 332
    k = 2 * w / (x1 - x0)
    im = art.Image.new("L", (2 * w, round((y1 - y0) * k)), 0)
    d = art.ImageDraw.Draw(im)
    for polys, c in ((LETTERS, 255), (HOLES, 0)):
        for p in polys:
            q = pt.rounded([((x - x0) * k, (y - y0) * k) for x, y in p], 4 * k, 3)
            d.polygon(q, fill=c)
    im = im.resize((w, im.height // 2), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*colour, 0))
    out.putalpha(im)
    return out


def say(im, s, x, y, mm, text, spec=SANS, col=INK, anchor="mm", squeeze=1.0):
    write(im, text, x * s, y * s, mm * s, col, spec, anchor, squeeze)


def maker():
    """White label under the connectors: 56.4 x 34.1 mm. The street address is left out."""
    im, _, s = canvas(56.4, 34.1, (222, 218, 216), 12)
    cube = sgi_art.cube_flat(round(7.9 * s), INK)
    im.alpha_composite(cube, (round(10.0 * s), round(2.0 * s)))
    word = sgi_art.wordmark("SiliconGraphics", round(4.6 * s), INK)
    word = word.resize((round(28.0 * s), round(word.height * 28.0 * s / word.width)), art.Image.LANCZOS)
    im.alpha_composite(word, (round(18.6 * s), round(3.4 * s)))
    im.alpha_composite(brush(INK, round(42.0 * s)), (round(7.6 * s), round(12.0 * s)))
    say(im, s, 28.4, 23.0, 2.3, "Silicon Graphics Mfg. S.A.", squeeze=1.08)
    say(im, s, 28.4, 28.2, 2.3, "MADE IN SWITZERLAND", squeeze=1.08)
    return done(im)


def model():
    """Type label: 35.1 x 57.1 mm. File numbers of the test houses are left out."""
    im, d, s = canvas(35.1, 57.1, (206, 204, 208), 14)
    say(im, s, 17.3, 3.4, 2.5, "Model No: CMNB007Y66")
    d.line((0, 6.6 * s, 35.1 * s, 6.6 * s), fill=INK, width=round(0.22 * s))
    rows = ("This device complies with FCC Part 15,", "Canada DOC, Japan VCCI and Germany", "BZT radio frequency emissions", "requirements. Refer to User Manual for", "full information.")  # fmt: skip
    for i, t in enumerate(rows):
        say(im, s, 2.2, 10.0 + 2.05 * i, 1.72, t, anchor="lm", squeeze=0.98)
    for x, a, b in ((7.8, "VCCI", "Class 1"), (24.0, "CISPR 22", "Class A")):
        say(im, s, x, 21.6, 2.3, a)
        say(im, s, x, 24.7, 1.8, b)
    w = round(0.6 * s)
    d.arc((2.0 * s, 27.4 * s, 8.0 * s, 33.4 * s), 40, 320, fill=INK, width=w)
    say(im, s, 5.6, 30.4, 3.6, "SA", BOLD, squeeze=0.8)
    d.ellipse((18.8 * s, 27.4 * s, 24.4 * s, 33.0 * s), outline=INK, width=round(0.32 * s))
    say(im, s, 21.6, 30.2, 3.0, "UL", BOLD)
    for i, t in enumerate(("Listed", "ITE")):
        say(im, s, 25.4, 28.2 + 1.9 * i, 1.6, t, anchor="lm")
    d.rounded_rectangle((11.8 * s, 35.4 * s, 23.0 * s, 43.8 * s), 2.2 * s, outline=INK, width=round(0.25 * s))
    d.pieslice((12.2 * s, 38.0 * s, 17.4 * s, 43.5 * s), 0, 290, fill=INK)
    say(im, s, 14.0, 36.8, 1.7, "TUV", BOLD)
    say(im, s, 19.6, 39.4, 6.2, "S", BOLD, squeeze=1.2)
    d.rectangle((2.2 * s, 46.4 * s, 32.4 * s, 51.8 * s), fill=INK)
    return done(im)


def din8():
    return pt.minidin_art(9.6, 8)


def hd26():
    """26-way video socket: three rows."""
    p = [(x * 2.29 + (1.15 if j == 1 else 0) - 9.4, (1 - j) * 1.98, 0.5) for j in range(3) for x in range(9)]
    return pt.face_art(25.0, 8.0, p[:26], bg=(28, 28, 32))


def dense():
    """60-way video socket: three close rows of pale contacts."""
    s = [(x * 1.18 - 11.2, (1 - j) * 1.9, 0.62, 0.9, (150, 146, 132)) for j in range(3) for x in range(20)]
    return pt.face_art(25.0, 8.0, slots=s, bg=(26, 26, 30))


def w3():
    """13W3: ten small ways between one and two coaxial ones."""
    p = [(x * 2.29 - 8.2 + (1.15 if j else 0), 1.4 - 2.8 * j, 0.52) for j in range(2) for x in range(5)]
    return pt.face_art(39.3, 8.7, p, coax=[(-14.8, 0, 2.3), (6.6, 0, 2.3), (13.6, 0, 2.3)], bg=(26, 26, 30))


# --- ink ---------------------------------------------------------------------------------------------------------


def sign(kind, k=18):
    """Black pictograms at the connectors."""
    size = {"one": (5, 5), "two": (5, 5), "keys": (5.6, 2.6), "mouse": (4.2, 6.6), "par": (4.4, 4.2), "net": (15.4, 3.4), "power": (23, 12.6), "scsi": (6.2, 4.6), "screen": (5.4, 4.8)}  # fmt: skip
    im, d, s = canvas(*size.get(kind, (6.4, 4.0)), None, k)
    c, w = (*INK, 255), round(0.2 * s)

    def ln(*p, wide=w):
        d.line([(a * s, b * s) for a, b in p], fill=c, width=wide, joint="curve")

    if kind in ("one", "two"):
        d.ellipse((0.2 * s, 0.2 * s, 4.8 * s, 4.8 * s), outline=c, width=w)
        say(im, s, 2.5, 2.55, 3.7, "1" if kind == "one" else "2")
    elif kind == "keys":
        d.rectangle((0.1 * s, 0.1 * s, 5.5 * s, 2.5 * s), outline=c, width=w)
        for y in (0.8, 1.3, 1.8):
            ln((0.9, y), (4.7, y))
    elif kind == "mouse":
        d.rounded_rectangle((0.2 * s, 1.6 * s, 4.0 * s, 6.4 * s), 1.2 * s, outline=c, width=w)
        ln((0.3, 3.1), (3.9, 3.1))
        ln((1.5, 1.7), (1.5, 3.1))
        ln((2.7, 1.7), (2.7, 3.1))
        ln((2.1, 1.6), (2.2, 0.9), (1.9, 0.6), (2.3, 0.1))
    elif kind == "par":
        d.rectangle((0.1 * s, 0.1 * s, 4.3 * s, 4.1 * s), outline=c, width=w)
        ln((1.1, 0.7), (2.0, 3.4))
        ln((2.5, 0.7), (3.4, 3.4))
    elif kind == "net":
        say(im, s, 0.2, 2.1, 1.75, "NETWORK", "Nimbus Sans:bold:oblique", anchor="lm", squeeze=1.15)
        ln((10.4, 1.7), (15.2, 1.7))
        for x, y0, y1, a in ((11.4, 0.1, 1.0, 1.0), (14.2, 0.1, 1.0, 1.0), (12.8, 2.4, 3.3, 1.7)):
            d.rectangle(((x - 0.5) * s, y0 * s, (x + 0.5) * s, y1 * s), fill=c)
            ln((x, a), (x, 1.7 if a < 1.7 else 2.4))
    elif kind == "power":
        d.rounded_rectangle((5.6 * s, 0.2 * s, 9.6 * s, 3.2 * s), 1.2 * s, outline=c, width=w)
        for x in (6.6, 8.0):
            d.rectangle((x * s, 0.8 * s, (x + 0.6) * s, 1.7 * s), outline=c, width=w)
        d.ellipse((7.2 * s, 2.0 * s, 8.0 * s, 2.7 * s), outline=c, width=w)
        d.pieslice((10.6 * s, 0.4 * s, 14.4 * s, 3.0 * s), -90, 90, outline=c, width=w)
        for y in (0.9, 1.7, 2.5):
            ln((10.8, y), (12.4, y))
        ln((14.4, 1.7), (15.4, 1.2), (16.4, 1.4), (16.8, 3.0))
        for i, t in enumerate(("100-120/200-240V~", "8/4 A", "50/60 Hz")):
            say(im, s, 11.5, 5.8 + 2.6 * i, 2.0, t, squeeze=1.1)
    elif kind == "scsi":
        ln((0.4, 2.3), (2.4, 0.3), (4.4, 2.3), (2.4, 4.3), (0.4, 2.3), (2.4, 0.3))
        ln((2.4, 2.3), (6.0, 2.3))
    elif kind == "screen":
        d.rounded_rectangle((0.2 * s, 0.2 * s, 5.2 * s, 3.8 * s), 0.6 * s, outline=c, width=w)
        d.rounded_rectangle((0.8 * s, 0.7 * s, 4.6 * s, 3.3 * s), 0.4 * s, outline=c, width=w)
        ln((1.2, 4.5), (4.2, 4.5))
    elif kind == "mic":
        d.ellipse((2.4 * s, 0.2 * s, 4.0 * s, 1.9 * s), outline=c, width=w)
        ln((3.2, 1.9), (3.2, 3.6))
        d.arc((1.9 * s, 0.2 * s, 4.5 * s, 2.6 * s), 0, 180, fill=c, width=w)
    elif kind == "phones":
        d.arc((1.6 * s, 0.4 * s, 4.8 * s, 3.6 * s), 170, 370, fill=c, width=w)
        for x in (1.3, 4.3):
            d.rectangle((x * s, 1.9 * s, (x + 0.8) * s, 3.2 * s), fill=c)
    else:  # line in, line out, digital out: waves beside an arrow at a ring
        for r in (0.6, 1.1, 1.6):
            d.arc(((1.6 - r) * s, (2 - r) * s, (1.6 + r) * s, (2 + r) * s), 120, 240, fill=c, width=w)
        a = 1 if kind == "linein" else -1
        ln((2.4, 2.0), (5.8, 2.0))
        x = 4.0 - 0.5 * a
        d.polygon([(x * s, 1.2 * s), (x * s, 2.8 * s), ((x + a) * s, 2.0 * s)], fill=c)
        if kind == "digital":
            d.ellipse((4.9 * s, 1.3 * s, 6.3 * s, 2.7 * s), outline=c, width=w)
    return done(im)


def shade(kind, k=20):
    """Marks moulded into the plastic: a darker line."""
    size = {
        "onoff": (12.6, 5.0),
        "reset": (7.4, 2.0),
        "padlock": (4.2, 6.4),
        "tri": (5, 3),
        "disc": (11.0, 5.0),
        "eject": (3.0, 2.0),
    }[kind]
    im, d, s = canvas(*size, None, k)
    c = (8, 62, 68, 215) if kind not in ("disc", "eject") else (12, 14, 18, 235)
    w = round(0.42 * s)
    if kind == "onoff":
        d.line((1.4 * s, 0.7 * s, 1.4 * s, 4.3 * s), fill=c, width=w)
        d.line((5.2 * s, 0.6 * s, 3.6 * s, 4.4 * s), fill=c, width=w)
        d.arc((7.4 * s, 0.9 * s, 11.2 * s, 4.7 * s), -55, 235, fill=c, width=w)
        d.line((9.3 * s, 0.4 * s, 9.3 * s, 2.5 * s), fill=c, width=w)
    elif kind == "reset":
        d.text((3.7 * s, 1.0 * s), "RESET", font=art.font(BOLD, 1.9 * s), fill=c, anchor="mm")
    elif kind == "padlock":
        d.rounded_rectangle((0.7 * s, 3.0 * s, 3.5 * s, 6.0 * s), 0.8 * s, outline=c, width=w)
        d.arc((1.1 * s, 0.4 * s, 4.0 * s, 4.4 * s), 180, 350, fill=c, width=w)
    elif kind == "tri":
        d.line([(0.4 * s, 2.6 * s), (2.5 * s, 0.5 * s), (4.6 * s, 2.6 * s), (0.4 * s, 2.6 * s), (2.5 * s, 0.5 * s)], fill=c, width=round(0.3 * s), joint="curve")  # fmt: skip
    elif kind == "disc":
        f = art.font(BOLD, 4.4 * s)
        d.text(
            (5.5 * s, 3.2 * s),
            "disc",
            font=f,
            fill=(0, 0, 0, 0),
            stroke_width=round(0.25 * s),
            stroke_fill=c,
            anchor="mm",
        )
        d.text((5.5 * s, 0.7 * s), "COMPACT", font=art.font(BOLD, 1.3 * s), fill=c, anchor="mm")
    else:
        d.polygon([(0.5 * s, 1.1 * s), (1.5 * s, 0.1 * s), (2.5 * s, 1.1 * s)], fill=c)
        d.rectangle((0.5 * s, 1.35 * s, 2.5 * s, 1.75 * s), fill=c)
    return done(im)


def badge(kind, k=22):
    """x and Z of the graphics badge."""
    im, _, s = canvas(9.0, 11.0, None, k)
    if kind == "x":
        say(im, s, 4.5, 4.6, 9.6, "x", BOLD, (226, 220, 212), squeeze=1.0)
    else:
        say(im, s, 4.5, 5.5, 12.0, "Z", "Nimbus Sans Narrow", (20, 18, 28), squeeze=0.86)
    pic = done(im)
    return pic.crop(pic.getbbox())


def cross():
    im, d, s = canvas(3, 3, None, 24)
    c = 1.5 * s
    for a in ((1.35, 0.3), (0.3, 1.35)):
        d.rectangle((c - a[0] * s, c - a[1] * s, c + a[0] * s, c + a[1] * s), fill=(40, 40, 42, 240))
    return done(im)


SIGNS = ("one", "two", "keys", "mouse", "par", "net", "power", "scsi", "screen", "mic", "linein", "lineout", "phones", "digital")  # fmt: skip


def artwork(a):
    da, sheet, out = art.Atlas(2048, 1024, pad=6), {}, {}

    def put(n, pic):
        out[n] = (da.add(pic), pic.width / pic.height)

    for n, c in SWATCH.items():
        sheet["sw_" + n] = art.Image.new("RGB", (18, 18), c)
    sheet |= {
        "maker": maker(),
        "model": model(),
        "d15": pt.face_art(25.6, 8.7, pt.rows(15), bg=(24, 24, 27)),
        "d25": pt.face_art(39.3, 8.7, pt.rows(25), bg=(24, 24, 27)),
        "din8": din8(),
        "din6": pt.minidin_art(9.6, 6),
        "stereo": pt.minidin_art(9.6, 6),
        "hd26": hd26(),
        "dense": dense(),
        "w3": w3(),
        "scsi50": pt.scsi50_art(),
    }
    pa = art.Image.new("RGB", (2048, 1024), (120, 122, 122))
    for n, (x, y) in pack(sheet, *pa.size)[0].items():
        pic = sheet[n]
        pa.paste(pic.convert("RGB"), (x, y))
        w, h = pa.size
        out[n] = ((x / w, 1 - (y + pic.height) / h, (x + pic.width) / w, 1 - y / h), pic.width / pic.height)
    pa.save(f"{a}/ind_print.png")
    put("indigo", brush(CREAM, 1300))
    word = sgi_art.wordmark("SiliconGraphics", 110, SILVER)
    put("word", word)
    put("wordlow", sgi_art.wordmark("SiliconGraphics", 110, (44, 46, 46)))
    for n in SIGNS:
        put("s_" + n, sign(n))
    for n in ("onoff", "reset", "padlock", "tri", "disc", "eject"):
        put("m_" + n, shade(n))
    put("bx", badge("x"))
    put("bz", badge("z"))
    put("cross", cross())
    da.im.save(f"{a}/ind_decals.png")
    out["swatch"] = {n: tuple((out["sw_" + n][0][i] + out["sw_" + n][0][i + 2]) / 2 for i in (0, 1)) for n in SWATCH}
    out["sgi"] = sgi_art.artwork(a)
    return out
