"""Printed matter of the Octane, drawn here by tracing the photos named in octane.sources.md. No serial numbers, no stickers."""

import math

import art
import keyboard as kb
import ports
import sgi_art

INK = (24, 26, 30)
SILVER = (222, 226, 226)
TEAL = (22, 98, 108)
PLATE = (190, 192, 191)  # silver foil: light in soft light, dark only against a flash
SS = 4
# plain colours that share one material with the printed parts: fewer draws
PATCH = {
    "latch": "#364553", "black": "#1d1e21", "fan": "#2b2c30", "dark": "#1a1b1d", "red": "#b8252b", "white": "#e9e9e4", "ivory": "#d8d9d2",
    "rod": "#7d7468", "gold": "#c99a34", "teal_in": "#1c4853", "blank": "#1f505c", "button": "#245a67", "kpanel": "#8d929c", "seam": "#6d6c68", "mouse": "#b7b6b0", "cable": "#b8b7b0",
}  # fmt: skip

# OCTANE as printed on the door; millimetres from the left end of the O, traced from VF (width) and FS90 (height)
CAP = 6.1


def octane(ppm, ink):
    """The wordmark: a wide ring and five small spread capitals on its middle line."""
    k = ppm * SS
    w, h = 84.6, 12.0
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    d = art.ImageDraw.Draw(im)
    mid = h / 2

    def ell(x0, x1, hh, c):
        d.ellipse((x0 * k, (mid - hh / 2) * k, x1 * k, (mid + hh / 2) * k), fill=c)

    ell(0.05, 18.7, 11.9, 255)
    ell(4.6, 14.3, 5.8, 0)
    t = mid - CAP / 2
    b = t + CAP

    def poly(x, pts, c=255):
        d.polygon([((x + a) * k, (t + q * CAP) * k) for a, q in pts], fill=c)

    # C: a wide ring cut off upright at the right
    x = 24.0
    ell(x, x + 10.6, CAP, 255)
    ell(x + 2.35, x + 10.9, CAP * 0.46, 0)
    d.rectangle(((x + 8.25) * k, (t - 1) * k, (x + 12) * k, (b + 1) * k), fill=0)
    d.rectangle(((x + 6.4) * k, (mid - CAP * 0.23) * k, (x + 9) * k, (mid + CAP * 0.23) * k), fill=0)
    poly(37.4, [(0, 0), (8.0, 0), (8.0, 0.31), (5.15, 0.31), (5.15, 1), (2.85, 1), (2.85, 0.31), (0, 0.31)])  # T
    poly(49.0, [(3.35, 0), (5.85, 0), (9.2, 1), (6.55, 1), (6.0, 0.8), (3.1, 0.8), (2.5, 1), (0, 1)])  # A
    poly(49.0, [(4.6, 0.32), (5.4, 0.56), (3.8, 0.56)], 0)
    poly(63.3, [(0, 0), (2.5, 0), (6.1, 0.63), (6.1, 0), (8.3, 0), (8.3, 1), (5.9, 1), (2.15, 0.36), (2.15, 1), (0, 1)])  # N
    poly(77.6, [(0, 0), (6.6, 0), (6.6, 0.25), (2.3, 0.25), (2.3, 0.385), (6.2, 0.385), (6.2, 0.615), (2.3, 0.615), (2.3, 0.75), (6.6, 0.75), (6.6, 1), (0, 1)])  # E
    im = im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def canvas(w, h, px=64, ink=INK):
    im = art.Image.new("RGBA", (round(w * px * SS), round(h * px * SS)), (*ink, 0))
    return im, art.ImageDraw.Draw(im), px * SS


