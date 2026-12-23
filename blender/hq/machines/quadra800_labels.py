"""Labels of the units inside the Quadra 800, set anew from the wording in the photos; serial numbers are left out."""

import art

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
INK = (44, 46, 50)


def page(w, h, k, bg):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)

    def put(x, y, s, mm, ink=INK, spec=FONT, anchor="la"):
        d.text((x * k, y * k), s, font=art.font(spec, mm * k * 1.38), fill=ink, anchor=anchor)

    return im, d, put


def socket(k=12):
    """Small label on the rear of the supply; it reads upwards."""
    return small(["O/P SOCKET", "100-125V 3.0A", "220-240V 1.5A"], 26, 12, k, mm=1.9).rotate(90, expand=True)


def italic(im, k, x, y, s, mm, spec=FONT):
    """Slanted line of print with its top left at x, y mm."""
    f, z = art.font(spec, mm * k * 1.38), 0.2
    w, h = round(f.getlength(s)) + 4, round(mm * k * 1.9)
    t = Image.new("L", (w + round(h * z), h), 0)
    ImageDraw.Draw(t).text((round(h * z), 0), s, font=f, fill=255)
    t = t.transform(t.size, Image.AFFINE, (1, z, -h * z * 0, 0, 1, 0), Image.BICUBIC)
    im.paste(Image.new("RGB", t.size, INK), (round(x * k), round(y * k)), t)


def approvals(im, d, put, k):
    """Row of approval marks over the warnings."""
    c = lambda x, y, r: ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k)  # noqa: E731
    d.polygon([(5 * k, 9 * k), (12 * k, 9 * k), (8.5 * k, 3 * k)], fill=INK)
    put(8.5, 6.9, "!", 3.2, (236, 238, 240), BOLD, "mm")
    d.ellipse(c(18, 6, 4.2), outline=INK, width=3)
    d.polygon([(15.4 * k, 7 * k), (20.6 * k, 7 * k), (18 * k, 2.8 * k)], outline=INK, width=4)
    put(18, 8.2, "T\u00dcV", 1.2, spec=BOLD, anchor="mm")
    d.ellipse(c(29, 6, 3.4), outline=INK, width=4)
    put(29, 6, "N", 4.2, spec="Nimbus Roman:bold", anchor="mm")
    put(39, 5.6, "RU", 5.4, spec=BOLD, anchor="mm")
    put(39, 9.8, "E131881", 1.4, anchor="mm")
    d.ellipse(c(50, 5.6, 3.4), outline=INK, width=6)
    put(50, 5.6, "SA", 3.2, spec=BOLD, anchor="mm")
    put(50, 10, "LEVEL 3", 1.4, anchor="mm")
    put(55, 4.8, "LR57908C", 1.6)


