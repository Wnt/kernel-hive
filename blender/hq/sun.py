"""Sun Microsystems parts: SPARCstation 5 (Aurora 2 case), 20-inch colour monitor,
Type 5 keyboard, optical mouse with its metal pad.

MEASURED  SPARCstation 5 Service Manual 801-6396-11, table A-1: system unit
          78 x 417 x 409 mm, keyboard 44 x 510 x 182 mm.
          https://docs.oracle.com/cd/E19127-01/sparc5.ws/801-6396-11/801-6396-11.pdf
          Rear panel order: figure 1-3 of the same manual.
          20-inch monitor 471 x 475 x 495 mm with its stand, Sun SPARCstation 5 data
          sheet (archive.org, sun-sparcstation-5-promotion-data-sheet).
SCALED    front layout, badge and vent holes from Commons "Sun SPARCstation 5.JPG" and
          "SPARCstation 20 Front.webp" (same case); key layout and legends from
          "Sun type7 vs type-5.jpg"; mouse from "Sun mouse-P4191156-white.jpg".
          Monitor front proportions from "SPARCStation (51332334771).jpg".
ESTIMATED monitor rear face, pad size, all depths of relief.
"""

import math

import art
import geo
import keyboard as kb
import pipeline as pl

CREAM, LAV, INK = "#c9c3b5", "#8b8c97", (44, 42, 92)
W, D, H = 417.0, 409.0, 78.0


def materials(a):
    g = {"grain": a}
    return {
        "cream": pl.material("cream", CREAM, 0.58, **g),
        "lav": pl.material("lavender", LAV, 0.6, **g),
        "strip": pl.material("strip", "#b9b8b4", 0.6, **g),
        "rear": pl.material("rear", "#8a8c98", 0.55, **g),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "dark": pl.material("dark", "#1b1b1d", 0.62),
        "socket": pl.material("socket", "#343437", 0.5),
        "cable": pl.material("cable", "#a9a498", 0.5),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sun_decals.png", blend=True),
        "badge": pl.material("badge", "#ffffff", 0.35, tex=f"{a}/sun_badge.png"),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#0a0e0d", 0.1),
        "led": pl.material("led", "#3f7a3a", 0.3),
        "case": pl.material("case", "#bdb7a9", 0.6, **g),
        "key": pl.material("key", "#cfcbc0", 0.5, tex=f"{a}/type5.png"),
        "keymod": pl.material("keymod", "#b0ab9f", 0.52, tex=f"{a}/type5.png"),
        "pad": pl.material("pad", "#66758c", 0.6, 0.0, tex=f"{a}/pad.png"),
        "mouse": pl.material("mouse", "#c2baa9", 0.55, **g),
        "button": pl.material("button", "#828189", 0.55, **g),
    }


def artwork(a, model="5"):
    """Art stage (system Python): write textures, return {name: (uv rect, aspect)}."""
    at = art.Atlas(1024, 512)
    out = {}

    def put(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    logo = art.sun_logo(220, INK)
    put("logo", logo)
    put("sun", art.hstack([logo, art.text("Sun", "P052:italic", 168, INK)], 18, INK))
    legend = (70, 68, 66)
    for s in ("TP", "SERIAL A", "SERIAL B"):
        put(s, art.text(s, "Lato:medium", 40, legend))
    at.im.save(f"{a}/sun_decals.png")
    # badge plate: "SPARCstation 5" on a pale lozenge with a hairline border
    im = art.Image.new("RGB", (512, 128), (203, 203, 211))
    d = art.ImageDraw.Draw(im)
    d.rectangle((3, 3, 508, 124), outline=(92, 90, 130), width=4)
    x = 38
    for s, f, px in (
        ("SPARC", "Lato:black", 68),
        ("station ", "Lato:bold", 58),
        (model, "Lato:black", 68),
    ):
        ft = art.font(f, px)
        d.text((x, 88), s, font=ft, fill=INK, anchor="ls")
        x += d.textlength(s, font=ft) * 0.98
    im.save(f"{a}/sun_badge.png")
    g = art.Image.new("RGB", (128, 128), (255, 255, 255))
    d = art.ImageDraw.Draw(g)
    for i in range(0, 128, 16):
        d.line((i, 0, i, 127), fill=(120, 135, 190), width=4)
        d.line((0, i, 127, i), fill=(150, 150, 155), width=4)
    g.save(f"{a}/pad.png")
    keys = type5_keys()
    out["type5"] = kb.legends(keys, f"{a}/type5.png", INK, "Lato:medium", TOPCUT)
    return out


def mark(m, arts, name, h, at, right=(1, 0, 0), up=(0, 0, 1)):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, at, right, up, m["decal"], rect)


