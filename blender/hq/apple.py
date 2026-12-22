"""Apple parts: Macintosh M0001 case, M0110 keyboard, M0100 mouse and their cords.

MEASURED  computer 13.6 x 9.6 x 10.9 in (published specification, everymac.com); keyboard
          width 13 1/4 in (Computer History Museum 102672987); mouse body 97 x 62 mm
          (Museums Victoria 1223787), its height 37 mm from the owner's guide 030-0687-B, page 150.
SCALED    front, rear, flank, top and underside from square-on seller photos of an M0001P
          case and of an M0001 (shape only; its Plus parts are left out); badge from Commons
          "Macintosh 128K - Badge direct"; keyboard depth, bevels and key block from seller
          photos of an M0110 by the 19.05 mm key pitch.
ESTIMATED picture area, screen recess depth, mouse flanks, the
          keyboard's lower shell, all small relief.

          The back, its plugs and the cord sockets have their own source list in mac_rear.py.

The rear plate says "Macintosh" as on the first 1984 machines; later ones read "128K".
"""

import math

import geo
import keyboard as kb
import mac_rear
import pipeline as pl
from apple_art import TOPCUT, m0110_keys
from parts import mark

W, D, H = 244.0, 277.0, 345.0
OZ = 231.0  # centre of the screen opening
RASTER = (174.0, 116.2)  # 512 x 342 square pixels
TUBE = (10.0, 500.0)  # middle of the glass and its radius, curved both ways: machines/mac128k.sources.md


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#c9bf9f", 0.56, normal=0.55, **g),
        "key": pl.material("key", "#867f70", 0.5, tex=f"{a}/m0110.png"),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/apple_print.png"),
        **{n: pl.material(n, c, 0.5) for n, c in mac_rear.SWATCH.items()},  # folded into "print" by the machine
        "taupe": pl.material("taupe", "#8d8778", 0.55, normal=0.6, **g),
        "steel": pl.material("steel", "#c9c6bb", 0.32, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/apple_decals.png", blend=True),
        "screen": pl.material("screen", "#1c211f", 0.12),
        "tube": pl.material("tube", "#2e312f", 0.12),
    }


def barrel(w, h, r, y, k=1.0, cz=OZ):
    """Rounded opening with gently bowed sides, like the face of a small tube."""
    out = []
    for x, z in geo.rrect_n(w, h, r, 5, 12):
        bx = x + math.copysign(2.6 * k * (1 - (2 * z / h) ** 2), x) * min(1, abs(2 * x / w)) ** 6
        bz = z + math.copysign(3.0 * k * (1 - (2 * x / w) ** 2), z) * min(1, abs(2 * z / h)) ** 6
        out.append(geo.Vector((bx, y, cz + bz)))
    return out


# --- computer ----------------------------------------------------------------

TOP = math.tan(math.radians(6.7))
CH0, CH1 = (250.0, 316.8), (277.0, 260.0)  # chamfer at the top of the back (y, z)
LEAN = -7.6  # the back tucks in toward the desk


