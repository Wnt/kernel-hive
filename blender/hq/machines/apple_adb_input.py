"""Apple Keyboard A9M0330 and Apple Desktop Bus Mouse A9M0331, for any Mac or Apple IIGS.

`keyboard(m, arts)`: x = 0 the middle, y = 0 the front edge, z = 0 the desk; returns {"keys": [...], "case": [...]}.
`mouse(m, arts)`: x = 0 the middle, y = 0 the palm end, the lead leaves at y = 98.
`PORT`: the keyboard's two bus sockets; `coil` a coiled lead. Artwork: `prints(put)` and `keytops(path)`.
Materials used: case, key, decal, plate, steel and the plain colours of iigs_art.SWATCH. Sources and grades: iigs.sources.md.
"""

import math

import art
import geo
from commodore import plate
from machines import iigs_rear as ports
from machines import iigs_art as ia
from machines.iigs_rear import mini_din
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

U = 19.05
W, D, LEDGE, THICK = 380.0, 103.0, 124.0, 21.0
TILT, LIFT = 5.6, 2.5
SAG = 2.0  # the whole slab is bowed: this much lower half way between front and rear
STEP = -math.atan2(2.0, 21.0)  # slope of the ledge behind the keys, in the flat frame: level on the desk
KX, KY = -9.75 * U, 4.0  # lower left corner of the key block
SKIRT, TOP = 18.6, 24.4  # heights of the caps' flat skirt and of the raised tops
FOOT = 2.35  # the raised block stands this far inside the pitch
INK = (88, 86, 90)
RET = "return"


