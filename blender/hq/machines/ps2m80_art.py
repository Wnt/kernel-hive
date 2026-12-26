"""Printed and moulded marks of the IBM PS/2 Model 80 (8580-071), drawn with Pillow.

The eight-bar letters and the faces of the sockets come from valuepoint_art.py. Texts and line breaks are those of the
photographed machine; its serial number and bar codes are left out. Sources: ps2m80.sources.md.
"""

import math

import art

from machines import valuepoint_art as vp

INK = (44, 46, 50)
LABEL = (201, 199, 192)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"void": "#08080a", "dark": "#2b2a29", "black": "#1b1c1f", "red": "#c23a24", "reddeep": "#7d1d15", "blue": "#3f7fb0", 
          "tin": "#8b8a84", "tindark": "#5d5c58", "ledgreen": "#2b4a3c", "ledamber": "#6d6446", "ledfd": "#6f7078", "seam": "#5b564b", "knob": "#22252e",
          "chrome": "#a9a7a1", "ringlock": "#8e8b85", "keyhole": "#1a1917", "fdgold": "#7a704c"}  # fmt: skip


def badge():
    """Oval on the sill, 34 x 24.6 mm: raised letters on warm grey metal, climbing as on all PS/2 machines."""

    def paint(d, k, c):
        for dx, dy, ink in ((0.14, 0.16, (70, 68, 66)), (-0.1, -0.12, (176, 172, 168)), (0, 0, (58, 58, 64))):
            vp.logo(d, c + (-10.8 + dx) * k, c + (-7.2 + dy) * k, 21.6 * k, ink, 0.034)
            for i, t in enumerate(("Personal System/2", "Model 80")):
                d.text((c + (-10.6 + dx) * k, c + (6.6 + 2.6 * i + dy) * k), t, font=art.font("Nimbus Sans", 2.55 * k), fill=ink, anchor="ls",
                       stroke_width=round(0.05 * k), stroke_fill=ink)  # fmt: skip

    return vp.slanted(34, 24.6, 24, (122, 118, 114), 34, paint)


def front_label():
    """Small label behind the window of the front: only the machine type, the serial line stays empty."""
    im, d, k = vp.sheet(33, 11, (206, 206, 204), 24)
    vp.write(d, k, 6.2, 4.9, 3.0, "TYPE   8580-071", ink=(52, 54, 74))
    return vp.done(im)


def type_label():
    """Rear type plate, 65 x 62 mm in two fields."""
    im, d, k = vp.sheet(65, 62.4, LABEL, 16)
    d.line((0, 26.2 * k, 65 * k, 26.2 * k), fill=(120, 118, 112), width=round(0.35 * k))
    for i, t in enumerate(("Manufactured by", "IBM U.K. Ltd.", "Greenock, Scotland")):
        vp.write(d, k, 6.2, 4.6 + 2.75 * i, 3.0, t, ink=INK)
    vp.write(d, k, 43.4, 4.6, 3.0, "Type 8580", ink=INK)
    vp.write(d, k, 6.2, 13.9, 2.1, "DESIGN PROTECTION APPLIED FOR", ink=INK)
    for y0, rows in ((18.7, ("100-125 V~", "5.3 A", "50/60 Hz")), (31.0, ("200-240 V~", "2.7 A", "50/60 Hz"))):
        for i, t in enumerate(rows):
            vp.write(d, k, 44.2, y0 + 2.9 * i, 2.9, t, ink=INK)
    vp.gs_mark(d, k, 28.4, 28.6, 8.0)
    for i, t in enumerate(("COPYRIGHTED CODE AND PARTS CONTAINED", "HEREIN. © COPYRIGHT 1981, 1987 IBM CORP.")):
        vp.write(d, k, 6.2, 57.4 + 2.2 * i, 2.1, t, ink=INK)
    return vp.done(im)


def post_label():
    """Approval of the German post office: horn, Z and the number, over an empty field."""
    im, d, k = vp.sheet(65, 61.5, LABEL, 12)
    d.line((0, 16.4 * k, 65 * k, 16.4 * k), fill=(120, 118, 112), width=round(0.35 * k))
    x, y = 10.4, 8.4
    # the coiled horn: its loop, the bell to the left, the mouthpiece to the right
    d.arc(((x - 2.6) * k, (y - 3.2) * k, (x + 3.0) * k, (y + 2.0) * k), 0, 360, fill=INK, width=round(1.0 * k))
    d.line(
        [((x + a) * k, (y + b) * k) for a, b in ((-3.4, 2.6), (0.4, 2.4), (3.6, 0.4), (4.4, -2.0))],
        fill=INK,
        width=round(1.0 * k),
        joint="curve",
    )
    d.polygon([((x + a) * k, (y + b) * k) for a, b in ((-1.6, 1.8), (-5.0, -0.4), (-4.6, 4.6), (-1.6, 3.2))], fill=INK)
    vp.write(d, k, 16.2, 11.6, 8.6, "Z", ink=INK)
    for i, t in enumerate(("A301", "472U")):
        vp.write(d, k, 26.0, 7.2 + 4.0 * i, 3.6, t, ink=INK)
    return vp.done(im)