def bezel(m):
    """Front frame: bevelled slab with the screen recess, and the foot set back under it."""

    def lp(dx, zt, zb, r, y):
        w, h = W - 2 * dx, zt - zb
        return geo.xz(geo.rrect(w, h, r, 4, 0, (zt + zb) / 2), y)

    slab = geo.loft("bezel", [lp(6, H - 12.5, 57.5, 3, 0), lp(0, H, 45, 8, 6), lp(0, H, 45, 8, 18.6)], m["case"])
    geo.bevel(slab, 1.1, 2, 12)
    # recess: square at the face, tube-shaped at the bottom
    rec = [
        [geo.Vector((x, y, OZ + 0.3 + z)) for x, z in geo.rrect_n(w, h, r, 5, 12)]
        for w, h, r, y in ((212, 172, 6.5, -4), (204, 164.5, 6, 0))
    ]
    geo.cut(slab, [geo.loft("s", [*rec, barrel(188, 149, 13, 15), barrel(186, 147, 12, 16.4)], None)], m["case"])
    geo.cut(slab, [geo.loft("s", [barrel(186, 147, 12, 14), barrel(186, 147, 12, 30)], None)], m["dark"])
    # floppy mouth: a shallow funnel, wider where the fingers go
    q = [((-6.5, 68, 97.8, 109.4), (3, 69, 101.4, 107), 5.5), ((59.5, 101.6, 92.8, 116.2), (66, 97.5, 97.8, 108.6), 6)]
    for (a0, a1, b0, b1), (c0, c1, d0, d1), dep in q:
        k = 1.0 / dep
        o = [
            (a0 - (c0 - a0) * k, a1 + (a1 - c1) * k, b0 - (d0 - b0) * k, b1 + (b1 - d1) * k, -1),
            (c0, c1, d0, d1, dep),
        ]
        lps = [[geo.Vector(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))] for x0, x1, z0, z1, y in o]
        tool = geo.loft("s", lps, None)
        geo.bevel(tool, 0.9, 2, 30)
        geo.cut(slab, [tool], m["case"])
    geo.cut(slab, [geo.box("s", (63.5, 30, 4.6), (34.75, 16, 101.9), None, 0)], m["dark"])
    geo.cut(slab, [geo.box("s", (25, 30, 9.6), (78.5, 16, 98.4), None, 0)], m["dark"])
    geo.cut(slab, [geo.cylinder("s", 0.85, -2, 12, "y", None, (99.6, 101), 10)], m["dark"])
    geo.cut(slab, [geo.box("s", (15.6, 1.4, 15.6), (-91.3, 0, 74.4), None, 0)], m["case"])
    # brightness wheel and air slots under the overhang
    geo.cut(slab, [geo.box("s", (17, 11, 12), (-94, 15, 39), None, 0)], m["dark"])
    geo.cut(slab, [geo.box("s", (1.6, 10, 9), (3 + 4.1 * i, 13.6, 41), None, 0) for i in range(25)], m["dark"])
    # foot
    arc = [(22 + 12 * math.sin(a), 33 + 12 * math.cos(a)) for a in (0, 0.31, 0.63, 0.94, 1.26, 1.57)]
    prof = [(20, 50), (20, 45), *arc, (34, 6.5), (35.5, 5), (50.2, 5), (50.2, 50)]
    foot = geo.prism("foot", prof, "x", -W / 2 + 0.6, W / 2 - 0.6, m["case"])
    # the bezel's underside carried back over the foot, up to the seam
    c8 = [(W / 2 - 8 + 8 * math.cos(a), 53 - 8 * math.sin(a)) for a in (0, 0.39, 0.79, 1.18, 1.57)]
    u = [*c8, *[(-x, z) for x, z in reversed(c8)]]
    arm = [
        geo.xz([(W / 2, zt), *u, (-W / 2, zt)], y)
        for y, zt in ((18.2, 58.3), (43, 58.3), (46.7, 57.3), (49.3, 55.2), (50.2, 53.2))
    ]
    arm = geo.loft("arm", arm, m["case"])
    geo.shade(arm)
    # phone-plug jack in its shallow tray
    geo.cut(foot, [geo.box("s", (39, 3, 18.5), (72.8, 34, 14.6), None, 1.2, 2)], m["case"])
    geo.cut(foot, [geo.box("s", (10.4, 26, 10.4), (83, 34, 20.6), None, 0)], m["dark"])
    wheel = geo.cylinder("wheel", 12, -101.5, -87, "x", m["taupe"], (15, 54.5), 28)
    return [slab, foot, arm, wheel]


def on_back(ob):
    """Built on an upright plane y=277, then leaned with the back of the case."""
    return geo.move(ob, (0, 0, 0), (LEAN, 0, 0), (0, CH1[0], CH1[1]))


