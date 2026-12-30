"""What stood on the desk with an Ultra 80 or a Blade 1000: the 21-inch FD Premium monitor (Sun X7136A, 365-1399, built by Sony as a
GDM-5410), the Type 6 keyboard and the three-button Crossbow mouse.

Monitor: 501 x 498 x 498 mm (Sun's handbook); every other size is scaled from Sun's three straight pictures
(naytto-prem-365-1399_front, _side, _rear, 288 px wide: 1.9 mm a pixel). Keyboard: 19.05 mm key pitch, the rest scaled on it from
type6-xah-487dP.jpg. Mouse: scaled on the keyboard in type6-dex-835497.jpg. Origins: middle of the footprint, on the desk.
"""

import math

import art
import geo
import keyboard as kb
import sun
import sun_mark
from machines.ultra20 import art as ultra_art
from machines.ultra20 import ports as up
from machines.ultra80 import case as uc
from parts import mark

VIOLET = (72, 62, 132)
F0 = -249.0  # front plane of the monitor
W, ZB, ZT = 501.0, 86.0, 498.0
TOPCUT = (6.2, 4.4)
U = kb.U
CASE_W = 24 * U + 24 + 10.0  # keyboard
INPUTS = (-121.0, -110.6)  # the monitor's two input lamps, off Sun's front photo


# --- art --------------------------------------------------------------------


def relief(px, back=(86, 78, 150)):
    """The mark pressed into the violet rear cover: a shadow above on the left, light below on the right."""
    b = sun_mark.brand(px, (0, 0, 0)).split()[3]
    o = max(2, round(px * 0.011))
    im = art.Image.new("RGBA", (b.width + 4 * o, b.height + 4 * o), (*back, 0))
    for d, c in ((-o, (44, 38, 92)), (o, (150, 144, 200)), (0, (78, 70, 142))):
        im.paste((*c, 255), (2 * o + d, 2 * o + d), b)
    return im


def side_vent(k=12):
    """Thirteen columns of ten slots in the monitor's side, 164 x 79 mm."""
    w, h = 164.0, 79.0
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (190, 189, 202))
    d = art.ImageDraw.Draw(im)
    for r in range(10):
        y = (r + 0.5) * h / 10
        d.rectangle((0, (y - 3.4) * k, w * k, (y - 2.7) * k), fill=(212, 211, 222))
        for c in range(13):
            x = (c + 0.5) * w / 13
            d.rounded_rectangle(((x - 4.4) * k, (y - 2.2) * k, (x + 4.4) * k, (y + 2.2) * k), 0.7 * k, fill=(26, 26, 30))
            d.rectangle(((x - 4.4) * k, (y + 2.0) * k, (x + 4.4) * k, (y + 2.5) * k), fill=(214, 213, 224))
    return im.resize((round(w * 6), round(h * 6)), art.Image.LANCZOS)


