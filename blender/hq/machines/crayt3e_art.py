"""Artwork of the Cray T3E, all drawn here: name plate, switch plate, breakers, module edges and plain colours."""

import art
from art import Image, ImageDraw

# colour, roughness, metalness of the parts behind the doors
FLAT = {
    "t3_metal": ("#9a9b97", 0.45, 0.5), "t3_plate": ("#b3b4ae", 0.42, 0.35), "t3_gap": ("#101211", 0.7, 0.0), "t3_grille": ("#4a4238", 0.6, 0.3),
    "t3_black": ("#1b1c1d", 0.5, 0.0), "t3_chrome": ("#c6c7c4", 0.22, 0.85), "t3_redhose": ("#a5202e", 0.42, 0.0), "t3_bluehose": ("#1f7f96", 0.42, 0.0),
    "t3_redsheet": ("#8d1520", 0.4, 0.0), "t3_bluesheet": ("#1f4f86", 0.4, 0.0), "t3_board": ("#4c5a44", 0.55, 0.0), "t3_button": ("#c9c8c0", 0.45, 0.0),
    "t3_stop": ("#c03a34", 0.45, 0.0), "t3_frame": ("#d3b65c", 0.45, 0.2), "t3_white": ("#dcdad0", 0.55, 0.0), "t3_copper": ("#b06a3a", 0.35, 0.8),
    "t3_gold": ("#c2a257", 0.32, 0.75), "t3_amber": ("#c98b5a", 0.5, 0.0),
}  # fmt: skip


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


# Strokes of the engraved letters in a box 100 high, y down: traced by eye from photos of two machines.
GLYPHS = {
    "C": (176, [[(172, 13), (30, 13), (13, 28), (13, 74), (30, 88), (172, 88)]]),
    "R": (176, [[(13, 100), (13, 13), (150, 13), (163, 24), (163, 46), (150, 57), (44, 57)], [(112, 57), (160, 100)]]),
    "A": (206, [[(6, 100), (92, 13), (112, 13), (200, 100)], [(74, 66), (134, 66)]]),
    "Y": (196, [[(4, 6), (62, 48), (134, 48), (192, 6)], [(98, 48), (98, 100)]]),
    "T": (172, [[(0, 13), (172, 13)], [(86, 13), (86, 100)]]),
    "3": (172, [[(0, 12), (160, 12), (160, 88), (0, 88)], [(20, 50), (160, 50)]]),
    "E": (180, [[(178, 12), (12, 12), (12, 88), (178, 88)], [(12, 50), (150, 50)]]),
    "9": (
        140,
        [
            [
                (128, 58),
                (28, 58),
                (16, 52),
                (12, 42),
                (12, 28),
                (16, 18),
                (28, 12),
                (112, 12),
                (124, 18),
                (128, 28),
                (128, 100),
            ]
        ],
    ),
    "0": (
        142,
        [
            [
                (71, 12),
                (104, 12),
                (122, 20),
                (130, 36),
                (130, 64),
                (122, 80),
                (104, 88),
                (38, 88),
                (20, 80),
                (12, 64),
                (12, 36),
                (20, 20),
                (38, 12),
                (71, 12),
            ]
        ],
    ),
}
STROKE = 27


