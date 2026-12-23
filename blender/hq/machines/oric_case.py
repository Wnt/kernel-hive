"""Oric Atmos: black upper half, red lower half with its wedge, keys. Millimetres in the frame of the
flat upper case: x = 0 the middle, y = 0 the front edge, z = 0 the seam. `stand` tips it onto its feet.
Sizes and their sources: oric.sources.md."""

import math

import geo
import keyboard
from commodore import rounded
from machines import oric_art as prints
from machines.spectrum_case import raised

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

HW, D, WALL = 139.7, 177.8, 2.5
LEDGE, HP, Y0, Y1, TOP = 6.2, 135.3, 17.4, 167.4, 12.3  # the flange, and the raised deck on it
RED = -7.8  # underside of the red flange
BX, BY0, BY1, BZ0, BZ1 = 105.0, 18.8, 159.8, -16.5, -40.1  # the wedge under it
SLOPE = (BZ1 - BZ0) / (BY1 - BY0)
TILT = math.degrees(math.atan(-SLOPE))
FOOT = 4.0
NOSE, TAIL, SIDE = 5.0, 8.0, 4.0  # how far the round edges reach in
BAND0, BAND1, BAND2, BEND0, BEND1 = 121.4, 145.1, 135.7, -35.6, -15.9
SINK = 0.35


def belly(y):
    return BZ0 + SLOPE * (y - BY0)


def matrix(loc=(0, 0, 0)):
    """From the case frame to the desk: the wedge lies level, FOOT above it."""
    t = Matrix.Rotation(math.radians(TILT), 4, "X")
    low = (t @ Vector((0, BY0, BZ0))).z
    return Matrix.Translation(Vector((loc[0], loc[1], loc[2] + FOOT - low))) @ t


def stand(parts, loc):
    m = matrix(loc)
    for o in parts:
        o.data.transform(m)
    return parts


def plan(sx0, sy0, sy1, r, z, seg=5):
    """Loop in plan: half width, front, rear, corner radius."""
    return geo.xy(geo.rrect(2 * sx0, sy1 - sy0, r, seg, 0, (sy0 + sy1) / 2), z)


def rim(z0, z1, n=5, wall=0.0):
    """The round edge of either half, from the seam (z0) out to the flat (z1)."""
    out = []
    for i in range(n + 1):
        a = math.pi / 2 * i / n
        c = 1 - math.cos(a)
        out.append(plan(HW - wall - SIDE * c, wall + NOSE * c, D - wall - TAIL * c, max(4.5 - wall, 1.5), z0 + (z1 - z0) * math.sin(a)))
    return out


def ledge(y):
    """Top of the flange behind the deck, where the names of the sockets stand."""
    q = max(0.0, (y - (D - TAIL)) / TAIL)
    return 1.6 + (LEDGE - 1.6) * math.sqrt(max(0.0, 1 - q * q))


def round_poly(pts, r, n=3):
    """Polygon with its corners rounded by r."""
    out = []
    for i, p in enumerate(pts):
        a, b = Vector(pts[i - 1]) - Vector(p), Vector(pts[(i + 1) % len(pts)]) - Vector(p)
        q = min(r, a.length * 0.45, b.length * 0.45)
        a, b, c = Vector(p) + a.normalized() * q, Vector(p) + b.normalized() * q, Vector(p)
        out += [tuple(a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t) for t in (k / n for k in range(n + 1))]
    return out


def keyhole():
    """The opening round the keys: steps in and out with the rows."""
    u, x, y = prints.U, lambda v: prints.QX + v * prints.U, lambda r: prints.QY + (1.5 - (r - 1)) * prints.U
    rows = ((-1.0, 12.0), (-1.5, 12.5), (-1.25, 12.25), (-1.25, 11.75), (-0.75, 12.25))
    g = 0.45
    right, left = [], []
    for i, (a, b) in enumerate(rows):
        for side, v, s in ((right, b, 1), (left, a, -1)):
            wider = [s * (rows[j][s > 0] - v) > 0 if 0 <= j < 5 else None for j in (i - 1, i + 1)]
            top = y(i + 1) + (g if wider[0] is not True else -g)
            low = y(i + 1) - u - (g if wider[1] is not True else -g)
            if i and rows[i - 1][s > 0] == v:
                side[-1] = (x(v) + s * g, low)
                continue
            side += [(x(v) + s * g, top), (x(v) + s * g, low)]
    return round_poly(left[::-1] + right, 1.6)


