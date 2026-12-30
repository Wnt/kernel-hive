"""Prints of the Commodore 1950 display: rating plate, stickers, the lamps on its flank, the air holes and the raised words of its rear."""

import math

import art

from machines.a3000.art import commodore, INK, moulded, Sheet, wide

GREEN = (186, 197, 172)


def _code(s, text, x, y, w):
    """Small form number with a T in a ring behind it."""
    s.text(text, x, y, w, 1.15, False)
    r = (x + w + 1.0) * s.k, (y - 0.4) * s.k, (x + w + 3.0) * s.k, (y + 1.6) * s.k
    s.d.ellipse(r, outline=INK, width=round(0.2 * s.k))
    s.text("T", x + w + 1.6, y + 0.1, 0.8, 1.0)


def rating(k=10):
    """Rating plate of the American 1950-B, 189.5 x 53 mm, placed off the squared-up rear photo. The file numbers of CSA and UL cannot be
    read there and are left out."""
    s = Sheet(189.5, 53, GREEN, k)
    c = commodore(46.6 * s.k, INK, 0.135, 0.05)
    s.im.paste(c, (round(4.2 * s.k), round(4.4 * s.k)), c)
    s.text("COLOR MONITOR", 3.6, 12.8, 24.4, 2.6, False)
    s.text("MODEL NO.:  1950-B", 3.6, 18.8, 29, 2.6, False)
    s.text("POWER RATING: 120V~60Hz 1.2A", 3.4, 24.9, 50, 2.6, False)
    for i, (t, w) in enumerate(
        (("Commodore Business Machines, Inc.", 56), ("1200 Wilson Drive", 28), ("West Chester, Pa. 19380", 37.6))
    ):
        s.text(t, 3.4, 31.2 + 4.3 * i, w, 2.8)
    s.d.rectangle((66.3 * s.k, 3 * s.k, 66.6 * s.k, 51.4 * s.k), fill=INK)
    s.d.rectangle((125.8 * s.k, 3 * s.k, 126.1 * s.k, 51.4 * s.k), fill=INK)
    s.d.rectangle((69.9 * s.k, 3.2 * s.k, 123.4 * s.k, 13.8 * s.k), outline=INK, width=round(0.35 * s.k))
    s.text("FCC ID:  ARSCM3148A", 72.2, 5, 42.6, 3.3)
    s.text("MADE IN TAIWAN", 72.2, 10, 28, 2.6)
    rows = (("This device complies with Part 15 of the FCC Rules. Operation", 53), ("is subject to the following two conditions: (1) this device may", 53),
            ("not cause harmful interference, and (2) this device must accept", 53), ("any interference received, including interference that may", 53), ("cause undesired operation.", 24))  # fmt: skip
    for i, (t, w) in enumerate(rows):
        s.text(t, 69.9, 15.4 + 3.75 * i, w, 2.5, False)
    s.rule(69.5, 123, 34.3, 0.3)
    for i, (t, w) in enumerate(
        (("THIS DEVICE COMPLIES WITH DHHS", 51), ("RADIATION PERFORMANCE STANDARDS,", 56), ("21 CFR SUBCHAPTER J.", 33))
    ):
        s.text(t, 67.9, 36.8 + 5.3 * i, w, 2.6, False)
    for t, y, w, u, x1, w1 in (
        ("WARNING:", 5.4, 19, "SHOCK HAZARD-DO NOT OPEN", 149, 32.5),
        ("PRECAUCION:", 10.4, 25, "RIESGO DE CHOQUE ELECTRICO,", 155, 32),
        ("AVIS:", 20.7, 9.6, "RISQUE DE CHOC ELECTRIQUE NE PAS", 139.3, 41),
    ):
        s.text(t, 128, y, w, 3.4)
        s.text(u, x1, y + 1.3, w1, 2.1, False)
    s.text("NO ABRIR", 154.6, 16.4, 10, 2.1, False)
    s.text("OUVRIR", 139, 27, 8.4, 2.1, False)
    s.rule(128, 186, 32.2, 0.3)
    s.d.arc((128.3 * s.k, 35.8 * s.k, 138.3 * s.k, 45.8 * s.k), 48, 312, fill=INK, width=round(1.35 * s.k))
    s.text("SA", 130.5, 38, 6, 5.6)
    s.d.ellipse((143.4 * s.k, 36.2 * s.k, 152.6 * s.k, 45.4 * s.k), outline=INK, width=round(0.3 * s.k))
    s.text("U", 145.4, 38, 2.4, 4)
    s.text("L", 148.3, 39.8, 2.2, 4)
    for i, (t, w) in enumerate((("LISTED", 8), ("E.D.P./BUSINESS", 18), ("EQUIPMENT", 12))):
        s.text(t, 155.6, 36.2 + 3.1 * i, w, 2.1, False)
    _code(s, "40A155-88", 174.6, 50, 8.6)
    return s.done()


