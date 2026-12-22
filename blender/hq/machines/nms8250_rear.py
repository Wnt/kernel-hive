"""Philips NMS 8250: connector panel, its ports, and the leads of the desk set. Same frame as
nms8250_case; ports look to +y and +x is on the left when seen from behind."""

import math

import geo
import ports
from machines import nms8250_case as case
from machines import philips_cm8833 as cm

try:
    from mathutils import Vector
except ImportError:
    Vector = None

D, LEFT, UP = case.D, case.LEFT, case.UP
FACE = D - 1.4  # face of the black panel, under the cover's flange
SCART, MOUSE, KEYS = (-18.4, 51.8), (98.6, 19.4), (-47.8, 17.0)
GLAND = (-99.0, 60.6)


def hole(r, x, z, n=26):
    return geo.cylinder("t", r, D - 9, D + 4, "y", None, (x, z), n)


def slab(w, h, x, z, r=0.6):
    return geo.prism("t", geo.rrect(w, h, r, 1, x, z), "y", D - 9, D + 4, None)


def dshape(w, h, x, z, k=0.18, r=2.0):
    """D outline seen from behind, wide side up."""
    return [(x + a * (1 - k * (0.5 - b / h) * h / w), z + b) for a, b in geo.rrect(w, h, r, 3)]


def panel(m, p):
    sheet = geo.prism("rearpanel", geo.rrect(374, 72.2, 0.5, 1, 0, 37.6), "y", FACE - case.SHEET, FACE, m["plate"])
    tools = [hole(5.6, 150.4, 50.0), slab(4.6, 6.2, 167.8, 50.0), *(hole(7.2, x, 50.2) for x in (65.6, 44.8, 30.2)), slab(48.4, 18.0, SCART[0], SCART[1], 2.0),
             hole(7.4, *GLAND), hole(9.6, 125.0, 23.4), *(slab(20.6, 11.4, x, MOUSE[1], 2.4) for x in (98.6, 66.4)), slab(47.6, 13.6, 17.3, 21.4), slab(63.6, 13.4, KEYS[0], 16.8)]  # fmt: skip
    geo.cut(sheet, tools, m["plate"])
    out = [sheet, geo.box("fill_rear", (360, 2, 66), (0, FACE - 14, 3), m["void"], 0)]
    out += [*coax(m), *yellow(m), *cm.scart(m, SCART[0], SCART[1], D + 0.6, "blue", "blueslot"), *gland(m), *cm.din8(m, 125.0, 23.4, FACE - 2.4), *joy(m), *printer(m), *header(m)]
    y = FACE + 0.1
    for n, x, z in (("r_tv", 157.2, 62.0), ("r_aerial", 139.0, 61.2), ("r_lum", 66.6, 61.9), ("r_video", 45.2, 61.9), ("r_audio", 30.4, 61.9), ("r_av", -63.0, 61.9),
                    ("r_rec", 142.0, 34.6), ("r_tape", 146.2, 29.2), ("r_hand", 82.6, 34.3), ("r_bracket", 82.8, 31.7), ("r_1", 99.0, 29.0), ("r_2", 66.6, 29.0),
                    ("r_print", 17.6, 34.2), ("r_key", -47.8, 28.5)):  # fmt: skip
        out.append(cm.put(m, p, n, (x, y, z), LEFT))
    out.append(cm.put(m, p, "rating_pc", (-127.6, y + 0.05, 24.6), LEFT, UP, 1.0, "prints"))
    return out


def coax(m):
    """Male aerial plug of the modulator."""
    x, z = 150.4, 50.0
    r = lambda q, d: cm.circle(x, z, q, FACE + d, 24)  # noqa: E731
    return [geo.loft("coax", [r(4.75, -6), r(4.75, 8.4), r(4.5, 8.8), r(4.1, 8.8), r(4.1, -2)], m["steel"], False, True),
            geo.cylinder("pin", 1.2, FACE - 3, FACE + 7.4, "y", m["steel"], (x, z), 12, 0.3), geo.box("trimmer", (4.4, 1, 6), (166.8, FACE - 4, 47.0), m["bone"], 0)]  # fmt: skip