def band(g=0.0, x=HP + 1):
    return [(-x, BAND0 + g), (x, BAND0 + g), (x, BAND1 - g), (BEND1, BAND1 - g), (BEND0, BAND2 - g), (-x, BAND2 - g)]


def dimples():
    out = []
    for i in range(14):
        for j in range(7):
            x, y = -121.7 + i * 6.45, 164.3 - j * 6.45
            c = lambda r, x=x, y=y: [(x + r * math.cos(math.pi * k / 4), y + r * math.sin(math.pi * k / 4)) for k in range(8)]  # noqa: E731
            out.append(geo.loft("t", [geo.xy(c(r), z) for r, z in ((1.75, TOP + 1), (1.75, TOP - 0.45), (1.3, TOP - 0.95), (0.5, TOP - 1.25))], None))
    return out


def upper(m, arts):
    loops = [plan(HW - 0.4, 0.4, D - 0.4, 4.2, 0.55), *rim(1.6, LEDGE), plan(HP + 0.6, Y0 - 1.7, Y1 + 1.3, 3, LEDGE)]
    loops += [plan(HP + 0.6 - 0.6, Y0 - 0.3, Y1 + 0.2, 2.6, TOP - 0.8), plan(HP - 0.25, Y0, Y1, 2.4, TOP - 0.2), plan(HP - 0.8, Y0 + 0.6, Y1 - 0.6, 2.0, TOP)]
    ob = geo.loft("upper", loops, m["case"])
    hollow = [plan(HW - WALL, WALL, D - WALL, 2, -1), plan(HW - WALL, WALL, D - WALL, 2, 1.6), plan(HW - WALL - 3, WALL + 4, D - WALL - 5, 2, LEDGE - WALL),
              plan(HP - 2, Y0 + 0.9, Y1 - 1.4, 1, LEDGE - WALL + 0.01), plan(HP - WALL, Y0 + 2, Y1 - 2, 1, TOP - WALL)]  # fmt: skip
    geo.cut(ob, [geo.loft("in", hollow, None)], m["case"])
    geo.cut(ob, [geo.prism("t", keyhole(), "z", 3, TOP + 3, None)], m["case"])
    geo.cut(ob, [geo.prism("t", band(), "z", TOP - SINK, TOP + 3, None)], m["case"])
    for s, y1 in ((-1, BAND2), (1, BAND1)):  # the band runs on down the ends of the deck
        geo.cut(ob, [geo.box("t", (2, y1 - BAND0, 9), (s * (HP + 1 - 0.3), (BAND0 + y1) / 2, LEDGE + 0.3), None, 0)], m["case"])
    geo.cut(ob, [geo.prism("t", geo.rrect(prints.BADGE[0] + 0.3, prints.BADGE[1] + 0.3, 1.7, 5, 105.3, 157.0), "z", TOP - 0.3, TOP + 1, None)], m["case"])
    geo.cut(ob, dimples(), m["case"])
    geo.shade(ob, math.radians(35))
    film = geo.prism("film", band(0.12, HP - 0.32), "z", TOP - SINK - 0.05, TOP - 0.1, m["gloss"])
    geo.cut(film, dimples(), m["gloss"])
    geo.shade(film, math.radians(35))
    p = [ob, film]
    for s, y1 in ((-1, BAND2), (1, BAND1)):
        p.append(geo.box("film", (0.3, y1 - BAND0 - 0.24, 5.7), (s * (HP - 0.22), (BAND0 + y1) / 2, LEDGE + 0.32), m["gloss"], 0))
    p.append(rounded(m, arts, "badge", *prints.BADGE, 1.6, (105.3, 157.0, TOP - 0.12), (1, 0, 0), (0, 1, 0)))
    for n, x, w in prints.REAR_NAMES:
        p.append(raised(n, arts["raised"][n], (x - w / 2, 168.95, lambda y: ledge(y) + 0.25), 0.7, m["case"], m["case"]))
    ring = [plan(HW - 1.4, 1.4, D - 1.4, 3, z) if o else plan(HW - WALL - 0.2, WALL + 0.2, D - WALL - 0.2, 2, z) for o, z in ((1, -1.6), (1, 1.2), (0, 1.2), (0, -1.6))]
    p.append(geo.loft("lip", ring, m["black"], closed=True))  # the dark line between the halves
    for n, (x0, x1, _, _) in HOLES.items():  # tongues that close the upper part of each opening
        low = {"uhf": -15.0, "din": -14.8, "bus": -13.7}[n]
        p.append(geo.box("tongue", (x1 - x0 - 0.5, TONGUE[1] - TONGUE[0], 1.5 - low), ((x0 + x1) / 2, sum(TONGUE) / 2, low), m["case"], 0.3, 1))
    return p


