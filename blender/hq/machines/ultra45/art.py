"""Printed matter of the Ultra 45 tower: perforation tiles, badge, plate, legends, labels, connector faces.

All of it is drawn. Positions come from Sun's straight-on photos (Sun System Handbook, Ultra45_front_zoom and
Ultra45_rear_zoom); the wording of the rear label is kept to what can be read there, without numbers of any one machine.
"""

import math

import art
from machines.ultra20.art import brand, Sheet
from machines.ultra20.ports_art import CLEAR, Face
from machines.ultra20.ports_art import cross as cross_face
from machines.ultra20.ports_art import dvi as dvi_face

INK, LEGEND, PANEL = (66, 67, 70), (92, 95, 98), (190, 194, 193)
FRONT = (-70.0, 388.0, 136.0, 22.0)  # left, bottom, width, height of the front legends, mm
IO = (46.5, 215.0, 25.0, 184.5)  # the same for the rear port plate
STRIP = (16.4, 361.0)  # rear regulatory label
SLOTS = (17.2, 128.4)
SWATCH = {
    "slate": "#46596e", "foot": "#a9b3b6", "green": "#24392a", "amber": "#3f3424", "pink": "#d0707c", "lime": "#a4c860", "out": "#a9cf98",
    "in": "#7e9edb", "pale": "#c9ccc9", "black": "#141315", "dim": "#38383b", "dimmer": "#232326", "coil": "#6e4526",
    "coilblue": "#2c4d74", "grey": "#77797c", "contact": "#9a7b45", "screw": "#8f9091", "zip": "#7ac143", "disc": "#5a6277",
    "vgab": "#3a68b8", "label": "#dfe0de", "tongue": "#2a2a2d", "lanamber": "#b09e54", "langreen": "#48805c",
}  # fmt: skip


def hex_cells(size, flat, k):
    """Distance (mm) from every pixel of a tile to the nearest hole edge, holes negative; pitch 5 mm, flat-topped."""
    import numpy as np

    w, h = size
    x, y = np.meshgrid((np.arange(w) + 0.5) / k, (np.arange(h) + 0.5) * 5.0 / h)
    best = np.full((h, w), 99.0)
    gx, gy = np.zeros((h, w)), np.zeros((h, w))
    for i in range(-1, 4):
        for j in range(-1, 3):
            dx, dy = x - i * 4.33, y - (j + 0.5 * (i % 2)) * 5.0
            for a in range(0, 360, 60):
                n = (math.sin(math.radians(a)), math.cos(math.radians(a)))
                q = dx * n[0] + dy * n[1]
                cell = np.maximum.reduce(
                    [dx * math.sin(math.radians(b)) + dy * math.cos(math.radians(b)) for b in range(0, 360, 60)]
                )
                on = (q >= cell - 1e-9) & (cell - flat / 2 < best)
                best = np.where(on, cell - flat / 2, best)
                gx, gy = np.where(on, n[0], gx), np.where(on, n[1], gy)
    return best, gx, gy


def tile(path, flat, crown, w=512, h=296):
    """One repeat (two columns) of the perforation. `crown`: the web is rounded, lit from above, as on the front."""
    import numpy as np

    ss = 3
    d, gx, gy = hex_cells((w * ss, h * ss), flat, w * ss / 8.66)
    half = (5.0 - flat) / 2
    t = np.clip(d / half, 0, 1)  # 0 at the hole's edge, 1 on the web's ridge
    edge = np.clip((d * w / 8.66) + 0.5, 0, 1)
    if crown:
        slope = np.sqrt(np.clip(1 - t, 0, 1))
        # the web below a hole leans towards it: outward normal of a web points into the hole, down the image is +gy
        light = 0.80 + 0.20 * t + 0.20 * slope * gy + 0.04 * slope * gx
    else:
        light = 0.90 + 0.10 * np.clip(t * 3, 0, 1) + 0.03 * gy * (t < 0.33)
    g = (np.clip(light, 0, 1) * 255).astype("uint8")
    im = art.Image.fromarray(np.dstack([g, g, g, (edge * 255).astype("uint8")]), "RGBA").resize((w, h), art.Image.BOX)
    im.save(path)


