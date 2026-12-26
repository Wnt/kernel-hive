"""Printed matter of the first ProLiant DL380. Everything is drawn; nothing is a photo. `decals` is see-through ink, `print` the
opaque sheet: labels, connector faces and the plain colours (dl380g9_kit.paint). Sources: proliant380.sources.md.
"""

import art
import ports as pt

from machines import deskproen_art as dp
from machines import set_es40_art as desk_art
from machines.dl380g9_art import canvas, done, write

RED, GREY = (200, 44, 52), (132, 134, 138)
SANS, SANSB = "Nimbus Sans", "Nimbus Sans:bold"
SWATCH = {
    "burgundy": (112, 32, 62), "tab": (84, 28, 42), "field": (150, 156, 163), "well": (24, 25, 30), "spring": (150, 148, 136), "lampoff": (52, 70, 54),
    "diskoff": (46, 49, 57), "supplyoff": (30, 66, 44), "button": (96, 104, 124), "rim": (72, 80, 98), "teal": (118, 190, 176), "mint": (116, 176, 108),
    "purple": (112, 92, 156), "blue": (40, 78, 164), "wine": (134, 40, 82), "sea": (38, 142, 138), "ivory": (226, 214, 186), "blade": (34, 34, 38),
    "shadow": (12, 12, 13), "cdlamp": (74, 92, 66), "inset": (196, 193, 184),
}  # fmt: skip

# PROLIANT: slanted thin capitals after the wordmark of a DL580 (Wikimedia Commons IMG 3487), as strokes on a grid 10 high.
LETTERS = {
    "P": (7.4, [[(0, 0), (0, 10), (5.4, 10), (6.8, 8.8), (6.8, 5.6), (5.4, 4.4), (0, 4.4)]]),
    "R": (7.6, [[(0, 0), (0, 10), (5.4, 10), (6.8, 8.8), (6.8, 5.8), (5.4, 4.6), (0, 4.6)], [(4.2, 4.6), (6.8, 0)]]),
    "O": (8.0, [[(1.4, 0), (0, 1.4), (0, 8.6), (1.4, 10), (5.8, 10), (7.2, 8.6), (7.2, 1.4), (5.8, 0), (1.4, 0)]]),
    "L": (6.2, [[(0, 10), (0, 0), (5.6, 0)]]),
    "I": (1.6, [[(0, 0), (0, 10)]]),
    "A": (8.4, [[(0, 0), (3.8, 10), (7.6, 0)], [(1.3, 3.3), (6.3, 3.3)]]),
    "N": (7.8, [[(0, 0), (0, 10), (6.8, 0), (6.8, 10)]]),
    "T": (6.8, [[(0, 10), (6.4, 10)], [(3.2, 10), (3.2, 0)]]),
}


