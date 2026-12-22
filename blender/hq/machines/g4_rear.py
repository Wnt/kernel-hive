"""Rear of the graphite Power Mac G4 (Gigabit Ethernet): port plate, expansion slots, power, fan and vents.

Everything is measured in u, millimetres to the right as seen from BEHIND (u = -x), and z. SCALED from two straight
photos by homography; the depth of the recesses is ESTIMATED. The face is one blue moulding sawn along its double joint:
the part with the ports belongs to the side door.
"""

import math

import geo
import ports

from machines import g4_art as ga
from machines import g4_shell as sh

K = 0.925  # layout units of the port plate to mm
PLATE_U, PLATE_Z, PLATE_Y = -75.5, 192.0, 181.5  # left edge, foot, depth of the port plate
SLOTS = [169.0, 148.7, 128.4, 108.0]
SLOT_Y = 166.0
JOINT = [(-130, 355), (-17, 352.6), (-9.3, 345), (-10.4, 206), (-7, 197), (42, 179), (48, 170), (49, 94), (42, 84.5), (-130, 82.5)]
FW = [(6.6, 0), (4.0, 4.0), (-6.6, 4.0), (-6.6, -4.0), (4.0, -4.0)]  # FireWire socket on its side
FAN = (40.0, 328.0, 40.0)
WELL = (66, 156, 7, -50.0, 268)  # recess of the ports: width, height, corner, middle


def surf(u, z):
    return sh.face("end", u, z - sh.MID)


def on(u, z, d=0.0):
    return geo.Vector((-u, surf(u, z) + d, z))


def px(u):
    return PLATE_U + u * K


def pz(v):
    """Height on the port plate, v layout units from its top edge."""
    return PLATE_Z + (ga.PLATE[1] - v) * K


def _loop(w, h, r, u, z, n=3):
    return [(-x, zz) for x, zz in geo.rrect_n(w, h, r, 3, n, u, z)]


def _prism(pts, y0=150, y1=215):
    return geo.prism("s", pts, "y", y0, y1, None)


def _uz(pts):
    return [(-u, z) for u, z in pts]


def _tunnel(name, m, w, h, r, u, z, y, inset, mat):
    """Lined recess from the blue face down to depth y; `inset` narrows its floor."""
    a = _loop(w, h, r, u, z)
    b = _loop(w - 2 * inset, h - 2 * inset, max(r - inset, 1), u, z)

    def lip(k, d):
        return [on(-(-u + (x + u) * k), z + (zz - z) * k, d) for x, zz in a]

    e = 1 + 1.6 / min(w, h) * 2
    loops = [lip(e, 0.0), lip(e, 0.7), lip(1.0, 0.7), lip(1.0, -0.6), geo.xz(b, y)]
    ob = geo.loft(name, loops, mat, False, False)
    geo.shade(ob, math.radians(36))
    back = geo.loft(name + "_o", [[p + geo.Vector((0, 0, 0)) for p in _grow(a, 1.6, -2.4)], geo.xz(_out(b, u, z, 1.5), y)], mat, False, False)
    return [ob, back]


def _grow(a, k, d):
    cx, cz = sum(p[0] for p in a) / len(a), sum(p[1] for p in a) / len(a)
    out = []
    for x, z in a:
        q = 1 + k / max(20.0, math.hypot(x - cx, z - cz))
        xx, zz = cx + (x - cx) * q, cz + (z - cz) * q
        out.append(on(-xx, zz, d))
    return out


def _out(b, u, z, k):
    return [(-u + (x + u) * (1 + k / 40), z + (zz - z) * (1 + k / 60)) for x, zz in b]


def vents():
    """Staggered round holes; the rows on top follow the slanting joint."""
    out = []
    for j in range(23):
        z = 215.0 - 5.2 * j
        left = 14 + 5.75 * j if j < 7 else 50.0 + (5.75 if j % 2 else 0)
        u = left
        while u < 84.5:
            out.append((u, z))
            u += 11.5
    return out


