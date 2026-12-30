"""Printed matter of the Apple Multiple Scan 20 Display. Everything is drawn; nothing is a photo. Sources: sources.md."""

import random

import art
from apple_art import rainbow
from machines.quadra800.marks import din_face, icon, Label, NARROW, NBOLD, patches, pressed, SANS, SERIF, vivid, words

SWATCH = {
    "void": "#070708", "black": "#1a1a1c", "gap": "#3b3934", "slot": "#23221f", "line": "#6b675f", "plug": "#1d1d1f", "ring": "#2f3340",
    "white": "#d9dcd9", "gold": "#b8a06a", "lampoff": "#2a1c1c", "ledoff": "#26302a", "cable": "#c3c0b6", "dome": "#bcb9b0",
    "rubber": "#8d8b85", "panel": "#cbcac3", "hole": "#d6d5cf",
}  # fmt: skip
LABEL, STICKER = (198.0, 45.0), (55.0, 15.0)
IW, IH = 5.4, 3.8  # the pictures over the indicator lamps


def lamp_icon(kind):
    """Moulded picture over an indicator lamp: a screen, and what the lamp adjusts."""

    def draw(d, q):
        def line(pts, w=0.34):
            d.line(
                [((x + 0.6) * q, (y + 0.6) * q) for x, y in pts], fill=255, width=max(1, round(w * q)), joint="curve"
            )

        def tip(x, y, s):  # arrowhead, s = +1 points right
            d.polygon(
                [
                    ((a + 0.6) * q, (b + 0.6) * q)
                    for a, b in ((x + 0.45 * s, y), (x - 0.35 * s, y - 0.42), (x - 0.35 * s, y + 0.42))
                ],
                fill=255,
            )

        def screen(x0, y0, x1, y1, bow, r=0.7):
            """Barrel (bow > 0) or pincushion outline."""
            n, out = 8, []
            r = r if bow > 0 else 0.25
            for a, b, nx, ny in (
                ((x0 + r, y0), (x1 - r, y0), 0, -1),
                ((x1, y0 + r), (x1, y1 - r), 1, 0),
                ((x1 - r, y1), (x0 + r, y1), 0, 1),
                ((x0, y1 - r), (x0, y0 + r), -1, 0),
            ):
                for i in range(n + 1):
                    t = i / n
                    k = bow * (1 - (2 * t - 1) ** 2)
                    out.append((a[0] + (b[0] - a[0]) * t + nx * k, a[1] + (b[1] - a[1]) * t + ny * k))
            line([*out, out[0], out[1]])

        w, h, m = IW, IH, IH / 2
        if kind == "rotation":  # shape and rotation: the plain screen with drawn-in sides
            screen(0.1, 0.1, w - 0.1, h - 0.1, -0.28)
        elif kind == "centering":  # two screens, one moved aside
            screen(0.2, 0.3, w - 1.4, h - 0.3, 0.12)
            screen(2.2, 0.55, w - 0.15, h - 0.55, 0.12)
        else:
            screen(0.2, 0.25, w - 0.2, h - 0.25, 0.15)
        if kind == "color":
            line([(0.5, m), (w - 0.5, m)], 0.24)
            tip(1.75, m, 1)
            tip(w - 1.75, m, -1)
            for x in (0.95, w - 0.95):
                line([(x, m - 0.55), (x, m + 0.55)], 0.26)
        elif kind == "convergence":
            line([(w / 2, 0.4), (w / 2, h - 0.4)], 0.42)
            tip(1.6, m, 1)
            tip(w - 1.6, m, -1)
        elif kind == "size":
            line([(0.9, m), (w - 0.9, m)], 0.3)
            tip(w - 1.0, m, 1)
            tip(1.0, m, -1)

    return pressed(draw, IW + 1.2, IH + 1.2, 18)


