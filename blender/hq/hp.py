"""Hewlett-Packard parts: Visualize B160L (desktop orientation), 20-inch A4033A
monitor, PS/2 keyboard and two-button mouse.

MEASURED  system unit 116 x 445 x 452 mm, https://www.openpa.net/systems/hp-visualize_b132l_b160l_b180l.html
SCALED    everything else, off that 445 mm width, from Commons "HP-HP9000-B180-Workstation
          02/04/38/44/54/74/75" (the B180L is the same case with another badge) and, for
          the drive bay, controls and rear panel, from straight-on seller photos.
ESTIMATED monitor depth and rear housing, foot, mouse height, all depths of relief.
"""

import math

import geo
import keyboard as kb
import pipeline as pl
from hp_art import CTRL, KBTAG, MONBAR, REAR, TOPCUT, enhanced_keys
from parts import connector, mark

W, D, H = 445.0, 452.0, 116.0
F, B = -D / 2, D / 2
SAG = 9.0  # the front bows forward by this much in the middle


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#c5c1b7", 0.58, **g),
        "drive": pl.material("drive", "#a5a192", 0.55, **g),
        "blank": pl.material("blank", "#949396", 0.55, **g),
        "rear": pl.material("rear", "#9aa5ab", 0.5, **g),
        "steel": pl.material("steel", "#c9cac8", 0.42, 0.55),
        "dark": pl.material("dark", "#19191b", 0.9),
        "led": pl.material("led", "#a6d420", 0.3),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/hp_decals.png", blend=True),
        "badge": pl.material("badge", "#ffffff", 0.35, tex=f"{a}/hp_badge.png"),
        "mon": pl.material("mon", "#c7c1af", 0.56, **g),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#0a0e0d", 0.1),
        "kcase": pl.material("kcase", "#cac7bf", 0.58, **g),
        "key": pl.material("key", "#cbc2ae", 0.5, tex=f"{a}/hpkeys.png"),
        "mouse": pl.material("mouse", "#c6c3ba", 0.42, **g),
        "cable": pl.material("cable", "#8d8c88", 0.5),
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


SPLIT, GL = 17.0, -209.0  # grille/bezel joint, grille's left end


def unit(m, arts):
    p = []

    def slab(name, pts, z0, z1, r, seg=2, mat="case"):
        ob = geo.prism(name, pts, "z", z0, z1, m[mat])
        geo.bevel(ob, r, seg, 50)
        p.append(ob)
        return ob

    # chassis cover, its wider middle band, and the overhanging lid
    slab("body", [(-W / 2, F + 25), (200, F + 25), (200, B - 2), (-W / 2, B - 2)], 5, 95.5, 1.2)
    slab("band", [(190, F + 28.6), (W / 2, F + 28.6), (W / 2, B - 6), (190, B - 6)], 17, 93, 1.4)
    slab("lid", plan(-W / 2, 203, 13, B), 95, H, 3.2, 4)
    grille(m, arts, slab, p)
    bezel(m, arts, slab, p)
    rear(m, arts, p)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(geo.box("foot", (26, 26, 6), (sx * 180, sy * 175, 0), m["dark"], 1.2, 1))
    return p


def grille(m, arts, slab, p):
    pitch, gap, top = 8.05, 3.7, 85.9
    lo = 5.0
    for i in range(11):
        z1 = 93.0 if i == 0 else top - gap / 2 - (i - 1) * pitch
        z0 = lo if i == 10 else top + gap / 2 - i * pitch
        slab("slat", plan(GL, SPLIT - 0.5, 0, F + 24), z0, z1, 0.8 if i else 1.6)
    slab("post", plan(GL + 3, GL + 14, 3.5, F + 24, 2), 6, 92, 0.3, 1)
    for a in (-150, -92, -35):  # ribs seen through the slots
        slab("rib", plan(a, a + 2.5, 3, F + 24, 1), 6, 92, 0.2, 1)
    p.append(geo.prism("deep", plan(GL + 13, SPLIT - 1, 3.6, F + 24.5), "z", 6, 92, m["dark"]))
    slab("bfill", plan(GL + 13, -120.5, 0.5, F + 20, 4), 72.6, 84.6, 0.4, 1)
    p.extend(wrap("badge", -193.5, -122.5, 73.2, 83.4, m["badge"], arts["bunit"][0], 0.35, 4))


