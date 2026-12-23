"""Power side of the IBM 3278, all in the lower frame: transformer, its capacitor, prime power box, low-voltage supply."""

import math

import bits
import geo
from inside import plate, smooth
from machines import ibm3033_layout as lay
from machines.ibm3033_inside import bolt, kit, skin


def ferro(m, arts):
    """Ferroresonant transformer in a black case, terminal strip at the rear, foot plate with two screws."""
    x0, x1, y0, y1, z0, z1 = lay.FERRO
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ob = geo.box("ferrocase", (x1 - x0, y1 - y0, z1 - z0), (cx, cy, z0), m["ferro"], 1.6, 2)
    foot = geo.box("ferrofoot", (x1 - x0 + 14, y1 - y0 - 22, 2.4), (cx, cy, z0 - 2.6), m["ferro"], 0.6, 1)
    k = kit(arts)
    for y in (cy - 26, cy + 26):
        k.at(x0 - 4, y, z0 - 0.2).screw(3.8)
    k.at(cx - 36, cy - 16, z1 + 0.12, 90).label("ferrotext", 60, 17)
    k.at(cx + 52, cy + 34, z1 + 0.12, 180).label("hipot", 42, 9)
    k.at(cx, y1 + 0.1, z0 + 60).box(96, 5, 16, "phenol", y=2.5, floor=True)  # terminal strip
    for i in range(8):
        k.box(6, 1.2, 10, "tin", x=-40 + i * 11.4, y=5.6, z=3, floor=True)
    return [ob, foot, k.make("bits_ferro", m["bits"])]


def oval(w, d, r, x, y, n=8):
    return geo.rrect(2 * w, 2 * d, r, n, x, y)


def capacitor(m, arts):
    """Oval alternating-current capacitor under a rubber boot."""
    x, y, w, d, z0, z1 = lay.CAPACITOR
    can = geo.loft(
        "accan",
        [
            geo.xy(oval(w - q, d - q, d - q - 0.1, x, y), z)
            for q, z in ((1, z0), (0, z0 + 1), (0, z1 - 3), (-1, z1 - 2.6), (-1, z1 - 0.8), (0, z1), (2.4, z1 - 0.6))
        ],
        m["raw"],
    )
    boot = geo.loft(
        "boot",
        [
            geo.xy(oval(w * 0.62 - q, d * 0.66 - q, d * 0.6 - q, x, y), z)
            for q, z in ((-1.5, z1 - 1), (0, z1 + 1), (1, z1 + 9), (4, z1 + 12))
        ],
        m["ferro"],
    )
    geo.shade(can, math.radians(50))
    return [can, boot]


def spring_clip(m, arts):
    """Coil spring round the capacitor: it holds the can to the frame."""
    x, y, w, d, z0, _ = lay.CAPACITOR
    k = kit(arts)
    ring = oval(w + 2.0, d + 2.0, d + 1.8, x, y, 5)
    pts, n = [], 200
    per = [math.dist(a, b) for a, b in zip(ring, [*ring[1:], ring[0]], strict=True)]
    tot, i, at = sum(per), 0, 0.0
    for q in range(n):
        s = tot * q / n
        while s > at + per[i]:
            at += per[i]
            i += 1
        a, b, f = ring[i], ring[(i + 1) % len(ring)], (s - at) / per[i]
        t = 2 * math.pi * q / 5
        dx, dy = a[0] + (b[0] - a[0]) * f - x, a[1] + (b[1] - a[1]) * f - y
        ln = math.hypot(dx, dy)
        pts.append(
            (x + dx * (1 + 1.6 * math.cos(t) / ln), y + dy * (1 + 2.0 * math.cos(t) / ln), z0 + 42 + 2.0 * math.sin(t))
        )
    k.wire([*pts, pts[0]], 0.7, "tin", 4)
    return [k.make("bits_spring", m["bits"])]