# --- front -------------------------------------------------------------------


def badge():
    im = art.Image.new("RGB", (960, 484), (69, 88, 109))
    px, seed = im.load(), 7
    for _ in range(26000):  # metal flakes in the paint
        seed = (seed * 1103515245 + 12345) % 2147483648
        x, y, q = (seed >> 8) % 958, (seed >> 4) // 958 % 482, (seed >> 20) % 22 - 11
        for a in (0, 1):
            for b in (0, 1):
                px[x + a, y + b] = (71 + q, 90 + q, 111 + q)
    for ink, o in (((38, 50, 65), 6), ((226, 228, 230), -4), ((168, 173, 179), 0)):  # shadow, lit edge, face
        b = brand(278, ink)
        im.paste(b, (112 + o, 74 + o), b)
    return im


def nameplate(name="Ultra 45"):
    im = art.Image.new("RGB", (880, 108), (158, 160, 161))
    d = art.ImageDraw.Draw(im)
    d.line((0, 3, 880, 3), fill=(196, 197, 198), width=6)
    d.text((440, 56), name, font=art.font("Lato:medium", 84), fill=(44, 45, 48), anchor="mm")
    return im


def front_legends(at):
    """`at` gives x of every control and the middle of the legends' row."""
    s = Sheet(*FRONT, 14, LEGEND)
    z = at["z"]
    x = at["power"]
    s.arc(x, z - 0.2, 1.95, -55, 235, 0.3)
    s.line((x, z + 0.1), (x, z + 2.3), t=0.3)
    x = at["ok"]
    s.rect(x, z, 4.3, 4.3, 0.3, 0.28)
    s.text("OK", x, z, 2.0, "Lato:black")
    x = at["fault"]
    s.line((x, z + 2.1), (x + 2.35, z - 1.9), (x - 2.35, z - 1.9), (x, z + 2.1), (x + 0.3, z + 1.6), t=0.28)
    s.line((x, z + 0.8), (x, z - 0.6), t=0.3)
    s.dot(x, z - 1.2, 0.2)
    a, b = at["usb"]
    c = (a + b) / 2
    for e, f in ((a, c - 4.0), (b, c + 4.0)):
        q = math.copysign(0.7, f - e)
        s.line((e, z - 2.9), (e, z - 0.5), (e + q * 0.3, z - 0.1), (e + q, z), (f, z), t=0.27)
    s.usb(c, z, 0.92)
    x = at["mic"]
    s.line((x, z + 1.6), (x, z + 0.3), t=1.25)
    s.dot(x, z + 1.6, 0.62)
    s.dot(x, z + 0.3, 0.62)
    s.arc(x, z + 0.3, 1.25, 0, 180, 0.24)
    s.line((x, z - 0.9), (x, z - 2.0), t=0.26)
    s.line((x - 0.8, z - 2.0), (x + 0.8, z - 2.0), t=0.26)
    x = at["phones"]
    s.arc(x, z + 0.4, 1.7, 150, 390, 0.28)
    for q in (-1, 1):
        s.line((x + q * 1.5, z - 0.4), (x + q * 1.15, z - 1.6), t=0.3)
        s.line((x + q * 1.15, z - 0.9), (x + q * 0.85, z - 2.1), t=0.75)
    return s.im


# --- rear: port plate --------------------------------------------------------


