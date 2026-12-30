"""Apple parts: Macintosh M0001 case, M0110 keyboard, M0100 mouse and their cords.

MEASURED  computer 13.6 x 9.6 x 10.9 in (published specification, everymac.com); keyboard
          width 13 1/4 in (Computer History Museum 102672987); mouse body 97 x 62 mm
          (Museums Victoria 1223787), its height 37 mm from the owner's guide 030-0687-B, page 150.
SCALED    side profile, front, back and top: cameras fitted to two flank photos and two photos of the
          back, front and top flattened (seller photos and video, M0001 and M0001P cases); the numbers
          are in machines/mac128k/sources.md; badge from Commons
          "Macintosh 128K - Badge direct"; keyboard depth, bevels and key block from seller
          photos of an M0110 by the 19.05 mm key pitch.
ESTIMATED picture area, screen recess depth, mouse flanks, the
          keyboard's lower shell, all small relief.

          The back, its plugs and the cord sockets have their own source list in mac128k/rear.py.

The rear plate says "Macintosh" as on the first 1984 machines; later ones read "128K".
"""

import math

import geo
import keyboard as kb
from machines.mac128k import rear as mac_rear
import pipeline as pl
from apple_art import TOPCUT, m0110_keys
from parts import mark

W, D, H = 244.0, 276.0, 345.0
OZ = 237.5  # centre of the screen opening, before the front leans
RASTER = (174.0, 116.2)  # 512 x 342 square pixels
LIP = 56.0  # lower edge of the front frame
JACK = (88.0, 27.5)  # keyboard socket in the foot: x, z
TUBE = (10.0, 500.0)  # middle of the glass and its radius, curved both ways: machines/mac128k/sources.md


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

CH0, CH1 = (248.5, 325.0), (D, 278.5)  # chamfer at the top of the back (y, z); the back itself is upright
TILT = -6.5  # the front frame and all that hangs on it lean back


def tilt(ob):
    """Front parts are built upright, then leaned about the lower edge of the frame."""
    return geo.move(ob, (0, 0, 0), (TILT, 0, 0), (0, 0, LIP))


def leaned(y, z):
    """Where a point (depth, height) of the upright front ends up."""
    c, s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    return y * c - (z - LIP) * s, LIP + y * s + (z - LIP) * c


def upright(y, z):
    """The other way round: a point of the case in the frame of the upright front."""
    c, s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    return y * c + (z - LIP) * s, LIP - y * s + (z - LIP) * c


