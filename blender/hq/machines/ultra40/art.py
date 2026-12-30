"""Printed matter of the Ultra 40 tower. The case, badge and approvals label are the Ultra 45's; this draws what is different:
name plate, port plate, slot label, the wording of the label, and the faces of the optical and stereo sockets.

Read off Sun's Ultra40_rear_zoom.jpg and Ultra40_front_zoom.jpg (System Handbook); nothing of the photos is in here.
"""

import art
from machines.ultra20.art import brand, Sheet
from machines.ultra20.ports_art import CLEAR, Face
from machines.ultra20.ports_art import cross as cross_face
from machines.ultra20.ports_art import dvi as dvi_face

from machines.ultra45 import art as sister

LEGEND, FIELD = (96, 103, 110), (163, 173, 180)
SWATCH = {
    "rose": "#d9857f",
    "orange": "#e28d45",
    "white": "#d9dad8",
    "coal": "#464648",
    "amberjack": "#d99a35",
    "bracket": "#47484a",
}
HEAD = ("工作站计算机 / 工作站計算機", "COMPLIANCE MODEL NUMBER (型号/型號): 500", "ELECTRICAL RATINGS (输入/輸入):",
        "100V~ 12A, 50-60Hz (for Japan only)", "110-127/200-240V~ 10/6A, 50-60Hz")  # fmt: skip
SMALL = {"3": "ME:X16 | EE:X16", "2": "ME:X8 | EE:X4", "1": "ME:X16 | EE:X16", "0": "ME:X8 | EE:X4"}
# frames of the slot label: tops 20.1 mm apart, in the 980ths of 128.4 mm the shared drawing counts in
ROWS = [(72.5 + 153.2 * i, a, b, t) for i, (a, b, t) in enumerate(
    [("PCI-E", n, SMALL[n]) for n in "321"] + [("PCI", n, "33/32 MHz") for n in "10"] + [("PCI-E", "0", SMALL["0"])])]  # fmt: skip


def io_legends(io):
    """The printed blue-grey field of the port plate with its signs; x runs to the viewer's left as on the machine."""
    s = Sheet(*io, 11, LEGEND, True)
    s.d.rounded_rectangle((0, 0, s.im.width - 1, s.im.height - 1), 12, fill=(*FIELD, 255))
    for x, z, out in ((65.1, 396.9, False), (52.1, 380.5, True)):
        s.arc(x + (0.9 if out else -0.9), z, 1.75, 0, 360, 0.26)
        a, b = (x + 0.9, x - 3.0) if out else (x + 3.1, x - 0.9)
        s.line((a, z), (b, z), t=0.26)
        s.line((b + 1.0, z + 0.85), (b, z), (b + 1.0, z - 0.85), t=0.26)
    s.mic(52.8, 397.4)
    for t, x, z in (
        ("CENTER", 65.0, 380.2),
        ("SIDE", 64.9, 363.9),
        ("BACK", 52.5, 363.9),
        ("OPTICAL", 65.6, 334.3),
        ("COAX", 52.2, 334.3),
    ):
        s.text(t, x, z, 2.4, "Lato:bold")
    # frame round the digital sockets, open where its name stands
    x0, x1, z0, z1 = 46.2, 72.4, 318.0, 350.3
    s.line((63.6, z1), (x1 - 0.8, z1), (x1, z1 - 0.8), (x1, z0 + 0.8), (x1 - 0.8, z0), (x0 + 0.8, z0), (x0, z0 + 0.8), (x0, z1 - 0.8),
           (x0 + 0.8, z1), (54.2, z1), t=0.26)  # fmt: skip
    s.text("SPDIF", 58.9, z1, 2.4, "Lato:bold")
    for z, word in ((342.3, "OUT"), (326.3, "IN")):
        s.line((61.4, z), (59.9, z), t=0.24)
        s.line((57.5, z), (56.4, z), t=0.24)
        for i, c in enumerate(word):
            s.text(c, 58.7, z + ((len(word) - 1) / 2 - i) * 3.0, 2.5, "Lato:bold")

    def box(a, b, lo, hi):  # open on the sockets' side
        s.line((a, hi), (b + 0.8, hi), (b, hi - 0.8), (b, lo + 0.8), (b + 0.8, lo), (a, lo), t=0.26)

    box(55.4, 47.6, 282.0, 315.8)
    for z, name in ((311.0, "1"), (291.9, "0")):
        for q in (-1, 1):
            s.line((51.9 + q * 1.4, z + 0.9), (51.9 + q * 2.4, z), (51.9 + q * 1.4, z - 0.9), t=0.26)
        for q in (-1, 0, 1):
            s.dot(51.9 + q * 0.75, z, 0.2)
        s.text(name, 51.9, z - 4.1, 2.9, "Lato:bold")
    s.text("10/100/1000", 51.9, 299.0, 1.0, "Lato:bold")
    box(56.8, 47.0, 223.7, 274.4)
    s.usb(52.2, 248.6, 0.9)
    return s.im