def io_legends(at):
    """`at` gives the boxes (x0, z0, x1, z1), x running to the viewer's left as on the machine."""
    s = Sheet(*IO, 11, LEGEND, True)
    for name, out in (("out", True), ("in", False)):
        x, z = at[name]
        s.arc(x + (0.9 if out else -0.9), z, 1.75, 0, 360, 0.24)
        a, b = (x + 0.9, x - 3.3) if out else (x + 3.4, x - 0.9)
        s.line((a, z), (b, z), t=0.24)
        s.line((b + 1.0, z + 0.85), (b, z), (b + 1.0, z - 0.85), t=0.24)

    def box(k):  # open on the connector's side, rounded on the other
        (x0, z0, x1, z1), r = at[k], 0.9
        s.line((x0, z1), (x1 + r, z1), (x1 + 0.25, z1 - 0.25), (x1, z1 - r), (x1, z0 + r), (x1 + 0.25, z0 + 0.25), (x1 + r, z0),
               (x0, z0), t=0.24)  # fmt: skip
        return (x0 + x1) / 2, (z0 + z1) / 2, z0, z1

    for k in ("a", "b"):
        x, _, z0, z1 = box(k)
        s.rect(x - 0.2, z1 - 8.0, 6.6, 3.3, 0.2, 0.22)
        for i, q in enumerate("1010"):
            u = x - 0.2 + 2.25 - 1.5 * i
            if q == "1":
                s.line((u, z1 - 7.1), (u, z1 - 8.9), t=0.24)
            else:
                s.arc(u, z1 - 8.0, 0.85, 0, 360, 0.22)
        s.text(k.upper(), x - 0.2, z1 - 13.9, 3.4, "Lato:bold")
        s.text(f"(TTY {k.upper()})", x + 0.2, z0 + 4.4, 2.3, "Lato:bold")
    for k in ("usb1", "usb2"):
        x, z, _, _ = box(k)
        s.usb(x, z, 0.9)
    x, z, z0, z1 = box("net")
    for top, name in ((z1 - 5.0, "0"), (z0 + 10.8, "1")):
        for q in (-1, 1):
            s.line((x + q * 1.5, top + 1.0), (x + q * 2.6, top), (x + q * 1.5, top - 1.0), t=0.26)
        for q in (-1, 0, 1):
            s.dot(x + q * 0.8, top, 0.2)
        s.text(name, x, top - 4.4, 3.0, "Lato:bold")
    s.text("10/100/1000", x, (z0 + z1) / 2, 1.0, "Lato:bold")
    return s.im


def db9():
    """Male nine-pin face standing on its end: five pins on the viewer's right, teal insulator."""
    f = Face(8.4, 17.0, (70, 122, 138))
    f.box(0, 0, 8.4, 17.0, (52, 98, 116))
    f.box(0, 0.2, 7.2, 15.6, (78, 134, 150), 1.6)
    for x, n in ((1.42, 5), (-1.42, 4)):
        for i in range(n):
            z = (i - (n - 1) / 2) * 2.77
            f.dot(x, z, 0.75, (54, 100, 116))
            f.dot(x + 0.1, z + 0.12, 0.42, (214, 198, 140))
    return f.done()


def vga():
    """HD-15 socket lying down, blue insulator, wide side up."""
    f = Face(15.6, 7.4, (44, 104, 192))
    for r in range(3):
        for c in range(5):
            x = (c - 2) * 2.29 + (0.0, 1.15, 0.0)[r] - 0.35
            z = 1.98 * (1 - r)
            f.dot(x, z, 0.66, (34, 82, 160))
            f.dot(x, z, 0.52, (14, 22, 46))
    return f.done()


def rj_pair():
    """Two sockets one above the other, latch to the viewer's right, two lights each."""
    f = Face(13.6, 30.6, (112, 112, 108), 16)
    for s in (1, -1):
        z = s * 7.3
        f.poly([(-4.3, z + 6.3), (2.6, z + 6.3), (2.6, z + 3.5), (4.0, z + 3.5), (4.0, z + 2.1), (5.0, z + 2.1), (5.0, z - 2.1),
                (4.0, z - 2.1), (4.0, z - 3.5), (2.6, z - 3.5), (2.6, z - 6.3), (-4.3, z - 6.3)], (22, 20, 22))  # fmt: skip
        for i in range(8):
            f.box(-3.2, z + 3.57 - 1.02 * i, 2.0, 0.42, (92, 78, 48))
        f.box(1.6, z, 1.6, 8.6, (32, 30, 34), 0.2)
        f.box(4.6, z + 5.3, 2.7, 2.7, (176, 158, 84), 0.2)
        f.box(4.6, z - 5.3, 2.7, 2.7, (72, 128, 92), 0.2)
        f.box(-0.8, z - 6.9, 2.6, 0.45, (216, 216, 212))
    return f.done()


