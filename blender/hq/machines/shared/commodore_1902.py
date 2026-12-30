"""Commodore 1902A colour monitor (the Philips-made case). Origin: middle of the front plane, on the desk.

MEASURED   350 W x 320 H x 387 D mm, 13 in 90 degree tube (user's guide, page 7).
SCALED     front from the square cover picture of the guide and a photo of a lit monitor; rear
           from the guide's rear drawing on page 5, with every control in its place.
DOOR       the knobs and switches behind it: the guide's front drawing on page 4 and a photo of a lit monitor with the door down,
           which agree within 1 mm; their depth, the length of the knobs and the thickness of the door are ESTIMATED.
ESTIMATED  depth of the frame, where the top bends down, depth of the tub, colours of the rear,
           glass radius (13 in tube of its time: 570 mm).
Material keys: mon, bezel, gap, groove, seam, void, socket, black, steel, tin, plate, decal, screen, tube.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from commodore_live import named
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D = 350.0, 320.0, 387.0
RASTER = (282.0, 211.5)  # the border of a lit screen reaches the mask on all four sides
# share of the picture inside RASTER: the plain border falls behind the mask, the 80 x 25 text area stays whole
CROP = (0.795, 0.766)
GZ = 177.0  # middle of the glass
APEX, RADIUS = 27.0, 570.0
BEND, REARTOP = 312.0, 266.0  # the top turns down at y = BEND and meets the rear face at REARTOP
BASE = 21.0
FY = 46.0  # depth of the front moulding
CHIN = 49.0  # top of the strip under the picture
DOOR = (-53.8, 118.6)
HINGE = (2.6, BASE + 0.8)  # y, z
BACK = 29.0  # y of the panel behind the door
KNOBS = {-35.4: "tint", -13.4: "brightness", 8.8: "contrast", 31.1: "color", 53.4: "sharpness", 75.0: "volume"}
SWITCHES = {87.8: "rgb", 98.0: "green"}


def rx(px):
    """x and z of the guide's rear drawing in millimetres."""
    return (626.5 - px) / 1.877


def rz(py):
    return (1178 - py) / 1.877 + BASE


RGBI, LCA = (rx(567), rz(1133)), (rx(610), rz(1133))


def monitor(m, arts):
    p, glass = _front(m, arts)
    p += _chin(m, arts) + _body(m) + _rear(m, arts)
    # plinth: whole in front, two feet with a free channel between them at the rear
    base = geo.loft("base", [geo.xy(geo.rrect(w, d, 6, 3, 0, 188), z) for w, d, z in ((306, 330, 2), (312, 336, 3.4), (312, 336, BASE + 1))], m["mon"])
    geo.cut(base, [geo.box("c", (228, 400, 40), (0, 260, -20), None, 0)], m["mon"])
    base.data.materials.clear()
    base.data.materials.append(m["plinth"])
    (u0, v0, u1, v1), lay = arts["plinth"][0], pl.layer(base.data, "art").data
    for f in base.data.polygons:
        f.material_index = 0
        for li in f.loop_indices:
            z = base.data.vertices[base.data.loops[li].vertex_index].co.z
            lay[li].uv = ((u0 + u1) / 2, v0 + (v1 - v0) * (0.04 + 0.92 * min(1.0, z / BASE)))
    p.append(base)
    for s in (-1, 1):
        for y in (50, 326):
            p.append(geo.cylinder("foot", 9, 0, 3, "z", m["black"], (s * 128, y), 16))
    return p, glass