def shell(m, arts):
    """Rear bucket: one sloping block with the grip, vents and the leaning back."""
    c, d = m["case"], m["dark"]
    hw = W / 2 - 0.5
    top0 = 343.6
    prof = [
        (12, 59.3),
        (12, top0),
        CH0,
        CH1,
        (243, 5),
        (50.9, 5),
        (50.9, 53.2),
        (49.9, 55.8),
        (47.4, 58.1),
        (43.2, 58.95),
    ]
    ob = geo.prism("shell", prof, "x", -hw, hw, c)
    geo.bevel(ob, 4.2, 4, 18)
    geo.cut(ob, [geo.box("s", (206, 40, 166), (0, 12, OZ - 82), None, 0)], d)
    geo.cut(ob, [geo.box("s", (112, 60, 26), (45, 14, 90), None, 0)], d)
    parts = [ob]
    # grip: open to the back, running on under the bar
    fl = 262.0
    well = geo.hull("s", [(-44, 163, fl), (44, 163, fl), (44, 300, fl - 3), (-44, 300, fl - 3)],
                    [(-53, 163, 350), (53, 163, 350), (53, 300, 350), (-53, 300, 350)], None, 3.5, 3)  # fmt: skip
    geo.cut(ob, [well], c)
    under = geo.hull("s", [(-44, 112, fl), (44, 112, fl), (44, 176, fl), (-44, 176, fl)],
                     [(-49, 112, 303), (49, 112, 303), (49, 176, 303), (-49, 176, 303)], None, 3, 2)  # fmt: skip
    geo.cut(ob, [under], c)
    parts.append(geo.box("grille", (72, 1.2, 27), (0, 113.2, fl + 5), d, 0))
    parts += [geo.box("bar", (2.6, 1.6, 27), (-33 + 6 * i, 114.2, fl + 5), c, 0) for i in range(12)]
    zt = top0 - (145 - 12) * (top0 - CH0[1]) / (CH0[0] - 12)
    slope = -math.degrees(math.atan((top0 - CH0[1]) / (CH0[0] - 12)))

    def lay(o, y, x=0.0):
        return geo.move(o, (x, y, zt - (y - 145) * math.tan(math.radians(-slope))), (slope, 0, 0))

    geo.cut(ob, [lay(geo.box("s", (100, 35, 3), (0, 0, -0.55), None, 0), 144.5)], c)
    parts += [lay(geo.box("rib", (99.4, 0.95, 0.5), (0, 0, -0.65), c, 0), 128.6 + 1.6 * i) for i in range(21)]
    # top vents: a shallow panel of 47 slots each side
    pan = [lay(geo.box("s", (51, 211, 4), (0, 0, -0.45), None, 0), 136, s * 88) for s in (-1, 1)]
    geo.cut(ob, pan, c)
    slots = [
        lay(
            geo.move(geo.box("s", (44.5, 1.5, 7), (0, 0, -4.4), None, 0), rot=(38, 0, 0)), 136 + 4.35 * (i - 23), s * 88
        )
        for s in (-1, 1)
        for i in range(47)
    ]
    geo.cut(ob, slots, c)
    # six slots each side of the chamfer
    cy, cz = CH1[0] - CH0[0], CH1[1] - CH0[1]
    ln = math.hypot(cy, cz)
    a = -math.degrees(math.atan2(-cz, cy))
    cuts = []
    for s in (-1, 1):
        for i in range(6):
            t = 0.27 + 0.105 * i
            b = geo.box("s", (43, 1.6, 18), (0, 0, -9), None, 0)
            cuts.append(geo.move(b, (s * 86.5, CH0[0] + cy * t, CH0[1] + cz * t), (a, 0, 0)))
    geo.cut(ob, cuts, d)
    del ln
    # five long slots low on each flank
    geo.cut(
        ob, [geo.box("s", (9, 169, 1.5), (s * hw, 148.5, 9 + 4.3 * i), None, 0) for s in (-1, 1) for i in range(5)], d
    )
    # joint between bezel and bucket
    ring = geo.prism("gap", geo.rrect(W - 0.6, 285.2, 5, 4, 0, 343.3 - 142.6), "y", 18.3, 19.25, d)
    geo.cut(ring, [geo.box("s", (214, 20, 262), (0, 19, 70), None, 0)], d)
    low = [
        (18.3, 57),
        (18.3, 59.6),
        (43.6, 59.6),
        (48, 58.4),
        (50.4, 56),
        (51.6, 53),
        (51.6, 5.6),
        (49, 5.6),
        (49, 52),
        (46, 57),
    ]
    parts += [ring, geo.prism("gap", low, "x", -W / 2 + 1.1, W / 2 - 1.1, d)]
    parts += mac_rear.back(m, arts, ob, on_back)
    for s in (-1, 1):
        parts += [geo.cylinder("foot", 8, 0, 5.4, "z", m["taupe"], (s * 98, y), 18, 0.6) for y in (72, 222)]
    return parts


def seal(m):
    """Black rubber lying on the glass, and the sleeve behind the bezel that reaches back to its corners."""

    def on(w, h, r, dy):
        return [geo.Vector((p.x, geo.tube_y(p.x, p.z, OZ, *TUBE) + dy, p.z)) for p in barrel(w, h, r, 0)]

    ring = [on(190, 153, 13, -0.35), on(181, 142, 11, -0.35), on(180.6, 141.6, 11, 0.4)]
    sleeve = [barrel(186.6, 147.6, 12, 16), barrel(186.6, 147.6, 12, 27)]
    return [geo.loft("seal", ring, m["dark"], False, False), geo.loft("seal", sleeve, m["dark"], False, False)]