def socket_usb():
    """USB A standing on its end, all black: tongue to the viewer's right."""
    f = Face(5.4, 12.6, (24, 20, 22))
    f.box(1.0, 0, 1.9, 11.0, (46, 42, 44), 0.2)
    for z in (3.5, 1.25, -1.25, -3.5):
        f.box(-0.3, z, 0.8, 1.0, (112, 92, 58), 0.1)
    return f.done()


# --- rear: labels ------------------------------------------------------------


ROWS = ((72, "PCI-E", "2", "x16 slot | x8 lanes"), (372, "PCI-E", "1", "x16 slot | x8 lanes"), (519, "PCI-E", "0", "x8 slot | x4 lanes"),
        (668, "PCI-X", "1", "100 MHz, 64 bit, 3.3V"), (819, "PCI-X", "0", "100 MHz, 64 bit, 3.3V"))  # fmt: skip


def slot_label(rows=ROWS, h=SLOTS[1], size=1.0):
    """`rows` gives the top of every frame in 980ths of 128.4 mm, and its three lines."""
    w = SLOTS[0]
    k = 9
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (196, 201, 199))
    d = art.ImageDraw.Draw(im)
    big, small, c = art.font("Lato:medium", 3.6 * k * 1.3 * size), art.font("Lato:bold", 0.93 * k * 1.36), (92, 95, 98)
    for y, a, b, t in rows:  # y in pixels of the enlarged photo, 980 of them over the strip
        y = y / 980 * SLOTS[1] * k
        q = 99 / 980 * SLOTS[1] * k
        d.rounded_rectangle((-20, y, 113 / 133 * im.width, y + q), 6, outline=c, width=3)
        x = 58 / 133 * im.width
        d.text((x, y + q * 0.29), a, font=big, fill=c, anchor="mm")
        d.text((x, y + q * 0.58), b, font=big, fill=c, anchor="mm")
        d.text((x, y + q * 0.84), t, font=small, fill=c, anchor="mm")
    return im


HEAD = ("工作站計算機 / ワークステーション", "COMPLIANCE MODEL NUMBER / 型号 :", "ELECTRICAL RATINGS / 額定 : ",
        "100V~ 12A, 50-60Hz (for Japan only)", "110-127/200-240V~ 12/6A, 50-60Hz")  # fmt: skip