TONGUE = (158.5, 159.5)  # plates in front of the sockets (158.4), about flush with the wall (159.8)
# openings of the rear: x0, x1, lower edge, radius of the lower corners
HOLES = {"uhf": (81.7, 93.4, -26.9, 5.4), "din": (13.4, 50.2, -30.7, 7.5), "bus": (-94.9, 0.1, -22.9, 2.2)}
SCREWS = ((-111.4, 12.3), (111.4, 12.3), (6.8, 12.3), (-111.4, 165.9), (111.4, 165.9), (6.8, 165.9))
FEET = ((-94.3, 29.2), (94.3, 29.2), (-94.3, 148.9), (94.3, 148.9))
SPEAKER, SR, SFLOOR = (-26.4, 108.0), 32.7, -25.9


def on_belly(parts, x, y):
    """Parts drawn with z = 0 the surface and +z into the case, put on the sloping underside."""
    for o in parts:
        geo.move(o, (x, y, belly(y)), (-TILT, 0, 0))
    return parts


def screw(m, x, y, z, r=3.2):
    """Pozidriv head that looks down; z its face."""
    p = [geo.cylinder("screw", r, z, z + 1.8, "z", m["screw"], (x, y), 14, 0.4)]
    p += [geo.move(geo.box("cross", (w, d, 0.25), (0, 0, 0), m["void"], 0), (x, y, z - 0.04), (0, 0, 20)) for w, d in ((3.8, 0.9), (0.9, 3.8))]
    return p


def lower(m, arts):
    b = lambda i: lambda x, y: belly(y) + i  # noqa: E731
    loops = [plan(HW - 0.4, 0.4, D - 0.4, 4.2, -0.55), *rim(-1.6, RED), plan(BX + 0.8, BY0 - 0.8, BY1 + 0.8, 3, RED), plan(BX + 0.15, BY0 - 0.15, BY1 + 0.15, 2.6, RED - 0.8)]
    loops += [plan(BX - i, BY0 + i, BY1 - i, 2.5, b(h)) for i, h in ((0, 1.8), (0.5, 0.55), (1.8, 0))]
    ob = geo.loft("lower", loops, m["red"])
    w = WALL
    hollow = [plan(HW - w, w, D - w, 2, 1), plan(HW - w, w, D - w, 2, -1.6), plan(HW - w - 3, w + 4, D - w - 5, 2, RED + w), plan(BX - w, BY0 + w, BY1 - w, 1.5, RED + w - 0.01),
              plan(BX - w, BY0 + w, BY1 - w, 1.5, b(w))]  # fmt: skip
    room = geo.loft("in", hollow, None)
    geo.cut(room, [geo.cylinder("t", SR + w, -60, SFLOOR + w, "z", None, SPEAKER, 48)])
    geo.cut(ob, [room], m["red"])
    geo.cut(ob, [geo.cylinder("t", SR, -60, SFLOOR, "z", None, SPEAKER, 48)], m["red"])
    x, y = SPEAKER
    slots = [geo.box("t", (14.8, 2.8, 8), (x + s * 9.0, y - 0.5 + (j - 2.5) * 5.78, SFLOOR - 2), None, 0) for s in (-1, 1) for j in range(6)]
    geo.cut(ob, slots, m["red"])
    geo.cut(ob, on_belly([geo.cylinder("t", 8.7, -2, 0.7, "z", None, (0, 0), 28)], *FEET[0]) + [o for f in FEET[1:] for o in on_belly([geo.cylinder("t", 8.7, -2, 0.7, "z", None, (0, 0), 28)], *f)], m["red"])
    holes = [geo.box("t", (10.2, 8.0, 40), (-92.6, 121.8, -60), None, 0), geo.prism("t", geo.rrect(6.8, 5, 1.6, 3, 86.9, 109.1), "z", -60, -20, None), geo.cylinder("t", 3.0, -60, -20, "z", None, (75.6, 79), 16)]
    geo.cut(ob, holes, m["red"])
    geo.cut(ob, [geo.cylinder("t", 4.5, RED - 2, RED + 1.3, "z", None, q, 20) for q in SCREWS if q[0] != 6.8 or q[1] > 20], m["red"])
    geo.cut(ob, [geo.box("t", (130.4, 9.0, 2), (0, 12.25, RED - 1.7), None, 0)], m["red"])  # sunk field of the label
    for x0, x1, z, r in HOLES.values():
        geo.cut(ob, [geo.prism("t", geo.rrect(x1 - x0, -8.0 - z, (r, 0.3, 0.3, r), 7, (x0 + x1) / 2, (z - 8.0) / 2), "y", 150, 165, None)], m["red"])
        geo.cut(ob, [geo.box("t", (x1 - x0, 4.6, 6), ((x0 + x1) / 2, 157.4, -8.4), None, 0)], m["red"])  # way down for the tongue through the flange
    geo.shade(ob, math.radians(35))
    p = [ob]
    for q in SCREWS:
        if q != (6.8, 12.3):  # that one is under the label
            p += screw(m, *q, RED + 0.5)
    p.append(geo.decal("p_warranty", *prints.WARRANTY, (0, 12.25, RED + 0.12), (-1, 0, 0), (0, 1, 0), m["plate"], arts["warranty"][0]))
    for f in FEET:
        c = lambda r: [(r * math.cos(math.pi * k / 12), r * math.sin(math.pi * k / 12)) for k in range(24)]  # noqa: E731
        p += on_belly([geo.loft("foot", [geo.xy(c(r), z) for r, z in ((7.7, 0.69), (7.5, -1.0), (6.3, -FOOT + 0.5), (5.8, -FOOT))], m["rubber"])], *f)
    p += on_belly([geo.loft("gate", [geo.xy([(r * math.cos(math.pi * k / 8), r * math.sin(math.pi * k / 8)) for k in range(16)], z) for r, z in ((4.6, 0.1), (4.2, -0.25), (2.6, -0.5))], m["red"])], 0.8, 52)
    # speaker behind the slots
    p.append(geo.cylinder("fill_cone", 27, SFLOOR + WALL + 1.2, SFLOOR + WALL + 1.6, "z", m["black"], SPEAKER, 24))
    return p