def key_list():
    """x, y (lower left, mm), w, h, legend. None = a blank filler plate."""
    out = []

    def add(x, r, ents):
        for w, top in ents:
            out.append({"x": KX + x * U, "y": KY + (4 - r) * U, "w": w * U, "h": U, "top": top})
            x += w

    num = ["!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "\u2014\n\u2013", "+\n="]
    add(0, 0, [(1, "esc"), *((1, c) for c in num), (1.5, "delete")])
    add(0, 1, [(1.5, "tab"), *((1, c) for c in "QWERTYUIOP"), (1, "{\n["), (1, "}\n]")])
    add(0, 2, [(1.75, "control"), *((1, c) for c in "ASDFGHJKL"), (1, ":\n;"), (1, "\"\n'"), (1.75, RET)])
    out[-1]["h"] = 2 * U
    add(0, 3, [(2.25, "shift"), *((1, c) for c in "ZXCVBNM"), (1, "<\n,"), (1, ">\n."), (1, "?\n/"), (2.25, "shift")])
    add(0, 4, [(1, "caps\nlock"), (1, "option"), (1.75, "cmd"), (1, "~\n`"), (4.75, ""), (1, "|\n\\"), (1, "left"), (1, "right"), (1, "down"), (1, "up")])
    for r in range(5):
        add(14.5, r, [(1, None)])
    for r, s in enumerate((("clear", "=", "/", "*"), "789+", "456\u2013", "123")):
        add(15.5, r, [(1, c) for c in s])
    add(15.5, 4, [(2, "0"), (1, "."), (1, "enter")])
    out[-1]["h"] = 2 * U
    return out


# --- artwork ------------------------------------------------------------------------------------

PPM = 9.0


def _word(d, x, y, s, h, q, squeeze=0.8):
    """Slanted narrow lettering, baseline y, capitals h mm high."""
    if s == "/":
        d.line([(x * q, y * q), ((x + 0.36 * h) * q, (y - h) * q)], fill=INK, width=round(0.42 * q))
        return
    f = art.font(ia.NARROW, h / 0.72 * q)
    x0, y0, x1, y1 = f.getbbox(s, anchor="ls")
    im = art.Image.new("L", (max(1, x1 - x0 + 2), max(1, y1 - y0 + 2)), 0)
    art.ImageDraw.Draw(im).text((1 - x0, 1 - y0), s, font=f, fill=255, anchor="ls")
    im = im.resize((max(1, round(im.width * squeeze)), im.height), art.Image.LANCZOS)
    d._image.paste(INK, (round(x * q), round(y * q + y0)), im)


def _glyph(d, x, bottom, s, h, q, squeeze=0.92):
    """One slanted sign scaled to stand h mm high on `bottom`: brackets and stops, which fonts set at odd heights."""
    if s in "<>":
        a, b = (x, x + 3.1) if s == ">" else (x + 3.1, x)
        lean = 0.2 * h
        d.line([(a + lean) * q, (bottom - h) * q, (b + lean / 2) * q, (bottom - h / 2) * q, a * q, bottom * q], fill=INK, width=round(0.42 * q), joint="curve")
        return
    if s in "\"'`":  # plain strokes
        lean = -0.6 if s == "`" else 0.2 * h
        for u in (0.3, 1.45) if s == '"' else (0.8 if s == "`" else 0.3,):
            d.line([((x + u + lean) * q, (bottom - h) * q), ((x + u) * q, bottom * q)], fill=INK, width=round(0.44 * q))
        return
    f = art.font(ia.NARROW, 12 * q)

    def draw(st):
        im = art.Image.new("L", (round(20 * q), round(20 * q)), 0)
        art.ImageDraw.Draw(im).text((4 * q, 14 * q), s, font=f, fill=255, anchor="ls", stroke_width=st)
        return im.crop(im.getbbox())

    im = draw(0)
    st = round(max(0.0, (0.44 if s in "{}[]" else 0.5) * im.height / (h * q) - 0.85) / 2 * q)  # one weight of line for all signs
    im = draw(st)
    k = h * q / im.height
    im = im.resize((max(1, round(im.width * k * squeeze)), round(h * q)), art.Image.LANCZOS)
    d._image.paste(INK, (round(x * q), round((bottom - h) * q)), im)


def _star(d, cx, cy, r, q):
    for t in (90, 30, 150):
        a, b = r * math.cos(math.radians(t)) + (0.18 * r if t == 90 else 0), r * math.sin(math.radians(t))
        d.line([((cx - a) * q, (cy + b) * q), ((cx + a) * q, (cy - b) * q)], fill=INK, width=round(0.4 * q))


# upper and lower sign: height, and how far its foot lies below the line of the upper or lower row
SIGNS = {"{": (4.7, 0), "[": (4.7, 0), "}": (4.7, 0), "]": (4.7, 0), ":": (2.8, 0), ";": (3.6, 0.8), "\"": (2.6, -2.1), "'": (2.4, -2.1), "~": (1.2, -3.4), "`": (2.0, -2.4),
         "<": (3.8, -0.6), ">": (3.8, -0.6), ",": (1.7, 0.7), ".": (0.75, 0)}


def _arrow(d, x, y, s, way, q):
    """Open arrow head on a broken tail, in an s mm box with its corner at x, y."""
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[way]
    cx, cy, w = x + s / 2, y + s / 2, max(1, round(0.36 * q))

    def p(a, b):  # along, across
        return ((cx + dx * a - dy * b) * q, (cy + dy * a + dx * b) * q)

    for a, b in ((-0.5, -0.3), (-0.17, 0.02), (0.14, 0.48)):
        d.line([p(a * s, 0), p(b * s, 0)], fill=INK, width=w)
    d.line([p(0.18 * s, -0.24 * s), p(0.5 * s, 0), p(0.18 * s, 0.24 * s)], fill=INK, width=w, joint="curve")


def keytop(k):
    """The raised block of one cap, seen from above."""
    ss = 3
    q, t = PPM * ss, k["top"]
    w, h = k["w"] - 2 * FOOT, k["h"] - 2 * FOOT
    im = art.Image.new("RGB", (round(w * q), round(h * q)), (255, 255, 255))
    d = art.ImageDraw.Draw(im)
    base = h - 1.75
    if t in ("left", "right", "up", "down"):
        _arrow(d, 2.6, base - 5.2, 5.4, t, q)
    elif t == "cmd":
        from apple_art import apple_mask
        from PIL import ImageChops, ImageFilter

        a = apple_mask(round(5.8 * q))
        e = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(round(0.4 * q) | 1)))
        im.paste(INK, (round(2.8 * q), round((base - 5.0) * q)), e)
        x, y, z = w - 8.0, base - 4.6, 4.6  # looped square
        lo, hi, r = z * 0.34, z * 0.66, z * 0.16
        ln = round(0.4 * q)
        for cx, cy in ((lo - r, lo - r), (hi + r, lo - r), (lo - r, hi + r), (hi + r, hi + r)):
            d.ellipse([v * q for v in (x + cx - r - 0.2, y + cy - r - 0.2, x + cx + r + 0.2, y + cy + r + 0.2)], outline=INK, width=ln)
        for v in (lo, hi):
            d.line([(x + v) * q, (y + lo - r) * q, (x + v) * q, (y + hi + r) * q], fill=INK, width=ln)
            d.line([(x + lo - r) * q, (y + v) * q, (x + hi + r) * q, (y + v) * q], fill=INK, width=ln)
    elif "\n" in t and t[0] != "c":
        a, b = t.split("\n")
        if a in SIGNS:
            _glyph(d, 2.6, base - 5.0 + SIGNS[a][1], a, SIGNS[a][0], q)
            _glyph(d, 2.6, base + 0.2 + SIGNS[b][1], b, SIGNS[b][0], q)
            return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)
        if a == "|":
            for u, v in (((3.4, -9.4), (2.9, -5.3)), ((2.5, -4.1), (4.4, 0.2))):
                d.line([(u[0] * q, (base + u[1]) * q), (v[0] * q, (base + v[1]) * q)], fill=INK, width=round(0.42 * q))
            return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)
        if a == "*":
            _star(d, 4.1, base - 7.0, 1.75, q)
            a = ""
        tall = 4.0 if b.isdigit() or b.isalpha() else 4.2
        if a:
            _word(d, 2.5, base - 5.1, a, tall, q)
        _word(d, 2.5, base, b, tall, q)
    elif t == "*":
        _star(d, 4.6, base - 2.2, 2.0, q)
    elif len(t) == 1:
        _word(d, 2.5, base, t, 4.7 if t.isalpha() else 4.4, q)
    else:
        for i, s in enumerate(reversed(t.split("\n"))):
            _word(d, 2.1 if k["w"] < 1.3 * U else 2.4, base - i * 4.8, s, 3.75, q, 0.77)
    if t in ("D", "K", "5"):  # the finger marks print as a soft dash
        d.line([(w * 0.62 * q, (h / 2 + 0.6) * q), ((w * 0.62 + 1.5) * q, (h / 2 + 0.6) * q)], fill=(214, 212, 206), width=round(0.5 * q))
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def keytops(path, size=(2048, 1024)):
    at = art.Atlas(*size, bg=(255, 255, 255, 255), pad=3)
    r = at.add(art.Image.new("RGB", (12, 12), (255, 255, 255)))
    mid = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    keys = key_list()
    rects = [mid] * len(keys)
    for i in sorted((i for i, k in enumerate(keys) if k["top"]), key=lambda i: -keys[i]["h"]):  # tall caps on the first shelf
        rects[i] = at.add(keytop(keys[i]))
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


