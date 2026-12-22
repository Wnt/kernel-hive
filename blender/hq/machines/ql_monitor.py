"""The Vision QL monitor ("sinclair VISION QL", made by Kaga). Its owner's manual gives the size, 320 W x 303 H x 393 D mm,
and a drawing of front and rear. A camera was fitted to nine corners of the cabinet in the one open photo: the proportions of
the cabinet come from that (about 1 % of the picture), in units of a 330 mm wide front, and SCALE brings them to 320 mm.
What the size leaves over is the plinth and the tube cover of the drawing, neither of which shows in the photo.
Built round the middle of the front frame, y back, and leaned back afterwards on its sloping underside."""

import math

import geo
from machines.bbc_cub import loop
from machines.ql_case import bx
from parts import mark

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

MW, MH, MD = 330.0, 266.0, 288.0
LEAN = 13.6  # degrees, the slope of the underside
CZ, RADIUS, APEX = 8.0, 500.0, 9.0  # middle of the tube
GLASS, RASTER = (258.0, 188.0), (218.0, 163.5)
SCALE = 320.0 / 330.0
FULL_H = 303.0
# the rear, in real millimetres: its plane, half width and lower edge; seen from behind, left is +x
RY, RZ = MD * SCALE, -78.8 * SCALE
COVER, COVER_Z, COVER_D = (157.0, 152.0), RZ + 125, 59.5
LEADS = ((107.0, RZ + 88), (107.0, RZ + 60))  # exits of the picture and mains leads: x, z


def glass_y(x, z):
    return geo.tube_y(x, z, 0, APEX, RADIUS)


def cabinet(m):
    def lp(hw, zt, zb, y, r=4.0):
        return geo.xz(geo.rrect(2 * hw, zt - zb, r, 3, 0, (zt + zb) / 2), y)

    seam = 48.0
    front = geo.loft("cabfront", [lp(163.2, 134.2, -133, 7.4), lp(164.6, 135.6, -134, 8.4), lp(163.6, 138, -138.5, seam)], m["case"], False, False)
    body = geo.loft("cabinet", [lp(163.2, 137.6, -138.1, seam + 0.1), lp(163.6, 138.0, -138.5, seam + 0.5), lp(151.4, 150.2, -80.0, MD - 1.2), lp(150.2, 149.0, -78.8, MD)], m["case"], False, True)
    slats = [bx(x0 + i * 7.75, x0 + i * 7.75 + 3.0, 242, MD + 5, 137, 160) for x0 in (-126, 13.5) for i in range(14)]
    geo.cut(body, slats, m["void"])
    p = [front, body, geo.prism("seam", geo.rrect(326.0, 274, 4, 3, 0, 0), "y", seam - 0.5, seam + 0.6, m["void"])]
    for s in (-1, 1):  # sunk screw at the joint of the two shells
        x = 163.3 * s
        p.append(geo.cylinder("cup", 5.2, *sorted((x - s * 4, x - s * 0.2)), "x", m["black"], (seam + 7.0, 86), 18, 0.4))
        p.append(geo.cylinder("screw", 3.4, *sorted((x - s * 4, x + s * 0.1)), "x", m["steel"], (seam + 7.0, 86), 14, 0.5))
    return p


def front(m, arts):
    f = m["case"]

    def r(w, h, rad, y, cz=0.0):
        return geo.xz(geo.rrect(w, h, rad, 4, 0, cz), y)

    # frame, step, field, funnel to the mask
    rings = [r(328, 264, 4, 7.6), r(MW, MH, 5, 5.6), r(MW, MH, 5, 1.0), r(MW - 0.6, MH - 0.6, 4.7, 0.3), r(MW - 2, MH - 2, 4, 0), r(309, 250, 1.6, 0, -4), r(308, 249, 1.2, 0.8, -4), r(308, 249, 1.2, 3.2, -4)]
    rings += [r(277, 192, 1.6, 3.2, 11.5), r(275, 190, 2, 4.0, 11.5), r(258, 181, 6, 21, 8.4)]
    frame = geo.loft("frame", rings, f, False, False)
    geo.shade(frame, math.radians(28))
    lip = lambda q: lambda x, z: glass_y(x, z) + q  # noqa: E731
    mask = [loop(260, 183, 14, 20.5, 8.4, 0, 6, 6), loop(253, 180, 15, lambda x, z: max(20.5, glass_y(x, z) - 1.0), CZ, 1.0, 6, 6), loop(245, 174, 14, lip(-2.4), CZ, 2.0, 6, 6), loop(241, 170, 13, lip(-2.0), CZ, 2.2, 6, 6),
            loop(239, 168, 12, lip(0.8), CZ, 2.2, 6, 6)]  # fmt: skip
    ring = geo.loft("surround", mask, m["black"], False, False)
    geo.shade(ring, math.radians(50))
    p = [frame, ring, *controls(m, arts)]
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"])
    return [*p, edge], screen