def done(im):
    return im.resize((im.width // SS, im.height // SS), art.Image.LANCZOS)


def signs():
    """Pictograms of the rear panel, black."""
    f, out = (*INK, 255), {}

    def arc(d, k, x, y, r, a, b, w):
        d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), a, b, fill=f, width=max(2, round(w * k)))

    im, d, k = canvas(0.75, 1.4)  # microphone: capsule, lower half filled, in its cradle
    d.rounded_rectangle((0.16 * k, 0.03 * k, 0.60 * k, 0.86 * k), radius=0.22 * k, outline=f, width=round(0.03 * k))
    d.rounded_rectangle((0.19 * k, 0.40 * k, 0.57 * k, 0.83 * k), radius=0.19 * k, fill=f)
    d.rectangle((0.19 * k, 0.42 * k, 0.57 * k, 0.6 * k), fill=f)
    arc(d, k, 0.38, 0.65, 0.31, 0, 180, 0.035)
    d.line((0.38 * k, 0.95 * k, 0.38 * k, 1.36 * k), fill=f, width=round(0.03 * k))
    out["mic"] = done(im)
    im, d, k = canvas(1.36, 1.1)  # loudspeaker with three waves
    d.polygon([(x * k, y * k) for x, y in ((0.02, 0.42), (0.20, 0.42), (0.42, 0.33), (0.42, 0.80), (0.20, 0.68), (0.02, 0.68))], fill=f)
    for r in (0.26, 0.47, 0.70):
        arc(d, k, 0.55, 0.55, r, -52, 52, 0.05)
    out["spk"] = done(im)
    im, d, k = canvas(0.45, 1.0)
    d.line((0.05 * k, 0.97 * k, 0.40 * k, 0.03 * k), fill=f, width=round(0.05 * k))
    out["slash"] = done(im)
    im, d, k = canvas(1.7, 0.95)  # headphones
    arc(d, k, 0.85, 0.72, 0.68, 192, 348, 0.055)
    d.pieslice((0.02 * k, 0.38 * k, 0.50 * k, 0.92 * k), 90, 270, fill=f)
    d.pieslice((1.20 * k, 0.38 * k, 1.68 * k, 0.92 * k), -90, 90, fill=f)
    out["head"] = done(im)
    im, d, k = canvas(2.3, 0.9)  # centre-positive supply plug
    y = 0.45
    d.line((0.03 * k, y * k, 0.26 * k, y * k), fill=f, width=round(0.05 * k))
    arc(d, k, 1.02, y, 0.42, 48, 312, 0.055)
    d.ellipse((0.88 * k, 0.28 * k, 1.22 * k, 0.62 * k), fill=f)
    d.line((1.1 * k, y * k, 1.66 * k, y * k), fill=f, width=round(0.05 * k))
    d.line((1.86 * k, y * k, 2.22 * k, y * k), fill=f, width=round(0.05 * k))
    d.line((2.04 * k, (y - 0.13) * k, 2.04 * k, (y + 0.13) * k), fill=f, width=round(0.05 * k))
    out["dc"] = done(im)
    for name, a, b in (("in", 1.2, 0.68), ("out", 0.68, 1.2), ("in2", 0.0, 0.52)):  # waves above and below, with an arrow
        im, d, k = canvas(1.22, 1.16)
        for r in (0.17, 0.32, 0.45, 0.56):
            arc(d, k, 0.6, 0.58, r, 218, 322, 0.042)
            arc(d, k, 0.6, 0.58, r, 38, 142, 0.042)
        d.line((a * k, 0.58 * k, b * k, 0.58 * k), fill=f, width=round(0.045 * k))
        q = 0.2 if a > b else -0.2
        d.polygon([(b * k, 0.58 * k), ((b + q) * k, 0.50 * k), ((b + q) * k, 0.66 * k)], fill=f)
        out[name] = done(im)
    im, d, k = canvas(1.3, 0.72)  # adat optical: white letters in a black field, a boxed line under it
    d.rectangle((0.02 * k, 0.02 * k, 1.0 * k, 0.46 * k), fill=f)
    d.rectangle((0.02 * k, 0.46 * k, 1.0 * k, 0.69 * k), outline=f, width=round(0.022 * k))
    fo = art.font("Nimbus Sans:bold", 0.50 * k)
    d.text((0.51 * k, 0.462 * k), "adat", font=fo, fill=(0, 0, 0, 0), anchor="ms")
    d.text((0.51 * k, 0.655 * k), "OPTICAL", font=art.font("Nimbus Sans", 0.195 * k), fill=f, anchor="ms")
    d.ellipse((1.05 * k, 0.04 * k, 1.27 * k, 0.26 * k), outline=f, width=round(0.018 * k))
    d.text((1.16 * k, 0.155 * k), "R", font=art.font("Nimbus Sans", 0.17 * k), fill=f, anchor="mm")
    out["adat"] = done(im)
    im, d, k = canvas(1.1, 1.0)  # single-ended SCSI
    d.polygon([(x * k, y * k) for x, y in ((0.06, 0.5), (0.52, 0.06), (0.98, 0.5), (0.52, 0.94))], outline=f, width=round(0.07 * k))
    d.line((0.5 * k, 0.5 * k, 0.95 * k, 0.5 * k), fill=f, width=round(0.07 * k))
    out["scsi"] = done(im)
    im, d, k = canvas(1.25, 0.95)  # parallel: two strokes falling to the right
    for x in (0.06, 0.66):
        d.line((x * k, 0.05 * k, (x + 0.5) * k, 0.9 * k), fill=f, width=round(0.075 * k))
    out["par"] = done(im)
    im, d, k = canvas(1.8, 1.1)  # network: one square above two, on a common line
    for x, y in ((0.9, 0.18), (0.42, 0.9), (1.38, 0.9)):
        d.rectangle(((x - 0.17) * k, (y - 0.15) * k, (x + 0.17) * k, (y + 0.15) * k), fill=f)
    for q in ((0.02, 0.54, 1.78, 0.54), (0.9, 0.2, 0.9, 0.54), (0.42, 0.54, 0.42, 0.9), (1.38, 0.54, 1.38, 0.9)):
        d.line([v * k for v in q], fill=f, width=round(0.07 * k))
    out["lan"] = done(im)
    im, d, k = canvas(0.95, 0.85)
    d.polygon([(0.02 * k, 0.42 * k), (0.93 * k, 0.03 * k), (0.93 * k, 0.82 * k)], fill=f)
    out["tri"] = done(im)
    im, d, k = canvas(1.9, 0.72)  # keyboard
    d.rectangle((0.03 * k, 0.03 * k, 1.87 * k, 0.69 * k), outline=f, width=round(0.05 * k))
    d.rectangle((0.32 * k, 0.32 * k, 1.58 * k, 0.55 * k), fill=(*INK, 150))
    out["kbd"] = done(im)
    im, d, k = canvas(1.1, 1.5)  # mouse
    d.line([(x * k, y * k) for x, y in ((0.45, 0.02), (0.60, 0.16), (0.48, 0.24), (0.55, 0.40))], fill=f, width=round(0.045 * k), joint="curve")
    d.rounded_rectangle((0.04 * k, 0.40 * k, 1.04 * k, 1.46 * k), radius=0.40 * k, outline=f, width=round(0.05 * k))
    d.rounded_rectangle((0.04 * k, 0.40 * k, 1.04 * k, 0.9 * k), radius=0.2 * k, outline=f, width=round(0.05 * k))
    d.rectangle((0.09 * k, 0.72 * k, 0.99 * k, 0.95 * k), fill=(*INK, 0))
    d.line((0.05 * k, 0.70 * k, 1.03 * k, 0.70 * k), fill=f, width=round(0.05 * k))
    d.line((0.04 * k, 0.68 * k, 0.04 * k, 1.1 * k), fill=f, width=round(0.05 * k) * 2)
    d.line((1.04 * k, 0.68 * k, 1.04 * k, 1.1 * k), fill=f, width=round(0.05 * k))
    for x in (0.36, 0.72):
        d.line((x * k, 0.42 * k, x * k, 0.70 * k), fill=f, width=round(0.05 * k))
    out["mouse"] = done(im)
    for n in ("1", "2"):
        im, d, k = canvas(1, 1)
        d.ellipse((0.04 * k, 0.04 * k, 0.96 * k, 0.96 * k), outline=f, width=round(0.05 * k))
        d.text((0.5 * k, 0.51 * k), n, font=art.font("Nimbus Sans", 0.66 * k), fill=f, anchor="mm")
        out["n" + n] = done(im)
    im, d, k = canvas(1.3, 1.1)  # graphics
    d.rectangle((0.05 * k, 0.05 * k, 1.25 * k, 0.80 * k), outline=f, width=round(0.05 * k))
    d.polygon([(x * k, y * k) for x, y in ((0.42, 0.80), (0.88, 0.80), (0.78, 0.95), (0.52, 0.95))], fill=f)
    d.line((0.22 * k, 1.0 * k, 1.08 * k, 1.0 * k), fill=f, width=round(0.045 * k))
    out["crt"] = done(im)
    im, d, k = canvas(2.7, 1.2)  # stereo glasses, 3-D
    w = round(0.035 * k)
    for p in (((0.05, 0.18), (0.18, 0.14), (0.52, 0.36), (0.55, 0.58), (0.45, 0.62), (0.05, 0.18)),
              ((0.55, 0.36), (1.02, 0.22), (1.40, 0.14), (1.42, 0.38), (1.10, 0.50), (1.02, 0.42), (0.92, 0.48), (0.55, 0.60), (0.55, 0.36)),
              ((0.62, 0.40), (0.90, 0.31), (0.88, 0.44), (0.62, 0.53), (0.62, 0.40)), ((1.08, 0.27), (1.34, 0.19), (1.34, 0.34), (1.12, 0.42), (1.08, 0.27)),
              ((1.40, 0.14), (1.02, 0.02), (0.92, 0.10), (1.08, 0.20))):  # fmt: skip
        d.line([((x + 0.02) * k, (y + 0.02) * k) for x, y in p], fill=f, width=w, joint="curve")
    d.text((1.45 * k, 0.84 * k), "3-D", font=art.font("Nimbus Sans:italic", 0.42 * k), fill=f, anchor="ls")
    out["stereo"] = done(im)
    for name in ("power", "reset"):  # moulded signs beside the switches; the reset one is a turning arrow
        im, d, k = canvas(1, 1, ink=(8, 58, 68))
        g = (8, 58, 68, 255)
        if name == "power":
            d.arc((0.12 * k, 0.16 * k, 0.88 * k, 0.92 * k), -58, 238, fill=g, width=round(0.09 * k))
            d.line((0.5 * k, 0.05 * k, 0.5 * k, 0.5 * k), fill=g, width=round(0.09 * k))
        else:
            d.arc((0.12 * k, 0.12 * k, 0.88 * k, 0.88 * k), -40, 268, fill=g, width=round(0.09 * k))
            d.polygon([(x * k, y * k) for x, y in ((0.78, 0.02), (0.95, 0.36), (0.60, 0.34))], fill=g)
            d.line((0.5 * k, 0.34 * k, 0.5 * k, 0.66 * k), fill=g, width=round(0.10 * k))
        out[name] = done(im)
    return out