def _front(m, arts):
    z0, z1 = 50.0, H
    cz, h = (z0 + z1) / 2, z1 - z0

    def fl(w, hh, r, y, c=cz):
        return geo.xz(geo.rrect(w, hh, r, 4, 0, c), y)

    bz, bw, bh = 178.2, 333.0, 254.6  # the inner panel, set in the frame behind a dark line
    frame = [fl(bw, bh, 2.5, 9, bz), fl(bw, bh, 2.5, 1.0, bz), fl(bw + 1.6, bh + 1.6, 3, 0, bz)]
    frame += [fl(W - 2 * i, h - 2 * i, 5 - i * 0.6, a) for i, a in geo.edge_arc(2.2, 3)]
    frame += [fl(W, h, 5, FY), fl(W - 3, h - 3, 4, FY + 0.8)]
    p = [geo.loft("frame", frame, m["mon"], False, False)]
    p.append(geo.loft("seamline", [fl(W - 5, h - 5, 4, FY - 1), fl(W - 5, h - 5, 4, FY + 4)], m["gap"], False, False))
    p.append(geo.loft("gapline", [fl(bw + 1, bh + 1, 3, 6.5, bz), fl(bw - 4, bh - 4, 3, 6.5, bz)], m["gap"], False, False))
    face = (GZ, APEX, RADIUS)
    b = [(274, 206, 8, 26.0, GZ, 5.0), (276.5, 208.5, 8, 22.0, GZ, 4.6), (287.5, 214.0, 6, 3.2, 178.6, 0.6), (289, 215.4, 5, 2.2, 178.6, 0), (291, 217, 4, 1.7, 178.6, 0),
         (bw - 3.6, bh - 3.6, 2.6, 1.7, bz, 0), (bw - 2.2, bh - 2.2, 2.4, 2.4, bz, 0), (bw - 2.2, bh - 2.2, 2.4, 8, bz, 0)]  # fmt: skip
    rows = [cbm.bowed(w, hh, r, y, c, bow) for w, hh, r, y, c, bow in b]
    lip = [Vector((v.x, geo.tube_y(v.x, v.z, *face) + 1, v.z)) for v in rows[0]]  # the mask runs back to the glass
    bez = geo.loft("bezel", [lip, *rows], m["bezel"], False, False)
    geo.shade(bez, math.radians(26))
    p.append(bez)
    glass, edge = geo.crt_face(286, 217, RADIUS, APEX, GZ, RASTER, m["screen"], m["tube"])
    for lay in glass.data.uv_layers:
        for d in lay.data:
            d.uv = [0.5 + (q - 0.5) * c for q, c in zip(d.uv, CROP, strict=True)]
    p.append(edge)
    return p, glass


def _chin(m, arts):
    """Strip under the picture: badge, the door of the controls with the model name, mains button."""
    p, za, zb = [], BASE, CHIN
    side = [(FY, zb), (1.8, zb), (0.6, zb - 0.6), (0.6, za + 1.2), (1.8, za), (FY, za)]
    for a, b in ((-W / 2, -54.6), (141.4, W / 2)):
        p.append(geo.prism("chin", side, "x", a, b, m["mon"], 0.5, 2))
    gap = geo.box("chingap", (W - 3, FY - 5, zb - za + 0.6), (0, 4 + (FY - 5) / 2, za + 0.4), m["gap"], 0)
    p += [gap, *_door(m), *_controls(m, arts, gap)]
    btn = [(12, zb - 0.6), (1.4, zb - 0.6), (0.2, zb - 1.4), (0.2, za + 1.6), (1.2, za + 0.8), (12, za + 0.8)]
    p.append(geo.prism("button", btn, "x", 119.4, 140.6, m["mon"], 0.6, 2))
    p.append(geo.box("lampmon", (4.6, 1.2, 2.6), (130, -0.3, 40.6), m["ledmon"], 0.3, 1))
    p.append(mark(m, arts, "monpower", 2.4, (130, 0.12, 30.6)))
    p.append(cbm.plate(m, arts, "badgemon", 43.5, 9.3, (-144.8, 0.5, 31.8)))
    p.append(mark(m, arts, "model1902", 9.6, (91.5, 0.5, 34.0)))
    return p


def _door(m):
    """The door over the controls: a shallow tray that falls forward on its lower edge, with a cheek at each end."""
    za, zb, (a, b) = BASE, CHIN, DOOR
    skin = [(3.8, zb), (1.8, zb), (0.6, zb - 0.6), (0.6, za + 1.2), (1.8, za), (3.8, za), (3.8, za + 1.8), (2.6, za + 2.6), (2.6, zb - 2), (3.8, zb - 2)]
    out = [geo.prism("door", skin, "x", a, b, m["mon"], 0.4, 2)]
    y, z = HINGE
    r = 23.0
    fan = [(2.2, za + 2.4), (y + r * 0.96, za + 2.4), *((y + r * math.cos(t * math.pi / 16), z + r * math.sin(t * math.pi / 16)) for t in range(2, 8)), (2.2, z + r)]
    for x in (a + 2.4, b - 4.0):
        out.append(geo.prism("doorcheek", fan, "x", x, x + 1.6, m["mon"], 0.3, 1))
    return out