def controls(m, arts):
    """Shelf under the picture, four flaps, two knobs (brightness; push-on power switch), the power lamp and the lettering."""
    p = [bx(-153.6, 153.6, -0.6, 4, -106.5, -102.6, m["black"], 0.4, "shelf", 1)]
    for a, b in ((-153.6, 42.2), (43.0, 86.2), (87.0, 129.4), (130.2, 153.6)):
        p.append(bx(a, b, 1.0, 5, -127.6, -107.2, m["case"], 0.5, "flap", 1))
    lamp = (117.0, 122.8, -119.2, -117.0)  # sunk window under POWER
    geo.cut(p[3], [bx(lamp[0], lamp[1], -1, 2.6, *lamp[2:])], m["black"])
    p.append(bx(lamp[0] - 0.1, lamp[1] + 0.1, 1.8, 2.8, lamp[2] - 0.1, lamp[3] + 0.1, m["led"], 0, "lamp"))
    for x0, x1, z in ((-123, -96, 116.5), (91, 114, 116.5), (-128, -101, -105.8), (84, 108, -105.8)):  # catches of a filter
        p.append(bx(x0, x1, -0.2, 4, z, z + 4.6, m["black"], 0.4, "catch", 1))
        p.append(bx(x1 - 4, x1, -1.4, 3, z - 1.6, z + 1.6, m["black"], 0.3, "catch", 1))
    for x in (54.0, 98.0):
        n = 40
        c = lambda q, y, x=x, n=n: geo.xz([(x + (q - (0.35 if i % 2 and q > 5.9 else 0)) * math.cos(2 * math.pi * i / n), -116.8 + (q - (0.35 if i % 2 and q > 5.9 else 0)) * math.sin(2 * math.pi * i / n)) for i in range(n)], y)  # noqa: E731
        k = geo.loft("knob", [c(6.4, 0.9), c(6.4, -9.4), c(5.6, -10.4), c(5.0, -10.4), c(4.8, -10.0)], m["soft"], False, True)
        geo.shade(k, math.radians(25))
        p.append(k)
    f = 0.93
    p.append(mark(m, arts, "monlogo", arts["h"]["monlogo"], (-122.0, f, -115.2)))
    p.append(mark(m, arts, "vision", 9.4, (-97.0, f, -116.6)))
    p.append(mark(m, arts, "BRIGHT", 2.0, (74.0, f, -112.6)))
    p.append(mark(m, arts, "onoff", 7.4, (109.2, f, -115.4)))
    p.append(mark(m, arts, "MPOWER", 2.2, (120.0, f, -112.4)))
    return p


def plate(m, w, h, x, z, deep, r=1.0):
    """A plate let into the rear wall: the cutter for its recess and the plate, whose joint stays open round it."""
    q = lambda i, y: geo.xz(geo.rrect(w - 2 * i, h - 2 * i, r, 2, x, z), RY + y)  # noqa: E731
    return geo.loft("t", [q(0, -deep - 1), q(0, 2)], None), geo.loft("plate", [q(0.6, -deep - 1.2), q(0.6, -deep), q(0.9, -deep + 0.3)], m["case"], False)


def rear(m, body):
    """Everything on the rear wall, from the drawing in the owner's manual (+-10 %)."""
    p, cuts = [], []
    # cover of the tube's neck: all sides slope, a plain panel in its end
    w, h = COVER
    q = lambda i, d, r=3.0, x=0.0: geo.xz(geo.rrect(w - 2 * i, h - 2 * i - x, r, 3, 0, COVER_Z), RY + d)  # noqa: E731
    e, dx = COVER_D, 13.0
    cover = geo.loft("cover", [q(0, -1), q(0, 0.6), q(dx - 1.2, e - 2.0), q(dx - 0.5, e - 0.6), q(dx + 0.9, e), q(22, e, 2, 14), q(22.4, e - 1.2, 2, 14)], m["case"], False)
    geo.shade(cover, math.radians(26))
    p.append(cover)
    p.append(geo.loft("coverjoint", [q(-0.7, 0.05), q(0.4, 0.05)], m["void"], False, False))
    for w1, h1, x, z, d in ((49, 124, 108, RZ + 103, 1.4), (19, 15, -96, RZ + 121, 1.0), (98, 19, -9, RZ + 27, 1.0)):
        c, pl_ = plate(m, w1, h1, x, z, d)
        cuts.append(c)
        p.append(pl_)
    geo.cut(body, cuts, m["black"])
    # adjusters: Focus; from the left V.Position, H.Hold, V.Hold, V.Size, H.Position, then H.Size
    for x, z in ((-96, RZ + 121), *((-9 + d, RZ + 27) for d in (42.3, 28.8, 17.0, 5.0, -7.1, -42.0))):
        ring = lambda r, y, x=x, z=z: geo.xz([(x + r * math.cos(math.pi * i / 7), z + r * math.sin(math.pi * i / 7)) for i in range(14)], RY + y)  # noqa: E731
        p.append(geo.loft("adjring", [ring(3.6, -1.1), ring(3.5, -0.4), ring(2.7, -0.4), ring(2.6, -0.9)], m["black"], False, False))
        p.append(geo.loft("adjuster", [ring(2.5, -1.1), ring(2.5, -0.5)], m["grey"], False, True))
        p.append(geo.box("slot", (3.8, 0.1, 0.8), (x, RY - 0.47, z - 0.4), m["void"], 0))
    for x, z in LEADS:
        ring = lambda r, y, x=x, z=z: geo.xz([(x + r * math.cos(math.pi * i / 8), z + r * math.sin(math.pi * i / 8)) for i in range(16)], RY + y)  # noqa: E731
        p.append(geo.loft("grommet", [ring(7.4, -1.6), ring(7.4, 0.8), ring(6.6, 1.6), ring(4.9, 1.8), ring(4.4, 9), ring(3.4, 9.4)], m["black"], False))
    return p


