"""Printed matter of the CBM 720 set (Pillow only): badge plate, type label, warnings, rear lettering. The marks, the key caps and their
signs are those of the CBM 610, the prints of the disk unit those of the CBM 8050. Sources: sources.md."""

import art
from machines.cbm610 import art as low
from machines.cbm610 import keys
from machines.cbm8032 import art as cbm8032_art
from machines.shared import cbm8050_art

INK, WHITE = low.INK, low.WHITE
DARK, SILVER = (57, 51, 49), (186, 186, 177)
PLATE = (328.0, 47.3)  # the badge plate, along the slope
STRIP = (17.3, 38.4)  # upper and lower edge of its silver band, from the top
# colours of the drive that the computer does not have; the names it shares keep the computer's tone
DRIVE = ("dark", "led", "power", "inner", "alu", "blade", "edge", "teal", "hood", "beige", "lead", "foot", "ivory")
SWATCH = {
    **low.SWATCH,
    **{n: cbm8032_art.SWATCH[n] for n in DRIVE},
    "copper": "#a8704e",
    "tin": "#a7a9a6",
    "zinc": "#a59a72",
}


def number(k=20):
    """ "720" in thin square figures, 26.8 x 6.7 mm. Read from the 710 of a straight photo; the 2 is drawn after the badge of a 720."""
    w, h, s = 26.8, 6.7, 0.88

    def draw(d, ss):
        q = k * ss
        e = s / 2

        def line(*p):
            pts = [((x + e) * q, (y + e) * q) for x, y in p]
            d.line(pts, fill=255, width=round(s * q), joint="curve")
            for x, y in (pts[0], pts[-1]):
                d.ellipse((x - e * q, y - e * q, x + e * q, y + e * q), fill=255)

        b = h - s
        line((0, 0), (6.1, 0), (6.4, 0.35), (6.3, 0.8), (2.0, b))
        x = 9.6
        line((x, 0.9), (x + 0.3, 0.25), (x + 1.0, 0), (x + 5.4, 0), (x + 6.2, 0.3), (x + 6.5, 1.0), (x + 6.5, 1.9), (x + 6.2, 2.6), (x + 5.4, 2.9), (x + 1.1, 2.9),
             (x + 0.3, 3.2), (x, 3.9), (x, b), (x + 6.5, b))  # fmt: skip
        x = 19.2 * q
        d.rounded_rectangle((x, 0, x + 7.6 * q, h * q), 2.0 * q, fill=255)
        d.rounded_rectangle((x + s * q, s * q, x + (7.6 - s) * q, (h - s) * q), 1.25 * q, fill=0)

    return low._mask(w * k, h * k, draw)


def badge(k=6):
    im, _ = low.plate(*PLATE, DARK, k)
    art.ImageDraw.Draw(im).rectangle((0, STRIP[0] * k, im.width, STRIP[1] * k), fill=SILVER)
    lg = low.mark(105.0, k, (DARK, DARK, DARK), (15.2, 14.6, 19.6, 105.0, 7.5, 5.1))
    im.paste(lg, (round(18.0 * k), round(20.6 * k)), lg)
    n = number(24)
    n = n.resize((round(26.8 * k), round(6.7 * k)), art.Image.LANCZOS)
    im.paste(DARK, (round(282.4 * k), round(24.6 * k)), n)
    return im


def label720():
    """Silver plate on the connector panel, after a photo of a 720's own. The number is left blank."""
    d = low.plate(60, 29.6, (200, 206, 208), 14)
    lg = low.mark(45.6, 14, (INK, INK, INK), (6.6, 5.7, 5.9, 45.6, 4.4, 0.5))
    d[0].paste(lg, (round(6.8 * 14), round(3.0 * 14)), lg)
    low.text(d, 15.4, 14.2, "MODEL", 2.8, 14.4, bold=0.06)
    low.text(d, 37.4, 14.2, "720", 2.8, 6.8)
    low.text(d, 8.2, 21.6, "220V-/240V-", 2.2, 20.4, bold=0.04)
    low.text(d, 32.8, 21.6, "50Hz", 2.2, 8.4, bold=0.04)
    low.text(d, 44.0, 21.6, "130 W", 2.2, 9.2, bold=0.04)
    low.text(d, 12.8, 25.2, "SER. NO. WG", 2.1, 19.6, bold=0.04)
    low.text(d, 14.4, 28.4, "MADE IN W.- GERMANY", 1.7, 27.4, bold=0.03)
    return d[0]