def power_box(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.BOX
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ob = geo.box("primebox", (x1 - x0, y1 - y0, z1 - z0), (cx, cy, z0), m["bright"], 1.6, 2)
    skin(m, [ob], "bright", 150)
    k = kit(arts)
    f = x0 - 0.12
    k.at(f, cy, z0 + 47)
    k.quad([(0, 25, -24), (0, -25, -24), (0, -25, 24), (0, 25, 24)], "linevolt")
    k.at(x0, cy + 10, z0 + 8, 0, -90).tube([(4, 0), (4, 2), (3, 2.6)], "brass", "z", 14)
    k.at(x0, y0 + 14, z0 + 13, 0, -90).tube([(1.8, 0), (1.8, 0.1)], "slot", "z", 10)
    k.at(cx + 6, cy, z1).screw(3.2)
    k.at(x0 + 12, y1, z1 - 26).box(18, 5, 16, "brown", y=2, floor=True)  # J3
    return [ob, k.make("bits_primebox", m["bits"])]


P3 = (lay.BOX[0] + 12, lay.BOX[3] + 14, lay.BOX[5] - 18)


def p3_plug(m, arts):
    k = kit(arts)
    k.at(*P3).box(16, 20, 14, "brown", z=-7, taper=0.5, floor=True)
    k.box(8, 24, 4, "brown", y=-1, z=7, taper=0.4)
    k.at(P3[0] - 8.1, P3[1], P3[2])
    k.quad([(0, 8.5, -5.5), (0, -8.5, -5.5), (0, -8.5, 5.5), (0, 8.5, 5.5)], "p3")
    return [k.make("bits_p3", m["bits"])]


def coil(m, arts):
    """Hank of black cable tied up beside the capacitor."""
    k = kit(arts)
    cx, cy, cz = -176.0, 300.0, 58.0
    for i in range(8):
        r, x = 17 + i * 1.7, cx + (i % 3) * 5.0
        pts = [
            (
                x + math.sin(a * 0.35 + i) * 1.2,
                cy + r * 1.35 * math.cos(math.radians(a)) + i % 2 * 2,
                cz + r * 0.82 * math.sin(math.radians(a)) - i * 0.4,
            )
            for a in range(0, 380, 24)
        ]
        k.wire(pts, 1.9, "rubber", 6)
    k.at(cx + 5, cy + 30, cz + 9, 0, 0, 30).box(18, 2.4, 14, "nylon", z=-7, floor=True)
    k.at().wire(smooth([(cx + 4, cy - 2, cz + 20), (cx + 8, cy + 6, 96), (cx + 20, cy + 2, 124)], 5), 1.9, "rubber", 6)
    return [k.make("bits_coil", m["bits"])]


# --- low-voltage supply ------------------------------------------------------------------------


def supply(m, arts):
    """Tray with its heat sink, six capacitors lying behind an upright board; plugs and fuses face the front."""
    x0, x1, y, z = lay.LV
    k = kit(arts)
    board = plate(m, arts["in_boards"], "lvboard", "lv", 0, lay.LVW, 0, lay.LVH, 0.0)
    for o in (board,):
        geo.move(o, (x0, y, z), (90, 0, 0))
    b = bits.Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4()  # x along the board, y up it, z out to the front

    def put(px, py, back=False):
        f = b.copy()
        f.translation = (x0 + px, y + (1.6 if back else 0), z + lay.LVH - py)
        k.m = f @ bits.Matrix.Rotation(math.pi, 4, "Y") if back else f

    for px, py, _ in lay.LV_PLUG:
        put(px, py)
        k.box(17.5, 14, 12, "white", taper=0.4)
        for i in range(3):
            for j in range(3):
                k.box(3.2, 3.2, 0.1, "slot", x=(i - 1) * 5.2, y=(j - 1) * 4.4, z=12)
    for px, py, _ in lay.LV_FUSE:
        for s in (-1, 1):
            put(px, py + s * 11)
            k.box(7, 5.5, 6, "tin", taper=0.6)
        put(px, py)
        k.m = k.m @ bits.Matrix.Translation((0, 0, 4.4))
        k.tube([(3.1, -14), (3.1, -8.5), (2.7, -8.4, "fuse"), (2.7, 8.4), (3.1, 8.5), (3.1, 14)], "tin", "y", 12)
    for px, py, _ in lay.LV_TAB:
        put(px, py)
        k.box(1, 4, 8, "tin")
    for px, py, r, ln, _, col in lay.LV_CAN:
        put(px, py, True)
        r = min(r, lay.LVH - py - 1)
        strip = {"wblue": "canblue", "paper": "canpaper"}[col]
        k.tube([(r * 0.95, 0), (r, 1), (r, ln - 2), (r * 0.9, ln, "captop")], col, "z", 24, strip)
        put(px, py)
        for s in (-1, 1):
            k.at(x0 + px + s * r * 0.45, y - 0.4, z + lay.LVH - py - 2, 0, 0, 90).screw(3.0)
    tray = geo.box("lvtray", (lay.LVW, 86, 1.6), ((x0 + x1) / 2, y + 45, z - 5), m["bright"], 0)
    fins = [
        geo.box("lvfin", (lay.LVW - 8, 2.2, 9), ((x0 + x1) / 2, y + 12 + i * 14, z - 3.4), m["raw"], 0)
        for i in range(6)
    ]
    lip = geo.box("lvlip", (lay.LVW, 1.6, 12), ((x0 + x1) / 2, y + 2.6, z - 5), m["bright"], 0)
    skin(m, [tray, lip], "bright", 150)
    k.at((x0 + x1) / 2, y - 1, z + 3, 0, 0, 90)
    bolt(k, 3.6, "gold")
    return [board, tray, lip, *fins, k.make("bits_supply", m["bits"])]
