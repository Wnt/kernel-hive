"""Printed matter of the T500's rear panel: port label, audio bands, connector faces, bar code, fan label.

The label is drawn upright and laid on its side in the atlas (`TURN`), which packs better.
Places are the measured ones of xpst_rear.py: u from the left seen from behind, z above the sheet's foot.
"""

import random

import art
import ports

from machines.xpst_art import INK, Sheet, emboss

PURPLE, GREEN, BLUE, RED, PAPER = (78, 66, 158), (88, 160, 134), (47, 74, 166), (170, 46, 48), (204, 198, 202)
WHITE = (232, 232, 236)
LABEL = (-5.5, 32.6, 185.0, 300.3)  # u0, u1, z0, z1
AUDIO = (-5.5, 16.6, 149.0, 185.2)


def trident(s, x, y, w, ink):
    s.line([(x, y), (x + w, y)], 0.22, ink)
    s.oval(x, y, 0.75, ink=PAPER, t=0.22, line=ink)
    s.poly([(x + w + 0.9, y), (x + w - 0.5, y - 0.65), (x + w - 0.5, y + 0.65)], ink)
    s.line([(x + 1.6, y), (x + 3, y - 1.4), (x + 4.4, y - 1.4)], 0.22, ink)
    s.oval(x + 4.8, y - 1.4, 0.45, ink=ink)
    s.line([(x + 2.8, y), (x + 4.1, y + 1.4), (x + 5.2, y + 1.4)], 0.22, ink)
    s.rect(x + 5.2, y + 0.9, x + 6.2, y + 1.9, PAPER, 0.2, ink)


def port_label():
    u0, u1, z0, z1 = LABEL
    s = Sheet(u1 - u0, z1 - z0, 16, PAPER)

    def p(u, z):
        return u - u0, z1 - z

    a, b = p(12.2, 280)
    s.rect(0, 0, a, b, PURPLE)
    s.rect(a, 0, s.w, b, GREEN)
    # keyboard and mouse symbols under their sockets
    x, y = p(1.2, 281.9)
    s.rect(x, y - 1.5, x + 7, y + 1.5, t=0.18, line=WHITE)
    for j in range(3):
        for i in range(6):
            if j < 2 or i in (0, 5):
                s.rect(x + 0.6 + i * 1.02, y - 1.1 + j * 0.8, x + 1.2 + i * 1.02, y - 0.6 + j * 0.8, WHITE)
    s.rect(x + 1.7, y + 0.5, x + 5.2, y + 1.0, WHITE)
    x, y = p(18.4, 281.9)
    s.rect(x, y - 1.4, x + 4.4, y + 1.4, t=0.18, line=WHITE, r=0.4)
    s.rect(x + 0.4, y - 1.0, x + 1.5, y - 0.1, WHITE)
    s.rect(x + 0.4, y + 0.2, x + 1.5, y + 1.0, WHITE)
    s.line([(x, y), (x - 1.2, y - 0.3), (x - 2.2, y - 1.5)], 0.18, WHITE)
    s.rect(*p(26.6, 291.0), p(28.6, 0)[0], p(0, 289.9)[1], WHITE)
    s.text(*p(14.4, 272.0), 3.4, "USB", "Nimbus Sans:bold", wide=1.22)
    trident(s, *p(15.6, 269.4), 6.6, INK)
    s.text(*p(1.3, 260.9), 2.5, "1", "Nimbus Sans:bold", anchor="ms", wide=1.2)
    s.text(*p(10.1, 260.9), 2.5, "2", "Nimbus Sans:bold", anchor="ms", wide=1.2)
    # serial: |O|O|, printer, joystick
    x, y = p(13.2, 247.8)
    for i in range(3):
        s.line([(x - 1.9, y + 4.4 * i), (x + 1.9, y + 4.4 * i)], 0.24)
    for i in range(2):
        s.oval(x, y + 2.2 + 4.4 * i, 1.55, 1.35, t=0.24)
    x, y = p(23.3, 256.4)
    s.rect(x - 3.4, y - 0.4, x + 3.4, y + 2.4, t=0.26)
    s.rect(x - 1.9, y - 4.0, x + 1.9, y + 1.1, PAPER, 0.26)
    s.poly([(x + 0.7, y - 4.2), (x + 2.1, y - 4.2), (x + 2.1, y - 2.7)], PAPER)
    s.line([(x + 0.7, y - 3.9), (x + 1.8, y - 2.7)], 0.26)
    for i in range(3):
        s.line([(x - 1.1, y - 2.5 + i), (x + (0.2 if i == 0 else 1.1), y - 2.5 + i)], 0.26)
    x, y = p(23.4, 191.6)
    s.line([(x - 1.6, y - 1.2), (x + 0.6, y + 0.4)], 0.9)
    s.line([(x - 1.6, y - 1.2), (x + 0.6, y + 0.4)], 0.42, PAPER)
    s.line([(x - 1.4, y + 1.0), (x + 0.5, y - 0.6), (x + 2.1, y + 0.6), (x + 0.2, y + 2.0), (x - 1.4, y + 1.0)], 0.3)
    s.oval(x - 1.8, y - 1.3, 0.6, t=0.24)
    for i, c in enumerate("ABCD"):
        x, y = p(-0.3 + 3.8 * i, 188.4)
        s.oval(x, y, 1.05, ink=(84, 78, 82))
        s.text(x + 0.2, y + 2.7, 1.75, c, "Nimbus Sans:bold", anchor="ms", wide=1.1)
    return s.done().rotate(90, expand=True)