def label_keyboard():
    a = ia.Label(60, 20, 12, (196, 194, 188))
    a.apple(2, 2.2, 7)
    a.text(10, 4.4, "Apple\u00ae Desktop Bus\u2122 Keyboard", 1.8, 33, ia.SERIF)
    a.text(10, 8.6, "Model No: A9M0330", 1.4, 16, ia.NARROW)
    a.text(10, 11.6, "Serial No:", 1.4, 7.4, ia.NARROW)
    a.box(9.6, 13, 34, 18.4)
    a.text(10.4, 15.4, "FCC I.D.: BCG47FA9M0330", 1.4, 22.8, ia.NBOLD)
    a.text(10.4, 17.7, "MADE IN TAIWAN", 1.4, 14, ia.NBOLD)
    for i, s in enumerate(("Certified to comply with the limits for a", "Class B computing device pursuant to", "Subpart J of Part 15 of FCC Rules. See",
                           "instructions if interference to radio", "reception is suspected.", "Apple and the Apple logo are registered", "trademarks of Apple Computer, Inc.")):  # fmt: skip
        a.text(36, 7 + i * 1.8, s, 1.0, None, ia.NARROW)
    a.text(1.8, 18, "825-1303-A", 1.0, 6, ia.NARROW)
    return a.done()


