"""Prints of the closed Symbolics 3600: front panel, rear I/O panel, type plate, card labels, faces of the sockets and the plain colours."""

import art
import ports

from machines import symbolics3600_layout as lay
from machines import symbolics3600_marks as marks

INK = (52, 50, 46)
SANS = "Helvetica"
SWATCH = {
    "black": "#17171a", "void": "#050506", "bezel": "#232326", "white": "#dcdbd6", "green": "#0c7f63", "red": "#b81f1b", "resetred": "#c3271d", "greenoff": "#1f5b3c",
    "readout": "#1d0a0a", "rubber": "#1c1b1b", "nylon": "#d2cdb8", "blue": "#4a6fae", "cream": "#c2b184", "amber": "#c98a1d", "pcb": "#1f5a46", "grey": "#6d7276",
    "cap": "#26262a", "yellow": "#c79a2c", "copper": "#94623a", "neon": "#8f8a83", "brass": "#a98f4a", "maroon": "#5a1f27", "cable": "#17171a", "tan": "#b7a67e", "edgegreen": "#2d6b52",
    "wred": "#a3261f", "wyellow": "#cfae3c", "wwhite": "#d9d7cf", "wblue": "#30509a", "wviolet": "#5a3c86", "wgrey": "#8b8d8f", "wgreen": "#2f7a4a", "labelgrey": "#b9bac0",
}  # fmt: skip


def hexed(c):
    return tuple(int(c[i : i + 2], 16) for i in (1, 3, 5))


def silk(a_box, ppm, draw):
    """Picture of a field (x0, x1, z0, z1), `draw(put, line)` puts its texts by their middle and its lines."""
    x0, x1, z0, z1 = a_box
    im = art.Image.new("RGBA", (round((x1 - x0) * ppm), round((z1 - z0) * ppm)), (*INK, 0))

    def put(s, x, z, cap, squeeze=1.0, spec=SANS):
        t = art.text(s, spec, cap * ppm / 0.72, INK, 0, squeeze)
        im.alpha_composite(
            t, (max(0, round((x - x0) * ppm - t.width / 2)), max(0, round((z1 - z) * ppm - t.height / 2)))
        )

    def line(p, q, w):
        art.ImageDraw.Draw(im).line(
            [((x - x0) * ppm, (z1 - z) * ppm) for x, z in (p, q)], fill=(*INK, 255), width=max(1, round(w * ppm))
        )

    draw(put, line)
    return im


PANEL = lay.PANEL_FIELD


def panel_print(put, line):
    """Texts of the front panel at the places of the close photo."""
    x, z = lay.px, lay.pz
    for s, u, v in (("YES", 715, 127), ("NO", 930, 127), ("ENTER", 1167, 127), ("RUN", 1385, 127), ("FAULT", 1607, 127), ("SECURE", 1862, 128), ("LOCAL", 2083, 128), ("REMOTE", 2292, 128),
                    ("SECURE", 2292, 167), ("OFF", 1822, 290), ("REMOTE", 2291, 290), ("RESET", 1892, 425), ("POWER", 2268, 425)):  # fmt: skip
        put(s, x(u), z(v), 2.75)
    for u, way in ((775, 1), (983, -1)):  # the arrows after YES and NO
        a, b = z(127) - 1.6, z(127) + 1.6
        line((x(u), a), (x(u), b), 0.26)
        tip = b if way > 0 else a
        for s in (-1, 1):
            line((x(u), tip), (x(u) + s * 0.95, tip - way * 1.3), 0.26)
    for p, q in (
        ((1953, 160), (2025, 226)),
        ((2078, 158), (2078, 192)),
        ((2193, 170), (2130, 232)),
        ((1873, 289), (1985, 288)),
        ((2170, 289), (2200, 289)),
    ):
        line((x(p[0]), z(p[1])), (x(q[0]), z(q[1])), 0.26)


REAR = {  # texts of the I/O panel: middle in the photo, height of a capital in mm
    "CONSOLE": (1918, 273, 3.4), "ETHERNET": (1912, 448, 3.4), "MODEM TELCO": (1908, 596, 3.4), "COLOR": (2207, 271, 3.4), "R": (2154, 342, 3.0), "G": (2150, 437, 3.0), "B": (2144, 530, 3.0),
    "EIA 1": (1714, 346, 3.2), "EIA 2": (1710, 494, 3.2), "EIA 3": (1707, 643, 3.2), "EIA 4": (1706, 790, 3.2), "115 VAC": (403, 969, 3.2), "30 A": (358, 993, 3.2), "60 Hz": (442, 993, 3.2),
    "POWER": (658, 1077, 3.2), "AVAILABLE": (658, 1099, 3.2), "MAIN POWER": (840, 1034, 3.4), "PARALLEL": (428, 390, 3.0), "IN": (627, 452, 2.8), "OUT": (644, 598, 2.8),
}  # fmt: skip