def face(m):
    """(fixed part, door part) of the blue rear moulding with all openings cut."""
    ob = sh.blue("rear", "end", 1, m["blueb"])
    path = ports.rounded(_uz(JOINT), 6, 3)
    fixed, door = geo.part(ob, geo.prism("s", path, "y", 100, 260, None))
    geo.cut(door, [_prism(_loop(*WELL)), _prism(_loop(100.5, 74, 6, -28.8, 139))])
    cuts = [_prism(_loop(74, 42, 13, 35.4, 264)), _prism(_uz(ports.circle(FAN[2], 36, FAN[0], FAN[1])))]
    cuts += [_prism(_uz(ports.circle(2.85, 8, u, z))) for u, z in vents()]
    geo.cut(fixed, cuts)
    # a visible joint: trim the fixed part back a little, except at the outer edge
    wide = ports.rounded(_uz([(-140, 356), (-16.6, 353.4), (-8.4, 345.4), (-9.5, 206), (-6.4, 197.7), (42.4, 179.8), (48.8, 170), (49.8, 94), (42.4, 83.7), (-140, 81.7)]), 6, 3)
    geo.cut(fixed, [geo.prism("s", wide, "y", 100, 260, None)])
    # behind the vents the inner sheet gives way to one dark screen: nobody sees it, and it costs a third of the moulding
    sh.gut(fixed, lambda p: -88 < p.x < (-51 if p.z < 185 else -8) and 94 < p.z < 226 and surf(-p.x, p.z) - p.y > 1.6)
    screen = []
    for d, mat, way in ((-2.7, m["pit"], 1), (-3.4, m["steel"], -1)):
        for u0, u1, z0, z1, n in ((50, 91, 90, 184, 4), (5, 91, 184, 230, 2)):  # an L, clear of the slots
            s = geo.wrap_decal("r_screen", lambda u, v, d=d, q=(u0, u1, z0, z1): on((q[0] + q[1]) / 2 + (q[1] - q[0]) * u, (q[2] + q[3]) / 2 + (q[3] - q[2]) * v, d), mat, (0.5, 0.5, 0.5, 0.5), 1, n)
            if sum(p.normal.y for p in s.data.polygons) * way < 0:
                s.data.flip_normals()
            screen.append(s)
    bead = geo.loft("r_bead", [[on(-min(x, 88.6), z, 0.8 * math.sin(math.pi * i / 4) + 0.05) for x, z in _ring(path, 1.4 + 2.6 * i / 4)] for i in range(5)], m["blueb"], False, False)
    return [fixed, *screen], [door, bead]


def _ring(path, d):
    """Inset of a polygon by d, along its corner normals."""
    out = []
    n = len(path)
    for i, p in enumerate(path):
        a, b = path[i - 1], path[(i + 1) % n]
        tx, tz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(tx, tz) or 1
        area = sum(path[k - 1][0] * path[k][1] - path[k][0] * path[k - 1][1] for k in range(n))
        s = 1 if area > 0 else -1
        out.append((p[0] - s * tz / ln * d, p[1] + s * tx / ln * d))
    return out


def _mark(m, arts, name, h, u, z, y):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (-u, y, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect)


def _hex(m, u, z, y, r=4.2):
    x = -u
    c = ports.circle
    return [ports.turned("hexs", [(c(r, 16), y - 2), (c(r, 16), y + 1.2), (c(r - 0.5, 16), y + 1.7)], m["steel"], x, z, False, True),
            ports.plate("hexh", c(2.0, 6), x, z, y + 1.76, m["black"])]  # fmt: skip


def port_plate(m, arts):
    """Silver sheet with the built-in ports. All of it hangs on the door."""
    y, (w, h) = PLATE_Y, (ga.PLATE[0] * K, ga.PLATE[1] * K)
    u, z = PLATE_U + w / 2, PLATE_Z + h / 2
    parts = _tunnel("r_well", m, *WELL, y, 1.6, m["blueb"])
    io = ports.plate("io", [(w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)], -u, z, y + 0.2, m["sheet"], arts["io"][0], (w, h))
    back = geo.box("io_back", (63, 1.0, 153), (50.0, y - 0.6, 191.5), m["steel"], 0)
    holes = [(6.8, 62.0, 12.4, 15.4), (4.9, 102.3, 6.6, 14.0), (14.0, 102.3, 6.6, 14.0),
             (5.6, 121.0, 6.8, 6.8), (5.6, 136.6, 6.8, 6.8), (37.2, 121.5, 12.0, 12.0)]  # fmt: skip
    for o in (io, back):
        geo.cut(o, [geo.box("s", (a, 12, b), (-px(q), y, pz(v) - b / 2), None, 0) for q, v, a, b in holes])
        geo.cut(o, [geo.prism("s", [(-px(7.4) + a * 0.94, pz(v) + b * 0.92) for a, b in FW], "y", y - 2, y + 6, None) for v in (14.0, 33.0)])
    parts += [io, back]
    for v in (14.0, 33.0):
        parts += firewire(m, px(7.4), pz(v), y)
    rj = ports.rj45(m, 0, 0, 0, 16.0, 13.0)
    for o in rj:
        geo.move(o, (-px(6.8), y + 0.8, pz(62.0)), (0, 90, 0))
    parts += rj
    for q in (4.9, 14.0):
        parts += usb(m, px(q), pz(102.3), y)
    for v in (121.0, 136.6):
        parts += ports.jack(m, -px(5.6), pz(v), y, 3.9, 1.85, 1.2, "dark")
        ring = [(ports.circle(4.5, 18), y + 0.1), (ports.circle(4.4, 18), y + 0.8), (ports.circle(3.8, 18), y + 0.9)]
        parts.append(ports.turned("jackring", ring, m["steel"], -px(5.6), pz(v)))
    parts += rj11(m, px(37.2), pz(121.5), y)
    parts += ports.screw(m, arts, -px(52.0), pz(121.8), y + 0.2, 3.1, 1.6)
    return parts


