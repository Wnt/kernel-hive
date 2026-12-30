"""What stands with the SPARCstation Voyager: the Sun Compact 1 keyboard, the mouse, the cords."""

import math

import geo
import keyboard as kb
import ports as pt
from machines.voyager import layout as L
from machines.voyager import live as vl
from machines.voyager.case import bx
from parts import mark
from sun import TOPCUT, mouse_outline

ANG, ZF, ZR = 6.32, 22.0, 38.0  # slope of the top, its height at the front and at the rear
H, SINK = 8.4, -0.3  # the caps, and how deep their feet lie
SOCKETS = (146.0, 163.0)  # keyboard and mouse sockets, in the board's own x
KAT, KTURN = (21.5, -186.4, 0.0), -0.96
MAT, MTURN = (274.5, -203.0, 0.0), -3.0


def top(y):
    return ZF + (y + L.KD / 2) * (ZR - ZF) / L.KD


def compact1(m, arts):
    keys, white = L.keys(), arts["keys"]["white"]
    kb.assign(keys, arts["keys"])
    for k in keys:
        k.x += L.KX
        k.dish *= 1.4  # wide caps show it clearly in photo A
    w, d = L.KW / 2, L.KD / 2

    # a slab of even thickness, 19.5 mm, in two halves with a seam; its rear stands on two legs
    def plan(q, ends=8):
        """Outline q mm inside: the ends bow out by 3 mm, the corners are round."""
        n, r = ends, 5.0
        a = [(w - q - 3.0 * (2 * i / n - 1) ** 2, (-d + q + r) + (2 * d - 2 * q - 2 * r) * i / n) for i in range(n + 1)]

        def corner(cx, cy, a0):
            return [
                (cx + r * math.cos(math.radians(a0 + 30 * k)), cy + r * math.sin(math.radians(a0 + 30 * k)))
                for k in range(1, 3)
            ]

        x = w - q - 3.0 - r
        side = [(x, -d + q), *corner(x, -d + q + r, -90), *a, *corner(x, d - q - r, 0), (x, d - q)]
        return side + [(-u, -v) for u, v in side]

    def below(k):
        return lambda _x, y: top(y) - k

    loops = [geo.xy(plan(q), below(k)) for q, k in ((0.5, 13.9), (0, 13.4), (0, 2.0), (0.6, 0.8), (2.0, 0.0))]
    body = geo.loft("kbcase", loops, m["cream"])
    low = geo.loft(
        "kbbase", [geo.xy(plan(q), below(k)) for q, k in ((3.0, 19.5), (1.2, 18.0), (0.7, 14.6), (1.6, 13.8))], m["lav"]
    )
    for x in SOCKETS:  # the plugs go into two bays at the rear: photo A shows cords there but no plugs
        for ob in (body, low):
            geo.cut(ob, [bx(x - 7.6, x + 7.6, d - 13, d + 3, 8, 26.6)], m["dark"])
    blocks = {}
    for k in keys:
        x = k.x - L.KX
        if k.y < 0:
            g = ("f", 0 if x < -1 else 1 if x < 18 else 2 + int((x - 19.9) // 67.3) if x < 285 else 8)
        else:
            g = ("m", 0 if x < -1 else 1 if x < 285.6 else 2 if k.y < 40 else 3 if k.y < 60 else 4)
        blocks.setdefault(g, []).append(k)
    yc, t = L.KY, math.tan(math.radians(ANG))
    for g in blocks.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -4, 20, 0.7), ANG, yc, top(yc))], m["shade"])
    caps = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, white, TOPCUT, seg=2, height=H, fine=True)
    lamps = vl.key_lamps(caps, keys, m["keylens"])
    for ob in (caps, *lamps):
        geo.move(ob, (0, 0, SINK))
        kb.tilt_onto(ob, ANG, yc, top(yc))
    out = [body, low, caps, *lamps]
    up = (0, 1, t)
    out.append(mark(m, arts, "diamond", 8.8, (L.KX - 26.0, L.KY + 33.2, top(L.KY + 33.2) + 0.12), (1, 0, 0), up))
    # small print on the front of the caps
    sculpt = {0: 1.0, 1: 0.9, 2: 0.2, 3: 0.0, 4: 0.3}
    for c, x, y, kw, r in L.fronts():
        h = H + sculpt[r]
        # the front wall runs from the foot (full pitch) to the top (2.2 mm in, less the shift of the top)
        lo, hi = (-(y + kb.U - 0.5), 2.0), (-(y + kb.U - TOPCUT[1] / 2 + 0.5) + 0.8, h - 0.9)
        cy, cz = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 + 0.6
        cy += (hi[0] - lo[0]) * 0.6 / (hi[1] - lo[1]) - 0.14
        q = mark(
            m,
            arts,
            "f_" + c,
            2.1 if len(c) == 1 else 1.7,
            (x + L.KX + kw / 2 - (1.5 if len(c) == 1 else 0), cy, cz + SINK),
            (1, 0, 0),
            (0, hi[0] - lo[0], hi[1] - lo[1]),
        )
        kb.tilt_onto(q, ANG, yc, top(yc))
        out.append(q)
    for x in (-w + 34, w - 72):
        out.append(geo.box("kfoot", (22, 9, 2.6), (x, -d + 14, 0), m["dark"], 0.5, 1))
        y = d - 16
        leg = [(y - 2.5, 0.4), (y + 1.5, 0.4), (y + 5.0, top(y) - 18.5), (y - 5.0, top(y) - 18.5)]
        out.append(geo.prism("kleg", leg, "x", x - 14, x + 14, m["lav"], 0.8, 2))
    return out


