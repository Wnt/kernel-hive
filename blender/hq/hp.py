"""Hewlett-Packard parts: Visualize B160L (desktop orientation), 20-inch A4033A
monitor, PS/2 keyboard and two-button mouse.

MEASURED  system unit 116 x 445 x 452 mm, https://www.openpa.net/systems/hp-visualize_b132l_b160l_b180l.html
SCALED    everything else, off that 445 mm width, from Commons "HP-HP9000-B180-Workstation
          02/04/38/44/54/74/75" (the B180L is the same case with another badge) and, for
          the drive bay, controls and rear panel, from straight-on seller photos.
          Rear panel, badge and stickers have their own source list in hp_ports.py.
ESTIMATED monitor depth and rear housing, foot, mouse height, all depths of relief.
"""

import math

import geo
import keyboard as kb
import pipeline as pl
import hp_ports as hpp
from hp_art import KBTAG, MONBAR, TOPCUT, enhanced_keys
from parts import mark

W, D, H = 445.0, 452.0, 116.0
F, B = -D / 2, D / 2
SAG = 9.0  # the front bows forward by this much in the middle


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#c5c1b7", 0.58, **g),
        "drive": pl.material("drive", "#a5a192", 0.55, **g),
        "blank": pl.material("blank", "#949396", 0.55, **g),
        "rear": pl.material("rear", "#a9b2b6", 0.5, **g),
        "steel": pl.material("steel", "#d3d4d1", 0.42, 0.7),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/hp_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/hp_badge.png"),
        **{n: pl.material(n, c, 0.5) for n, c in hpp.SWATCH.items()},  # the machine folds these into "print"
        "mon": pl.material("mon", "#c7c1af", 0.56, **g),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#1c2120", 0.1),
        "kcase": pl.material("kcase", "#cac7bf", 0.58, **g),
        "key": pl.material("key", "#cbc2ae", 0.5, tex=f"{a}/hpkeys.png"),
        "mouse": pl.material("mouse", "#c6c3ba", 0.42, **g),
    }


# --- system unit -----------------------------------------------------------


def face(x):
    return F + SAG * (x / (W / 2)) ** 2


def plan(x0, x1, inset, back, n=12):
    """Plan outline with the bowed front edge, `inset` behind the face."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    return [(x, face(x) + inset) for x in xs] + [(x1, back), (x0, back)]


def wrap(name, x0, x1, z0, z1, mat, rect, lift=0.25, n=8):
    """A print that follows the bowed front."""
    obs = []
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        ya, yb = face(a) - lift, face(b) - lift
        u0, v0, u1, v1 = rect
        r = (u0 + (u1 - u0) * i / n, v0, u0 + (u1 - u0) * (i + 1) / n, v1)
        mid = ((a + b) / 2, (ya + yb) / 2, (z0 + z1) / 2)
        obs.append(geo.decal(name, math.hypot(b - a, yb - ya), z1 - z0, mid, (b - a, yb - ya, 0), (0, 0, 1), mat, r))
    return obs


def ring24(n=20):
    return [2 * math.pi * i / n for i in range(n)]


def wheel(m, x, y, z, r, h):
    """Knurled thumbwheel lying flat, axis up."""
    n = 60
    pts = [
        (x + (r - 0.45 * (i % 3 == 0)) * math.cos(2 * math.pi * i / n),
         y + (r - 0.45 * (i % 3 == 0)) * math.sin(2 * math.pi * i / n))
        for i in range(n)
    ]  # fmt: skip
    return geo.prism("wheel", pts, "z", z, z + h, m["blank"])


# --- 20-inch monitor -------------------------------------------------------

MW, MH, SEAM = 480.0, 412.0, 148.0
BOW = 1500.0  # the bezel is bowed sideways like the tube; radius, mm
OPEN = (416.0, 316.0, 9.0)  # width, height, centre above the bezel's middle
SCREEN = (386.0, 289.5)
TUBE = (7.0, 1500.0, 0.0)  # middle of the glass, its radius, no curve top to bottom (Trinitron): machines/b160l/sources.md
MZ, TILT, CHIN = 62.0, -3.0, -MH / 2


def bowed(obs, w=1.0):
    """Push things on the monitor's front back by the bow of the bezel at their x."""
    for ob in obs:
        for v in ob.data.vertices:
            v.co.y += w * v.co.x**2 / (2 * BOW)
    return obs


