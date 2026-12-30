"""The Octane's desk set: granite RT6856T keyboard (SGI 062-0002-001) and the oval three-button mouse, with their leads.
Both are made round their own middle, front to -Y. The keycaps come from the shared AT-101 layout with this keyboard's spacing."""

import math

import geo
import keyboard as kb
import ports
from parts import mark
from sgi_art import TOPCUT

from machines.octane import art as octane_art

KW, KF, KR = 452.0, -82.0, 82.0  # width, front and rear edge


def keyboard(m, arts):
    keys = octane_art.keys()
    kb.assign(keys, arts["keys"])
    span = 22.83 * kb.U
    ox = -span / 2 - 1.0
    for k in keys:
        k.x += ox
    f, r = KF, KR
    ang, zc = 6.4, 25.0
    yc = f + 15.0 + 5 * kb.U  # top edge of the main block
    t = math.tan(math.radians(ang))

    def top(y):
        return zc + (y - yc) * t

    prof = [(f + 3, 2), (f + 0.6, 5), (f, 9), (f + 0.3, top(f) - 4.5), (f + 2.6, top(f + 3) - 1.0), (f + 7, top(f + 7))]
    prof += [(r - 5, top(r - 5)), (r - 1.2, top(r) - 1.4), (r, top(r) - 5), (r - 1, 2)]
    body = geo.loft("kb_case", [geo.yz(prof, x) for x in (-KW / 2, KW / 2)], m["gran"])
    geo.bevel(body, 2.0, 3, 38)
    groups = {}
    for k in keys:
        u = (k.x - ox + k.w / 2) / kb.U
        gx = 0 if u < 15.2 else 1 if u < 18.6 else 2
        g = (gx, 0)
        if k.y < 0:
            g = (gx, 1, 0 if u < 1.5 else 1 if u < 6.2 else 2 if u < 10.7 else 3)
        elif gx == 1:
            g = (gx, 0, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
        elif gx == 0 and k.y > 3.5 * kb.U:
            g = (0, 3) if 2.4 < u < 12.6 else (0, 2, u > 8)
        groups.setdefault(g, []).append(k)
    for g in groups.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -10, 20, 0.7), ang, yc, zc)], m["dark"])
    capo = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, arts["keys"]["white"], TOPCUT, 9.6, 0.9, fine=True, seg=1, plain=True)
    geo.move(capo, (0, 0, -3.0))
    kb.tilt_onto(capo, ang, yc, zc)
    parts = [body, capo]
    up = (0, math.cos(math.radians(ang)), math.sin(math.radians(ang)))

    def on(name, h, x, y, lift=0.12):
        parts.append(mark(m, arts, name, h, (x, y, top(y) + lift), (1, 0, 0), up))

    # raised ledge along the rear edge, a little shorter than the case
    ledge = geo.box("kb_ledge", (KW - 34, 7.0, 13), (0, r + 2.6, top(r) - 17), m["gran"], 1.6, 2)
    parts.append(ledge)
    # name panel with the three lamps, over the number pad
    px = ox + 20.83 * kb.U
    py = yc + 0.97 * kb.U
    tray = geo.prism("s", geo.rrect(75.6, 20.2, 2.2, 4, px, py - yc), "z", -0.7, 4, None)
    geo.cut(body, [kb.tilt_onto(tray, ang, yc, zc)], m["gran"])
    panel = geo.prism("kb_panel", geo.rrect(74.8, 19.4, 1.9, 4, px, py - yc), "z", -1.2, -0.35, m["kpanel"])
    parts.append(kb.tilt_onto(panel, ang, yc, zc))
    on("cube", 10.6, px - 1.0, py + 3.4, -0.22)
    for name, x0, w in (("sil", -24.6, 17.4), ("gra", 6.4, 21.4)):
        on(name, w / arts[name][1], px + x0 + w / 2, py + 3.2, -0.22)
    for i, (s, lock) in enumerate((("1", "num"), ("A", "caps"), ("arrow", "scroll"))):
        x = px - 29.0 + 24.4 * i
        led = geo.box("kb_led", (4.4, 2.2, 0.5), (x, py - 6.4 - yc, -0.75), m["ivory"], 0.1, 1)
        led["control"] = f"lamp_{lock}"
        parts.append(kb.tilt_onto(led, ang, yc, zc))
        on("k_" + s, 3.6, x + 7.4, py - 6.2, -0.22)
    parts.append(geo.box("kb_seam", (KW - 3, 0.5, 0.45), (0, f + 0.05, 8.4), m["dark"], 0))
    for q in (-1, 1):
        for y in (f + 14, r - 14):
            parts.append(geo.box("kb_foot", (24, 10, 3), (q * 185, y, -0.3), m["dark"], 0.6, 1))
    return parts


