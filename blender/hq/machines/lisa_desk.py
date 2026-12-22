"""Lisa keyboard A6MB101, mouse A9M0050 and their cords. See lisa.sources.md."""

import math

import geo
import keyboard as kb
from apple import coil
from machines import lisa_art
from parts import mark

# --- keyboard ------------------------------------------------------------------

KW, KD = 475.0, 165.0
KTILT = 13.4
FRONT = 24.0  # height of the deck's front edge above the desk
CORD = (-121.0, KD / 2 - 14.0)


def deck(ob):
    """Built with the deck in z=0; tilt it about its front edge and stand it on the desk."""
    return geo.move(ob, (0, 0, FRONT), (KTILT, 0, 0), (0, -KD / 2 + 11, 0))


def keyboard(m, arts):
    c, d = m["case"], m["dark"]
    r, w = KD / 2, KW / 2
    under = -42.0  # depth of the end walls at the rear; the front is thinner
    parts = []

    def thick(y):
        return -17.5 + (under + 17.5) * (y + r) / KD

    def thick_at(_x, y):
        return thick(y)

    # outer moulding: a horseshoe round the back and both ends
    def ring(e, z, f=0.0):
        """Plan outline in by e, front edge in by e+f; z is a height or a function of y."""
        pts = geo.rrect(KW - 2 * e, KD - 2 * e - f, (1.5, 13 - min(e, 3), 13 - min(e, 3), 1.5), 5, 0, f / 2)
        return geo.xy(pts, z if callable(z) else (lambda _x, _y: z))

    # its ends are cut back below and slope above; a 4 mm chamfer runs round the top edge
    shell = geo.loft("horseshoe", [ring(1.0, thick_at, 9.0), ring(0, lambda _x, y: thick(y) + 1.2, 8.0), ring(0, lambda _x, y: thick(y) + 6.0, 0.0),
                                   ring(0, -4.4, 6.0), ring(3.8, -0.5, 13.0), ring(4.4, 0.0, 13.6)], c)  # fmt: skip
    inside = geo.rrect(KW - 13.6, 200, (0.1, 8, 8, 0.1), 5, 0, r - 9.0 - 100)
    geo.cut(shell, [geo.prism("s", inside, "z", -60, 20, None)], c)
    # the rear wall is lower only in its middle; beside that the case is open below, between it and the end walls
    for s in (-1, 1):
        gap = [(s * 176, -28.0), (s * (w - 5.5), -28.0), (s * (w - 5.5), -60.0), (s * 170, -60.0)]
        geo.cut(shell, [geo.prism("s", gap, "y", r - 20, r + 5, None)], c)
    parts.append(shell)
    # inner moulding: deck, rolled front edge, sloped front face; proud of the ends by 1.5 mm
    x = w - 7.9
    t = [math.radians(a) for a in (0, 14, 28, 42, 56)]
    roll = [(-r + 14 - 6 * math.sin(a), 0.3 - 6 * (1 - math.cos(a))) for a in t]
    prof = [(r - 10.2, 0.3), *roll, (-r - 1.2, -15.2), (-r - 0.6, -17.6), (r - 10.2, -28.5)]
    top = geo.prism("deck", prof, "x", -x, x, c)
    geo.cut(top, [corner(x, r - 10.2, s) for s in (-1, 1)], c)
    keys = lisa_art.keys()
    kb.assign(keys, arts["keys"])
    ox, oy = -20.5 * kb.U / 2, 49.0
    for k in keys:
        k.x += ox
    # the field round the keys lies a shade lower
    geo.cut(top, [geo.prism("s", geo.rrect(441, 131, 2.4, 3, 0, 5.4), "z", -0.4, 6, None)], c)
    # hollow under the keys, then the two wells; the main one steps in at the bottom row
    main = [k for k in keys if k.y < 3.5 * kb.U and k.x < ox + 15 * kb.U]
    last = [k for k in keys if k.y > 3.5 * kb.U and k.x < ox + 15 * kb.U]
    pad = [k for k in keys if k.x > ox + 15 * kb.U]
    for grp in (main, last, pad):
        z0 = -11 if grp is not last else -10.9
        geo.cut(top, [geo.move(kb.well(grp, z0, 20, 0.9, 0.8), (0, oy, 0))], d)
    parts.append(top)
    caps = kb.caps("caps", keys, {"a": m["key"]}, arts["keys"]["white"], lisa_art.TOPCUT, 13.4, 1.0, fine=True, seg=2,
                   sculpt={1: (2.6, 9), 2: (0.9, 5), 3: (0.0, 0), 4: (0.5, -5)})  # fmt: skip
    parts.append(geo.move(caps, (0, oy, -3.6)))
    ax, ay = -w + 30.8, r - 139.5
    geo.cut(top, [geo.box("s", (12.4, 12.4, 1.6), (ax, ay, -1.3), None, 0)], c)
    parts.append(mark(m, arts, "apple", 12.6, (ax, ay, -1.2), (1, 0, 0), (0, 1, 0)))
    for p in parts:
        deck(p)
    # tray for the reference cards with its four fingers, and the block that carries the feet
    tray = geo.hull("tray", [(-133, -r + 9, 2.2), (133, -r + 9, 2.2), (133, r - 22, 4.2), (-133, r - 22, 4.2)],
                    [(-133, -r + 7, 11), (133, -r + 7, 11), (133, r - 20, 34), (-133, r - 20, 34)], c, 0.8, 1)  # fmt: skip
    parts.append(tray)
    for s in (-1, 1):
        rib = geo.hull("rib", [(s * 156 - 19, -r + 12, 2.6), (s * 156 + 19, -r + 12, 2.6), (s * 156 + 19, r - 16, 4.6), (s * 156 - 19, r - 16, 4.6)],
                       [(s * 156 - 19, -r + 10, 11), (s * 156 + 19, -r + 10, 11), (s * 156 + 19, r - 14, 34), (s * 156 - 19, r - 14, 34)], c, 1.0, 1)  # fmt: skip
        parts.append(rib)
        parts += [geo.box("foot", (22, 22, 3.8), (s * 154, y, 0), m["grey"], 2.2, 1) for y in (-r + 26, r - 32)]
    parts.append(geo.move(geo.cylinder("cordexit", 9, 0, 12, "z", c, (0, 0), 18, 1.5), (CORD[0], CORD[1], 9)))
    rect, asp = arts["kblabel"]
    parts.append(geo.decal("d_kb", 36 * asp, 36, (0, -8, 2.95), (-1, 0, 0), (0, 1, 0.0137), m["decal"], rect))
    return parts


