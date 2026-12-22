"""Macintosh 128K (M0001): connectors, plugs, plates and pictograms of the back.

Sources. Photo numbers are the project's reference folder (sellers' pictures, not in the repo).

  positions on the back      267830255797/10, a square view of the same case: the 24.99 mm screw pitch of its
                             DE-9 sockets gives 4.67 px/mm at the port row; higher up the scale follows
                             the case's 244 mm width. Its 512K plates are not used.
  socket row, screw posts    267830255797/10; order and pictograms also 287770267098/15 (a plain M0001)
  badge, "Macintosh" plate   287770267098/15; outlines from Commons, see apple_art.py
  rating plate               287770267098/16 (M0001, 120 V), size from /15; no serial number
  battery door, switch       267830255797/10; I and O printed dark as in 287770267098/14
  mains inlet, on end        267830255797/10 and 287770267098/16; plug and cord 840206667529/08
  mouse plug                 840206667529/08: ribs, square mouse mark, long thumbscrews. One of the two caps is
                             missing in the photo; the model has both.
  coiled cord and its plugs  820104052333/18-19: clear 4-way plugs, gilt contacts, flat grooved straight ends
  keyboard's rear socket     257628160266/11: grey 4-way socket, cable clamp slot, chain and Macintosh marks
ESTIMATED depths of the recesses; the socket under the front of the case (same type as in the
          keyboard; no photo from straight ahead).
"""

import math

import art
import geo
import ports as pt
from parts import mark

BACK = 277.0  # the back is built upright at this depth, then leaned by apple.on_back
SWATCH = {
    "black": "#17181c", "pale": "#d6cdb2", "rocker": "#8f897b", "brass": "#a98a52", "grey": "#4a4a4b",
    "clear": "#cfd0c9", "cable": "#8f897c", "dark": "#151514",
}  # fmt: skip
MOUSE, DISK, PRINT, MODEM, AUDIO = 72.0, 27.9, -17.0, -54.1, -78.1
ROW = 23.4
PLATE = (85.4, 94.6)
INLET = (-91.4, 98.4)


# --- art stage -------------------------------------------------------------