def rear_plate():
    """The type plate over the fan, 133 x 28.6 mm."""
    k = 11 * 2
    w, h = 133, 28.6
    im = art.Image.new("RGB", (round(w * k), round(h * k)), PLATE)
    d = art.ImageDraw.Draw(im)
    t = TEAL

    def say(s, x, y, size, spec="Nimbus Sans", anchor="ls"):
        d.text((x * k, y * k), s, font=art.font(spec, size * k * 1.38), fill=t, anchor=anchor)

    for a, b in (((69.0, 0), (69.0, h)), ((95.2, 0), (95.2, h)), ((95.2, 5.6), (w, 5.6)), ((95.2, 17.2), (w, 17.2))):
        d.line((a[0] * k, a[1] * k, b[0] * k, b[1] * k), fill=t, width=round(0.5 * k))
    q = sgi_art.cube_flat(round(8.6 * k), t)
    im.paste(q, (round(15.6 * k), round(1.6 * k)), q)
    q = sgi_art.wordmark("SiliconGraphics", 200, t)
    q = q.resize((round(28 * k), round(28 * k * q.height / q.width)), art.Image.LANCZOS)
    im.paste(q, (round(25.8 * k), round(4.0 * k)), q)
    q = octane(k, t)
    q = q.resize((round(57.5 * k), round(57.5 * k * q.height / q.width)), art.Image.LANCZOS)
    im.paste(q, (round(5.0 * k), round(11.8 * k)), q)
    say("TM", 63.2, 14.4, 0.9)
    say("2011 N. Shoreline Blvd., Mtn. View, CA 94039", 34.0, 23.6, 1.25, anchor="ms")
    say("MADE IN USA", 34.0, 26.4, 1.25, anchor="ms")
    # CSA mark
    x, y = 74.6, 5.6
    d.arc(((x - 3.0) * k, (y - 3.0) * k, (x + 3.0) * k, (y + 3.0) * k), 35, 325, fill=t, width=round(0.75 * k))
    say("SA", x + 0.4, y, 2.0, "Nimbus Sans:bold", "mm")
    d.ellipse(((x + 2.9) * k, (y - 0.8) * k, (x + 4.5) * k, (y + 0.8) * k), outline=t, width=round(0.2 * k))
    say("NRTL/C", 72.0, 11.2, 1.05)
    say("LR96309", 72.0, 13.0, 1.05)
    # TUV mark: triangle in a box with a rounded field
    d.rounded_rectangle((80.6 * k, 2.8 * k, 94.0 * k, 9.4 * k), radius=1.6 * k, outline=t, width=round(0.25 * k))
    d.line((86.0 * k, 2.8 * k, 86.0 * k, 9.4 * k), fill=t, width=round(0.25 * k))
    d.polygon([(83.3 * k, 3.7 * k), (85.5 * k, 7.6 * k), (81.1 * k, 7.6 * k)], outline=t, width=round(0.45 * k))
    say("EN60950", 90.0, 6.1, 1.1, anchor="mm")
    ce(d, k, 77.6, 21.6, 5.4, t)
    say("Model No: CMNB015ANF", 97.4, 3.9, 1.3)
    for i, s in enumerate(("This device has been tested for home or", "office use to comply with FCC Part 15,", "Canada DOC, Japan VCCI and European", "radio frequency emissions requirements.", "Refer to User Manual for full information.")):
        say(s, 97.4, 8.0 + 2.0 * i, 1.2)
    say("VCCI", 103.6, 20.0, 1.05, anchor="ms")
    say("Class 1", 103.6, 21.7, 1.05, anchor="ms")
    say("CISPR 22", 119.5, 20.0, 1.05, anchor="ms")
    say("Class A", 119.5, 21.7, 1.05, anchor="ms")
    say("Copyright 1997 Silicon Graphics, Inc.", 99.2, 24.8, 1.1)
    say("All rights reserved", 99.2, 26.7, 1.1)
    im = im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)
    import numpy as np  # the glitter of the silver foil

    rng = np.random.default_rng(5)
    px = np.asarray(im).astype(float)
    n = rng.normal(0, 7, px.shape[:2]) + (rng.random(px.shape[:2]) > 0.985) * rng.uniform(20, 70, px.shape[:2])
    dark = px[..., 0] > 120  # the foil, not the print
    return art.Image.fromarray(np.clip(px + (n * np.where(dark, 1, 0.3))[..., None], 0, 255).astype("uint8"))


