"""Apple Extended Keyboard II (M3501, 1990) and Apple Desktop Bus Mouse II (M2706, 1992) for any Macintosh with ADB.

`keyboard(m, arts)` -> {"keys", "case"}: x = 0 the middle, y = 0 the front edge, z = 0 the desk. `SOCKETS`: its two bus sockets.
`mouse(m, arts)`: x = 0 the middle, y = 0 the palm end, the lead leaves at `TAIL`. `plug(m, arts)`: ADB plug, facing +y, seated at y = 0.
Artwork: `keytops(path)` for the key atlas (needs arts["keys"]) and `prints(put)`. Materials: case, key, steel, decal, plate and the
plain colours of quadra800_art.SWATCH. Sizes and grades: quadra800/sources.md.
"""

import math

import art
import geo
import keyboard as kb
import ports
from apple_art import apple_mask, command, rainbow
from commodore import plate
from machines.quadra800.marks import din_face, draw_icon, icon, Label, NARROW, NBOLD, pressed, SERIF, sunk_apple, vivid
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

U = kb.U
W, D, FRONT, BACK = 474.0, 195.0, 19.0, 41.0
FLAT = 166.0  # the deck climbs up to here, then runs level
TILT = math.degrees(math.atan((BACK - FRONT) / FLAT))
KX, KY, FY = 19.0 - W / 2, 110.8, 148.2  # left end of the keys; rear edges of the number row and of the function row
NAV, PAD = 313.4 - W / 2, 380.6 - W / 2
INK = (66, 68, 82)
SOCKETS = ((-W / 2 + 5.0, 163.0, 20.0), (W / 2 - 5.0, 163.0, 20.0))
ML, TAIL = 108.0, (0.0, 108.0, 9.0)


# --- keys ----------------------------------------------------------------------------------------


def _apple(d, x, y, s, ink):
    n = round(s)
    m = apple_mask(n)
    from PIL import ImageChops, ImageFilter

    line = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(max(3, round(n * 0.11) | 1))))
    d._image.paste(ink, (round(x), round(y)), line)


def _forward_delete(d, x, y, s, ink):
    w = max(1, round(s * 0.05))
    d.line([(x, y), (x + 0.68 * s, y), (x + s, y + 0.27 * s), (x + 0.68 * s, y + 0.54 * s), (x, y + 0.54 * s), (x, y)], fill=ink, width=w)
    for a, b in ((0.12, 0.42), (0.42, 0.12)):
        d.line([(x + 0.26 * s, y + a * s), (x + 0.5 * s, y + b * s)], fill=ink, width=w)


def _dash_arrow(way):
    """Thin arrow whose tail is broken, as on this keyboard."""

    def f(d, x, y, s, ink):
        c, h, w = s / 2, s / 2, max(1, round(s * 0.075))
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[way]

        def p(a, b=0.0):
            return x + c + dx * a * h - dy * b * h, y + c + dy * a * h + dx * b * h

        d.line([p(-0.05), p(1)], fill=ink, width=w)
        d.line([p(-0.45), p(-0.2)], fill=ink, width=w)
        d.line([p(-0.85), p(-0.6)], fill=ink, width=w)
        d.line([p(0.55, 0.4), p(1), p(0.55, -0.4)], fill=ink, width=w)

    return f


def _power(d, x, y, s, ink):
    d.line([(x + s, y), (x, y + s * 0.5), (x + s, y + s), (x + s, y)], fill=ink, width=max(1, round(s * 0.09)))