def emboss(mask, px=2):
    """Moulded-in line: a dark edge towards the light and a light one away from it."""
    from PIL import ImageChops

    up, down = ImageChops.offset(mask, -px, -px), ImageChops.offset(mask, px, px)
    dark, light = ImageChops.subtract(mask, down), ImageChops.subtract(mask, up)
    im = art.Image.new("RGBA", mask.size, (96, 88, 68, 0))
    im.paste((104, 95, 74), (0, 0), dark)
    im.paste((236, 228, 203), (0, 0), light)
    edge = ImageChops.lighter(dark, light).point(lambda v: v * 8 // 10)
    im.putalpha(ImageChops.lighter(edge, mask.point(lambda v: v * 3 // 10)))
    return im


def icon(kind, px=150):
    """The pictograms of the back, drawn from 267830255797/10 and 287770267098/15."""
    n = px * 3
    im = art.Image.new("L", (n, n), 0)
    d = art.ImageDraw.Draw(im)
    w = n // 34

    def ln(*p, t=w):
        d.line([(x * n, y * n) for x, y in p], fill=255, width=t, joint="curve")

    def bx(a, b, c, e, r=0.02):
        d.rounded_rectangle((a * n, b * n, c * n, e * n), radius=r * n, outline=255, width=w)

    if kind not in ("ac", "warn"):
        bx(0.03, 0.03, 0.97, 0.97, 0.06)
    if kind == "mouse":
        bx(0.29, 0.42, 0.71, 0.88, 0.04)
        bx(0.39, 0.33, 0.62, 0.55, 0.06)
        for i in range(3):
            ln((0.42, 0.28 - 0.06 * i), (0.5, 0.25 - 0.06 * i), (0.6, 0.28 - 0.06 * i))
    elif kind == "disk":
        bx(0.13, 0.33, 0.87, 0.67)
        ln((0.14, 0.52), (0.6, 0.52))
        bx(0.6, 0.44, 0.8, 0.58)
    elif kind == "print":
        ln((0.36, 0.56), (0.36, 0.2), (0.55, 0.2), (0.66, 0.32), (0.66, 0.56))
        ln((0.55, 0.2), (0.55, 0.32), (0.66, 0.32))
        ln(
            (0.36, 0.56),
            (0.2, 0.56),
            (0.2, 0.7),
            (0.14, 0.7),
            (0.14, 0.84),
            (0.8, 0.84),
            (0.8, 0.7),
            (0.74, 0.7),
            (0.74, 0.56),
            (0.66, 0.56),
        )
        bx(0.82, 0.6, 0.9, 0.78)
    elif kind == "phone":
        ln((0.12, 0.27), (0.2, 0.22), (0.31, 0.36), (0.25, 0.44), (0.32, 0.6), (0.44, 0.7), (0.54, 0.65), (0.66, 0.78),
           (0.6, 0.88), (0.42, 0.88), (0.22, 0.7), (0.12, 0.46), (0.12, 0.27))  # fmt: skip
        t = art.Image.new("L", (n, n // 5), 0)
        f = art.font("Helvetica:style=Bold", n // 6)
        art.ImageDraw.Draw(t).text((n // 2, n // 10), "0101010", font=f, fill=255, anchor="mm")
        t = t.rotate(47, expand=True, resample=art.Image.BICUBIC)
        im.paste(255, (round(0.64 * n - t.width / 2), round(0.36 * n - t.height / 2)), t)
    elif kind == "note":
        d.ellipse((0.28 * n, 0.62 * n, 0.52 * n, 0.82 * n), outline=255, width=w)
        ln(
            (0.46, 0.64),
            (0.46, 0.14),
            (0.52, 0.14),
            (0.7, 0.42),
            (0.62, 0.56),
            (0.62, 0.42),
            (0.52, 0.32),
            (0.52, 0.72),
        )
    elif kind == "lock":
        for i in range(3):
            t = art.Image.new("L", (n // 2, n // 4), 0)
            art.ImageDraw.Draw(t).rounded_rectangle(
                (n * 0.08, n * 0.06, n * 0.42, n * 0.19), n * 0.065, outline=255, width=w
            )
            t = t.rotate(-38, expand=True, resample=art.Image.BICUBIC)
            im.paste(255, (round((0.3 + 0.2 * i) * n - t.width / 2), round((0.35 + 0.155 * i) * n - t.height / 2)), t)
    elif kind == "battery":
        bx(0.36, 0.2, 0.64, 0.82)
        ln((0.44, 0.2), (0.44, 0.14), (0.56, 0.14), (0.56, 0.2))
        ln((0.45, 0.34), (0.55, 0.34))
        ln((0.5, 0.29), (0.5, 0.39))
        ln((0.45, 0.68), (0.55, 0.68))
    elif kind == "mac":
        bx(0.24, 0.12, 0.76, 0.88, 0.03)
        bx(0.32, 0.2, 0.68, 0.5, 0.03)
        ln((0.5, 0.62), (0.68, 0.62))
        ln((0.24, 0.76), (0.76, 0.76))
    elif kind == "ac":
        ln(*[(0.04 + 0.92 * i / 24, 0.5 - 0.13 * math.sin(i / 24 * 6.283)) for i in range(25)])
    elif kind == "warn":
        ln((0.5, 0.08), (0.95, 0.88), (0.05, 0.88), (0.5, 0.08), (0.55, 0.17))
        ln((0.5, 0.38), (0.5, 0.64))
        ln((0.5, 0.72), (0.5, 0.78))
    return emboss(im, n // 70).resize((px, px), art.Image.LANCZOS)


ICONS = "mouse disk print phone note lock battery mac ac warn".split()


def rating(k=13):
    """Rating plate; the coordinates are read off 287770267098/16 and straightened."""
    w, h = PLATE
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (226, 218, 195))
    d = art.ImageDraw.Draw(im)
    ink = (44, 42, 40)

    def at(x, y):
        q = y / 640
        return (x - 130 - 40 * q) / (632 - 70 * q) * w * k, (y - 3) / 638 * h * k

    def put(x, y, s, cap, bold=False, right=None, c=ink):
        """Baseline at y, capitals `cap` mm; stretched to end at `right` when the photo gives it."""
        f = art.font("Helvetica Neue:style=Bold" if bold else "Helvetica Neue:style=Medium", 200)
        a, b, e, g = f.getbbox(s, anchor="ls")
        t = art.Image.new("L", (e - a, g - b))
        art.ImageDraw.Draw(t).text((-a, -b), s, font=f, fill=255, anchor="ls")
        q = cap * k / 142.8
        u, v = at(x, y)
        ww = at(right, y)[0] - u if right else t.width * q * 1.06
        t = t.resize((round(ww), max(1, round(t.height * q))), art.Image.LANCZOS)
        im.paste(c, (round(u), round(v + b * q)), t)

    def box(x0, y0, x1, y1, **kw):
        d.rectangle((*at(x0, y0), *at(x1, y1)), **kw)

    put(276, 61, "Apple Computer, Inc.", 2.05, right=489)
    put(277, 83, "Cupertino, California 95014", 2.05, right=552)
    put(278, 106, "Made in U.S.A.", 2.05, right=423)
    put(577, 57, "Model Number:", 2.05, right=733)
    put(577, 81, "M0001", 2.05, True, 648)
    box(279, 131, 630, 164, outline=ink, width=3)
    put(303, 157, "FCC ID: BCG9GRM0001", 2.6, right=594)
    for y, s, r in ((203, "Certified to comply with Class B limits, Part", 712), (224, "15 of FCC Rules. See instructions if inter-", 688),
                    (246, "ference to radio reception is suspected.", 678), (283, "This product complies with DHHS Rules 21", 700),
                    (305, "CFR Subchapter J applicable at date of", 667), (326, "manufacture.", 415)):  # fmt: skip
        put(282 + (y - 203) * 0.055, y, s, 1.95, right=r)
    x, y = at(318, 373)
    r = 4.0 * k
    d.ellipse((x - r, y - r, x + r, y + r), outline=ink, width=round(0.3 * k))
    put(303, 380, "U", 2.6)
    put(318, 390, "L", 2.6)
    for y, s, rr in ((361, "Listed", 421), (382, "Office Equip.", 484), (402, "126Z", 407)):
        put(362, y, s, 1.9, right=rr)
    x, y = at(564, 375)
    r = 3.7 * k
    d.arc((x - r, y - r, x + r, y + r), 38, 322, fill=ink, width=round(0.75 * k))
    put(544, 388, "SA", 3.4, True, 583)
    box(172, 421, 278, 441, fill=ink)
    put(183, 438, "CAUTION", 1.95, True, 267, (226, 218, 195))
    put(190, 457, "Warning", 1.95, right=266)
    for cx, kind in ((202, 0), (258, 1)):
        d.polygon([at(cx, 465), at(cx - 20, 496), at(cx + 20, 496)], fill=ink)
        pale = (226, 218, 195)
        if kind:
            d.line([at(cx, 475), at(cx, 487)], fill=pale, width=round(0.4 * k))
            d.line([at(cx, 490), at(cx, 492.5)], fill=pale, width=round(0.4 * k))
        else:
            d.line(
                [at(cx + 3, 474), at(cx - 3, 483), at(cx + 3, 483), at(cx - 2, 493)], fill=pale, width=round(0.32 * k)
            )
    for y, s, r in ((437, "To prevent electrical shock, do not", 642), (456, "remove cover. No user serviceable", 645),
                    (476, "parts inside. Refer servicing to", 605), (495, "qualified service personnel.", 576)):  # fmt: skip
        put(293 + (y - 437) * 0.04, y, s, 1.95, True, r)
    d.line(
        [at(570 + 37 * i / 20, 522 - 5 * math.sin(i / 20 * 6.283)) for i in range(21)], fill=ink, width=round(0.35 * k)
    )
    for y, s, r in ((550, "Apple and the Apple", 483), (569, "logo are registered", 473), (587, "trademarks of", 427),
                    (606, "Apple Computer, Inc.", 490)):  # fmt: skip
        put(298 + (y - 550) * 0.04, y, s, 1.85, right=r)
    for y, s, r in ((549, "120 VAC", 648), (567, "50-60 Hz", 660), (586, "1 Amp", 627), (604, "60 W", 616)):
        put(569, y, s, 1.85, True, r)
    put(299, 631, "B1", 1.2)
    m = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 3.4 * k, fill=255)
    art.ImageDraw.Draw(im).rounded_rectangle(
        (0, 0, im.width - 1, im.height - 1), 3.4 * k, outline=(176, 166, 140), width=round(0.35 * k)
    )
    im = im.convert("RGBA")
    im.putalpha(m)
    return im


def prints(a, put):
    """Decals through `put`; socket faces and plain colours go on an opaque sheet."""
    put("rating", rating())
    for n in ICONS:
        put("i_" + n, icon(n))
    pane = art.Image.new("RGBA", (64, 64), (226, 228, 222, 235))  # clear plastic: bright edges, thin middle
    pane.paste((214, 217, 212, 70), (5, 5, 59, 59))
    put("clear", pane)
    pa = art.Atlas(1024, 512, (143, 137, 124, 255), 6)
    out = {}
    for n in (9, 19):
        w, h, _ = pt.DSUB[n]
        out[f"d{n}"] = (pa.add(pt.face_art(w + 0.4, h + 0.4, pt.rows(n)).convert("RGBA")), 1)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = pa.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pa.im.convert("RGB").save(f"{a}/apple_print.png")
    return out


# --- geometry --------------------------------------------------------------


def back(m, arts, ob, lean):
    """`ob` is the shell; `lean` turns a part built upright at y = BACK onto the sloping back."""
    y, c, d = BACK, m["case"], m["dark"]
    out = []

    def recess(x, z, w, h, dep, r=1.0, mat=None, top=3):
        o = geo.prism("s", geo.rrect(w, h, r, 4, x, z), "y", y - dep, y + top, None)
        geo.cut(ob, [lean(o)], mat or c)

    def block(name, x, z, w, h, lo, hi, mat, r=0.4, seg=2):
        out.append(geo.box(name, (w, hi - lo, h), (x, y + (lo + hi) / 2, z - h / 2), m[mat], r, seg))
        return out[-1]

    def pic(name, x, z, h, off=0.12):
        out.append(mark(m, arts, name, h, (x, y + off, z), (-1, 0, 0)))

    # badge and name plate in their shallow beds
    recess(102.9, 238.6, 18.2, 17.4, 0.9, 1.2)
    recess(64.1, 238.6, 58.0, 17.4, 0.9, 1.2)
    out.append(mark(m, arts, "badge", 17.0, (102.9, y - 0.7, 238.6), (-1, 0, 0)))
    out.append(mark(m, arts, "plate", 17.0, (64.1, y - 0.7, 238.6), (-1, 0, 0)))
    recess(-35.0, 121.7, PLATE[0] + 0.8, PLATE[1] + 0.8, 0.5, 3.6)
    out.append(mark(m, arts, "rating", PLATE[1], (-35.0, y - 0.4, 121.7), (-1, 0, 0)))
    # one straight channel: battery door, switch, mains inlet
    f = y - 2.6
    recess(-94.8, 161.5, 30.0, 171.0, 2.6, 3.2)
    door = block("door", -94.8, 209.0, 25.4, 74.6, -2.7, -0.9, "case", 0.5)
    geo.cut(door, [geo.box("s", (10.6, 6, 5.4), (-94.6, y, 240.8), None, 0)], c)
    block("latchgap", -92.6, 243.2, 9.4, 5.2, -2.65, -2.3, "dark", 0)
    block("latch", -95.2, 244.6, 7.6, 3.6, -2.4, 0.1, "case", 0.5)
    pic("i_battery", -95.6, 206.0, 12.4, -0.85)
    for z in (169.6, 119.6):  # joints across the channel
        block("joint", -94.8, z, 29.4, 0.3, -2.62, -2.52, "rocker", 0)
    # switch: pale frame, rocker pressed in at the top
    block("frame", -92.0, 145.6, 15.2, 30.0, -2.7, -1.5, "pale", 0.9)
    block("gap", -92.0, 145.6, 11.6, 26.4, -1.8, -1.44, "black", 0)
    rk = geo.prism(
        "rocker", [(-3.0, 12.4), (-1.2, 12.4), (-0.9, 0.6), (1.5, -12.2), (-3.0, -12.4)], "x", -5.0, 5.0, m["rocker"]
    )
    geo.bevel(rk, 0.45, 2, 30)
    out.append(geo.move(rk, (-92.0, y, 145.6)))
    out.append(mark(m, arts, "i_on", 5.0, (-92.0, y - 0.82, 152.0), (-1, 0, 0), (0, 0.02, 1)))
    out.append(mark(m, arts, "i_off", 4.4, (-92.0, y + 0.72, 138.4), (-1, 0, 0), (0, -0.18, 1)))
    pic("i_ac", -92.0, 115.8, 11.0, -2.5)
    # mains inlet stands on end: black surround, earth blade to the left
    x, z = INLET
    recess(x, z, 23.4, 29.2, 14.0, 4.6, m["black"])
    ring = [
        (geo.rrect(w, h, r, 4), y - q)
        for w, h, r, q in (
            (23.4, 29.2, 4.6, 2.8),
            (23.0, 28.8, 4.4, 1.9),
            (18.4, 24.8, 2.6, 1.9),
            (17.4, 24.4, 2.4, 4.2),
        )
    ]
    out.append(pt.turned("inlet", ring, m["black"], x, z))
    hole = [(b, -a) for a, b in pt.iec_outline(24.4, 16.8, 4.6)]
    out.append(pt.plate("floor", geo.rrect(18, 25, 2, 2), x, z, y - 13.5, m["black"]))
    out.append(pt.turned("throat", [(hole, y - 4.0), (hole, y - 13.4)], m["black"], x, z))
    for b in pt.blades(m, 0, 0, y - 2.0):
        out.append(geo.move(b, (x, 0, z), (0, -90, 0)))
    # security slot low on the left
    geo.cut(ob, [lean(geo.box("s", (5.6, 20, 34.4), (109.0, y, 69.4), None, 0))], d)
    pic("i_lock", 96.6, 75.6, 12.0)
    # case screws deep in their holes
    for s in (-1, 1):
        o = geo.prism("s", pt.circle(5.1, 20, s * 96.9, 42.2), "y", y - 11, y + 3, None)
        geo.cut(ob, [lean(o)], c)
        out.append(
            pt.turned(
                "screw",
                [(pt.circle(3.9, 14), y - 11), (pt.circle(3.9, 14), y - 7.6), (pt.circle(3.3, 14), y - 7)],
                m["grey"],
                s * 96.9,
                42.2,
                False,
                True,
            )
        )
        out.append(pt.plate("torx", pt.circle(1.6, 6), s * 96.9, 42.2, y - 6.95, m["black"]))
        pic("i_warn", s * 96.9, 51.6, 7.0)
    # the socket row
    recess(0, 25.0, 220.4, 20.8, 5.0, 3.6)
    f = y - 5.0
    for x, n, name, dx in (
        (MOUSE, 9, "mouse", 1.5),
        (DISK, 19, "disk", -0.3),
        (PRINT, 9, "print", -0.6),
        (MODEM, 9, "phone", -1.0),
    ):
        w = 45.9 if n == 19 else 32.4
        geo.cut(ob, [lean(geo.box("s", (w, 8, 12.0), (x, f + 2, ROW - 6.0), None, 0))], c)
        out.append(pt.plate("flange", geo.rrect(w - 0.2, 11.8, 0.4, 1), x, ROW, f - 1.9, m["steel"]))
        out.extend(pt.dsub(m, arts, n, x, ROW, f - 1.9, f"d{n}", posts=False))
        for q in (-1, 1):  # round threaded posts
            s = [(pt.circle(r, 12), f - 1.9 + e) for r, e in ((2.6, 0), (2.6, 5.6), (2.2, 6.0), (1.3, 6.0), (1.3, 3.0))]
            out.append(pt.turned("post", s, m["steel"], x + q * pt.DSUB[n][2] / 2, ROW, False, True))
        pic("i_" + name, x + dx, 43.6, 12.1)
    x = AUDIO
    geo.cut(ob, [lean(geo.prism("s", pt.circle(5.2, 20, x, ROW + 0.4), "y", f - 2, f + 9, None))], c)
    out += pt.jack(m, x, ROW + 0.4, f - 2, 3.5, 1.9, 3.4)
    out[-1] = pt.plate("ahole", pt.circle(1.9, 12), x, ROW + 0.4, f + 0.2, m["black"])
    pic("i_note", x - 2.1, 43.6, 12.1)
    return [lean(o) for o in out]


def phone_socket(m, x, z, y, s=1):
    """Grey 4-way handset socket; its mouth looks to +Y (s=1) or -Y. Latch slot down."""
    body = geo.box("sock", (13.2, 11, 13.6), (0, -5.5, -6.8), m["grey"], 0.3, 1)
    o = [(-4.1, 5.4), (4.1, 5.4), (4.1, -1.6), (2.2, -1.6), (2.2, -3.4), (1.6, -3.4), (1.6, -5.4), (-1.6, -5.4), (-1.6, -3.4),
         (-2.2, -3.4), (-2.2, -1.6), (-4.1, -1.6)]  # fmt: skip
    geo.cut(body, [geo.prism("s", o, "y", -9.5, 2, None)], m["black"])
    p = [body] + [geo.box("wire", (0.5, 7, 0.45), ((i - 1.5) * 1.25, -4.6, 4.5), m["brass"], 0) for i in range(4)]
    return [geo.move(q, (x, y, z), (0, 0, 0 if s > 0 else 180)) for q in p]


def phone_plug(m, arts, x, z, y, s=1):
    """Clear 4-way plug seated in `phone_socket`, latch down. Cord, wires and contacts show through."""
    w, h, y0, y1, zc = 7.7, 6.6, -6.6, 5.2, 1.9
    ym, d, mid = (y0 + y1) / 2, y1 - y0, zc + 0.5
    p = [geo.box("jacket", (4.9, 5.4, 2.5), (0, y1 - 2.7, mid - 1.25), m["cable"], 0.5, 1),
         geo.box("strain", (3.4, 1.7, 0.5), (0, y1 - 3.4, mid + 1.25), m["clear"], 0)]  # fmt: skip
    for i in range(4):
        cx = (i - 1.5) * 1.02
        p.append(geo.box("wire", (0.62, 5.2, 0.62), (cx, y0 + 3.9, mid - 0.31), m["pale"], 0))
        p.append(geo.box("contact", (0.32, 3.2, 1.7), (cx, y0 + 2.2, zc + h / 2 - 1.9), m["brass"], 0))
    for a, b, at, right, up in (
        (w, d, (0, ym, zc + h / 2), (1, 0, 0), (0, 1, 0)), (w, d, (0, ym, zc - h / 2), (-1, 0, 0), (0, 1, 0)),
        (d, h, (w / 2, ym, zc), (0, 1, 0), (0, 0, 1)), (d, h, (-w / 2, ym, zc), (0, -1, 0), (0, 0, 1)),
        (w, h, (0, y1, zc), (-1, 0, 0), (0, 0, 1)),
    ):  # fmt: skip
        p.append(geo.decal("d_clear", a, b, at, right, up, m["decal"], arts["clear"][0]))
    lo = zc - h / 2
    p.append(
        geo.prism(
            "latch",
            [(y0 + 1, lo), (y0 + 1, lo - 0.8), (y1 - 0.6, lo - 2.5), (y1 - 0.6, lo - 1.8)],
            "x",
            -1.6,
            1.6,
            m["clear"],
        )
    )
    return [geo.move(q, (x, y, z), (0, 0, 0 if s > 0 else 180)) for q in p]


def flat_cord(name, pts, mat):
    """The straight ends of the coiled cord: flat, with a groove along the middle."""
    return [geo.tube(name, [(a + q * 1.15, b, c) for a, b, c in pts], 1.3, mat, 8, 8) for q in (-1, 1)]


def mouse_plug(m, arts, x, z, y):
    """Moulded DE-9 plug with a ribbed grip and two long thumbscrews. Cord leaves at y + 44."""
    s = [(34.6, 13.4, 2.0, y + 1.6), (34.6, 13.4, 2.0, y + 6.4), (30, 13.4, 2.4, y + 7.6), (25, 13.4, 3, y + 9)]
    s += [(25, 13.4, 3, y + 25), (22, 12.4, 4, y + 29), (11, 10, 4, y + 33.5)]
    s += [(8.8, 8.8, 4, y + 34), (8.4, 8.4, 4, y + 43.4), (6.6, 6.6, 3, y + 44)]
    p = [pt.grip("mplug", s, m["cable"], x, z)]
    for i in range(5):  # finger ribs across the top
        p.append(geo.box("rib", (9.4, 0.9, 0.7), (x, y + 17.6 + 2.0 * i, z + 6.6), m["cable"], 0))
    p.append(mark(m, arts, "i_mouse", 6.4, (x, y + 12.4, z + 6.78), (-1, 0, 0), (0, -1, 0)))
    for q in (-1, 1):
        c = [
            (pt.circle(r, 14), yy)
            for r, yy in (
                (4.2, y + 5),
                (4.2, y + 23),
                (3.0, y + 23.4),
                (3.0, y + 25.5),
                (3.7, y + 26),
                (3.7, y + 38.4),
                (3.1, y + 39),
            )
        ]
        p.append(pt.turned("thumb", c, m["cable"], x + q * 12.5, z, False, True))
    return p


def mains_plug(m, x, z, y):
    """The black cord connector turned so that its cord hangs from the middle; earth to the left."""
    return [geo.move(pt.iec_plug(m, 0, 0, y), (x, 0, z), (0, -90, 0))]
