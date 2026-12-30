"""Printed matter of the IBM z14: the fronts of its drawers, drawn after IBM's line drawings and the photographs. All drawn here."""

from art import Image

from machines.ibmz14 import drawart as front
from machines.ibmz14 import layout as lay
from machines.ibmz14 import rearart as rear
from machines.ibmz14.pic import C, FLAT, look, Pic

K = front.K
SIZE = (4096, 2752)


def inlet():
    """The two mains sockets beside the bulk power enclosure."""
    p = Pic(59, 350, 2.0, "black")
    for z0, n in ((175, 1), (0, 2)):
        p.honey(2, z0 + 105, 57, z0 + 172, 6, 2.2)
        p.honey(2, z0 + 4, 57, z0 + 34, 6, 2.2)
        p.box(8, z0 + 92, 51, z0 + 103, "black", 2, "grey")
        p.text(f"J 0{n}", 30, z0 + 97.5, 7)
        p.disc(30, z0 + 62, 27, "black2", "grey", 1.6)
        p.disc(30, z0 + 62, 20, "dark", "grey", 1)
        for x, z in ((20, 68), (40, 68), (20, 52), (40, 52)):
            p.disc(x, z0 + z, 3.4, "gold")
    return p


def tray():
    """The steel of the console tray round display and keyboard: holes, wing with its row of large holes, the inspection dots."""
    x0, x1, z0, z1 = lay.TRAY
    w, h = x1 - x0, z1 - z0
    p = Pic(w, h, 1.5, "black")
    top = h
    for x in (30, 118, 210, 236, 470, 494):
        p.disc(x, top - 36, 5.5, "dark", "black2", 1)
    p.box(292, top - 48, 334, top - 14, "void", 1)
    for x in (222, 266):
        p.box(x - 10, top - 28, x + 10, top - 16, "void", 5)
    for i in range(18):
        z = top - 118 - i * 33.5
        p.disc(w - 24, z, 12, "void", "black2", 1)
        if i % 4 == 0:
            p.disc(w - 45, z - 14, 5, "white")
            p.disc(w - 45, z - 14, 1.8, "ink")
    for i in range(6):
        p.disc(w - 26, top - 16 - i * 13, 3.6, ((230, 122, 36), 0.4, 0))
        p.disc(w - 14, top - 16 - i * 13, 4, "dark", "grey", 0.8)
    for x in (w - 62, w - 74):
        p.box(x, 8, x + 2.4, h - 8, "dark")
    z = 270
    for x in (72, 122, 200, 250, 326, 372):
        p.disc(x, z, 18, "void", "black2", 1)
    p.disc(252, z + 46, 3.6, ((230, 122, 36), 0.4, 0))
    p.box(300, z + 40, 336, z + 62, "void", 1, "black2", 2)
    for i in range(6):
        p.disc(20, 40 + i * 44, 16, "void", "black2", 1)
        p.disc(w - 96, 40 + i * 44, 14, "void", "black2", 1)
    p.box(58, 190, 502, 246, "black2", 1)
    for x in (80, 224, 362):
        p.box(x, 200, x + 84, 238, "void", 5)
    return p


def bezel():
    x0, x1, z0, z1 = lay.BEZEL
    p = Pic(x1 - x0, z1 - z0, K, ((19, 19, 21), 0.45, 0))
    for i in range(6):
        x = 322 + i * 16.5
        p.disc(x, 62, 3.6, ((19, 19, 21), 0.45, 0), "grey", 0.8)
        p.disc(x, 62, 1.2, "grey")
    p.line([(396, 68), (396, 56)], "pale", 1)
    return p


KEYCOLS = 15.0
ARROWS = {"\u2191": (0, 1), "\u2193": (0, -1), "\u2190": (-1, 0), "\u2192": (1, 0)}
ROWS = [
    ("Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 PrtSc Pause".split(), [1] * 15), ("` 1 2 3 4 5 6 7 8 9 0 - = Backspace".split(), [1] * 13 + [2]),
    ("Tab Q W E R T Y U I O P [ ] \\".split(), [1.5] + [1] * 12 + [1.5]), ("Caps A S D F G H J K L ; ' Enter".split(), [1.8] + [1] * 11 + [2.2]),
    ("Shift Z X C V B N M , . / Shift \u2191 End".split(), [2.3] + [1] * 10 + [1.7, 1, 0]), ("Ctrl Win Alt _ Alt Ctrl \u2190 \u2193 \u2192".split(), [1.4, 1.1, 1.2, 5.8, 1.2, 1.3, 1, 1, 1]),
]  # fmt: skip