def shell(seg, arc, w=MW, h=MH, n=8):
    """Bezel loops from the glass outwards; front at y=0, +y is back. The bow fades out along the sides."""
    ow, oh, oz = OPEN

    def lp(w, h, r, y, cz=0.0, n=n):
        fade = min(1.0, max(0.0, 1 - (y - 25) / 90))
        return [(x, y + fade * x * x / (2 * BOW), z) for x, z in geo.rrect_n(w, h, r, seg, n, 0, cz)]

    loops = [lp(ow - 8, oh - 8, 2.5, 25, oz), lp(ow - 6, oh - 6, 2.5, 8, oz)]
    loops += [lp(ow - 1.6, oh - 1.6, 3, 1.4, oz), lp(ow + 0.8, oh + 0.8, 3.5, 0, oz)]
    for i, y in geo.edge_arc(5, arc):  # narrow rounded edge, then sides that widen a little
        loops.append(lp(w - 5 - 2 * i, h - 4 - 2 * i, max(9 - i * 0.6, 6), y))
    return loops, lp


def tilted(ob):
    """From the monitor's own axes (screen centre, seam at 0) to its place on the foot."""
    return geo.move(ob, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 150, CHIN))


def monitor(m, arts):
    ow, oh, oz = OPEN
    loops, lp = shell(6, 4)
    loops += [lp(MW, MH, 11, SEAM - 1), lp(MW - 2, MH - 2, 10, SEAM), lp(MW - 7, MH - 7, 9, SEAM)]
    loops += [lp(MW - 7, MH - 7, 9, SEAM + 8)]
    bez = geo.loft("bezel", loops, m["mon"], False, False)
    geo.shade(bez, math.radians(26))
    # the glass runs on into the bezel's wall, so the two meet on the tube's own curve
    seal = [[geo.Vector((x, geo.tube_y(x, z, oz, *TUBE) + dy, z)) for x, z in geo.rrect_n(w, h, r, 4, 12, 0, oz)]
            for w, h, r, dy in ((ow - 4, oh - 4, 2, -0.35), (ow - 12, oh - 11, 2, -0.35), (ow - 12.4, oh - 11.4, 2, 0.4))]  # black seal lying on the glass
    p = [bez, geo.loft("gasket", seal, m["dark"], False, False)]
    glass, edge = geo.crt_face(ow - 3, oh - 3, TUBE[1], TUBE[0], oz, SCREEN, m["screen"], m["tube"], 12, vert=TUBE[2], corner=1.5)
    p.append(edge)
    prof = [
        (SEAM + 2.5, 4, 0), (SEAM + 4, 1.5, 0), (SEAM + 7, 1, 0), (SEAM + 40, 5, 0),
        (SEAM + 58, 18, -1), (335, 84, -8), (380, 104, -10), (478, 120, -12), (489, 125, -12), (493, 134, -12),
    ]  # fmt: skip
    back = geo.loft("housing", [lp(MW - 2 * i, MH - 1.7 * i, 11 + i * 0.17, y, z, 1) for y, i, z in prof], m["mon"])
    slots = []
    for i in range(30):
        x = (i - 14.5) * 9
        slots.append(geo.box("s", (3.6, 86, 60), (x, 250, 134), m["dark"], 0))
        if i < 22:
            for s in (-1, 1):
                slots.append(geo.box("s", (80, 76, 3.4), (s * 192, 258, -84 + i * 8), m["dark"], 0))
    geo.cut(back, slots, m["dark"])
    geo.shade(back, math.radians(28))
    p.append(back)
    p += chinbar(m, arts)
    u, v = -MW / 2 + 57, CHIN + 26
    p.append(geo.box("bp", (63, 1.4, 14), (u, 0.45, v - 7), m["mon"], 0.4, 1))
    p.append(geo.decal("bpf", 61.5, 12.6, (u, -0.5, v), (1, 0, 0), (0, 0, 1), m["print"], arts["bmon"][0]))
    bowed(p[-2:])
    p += hpp.monitor_rear(m, arts, back)
    for ob in [*p, glass]:
        tilted(ob)
    # swivel neck, and a foot that is bowed in front and rises to the middle
    neck = [geo.xy([(q * math.cos(t), 146 + q * math.sin(t)) for t in ring24(48)], z)
            for q, z in ((84, 22), (84, 34), (88, 37), (88, 41), (94, 46), (102, 56), (104, 74))]  # fmt: skip
    p.append(geo.loft("neck", neck, m["mon"]))

    def foot(inset, z, n=16):
        w, y0, y1 = 150 - inset, 24 + inset, 322 - inset
        xs = [-w + 2 * w * i / n for i in range(n + 1)]
        return geo.xy([(x, y0 + 16 * (x / 150) ** 2) for x in xs] + [(w, y1), (-w, y1)], z)

    f = geo.loft(
        "foot", [foot(1.5, 0), foot(0, 1.5), foot(1, 18), foot(2.4, 20.6), foot(5, 21.8), foot(60, 26)], m["mon"]
    )
    geo.shade(f, math.radians(40))
    p.append(f)
    return p, glass


