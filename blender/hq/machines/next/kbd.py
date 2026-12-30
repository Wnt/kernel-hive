"""NeXT keyboard (part 2231, the one before ADB) and the flat two-button mouse (part 193) that goes with it.

Keyboard: built level with the top of its case at z 0 over the line y 0, then laid on the slope of the case
and tipped up on its two feet. Local frame: middle x 0, y 0; desk z 0. Sources: sources.md.
"""

import math

import geo
import keyboard as kb
import parts as small
import ports

from machines.next import bits
from machines.next import legends as next_legends

U = kb.U
CW, CD, REAR, NOSE = 457.0, 146.0, 32.0, 14.0  # width, depth, height at the rear and front edges
SLOPE = math.degrees(math.atan((REAR - NOSE) / CD))
RISE = 5.4  # degrees, on the feet
TOP = (6.0, 5.2)
KY = CD / 2 - 33.5  # rear edge of the key field
X0 = -CW / 2 + 16.1  # blocks of 14.5, 3 and 4 key units
X1, X2 = X0 + 14.5 * U + 8.0, X0 + 17.5 * U + 15.2
SINK = 5.6
CORD_X, PORT_X = 2.0, 26.0


def layout():
    keys = []

    def add(x, r, s, w=1.0, h=1.0, row=None):
        keys.append(kb.Key(x, r * U, w * U, h * U, next_legends.legend(s) if s else (), "a", r if row is None else row, 0.0 if w > 5 or row == 5 else 0.8))
        keys[-1].code = s
        return x + w * U

    x = X0
    for s in ("Esc", "!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "–-", "+="):
        x = add(x, 0, s)
    add(x, 0, "back", 1.5)
    x = add(X0, 1, "tab", 1.5)
    for s in (*"QWERTYUIOP", "{[", "}]"):
        x = add(x, 1, s)
    x = add(X0, 2, "Control", 1.75)
    for s in (*"ASDFGHJKL", ":;", "\"'"):
        x = add(x, 2, s)
    add(x, 2, "enter", 1.75, 1, 5)
    x = add(X0, 3, "shift", 2.25)
    for s in (*"ZXCVBNM", "<,", ">.", "?/"):
        x = add(x, 3, s)
    add(x, 3, "shift", 2.25)
    x = add(X0, 4, "Alternate", 1.5)
    x = add(x, 4, "Command", 1.5)
    x = add(x, 4, "", 8.5)
    x = add(x, 4, "Command", 1.5)
    add(x, 4, "Alternate", 1.5)
    for c, r, s in ((0, 0, "vol+"), (1, 0, "power"), (2, 0, "sun+"), (0, 1, "vol-"), (2, 1, "sun-"), (1, 3, "up"), (0, 4, "left"), (1, 4, "down"), (2, 4, "right")):
        add(X1 + c * U, r, s)
    for r, line in enumerate((("~`", "|=", "\\/", "*"), ("7", "8", "9", "–"), ("4", "5", "6", "+"))):
        for c, s in enumerate(line):
            add(X2 + c * U, r, s)
    for c in range(3):
        add(X2 + c * U, 3, "123"[c])
    add(X2 + 3 * U, 3, "Enter", 1, 2)
    add(X2, 4, "0", 2)
    add(X2 + 2 * U, 4, ".")
    return keys


def return_cap(m, k, white):
    """The L-shaped Return in one piece; k is its lower, wider part and carries the sign."""
    import bmesh  # here, because the art step reads layout() outside Blender
    import bpy

    x0, x1, xu, dz = k.x, k.x + k.w, k.x + k.w - U, 12.6
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    rings = []
    for gx, gy, r, z, dy in ((0.45, 0.45, 0.7, 0, 0), (2.5, 2.1, 2.0, dz - 0.9, 1), (2.9, 2.5, 1.7, dz - 0.2, 1), (3.35, 2.95, 1.7, dz, 1)):
        a, b, c = -(k.y + k.h) + gy + dy, -k.y - gy + dy, -(k.y - U) - gy + dy
        path = [(x0 + gx, a), (x1 - gx, a), (x1 - gx, c), (xu + gx, c), (xu + gx, b), (x0 + gx, b)]
        rings.append([bm.verts.new((x, y, z)) for x, y in ports.rounded(path, r, 2)])
    n = len(rings[0])
    for a, b in zip(rings, rings[1:], strict=False):
        for j in range(n):
            q = (j + 1) % n
            bm.faces.new((a[j], a[q], b[q], b[j])).smooth = True
    bm.faces.new(rings[-1])
    for f in bm.faces:
        for lp in f.loops:
            lp[lay].uv = white[:2]
    me = bpy.data.meshes.new("return")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m["key"])
    ob = bpy.data.objects.new("return", me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(50))
    mid = (k.x + k.w / 2, -(k.y + k.h / 2) + 1.0, dz + 0.04)
    return [ob, geo.decal("returnsign", k.w - TOP[0] - 1, k.h - TOP[1] - 1, mid, (1, 0, 0), (0, 1, 0), m["key"], k.rect)]