def small_icon(kind):
    """Command sign, standby bowl, the two pictures at the left end, minus and plus."""
    size = {"command": 5.2, "standby": 4.2, "reset": 3.0, "control": 3.2, "minus": 2.4, "plus": 2.4}[kind]

    def draw(d, q):
        def line(pts, w=0.4):
            d.line(
                [((x + 0.6) * q, (y + 0.6) * q) for x, y in pts], fill=255, width=max(1, round(w * q)), joint="curve"
            )

        def arc(x, y, r, a, b, w=0.4):
            d.arc([(v + 0.6) * q for v in (x - r, y - r, x + r, y + r)], a, b, fill=255, width=max(1, round(w * q)))

        s, c = size, size / 2
        if kind == "command":
            r = s * 0.175
            i, j = 2 * r, s - 2 * r
            for x, y, a in ((r, r, 90), (s - r, r, 180), (s - r, s - r, 270), (r, s - r, 0)):
                arc(x, y, r, a, a + 270)
            for v in (i, j):
                line([(v - 0.2, r), (v - 0.2, s - r)] if v == i else [(v + 0.2, r), (v + 0.2, s - r)], 0.38)
                line([(r, v - 0.2), (s - r, v - 0.2)] if v == i else [(r, v + 0.2), (s - r, v + 0.2)], 0.38)
        elif kind == "standby":  # a ring open at the top
            arc(c, c, c, -38, 218, 0.44)
        elif kind == "reset":
            line([(s, 0.3), (0.3, c), (s, s - 0.3), (s, 0.3)], 0.34)
        elif kind == "control":
            arc(c, c - 0.1, c - 0.25, 0, 360, 0.36)
            line([(0.2, s - 0.1), (0.85, s - 0.55)], 0.34)
            line([(s - 0.2, s - 0.1), (s - 0.85, s - 0.55)], 0.34)
        else:
            line([(0, c), (s, c)], 0.34)
            if kind == "plus":
                line([(c, 0), (c, s)], 0.34)

    return pressed(draw, size + 1.2, size + 1.2, 20)