def audio_label():
    u0, u1, z0, z1 = AUDIO
    s = Sheet(u1 - u0, z1 - z0, 16, GREEN)
    s.rect(0, 12.06, s.w, 24.1, BLUE)
    s.rect(0, 24.1, s.w, s.h, RED)

    def waves(x, y, back):
        for i in range(2):
            q = 1.6 + 1.1 * i
            s.arc(x, y, q, 130 if back else 130, 230, 0.32, WHITE)
        s.line([(x + 0.2, y), (x + 5.2, y)], 0.3, WHITE)
        a = x + 1.0 if back else x + 5.6
        t = 1.3 if back else -1.3
        s.poly([(a, y), (a + t, y - 0.8), (a + t, y + 0.8)], WHITE)
        s.line([(x + 2.6, y - 1.5), (x + 2.6, y + 1.5)], 0.35, WHITE)
        s.arc(x + 1.6, y, 2.1, -45, 45, 0.3, WHITE)

    waves(16.2, 6.1, False)
    waves(16.2, 18.1, True)
    x, y = 17.6, 30.0
    s.rect(x - 0.95, y - 2.6, x + 0.95, y + 0.9, WHITE, r=0.95)
    s.arc(x, y + 0.2, 1.7, 0, 180, 0.3, WHITE)
    s.line([(x, y + 1.9), (x, y + 2.9)], 0.3, WHITE)
    s.line([(x - 1.3, y + 2.9), (x + 1.3, y + 2.9)], 0.3, WHITE)
    return s.done()


def barcode():
    """The tag label, 36.5 x 17.5 mm: bars drawn at random, the tag's own text left out."""
    s = Sheet(36.5, 17.5, 14, (206, 199, 178))
    rnd, x = random.Random(500), 4.4
    while x < 32:
        w = rnd.choice((0.22, 0.22, 0.45, 0.62))
        s.rect(x, 1.3, x + w, 6.6, INK)
        x += w + rnd.choice((0.25, 0.25, 0.5))
    return s.done()


def fan_label():
    """Case-fan motor label seen through the guard: green field, pale rim, a few lines of type."""
    s = Sheet(44, 44, 8, (206, 210, 204))
    s.rect(14, 0, 31, 44, (44, 122, 76))
    for i, t in enumerate(("DC BRUSHLESS", "DC 12V", "0.16 A", "FAN")):
        s.text(22.5, 9 + 3.4 * i, 2.5, t, "Nimbus Sans:bold", WHITE, "ms")
    s.text(7, 13, 3.4, "NMB", "Nimbus Sans:bold", (44, 122, 76), "ms")
    s.text(37, 13, 2.6, "UL", "Nimbus Sans:bold", (44, 122, 76), "ms")
    return s.done()