def seat(ob):
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY))


def ztop(y):
    return NOSE + (y + CD / 2) * (REAR - NOSE) / CD


def case(m, keys):
    def lp(i, z):
        z = z if callable(z) else (lambda x, y, z=z: z)
        r = [max(q - i, 0.6) for q in (11, 2.6, 2.6, 11)]
        return geo.xy(geo.rrect(CW - 2 * i, CD - 2 * i, r, 4), z)

    def dn(d):
        return lambda x, y: ztop(y) - d

    loops = [lp(3.4, 1.2), lp(1.4, 2.6), lp(1.0, 4.2), lp(1.0, dn(9.4)), lp(1.3, dn(9.0)), lp(3.0, dn(8.9)), lp(3.0, dn(8.2)), lp(0.4, dn(8.1)), lp(0, dn(7.7)), lp(0, dn(6.4)), lp(0.4, dn(6.0)), lp(0.9, dn(5.8)), lp(0.9, dn(2.2))]
    loops += [lp(0.9 + q, dn(a)) for q, a in reversed(geo.edge_arc(2.2, 3))][1:]
    ob = geo.loft("kcase", loops, m["case"])
    main = [k for k in keys if k.x < X1 - 2]
    pad = [k for k in keys if k.x > X2 - 2]
    mid = [k for k in keys if X1 - 2 < k.x < X2 - 2]
    wells = [main, pad, [k for k in mid if k.y < 1], [k for k in mid if k.y > 3.9 * U]]
    for w in wells:
        geo.cut(ob, [seat(kb.well(w, -7.6, 20, 1.3, 1.0))], m["dark"])
    for k in mid:  # the single keys that hang on the two rows of the middle block
        if 0.5 * U < k.y < 3.9 * U:
            geo.cut(ob, [seat(kb.well([k], -7.6, 20, 1.3, 1.0))], m["dark"])
    geo.cut(ob, [bits.hole(13.4, 13.0, PORT_X, 13.6, CD / 2 - 7, CD / 2 + 2, 0.8)], m["dark"])
    return bits.shaded(ob, 28)