def firewire(m, u, z, y):
    """6-pin IEEE 1394 socket lying on its side: steel mouth, point to the left, black tongue."""
    x = -u
    i = [(p * 0.82, q * 0.78) for p, q in FW]
    a, b = ports.rounded(FW, 0.8, 2), ports.rounded(i, 0.6, 2)
    out = [ports.turned("fw", [(a, y), (a, y + 1.0), (b, y + 1.0), (b, y - 5)], m["dark"], x, z)]
    out.append(ports.plate("fwin", b, x, z, y - 4.8, m["black"]))
    out.append(geo.box("fwt", (7.0, 5.6, 1.9), (x - 0.4, y - 2.2, z - 0.95), m["dark"], 0.3, 1))
    for k in range(3):
        out.append(geo.box("fwp", (1.1, 4.6, 0.2), (x - 2.6 + 2.2 * k, y - 2.4, z + 0.95), m["gold"], 0))
    return out


def usb(m, u, z, y):
    """Type A socket on edge: the white tongue on the right."""
    x = -u
    a, b = geo.rrect(7.0, 14.4, 0.8, 2), geo.rrect(5.2, 12.6, 0.4, 2)
    out = [ports.turned("usb", [(a, y), (a, y + 0.8), (b, y + 0.8), (b, y - 6)], m["steel"], x, z)]
    out.append(ports.plate("usbin", b, x, z, y - 5.8, m["black"]))
    out.append(geo.box("usbt", (2.0, 6.4, 11.0), (x - 0.9, y - 2.8, z - 5.5), m["white"], 0.2, 1))
    return out


def rj11(m, u, z, y):
    """Modem jack: pale moulding with a stepped opening, four contacts on top."""
    x = -u
    body = geo.box("rj11", (12.6, 12, 12.6), (x, y - 5.0, z - 6.3), m["beige"], 0.4, 1)
    o = [(-4.9, 3.6), (4.9, 3.6), (4.9, -2.4), (2.9, -2.4), (2.9, -4.2), (-2.9, -4.2), (-2.9, -2.4), (-4.9, -2.4)]
    geo.cut(body, [geo.prism("s", [(x + p, z + q) for p, q in o], "y", y - 9, y + 3, None)], m["beige"])
    out = [body, ports.plate("rj11in", o, x, z, y - 8.5, m["dark"])]
    for k in range(4):
        out.append(geo.box("rj11c", (0.45, 6, 0.4), (x - 1.6 + 1.05 * k, y - 4.6, z + 2.6), m["gold"], 0))
    return out