def key_boxes():
    """Keycaps of the console keyboard as (legend, x0, z0, x1, z1), in mm from the lower left corner of its plate."""
    w, h = lay.KEYS[1] - lay.KEYS[0], lay.KEYS[3] - lay.KEYS[2]
    pitch, top, out = 288 / KEYCOLS, h - 5, []
    for j, (names, wide) in enumerate(ROWS):
        x, z = 5.0, top - (j + 1) * 19.6
        for s, u in zip(names, wide):
            if u:
                out.append((s, x + 0.8, z + 1, x + u * pitch - 0.8, z + 18.6))
                x += u * pitch
    for j, row in enumerate(("NumLk / * -", "7 8 9 +", "4 5 6 +", "1 2 3 Ent")):
        for i, s in enumerate(row.split()):
            x, z = 300 + i * 20, top - (j + 1) * 15.4
            out.append((s, x + 0.8, z + 1, x + 19.2, z + 14.6))
    return [q for q in out if q[3] < w and q[2] > 0]


def keyboard():
    w, h = lay.KEYS[1] - lay.KEYS[0], lay.KEYS[3] - lay.KEYS[2]
    k = K * 1.7
    p = Pic(w, h, k, "dark")
    for s, x0, z0, x1, z1 in key_boxes():
        p.box(x0, z0, x1, z1, ((32, 32, 34), 0.5, 0), 1.6, ((52, 52, 56), 0.5, 0), 0.5)
        if s in ARROWS:
            (a, b), x, z = ARROWS[s], (x0 + x1) / 2, (z0 + z1) / 2
            p.poly(
                [
                    (x + 2.6 * a, z + 2.6 * b),
                    (x - 1.4 * a + 2 * b, z - 1.4 * b + 2 * a),
                    (x - 1.4 * a - 2 * b, z - 1.4 * b - 2 * a),
                ],
                "pale",
            )
        elif s not in ("_", "Win"):
            p.text(s, x0 + 3, z1 - 3, 4.4 if len(s) == 1 else 2.6, "pale", a="lt")
    p.box(300, 8, 380, 58, ((26, 26, 28), 0.4, 0), 2, ((60, 60, 64), 0.5, 0), 0.6)
    p.line([(300, 19), (380, 19)], ((60, 60, 64), 0.5, 0), 0.6)
    p.line([(340, 19), (340, 8)], ((60, 60, 64), 0.5, 0), 0.6)
    return p


def strip():
    """Yellow strip of warnings along the top of the opening; its small print is not readable in the photograph and stays grey rows."""
    p = Pic(520, 50, K, "yellow")
    for x in (26, 62, 118, 470, 500):
        p.warn(x, 26, 30 if x < 100 else 20)
    for i, (a, b) in enumerate(((140, 262), (278, 442))):
        p.print_lines(a, 6, b, 44, 7, "ink", 20 + i)
    return p


def tag(s):
    p = Pic(16, 96, K, "white")
    p.text(s, 8, 48, 8.5, "ink", turn=90)
    return p


def latch():
    """The paddle in the pocket of the door, with its lock."""
    p = Pic(34, 92, K * 1.6, ((38, 38, 41), 0.5, 0))
    p.box(5, 30, 29, 87, ((30, 30, 32), 0.45, 0), 2, "void", 1.2)
    p.disc(17, 17, 9, ((34, 34, 36), 0.4, 0), "void", 1.4)
    p.disc(17, 17, 3, "gold")
    p.line([(17, 19), (17, 15)], "ink", 0.9)
    return p