def label_mouse():
    a = ia.Label(37, 14.2, 16, (212, 205, 190), (104, 106, 122))
    a.apple(1.2, 1.6, 6.4)
    a.text(8.6, 3.6, "Apple Computer, Inc.", 1.7, 20, "Nimbus Roman:bold")
    a.text(8.6, 6.0, "Model No: A9M0331", 1.4, 15.4, ia.NBOLD)
    a.text(8.6, 8.2, "Serial No:", 1.4, 8, ia.NBOLD)
    a.box(8.3, 9, 34.4, 11.4)
    a.text(9, 10.9, "FCC ID: BCG5K5A9M0331", 1.4, 24.6, ia.NBOLD)
    a.text(8.6, 13.4, "MADE IN USA", 1.4, 11.4, ia.NBOLD)
    a.text(27.4, 13.4, "825-1280-B", 1.1, 7, ia.NBOLD)
    im = a.done().convert("RGBA")
    m = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.3 * a.k, fill=255)
    im.putalpha(m)
    return im


def plug_mark():
    """Bus mark in its square, on the plug: lies along the plug's length."""
    from machines.iigs_art import pressed

    def draw(d, q):
        w = max(1, round(0.3 * q))
        d.rectangle([v * q for v in (0.6, 0.6, 7.8, 7.8)], outline=255, width=w)

        def sink(kind):
            ln, bx, el, pg = ia.pen(d, q, 5.0, 0.42)

            def shifted(*pts, ink=255):
                ln(*[(x + 0.22, y + 0.2) for x, y in pts], ink=ink)

            ia.draw_icon(kind, shifted, bx, el, pg)

        sink("adb")

    return pressed(draw, 8.4, 8.4, 20)


def prints(put):
    put("kbd_label", label_keyboard())
    put("mouse_label", label_mouse())
    put("plug_adb", plug_mark())
    put("kbd_tri", ia.icon("tri", 5.0, 0.32))
    put("mouse_apple", ia.sunk_apple(11, 18))


def offset(pts, dist):
    """Closed polygon with edge i (point i to i+1) moved inwards by dist[i]; the points run clockwise."""
    n, lines, out = len(pts), [], []
    for i, p in enumerate(pts):
        a, b = Vector(p), Vector(pts[(i + 1) % n])
        e = (b - a).normalized()
        nrm = Vector((e.y, -e.x))
        lines.append((a + nrm * dist[i], e, nrm))
    for i in range(n):
        (p, e, m), (q, f, k) = lines[i - 1], lines[i]
        det = e.x * f.y - e.y * f.x
        if abs(det) < 0.02:
            v = Vector(pts[i]) + (m * dist[i - 1] + k * dist[i]) / 2
        else:
            v = p + e * (((q.x - p.x) * f.y - (q.y - p.y) * f.x) / det)
        out.append((v.x, v.y))
    return out


def fillet(p, r, n=2):
    out = []
    for i, q in enumerate(p):
        q = Vector(q)
        a, b = (Vector(p[i - 1]) - q).normalized(), (Vector(p[(i + 1) % len(p)]) - q).normalized()
        s, e = q + a * r, q + b * r
        for j in range(n + 1):
            t = j / n
            out.append((s * (1 - t) ** 2 + q * 2 * t * (1 - t) + e * t * t)[:])
    return out


# --- keyboard -------------------------------------------------------------------------------------


def lay(ob):
    """From the flat case (z = 0 its underside) to its slope on the desk."""
    ob.data.transform(Matrix.Translation(Vector((0, 0, LIFT))) @ Matrix.Rotation(math.radians(TILT), 4, "X"))
    return ob


def bow(ob, low=False):
    """Bend a part of the flat case to the hollow line of the real one; `low` also deepens its sole to the rear."""
    for v in ob.data.vertices:
        y = min(max(v.co.y, 0), D)
        if low and v.co.z < 5:
            v.co.z -= 1 + 4 * y / D
        v.co.z -= SAG * (1 - ((y - D / 2) / (D / 2)) ** 2)
    ob.data.update()
    return ob


def shelf(y):
    """Height of the ledge behind the keys, flat frame."""
    return 11.2 + (y - D) * math.tan(STEP)


