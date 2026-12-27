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
        for dx, dy, ink in ((0.14, 0.16, (70, 66, 70)), (-0.1, -0.12, (160, 154, 160)), (0, 0, (50, 49, 60))):
            vp.logo(d, c + (-12.4 + dx) * k, c + (-8.2 + dy) * k, 24.4 * k, ink, 0.035)
            for i, t in enumerate(("Personal System/2", "Model 80")):
                d.text((c + (2.6 + dx) * k, c + (5.4 + 2.8 * i + dy) * k), t, font=art.font("Nimbus Sans", 2.55 * k), fill=ink, anchor="ms",
                       stroke_width=round(0.07 * k), stroke_fill=ink)  # fmt: skip

    return vp.slanted(34, 24.6, 24, (122, 115, 118), 33, paint)


def front_label():
    """Small label behind the window of the front: only the machine type, the serial line stays empty."""
    im, d, k = vp.sheet(33, 11, (206, 206, 204), 24)
    vp.write(d, k, 6.2, 4.9, 3.0, "TYPE   8580-071", ink=(52, 54, 74))
    return vp.done(im)


def gs_mark(d, k, x, y):
    """Mark of tested safety, 10.8 x 9.2 mm: heavy G and S in a frame with one square corner."""
    w = round(0.18 * k)

    def at(*q):
        return [((x + a) * k, (y + b) * k) for a, b in q]

    def stroke(*q):
        d.line(at(*q), fill=INK, width=round(1.75 * k), joint="curve")

    frame = (x * k, y * k, (x + 10.8) * k, (y + 9.2) * k)
    d.rounded_rectangle(frame, 2.6 * k, outline=INK, width=w, corners=(False, True, True, True))
    vp.write(d, k, 0.7 + x, 2.4 + y, 2.4, "2", ink=INK)

    def arc(cx, cy, r, a, b, n=16):
        return [
            (cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n)))
            for i in range(n + 1)
        ]

    stroke((4.9, 3.9), (3.2, 3.9), *arc(3.1, 6.0, 2.1, -90, -270), (4.1, 8.1), (4.1, 5.8))
    stroke(
        (8.3, 1.4), (6.9, 1.4), *arc(6.9, 2.65, 1.25, -90, -270), (8.4, 3.9), *arc(8.4, 5.2, 1.3, -90, 90), (5.4, 6.5)
    )
    for i, t in enumerate(("geprüfte", "Sicherheit")):
        vp.write(d, k, x + 5.3, y + 7.95 + 0.85 * i, 0.95, t, ink=INK)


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
    gs_mark(d, k, 25.8, 27.9)
    for i, t in enumerate(("COPYRIGHTED CODE AND PARTS CONTAINED", "HEREIN. © COPYRIGHT 1981, 1987 IBM CORP.")):
        vp.write(d, k, 6.2, 57.4 + 2.2 * i, 2.1, t, ink=INK)
    return vp.done(im)


def post_label():
    """Approval of the German post office: horn, Z and the number, over an empty field."""
    im, d, k = vp.sheet(65, 61.5, LABEL, 12)
    d.line((0, 16.4 * k, 65 * k, 16.4 * k), fill=(120, 118, 112), width=round(0.35 * k))
    x, y = 10.4, 8.4

    def at(*q):
        return [((x + a) * k, (y + b) * k) for a, b in q]

    # the coiled horn: its loop, the mouthpiece to the left, the bell to the right, two arrows of lightning below
    d.arc([c for q in at((-2.5, -3.9), (2.5, 1.1)) for c in q], 0, 360, fill=INK, width=round(0.95 * k))
    d.line(at((-4.5, -3.2), (-4.1, -1.2), (-2.9, 0.6), (-0.8, 1.6), (1.2, 1.3)), INK, round(0.95 * k), "curve")
    d.line(at((-5.0, -3.4), (-3.5, -3.6)), fill=INK, width=round(0.8 * k))
    d.polygon(at((0.6, 1.9), (3.4, 0.9), (4.9, -1.2), (5.3, -3.7), (2.6, -3.7), (2.5, -1.4), (1.6, 0.4)), fill=INK)
    for s in (-1, 1):
        d.polygon(at((5.1 * s, 3.5), (3.0 * s, 2.2), (3.0 * s, 4.6)), fill=INK)
        d.line(at((3.4 * s, 3.5), (1.9 * s, 3.5), (1.5 * s, 2.5), (0.5 * s, 3.9)), INK, round(0.6 * k), "curve")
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

    if len(kind) == 1:  # the numbers of the slots, moulded in the colour of the case
        return vp.relief(w, h, 16, paint, low=(70, 66, 54, 105), body=(214, 208, 190, 120))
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
