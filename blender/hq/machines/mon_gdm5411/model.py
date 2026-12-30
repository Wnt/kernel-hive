"""SGI GDM-5411, the 21-inch flat-faced colour display (Sony, 061-0043-001) beside the Fuel.

Sizes: the figures of Sony's service manual, and the cameras of three photos solved at once with the case (sources.md); the rear from
a fourth photo and the manual's rear figure. Head frame: x 0 in the middle, y 0 the front, z 0 the desk. The solved case came out 0.9 % larger than
the maker's figures, so `SCALE` brings x and z back. `build` centres the foot.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from geo import Vector

from machines.mon_gdm5411 import art as print_art
from machines import paint, place
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather
from machines.mon_14v.model import slats

SCALE = 0.9915
ABOUT = {"lamp_monitor": {"on": "#63e04c", "amber": "#ffa31a"}}
VIEW = (403.8, 302.2)  # visible glass, from the maker
PICTURE = (388.0, 291.0)  # standard image, from the maker
OPEN = (209.4, 125.9, 440.1)  # opening of the bezel: half width, lower and upper edge
CZ = (OPEN[1] + OPEN[2]) / 2
W, Z0, Z1 = 249.5, 73.4, 491.0  # front: half width, lower and upper edge
SEAM = 103.0
RIBS, RY0, RY1 = 19, 118.0, 270.0
WALL, HALF = 431.5, 184.0  # rear wall of the housing
END, PX, PZ0, PZ1 = 478.0, 128.0, 144.6, 340.0  # raised panel on it
STRIP = 146.5
FOOT_Y = 158.0


def sect(x, z0, z1, r, y, seg=4):
    return [Vector((p, y, q)) for p, q in geo.rrect(2 * x, z1 - z0, r, seg, 0, (z0 + z1) / 2)]


def front(m):
    k = m["mon"]
    ox, oz0, oz1 = OPEN
    loops = [sect(ox, oz0, oz1, 2.5, 4), sect(ox, oz0, oz1, 2.5, 0.8), sect(ox + 0.25, oz0 - 0.25, oz1 + 0.25, 2.7, 0.2), sect(ox + 0.9, oz0 - 0.9, oz1 + 0.9, 3.2, 0)]
    loops += [sect(W - i, Z0 + i, Z1 - i, 5 - i, a) for i, a in geo.edge_arc(2.2, 3)]
    loops += [sect(249.3, 57.8, 498.5, 8, SEAM - 0.4), sect(248.8, 58.3, 498, 7.6, SEAM), sect(246, 61, 495.2, 6, SEAM)]
    shell = geo.loft("front", loops, k, False, False)
    geo.shade(shell, math.radians(28))
    gx, gz = VIEW[0] / 2 / SCALE, VIEW[1] / 2 / SCALE
    frame = geo.loft("frame", [sect(ox, oz0, oz1, 2.5, 3.8), sect(ox - 0.6, oz0 + 0.6, oz1 - 0.6, 2.4, 4.4), sect(gx, CZ - gz, CZ + gz, 2.5, 9.0), sect(gx, CZ - gz, CZ + gz, 2.5, 13)], m["black"], False, False)
    geo.shade(frame, math.radians(28))
    seam = geo.loft("seam", [sect(246.4, 60.6, 495.6, 6, SEAM - 0.6), sect(246.4, 60.6, 495.6, 6, SEAM + 1.74), sect(250.7, 60.6, 498.4, 8, SEAM + 1.74)], m["void"], False, False)
    return [shell, frame, seam]


def step(i):
    """Size of the stepped slope after `i` of its steps."""
    t = i / RIBS
    return 249.6 + (HALF - 249.6) * t, 62.0 + (86.2 - 62.0) * t, 497.0 + (421.8 - 497.0) * t, 8 + 4 * t


def housing(m):
    k = m["mon"]
    y0 = SEAM + 1.8
    loops = [sect(246, 61, 495.2, 6, y0), sect(251, 60.3, 498.7, 8, y0), sect(251, 60.8, 498, 8, RY0 - 0.6), sect(250.4, 61.4, 497.4, 8, RY0)]
    pitch = (RY1 - RY0) / RIBS
    for i in range(1, RIBS + 1):
        x, a, b, r = step(i)
        y = RY0 + pitch * (i - 1)
        if i == RIBS:
            loops.append(sect(x, a, b, r, y))
            break
        loops += [sect(x, a, b, r, y), sect(x, a, b, r, y + pitch - 0.7), sect(x - 0.7, a + 0.5, b - 0.7, r, y + pitch)]
    loops += [sect(HALF, 101.6, 416.4, 12, WALL - 2.2), sect(HALF - 0.6, 102.2, 415.8, 11.4, WALL - 0.7), sect(HALF - 2.0, 103.6, 414.4, 10, WALL)]
    ob = geo.loft("housing", loops, k, False, True)
    # side grilles: a hollow each; the bars and the thin bridges stand in it
    for s in (-1, 1):
        geo.cut(ob, [geo.hull("s", [(s * p, y, z0) for p, y, z0 in ((HALF - 4, 276.8, 108.5), (HALF + 4, 276.8, 108.5), (HALF + 4, 426.3, 114.5), (HALF - 4, 426.3, 114.5))],
                             [(s * p, y, z1) for p, y, z1 in ((HALF - 4, 276.8, 256.5), (HALF + 4, 276.8, 256.5), (HALF + 4, 426.3, 256.5), (HALF - 4, 426.3, 256.5))], None)], m["void"])  # fmt: skip
    geo.cut(ob, [geo.box("s", (268, 20, 48.4), (-9, WALL, 95), None, 0)])  # the wall is set back under the raised panel
    geo.cut(ob, [geo.box("s", (22, 26, 29), (143, WALL, 144.5), None, 0)], m["void"])  # opening for the power inlet
    geo.shade(ob, math.radians(30))
    bars, thin = [], []
    for s in (-1, 1):
        for i in range(16):
            y = 279.05 + 9.06 * (i + 0.5)
            bars.append(((s * (HALF - 0.05), y, 108.6 + 0.04 * (y - 276.8)), (s * (HALF - 0.05), y, 256.4), 4.7, 3.9, s))
        for j in range(1, 10):
            z = 111.5 + 14.5 * j
            thin.append(((s * (HALF - 1.5), 276.6, z), (s * (HALF - 1.5), 426.5, z), 1.2, 2.2, s))
    out = [ob]
    for s in (-1, 1):
        out.append(slats("sidebars", [q[:4] for q in bars if q[4] == s], k, (-s, 0, 0), (0, 1, 0)))
        out.append(slats("bridges", [q[:4] for q in thin if q[4] == s], k, (-s, 0, 0), (0, 0, 1)))
    return out


def panel(m, arts):
    """The raised panel of the rear: slots over its upper edge, notches in the lower one, the label in its recess."""
    k = m["mon"]

    def lp(d, y):
        return sect(PX - d, PZ0 + d, PZ1 - d, 9 - d, y, 8)

    ob = geo.loft("panel", [lp(0, WALL - 12), lp(0, END - 1.6), lp(0.5, END - 0.5), lp(1.6, END)], k)
    geo.cut(ob, [geo.box("s", (3.5, 60, 20), (-(120.05 - 9.87 * i), END - 14.5, 329.3), None, 0) for i in range(25)], m["dark"])
    geo.cut(ob, [geo.box("s", (3.9, 24, 14.3), (-(119.1 - 10.23 * i), END, 140), None, 0) for i in range(24)], m["dark"])
    geo.cut(ob, [geo.box("s", (183, 3.0, 116.3), (-1.8, END, 191.1), None, 0)])
    geo.shade(ob, math.radians(30))
    out = [ob, cbm.plate(m, arts, "label", 180.4, 78.2, (-1.45, END - 1.42, 267.4), (-1, 0, 0))]
    rect, asp = arts["moulded"]
    out.append(geo.decal("d_moulded", 170.7, 170.7 / asp, (-2.83, END - 1.4, 207.9), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out


def sign(m, arts, name, w, x, z, y, back=False):
    rect, asp = arts[name]
    return geo.decal("d_" + name, w, w / asp, (x, y, z), (-1 if back else 1, 0, 0), (0, 0, 1), m["decal"], rect)


def inputs(m, arts):
    """Power inlet beside the panel, lying on its side, and the two HD15 sockets under it."""
    x, z = 143.0, 159.0
    hole = ports.iec_outline(24.2, 17.0, 5.2, 1.4)
    shell = geo.box("inlet", (31, 9, 24), (0, WALL - 3.6, -12), m["black"], 1.0, 2)
    geo.cut(shell, [geo.prism("c", hole, "y", WALL - 14, WALL + 12, None)], m["black"])
    well = geo.loft("inletwell", [geo.xz(hole, WALL + 0.4), geo.xz(hole, WALL - 12)], m["void"], False, True)
    out = [shell, well, *ports.blades(m, 0, 0, WALL + 0.4)]
    for ob in out:  # the earth pin to the viewer's left
        for v in ob.data.vertices:
            v.co = Vector((x - v.co.z, v.co.y, z + v.co.x))
    out.append(sign(m, arts, "acin", 11.5, x, z + 19.5, WALL + 0.1, True))
    for i, sx in enumerate((68.0, 0.0)):
        y = 455.0
        out.append(geo.box("hdplate", (31, 12.5, 1.0), (sx, y, PZ0 - 0.9), m["steel"], 0.3, 1))
        d = [(-8.6, -4.1), (8.6, -4.1), (7.2, 4.1), (-7.2, 4.1)]
        shell = geo.loft("hdshell", [[Vector((sx + p * q, y + r * q, h)) for p, r in d] for q, h in ((1, PZ0 - 0.8), (1, PZ0 - 6.4), (0.93, PZ0 - 6.4), (0.93, PZ0 - 4.6))], m["steel"], False, False)
        out.append(shell)
        out.append(geo.decal("p_hd", 15.6, 7.2, (sx, y, PZ0 - 5.4), (1, 0, 0), (0, 1, 0), m["plate"], arts["hd15face"][0]))
        out[-1].data.flip_normals()
        for s in (-1, 1):
            out.append(geo.cylinder("hdnut", 2.6, PZ0 - 5.8, PZ0 - 0.8, "z", m["steel"], (sx + s * 12.5, y), 6))
        wall = WALL - 9.9
        out += [sign(m, arts, "hd15", 9.5, sx, 134.5, wall, True), sign(m, arts, "input", 6.7, sx + 1.2, 129, wall, True), sign(m, arts, f"n{i + 1}", 1.3, sx - 4.4, 128.8, wall, True)]
    return out


def strip(m, arts):
    """The control strip under the front; its right end is the power key."""
    k, y = m["mon"], 1.2
    a = [math.radians(90 * i / 5) for i in range(6)]
    side = [(y, 75), *[(y + 4 - 4 * math.cos(t), 56 - 4 * math.sin(t)) for t in a], (17, 52), (17, 75)]
    body = geo.prism("strip", side, "x", -STRIP, 110.7, k, 0.6, 2)
    key = geo.prism("powerkey", side, "x", 111.3, STRIP, k, 0.6, 2)
    out = [body, key, geo.box("keygap", (3, 12, 18), (111, 11, 55), m["void"], 0)]
    z = 61.0
    round_ = lambda x, r: geo.cylinder("s", r, -5, y + 4, "y", None, (x, z), 28)  # noqa: E731
    buttons = [(-124.9, 2.45), (-98.2, 3.9), (-8.7, 3.9), (8.1, 3.9), (30.7, 3.9), (53.3, 3.9), (70.4, 3.9)]
    pill = geo.prism("s", geo.rrect(10.4, 6.8, 3.39, 8, -75.0, z), "y", -5, y + 4, None)
    geo.cut(body, [*(round_(x, r + 0.4) for x, r in buttons), pill, geo.cylinder("s", 1.1, -5, y + 3, "y", None, (104, z), 16)], m["void"])
    geo.shade(body, math.radians(30))
    for x, r in buttons:
        tall = 0.9 if r > 3 else 0.2
        out.append(geo.loft("button", [[Vector((x + q * math.cos(t), y - d, z + q * math.sin(t))) for t in (2 * math.pi * i / 24 for i in range(24))]
                                       for q, d in ((r, -3), (r, tall * 0.35), (r * 0.9, tall * 0.7), (r * 0.6, tall * 0.92), (0.02, tall))], k, False, False))  # fmt: skip
        geo.shade(out[-1], math.radians(40))
    out.append(geo.loft("knob", [[Vector((-75.9 + q * math.cos(t), y - d, z + q * 0.98 * math.sin(t))) for t in (2 * math.pi * i / 20 for i in range(20))] for q, d in ((3.1, -3), (3.1, -0.6), (2.6, 0.2), (0.02, 0.6))], m["knob"], False, False))
    out.append(geo.box("knobrib", (1.1, 2.4, 5.6), (-75.9, y - 0.3, z - 2.8), m["knob"], 0.4, 2))
    out += tag("lamp_monitor", geo.cylinder("lamp", 1.0, y + 0.6, y + 2.5, "y", m["lens"], (104, z), 14))
    f = y - 0.08
    for n, w, x, h in (("reset", 8.0, -125.6, 68.8), ("auto", 5.4, -98.8, 69.0), ("input", 7.1, -75.6, 69.0), ("bright", 5.0, -0.4, 68.9), ("menu", 5.0, 30.7, 69.0), ("contrast", 4.2, 62.4, 69.0),
                       ("one", 1.6, -83.2, z), ("two", 2.4, -67.6, z), ("dash", 8.4, -0.3, z), ("dash", 8.4, 61.9, z), ("power", 5.2, 128.3, 62.5)):  # fmt: skip
        out.append(sign(m, arts, n, w, x, h, f))
    for n, x in (("down", -8.7), ("up", 8.1), ("left", 53.3), ("right", 70.4)):
        out.append(sign(m, arts, n, 3.0, x, z, y - 1.0))
    out.append(sign(m, arts, "sgi", 25.1, 0.05, 100.3, -0.1))
    return out


def stand(m, light=False):
    """Swivel bowl and foot: a trapezoid slab whose front edge rises in an arch."""
    k = m["mon"]
    n = 6 if light else 18

    def cut(y, side=0.0, d=0.0, low=0.0):
        t = y / 316
        w = 143 + (107 - 143) * t - side
        rows = [(-w, low)] + [(-w + 2 * w * i / n, 0.0) for i in range(n + 1)] + [(w, low)]
        pts = [(rows[0][0], low)]
        for x, _ in rows[1:-1]:
            u = x / w
            a = 11 + 14 * (1 - u * u)
            b = 15 + 5 * (1 - u * u)
            q = min(1.0, t * 1.15)
            pts.append((x, a + (b - a) * q - d))
        pts.append((w, low))
        return [Vector((x, y, z)) for x, z in pts]

    foot = geo.loft("foot", [cut(0, 4.4, 1.6, 0.6), cut(1.3, 1.7, 0.5), cut(4.4), cut(60), cut(130), cut(200), cut(311.6), cut(314.7, 1.7, 0.5), cut(316, 4.4, 1.6, 0.6)] if not light else [cut(0), cut(158), cut(316)], k)
    seg = 12 if light else 48
    prof = [(74, 14), (78, 24), (92, 34), (100, 46), (102, 56), (102, 80)]
    if light:
        prof = [(78, 18), (102, 52), (102, 78)]
    bowl = geo.loft("bowl", [[Vector((r * math.cos(t), 160 + r * math.sin(t), z)) for t in (2 * math.pi * i / seg for i in range(seg))] for r, z in prof], k, False, False)
    if not light:
        geo.shade(foot, math.radians(32))
        geo.shade(bowl, math.radians(40))
    return [foot, bowl]


def materials(a):
    m = {
        "mon": pl.material("mon", "#50535f", 0.5, normal=0.4, grain=a),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/g5411_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.6, tex=f"{a}/g5411_plates.png"),
        "screen": pl.material("screen", "#17191a", 0.15),
        "tube": pl.material("tube", "#101112", 0.15),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def art(a):
    return print_art.artwork(a)


def narrow(obs):
    for ob in obs:
        for v in ob.data.vertices:
            v.co.x *= SCALE
            v.co.z *= SCALE
    return obs


def far(k):
    """Silhouette with few triangles."""
    ox, a, b = OPEN
    gx, gz = VIEW[0] / 2 / SCALE, VIEW[1] / 2 / SCALE

    def lp(*q):
        return sect(*q, 2)

    out = [geo.loft("f", [lp(gx, CZ - gz, CZ + gz, 2, 8.6), lp(ox, a, b, 2, 0), lp(W - 1, Z0 + 1, Z1 - 1, 7, 0), lp(W, Z0, Z1, 8, 1.4), lp(249.3, 57.8, 498.5, 8, SEAM), lp(251, 60.8, 498, 8, RY0),
                          lp(HALF, 86.2, 421.8, 12, RY1 - 8), lp(HALF, 101.6, 416.4, 12, WALL)], k, False, True)]  # fmt: skip
    out.append(geo.loft("f", [lp(PX, PZ0, PZ1, 8, WALL - 1), lp(PX, PZ0, PZ1, 8, END)], k, False, True))
    out.append(geo.box("f", (2 * STRIP, 16, 23), (0, 9.2, 52), k, 0))
    return [*out, *stand({"mon": k}, True)]


def build(a, arts):
    m = materials(a)
    glass, edge = geo.crt_face(VIEW[0] / SCALE + 4, VIEW[1] / SCALE + 4, None, 9.4, CZ, (PICTURE[0] / SCALE, PICTURE[1] / SCALE), m["screen"], m["tube"], corner=0)
    parts = [*front(m), *housing(m), *panel(m, arts), *inputs(m, arts), *strip(m, arts), edge]
    base = stand(m)
    cbm.swatch(parts, arts["swatch"], m["plate"])
    to = (0, -FOOT_Y, 0)
    place(narrow([*parts, *base, glass]), to)
    groups = {"monitor": parts, "stand": base}
    return {
        "groups": groups, "controls": gather(groups, ABOUT, {}), "glass": glass, "ground": paint(m["mon"]), "noao": (), "far_size": 2048, "ao_size": {"monitor": (2048, 2048), "stand": (1024, 1024)},
        "far": lambda: place(narrow(far(m["mon"])), to),
    }  # fmt: skip
