"""HP KU-0316 USB keyboard (US layout) and the black HP business mouse with the round mark. No maker's sizes were
found: the keyboard is scaled from its 19.05 mm key pitch, the mouse from its own proportions at 115 mm (ESTIMATE)."""

import math

import geo
import keyboard as kb
from hp_art import enhanced_keys
from machines import dl380g9_live as live
from machines.dl380g9_kit import X, block, disc, paint, sheet

try:
    from mathutils import Vector
except ImportError:
    Vector = None

TOPCUT = (6.0, 5.2)
KW, KY0, KY1 = 455.0, -103.0, 55.0
OX = -22.5 * kb.U / 2
ANG, ZC, YC = 4.6, 21.0, 0.0


def hollow_arrow(d, x, y, s, ink):
    """The outlined Shift arrow, s high."""
    p = [(0.36, 0), (0.72, 0.42), (0.52, 0.42), (0.52, 1), (0.2, 1), (0.2, 0.42), (0, 0.42)]
    d.line(
        [(x + a * s, y + b * s) for a, b in [*p, p[0], p[1]]], fill=ink, width=max(1, round(s * 0.09)), joint="curve"
    )


def tab_arrows(d, x, y, s, ink):
    """Two arrows running against their stops, one each way."""
    w = max(1, round(s * 0.1))
    for dy, way in ((0, -1), (1.05 * s, 1)):
        a, b = (x, x + s) if way < 0 else (x + s, x)
        d.line((x, y + dy, x + s, y + dy), fill=ink, width=w)
        d.line((a, y + dy - 0.26 * s, a, y + dy + 0.26 * s), fill=ink, width=w)
        t = a - way * 0.08 * s
        d.polygon(
            [(t, y + dy), (t - way * 0.34 * s, y + dy - 0.17 * s), (t - way * 0.34 * s, y + dy + 0.17 * s)], fill=ink
        )


def rule(d, x, y, s, ink):
    d.line((x, y, x + s, y), fill=ink, width=max(1, round(s * 0.035)))


# legends set otherwise than on the shared board, after ku-0316-ylhaalta
WORDS = {
    "Tab": [("t", 1.5, 7.6, 2.1, "Tab"), ("fn", 7.2, 4.4, 4.4, tab_arrows)],
    "Caps Lock": [("t", 1.5, 5.4, 2.1, "Caps\nLock")],
    "Shift": [("fn", 1.5, 3.8, 4.8, hollow_arrow), ("t", 5.6, 7.4, 2.1, "Shift")],
    "Backspace": [("a", 1.5, 4.4, 4.0, "l"), ("t", 6.4, 7.2, 2.1, "Backspace")],
    "Enter": [("a", 1.5, 4.4, 4.0, "l"), ("t", 6.4, 7.2, 2.1, "Enter")],
    "Print\nScreen": [("t", 1.4, 3.6, 2.0, "Print\nScrn"), ("fn", 1.4, 7.4, 7.6, rule), ("t", 1.4, 10.2, 2.0, "SysRq")],
    "Pause": [("t", 1.4, 3.6, 2.0, "Pause"), ("fn", 1.4, 7.4, 7.6, rule), ("t", 1.4, 10.2, 2.0, "Break")],
}