def ce(d, k, x, y, h, ink):
    """CE mark on its two circles."""
    r, w = h / 2, h * 0.14
    for cx, bar in ((x + r, False), (x + r + h * 0.86, True)):
        d.arc(((cx - r) * k, (y - r) * k, (cx + r) * k, (y + r) * k), 90, 270, fill=ink, width=round(w * k))
        if bar:
            d.rectangle(((cx - r + w * 0.6) * k, (y - w / 2) * k, (cx - r * 0.12) * k, (y + w / 2) * k), fill=ink)


def cpu_label():
    """Three fields for the processor upgrades; the bar code sticker over the first right one is left out."""
    k = 24
    im = art.Image.new("RGB", (97 * k, round(21.2 * k)), (38, 116, 128))
    d = art.ImageDraw.Draw(im)
    silver = (182, 182, 177)
    boxes = ((2.0, 1.4, 43.0, 10.2, "CPU UPGRADE  1"), (2.0, 10.9, 43.0, 19.8, "CPU UPGRADE  2"), (48.0, 10.9, 95.0, 19.8, "CPU UPGRADE  3"), (43.7, 1.4, 95.0, 10.2, ""))
    for x0, y0, x1, y1, s in boxes:
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=silver)
        d.text(((x0 + x1) / 2 * k, (y0 + y1) / 2 * k), s, font=art.font("Nimbus Sans", 2.9 * 1.38 * k), fill=(40, 104, 114), anchor="mm")
    return im.resize((97 * 10, 212), art.Image.LANCZOS)