def plinth(m, low, foot=12.0):
    """Under the leaned cabinet: a full-width band below the front, standing on a narrower foot. low: the cabinet's
    underside over the desk. Depths and the shape towards the rear: ESTIMATE."""
    w = 320.0 * 0.5
    s = [(9, foot), (9, low + 11.4), (47, low + 0.4), (70, low + 0.4), (70, foot)]
    band = geo.prism("band", s, "x", -w + 2.4, w - 2.4, m["case"], 1.2, 1)
    lp = lambda i, z: geo.xy(geo.rrect(277 - 2 * i, 222 - 2 * i, 5, 3, 0, 127), z)  # noqa: E731
    base = geo.loft("base", [lp(7, 0), lp(6.4, 0.6), lp(0, foot - 1), lp(0, low + 0.3)], m["case"])
    return [band, base]


def turn(p):
    """To full size, then lean back until the underside lies flat; the frame's lower edge comes to y = 0. Returns the
    height the plinth has to give."""
    a = math.radians(LEAN)
    up = MH / 2 * SCALE * math.sin(a)
    for o in p:
        geo.move(o, (0, up, 0), (-LEAN, 0, 0))
    zs = [q.co.z for o in p for q in o.data.vertices]
    under, top = min(zs), max(zs)
    lift = FULL_H - top
    for o in p:
        geo.move(o, (0, 0, lift))
    return lift, under + lift


def lead_ends(lift):
    """Where the leads leave the rear, in the monitor's own frame on the desk."""
    a = math.radians(-LEAN)
    y = RY + 9
    return [(x, y * math.cos(a) - z * math.sin(a) + MH / 2 * SCALE * math.sin(-a), y * math.sin(a) + z * math.cos(a) + lift) for x, z in LEADS]


def shrink(p):
    for o in p:
        o.data.transform(Matrix.Scale(SCALE, 4))


def monitor(m, arts):
    f, screen = front(m, arts)
    p = [*cabinet(m), *f]
    shrink([*p, screen])
    p += rear(m, next(o for o in p if o.name.startswith("cabinet")))
    lift, low = turn([*p, screen])
    p += plinth(m, low)
    v = [q.co for o in p for q in o.data.vertices]
    print("[hq] monitor", *(f"{min(q[i] for q in v):.1f}..{max(q[i] for q in v):.1f}" for i in range(3)), f"lift {lift:.1f} plinth {low:.1f}", flush=True)
    return p, screen, lead_ends(lift)


def far(m):
    def lp(hw, zt, zb, y):
        return geo.xz([(-hw, zb), (hw, zb), (hw, zt), (-hw, zt)], y)

    # the funnel's floor lies close behind the glass
    r = [lp(138, 107, -84, 4), lp(160, 128, -128, 0), lp(165, 135, -134, 1), lp(163.6, 138, -138.5, 48), lp(151, 150, -80, MD)]
    p = [geo.loft("f", [lp(131, 103, -87, 32), *r], m["case"])]
    shrink(p)
    (w, h), z, e = COVER, COVER_Z, COVER_D
    p.append(geo.loft("f", [lp(w / 2 - i, z + h / 2 - i, z - h / 2 + i, RY + d) for i, d in ((0, -1), (12.5, e))], m["case"], False))
    _, low = turn(p)
    s = [(9, 12), (9, low + 11.4), (47, low), (70, low), (70, 12)]
    p.append(geo.prism("f", s, "x", -157.6, 157.6, m["case"]))
    p.append(geo.loft("f", [geo.xy(geo.rrect(277 - 2 * i, 222 - 2 * i, 0.1, 1, 0, 127), z) for i, z in ((7, 0), (0, 11), (0, low))], m["case"]))
    return p