def bezel(m, arts, slab, p):
    bz = slab("bezel", plan(SPLIT + 0.5, W / 2, 0, F + 27.6), 5, 93, 1.8, 3)
    x0, x1, z0, z1 = 50.0, 202.0, 30.9, 87.4
    well = geo.loft("well", [
        geo.xz(geo.rrect(x1 - x0 + 5, z1 - z0 + 4, 1.5, 2, (x0 + x1) / 2, (z0 + z1) / 2), F - 3),
        geo.xz(geo.rrect(x1 - x0, z1 - z0, 1.0, 2, (x0 + x1) / 2, (z0 + z1) / 2), F + 11),
        geo.xz(geo.rrect(x1 - x0, z1 - z0, 1.0, 2, (x0 + x1) / 2, (z0 + z1) / 2), F + 20),
    ], m["case"])  # fmt: skip
    geo.cut(bz, [well])
    holes = []
    for x, z, r in ((65.6, 22, 5.6), (118.8, 22, 4.2), (173.7, 20.4, 3.4), (189, 20, 3.4)):
        holes.append(geo.cylinder("h", r, F - 3, F + 14, "y", m["dark"], (x, z), 20))
    for x in (92, 96.2, 100.4, 104.6):
        holes.append(geo.box("h", (1.7, 20, 4.8), (x, F + 5, 19.6), m["dark"], 0))
    holes += [
        geo.box("h", (6.4, 20, 1.7), (79, F + 5, 21.6), m["dark"], 0),
        geo.box("h", (26.4, 20, 6.2), (141.8, F + 5, 18.6), m["dark"], 0),
    ]
    geo.cut(bz, holes, m["dark"])

    def bit(name, w, h, x, z, y, mat, bv=0.5, d=6.0):
        """x, z: lower-left corner; y: depth of its face behind F."""
        p.append(geo.box(name, (w, d, h), (x + w / 2, F + y + d / 2, z), m[mat], bv, 2))

    dx, dt = 51.6, 73.6
    p.append(geo.box("void", (x1 - x0, 2, z1 - z0), ((x0 + x1) / 2, F + 19, z0), m["dark"], 0))
    # blanking row above the CD-ROM drive
    bit("bl", 24.2, 11.8, x0 + 0.6, 75.2, 8.6, "case")
    bit("bl", 26, 11.8, 175.4, 75.2, 8.6, "case")
    bit("bm", 99.4, 12.4, 75.4, 74.8, 10.2, "blank", 0.8)
    # CD-ROM: frame bars round a tray door
    bit("cd", 148.8, 4.6, dx, dt - 5.1, 11.0, "drive")
    bit("cd", 8.2, 19.6, dx, dt - 24.4, 11.4, "drive", 0.3)
    bit("cd", 11.6, 19.6, dx + 137.2, dt - 24.4, 11.4, "drive", 0.3)
    bit("cd", 148.8, 17.8, dx, dt - 42.4, 11.0, "drive")
    bit("tray", 127.8, 18.6, dx + 8.8, dt - 24.0, 10.4, "drive", 0.7)
    p.append(mark(m, arts, "disc", 5.4, (dx + 23, F + 10.2, dt - 13.4)))
    y = 10.6
    for x, z, r, mat, out in ((17, 30.4, 2.7, "dark", 0), (134, 30.6, 0.6, "dark", 0)):
        p.append(geo.cylinder("jk", r, F + y - out, F + y + 2, "y", m[mat], (dx + x, dt - z), 18))
    bit("wslot", 14.2, 4.4, dx + 30.6, dt - 33.0, 10.7, "dark", 0.2, 2)
    p.append(wheel(m, dx + 37.7, F + 17.6, dt - 32.6, 8.6, 3.6))
    bit("cl", 5, 3.0, dx + 97.4, dt - 33.0, 10.6, "dark", 0.2, 2)
    bit("ej", 14, 6.0, dx + 112, dt - 37, 9.4, "drive", 0.7, 4)
    p.append(mark(m, arts, "eject", 2.8, (dx + 119, F + 10.8, dt - 28.4)))
    # controls on the bowed lip
    p.append(geo.cylinder("pwr", 5.0, face(65.6) - 1.4, F + 12, "y", m["case"], (65.6, 22), 28, 0.8))
    p.append(geo.cylinder("mute", 3.7, face(118.8) - 1.6, F + 13, "y", m["blank"], (118.8, 22), 22, 0.7))
    p.append(geo.box("led", (5.8, 3, 1.3), (79, face(79) + 2.1, 21.8), m["led"], 0.2, 1))
    p.append(wheel(m, 141.8, face(141.8) + 9.4, 19.3, 11.6, 4.8))
    for x, z in ((173.7, 20.4), (189, 20)):
        y0 = face(x)
        ring = [geo.xz([(x + r * math.cos(t), z + r * math.sin(t)) for t in ring24()], y0 + dy)
                for r, dy in ((3.4, 0.6), (3.2, -0.3), (2.2, -0.3), (1.9, 0.8), (1.7, 6))]  # fmt: skip
        p.append(geo.loft("jack", ring, m["steel"], False, False))
    p.extend(wrap("ctl", CTRL[0], CTRL[0] + CTRL[2], CTRL[1], CTRL[1] + CTRL[3], m["decal"], arts["ctl"][0], 0.2, 10))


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