def label():
    """Rating label, 198 x 45 mm. Its words are those read in the video; the marks of the test houses are drawn plainly."""
    a = Label(*LABEL, 8, (209, 214, 222), (52, 54, 68))
    k = a.k
    a.apple(4, 2.4, 6.6)
    a.text(11.4, 8.7, "Apple Multiple Scan 20 Display", 4.3, 67.5, SERIF)
    a.lines(11.8, 13.2, 3.5, 2.0, (("Apple Computer, Inc.", 20), ("Cupertino, California", 21)), SERIF)
    a.text(11.8, 20.0, "Family Number: M1823", 1.7, 23)
    a.text(11.8, 25.2, "Made in Japan.", 1.8, 16, NBOLD)
    a.text(11.8, 29.8, "SCC-G28J-A", 1.6, 12)
    a.box(11.3, 31.8, 47.4, 42.4)
    a.box(47.9, 31.8, 94, 42.4)
    a.lines(12.6, 34.6, 2.1, 1.5, (("100\u2013120V~", 9.8), ("50/60 Hz", 7.4), ("3.0A", 3.8)))
    a.lines(49.2, 34.6, 2.1, 1.5, (("220\u2013240V~", 10.4), ("50\u201360 Hz", 8.2), ("1.8A", 3.8)))
    a.round_mark(27.4, 36.4, 2.7, "UL", 1.9)
    a.lines(
        31.2, 34.0, 1.75, 1.15, (("LISTED", 4.4), ("Info. Tech.", 6.0), ("Equip.", 3.8), ("13C1", 2.9), ("E73362", 4.4))
    )
    a.round_mark(42.4, 36.0, 2.6, "SA", 2.2, "Nimbus Sans:bold")
    a.text(39.8, 41.2, "LR56035", 1.15, 5.4)
    for x, s in ((67, "D"), (75.2, "FI"), (83.4, "N"), (91.2 - 0.4, "S")):
        a.round_mark(x, 35.2, 2.9, s, 2.6, SERIF if s == "D" else SANS)
    a.box(64.2, 38.7, 75.6, 41.9, 0.2)
    a.triangle(67.2, 40.3, 2.4, False)
    a.text(70.6, 41.3, "GS", 2.0, 4.4, "Nimbus Sans:bold")
    a.text(97, 38.4, "CE", 3.9, 6.6, SANS)
    a.box(96.6, 40.0, 104.2, 43.6, 0.25)
    a.box(97.2, 40.5, 103.6, 43.1, 0.2)
    a.text(98.2, 42.6, "VCI", 1.6, 4.4, SANS)
    rows = (("This device complies with Part 15 of the FCC Rules. Operation is subject to the", 66), ("following two conditions: (1) this device may not cause harmful interference,", 62.5),
            ("and (2) this device must accept any interference received, including interference", 66.5), ("that may cause undesired operation.", 29))  # fmt: skip
    a.lines(47.6, 15.6, 2.15, 1.5, rows)
    a.lines(
        47.6,
        25.0,
        2.15,
        1.5,
        (
            ("This product complies with DHHS Rules, 21 CFR, Subchapter J, applicable at", 63),
            ("date of manufacture.", 16.5),
        ),
    )
    a.text(106.6, 27.0, "INY", 1.4, 3)
    a.text(47.6, 30.2, "This product complies with the requirements of EN 60950 for a Class 1 device.", 1.5, 62)
    a.rule(116, 13.4, 116, 44)
    a.box(141.8, 4.0, 156.4, 7.4, fill=a.ink)
    a.text(142.6, 6.8, "CAUTION", 2.1, 13, SANS, a.bg)
    a.text(142.4, 10.9, "WARNING", 2.1, 13.6, SANS)
    for x in (135, 163.6):
        a.triangle(x, 9.2, 4.8)
    a.d.line(
        [(x * k, y * k) for x, y in ((135.4, 7.6), (134.5, 9.2), (135.5, 9.0), (134.8, 10.5))],
        fill=a.bg,
        width=round(0.4 * k),
    )
    a.d.line([(163.6 * k, 7.6 * k), (163.6 * k, 9.4 * k)], fill=a.bg, width=round(0.5 * k))
    a.d.ellipse([v * k for v in (163.3, 9.8, 163.9, 10.4)], fill=a.bg)
    a.text(118, 15.4, "Warning:", 1.6, 8, NBOLD)
    a.text(126.6, 15.4, "To prevent electrical shock, do not remove cover. No user-serviceable parts inside.", 1.5, 65)
    a.text(118, 17.5, "Refer servicing to qualified service personnel.", 1.5, 34)
    a.text(118, 20.1, "Mise en Garde:", 1.6, 13, NBOLD)
    a.text(
        131.6, 20.1, "Afin d'\u00e9viter tout risque d'\u00e9lectrocution, ne pas lever le couvercle. Aucune", 1.5, 57.6
    )
    a.text(
        118,
        22.2,
        "pi\u00e8ce r\u00e9parable par l'usager \u00e0 l'int\u00e9rieur. Pour r\u00e9paration, appeler un r\u00e9parateur qualifi\u00e9.",
        1.5,
        66,
    )
    a.text(118, 25.8, "Apparaten skall anslutas till jordat n\u00e4tuttag.", 1.5, 31)
    a.text(118, 29.0, "Eigensichere Kathodenstrahlr\u00f6hre nach Anlage III der R\u00f6ntgenverordnung.", 1.5, 53)
    a.text(118, 32.2, "Die in diesem Ger\u00e4t entstehende R\u00f6ntgenstrahlung ist nach", 1.5, 45)
    a.text(171, 32.2, "durch eigensichere", 1.5, 15)  # the words between cannot be read: left out
    a.text(118, 34.3, "Kathodenstrahlr\u00f6hre ausreichend abgeschirmt.", 1.5, 33)
    a.text(118, 37.6, "Beschleunigungsspannung maximal 28 kV.", 1.5, 30)
    a.lines(
        118,
        40.6,
        2.1,
        1.5,
        (
            ("\u00a9 1994 Apple Computer, Inc. Apple and the Apple logo are trademarks", 46.5),
            ("of Apple Computer, Inc., registered in the U.S.A. and other countries.", 45),
        ),
    )
    a.box(188.4, 38.4, 192, 42.0, 0.25)
    a.text(189.4, 41.2, "K", 1.7, None, SANS)
    return a.done()