def canada(k=14):
    """Yellow interference notice, 76 x 25.3 mm."""
    s = Sheet(76, 25.3, (240, 200, 32), k)
    dark = (74, 62, 26)
    rows = ("THIS DIGITAL APPARATUS DOES NOT EXCEED THE CLASS B LIMITS FOR RADIO", "NOISE EMISSIONS FROM DIGITAL APPARATUS AS SET OUT IN THE RADIO",
            "INTERFERENCE REGULATIONS OF THE CANADIAN DEPARTMENT OF", "COMMUNICATIONS.", "LE PRÉSENT APPAREIL NUMÉRIQUE N'ÉMET PAS DE BRUITS RADIOÉLECTRIQUES",
            "DÉPASSANT LES LIMITES APPLICABLES AUX APPAREILS NUMÉRIQUES DE CLASSE", "B PRESCRITES DANS LE RÈGLEMENT SUR LE BROUILLAGE RADIOÉLECTRIQUE", "ÉDICTÉ PAR LE MINISTÈRE DES COMMUNICATIONS DU CANADA.")  # fmt: skip
    for i, t in enumerate(rows):
        s.text(t, 2.4, 2.4 + 2.45 * i + (0.9 if i > 3 else 0), {3: 17, 7: 55}.get(i, 70.8), 1.6, ink_=dark)
    s.text("40A152-88", 61, 20.6, 8.4, 1.2, False, ink_=dark)
    return s.done()


def factory(k=12):
    """White factory sticker, 60 x 19 mm: type and date; the photographed unit's own number is left out."""
    s = Sheet(60, 19, (232, 228, 212), k)
    s.text("R314BHFCM", 30, 2.2, 20, 2.6, False, "m", (84, 84, 92))
    s.text("SEPTEMBER 07 1990", 30, 11, 37, 2.6, False, "m", (84, 84, 92))
    return s.done()


def lamps(k=30):
    """TEXT and TTL lamps on the right flank, 22 x 16 mm: a sunk window and a sunk field with a raised word, twice."""
    im = art.Image.new("RGBA", (22 * k, 16 * k), (120, 116, 104, 0))
    d = art.ImageDraw.Draw(im)

    def field(x0, y0, x1, y1):
        t = 0.34
        d.rectangle((x0 * k, y0 * k, x1 * k, (y0 + t) * k), fill=(70, 66, 56, 190))
        d.rectangle((x0 * k, y0 * k, (x0 + t) * k, y1 * k), fill=(70, 66, 56, 150))
        d.rectangle((x0 * k, (y1 - t) * k, x1 * k, y1 * k), fill=(248, 246, 236, 150))
        d.rectangle(((x1 - t) * k, y0 * k, x1 * k, y1 * k), fill=(248, 246, 236, 120))

    for t, y, w in (("TEXT", 0.3, 6.6), ("TTL", 11.2, 4.6)):
        field(0.2, y, 7.6, y + 4.3)
        field(9.2, y, 21.8, y + 4.3)
        p = moulded(wide(t, w * k, 2.1 * k, bold=True), 5)
        im.alpha_composite(p, (round(15.5 * k - p.width / 2), round((y + 2.15) * k - p.height / 2)))
    return im