def strip(head=HEAD, letter="A", trade=("Trade Name", "For Home or", "Office Use"), made="组装地：中国 / 製造地：中國",
          paper=(206, 205, 195)):  # fmt: skip
    """The regulatory label, drawn lying down: its left end is the top on the machine. Returned in two halves."""
    w, h = STRIP
    k = 11
    im = art.Image.new("RGB", (round(h * k), round(w * k)), paper)
    d = art.ImageDraw.Draw(im)
    c = (74, 73, 70)

    def text(x, y, s, mm, spec="Lato:medium", anchor="lm", ink=c):
        d.text((x * k, y * k), s, font=art.font(spec, mm * k * 1.36), fill=ink, anchor=anchor)

    def ring(x, y, rx, ry, t=0.35, a=0, b=360):
        d.arc(((x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k), a, b, fill=c, width=round(t * k))

    def frame(x0, y0, x1, y1, t=0.25, r=0.5):
        d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, outline=c, width=max(1, round(t * k)))

    def small(x, y, w):  # approval numbers too small to read in the photo: a row of strokes, no invented digits
        for i in range(int(w / 0.9)):
            d.rectangle(
                ((x + 0.9 * i) * k, (y - 0.45) * k, (x + 0.9 * i + 0.55) * k, (y + 0.45) * k), outline=c, width=2
            )

    b = brand(round(7.9 * k), c)
    im.paste(b, (round(1.2 * k), round(2.0 * k)), b)
    for y, s in zip((5.0, 7.3, 9.8, 12.0, 14.2), head, strict=True):
        spec = "Hiragino Sans GB" if any(ord(q) > 999 for q in s) else "Lato:bold"
        text(24.6, y, s, 1.25, spec)
    block = (f"This Class {letter} digital apparatus meets all requirements of the Canadian",
             "Interference-Causing Equipment Regulations.",
             f"Cet appareil numérique de la classe {letter} respecte toutes les exigences du",
             "Règlement sur le matériel brouilleur du Canada.",
             "Laite on liitettävä suojamaadoituskoskettimilla varustettuun pistorasiaan.",
             "Apparatet må tilkoples jordet stikkontakt.", "Apparaten skall anslutas till jordat uttag.")  # fmt: skip
    for i, s in enumerate(block):
        text(72.5, 2.4 + 1.95 * i, s, 1.12)
    for y, s in ((2.0, "Sun, Sun Microsystems, and the Sun logo are trademarks"), (4.4, "or registered trademarks of Sun Microsystems, Inc. in the U.S. and other countries."),
                 (7.4, "警告使用者:"), (9.7, "這是甲類的資訊產品,在居住的環境中使用時,可能會造成射頻干擾,"), (11.8, "在這種情況下,使用者會被要求採取某些適當的對策。"),
                 (14.2, "Assembled in China " + made)):  # fmt: skip
        spec = "Hiragino Sans GB" if any(ord(q) > 999 for q in s) else "Lato:medium"
        text(126, y, s, 1.15, spec)
    # approval marks; x is the distance from the label's top end, mm
    text(204.0, 4.4, "F", 6.6, "Lato:bold")
    ring(211.3, 4.4, 3.4, 3.4, 0.8, 35, 325)
    ring(211.3, 4.4, 1.8, 1.8, 0.8, 35, 325)
    for i, s in enumerate(trade):
        text(216.6, 2.2 + 1.7 * i, s, 0.95)
    frame(203, 9.6, 222, 15.6, 0.15, 0.1)
    d.pieslice((203.7 * k, 10.2 * k, 208.7 * k, 15.0 * k), 0, 360, fill=c)
    d.line(
        [(205.2 * k, 12.4 * k), (206.2 * k, 13.8 * k), (209.0 * k, 10.6 * k)],
        fill=paper,
        width=round(0.8 * k),
    )
    text(211.0, 12.7, "N218", 3.0)
    ring(227.6, 12.8, 2.9, 2.9, 0.3)
    text(227.6, 12.8, "UL", 2.6, "Lato:bold", "mm")
    text(223.6, 14.2, "c", 1.6)
    text(231.0, 14.2, "us", 1.6)
    text(234.6, 11.8, "LISTED I.T.E.", 1.1)
    small(234.6, 13.9, 11)
    text(230.0, 4.2, "P", 4.6, "Lato:black")
    ring(233.6, 4.2, 3.0, 2.6, 0.4, 30, 330)
    text(232.4, 4.4, "т", 2.6, "Lato:bold")
    small(230.4, 8.4, 4)
    for x in (241.6, 247.6):  # C and E, each half a ring
        ring(x, 4.2, 2.9, 2.9, 0.7, 60, 300)
    d.line([(245.2 * k, 4.2 * k), (247.9 * k, 4.2 * k)], fill=c, width=round(0.7 * k))
    ring(254.8, 10.8, 3.0, 3.0, 0.35)
    d.line([(251.9 * k, 10.8 * k), (257.7 * k, 10.8 * k)], fill=c, width=round(1.0 * k))
    text(251.6, 14.6, "T33012", 1.1)
    frame(262.2, 3.8, 274.4, 11.4, 0.35, 0.8)
    frame(263.0, 4.6, 273.6, 10.6, 0.25, 0.6)
    text(268.3, 7.6, "VCI", 3.6, "Lato:medium", "mm")
    frame(276.4, 3.8, 295.4, 11.4, 0.3, 0.8)
    d.line([(284.8 * k, 3.8 * k), (284.8 * k, 11.4 * k)], fill=c, width=3)
    d.polygon([(278.6 * k, 6.6 * k), (283.0 * k, 6.6 * k), (280.8 * k, 4.2 * k)], outline=c, width=4)
    text(277.2, 8.4, "Bauart geprüft", 0.8)
    text(277.2, 9.8, "TÜV Rheinland", 0.8)
    text(290.2, 7.7, "GS", 5.0, "Lato:black", "mm")
    frame(297.0, 3.8, 314.0, 11.4, 0.3, 0.8)
    d.line([(305.0 * k, 3.8 * k), (305.0 * k, 11.4 * k)], fill=c, width=3)
    d.polygon([(298.8 * k, 6.6 * k), (303.2 * k, 6.6 * k), (301.0 * k, 4.2 * k)], outline=c, width=4)
    text(297.8, 9.0, "TÜV Rheinland", 0.8)
    ring(309.6, 7.6, 3.2, 3.2, 0.5)
    ring(309.6, 7.6, 1.9, 1.9, 0.4)
    text(309.6, 7.5, "S", 2.0, "Lato:bold", "mm")
    small(305.0, 13.6, 8)
    ring(320.8, 7.4, 5.0, 3.6, 0.4)
    for i in range(3):
        ring(318.6 + 2.1 * i, 7.4, 1.7, 2.1, 0.55, 70, 290)
    small(316.4, 13.2, 8)
    ring(334.6, 7.0, 6.4, 2.6, 0.6, 150, 400)
    text(334.6, 7.6, "MIC", 3.4, "Lato:black:italic", "mm")
    small(328.6, 13.2, 11)
    x, y = 350.0, 6.6  # crossed-out bin and its bar
    frame(x - 3.0, y - 2.4, x + 2.4, y + 2.4, 0.35, 0.3)
    d.line([(x - 3.4 * 1) * k, (y - 3.0) * k, (x - 3.4) * k, (y + 3.0) * k], fill=c, width=round(0.5 * k))
    for q in (-1, 1):
        d.line([(x - 4.6) * k, (y - 4.4 * q) * k, (x + 4.6) * k, (y + 4.4 * q) * k], fill=c, width=round(0.4 * k))
    d.rectangle(((x - 4.6) * k, 13.2 * k, (x + 4.6) * k, 15.0 * k), fill=c)
    half = im.width // 2
    return im.crop((0, 0, half, im.height)), im.crop((half, 0, half * 2, im.height))


