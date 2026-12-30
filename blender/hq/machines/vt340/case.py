"""Videoton VT-340: steel hood, black front moulding with the tube and the lamp plate, chassis, rear.

Machine frame: x to the viewer's right, y = 0 at the front edge of the hood and growing to the rear, z up from the table,
millimetres. The sloping panel is built upright in a frame of its own (y = 0 its face, z = q, the way up the slope) and laid
back by `lean`. Sizes solved from three photos together with the 19.05 mm pitch of the keys: sources.md.
"""

import math

import geo
import pipeline as pl
from machines.vt340 import art as vt340_art
from parts import mark

W, H, D, FEET = 395.0, 345.0, 530.0, 20.0
WALL, ROUND = 4.0, 24.0
TOP = FEET + H
STRIP = (2.0, 116.0)  # y, z of the chrome strip at the foot of the panel
LEAN = 11.62
PANEL = 232.7  # length of the slope up to the ceiling
CX, CQ = -47.0, 117.0  # middle of the tube, across and up the slope
RING = (264.0, 206.0, 36.0, 7.0)  # width, height, corner, bow of the sides: outside of the chrome ring
MASK = (242.0, 185.0, 30.0, 7.0)  # opening at the glass
RADIUS, APEX = 500.0, 3.0
RASTER = (218.0, 163.5)  # 4:3, sixteen lines of eighty
LAMPS = {  # name: x, height up the slope, dark lens, lit lens
    "mp_off": (118.0, 198.0, "red", "#ff3a22"), "parity": (141.0, 198.0, "red", "#ff3a22"),
    "print": (118.0, 166.0, "green", "#30f0a0"), "send": (141.0, 166.0, "green", "#30f0a0"),
    "online": (118.0, 134.0, "red", "#ff3a22"), "offline": (141.0, 134.0, "amber", "#ffa21e"),
}  # fmt: skip
KNOB, POWER = (129.0, 97.5), (128.0, 67.0)
SLOTS, SLOT0, SLOT1, SLOTZ = 48, 101.0, 468.0, (266.0, 328.0)


def materials(a):
    g = {"grain": a}
    return {
        "blue": pl.material("blue", "#5187a0", 0.5, normal=0.55, **g),
        "black": pl.material("black", "#1c1c1f", 0.62, normal=0.9, **g),
        "plate": pl.material("plate", "#d2d0ca", 0.42, 0.1),
        "chrome": pl.material("chrome", "#dedbd2", 0.2, 0.8),
        "zinc": pl.material("zinc", "#a9aaa4", 0.42, 0.75),
        "steel": pl.material("steel", "#a9aaa4", 0.42, 0.75),
        "brass": pl.material("brass", "#b79f63", 0.35, 0.85),
        "rubber": pl.material("rubber", "#19191a", 0.7),
        "dark": pl.material("dark", "#121213", 0.7),
        "void": pl.material("void", "#040404", 1.0),
        "red": pl.material("red", "#8a1410", 0.2),
        "green": pl.material("green", "#0c5c48", 0.2),
        "amber": pl.material("amber", "#c26a12", 0.2),
        "key": pl.material("key", "#ffffff", 0.36, tex=f"{a}/vt340_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/vt340_decals.png", blend=True),
        "screen": pl.material("screen", "#26312b", 0.12),
        "tube": pl.material("tube", "#26312b", 0.12),
    }


def lean(ob):
    return geo.move(ob, (0, *STRIP), (-LEAN, 0, 0))


def on_panel(x, q, out=0.0):
    """Point of the machine at x, q on the slope, `out` mm in front of it."""
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    return (x, STRIP[0] - out * c + q * s, STRIP[1] + q * c + out * s)


PANEL_UP = (0, math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN)))


def tv(size, grow=0.0, seg=6, n=6):
    """Outline of the picture opening: a rounded rectangle whose sides bow outwards, round (CX, CQ)."""
    w, h, r, bow = size
    w, h, r = w + 2 * grow, h + 2 * grow, r + grow
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        u, v = 2 * x / w, 2 * z / h
        out.append((CX + x * (1 - 2 * bow / w * v * v), CQ + z * (1 - 2 * bow / h * u * u)))
    return out