def yellow(m):
    out = []
    for x, core in ((65.6, "yellow"), (44.8, "yellow"), (30.2, "white")):
        out += cm.phono(m, x, 50.2, FACE, core, 6, 3.4)
        for a, b in ((0, 6.2), (0, -6.2), (6.2, 0)):  # tags of the metal bracket behind the round holes
            out.append(geo.box("tag", (2.4, 2.0, 2.4), (x - a, FACE - 1.2, 49.0 + b), m["ears"], 0))
    return out


def gland(m):
    x, z = GLAND
    r = lambda q, d: cm.circle(x, z, q, FACE + d, 24)  # noqa: E731
    ob = geo.loft("gland", [r(7.3, -4), r(7.3, 0), r(9.0, 0.02), r(9.0, 1.6), r(8.2, 2.4), r(5.6, 2.4), r(5.0, 0.6)], m["black"], False, True)
    return [ob]


def joy(m):
    """Two 9 pin plugs for joystick, mouse or paddles: black shells, sunk between the panel and its bracket."""
    out = []
    for x in (98.6, 66.4):
        z = MOUSE[1]
        s = lambda w, h, d, x=x, z=z: geo.xz(dshape(w, h, x, z), FACE + d)  # noqa: E731
        out.append(geo.loft("joy", [s(19.9, 10.8, -6), s(19.9, 10.8, 0.2), s(19.3, 10.2, 0.8), s(16.9, 8.3, 0.8), s(16.6, 8.0, -4.6)], m["black"], False, True))
        for k in range(9):
            top = k < 5
            px = x + ((2 - k) if top else (6.5 - k + 0)) * 2.77
            out.append(geo.cylinder("pin", 0.5, FACE - 5, FACE - 0.6, "y", m["steel"], (px, z + (1.42 if top else -1.42)), 5, 0))
    return out


def printer(m):
    """14 way ribbon-contact socket (2.16 mm pitch) with its two wire bails."""
    x, z = 17.3, 21.6
    s = lambda w, h, d: geo.xz(dshape(w, h, x, z, 0.3, 2.4), FACE + d)  # noqa: E731
    out = [geo.loft("centronics", [s(24.4, 11.0, -7), s(24.4, 11.0, 3.6), s(23.6, 10.2, 4.2), s(18.6, 6.4, 4.2), s(18.2, 6.0, -2.6)], m["black"], False, True)]
    for i in range(7):
        for dz in (-2.55, 2.55):
            out.append(geo.box("leaf", (1.2, 5.0, 0.9), (x + (i - 3) * 2.16, FACE + 0.6, z + dz - 0.45), m["gold"], 0))
    for sx in (-1, 1):
        cx = x + sx * 18.6
        out.append(geo.box("bracket", (4.2, 2.4, 13.0), (cx - sx * 0.4, FACE - 0.4, z - 6.5), m["knob"], 0.3, 1))
        out.append(geo.cylinder("post", 3.0, FACE - 0.4, FACE + 2.4, "y", m["knob"], (cx, z + 0.6), 18, 0.3))
        out.append(geo.cylinder("bore", 1.5, FACE + 2.3, FACE + 2.5, "y", m["void"], (cx, z + 0.6), 12, 0))
        loop = [(cx, z + 5.0), (cx + sx * 6.4, z + 3.6), (cx + sx * 11.6, z - 2.6), (cx + sx * 10.8, z - 8.6), (cx + sx * 6.0, z - 9.8), (cx + sx * 1.0, z - 4.4)]
        out.append(geo.pipe("bail", loop, 0.55, FACE + 1.8, m["steel"], 6))
    return out


def header(m):
    """26 way box header behind its window; the latches lie in the panel's plane."""
    x, z = KEYS
    y = FACE - 6.4
    r = lambda w, h, d: geo.xz(geo.rrect(w, h, 0.5, 1, x, z), y + d)  # noqa: E731
    out = [geo.loft("header", [r(42, 9.6, -2), r(42, 9.6, 6.2), r(39.4, 7.0, 6.2), r(39.4, 7.0, -0.6)], m["black"], False, True)]
    geo.cut(out[0], [geo.box("t", (4.6, 9, 3.0), (x, y + 4, z + 3.0), None, 0)], m["black"])
    for i in range(13):
        for dz in (-1.27, 1.27):
            out.append(geo.box("pin", (0.64, 6.2, 0.64), (x + (i - 6) * 2.54, y + 2.4, z + dz - 0.32), m["gold"], 0))
    for s in (-1, 1):
        ear = [(21.2, -2), (30.4, -2), (30.4, 1.2), (27.6, 3.2), (27.8, 5.2), (24.8, 6.0), (23.4, 3.6), (21.2, 3.0)]
        pts = [(x + s * a, y + b) for a, b in ear]
        out.append(geo.prism("latch", pts, "z", z - 3.0, z + 3.0, m["black"], 0.3, 1))
    out.append(geo.box("shelf", (62.6, 6, 0.8), (x, FACE - 3.4, 10.4), m["plate"], 0))
    return out


