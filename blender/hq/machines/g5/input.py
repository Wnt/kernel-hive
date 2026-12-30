"""White Apple Keyboard A1048 (109 keys, US) and white Apple Mouse, with the display's power brick and the plugs.

The mouse has the body of the Apple Pro Mouse, which `apple_pro_input` holds: a white core in the same clear shell.
Own frames: underside z = 0, user side -Y, mm."""

import math

import geo
import keyboard as kb
import parts as pt
import ports

from machines.shared import apple_pro_input as pro
from machines.g5 import art as ga
from machines.g5 import ports as gp

W, D = 450.0, 122.0
KX, KY = -(22 + 2 * pro.GAP) / 2 * kb.U, 58.2  # top left of the key block
FOOT = 12.6  # foot of the caps
USB_X = (-26.0, 26.0)
PORT_Z = 12.0
CORD = (0.0, D / 2 + 1.0, PORT_Z)
USB_R = (USB_X[1], D / 2 + 0.4, PORT_Z)
RISE = 12.5  # how much higher the rear of the keyboard is than its front
PAN = (3.0, 6.8)  # underside and top of the white pan at the front


def rise(y):
    """The keys, their pan and the rim of the tray climb to the rear in a shallow curve."""
    t = min(1.0, max(0.0, y / D + 0.5))
    return RISE * (0.45 * t + 0.55 * t * t)


def lift(ob):
    for v in ob.data.vertices:
        v.co.z += rise(v.co.y)
    return ob


def tray(inset, z, climb=True):
    pts = geo.rrect(W - 2 * inset, D - 2 * inset, 9 - min(inset, 6), 4)
    out = []
    for p, q in zip(pts, [*pts[1:], pts[0]], strict=True):
        n = 7 if abs(p[1] - q[1]) > 20 else 1  # the long flanks follow the curve
        out += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    return [geo.Vector((x, y, z + (rise(y) if climb else 0.0))) for x, y in out]


def sheet(name, inset, z0, z1, mat, n=9):
    """Curved sheet between two heights, its corners rounded."""
    loops, r, a = [], 6.0, W / 2 - inset
    for t in (0, 0.3, 0.7, 1.0):
        loops.append((a - r + r * t, D / 2 - inset - r * (1 - math.sqrt(1 - t * t))))
    stations = [(-x, y) for x, y in reversed(loops)] + loops
    out = []
    for x, y in stations:
        run = [-y + 2 * y * i / n for i in range(n + 1)]
        out.append([geo.Vector((x, v, z0 + rise(v))) for v in run] + [geo.Vector((x, v, z1 + rise(v))) for v in reversed(run)])
    return geo.loft(name, out, mat)