def corner(x, y, s):
    """Cutter that rounds a rear corner of the inner moulding, radius 7."""
    rad = 7.0
    pts = [(s * x, y - rad)]
    pts += [(s * (x - rad + rad * math.cos(a)), y - rad + rad * math.sin(a)) for a in (0.31, 0.63, 0.94, 1.26)]
    pts += [(s * (x - rad), y), (s * (x - rad), y + 4), (s * (x + 4), y + 4), (s * (x + 4), y - rad)]
    return geo.prism("s", pts, "z", -60, 20, None)


# --- mouse -------------------------------------------------------------------------

MW, ML = 62.0, 94.0


def mouse(m, arts):
    """Outer moulding round the back and sides; the top and front are a second one, 1 mm proud."""
    c = m["case"]
    w, n = MW / 2, ML / 2

    def top(y, lift=0.0):
        return 32.4 + (36.6 - 32.4) * (y + n) / ML + lift

    def plan(e, z, front):
        """z: fraction of the height (0..1); front: how far the sloped nose has come back. The rear
        leans 4 mm forwards towards the top and each side 1 mm inwards."""
        e, back = e + z, 3.0 * z
        pts = geo.rrect(MW - 2 * e, ML - 2 * e - front - back, (2.0, 7.5, 7.5, 2.0), 5, 0, (front - back) / 2)
        return geo.xy(pts, lambda _x, y: 1.6 + (top(y) - 1.6) * z)

    slope = 15.0
    rings = [(0.9, 0.0, 0.0), (0.2, 0.04, 0.4), (0.0, 0.1, 1.4), (0.0, 0.86, slope * 0.86), (0.5, 0.94, slope * 0.94),
             (1.5, 0.985, slope * 1.0), (3.2, 1.0, slope * 1.08)]  # fmt: skip
    body = geo.loft("mbody", [plan(*r) for r in rings], c)
    # the inner moulding
    iw, back = MW - 12.4, n - 8.4

    def lid(e, z, y0, lift):
        pts = geo.rrect(iw - 2 * e, back - e - y0, (1.0, 5.0, 5.0, 1.0), 5, 0, (y0 + back - e) / 2)
        return geo.xy(pts, lambda _x, y: 1.4 + (top(y, lift) - 1.4) * z)

    f = -n - 1.4
    cap = geo.loft("mlid", [lid(0, 0.0, f, 1.1), lid(0, 0.1, f + 1.4, 1.1), lid(0, 0.9, f + slope * 0.9, 1.1), lid(0.0, 0.965, f + slope * 0.99, 1.1),
                            lid(0.35, 0.992, f + slope * 1.08, 1.1), lid(1.2, 1.0, f + slope * 1.2, 1.1)], c)  # fmt: skip
    tilt = math.degrees(math.atan((36.6 - 32.4) / ML))
    by = back - 8.6
    geo.cut(cap, [geo.move(geo.box("s", (42.4, 13.4, 14), (0, 0, -4), None, 1.0, 2), (0, by, top(by, 1.1)), (tilt, 0, 0))], m["dark"])
    btn = geo.move(geo.box("button", (41.4, 12.4, 6), (0, 0, -4.2), m["taupe"], 1.0, 3), (0, by, top(by, 1.1)), (tilt, 0, 0))
    ax, ay = -17.4, -n + slope + 11.4
    geo.cut(cap, [geo.move(geo.box("s", (10.0, 10.0, 2), (0, 0, -0.8), None, 0), (ax, ay, top(ay, 1.1)), (tilt, 0, 0))], c)
    right, up = (1, 0, 0), (0, math.cos(math.radians(tilt)), math.sin(math.radians(tilt)))
    parts = [body, cap, btn, mark(m, arts, "apple", 10.0, (ax, ay, top(ay, 1.1) - 0.72), right, up)]
    # cord clamp and its stepped relief
    parts.append(geo.box("clamp", (24, 8, 18), (0, n - 0.1, 1.8), c, 1.2, 2))
    y = n + 3.4
    for ww, hh in ((16.0, 14.0), (13.4, 12.0), (11.0, 10.0), (8.8, 8.4)):
        parts.append(geo.box("relief", (ww, 2.8, hh), (0, y + 1.6, 11 - hh / 2), m["olive"], 0.5, 1))
        y += 4.1
    parts.append(geo.cylinder("relief", 3.0, n + 2, y, "y", m["olive"], (0, 11), 12))
    for i in range(4):
        parts.append(geo.cylinder("relief", 2.9, y + 3.2 * i, y + 3.2 * i + 2, "y", m["olive"], (0, 11), 12, 0.3))
    parts.append(geo.cylinder("relief", 2.3, y - 1, y + 13, "y", m["olive"], (0, 11), 10))
    # underside: base plate, ribbed ring round the ball, label, four glides, brass clamp screws
    parts.append(geo.box("sole", (MW - 5, ML - 7, 2.0), (0, 0.8, 0.9), c, 0.6, 1))
    parts += [geo.cylinder("glide", 2.0, 0, 1.4, "z", m["pink"], (sx * 25, sy * 38), 10) for sx in (-1, 1) for sy in (-1, 1)]

    def ring(r, z):
        return geo.xy([(r * math.cos(math.pi * i / 16), -6 - r * math.sin(math.pi * i / 16)) for i in range(32)], lambda _x, _y: z)

    parts.append(geo.loft("ball ring", [ring(20.2, 1.2), ring(20.0, 0.6), ring(10.0, 0.6), ring(9.4, 0.3), ring(9.0, 0.6)], m["dark"], cap0=False, cap1=False))
    parts.append(geo.cylinder("ball well", 9.2, 0.7, 0.8, "z", m["void"], (0, -6), 24))
    parts += [geo.cylinder("clampscrew", 2.4, 1.2, 2.4, "z", m["brass"], (x, n + 1.0), 12, 0.4) for x in (-7, 7)]
    rect, asp = arts["mlabel"]
    parts.append(geo.decal("d_mouse", 39, 39 / asp, (0, n - 14, 0.8), (-1, 0, 0), (0, 1, 0), m["decal"], rect))
    return parts


