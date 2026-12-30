"""Keyboard, mouse and leads of the Onyx, as a unit beside the machine, so that the closed and the open rack stay as they are.
SGI's granite Onyx keyboard 041-0136-001 and mechanical mouse 041-0141-001 (sources.md). Mains cords are left out.

Frame: that of the rack (origin on the floor under its middle, front -Y, millimetres). The places of table and monitor are
read from onyx/spec.json, the sockets from the rack's own rear panel and from the monitor.
"""

import json
import math
import os

import commodore as cbm
import geo
import keyboard as kb
import pipeline as pl
import ports
from parts import mark, wide
from sgi_art import TOPCUT

from machines import paint, place
from machines.mon_sgi21 import model as mon_sgi21
from machines.onyx import art as onyx_art, rear as onyx_rear
from machines.set_onyx import art as set_onyx_art
from machines.table_onyx import model as table_onyx
from machines.deskproen.kit import cord

HERE = os.path.dirname(os.path.abspath(__file__))
KW, KF, KR = 470.0, -94.5, 101.5  # keyboard: width at the top, front and rear edge
TILT, YC, ZC = 6.0, 20.0, 30.2  # slope of its top; upper edge of the main key block and the height there
SOCKETS = (205.0, 19.0)  # its two sockets, left and right on the rear edge: x, height
OX = -216.0  # left edge of the key block
MW, ML = 66.0, 104.0
LEAD = -4.0  # the mouse's lead leaves a little left of the middle
# middle of keyboard and mouse on the table: x and y from the table's middle and front edge
KEYS_AT, MOUSE_AT = (-25.0, 121.5), (285.0, 85.0)


def art(a):
    return set_onyx_art.artwork(a)


def materials(a):
    return {
        "gran": pl.material("granite", "#aab0b2", 0.56, speck=f"{a}/speck_gran.png", grain=a),
        "key": pl.material("key", "#dcdad0", 0.5, tex=f"{a}/set_onyx_keys.png"),
        "keymod": pl.material("keymod", "#848c90", 0.5, tex=f"{a}/set_onyx_keys.png"),
        "dark": pl.material("dark", "#1a1b1d", 0.6),
        "seam": pl.material("seam", "#5d5d59", 0.6),
        "steel": pl.material("steel", "#c4c4be", 0.3, 0.6),
        "cable": pl.material("cable", "#a1a3a5", 0.5),
        "video": pl.material("video", "#a3a29b", 0.5),
        "well": pl.material("well", "#8f9698", 0.6),
        "kpanel": pl.material("kpanel", "#858e93", 0.5),
        "led": pl.material("led", "#1a3f39", 0.35),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/set_onyx_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/set_onyx_print.png"),
    }


def units():
    """Places (mm) of table and monitor, from the "with" list of onyx/spec.json."""
    with open(f"{HERE}/../onyx/spec.json") as f:
        at = {w["model"]: w for w in json.load(f)["with"]}
    out = []
    for n in ("table_onyx", "mon_sgi21"):
        x, y, z = at[n]["pos"]
        assert not at[n]["rotY"], "the leads are laid for units that face straight forward"
        out.append(geo.Vector((x * 1000, -z * 1000, y * 1000)))
    return out


# --- keyboard ----------------------------------------------------------------


def top(y):
    return ZC + (y - YC) * math.tan(math.radians(TILT))


def cluster(k):
    """Which opening of the case a key stands in."""
    u = (k.x - OX + k.w / 2) / kb.U
    block = 0 if u < 15.2 else 1 if u < 18.6 else 2
    if k.y < 0:
        return (block, "f", 0 if u < 1.5 else 1 if u < 6.2 else 2 if u < 10.7 else 3)
    if block == 1:
        return (block, 0 if k.y < 2 * kb.U else 1 if k.y < 4 * kb.U else 2)
    if block == 0 and k.y > 3.5 * kb.U:
        return (block, "space") if 2.4 < u < 12.6 else (block, "ctrl", u > 8)
    return (block,)


def flank(prof, s):
    """Side of the case: it widens downwards, as the photo shows at the front corners."""
    return [(s * (KW / 2 + 0.3 * max(0.0, top(y) - z)), y, z) for y, z in prof]