def door_words(k=20):
    """Raised words on the inner side of the control door, 26 x 70 mm: two switches, six knobs."""
    im = art.Image.new("RGBA", (26 * k, 70 * k), (120, 116, 104, 0))
    d = art.ImageDraw.Draw(im)
    grey, pale = (92, 87, 76, 230), (240, 238, 228, 200)

    def word(t, x, y, w):
        p = moulded(wide(t, w * k, 2.2 * k), 5)
        im.alpha_composite(p, (round(x * k - p.width / 2), round(y * k - p.height / 2)))

    def ring(x, y, r):
        for q, c in ((0.18, pale), (0.0, grey)):
            d.ellipse(((x - r + q) * k, (y - r + q) * k, (x + r + q) * k, (y + r + q) * k), outline=c, width=round(0.3 * k))

    for y, t, w in ((7.4, "TEXT", 5.4), (17.4, "H.SIZE", 7.0)):
        word("ON", 4.0, y, 2.8)
        word("OFF", 19.4, y, 4.0)
        for q, c in ((0.18, pale), (0.0, grey)):
            d.rectangle(((8.4 + q) * k, (y - 1.4 + q) * k, (15.6 + q) * k, (y + 1.4 + q) * k), outline=c, width=round(0.3 * k))
        d.rectangle((9.0 * k, (y - 0.9) * k, 10.6 * k, (y + 0.9) * k), outline=grey, width=round(0.25 * k))
        word(t, 12, y + 3.6, w)
    for y, a, b in ((30.4, "CONT.", "BRIGHT"), (46.6, "V.CENTER", "V.SIZE"), (62.6, "H.CENTER", "V.HOLD")):
        for x, t in ((6.6, a), (19.0, b)):
            ring(x, y, 0.8)
            word(t, x, y + 3.6, 1.25 * len(t))
    ring(6.6, 38.6, 1.7)
    d.line((6.6 * k, 37.0 * k, 6.6 * k, 40.2 * k), fill=grey, width=round(0.3 * k))
    ring(19.0, 38.6, 1.1)
    for i in range(8):
        c, s = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        d.line([((19 + r * c) * k, (38.6 + r * s) * k) for r in (1.6, 2.3)], fill=grey, width=round(0.3 * k))
    return im


HOLES = (3, 13, 6.68, 6.24)  # columns and rows of one block, pitch across and along, mm


def holes(k=14):
    """One block of the air holes in the roof."""
    n, r, px, py = HOLES
    im = art.Image.new("RGBA", (round(n * px * k), round(r * py * k)), (196, 192, 180, 0))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        for j in range(r):
            x, y = (i + 0.5) * px, (j + 0.5) * py
            d.rounded_rectangle(
                ((x - 1.95) * k, (y - 1.75) * k, (x + 1.95) * k, (y + 1.95) * k), 0.6 * k, fill=(232, 229, 218, 255)
            )
            d.rounded_rectangle(
                ((x - 1.8) * k, (y - 1.75) * k, (x + 1.8) * k, (y + 1.7) * k), 0.5 * k, fill=(20, 20, 20, 255)
            )
    return im


def add(put, dt, k=20):
    put("mrating", rating())
    put("mcanada", canada())
    put("mfactory", factory())
    put("mholes", holes(), dt)
    put("mlamps", lamps(), dt)
    put("mdoor", door_words(), dt)
    for n, s, w in (("mttl", "TTL", 6), ("manalog", "ANALOG", 13), ("macin", "AC IN", 8.8)):
        put(n, moulded(wide(s, w * k, 2.8 * k), 5), dt)