def label8050():
    """Type plate of the 220 V drive: the layout of the computer's own plate (ESTIMATE, no photo of the drive's)."""
    d = low.plate(60, 36, (200, 206, 208), 12)
    lg = low.mark(45.6, 12, (INK, INK, INK), (6.6, 5.7, 5.9, 45.6, 4.4, 0.5))
    d[0].paste(lg, (round(6.8 * 12), round(4.0 * 12)), lg)
    low.text(d, 14.0, 17.4, "MODEL", 2.8, 14.4, bold=0.06)
    low.text(d, 36.0, 17.4, "8050", 2.8, 9.4)
    low.text(d, 14.0, 25.4, "220 V~", 2.2, 10.4, bold=0.04)
    low.text(d, 34.0, 25.4, "50 Hz", 2.2, 8.8, bold=0.04)
    low.text(d, 14.0, 30.4, "SER. NO.", 2.1, 13.0, bold=0.04)
    return d[0]


def label_volts():
    """High voltage warning on the hump of the display."""
    k = 13
    d = low.plate(74, 30, (198, 200, 202), k)
    art.ImageDraw.Draw(d[0]).rounded_rectangle((2.2 * k, 2.2 * k, 71.8 * k, 27.8 * k), 1.0 * k, outline=INK, width=7)
    low.text(d, 37, 10.6, "WARNING", 4.7, 38, bold=0.2, anchor="m")
    for i, s in enumerate(("HIGH VOLTAGE INSIDE. DO", "NOT OPEN CABINET. REFER", "TO QUALIFIED PERSONNEL.")):
        low.text(d, 9.6, 16.2 + i * 4.1, s, 2.5, 54.5 if i < 2 else 51.5, bold=0.06)
    return d[0]


# rear lettering: text, height of capitals, width, x and z of its middle on the panel
REAR = [("RESET", 2.4, 12.5, 136.7, 47.2), ("CARTRIDGE", 2.7, 24.5, 99.6, 29.4), ("AUDIO", 2.7, 13.9, 46.6, 24.8), ("CASSETTE", 2.7, 21.6, 13.1, 21.4), ("GND", 2.7, 9.8, -31.0, 30.9),
        ("IEEE - 488", 2.7, 19.8, -55.5, 21.6), ("RS 232 C", 2.7, 16.9, -123.8, 25.5), ("I", 2.5, 0.8, -116.5, 40.0), ("O", 2.5, 2.2, -116.5, 61.9)]  # fmt: skip


def artwork(a):
    art.grain(a)
    out = {}
    at = art.Atlas(2048, 2048, pad=5)

    def put(name, pic):
        pic = pic.convert("RGBA")
        out[name] = (at.add(pic), pic.width / pic.height)

    put("badge720", badge())
    put("label720", label720())
    put("label_volts", label_volts())
    put("mesh", low.mesh())
    drive = {
        **cbm8050_art.pictures(),
        "plate_drive": label8050(),
        "perf3": cbm8032_art.perforated(79, 194, 4).rotate(90, expand=True),
    }
    for n, p in sorted(drive.items(), key=lambda q: -q[1].height):
        if n in ("csa_drive", "shock", "off", "fuse_drive"):
            out[n] = ((0, 0, 0.001, 0.001), 1.0)  # stickers of the 117 V unit: the parts are taken away in model.py
        else:
            put(n, p.resize((round(p.width * 0.62), round(p.height * 0.62)), art.Image.LANCZOS))
    for s, size, w, *_ in REAR:
        put("t" + s, low.ink(s, size, w))
    for name in sorted({k["front"] for k in keys.key_list() if k["front"]}):
        n = 132
        sq = art.Image.new("RGBA", (n, n), (*WHITE, 0))
        low.graphics(art.ImageDraw.Draw(sq), n, name, 7)
        put("g_" + name, sq.resize((58, 48), art.Image.LANCZOS))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (16, 16), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/cbm_prints.png")

    ka = art.Atlas(2048, 1280, bg=(*low.LIGHT, 255), pad=3)
    flat = []
    for c in (low.LIGHT, low.DARK, low.LIGHT_SIDE, low.DARK_SIDE):
        r = ka.add(art.Image.new("RGB", (16, 16), c))
        flat.append(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2))
    out["blank"], out["side"] = flat[:2], flat[2:]
    out["keys"] = [ka.add(low.keytop(k)) if k["text"] else None for k in keys.key_list()]
    ka.im.convert("RGB").save(f"{a}/cbm_keys.png")
    return out