def slots(m, arts):
    """Four slots: the AGP graphics card with ADC and VGA in slot 1, pressed blanks in 2 to 4."""
    y = SLOT_Y
    parts = _tunnel("r_slotwell", m, 100.5, 74, 6, -28.8, 139, y + 1.0, 0.0, m["blueb"])
    parts.append(geo.box("fill_void", (104, 1.0, 88), (28.8, y - 7.5, 95), m["dark"], 0))
    parts.append(geo.box("sl_edge", (92, 1.2, 1.4), (28.8, y + 1.4, 102.0), m["steel"], 0))
    parts.append(geo.box("sl_rail", (14, 7, 88), (72.4, y - 4, 95), m["steel"], 0.6, 1))
    for i, z in enumerate(SLOTS):
        parts.append(geo.box("sl_cover", (90, 1.0, 19.9), (20.4, y, z - 9.95), m["steel"], 0.3, 1))
        if i:
            a, b = _loop(80, 9, 4.4, -20.6, z, 2), _loop(77.6, 6.6, 3.2, -20.6, z, 2)
            parts.append(geo.loft("sl_pill", [geo.xz(a, y + 0.4), geo.xz(b, y + 1.6)], m["steel"], False, True))
        parts.append(_mark(m, arts, f"slot{i + 1}", 7.0, -72.4, z, y + 3.3))
    z = SLOTS[0] - 1.5
    parts += card(m, arts, z, y + 0.6)
    return parts


ADC_U, VGA_U = -42.0, -2.0


def card(m, arts, z, y):
    out = []
    a, b = geo.rrect(33.6, 10.0, 3.8, 4), geo.rrect(31.2, 8.0, 3.0, 4)
    out.append(ports.turned("adc", [(a, y), (a, y + 3.6), (b, y + 3.6), (b, y + 1.4)], m["steel"], -ADC_U, z))
    out.append(ports.plate("adcin", b, -ADC_U, z, y + 1.6, m["sheet"], arts["adc"][0], (31.4, 8.2)))
    for s in (-1, 1):
        out.append(ports.standoff(m, -ADC_U + s * 20.6, z, y, 3.2, 2.5))
    out += ports.dsub(m, arts, 15, -VGA_U, z, y, "de15", size=(16.9, 8.3, 24.99))
    out.append(_mark(m, arts, "monicon", 5.0, 17.4, z + 1.0, y + 0.06))
    return out