def selector():
    """Slide of the mains selector set to 230: red, the figure on its side, 18 x 8 mm."""
    s = Sheet(18, 8, 30, (196, 52, 42))
    s.rect(0, 0, 9.6, 8, (168, 38, 32))
    for x in (1.2, 3.4, 5.6, 7.8):
        s.rect(x, 0, x + 1.1, 8, (206, 66, 54))
    t = art.text("230", "Nimbus Sans", 4.0 * s.k, (240, 226, 220), 2).rotate(90, expand=True)
    s.im.paste(t, (round(11.4 * s.k), round((4 - t.height / s.k / 2) * s.k)), t)
    return s.done()


def rating_tower():
    """The tower's own label under the foot, 74 x 70 mm: wording and marks as far as they can be read, no serial number,
    no date and no tag."""
    paper = (212, 209, 200)
    s = Sheet(74, 70, 10, paper)
    b = "Nimbus Sans:bold"
    s.text(23, 4.4, 2.3, "DELL COMPUTER CORPORATION", b)
    for i, t in enumerate(("Volts: 115/230 V~", "Amps: 6.0/3.0A", "Hz: 60/50", "IC Class B ICES-3", "FCC Class: B")):
        s.text(2.6, 9.4 + 3.5 * i, 2.6, t, b)
    s.text(29, 14.4, 7.4, "F", b, anchor="ms", wide=0.9)  # FCC mark
    s.arc(34.2, 11.9, 3.4, 45, 315, 1.0)
    s.arc(34.2, 11.9, 1.8, 45, 315, 0.8)
    s.text(40, 9.4, 1.9, "Tested To Comply")
    s.text(40, 11.8, 1.9, "With FCC Standards")
    s.text(40, 14.8, 2.1, "FOR HOME OR OFFICE USE", b)
    s.text(6.5, 32.4, 3.6, "NOM", b, anchor="ms")
    s.line([(2.6, 28.8), (10.4, 28.8)], 0.35)
    s.rect(14, 28.2, 23, 33.8, t=0.4, r=2.4)
    s.rect(15.2, 29.4, 21.8, 32.6, t=0.3, r=1.4)
    s.text(18.5, 32.2, 2.8, "VCCI", "Nimbus Sans:oblique", anchor="ms", wide=0.9)
    s.rect(26, 28, 32.4, 34, t=0.3)
    s.line([(30.8, 28.8), (27.8, 31.6), (28.6, 33.2), (31.2, 32.2), (29.4, 30.4)], 0.55)
    s.rect(36, 28.2, 48.6, 33.8, t=0.35, r=0.8)
    s.text(39.4, 32.2, 3.0, "TÜV", b, anchor="ms")
    s.rect(42.6, 28.2, 48.6, 33.8, INK, r=0.8)
    s.text(45.6, 32.8, 4.4, "GS", b, paper, "ms")
    s.oval(56, 31, 2.9, t=0.75)
    s.text(56.3, 32.1, 3.1, "SA", b, anchor="ms")
    s.oval(65.6, 31, 3.1, t=0.4)
    s.text(64.6, 31.8, 3.6, "U", anchor="ms")
    s.text(66.6, 32.9, 3.6, "L", anchor="ms")
    s.text(64, 37.2, 1.5, "LISTED")
    for i, t in enumerate(("This device complies with part 15 of the FCC Rules. Operation is subject to",
                           "the following two conditions: (1) this device may not cause harmful",
                           "interference, and (2) this device must accept any interference received.")):  # fmt: skip
        s.text(2.6, 40.4 + 2.4 * i, 1.75, t)
    s.text(28, 50.4, 2.1, "DELL COMPUTER CORPORATION", b)
    s.text(34, 53.4, 2.1, "WWW.DELL.COM", b)
    s.arc(6.0, 60, 2.9, 95, 265, 0.8)
    s.arc(12.2, 60, 2.9, 95, 265, 0.8)
    s.line([(9.4, 60), (11.8, 60)], 0.8)
    s.oval(20.6, 60, 3.6, t=0.55)
    s.line([(18.0, 57.4), (23.2, 62.6)], 0.55)
    s.text(20.6, 61.4, 3.8, "T", b, anchor="ms")
    s.line([(31, 56.2), (26.8, 63.2), (35.2, 63.2), (31, 56.2)], 0.65)
    s.line([(31, 58.8), (31, 61.4)], 0.6)
    s.oval(43, 59.4, 3.0, t=0.9)
    s.text(43, 60.4, 2.2, "NEMKO", b, anchor="ms", wide=0.8)
    return s.done()