def connector(m, x, z, w, h, y, inner="dark"):
    """D-sub style: steel surround, dark mating face, two jackscrews."""
    return [
        geo.box("shell", (w, 5, h), (x, y, z - h / 2), m["steel"], 1.4, 2),
        geo.box("face", (w - 4, 6, h - 4), (x, y + 0.6, z - h / 2 + 2), m[inner], 1.2, 2),
        *(geo.cylinder("j", 2.2, y - 2, y + 4.5, "y", m["steel"], (x + s * (w / 2 + 4), z), 6) for s in (-1, 1)),
    ]


def sparcstation(m, arts):
    f, b = -D / 2, D / 2
    parts = []
    # base tray, inset under the lid
    parts.append(geo.box("tray", (W - 9, D - 8, 58), (0, 1, 4), m["lav"], 1.2, 2))
    # lower front strip between the corner blocks
    parts.append(geo.box("strip", (W - 120, 6, 9.5), (0, f + 5.5, 5), m["strip"], 1.2, 2))
    # corner blocks: the diagonal is the case's signature
    for s in (-1, 1):
        e = s * W / 2
        prof = [(e, 2), (e, 62.2), (e - s * 25, 62.2), (e - s * 66, 15), (e - s * 69, 13)]
        prof += [(e - s * 69, 2)]
        blk = geo.prism("corner", prof, "y", f, f + 13, m["lav"])
        if s < 0:
            holes = []
            for r in range(7):
                for c in range(r + 1):
                    rad = 0.75 + 0.75 * ((c + 1) / (r + 1))
                    at = (e + 11.5 + c * 5.6, 52 - r * 6.2)
                    holes.append(geo.cylinder("h", rad, f - 2, f + 8, "y", m["dark"], at, 10))
            geo.bevel(blk, 1.1, 2, 40)
            geo.cut(blk, holes, m["dark"])
        else:
            geo.bevel(blk, 1.1, 2, 40)
        parts.append(blk)
        # the block wraps round the side
        parts.append(
            geo.box("wrap", (6, 13, 60), (e - s * 3, f + 20, 2), m["lav"], 1.1, 2)
        )  # fmt: skip
    # lid: folded shell. top plate + skirt, then the trapezoid apron
    parts.append(geo.box("lid", (W + 1, D + 2, 14.6), (0, 0, 63.4), m["cream"], 2.4, 4))
    apron = [(-W / 2 + 27, 64), (-W / 2 + 68, 16), (W / 2 - 68, 16), (W / 2 - 27, 64)]
    apron += [(W / 2 - 27, 74.6), (-W / 2 + 27, 74.6)]  # runs up over the lid's lip
    ap = geo.prism("apron", apron, "y", f - 1.35, f + 6, m["cream"])
    geo.bevel(ap, 0.5, 2, 50)
    parts.append(ap)
    yf = f - 1.6
    parts.append(mark(m, arts, "sun", 17, (-W / 2 + 77, yf, 47)))
    parts.append(geo.box("bdg", (57, 1.4, 14), (W / 2 - 113, f - 1.4, 41.5), m["strip"], 0.5, 2))
    parts.append(
        geo.decal("bdgf", 56, 13, (W / 2 - 113, f - 2.3, 48.5), (1, 0, 0), (0, 0, 1),
                  m["badge"], (0, 0, 1, 1))
    )  # fmt: skip
    parts += sparc_sides(m, f, b)
    parts += sparc_rear(m, arts, b)
    for sx in (-1, 1):
        for sy in (-1, 1):
            foot = (sx * 175, sy * 165, 0)
            parts.append(geo.box("foot", (28, 28, 5), foot, m["dark"], 1.2, 1))
    return parts