def macintosh(m, arts):
    """The computer; returns its parts and the picture tube."""
    parts = [*bezel(m), *shell(m, arts)]
    glass, edge = geo.crt_face(193, 160, TUBE[1], TUBE[0], OZ, RASTER, m["screen"], m["tube"], corner=3.0)
    parts.append(edge)
    parts += seal(m)
    parts += mac_rear.phone_socket(m, 83, 25.8, 40.5, -1)
    parts.append(mark(m, arts, "front", 14.6, (-91.3, 0.55, 82.2)))
    parts.append(mark(m, arts, "i_sun", 10.5, (-88, 33.85, 23)))
    parts.append(mark(m, arts, "i_keys", 11, (65, 35.4, 25.5)))
    return parts, glass


# --- keyboard M0110 ------------------------------------------------------------

KW, KD = 336.0, 146.0
SOCKET = -108.5  # x of the cord socket at the back
KANG = 5.5


def keyboard(m, arts):
    """Built flat with the lower shell's floor at z=0, then tilted onto its inset foot."""
    keys = m0110_keys()
    kb.assign(keys, arts["m0110"])
    ox = -14.5 * kb.U / 2
    for k in keys:
        k.x += ox
    ky = KD / 2 - 23.5  # top edge of the number row

    def lp(dx, dy, r, z):
        return geo.xy(geo.rrect(KW - 2 * dx, KD - 2 * dy, r, 5), z)

    low = geo.loft("klow", [lp(3, 3, 9, 0), lp(0.6, 0.6, 11, 3), lp(0, 0, 11, 6), lp(0, 0, 11, 12.4)], m["case"])
    gap = geo.loft("kgap", [lp(1.3, 1.3, 10, 12), lp(1.3, 1.3, 10, 14)], m["dark"])
    top = geo.loft("ktop", [lp(0, 0, 11, 13.4), lp(0, 0, 11, 24), lp(5.5, 13.5, 4, 33.5)], m["case"])
    geo.bevel(top, 1.3, 3, 16)
    main = [k for k in keys if k.y < 3.5 * kb.U]
    last = [k for k in keys if k.y > 3.5 * kb.U]
    for grp in (main, last):
        w = kb.well(grp, 19, 50, 0.35)
        geo.move(w, (0, ky, 0))
        geo.cut(top, [w], m["dark"])
    capo = kb.caps("caps", keys, {"a": m["key"]}, arts["m0110"]["white"], TOPCUT, 11.4, 1.0, fine=True,
                   sculpt={1: (2.4, 9), 2: (0.9, 5), 3: (0.0, 0), 4: (0.4, -5)})  # fmt: skip
    geo.move(capo, (0, ky, 28.6))
    parts = [low, gap, top, capo]
    ax, ay = ox + kb.U / 2, ky - 4.5 * kb.U
    geo.cut(top, [geo.box("s", (16.4, 16.4, 1.4), (ax, ay, 33.0), None, 0)], m["case"])
    parts.append(mark(m, arts, "apple", 15, (ax, ay, 33.1), (1, 0, 0), (0, 1, 0)))
    for p in parts:
        geo.move(p, (0, 0, 9), (KANG, 0, 0), (0, -KD / 2, 0))
    r = KD / 2
    base = geo.hull("kbase", [(-KW / 2 + 15, -r + 13, 1), (KW / 2 - 15, -r + 13, 1), (KW / 2 - 15, r - 9, 1), (-KW / 2 + 15, r - 9, 1)],
                    [(-KW / 2 + 13, -r + 11, 11.4), (KW / 2 - 13, -r + 11, 11.4), (KW / 2 - 13, r - 8, 24), (-KW / 2 + 13, r - 8, 24)],
                    m["case"], 1.5)  # fmt: skip
    box = geo.box("kbox", (82, 10, 17), (-86, r - 5, 3), m["case"], 1.5, 2)
    geo.cut(box, [geo.box("s", (13.6, 30, 18), (SOCKET, r, 5.6), None, 0)], m["case"])
    geo.cut(base, [geo.box("s", (13.6, 24, 18), (SOCKET, r - 14, 5.6), None, 0)], m["case"])
    geo.cut(box, [geo.hull("s", [(-88, r - 7, 6), (-50, r - 7, 6), (-50, r + 1, 4.6), (-88, r + 1, 4.6)],
                           [(-88, r - 7, 11), (-50, r - 7, 11), (-50, r + 1, 11.6), (-88, r + 1, 11.6)], None)], m["case"])  # fmt: skip
    geo.cut(box, [geo.box("s", (37, 12, 4), (-69, r - 8, 6.6), None, 0)], m["dark"])  # clamp for the lock cable
    parts += [base, box, *mac_rear.phone_socket(m, SOCKET, 12.6, r - 1.2)]
    for n, x in (("i_lock", -39.0), ("i_mac", -136.0)):
        parts.append(mark(m, arts, n, 9.6, (x, r - 8.4, 12.4), (-1, 0, 0), (0, 0.06, 1)))
    return parts


