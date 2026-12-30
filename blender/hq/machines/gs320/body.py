"""Frame, roof, side panels and feet of the three cabinets of the AlphaServer GS320. Outline and openings SCALED from the maker's front
view and plan (site preparation guide, figures 1-7 and 2-2), on the 2000 x 1000 x 1700 mm that the guide gives."""

import geo
import ports

from machines.gs320.shape import CABS, D, TOP, Y0, Y1
from machines.onyx.shape import screws, slab

# perforated windows in the roof: x from the left side of the cabinet, y from the rear
ROOF = {"two": [(87, 582, 156, 774)], "one": [(18, 61, 156, 774), (137, 712, 156, 774)], "power": [(63, 537, 48, 853)]}
OPEN = {"logic": (-950.0, 348.0, D(1570), D(65)), "power": (453.0, 971.0, D(1588), D(65))}  # openings of the frame


def roof(m, cab):
    a, b = CABS[cab]
    z0, z1, s = D(16), TOP, m["slate"]
    p = []
    wins = [(a + u, a + v, Y1 - r, Y1 - q) for u, v, q, r in ROOF[cab]]
    a, b = a + 0.6, b - 0.6
    last, y0, y1 = a, wins[0][2], wins[0][3]
    p += [slab("roof", a, b, Y0, y0, z0, z1, s, 1.2, 1), slab("roof", a, b, y1, Y1, z0, z1, s, 1.2, 1)]
    for u, v, _, _ in wins:
        p.append(slab("roof", last, u, y0, y1, z0, z1, s))
        p += [
            slab("roof_mesh", u, v, y0, y1, z0 + 6, z0 + 9, m["meshd"]),
            slab("roof_under", u, v, y0, y1, z0 + 1, z0 + 2, m["void"]),
        ]
        last = v
    return [*p, slab("roof", last, b, y0, y1, z0, z1, s)]


def frame(m, arts):
    s, p = m["slate"], []
    z0, z1 = 55.0, D(16.5)
    ends = {"logic": (-998.4, 399.4), "power": (400.6, 998.4)}
    for k, (a, b, c, d) in OPEN.items():
        lo, hi = ends[k]
        for y0, y1 in ((Y0, Y0 + 42), (Y1 - 42, Y1)):
            p += [slab("post", lo, a, y0, y1, z0, z1, s, 1.5, 1), slab("post", b, hi, y0, y1, z0, z1, s, 1.5, 1)]
            p += [slab("beam", a, b, y0, y1, d, z1, s, 0), slab("beam", a, b, y0, y1, z0, c, s, 0)]
        p.append(slab("floor", lo, hi, Y0 + 42, Y1 - 42, z0, z0 + 40, m["shade"]))
        p += [
            slab("beam_side", x0, x1, Y0 + 42, Y1 - 42, z1 - 50, z1, s, 0) for x0, x1 in ((lo, lo + 30), (hi - 30, hi))
        ]
    for e in (-1, 1):  # seam between the frames of the two system cabinets
        y = e * (Y1 + 0.3)
        p += [
            slab("seam", -298.5, -297.3, *sorted((y, y - e)), a, b, m["black"]) for a, b in ((z0, D(1570)), (D(65), z1))
        ]
    p += screws(m, [(x, z) for x in (-990, -965, 366, 384) for z in (92, 118, 1650, 1668)], Y0, 4, 2, n=6, arts=arts)
    p += screws(m, [(x, z) for x in (415, 985) for z in (92, 118, 1648, 1668)], Y0, 4, 2, n=6, arts=arts)
    for n, w, x, z in (("legend", 60, 500, 1659.4), ("alphapowered", 39, 712, 1660)):
        p.append(geo.decal("d_" + n, w, w / arts[n][1], (x, Y0 - 0.4, z), (1, 0, 0), (0, 0, 1), m["decal"], arts[n][0]))
    return p


def sides(m):
    return [slab("side", e * 998.6, e * 1000.0, Y0 + 3, Y1 - 3, 57, D(18), m["slate"]) for e in (-1, 1)]


def feet(m):
    c, p = ports.circle, []
    for x in (-960, -330, -262, 360, 440, 960):
        for y in (-405, 405):
            st = [
                (c(20, 10), 0.0),
                (c(24, 10), 0.0),
                (c(24, 10), 8.0),
                (c(12, 10), 14.0),
                (c(8, 10), 16.0),
                (c(8, 10), 56.0),
            ]
            p.append(geo.loft("foot", [geo.xy([(x + a, y + b) for a, b in q], z) for q, z in st[1:]], m["black"]))
    for x in (-880, -420, -200, 290, 520, 880):  # castors behind the feet
        for y in (-340, 340):
            p += [
                geo.cylinder("castor", 25, x - 11, x + 11, "x", m["black"], (y, 25), 10),
                slab("fork", x - 15, x + 15, y - 20, y + 20, 44, 56, m["steel"]),
            ]
    return p


def parts(m, arts):
    return {"frame": frame(m, arts), "roof": [o for c in CABS for o in roof(m, c)], "sides": sides(m), "feet": feet(m)}