def controls(k=12, ink=(96, 95, 108), lamps=False):
    """Marks over the buttons of the monitor's lower strip, 330 x 14 mm. Their order and signs: GDM-5410 manual, page 5. With `lamps` the
    figures of the two inputs stand over lamps of their own (INPUTS), as in the manual; without, over nothing, with a printed mark."""
    s = 2
    q = k * s
    im = art.Image.new("RGBA", (330 * q, 14 * q), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    f = art.font("Lato:bold", 2.4 * q)
    c, t = (*ink, 255), round(0.35 * q)

    def at(x):
        return (165 + x) * q

    d.ellipse((at(-154.5), 3.2 * q, at(-152.9), 4.8 * q), outline=c, width=t)  # reset: arrows from both sides on a nought
    for s1 in (-1, 1):
        d.line((at(-153.7 + s1 * 3.0), 4 * q, at(-153.7 + s1 * 1.8), 4 * q), fill=c, width=t)
        d.polygon([(at(-153.7 + s1 * 1.0), 4 * q), (at(-153.7 + s1 * 2.0), 3.2 * q), (at(-153.7 + s1 * 2.0), 4.8 * q)], fill=c)
    d.rounded_rectangle((at(-135.3), 2.8 * q, at(-131.3), 5.4 * q), 0.8 * q, outline=c, width=t)
    for i, x in enumerate(INPUTS if lamps else (-119.6, -109.2)):
        if lamps:
            d.text((at(x), 5.0 * q), "12"[i], font=f, fill=c, anchor="mm")
            continue
        d.text((at(x), 10.4 * q), "12"[i], font=f, fill=c, anchor="mm")
        d.polygon([(at(x - 0.9), 8.6 * q), (at(x + 0.9), 8.6 * q), (at(x), 7.2 * q)], fill=c)
    for x, r in ((63.8, 1.5), (114.5, 1.5)):
        d.ellipse((at(x - r), 2.6 * q, at(x + r), (2.6 + 2 * r) * q), outline=c, width=t)
    d.pieslice((at(114.5 - 1.5), 2.6 * q, at(114.5 + 1.5), 5.6 * q), 90, 270, fill=c)
    for i in range(8):
        a = math.pi * i / 4
        d.line((at(63.8 + 1.9 * math.cos(a)), (4.1 + 1.9 * math.sin(a)) * q, at(63.8 + 2.7 * math.cos(a)), (4.1 + 2.7 * math.sin(a)) * q), fill=c, width=t)
    d.rectangle((at(87), 2.6 * q, at(91), 5.4 * q), outline=c, width=t)
    d.rectangle((at(88.2), 1.9 * q, at(89.8), 2.7 * q), outline=c, width=t)
    for x, a in ((57.6, "d"), (70, "u"), (108, "l"), (121, "r")):
        art.arrow(d, at(x - 1), 3.2 * q, 2 * q, a, c, t)
    d.rounded_rectangle((at(151.2), 2.6 * q, at(155.6), 5.8 * q), 0.9 * q, outline=c, width=t)  # automatic size and centre
    d.ellipse((at(152.8), 3.6 * q, at(154.0), 4.8 * q), fill=c)
    for u, v in ((-1.6, 0), (1.6, 0), (0, -1.1), (0, 1.1)):
        d.ellipse((at(153.4 + u - 0.25), (4.2 + v - 0.25) * q, at(153.4 + u + 0.25), (4.2 + v + 0.25) * q), fill=c)
    return im.resize((330 * k // 2, 14 * k // 2), art.Image.LANCZOS)


def lights(k=16, ink=(58, 60, 70)):
    """The strip of status lamps: Num Lock, Caps Lock, Scroll Lock, Compose. 88 x 7.6 mm."""
    s = 2
    q = k * s
    im = art.Image.new("RGB", (88 * q, round(7.6 * q)), (190, 196, 192))
    d = art.ImageDraw.Draw(im)
    f = art.font("Lato:bold", 2.9 * q)
    for i, st in enumerate(("Num Lock", "Caps Lock", "Scroll Lock", "Compose")):
        x = (11 + 22 * i) * q
        d.text((x, 2.5 * q), st, font=f, fill=ink, anchor="mm")
        d.ellipse((x - 0.75 * q, 4.7 * q, x + 0.75 * q, 6.8 * q), fill=(44, 58, 46))
    return im.resize((88 * k, round(7.6 * k)), art.Image.LANCZOS)


def hooked(d, x, y, s, ink):
    """Return arrow: to the left, with a short upright at its tail."""
    t = round(s * 0.1)
    d.line([(x + s, y - s * 0.34), (x + s, y), (x + s * 0.2, y)], fill=ink, width=t, joint="curve")
    d.polygon([(x, y), (x + s * 0.36, y - s * 0.22), (x + s * 0.36, y + s * 0.22)], fill=ink)


def type6_keys(usb):
    """US-UNIX layout as in type6-xah-*.jpg. The mini-DIN keyboard's last key carries the power sign, the USB one's a moon."""
    keys = ultra_art.type7_keys()
    for k in keys:
        if k.y < 0:
            k.y = -U - 7.5
            if k.x > 20.5 * U + 16:
                k.tone, k.items = "a", [("fn", 3.2, 3.4, 8, ultra_art.moon if usb else sun.icon(3))]
        t = k.items[0][4] if k.items and k.items[0][0] == "t" else ""
        if any(i[4] == "Return" for i in k.items):
            k.items = [("fn", 1.6, 5.0, 3.8, hooked), ("t", 6.8, 6.2, 2.35, "Return")]
        if t == "$":
            k.items = [*k.items, ("t", 7.0, 10.6, 2.3, "\u20ac")]
    return keys


def artwork(a, usb):
    """(decals, prints) for the machine's sheets, and the key legends."""
    k = 38
    small = art.Image.new("RGBA", (round(127.6 / 47 * 9.0 * k) + 4, round(56 / 47 * 9.0 * k) + 4), (*VIOLET, 0))
    b = sun_mark.brand(round(9.0 * k), VIOLET)
    small.paste(b, (2, 2), b)
    decals = {"mon": sun_mark.brand(330, VIOLET), "back": relief(480), "osd": controls(), "kblogo": small, "lights": lights().convert("RGBA")}
    prints = {"mvent": side_vent()}
    keys = kb.legends(type6_keys(usb), f"{a}/type6.png", (40, 42, 58), "Lato:bold", TOPCUT)
    return decals, prints, keys


# --- monitor ----------------------------------------------------------------


def profile(q, inset=0.0):
    """Side line of the violet cover, q 0 (where it meets the case) to 1 (its lower rear edge): (y, z), `inset` mm inwards."""
    pts = [(258, 407), (300, 409), (340, 415), (380, 417), (405, 415), (430, 407), (453, 391), (471, 368), (483, 340), (490, 308), (492, 270), (491, 220), (492, 163)]
    n = (len(pts) - 1) * q
    i = min(int(n), len(pts) - 2)
    t = n - i
    p = [pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]]

    def cr(k, t):
        a, b, c, d = (w[k] for w in p)
        return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)

    y, z = cr(0, t), cr(1, t)
    dy, dz = cr(0, t + 0.01) - cr(0, t - 0.01), cr(1, t + 0.01) - cr(1, t - 0.01)
    ln = math.hypot(dy, dz)
    return y + inset * dz / ln, z - inset * dy / ln


def strip(q0, q1, n, out, inn):
    """Closed (y, z) polygon between two offsets of the cover's line."""
    qs = [q0 + (q1 - q0) * i / n for i in range(n + 1)]
    return [profile(q, -out) for q in qs] + [profile(q, inn) for q in qs[::-1]]


def shift(pts):
    return [(y + F0, z) for y, z in pts]


def monitor(m, arts):
    cz, h = (ZB + ZT) / 2, ZT - ZB
    out = []
    gz = 292.0

    def frame(w, hh, r, y, z=cz):
        return geo.xz(geo.rrect(w, hh, r, 4, 0, z), F0 + y)

    out.append(geo.loft("mbezel", [frame(W - 5, h - 5, 4, 43.6), frame(W, h, 7, 43.6), frame(W, h, 7, 12), frame(W - 1.6, h - 1.6, 7, 6), frame(W - 7, h - 7, 6, 1.6),
                                   frame(W - 14, h - 14, 5, 0.2), frame(W - 24, h - 24, 4, 0.8), frame(W - 52, h - 58, 4, 5.4, cz - 0.0),
                                   frame(420, 318, 4, 11, gz), frame(416, 312, 3, 13, gz), frame(414, 310, 3, 15, gz), frame(414, 310, 3, 34, gz)],
                        m["mcase"], False, False))  # fmt: skip
    glass, edge = geo.crt_face(420, 316, 20000, F0 + 24, gz, (388, 291), m["screen"], m["tube"], vert=0, corner=3)
    out.append(edge)
    loops = []
    for i in range(9):  # the flared case: full size at the seam, narrow where the rear body begins
        t = i / 8
        q = t**1.75
        top, low, hw = ZT - 0.6 - 91 * q, ZB + 2 + 27 * t, W / 2 - 0.6 - 37 * q
        loops.append(geo.xz(geo.rrect(2 * hw, top - low, 9, 4, 0, (top + low) / 2), F0 + 44.6 + 214 * t))
    out.append(geo.loft("mcase", loops, m["mcase"], True, True))
    for i in range(6):  # fine steps on the back of the flare
        t = 0.52 + 0.075 * i
        top = ZT - 0.6 - 91 * t**1.75
        out.append(uc.box("mstep", -195 + 4 * i, 195 - 4 * i, F0 + 44 + 214 * t, F0 + 46.4 + 214 * t, top - 2, top + 1.6, m["mcase"], 0.5, 1))
    hump = [geo.xz([(-70 * s, 404 - 0), (70 * s, 404), (52 * s, 404 + 26 * g), (24 * s, 404 + 52 * g), (0, 404 + 60 * g), (-24 * s, 404 + 52 * g), (-52 * s, 404 + 26 * g)], F0 + y)
            for s, g, y in ((1.0, 1.0, 175), (1.0, 0.98, 226), (0.96, 0.9, 232), (0.9, 0.1, 257))]  # fmt: skip
    out.append(geo.bevel(o := geo.loft("mhump", hump, m["mcase"]), 2.0, 2, 30) or o)
    # rear body: pale core, violet band over it
    core = [(256, 120), (437, 120), (437, 163), (462, 163), *[profile(q, 30) for q in [1 - i / 20 for i in range(1, 21)]]]
    out.append(geo.prism("mcore", shift(core), "x", -200, 200, m["mcase"], 1.2, 2))
    band = geo.prism("mband", shift(strip(0.0, 1.0, 20, 0, 30.6)), "x", -201.5, 201.5, m["violet"])
    geo.bevel(band, 1.6, 2, 50)
    cuts = [geo.prism("c", shift(strip(0.10, 0.52, 5, 3, 9)), "x", x - 2.9, x + 2.9, None) for x in [15.3 * (i - 12.5) for i in range(26)]]
    geo.cut(band, cuts, m["dark"])
    out.append(band)
    cover = geo.prism("mcover", shift(strip(0.665, 0.995, 12, 1.6, 4)), "x", -183.5, 183.5, m["violet"])
    geo.bevel(cover, 0.8, 1, 50)
    y, z = profile(0.97)
    geo.cut(cover, [uc.box("c", 165, 188, F0 + 470, F0 + 500, 150, 191, None, 3, 2)], m["dark"])
    geo.cut(band, [uc.box("c", 166, 187, F0 + 470, F0 + 500, 150, 190, None, 3, 2)], m["dark"])
    out.append(cover)
    rect, asp = arts["back"]
    lw = 312.0

    def on_back(u, v):
        want = 268 + v * lw / asp
        q = min((i / 300 for i in range(150, 301)), key=lambda q: abs(profile(q)[1] - want))
        y, z = profile(q, -1.75)
        return geo.Vector((-4 - u * lw, F0 + y, z))

    out.append(geo.wrap_decal("d_back", on_back, m["decal"], rect, 1, 10))
    for i in range(6):  # ribs across the lower rear block
        out.append(uc.box("mrib", -199, 199, F0 + 436.6, F0 + 438.6, 123.5 + 6.6 * i, 126.7 + 6.6 * i, m["mcase"], 0.9, 1))
    for s in (-1, 1):
        r = (0, s, 0)
        out.append(geo.decal("d_vent", 164, 79, (s * 200.15, F0 + 349, 161.5), r, (0, 0, 1), m["print"], arts["mvent"][0]))
    # lower strip with the buttons
    lip = [(4, 104), (4, 60), (8, 54.6), (70, 54.6), (78, 62), (78, 100)]
    out.append(geo.prism("mlip", shift(lip), "x", -168, 168, m["mcase"], 1.6, 2))
    yb = F0 + 4
    for x, r, tall in ((-153.7, 2.0, 0.3), (-133.3, 4.0, 1.0), (57.6, 4.2, 1.0), (70, 4.2, 1.0), (89, 5.2, 1.1), (108, 4.2, 1.0), (121, 4.2, 1.0), (153.4, 2.6, 0.7)):
        ring = [geo.xz([(x + q * math.cos(t), 66.5 + q * math.sin(t)) for t in up.ring(12)], yb - d) for q, d in ((r + 0.5, 0.05), (r + 0.5, -0.6), (r, -0.6), (r, tall - 0.3), (r - 0.4, tall), (r * 0.5, tall - 0.2))]
        out.append(geo.loft("mknob", ring[2:], m["mcase"], False, True))
        gap = geo.face("mgap", ring[0], (0, -1, 0), m["dark"])
        out.append(gap)
    arch = [(-17.5, 54.8), (-11, 62), (-5, 68.0), (0, 69.8), (5, 68.0), (11, 62), (17.5, 54.8)]
    out.append(geo.pipe("march", arch, 0.45, yb - 0.02, m["dark"], 6))
    out.append(uc.box("mlamp", -1.4, 1.4, yb - 0.5, yb + 1, 72.0, 75.0, m["dark"], 0.5, 1))
    out.append(mark(m, arts, "osd", 14, (0, yb - 0.12, 69.0)))
    out.append(mark(m, arts, "mon", 33.4, (3, F0 + 4.2, 471.6), (1, 0, 0), (0, -0.28, 1)))
    out += foot(m)
    return out, glass


def foot(m):
    """Swivel bowl, neck and the wedge-shaped base with its flat front."""
    out, yc = [], F0 + 194

    def ring(rx, ry, z, y=yc, n=32):
        return [geo.Vector((rx * math.cos(t), y + ry * math.sin(t), z(rx * math.cos(t)) if callable(z) else z)) for t in up.ring(n)]

    out.append(geo.loft("bowl", [ring(122, 122, 122), ring(120, 120, 104), ring(110, 112, 86), ring(95, 98, 68), ring(82, 82, 56), ring(78, 78, 52)], m["violet"], False, True))
    def wall(z):
        tab = ((52, 78), (56, 82), (68, 98), (86, 112), (104, 120), (122, 122))
        return next(p + (q - p) * (z - u) / (v - u) for (u, p), (v, q) in zip(tab, tab[1:], strict=False) if z <= v)

    bm = geo.bmesh.new()  # air slots in the rear of the bowl: four rows of 17, 125 mm wide
    for z in (73, 86.5, 100, 113.5):
        for i in range(-8, 9):
            q = []
            for dx, dz in ((-2.0, -4.8), (2.0, -4.8), (2.0, 4.8), (-2.0, 4.8)):
                x, r = 7.6 * i + dx, wall(z + dz) + 0.35
                q.append(bm.verts.new((x, yc + math.sqrt(r * r - x * x), z + dz)))
            bm.faces.new(q[::-1])
    out.append(geo._link("bowlslots", bm, m["dark"]))
    out.append(geo.loft("neck", [ring(80, 78, 56), ring(81, 79, 54), ring(81, 79, 40), ring(84, 82, 30)], m["violet"], True, True))

    def plan(d):
        """Base outline: a bowed front edge 288 mm from the round rear."""
        rx, y0, y1 = 165.5 - d, F0 + 38 + d, F0 + 325 - d
        ym = y0 + 48
        pts = [(rx * math.cos(a), ym + (y1 - ym) * math.sin(a)) for a in (math.pi * i / 30 for i in range(31))]
        return pts + [(-rx + 2 * rx * i / 16, y0 + 6 * (1 - 2 * i / 16) ** 2 + 34 * abs(1 - 2 * i / 16) ** 6) for i in range(1, 16)]

    def top(x, y):
        return 7 + 37 * (1 - (x / 166) ** 2) - 10 * max(0.0, (y - F0 - 180) / 145) ** 2

    loops = [geo.xy(plan(3), 0.5), geo.xy(plan(0), 2.5), geo.xy(plan(0), lambda x, y: top(x, y) - 2.2), geo.xy(plan(0.9), lambda x, y: top(x, y) - 0.5), geo.xy(plan(3), top)]
    loops += [geo.xy(plan(d), top) for d in (40, 90)]
    out.append(geo.loft("mbase", loops, m["violet"]))
    return out


def far_monitor(m):
    def frame(w, z0, z1, y):
        return geo.xz([(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)], F0 + y)

    out = [geo.loft("fm", [frame(W, ZB, ZT, 2), frame(W, ZB, ZT, 44), frame(W - 24, 98, 465, 150), frame(427, 113, 407, 259)], m["mcase"])]
    side = [(256, 120), (437, 120), (437, 163), (492, 163), (490, 300), (470, 368), (430, 407), (380, 417), (258, 407)]
    out.append(geo.prism("fm", shift(side), "x", -201, 201, m["violet"]))
    out.append(uc.box("fm", -168, 168, F0 + 4, F0 + 78, 54.6, 88, m["mcase"], 0))
    out.append(geo.cylinder("fm", 100, 34, 118, "z", m["violet"], (0, F0 + 194), 12))
    b = [(-165, 5), (165, 5), (100, 30), (0, 44), (-100, 30)]
    out.append(geo.prism("fm", [(-165, 1), (165, 1), (165, 7), (90, 33), (0, 44), (-90, 33), (-165, 7)], "y", F0 + 42, F0 + 220, m["violet"]))
    out.append(geo.loft("fm", [[geo.Vector((x, F0 + 220, z)) for x, z in b], [geo.Vector((x * 0.55, F0 + 318, z * 0.7)) for x, z in b]], m["violet"]))
    return out


# --- keyboard ---------------------------------------------------------------

SLOPE, KZ, KY = 5.5, 30.0, 38.0  # slope of the top; height and y of the main block's upper edge


def ktop(y):
    return KZ + (y - KY) * math.tan(math.radians(SLOPE))


def krear(x):
    """The rear edge is a shallow arch."""
    t = abs(x) / (CASE_W / 2)
    return KY + 7.5 + U + 3.5 + 21.0 * max(0.0, 1 - t**2.3)


def keyboard(m, arts, usb=False):
    keys, white = type6_keys(usb), arts["type6"]["white"]
    kb.assign(keys, arts["type6"])
    ox = -(24 * U + 24) / 2 + 2 * U + 8
    for k in keys:
        k.x += ox
    hw, front = CASE_W / 2, KY - 5 * U - 22.0
    n = 24

    def plan(d, f=0.0):
        xs = [-hw + d + (2 * hw - 2 * d) * i / n for i in range(n + 1)]
        a, b = front + d + f, krear(hw - d) - d
        ends = [a + (b - a) * (r / 8) ** 1.3 for r in range(1, 8)]  # where the rows of the lid end, so that the ends follow its curve
        right, left = [(hw - d, y) for y in ends], [(d - hw, y) for y in ends[::-1]]
        return [(x, a) for x in xs] + right + [(x, krear(x) - d) for x in xs[::-1]] + left

    def lid(x, y):
        """Top surface: the slope of the keys, rolled off towards the typist."""
        e = max(0.0, (KY - 5 * U - 3 - y) / 19)
        return ktop(y) - 9.0 * e**2.2

    loops = [geo.xy(plan(3.0, 5), 10.0), geo.xy(plan(0.4, 0.8), lambda x, y: min(lid(x, y) - 2.7, 10.0)), geo.xy(plan(0.0), lambda x, y: min(lid(x, y) - 2.6, 14 + (y - front) * 0.3)),
             geo.xy(plan(0.0), lambda x, y: lid(x, y) - 2.2), geo.xy(plan(0.7), lambda x, y: lid(x, y) - 0.6), geo.xy(plan(2.2), lid)]  # fmt: skip
    bm = geo.bmesh.new()
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    c = len(loops[0])
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(c):
            bm.faces.new((a[i], a[(i + 1) % c], b[(i + 1) % c], b[i]))
    # the lid in rows, so that it can curve
    ups = vs[-1]
    prev = ups[: n + 1]
    for r in range(1, 9):
        row = []
        for i in range(n + 1):
            f, b = ups[i], ups[2 * n + 8 - i]
            y = f.co.y + (b.co.y - f.co.y) * (r / 8) ** 1.3
            edge = b if r == 8 else ups[2 * n + 16 - r] if i == 0 else ups[n + r] if i == n else None
            row.append(edge or bm.verts.new((f.co.x, y, lid(f.co.x, y))))
        for i in range(n):
            bm.faces.new((prev[i], prev[i + 1], row[i + 1], row[i]))
        prev = row
    bm.faces.new(vs[0][::-1])
    body = geo._link("kcase", bm, m["mcase"])
    groups = {}
    for k in keys:
        x = k.x - ox
        if k.y < 0:
            g = ("f", 0 if x < 0 and k.w > 30 else 1 if x < 20 else 2 + int((x - (3 * U - 16)) // (4 * U + 8)) if x < 15 * U else 8 if x < 18 * U + 10 else 9)
        else:
            g = ("m", 0 if x < -8 else 1 if x < 15 * U else 3 if x > 18 * U + 9 else 2, (0 if k.y < 2 * U else 1 if k.y < 4 * U else 2) if 15 * U < x < 18 * U + 9 else 0)
        groups.setdefault(g, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -9, 20, 1.2, 1.6), SLOPE, KY, KZ)], m["dark"])
    caps = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, white, TOPCUT, seg=2, plain=True)
    geo.move(caps, (0, 0, -4.4))
    kb.tilt_onto(caps, SLOPE, KY, KZ)
    under = [geo.xy(plan(5.0, 6), 3.0), geo.xy(plan(1.6, 2.4), 5.0), geo.xy(plan(1.2, 2.0), 10.05)]
    out = [body, caps, geo.loft("kbase", under, m["violet"])]
    for x in (-205, 205):
        out.append(uc.box("kfoot", x - 12, x + 12, front + 14, front + 24, 0, 3.4, m["dark"], 0.8, 1))
        out.append(uc.box("kfoot", x - 12, x + 12, krear(x) - 26, krear(x) - 16, 0, 3.4, m["dark"], 0.8, 1))
    a = math.radians(SLOPE)
    u = (0, math.cos(a), math.sin(a))
    x, y = ox + 6.2 * U + 44 + 2, KY + 7.5 + U + 9.6
    out.append(geo.decal("d_lights", 88, 7.6, (x, y, ktop(y) + 0.12), (1, 0, 0), u, m["decal"], arts["lights"][0]))
    x, y = ox + 15 * U + 12, KY + 7.5 + U + 12.0
    out.append(mark(m, arts, "kblogo", 15.6, (x, y, ktop(y) + 0.12), (1, 0, 0), u))
    return out