def volts():
    im = art.Image.new("RGB", (760, 184), (232, 232, 230))
    f = art.font("Lato:black", 74)
    t = art.Image.new("RGB", (1000, 120), (232, 232, 230))
    d = art.ImageDraw.Draw(t)
    s = "100/110–127/200–240V~"
    d.text((0, 60), s, font=f, fill=(48, 46, 46), anchor="lm")
    n = int(d.textlength(s, font=f))
    im.paste(t.crop((0, 0, n, 120)).resize((670, 92), art.Image.LANCZOS), (42, 48))
    for x in (0, 1):  # rounded corners: what lies beyond them has the panel's colour
        for y in (0, 1):
            m = art.Image.new("L", (22, 22), 255)
            art.ImageDraw.Draw(m).ellipse((-22 * x, -22 * y, 43 - 22 * x, 43 - 22 * y), fill=0)
            im.paste((174, 179, 177), (x * 738, y * 162), m)
    return im


# --- inside the cover, seen only when the machine is open -----------------------


def service(name="Ultra 45"):
    """Service information on the inner face of the side cover: its layout, headings and simplified drawings."""
    im = art.Image.new("RGB", (1000, 590), (186, 188, 189))
    d = art.ImageDraw.Draw(im)
    c, blue, white = (44, 44, 46), (74, 124, 184), (226, 227, 226)
    d.text((6, 10), f"Sun {name} General Service Information", font=art.font("Lato:black", 20), fill=c)
    d.text((6, 34), "NOTE: Procedures 1-5 can be performed by customers. All other procedures should only be performed by trained service personnel.",
           font=art.font("Lato:bold", 8), fill=c)  # fmt: skip
    b = brand(26, c)
    im.paste(b, (900, 20), b)

    def panel(x0, y0, x1, y1, title, n, head=c):
        d.rounded_rectangle((x0, y0, x0 + 34 + 5.6 * len(title), y0 + 14), 3, fill=head)
        d.text((x0 + 20, y0 + 7), title, font=art.font("Lato:bold", 9), fill=white, anchor="lm")
        d.rounded_rectangle((x0, y0 + 12, x1, y1), 4, fill=white, outline=c, width=2)
        for i in range(n):  # one small case or drawer a step
            u = x0 + 12 + (x1 - x0 - 20) * i / n
            v, s = (y0 + y1) / 2 - 4, min(34, (x1 - x0) / n * 0.6)
            d.polygon([(u, v), (u + s, v - 9), (u + s, v + 22), (u, v + 30)], outline=c)
            d.polygon([(u + s, v - 9), (u + s + 10, v - 5), (u + s + 10, v + 25), (u + s, v + 22)], outline=c)
            if i:
                d.line((u - 5, y0 + 20, u - 5, y1 - 8), fill=c)

    panel(10, 66, 150, 138, "Tools Required", 0)
    panel(600, 100, 720, 152, "System Status Indicators", 0)
    for x, q in ((622, white), (656, (106, 176, 60)), (690, (214, 88, 48))):
        d.ellipse((x - 6, 124, x + 6, 136), fill=q, outline=c)
    panel(740, 84, 978, 268, "Motherboard Connector Layout", 0)
    d.rectangle((790, 104, 900, 262), fill=(172, 174, 176), outline=c)
    for y in (110, 118, 194, 202):
        d.rectangle((826, y, 888, y + 5), fill=blue)
    for y in (134, 164):
        d.rectangle((842, y, 868, y + 24), fill=white, outline=c)
    d.polygon([(430, 90), (556, 66), (580, 74), (580, 200), (454, 214), (430, 204)], outline=c, fill=white, width=2)
    d.line([(430, 90), (454, 98), (580, 74)], fill=c, width=2)
    d.line((454, 98, 454, 214), fill=c, width=2)
    panel(14, 196, 450, 268, "Side Cover and Access Panel Removal", 4)
    panel(16, 278, 380, 346, "Fan Module Replacement", 4, blue)
    panel(394, 278, 606, 346, "HDD Replacement", 3, blue)
    panel(620, 278, 976, 346, "PCI Express Card Insertion", 3, blue)
    panel(20, 354, 650, 420, "DIMM Replacement", 6, blue)
    panel(664, 354, 970, 420, "DVD Module Replacement", 3, blue)
    panel(26, 428, 452, 494, "Power Supply Replacement", 5, blue)
    panel(466, 428, 716, 494, "Fan Backplane Replacement", 3, blue)
    panel(730, 428, 964, 494, "DVD Drive Replacement", 2, blue)
    panel(28, 502, 400, 570, "Motherboard Replacement", 4, blue)
    panel(414, 502, 800, 570, "Disk Backplane Replacement", 5, blue)
    return im