def sign(kind, w, h):
    """The signs moulded in the switch unit and the rear."""

    def paint(d, k, o, ink):
        t = round(0.55 * k)

        def p(*q):
            return [((a + o) * k, (b + o) * k) for a, b in q]

        def ln(*q):
            d.line(p(*q), fill=ink, width=t, joint="curve")

        def el(x0, y0, x1, y1, a=0, b=360):
            d.arc([c for q in p((x0, y0), (x1, y1)) for c in q], a, b, fill=ink, width=t)

        if kind == "bulb":
            el(2.0, 2.0, 6.0, 6.0, 120, 420)
            ln((3.0, 5.6), (3.3, 7.2), (4.7, 7.2), (5.0, 5.6))
            for y in (8.2, 9.2, 10.2):
                ln((3.3, y), (4.7, y))
            for i in range(-3, 4):
                a = math.radians(-90 + 40 * i)
                ln(*[(4 + r * math.cos(a), 4 + r * math.sin(a)) for r in (2.7, 3.7)])
        elif kind == "disk":
            d.rounded_rectangle([c for q in p((1.0, 0.8), (5.4, 7.8)) for c in q], 1.0 * k, outline=ink, width=t)
            el(1.0, 0.4, 5.4, 2.8, 20, 160)
        elif kind == "on":
            ln((1.0, 0.6), (1.0, 6.6))
        elif kind == "off":
            el(0.6, 0.6, 6.6, 6.6)
        elif kind in ("locked", "open"):
            d.rectangle([c for q in p((1.0, 4.4), (6.0, 8.0)) for c in q], outline=ink, width=t)
            x = 0.0 if kind == "locked" else 2.6
            el(1.7 + x, 0.7, 5.3 + x, 4.4, 180, 360)
            ln((5.3 + x, 2.5), (5.3 + x, 4.4) if kind == "locked" else (5.3 + x, 3.4))
            ln((1.7 + x, 2.5), (1.7 + x, 4.4))
        elif kind == "keys":
            d.rectangle([c for q in p((0.4, 0.4), (16.0, 8.0)) for c in q], outline=ink, width=round(0.35 * k))
            for j in range(3):
                for i in range(6):
                    if j < 2 or i in (0, 5):
                        d.rectangle(
                            [c for q in p((1.4 + 2.35 * i, 1.4 + 2.1 * j), (2.8 + 2.35 * i, 2.7 + 2.1 * j)) for c in q],
                            fill=ink,
                        )
            ln((3.9, 6.3), (11.6, 6.3))
        else:
            d.text(
                ((w / 2 + o) * k, (h * 0.88 + o) * k),
                kind,
                font=art.font("Nimbus Sans", h * 1.12 * k),
                fill=ink,
                anchor="ms",
            )

    return vp.relief(w, h, 16, paint, body=(150, 146, 132, 40))


def capacity():
    """The figures on the blue eject button."""
    im, d, k = vp.clear(9, 4, 30)
    vp.write(d, k, 4.5, 3.3, 3.5, "1.44", "Nimbus Sans:bold", (196, 214, 226, 255), "ms")
    return vp.done(im)


def artwork(a):
    out = {}
    at = art.Atlas(2048, 2048, bg=(150, 148, 140, 255), pad=6)
    dt = art.Atlas(1024, 512, pad=5)

    def put(name, pic, atlas):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    for name, pic in (("m8_type", type_label()), ("m8_post", post_label()), ("m8_badge", badge()), ("m8_front", front_label()),
                      ("m8_db25", vp.contacts(25, 39.3, 8.7)), ("m8_hd15", vp.contacts(15, 17.3, 8.7)), ("m8_md6", vp.socket6())):  # fmt: skip
        put(name, pic, at)
    out["swatch8"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch8"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/ps2m80_plates.png")
    for name, w, h in (
        ("bulb", 8, 11),
        ("disk", 6.6, 8.6),
        ("on", 2, 7.4),
        ("off", 7.2, 7.2),
        ("locked", 9.4, 8.8),
        ("open", 9.4, 8.8),
        ("keys", 16.6, 8.6),
    ):
        put("m8_" + name, sign(name, w, h), dt)
    for n in "12345678":
        put("m8_n" + n, sign(n, 7, 8), dt)
    put("m8_144", capacity(), dt)
    put("cross", vp.cross(), dt)
    dt.im.save(f"{a}/ps2m80_decals.png")
    return out