def sparc_sides(m, f, b):
    """Slanted louvre slats with a mid rail; the right flank's front half holds the drives."""
    p = []
    for s in (-1, 1):
        x, y0 = s * (W / 2 - 4.2), f + (28 if s < 0 else 168)
        n = 26 if s < 0 else 16
        step = (b - 3 - y0) / n
        for i in range(n):
            y = y0 + (i + 0.5) * step
            slat = geo.box("slat", (7, step * 0.64, 59), (x, y, 3), m["lav"], 0.9, 2)
            p.append(geo.move(slat, rot=(0, 0, s * 16), about=(x, y, 0)))
        mid, ln = (b - 3 + y0) / 2, b - 3 - y0
        for z, h in ((3, 5), (30.5, 4), (57, 5)):
            p.append(geo.box("rail", (4, ln, h), (x - s * 0.8, mid, z), m["lav"], 0.5, 1))
        p.append(geo.box("shade", (1, ln, 56), (x + s * 0.2, mid, 4), m["dark"], 0))
    x = W / 2 - 3.2

    def bit(name, size, y, z, mat, bv=0.5, out=2.6):
        return geo.box(name, size, (x + out, f + y, z), m[mat], bv, 2)

    p += [
        bit("cd", (5.6, 147, 37), 91.5, 25.5, "cream", 0.9, 0),
        bit("cdtray", (1.6, 128, 17), 91, 44, "cream", 0.6),
        bit("cdbtn", (2, 13, 5.4), 139.5, 32.5, "cream", 0.6, 2.9),
        bit("cdled", (1, 4, 2), 121, 35, "led", 0.2, 2.8),
        bit("cdwheel", (1.8, 14, 3), 57.5, 35, "strip", 0.4),
        geo.cylinder("jack", 2.6, x + 2.4, x + 3.0, "x", m["dark"], (f + 35, 36.2), 16),
        bit("fd", (5.2, 147, 21), 91.5, 4, "case", 0.9, 0),
        bit("fdslot", (1.2, 91, 3.4), 94, 16, "dark", 0.3, 2.4),
        bit("fdgrip", (2, 26, 10), 95, 7.6, "case", 0.6, 2.0),
        bit("fdflap", (2.4, 26, 3), 95, 16.4, "dark", 0.4, 2.0),
    ]
    return p


def sparc_rear(m, arts, b):
    """Seen from behind, so +x is on the left. Order from figure 1-3, places SCALED from
    seller photos of a real S5-170."""
    p = [geo.box("panel", (W - 12, 4, 60), (0, b - 3, 3), m["rear"], 1, 2)]
    y = b - 0.8

    def flat(name, w, h, x, z, mat, d=2.5, bv=0.6):
        return geo.box(name, (w, d, h), (x, y, z), m[mat], bv, 2)

    p += [
        flat("seam", 0.8, 58, 112, 4, "dark", 2.4, 0),
        flat("swf", 17, 21, 191, 28, "dark"),
        flat("sw", 9, 14, 191, 31.5, "dark", 5, 1.2),
        flat("iec", 38, 45, 159, 12, "dark", 3.4, 2),
        flat("out", 29, 18, 159, 36, "socket", 4.2, 3),
        flat("in", 27, 13, 159, 15.5, "socket", 4.2, 3),
        flat("plate", 24, 45, 126, 12, "strip", 2.4),
        flat("lock", 12, 14, 96, 48, "dark", 7, 1),
    ]
    for dx, z in ((-7, 45), (7, 45), (0, 39), (-7, 21), (7, 21), (0, 19)):
        p.append(flat("pin", 2, 5, 159 + dx, z, "dark", 4.8, 0))
    for x in (34.5, -53.5, -142):  # SBus cards
        p.append(flat("slot", 85, 17, x, 27, "steel", 2.6))
        for s in (-1, 1):
            at = (x + s * 38, 35)
            p.append(geo.cylinder("sc", 1.9, y, y + 2.2, "y", m["steel"], at, 10))
    p += connector(m, 42, 35, 24, 9, y + 1)
    p.append(geo.cylinder("bnc", 5, y, y + 9, "y", m["steel"], (10, 35), 18))
    p.append(geo.cylinder("bncin", 3.4, y, y + 9.3, "y", m["dark"], (10, 35), 14))
    p += connector(m, -53.5, 35, 62, 9, y + 1)
    p += connector(m, -143, 35, 38, 10, y + 1)
    for x, w in ((67, 52), (21.5, 31), (-38, 54), (-96, 54), (-155, 59)):
        p.append(flat("bright", w, 15.5, x, 9, "steel", 2.4, 1))
    p += connector(m, 67, 16.5, 40, 8, y + 0.6)
    p += connector(m, 21.5, 20.7, 20, 6, y + 0.6)
    p += connector(m, 21.5, 12.8, 20, 6, y + 0.6)
    p.append(flat("rj", 15, 14, -3.3, 10, "dark", 4))
    p += connector(m, -38, 16.5, 40, 10, y + 0.6)
    p += connector(m, -96, 16.5, 40, 10, y + 0.6)
    p.append(geo.cylinder("kbd", 5.6, y - 2, y + 2.4, "y", m["dark"], (-132, 17), 20))
    for x in (-146, -157, -168, -179):
        p.append(geo.cylinder("aj", 3.8, y - 2, y + 2.6, "y", m["rear"], (x, 17), 16))
        p.append(geo.cylinder("ah", 2.0, y - 2, y + 2.8, "y", m["dark"], (x, 17), 12))
    for at in ((190, 56), (105, 6), (-201, 57), (-196, 6.5)):
        p.append(geo.cylinder("thumb", 3.6, y, y + 4, "y", m["steel"], at, 16))
    left = (-1, 0, 0)
    for name, x in (("TP", -3), ("SERIAL B", -38), ("SERIAL A", -96)):
        p.append(mark(m, arts, name, 2.6, (x, b - 0.9, 6.6), left))
    return p