def keys():
    """The shared 101-key block with this board's Windows keys, narrower gaps in the lowest row and its own words."""
    u, out = kb.U, []
    for k in enhanced_keys():
        if abs(k.y - 4 * u) < 1 and k.x < 14.9 * u:
            continue
        if k.y < 0:
            k.y = -1.5 * u
        k.items = [
            (a, x, 5.6, 4.0, v) if a == "t" and len(str(v)) == 1 and str(v).isalnum() and s > 3 else (a, x, y, s, v)
            for a, x, y, s, v in k.items
        ]
        name = next((v for kind, *_, v in k.items if kind == "t"), "")
        if name in WORDS and k.x < 18 * u:
            k.items = WORDS[name]
        out.append(k)

    def word(s):
        return [("t", 1.5, 6.4, 2.1, s)]

    def flag(d, x, y, s, ink):
        for i in (0, 1):
            for j in (0, 1):
                a, b, c = x + i * s * 0.55, y + j * s * 0.5 - i * s * 0.08, s * 0.46
                d.polygon(
                    [(a, b + 0.06 * s), (a + c, b), (a + c - 0.06 * s, b + c * 0.86), (a - 0.06 * s, b + c * 0.92)],
                    fill=ink,
                )

    def menu(d, x, y, s, ink):
        d.rectangle((x, y, x + s * 0.8, y + s), outline=ink, width=max(1, round(s * 0.08)))
        for i in range(3):
            d.line(
                (x + s * 0.16, y + s * (0.24 + 0.22 * i), x + s * 0.62, y + s * (0.24 + 0.22 * i)),
                fill=ink,
                width=max(1, round(s * 0.1)),
            )

    win, app = [("fn", 4.2, 4.4, 4.6, flag)], [("fn", 4.6, 4.2, 5.0, menu)]
    out += kb.row(0, 4 * u, [(1.5, word("Ctrl")), (1, win), (1.5, word("Alt"))], row=4)[0]
    out.append(kb.Key(4 * u, 4 * u, 6 * u, u, [], "a", 4, -0.7))
    out += kb.row(10 * u, 4 * u, [(1.5, word("Alt")), (1, win), (1, app), (1.5, word("Ctrl"))], row=4)[0]
    return out


def top(y):
    return ZC + (y - YC) * math.tan(math.radians(ANG))


