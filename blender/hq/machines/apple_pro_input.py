"""Apple Pro Keyboard M7803 (109 keys, US) and Apple Pro Mouse M5769, both black, for any Mac of 2000-2003.

Each function builds round its own origin, underside at z = 0, user side -Y, millimetres.
SCALED    from square-on and slanted seller photos by the 19.05 mm key pitch: case 452 x 144 with its
          rear neck, block gaps, legends. The mouse by its USB plug (12.0 mm shell).
PROFILE   of the mouse from a side view, underside of both from video frames.
ESTIMATED heights of the keyboard and the pose of its foot bar (photo request 66).

Materials the caller supplies: sheet (opaque swatches), clear and mclear (see `clear_material`; mclear is the mouse's, nearly
black in the far version, where clear plastic is painted solid), decal, prokey (see
`key_material`), gloss (black, polished). Art stage: `legends(a)`, `ramp(a)` and `prints(put)`.
Clear plastic is one blended material whose alpha comes from a ramp picture: `glaze` gives broad faces
a thin wash and the narrow ones, the edges, a dense one, as clear polycarbonate looks.
"""

import math

import apple_art
import art
import geo
import keyboard as kb
import pipeline as pl

try:
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    Vector = BVHTree = None

EJECT = 89  # place of the Media Eject key in `keys`
TOPCUT = (5.8, 5.2)
FONT = "Nimbus Sans Narrow:italic"
W, D, NECK = 452.0, 122.0, 22.0
KX, KY = -11.565 * kb.U, 57.4  # top left of the key block
GAP = 0.565
BLANK = 2 / 3
CORD = (0.0, D / 2 + NECK - 1.0, 9.4)  # where the cord leaves the keyboard
USB_R = (174.0, D / 2 + 8.9, 9.4)  # the right-hand port, facing +X, in the notch beside the neck


# --- art stage ---------------------------------------------------------------


def _apple(d, x, y, s, ink):
    for pts, sharp in ((apple_art.BODY, (0, 5, 10)), (apple_art.LEAF, (0, 4))):
        q = [(x + px * s / 1000, y + py * s / 1000) for px, py in apple_art.smooth(pts, sharp)]
        d.line([*q, q[0], q[1]], fill=ink, width=max(1, round(s * 0.06)), joint="curve")


def _speaker(waves):
    def fn(d, x, y, s, ink):
        d.polygon([(x, y + s * 0.36), (x + s * 0.14, y + s * 0.36), (x + s * 0.4, y + s * 0.08), (x + s * 0.4, y + s * 0.92),
                   (x + s * 0.14, y + s * 0.64), (x, y + s * 0.64)], fill=ink)  # fmt: skip
        for i in range(waves):
            r = s * (0.24 + 0.2 * i)
            cx, cy = x + s * 0.4, y + s / 2
            d.arc((cx - r, cy - r, cx + r, cy + r), -52, 52, fill=ink, width=max(1, round(s * 0.09)))

    return fn


def _eject(d, x, y, s, ink):
    d.polygon([(x, y + s * 0.62), (x + s, y + s * 0.62), (x + s / 2, y + s * 0.08)], fill=ink)
    d.rectangle((x, y + s * 0.74, x + s, y + s * 0.92), fill=ink)


def _dash_arrow(way):
    def fn(d, x, y, s, ink):
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]
        c, w = (x + s / 2, y + s / 2), max(1, round(s * 0.085))

        def p(a, b):
            return (c[0] + dx * a * s - dy * b * s, c[1] + dy * a * s + dx * b * s)

        d.line([p(0.5, 0), p(-0.08, 0)], fill=ink, width=w)
        d.line([p(0.24, 0.24), p(0.5, 0), p(0.24, -0.24)], fill=ink, width=w, joint="curve")
        for a in (-0.2, -0.38):
            d.line([p(a, 0), p(a - 0.09, 0)], fill=ink, width=w)

    return fn