# --- 20-inch monitor -------------------------------------------------------

MW, MH, SEAM = 475.0, 425.0, 74.0
SCREEN = (370.0, 277.5)  # 4:3 raster inside the visible glass
MZ, TILT = 46.0, -3.0  # bezel bottom above the foot; back-tilt


def frame_loops(seg, arc, ow, oh, oz, fillet=4.5):
    """Bezel from the glass outward to the seam. Front face at y=0, +y is back."""

    def lp(w, h, r, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, r, seg, 0, cz), y)

    loops = [lp(ow - 26, oh - 24, 8, 27, oz), lp(ow - 23, oh - 21, 7, 17, oz)]
    loops += [lp(ow - 21.5, oh - 19.5, 6, 15.6, oz)]
    loops += [lp(ow - 1.6, oh - 1.6, 2.5, 1.2, oz), lp(ow + 0.6, oh + 0.6, 3, 0, oz)]
    for inset, y in geo.edge_arc(fillet, arc):
        loops.append(lp(MW - 2 * inset, MH - 2 * inset, max(8 - inset * 0.4, 4), y))
    return loops, lp


def monitor(m, arts):
    ow, oh, oz = 414.0, 326.0, 9.5
    loops, lp = frame_loops(6, 4, ow, oh, oz)
    parts = []
    loops += [lp(MW, MH, 11, SEAM - 1), lp(MW - 2, MH - 2, 10, SEAM), lp(MW - 9, MH - 9, 9, SEAM)]
    loops += [lp(MW - 9, MH - 9, 9, SEAM + 12)]
    parts.append(geo.loft("bezel", loops, m["cream"], cap0=False, cap1=False))
    for ob in parts:
        geo.shade(ob, math.radians(24))
    # gasket ring behind the bezel lip, then the tube
    ring = [lp(ow - 18, oh - 16, 16, 21, oz), lp(ow - 40, oh - 38, 16, 23.5, oz)]
    parts.append(geo.loft("gasket", ring, m["dark"], False, False))
    glass, edge = geo.crt_glass(ow - 23, oh - 21, 15, 23, oz, SCREEN, m["screen"], m["tube"])
    parts.append(edge)
    # rear housing
    prof = [
        (SEAM + 3, 6, 0), (SEAM + 5, 2.5, 0), (SEAM + 8, 1.5, 0), (SEAM + 92, 8, 0),
        (330, 98, -6), (372, 118, -8), (481, 132, -10), (491, 136, -10), (495, 146, -10),
    ]  # fmt: skip
    back = geo.loft(
        "housing",
        [lp(MW - 2 * i, MH - 1.75 * i, 14 + i * 0.14, y, z) for y, i, z in prof],
        m["cream"],
    )
    slots = []
    for i in range(34):
        x = (i - 16.5) * 8.4
        slots.append(geo.box("s", (3.4, 78, 40), (x, SEAM + 52, MH / 2 - 14), m["dark"], 0))
        if abs(x) < 118:
            slots.append(geo.box("s", (3.4, 60, 40), (x, 420, 132), m["dark"], 0))
    geo.cut(back, slots, m["dark"])
    geo.shade(back, math.radians(28))
    parts.append(back)
    # control strip hanging under the chin
    chin = -MH / 2
    pts = [(9, chin + 6), (9, chin - 12), (15, chin - 19), (120, chin - 19), (120, chin + 6)]
    strip = geo.prism("strip", pts, "x", -118, 118, m["cream"])
    geo.bevel(strip, 3, 3, 40)
    parts.append(strip)
    for i, w in enumerate((11, 11, 11, 11, 24, 24, 11, 11)):
        x = -92 + i * 22 + (6 if i > 3 else 0) + (12 if i > 5 else 0)
        parts.append(geo.box("btn", (w, 5, 5.2), (x, 8.6, chin - 9.6), m["cream"], 1.2, 2))
    parts.append(geo.box("pwr", (14, 5, 7), (104, 8.4, chin - 10.4), m["lav"], 1.4, 2))
    parts.append(geo.box("led", (4, 2, 2), (91, 8.2, chin - 8), m["led"], 0.5, 1))
    parts.append(mark(m, arts, "sun", 17, (-MW / 2 + 52, -0.3, chin + 24)))
    # rear face: cooling slots, mains inlet, video cable stub, type plate (all ESTIMATED)
    for i in range(17):
        parts.append(geo.box("rs", (3, 1.2, 44), ((i - 8) * 8, 495, 10), m["dark"], 0))
    parts.append(geo.box("riec", (31, 3, 22), (48, 495, -52), m["dark"], 2, 2))
    parts.append(geo.box("rin", (22, 4, 13), (48, 495.2, -47.5), m["rear"], 1.5, 2))
    parts += connector(m, -34, -38, 46, 13, 495)
    parts.append(geo.box("plate", (74, 0.8, 20), (-26, 495.2, -78), m["strip"], 0.6, 1))
    # swivel cradle and foot
    for ob in [*parts, glass]:
        geo.move(ob, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 150, chin))
    bowl = []
    for k in range(7):
        a = math.radians(90 * k / 6)
        z, q = 24 + 34 * (1 - math.cos(a)), 0.62 + 0.38 * math.sin(a)
        bowl.append(geo.xy(geo.rrect(250 * q, 250 * q, 40, 6, 0, 170), z))
    parts.append(geo.loft("bowl", bowl, m["lav"]))
    foot = []
    for inset, z in ((1.5, 0), (0, 1.5), (0, 19)):
        foot.append(geo.xy(geo.rrect(262 - 2 * inset, 282 - 2 * inset, 9, 5, 0, 158), z))
    for i, z in reversed(geo.edge_arc(4, 3)):
        foot.append(geo.xy(geo.rrect(262 - 2 * i, 282 - 2 * i, 9 - i * 0.5, 5, 0, 158), 23 - z))
    parts.append(geo.loft("foot", foot, m["lav"]))
    return parts, glass