def keyboard(m, arts):
    keys = layout()
    kb.assign(keys, arts["keyart"])
    white = arts["keyart"]["white"]
    sculpt = {0: (1.5, 5), 1: (0.6, 3), 2: (0.0, 0), 3: (0.0, -2.5), 4: (0.5, -5), 5: (0.0, 0)}
    capo = kb.caps("caps", [k for k in keys if k.code != "enter"], {"a": m["key"]}, white, TOP, 12.6, 1.0, sculpt, 1.7, True, 2, False, True)
    extra = [capo, *return_cap(m, next(k for k in keys if k.code == "enter"), white)]
    # green second functions on the front faces, lamps of the two Shift keys, home-row dots
    green = {"Z": "Undo", "X": "Cut", "C": "Copy", "V": "Paste", "shift": "AlphaLock", "enter": "Enter", "vol-": "Mute"}
    for k in keys:
        dz = sculpt[k.row][0]
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2)
        if k.code in green:
            a, b = (-(k.h - 0.9) / 2, 0.0), (-(k.h - TOP[1] + 1.0) / 2 + 1.0, 12.6 + dz - 0.9)
            t = 0.74
            rect, asp = arts["g_" + green[k.code]]
            hh = 2.4 if green[k.code] != "Copy" else 2.7
            at = (k.x + 4.4 + hh * asp / 2, cy + a[0] + (b[0] - a[0]) * t - 0.1, a[1] + (b[1] - a[1]) * t)
            extra.append(geo.decal("d_green", hh * asp, hh, at, (1, 0, 0), (0, b[0] - a[0], b[1] - a[1]), m["decal"], rect))
        if k.code == "shift":
            extra.append(geo.box("shiftlamp", (5.0, 1.3, 0.3), (k.x + k.w - 7.6, cy + 4.6, 12.6 + dz - 0.24), m["window"], 0))
        if k.code in ("F", "J"):
            extra.append(geo.cylinder("dot", 0.5, 12.0, 12.6 - 0.25, "z", m["smooth"], (cx, cy - 2.6), 8))
    for ob in extra:
        geo.move(ob, (0, 0, -SINK))
        seat(ob)
    ob = case(m, keys)
    s = math.radians(SLOPE)
    y = CD / 2 - 16.5
    up = geo.Vector((0, math.cos(s), math.sin(s)))
    out = [ob, *extra, bits.badge(m, arts, 16.0, (CORD_X, y, ztop(y)), (1, 0, 0), up)]
    # socket of the mouse, then the fixed cord in its ribbed boot
    y = CD / 2
    out.append(geo.prism("mdplate", geo.rrect(13.0, 12.6, 0.6, 1, PORT_X, 13.6), "y", y - 5, y - 2.5, m["dark"]))
    out += ports.minidin(m, arts, PORT_X, 13.6, y - 1.4, "md8", 4.6, 1.0)
    st = [(13, 10.4, 1.6, y - 1.4)]
    for i in range(5):
        w, h, q = 12.4 - 0.9 * i, 10 - 0.7 * i, y + i * 3.2
        st += [(w, h, 2.4, q), (w, h, 2.4, q + 2.1), (w - 1.8, h - 1.6, 2, q + 2.3), (w - 1.8, h - 1.6, 2, q + 3.1)]
    st += [(6.4, 6, 2.8, y + 16.2), (4.4, 4.4, 2.1, y + 17)]
    out.append(ports.grip("kboot", st, m["plugb"], CORD_X, 13.6))
    for sx in (-1, 1):
        prof = [(CD / 2 - 24, 3), (CD / 2 - 25, -4), (CD / 2 - 21, -11.6), (CD / 2 - 14, -14.4), (CD / 2 - 7, -12.6), (CD / 2 - 4.4, -6), (CD / 2 - 4.6, 3)]
        a, b = sorted((sx * 204.0, sx * 166.0))
        out.append(geo.prism("kfoot", ports.rounded(prof, 3, 2), "x", a, b, m["case"], 0.8, 1))
        out.append(geo.box("pad", (24, 8, 1.6), (sx * 190, -CD / 2 + 14, 0.1), m["rubber"], 0))
    out.append(small.wide(m, arts, "kbdlabel", 42, (0, 14, 1.12), (-1, 0, 0), (0, 1, 0)))
    return [rise(p) for p in out]


def rise(ob):
    return geo.move(ob, (0, 0, 0), (RISE, 0, 0), (0, -CD / 2 + 8, 0))


def tipped(x, y, z):
    """Where a point of the level keyboard is once it stands on its feet."""
    a, y0 = math.radians(RISE), -CD / 2 + 8
    return (x, y0 + (y - y0) * math.cos(a) - z * math.sin(a), (y - y0) * math.sin(a) + z * math.cos(a))


def far(mat):
    ob = geo.loft("f", [geo.xy(geo.rrect(CW - 2 * i, CD - 2 * i, 6, 1), z) for i, z in ((3, 1), (0, 5), (0, lambda x, y: ztop(y) - 1.4), (1.5, lambda x, y: ztop(y)))], mat)
    obs = [ob]
    for x0, x1 in ((X0, X0 + 14.5 * U), (X2, X2 + 4 * U)):
        obs.append(seat(geo.box("f", (x1 - x0 - 4, 5 * U - 4, 7), ((x0 + x1) / 2, -2.5 * U, -0.6), mat, 1.4, 1)))
    obs.append(seat(geo.box("f", (3 * U - 4, 2 * U - 4, 7), (X1 + 1.5 * U, -4 * U, -0.6), mat, 0)))
    obs += [geo.box("f", (38, 18, 18), (sx * 185, CD / 2 - 15, -13), mat, 0) for sx in (-1, 1)]
    return [rise(o) for o in obs]


# --- mouse ---------------------------------------------------------------------------------------

ML, MW0, MW1, MH = 101.0, 59.0, 71.0, 28.0  # length, width at the cord and at the palm, height
MZ = 14.0