def _controls(m, arts, gap):
    """What the door hides: six knobs, two switches and their names, at the back of a bay cut into the strip."""
    a, b = DOOR
    lo, hi = BASE + 1.8, CHIN - 0.6
    geo.cut(gap, [geo.box("bay", (b - a - 1.6, BACK + 4, hi - lo), ((a + b) / 2, (BACK - 4) / 2, lo), None, 0)], m["mon"])
    p, z, up = [], 32.4, (0, 0, 1)
    for x, text in KNOBS.items():
        p.append(geo.cylinder("knobring", 4.4, BACK - 0.5, BACK + 1, "y", m["groove"], (x, z), 20))
        rim = [(3.2 * (1 - 0.07 * (i % 2)), math.tau * i / 28) for i in range(28)]
        p.append(geo.prism("knob", [(x + r * math.cos(t), z + r * math.sin(t)) for r, t in rim], "y", BACK - 14, BACK, m["black"], 0.4, 1))
        p.append(mark(m, arts, "c" + text, 2.2, (x, BACK - 0.07, z - 7.6), (1, 0, 0), up))
    for x, text in SWITCHES.items():
        p.append(geo.box("swrim", (7.6, 1.5, 11.2), (x, BACK, z - 5.6), m["groove"], 0))
        out = 12 if text == "rgb" else 9  # the computer's 80 columns: the RGB button stands out
        p.append(geo.box("swbtn", (6.4, out, 9.6), (x, BACK - out / 2, z - 4.8), m["black"], 0.8, 2))
        p.append(mark(m, arts, "c" + text, 2.2, (x, BACK - 0.07, z - 7.6), (1, 0, 0), up))
    return p


def controls(parts, at):
    """The lamp and the door of a placed monitor whose group is called "monitor"."""
    y, z = HINGE
    x = (DOOR[0] + DOOR[1]) / 2
    door = [*named(parts, "door", "doorcheek"), *[o for o in parts if o.name.split(".")[0] == "d_model1902"]]
    return {
        "lamp_monitor": {"of": "monitor", "parts": named(parts, "lampmon"), "at": (at[0] + 130, at[1] - 0.3, at[2] + 41.9), "on": "#ff3340"},
        "door_monitor": {"of": "monitor", "parts": door, "at": (at[0] + x, at[1] + y, at[2] + z),
                         "name": "Door over the picture controls", "open": {"axis": (1, 0, 0), "deg": 88, "time": 0.6}},
    }  # fmt: skip


def _body(m):
    """Shell behind the frame: level top, a slope down to the rear face, slots over both bends."""
    k, z0 = m["mon"], BASE
    rows = []
    for y, w, t in ((FY + 1.6, W - 3.4, H - 1.7), (BEND, W - 8, H - 3), (D - 16.8, W - 13, REARTOP + 3.0), (D - 15, W - 13.4, REARTOP)):
        rows.append([Vector((a, y, b)) for a, b in geo.rrect(w, t - z0 - 0.4, [4, 6, 6, 4], 4, 0, (t + z0 + 0.4) / 2)])
    zb = REARTOP
    for i, a in reversed(geo.edge_arc(3, 3)):
        rows.append([Vector((q, D - 15 + 3 - a, b)) for q, b in geo.rrect(W - 14 - 2 * i, zb - z0 - 1 - 2 * i, 5, 4, 0, (zb + z0 + 1) / 2)])
    body = geo.loft("shell", rows, k, False, True)  # open in front: the corners of the glass reach behind the frame
    # slots across the two bends
    top = [geo.box("v", (3.2, 40, 9), ((i - 17) * 7.0, BEND - 2, H - 9.5), None, 0) for i in range(35) if abs(i - 17) < 16]
    geo.cut(body, top, m["void"])
    low = [geo.box("v", (3.2, 14, 22), ((i - 20.5) * 7.0, D - 14.5, REARTOP - 9), None, 0) for i in range(42)]
    geo.cut(body, low, m["void"])
    for s in (-1, 1):  # flank slots that turn the rear corner
        geo.cut(body, [geo.box("v", (12, 24, 3.2), (s * (W / 2 - 6.5), D - 20, 116 + i * 7.1), None, 0) for i in range(13)], m["void"])
    geo.shade(body, math.radians(26))
    return [body]