def dots(m, y, spots, n=10):
    """Vent holes: flat dark discs a hair proud of the panel."""
    obs = []
    for x, z, r in spots:
        pts = [(x - r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        obs.append(geo.loft("dot", [geo.xz(pts, y)] * 1 + [geo.xz(pts, y - 1.2)], m["dark"], True, False))
    return obs


def hexes(x0, z0, cols, rows, px, pz, r, skip=()):
    return [
        (x0 - c * px - (rw % 2) * px / 2, z0 - rw * pz, r)
        for rw in range(rows)
        for c in range(cols)
        if (rw, c) not in skip
    ]


def rear(m, arts, p):
    """Seen from behind, so +x is on the left."""
    y = B - 1.6

    def flat(name, w, h, x, z, mat, d=2.0, bv=0.5, dy=0.0):
        p.append(geo.box(name, (w, d, h), (x, y + d / 2 + dy, z), m[mat], bv, 2))

    pan = geo.box("panel", (W - 26, 5, 108), (-4, B - 1.8, 4), m["case"], 1, 2)
    wells = ((130.5, 135, 71, 26.5), (58.7, 233, 21.5, 36), (-133, 102, 64, 41), (-96, 26, 27, 34))
    for i, (x, w, z, h) in enumerate(wells):
        tool = geo.box("w", (w, 12, h), (x, B + 2.5, z), m["case"], 0)
        geo.cut(pan, [tool])
        back = "case" if i == 3 else "rear"
        p.append(geo.box("wb", (w, 1, h), (x, B - 3.6, z), m[back], 0))
    p.append(pan)
    y = B - 3.2
    p.extend(connector(m, 167, 82, 51, 11, y + 1))
    p.extend(connector(m, 96, 82, 60, 11, y + 1))
    p.append(geo.decal("os", 50, 9.5, (97, y + 7.8, 83), (-1, 0, 0), (0, 0, 1), m["badge"], arts["wide"][0]))
    p.append(geo.cylinder("bnc", 3.2, y, y + 5, "y", m["steel"], (133.6, 82), 16))
    z = 42.0
    for x, w in ((142, 42), (95, 32), (3.6, 34), (-38, 20)):
        p.extend(connector(m, x, z, w, 10, y + 1))
    p.extend(connector(m, -38, 54.5, 20, 8, y + 1))
    for zz in (43, 55):
        p.append(geo.cylinder("ps2", 6.2, y, y + 2.4, "y", m["steel"], (59.6, zz), 20))
        p.append(geo.cylinder("ps2i", 4.9, y, y + 2.7, "y", m["dark"], (59.6, zz), 18))
    flat("rj", 15, 13, 40, 36, "steel", 5)
    flat("rjh", 11.6, 8.6, 40, 38, "dark", 5.4, 0)
    for x in (152, 138):  # line in / out
        p.append(geo.cylinder("aj", 2.6, y, y + 2, "y", m["steel"], (x, 54), 14))
        p.append(geo.cylinder("ah", 1.5, y, y + 2.2, "y", m["dark"], (x, 54), 10))
    p.extend(dots(m, y + 0.3, hexes(110, 55, 5, 2, 7.4, 5.6, 2.3)))
    for zz in (88, 70):  # expansion covers
        flat("pci", 96, 12.5, -132, zz, "steel", 1.8)
    flat("iec", 22, 25, -96, 32, "dark", 5, 2)
    flat("ieci", 15, 17, -96, 36, "blank", 5.3, 2)
    flat("iecj", 13.4, 15.4, -96, 36.8, "dark", 5.6, 2)
    y = B + 0.7
    flat("psu", 68, 51, -149, 10, "case", 1.6, 0.6, 0)
    spots = hexes(-121, 56, 7, 7, 9.2, 6.9, 2.8)
    p.extend(dots(m, y + 1.9, spots))
    spots = hexes(43, 109, 12, 6, 9.0, 7.0, 2.85, {(4, 0), (5, 0), (2, 0)})
    spots += hexes(-194, 90, 2, 10, 8.5, 6.9, 2.6, {(9, 0), (8, 1)})
    spots += [(199 - 4 * (i % 2), 100 - 7 * i, 1.9) for i in range(13)] + [(186, 48 - 6 * i, 1.9) for i in range(5)]
    spots += [(x, 107, 2.6) for x in (188, 150, 104, 88, 80)] + [(x, 101.4, 2.6) for x in (96, 84)]
    p.extend(dots(m, y + 0.1, spots))
    p.append(mark(m, arts, "rear", REAR[3], (REAR[0], y + 0.25, REAR[1]), (-1, 0, 0)))
    p.append(mark(m, arts, "ac", 27, (-77, y + 0.25, 43), (-1, 0, 0)))
    p.append(mark(m, arts, "esd", 11, (-194, y + 0.25, 14), (-1, 0, 0)))
    for n, zz in (("1", 95), ("2", 76)):
        p.append(mark(m, arts, n, 6, (-77, y + 0.25, zz), (-1, 0, 0)))
    pts = [(-66, y - 1, 100), (-66, y + 13, 100), (-66, y + 21, 93), (-66, y + 22, 54)]
    pts += [(-66, y + 21, 15), (-66, y + 13, 8), (-66, y - 1, 8)]
    p.append(geo.tube("handle", pts, 2.9, m["steel"], 10, 4))
    for at in ((132, 108), (-205, 104), (-208, 12), (195, 20)):
        p.append(geo.cylinder("thumb", 4.6, y, y + 9, "y", m["steel"], at, 20, 0.6))
        p.append(geo.box("slot", (7, 0.6, 1), (at[0], y + 9.1, at[1] - 0.5), m["dark"], 0))


# --- 20-inch monitor -------------------------------------------------------

MW, MH, SEAM = 480.0, 412.0, 78.0
OPEN = (416.0, 316.0, 9.0)  # width, height, centre above the bezel's middle
SCREEN = (376.0, 282.0)
MZ, TILT, CHIN = 62.0, -3.0, -MH / 2


def shell(seg, arc, w=MW, h=MH):
    """Bezel loops from the glass outwards; front at y=0, +y is back."""
    ow, oh, oz = OPEN

    def lp(w, h, r, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, r, seg, 0, cz), y)

    loops = [lp(ow - 8, oh - 8, 8, 15, oz), lp(ow - 6, oh - 6, 7, 8, oz)]
    loops += [lp(ow - 1.6, oh - 1.6, 5, 1.4, oz), lp(ow + 0.8, oh + 0.8, 5.5, 0, oz)]
    for i, y in geo.edge_arc(9, arc):  # soft front edge, then sides that widen a little
        loops.append(lp(w - 7 - 2 * i, h - 5 - 2 * i, max(13 - i * 0.6, 6), y))
    return loops, lp


def monitor(m, arts):
    ow, oh, oz = OPEN
    loops, lp = shell(6, 4)
    loops += [lp(MW, MH, 15, SEAM - 1), lp(MW - 2, MH - 2, 14, SEAM), lp(MW - 7, MH - 7, 12, SEAM)]
    loops += [lp(MW - 7, MH - 7, 12, SEAM + 8)]
    bez = geo.loft("bezel", loops, m["mon"], False, False)
    geo.shade(bez, math.radians(26))
    ring = [lp(ow - 7, oh - 7, 9, 10.5, oz), lp(ow - 30, oh - 30, 14, 13, oz)]
    p = [bez, geo.loft("gasket", ring, m["dark"], False, False)]
    glass, edge = geo.crt_glass(ow - 8, oh - 8, 7, 12, oz, SCREEN, m["screen"], m["tube"])
    p.append(edge)
    prof = [
        (SEAM + 2.5, 4, 0), (SEAM + 4, 1.5, 0), (SEAM + 7, 1, 0), (SEAM + 84, 7, 0),
        (SEAM + 104, 22, -1), (335, 84, -8), (380, 104, -10), (478, 120, -12), (489, 125, -12), (493, 134, -12),
    ]  # fmt: skip
    back = geo.loft("housing", [lp(MW - 2 * i, MH - 1.7 * i, 15 + i * 0.14, y, z) for y, i, z in prof], m["mon"])
    slots = []
    for i in range(30):
        x = (i - 14.5) * 9
        slots.append(geo.box("s", (3.6, 86, 60), (x, 250, 134), m["dark"], 0))
        if i < 22:
            for s in (-1, 1):
                slots.append(geo.box("s", (80, 76, 3.4), (s * 192, 246, -84 + i * 8), m["dark"], 0))
    geo.cut(back, slots, m["dark"])
    geo.shade(back, math.radians(28))
    p.append(back)
    p += chinbar(m, arts)
    u, v = -MW / 2 + 57, CHIN + 26
    p.append(geo.box("bp", (63, 1.4, 14), (u, 0.2, v - 7), m["mon"], 0.4, 1))
    p.append(geo.decal("bpf", 61.5, 12.6, (u, -0.75, v), (1, 0, 0), (0, 0, 1), m["badge"], arts["bmon"][0]))
    for i in range(18):
        p.append(geo.box("rs", (3, 1.2, 46), ((i - 8.5) * 8, 493, 8), m["dark"], 0))
    p.append(geo.box("iec", (31, 3, 24), (52, 493, -66), m["dark"], 2, 2))
    p.append(geo.box("ieci", (22, 3.6, 14), (52, 493, -61), m["mon"], 1.5, 2))
    p += connector(m, -30, -52, 46, 13, 493)
    p.append(geo.box("plate", (78, 0.8, 22), (-22, 493.2, -100), m["steel"], 0.6, 1))
    for ob in [*p, glass]:
        geo.move(ob, (0, 0, MZ + MH / 2), (TILT, 0, 0), (0, 150, CHIN))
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
    bar = geo.prism("bar", pts, "x", x0, x0 + w, m["mon"])
    geo.bevel(bar, 1.4, 2, 40)
    p, y = [bar], 6.0

    def bit(a, b, zz, h, mat="mon", out=1.6, bv=0.6):
        p.append(geo.box("b", (b - a, 4, h), (x0 + (a + b) / 2, y + 2 - out, zz), m[mat], bv, 2))

    c = CHIN - 10
    p.append(geo.cylinder("rst", 1.4, y - 0.2, y + 1, "y", m["dark"], (x0 + 15, c + 2), 12))
    bit(28.4, 32.4, c, 4.4)
    for a in (58, 71, 84, 97, 110, 291):
        bit(a - 1.9, a + 1.9, c + 1, 2.0, "dark", 0.2, 0)
    for a, b in ((134, 158), (173, 190.3), (190.7, 208), (224, 241.8), (242.2, 260)):
        bit(a, b, c - 0.4, 4.6)
    bit(298, 338, CHIN - 17.6, 14, out=1.0)
    bit(302, 306, c - 0.4, 1.8, "led", 1.3, 0)
    p.append(mark(m, arts, "bar", MONBAR[3], (x0 + w / 2, y - 1.25, z0 + 4.4 + MONBAR[3] / 2)))
    return p


# --- keyboard --------------------------------------------------------------


def keyboard(m, arts):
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
    capo = kb.caps("caps", keys, {"a": m["key"]}, white, TOPCUT, 9.6)
    geo.move(capo, (0, 0, -4.4))
    kb.tilt_onto(capo, ang, yc, zc)
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))
    yy = yc + kb.U * 0.5 + 9
    tag = mark(m, arts, "kbtag", KBTAG[1], (ox + 20.5 * kb.U, yy, top(yy) + 0.25), (1, 0, 0), up)
    return [body, low, gap, capo, tag]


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
    loops, lp = shell(2, 1)
    loops += [lp(MW, MH, 15, SEAM), lp(MW - 14, MH - 12, 15, SEAM + 84), lp(MW - 168, MH - 143, 26, 335, -8)]
    loops += [lp(MW - 250, MH - 212, 30, 493, -12)]
    p = [geo.loft("f", loops, m["mon"]), geo.box("f", (338, 112, 20), (0, 64, CHIN - 19), m["mon"], 0)]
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