CORD_OUT = ML / 2 + 34.0  # where the mouse cord leaves its relief


# --- plugs and cords -------------------------------------------------------------------


PLUG = 71.0  # from the socket's face to where the cord leaves the relief


def mouse_plug(m):
    """Squeeze-latch plug of the Lisa mouse, seated: springy oval collar with ribbed grips on its two
    ends, flat-sided body, narrower tail, segmented relief. Runs to +Y from the socket's face."""
    b = m["olive"]
    out = []

    def ring(w, h, y, r=2.0):
        return geo.xz(geo.rrect(w, h, r, 3), y)

    out.append(geo.loft("shroud", [ring(25, 12.4, -1, 5), ring(25, 12.4, 6, 5)], b))
    out.append(geo.loft("mplug", [ring(28.6, 13.2, 7, 2.6), ring(29.4, 14.0, 7.8, 3), ring(29.4, 14.0, 24, 3), ring(28.4, 13.6, 26.4, 3),
                                  ring(22.6, 12.4, 31, 2), ring(21.8, 12.0, 32, 2), ring(21.8, 12.0, 52, 2), ring(20.4, 10.8, 53.2, 2),
                                  ring(12.6, 8.6, 58, 2), ring(11.8, 8.0, 58.4, 2)], b))  # fmt: skip

    def oval(w, h, y):
        """Lens-shaped collar: flat ends, bowed long sides."""
        t = [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]
        up = [(w / 2 * q, h / 2 - (h / 2 - 4.6) * q * q) for q in t]
        return geo.xz(up[::-1] + [(x, -z) for x, z in up], y)

    out.append(geo.loft("collar", [oval(33.4, 17.0, 2.6), oval(34.2, 17.8, 3.2), oval(34.2, 17.8, 7.4), oval(33.4, 17.0, 8)], b))
    for s in (-1, 1):
        out.append(geo.box("grip", (3.2, 9.6, 9.0), (s * 16.0, 6.8, -4.5), b, 0.6, 1))
        out += [geo.box("grip", (0.9, 1.0, 8.4), (s * 17.7, 3.1 + 1.85 * i, -4.2), b, 0.25, 1) for i in range(5)]
        for z in (-1, 1):  # slits that free the latch, moulded bars and the little window
            out.append(geo.box("slit", (0.5, 11, 0.2), (s * 11.6, 14.4, z * 7.02 - 0.1), m["pinhole"], 0))
    out.append(geo.box("window", (2.6, 2.6, 0.2), (0, 14.6, 6.92), m["pinhole"], 0))
    out += [geo.box("bar", (9.0, 0.7, 0.5), (0, y, 6.85), b, 0.15, 1) for y in (18.4, 20.6)]
    out += [geo.box("bar", (9.0, 0.7, 0.5), (0, y, 5.85), b, 0.15, 1) for y in (40, 42.4, 44.8)]
    for i, r in enumerate((3.9, 3.6, 3.3)):
        out.append(geo.cylinder("neck", r, 59.2 + 3.7 * i, 61.8 + 3.7 * i, "y", b, (0, 0), 12, 0.4))
    out.append(geo.cylinder("neck", 2.5, 57, PLUG, "y", b, (0, 0), 10, 0.3))
    return out