# --- steel hood: one sheet over the top and both sides -------------------------------------------------


def hood_outline(d, seg=8):
    """Front view of the bent sheet, open below: outside and inside in one closed outline."""
    w, r = W / 2, ROUND

    def side(k, r):
        x, z = w - k, TOP - k
        arc = [(x - r + r * math.cos(math.radians(90 * i / seg)), z - r + r * math.sin(math.radians(90 * i / seg))) for i in range(seg + 1)]
        right = [(x, FEET), *arc]
        return right + [(-a, b) for a, b in reversed(right)]

    return side(0, r) + side(d, r - d)[::-1]


def hood(m, fine=True):
    b = m["blue"]
    pts = hood_outline(WALL, 8 if fine else 3)
    if not fine:
        return geo.loft("f", [geo.xz(pts, 0), geo.xz(pts, D)], b)
    e = 1.3
    loops = []
    for y, k in ((0.0, e), (0.35, 0.45), (e, 0.0), (D - e, 0.0), (D - 0.35, 0.45), (D, e)):
        out = hood_outline(WALL - k, 8)
        n = len(out) // 2
        outer = [_in(p, k) for p in hood_outline(WALL, 8)[:n]]
        loops.append(geo.xz(outer + out[n:], y))
    ob = geo.loft("hood", loops, b)
    pitch = (SLOT1 - SLOT0) / (SLOTS - 1)
    cutters = [geo.box("s", (W + 40, 3.3, SLOTZ[1] - SLOTZ[0]), (0, SLOT0 + i * pitch, SLOTZ[0]), None, 0) for i in range(SLOTS)]
    geo.cut(ob, cutters, m["dark"])
    return ob


def _in(p, k):
    """Outer point of the hood moved in by k."""
    x, z = p
    w, r = W / 2, ROUND
    if z < TOP - r:
        return (x - math.copysign(k, x), z)
    cx, cz = math.copysign(w - r, x), TOP - r
    dx, dz = x - cx, z - cz
    n = math.hypot(dx, dz) or 1
    return (cx + dx * (r - k) / n, cz + dz * (r - k) / n)


def side_screws(m):
    out = []
    for s in (-1, 1):
        for y in (77.0, 475.0):
            at = (y, FEET + 9)
            x = s * W / 2
            out.append(geo.cylinder("washer", 5.6, x - s * 0.2, x + s * 0.9, "x", m["zinc"], at, 18, 0.25))
            out.append(geo.cylinder("sidescrew", 3.9, x + s * 0.8, x + s * 2.7, "x", m["brass"], at, 16, 0.7))
            out.append(geo.box("slot", (0.3, 6.4, 0.9), (x + s * 2.65, y, at[1] - 0.45), m["void"], 0))
            out.append(geo.box("slot", (0.3, 0.9, 6.4), (x + s * 2.65, y, at[1] - 3.2), m["void"], 0))
    return out


# --- black front moulding -------------------------------------------------------------------------------


def front(m, fine=True):
    """Ceiling, cheeks and sloping panel in one moulding, open for the tube."""
    k = m["black"]
    wide, r = W - 2 * WALL - 1.0, ROUND - WALL
    zt = TOP - WALL - 0.5
    seg = 6 if fine else 2

    def outer(y, w, bottom, top, rad):
        h = top - bottom
        return geo.xz(geo.rrect(w, h, [0.5, rad, rad, 0.5], seg, 0, bottom + h / 2), y)

    def on(w, top, rad, out):
        pts = geo.rrect(w, top, [0.5, rad, rad, 0.5], seg, 0, top / 2)
        return [geo.Vector(on_panel(x, max(z, 0.01), out)) for x, z in pts]

    loops = [
        on(wide - 1, PANEL + 3, r, -3.2), outer(1.6, wide, 110.5, zt, r), outer(0.9, wide - 1.2, 111.0, zt - 0.6, r - 0.6),
        outer(1.6, wide - 5, 113.0, zt - 2.5, r - 2.5), on(wide - 17, PANEL - 1.5, r - 8, 1.2), on(wide - 20, PANEL - 3.5, r - 10, 0.0),
    ]  # fmt: skip
    ob = geo.loft("front", loops, k)
    if not fine:
        return ob
    hole = lean(geo.loft("s", [geo.xz(tv(RING, -3.2), y) for y in (-9, 9)], None))
    x, q = POWER
    key = lean(geo.box("s", (24.8, 18, 12.6), (x, 0, q - 6.3), None, 0))
    geo.cut(ob, [hole, key], k)
    return ob