# --- mouse -----------------------------------------------------------------

MW, ML = 66.0, 114.0


def _half():
    """Right half of the outline from the front's middle to the rear's: blunt front with corners (VF), widest at the middle."""
    p = [(x, 57.0 - 2.4 * (x / 19.0) ** 2) for x in (0, 6, 12, 18.6)]
    p += [(18.6 + 7.6 * math.sin(a), 46.9 + 7.8 * math.cos(a)) for a in (0.35, 0.75, 1.15, 1.5)]
    p += [(33.0 - 6.9 * (max(0.0, y + 4) / 50) ** 1.9, y) for y in (40, 32, 23, 13, 3, -6)]
    p += [(33.0 * math.cos(a) ** 0.92, -8 - 49.0 * math.sin(a) ** 0.98) for a in (0.15, 0.31, 0.47, 0.63, 0.79, 0.95, 1.11, 1.27, 1.42)]
    return [*p, (0.0, -57.0)]


def outline(w, ln, n=0):
    """Closed outline, `w` by `ln`; n = few points for the far version."""
    p = _half()
    if n:
        p = [p[k] for k in (0, 3, 6, 10, 13, 15, 17, 18, 20, 21, 23)]
    pts = p + [(-x, y) for x, y in p[-2:0:-1]]
    return [(x * w / MW, y * ln / ML) for x, y in pts]


def crown(x, y):
    """Height of the mouse's back: highest behind the middle, falling to the buttons; a soft hollow in each button (VF)."""
    z = 34.5 - 0.0029 * (y + 14) ** 2 - 0.0062 * x * x
    for c in (-18.0, 0.0, 18.0):
        d = ((x - c) / 7.0) ** 2 + ((y - 43) / 8.5) ** 2
        z -= 3.4 * math.exp(-d * 1.2)
    return z


def mouse(m):
    """Sloping sides up to a crease, and the shell with its thin seams on them."""
    w, ln = MW - 3.6, ML - 3.6
    rings = [geo.xy(outline(MW - 5, ML - 5), 0.6), geo.xy(outline(MW - 0.6, ML - 0.6), 2.0), geo.xy(outline(MW, ML), 4.5), geo.xy(outline(w, ln), 15.3)]
    for i in range(1, 11):
        a = math.pi / 2 * i / 10.6
        c, k = math.cos(a) ** 0.62, math.sin(a) ** 0.66
        rings.append(geo.xy(outline(w * c, ln * c), lambda x, y, k=k: 15.3 + (crown(x, y) - 15.3) * k))
    body = geo.loft("mouse_body", rings, m["mouse"])  # one closed skin: two would shade each other in the bake
    p = []
    line = [(-40, 24.6), (-22, 28.8), (-9, 30.6), (0, 31.0), (9, 30.6), (22, 28.8), (40, 24.6)]  # bows towards the lead
    g = 0.38
    geo.cut(body, [geo.prism("s", line + [(x, y + g) for x, y in line[::-1]], "z", 16.4, 50, None)], m["seam"])
    geo.cut(body, [geo.prism("s", [(x - g / 2, y0), (x + g / 2, y0), (x * 0.93 + g / 2, 66), (x * 0.93 - g / 2, 66)], "z", 16.4, 50, None) for x, y0 in ((-10.4, 30.3), (10.4, 30.3))], m["seam"])
    geo.shade(body, math.radians(40))
    p.append(body)
    p.append(geo.cylinder("mouse_relief", 3.0, ML / 2 - 4, ML / 2 + 8, "y", m["mouse"], (0, 9.5), 12, 0.6))
    return p


# --- leads -----------------------------------------------------------------


def leads(m, sockets, kb_at, mouse_at, power):
    """Keyboard and mouse leads to the rear of the case, the mains cord."""
    out = []
    c = m["cable"]
    (kx, ky, kz), (mx, my, mz) = sockets
    for (x, y, z), end, lane, rad in (((kx, ky, kz), (kb_at[0] + 10, kb_at[1] + KR + 4), 92.0, 2.4), ((mx, my, mz), (mouse_at[0], mouse_at[1] + ML / 2 + 6), 99.5, 2.0)):
        out += geo_move(ports.minidin_plug(m, 0, 0, 0, "cable", 20), (x, y + 1.2, z))
        q = y + 31
        back = 236.0 + (lane - 92) * 1.6
        pts = [(x, q, z), (x - 1, q + 16, z - 8), (x - 8, back, 34), (x - 50, back + 14, rad + 0.6), (lane + 70, back + 12, rad), (lane + 12, back - 6, rad), (lane, back - 60, rad), (lane, 60, rad), (lane, -120, rad)]
        if lane < 95:
            pts += [(lane - 8, -196, rad), (lane - 50, -224, rad), (end[0] + 60, -234, rad), (end[0] + 6, end[1] + 26, rad + 1), (end[0], end[1] + 8, 9), (end[0], end[1] - 3, 12)]
        else:
            pts += [(lane + 5, -178, rad), (lane + 20, -218, rad), (end[0] - 3, end[1] + 32, rad), (end[0], end[1] + 14, 5), (end[0], end[1] - 3, 9.5)]
        out.append(geo.tube("lead", pts, rad, c, 7, 3))
    # mains: straight inlet connector and a cord that leaves over the rear edge of the desk
    x, y, z = power
    out += [ports.iec_plug(m, x, z, y)]
    out.append(geo.tube("lead", [(x, y + 57, z), (x, y + 80, z - 6), (x + 8, y + 116, 6), (x + 40, y + 160, 4.2), (x + 60, y + 230, 4.2)], 4.0, m["black"], 10, 4))
    return out


