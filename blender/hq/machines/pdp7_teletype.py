"""Teletype Model 33 KSR on its stand. Own frame: middle of the machine at x = y = 0, front -Y, floor at z = 0."""

import math

import geo
from machines import pdp7_layout as lay
from machines.pdp7_front import inset, printed, slab, turned

W, D, H = lay.TW / 2, lay.TD / 2, lay.TH
LONG = 246.5  # of the paper above the typed line: 213 mm wide, it has the shape of its part of the station's picture
SPLIT = 112.5  # between the lid and the right-hand cover
B = lay.STAND
DECK = ((-D, 70.0), (-96.0, 112.0))  # slope with the keyboard


def crown(y0, z0, y1, z1, n=7):
    """Rounded top rear corner from (y0, z0) to (y1, z1): a quarter of an ellipse."""
    return [
        (y0 + (y1 - y0) * math.sin(a), z1 + (z0 - z1) * math.cos(a))
        for a in (math.pi / 2 * i / n for i in range(n + 1))
    ]


def case(m, arts):
    """Pan, keyboard section and right-hand cover."""
    out = [slab("pan", -W + 5, W - 5, -D + 6, D - 5, 0, 16, m["p7_pan"], 3, 2)]
    left = [(-D, 14), DECK[0], DECK[1], (-60, 112), (-60, 100), (D - 2, 100), (D, 14)]
    ob = geo.prism("case", left, "x", -W, SPLIT, m["p7_body"], 4, 3)
    out.append(printed(ob, m["print"], arts["raised"], -W, SPLIT, 14, DECK[0][1]))
    right = [(-D, 14), DECK[0], *crown(128, H - 7, D, 108), (D, 14)]
    out.append(geo.prism("cover", right, "x", SPLIT + 1, W, m["p7_body"], 6, 3))
    # grey plate let into the right-hand cover
    a = math.atan2(H - 7 - 70, 128 + D)
    n = 262.0
    mid = -D + 24 + n / 2 * math.cos(a)
    p = slab("plate", 122, 224, -n / 2, n / 2, 0, 1.2, m["p7_plate33"], 0.5, 1)
    geo.move(p, (0, mid, 70 + (mid + D) * math.tan(a) + 0.3), (math.degrees(a), 0, 0))
    out.append(p)
    s = turned("plate_screw", [(2.6, 0), (2.6, -0.6), (1.6, -1.1)], m["p7_steel"], 0, 0, 8)
    out.append(geo.move(s, (173, -D + 36, 70 + 36 * math.tan(a) + 1.7), (math.degrees(a) - 90, 0, 0)))
    # LINE - OFF - LOCAL switch
    out.append(turned("dial", [(17, -D), (17, -D - 2)], m["p7_plate33"], 172, 43, 24))
    out.append(turned("knob", [(11, -D - 2), (10, -D - 15), (8.6, -D - 16.5)], m["p7_black"], 172, 43, 20))
    out.append(slab("mark", 171.2, 172.8, -D - 16.9, -D - 16.2, 44, 52, m["p7_white"]))
    return out


def on_deck(parts, y, lift=0.0):
    """Tilt parts built flat round the origin onto the keyboard's slope, y along it from its front edge."""
    a = math.atan2(DECK[1][1] - DECK[0][1], DECK[1][0] - DECK[0][0])
    loc = (0, DECK[0][0] + y * math.cos(a) - lift * math.sin(a), DECK[0][1] + y * math.sin(a) + lift * math.cos(a))
    return [geo.move(ob, loc, (math.degrees(a), 0, 0)) for ob in parts]


def key(m, arts, s, x, y, w=1):
    """Tapered key with a round-cornered top."""
    q = 13.6
    loops = [
        geo.xy(geo.rrect(q * w + 3.4, q + 3.4, 2.4, 1, x, y), 1),
        geo.xy(geo.rrect(q * w + 0.8, q + 0.8, 4.0, 1, x, y), 9.2),
        geo.xy(geo.rrect(q * w - 0.8, q - 0.8, 4.0, 1, x, y), 10),
    ]
    out = [geo.loft("key", loops, m["p7_key"], False, True)]
    e = 10.6
    out.append(
        geo.decal(
            "legend", e, e, (x, y, 10.12), (1, 0, 0), (0, 1, 0), m["print"], inset(arts["keys"][s], q, q, (q - e) / 2)
        )
    )
    return out