def glass_y(x, q):
    return geo.tube_y(x - CX, q, CQ, APEX, RADIUS)


def ring(m):
    """Chrome trim round the tube, its joint below, and the black collar that runs back to the glass."""
    out = []
    path = tv(RING, -2.6, 12, 10)
    loops = []
    for i, p in enumerate(path):  # a flat band with two rounded ribs
        a, b = path[i - 1], path[(i + 1) % len(path)]
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, nz = math.sin(t), -math.cos(t)
        prof = ((-2.8, 0.5), (-2.8, -1.2), (-2.0, -2.6), (-0.9, -2.8), (0.0, -1.9), (0.7, -2.4), (1.7, -2.2), (2.6, -0.9), (2.6, 0.5))
        loops.append([geo.Vector((p[0] + nx * u, y, p[1] + nz * u)) for u, y in prof])
    out.append(lean(geo.loft("ring", loops, m["chrome"], closed=True)))
    low = min(path, key=lambda p: (abs(p[0] - CX), p[1]))
    out.append(lean(geo.box("joint", (1.6, 3.4, 6.2), (CX + 1, -1.4, low[1] - 3.1), m["void"], 0)))
    n = tv(RING, -5.0, 12, 10)
    e = tv(MASK, 0, 12, 10)
    rings = []
    for t in (0.0, 0.25, 0.6, 1.0):
        rings.append([geo.Vector((a[0] + (b[0] - a[0]) * t, (0.4 + (glass_y(*b) - 0.9) * (t ** 0.8)), a[1] + (b[1] - a[1]) * t)) for a, b in zip(n, e, strict=True)])
    back = [[geo.Vector((CX + (p.x - CX) * 1.012, p.y + 0.9, CQ + (p.z - CQ) * 1.012)) for p in r] for r in reversed(rings)]
    out.append(lean(geo.loft("collar", rings + back, m["dark"], closed=True)))
    return out


def far_front(m):
    """Ring, lamps, knob and button of the far version as bodies of their own, so that their edges stay clean."""
    c = m["chrome"]
    loops = []
    for grow, y in ((0.0, 0.5), (-0.4, -2.2), (-5.0, -2.0), (-5.2, 0.5)):
        loops.append(geo.xz(tv(RING, grow, 3, 2), y))
    out = [lean(geo.loft("f", loops, c, closed=True))]
    for x, q, tone, _ in LAMPS.values():
        out.append(lean(geo.cylinder("f", 6.0, -8.6, 0, "y", m[tone], (x, q), 8, 0)))
    out.append(lean(geo.cylinder("f", 7.7, -20, 0, "y", m["dark"], KNOB, 8, 0)))
    x, q = POWER
    out.append(lean(geo.box("f", (24, 10, 11.6), (x, -5, q - 5.8), m["green"], 0)))
    return out


def tube(m):
    pair = geo.crt_face(MASK[0] + 12, MASK[1] + 12, RADIUS, APEX, CQ, RASTER, m["screen"], m["tube"], 14)
    for g in pair:
        geo.move(g, (CX, 0, 0))
        lean(g)
    return pair


def strip(m):
    y, z = STRIP
    ob = geo.cylinder("strip", 4.4, -W / 2 + WALL + 0.8, W / 2 - WALL - 0.8, "x", m["chrome"], (0, 0), 16, 0.6)
    for v in ob.data.vertices:
        v.co.y *= 0.8
    return [geo.move(ob, (0, y - 1.2, z - 1.0))]