def keyboard(m, arts):
    keys = set_onyx_art.keys()
    kb.assign(keys, arts["keys"])
    for k in keys:
        k.x += OX
    f, r = KF, KR
    prof = [(f + 7, 2), (f + 3, 7.5), (f + 1.2, 8.5), (f, 11), (f + 0.3, top(f) - 6), (f + 1.9, top(f) - 2.6), (f + 4.6, top(f + 5) - 0.7), (f + 9, top(f + 9))]
    prof += [(r - 5, top(r - 5)), (r - 1.3, top(r) - 1.4), (r, top(r) - 5), (r - 1, 2)]
    body = geo.loft("kb_case", [flank(prof, s) for s in (-1, 1)], m["gran"])
    geo.bevel(body, 2.0, 3, 38)
    wells = {}
    for k in keys:
        wells.setdefault(cluster(k), []).append(k)
    for g in wells.values():
        geo.cut(body, [kb.tilt_onto(kb.well(g, -10, 20, 0.7), TILT, YC, ZC)], m["well"])
    capo = kb.caps("caps", keys, {"a": m["key"], "m": m["keymod"]}, arts["keys"]["white"], TOPCUT, 9.6, 0.9, fine=True, seg=1, plain=True)
    geo.move(capo, (0, 0, -3.0))
    parts = [body, kb.tilt_onto(capo, TILT, YC, ZC)]
    axes = (1, 0, 0), (0, math.cos(math.radians(TILT)), math.sin(math.radians(TILT)))
    parts += [front_legend(m, arts, k) for k in keys if k.front]
    # x and y below are the photo's, from the upper left corner of the ` key
    parts.append(mark(m, arts, "cube", 16.8, (OX + 11.7, YC + 61.2, top(YC + 61.2) + 0.12), *axes))
    parts.append(wide(m, arts, "sgw", 57.5, (OX + 51.5, YC + 59.4, top(YC + 59.4) + 0.12), *axes))
    px, py = OX + 391.8, 25.6  # lamp panel, set a little into the case
    geo.cut(body, [kb.tilt_onto(geo.prism("s", geo.rrect(75.6, 19.8, 1.4, 3, px, py), "z", -0.8, 4, None), TILT, YC, ZC)], m["gran"])
    parts.append(kb.tilt_onto(geo.prism("kb_panel", geo.rrect(75.0, 19.2, 1.2, 3, px, py), "z", -1.3, -0.45, m["kpanel"]), TILT, YC, ZC))
    for x, s in zip((359.0, 384.9, 409.7), set_onyx_art.LAMPS, strict=True):
        q = YC + py + 3.0
        parts.append(mark(m, arts, s, 9.0, (OX + x + 6.0, q, top(q) - 0.33), *axes))
        parts.append(kb.tilt_onto(geo.box("kb_led", (4.6, 1.5, 0.6), (OX + x, py - 5.6, -0.75), m["led"], 0.1, 1), TILT, YC, ZC))
    parts.append(geo.box("kb_foot", (KW - 40, 8, 3), (0, f + 16, -0.3), m["dark"], 0.6, 1))
    parts.append(geo.box("kb_foot", (KW - 40, 8, 3), (0, r - 14, -0.3), m["dark"], 0.6, 1))
    for s in (-1, 1):  # dark recesses round the two sockets
        parts.append(ports.plate("kb_socket", geo.rrect(17, 15, 2.0, 2), s * SOCKETS[0], SOCKETS[1], r + 0.12, m["dark"]))
    return parts


def front_legend(m, arts, k):
    """Print on the sloping front of a cap. The slope runs between the first and the third ring of kb.caps: 9.6 mm high, set back
    0.9, sculpture of the top row 1.0 mm and 6 degrees."""
    half = (k.h - TOPCUT[1] + 1.0) / 2
    y0, y1 = -(k.h - 0.9) / 2, 0.9 - half
    z1 = 9.6 + 1.0 - 0.9 - half * math.tan(math.radians(6))
    d = geo.Vector((0, y1 - y0, z1)).normalized()
    at = geo.Vector((k.x + k.w / 2, -(k.y + k.h / 2) + y0, -3.0)) + geo.Vector((0, y1 - y0, z1)) * 0.72 + geo.Vector((0, -d.z, d.y)) * 0.12
    return kb.tilt_onto(mark(m, arts, k.front, 3.1, at, (1, 0, 0), d), TILT, YC, ZC)


# --- mouse -------------------------------------------------------------------


def outline(w, ln, n=1):
    """Closed outline: blunt, slightly bowed front with round corners, nearly straight sides, round heel. n = 2 for few points."""
    p = [(x, 52.0 - 1.6 * (x / 18.0) ** 2) for x in (0, 6, 12, 17.5)]
    p += [(18.5 + 12.0 * math.sin(a), 38.6 + 11.6 * math.cos(a)) for a in (0.2, 0.47, 0.74, 1.01, 1.28, 1.52)]
    p += [(33.0 - 2.4 * max(0.0, (y + 6) / 44) ** 2, y) for y in (28, 17, 6, -6, -17)]
    p += [(33.0 * math.cos(a) ** 0.82, -20 - 32.0 * math.sin(a) ** 0.92) for a in (0.2, 0.42, 0.64, 0.86, 1.08, 1.3, 1.45)]
    p = [*p[::n], (0.0, -52.0)]
    return [(x * w / MW, y * ln / ML) for x, y in p + [(-x, y) for x, y in p[-2:0:-1]]]