def hd15():
    """Mating face of the blue VGA receptacle."""
    h = [((i - 2) * 2.29 + (0.57 if j != 1 else -0.57), 1.98 * (1 - j), 0.52) for j in range(3) for i in range(5)]
    return ports.face_art(17.3, 8.7, h, bg=(38, 62, 150))


def minidin():
    """Face of the PS/2 sockets: they lie on their side, key and gap towards three o'clock."""
    pins = [(-2.4, -1.3), (-2.4, 1.3), (-0.5, -2.9), (-0.5, 2.9), (1.9, -2.3), (1.9, 2.3)]
    dark = (4, 4, 5)
    return ports.face_art(
        9.0, 9.0, [(x, z, 0.5) for x, z in pins], [(0.9, 0, 2.2, 1.3, dark), (4.0, 0, 1.0, 1.9, dark)], bg=(44, 44, 48)
    )


def usb_face():
    """Tongue and dark well of an upright USB receptacle, 5.6 x 13.6 mm; the tongue is on the right."""
    s = Sheet(5.6, 13.6, 24, (26, 26, 28))
    s.rect(2.5, 1.0, 4.9, 12.6, (206, 203, 194))
    for i in range(4):
        s.rect(2.3, 2.2 + 2.5 * i, 2.6, 3.4 + 2.5 * i, (150, 128, 80))
    return s.done()


def nick(s, o, c):
    s.line([(0.6 + o, 1.6 + o), (2.5 + o, 0.6 + o), (4.4 + o, 1.6 + o), (2.5 + o, 2.4 + o), (0.6 + o, 1.6 + o)], 0.3, c)


def plug_mark(s, o, c):
    s.rect(1 + o, 1.4 + o, 5 + o, 4.2 + o, t=0.26, line=c, r=1.0)
    s.line([(5 + o, 2.8 + o), (6.6 + o, 2.8 + o), (7.4 + o, 1.4 + o)], 0.26, c)


def add(put):
    put("ports", port_label())
    put("audio", audio_label())
    put("rating_t", rating_tower())
    put("barcode", barcode())
    put("fanlabel", fan_label())
    put("selector", selector())
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)))
    put("da15", ports.face_art(25.6, 8.7, ports.rows(15)))
    put("hd15", hd15())
    put("usb", usb_face())
    put("minidin", minidin())
    s = Sheet(5, 5, 30, (178, 178, 176))
    s.line([(1.1, 2.5), (3.9, 2.5)], 0.7, (52, 52, 54))
    s.line([(2.5, 1.1), (2.5, 3.9)], 0.7, (52, 52, 54))
    put("crossp", s.done())


def add_clear(put):
    grey = {"deep": (70, 70, 72, 200), "light": (226, 226, 224, 200)}
    put("nick", emboss(5, 3, nick, 20, 0.14, **grey))
    put("plugmark", emboss(8, 5.6, plug_mark, 24, 0.1, deep=(16, 60, 54, 230), light=(110, 190, 178, 230)))
    s = Sheet(5, 5, 20, (28, 28, 30, 0))
    s.line([(0.9, 2.5), (4.1, 2.5)], 0.95, (28, 28, 30, 255))
    s.line([(2.5, 0.9), (2.5, 4.1)], 0.95, (28, 28, 30, 255))
    put("cross", s.done())