def lamp_plate(m, arts):
    x0, x1, q0, q1 = vt340_art.PLATE
    mid, up = ((x0 + x1) / 2, (q0 + q1) / 2), PANEL_UP
    pts = geo.rrect(x1 - x0, q1 - q0, 0.6, 2, *mid)
    out = [lean(geo.loft("lampplate", [geo.xz(pts, 0.3), geo.xz(pts, -1.1), geo.xz(geo.rrect(x1 - x0 - 0.8, q1 - q0 - 0.8, 0.4, 2, *mid), -1.5)], m["plate"]))]
    geo.cut(out[0], [lean(geo.box("s", (24.8, 9, 12.6), (POWER[0], 0, POWER[1] - 6.3), None, 0))], m["void"])
    out.append(mark(m, arts, "plate", q1 - q0, on_panel(*mid, 1.62), (1, 0, 0), up))
    for x, q, _, _ in LAMPS.values():
        out.append(lean(geo.cylinder("collar_lamp", 6.6, -2.3, -1.2, "y", m["dark"], (x, q), 20, 0.2)))
    x, q = KNOB
    out.append(lean(geo.cylinder("knob", 7.7, -20, -1.8, "y", m["dark"], (x, q), 24, 0.9)))
    out.append(lean(geo.cylinder("knobcap", 5.6, -20.4, -19.6, "y", m["zinc"], (x, q), 20, 0.2)))
    out.append(lean(geo.box("knobmark", (0.9, 0.4, 5.0), (x, -20.5, q), m["void"], 0)))
    x, q = POWER
    frame = geo.box("frame_power", (26.6, 2.4, 14.4), (x, -1.9, q - 7.2), m["dark"], 0.5, 1)
    geo.cut(frame, [geo.box("s", (24.8, 6, 12.6), (x, -1.9, q - 6.3), None, 0)], m["void"])
    out.append(lean(frame))
    return out


def lamps(m):
    """{control name: [lens]}: round push-in lenses, faceted by a fine cross pattern on the real ones."""
    out = {}
    for n, (x, q, tone, _) in LAMPS.items():
        body = [(6.0, -1.3), (6.0, -7.6), (5.6, -8.5), (4.2, -8.9)]
        rings = [[geo.Vector((x + r * math.cos(2 * math.pi * i / 20), y, q + r * math.sin(2 * math.pi * i / 20))) for i in range(20)] for r, y in body]
        lens = [lean(geo.loft("lens_" + n, rings, m[tone]))]
        out["lamp_" + n] = lens
    return out


def power(m, arts):
    """The parts of the green mains button: pressed for on, standing out for off, as the drawing beside it says."""
    x, q = POWER
    body = lean(geo.box("powerkey", (24.0, 9.0, 11.6), (x, -3.4, q - 5.8), m["green"], 0.4, 1))
    lens = lean(geo.box("powerlens", (23.4, 2.2, 11.0), (x, -9.0, q - 5.5), m["green"], 0.6, 2))
    return [body, lens, mark(m, arts, "power", 10.6, on_panel(x, q, 10.25), (1, 0, 0), PANEL_UP)]


# --- lower front, floor, feet ------------------------------------------------------------------------------

LOWER_Y = 48.0


def lower(m):
    """The dark plate under the strip, set back so that the keyboard slides in under the panel."""
    k = m["black"]
    w = W - 2 * WALL - 2
    out = [geo.box("lowerplate", (w, 2.0, 113 - FEET - 4), (0, LOWER_Y, FEET + 3), k, 0.4, 1)]
    out.append(geo.box("soffit", (w, LOWER_Y - 3, 1.6), (0, (LOWER_Y + 3) / 2, 110.6), k, 0.3, 1))
    return out


def chassis(m):
    """Steel floor with a turned-up frame, and four rubber feet."""
    out = [geo.box("floorsheet", (W - 2 * WALL - 2, D - 66 - 12, 1.5), (0, 66 + (D - 78) / 2, FEET), m["zinc"], 0)]
    for s in (-1, 1):
        for y in (42.0, 512.0):
            x = s * (W / 2 - 24)
            rings = [(11.5, FEET + 0.2), (11.5, FEET - 5), (9.6, 1.2), (8.4, 0)]
            out.append(geo.loft("foot", [[geo.Vector((x + r * math.cos(math.pi * i / 10), y + r * math.sin(math.pi * i / 10), z)) for i in range(20)] for r, z in rings], m["rubber"]))
    return out