def seam(x, y):
    """Height of the joint between shell and base: low at the lead, highest behind the middle, a little lower at the heel (S)."""
    return 25.0 - (13.0 * ((y + 14) / 66) ** 2 if y > -14 else 6.0 * ((y + 14) / 38) ** 2)


def crown(x, y):
    z = 36.0 - (16.5 * ((y + 12) / 64) ** 2 if y > -12 else 8.0 * ((y + 12) / 40) ** 2)
    return z - 0.0042 * x * x


def mouse(m):
    def ring(inset, z):
        return geo.xy(outline(MW - 2 * inset, ML - 2 * inset), z)

    def level(d):
        return lambda x, y: seam(x, y) + d

    rings = [ring(3.0, 0.6), ring(1.0, 2.4), ring(0.6, 5.0), ring(0.0, level(0)), ring(0.7, level(0.1)), ring(0.7, level(0.6)), ring(0.1, level(0.7))]
    for i in range(1, 11):
        a = math.pi / 2 * i / 10.6
        c, k = math.cos(a) ** 0.60, math.sin(a) ** 0.70
        rings.append(geo.xy(outline(MW * c, ML * c), lambda x, y, k=k: seam(x, y) + 0.7 + (crown(x, y) - seam(x, y) - 0.7) * k))
    body = geo.loft("mouse_body", rings, m["gran"])  # one closed skin: two would shade each other in the bake
    cbm.paint(body, m["seam"], lambda f: f.center.z > 9 and abs(f.center.z - seam(f.center.x, f.center.y) - 0.35) < 0.2)
    line = [(x, 20.2 - 1.8 * (x / 33) ** 2) for x in (-40, -24, -12, 0, 12, 24, 40)]
    g = 0.42
    cuts = [geo.prism("s", line + [(x, y + g) for x, y in line[::-1]], "z", 21.9, 50, None)]
    cuts += [geo.prism("s", [(x - g / 2, 20.4), (x + g / 2, 20.4), (x * 0.96 + g / 2, 60), (x * 0.96 - g / 2, 60)], "z", 14.0, 50, None) for x in (-11.0, 11.0)]
    for c in cuts:
        geo.cut(body, [c], m["seam"])
    for s in (-1, 1):  # finger dimples in the outer buttons, square to the surface there
        body.data.update()
        hit, at, up, _ = body.ray_cast(geo.Vector((s * 20.0, 39.0, 80)), geo.Vector((0, 0, -1)))
        assert hit
        r = 17.0
        rings = [[(r * math.sin(b) * math.cos(a), r * math.sin(b) * math.sin(a), r - 1.3 - r * math.cos(b)) for a in [2 * math.pi * i / 20 for i in range(20)]] for b in (0.05, 0.14, 0.23, 0.32, 0.45, 0.62)]
        ball = geo.loft("s", rings, None)
        ball.data.transform(geo.Vector((0, 0, 1)).rotation_difference(up).to_matrix().to_4x4())
        geo.cut(body, [geo.move(ball, at)], m["gran"])
    geo.shade(body, math.radians(32))
    y = ML / 2
    neck = ports.grip("mouse_neck", [(8.4, 7.4, 3.4, y - 6), (7.4, 7.0, 3.4, y - 0.8)], m["cable"], LEAD, 8.6)
    return [body, neck, sleeve(m["cable"], LEAD, 8.6, 7.0, y - 1, y + 9, 3, 5.0)]


# --- leads -------------------------------------------------------------------


def sockets():
    """Keyboard socket on the main I/O panel and the upper 13W3 on the graphics panel of the rack: x, face y, z."""
    from machines.onyx.model import AT

    face = onyx_rear.Y - 4 + 1.6 + AT[1]
    r = onyx_art.IR
    z = onyx_rear.Z(1013) + 64 - r["rows"][0]
    return (onyx_rear.X(556), face, onyx_rear.Z(1082)), (onyx_rear.X(107) - r["w3"], face, z)