def far_keyboard(m):
    hw, front = CASE_W / 2, KY - 5 * U - 22.0
    out = [geo.loft("fk", [geo.xy(p, z) for p, z in (([(-hw, front), (hw, front), (hw, KY + 30), (0, KY + 51), (-hw, KY + 30)], 1),)] +
                    [geo.xy([(-hw, front), (hw, front), (hw, KY + 30), (0, KY + 51), (-hw, KY + 30)], lambda x, y: ktop(y) - (7 if y < -60 else 0))], m["mcase"])]  # fmt: skip
    x0 = -(24 * U + 24) / 2
    for a, b, c, d in ((0, 2 * U, 0, 5 * U), (2 * U + 8, 17 * U + 8, 0, 5 * U), (17 * U + 16, 20 * U + 16, 0, 2 * U), (17 * U + 16, 20 * U + 16, 4 * U, 5 * U), (20 * U + 24, 24 * U + 24, 0, 5 * U),
                       (0, 3 * U + 8, -U - 7.5, -7.5), (5 * U, 17 * U + 8, -U - 7.5, -7.5), (17 * U + 16, 24 * U + 24, -U - 7.5, -7.5)):  # fmt: skip
        q = [(x0 + a, KY - d), (x0 + b, KY - d), (x0 + b, KY - c), (x0 + a, KY - c)]
        out.append(geo.loft("fk", [geo.xy(q, lambda x, y: ktop(y) - 3), geo.xy([(x, y) for x, y in q], lambda x, y: ktop(y) + 4.8)], m["key"]))
    return out


