"""Charger of the Nokia 9300: euro plug body on its side, coiled lead and the round 3.5 mm plug. Scaled from its two
19 mm pins and the phone in 168803471213/01 and /02. Local frame: the pins point along -x, the lead leaves at -y."""

import math

import geo
from machines import nokia9300_layout as lay

try:
    from mathutils import Vector
except ImportError:
    Vector = None

H, WIDE = 70.0, 27.0  # along y, and lying height


def body(m, arts):
    def sec(x, y0, y1, w, r, bow=0.0):
        pts = geo.rrect_n(y1 - y0, w, r, 3, 4, (y0 + y1) / 2, WIDE / 2)
        half = w / 2
        return [Vector((x + bow * (1 - ((z - WIDE / 2) / half) ** 2), y + (0.045 * (y - (y0 + y1) / 2) / 35 * (half**2 - (z - WIDE / 2) ** 2) / half * 2.2), z)) for y, z in pts]

    out = []
    # main shell: the lower corner slopes away from the lead
    out.append(geo.loft("shell", [sec(0, 0, H, WIDE, 2.4), sec(4, 0, H, WIDE, 2.6), sec(9.0, 1.5, H, WIDE - 0.4, 2.8), sec(16, 6.2, H - 0.2, WIDE - 1.6, 2.8),
                                  sec(25.5, 8.6, H - 0.8, WIDE - 4.4, 2.6), sec(26.6, 9.2, H - 1.4, WIDE - 5.4, 2.4), sec(27.1, 10.2, H - 2.4, WIDE - 7.4, 2.2)], m["soft"]))  # fmt: skip
    out.append(geo.loft("collar", [sec(q, a, H - a, WIDE - 2 * a, 2.2) for q, a in ((-5.6, 1.6), (-5.4, 0.7), (-4.8, 0.3), (-0.25, 0.3))], m["black"]))
    y0 = H / 2 + 2  # plug between the pins
    def hexa(i, k=1.0):  # one solid six-sided block, a little wider at its root
        w, h, c = 17.0 * k - i, 8.5 * k - i, 6.6
        return lay.rounded([(y0 - w, WIDE / 2), (y0 - w + c, WIDE / 2 - h), (y0 + w - c, WIDE / 2 - h), (y0 + w, WIDE / 2), (y0 + w - c, WIDE / 2 + h), (y0 - w + c, WIDE / 2 + h)], 1.2, 3)

    out.append(geo.loft("plug", [geo.yz(hexa(i, k), x) for i, k, x in ((0.8, 1.0, -23.2), (0.2, 1.0, -22.95), (0, 1.0, -22.4), (0, 1.07, -5.4))], m["soft"]))
    # rating label between the plug and the lead, with the screw of the case in its edge
    rect, asp = arts["rating"]
    out.append(geo.decal("p_rating", 22.0 * asp, 22.0, (-5.64, 10.4, WIDE / 2), (0, 1, 0), (0, 0, -1), m["bits"], rect))
    out.append(ring("screwhole", [(-5.66, 2.35), (-5.7, 2.2), (-5.65, 1.9)], 3.9, WIDE / 2, m["black"], 20))
    out.append(ring("screw", [(-5.66, 1.85), (-6.0, 1.75), (-6.15, 1.3), (-5.8, 0.6)], 3.9, WIDE / 2, m["gold"], 18))
    for y in (y0 - 9.5, y0 + 9.5):
        z = WIDE / 2
        out.append(ring("pinroot", [(-23.0, 2.5), (-26.5, 2.4), (-26.7, 1.95), (-32.6, 1.9)], y, z, m["soft"], 14))
        out.append(ring("pin", [(-32.6, 2.0), (-40.4, 2.0), (-41.6, 1.4), (-42.2, 0.7)], y, z, m["chrome"], 18))
    rect, _ = arts["charger"]
    out.append(geo.decal("p_charger", 14.5, 14.5 * 4 / 17, (27.16, H - 9.0, WIDE / 2), (0, 0, -1), (0, 1, 0), m["bits"], rect))
    # ribbed strain relief
    prof = []
    for i in range(7):
        r = 7.6 - 0.8 * i
        prof += [(1.2 - i * 3.0, r), (-1.2 - i * 3.0, r - 0.35), (-1.35 - i * 3.0, r - 1.2), (-1.8 - i * 3.0, r - 1.25)]
    out.append(rod("relief", prof, 5.0, WIDE / 2, m["soft"], 16))
    return out


def ring(name, prof, y, z, mat, n):
    return geo.loft(name, [[Vector((x, y + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n))) for k in range(n)] for x, r in prof], mat)


def rod(name, prof, x, z, mat, n):
    return geo.loft(name, [[Vector((x + r * math.cos(2 * math.pi * k / n), y, z + r * math.sin(2 * math.pi * k / n))) for k in range(n)] for y, r in prof], mat)


def plug(m, jack):
    """The barrel sits in the phone's socket at `jack` = (x of the socket's face, y, z)."""
    x, y, z = jack
    out = [ring("barrel", [(x + 3.2, 1.2), (x + 3.4, 1.7), (x - 2.0, 1.7)], y, z, m["chrome"], 20)]
    prof = [(x - 0.15, 2.5), (x - 0.35, 3.0), (x - 1.2, 3.25), (x - 11.0, 3.45), (x - 12.4, 3.3)]
    for i in range(7):
        q, r = x - 12.4 - i * 1.7, 3.25 - 0.17 * i
        prof += [(q - 0.3, r), (q - 1.1, r), (q - 1.2, r - 0.5), (q - 1.6, r - 0.5)]
    prof += [(x - 24.6, 1.5)]
    out.append(ring("sleeve", prof, y, z, m["soft"], 18))
    return out, (x - 24.0, y, z)


def lead(m, start, end, coil):
    """From the plug `start` round a tied coil to the relief `end`."""
    r = 1.35
    x, y, z = start
    cx, cy = coil
    pts = [(x, y, z), (x - 7, y, z - 1.2), (x - 16, y + 3, r + 0.6), (x - 26, y + 14, r), (x - 30, y + 30, r)]
    a0 = -0.6
    turns = 5
    n = 12 * turns
    for i in range(n + 1):
        t = i / n
        a = a0 + 2 * math.pi * turns * t
        k = 1 + 0.09 * math.sin(i * 1.7) * (1 - abs(2 * t - 1) ** 4)
        w = 1 - 0.42 * math.exp(-((math.cos(a)) ** 2) / 0.12)  # the tie draws the middle together
        pts.append((cx + 26 * k * math.cos(a), cy + 13.5 * k * w * math.sin(a), r + 0.4 + 2.35 * (i // 12) * (0.8 if i % 12 else 0.7)))
    x1, y1, z1 = end
    lx, ly, lz = pts[-1]
    pts += [((lx + x1) / 2 + 9, (ly + y1) / 2 - 7, lz * 0.6 + 2), (x1 + 2, y1 - 9, z1 * 0.72), (x1, y1 - 1, z1), (x1, y1 + 2.5, z1)]
    cable = geo.tube("lead", pts, r, m["soft"], 9, 6)
    top = 2.35 * turns
    tie = [[Vector((cx + dx, cy + (9.6 - e) * math.cos(t), max(0.25, 5.6 + (top * 0.62 - e) * math.sin(t)))) for t in [2 * math.pi * k / 20 for k in range(20)]] for dx, e in ((-5, 0), (5, 0), (5, 0.8), (-5, 0.8))]
    return [cable, geo.loft("tie", tie, m["black"], False, False, closed=True)]


__all__ = ["body", "lay", "lead", "plug"]