def sleeve(mat, x, z, d, y0, y1, ribs, d1):
    """Round ribbed strain relief; that of ports.py has too few sides to look round at this size."""
    ob = ports.turned("sleeve", [(ports.circle(w / 2, 14), y) for w, _, _, y in ports.relief(d, y0, y1, ribs, d1)], mat, x, z, True, True)
    geo.shade(ob, math.radians(38))
    return ob


def dinplug(m, x, z, y):
    """ports.minidin_plug with a round relief. The cord leaves at y + 28."""
    s = [(10.5, 10.5, 5.2, y), (10.5, 10.5, 5.2, y + 3.4), (12.6, 11.4, 2.6, y + 4), (12.6, 11.4, 2.6, y + 18), (9.6, 9.0, 3, y + 19.6)]
    tip = ports.turned("mdtip", [(ports.circle(4.6, 14), y - 1.0), (ports.circle(4.6, 14), y + 0.4)], m["steel"], x, z)
    return [ports.grip("mdplug", s, m["cable"], x, z), tip, sleeve(m["cable"], x, z, 7.8, y + 19.4, y + 28, 2, 6.0)]


def w3plug(m, x, z, y):
    """13W3 plug; a steel shaft joins each thumbscrew to the standoff of the socket. The cord leaves at y + 40."""
    out = []
    for p in ports.dsub_plug(m, x, z, y, 42, 15.5, 24, "video", 47.04, 9.0, 3.6, 12):
        if p.name.startswith("drelief"):
            geo.bpy.data.objects.remove(p)
        else:
            out.append(p)
    out.append(sleeve(m["video"], x, z, 13.0, y + 23.5, y + 40, 3, 10.0))
    for s in (-1, 1):
        out.append(ports.turned("shaft", [(ports.circle(1.5, 10), q) for q in (y + 4, y + 24)], m["steel"], x + s * 23.52, z, True))
    return out


def leads(m, kb_at, mouse_at, mon_at, h, edge):
    """h and edge: height and rear edge of the table. All leads stay within the rack's own depth, 610 mm behind its middle."""
    (kx, ky, kz), (vx, vy, vz) = sockets()
    out = []

    def lead(pts, rad, n=8, step=18, c=m["cable"]):
        pers = [max(3, min(7, round((geo.Vector(b) - geo.Vector(a)).length / step))) for a, b in zip(pts, pts[1:], strict=False)]
        ob = cord("lead", pts, rad, c, n, pers)
        for v in ob.data.vertices:  # the curve dips a little where it meets the floor
            v.co.z = max(v.co.z, 0.1)
        out.append(ob)

    # keyboard: left socket, past the monitor's foot, over the table's rear edge, along the floor, in under the rear door
    x, y, z = kb_at + geo.Vector((-SOCKETS[0], KR, SOCKETS[1]))
    out.extend(dinplug(m, x, z, y + 0.4))
    out.extend(dinplug(m, kx, kz, ky + 0.9))
    t, tail = h + 2.4, ky + 28.9
    lead([(x, y + 27, z), (x - 1, y + 46, z - 7), (x - 8, y + 74, t), (x - 22, y + 150, t), (x - 26, edge - 150, t), (x - 24, edge - 20, t), (x - 23, edge + 1, h + 1.8),
          (x - 22, edge + 10, h - 14), (x - 24, edge + 14, h - 90), (x - 30, edge + 24, 330), (x - 36, edge + 42, 130), (x - 46, edge + 62, 44), (x - 66, edge + 88, 10), (x - 98, edge + 118, 2.4), (610, 332, 2.4), (540, 340, 2.4),
          (468, 380, 2.4), (420, 452, 2.4), (386, 524, 2.4), (356, 562, 2.4), (310, 577, 2.4), (220, 579, 2.4), (60, 578, 2.4), (-6, 578, 8), (-36, 576, 44), (-48, 566, 92),
          (kx - 1, 556, 190), (kx + 2, 556, 420), (kx, 563, 560), (kx, tail + 21, kz - 34), (kx, tail + 15, kz - 8), (kx, tail - 1, kz)], 2.3)  # fmt: skip
    # mouse: a loop beside the monitor, then the keyboard's right socket
    x, y, z = kb_at + geo.Vector((SOCKETS[0], KR, SOCKETS[1]))
    out.extend(dinplug(m, x, z, y + 0.4))
    a, b, t = mouse_at.x + LEAD, mouse_at.y + ML / 2, h + 2.0
    lead([(a, b + 8, h + 8.6), (a, b + 24, h + 5), (a + 2, b + 48, t), (a + 12, b + 100, t), (a + 44, b + 156, t), (a + 98, b + 172, t), (a + 124, b + 128, t), (a + 92, b + 92, t),
          (a + 38, b + 92, t + 2), (a + 6, b + 98, t + 4.0), (a - 30, b + 100, t), (x + 62, y + 96, t), (x + 26, y + 84, t + 1), (x + 5, y + 58, t + 8), (x, y + 38, z - 1.5), (x, y + 27, z)], 1.9, 8, 6)  # fmt: skip
    # monitor: 13W3 plugs at both ends
    x, y, z = mon_at + geo.Vector((mon_sgi21.VIDEO[0], mon_sgi21.PLUG_Y, mon_sgi21.VIDEO[1]))
    for px, py, pz in ((x, y, z), (vx, vy, vz)):
        out.extend(w3plug(m, px, pz, py))
    r, tail = 4.4, vy + 40
    lead([(x, y + 39, z), (x, y + 54, z - 3), (x, y + 70, z - 22), (x - 1, y + 74, z - 62), (x - 3, y + 72, h - 20), (x - 6, y + 76, 460), (x - 14, y + 88, 180), (x - 26, y + 112, 62), (x - 48, y + 142, 16),
          (x - 90, y + 176, r), (820, 372, r), (720, 420, r), (610, 430, r), (510, 446, r), (440, 500, r), (392, 560, r), (350, 588, r), (300, 594, r), (180, 594, r), (90, 592, r), (48, 588, 16), (28, 582, 52), (20, 572, 96),
          (vx, 560, 170), (vx - 2, 556, 380), (vx, 566, 600), (vx, tail + 23, vz - 52), (vx, tail + 19, vz - 14), (vx, tail + 11, vz - 2.5), (vx, tail - 1, vz)], r, 10, c=m["video"])  # fmt: skip
    return out