def slope(x, y, z):
    a = math.radians(TILT)
    return (x, y * math.cos(a) - z * math.sin(a), LIFT + y * math.sin(a) + z * math.cos(a))


PORT = [(s * 139.8, 113.3, 3.2) for s in (-1, 1)]  # flat frame: left end, right end


def caps(m, arts):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("art")
    white = arts["keys"]["white"]
    for k, rect in zip(key_list(), arts["keys"]["rects"], strict=True):
        if k["top"] is None:
            continue
        x0, x1, y0, y1 = k["x"], k["x"] + k["w"], k["y"], k["y"] + k["h"]
        foot = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        if k["top"] == RET:  # narrow above, wide below
            foot = [(x0, y0), (x0, y0 + U), (x0 + 0.75 * U, y0 + U), (x0 + 0.75 * U, y1), (x1, y1), (x1, y0)]
        rings = []
        for d, r, z in ((0.45, 0.6, SKIRT - 5.5), (0.45, 0.6, SKIRT), (2.45, 2.4, SKIRT + 0.05), (2.95, 2.4, TOP - 1.0), (3.6, 2.1, TOP - 0.15)):
            rings.append([bm.verts.new((px, py, z)) for px, py in fillet(offset(foot, [d] * len(foot)), r)])
        n = len(rings[0])
        u0, v0, u1, v1 = rect
        a0, b0, tw, th = x0 + FOOT, y0 + FOOT, k["w"] - 2 * FOOT, k["h"] - 2 * FOOT

        def put(f, top, u0=u0, v0=v0, u1=u1, v1=v1, a0=a0, b0=b0, tw=tw, th=th):
            f.smooth = True
            for lp in f.loops:
                c = lp.vert.co
                lp[uv].uv = (u0 + (u1 - u0) * min(max((c.x - a0) / tw, 0), 1), v0 + (v1 - v0) * min(max((c.y - b0) / th, 0), 1)) if top else white[:2]

        for i, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
            for j in range(n):
                g = (j + 1) % n
                put(bm.faces.new((a[j], b[j], b[g], a[g])), i >= 2)
        put(bm.faces.new(list(reversed(rings[-1]))), True)
    me = bpy.data.meshes.new("caps")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(40))
    return ob