# --- keys -----------------------------------------------------------------------------------

BASE = 8.8  # foot of the caps
SCULPT = {1: (1.2, 8), 2: (0.7, 4), 3: (-0.1, 0), 4: (-0.3, -5), 5: (-0.1, -7)}


def caps(m, arts):
    out = []
    for tone in "kr":
        ks, wide = [], []
        for name, a, b, r, t, step in prints.keys():
            if t != tone:
                continue
            ca, cb = prints.cap_span(a, b, step)
            y = prints.QY + (2 - r) * prints.U
            k = keyboard.Key(prints.QX + ca * prints.U, -y - prints.U / 2, (cb - ca) * prints.U, prints.U, (), "a", r, 0.0 if name == "SPACE" else 0.75)
            k.rect = arts["keys"].get(name, arts["patch"][tone])
            (wide if step else ks).append(k)
            if step:
                w, h = (b - a) * prints.U, prints.U
                cx = prints.QX + (a + b) / 2 * prints.U
                z = 5.6 + SCULPT[r][0]
                lp = [geo.xy(geo.rrect(w - i, h - j, q, 3, cx, y + e), v) for i, j, q, e, v in ((0.95, 0.95, 0.7, 0, 0), (1.9, 3.0, 1.0, 0.4, z - 0.6), (2.2, 3.4, 1.0, 0.4, z - 0.12), (2.9, 4.2, 0.8, 0.4, z))]
                o = geo.loft("caps", lp, m["key"], False)
                lay = o.data.uv_layers.new(name="art")
                for d in lay.data:
                    d.uv = arts["patch"][tone][:2]
                out.append(o)
        out.append(keyboard.caps("caps", ks, {"a": m["key"]}, arts["patch"][tone], prints.CAP_TOP, 9.0, 0.5, SCULPT, 1.7, True, 3, False))
        if wide:
            out.append(keyboard.caps("caps", wide, {"a": m["key"]}, arts["patch"][tone], prints.WIDE_TOP, 9.0, 0.5, SCULPT, 1.7, True, 3, False))
    for o in out:
        geo.move(o, (0, 0, BASE))
    return out


def keybed(m):
    """Board and black switches under the keys, seen in the gaps."""
    p = [geo.box("bed", (266, 109, 1.6), (0, 73.1, 4.0), m["plate_dark"], 0)]
    for _, a, b, r, _, _ in prints.keys():
        for q in [(a + b) / 2] if b - a < 3 else [a + 0.8, (a + b) / 2, b - 0.8]:
            p.append(geo.box("switch", (13.6, 13.6, 3.4), (prints.QX + q * prints.U, prints.QY + (2 - r) * prints.U, 5.5), m["black"], 0))
    return p