def artwork(a, front_at, io_at):
    """Writes u45_*.png; returns the rects of the tower's own two sheets."""
    tile(f"{a}/u45_front.png", 4.12, True)
    tile(f"{a}/u45_rear.png", 3.95, False)
    out = {}

    def put(atlas, name, pic):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    ink = art.Atlas(2048, 1536)
    io = io_legends(io_at)
    put(ink, "io", io.rotate(90, expand=True))
    put(ink, "side", brand(560, INK))
    put(ink, "front", front_legends(front_at))
    for name, fn in CLEAR.items():
        put(ink, name, fn())
    put(ink, "clear", art.Image.new("RGBA", (24, 24), (38, 40, 46, 92)))
    ring = art.Image.new("RGBA", (128, 128), (*PANEL, 0))
    art.ImageDraw.Draw(ring).ellipse((4, 4, 124, 124), outline=(150, 153, 152, 150), width=9)
    put(ink, "ring", ring.resize((48, 48), art.Image.LANCZOS))
    ink.im.save(f"{a}/u45_ink.png")
    pr = art.Atlas(2048, 2048, (190, 192, 192, 255))
    top, low = strip()
    for name, pic in (("strip1", top), ("strip2", low), ("service", service()), ("badge", badge()), ("name", nameplate()),
                      ("volts", volts()), ("slots", slot_label().rotate(90, expand=True)), ("dvi", dvi_face()), ("vga", vga()),
                      ("db9", db9()), ("rj2", rj_pair()), ("usbk", socket_usb()), ("cross", cross_face())):  # fmt: skip
        put(pr, name, pic.convert("RGB"))
    for name, c in SWATCH.items():
        put(pr, "sw_" + name, art.Image.new("RGB", (16, 16), c))
    pr.im.convert("RGB").save(f"{a}/u45_print.png")
    return out