def video(m, at, mon):
    """The 10 ft monitor lead: a 13W3 plug at each end with its thumbscrews, a ferrite near the computer."""
    out = []
    x, y, z = at
    plug = ports.dsub_plug(m, 0, 0, 0, 42, 15.5, 30, "cable", 47.04, 9.0, 3.6, 12)
    for p in plug:
        geo.move(p, (0, 0, 0), (0, -90, 0))
        geo.move(p, (x, y + 1, z))
    out += plug
    u, v, w = mon
    out += geo_move(ports.dsub_plug(m, 0, 0, 0, 42, 15.5, 30, "cable", 47.04, 9.0, 3.6, 12), (u, v + 1, w))
    r = 4.4
    a, b = y + 46, v + 46
    pts = [(x, a, z), (x, a + 22, z - 3), (x - 2, a + 62, z - 60), (x - 4, a + 84, 120), (x - 10, a + 108, 24), (x - 34, a + 150, r), (x - 110, a + 196, r), (u + 60, b + 98, r)]
    pts += [(u + 14, b + 92, 9), (u + 1, b + 74, 60), (u, b + 48, w - 40), (u, b + 18, w - 3), (u, b, w)]
    out.append(geo.tube("lead", pts, r, m["cable"], 8, 3))
    f = [(x - 2.2, a + 65, z - 72), (x - 3.4, a + 78, z - 112)]
    out.append(geo.tube("ferrite", f, 9.5, m["cable"], 14, 1))
    return out


def geo_move(parts, at):
    for p in parts:
        geo.move(p, at)
    return parts


def far(m):
    """Few faces for the far version: case, a block for each group of keys, the mouse."""
    t = math.tan(math.radians(6.4))
    yc = KF + 15 + 5 * kb.U

    def top(y):
        return 25 + (y - yc) * t

    prof = [(KF, 2.4), (KF, top(KF) - 1), (KF + 4, top(KF + 4)), (KR, top(KR)), (KR, 2.4)]
    out = [geo.loft("far_kb", [geo.yz(prof, x) for x in (-KW / 2, KW / 2)], m["gran"])]
    ox = -22.83 * kb.U / 2 - 1.0
    for x0, x1, y0, y1 in ((0, 15, 0, 5), (15.43, 18.43, 0, 2), (15.43, 18.43, 4, 5), (16.43, 17.43, 3, 4), (18.83, 22.83, 0, 5), (0, 1, -1.47, -0.47), (1.94, 5.94, -1.47, -0.47), (6.49, 10.49, -1.47, -0.47), (11, 15, -1.47, -0.47), (15.43, 18.43, -1.47, -0.47)):
        xa, xb = ox + x0 * kb.U + 1, ox + x1 * kb.U - 1
        ya, yb = -y1 * kb.U + 1, -y0 * kb.U - 1
        lo = [(xa, ya, -1), (xb, ya, -1), (xb, yb, -1), (xa, yb, -1)]
        hi = [(xa + 2, ya + 2, 6.6), (xb - 2, ya + 2, 6.6), (xb - 2, yb - 1, 6.6), (xa + 2, yb - 1, 6.6)]
        out.append(kb.tilt_onto(geo.hull("far_keys", lo, hi, m["key"]), 6.4, yc, 25))
    return out


def far_mouse(m):
    rings = [geo.xy(outline(MW, ML, 1), 0.6), geo.xy(outline(MW, ML, 1), 13.7)]
    for i in range(1, 4):
        a = math.pi / 2 * i / 3.4
        c, k = math.cos(a) ** 0.70, math.sin(a) ** 0.72
        rings.append(geo.xy(outline(MW * c, ML * c, 1), lambda x, y, k=k: 13.7 + (crown(x, y) - 13.7) * k))
    return [geo.loft("far_mouse", rings, m["mouse"], False, True)]