# --- leads -----------------------------------------------------------------------


def scart_plug(m, x, z, y, s=1):
    """SCART plug pushed home, facing -y; its cord leaves at the end on the side `s` (+1 = towards +x)."""
    skirt = lambda g, d: geo.xz([(x + a, z + b) for a, b in ((-22.6 + g, -7.4 + g), (18.4 - g, -7.4 + g), (22.6 - g, 7.4 - g), (-22.6 + g, 7.4 - g))], y + d)  # noqa: E731
    out = [geo.loft("skirt", [skirt(0, -1.6), skirt(0, 3)], m["steel"], False, False)]
    plan = lambda g: [(x + s * a, y + b) for a, b in ((-27 + g, 1 + g), (27 - g, 1 + g), (27 - g, 17), (24 - g, 27 - g), (-14, 27 - g), (-27 + g, 14 - g))]  # noqa: E731
    hood = geo.loft("hood", [geo.xy(plan(1.4), z - 10.6), geo.xy(plan(0), z - 9.4), geo.xy(plan(0), z + 9.4), geo.xy(plan(1.4), z + 10.6)], m["black"])
    geo.bevel(hood, 0.7, 1)
    out.append(hood)
    for i in range(3):
        for t in (-1, 1):
            out.append(geo.box("rib", (30, 1.4, 0.6), (x - s * 4, y + 7 + 5 * i, z + t * 10.7 - 0.3), m["black"], 0))
    boot = []
    for q, d in ports_relief(9.4, 5):
        a = Vector((x + s * 24.6, y + 20.0, z)) + Vector((s * 0.55, 0.83, 0)).normalized() * d
        u, v = Vector((0.83, -s * 0.55, 0)).normalized(), Vector((0, 0, 1))
        boot.append([a + u * q / 2 * math.cos(2 * math.pi * i / 8) + v * q / 2 * math.sin(2 * math.pi * i / 8) for i in range(8)])
    ob = geo.loft("boot", boot, m["black"])
    geo.shade(ob, math.radians(38))
    d = Vector((s * 0.55, 0.83, 0)).normalized()
    return [*out, ob], Vector((x + s * 24.6, y + 20.0, z)) + d * 25, d


def ports_relief(d, ribs):
    out = [(d, -4)]
    for i in range(ribs):
        q = d * (1 - 0.18 * i / ribs)
        out += [(q, i * 4.6), (q, i * 4.6 + 3.0), (q * 0.84, i * 4.6 + 3.1), (q * 0.84, i * 4.6 + 4.5)]
    return out


def key_plug(m, x, z, y):
    """Keyboard lead's 26 way plug: flat two-part hood with three ribs and two screws, cord out of the end."""
    r = lambda w, h, d: geo.xz(geo.rrect(w, h, 0.8, 1, x, z), y + d)  # noqa: E731
    out = [geo.loft("plughead", [r(38.6, 6.4, -5), r(38.6, 6.4, 3), r(43, 9.6, 3), r(43, 9.6, 11), r(40, 9.6, 12)], m["black"])]
    plan = [(-20, 11), (20, 11), (20, 30), (14, 40), (-12, 40), (-20, 34)]
    hood = geo.prism("plughood", [(x + a, y + b) for a, b in plan], "z", z - 5.8, z + 5.8, m["black"], 0.9, 1)
    out.append(hood)
    for t in (-1, 1):
        for b in (16.5, 22.5, 32):
            out.append(geo.box("rib", (24, 1.5, 0.8), (x, y + b, z + t * 6.0 - 0.4), m["black"], 0.3, 1))
        for a in (-15.6, 15.6):
            out.append(geo.cylinder("bore", 1.7, *sorted((z + t * 5.0, z + t * 5.86)), "z", m["void"], (x + a, y + 27), 12, 0))
    for i in range(13):
        out.append(geo.box("slot", (1.5, 5, 0.5), (x + (i - 6) * 2.54, y + 7, z + 4.6), m["void"], 0))
    return out