def face13w3():
    """13W3 as it stands before turning: two coaxial contacts at the viewer's left, one at the right, ten pins between."""
    pins = [((i - 2) * 2.77 + 2.9 - 1.4, z, 0.6) for i in range(5) for z in (1.42,)]
    pins += [((i - 2) * 2.77 + 2.9, -1.42, 0.6) for i in range(5)]
    return ports.face_art(39.3, 8.7, pins, coax=((-16.2, 0, 2.3), (-9.4, 0, 2.3), (16.2, 0, 2.3)))


def cross_art():
    im, d, k = canvas(1, 1)
    for a in (28, 118):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        n = 0.11
        p = [(0.5 + c * u - s * v, 0.5 + s * u + c * v) for u, v in ((-0.44, -n), (0.44, -n), (0.44, n), (-0.44, n))]
        d.polygon([(x * k, y * k) for x, y in p], fill=(38, 38, 40, 235))
    return done(im)


def lock(kind):
    """LED signs on the keyboard: 1, A or an arrow, beside a padlock."""
    im, d, k = canvas(1.15, 0.62)
    f = (*INK, 255)
    if kind == "arrow":
        d.line((0.22 * k, 0.08 * k, 0.22 * k, 0.40 * k), fill=f, width=round(0.07 * k))
        d.polygon([(0.08 * k, 0.32 * k), (0.36 * k, 0.32 * k), (0.22 * k, 0.55 * k)], fill=f)
    else:
        d.text((0.22 * k, 0.56 * k), kind, font=art.font("Nimbus Sans:bold", 0.68 * k), fill=f, anchor="ms")
    d.rounded_rectangle((0.52 * k, 0.26 * k, 0.98 * k, 0.57 * k), radius=0.04 * k, fill=f)
    d.arc((0.58 * k, 0.04 * k, 0.92 * k, 0.42 * k), 180, 360, fill=f, width=round(0.07 * k))
    d.ellipse((0.71 * k, 0.36 * k, 0.79 * k, 0.44 * k), fill=(190, 194, 200, 255))
    return done(im)