def proliant(k=16, ss=3, slant=0.24, stroke=1.35, gap=1.5):
    wide = sum(LETTERS[c][0] + gap for c in "PROLIANT") + 10 * slant + stroke
    im = art.Image.new("L", (round(wide * k * ss), round((10 + stroke) * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    x, w = stroke / 2, round(stroke * k * ss)
    for c in "PROLIANT":
        for line in LETTERS[c][1]:
            pts = [((x + u + v * slant) * k * ss, (10 + stroke / 2 - v) * k * ss) for u, v in line]
            d.line(pts, fill=255, width=w, joint="curve")
            for a, b in (pts[0], pts[-1]):
                d.ellipse((a - w / 2, b - w / 2, a + w / 2, b + w / 2), fill=255)
        x += LETTERS[c][0] + gap
    return dp.tinted(im.resize((im.width // ss, im.height // ss), art.Image.LANCZOS), GREY)


def drive_label():
    """Front field of an 18.2 GB Wide Ultra2 drive: pale field, blue line, white print on black. 30.9 x 21.9 mm."""
    im, d, s = canvas(30.9, 21.9, (22, 24, 31))
    d.rectangle((1.0 * s, 1.0 * s, 29.9 * s, 11.8 * s), fill=(150, 156, 163))
    d.rectangle((1.0 * s, 11.8 * s, 29.9 * s, 12.7 * s), fill=(58, 88, 190))
    im = done(im)
    k = im.width / 30.9
    write(im, "18.2-GB", 16.2 * k, 15.5 * k, round(4.3 * k), (196, 199, 208), SANS)
    write(im, "ULTRA2 SCSI", 16.2 * k, 19.2 * k, round(2.6 * k), (196, 199, 208), SANS)
    return im


def warning():
    """Yellow label on the drive's middle block: two triangles, an exclamation mark and hot-surface waves. 22 x 10 mm."""
    im, d, s = canvas(22, 10, (238, 206, 40))
    ink = (24, 24, 26)
    for x in (6.0, 15.2):
        d.line(
            [
                (x * s, 1.5 * s),
                ((x + 4.2) * s, 8.4 * s),
                ((x - 4.2) * s, 8.4 * s),
                (x * s, 1.5 * s),
                ((x + 0.2) * s, 1.8 * s),
            ],
            fill=ink,
            width=round(0.45 * s),
            joint="curve",
        )
    d.polygon([(5.6 * s, 3.8 * s), (6.4 * s, 3.8 * s), (6.15 * s, 6.3 * s), (5.85 * s, 6.3 * s)], fill=ink)
    d.ellipse((5.6 * s, 6.8 * s, 6.4 * s, 7.6 * s), fill=ink)
    for i in (-1.3, 0, 1.3):
        x = 15.2 + i
        d.line(
            [(x * s, 7.4 * s), ((x - 0.35) * s, 6.7 * s), ((x + 0.35) * s, 5.7 * s), (x * s, 5.0 * s)],
            fill=ink,
            width=round(0.35 * s),
            joint="curve",
        )
    return done(im)


def lever():
    """Print along the supply's lever, 57 x 11.6 mm, read from its photo. White on burgundy."""
    im = done(canvas(57, 11.6, SWATCH["burgundy"], 16)[0])
    k = im.width / 57
    for y, h, t in (
        (2.6, 2.6, "INPUT: 100-240V~ / 50-60 Hz; 4.6A"),
        (6.0, 2.0, "CONNECT ONLY TO GROUNDED OUTLET"),
        (9.0, 1.75, "APPARATEN SKALL ANSLUTAS TILL JORDAT NÄTUTTAG"),
    ):
        write(im, t, 28.5 * k, y * k, round(h * k), (222, 200, 208), SANSB, squeeze=0.93)
    return im


def spring():
    """Row of contact springs behind the drive's front. 83 x 5.2 mm."""
    im, d, s = canvas(83, 5.2, (30, 30, 33), 10)
    for i in range(13):
        x = 3.2 + i * 6.4
        for a, b, c in ((0, 1.2, (126, 122, 108)), (1.2, 2.5, (196, 191, 172)), (2.5, 5.2, (158, 153, 136))):
            d.rectangle(((x - 2.1) * s, a * s, (x + 2.1) * s, b * s), fill=c)
    return done(im)


def vents(cols=17, rows=12, p=3.6, r=1.15):
    """Holes in the side of the lid, dark on clear."""
    im, d, s = canvas(cols * p, rows * p, k=10)
    for i in range(cols):
        for j in range(rows):
            x, y = (i + 0.5) * p * s, (j + 0.5) * p * s
            d.ellipse((x - r * s, y - r * s, x + r * s, y + r * s), fill=(22, 24, 25, 255))
    return done(im)


def scsi68():
    """Face of the 68-way high-density socket: two rows of 34. 46.4 x 4.2 mm."""
    x = [(i - 16.5) * 1.27 for i in range(34)]
    return pt.face_art(
        46.4, 4.2, (), [(q, z, 0.55, 0.55, (188, 176, 140)) for q in x for z in (0.95, -0.95)], bg=(20, 20, 22)
    )


def art_set(a):
    out = {"desk": desk_art.art_set(a)}
    at, dt = art.Atlas(2048, 1024, bg=(120, 122, 122, 255), pad=6), art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    for n, c in SWATCH.items():
        put("sw_" + n, art.Image.new("RGB", (18, 18), c))
    put("drivelabel", drive_label())
    put("warning", warning())
    put("lever", lever())
    put("spring", spring())
    put("scsi68", scsi68())
    put("vga", dp.hd15())
    put("par", pt.face_art(39.3, 8.7, pt.rows(25), bg=SWATCH["wine"]))
    put("minidin", pt.minidin_art(9.6, 6))
    at.im.convert("RGB").save(f"{a}/pl_print.png")
    put("compaq", dp.tinted(dp.logo_mask(900), RED), dt)
    put("proliant", proliant(), dt)
    put("emboss", dp.embossed(dp.logo_mask(420), 3, (78, 82, 98), (4, 4, 6), (30, 32, 42, 0.9)), dt)
    put("vents", vents(), dt)
    put("cross", dp.cross(), dt)
    dt.im.save(f"{a}/pl_decals.png")
    return out