def supply(k=11):
    """Label of the Delta power supply (lies on its side in the machine): warnings left, name and ratings right.
    The line of the serial number is left out."""
    w, h = 118, 58
    im, d, put = page(w, h, k, (230, 232, 236))
    approvals(im, d, put, k)
    y = 12.6
    for head, rows in (
        ("Warning", ("To prevent electrical shock, do not remove cover. No", "user-serviceable parts inside. Refer servicing to", "qualified service personnel.")),
        ("Mise en Garde", ("El\u00e9ments sous tension. Ne pas retirer le couvercle. En", "cas de probl\u00e8me, adressez-vous \u00e0 un r\u00e9parateur qualifi\u00e9.")),
        ("Achtung", ("Hochspannungsgefahr! Deckel NICHT entfernen.", "Hinweis: Ger\u00e4t darf nur vom authorisierten", "Kundendienst ge\u00f6ffnet und gewartet werden.")),
    ):  # fmt: skip
        put(2.4, y, head, 1.35, spec=BOLD)
        for s in rows:
            italic(im, k, 17, y, s, 1.3)
            y += 1.95
        y += 0.9
    for rows in (
        ("Always turn the power off and wait for 5 minutes before removing", "or installing peripheral interface cards in the peripheral I/O slots.", "Failure to do so will result in damage to your system and will void", "your warranty."),
        ("Veuillez \u00e9teindre votre syst\u00e8me et attendre 5 minutes avant", "d'installer ou d'enlever une carte. Ne pas respecter cette r\u00e8gle", "pourrait endommager votre syst\u00e8me et annulera votre garantie."),
        ("Bitte schalten Sie jedesmal den Strom ab und warten 5 Minuten,", "bevor Sie die Peripheriekarten in den Einsteckplatz einsetzen oder", "sie entfernen. Fehlerhafte Handhabung diesbez\u00fcglich kann das", "System besch\u00e4digen und f\u00fchrt zum Verlust der Garantie."),
    ):  # fmt: skip
        for s in rows:
            italic(im, k, 2.4, y, s, 1.42)
            y += 2.1
        y += 0.8
    d.line((66 * k, 12 * k, 66 * k, h * k), fill=INK, width=3)
    # sign of the maker: a triangle with a swirl
    d.polygon([(79 * k, 9.4 * k), (88 * k, 9.4 * k), (83.5 * k, 2.4 * k)], fill=INK)
    d.ellipse((81.2 * k, 4.6 * k, 86.2 * k, 9.0 * k), outline=(230, 232, 236), width=4)
    d.arc((82.4 * k, 5.4 * k, 87.4 * k, 10.4 * k), 170, 300, fill=(230, 232, 236), width=5)
    put(89.4, 3.2, "DELTA ELECTRONICS,", 1.75)
    put(89.4, 6.0, "INC.", 1.75)
    for x, y, s in (
        (68, 12.6, "Model Number SMP-220DB"), (68, 14.8, "Assembled in Taiwan"), (68, 17, "Apple Part Number: 614-0012"),
        (68, 22.4, "OUTPUT:"), (69, 24.8, "+ 5V  30A MAX."), (69, 27, "- 12V  0.75A"), (69, 29.2, "+ 12V  5A MAX."), (69, 31.4, "+ 5V TRKL  0.1A"), (68, 33.6, "MAX. OUTPUT 200W"),
        (100, 22.4, "INPUT:"), (100, 24.6, "100-125V~  8.4A"), (100, 26.8, "220-240V~  4.5A"), (100, 29, "50-60Hz"),
        (87, 37.4, "AUTORANGING INPUT"), (68, 37.4, "RECEPTACLE:"), (68, 39.6, "100-125V~  3.0A"), (68, 41.8, "220-240V~  1.5A"), (68, 44, "50-60Hz"),
    ):  # fmt: skip
        italic(im, k, x, y, s, 1.6)
    for x in (84, 102):
        d.ellipse(((x - 6) * k, 45 * k, (x + 6) * k, 55 * k), outline=INK, width=4)
    d.polygon(
        [
            (q[0] * k, q[1] * k)
            for q in (
                (79, 50),
                (81, 47.8),
                (81, 49),
                (87, 49),
                (87, 47.8),
                (89, 50),
                (87, 52.2),
                (87, 51),
                (81, 51),
                (81, 52.2),
            )
        ],
        outline=INK,
        width=3,
    )
    put(102, 50, "HI-POT", 2.4, spec=BOLD, anchor="mm")
    put(111, 52.6, "CM", 1.5)
    return im


def barcode(k=9):
    """Second label of the supply; its number is left out."""
    import random

    im, d, put = page(66, 20, k, (234, 236, 242))
    x, rng = 17.0, random.Random(220)
    while x < 50:
        w = rng.choice((0.35, 0.35, 0.9))
        d.rectangle((x * k, 2 * k, (x + w) * k, 12 * k), fill=INK)
        x += w + rng.choice((0.4, 0.4, 0.9))
    put(60, 1.4, "CM", 1.5)
    return im


def small(rows, w, h, k=12, bg=(228, 228, 222), ink=INK, mm=2.0, spec=FONT):
    im, _d, put = page(w, h, k, bg)
    for i, s in enumerate(rows):
        put(w / 2, h / 2 + (i - (len(rows) - 1) / 2) * mm * 1.6, s, mm, ink, spec, "mm")
    return im


def laser(rows, w, k=10):
    """Yellow laser label on the lid of the CD-ROM drive."""
    im, d, put = page(w, 11, k, (236, 204, 34))
    d.rectangle((0.5 * k, 0.5 * k, (w - 0.5) * k, 10.5 * k), outline=INK, width=4)
    for i, s in enumerate(rows):
        put(w / 2, 5.5 + (i - (len(rows) - 1) / 2) * 2.3, s, 1.45, spec=BOLD, anchor="mm")
    return im