def keyboard(m, arts):
    k, p = m["case"], []
    cy = D / 2

    def bowed(w, d, r, seg, cx, cy, n=3):  # rounded rectangle, its two sides cut in n
        q, out = geo.rrect(w, d, r, seg, cx, cy), []
        for i, a in enumerate(q):
            e = q[(i + 1) % len(q)]
            out.append(a)
            if abs(a[0] - e[0]) < 1e-6 and abs(a[1] - e[1]) > d / 2:
                out += [(a[0], a[1] + (e[1] - a[1]) * j / n) for j in range(1, n)]
        return out

    def lp(i, z, r=5.0):
        return geo.xy(bowed(W - 2 * i, D - 2 * i, max(0.6, r - i * 0.7), 3, 0, cy), z)

    p.append(bow(geo.loft("low", [lp(3.2, 0), lp(1.0, 0.7), lp(0, 2.8), lp(0, 13.2), lp(0.5, 13.6)], k), True))
    p.append(bow(geo.loft("seam", [lp(1.4, 13.3), lp(1.4, 14.5)], m["void"], False, False)))
    top = geo.loft("rim", [lp(0.5, 14.0), lp(0, 14.4), *[lp(i, THICK - v) for i, v in reversed(geo.edge_arc(2.0, 3))]], k)
    wx, wy = KX + 9.75 * U, KY + 2.5 * U
    geo.cut(top, [geo.prism("well", bowed(19.5 * U + 0.8, 5 * U + 0.8, 1.6, 2, wx, wy), "z", 12.6, 40, None)], k)
    for x in (-148, 148):  # moulding joints in the rear rim
        geo.cut(top, [geo.box("j", (0.35, 6, 12), (x, D, 15), None, 0)], m["groove"])
    p.append(bow(top))
    geo.shade(top, math.radians(28))
    ys = [KY + 5 * U * i / 4 for i in range(5)]
    hollow = [SAG * (1 - ((y - D / 2) / (D / 2)) ** 2) for y in ys]
    p.append(geo.prism("wellfloor", [*((y, 14.3 - h) for y, h in zip(ys, hollow, strict=True)), *((y, 13.9 - h) for y, h in reversed(list(zip(ys, hollow, strict=True))))], "x", KX, KX + 19.5 * U, m["black"]))
    p.append(geo.box("rimback", (295.8, 0.8, 9), (0, D - 0.2, 8.6), k, 0))  # between the joints the upper shell runs down to the ledge
    # one body under and behind the keys: ledge with power key, badge and a bus socket at each end, running out to nothing at the front
    x = 140.0
    foot = [(16, 0), (16, -2.6), (118.6, -12.2), (122.2, -10.6), (LEDGE, -7.2), (LEDGE, shelf(LEDGE) - 1.4), (LEDGE - 0.5, shelf(LEDGE) - 0.4), (LEDGE - 1.6, shelf(LEDGE - 1.6)), (101.6, shelf(101.6)), (101.6, 0)]
    ledge = geo.prism("ledge", foot, "x", -x, x, k)
    for s in (-1, 1):  # flat-topped recess with the socket in it
        py, pz = PORT[0][1:]
        u = [(py + 6.7 * math.cos(math.radians(t)), pz + 6.7 * math.sin(math.radians(t))) for t in range(-180, 1, 18)] + [(py + 6.7, pz + 5.2), (py + 5.6, pz + 6.1), (py - 5.6, pz + 6.1), (py - 6.7, pz + 5.2)]
        geo.cut(ledge, [geo.prism("h", u, "x", *sorted((s * (x - 0.9), s * (x + 5))), None)], k)
        geo.cut(ledge, [geo.cylinder("h", 6.1, *sorted((s * (x - 7), s * (x + 5))), "x", None, (py, pz), 18)], m["void"])
    px, cy = -x + 68.6, 113.4
    geo.cut(ledge, [geo.prism("h", geo.rrect(38.0, 16.2, 1.0, 2, px, cy), "z", 5, 40, None)], m["void"])
    geo.shade(ledge, math.radians(28))
    p.append(ledge)
    for s in (-1, 1):  # joint between the shells across the end
        for y0, y1 in ((101.8, 106.2), (120.4, LEDGE - 0.1)):
            p.append(geo.decal("joint", y1 - y0, 0.35, (s * (x + 0.05), (y0 + y1) / 2, 6.6), (0, s, 0), (0, 0, 1), m["groove"], (0, 0, 0, 0)))
    p.append(geo.decal("joint", 2 * x, 0.35, (0, LEDGE + 0.05, 5.6), (-1, 0, 0), (0, 0, 1), m["groove"], (0, 0, 0, 0)))
    up, h = (0, math.cos(STEP), math.sin(STEP)), shelf(cy)
    p.append(geo.move(geo.box("power", (37.4, 15.6, 10), (0, 0, -4.8), k, 0.9, 2), (px, cy, h), (math.degrees(STEP), 0, 0)))
    p.append(mark(m, arts, "kbd_tri", 6.2, (px - 13.4, cy, h + 5.27), (1, 0, 0), up))
    p.append(mark(m, arts, "apple", 9.4 / 0.725, (-x + 28.4, cy, h + 0.07), (1, 0, 0), up))
    for (px, py, pz), s in zip(PORT, (90, -90), strict=True):
        for o in mini_din(m, 4, "dark", "lead"):
            geo.move(o, (px - math.copysign(1.2, px), py, pz), (0, 0, s))
            p.append(o)
    for q in key_list():
        if q["top"] is None:
            p.append(bow(geo.box("blank", (q["w"] - 0.6, q["h"] - 0.5, 5), (q["x"] + U / 2, q["y"] + U / 2, SKIRT - 5.2), m["blank"], 0.4, 1)))
    # underneath: pads, screws, label
    t = -9.6 / 102.6

    def sole(y):
        return -2.6 + (y - 16) * t

    for s in (-1, 1):
        p.append(geo.prism("pad", geo.rrect(17, 5.6, 2.79, 3, s * 175, 8), "z", -3.4, 0, m["black"]))
        p.append(geo.prism("boss", geo.rrect(20, 9, 4.4, 3, s * 121, 113), "z", -12.6, -9, k))
        p.append(geo.prism("pad", geo.rrect(16, 5.6, 2.79, 3, s * 121, 113), "z", -13.6, -10, m["black"]))
    dn = ((-1, 0, 0), Vector((0, 1, t)).normalized())
    for sx in (-103, 0, 103):
        p.append(geo.prism("hole", geo.rrect(11.2, 11.2, 5.59, 3, sx, 109), "z", sole(109) - 0.6, sole(109) + 1, m["void"]))
        p.append(ports.disc("screw", 3.4, sole(109) - 0.65, m["dark"], (sx, 109), 12))
    p.append(plate(m, arts, "kbd_label", 60, 20, (0, 66, sole(66) - 0.07), *dn))
    for o in p:
        lay(o)
    return {"keys": [lay(bow(caps(m, arts)))], "case": p}