def keyboard(m, arts):
    """(tray parts, caps)"""
    ks = ga.keys()
    kb.assign(ks, arts["keys"])
    for k in ks:
        k.x += KX
        k.y -= KY
    u = kb.U
    # clear tray, flat below and deeper to the rear; the white pan with the keys hangs in its rim, clear of the floor
    rings = [tray(3, 1.2, False), tray(0.6, 2.4, False), tray(0, 4.4, False), tray(0, 12.6), tray(0.7, 13.5), tray(2.0, 13.5), tray(2.5, 9.0)]
    case = pro.glaze(geo.loft("kbd_tray", rings, m["clear"], True, False), 0.22, 0.7, 200)
    parts = [sheet("kbd_pan", 2.7, *PAN, m["white"]), sheet("kbd_deck", 6.0, PAN[1] - 0.2, PAN[1] + 0.5, m["cream"])]
    x0 = KX + (15 + pro.GAP) * u  # the plate round the arrow keys, nearly as high as the caps
    fill = geo.box("kbd_filler", (3 * u - 1.0, 2 * u - 1.0, 17.4 - 10.6), (x0 + 1.5 * u, KY - 4 * u, 10.6), m["k_white"], 0)
    geo.cut(fill, [geo.box("c", (u + 0.4, u + 0.6, 30), (x0 + 1.5 * u, KY - 4.5 * u - 0.4, 5), None, 0)])
    geo.bevel(fill, 0.9, 2)
    parts.append(lift(fill))
    for k in ks:  # stems, only where the clear wall lets them be seen
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2)
        if abs(cx) + k.w / 2 > -KX - 1 or abs(cy) > KY - u:
            tall = 4.0 if k is ks[-1] else 6.6  # room for the Media Eject key to go down
            parts.append(lift(geo.box("kbd_stem", (8, 6, tall), (cx, cy, PAN[1]), m["white"], 0)))
    # housing of the ports: a white box from the pan down to the floor of the tray, its rear plate through the clear wall
    y = D / 2 - 0.4
    q = geo.rrect(277, 36, 6, 3, 0, y - 1.6 - 18)
    parts.append(geo.loft("kbd_hump", [geo.xy(q, 2.6), [geo.Vector((x, v, PAN[0] + 1 + rise(v))) for x, v in q]], m["white"], True, False))
    slab = geo.prism("kbd_neck", geo.rrect(78, 14, 2.6, 3, 0, PORT_Z), "y", y - 3, y + 0.8, m["white"], 0.4, 1)
    for x in USB_X:
        parts += gp.set_in(slab, gp.usb_a(m), x, PORT_Z, y + 0.8)
        parts.append(pro._mark(m, arts, "usb", 4.4, (x * 0.56, y + 0.86, PORT_Z), (-1, 0, 0), (0, 0, 1)))
    parts += [slab, geo.cylinder("kbd_relief", 2.6, y - 2, y + 9, "y", m["cable"], (0, CORD[2]), 12, 0.6)]
    sculpt = {0: (1.6, 4), 1: (1.2, 4), 2: (0.4, 2), 3: (0.0, 0), 4: (0.2, -3)}
    caps, eject = (
        kb.caps(name, some, {"a": m["keys"]}, arts["keys"]["white"], pro.TOPCUT, 9.8, 0.9, sculpt=sculpt, r_top=2.3, fine=True, seg=2, plain=True)
        for name, some in (("caps_white", ks[:-1]), ("caps_eject", ks[-1:]))  # Media Eject is the last of ga.keys()
    )
    for ob in (caps, eject):
        geo.move(ob, (0, 0, FOOT))
    for k in ks:
        said = {q[-1] for q in (k.items or ()) if isinstance(q[-1], str)}
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2) + 0.9
        if "caps lock" in said:  # its lamp, dark, and the low step that fills the place up to the A
            parts.append(lift(on_cap(caps, geo.cylinder("kbd_lamp", 1.15, -0.4, 0.06, "z", m["sock"], (0, 0), 14), k.x + k.w - 5.6, cy + 4.0)))
            step = geo.box("kbd_step", (0.25 * u + 2.0, u - 1.2, 4.6), (k.x + 1.625 * u - 1.4, cy - 0.9, FOOT), m["k_white"], 0)
            parts.append(lift(geo.bevel(step, 0.7, 1) or step))
        elif said & {"F", "J"} or (said == {"5"} and k.x > 100):  # raised dots
            dot = geo.loft("kbd_dot", [geo.xy(ports.circle(r, 10), z) for r, z in ((0.75, -0.4), (0.7, 0.12), (0.4, 0.36))], m["k_white"], False, True)
            parts.append(lift(on_cap(caps, dot, cx, cy + 0.5)))
    lift(caps)
    lift(eject)
    # underside: prints on the pan, seen through the clear floor; four pads and three screws in the floor
    for name, wide, v in (("mouse_apple", 7.4, -4), ("kbd_name", 24, -13), ("kbd_low", 74, -39)):
        up = geo.Vector((0, 1, (rise(v + 1) - rise(v - 1)) / 2))
        parts.append(pt.wide(m, arts, name, wide, (0 if name != "kbd_low" else -62, v, PAN[0] + rise(v) - 0.12), (-1, 0, 0), up))
    for sx in (-1, 1):
        parts += [geo.cylinder("kbd_foot", 3.5, 0, 1.5, "z", m["pale"], (sx * 136, v), 14) for v in (-38, D / 2 - 8)]
    for x in (-213, 0, 213):
        parts.append(geo.cylinder("kbd_screw", 2.6, 0.7, 1.5, "z", m["steel"], (x, -38), 10))
    return [*parts, case], [caps, eject]  # the tray last: as the first of the joined parts it spoils the unwrapping of the shade map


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
    s = [(15.2, 7.8, 1.2, 4.6), (15.8, 8.3, 1.4, 5.1), (15.8, 8.3, 1.4, 24.6), (13.6, 7.6, 2.4, 26.8), (6.2, 6.2, 3.0, 27), (5.4, 5.4, 2.6, 34), (4.4, 4.4, 2.1, 42)]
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


INLET_X, DC_X = -26.0, 26.0  # both on the rear face of the brick


def brick(m, arts):
    """65 W supply of the display, 96 x 96 x 29 mm: a white block with a grey apple, mains inlet and output side by side."""
    ob = geo.prism("brick", geo.rrect(96, 96, 9, 5), "z", 0.0, 29.0, m["mwhite"], 1.6, 2)
    out = [ob, geo.decal("d_brick", 30, 30, (0, 0, 29.05), (1, 0, 0), (0, 1, 0), m["decal"], arts["apple_white"][0])]
    out.append(geo.box("brick_inlet", (28, 0.6, 21), (INLET_X, 48, 4.0), m["pale"], 0.2, 1))
    out.append(ports.grip("brick_plug", [(15.6, 9.2, 4.5, 47.8), (16, 9.6, 4.7, 48.4), (16, 9.6, 4.7, 66), (13, 8.4, 4.1, 68.5), (6.4, 6.4, 3.1, 69), (5.4, 5.4, 2.6, 78)], m["cable"], DC_X, 14.5))
    return out


def far(m):
    k = m["alu"]
    h = [rise(v) for v in (-D / 2, D / 2)]
    q = [(-W / 2, -D / 2), (W / 2, -D / 2), (W / 2, D / 2), (-W / 2, D / 2)]
    low = geo.hull("f", [(x, y, 1) for x, y in q], [(x, y, 13 + h[y > 0]) for x, y in q], k)
    top = geo.hull("f", [(KX, KY - 6 * kb.U, 12 + h[0]), (-KX, KY - 6 * kb.U, 12 + h[0]), (-KX, KY, 12 + h[1]), (KX, KY, 12 + h[1])],
                   [(KX + 3, KY - 6 * kb.U + 2, 21 + h[0]), (-KX - 3, KY - 6 * kb.U + 2, 21 + h[0]), (-KX - 3, KY - 2, 22.6 + h[1]), (KX + 3, KY - 2, 22.6 + h[1])], k)  # fmt: skip
    return [low, top]


def far_mouse(m):
    lv = [(0.86, 1), (1.0, 8), (0.94, 20), (0.7, 29), (0.35, 33)]
    return [geo.loft("f", [pro._oval(pro.MW * r, pro.ML * r, z, 12) for r, z in lv], m["alu"])]