def keyboard(m, arts):
    out = [
        slab("key_gap", -217, 93, 24, 141, 0, 0.35, m["p7_dark"]),
        slab("key_frame", -216, 92, 25, 141, 0.2, 1.2, m["p7_body"]),
    ]
    row = lambda r: 121 - 19.05 * r  # noqa: E731
    for s, x, r, w in lay.keyrows():
        out += key(m, arts, s, x, row(r), w)
    bar = [geo.xy(geo.rrect(w, d, 4, 2, -62.5, row(4)), z) for w, d, z in ((81, 17, 1), (79, 14.5, 8.5), (77, 13, 9.4))]
    out.append(geo.loft("space", bar, m["p7_key"], False, True))
    return on_deck(out, 0, 0.0)


def sheet(path, t, mat):
    """Paper along a path of (y, z), seen from its front; t thick, measured square to it."""
    loops = []
    for i, (y, z) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        n = math.dist(a, b)
        dy, dz = t * (b[1] - a[1]) / n, -t * (b[0] - a[0]) / n
        loops.append([geo.Vector(p) for p in ((-167, y, z), (46, y, z), (46, y + dy, z + dz), (-167, y + dy, z + dz))])
    return geo.loft("sheet", loops, mat)


ROWS = 24  # of the sheet, along its length


def way():
    """The paper from the typed line upwards, as ROWS + 1 even points of (y, z) over the pan: up, and bending back more and more. No
    picture of this machine shows a sheet in it: ESTIMATE."""
    y, z, out = -13.0, H - 38.0, []
    for i in range(ROWS + 1):
        out.append((y, z))
        a = math.radians(4 + 62 * (i / ROWS) ** 1.5)  # off the vertical
        y, z = y + LONG / ROWS * math.sin(a), z + LONG / ROWS * math.cos(a)
    return out


def page(m):
    """What is typed: one surface on the front of the sheet, v = 0 (Blender) at the typed line, where the hall lays the station's own paper."""
    pts = way()

    def at(u, v):
        i = round((v + 0.5) * ROWS)
        (y0, z0), (y1, z1) = pts[max(i - 1, 0)], pts[min(i + 1, ROWS)]
        n = math.dist((y0, z0), (y1, z1))
        return geo.Vector((-60.5 + 213 * u, pts[i][0] - 0.4 * (z1 - z0) / n, pts[i][1] + 0.4 * (y1 - y0) / n))

    ob = geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, ROWS)
    return put([geo.move(ob, (0, 0, B + 1.5))])[0]


def lid(m, arts):
    """Cream lid over the printer with its window, and the printed sheet that leaves it."""
    y0, z0, zt = -95.0, 101.5, H - 4
    prof = [
        (y0, z0 + 10),
        (y0 + 62, zt - 10),
        (y0 + 70, zt - 3),
        (y0 + 82, zt),
        *crown(120, zt, D - 1, 104),
        (D - 3, z0),
        (y0 + 4, z0),
    ]
    ob = geo.prism("lid", prof, "x", -W + 2, SPLIT - 0.5, m["p7_cap"], 5, 3)
    geo.cut(ob, [slab("s", -172, 50, y0 - 20, 100, z0 + 50, zt + 30, None)], m["p7_dark"])
    out = [ob]
    u0, v0, u1, v1 = arts["mark"]
    a = math.degrees(math.atan2(zt - 10 - z0 - 10, 62))
    d = geo.decal("mark", 39.4, 15.4, (0, 0, 0), (1, 0, 0), (0, 1, 0), m["print"], inset((u0, v0, u1, v1), 40, 16, 0.3))
    f = 0.42
    out.append(geo.move(d, (-201, y0 + 62 * f - 0.25, z0 + 10 + (zt - 20 - z0) * f + 0.2), (a, 0, 0)))
    # what shows in the window: platen, type unit on its rail
    z = z0 + 58
    out.append(geo.cylinder("platen", 17, -168, 46, "x", m["p7_rubber"], (6, z), 20))
    out.append(geo.cylinder("rail", 4, -171, 49, "x", m["p7_steel"], (-38, z - 6), 8))
    out.append(slab("carriage", -96, -56, -52, -18, z - 18, z + 10, m["p7_steel"], 2, 1))
    out.append(turned("type", [(9, -10), (9, -20), (7, -21)], m["p7_black"], -76, z + 8, 14))
    out.append(sheet(way(), 1.2, m["p7_paper"]))
    return out


