"""White Apple Keyboard A1048 (109 keys, US) and white Apple Mouse, with the display's power brick and the plugs.

The mouse has the body of the Apple Pro Mouse, which `apple_pro_input` holds: a white core in the same clear shell.
Own frames: underside z = 0, user side -Y, mm."""

import geo
import keyboard as kb
import ports

from machines import apple_pro_input as pro
from machines import g5_art as ga
from machines import g5_ports as gp

W, D = 450.0, 122.0
KX, KY = -(22 + 2 * pro.GAP) / 2 * kb.U, 58.2  # top left of the key block
FOOT = 11.6  # foot of the caps
USB_X = (-34.0, 34.0)
CORD = (0.0, D / 2 + 1.0, 7.4)
USB_R = (USB_X[1], D / 2, 7.2)


def tray(inset, z):
    return geo.xy(geo.rrect(W - 2 * inset, D - 2 * inset, 9 - min(inset, 6), 5), z)


def keyboard(m, arts):
    """(tray parts, caps)"""
    ks = ga.keys()
    kb.assign(ks, arts["keys"])
    for k in ks:
        k.x += KX
        k.y -= KY
    u = kb.U
    # clear tray: outer wall, rim, inner wall; the white deck lies in it
    body = geo.loft("kbd_tray", [tray(3, 1.2), tray(0.6, 2.6), tray(0, 5), tray(0, 12.0), tray(0.7, 13.0), tray(2.0, 13.0), tray(2.6, 11.0)], m["clear"], True, False)
    parts = [pro.glaze(body, 0.22, 0.7, 200)]
    deck = geo.prism("kbd_deck", geo.rrect(W - 6, D - 6, 6, 4), "z", 2.4, 10.8, m["cream"], 0.5, 1)
    x0 = KX + (15 + pro.GAP) * u  # the plate round the arrow keys, nearly as high as the caps
    fill = geo.box("kbd_filler", (3 * u - 1.0, 2 * u - 1.0, 17.4 - 10.6), (x0 + 1.5 * u, KY - 4 * u, 10.6), m["k_white"], 0)
    geo.cut(fill, [geo.box("c", (u + 0.4, u + 0.6, 30), (x0 + 1.5 * u, KY - 4.5 * u - 0.4, 5), None, 0)])
    geo.bevel(fill, 0.9, 2)
    parts += [deck, fill]
    # rear edge: cord in the middle, a USB port either side of it
    y = D / 2 - 0.4
    slab = geo.box("kbd_neck", (104, 5, 9.6), (0, y - 2.6, 2.2), m["white"], 0.6, 1)
    for x in USB_X:
        parts += gp.set_in(slab, gp.usb_a(m), x, 7.2, y)
    parts += [slab, geo.cylinder("kbd_relief", 3.2, y - 2, y + 9, "y", m["cable"], (0, CORD[2]), 12, 0.6)]
    sculpt = {0: (1.6, 4), 1: (1.2, 4), 2: (0.4, 2), 3: (0.0, 0), 4: (0.2, -3)}
    caps = kb.caps("caps_white", ks, {"a": m["keys"]}, arts["keys"]["white"], pro.TOPCUT, 9.8, 0.9, sculpt=sculpt, r_top=2.3, fine=True, seg=2, plain=True)
    geo.move(caps, (0, 0, FOOT))
    for k in ks:
        said = {q[-1] for q in (k.items or ()) if isinstance(q[-1], str)}
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2) + 0.9
        if "caps lock" in said:  # its lamp, dark
            parts.append(on_cap(caps, geo.cylinder("kbd_lamp", 1.15, -0.4, 0.06, "z", m["sock"], (0, 0), 14), k.x + k.w - 5.6, cy + 4.0))
        elif said & {"F", "J"} or (said == {"5"} and k.x > 100):  # raised dots
            dot = geo.loft("kbd_dot", [geo.xy(ports.circle(r, 10), z) for r, z in ((0.75, -0.4), (0.7, 0.12), (0.4, 0.36))], m["k_white"], False, True)
            parts.append(on_cap(caps, dot, cx + 3.1, cy + 1.6))
    # underside
    dn = ((-1, 0, 0), (0, 1, 0))
    parts.append(geo.prism("kbd_label", geo.rrect(120, 14, 2, 2, 0, 20), "z", 1.0, 1.4, m["pale"]))
    parts.append(pro._mark(m, arts, "kbd_name", 7.0, (0, 20, 0.95), *dn))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(geo.prism("kbd_foot", geo.rrect(26, 7, 3.3, 3, sx * 190, sy * 48), "z", 0, 1.6, m["pale"]))
    return parts, [caps]


def on_cap(caps, ob, x, y):
    """Set `ob` on the caps where a plumb line through (x, y) meets them."""
    z = 0.0
    for p in caps.data.polygons:
        q = [caps.data.vertices[i].co for i in p.vertices]
        sides = [(b.x - a.x) * (y - a.y) - (b.y - a.y) * (x - a.x) for a, b in zip(q, [*q[1:], q[0]], strict=True)]
        if p.normal.z > 0.5 and (min(sides) >= -1e-6 or max(sides) <= 1e-6):
            z = max(z, p.center.z - (p.normal.x * (x - p.center.x) + p.normal.y * (y - p.center.y)) / p.normal.z)
    return geo.move(ob, (x, y, z))


