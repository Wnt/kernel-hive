"""Sheet metal of the Sun Fire V120: chassis, front sheet, underside, plastic runners with the rack brackets over them, and the lid.
Places from the service manual's drawings and, by a flat fit on the four corners of the lid and of the floor, from the photos of the
top and the underside. Frame of the server: v120_layout.py.
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines.v120_layout import EAR, RUN, F, H, R, W

XC = 208.0  # outside of the chassis walls, inside the lid
FLOOR = 0.4
LOGO = (0.6, 175.9, 378.5)  # middle x, y and width of the mark on the lid
NUTS = [(-195.2, 442.6), (-194.2, 292.8), (-194.2, 184.1), (-180.7, 166.4), (-61.0, 456.1), (-48.5, 338.5), (-68.2, 292.3), (-68.3, 185.3), (-56.1, 117.0), (-34.1, 160.1), (-13.4, 258.0),
        (7.8, 440.9), (18.9, 353.5), (89.7, 441.6), (88.6, 223.8), (88.5, 196.1), (134.8, 233.0), (195.3, 204.5)]  # fmt: skip
HOLES = [(-171.3, 108.8), (-176.8, 47.1), (-85.3, 91.8), (-85.8, 46.3), (-1.2, 161.3), (-1.3, 71.5), (71.0, 161.1), (71.2, 71.5), (111.7, 161.0), (112.2, 71.2), (184.8, 160.8), (185.6, 70.6)]
SLOTS = [(-201.3, 109.2), (-201.8, 59.1), (-70.1, 116.0), (-70.6, 55.7), (-20.6, 170.2), (-20.7, 75.6), (92.1, 170.3), (90.3, 150.4), (90.5, 90.5), (92.7, 75.5), (204.0, 149.9), (204.0, 90.3)]
HOOKS = [(101.7, 230.7), (200.2, 231.5)]
BAYS = ((-22.0, 89.5), (92.5, 205.0))  # of the two disks
BAY_Z = (3.0, 41.0)
SCREWS = (443.0, 368.0, 286.0)  # of the runner


def underside(m, arts):
    """What one sees of the floor from below: press nuts, holes, slots and two labels. All stay above the desk."""
    out = []
    z = FLOOR
    for x, y in NUTS:
        out.append(geo.cylinder("nut", 2.9, z - 0.3, z + 0.2, "z", m["steel"], (x, y), 6))
        out.append(geo.face("nutbore", [(x + 1.3 * math.cos(t), y + 1.3 * math.sin(t), z - 0.32) for t in (math.pi * i / 4 for i in range(8))], (0, 0, -1), m["dark"]))
    out += [geo.face("hole", [(x + 1.7 * math.cos(t), y + 1.7 * math.sin(t), z - 0.04) for t in (math.pi * i / 5 for i in range(10))], (0, 0, -1), m["dark"]) for x, y in HOLES]

    def slab(x, y, a, b):
        return geo.face("slot", [(x - a, y - b, z - 0.04), (x + a, y - b, z - 0.04), (x + a, y + b, z - 0.04), (x - a, y + b, z - 0.04)], (0, 0, -1), m["dark"])

    out += [slab(x, y, 0.8, 4.2) for x, y in SLOTS] + [slab(x, y, 4.2, 3.0) for x, y in HOOKS]
    out += [slab(125.0, 234.4, 0.8, 5.0), slab(144.8, 234.5, 0.8, 5.0), slab(46.7, 448.6, 4.6, 0.8), slab(-180.7, 172.0, 2.0, 0.7), slab(-180.7, 160.0, 2.0, 0.7)]
    # both labels are read with the rear of the machine to the left of the reader: up is -x, right is -y
    out.append(geo.decal("rating", 118, 81, (-128.2, 378.2, z - 0.1), (0, -1, 0), (-1, 0, 0), m["print"], arts["rating"][0]))
    out.append(geo.decal("caution", 39, 3.8, (-85.2, 417.7, z - 0.14), (0, -1, 0), (-1, 0, 0), m["print"], arts["caution"][0]))
    return out


def front_sheet(m, arts):
    """Front of the chassis behind the bezel: openings of the drive bay and of the two disks; the small holes are print."""
    k = m["galv"]
    a, b = BAY_Z
    holes = [kit.rect(p, q, a, b) for p, q in BAYS] + [kit.rect(-206.6, -72.0, 2.2, 19.4)]
    holes += [kit.rect(-76.0, -63.0, 35.5, 39.4), kit.rect(-68.0, -56.0, 5.5, 9.7)]
    out = [kit.sheet("front", kit.rect(-XC, XC, FLOOR, 42.0), holes, F + 0.4, F + 1.6, k, back=True)]
    u0, v0, u1, v1 = arts["chassisholes"][0]
    for p, q, c, d in ((-206, -186, 19.6, 42), (-119, -72, 19.6, 42), (-72, -22, 1, 42)):  # beside the drive and the card holder
        rect = (u0 + (u1 - u0) * (p + 206) / 184, v0 + (v1 - v0) * (c - 1) / 41, u0 + (u1 - u0) * (q + 206) / 184, v0 + (v1 - v0) * (d - 1) / 41)
        out += [geo.decal("chassisholes", q - p, d - c, ((p + q) / 2, y, (c + d) / 2), (1, 0, 0), (0, 0, 1), m["decal"], rect) for y in (F + 0.34, F + 1.68)]
    out.append(kit.block("lip", -XC, XC, F + 1.4, F + 13, 41.0, 42.0, k))
    return out


def chassis(m, arts):
    k = m["galv"]
    out = [kit.block("floor", -XC, XC, F + 0.4, R - 0.4, FLOOR, FLOOR + 1.2, k)]
    for s in (-1, 1):
        out.append(kit.block("side", s * XC, s * (XC - 1.2), F + 1.6, R - 1.2, FLOOR + 1.2, 41.6, k))
    out.append(kit.block("fill_dark", -205, 205, F + 6, R - 40, 3, 40, m["dark"]))
    return out + front_sheet(m, arts) + underside(m, arts)


def runner(m, arts, s):
    """Plastic runner: a channel section 8.9 mm proud of the metal, rounded at the rear, with its three steps."""
    y1 = 470.0
    out = []
    zs = {402.0: 0.0, 322.0: 1.2, 254.0: 0.0, 186.0: 1.2}

    def drop(y):
        d = 0.0
        for e in sorted(zs, reverse=True):
            if y <= e:
                d = {402.0: 1.2, 322.0: 0.0, 254.0: 1.2, 186.0: 0.0}[e]
        return d

    ys = [26.0, 185.6, 186.4, 253.6, 254.4, 321.6, 322.4, 401.6, 402.4, 432.0]
    top = [(y, 38.8 - drop(y)) for y in ys]
    r = 13.0
    mid = 21.0
    end = [(442.0, 37.2), (456.0, 34.6)] + [(y1 - r + r * math.sin(t), mid + r * math.cos(t)) for t in (math.radians(10 + 20 * i) for i in range(9))] + [(456.0, 7.4), (442.0, 5.2)]
    low = [(y, 3.4 + drop(y) * 0.6) for y in reversed(ys)]
    outline = top + end + low
    n = len(outline)

    def ring(x, d):
        """The same outline drawn in by d, for the sloping edge and the hollow."""
        c = []
        for i, (y, z) in enumerate(outline):
            if i < len(ys):
                c.append((y, z - d))
            elif i >= n - len(ys):
                c.append((y, z + d))
            else:
                v = geo.Vector((y - 440.0, (z - mid) * 1.6)).normalized()
                c.append((y - v.x * d, z - v.y * d))
        return geo.yz(c, s * x)

    ob = geo.loft("runner", [ring(W + 0.05, 0.0), ring(W + 1.6, 0.0), ring(RUN - 0.6, 2.6), ring(RUN, 3.2), ring(RUN, 5.2), ring(RUN - 2.2, 6.4)], m["black"], True, True)
    geo.shade(ob, math.radians(30))
    out.append(ob)
    for y in SCREWS:
        out += side_screw(m, arts, s, y, 21.0, RUN - 2.2)
    return out


def side_screw(m, arts, s, y, z, x, r=3.7):
    out = [geo.cylinder("flathead", r, s * (x - 0.6), s * (x + 0.35), "x", m["steel"], (y, z), 14)]
    out.append(geo.decal("d_cross", r * 1.3, r * 1.3, (s * (x + 0.4), y, z), (0, s, 0), (0, 0, 1), m["decal"], arts["cross"][0]))
    return out


def bracket(m, arts, s):
    """Rack bracket: black sheet over the front third of the runner, with its ear."""
    k = m["black"]
    x = RUN + 0.7
    y0, y1 = 17.0, 167.5
    out = []
    plate = kit.sheet("bracket", kit.rect(y0, y1, 1.6, 36.4), [kit.rect(58.0, 128.0, 8.0, 27.0, 2.4, 2), kit.rect(47.5, 53.5, 11.0, 25.0, 2.0, 2)], s * x, s * (x - 1.8), k, axis="x", back=True)
    out.append(plate)
    out.append(kit.block("bracketback", s * (RUN - 3.0), s * (RUN - 3.6), 44, 131, 6, 29, k))
    out.append(geo.hull("bracketslope", [(s * x, y0 + 7, 36.4), (s * x, y1, 36.4), (s * (x - 1.8), y1, 36.0), (s * (x - 1.8), y0 + 7, 36.0)],
                        [(s * (x - 3.2), y0 + 7, 40.2), (s * (x - 3.2), y1, 40.2), (s * (x - 5.0), y1, 39.8), (s * (x - 5.0), y0 + 7, 39.8)], k))  # fmt: skip
    for y in (140.0, 39.5):
        out += side_screw(m, arts, s, y, 19.6, x)
    e = [(x - 0.6, 3.4), (EAR - 2.4, 3.4), (EAR, 5.8), (EAR, 39.6), (EAR - 2.4, 42.0), (x - 0.6, 42.0)]
    slots = [geo.rrect(9.6, 6.6, 3.2, 4, 228.9, z) for z in (8.9, 36.2)]
    ear = kit.sheet("ear", [(s * a, b) for a, b in e], [[(s * a, b) for a, b in q] for q in slots], y0 - 1.0, y0 + 1.0, k, back=True)
    return [*out, ear]


def handle(m):
    """Pressed bulge in the middle of the lid's rear edge, 13.6 mm deep: a finger pull."""
    x0, x1, n = 10.4, 87.2, 18
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    loops = []
    for i in range(n + 1):
        t = -math.cos(math.pi * i / n)
        g = max(0.0, 1 - abs(t) ** 3.2) ** (1 / 2.0)
        out_, low = 13.0 * g, 28.4 + 7.6 * (1 - g)
        top = 40.6
        arc = [(R + 0.4, top)]
        arc += [(R + 0.6 + out_ * math.sin(a), low + (top - low) * math.cos(a) ** 0.8 if a < math.pi / 2 else low) for a in (math.pi / 2 * j / 7 for j in range(1, 8))]
        arc += [(R + 0.4, low)]
        loops.append(geo.yz(arc, mid + half * t))
    ob = geo.loft("pull", loops, m["lid"])
    geo.shade(ob, math.radians(40))
    return ob