def type_plate():
    """Type plate without its serial number. 61 x 30 mm."""
    k = 12
    im = art.Image.new("RGBA", (61 * k, 30 * k), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 61 * k - 1, 30 * k - 1), 2 * k, fill=(214, 211, 200, 255))
    ink = (28, 28, 30)
    d.rounded_rectangle((7.6 * k, 1 * k, 55 * k, 9 * k), 4 * k, outline=(*ink, 255), width=3)
    w = marks.word_label(ink, 36 * k / 2150)
    im.alpha_composite(w, (round(11.5 * k), round(2.0 * k)))

    def put(s, x, z, h=2.3):
        t = art.text(s, "Helvetica Neue:style=Condensed Bold", h * k / 0.72, ink, 0)
        im.alpha_composite(t, (round(x * k), round((z - h / 2) * k)))

    for s, x, z in (
        ("MODEL", 2, 13),
        ("SN", 37.4, 13.6),
        ("PN", 2, 18.4),
        ("REV", 46, 19),
        ("VOLTS", 2, 24),
        ("AMPS", 26, 24.2),
        ("Hz", 44.5, 24.4),
    ):
        put(s, x, z)
    for x0, x1, z in (
        (13.5, 35.5, 13),
        (42.2, 58.4, 13.6),
        (7, 35.5, 18.4),
        (52.8, 58.4, 19),
        (12, 25.4, 24),
        (35.6, 43.8, 24.2),
        (48.8, 58.4, 24.4),
    ):
        d.rectangle((x0 * k, (z - 2.1) * k, x1 * k, (z + 2.1) * k), outline=(*ink, 255), width=2)
    for s, x, z in (("3600", 20, 13), ("360000", 15, 18.4), ("117", 16, 24), ("20", 38, 24.2), ("60", 51.6, 24.4)):
        put(s, x, z)
    put("MADE IN U.S.A.", 21.5, 28.2, 1.6)
    return im


def danger():
    """The high voltage sign, 74 x 37 mm."""
    k = 9
    im = art.Image.new("RGBA", (74 * k, 37 * k), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 74 * k - 1, 37 * k - 1), 3 * k, fill=(203, 200, 201, 255))
    d.rounded_rectangle((0, 0, 74 * k - 1, 18 * k), 3 * k, fill=(20, 20, 21, 255))
    d.rectangle((0, 9 * k, 74 * k, 18.4 * k), fill=(20, 20, 21, 255))
    d.rounded_rectangle((2.6 * k, 2.6 * k, 71 * k, 15.6 * k), 6.5 * k, fill=(203, 200, 201, 255))
    d.rounded_rectangle((3.4 * k, 3.4 * k, 70.2 * k, 14.8 * k), 5.7 * k, fill=(184, 30, 30, 255))
    for s, z, h, c, w in (
        ("D A N G E R", 9.1, 6.4, (225, 222, 222), 49),
        ("HIGH VOLTAGE", 27.6, 13.6, (18, 18, 19), 71),
    ):
        t = art.text(s, "Helvetica Neue:style=Condensed Black", h * k / 0.72, c, 0)
        t = t.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
        im.alpha_composite(t, (round((37 - w / 2) * k), round((z - h / 2) * k)))
    return im


CARD_NAMES = {"mem1": ("MEM", "MEMORY, 2 MW"), "mem2": ("MEM", "MEMORY, 1 MW"), "io": ("IO", "INPUT-OUTPUT"), "fe": ("FE", "FRONT END"), "mc": ("MC", "MEMORY CONTROL"),
              "sq": ("SQ", "SEQUENCER"), "dp": ("DP", "DATA PATH")}  # fmt: skip