# --- mouse ------------------------------------------------------------------------------------------

ML, CREASE = 98.0, 30.5


def mouse_top(y):
    """Palm slope, soft ridge, long slope down to the lead."""
    e = 5.0
    if abs(y - CREASE) < e:
        u, a, b = (y - CREASE + e) / (2 * e), 14.0 / CREASE, -11.0 / (ML - CREASE)
        return 28.0 - a * e + 2 * e * (a * u + (b - a) * u * u / 2)
    return 14.0 + 14.0 * y / CREASE if y < CREASE else 28.0 - 11.0 * (y - CREASE) / (ML - CREASE)


def mouse_half(y):
    """Half the width at y, corners rounded."""
    r = 5.0
    d = r - min(y, ML - y)
    return 29.8 - 3.5 * y / ML - (r - math.sqrt(max(0.0, r * r - d * d)) if d > 0 else 0)


ENDS = [5.0 * (1 - math.cos(math.radians(t))) for t in (0, 25, 50, 90)]
STATIONS = [*ENDS, *(CREASE + d for d in (-5, -2, 2, 5)), *(ML - d for d in reversed(ENDS))]


def mouse(m, arts):
    k, p = m["case"], []

    def halfshell(name, za, top, r):
        rows = []
        for y in STATIONS:
            i = 1.6 * max(0.0, 1 - min(y, ML - y) / 5.0) ** 2
            zb = top(y) - i
            rows.append(geo.xz(geo.rrect(2 * mouse_half(y), zb - za, (0.4, r, r, 0.4), 3, 0, (za + zb) / 2), y))
        return geo.loft(name, rows, k)

    p.append(halfshell("tray", 1.2, lambda y: 5.2 + 1.6 * max(0.0, 1 - min(y, ML - y) / 5.0) ** 2, 0.4))
    side = [(mouse_half(y) - 0.9, min(max(y, 0.9), ML - 0.9)) for y in STATIONS]
    p.append(geo.loft("seam", [geo.xy([*side, *((-x, y) for x, y in reversed(side))], z) for z in (4.8, 6.2)], m["void"], False, False))
    ob = halfshell("hood", 5.8, mouse_top, 2.8)
    a = math.degrees(math.atan2(11.0, ML - CREASE))
    y = 77.0
    z = mouse_top(y)
    geo.cut(ob, [geo.move(geo.prism("h", geo.rrect(37.1, 28.1, 1.5, 2), "z", -2.4, 6, None), (0, y, z), (-a, 0, 0))], m["void"])
    geo.shade(ob, math.radians(32))
    p.append(ob)
    b = geo.loft("button", [geo.xy(geo.rrect(36.6 - 2 * i, 27.6 - 2 * i, 1.3, 2), q) for i, q in ((0, -2.4), (0, 0.0), (0.2, 0.4), (0.8, 0.62))], k)
    p.append(geo.move(b, (0, y, z), (-a, 0, 0)))
    lean = Vector((0, CREASE, 14)).normalized()
    yy = 14.5
    p.append(mark(m, arts, "mouse_apple", 12.2, Vector((-18.4, yy, mouse_top(yy))) + Vector((0, -lean.z, lean.y)) * 0.07, (1, 0, 0), lean))
    # underneath
    dn = ((-1, 0, 0), (0, 1, 0))
    for r, q, mat in ((25.0, 1.14, "groove"), (24.4, 1.1, "case"), (21.6, 1.06, "groove"), (20.9, 1.02, "case"), (10.2, 0.98, "groove"), (9.4, 0.94, "case"), (8.9, 0.9, "void")):
        p.append(ports.disc("ring", r, q, m[mat], (0, 36), 32))
    p.append(ports.disc("ball", 8.4, 0.86, m["ball"], (0, 36), 24))
    for i in range(33):
        t = math.radians(-22 + 7 * i)
        c, s = math.cos(t), math.sin(t)
        p.append(geo.decal("flute", 9.2, 0.45, (15.4 * c, 36 + 15.4 * s, 1.0), (c, s, 0), (s, -c, 0), m["groove"], (0, 0, 0, 0)))
    fan = [(r * math.cos(math.radians(t)), 36 + r * math.sin(math.radians(t))) for r, span in ((20.3, range(208, 333, 9)), (10.8, range(332, 207, -18))) for t in span]
    p.append(geo.prism("pad", fan, "z", 0.4, 1.5, m["pad"]))
    p.append(geo.box("padrim", (37, 7.4, 1), (0, 86.5, 0.9), k, 0.5, 1))
    p.append(geo.box("pad", (35.4, 5.8, 1), (0, 86.5, 0.5), m["pad"], 0.4, 1))
    for x, yy in ((-23.6, 7), (23.6, 7), (-20.8, 91.4), (20.8, 91.4)):
        p.append(ports.disc("hole", 3.4, 1.12, m["groove"], (x, yy), 14))
        p.append(ports.disc("screw", 2.6, 1.05, m["dark"], (x, yy), 12))
        p += [geo.decal("cross", w, h, (x, yy, 1.02), (-1, 0, 0), (0, 1, 0), m["void"], (0, 0, 0, 0)) for w, h in ((3.0, 0.7), (0.7, 3.0))]
    p.append(mark(m, arts, "mouse_label", 14.2, (0, 70.6, 1.14), *dn))
    r = ports.relief(k, ML - 0.5, 13, 4.6, 3.8, 3)
    return p + ports.move(r, (0, 0, 10.5))