# --- Type 5 keyboard -------------------------------------------------------

S = 2.35  # small legend size, mm


def type5_keys():
    """Origin is the main block's top-left (Esc). y grows toward the typist."""
    t, big = "t", 3.1

    def al(c):
        return [(t, 1.7, 5.0, big, c)]

    def two(a, b):
        return [(t, 1.9, 4.6, 2.9, a), (t, 1.9, 10.6, 2.9, b)]

    def word(s, y=6.2):
        return [(t, 1.2, y, S, s)]

    def arr(w, x=2.0, y=4.5, s=4.2):
        return [("a", x, y, s, w)]

    u, keys = kb.U, []

    def add(x, y, spec, **kw):
        keys.extend(kb.row(x, y, spec, **kw)[0])

    nums = "!1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 —- += |\\ ~`".split()
    add(0, 0, [(1, word("Esc"), "m")] + [(1, two(c[0], c[1])) for c in nums], row=1)
    tab = [(t, 1.2, 6, S, "Tab"), ("a", 8.5, 2.8, 4, "l"), ("a", 9.5, 8.2, 4, "r")]
    bksp = [("a", 1.2, 3.6, 3.8, "l"), (t, 6.2, 6.2, S, "Back\nSpace")]
    mid = [(1, al(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]"))]
    add(0, u, [(1.5, tab, "m"), *mid, (1.5, bksp, "m")], row=2)
    ret = [("a", 1.6, 3.0, 3.8, "l"), (t, 6.8, 6.2, S, "Return")]
    bump = [("dot", 5.0, 12.4, 0.8, 0), ("dot", 5.8, 12.4, 0.8, 0)]
    home = [(1, al(c) + (bump if c in "FJ" else [])) for c in "ASDFGHJKL"]
    home += [(1, two(":", ";")), (1, two('"', "'"))]
    add(0, 2 * u, [(1.75, word("Control"), "m"), *home, (2.25, ret, "m")], row=3)
    shift = [("a", 1.2, 2.6, 4, "u"), (t, 6.0, 6.2, S, "Shift")]
    low = [(1, al(c)) for c in "ZXCVBNM"]
    low += [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/"))]
    add(0, 3 * u, [(2.25, shift, "m"), *low, (2.75, shift, "m")], row=3)
    caps = [("dot", 6.5, 2.0, 1.7, 0), (t, 1.2, 9.6, S, "Caps Lock")]
    comp = [("dot", 1.6, 1.8, 1.7, 0), (t, 1.2, 8.2, S, "Com-\npose")]
    dia = [("dia", 2.2, 3.6, 3, 0)]
    add(0, 4 * u, [(1.75, caps, "m"), (1, word("Alt"), "m"), (1, dia, "m")], row=4)
    keys.append(kb.Key(3.75 * u, 4 * u, 8.25 * u, u, [], "a", 4, -0.7))
    bottom = [(1, dia, "m"), (1, comp, "m"), (1, word("Alt\nGraph", 8.2), "m")]
    add(12 * u, 4 * u, bottom, row=4)
    left = 0 - 8 - 2 * u
    pairs = ["Stop Again", "Props Undo", "Front Copy", "Open Paste", "Find Cut"]
    for i, pr in enumerate(pairs):
        add(left, i * u, [(1, word(w), "m") for w in pr.split()], row=min(i + 1, 4))
    nav, num = 15 * u + 8, 18 * u + 16
    add(nav, 0, [(1, word(w), "m") for w in ("Insert", "Home", "Page\nUp")], row=1)
    add(nav, u, [(1, word(w), "m") for w in ("Del", "End", "Page\nDown")], row=2)
    add(nav + u, 3 * u, [(1, arr("u"), "m")], row=3)
    add(nav, 4 * u, [(1, arr(w), "m") for w in "ldr"], row=4)
    lock = [("dot", 1.8, 1.8, 1.7, 0), (t, 1.2, 8.2, S, "Num\nLock")]
    ops = [(1, [(t, 4.4, 6.6, 3.2, c)], "m") for c in "/*-"]
    add(num, 0, [(1, lock, "m"), *ops], row=1)

    def pad(d, w):
        return al(d) + (arr(w, 2.2, 8.0, 3.8) if len(w) == 1 else [(t, 1.4, 12.2, S, w)])

    add(num, u, [(1, pad("7", "Home")), (1, pad("8", "u")), (1, pad("9", "Pg Up"))], row=2)
    add(num, 2 * u, [(1, pad("4", "l")), (1, al("5") + bump), (1, pad("6", "r"))], row=3)
    add(num, 3 * u, [(1, pad("1", "End")), (1, pad("2", "d")), (1, pad("3", "Pg Dn"))], row=3)
    add(num, 4 * u, [(2, pad("0", "Ins")), (1, pad(".", "Del"))], row=4)
    keys.append(kb.Key(num + 3 * u, u, u, 2 * u, [(t, 4.4, 7, 3.2, "+")], "m", 2))
    keys.append(kb.Key(num + 3 * u, 3 * u, u, 2 * u, word("Enter"), "m", 3))
    fy = -u - 17
    add(left, fy, [(2, word("Help", 7), "m"), (0.4, None), (1, [], "m")], row=0)
    n = 1
    for x in (11 * u - 8 - 4 * u - 8 - 4 * u, 11 * u - 8 - 4 * u, 11 * u):
        add(x, fy, [(1, word(f"F{n + i}", 5)) for i in range(4)], row=0)
        n += 4
    scr = [("dot", 1.8, 1.8, 1.7, 0), (t, 1.2, 8.2, S, "Scroll\nLock")]
    fn = [(1, word("Print\nScreen", 8.4), "m"), (1, scr, "m"), (1, word("Pause", 11.4), "m")]
    add(nav, fy, fn, row=0)
    media = [(1, [("fn", 3.4, 2.4, 9, icon(i))], "m") for i in range(4)]
    add(num, fy, media, row=0)
    return keys


def icon(i):
    """Mute/monitor, contrast -/+ over speaker, and the power key."""

    def draw(d, x, y, s, ink):
        w = max(2, round(s * 0.06))
        c, r = x + s / 2, s * 0.2
        if i == 3:
            q = s * 0.3
            d.arc((c - q, y + s * 0.15, c + q, y + s * 0.15 + 2 * q), -50, 230, fill=ink, width=w)
            d.line((c, y, c, y + s * 0.42), fill=ink, width=w)
            return
        if i == 0:
            d.rounded_rectangle((c - r, y, c + r, y + 1.6 * r), r * 0.3, outline=ink, width=w)
            d.line((c, y, c, y + 1.6 * r), fill=ink, width=w)
        else:
            box = (x + s * 0.1, y, x + s * 0.1 + 2 * r, y + 2 * r)
            d.ellipse(box, outline=ink, width=w)
            d.pieslice(box, 90, 270, fill=ink)
            yy = y + r
            d.line((x + s * 0.65, yy, x + s * 0.95, yy), fill=ink, width=w)
            if i == 2:
                d.line((x + s * 0.8, yy - s * 0.15, x + s * 0.8, yy + s * 0.15), fill=ink, width=w)
        yy = y + s * 0.95
        d.rectangle((x + s * 0.15, yy - s * 0.08, x + s * 0.3, yy + s * 0.08), fill=ink)
        a, b = x + s * 0.3, x + s * 0.5
        d.polygon([(a, yy - s * 0.08), (b, yy - s * 0.22), (b, yy + s * 0.22), (a, yy + s * 0.08)],
                  fill=ink)  # fmt: skip
        for k in range(i):
            q = s * (0.14 + 0.12 * k)
            d.arc((b - q, yy - q, b + q, yy + q), -50, 50, fill=ink, width=w)
        if i == 0:
            d.line((x + s * 0.12, yy + s * 0.24, x + s * 0.7, yy - s * 0.24), fill=ink, width=w)

    return draw


TOPCUT = (6.2, 4.4)


def type5(m, arts):
    keys, white = type5_keys(), arts["type5"]["white"]
    kb.assign(keys, arts["type5"])
    ox = -(18 * kb.U + 16 + 4 * kb.U - 8 - 2 * kb.U) / 2
    for k in keys:
        k.x += ox
    ang, zc, yc = 6.6, 33.0, 44.0  # slope; case-top height and y at the main block's top edge
    t = math.tan(math.radians(ang))

    def top(y):
        return zc + (y - yc) * t

    prof = [(-88, 2), (-91, 7), (-91, top(-91) - 1.5), (-89.5, top(-89.5)), (78, top(78))]
    prof += [(88, top(78) - 1.5), (91, top(78) - 6), (89, 2)]
    body = geo.prism("kbcase", prof, "x", -255, 255, m["case"])
    groups = {}
    for k in keys:
        cx = k.x + k.w / 2
        gx = 0 if cx < ox - 8 else 1 if cx < ox + 15 * kb.U else 2 if cx < ox + 18 * kb.U + 9 else 3
        gy = 0 if k.y < 0 else 1
        key = (gx, gy)
        if gy == 0 and gx == 0:
            key = (gx, gy, k.w > 20)
        if gy == 0 and gx == 1:
            key = (gx, gy, int((k.x - ox - 36) // (4 * kb.U + 8)))
        if gx == 2 and gy == 1:
            key = (gx, gy, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        groups.setdefault(key, []).append(k)
    geo.bevel(body, 2.2, 4, 35)
    for g in groups.values():  # one at a time: touching cutters break the solver
        geo.cut(body, [kb.tilt_onto(kb.well(g, -9, 20), ang, yc, zc)], m["dark"])
    capo = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, white, TOPCUT)
    geo.move(capo, (0, 0, -4.6))
    kb.tilt_onto(capo, ang, yc, zc)
    parts = [body, capo]
    x, y = -226, 79
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    parts.append(mark(m, arts, "logo", 10.5, (x, y - 5, top(y - 5) + 0.2), (1, 0, 0), up))
    for s in (-1, 1):
        parts.append(geo.box("kfoot", (30, 12, 3), (s * 200, -74, 0), m["dark"], 0.8, 1))
        parts.append(geo.box("kfoot", (30, 12, 3), (s * 200, 72, 0), m["dark"], 0.8, 1))
    return parts


# --- optical mouse ---------------------------------------------------------


def mouse_outline(w, ln, seg=20):
    """Square-shouldered front (+y, cable side), semicircular heel."""
    r = w / 2
    pts = [(w / 2 - 3, ln / 2), (-w / 2 + 3, ln / 2), (-w / 2 + 0.6, ln / 2 - 2.6)]
    pts += [(-w / 2, ln / 2 - 9), (-w / 2, 0)]
    for i in range(seg + 1):
        a = math.pi + math.pi * i / seg
        pts.append((r * math.cos(a), -ln / 2 + r * 1.0 + r * math.sin(a)))
    pts += [(w / 2, 0), (w / 2, ln / 2 - 9), (w / 2 - 0.6, ln / 2 - 2.6)]
    return pts


def mouse(m, arts):
    w, ln = 66.0, 102.0

    def crown(x, y):
        return 28.5 - 0.0016 * (y + 14) ** 2 - 0.0022 * x * x - max(0, y - 20) * 0.10

    loops = [geo.xy(mouse_outline(w - 5, ln - 5), 1.0), geo.xy(mouse_outline(w - 1.5, ln - 2), 3)]
    loops += [geo.xy(mouse_outline(w, ln), 9)]
    for i in range(1, 7):
        a = math.pi / 2 * i / 6
        q = 7.5 * (1 - math.cos(a))
        k = math.sin(a)
        o = mouse_outline(w - 2 * q, ln - 2 * q)
        loops.append(geo.xy(o, lambda x, y, k=k: 12 + (crown(x, y) - 12) * k))
    for q in (14, 22, 29):
        loops.append(geo.xy(mouse_outline(w - 2 * q, ln - 2 * q), crown))
    body = geo.loft("mbody", loops, m["mouse"])
    slots, btns = [], []
    for s in (-1, 0, 1):
        x = s * 21.5
        slots.append(geo.box("bs", (11.4, 38, 30), (x, ln / 2 - 15, 14), m["dark"], 0))
        prof = [(ln / 2 + 0.4, 12.5)]
        for i in range(9):
            y = ln / 2 + 0.4 - 33.4 * i / 8
            prof.append((y, crown(x, y) + 1.5 - (2.2 if i == 0 else 0)))
        prof.append((ln / 2 - 33, 12.5))
        b = geo.prism("mbtn", prof, "x", x - 5, x + 5, m["button"])
        geo.bevel(b, 1.1, 2, 40)
        btns.append(b)
    geo.cut(body, slots, m["dark"])
    geo.shade(body, math.radians(38))
    p = [body, *btns]
    y = -30
    n = (0, 1, 0.045)
    p.append(mark(m, arts, "logo", 13, (0, y, crown(0, y) + 0.35), (1, 0, 0), n))
    return p


def pad(m):
    """Printed metal plate: rounded corners and a bare rim round the grid."""

    def plate(name, w, h, z0, z1, mat):
        loops = [geo.xy(geo.rrect(w, h, 9, 5), z0), geo.xy(geo.rrect(w, h, 9, 5), z1 - 0.4)]
        loops.append(geo.xy(geo.rrect(w - 0.8, h - 0.8, 8.6, 5), z1))
        return geo.loft(name, loops, m[mat])

    ob = plate("mpad", 226, 194, 1.6, 2.3, "pad")
    lay = pl.layer(ob.data, "art")
    for lp in ob.data.loops:
        co = ob.data.vertices[lp.vertex_index].co
        lay.data[lp.index].uv = (co.x / 20, co.y / 20)
    return [plate("mrim", 232, 200, 0, 1.9, "strip"), ob]