def bezel(m):
    """Front frame: bevelled slab with the screen recess, and the foot set back under it."""

    def lp(dx, zt, zb, r, y):
        w, h = W - 2 * dx, zt - zb
        return geo.xz(geo.rrect(w, h, r, 4, 0, (zt + zb) / 2), y)

    top = 347.0
    slab = geo.loft(
        "bezel", [lp(6, top - 12.5, LIP + 12.5, 3, 0), lp(0, top, LIP, 8, 6), lp(0, top, LIP, 8, 17)], m["case"]
    )
    geo.bevel(slab, 1.1, 2, 12)
    # recess: square at the face, tube-shaped at the bottom
    rec = [
        [geo.Vector((x, y, OZ + 0.3 + z)) for x, z in geo.rrect_n(w, h, r, 5, 12)]
        for w, h, r, y in ((212, 164.5, 6.5, -4), (204, 157, 6, 0))
    ]
    geo.cut(slab, [geo.loft("s", [*rec, barrel(188, 145, 13, 15), barrel(186, 143, 12, 16.4)], None)], m["case"])
    geo.cut(slab, [geo.loft("s", [barrel(186, 143, 12, 14), barrel(186, 143, 12, 30)], None)], m["dark"])
    # floppy mouth: a shallow funnel, wider where the fingers go
    q = [
        ((-6.5, 68, 108.8, 120.4), (3, 69, 112.4, 118), 5.5),
        ((59.5, 101.6, 103.8, 127.2), (66, 97.5, 108.8, 119.6), 6),
    ]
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
    geo.cut(slab, [geo.box("s", (63.5, 30, 4.6), (34.75, 16, 112.9), None, 0)], m["dark"])
    geo.cut(slab, [geo.box("s", (25, 30, 9.6), (78.5, 16, 109.4), None, 0)], m["dark"])
    geo.cut(slab, [geo.cylinder("s", 0.85, -2, 12, "y", None, (99, 110), 10)], m["dark"])
    geo.cut(slab, [geo.prism("s", geo.rrect(15.6, 15.6, 1.6, 4, -93, 93.2), "y", -0.7, 0.7, None)], m["case"])
    # foot, upright on the desk
    arc = [(24 + 9 * math.sin(a), 43.5 + 9 * math.cos(a)) for a in (0, 0.31, 0.63, 0.94, 1.26, 1.57)]
    prof = [(20, 62), (20, 52.9), *arc, (33, 6.5), (34.5, 5), (55.2, 5), (53.4, 62)]
    foot = geo.prism("foot", prof, "x", -W / 2 + 0.4, W / 2 - 0.4, m["case"])
    geo.bevel(foot, 1.5, 2, 40)
    # the frame's underside carried back over the foot, up to the seam
    c8 = [(W / 2 - 8 + 8 * math.cos(a), LIP + 8 - 8 * math.sin(a)) for a in (0, 0.39, 0.79, 1.18, 1.57)]
    u = [*c8, *[(-x, z) for x, z in reversed(c8)]]
    arm = [
        geo.xz([(W / 2, zt), *u, (-W / 2, zt)], y)
        for y, zt in ((16.6, 75.8), (45.6, 75.8), (49.2, 74.8), (51.6, 72.5), (52.3, 69.5))
    ]
    arm = geo.loft("arm", arm, m["case"])
    geo.shade(arm)
    wheel = geo.cylinder("wheel", 12, -103, -85, "x", m["taupe"], (20.5, 65.6), 28)
    for o in (slab, arm, wheel):
        tilt(o)
    # brightness wheel and air slots under the overhang
    for o in (slab, arm, foot):
        slots = [geo.box("s", (1.6, 17, 14), (-9 + 4.1 * i, 19.5, 49), None, 0) for i in range(30) if i not in (21, 25)]
        geo.cut(o, [tilt(t) for t in [geo.box("s", (20.4, 13, 15), (-94, 20, 48), None, 0), *slots]], m["dark"])
    # phone-plug jack in its shallow tray
    geo.cut(foot, [geo.box("s", (41, 3, 18.5), (79, 33, 16), None, 1.2, 2)], m["case"])
    geo.cut(foot, [geo.box("s", (10.4, 26, 10.4), (JACK[0], 33, JACK[1] - 5.2), None, 0)], m["dark"])
    return [slab, foot, arm, wheel]