def keyboard(m, arts):
    ks = keys()
    kb.assign(ks, arts["ku0316"])
    for k in ks:
        k.x += OX
    mid, deep, loops = (KY0 + KY1) / 2, KY1 - KY0, []
    for i, r, dz in ((5, 8, 2.0), (1, 10, 3.0), (0.4, 11, None), (0, 11, -3.4), (0.4, 11, -1.6), (2.2, 10, 0.0)):
        pts = geo.rrect(KW - 2 * i, deep - 2 * i, (r * 0.5, r, r, r * 0.5), 4, 0, mid)
        if dz is None:
            loops.append(geo.xy(pts, 6.0))
        else:
            loops.append(geo.xy(pts, dz if dz > 0 else (lambda x, y, dz=dz: top(y) + dz)))
    body = geo.loft("kbcase", loops, m["shell"])
    geo.shade(body, math.radians(35))
    groups = {}
    for k in ks:
        cx = (k.x - OX) / kb.U
        g = 0 if cx < 14.99 else 1 if cx < 18.4 else 2
        fn = k.y < 0
        sub = (
            (0 if cx < 1 else 1 + int((cx - 1.9) // 4.45))
            if fn and g == 0
            else (0 if k.y < 2.5 * kb.U else 1 if k.y < 3.5 * kb.U else 2)
            if g == 1 and not fn
            else 0
        )
        groups.setdefault((g, fn, sub), []).append(k)
    holes = []
    for (_g, fn, _s), g in groups.items():
        geo.cut(
            body, [kb.tilt_onto(kb.well(g, -8, 20, 1.6 if fn else 0.9, 4.0 if fn else 1.6), ANG, YC, ZC)], m["dark"]
        )
        if fn:
            a, b = min(k.x for k in g), max(k.x + k.w for k in g)
            y0, y1 = -max(k.y + k.h for k in g), -min(k.y for k in g)
            holes.append(geo.rrect(b - a + 3.2, y1 - y0 + 3.2, 4.0, 3, (a + b) / 2, (y0 + y1) / 2))
    w = KW / 2 - 3.6
    plate = sheet("silver", geo.rrect(2 * w, 48.6, (1.0, 9, 9, 1.0), 5, 0, 26.6), holes, 0.7, -0.6, m["silver"], "z")
    parts = [kb.tilt_onto(plate, ANG, YC, ZC)]
    capo = kb.caps("caps", ks, {"a": m["key"]}, arts["ku0316"]["white"], TOPCUT, 9.4, seg=2, plain=True, fine=True)
    geo.move(capo, (0, 0, -3.6))
    parts.append(kb.tilt_onto(capo, ANG, YC, ZC))
    up = (0, math.cos(math.radians(ANG)), math.sin(math.radians(ANG)))

    def on(name, h, x, y, lift):
        r, asp = arts[name]
        return geo.decal("d_" + name, h * asp, h, (x, y, top(y) + lift), X, up, m["decal"], r)

    lx = OX + 20.4 * kb.U
    parts += [
        on("hpblack", 12.0, 0, 39.6, 0.85),
        on("lamps", 4.5, lx, 23.6, 0.85),
        on("ergo", 12.5, OX + 16.8 * kb.U, -2.52 * kb.U, 0.12),
    ]
    for i in (-1, 0, 1):
        o = geo.loft(
            "klamp",
            [geo.xy(disc(lx + i * 19, 17.4, r, 14), top(17.4) + z) for r, z in ((2.0, 0.5), (1.7, 0.85), (1.2, 0.9))],
            None,
            False,
            True,
        )
        parts += live.tag("lamp_" + ("num", "caps", "scroll")[i + 1], paint(o, m, arts, "off"))
    parts.append(geo.cylinder("kboot", 3.0, KY1 - 2, KY1 + 7, "y", m["shell"], (0, 12), 12, 0.6))
    for s in (-1, 1):
        parts.append(block("kfoot", s * 200 - 16, s * 200 + 16, KY1 - 24, KY1 - 10, 0, 3, m["shell"], 0.8))
        parts.append(block("kfoot", s * 200 - 16, s * 200 + 16, KY0 + 8, KY0 + 18, 0, 3, m["shell"], 0.8))
    return [body, *parts]


# --- mouse: width 62, length 115, cable end towards +y -------------------------

MW, ML, MH, SEAM = 31.0, 57.5, 37.0, 9.0


def power(y):
    """Exponent of the outline: rounder behind, squarer at the buttons."""
    return 2.4 if y < 0 else 2.4 + 1.1 * min(1.0, y / 30)


def crest(y):
    """Height along the middle: highest a little behind the centre, lower at the buttons."""
    t = (y + 9) / 64 if y > -9 else (y + 9) / 60
    return MH - (13.5 if y > -9 else 5.0) * t * t


def over(x, y):
    e = power(y)
    k = min(1.0, (abs(x / MW) ** e + abs(y / ML) ** e) ** (1 / e))
    s = seam(y)
    return s + (crest(y) - s) * (1 - k**2.7) ** 0.62


def seam(y):
    return SEAM + 4.0 * max(0.0, -y / ML) ** 2


def spread(n, fine=720):
    """n angles that share out the outline by length and by bend alike, so that no corner looks cut."""
    p = [outline(2 * math.pi * i / fine) for i in range(fine)]
    cost, total = [0.0], 0.0
    for i in range(fine):
        a, b, c = p[i - 1], p[i], p[(i + 1) % fine]
        u, v = math.atan2(b[1] - a[1], b[0] - a[0]), math.atan2(c[1] - b[1], c[0] - b[0])
        total += math.dist(b, c) / 300 + abs((v - u + math.pi) % (2 * math.pi) - math.pi) / (2 * math.pi)
        cost.append(total)
    out, i = [], 0
    for j in range(n):
        while cost[i + 1] < total * j / n:
            i += 1
        out.append(2 * math.pi * i / fine)
    return out


def outline(a):
    c, s = math.cos(a), math.sin(a)
    e = power(s * 40)
    r = (abs(c / MW) ** e + abs(s / ML) ** e) ** (-1 / e)
    return r * c * (1 - 0.03 * s), r * s


ANGLES = {}


def egg(k=1.0, n=56):
    if n not in ANGLES:
        ANGLES[n] = spread(n)
    return [(x * k, y * k) for x, y in map(outline, ANGLES[n])]


def mouse(m, arts):
    base = [
        geo.xy(egg(0.93), 0.6),
        geo.xy(egg(0.96), 1.4),
        geo.xy(egg(0.99), lambda x, y: seam(y) * 0.6),
        geo.xy(egg(0.985), lambda x, y: seam(y) - 0.2),
    ]
    low = geo.loft("mlow", base, m["cable"], True, False)
    gap = [geo.xy(egg(0.985), lambda x, y: seam(y) - 0.2), geo.xy(egg(0.965), lambda x, y: seam(y) - 0.1), geo.xy(egg(0.97), lambda x, y: seam(y) + 0.4),
           geo.xy(egg(0.998), lambda x, y: seam(y) + 0.3)]  # fmt: skip
    p = [low, geo.loft("mgap", gap, m["dark"], False, False)]
    ups = [
        geo.xy(egg(q), lambda x, y: over(x, y) + 0.3)
        for q in (0.998, 0.99, 0.97, 0.935, 0.88, 0.8, 0.7, 0.56, 0.38, 0.18)
    ]
    shell = geo.loft("mtop", ups, m["matt"], False, True)
    for o in (*p, shell):
        geo.shade(o, math.radians(55))
    p.append(shell)
    # the strip that carries the wheel: a groove runs down both sides and round its rear end
    r, y0, y1 = 6.6, 5.6, 53.6

    def ustrip(q):
        pts = [(q, y1 - (y1 - y0) * i / 8) for i in range(8)]
        pts += [(q * math.cos(a), y0 - q * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))]
        return pts + [(-q, y0 + (y1 - y0) * i / 8) for i in range(1, 9)]

    a, b = (geo.xy(ustrip(q), lambda x, y: over(x, y) + 0.5) for q in (r + 0.35, r - 0.35))
    band = [Vector(v) for v in a] + [Vector(v) for v in reversed(b)]
    n, me = len(a), geo.bpy.data.meshes.new("mline")
    me.from_pydata(band, [], [(i, 2 * n - 1 - i, 2 * n - 2 - i, i + 1) for i in range(n - 1)])
    me.materials.append(m["dark"])
    line = geo.bpy.data.objects.new("mline", me)
    geo.bpy.context.collection.objects.link(line)
    me.update()
    if me.polygons[0].normal.z < 0:
        me.flip_normals()
    p.append(line)
    wy = 34.5
    well = [
        geo.xy(
            [(4.4 * math.cos(t), wy + 10.4 * math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))],
            lambda x, y, h=h: over(x, y) + h,
        )
        for h in (0.3, 0.55)
    ]
    p.append(geo.loft("wwell", well, m["dark"], False, True))
    prof = [(-3.3, 10.0), (-2.8, 11.4), (-1.4, 12.4), (1.4, 12.4), (2.8, 11.4), (3.3, 10.0)]
    zc = over(0, wy) - 8.6
    wheel = geo.loft(
        "wheel",
        [
            [Vector((x, wy + q * math.cos(t), zc + q * math.sin(t))) for t in (2 * math.pi * i / 24 for i in range(24))]
            for x, q in prof
        ],
        m["cable"],
    )
    geo.shade(wheel, math.radians(50))
    p.append(wheel)

    def at(u, v):
        x, y = 13 * u, -13.5 + 13 * v
        return x, y, over(x, y) + 0.45

    p.append(geo.wrap_decal("mlogo", at, m["decal"], arts["hpsilver"][0], 5, 5))
    p.append(geo.cylinder("mboot", 2.3, ML - 3, ML + 6, "y", m["cable"], (0, 9.5), 12, 0.5))
    return p


def far_desk(m):
    k = geo.loft(
        "f",
        [geo.xy(geo.rrect(KW, KY1 - KY0, 8, 1, 0, (KY0 + KY1) / 2), z) for z in (2, lambda x, y: top(y))],
        m["shell"],
    )
    keysf = kb.tilt_onto(block("f", OX, -OX, -5 * kb.U, 0, 0, 4.4, m["key"]), ANG, YC, ZC)
    s = kb.tilt_onto(block("f", -KW / 2 + 4, KW / 2 - 4, 3, 51, 0, 0.8, m["silver"]), ANG, YC, ZC)
    o = geo.loft(
        "f",
        [geo.xy(egg(q, 24), lambda x, y, q=q: over(x, y) if q < 0.95 else 1.0) for q in (0.96, 0.94, 0.8, 0.55, 0.25)],
        m["shell"],
    )
    return [k, keysf, s], [o]


__all__ = ["far_desk", "keyboard", "keys", "mouse"]