def _bar(d, x, y, s, ink):
    """Drawn, not typed: in the slanted font the backslash stands upright and the pair reads as two bars."""
    d.line((x + s * 0.05, y, x, y + s), fill=ink, width=max(1, round(s * 0.11)))


def _backslash(d, x, y, s, ink):
    d.line((x, y, x + s * 0.55, y + s), fill=ink, width=max(1, round(s * 0.12)))


def _fwd_delete(d, x, y, s, ink):
    w = max(1, round(s * 0.07))
    q = [(0, 0.2), (0.68, 0.2), (1, 0.5), (0.68, 0.8), (0, 0.8), (0, 0.2), (0.3, 0.2)]
    d.line([(x + a * s, y + b * s) for a, b in q], fill=ink, width=w, joint="curve")
    for e in (1, -1):
        d.line((x + s * 0.24, y + s * (0.5 - 0.15 * e), x + s * 0.54, y + s * (0.5 + 0.15 * e)), fill=ink, width=w)


def keys():
    """109 keys in the order of the photo; x and y from the top left corner of esc."""
    t, u, ks = "t", kb.U, []

    def add(x, y, spec, **kw):
        ks.extend(kb.row(x * u, y * u, spec, **kw)[0])

    def let(c):
        return [(t, 1.3, 12.0, 4.7, c)]

    def dig(c):
        return [(t, 2.0, 12.0, 4.1, c)]

    def two(a, b):
        return [(t, 1.9, 4.5, 3.4 if a not in "~^" else 4.2, a), (t, 1.7, 12.0, 3.9, b)]

    def word(s, y=12.0):
        return [(t, 1.1, y, 3.0, s)]

    def ic(fn, s=4.2, x=1.8, y=7.8):
        return [("fn", x, y, s, fn)]

    def page(s):
        return [(t, 1.3, 7.6, 3.0, "page"), (t, 2.0, 11.9, 3.0, s)]

    f = [[(1, word(f"F{i}")) for i in r] for r in (range(1, 5), range(5, 9), range(9, 13))]
    add(0, 0, [(1, word("esc")), (BLANK, None), *f[0], (BLANK, None), *f[1], (BLANK, None), *f[2]], row=0)
    nums = "~` !1 @2 #3 $4 %5 ^6 &7 *8 (9 )0 \u2014- +=".split()
    add(0, 1, [*[(1, two(c[0], c[1])) for c in nums], (2, word("delete"))], row=1)
    qwe = [(1, let(c)) for c in "QWERTYUIOP"]
    add(0, 2, [(1.5, word("tab")), *qwe, (1, two("{", "[")), (1, two("}", "]")), (1.5, [("fn", 2.6, 1.6, 3.6, _bar), ("fn", 2.5, 8.6, 3.2, _backslash)])], row=2)
    asd = [(1, let(c)) for c in "ASDFGHJKL"]
    add(0, 3, [(1.5, word("caps lock")), (0.25, None), *asd, (1, two(":", ";")), (1, two('"', "'")), (2.25, word("return"))], row=3)
    zxc = [(1, let(c)) for c in "ZXCVBNM"]
    add(0, 4, [(2.25, word("shift")), *zxc, (1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/")), (2.75, word("shift"))], row=4)
    alt = [(t, 2.4, 3.2, 2.3, "alt"), *word("option")]
    cw = 1.5 * u - TOPCUT[0]
    cmd = [("fn", 1.4, 7.6, 4.8, _apple), ("fn", cw - 6.2, 8.0, 4.2, apple_art.command)]
    add(0, 5, [(1.5, word("control")), (1.25, alt), (1.5, cmd)], row=4)
    ks.append(kb.Key(4.25 * u, 5 * u, 6.5 * u, u, [], "a", 4, -0.7))
    add(10.75, 5, [(1.5, cmd), (1.25, alt), (1.5, word("control"))], row=4)
    n = 15 + GAP
    add(n, 0, [(1, word(f"F{i}")) for i in (13, 14, 15)], row=0)
    add(n, 1, [(1, word("help")), (1, word("home")), (1, page("up"))], row=1)
    dele = [(t, 1.8, 3.4, 2.4, "del"), ("fn", 1.8, 7.4, 5.2, _fwd_delete)]
    add(n, 2, [(1, dele), (1, word("end")), (1, page("down"))], row=2)
    add(n + 1, 4, [(1, ic(_dash_arrow("u"), 5.0, 1.6, 6.2))], row=4)
    add(n, 5, [(1, ic(_dash_arrow(c), 5.0, 1.8, 7.4)) for c in "ldr"], row=4)
    n += 3 + GAP
    vol = [(1, ic(_speaker(k))) for k in (1, 3, 0)]
    add(n, 0, [*vol, (1, ic(_eject, 3.8))], row=0)
    lock = [(t, 2.4, 3.2, 2.2, "num\nlock"), (t, 1.9, 12.0, 3.0, "clear")]
    add(n, 1, [(1, lock), (1, dig("=")), (1, dig("/")), (1, [(t, 2.0, 13.4, 5.4, "*")])], row=1)
    for i, r in enumerate(("789\u2013", "456+", "123")):
        add(n, 2 + i, [(1, dig(c)) for c in r], row=2 + i)
    add(n, 5, [(2, dig("0")), (1, dig("."))], row=4)
    enter = [(t, 1.6, 2 * u - TOPCUT[1] - 1.6, 3.0, "enter")]
    ks.append(kb.Key((n + 3) * u, 4 * u, u, 2 * u, enter, "a", 4, 0.9))
    return ks


def legends(a):
    """Keycap atlas: drawn dark on light by the shared code, then turned round, white on black."""
    out = kb.legends(keys(), f"{a}/prokey.png", (0, 0, 0), FONT, TOPCUT, 11.0, (2048, 2048))
    im = art.Image.open(f"{a}/prokey.png").convert("L")
    pic = art.Image.new("RGB", im.size, (27, 29, 35))
    pic.paste((226, 226, 214), (0, 0), im.point(lambda v: 255 - v))
    pic.save(f"{a}/prokey.png")
    return out


def ramp(a):
    """The alpha ramp behind every clear part: u = 0 is thin, u = 1 dense."""
    im = art.Image.new("RGBA", (256, 4))
    for x in range(256):
        for y in range(4):
            im.putpixel((x, y), (255, 255, 255, round(20 + 210 * (x / 255) ** 1.3)))
    im.save(f"{a}/clear.png")


def _marks(k=26):
    """Approval marks below the lens of the mouse (no serial number)."""
    im = art.Image.new("RGBA", (34 * k, 13 * k), (214, 218, 222, 0))
    ink = (214, 218, 222)

    def t(s, x, y, h, spec="Nimbus Sans:bold"):
        x += 1.5
        im.alpha_composite(art.text(s, spec, round(h * k), ink, 0), (round(x * k), round(y * k)))

    t("FC", 9.4, 0.4, 5.4)
    t("Tested to comply", 17, 0.9, 1.5)
    t("with FCC standards", 17, 2.7, 1.5)
    t("FOR HOME OR OFFICE USE", 9.4, 5.0, 1.4)
    t("CE", 3.5, 7.2, 5.6)
    return im


def _curved(s, low, h=1.75, k=24):
    """Line of print bent along the round end of the mouse's underside, 38 x 14 mm; `low` for the lower end."""
    im = art.Image.new("RGBA", (38 * k, 14 * k), (200, 204, 208, 0))
    a, b = 15.6, 15.6  # radii of the path
    glyph = [art.text(c, "Nimbus Sans", round(h * k), (200, 204, 208), 2) if c != " " else None for c in s]
    step = [(g.width - 4) / k + 0.12 if g else h * 0.3 for g in glyph]
    at = -sum(step) / 2
    base = art.text("Mg", "Nimbus Sans", round(h * k), (200, 204, 208), 2).height
    for g, w in zip(glyph, step, strict=True):
        q = (at + w / 2) / a
        at += w
        if g is None:
            continue
        cell = art.Image.new("RGBA", (base * 2, base * 2), (200, 204, 208, 0))
        cell.alpha_composite(g, (base - g.width // 2, base - base // 2))
        cell = cell.rotate(math.degrees(q) * (1 if low else -1), resample=art.Image.BICUBIC)
        x, y = 19 + a * math.sin(q), (b * math.cos(q) - 3.6) if low else (17.6 - b * math.cos(q))
        im.alpha_composite(cell, (round(x * k - cell.width / 2), round(y * k - cell.height / 2)))
    return im


def _kprint(side, k=15):
    """Small print at either end of the label strip under the keyboard (no serial number)."""
    im = art.Image.new("RGBA", (66 * k, 14 * k), (150, 154, 157, 0))
    ink = (140, 144, 147)

    def t(s, x, y, h=1.5, right=False, spec="Nimbus Sans"):
        p = art.text(s, spec, round(h * k), ink, 0)
        im.alpha_composite(p, (round(x * k) - (p.width if right else 0), round(y * k)))

    if side == "l":
        rows = [(1.0, "Designed by Apple in California"), (3.8, "This product complies with the requirements of European Directives"), (5.8, "73/23/EEC and 89/336/EEC."),
                (8.6, "Complies with the Canadian ICES-003 Class B specifications."), (11.4, "\u00a9 2000 Apple Computer, Inc. All rights reserved.")]  # fmt: skip
        for y, s in rows:
            t(s, 65, y, 1.75, True)
        return im
    for y, s in ((1.4, "Assembled in Malaysia"), (3.4, "Model Number: M7803"), (5.4, "Rated 5V DC, 200mA max")):
        t(s, 2, y, 1.7)
    t("CE", 27, 1.2, 4.4, spec="Nimbus Sans:bold")
    t("FC", 27, 6.6, 4.0, spec="Nimbus Sans:bold")
    t("Tested to comply", 34, 7.0, 1.1)
    t("with FCC standards", 34, 8.6, 1.1)
    t("FOR HOME OR OFFICE USE", 27, 11.2, 1.3)
    return im


def prints(put):
    """Apples and the wording of the undersides, into the machine's decal atlas."""
    for name, n, c in (("pro_white", 260, (214, 218, 222)), ("pro_grey", 220, (168, 172, 174)), ("pro_blue", 420, (78, 104, 130))):
        im = art.Image.new("RGBA", (n, n), (*c, 0))
        im.putalpha(apple_art.apple_mask(n))
        put(name, im)
    put("pro_marks", _marks())
    put("pro_low", _curved("Assembled in Malaysia Model M5769", True))
    put("pro_top", _curved("Designed by Apple in California", False))
    put("pro_kl", _kprint("l"))
    put("pro_kr", _kprint("r"))
    put("pro_kname", art.text("Pro Keyboard", SERIF, 90, (170, 173, 176), squeeze=0.86))
    put("pro_mname", art.text("Pro Mouse", SERIF, 90, (226, 228, 228), squeeze=0.86))


SERIF = "Nimbus Roman:medium"

# --- Blender stage -------------------------------------------------------------


def key_material(a):
    return pl.material("prokey", "#ffffff", 0.42, tex=f"{a}/prokey.png")


def clear_material(a, tint="#eef1f1", far=(0.52, 0.55, 0.56), name="clear"):
    m = pl.material(name, tint, 0.07, tex=f"{a}/clear.png", blend=True)
    m["far"] = far
    return m


def glaze(ob, thin=0.12, dense=0.75, area=60.0):
    """Alpha of a clear part: large faces thin, the small ones of its edges dense."""
    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        k = min(1.0, p.area / area) ** 0.5
        for li in p.loop_indices:
            lay[li].uv = (min(0.99, max(0.01, dense + (thin - dense) * k)), 0.5)
    return ob


def _mark(m, arts, name, h, at, right, up):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, at, right, up, m["decal"], rect)


def _tray(inset, z):
    return geo.xy(geo.rrect(W - 2 * inset, D - 2 * inset, max(14 - inset, 2), 5), z)


def _lens(ob, name, x, y, mat):
    """Small round lamp under the smoky plastic of a cap: a dark spot on its top when it is off."""
    tree = BVHTree.FromPolygons([v.co for v in ob.data.vertices], [p.vertices for p in ob.data.polygons])
    at, n, *_ = tree.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
    side = Vector((1, 0, 0)).cross(n).cross(n).normalized()
    along = n.cross(side)
    rim = [at + n * 0.05 + (side * math.cos(t) + along * math.sin(t)) * 1.2 for t in (2 * math.pi * i / 12 for i in range(12))]
    return geo.loft(name, [[p - n * 0.3 for p in rim], rim], mat, False, True)


def keyboard(m, arts, live=False):
    """`live` makes the two lock lamps and lets the Media Eject key go down: docs/lab/HQ-LIVE-PARTS.md."""
    ks = keys()
    kb.assign(ks, arts["prokey"])
    for k in ks:
        k.x += KX
        k.y -= KY
    u = kb.U
    blocks = [(0, 0, 15, 6), (15 + GAP, 0, 3, 3), (15 + GAP, 5, 3, 1), (16 + GAP, 4, 1, 1.5), (18 + 2 * GAP, 0, 4, 6)]
    sect = [_tray(4.5, 1.4), _tray(1.2, 3.0), _tray(0, 6.5), _tray(0, 16.5), _tray(0.9, 18.6), _tray(2.6, 19.2)]
    shell = geo.loft("k_clear", sect, m["clear"])
    for bx, by, bw, bh in blocks:
        pts = geo.rrect(bw * u + 2.4, bh * u + 2.4, 3.4, 3, KX + (bx + bw / 2) * u, KY - (by + bh / 2) * u)
        geo.cut(shell, [geo.prism("s", pts, "z", 9.4, 40, None)])
    parts = [glaze(shell, 0.16, 0.66, 160)]
    plate = geo.prism("k_plate", geo.rrect(W - 12, D - 9, 9, 4), "z", 3.4, 9.0, m["k_white"], 0.6, 1)
    parts.append(plate)
    # neck: white tongue in clear plastic, the foot bar along its back edge
    ny, by = D / 2, D / 2 + NECK - 2.6
    parts.append(geo.prism("k_tongue", geo.rrect(342, 26, 2, 2, 0, ny + 1), "z", 6.0, 12.6, m["k_white"], 0.6, 1))
    side = [(181.0, ny - 6), (181.0, ny + 0.4)]
    side += [(181.0 - 8.5 * math.sin(t), ny + 8.9 - 8.5 * math.cos(t)) for t in (0.4, 0.8, 1.2, 1.57, 2.0, 2.4)]
    side.append((179.5, ny + NECK - 5))
    neck = geo.prism("k_neck", [*side, *[(-x, y) for x, y in reversed(side)]], "z", 4.6, 14.6, m["clear"], 0.6, 2)
    parts.append(glaze(neck, 0.08, 0.6, 160))
    bar = geo.cylinder("k_bar", 5.4, -149, 149, "x", m["clear"], (by, 9.4), 16)
    parts += [glaze(bar, 0.42, 0.7, 700), geo.cylinder("k_axle", 2.2, -150, 150, "x", m["k_silver"], (by, 9.4), 8)]
    for s in (-1, 1):
        a, b = sorted((s * 150, s * 181))
        parts.append(glaze(geo.cylinder("k_barend", 5.6, a, b, "x", m["clear"], (by, 9.4), 14), 0.35, 0.8, 200))
        a, b = sorted((s * 152, s * 182.5))
        parts.append(geo.cylinder("k_hub", 4.0, a, b, "x", m.get("bright", m["k_white"]), (by, 9.4), 10))
        parts.append(geo.cylinder("k_screw", 2.6, 12.6, 15.2, "z", m.get("bright", m["k_silver"]), (s * 160, ny + 7.5), 12))
        parts.append(geo.cylinder("k_hex", 1.0, 15.1, 15.3, "z", m["k_dark"], (s * 160, ny + 7.5), 6))
        px = s * 171.0  # USB socket in the flank of the neck
        parts.append(geo.box("k_usb", (4, 13.4, 6.0), (px, ny + 8.9, 6.4), m["steel"], 0.5, 1))
        parts.append(geo.box("k_usbin", (4.1, 12.0, 4.6), (px + s * 0.06, ny + 8.9, 7.1), m["k_dark"], 0))
        parts.append(geo.box("k_usbt", (4.2, 11.0, 1.7), (px + s * 0.12, ny + 8.9, 7.4), m["k_white"], 0))
    parts.append(_mark(m, arts, "pro_grey", 9.5, (0, ny + 7.6, 14.75), (1, 0, 0), (0, 1, 0)))
    # caps, and the flat fillers of the function row and beside caps lock
    sculpt = {0: (1.6, 4), 1: (1.2, 4), 2: (0.4, 2), 3: (0.0, 0), 4: (0.2, -3)}
    eject = ks[EJECT] if live else None
    if live:
        ks = [k for k in ks if k is not eject]
    caps = kb.caps("caps_pro", ks, {"a": m["prokey"]}, arts["prokey"]["white"], TOPCUT, 10.8, 0.9, sculpt=sculpt, fine=True, seg=1, plain=True)
    parts.append(geo.move(caps, (0, 0, 10.0)))
    if live:
        one = kb.caps("caps_eject", [eject], {"a": m["prokey"]}, arts["prokey"]["white"], TOPCUT, 10.8, 0.9, sculpt=sculpt, fine=True, seg=1, plain=True)
        parts.append(geo.move(one, (0, 0, 10.0)))
        cx, cy = eject.x + eject.w / 2, -(eject.y + eject.h / 2)
        for ob in (shell, plate):  # room for the key to go down
            geo.cut(ob, [geo.prism("c", geo.rrect(u + 0.8, u + 0.8, 2.6, 3, cx, cy), "z", 6.4, 40, None)])
        nx = KX + (18 + 2 * GAP) * u
        parts += [_lens(caps, "k_lampcaps", KX + 1.17 * u, KY - 3.24 * u, m["k_dark"]), _lens(caps, "k_lampnum", nx + 0.68 * u, KY - 1.28 * u, m["k_dark"])]
    for i in range(3):
        cx = KX + (1 + 4 * i + BLANK * (i + 0.5)) * u
        parts.append(geo.box("k_blank", (BLANK * u - 0.9, u - 1.2, 7), (cx, KY - u / 2, 9.2), m["k_dark"], 0.8, 1))
    parts.append(geo.box("k_blank", (0.25 * u + 2.6, u - 1.4, 5), (KX + 1.56 * u, KY - 3.5 * u, 9.2), m["k_dark"], 0.8, 1))
    dn = ((-1, 0, 0), (0, 1, 0))  # the underside, read with the cord away from you
    parts.append(_mark(m, arts, "pro_blue", 34, (0, 0, 1.3), *dn))
    for i in range(6):  # long clear feet of the pan: raised rims with round ends, 80 mm apart
        o, q = geo.rrect(8, 74, 3.95, 3), geo.rrect(4.6, 70.6, 2.25, 3)
        rib = geo.loft("k_rib", [geo.xy([(-200 + 80 * i + x, y + 1) for x, y in p], z) for p, z in ((o, 1.4), (o, 0.1), (q, 0.1), (q, 1.35))], m["clear"], False, True)
        parts.append(glaze(rib, 0.45, 0.97, 60))
    parts.append(geo.box("k_ledge", (440, 0.9, 0.5), (0, -36.5, 1.2), m["k_silver"], 0))  # step across the pan, near the user
    for s in (-1, 1):
        parts.append(geo.prism("k_slot", geo.rrect(15, 4.4, 2.1, 2, s * 165, -45), "z", 1.0, 1.3, m["k_silver"]))
        parts.append(geo.prism("k_pan", [(s * 200 + 2.2 * math.cos(math.pi * i / 4), 15 + 2.2 * math.sin(math.pi * i / 4)) for i in range(8)], "z", 1.0, 1.2, m["k_dark"]))
    parts.append(geo.box("k_step", (300, 37, 2.4), (0, 54.5, 0.6), m["k_silver"], 0.6, 1))
    for s in (-1, 1):
        parts.append(geo.box("k_under", (20, 24, 0.1), (s * 160.6, ny + 1, 5.8), m.get("bright", m["k_white"]), 0))
    parts.append(geo.prism("k_tray", geo.rrect(182, 15, 7.4, 4, 0, 51), "z", 0.3, 0.7, m["k_label"]))
    parts.append(geo.box("k_plate2", (44, 5, 0.3), (0, 45.6, 0.1), m["k_silver"], 0))
    parts += [_mark(m, arts, "pro_grey", 5.0, (0, 56.2, 0.24), *dn), _mark(m, arts, "pro_kname", 3.0, (0, 51.6, 0.24), *dn)]
    parts += [_mark(m, arts, "pro_kl", 12.5, (52, 51.4, 0.24), *dn), _mark(m, arts, "pro_kr", 12.5, (-52, 51.4, 0.24), *dn)]
    parts.append(geo.cylinder("k_grommet", 4.2, CORD[1] - 5, CORD[1] + 5, "y", m["k_cord"], (0, CORD[2]), 12))
    return parts


ML, MW = 111.0, 62.0
MOUSE_CORD = (0.0, ML / 2 + 1.0, 9.5)


def _oval(w, ln, z, n=34):
    """Plan of the mouse: nearly straight, parallel sides between two round ends, measured from straight above."""
    k = n // 2 - 1
    s, r = 0.2 * ln, 0.3 * ln  # half of the straight run, height of an end
    end = [(w / 2 * math.cos(math.pi * i / (k - 1)), s + r * max(0.0, math.sin(math.pi * i / (k - 1))) ** (2 / 2.15)) for i in range(k)]
    out = [*end, (-w / 2 * 1.012, 0.0), *[(-x, -y) for x, y in end], (w / 2 * 1.012, 0.0)]
    return [geo.Vector((x, y, z)) for x, y in out]


def _egg(foot, w, ln, zw, h, rings=8):
    """Sections of an egg: `foot` below, widest at zw, then a full round dome up to h."""
    out = list(foot)
    for i in range(rings):
        t = math.pi / 2 * i / (rings - 0.35)
        k = math.cos(t) ** (2 / 2.4)
        out.append((w * k, ln * k, zw + (h - zw) * math.sin(t) ** (2 / 2.25)))
    return out


SHELL = _egg([(56, 104, 1.8), (60.4, 109, 5.5)], MW, ML, 11.0, 36.5)
CORE = _egg([(49, 92.4, 2.6)], 49.5, 93.0, 8.0, 28.0, 7)


def mouse(m, arts):
    """The whole top is the button: a black egg inside a clear one, on a white sliding ring."""
    skin = geo.loft("m_clear", [_oval(*r) for r in SHELL], m["mclear"], False, True)
    geo.shade(skin, math.radians(80))
    lay = pl.layer(skin.data, "art").data
    for lp in skin.data.loops:  # thin on top, dense where the wall stands up; by corner, so no bands
        nz = skin.data.vertices[lp.vertex_index].normal.z
        lay[lp.index].uv = (0.12 + 0.6 * (1 - abs(nz)) ** 1.3, 0.5)
    core = geo.loft("m_black", [_oval(*r) for r in CORE], m["gloss"], False, True)
    geo.shade(core, math.radians(80))
    parts = [core, skin]
    for s in (-1, 1):  # clear grips in the flanks: half discs standing on the base
        o = []
        for r, dx in ((1.0, 0.0), (0.94, 0.7), (0.86, 0.8)):
            pts = [(12.5 * r * math.cos(math.pi * i / 10), 3.2 + 11.5 * r * math.sin(math.pi * i / 10)) for i in range(11)]
            o.append([(s * (MW / 2 - 1.0 + dx - 0.045 * abs(z - 9) ** 1.6 * 0.4), 17 + a, z) for a, z in pts])
        parts.append(glaze(geo.loft("m_grip", o, m["mclear"]), 0.2, 0.6, 14))
    foot = [_oval(46, 92, 0), _oval(46, 92, 2.6), _oval(39, 85, 2.6), _oval(39, 85, 0)]
    parts.append(geo.loft("m_foot", foot, m["k_white"], closed=True))
    parts.append(geo.loft("m_base", [_oval(47, 90.5, 1.4), _oval(48.4, 92, 3.0)], m["k_dark"]))
    parts.append(geo.cylinder("m_lens", 15, 0.9, 1.5, "z", m["k_silver"], (0, 4), 24))
    parts.append(geo.cylinder("m_lens", 9.5, 0.7, 1.0, "z", m["k_label"], (0, 4), 20))
    parts.append(geo.box("m_eye", (5.5, 13, 0.4), (0, 4, 0.4), m["k_dark"], 0.2, 1))
    dn = ((-1, 0, 0), (0, 1, 0))  # read with the cord away from you
    parts += [_mark(m, arts, "pro_white", 8.0, (0, 31.5, 1.3), *dn), _mark(m, arts, "pro_mname", 4.4, (0, 25, 1.3), *dn)]
    parts.append(_mark(m, arts, "pro_marks", 13, (0, -24, 1.3), *dn))
    parts += [_mark(m, arts, "pro_low", 14, (0, -34.2, 1.32), *dn), _mark(m, arts, "pro_top", 14, (0, 35.4, 1.32), *dn)]
    parts.append(_mark(m, arts, "pro_white", 11.5, (0, -11, 28.35), (1, 0, 0), (0, 1, 0)))
    parts.append(geo.cylinder("m_relief", 2.6, ML / 2 - 6, ML / 2 + 1.5, "y", m["k_cord"], (0, 9.5), 10))
    return parts


SWATCH = {"k_white": "#dcdfdf", "k_silver": "#aeb3b5", "k_dark": "#14161a", "k_label": "#b4babd", "k_cord": "#b9bbb0"}


def usb_plug(m):
    """USB A plug, contacts forward at y = 0 looking to -Y, the cord leaving at y = 45. Clear moulding round a white core."""
    nose = geo.box("u_nose", (12.0, 7.0, 4.5), (0, 1.5, -2.25), m["steel"], 0.3, 1)
    core = geo.box("u_core", (11.0, 22.0, 5.0), (0, 17.5, -2.5), m["k_silver"], 0.8, 1)
    s = [(14.6, 8.0, 1.8, 4.6), (15.4, 8.8, 2.2, 5.4), (15.4, 8.8, 2.4, 27), (12, 8, 3, 31), (7.4, 7.0, 3.2, 33)]
    hood = geo.loft("u_hood", [geo.xz(geo.rrect(w, h, r, 2), y) for w, h, r, y in s], m["clear"])
    boot = geo.cylinder("u_boot", 3.0, 30, 45, "y", m["k_cord"], (0, 0), 8)
    return [nose, core, glaze(hood, 0.3, 0.6, 90), boot]