def euro_plug(m, at, rz):
    """Flat two-pin mains plug lying on the desk, pins forward (-y)."""
    b = [(-6.5, 17), (-13, 6), (-13, -8), (-9.5, -12), (9.5, -12), (13, -8), (13, 6), (6.5, 17)]
    k = lambda g: [(x * (1 - g / 14), y * (1 - g / 14)) for x, y in b]  # noqa: E731
    p = [geo.loft("europlug", [geo.xy(k(1.2), 0.2), geo.xy(k(0), 1.6), geo.xy(k(0), 11.6), geo.xy(k(1.2), 13)], m["black"])]
    for s in (-1, 1):
        p.append(geo.cylinder("sleeve", 2.0, -22, -11, "y", m["black"], (s * 9.5, 6.6), 8))
        p.append(geo.cylinder("pin", 2.0, -31, -22, "y", m["steel"], (s * 9.3, 6.6), 8))
    for i in range(4):
        p.append(geo.box("grip", (17 - i, 1.4, 0.6), (0, -5 + 4 * i, 12.8), m["black"], 0))
    st = [(7.4, 7.4, 3.6, 15), *[(q, q, q / 2, 18 + d) for q, d in ports_relief(7.6, 4) if d >= 0]]
    p.append(geo.loft("boot", [geo.xz(geo.rrect(w, h, r, 2, 0, 6.6), y) for w, h, r, y in st], m["black"]))
    for o in p:
        geo.move(o, at, (0, 0, rz))
    return p


def leads(m, pc, mon, kb, mouse):
    """pc, mon, kb, mouse: where each stands on the desk."""
    out = []
    # RGB lead: SCART to SCART, both cords leaving towards -x (the right as seen from behind)
    a, ea, da = scart_plug(m, pc[0] + SCART[0], pc[2] + SCART[1], pc[1] + D + 0.6, 1)
    b, eb, db = scart_plug(m, mon[0] + cm.SCART[0], mon[2] + cm.SCART[2], mon[1] + cm.SCART[1], 1)
    out += [*a, *b]
    x = pc[0] + 118
    path = [ea - da * 2, ea + da * 14, (x - 28, pc[1] + D + 62, ea.z - 8), (x, pc[1] + D + 70, ea.z + 20), (x + 6, pc[1] + D + 56, pc[2] + 92),
            (x - 22, pc[1] + D + 26, eb.z + 6), eb + db * 16, eb - db * 2]  # fmt: skip
    out.append(lead("rgb", path, 3.6, m["cord"], 10))
    # keyboard lead: under the computer to the rear edge of the keyboard
    x, y, z = pc[0] + KEYS[0], pc[1] + FACE - 1.4, pc[2] + KEYS[1]
    out += key_plug(m, x, z, y)
    path = [(x, y + 37, z), (x, y + 48, z), (x - 4, y + 60, z - 8), (x - 16, y + 62, 4), (x - 30, y + 40, 3), (x - 56, y - 70, 3), (x - 72, y - 165, 3), (x - 122, y - 250, 3),
            (x - 143, pc[1] - 4, 3), (kb[0] - 173, kb[1] + 206, 3), (kb[0] - 172.6, kb[1] + 190, 4.2), (kb[0] - 172.6, kb[1] + 176, 7.6)]  # fmt: skip
    out.append(lead("keylead", path, 2.7, m["cord"], keep=5))
    # mouse in hand control 1
    x, z = pc[0] + MOUSE[0], pc[2] + MOUSE[1]
    y = pc[1] + FACE
    st = [(16.2, 7.6, 1.8, -3), (16.2, 7.6, 1.8, 1.2), (20.6, 11.4, 2, 1.2), (20.6, 11.4, 2, 3), (24.6, 12.6, 3, 15), (26.8, 13, 3.4, 24), (25.8, 13, 3.4, 30), (19.4, 12.6, 3.4, 36.5),
          (14, 11.4, 3.4, 42), (13, 10.8, 3.2, 47), (14.4, 11, 3, 49), (14.4, 11, 3, 53), (12.4, 9.6, 3, 54)]  # moulded hood, narrow at the socket, waist before the cord
    out.append(ports.grip("mouseplug", st, m["black"], x, z))
    out[-1].data.transform(cm._shift(0, y, 0))
    side = pc[0] + 190 + 30
    mx, my = mouse[0], mouse[1]
    path = [(x, y + 52, z), (x + 3, y + 66, z - 4), (x + 26, y + 84, 4), (side - 26, y + 60, 2.6), (side, y - 6, 2.6), (side + 4, y - 180, 2.6), (side + 14, y - 300, 2.6),
            (mx - 4, my + 160, 2.6), (mx, my + 140, 4.4), (mx, my + 124, 6.6)]  # fmt: skip
    out.append(lead("mouselead", path, 2.1, m["cord"]))
    # mains cords
    x, y, z = pc[0] + GLAND[0], pc[1] + FACE, pc[2] + GLAND[1]
    path = [(x, y - 1, z), (x, y + 12, z - 1), (x - 12, y + 30, z - 24), (x - 44, y + 44, 8), (x - 80, y + 66, 3), (x - 112, y + 130, 3), (x - 116, y + 190, 4.6), (x - 116, y + 205, 6.6)]
    out.append(flat_cord("cordpc", path, m["cord"]))
    out += euro_plug(m, (x - 116, y + 237, 0), 180)
    x, y, z = mon[0] + 92, mon[1] + 262, mon[2] + 6.5
    edge = pc[1] + D
    path = [(x - 2, y - 36, z + 3), (x, y - 6, z), (x + 4, edge - 12, z - 5), (x + 16, edge + 12, z - 14), (x + 28, edge + 26, 30), (x + 44, edge + 44, 4), (x + 74, edge + 90, 3), (x + 84, edge + 150, 4.6), (x + 84, edge + 162, 6.6)]
    out.append(flat_cord("cordmon", path, m["cord"]))
    out += euro_plug(m, (x + 84, edge + 194, 0), 180)
    return out