def shutter(c, dark):
    """Coloured flap of an optical socket: two corners cut on the viewer's left, crossed by its parting lines."""
    f = Face(7.0, 7.8, (30, 30, 32), 16)
    f.poly([(-1.9, 3.25), (3.2, 3.25), (3.2, -3.25), (-1.9, -3.25), (-3.1, -2.1), (-3.1, 2.1)], c)
    f.line([(-3.1, 0), (3.2, 0)], dark, 0.24)
    f.line([(0, 3.25), (0, -3.25)], dark, 0.24)
    for z in (3.5, -3.5):
        f.box(0, z, 1.3, 0.7, (24, 24, 26), 0.1)
    return f.done()


def stereo():
    """Three-pin mini-DIN of a stereo-glasses connector: square key above, three contacts, notches in the insert's rim."""
    f = Face(9.4, 9.4, (26, 24, 26))
    f.dot(0, 0, 3.75, (66, 64, 69))
    for x, z, w, h in ((-3.0, 2.7, 1.7, 1.5), (3.0, 2.7, 1.7, 1.5), (0, -3.4, 1.8, 0.9)):
        f.box(x, z, w, h, (26, 24, 26))
    f.box(0, 1.65, 1.6, 1.9, (18, 16, 19), 0.1)
    for x, z in ((-2.45, 0.65), (2.45, 0.65), (0, -1.2)):
        f.dot(x, z, 0.5, (22, 20, 23))
    return f.done()


def artwork(a, io):
    """Writes the tower's two sheets and the two tiles under the names ultra45.materials reads."""
    sister.tile(f"{a}/u45_front.png", 4.12, True)
    sister.tile(f"{a}/u45_rear.png", 3.95, False)
    out = {}

    def put(atlas, name, pic):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    ink = art.Atlas(2432, 1024)
    put(ink, "io", io_legends(io).rotate(90, expand=True))
    put(ink, "side", brand(560, sister.INK))
    for name, fn in CLEAR.items():
        put(ink, name, fn())
    put(ink, "clear", art.Image.new("RGBA", (24, 24), (38, 40, 46, 92)))
    ring = art.Image.new("RGBA", (128, 128), (*sister.PANEL, 0))
    art.ImageDraw.Draw(ring).ellipse((4, 4, 124, 124), outline=(150, 153, 152, 150), width=9)
    put(ink, "ring", ring.resize((48, 48), art.Image.LANCZOS))
    ink.im.save(f"{a}/u45_ink.png")
    pr = art.Atlas(2048, 2048, (190, 192, 192, 255))
    top, low = sister.strip(
        HEAD, "B", ("Trade name:", "Sun Ultra 40", "CMN: 500"), "制造地:中国 / 製造地:中國", (232, 232, 230)
    )
    for name, pic in (("strip1", top), ("strip2", low), ("service", sister.service("Ultra 40")), ("badge", sister.badge()),
                      ("name", sister.nameplate("Ultra 40")), ("volts", sister.volts()),
                      ("slots", sister.slot_label(ROWS, 132.4, 0.9).rotate(90, expand=True)), ("dvi", dvi_face()), ("svid", stereo()),
                      ("rj2", sister.rj_pair()), ("usbk", sister.socket_usb()), ("cross", cross_face()),
                      ("optout", shutter((150, 205, 160), (74, 112, 82))), ("optin", shutter((190, 84, 104), (112, 44, 58)))):  # fmt: skip
        put(pr, name, pic.convert("RGB"))
    for name, c in (sister.SWATCH | SWATCH).items():
        put(pr, "sw_" + name, art.Image.new("RGB", (16, 16), c))
    pr.im.convert("RGB").save(f"{a}/u45_print.png")
    return out