def key_list():
    """Every key as keyboard.Key; y runs towards the typist, 0 at the front edge of the case."""
    keys = []

    def one(x, y, w=1.0, h=1.0, items=(), row=2, dish=0.8):
        keys.append(kb.Key(x, -y, w * U, h * U, items, "key", row, dish))

    def ch(c):
        return [("t", 1.1, 12.0, 3.9, c)]

    def two(a, b):
        return [("t", 1.1, 5.0, 3.4, a), ("t", 1.1, 11.4, 3.6, b)]

    def word(s, small=None, x=0.5):
        lines = s.count("\n")
        it = [("t", x, 11.6 - 3.6 * lines, 2.85, s)]
        return it + ([("t", 0.8, 1.9 if small.count("\n") else 2.2, 1.6, small)] if small else [])

    def cmd():
        return [("fn", 1.6, 6.4, 4.6, _apple), ("fn", 13.2, 7.4, 4.0, command)]

    def line(x, y, row, ents):
        for w, it in ents:
            one(x, y, w, 1.0, it, row)
            x += w * U

    nums = [two(a, b) for a, b in zip("~!@#$%^&*()", "`1234567890", strict=True)] + [two("\u2014", "\u2013"), two("+", "=")]
    line(KX, KY, 0, [*((1, n) for n in nums), (2, word("delete"))])
    line(KX, KY - U, 1, [(1.5, word("tab")), *((1, ch(c)) for c in "QWERTYUIOP"), (1, two("{", "[")), (1, two("}", "]")), (1.5, two("|", "\\"))])
    line(KX, KY - 2 * U, 2, [(1.75, word("caps\nlock")), *((1, ch(c)) for c in "ASDFGHJKL"), (1, two(":", ";")), (1, two("\"", "'")), (2.25, word("return"))])
    line(KX, KY - 3 * U, 3, [(2.25, word("shift")), *((1, ch(c)) for c in "ZXCVBNM"), (1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/")), (2.75, word("shift"))])
    y = KY - 4 * U
    line(KX, y, 4, [(1.5, word("control")), (1.25, word("option", "alt")), (1.5, cmd())])
    one(KX + 4.25 * U, y, 6.5, 1.0, (), 5, -0.5)
    line(KX + 10.75 * U, y, 4, [(1.5, cmd()), (1.25, word("option", "alt")), (1.5, word("control"))])
    one(KX, FY, 1, 1, word("esc"), 6)
    for i in range(12):
        one(KX + (2 + i + i // 4 * 0.5) * U, FY, 1, 1, [("t", 0.8, 11.6, 3.3, f"F{i + 1}")], 6)
    for i, s in enumerate(("print\nscreen", "scroll\nlock", "pause")):
        one(NAV + i * U, FY, 1, 1, [("t", 0.8, 11.6, 3.3, f"F{13 + i}"), ("t", 0.8, 1.9, 1.6, s)], 6)
    one(PAD + 3 * U, FY, 1, 1, [("fn", 4.0, 4.0, 3.6, _power)], 6)
    line(NAV, KY, 0, [(1, word("help", "ins", 1.2)), (1, word("home", None, 1.4)), (1, word("page\nup", None, 1.8))])
    line(NAV, KY - U, 1, [(1, [("fn", 1.4, 7.8, 5.2, _forward_delete), ("t", 0.8, 2.2, 1.6, "del")]), (1, word("end", None, 1.8)), (1, word("page\ndown", None, 1.8))])
    one(NAV + U, KY - 3 * U, 1, 1, [("fn", 3.2, 4.0, 5.0, _dash_arrow("u"))], 3)
    for i, w in enumerate("ldr"):
        one(NAV + i * U, y, 1, 1, [("fn", 3.2, 4.4, 5.0, _dash_arrow(w))], 4)
    line(PAD, KY, 0, [(1, word("clear", "num\nlock", 1.2)), *((1, ch(c)) for c in "=/*")])
    for r, s in enumerate(("789\u2013", "456+", "123")):
        line(PAD, KY - (r + 1) * U, r + 1, [(1, ch(c)) for c in s])
    one(PAD, y, 2, 1, ch("0"), 4)
    one(PAD + 2 * U, y, 1, 1, ch("."), 4)
    one(PAD + 3 * U, KY - 3 * U, 1, 2, [("t", 1.0, 30.4, 2.85, "enter")], 3)
    return keys


TOP = (6.4, 4.6)


def keytops(path):
    made = kb.legends(key_list(), path, INK, NARROW, TOP, 7.6, (2048, 1024))
    # the original's letters are between the regular and the bold cut
    from PIL import Image, ImageFilter

    im = Image.open(path).convert("RGB")
    Image.blend(im, im.filter(ImageFilter.MinFilter(3)), 0.55).save(path)
    return made


# --- keyboard ------------------------------------------------------------------------------------


def deck(y):
    return FRONT + (BACK - FRONT) * min(y, FLAT) / FLAT


def lay(ob):
    """From the flat key plane (z = 0, y = 0 at the front edge) onto the sloping deck."""
    return geo.move(ob, (0, 0, FRONT), (TILT, 0, 0))


def crease(ob):
    """Split the deck's face along the line where the slope ends."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    face = max(bm.faces, key=lambda f: f.calc_center_median().z if len(f.verts) > 8 else -1)
    ends = [v for v in face.verts if abs(v.co.y - FLAT) < 0.01]
    bmesh.ops.connect_verts(bm, verts=ends)
    bm.to_mesh(ob.data)
    bm.free()


def shell(m):
    k = m["case"]
    n = 8

    def lp(inset, z, r=6.0):
        pts = [[x, y + D / 2] for x, y in geo.rrect_n(W - 2 * inset, D - 2 * inset, r, 3, n)]
        for s in (-1, 1):  # one point of each side on the line where the slope ends
            flank = [p for p in pts if abs(p[0] - s * (W / 2 - inset)) < 0.01]
            min(flank[1:-1], key=lambda p: abs(p[1] - FLAT))[1] = FLAT
        return [Vector((x, y, z(y) if callable(z) else z)) for x, y in pts]

    top = geo.loft("deck", [lp(2.4, 4.6, 5), lp(1.2, lambda y: 7 + (deck(y) - 12) * 0.3), lp(0.2, lambda y: deck(y) - 5.0), lp(0.0, lambda y: deck(y) - 2.6), lp(0.8, lambda y: deck(y) - 0.7), lp(2.6, deck)], k)
    crease(top)
    keys = key_list()

    def group(f):
        return lay(kb.well([q for q in keys if f(q)], -9.0, 6.0, 0.7, 1.0))

    y = KY - 4 * U
    fs = [lambda q: q.x < NAV - 5 and -q.y < KY + 1, lambda q: -q.y > KY + 1 and abs(q.x - KX) < 1]
    fs += [lambda q, i=i: -q.y > KY + 1 and abs(q.x - (KX + (2 + i * 4.5 + 1.5) * U)) < 1.6 * U for i in range(3)]
    fs += [lambda q: -q.y > KY + 1 and NAV - 1 < q.x < NAV + 2.5 * U, lambda q: -q.y > KY + 1 and q.x > PAD]
    fs += [lambda q: NAV - 1 < q.x < NAV + 2.5 * U and KY - U - 1 < -q.y < KY + 1, lambda q: q.x > PAD - 1 and -q.y < KY + 1]
    fs += [lambda q: NAV - 1 < q.x < NAV + 2.5 * U and -q.y < y + 1]
    geo.cut(top, [group(f) for f in fs], m["gap"])
    up = lambda q: abs(q.x - NAV - U) < 1 and abs(-q.y - KY + 3 * U) < 1  # noqa: E731
    geo.cut(top, [group(up)], m["gap"])
    for s, (sx, sy, sz) in zip((-1, 1), SOCKETS, strict=True):
        pit = geo.prism("c", geo.rrect(14.2, 14.2, 5.6, 4, sy, sz), "x", *sorted((sx, sx + s * 30)), None)
        geo.cut(top, [pit], k)
    base = geo.loft("kbbase", [lp(9, 1.2, 4), lp(8, 2.0, 5), lp(8, 5.0, 5)], k)
    return [top, base]


def keyboard(m, arts):
    keys = key_list()
    kb.assign(keys, arts["keys"])
    sculpt = {0: (1.6, 7), 1: (0.6, 3), 2: (0.0, -1), 3: (0.2, -5), 4: (0.4, -7), 5: (0.2, -7), 6: (1.8, 8)}
    caps = kb.caps("caps", keys, {"key": m["key"]}, arts["keys"]["white"], TOP, 9.2, 0.9, sculpt, 1.5, True, 1, False, True)
    lay(caps)
    k, case = m["case"], shell(m)
    y = FY - 3.4
    for i, w in enumerate(("num", "caps", "scroll")):
        x = PAD + (0.12 + i) * U + 2.4
        case.append(lay(geo.box("lamp" + w, (7.4, 1.6, 0.3), (x, y, -0.1), m["gap"], 0)))
        case.append(lay(mark(m, arts, "k_" + w, 7.4, (x, y - 8.4, 0.08), (1, 0, 0), (0, 1, 0))))
    case.append(mark(m, arts, "k_apple", 9.0, (32 - W / 2, 177.6, BACK + 0.08), (1, 0, 0), (0, 1, 0)))
    for x in (KX - 5.2, PAD + 4 * U + 5.2):  # small round marks beside esc and the power key
        case.append(lay(geo.cylinder("pip", 1.1, -0.1, 0.25, "z", k, (x, FY - 3.0), 10)))
    for i, w in enumerate(("undo", "cut", "copy", "paste")):
        case.append(lay(mark(m, arts, "k_" + w, 3.0, (KX + (2.36 + i) * U, FY - U - 3.6, 0.08), (1, 0, 0), (0, 1, 0))))
    case.append(plate(m, arts, "k_label", 104, 52, (18, 104, 1.14), (-1, 0, 0), (0, 1, 0)))
    for yy, w in ((14, 420), (182, 90)):
        for x in (0,) if yy == 14 else (-160, 160):
            case.append(geo.box("pad", (w, 5, 1.4), (x, yy, 0), m["foot"], 0.5, 1))
    m2 = {**m, "print": m["plate"]}
    for s, (x, yy, z) in zip((-1, 1), SOCKETS, strict=True):
        for o in ports.minidin(m2, arts, 0, 0, 0, "k_din", 4.75, 0.8):
            case.append(geo.move(o, (x + s * 1.2, yy, z), (0, 0, -90 * s)))
    return {"keys": [caps], "case": case}


def far_keyboard(m):
    def lp(y, z0, z1):
        return [Vector((-W / 2, y, z0)), Vector((W / 2, y, z0)), Vector((W / 2, y, z1)), Vector((-W / 2, y, z1))]

    k = m["case"]  # esc and the power key stay flat: a box over the bare deck between them would show the well's shadow
    out = [geo.loft("f", [lp(0, 3, FRONT), lp(FLAT, 3, BACK), lp(D, 3, BACK)], k)]
    for x0, x1, y0, y1 in ((KX, KX + 15 * U, KY - 5 * U, KY), (PAD, PAD + 4 * U, KY - 5 * U, KY), (NAV, NAV + 3 * U, KY - 2 * U, KY), (KX + 2 * U, KX + 15 * U, FY - U, FY), (NAV, NAV + 3 * U, FY - U, FY)):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        out.append(lay(geo.loft("f", [geo.xy(pts, 0), geo.xy(pts, 9)], k, False, True)))
    return out


# --- mouse ---------------------------------------------------------------------------------------

# half the width: a round palm end, straight flanks, rounded front corners
STATIONS = [(36 * (1 - math.cos(math.radians(t))), 31.4 * math.sin(math.radians(t)) ** 0.86) for t in (4, 10, 17, 25, 34, 44, 55, 67, 80)]
STATIONS += [(42, 31.3), (54, 30.6), (66, 29.0), (78, 26.8), (90, 24.0), (99, 21.7), (103.6, 20.3), (106.2, 18.7), (107.5, 16.6), (108.0, 14.0)]
CREST = [(0, 11.6), (1.4, 15.0), (4, 18.5), (10, 23.0), (20, 28.0), (34, 31.6), (46, 32.0), (60, 30.4), (76, 26.8), (92, 22.0), (104, 18.0), (107, 16.2), (108, 14.0)]
EDGE = 10.5  # height of the seam between the two halves


def _at(table, y):
    for (a, p), (b, q) in zip(table, table[1:], strict=False):
        if y <= b:
            t = (y - a) / (b - a)
            return p + (q - p) * max(0.0, t)
    return table[-1][1]


def hump(x, y):
    """Height of the mouse's upper shell."""
    u = min(1.0, abs(x) / _at(STATIONS, y))
    return EDGE + (_at(CREST, y) - EDGE) * (1 - u**2.5) ** (1 / 2.1)


def mouse(m, arts):
    k = m["case"]
    us = [math.sin(math.pi / 2 * (i / 8 - 1)) for i in range(17)]
    top = []
    for y, hw in STATIONS:
        arc = [Vector((-hw * u, y, hump(hw * u, y))) for u in us]
        top.append([Vector((hw, y, EDGE)), *arc[1:-1], Vector((-hw, y, EDGE))])
    rim = [(hw, y) for y, hw in STATIONS] + [(-hw, y) for y, hw in reversed(STATIONS)]
    n = len(rim)

    def ring(inset, z):  # the outline drawn in evenly all round, so that the edge under the palm is one smooth curve
        out = []
        for i, (x, y) in enumerate(rim):
            (ax, ay), (bx, by) = rim[i - 1], rim[(i + 1) % n]
            d = math.hypot(bx - ax, by - ay)
            out.append(Vector((x - inset * (by - ay) / d, y + inset * (bx - ax) / d, z)))
        return out

    p = [geo.loft("mtop", top, k), geo.loft("mlow", [ring(0, EDGE), ring(0.4, 6.0), ring(1.4, 2.4), ring(3.0, 1.0)], k, False, True)]
    for o in p:
        geo.shade(o, math.radians(50))

    def seam(u, v):
        x = u * 55.4
        y = 76.5 - 5.6 * (2 * u) ** 2 + v * 0.8
        x = max(-_at(STATIONS, y) + 0.02, min(_at(STATIONS, y) - 0.02, x))
        return (x, y, hump(x, y) + 0.09)

    p.append(geo.wrap_decal("mseam", seam, m["plate"], arts["k_dark"][0], 22, 1))
    a = 9.2
    p.append(geo.wrap_decal("d_mapple", lambda u, v: (-u * a, 22.5 - v * a, hump(u * a, 22.5 - v * a) + 0.1), m["decal"], arts["k_mapple"][0], 3, 3))
    p.append(geo.cylinder("ball", 9.5, 0.7, 0.9, "z", m["ball"], (0, 68), 20))
    p.append(geo.loft("ring", [geo.xy(ports.circle(r, 24, 0, 68), z) for r, z in ((22, 0.95), (22, 0.6), (21.4, 0.6), (21.4, 0.95))], k, False, False))
    p.append(plate(m, arts, "k_mlabel", 46, 24, (0, 33.6, 0.94), (-1, 0, 0), (0, 1, 0)))
    p.append(geo.box("pad", (31, 6, 0.9), (0, 97, 0.1), m["pad"], 0.4, 1))
    ends = [math.radians(206 + 128 * i / 12) for i in range(13)]  # the rear pad is a crescent along the palm end
    pad = [(26.6 * math.cos(t), 31 + 26.6 * math.sin(t)) for t in ends] + [(20.8 * math.cos(t), 31 + 20.8 * math.sin(t)) for t in reversed(ends)]
    p.append(geo.prism("pad", pad, "z", 0.1, 1.0, m["pad"]))
    p.append(geo.loft("mrelief", [geo.xz(ports.circle(r, 12, 0, 9), y) for r, y in ((4.3, 106), (4.3, 109.6), (3.2, 109.8), (3.2, 111.2), (3.8, 111.4), (3.8, 113.6), (2.9, 113.8), (2.9, 115.2), (3.3, 115.4), (3.0, 118.4))], m["cable"]))
    return p


def far_mouse(m):
    loops = [[Vector((-_at(STATIONS, y), y, 1)), Vector((_at(STATIONS, y), y, 1)), Vector((_at(STATIONS, y), y, 11)), Vector((0, y, _at(CREST, y))), Vector((-_at(STATIONS, y), y, 11))] for y in (0.5, 8, 30, 60, 90, 107.5)]
    return [geo.loft("f", loops, m["case"])]


# --- plug ----------------------------------------------------------------------------------------


def plug(m, arts, mat="cable"):
    """ADB plug seated at y = 0, cord leaving along +y; returns (parts, y where the cord starts). Its marked side looks up."""
    k = m[mat]

    def lp(w, h, r, y):
        return geo.xz(geo.rrect(w, h, r, 3), y)

    body = geo.loft("plug", [lp(10.2, 10.2, 5.0, 0.6), lp(10.2, 10.2, 5.0, 4.6), lp(11.8, 10.4, 2.2, 6.4), lp(11.8, 10.4, 2.0, 25.5), lp(9.0, 8.2, 2.4, 28.0), lp(7.4, 7.4, 3.6, 28.2), lp(6.4, 6.4, 3.1, 34.0)], k)
    geo.cut(body, [geo.box("c", (7.2, 0.9, 2), (0, 9.4 + i * 1.9, 4.5), None, 0) for i in range(4)], m["cord"])
    tip = geo.cylinder("plugtip", 4.4, -2.4, 0.8, "y", m["steel"], (0, 0), 10)
    return [body, tip, mark(m, arts, "k_plug", 7.6, (0, 21, 5.26), (0, -1, 0), (1, 0, 0))], 33.6


# --- prints --------------------------------------------------------------------------------------


def _keyboard_label():
    a = Label(104, 52, 5, (222, 221, 214))
    a.apple(8.6, 5.4, 4.8)
    a.text(16.4, 10.4, "Apple\u00ae Extended Keyboard II", 3.6, 50, SERIF)
    a.lines(16.4, 17.6, 2.7, 1.55, (("Apple Computer, Inc.", 16.4), ("Cupertino, CA 95014", 16)), SERIF)
    a.text(16.4, 33.4, "Family Number: M3501", 1.6, 20)
    a.rule(43.6, 15, 43.6, 48)
    a.box(45, 15, 65, 20.6)
    a.lines(45.8, 17.4, 2.5, 1.6, (("FCC I.D. BCGM3501", 17), ("Made in U.S.A.", 13)), NBOLD)
    a.lines(45, 23.4, 2.15, 1.5, (("Certified to comply with the", 22), ("limits for a Class B computing", 23.4), ("device pursuant to Subpart J", 22.6), ("of Part 15 of FCC rules. See", 22), ("instruction if interference to", 22), ("radio reception is suspected.", 23)))
    a.rule(71, 15, 71, 48)
    a.round_mark(76, 17.6, 2.6, "SA", 2.2)
    a.ru(84, 19.6, 4.4)
    a.lines(72.6, 36.4, 2.15, 1.5, (("\u00a91990 Apple Computer, Inc.", 24), ("Apple and the Apple logo are", 24), ("registered trademarks of", 20), ("Apple Computer, Inc.", 17.4)))
    return a.done()


def _mouse_label():
    a = Label(46, 24, 9, (226, 226, 228))
    a.apple(2.4, 1.6, 3.4)
    a.text(7, 5.2, "Apple Desktop Bus Mouse II", 2.3, 35, SERIF)
    a.box(6.6, 7, 23, 9.8)
    a.text(7.4, 9.1, "FCC ID: BCGM2706", 1.5, 14.6, NBOLD)
    a.text(25, 8.6, "Family No. M2706", 1.3, 13)
    a.triangle(9.6, 14.6, 4.4, False)
    a.text(5.4, 18.6, "T\u00dcV Rheinland", 0.95, 8.4)
    a.round_mark(18, 17, 2.1, "SA", 1.8)
    a.ru(25, 19, 3.6)
    return a.done()


def _lamp_word(w):
    im = art.Image.new("RGBA", (230, 190), (*INK, 0))
    f = art.font(NARROW, 98)
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate((w, "lock")):
        d.text((4, 76 + i * 92), s, font=f, fill=(*INK, 255), anchor="ls")
    return im


def prints(put):
    put("k_apple", vivid(rainbow(230)))
    for w in ("num", "caps", "scroll"):
        put("k_" + w, _lamp_word(w))
    for w in ("undo", "cut", "copy", "paste"):
        t = art.Image.new("RGBA", (200, 76), (*INK, 0))
        art.ImageDraw.Draw(t).text((4, 54), w, font=art.font(NARROW, 56), fill=(*INK, 255), anchor="ls")
        put("k_" + w, t)
    put("k_label", _keyboard_label())
    put("k_mlabel", _mouse_label())
    put("k_mapple", sunk_apple(8.0, 18))
    put("k_dark", art.Image.new("RGBA", (16, 16), (92, 90, 84, 255)))
    put("k_din", din_face(4))

    def frame(d, q):
        d.rectangle([v * q for v in (0.4, 0.4, 9.2, 7.2)], outline=255, width=round(0.4 * q))
        draw_icon(d, q, "adb", 5.4, 0.55, 2.1, 1.1)

    put("k_plug", pressed(frame, 9.6, 7.6, 18))


__all__ = ["far_keyboard", "far_mouse", "icon", "keyboard", "keytops", "mouse", "plug", "prints"]