def _rear(m, arts):
    p, y, left = [], D - 12.0, (-1, 0, 0)
    # tub over the neck of the tube
    zt, zb, w = rz(758), rz(1068), 143.0
    loops = [geo.xz(geo.rrect(w + a, zt - zb + a, 7, 4, 0, (zt + zb) / 2), yy) for a, yy in ((6, y - 1), (2, D - 2.4), (0, D - 0.9), (-3, D))]
    tub = geo.loft("tub", loops, m["mon"])
    geo.cut(tub, [geo.box("v", (3.2, 16, 20), ((i - 8.5) * 7.0, D - 2, zt - 21), None, 0) for i in range(18)], m["void"])
    for s in (-1, 1):
        geo.cut(tub, [geo.box("v", (12, 16, 3.2), (s * w / 2, D - 2, rz(1032) + i * 7.1), None, 0) for i in range(13)], m["void"])
    geo.shade(tub, math.radians(26))
    p.append(tub)
    # connector strip
    a, b, c, d = rx(906), rx(342), rz(1175) + 0.8, rz(1085)
    p.append(geo.loft("strip", [geo.xz(geo.rrect(b - a, d - c, 2.4, 3, (a + b) / 2, (c + d) / 2), y - 1), geo.xz(geo.rrect(b - a, d - c, 2.4, 3, (a + b) / 2, (c + d) / 2), y + 0.5), geo.xz(geo.rrect(b - a - 1.4, d - c - 1.4, 2, 3, (a + b) / 2, (c + d) / 2), y + 1.1)], m["mon"]))
    y += 1.1
    q = rx(393.5), rz(1132)  # the square at the left of the drawing: taken as the place of the mains lead
    p.append(geo.box("cordplate", (28, 0.8, 30), (q[0], y, q[1] - 15), m["mon"], 0.3, 1))
    p.append(geo.cylinder("cordhole", 6.0, y, y + 3.4, "y", m["black"], q, 18, 0.8))
    for px, s, core in ((462, "CVBS", "yellow"), (502, "AUDIO", "white")):
        p += cbm.rca(m, rx(px), rz(1132), y, 1, core, 6.4)
        p.append(mark(m, arts, "m" + s, 2.2, (rx(px), y + 0.06, rz(1158) - 0.4), left))
    for (x, z), n, s, dx in ((RGBI, 8, "1", 11.5), (LCA, 6, "2", -11.5)):
        p += cbm.din(m, (x, y + 0.5, z), "y", n, 8.2, 22)
        p.append(mark(m, arts, "m" + s, 4.6, (x + dx, y + 0.06, z - 10.5), left))
    for px in (434.5, 708.5):
        p.append(geo.box("swhole", (8.2, 0.4, 12.4), (rx(px), y, rz(1145) - 6.2), m["void"], 0))
        p.append(geo.box("swkey", (5.8, 3.2, 9.4), (rx(px), y + 1, rz(1145) - 4.7), m["black"], 0.4, 1))
    p.append(mark(m, arts, "mVCR", 2.2, (rx(708.5), y + 0.06, rz(1128)), left))
    for px, s in ((749, "V-HEIGHT"), (789, "V-CENTRE"), (829, "H-CENTRE"), (869, "H-WIDTH")):
        at = (rx(px), rz(1133))
        p.append(geo.cylinder("trim", 4.9, y - 0.5, y + 1.4, "y", m["socket"], at, 16))
        o = geo.box("trims", (8.2, 0.12, 1.4), (0, 0, -0.7), m["void"], 0)
        p.append(geo.move(o, (at[0], y + 1.42, at[1]), (0, 40, 0)))
        p.append(mark(m, arts, "m" + s, 2.0, (at[0], y + 0.06, rz(1158) - 0.4), left))
    for s in (-1, 1):
        for z in (90, 236):
            p.append(geo.cylinder("screw", 3.6, D - 13, D - 11.4, "y", m["steel"], (s * 140, z), 10))
    return p


CORD = (rx(393.5), D - 9.0, rz(1132))


def far(m):
    k = m["mon"]
    b = [(274, 206, APEX, GZ, 5.0), (289, 216, 1.7, 178.6, 0), (350, 270, 0, 185, 0), (350, 270, FY, 185, 0)]
    rows = [cbm.bowed(w, h, 6, y, c, bow, 4, 1) for w, h, y, c, bow in b]
    rows[0] = [Vector((v.x, geo.tube_y(v.x, v.z, GZ, APEX, RADIUS) + 1, v.z)) for v in rows[0]]
    out = [geo.loft("f", rows, k, False, False)]
    # the corners of the glass reach 53 mm back: the body stays open in front of that
    out.append(geo.loft("f", [cbm.bowed(W - 6, H - 1 - BASE, 1, y, (H - 1 + BASE) / 2, 0, 1, 1) for y in (FY - 1, 60)], k, False, False))
    side = [(60, BASE), (60, H - 1), (BEND, H - 3), (D - 13, REARTOP), (D - 13, BASE)]
    out.append(geo.prism("f", side, "x", -W / 2 + 3, W / 2 - 3, k))
    out.append(geo.box("f", (W, FY, 28), (0, FY / 2 + 0.5, BASE), k, 0))
    out.append(geo.box("f", (312, 40, BASE), (0, 40, 0), k, 0))
    out += [geo.box("f", (42, 296, BASE), (x * 135, 208, 0), k, 0) for x in (-1, 1)]
    out.append(geo.box("f", (143, 13, 165), (0, D - 6.5, 80), k, 0))
    return out
