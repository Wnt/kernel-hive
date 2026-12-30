"""Printed matter of the HP 9000 Model 370 desk set: badges, legends, labels, contact faces, keytops. All drawn here from what photos show."""

import math

import art
import hp_art
import keyboard as kb
import ports as pt
from machines.hp370 import layout as L

INK, MAROON, TEAL = (34, 34, 38), (128, 34, 62), (22, 134, 150)
MOULD = (156, 150, 136)  # raised letters of the plastic's own colour, seen by their shade
SANS, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
TOPCUT = (6.0, 5.4)
SWATCH = {"dark": "#1d1d1f", "black": "#0e0e10", "gold": "#b08d45", "cable": "#a9a69a", "hpib": "#b9b4a4", "line": "#dcd2ae", "fuse": "#b5b1a0", "red": "#a8321f", "white": "#dedcd2",
          "lensoff": "#4a4d47", "ledoff": "#3c4a34", "fan": "#2a2b2e", "hub": "#b9bbb8", "pinkish": "#b58a88", "deep": "#26241f", "clear": "#8f8f86", "plate": "#a9adae", "button": "#a5a398", "shade": "#7f7a6d"}  # fmt: skip


class Pane:
    """A picture in millimetres: x to the right, y down, letters by the height of their capitals."""

    def __init__(self, w, h, k, bg=(0, 0, 0, 0)):
        self.k = k
        self.im = art.Image.new("RGBA", (round(w * k), round(h * k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def t(self, x, y, s, cap, ink=INK, spec=SANS, at="ls", squeeze=1.0):
        f = art.font(spec, cap * self.k / 0.72)
        if squeeze == 1.0:
            self.d.multiline_text(
                (x * self.k, y * self.k), s, font=f, fill=(*ink, 255), anchor=at, spacing=cap * self.k * 0.45
            )
            return
        pic = art.text(s, spec, cap * self.k / 0.72, ink, 1, squeeze)
        self.im.paste(pic, (round(x * self.k), round(y * self.k - pic.height + 1)), pic)

    def line(self, *pts, w=0.35, ink=INK):
        self.d.line(
            [(x * self.k, y * self.k) for x, y in pts], fill=(*ink, 255), width=max(1, round(w * self.k)), joint="curve"
        )

    def rect(self, x0, y0, x1, y1, fill=None, line=None, w=0.3, r=0.0):
        box = tuple(q * self.k for q in (x0, y0, x1, y1))
        self.d.rounded_rectangle(box, r * self.k, fill=fill, outline=line, width=max(1, round(w * self.k)))

    def disc(self, x, y, r, fill):
        self.d.ellipse(tuple(q * self.k for q in (x - r, y - r, x + r, y + r)), fill=fill)

    def wave(self, x, y, w=2.4, t=0.32, ink=INK):
        """The sign for alternating current, its middle at height y; the fonts at hand lack it."""
        self.line(*[(x + w * i / 16, y - w * 0.17 * math.sin(i / 16 * 2 * math.pi)) for i in range(17)], w=t, ink=ink)

    def logo(self, x, y, h, ink=INK):
        pic = hp_art.hp_logo(round(h * self.k), ink)
        self.im.paste(pic, (round(x * self.k), round(y * self.k)), pic)
        return x + pic.width / self.k

    def maker(self, x, y, h, ink=INK, plate=None, squash=1.3):
        """The boxed hp with HEWLETT PACKARD in two lines beside it; returns where the words end."""
        e = self.logo(x, y, h, plate or ink) + h * 0.12
        out = e
        for i, s in enumerate(("HEWLETT", "PACKARD")):
            pic = art.text(s, BOLD, h * 0.50 * self.k, ink, 0)
            pic = pic.resize((round(pic.width * squash), pic.height), art.Image.LANCZOS)
            self.im.paste(pic, (round(e * self.k), round((y + h * (0.06 + 0.5 * i)) * self.k)), pic)
            out = max(out, e + pic.width / self.k)
        return out


def badge(model, w=50.0, h=8.7, over=None, k=16):
    """The metal name plate: silver on grey, the number in maroon."""
    p = Pane(w, h, k, (128, 126, 121, 255))
    p.rect(0, 0, w - 0.05, h - 0.05, None, (96, 94, 90), 0.25)
    p.maker(1.2, 1.1, 6.5, (208, 206, 199), (190, 188, 181), 1.2)
    pic = art.text(model, SANS, (5.6 if over else 5.0) * k, (84, 32, 50), 0)
    pic = pic.resize((round(pic.width * (1.06 if len(model) > 4 else 1.3)), pic.height), art.Image.LANCZOS)
    p.im.paste(pic, (round((w - 1.6) * k) - pic.width, round((h - (1.2 if over else 2.3)) * k) - pic.height), pic)
    if over:
        pic = art.text(over, SANS, 2.1 * k, (84, 32, 50), 0)
        pic = pic.resize((round(pic.width * 1.6), pic.height), art.Image.LANCZOS)
        p.im.paste(pic, (round((w - 1.7) * k) - pic.width, round(1.2 * k)), pic)
    return p.im


def glyph(kind, d, x, y, s, k, ink):
    """Marks of the keytops: cursor triangles, the open home mark, the two tab arrows."""
    a = {
        "up": ((0.5, 0), (1, 1), (0, 1)),
        "down": ((0, 0), (1, 0), (0.5, 1)),
        "left": ((0, 0.5), (1, 0), (1, 1)),
        "right": ((0, 0), (1, 0.5), (0, 1)),
    }
    if kind in a:
        d.polygon([((x + u * s) * k, (y + v * s) * k) for u, v in a[kind]], fill=ink)
    elif kind == "home":
        q = [((x + u * s) * k, (y + v * s) * k) for u, v in ((0, 0), (1, 0.25), (0.35, 1), (0, 0), (1, 0.25))]
        d.line(q, fill=ink, width=round(0.32 * k), joint="curve")
    else:
        f = -1 if kind == "tabl" else 1
        m, h = x + s * 0.95, y - s * 0.35
        d.polygon(
            [
                ((m + f * s * 0.75) * k, h * k),
                ((m - f * s * 0.45) * k, (h - s * 0.4) * k),
                ((m - f * s * 0.45) * k, (h + s * 0.4) * k),
            ],
            fill=ink,
        )
        q = (m + f * s * 0.95) * k
        d.line((q, (h - s * 0.45) * k, q, (h + s * 0.45) * k), fill=ink, width=round(0.28 * k))


def legend(spec):
    """Turns one legend of the layout into the callable that `art.keytop` wants."""
    x, y, s, what, colour, *style = spec
    ink = MAROON if colour == L.M else TEAL
    style = style[0] if style else 0
    font = {0: SANS, 1: BOLD, 2: "Nimbus Sans:bold:italic"}[style]

    def draw(d, _x, _y, k, _ink):
        if what in ("up", "down", "left", "right", "home", "tabl", "tabr"):
            glyph(what, d, x, y, s, k, ink)
            return
        f = art.font(font, s / 0.72 * k)
        for i, ln in enumerate(what.split("\n")):
            d.text((x * k, (y + i * s * 1.55) * k), ln, font=f, fill=ink, anchor="ls")

    return draw


def rear(put):
    """Legends of the computer's rear plates."""
    p = Pane(15, 13, 22)
    p.logo(7.5 - 4.45, 0.2, 5.9)
    for i, s in enumerate(("SYSTEM", "INTERFACE")):
        p.t(14.6, 9.0 + 3.0 * i, s, 1.75, at="rs")
    put("r_sys", p.im)
    p = Pane(17, 10, 22)
    p.logo(4.0, 0.2, 5.9)
    p.t(8.5, 9.4, "98550A", 2.1, at="ms")
    put("r_video", p.im)
    for n, s in (
        ("lan", "LAN"),
        ("rs", "RS-232"),
        ("spk", "SPKR"),
        ("hil", "HP-HIL"),
        ("ib", "HP-IB"),
        ("R", "R"),
        ("G", "G"),
        ("B", "B"),
    ):
        put("r_" + n, art.text(s, "Nimbus Sans", 58, INK, 2))
    p = Pane(13, 3, 22)
    p.disc(1.2, 1.5, 0.75, INK)
    p.disc(3.6, 1.5, 0.75, INK)
    p.t(5.4, 2.4, "KYBD", 1.8)
    put("r_kybd", p.im)
    # power supply cover: a sheet for its right end, in photo pixels / 4.83
    k = 12
    p = Pane(28, 111, k)

    def x(v):
        return (v - 1620) / 4.83

    def y(v):
        return (v - 125) / 4.83

    for a, s1, s2 in ((149, "120V", "5A max"), (187, "240V", "3A max")):
        p.line((x(1673), y(a)), (x(1684), y(a)), w=0.6)
        p.t(x(1688), y(a), s1, 1.9)
        p.t(x(1688), y(a + 14), s2, 1.9)
        p.wave(x(1688) + 7.2, y(a) - 0.9)
    p.line((x(1676), y(215)), (x(1745), y(215)), w=0.35)
    p.line((x(1711), y(215)), (x(1706), y(657)), w=0.35)

    def up(text, cap, cx, foot, spec=SANS):
        pic = art.text(text, spec, cap * k / 0.72, INK, 1).rotate(90, expand=True)
        p.im.paste(pic, (round(x(cx) * k - pic.width / 2), round(y(foot) * k - pic.height)), pic)

    up("FUSE 250V 8A", 1.7, 1695, 624)
    up("250W max", 1.7, 1699, 455)
    up("50/60 Hz", 1.7, 1700, 312)
    up("WARNING", 2.9, 1724, 624, "Nimbus Sans:bold:italic")
    up("For continued fire protection, replace", 1.55, 1719, 492)
    up("fuse with same type and rating.", 1.55, 1735, 492)
    put("r_psu", p.im.rotate(90, expand=True))  # lies on its side in the sheet
    p = Pane(22, 8, 18)
    p.t(11, 2.6, "FTZ-PRFNR", 1.9, at="ms")
    p.t(11, 7.2, "C-165/85", 1.9, at="ms")
    put("r_ftz", p.im)
    p = Pane(50, 26, 10)
    q = (138, 142, 146)
    p.line((9.5, 25), (39.5, 25), w=0.3, ink=q)
    p.line((9.6, 14.2), (0.6, 14.2), (25, 0.8), (49.3, 14.2), (39, 14.2), w=0.3, ink=q)
    p.line((9.5, 14.2), (9.5, 25), w=0.3, ink=q)
    p.line((39.5, 14.2), (39.5, 25), w=0.3, ink=q)
    p.t(25, 17.5, "UP", 8, q, "Nimbus Sans Narrow", "ms")
    put("r_up", p.im)


def front(put, opaque):
    p = Pane(20.5, 7.6, 16, (220, 210, 174, 255))
    p.t(2.3, 5.0, "LINE", 2.0, (120, 112, 88))
    p.wave(15.6, 4.0, 2.6, 0.3, (120, 112, 88))
    opaque("f_line", p.im)
    p = Pane(20, 4, 20)  # button out: off; button in: on
    for a, n in ((1, "I"), (11, "O")):
        p.line(
            (a, 2.8),
            (a + 1.6, 2.8),
            (a + 1.6, 1.4 if n == "O" else 2.2),
            (a + 4.0, 1.4 if n == "O" else 2.2),
            (a + 4.0, 2.8),
            (a + 5.4, 2.8),
            w=0.35,
            ink=MOULD,
        )
        p.t(a + 6.2, 2.9, n, 1.9, MOULD)
    put("f_onoff", p.im)
    p = Pane(20, 4, 20)
    p.wave(0.6, 2.1, 2.6, 0.4, MOULD)
    p.t(4.4, 3.0, "LINE ON", 1.9, MOULD, BOLD)
    put("f_lineon", p.im)
    p = Pane(11, 6.6, 16, (207, 201, 186, 255))  # the logo sunk into the keyboard and the mouse
    p.rect(0.4, 0.4, 10.6, 6.2, None, MOULD, 0.3, 0.3)
    p.d.ellipse((3.0 * 16, 0.9 * 16, 7.9 * 16, 5.7 * 16), outline=(*MOULD, 255), width=6)
    p.t(5.45, 4.2, "hp", 2.4, MOULD, "Nimbus Sans:bold:italic", "ms")
    opaque("hpsunk", p.im)


def monitor(put, opaque):
    p = Pane(60, 14, 16)
    p.t(30, 3.4, "VIDEO IN", 2.6, at="ms")
    p.line((4, 8), (4, 5.4), (56, 5.4), (56, 8), w=0.35)
    p.line((30, 5.4), (30, 8), w=0.35)
    for x, s in ((4, "R"), (30, "G"), (56, "B")):
        p.t(x, 12.6, s, 2.7, at="ms")
    put("m_video", p.im)
    put("m_ac", art.text("AC IN", SANS, 54, INK, 2))
    p = Pane(62, 7, 14)
    p.t(0.5, 2.6, "FACTORY WIRED FOR 100-120V", 1.75, squeeze=0.88)
    p.t(0.5, 6.0, "REGLE EN USINE SUR 100-120V", 1.75, squeeze=0.88)
    p.wave(32.0, 1.7)
    p.wave(32.0, 5.1)
    put("m_wired", p.im)
    k = 8.5  # the long label, 232 x 27 mm
    p = Pane(232, 27, k, (214, 214, 208, 255))
    q = "Nimbus Sans Narrow"
    p.t(2, 4.6, "WARNING", 2.7, spec=q)
    p.t(
        2,
        8.6,
        "FOR CONTINUED\nPROTECTION AGAINST\nRISK OF FIRE,\nREPLACE ONLY WITH\nSAME TYPE AND\nRATING OF FUSE.",
        1.75,
        spec=q,
    )
    p.t(27, 4.6, "ATTENTION", 2.7, spec=q)
    p.t(
        27,
        8.6,
        "POUR ASSURER UNE PROTECTION\nCONTINUE CONTRE LES RISQUES\nD'INCENDIE, NE REMPLACER QUE\nPAR UN FUSIBLE DE MEME TYPE\nET DE MEME EVALUATION.",
        1.75,
        spec=q,
    )
    p.maker(66, 1.6, 6.2)
    p.t(101, 7.4, "98752A", 3.2)
    p.t(66, 11.4, "100-120/220-240V   50/60 HZ\n         2.6/1.5A", 1.8, spec=q)
    p.d.ellipse([v * k for v in (85, 14.6, 92, 21.6)], outline=INK, width=3)
    p.t(88.5, 19.6, "UL", 2.6, at="ms", spec=BOLD)
    p.rect(74.5, 15.0, 81.5, 21.4, (*INK, 255), r=0.8)
    p.t(78, 20.0, "GS", 3.2, (214, 214, 208), BOLD, "ms")
    p.t(94, 16.4, "LISTED 13C1\nINFORMATION\nPROCESSING\nEQUIPMENT", 1.1, spec=q)
    p.d.ellipse([v * k for v in (106, 14.6, 113, 21.6)], outline=INK, width=6)
    p.t(109.5, 19.4, "SA", 2.4, at="ms", spec=BOLD)
    p.t(99, 25.4, "MADE IN JAPAN", 1.5, spec=q)
    p.t(
        119,
        5.4,
        "PRODUCT COMPLIES WITH\nRADIATION EMISSION RULES\nFOR ELECTRONIC PRODUCTS\nAPPLICABLE AT DATE OF\nMANUFACTURE.\nSONY CORPORATION\nIchinomiya, Japan",
        1.75,
        spec=q,
    )
    p.t(
        153,
        5.4,
        "WARNING: THIS EQUIPMENT GENERATES\nAND USES RADIO FREQUENCY ENERGY AND,\nIF NOT INSTALLED AND USED ACCORDING\nTO THE MANUAL, MAY CAUSE INTERFERENCE\nTO RADIO COMMUNICATIONS.",
        1.75,
        spec=q,
    )
    p.t(204, 5.4, "OPERATION MAY\nREQUIRE MEASURES\nAGAINST\nINTERFERENCE.", 1.75, spec=q)
    for x in (24.5, 64, 117, 151, 202):
        p.line((x, 1), (x, 26), w=0.3)
    opaque("m_label", p.im)
    p = Pane(14, 8, 14, (198, 198, 190, 255))
    p.rect(0, 0, 13.9, 7.9, None, INK, 0.12)
    p.t(7, 3.6, "4A", 2.3, at="ms")
    p.t(7, 7.2, "125V", 2.3, at="ms")
    opaque("m_fuse", p.im)
    p = Pane(26, 4, 20)
    for i in range(4):
        x = 2.5 + i * 6.8
        p.d.ellipse([v * 20 for v in (x - 1.2, 0.8, x + 1.2, 3.2)], outline=(*MOULD, 255), width=4)
    put("m_icons", p.im)


def disk(put, opaque):
    k = 14
    p = Pane(56, 40, k, (205, 201, 186, 255))
    p.rect(0.6, 0.6, 55.4, 39.4, None, INK, 0.2)
    p.line((0.6, 14.5), (55.4, 14.5), w=0.2)
    p.line((33.5, 0.6), (33.5, 14.5), w=0.2)
    p.t(11.5, 5.0, "LISTED\nEDP/BUSINESS\nEQUIPMENT", 1.2, at="ms")
    p.disc(27, 7.6, 5.3, (*INK, 255))
    p.t(27, 9.6, "UL", 4.2, (205, 201, 186), BOLD, "ms")
    p.d.ellipse([v * k for v in (39, 2.4, 49.4, 12.8)], outline=INK, width=20)
    p.t(44.4, 9.6, "SA", 4.2, at="ms", spec=BOLD)
    p.maker(2.4, 16.4, 5.2)
    for i, (a, b) in enumerate((("MODEL:", "7958A"), ("SERIAL:", ""), ("OPTION:", "015"))):
        p.t(2.4, 26.6 + 5.2 * i, a, 2.0)
        p.t(17.5, 26.6 + 5.2 * i, b, 2.4, (70, 66, 60), "Courier New")
    p.t(43, 37.8, "MADE IN UK", 1.1)
    opaque("d_label", p.im)
    g = (44, 150, 78)
    p = Pane(56, 27, k, (*g, 255))
    p.rect(2.5, 8.6, 53.5, 25.6, (196, 200, 194, 255), r=0.6)
    p.t(28, 4.4, "HEWLETT-PACKARD", 2.3, (214, 220, 210), BOLD, "ms", 1.0)
    p.t(28, 7.5, "RETURN TO HP WARRANTY", 1.4, (214, 220, 210), BOLD, "ms")
    p.t(28, 11.4, "COMPUTER PERIPHERALS  BRISTOL", 1.2, g, SANS, "ms")
    p.t(28, 15.6, "90 DAY WARRANTY BEGINS ON DATE OF", 1.2, g, SANS, "ms")
    p.t(5, 18.6, "HP SHIPMENT", 1.2, g)
    p.line((18, 18.8), (44, 18.8), w=0.15, ink=g)
    p.t(28, 21.2, "(CALL HP FOR SERVICE)", 1.2, g, SANS, "ms")
    p.t(28, 24.4, "Made in United Kingdom", 0.9, g, SANS, "ms")
    opaque("d_green", p.im)
    for n, s in (("d_addr", "ADDRESS"), ("d_ib", "HP-IB")):
        put(n, art.text(s, BOLD, 46, INK, 2))
    p = Pane(32, 38, 12)
    p.t(0.4, 3.0, "Meets / Entspricht\nFTZ 1046/84", 1.75, spec=BOLD)
    p.t(0.4, 13.6, "(For USA Only)", 1.45, spec=BOLD)
    p.t(
        0.4,
        18.0,
        "Complies with the\nlimits for a Class\nB computing device\npursuant to sub-\npart J of Part 15\nof FCC Rules. See\ninstructions if in-\nterference to radio\nreception is suspected.",
        1.2,
        spec=BOLD,
    )
    put("d_fcc", p.im)
    p = Pane(114, 21, 10)
    p.rect(0.4, 0.4, 113.5, 20.5, None, INK, 0.25)
    for i, (a, b) in enumerate((("CAUTION - DELICATE DEVICE!", "Refer to Owner's manual for handling recommendations."),
                                ("ATTENTION - MATERIEL FRAGILE!", "Se reporter aux conseils de manipulation contenus"),
                                ("VORSICHT - EMPFINDLICHES GERAT!", "Siehe Besitzerhandbuch fur Empfehlungen"))):  # fmt: skip
        p.t(2, 4.4 + 6.6 * i, a, 1.5, spec=BOLD)
        p.t(47, 4.2 + 6.6 * i, b, 1.3)
    p.t(47, 13.4, "dans le Manuel d'Utilisation.", 1.3)
    p.t(47, 19.6, "zur Handhabung.", 1.3)
    put("d_caution", p.im)
    p = Pane(37, 62, 11)
    y = 2.6
    for head, body in (("CAUTION", "For continued protection\nagainst fire hazard\nreplace only with same\ntype and rating of fuse."),
                       ("ATTENTION", "Pour eviter tout risque\nd'incendie, ne remplacer\nque par un fusible de\nmeme type et de memes\ncaracteristiques\nelectriques."),
                       ("VORSICHT", "Aus Sicherheitsgrunden\ndefekte Sicherungen nur\ndurch solche gleichen\nTyps und gleicher Werte\nersetzen.")):  # fmt: skip
        p.t(0.4, y, head, 1.7, spec=BOLD)
        p.t(0.4, y + 3.4, body, 1.35)
        y += 8.4 + 2.35 * body.count("\n") + 0.6
    put("d_fuse1", p.im)
    p = Pane(36, 44, 11)
    y = 2.6
    for head, body in (("WARNING", "No operator-serviceable\nparts inside. Trained\nservice personnel only."), ("ATTENTION", "Cet appareil ne doit etre\nouvert que par un\npersonnel de\nmaintenance qualifie."),
                       ("WARNUNG", "Wartung nur\nGerateservice vom\nFachmann.")):  # fmt: skip
        p.t(0.4, y, head, 1.7, spec=BOLD)
        p.t(0.4, y + 3.4, body, 1.35)
        y += 9.6 + 2.35 * body.count("\n")
    put("d_fuse2", p.im)
    for n, s in (
        ("d_volt", "VOLTAGE\nSELECTOR"),
        ("d_fuse", "FUSE\n100V - 230V"),
        ("d_line", "AC LINE\n50/60Hz\n115V-0.8A MAX.\n230V-0.5A MAX."),
    ):
        p = Pane(24, 3 + 2.6 * (s.count("\n") + 1), 14)
        for i, ln in enumerate(s.split("\n")):
            p.t(12, 2.2 + 2.6 * i, ln, 1.5, spec=BOLD, at="ms")
        put(n, p.im)


def module(put, opaque):
    """Lid print of the 46081A extension module."""
    p = Pane(82, 50, 13, (134, 133, 126, 255))
    c = (222, 221, 212)
    p.rect(0, 0, 81.9, 49.9, None, (112, 111, 105), 0.3, 2.0)
    p.rect(6.0, 6.8, 58, 14.6, None, c, 0.25)
    e = p.maker(7.0, 7.7, 6.0, c)
    p.t(e + 2.5, 13.2, "46081A", 3.6, c, "Nimbus Sans", squeeze=1.15)
    p.t(6.4, 18.6, "HP-HIL / AUDIO EXTENSION", 1.8, c, squeeze=1.2)
    p.t(6.4, 41.0, "CURRENT 25mA    12V DC       MADE IN U.S.A.", 1.1, c)
    p.t(77, 41.0, "SPEAKER 8 OHM", 1.0, c, at="rs")
    p.line((3, 42.4), (79, 42.4), w=0.2, ink=c)
    for x in (12.0, 15.2, 46.0):
        p.disc(x, 46.6, 1.0, (*c, 255))
    p.t(73, 46.0, "AUDIO", 1.8, c, at="ms", spec=BOLD)
    p.t(73, 49.0, "INPUT", 1.8, c, at="ms", spec=BOLD)
    opaque("b_lid", p.im)


def supply(k=6):
    """What shows through the slots of the power supply's cover: the perforated housing and the dark gap beside it."""
    w, h = 99.0, 118.0
    p = Pane(w, h, k, (22, 22, 24, 255))

    def x(v):
        return (v - 1272) / 4.83

    def y(v):
        return (v - 87) / 4.83

    p.rect(x(1364), 0, x(1443), y(590), (112, 116, 112, 255))
    p.rect(x(1484), 0, x(1692), h, (150, 153, 151, 255))
    p.rect(x(1444), 0, x(1484), h, (120, 121, 114, 255))
    dark = (12, 12, 13, 255)
    for i in range(40):
        for x0, r, dx, dy in ((1378, 1.4, 14.5, 14.6),):
            for j in range(6):
                if (i + j) % 2 == 0:
                    p.disc(x(x0 + j * dx), y(100 + i * dy), r, dark)
    for i in range(29):
        for j in range(8):
            if (i + j) % 2 == 0:
                p.disc(x(1494 + j * 20.5), y(100 + i * 20.6), 2.35, dark)
    p.rect(x(1364), y(246), x(1443), y(301), (196, 193, 176, 255), r=2)
    p.rect(x(1364), y(301), x(1443), y(320), (150, 147, 124, 255))
    p.rect(x(1666), y(262), x(1692), y(372), (52, 72, 58, 255))
    return p.im


def micro_ribbon(pins=12):
    """Contact face of an HP-IB socket: two rows on a black tongue."""
    s = [(0, 0, 30.5, 7.2, (12, 12, 13)), (0, 0, 27.5, 3.0, (34, 34, 36))]
    for i in range(pins):
        x = (i - (pins - 1) / 2) * 2.16
        s += [(x, 2.3, 0.9, 1.5, (182, 160, 104)), (x, -2.3, 0.9, 1.5, (202, 192, 158))]
    return pt.face_art(31.5, 8.2, slots=s)


def artwork(a):
    out, seen, solid = {}, [], []

    def put(name, pic):
        seen.append((name, pic))

    def pack(at, pics):
        for name, pic in sorted(pics, key=lambda q: -q[1].height):
            out[name] = (at.add(pic), pic.width / pic.height)

    def opaque(name, pic):
        solid.append((name, pic))

    put("cross", cross())
    rear(put)
    for sheet in (front, monitor, disk, module):
        sheet(put, opaque)
    at = art.Atlas(2048, 2048)
    pack(at, seen)
    at.im.save(f"{a}/hp370_decals.png")

    at = art.Atlas(2048, 2048, (0, 0, 0, 255), 6)
    opaque("supply", supply())
    opaque("b_spu", badge("300", over="9000"))
    opaque("b_disk", badge("7958"))
    opaque("b_mon", badge("98752A", 58.0, 9.4))
    opaque("db9", pt.face_art(17.3, 8.7, pt.rows(9)))
    opaque("ribbon", micro_ribbon())
    pack(at, solid)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/hp370_print.png")

    ks = L.keys()
    for key in ks:
        key.items = [("fn", 0, 0, 1, legend(i[4])) for i in key.items]
    out["keys"] = kb.legends(ks, f"{a}/hp370_keys.png", INK, SANS, TOPCUT)
    return out


def cross(k=30):
    im = art.Image.new("RGBA", (4 * k, 4 * k), (24, 24, 26, 0))
    d = art.ImageDraw.Draw(im)
    for q in ((1.65, 0.4, 2.35, 3.6), (0.4, 1.65, 3.6, 2.35)):
        d.rounded_rectangle([v * k for v in q], 0.2 * k, fill=(24, 24, 26, 255))
    return im