def stand(m):
    """Pressed steel column at the rear and two tapered feet."""
    x, y0, y1 = 202.5, 57.0, D
    t = 1.6
    out = []
    arch = [(-x, 30), (-x, B), (x, B), (x, 30), (x - 34, 30)]
    c, r, n = x - 34, 46.0, 5  # low opening with round corners
    q = [(c - r + r * math.cos(a), 54 + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
    arch += q + [(-u, v) for u, v in q[::-1]] + [(-x + 34, 30)]
    out.append(geo.prism("stand", arch, "y", y0, y0 + t, m["p7_stand"], 0))
    out.append(slab("stand", -x, x, y1 - t, y1, 30, B, m["p7_stand"], 0.5, 1))
    for s in (-1, 1):
        a, b = sorted((s * x, s * (x - t)))
        out.append(slab("stand", a, b, y0, y1, 30, B, m["p7_stand"], 0.5, 1))
        c = s * (x - 15)
        side = [(D + 5, 6), (D + 5, 50), (D, 56), (y0, 56), (-210, 30), (-225, 22), (-228, 6)]
        out.append(geo.prism("foot", side, "x", c - 17.5, c + 17.5, m["p7_foot"], 3, 2))
        for y in (-205, D - 18):
            out.append(geo.cylinder("glide", 13, 0, 7, "z", m["p7_rubber"], (c, y), 14))
    out.append(slab("stand_top", -x, x, y0, y1, B - 3, B - 0.2, m["p7_stand"], 0.5, 1))
    out.append(slab("tray", -W + 14, W - 14, -D + 40, y1, B - 0.2, B + 1.5, m["p7_stand"], 0.5, 1))
    return out


def put(parts):
    """Teletype frame -> museum frame."""
    a = lay.rad(lay.TURN)
    # the tips of the feet are at y = -228
    x, y = lay.TIP[0] - 228 * math.sin(a), lay.TIP[1] + 228 * math.cos(a)
    return [geo.move(ob, (x, y, 0), (0, 0, lay.TURN)) for ob in parts]


def machine(m, arts):
    """(what stays, the lid) with the machine on its stand."""
    up = lambda obs: [geo.move(ob, (0, 0, B + 1.5)) for ob in obs]  # noqa: E731
    out = stand(m) + up(case(m, arts) + keyboard(m, arts))
    return put(out), put(up(lid(m, arts)))


def pose(p):
    a = lay.rad(lay.TURN)
    x, y = lay.TIP[0] - 228 * math.sin(a), lay.TIP[1] + 228 * math.cos(a)
    return x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), p[2]


def cord(m):
    """Cable from the rear of the machine down the stand and along the floor under the middle bay (route: estimate)."""
    p = [
        pose((60, D - 30, B + 30)),
        pose((60, D + 16, B + 10)),
        pose((62, D + 14, 420)),
        pose((64, D + 14, 120)),
        pose((70, D + 40, 12)),
        (-215, -520, 5),
        (-150, -300, 5),
        (-120, -60, 6),
        (-100, 120, 30),
        (-100, 150, 64),
    ]
    return geo.tube("cord", p, 4.2, m["p7_cord"], 6, 4)