# --- mouse ------------------------------------------------------------------

ML, MW = 118.0, 64.0


def mplan(d=0.0, n=36, grow=0.0):
    """Outline from above: round nose and heel, drawn in behind the buttons."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        y = math.copysign(abs(s) ** 0.86, s)
        waist = 1 - 0.14 * math.exp(-((y - 0.02) / 0.34) ** 2) - 0.03 * max(0.0, y)
        x = math.copysign(abs(c) ** 0.72, c) * waist
        out.append((x * (MW / 2 - d + grow), y * (ML / 2 - d + grow)))
    return out


def crown(x, y):
    """Height of the back: highest behind the middle, low at the nose."""
    t = (y + 16) / 75
    return 37.5 - 13.5 * abs(t) ** 2.1 - 0.0062 * x * x


def mseam(x, y):
    """The violet lower shell shows as a band, higher under the palm's waist."""
    return 9.5 + 2.6 * math.exp(-((y - 4) / 26) ** 2)


def mouse(m, arts):
    low = geo.loft("mlow", [geo.xy(mplan(5), 1.0), geo.xy(mplan(1.6), 2.6), geo.xy(mplan(0.6), 6), geo.xy(mplan(1.0), mseam)], m["violet"], True, True)
    loops = [geo.xy(mplan(1.6), lambda x, y: mseam(x, y) + 0.05), geo.xy(mplan(0.5), lambda x, y: mseam(x, y) + 0.7)]
    for i in range(1, 8):
        a = math.pi / 2 * i / 7
        q, k = 11.0 * (1 - math.cos(a)), math.sin(a)
        loops.append(geo.xy(mplan(0.2 + q), lambda x, y, k=k: mseam(x, y) + 1 + (crown(x, y) - mseam(x, y) - 1) * k))
    loops += [geo.xy(mplan(q), crown) for q in (16, 22, 28)]
    top = geo.loft("mtop", loops, m["mcase"], True, False)
    bm, n = geo.bmesh.new(), len(loops[-1])
    bm.from_mesh(top.data)
    bm.verts.ensure_lookup_table()
    v = bm.verts[-n:]  # the crown closed in strips from side to side, so that it stays round
    for i in range(-n // 4, n // 4):
        q = list(dict.fromkeys((v[i % n], v[(i + 1) % n], v[(n // 2 - i - 1) % n], v[(n // 2 - i) % n])))
        bm.faces.new(q)
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(top.data)
    bm.free()
    geo.shade(top, math.radians(50))
    # grooves: a bowed line behind the buttons, two lengthwise ones between them
    g = 0.45

    def groove(pts):
        """Thin slab standing on a plan line, cut 1.2 mm into the crown."""
        a = [(x - g * nx, y - g * ny) for x, y, nx, ny in pts] + [(x + g * nx, y + g * ny) for x, y, nx, ny in pts[::-1]]
        return geo.loft("c", [geo.xy(a, lambda x, y: min(crown(x, y), 60) * 0.0 + max(crown(x, y) - 1.5 - 0.012 * x * x, 13)), geo.xy(a, 60)], None)

    back = [(x, 12 - 0.0115 * x * x, 0.0, 1.0) for x in (-36, -29, -22, -15, -8, -1.3, 5, 12, 19, 26, 33, 36)]
    geo.cut(top, [groove(back)], m["dark"])
    for s in (-1, 1):
        ln = [(s * (9.8 - 0.02 * (y - 10)), y, 1.0, 0.0) for y in (11.6, 24, 36, 48, 62)]
        geo.cut(top, [groove(ln)], m["dark"])
    out = [low, top, geo.loft("mjoint", [geo.xy(mplan(1.9), lambda x, y: mseam(x, y) - 0.3), geo.xy(mplan(1.9), lambda x, y: mseam(x, y) + 0.5)], m["dark"], False, False)]
    rect, asp = arts["kblogo"]
    w = 21.0

    def on(u, v):
        x, y = u * w, -35 + v * w / asp
        return geo.Vector((x, y, crown(x, y) + 0.28))

    out.append(geo.wrap_decal("d_mouse", on, m["decal"], rect, 5, 4))
    ring = [geo.xz([(q * math.cos(t), 9.2 + q * math.sin(t)) for t in up.ring(12)], y) for q, y in ((3.6, ML / 2 - 3), (3.4, ML / 2 + 2), (2.4, ML / 2 + 9), (2.1, ML / 2 + 9.5))]
    out.append(geo.loft("mrelief", ring, m["cord"], True, True))
    for y in (-46, 44):
        out.append(uc.box("mpad", -14, 14, y - 3, y + 3, 0, 1.4, m["dark"], 0.5, 1))
    return out


def far_mouse(m):
    p = [q for i, q in enumerate(mplan()) if i % 4 == 0]
    return [geo.loft("fmo", [geo.xy(p, 1), geo.xy(p, 11), geo.xy([(x * 0.75, y * 0.82) for x, y in p], crown)], m["mcase"])]


def materials(m, a):
    pl, g = uc.pl, {"grain": a}
    m["mcase"] = pl.material("mcase", "#b7b6c3", 0.52, normal=0.2, **g)
    m["violet"] = pl.material("violet", "#5e5594", 0.72, normal=0.2, **g)
    m["screen"] = pl.material("screen", "#1d2728", 0.12)
    m["tube"] = pl.material("tube", "#1d2728", 0.12)
    m["key"] = pl.material("key", "#dcdce0", 0.5, tex=f"{a}/type6.png")
    m["keymod"] = pl.material("keymod", "#a6a5b0", 0.5, tex=f"{a}/type6.png")
    m["cord"] = pl.material("cord", "#5f5f66", 0.55)
    m["lead"] = pl.material("lead", "#c4c4ca", 0.55)
    return m