def crown(x, y):
    """Height of the mouse's top: highest at the back, falling to the buttons."""
    return 27.0 - 0.0026 * max(0.0, y + 20) ** 2 - 0.0012 * (min(0.0, y + 20)) ** 2 - 0.0012 * x * x


def mouse(m, arts):
    w, ln = 65.0, 99.0

    def o(q):
        return mouse_outline(w - 2 * q, ln - 2 * q)

    tray = geo.loft("mtray", [geo.xy(o(2.5), 0.8), geo.xy(o(0.6), 2.4), geo.xy(o(0.3), 6.2)], m["lav"])
    loops = [geo.xy(o(0.9), 6.0), geo.xy(o(0.1), 6.5), geo.xy(o(0.4), 10.0)]
    for i in range(1, 7):
        a = math.pi / 2 * i / 6
        q, k = 1.0 + 4.6 * (1 - math.cos(a)), math.sin(a)
        loops.append(geo.xy(o(q), lambda x, y, k=k: crown(x, y) - 4.6 * (1 - k)))
    loops += [geo.xy(o(q), crown) for q in (12, 20, 28)]
    body = geo.loft("mbody", loops, m["cream"])
    slots, btns = [], []
    for s in (-1, 0, 1):
        x = s * 21.0
        slots.append(bx(x - 5.7, x + 5.7, ln / 2 - 28.6, ln / 2 + 5, 8.4, 40))
        prof = [(ln / 2 - 0.5, 8.8)]
        for i in range(8):
            y = ln / 2 - 0.5 - 27.4 * i / 7
            prof.append((y, crown(x, y) + 0.3 - (1.6 if i == 0 else 0)))
        prof.append((ln / 2 - 27.9, 8.8))
        b = geo.prism("mbtn", prof, "x", x - 5.4, x + 5.4, m["button"])
        geo.bevel(b, 0.9, 2, 40)
        btns.append(b)
    geo.cut(body, slots, m["dark"])
    geo.shade(body, math.radians(38))
    y = -30.0
    return [tray, body, *btns, mark(m, arts, "sun", 7.2, (-1, y, crown(0, y) + 0.25), (1, 0, 0), (0, 1, 0.03))]


def turned(ob, at, rz):
    return geo.move(ob, at, (0, 0, rz))


def cords(m):
    """Keyboard and mouse cords. Both enter the keyboard's rear edge near its right end, where photo A shows them come out."""
    p, c = L.PORT["kbd"], m["cable"]
    out = [*pt.minidin_plug(m, p, L.PZ + 0.4, 65.2)]
    y0 = KAT[1] + L.KD / 2 - 15.0
    ends = [KAT[0] + x for x in SOCKETS]
    for x in ends:
        out += pt.minidin_plug(m, x, 20.0, y0, grip_mm=14)
    y = y0 + 24
    out.append(geo.tube("kcable", [(ends[0], y, 20), (ends[0] + 2, y + 9, 13), (ends[0] + 15, y + 17, 3), (222, y + 17, 2.6), (258, -64, 2.6), (300, -56, 2.6), (342, -30, 2.6), (356, 40, 2.6),
                                   (326, 108, 2.6), (230, 142, 2.6), (60, 150, 2.6), (-70, 146, 2.6), (p + 6, 128, 8), (p, 110, 18), (p, 97, L.PZ + 0.4)], 2.4, c, 8, 5))  # fmt: skip
    mx, my, _ = MAT
    out.append(turned(pt.grip("mrelief", pt.relief(6.0, 0, 11, 3, 4.6), c), (mx + 2.6, my + 49.0, 8.6), MTURN))
    out.append(geo.tube("mcable", [(mx + 3.2, my + 59, 8.6), (mx + 5, my + 71, 6.4), (mx + 16, my + 96, 2.2), (mx + 14, my + 124, 2.2), (mx - 10, my + 132, 2.2), (mx - 34, my + 116, 2.2),
                                   (mx - 54, my + 112, 3), (ends[1] + 14, y + 7, 5), (ends[1] + 2, y + 6, 15), (ends[1], y, 20)], 2.0, c, 8, 5))  # fmt: skip
    return out


def mains(m):
    """Mains cord: a white figure-8 plug through the door, a black cord. It comes away with the door."""
    x, y, z = -L.XC, -39.0, 22.0
    s = [
        (12.6, 7.6, 3.6, -3.0),
        (12.6, 7.6, 3.6, 0.6),
        (17.0, 11.0, 2.0, 1.0),
        (17.0, 11.0, 2.0, 17.0),
        (13.0, 9.4, 3.0, 22.0),
    ]
    plug = pt.grip("acplug", s, m["acwhite"])
    rel = pt.grip("acrelief", pt.relief(7.4, 21.5, 34, 3, 6.0), m["acwhite"])
    out = [turned(o, (x, y, z), 90) for o in (plug, rel)]
    out.append(geo.tube("accord", [(x - 33, y, z), (x - 44, y + 1, z - 3), (x - 62, y + 14, 5), (x - 70, y + 48, 3.2), (x - 58, y + 100, 3.2), (x - 60, y + 160, 3.2),
                                   (x - 40, y + 230, 3.2)], 3.1, m["black"], 8, 5))  # fmt: skip
    return out