def flat_cord(name, pts, mat):
    return lead(name, pts, 2.9, mat)


def lead(name, pts, rad, mat, n=8, keep=10.0, soft=11.0, turn=6.0):
    """Lead through `pts` as one even curve: its corners eased over `soft` mm, the first and last `keep` mm left in line with
    what it plugs into, and a new ring only where it has turned by `turn` degrees."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    fine = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):  # centripetal Catmull-Rom: no loops where points lie close
        t1 = (b - a).length ** 0.5
        t2 = t1 + (c - b).length ** 0.5
        t3 = t2 + (d - c).length ** 0.5
        k = max(2, round((c - b).length))
        for i in range(k):
            t = t1 + (t2 - t1) * i / k
            e, f, g = a + (b - a) * (t / t1), b + (c - b) * ((t - t1) / (t2 - t1)), c + (d - c) * ((t - t2) / (t3 - t2))
            u, v = e + (f - e) * (t / t2), f + (g - f) * ((t - t1) / (t3 - t1))
            fine.append(u + (v - u) * ((t - t1) / (t2 - t1)))
    fine.append(p[-2])
    at = [0.0]
    for a, b in zip(fine, fine[1:], strict=False):
        at.append(at[-1] + (b - a).length)
    for _ in range(2):
        new = []
        for q, s in zip(fine, at, strict=True):
            ease = min(1.0, max(0.0, (min(s, at[-1] - s) - keep) / 20)) * soft
            if ease < 0.5:
                new.append(q)
                continue
            total, weight = Vector((0, 0, 0)), 0.0
            for r, w in zip(fine, at, strict=True):
                if abs(w - s) < 2.5 * ease:
                    g = math.exp(-(((w - s) / ease) ** 2) / 2)
                    total, weight = total + r * g, weight + g
            q = total / weight
            new.append(Vector((q.x, q.y, max(q.z, rad))))
        fine = new
    path, done = [fine[0]], (fine[1] - fine[0]).normalized()
    turned, last = 0.0, done
    for a, b in zip(fine[1:-1], fine[2:], strict=True):
        way = (b - a).normalized()
        turned += math.degrees(last.angle(way, 0))
        last = way
        if turned >= turn or (turned > 1.5 and (a - path[-1]).length > 45):
            path.append(a)
            turned = 0.0
    return geo.tube(name, [*path, fine[-1]], rad, mat, n, 1)