def phone_plug(m, at):
    """Right-angle phone plug: its body lies in the shallow tray, pointing left; `at` is the socket."""
    b = m["brown"]
    x, y, z = at
    out = [geo.cylinder("pin", 3.15, y - 5, y + 3, "y", m["steel"], (x, z), 14)]
    out.append(geo.cylinder("pbody", 7.0, y - 13.5, y - 0.6, "y", b, (x, z), 20, 1.2))
    out.append(geo.box("parm", (15, 11.4, 12.0), (x - 9.5, y - 7.2, z - 6.0), b, 2.0, 2))
    for i, r in enumerate((5.2, 4.7, 4.2, 3.7)):
        out.append(geo.cylinder("prelief", r, x - 19.6 - 3.3 * i, x - 17.4 - 3.3 * i, "x", b, (y - 7.2, z), 12, 0.4))
    out.append(geo.cylinder("prelief", 2.9, x - 32, x - 16, "x", b, (y - 7.2, z), 10))
    return out, (x - 31, y - 7.2, z)


def cords(m, jack_at, keys_at, port_at, mouse_at, turn):
    """Everything between the parts; all ends sit in their sockets. Points are on the desk."""
    b = m["brown"]
    out, (px, py, pz) = phone_plug(m, jack_at)
    ex, ey = keys_at[0] + CORD[0], keys_at[1] + CORD[1]
    rest = 9.0
    path = [(ex + 26, ey + 40, rest), (ex + 66, ey + 66, rest), (ex + 118, ey + 80, rest), (ex + 176, ey + 92, rest), (px - 24, py - 12, rest + 1.5)]
    out.append(coil("coil", path, 6.4, 2.0, 38, b, 6, 10))
    s, e = path[0], path[-1]
    out.append(geo.tube("kc0", [(ex, ey, 13), (ex + 1, ey + 14, 10), (ex + 8, ey + 28, 9), (s[0] + 2, s[1] - 3, rest + 5)], 2.0, b, 7, 6))
    out.append(geo.tube("kc1", [(px + 1, py, pz), (px - 5, py, pz), (px - 12, py - 2, pz - 2), (e[0] - 1, e[1] + 1, rest + 6)], 2.0, b, 7, 6))
    plug = mouse_plug(m)
    qx, qy, qz = port_at
    for p in plug:
        geo.move(p, port_at)
    out += plug
    a = math.radians(turn)
    ux, uy = -math.sin(a), math.cos(a)
    mx, my = mouse_at[0] + ux * CORD_OUT, mouse_at[1] + uy * CORD_OUT
    out.append(geo.tube("mc", [(qx, qy + PLUG - 2, qz), (qx, qy + PLUG + 8, qz - 1), (qx + 14, qy + PLUG + 30, qz - 16), (qx + 64, qy + PLUG + 48, 2.3), (qx + 190, qy + 92, 2.3),
                               (qx + 272, qy + 10, 2.3), (qx + 285, qy - 130, 2.3), (qx + 278, qy - 290, 2.3), (mx + ux * 60 + 12, my + uy * 60, 2.3),
                               (mx + ux * 22, my + uy * 22, 6.5), (mx + ux * 5, my + uy * 5, 10.6), (mx - ux * 4, my - uy * 4, 11)],
                        2.0, m["olive"], 8, 8))  # fmt: skip
    return out