def word(s, w_mm, h_mm, k=8):
    """Black strokes with a faint light lower lip, as they are cut into the plate."""
    ss = 3
    wide = [GLYPHS[c][0] for c in s]
    room = w_mm / h_mm * 100
    gap = (room - sum(wide)) / (len(s) - 1)
    pad = 4
    im = Image.new("RGBA", (round((w_mm + 2 * pad) * k), round((h_mm + 2 * pad) * k)), (112, 120, 117, 0))
    for dy, ink in ((0.5, (112, 120, 117, 70)), (0, (9, 10, 10, 255))):
        big = Image.new("L", (im.width * ss, im.height * ss), 0)
        d = ImageDraw.Draw(big)
        q = h_mm / 100 * k * ss
        x = 0
        for c, w in zip(s, wide):
            for line in GLYPHS[c][1]:
                pts = [((x + px) * q + pad * k * ss, py * q + (pad + dy) * k * ss) for px, py in line]
                d.line(pts, fill=255, width=round(STROKE * q), joint="curve")
                for px, py in pts[1:-1]:
                    r = STROKE * q / 2
                    d.ellipse((px - r, py - r, px + r, py + r), fill=255)
            x += w + gap
        mask = big.resize(im.size, Image.LANCZOS)
        im.paste(Image.new("RGBA", im.size, ink), (0, 0), mask.point(lambda v, a=ink[3]: v * a // 255))
    return im


# places on the switch plate in mm from its top left corner, 370 x 446; the maker's drawing is 605 x 729
S = 370 / 605


def on_plate(x, y):
    return (x - 1213) * S, (y - 160) * S


KEYS = {  # name: x, y, w, h in the drawing, red lamp, words, where
    "remote": (1325, 704, 47, 48, True, ("Remote", "Enable"), (1228, 696)),
    "fault": (1326, 789, 47, 49, False, ("Start on", "Fault"), (1228, 780)),
    "start": (1326, 852, 66, 49, False, ("Start",), (1228, 851)),
    "bypass": (1434, 789, 47, 49, False, ("Cooling", "Bypass"), (1466, 782)),
    "stop": (1433, 851, 66, 49, False, ("Stop",), (1473, 848)),
    "memory": (1635, 710, 47, 49, True, ("Display",), (1543, 710)),
    "reset": (1635, 774, 47, 49, False, ("Reset",), (1550, 775)),
    "up": (1712, 707, 47, 49, False, ("Up",), (1746, 703)),
    "down": (1712, 772, 47, 49, False, ("Down",), (1746, 772)),
    "horn": (1634, 850, 66, 49, True, ("Horn", "Disable"), (1680, 841)),
}
TOGGLES = ((1312, 243), (1442, 243), (1518, 243), (1635, 243))
SCREEN = (1302, 405, 1724, 635)
FONT = "Helvetica"


def switches(k=3):
    im = Image.new("RGBA", (round(370 * k), round(446 * k)), (*rgb("#b9bab4"), 255))
    d = ImageDraw.Draw(im)
    ink = (22, 24, 26, 255)

    def say(s, x, y, size=17, middle=False):
        f = art.font(FONT, size * S * k)
        px, py = on_plate(x, y)
        d.text((px * k, py * k), s, font=f, fill=ink, anchor="mm" if middle else "lm")

    def rule(*pts):
        d.line([tuple(v * k for v in on_plate(*p)) for p in pts], fill=ink, width=max(1, round(0.7 * k)))

    for s, x, y in (("B SCAN", 1312, 173), ("ENABLE", 1314, 194), ("CLOCK", 1433, 176), ("SELECT", 1516, 176), ("0", 1311, 216), ("0", 1441, 216),
                    ("0", 1517, 216), ("1", 1311, 269), ("1", 1442, 268), ("1", 1518, 268), ("S0", 1440, 300), ("S1", 1523, 300)):  # fmt: skip
        say(s, x, y, 18, True)
    for s, x, y in (("VOLTAGE", 1596, 171), ("MARGIN", 1596, 192), ("HIGH", 1696, 219), ("NOM", 1696, 242), ("LOW", 1696, 265), ("00", 1688, 314), ("SLOW", 1721, 314),
                    ("01", 1688, 337), ("NOM", 1721, 337), ("10", 1688, 360), ("FAST", 1721, 360), ("11", 1688, 383), ("COAX", 1721, 383)):  # fmt: skip
        say(s, x, y, 18)
    rule((1689, 220), (1674, 220), (1674, 266), (1689, 266))
    rule((1656, 243), (1674, 243))
    rule((1421, 293), (1421, 314), (1537, 314), (1537, 294))
    rule((1482, 314), (1482, 350), (1660, 350))
    rule((1680, 321), (1660, 321), (1660, 381), (1680, 381))
    for s, x, y in (("WACS", 1634, 648), ("Memory", 1634, 670), ("WACS", 1712, 648), ("Scan", 1712, 670)):
        say(s, x, y, 18, True)
    for *_, words, (x, y) in KEYS.values():
        for n, w in enumerate(words):
            say(w, x, y + 21 * n - (0 if len(words) > 1 else 0), 18)
    return im


def breakers(k=2):
    """Three breakers with their levers in the window of the middle cover, 190 x 120 mm."""
    im = Image.new("RGBA", (190 * k, 120 * k), (*rgb("#26282a"), 255))
    d = ImageDraw.Draw(im)
    for n in range(3):
        x = (14 + 56 * n) * k
        d.rectangle((x, 12 * k, x + 50 * k, 108 * k), fill=(52, 54, 56, 255), outline=(16, 17, 18, 255), width=k)
        for q in range(3):
            a = x + (3 + 15.5 * q) * k
            d.rectangle((a, 42 * k, a + 13 * k, 76 * k), fill=(24, 25, 27, 255))
            d.rectangle((a + 2 * k, 46 * k, a + 11 * k, 58 * k), fill=(198, 198, 192, 255))
            d.ellipse((a + 3 * k, 18 * k, a + 10 * k, 25 * k), fill=(150, 150, 146, 255))
            d.ellipse((a + 3 * k, 94 * k, a + 10 * k, 101 * k), fill=(150, 150, 146, 255))
        d.rectangle((x + 6 * k, 50 * k, x + 44 * k, 54 * k), fill=(214, 214, 208, 255))
    return im


def supply(k=2):
    """Terminals of a control supply seen through its window, 190 x 120 mm."""
    im = Image.new("RGBA", (190 * k, 120 * k), (*rgb("#1c1e1f"), 255))
    d = ImageDraw.Draw(im)
    d.rectangle((10 * k, 10 * k, 180 * k, 110 * k), fill=(66, 68, 68, 255))
    for n in range(9):
        x = (18 + 17.5 * n) * k
        d.rectangle((x, 20 * k, x + 11 * k, 100 * k), fill=(30, 32, 33, 255))
    return im


def edge(clock=False, k=2):
    """Black front edge of a module, 330 x 44 mm: bare plates where labels sit, a row of small holes; no wording."""
    im = Image.new("RGBA", (330 * k, 44 * k), (*rgb("#1a1b1c"), 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 330 * k, 7 * k), fill=(74, 88, 66, 255))  # edges of the two boards
    d.rectangle((0, 37 * k, 330 * k, 44 * k), fill=(74, 88, 66, 255))
    d.rectangle((0, 7 * k, 330 * k, 8 * k), fill=(8, 9, 9, 255))
    d.rectangle((0, 36 * k, 330 * k, 37 * k), fill=(8, 9, 9, 255))
    for x, w in ((28, 40), (82, 36)) if not clock else ((40, 60),):
        d.rounded_rectangle((x * k, 15 * k, (x + w) * k, 29 * k), 2 * k, fill=(142, 146, 146, 255))
    d.rectangle((236 * k, 14 * k, 284 * k, 30 * k), fill=(206, 205, 198, 255))
    for x in (12, 318):
        d.ellipse(((x - 4) * k, 18 * k, (x + 4) * k, 26 * k), fill=(150, 152, 150, 255), outline=(60, 60, 60, 255))
    for n in range(5 if not clock else 2):
        d.ellipse(((150 + 12 * n) * k, 20 * k, (155 + 12 * n) * k, 25 * k), fill=(5, 5, 6, 255))
    return im


def artwork(a):
    from machines import crayt3e_layout as lay

    ink = art.Atlas(1536, 832, (112, 120, 117, 0), 6)
    words = {n: ink.add(word(n, x1 - x0, h)) for n, (x0, x1, _, h) in lay.WORDS.items()}
    ink.im.save(f"{a}/crayt3e_ink.png")
    colour, shine = (art.Atlas(1360, 1760, (30, 30, 32, 255)) for _ in range(2))
    flat, xt = {}, {}
    for n, (c, rough, metal) in FLAT.items():
        r = colour.add(Image.new("RGBA", (20, 20), (*rgb(c), 255)))
        shine.add(Image.new("RGBA", (20, 20), (255, round(rough * 255), round(metal * 255), 255)))
        flat[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for n, im in (
        ("switches", switches()),
        ("breakers", breakers()),
        ("supply", supply()),
        ("edge", edge()),
        ("clock", edge(True)),
    ):
        xt[n] = colour.add(im)
        shine.add(Image.new("RGBA", im.size, (255, 130, 0, 255)))
    colour.im.convert("RGB").save(f"{a}/crayt3e_print.png")
    shine.im.convert("RGB").save(f"{a}/crayt3e_print_shine.png")
    return {"ink": words, "print": {"flat": flat, "xt": xt}}