def chinbar(m, arts):
    """Control strip under the bezel. Positions are mm from its left end."""
    x0, _, w, _ = MONBAR
    z0, z1 = CHIN - 20, CHIN + 6
    pts = [(12, z1), (6, CHIN - 3), (6, z0 + 2), (8, z0), (120, z0 + 6), (120, z1)]
    bar = geo.loft("bar", [[(x0 + w * i / 12, a, b) for a, b in pts] for i in range(13)], m["mon"])
    geo.bevel(bar, 1.4, 2, 40)
    p, y = [bar], 6.0

    def bit(a, b, zz, h, mat="mon", out=1.6, bv=0.6, name="b"):
        p.append(geo.box(name, (b - a, 4, h), (x0 + (a + b) / 2, y + 2 - out, zz), m[mat], bv, 2))

    c = CHIN - 10
    p.append(geo.cylinder("rst", 1.4, y - 0.2, y + 1, "y", m["dark"], (x0 + 15, c + 2), 12))
    bit(28.4, 32.4, c, 4.4)
    for a in (58, 71, 84, 97, 110, 291):
        bit(a - 1.9, a + 1.9, c + 1, 2.0, "dark", 0.2, 0)
    for a, b in ((134, 158), (173, 190.3), (190.7, 208), (224, 241.8), (242.2, 260)):
        bit(a, b, c - 0.4, 4.6)
    bit(298, 338, CHIN - 17.6, 14, out=1.0)
    bit(302, 306, c - 0.4, 1.8, "monlens", 1.3, 0, "live_lamp_monitor")
    u0, v0, u1, v1 = arts["bar"][0]
    for i in range(13):  # the legends follow the bow in strips; no strip's middle lies on a hole, or the far version darkens it
        r = (u0 + (u1 - u0) * i / 13, v0, u0 + (u1 - u0) * (i + 1) / 13, v1)
        at = (x0 + w * (i + 0.5) / 13, y - 1.25, z0 + 4.4 + MONBAR[3] / 2)
        p.append(geo.decal("d_bar", w / 13, MONBAR[3], at, (1, 0, 0), (0, 0, 1), m["decal"], r))
    return bowed(p)


# --- keyboard --------------------------------------------------------------


def keyboard(m, arts):
    from machines.b160l import live as b160l_live

    keys, white = enhanced_keys(), arts["keys"]["white"]
    kb.assign(keys, arts["keys"])
    ox = -22.5 * kb.U / 2
    for k in keys:
        k.x += ox
    ang, zc, yc = 6.2, 31.5, 41.0
    t = math.tan(math.radians(ang))

    def top(y):
        return zc + (y - yc) * t

    hw, y0, y1 = 243.0, -80.0, 92.0
    # deck ends in a raised shelf at the back; a groove runs between the two shell halves
    prof = [(y0 + 1, 9), (y0 - 1, 11), (y0, top(y0) - 1), (y0 + 3, top(y0) + 1.6), (y0 + 7, top(y0) + 1.6)]
    prof += [(y0 + 9, top(y0 + 9)), (y1 - 9, top(y1 - 9)), (y1 - 6, top(y1) + 3.4), (y1, top(y1) + 2.4), (y1 + 1, 9)]
    body = geo.prism("kbcase", prof, "x", -hw, hw, m["kcase"])
    geo.bevel(body, 1.8, 3, 35)
    low = geo.prism("kblow", [(y0 + 3, 1.5), (y0, 4), (y0, 8), (y1, 8), (y1, 3), (y1 - 2, 1.5)], "x",
                    -hw + 1, hw - 1, m["kcase"])  # fmt: skip
    geo.bevel(low, 1, 2, 35)
    gap = geo.box("kbgap", (2 * hw - 5, y1 - y0 - 5, 3), (0, (y0 + y1) / 2, 7), m["dark"], 0)
    groups = {}
    for k in keys:
        cx = (k.x - ox + k.w / 2) / kb.U
        block = 0 if cx < 15 else 1 if cx < 18.4 else 2
        if k.y < 0:
            key = (block, "f", int((cx - 1.4) // 4.5) if block == 0 else 0)
        elif block == 1:
            key = (1, int(k.y / kb.U + 0.1) // 2 if k.y < 3 * kb.U - 1 else (3, int(k.y / kb.U + 0.1)))
            key = (1, "nav") if k.y < 1.5 * kb.U else (1, "arrow", k.y > 3.5 * kb.U)
        elif block == 0 and k.y > 3.5 * kb.U:
            key = (0, "low", 0 if cx < 2 else 2 if cx > 13 else 1)
        else:
            key = (block, "m")
        groups.setdefault(key, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -9, 20), ang, yc, zc)], m["dark"])
    capo = kb.caps("caps", keys, {"a": m["key"]}, white, TOPCUT, 9.6, seg=2, skirt=False)
    lamps = b160l_live.key_lamps(capo, keys, m["keylens"])
    for ob in (capo, *lamps):
        geo.move(ob, (0, 0, -4.4))
        kb.tilt_onto(ob, ang, yc, zc)
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    yy = yc + kb.U * 0.5 + 9
    tag = mark(m, arts, "kbtag", KBTAG[1], (ox + 20.5 * kb.U, yy, top(yy) + 0.25), (1, 0, 0), up)
    return [body, low, gap, capo, tag, *lamps]