# operators of the number pad: x, baseline and size read from k1
BIG = {"/": (1.4, 9.0, 4.0), "*": (1.3, 10.6, 4.3), "-": (1.1, 8.7, 5.3), "+": (1.2, 18.0, 3.1)}


def keys():
    """The RT6856T's caps: the AT-101 set of sgi_art, with this keyboard's own spacing and its three-line legends."""
    out = sgi_art.at101_keys()
    u = kb.U
    for k in out:
        c = k.x / u
        if k.y < 0:
            k.y = -1.47 * u
            for a, b in ((1.95, 1.94), (6.37, 6.49), (10.8, 11.0)):
                if a - 0.01 < c < a + 3.2:
                    k.x += (b - a) * u
                    break
        if c > 18.4:
            k.x += 0.33 * u
        elif c > 15.2:
            k.x += 0.18 * u
        items = []
        for it in k.items:
            if it[0] == "t" and it[4] == "Print\nScreen":
                items.append((it[0], 1.1, 2.9, 1.95, "Print\nScrn\nSysRq"))
            elif it[0] == "t" and it[4] == "Pause":
                items += [(it[0], 1.1, 3.6, 2.45, "Pause"), (it[0], 1.1, 8.8, 2.45, "Break"), ("fn", 1.1, 5.2, 7.2, lambda d, x, y, s, ink: d.line((x, y, x + s, y), fill=ink, width=max(1, round(s * 0.035))))]
            elif it[0] == "t" and it[4] in BIG:
                items.append((it[0], *BIG[it[4]], it[4]))
            elif it[0] == "t":  # the words stand 2.7 mm high (k1)
                items.append((it[0], it[1], it[2], it[3] * (1.26 if it[3] < 2.5 else 1.07), it[4]))
            else:
                items.append(it)
        k.items = items
    return out