def mains_plug(m):
    """White three-pin plug lying on the desk, blades to +Y; the cord enters at the origin, 9.6 mm up."""
    s = [(8.4, 8.4, 4.2, 0), (9.4, 9.4, 4.7, 9), (15, 13, 5.5, 12), (24, 18, 6, 19), (25, 18.6, 5, 24), (25, 18.6, 5, 40), (24, 17.6, 4.4, 41)]
    out = [ports.grip("mains_hood", s, m["cable"])]
    for q in (-1, 1):
        out.append(geo.box("mains_blade", (1.5, 17, 6.3), (q * 6.35, 49, -0.6), m["steel"], 0))
    out.append(geo.cylinder("mains_pin", 2.4, 40, 61, "y", m["steel"], (0, -5.0), 10))
    return out


def smooth_grip(name, stations, mat, seg=5):
    """Moulded body like `ports.grip`, with rounder corners and shoulders that run through the stations in curves."""
    path = []
    p = [stations[0], *stations, stations[-1]]
    for i in range(1, len(p) - 2):
        a, b = p[i], p[i + 1]
        n = 4 if abs(a[0] - b[0]) > 4 else 1
        path += [tuple(u + (v - u) * (t * t * (3 - 2 * t) if j < 3 else t) for j, (u, v) in enumerate(zip(a, b, strict=True))) for t in (k / n for k in range(n))]
    path.append(stations[-1])
    return geo.loft(name, [geo.xz(geo.rrect(w, h, min(r, w * 0.49, h * 0.49), seg), y) for w, h, r, y in path], mat)


def mouse(m, arts):
    swap = {**m, "gloss": m["mwhite"], "k_dark": m["pale"], "k_label": m["white"]}
    names = dict(arts)
    names["pro_white"] = arts["mouse_apple"]
    names["pro_mname"] = arts["mouse_name"]
    return pro.mouse(swap, names)


def usb_plug(m):
    """White USB A plug, contacts forward at y = 0 looking to -Y; the cord leaves at y = 42."""
    s = [(14.8, 7.6, 1.6, 4.6), (15.6, 8.2, 2.0, 5.2), (15.6, 8.2, 2.2, 25), (12, 7.6, 2.8, 29), (6.4, 6.2, 2.9, 31), (5.6, 5.6, 2.7, 42)]
    return [geo.box("usb_nose", (12.0, 11.0, 4.5), (0, -0.5, -2.25), m["steel"], 0.3, 1), ports.grip("usb_hood", s, m["cable"])]


def fw_plug(m):
    s = [(14.0, 8.4, 2.0, 1.2), (14.8, 9.0, 2.4, 2.0), (14.8, 9.0, 2.4, 22), (11, 8, 3, 27), (6.4, 6.4, 3.0, 29), (5.6, 5.6, 2.7, 40)]
    return [geo.box("fw_nose", (10.0, 9.0, 4.4), (0, -2.5, -2.2), m["steel"], 0.3, 1), ports.grip("fw_hood", s, m["cable"])]


def dvi_plug(m):
    s = [(38, 14.6, 2.0, 1.6), (39.6, 16.0, 3.0, 2.6), (39.6, 16.0, 3.6, 24), (13, 12.4, 5.9, 38), (9.2, 9.2, 4.5, 41), (7.4, 7.4, 3.6, 58)]
    out = [geo.box("dvi_nose", (23.4, 6, 7.8), (0, 0.4, -3.9), m["steel"], 0.6, 1), smooth_grip("dvi_hood", s, m["cable"])]
    for q in (-1, 1):
        out.append(geo.cylinder("dvi_screw", 2.7, 0.5, 31, "y", m["cable"], (q * 16.6, 0), 12))
    return out


def brick(m, arts):
    """65 W supply of the display, 96 x 96 x 29 mm: a white block with a grey apple."""
    ob = geo.prism("brick", geo.rrect(96, 96, 9, 5), "z", 0.0, 29.0, m["mwhite"], 1.6, 2)
    out = [ob, geo.decal("d_brick", 30, 30, (0, 0, 29.05), (1, 0, 0), (0, 1, 0), m["decal"], arts["apple_white"][0])]
    out.append(geo.box("brick_inlet", (24, 0.6, 18), (30, 48, 5.5), m["pale"], 0.2, 1))
    out.append(geo.cylinder("brick_relief", 3.4, -58, -47, "y", m["cable"], (-34, 14.5), 12, 0.6))
    return out


def far(m):
    k = m["alu"]
    low = geo.box("f", (W, D, 12), (0, 0, 1), k, 0)
    top = geo.hull("f", [(KX, KY - 6 * kb.U, 12), (-KX, KY - 6 * kb.U, 12), (-KX, KY, 12), (KX, KY, 12)],
                   [(KX + 3, KY - 6 * kb.U + 2, 21), (-KX - 3, KY - 6 * kb.U + 2, 21), (-KX - 3, KY - 2, 22.6), (KX + 3, KY - 2, 22.6)], k)  # fmt: skip
    return [low, top]


def far_mouse(m):
    lv = [(0.86, 1), (1.0, 8), (0.94, 20), (0.7, 29), (0.35, 33)]
    return [geo.loft("f", [pro._oval(pro.MW * r, pro.ML * r, z, 12) for r, z in lv], m["alu"])]