def card_label(short, name):
    """Label of a card's stiffener as it hangs, 13 x 61 mm: the letters on top, the word reading upwards."""
    k = 12
    im = art.Image.new("RGBA", (13 * k, 61 * k), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle(
        (0, 0, 13 * k - 1, 61 * k - 1), 1.6 * k, fill=(196, 196, 200, 255), outline=(20, 20, 22, 255), width=4
    )
    d.line((0, 8.6 * k, 13 * k, 8.6 * k), fill=(20, 20, 22, 255), width=4)
    t = art.text(short, SANS, 3.3 * k / 0.72, (20, 20, 22), 0)
    im.alpha_composite(t, (round(6.5 * k - t.width / 2), round(4.5 * k - t.height / 2)))
    side = art.Image.new("RGBA", (50 * k, 13 * k), (0, 0, 0, 0))
    w = marks.word_label((20, 20, 22), 44 * k / 2150)
    side.alpha_composite(w, (round(4 * k), round(0.6 * k)))
    t = art.text(name, SANS, 2.5 * k / 0.72, (20, 20, 22), 0)
    side.alpha_composite(t, (round(4 * k), round(8.6 * k)))
    im.alpha_composite(side.rotate(90, expand=True), (0, round(10 * k)))
    return im


def patent():
    k = 12
    im = art.Image.new("RGBA", (28 * k, 9 * k), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle(
        (0, 0, 28 * k - 1, 9 * k - 1), 2 * k, fill=(205, 205, 207, 255), outline=(20, 20, 22, 255), width=3
    )
    im.alpha_composite(marks.word_label((20, 20, 22), 22 * k / 2150), (round(3 * k), round(0.3 * k)))
    d.line((0, 5.0 * k, 28 * k, 5.0 * k), fill=(20, 20, 22, 255), width=2)
    t = art.text("PATENT PENDING", "Helvetica:style=Bold", 2.1 * k / 0.72, (20, 20, 22), 0)
    im.alpha_composite(t, (round(14 * k - t.width / 2), round(6.1 * k)))
    return im.rotate(90, expand=True)


def socket_faces():
    pale = (186, 168, 140)
    out = {
        "d25": ports.face_art(39.3, 8.7, ports.rows(25), bg=pale),
        "d15": ports.face_art(25.6, 8.7, ports.rows(15), bg=pale),
        "d37": ports.face_art(55.9, 8.7, ports.rows(37)),
    }
    ring = [(x, z, 0.7) for r, n in ((4.6, 10), (2.0, 5)) for x, z in ports.circle(r, n)]
    out["lemo"] = ports.face_art(14.4, 14.4, ring, bg=(120, 84, 52))
    out["bnc"] = ports.face_art(9.0, 9.0, coax=[(0, 0, 3.0)], bg=(158, 140, 88))
    return out


def mesh(w, h):
    """Expanded metal before the drive's fan: diamonds 15 x 26 mm."""
    k = 6
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (30, 30, 34))
    d = art.ImageDraw.Draw(im)
    for i in range(-10, round(w / 13) + 10):
        for s in (-1, 1):
            x = i * 13.0 * k
            d.line((x, 0, x + s * h * 0.62 * k, h * k), fill=(168, 164, 158), width=round(1.5 * k))
    return im


def cross():
    im = art.Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for box in ((26, 4, 38, 60), (4, 26, 60, 38)):
        d.rectangle(box, fill=(24, 24, 26, 235))
    return im


def artwork(a):
    out = {"swatch": {}}
    dt = art.Atlas(2048, 2048, pad=6)
    pt = art.Atlas(2048, 1024, bg=(23, 23, 26, 255), pad=5)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("panel", silk(PANEL, 9, panel_print))
    put("word", marks.word(INK, 0.4))
    put("figures", marks.figures((92, 86, 74), 0.4))
    put("plate", type_plate())
    put("danger", danger())
    for name, words in CARD_NAMES.items():
        put("card_" + name, card_label(*words))
    put("patent", patent())
    put("cross", cross())
    for name, (_u, _v, cap) in REAR.items():
        put(
            "r_" + name,
            art.text(
                name, "Helvetica:style=Bold" if name in ("PARALLEL", "IN", "OUT") else SANS, cap * 9 / 0.72, INK, 0
            ),
        )
    for word in ("OFF", "ON"):
        put("k_" + word, art.text(word, "Helvetica:style=Bold", 40, (226, 226, 224), 0))
    dt.im.save(f"{a}/sy_decals.png")
    for name, pic in socket_faces().items():
        put(name, pic, pt)
    put("mesh", mesh(214, 66), pt)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/sy_prints.png")
    return out