MOUSE_EXIT = (0.0, ML + 11, 10.5)


def spline(pts, per):
    """Catmull-Rom from the second point to the last but one."""
    p, out = [Vector(q) for q in pts], []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3) for t in [i / per for i in range(per)]]
    return [*out, p[-2]]


def coiled(name, before, a, b, after, r, turns, wire, mat, n=6, per=10):
    """Coiled lead in one piece: `before` runs into the first turn, the last turn runs out into `after`. a, b: ends of its axis."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d)
    turn = [a + (b - a) * i / (turns * per) + (side * math.sin(2 * math.pi * i / per) - up * math.cos(2 * math.pi * i / per)) * r for i in range(turns * per + 1)]
    first, last = turn[0], turn[-1]
    before = [Vector(q) for q in before]
    after = [Vector(q) for q in after]
    lead = spline([2 * before[0] - before[1], *before, first, first + side * 14], 5)
    tail = spline([last - side * 14, last, *after, 2 * after[-1] - after[-2]], 5)
    return geo.tube(name, [*lead[:-1], *turn, *tail[1:]], wire, mat, n, 1)


# --- plain versions ------------------------------------------------------------------------------------


def far_keyboard(m):
    k = m["case"]
    a = geo.prism("f", [(0, -1), (D, -5), (D, THICK), (0, THICK)], "x", -W / 2, W / 2, k)
    b = geo.box("f", (19.5 * U - 5, 5 * U - 5, 4.6), (0, KY + 2.5 * U, THICK - 1), k, 0)
    c = geo.prism("f", [(16, 0), (16, -2.6), (120, -12.2), (LEDGE, -7.2), (LEDGE, shelf(LEDGE)), (101.6, shelf(101.6))], "x", -140, 140, k)
    return [lay(o) for o in (a, b, c)]


def far_mouse(m):
    st = (0, CREASE, ML)
    return [geo.loft("f", [geo.xz([(-w, 1), (w, 1), (w, mouse_top(y)), (-w, mouse_top(y))], y) for y in st for w in [29.8 - 3.5 * y / ML]], m["case"])]