def metal(path, tones, spangle, seed, stretch=1, n=512):
    """Tileable sheet metal: slow clouds between two tones, with a fine spangle on top. Drawn, not photographed."""
    import numpy as np

    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] * 2 * np.pi / n

    def cloud(lo, hi, count):
        out = np.zeros((n, n))
        for _ in range(count):
            fx, fy = rng.integers(-hi, hi + 1), rng.integers(-hi, hi + 1) * stretch
            if max(abs(fx), abs(fy)) < lo:
                fx = lo
            out += np.sin(fx * x + fy * y + rng.uniform(0, 6.28)) / math.hypot(fx, fy) ** 0.6
        return (out - out.mean()) / out.std()

    c = np.clip(0.5 + 0.30 * cloud(1, 4, 14) + 0.12 * cloud(6, 14, 24), 0, 1)[..., None]
    px = np.array(tones[0]) * (1 - c) + np.array(tones[1]) * c
    fine = art.Image.fromarray(rng.integers(0, 255, (n // 2, n // 2)).astype("uint8")).resize((n, n), art.Image.BILINEAR)
    px = px * (1 + spangle * (np.asarray(fine) / 127.5 - 1)[..., None])
    art.Image.fromarray(np.clip(px, 0, 255).astype("uint8")).save(path)


def mesh(path):
    """Brown mesh behind the slots: staggered rows of flat openings, tileable (SLOTS, SIDE)."""
    n = 256
    im = art.Image.new("RGB", (n * 2, n * 2), (124, 114, 98))
    d = art.ImageDraw.Draw(im)
    p = n * 2 / 20
    for r in range(-1, 22):
        for c in range(-1, 22):
            x, y = (c + 0.5 * (r % 2)) * p, r * p
            d.ellipse((x - p * 0.40, y - p * 0.27, x + p * 0.40, y + p * 0.27), fill=(24, 23, 21))
    im.resize((n, n), art.Image.LANCZOS).save(path)


def artwork(a):
    at = art.Atlas(1536, 1024)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    put("octane", octane(14, SILVER))
    q = sgi_art.wordmark("SiliconGraphics", 150, SILVER)
    put("sgw", q.resize((680, round(680 * q.height / q.width)), art.Image.LANCZOS))
    for name, pic in signs().items():
        px = 150 if pic.height > 40 else 60
        put(name, pic.resize((round(pic.width * px / pic.height), px), art.Image.LANCZOS) if pic.height > px else pic)
    for s, spec in (("IN", ""), ("OUT", ""), ("R", ""), ("L", ""), ("LINE", ""), ("COAXIAL", ""), ("DIGITAL", ""), ("10VDC 0.5A", "")):
        put("t_" + s, art.text(s, "Nimbus Sans" + spec, 60, INK, 2, 1.12))
    put("cross", cross_art())
    put("sil", sgi_art.wordmark("Silicon", 90, INK))
    put("gra", sgi_art.wordmark("Graphics", 90, INK))
    put("cube", sgi_art.cube_flat(170, INK))
    for s in ("1", "A", "arrow"):
        put("k_" + s, lock(s))
    at.im.save(f"{a}/octane_decals.png")
    sh = art.Atlas(2048, 1024, (60, 60, 62, 255))
    for name, pic in (("plate", rear_plate()), ("cpu", cpu_label()), ("13w3", face13w3()), ("scsi68", ports.comb_art(42.8, 6.6, 34, 1.2, 2.5)),
                      ("par36", ports.comb_art(27.6, 5.2, 18, 1.27, 1.7)), ("db9f", ports.face_art(17.3, 8.7, ports.rows(9))), ("ps2", ports.minidin_art(9.6, 6))):  # fmt: skip
        out[name] = (sh.add(pic.convert("RGBA")), pic.width / pic.height)
    out["patch"] = {}
    for name, col in PATCH.items():
        q = sh.add(art.Image.new("RGBA", (10, 10), (*bytes.fromhex(col[1:]), 255)))
        out["patch"][name] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    sh.im.convert("RGB").save(f"{a}/octane_print.png")
    metal(f"{a}/octane_zinc.png", ((224, 231, 242), (243, 243, 240)), 0.055, 3)
    metal(f"{a}/octane_gilt.png", ((243, 238, 226), (230, 235, 240)), 0.045, 8)
    metal(f"{a}/octane_cast.png", ((228, 233, 234), (248, 248, 246)), 0.04, 5, 2)
    mesh(f"{a}/octane_mesh.png")
    sgi_art.specks(f"{a}/speck_gran.png", (226, 226, 226), [(96, 104, 128), (120, 118, 116), (80, 84, 110)], [(255, 255, 255), (250, 250, 240)], seed=9)
    out["keys"] = kb.legends(keys(), f"{a}/octane_keys.png", (42, 44, 52), "Nimbus Sans", sgi_art.TOPCUT)
    return out