def sticker():
    """Month of manufacture, with bars that hold no number: no letter of the code has only two wide ones."""
    a = Label(*STICKER, 10, (206, 209, 212), (24, 24, 28))
    a.text(10.4, 3.4, "MANUFACTURED AUGUST 1994", 1.7, 34, SANS)
    dice, x = random.Random(20), 10.4
    while x < 43.5:
        wide = dice.sample(range(9), 2)
        for i in range(9):
            w = 0.5 if i in wide else 0.21
            if i % 2 == 0:
                a.d.rectangle([v * a.k for v in (x, 4.6, x + w, 11.6)], fill=a.ink)
            x += w
        x += 0.21
    return a.done()


def din8(k=20):
    """The service socket: eight square holes 3-3-2 with the key slot on top, as it is mounted here."""
    n = round(9.6 * k * 2)
    im = art.Image.new("RGB", (n, n), (12, 12, 13))
    d, q = art.ImageDraw.Draw(im), k * 2

    def box(x, z, w, h, c):
        d.rectangle([v * q for v in (4.8 + x - w / 2, 4.8 - z - h / 2, 4.8 + x + w / 2, 4.8 - z + h / 2)], fill=c)

    d.ellipse([v * q for v in (0.5, 0.5, 9.1, 9.1)], fill=(52, 57, 72))
    box(0, 3.7, 2.2, 1.7, (9, 9, 10))
    for x, z in ((-2.0, 1.6), (0, 1.3), (2.0, 1.6), (-2.5, -0.5), (0, -0.6), (2.5, -0.5), (-1.1, -2.6), (1.1, -2.6)):
        box(x, z, 1.15, 0.8, (8, 8, 9))
        box(x, z - 0.12, 0.75, 0.3, (112, 100, 72))
    return im.resize((n // 2, n // 2), art.Image.LANCZOS).convert("RGBA")


def dome():
    """Skirt of the tilt bowl with its row of openings, once round."""
    im = art.Image.new("RGB", (1200, 90), (188, 185, 176))
    d = art.ImageDraw.Draw(im)
    for i in range(48):
        x = i * 25
        d.rectangle((x + 5, 10, x + 19, 34), fill=(26, 25, 24))
        d.rectangle((x + 5, 46, x + 19, 74), fill=(160, 157, 148))
    return im.convert("RGBA")


def ohm(s):
    w = 1.9 * len(s) + 1.2
    return pressed(lambda d, q: words(d, q, w / 2, 3.2, s, 2.6, SANS, w - 1.4), w, 3.8, 22, 0.1)


def artwork(a):
    pics = {
        "apple": vivid(rainbow(300)),
        "label": label(),
        "sticker": sticker(),
        "din4": din_face(4, (34, 34, 36)),
        "din8": din8(),
        "dome": dome(),
    }
    for n in ("color", "convergence", "rotation", "size", "centering"):
        pics["i_" + n] = lamp_icon(n)
    for n in ("command", "standby", "reset", "control", "minus", "plus"):
        pics["i_" + n] = small_icon(n)
    pics |= {
        "i_sun": icon("sun", 4.8, 0.36),
        "i_contrast": icon("contrast", 4.6, 0.36),
        "i_power": icon("power", 3.6, 0.36, 22),
        "i_video": icon("video", 5.6, 0.3),
        "i_plug": icon("video", 5.6, 0.3),
    }
    pics |= {"o_2k": ohm("2K\u03a9"), "o_75": ohm("75\u03a9")}
    at = art.Atlas(2048, 1024, (207, 204, 194, 0), 6)
    out = {n: (at.add(p), p.width / p.height) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    out["swatch"] = patches(at.add, SWATCH)
    at.im.save(f"{a}/ms20_print.png")
    return out


__all__ = ["LABEL", "NARROW", "STICKER", "SWATCH", "artwork"]