def shell(m, arts):
    """Rear bucket: one sloping block with the grip and the vents; the back stands upright."""
    c, d = m["case"], m["dark"]
    hw = W / 2 - 0.5
    front = (17.7, 346.3), (17.7, 76.9), (45.8, 76.9), (49.9, 75.7), (52.5, 73.1), (53.4, 69.6)
    ft, *step = [leaned(*q) for q in front]
    prof = [step[0], ft, CH0, CH1, (D, 5), (56.1, 5), *step[:0:-1]]
    ob = geo.prism("shell", prof, "x", -hw, hw, c)
    geo.bevel(ob, 4.2, 4, 18)
    geo.cut(ob, [tilt(geo.box("s", (206, 40, 166), (0, 12, OZ - 82), None, 0))], d)
    geo.cut(ob, [tilt(geo.box("s", (112, 60, 26), (45, 14, 101), None, 0))], d)
    parts = [ob]
    # grip: open to the back, running on under the bar
    fl = 278.0
    well = geo.hull("s", [(-44, 173, fl), (44, 173, fl), (44, 300, fl - 3), (-44, 300, fl - 3)],
                    [(-53, 173, 360), (53, 173, 360), (53, 300, 360), (-53, 300, 360)], None, 3.5, 3)  # fmt: skip
    geo.cut(ob, [well], c)
    under = geo.hull("s", [(-44, 126, fl), (44, 126, fl), (44, 186, fl), (-44, 186, fl)],
                     [(-49, 126, 309), (49, 126, 309), (49, 186, 309), (-49, 186, 309)], None, 3, 2)  # fmt: skip
    geo.cut(ob, [under], c)
    parts.append(geo.box("grille", (72, 1.2, 27), (0, 127.2, fl + 3), d, 0))
    parts += [geo.box("bar", (2.6, 1.6, 27), (-33 + 6 * i, 128.2, fl + 3), c, 0) for i in range(12)]
    fall = (ft[1] - CH0[1]) / (CH0[0] - ft[0])
    slope = -math.degrees(math.atan(fall))

    def lay(o, y, x=0.0):
        return geo.move(o, (x, y, ft[1] - (y - ft[0]) * fall), (slope, 0, 0))

    geo.cut(ob, [lay(geo.box("s", (100, 32, 3), (0, 0, -0.55), None, 0), 157.5)], c)
    parts += [lay(geo.box("rib", (99.4, 0.95, 0.5), (0, 0, -0.65), c, 0), 142.8 + 1.45 * i) for i in range(21)]
    # top vents: a shallow panel of 44 slots each side
    pan = [lay(geo.box("s", (51, 179, 4), (0, 0, -0.45), None, 0), 149.5, s * 88) for s in (-1, 1)]
    geo.cut(ob, pan, c)
    slots = [
        lay(
            geo.move(geo.box("s", (44.5, 1.5, 7), (0, 0, -4.4), None, 0), rot=(38, 0, 0)),
            149.5 + 3.94 * (i - 21.5),
            s * 88,
        )
        for s in (-1, 1)
        for i in range(44)
    ]
    geo.cut(ob, slots, c)
    # six slots each side of the chamfer
    cy, cz = CH1[0] - CH0[0], CH1[1] - CH0[1]
    a = -math.degrees(math.atan2(-cz, cy))
    cuts = []
    for s in (-1, 1):
        for i in range(6):
            t = 0.27 + 0.105 * i
            b = geo.box("s", (43, 1.6, 18), (0, 0, -9), None, 0)
            cuts.append(geo.move(b, (s * 86.5, CH0[0] + cy * t, CH0[1] + cz * t), (a, 0, 0)))
    geo.cut(ob, cuts, d)
    # five long slots low on each flank
    geo.cut(
        ob,
        [geo.box("s", (9, 195, 1.5), (s * hw, 167, 17 + 4.55 * i), None, 0) for s in (-1, 1) for i in range(5)],
        d,
    )
    # joint between bezel and bucket
    ring = geo.prism("gap", geo.rrect(W - 0.6, 269.4, 5, 4, 0, 346.2 - 134.7), "y", 16.7, 17.8, d)
    geo.cut(ring, [geo.box("s", (214, 20, 246), (0, 17, 88), None, 0)], d)
    low = [(16.7, 74.6), (16.7, 77.2), (46, 77.2), (50.2, 76), (52.8, 73.4), (53.8, 69.6)]
    back = [(52, 69.4), (49, 72.6), (46, 74.6)]
    low = [*(leaned(*q) for q in low), (56.7, 5.6), (54, 5.6), *(leaned(*q) for q in back)]
    parts += [tilt(ring), geo.prism("gap", low, "x", -W / 2 + 1.1, W / 2 - 1.1, d)]
    parts += mac_rear.back(m, arts, ob)
    for s in (-1, 1):
        parts += [geo.cylinder("foot", 8, 0, 5.4, "z", m["taupe"], (s * 104, y), 18, 0.6) for y in (68, 237)]
    return parts


def seal(m):
    """Black rubber lying on the glass, and the sleeve behind the bezel that reaches back to its corners."""

    def on(w, h, r, dy):
        return [geo.Vector((p.x, geo.tube_y(p.x, p.z, OZ, *TUBE) + dy, p.z)) for p in barrel(w, h, r, 0)]

    ring = [on(190, 149, 13, -0.35), on(181, 138, 11, -0.35), on(180.6, 137.6, 11, 0.4)]
    sleeve = [barrel(186.6, 143.6, 12, 16), barrel(186.6, 143.6, 12, 27)]
    return [geo.loft("seal", ring, m["dark"], False, False), geo.loft("seal", sleeve, m["dark"], False, False)]


def macintosh(m, arts):
    """The computer; returns its parts and the picture tube."""
    parts = [*bezel(m), *shell(m, arts)]
    glass, edge = geo.crt_face(193, 160, TUBE[1], TUBE[0], OZ, RASTER, m["screen"], m["tube"], corner=3.0)
    front = [edge, *seal(m), mark(m, arts, "front", 14.6, (-93, 0.55, 93.2))]
    for o in (glass, *front):
        tilt(o)
    parts += front
    parts += mac_rear.phone_socket(m, *JACK, 39.5, -1)
    parts.append(mark(m, arts, "i_sun", 12, (-93, 32.85, 25)))
    parts.append(mark(m, arts, "i_keys", 11, (70, 34.4, 27.5)))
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