def plan(i, r0=5.0, r1=11.0, seg=5):
    """Outline seen from above, i mm inside; the cord end is at +y."""
    a, b, h = MW0 / 2 - i, MW1 / 2 - i, ML / 2 - i
    out = []
    for x, y, r, t0 in ((b, -h, r1, -90), (a, h, r0, 0), (-a, h, r0, 90), (-b, -h, r1, 180)):
        r = max(r - i, 0.8)
        cx, cy = x - math.copysign(r, x), y - math.copysign(r, y)
        out += [(cx + r * math.cos(math.radians(t0 + 90 * k / seg)), cy + r * math.sin(math.radians(t0 + 90 * k / seg))) for k in range(seg + 1)]
    return out


def mouse(m, arts):
    def lp(i, z):
        return geo.xy(plan(i), z)

    loops = [lp(4, 1.0), lp(2.2, 1.4), lp(1.2, 3), lp(0.4, MZ - 1.6), lp(0.8, MZ - 1.2), lp(2.0, MZ - 1.1), lp(2.0, MZ + 0.1), lp(0.4, MZ + 0.2), lp(0, MZ + 0.7), lp(0.2, MH - 3.4)]
    loops += [lp(0.2 + q, MH - a) for q, a in reversed(geo.edge_arc(3.2, 4))][1:]
    ob = geo.loft("mouse", loops, m["case"])
    seam = ML / 2 - 25.0
    bow = [(x, seam - 2.2 * (1 - (x / 36) ** 2)) for x in range(-36, 37, 12)]
    band = [(x, y - 0.35) for x, y in bow] + [(x, y + 0.35) for x, y in reversed(bow)]
    geo.cut(ob, [geo.prism("c", band, "z", MH - 1.0, MH + 3, None)], m["groove"])
    geo.cut(ob, [geo.box("c", (0.7, 40, 5), (0, seam - 1.6 + 20, MH - 1.0), None, 0)], m["groove"])
    # underside: ring of the ball lid, the ball, four sunk screws, two gliding strips, label
    ring = geo.cylinder("c", 17.6, 0, 1.7, "z", None, (0, -16), 28)
    geo.cut(ring, [geo.cylinder("c", 16.7, -1, 3, "z", None, (0, -16), 28)])
    geo.cut(ob, [ring, geo.cylinder("c", 8.6, 0, 6, "z", None, (0, -16), 20)], m["black"])
    c = ports.circle
    bits.shaded(ob, 28)
    out = [ob, geo.loft("ball", [geo.xy([(x, y - 16) for x, y in c(r, 14)], z) for r, z in ((1.5, 1.4), (4.5, 1.8), (7, 2.9), (8.6, 4.6))], m["ball"], True, False)]
    bits.shaded(out[-1], 60)
    for x, y in ((-23, 43.6), (23, 43.6), (-26.4, -38.6), (26.4, -38.6)):
        out.append(small.wide(m, arts, "mscrew", 6.2, (x, y, 0.94), (-1, 0, 0), (0, 1, 0)))
    out.append(small.wide(m, arts, "mlabel", 52, (0, 22, 0.94), (-1, 0, 0), (0, 1, 0)))
    for sx in (-1, 1):  # the seam and the slit run down the walls
        x = MW0 / 2 + (MW1 - MW0) / 2 * (ML / 2 - seam) / ML
        out.append(geo.box("mseam", (0.5, 0.7, MH - MZ - 4), (sx * (x - 0.1), seam, MZ + 1), m["groove"], 0))
    out.append(geo.box("mslit", (0.7, 0.5, MH - MZ - 4), (0, ML / 2 - 0.35, MZ + 1), m["groove"], 0))
    out.append(bits.badge(m, arts, 16.0, (0, -17.0, MH), (1, 0, 0), (0, 1, 0)))
    y, st = ML / 2, []
    for i in range(4):
        w, h, q = 11.6 - 1.1 * i, 9.4 - 0.8 * i, y - 1.0 + i * 3.3
        st += [(w, h, 2.4, q), (w, h, 2.4, q + 2.2), (w - 1.8, h - 1.6, 2, q + 2.4), (w - 1.8, h - 1.6, 2, q + 3.2)]
    st += [(5.4, 5.2, 2.5, y + 12.4), (3.8, 3.8, 1.8, y + 13)]
    out.append(ports.grip("mboot", st, m["plugb"], 0, 9.0))
    for yy, w, h in ((-43.0, 46, 6.4), (37.2, 48, 5.6)):
        out.append(geo.box("glide", (w, h, 1.2), (0, yy, 0), m["glide"], 0))
    return out


def far_mouse(mat):
    return [geo.loft("f", [geo.xy(plan(i, seg=1), z) for i, z in ((3, 1), (0, 5), (0, MH - 2), (2, MH))], mat)]