def fan(k=9):
    """Round label on the hub of the fan, seen when the cover of the supply is off."""
    im, d, _put = page(38, 38, k, (32, 33, 35))
    d.ellipse((0, 0, 38 * k - 1, 38 * k - 1), fill=(222, 222, 230))
    for y, s, mm, spec in (
        (8, "SANYO DENKI", 2.6, BOLD),
        (14, "DC BRUSHLESS FAN", 1.9, FONT),
        (19, "MODEL 109R1212M1021", 1.9, FONT),
        (24, "DC 12V  0.24A", 1.9, FONT),
        (30, "SAN ACE", 2.8, BOLD),
    ):
        d.text((19 * k, y * k), s, font=art.font(spec, mm * k * 1.38), fill=(70, 54, 140), anchor="mm")
    return im


def floppy_board(k=6):
    """Underside of the floppy drive as seen through the round hole of its carrier: circuit board and spindle motor."""
    import random

    im, d, _put = page(96, 140, k, (62, 74, 52))
    rng = random.Random(144)
    for _ in range(420):
        x, y, a, b = rng.uniform(0, 94), rng.uniform(0, 138), rng.uniform(0.6, 4), rng.uniform(0.5, 2)
        d.rectangle(
            (x * k, y * k, (x + a) * k, (y + b) * k),
            fill=rng.choice(((178, 176, 160), (34, 34, 36), (96, 108, 78), (148, 118, 72))),
        )
    d.ellipse((20 * k, 34 * k, 76 * k, 90 * k), fill=(140, 142, 144))
    d.ellipse((38 * k, 52 * k, 58 * k, 72 * k), fill=(98, 100, 102))
    return im


def drive_board(k=6):
    """Circuit board under the hard disk."""
    import random

    im, d, _put = page(100, 144, k, (26, 60, 88))
    rng = random.Random(230)
    for x, y, a, b in (
        (12, 14, 26, 26),
        (52, 18, 22, 22),
        (16, 62, 30, 14),
        (58, 60, 24, 24),
        (20, 98, 20, 20),
        (62, 100, 14, 26),
    ):
        d.rectangle((x * k, y * k, (x + a) * k, (y + b) * k), fill=(178, 180, 176))
        d.rectangle(((x + 1.6) * k, (y + 1.6) * k, (x + a - 1.6) * k, (y + b - 1.6) * k), fill=(40, 40, 43))
    for _ in range(260):
        x, y = rng.uniform(2, 96), rng.uniform(2, 140)
        d.rectangle(
            (x * k, y * k, (x + 2.2) * k, (y + 1.1) * k),
            fill=rng.choice(((176, 176, 168), (142, 116, 86), (52, 52, 56))),
        )
    return im


def labels():
    return {
        "l_supply": supply(), "l_code": barcode(), "l_laser": laser(("CLASS 1 LASER PRODUCT", "LASER KLASSE 1 PRODUKT", "LUOKAN 1 LASERLAITE", "KLASS 1 LASER APPARAT"), 44),
        "l_laser2": laser(("CAUTION - INVISIBLE LASER RADIATION WHEN OPEN", "AND INTERLOCKS DEFEATED.", "AVOID EXPOSURE TO BEAM."), 62),
        "l_x2": small(["1.0\u00b5F", "250V~X2"], 28, 15, bg=(26, 26, 28), ink=(190, 190, 190), mm=3.0).rotate(90, expand=True),
        "l_trafo": small(["MP-130P", "SMT-35RY-397A", "DET 9313(2)"], 40, 14, bg=(62, 56, 40), ink=(18, 18, 18), mm=2.6, spec=BOLD).rotate(90, expand=True),
        "l_white": small([], 22, 7, bg=(232, 232, 228)), "l_fan": fan(), "l_floppypcb": floppy_board(), "l_diskpcb": drive_board(),
        "l_top": small(["805-0592-A"], 22, 8, bg=(196, 198, 200), mm=2.2),
        "l_socket": socket(),
        "l_battery": small(["LITHIUM", "3.6V  1/2 AA"], 25, 45, bg=(232, 226, 206), ink=(30, 92, 66), mm=2.6, spec=BOLD),
    }  # fmt: skip