# --- mouse -----------------------------------------------------------------


def mouse_outline(k=1.0, n=48):
    """Egg, squarer at the cable end (+y), leaning to the right; k scales it."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        x = 32 * math.copysign(abs(c) ** (0.7 if s > 0 else 0.88), c)
        y = 57 * math.copysign(abs(s) ** (0.76 if s > 0 else 0.95), s)
        x *= 1 - 0.0016 * max(0, y) - 0.0004 * max(0, -y)
        out.append((k * (x + 0.0011 * (y - 10) ** 2 - 1.5), k * y))
    return out


def dome(k, y):
    """Mouse height at outline scale k: highest a little behind the middle."""
    ridge = 36 - 0.0042 * (y + 12) ** 2
    return 8 + (ridge - 8) * max(0.0, 1 - k**2.7) ** (1 / 2.1)


def mouse(m, arts):
    loops = [geo.xy(mouse_outline(0.93), 1), geo.xy(mouse_outline(0.98), 2.5), geo.xy(mouse_outline(1), 6)]
    for k in (1, 0.995, 0.98, 0.955, 0.92, 0.87, 0.8, 0.7, 0.57, 0.42, 0.26, 0.1):
        loops.append(geo.xy(mouse_outline(k), lambda x, y, k=k: dome(k, y)))
    body = geo.loft("mbody", loops, m["mouse"])

    def over(y):
        return dome(abs(y) / 57, y)

    ys = [4 + 5.6 * i for i in range(10)]
    split = [(y, over(y) - 1.3) for y in ys] + [(62, 9), (62, 60), (4, 60)]
    geo.cut(body, [geo.prism("g", split, "x", 0.2, 1.0, m["dark"])], m["dark"])
    arc = [(-40, -4.0), (-24, 1.4), (-10, 3.6), (0, 4.0), (10, 3.6), (24, 1.4), (40, -4.0)]
    seam = arc + [(x, y - 0.8) for x, y in reversed(arc)]
    geo.cut(body, [geo.prism("g", seam, "z", 14, 60, m["dark"])], m["dark"])
    geo.shade(body, math.radians(38))
    x, y = -13, 32
    z = dome(math.hypot(x / 30, y / 57), y)
    p = [body, mark(m, arts, "hplogo", 6, (x, y, z + 1.1), (1, 0, 0.2), (0, 1, -0.5))]
    p.append(geo.cylinder("boot", 2.6, 52, 62, "y", m["cable"], (0.6, 11), 14, 0.6))
    return p


# --- silhouettes for the far version ----------------------------------------


def far_unit(m):
    c = m["case"]
    return [
        geo.prism("f", plan(-W / 2, W / 2, 0, B, 6), "z", 2, 94, c),
        geo.prism("f", plan(-W / 2, 203, 13, B, 6), "z", 94, H, c),
    ]


def far_monitor(m):
    loops, lp = shell(2, 1, n=4)
    loops += [lp(MW, MH, 11, SEAM), lp(MW - 10, MH - 8, 11, SEAM + 40), lp(MW - 168, MH - 143, 26, 335, -8)]
    loops += [lp(MW - 250, MH - 212, 30, 493, -12)]
    bar = [(x, 7.5 + x * x / (2 * BOW)) for x in (-169, -85, 0, 85, 169)] + [(169, 120), (-169, 120)]
    p = [geo.loft("f", loops, m["mon"]), geo.prism("f", bar, "z", CHIN - 19, CHIN + 1, m["mon"])]
    for o in p:
        geo.move(o, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 150, CHIN))
    p.append(geo.prism("f", [(-150, 40), (0, 24), (150, 40), (150, 322), (-150, 322)], "z", 0, 23, m["mon"]))
    p.append(geo.box("f", (180, 180, 36), (0, 146, 23), m["mon"], 0))
    return p


def far_keyboard(m):
    ob = geo.prism("f", [(-243, -81), (243, -81), (243, 93), (-243, 93)], "z", 2, 30, m["kcase"])
    for v in ob.data.vertices:
        if v.co.z > 10:
            v.co.z = 25 + (v.co.y + 81) * 0.108
    return [ob]


def far_mouse(m):
    lo = [geo.xy(mouse_outline(q, 14), z) for q, z in ((0.97, 2), (1, 9), (0.8, 24), (0.4, 33))]
    return [geo.loft("f", lo, m["mouse"])]