# --- mouse M0100 -----------------------------------------------------------------


def mouse(m, arts):
    """Boxy mouse: rounded sides, bevels front and back, one wide button."""
    w, ln = 62.0, 97.0

    def lp(dx, y0, y1, r, z):
        pts = geo.rrect(w - 2 * dx, (ln / 2 - y1) - (-ln / 2 + y0), r, 4, 0, (y0 - y1) / 2)
        return geo.xy(pts, z)

    low = geo.loft(
        "mlow", [lp(3, 3, 3, 6, 1), lp(0.4, 0.4, 0.4, 7, 4), lp(0, 0, 0, 7, 6), lp(0, 0, 0, 7, 12)], m["case"]
    )
    gap = geo.loft("mgap", [lp(0.8, 0.8, 0.8, 6.5, 11), lp(0.8, 0.8, 0.8, 6.5, 13.4)], m["dark"])
    top = geo.loft("mtop", [lp(0, 0, 0, 7, 12.8), lp(0.5, 0.5, 0.5, 7, 21.5),
                            lp(5, 13, 6.5, 3, lambda x, y: 36.7 - 0.02 * max(0, y))], m["case"])  # fmt: skip
    geo.bevel(top, 1.6, 3, 14)
    cx, cy, bw, bl = 0, ln / 2 - 23.5, 39.5, 29.5
    geo.cut(top, [geo.box("s", (bw + 1.4, bl + 1.4, 20), (cx, cy, 28.2), None, 1.4, 2)], m["dark"])
    btn = geo.box("btn", (bw, bl, 9), (0, 0, -8.2), m["taupe"], 1.3, 3)
    geo.move(btn, (cx, cy, 36.5), (-1.2, 0, 0))
    geo.cut(top, [geo.box("s", (10.6, 10.6, 1.0), (-13, -ln / 2 + 22.5, 36.35), None, 0)], m["case"])
    parts = [low, gap, top, btn, mark(m, arts, "apple", 9.6, (-13, -ln / 2 + 22.5, 36.45), (1, 0, 0), (0, 1, 0))]
    for i in range(6):
        parts.append(
            geo.cylinder(
                "relief",
                5.2 - 0.35 * i,
                ln / 2 - 1 + 3.4 * i,
                ln / 2 + 1.4 + 3.4 * i,
                "y",
                m["cable"],
                (0, 14),
                12,
                0.4,
            )
        )
    parts.append(geo.cylinder("relin", 2.7, ln / 2 - 2, ln / 2 + 22, "y", m["cable"], (0, 14), 10))
    return parts


def helix(pts, big, turns, per=12):
    """Points of a coiled cord wound round the smooth path through pts."""
    path = []
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(24):
            t = s / 24
            path.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    path.append(p[-2])
    run = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    out, j, steps = [], 0, turns * per
    for i in range(steps + 1):
        s = run[-1] * i / steps
        while j < len(run) - 2 and run[j + 1] < s:
            j += 1
        f = (s - run[j]) / max(run[j + 1] - run[j], 1e-6)
        q, t = path[j].lerp(path[j + 1], f), (path[j + 1] - path[j]).normalized()
        u = t.cross(geo.Vector((0, 0, 1))).normalized()
        v = u.cross(t)
        a = 2 * math.pi * i / per
        out.append(q + u * big * math.cos(a) + v * big * math.sin(a))
    return out


def coil(name, pts, big, wire, turns, mat, n=6, per=12):
    """Coiled cord: a tube along the helix. Used by other machines too."""
    return geo.tube(name, helix(pts, big, turns, per), wire, mat, n, 1)