def fixed_face(m, arts):
    """Pill latch, fan grille, power recess, label: all that stays on the case."""
    s, c = [], ports.circle
    # clear lockable latch, upper left; it lies across the joint and stays on the case
    a = [(-34.5, 370.0, k, d) for k, d in ((1.0, 0.0), (1.0, 2.4), (0.9, 3.6), (0.5, 4.2))]
    loops = [[on(-x, z, d) for x, z in _loop(36 * k + (1 - k) * 16, 10.4 * k, 5.1 * k, u, zz)] for u, zz, k, d in a]
    lt = geo.loft("r_latch", loops, m["latchc"], False, True)
    geo.shade(lt, math.radians(50))
    s += [lt, *_hex(m, 8.0, 370.0, surf(8, 370))]
    # fan grille
    fu, fz, fr = FAN
    y0 = surf(fu, fz) - 0.4
    disc = geo.prism("r_fan", c(fr + 0.4, 36, -fu, fz), "y", y0 - 2.4, y0, m["blueb"])
    cut = []
    for r0, r1 in ((34.2, 39.0), (26.8, 31.4), (19.6, 24.0)):
        for k in range(5):
            g = 2.3 / ((r0 + r1) / 2)
            t0, t1 = math.radians(270 + 72 * k) + g, math.radians(342 + 72 * k) - g
            n = 4
            e, w = 1.5 / r1, (r1 - r0) * 0.28  # nipped corners
            arc = [(r1 - w, t0)] + [(r1, t0 + e + (t1 - t0 - 2 * e) * i / n) for i in range(n + 1)] + [(r1 - w, t1), (r0 + w, t1)]
            arc += [(r0, t1 - e - (t1 - t0 - 2 * e) * i / n) for i in range(n + 1)] + [(r0 + w, t0)]
            cut.append(geo.prism("s", [(-fu + r * math.cos(t), fz + r * math.sin(t)) for r, t in arc], "y", y0 - 9, y0 + 9, None))
    for k in range(5):
        t = math.radians(90 + 72 * k)
        cu, cz = 12.6 * math.cos(t), 12.6 * math.sin(t)
        p = [(cu + a * -math.sin(t) + b * math.cos(t), cz + a * math.cos(t) + b * math.sin(t)) for a, b in geo.rrect(10.5, 5.4, 2.6, 3)]
        cut.append(geo.prism("s", [(-fu + a, fz + b) for a, b in p], "y", y0 - 9, y0 + 9, None))
    geo.cut(disc, cut)
    s.append(disc)
    rim = [(fr + 3.0, 0.0), (fr + 2.6, 1.3), (fr + 0.8, 1.5), (fr, 0.6), (fr, -2.0)]
    s.append(geo.loft("r_fanrim", [[on(fu - x, fz + z, d) for x, z in c(r, 36)] for r, d in rim], m["blueb"], False, False))
    s.append(geo.prism("fill_vents", [(-97, 74), (-27, 74), (-27, 182), (-6, 182), (-6, 246), (-97, 246)], "y", y0 - 27, y0 - 26, m["black"]))
    s.append(geo.prism("fill_fan", c(fr, 32, -fu, fz), "y", y0 - 16, y0 - 14, m["black"]))
    # power recess with inlet, voltage switch and outlet
    y = surf(35, 264) - 5.0
    s += _tunnel("r_power", m, 74, 42, 13, 35.4, 264, y, 2.0, m["blueb"])
    s.append(geo.box("r_powerback", (74, 1.6, 42), (-35.4, y - 0.7, 243), m["blueb"], 0))
    hole = [(-17.5 + p[1], 264 + p[0]) for p in reversed(ports.iec_outline(24.6, 16.8, 5.0, 1.4))]
    geo.cut(s[-1], [geo.prism("s", hole, "y", y - 4, y + 4, None)])
    s += iec(m, 17.5, 264, y, True) + iec(m, 53.4, 264, y, False)
    s.append(geo.box("r_switch", (6.4, 3, 15), (-35.4, y + 0.6, 257), m["red"], 0.4, 1))
    s.append(geo.box("r_switchn", (3.4, 3, 1.6), (-35.4, y + 1.0, 268), m["dark"], 0.2, 1))
    s.append(_mark(m, arts, "v230", 2.6, 35.4, 262.6, y + 2.2))
    s += _hex(m, -1.0, 263, surf(-1, 263)) + _hex(m, 73, 240, surf(73, 240))
    s.append(_flat(m, arts, "wave", 6, 17.5, 285.6))
    s.append(_flat(m, arts, "volt", 6.6, 55, 289.6))
    lw, lh = 63 * K, 21 * K
    r = arts["label"][0]
    s.append(geo.wrap_decal("r_label", lambda u, v: on(36.6 + lw * u, 230.5 + lh * v, 0.35), m["decal"], r, 2, 2))
    # security lock
    rings = [(9.0, 0.2), (8.7, 1.2), (7.8, 1.2), (7.2, 0.7), (0.2, 0.7)]
    s.append(geo.loft("r_lock", [[on(2 - x, 71 + z, d) for x, z in c(q, 24)] for q, d in rings], m["blueb"], False, False))
    s.append(geo.box("r_lockslot", (7.4, 1, 3.2), (-2, surf(2, 71) + 0.35, 69.4), m["black"], 0.4, 1))
    return s


def _flat(m, arts, name, h, u, z):
    return _mark(m, arts, name, h, u, z, surf(u, z) + 0.15)


def iec(m, u, z, y, inlet):
    """Appliance inlet (C14) or outlet (C13), standing on end: chamfers to the right."""

    def chamfer(w, h, c, r):
        return [(p[1], p[0]) for p in ports.iec_outline(w, h, c, r)]

    o = [(-u + a, z + b) for a, b in chamfer(30.0, 23.0, 6.5, 2.2)]
    i = [(-u + a, z + b) for a, b in chamfer(24.6, 16.8, 5.0, 1.4)]
    if inlet:
        out = [geo.loft("iec", [geo.xz(o, y), geo.xz(o, y + 4.2), geo.xz(i, y + 4.2), geo.xz(i, y - 15)], m["pit"], False, False)]
        out.append(geo.face("iecin", geo.xz(i, y - 14.8), (0, 1, 0), m["pit"]))
        for dz, du in ((7, 2.2), (-7, 2.2), (0, -2.2)):
            out.append(geo.box("blade", (4.0, 13.5, 1.3), (-u + du, y - 8, z + dz - 0.65), m["sd_ferrite"], 0))
        return out
    out = [geo.loft("iec", [geo.xz(o, y), geo.xz(o, y + 4.2), geo.xz(i, y + 4.2), geo.xz(i, y + 3.4)], m["sock"], False, True)]
    for dz, du in ((7, 2.2), (-7, 2.2), (0, -2.2)):
        out.append(geo.box("iecslot", (5.0, 0.6, 2.8), (-u + du, y + 3.2, z + dz - 1.4), m["black"], 0))
    return out