def lid(m, arts):
    k = m["lid"]
    t = 1.0
    prof = [(-W, 28.4), (-W, H - 0.9), (-W + 0.9, H), (W - 0.9, H), (W, H - 0.9), (W, 28.4), (W - t, 28.4), (W - t, H - t), (-W + t, H - t), (-W + t, 28.4)]
    out = [geo.prism("lid", prof, "y", F, R + 0.2, k)]
    # rear edge: bent down 5.3 mm, lower in the middle, with the ear of the captive screw
    cx, cz, r = -25.3, 35.7, 6.4
    ear = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in (math.pi * i / 8 for i in range(8, 17))]
    lip = [(W - 0.4, H - 0.6), (-W + 0.4, H - 0.6), (-W + 0.4, 38.3), (cx - r - 2, 38.3), *ear, (cx + r + 2, 38.3), (4.0, 38.3), (9.0, 30.4), (88.4, 30.4), (90.0, 38.3), (W - 0.4, 38.3)]
    out.append(kit.sheet("lidlip", lip, [kit.disc(cx, cz, 3.0, 14)], R + 1.3, R + 0.2, k, back=True))
    out.append(handle(m))
    out += knurled(m, arts, cx, cz, R + 1.3)
    x, y, w = LOGO
    out.append(geo.decal("lidlogo", w, w / arts["lidlogo"][1], (x, y, H + 0.07), (1, 0, 0), (0, 1, 0), m["decal"], arts["lidlogo"][0]))
    return out


def knurled(m, arts, x, z, y, r=3.6, ln=6.2):
    """Black captive screw with a knurled head and a cross in it."""
    n = 24

    def ring(q, d, deep=0.0):
        return geo.xz([(x + (q - deep * (i % 2)) * math.cos(2 * math.pi * i / n), z + (q - deep * (i % 2)) * math.sin(2 * math.pi * i / n)) for i in range(n)], d)

    ob = geo.loft("captive", [ring(2.4, y - 5), ring(2.4, y + 1.4), ring(r, y + 1.4), ring(r, y + 1.8, 0.35), ring(r, y + ln - 0.8, 0.35), ring(r - 0.9, y + ln)], m["black"])
    geo.shade(ob, math.radians(24))
    return [ob, geo.decal("d_cross", r * 1.25, r * 1.25, (x, y + ln + 0.05, z), (-1, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0])]