def pack(sizes, width, pad=4):
    """Places on a sheet, each picture where its lower edge ends highest: (height used, [(x, y)])."""
    sky, at = [0] * (width // 4), []
    for w, h in sizes:
        n = -(-(w + pad) // 4)
        i = min(range(len(sky) - n + 1), key=lambda i: max(sky[i : i + n]))
        y = max(sky[i : i + n])
        at.append((4 * i, y))
        sky[i : i + n] = [y + h + pad] * n
    return max(sky), at


def artwork(a):
    sheet = Image.new("RGB", SIZE, (30, 30, 32))
    shine = Image.new("RGB", SIZE, (255, 140, 0))
    pics = {"battery": front.battery(), "bpr": front.bpr(), "bpc": front.bpc(), "pcie": front.pcie(), "sch": front.sch(), "se": front.se(), "cpc": front.cpc(), "pump1": front.pump(1), "pump2": front.pump(2), "nopump": front.empty_pump(), "inlet": inlet(),
            "tray": tray(), "bezel": bezel(), "keyboard": keyboard(), "strip": strip(), "tag_a": tag("FRAME A"), "tag_z": tag("FRAME Z"), "latch": latch(), **rear.pictures(K)}  # fmt: skip
    made = sorted(((n, *p.done()) for n, p in pics.items()), key=lambda t: -t[1].height)
    (W, HH), out = SIZE, {}
    orders = [
        sorted(made, key=f)
        for f in (
            lambda t: -t[1].height,
            lambda t: -t[1].width,
            lambda t: -t[1].width * t[1].height,
            lambda t: -max(t[1].size),
        )
    ]
    used, spots = min((pack([t[1].size for t in q], W), i) for i, q in enumerate(orders))[0], None
    for q in orders:
        if pack([t[1].size for t in q], W)[0] == used[0]:
            made, spots = q, used[1]
            break
    if used[0] > HH - 32:
        raise ValueError(f"atlas full: {used[0]}")
    for (n, im, sh), (x, y) in zip(made, spots):
        sheet.paste(im, (x, y))
        shine.paste(sh, (x, y))
        out[n] = (x / W, 1 - (y + im.height) / HH, (x + im.width) / W, 1 - y / HH)
    flat = {}
    y = HH - 28
    for i, (n, c) in enumerate(FLAT.items()):
        c, r, m = look(c)
        x = 4 + 28 * i
        sheet.paste(c, (x, y, x + 24, y + 24))
        shine.paste((255, round(r * 255), round(m * 255)), (x, y, x + 24, y + 24))
        flat[n] = ((x + 12) / W, 1 - (y + 12) / HH)
    print("[hq] ibmz14 atlas used to", used[0], "of", y)
    sheet.save(f"{a}/ibmz14_print.png")
    shine.save(f"{a}/ibmz14_shine.png")
    tiles(a)
    return {"z14": out, "z14_flat": flat}


def tiles(a):
    """Two tiles of 180 mm: the blue honeycomb between the facets of the doors, and the woven wire on their insides."""
    import math

    n = 1024
    q = n / 180
    im = Image.new("RGB", (n, n), (5, 7, 12))
    from art import ImageDraw

    d = ImageDraw.Draw(im)
    cols, rows = 20, 24  # 9 x 7.5 mm
    px, py = 180 / cols, 180 / rows
    for j in range(-1, rows + 1):
        for i in range(-1, cols + 1):
            x, y = (i + (0.5 if j % 2 else 0)) * px, j * py
            r = 4.1
            pts = [((x + r * math.sin(math.pi / 3 * t)) * q, (y + r * math.cos(math.pi / 3 * t)) * q) for t in range(6)]
            d.polygon(pts, fill=(34, 116, 226))
            up = [
                ((x + r * 0.8 * math.sin(math.pi / 3 * t)) * q, (y - 0.6 + r * 0.55 * math.cos(math.pi / 3 * t)) * q)
                for t in range(6)
            ]
            d.polygon(up, fill=(52, 146, 246))
    im.save(f"{a}/ibmz14_hex.png")
    im = Image.new("RGB", (512, 512), (20, 20, 21))
    d = ImageDraw.Draw(im)
    s = 512 / 180
    for i in range(45):
        t = (i * 4 + 2) * s
        d.line((t, 0, t, 512), fill=(120, 116, 108), width=3)
        d.line((0, t, 512, t), fill=(138, 134, 124), width=3)
    im.save(f"{a}/ibmz14_wire.png")


__all__ = ["C", "artwork", "key_boxes"]