def build(a, arts):
    m = materials(a)
    tab, mon = units()
    h, front, edge = table_onyx.H, tab.y - table_onyx.D / 2, tab.y + table_onyx.D / 2
    kb_at = geo.Vector((tab.x + KEYS_AT[0], front + KEYS_AT[1], h))
    mouse_at = geo.Vector((tab.x + MOUSE_AT[0], front + MOUSE_AT[1], h))
    keys, pointer = place(keyboard(m, arts), kb_at), place(mouse(m), mouse_at)
    cords = leads(m, kb_at, mouse_at, mon, h, edge)
    for group in (keys, pointer, cords):
        cbm.swatch(group, arts["patch"], m["print"])
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table_onyx.W, table_onyx.D, table_onyx.TOP), (tab.x, tab.y, h - table_onyx.TOP - 0.7), m["gran"], 0, 1)
    return {
        "groups": {"keyboard": keys, "mouse": pointer, "cables": cords},
        "ground": paint(m["gran"]), "noao": ("cables",), "far": lambda: far(m, kb_at, mouse_at),
        "far_size": 2048, "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("key", "keymod")},
    }  # fmt: skip


def far(m, kb_at, mouse_at):
    """Case, one block for each group of keys, the mouse."""
    mon_sgi21.ground_of_specks()
    prof = [(KF + 4, 2), (KF, 10), (KF, top(KF) - 3), (KF + 5, top(KF + 5)), (KR, top(KR)), (KR, 2)]
    board = [geo.loft("far_kb", [flank(prof, s) for s in (-1, 1)], m["gran"])]
    wells = {}
    for k in set_onyx_art.keys():
        k.x += OX
        wells.setdefault(cluster(k), []).append(k)
    for g in wells.values():
        x0, x1 = min(k.x for k in g) + 1, max(k.x + k.w for k in g) - 1
        y0, y1 = -max(k.y + k.h for k in g) + 1, -min(k.y for k in g) - 1
        lo, hi = [[(x0 + d, y0 + d, z), (x1 - d, y0 + d, z), (x1 - d, y1 - d / 2, z), (x0 + d, y1 - d / 2, z)] for d, z in ((0, -1), (2, 6.6))]
        board.append(kb.tilt_onto(geo.hull("far_keys", lo, hi, m["key"]), TILT, YC, ZC))
    rings = [geo.xy(outline(MW - 4, ML - 4, 2), 0.6), geo.xy(outline(MW, ML, 2), seam)]
    for i in range(1, 4):
        a = math.pi / 2 * i / 3.4
        c, q = math.cos(a) ** 0.6, math.sin(a) ** 0.7
        rings.append(geo.xy(outline(MW * c, ML * c, 2), lambda x, y, q=q: seam(x, y) + (crown(x, y) - seam(x, y)) * q))
    return place(board, kb_at) + place([geo.loft("far_mouse", rings, m["gran"], False, True)], mouse_at)
