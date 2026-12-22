"""Inside of the SGI Indy: every part its own object, in the frame of `sgi.system`.

SCALED    plan positions of boards, sockets, chips, supply, brackets and disk from the
          overhead photos of open Indys at archive.irixnet.org (sgistuff), true scale from the
          108 mm SIMMs and the 391 mm chassis; sheet-metal front from Commons "SGI indy open.jpg".
MEASURED  72-pin SIMM 108 x 25.4 mm and 3.5-inch disk 146 x 101.6 x 25.4 mm (their standards).
          Order of taking apart: chapter 8 of the Indy Owner's Guide (007-9804).
ESTIMATED every height above the chassis floor, the ribbon's path, solder sides of the boards.
"""

import math

import geo
import indy_inside_art
import indy_layout as lay
import pipeline as pl
from openable import Part, move
import sgi
import sgi_rear

F, B = -sgi.D / 2, sgi.D / 2
FRONT = B - 334.0  # the metal box is shorter than its skin
SPLIT = -94.6  # power supply | computer


def materials(a):
    m = sgi.materials(a)
    m["print"] = pl.material("print", "#ffffff", 0.5, tex=f"{a}/indy_boards.png")
    m["zinc"] = pl.material("zinc", "#c2c7c8", 0.4, 0.62, grain=a, normal=0.15, speck=f"{a}/galv.png")
    m["alu"] = pl.material("alu", "#a9aaad", 0.45, 0.7)
    return m


# --- mapping onto the atlas --------------------------------------------------


def paint(ob, uv):
    """uv(point) -> atlas position for every corner."""
    lay_ = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    for lp in ob.data.loops:
        lay_.data[lp.index].uv = uv(ob.data.vertices[lp.vertex_index].co)
    return ob


def swatch(ob, rect):
    return paint(ob, lambda p: ((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2))


class Raiser:
    """Raises the painted rectangles of one board."""

    def __init__(self, m, arts, board, name):
        self.m, self.arts, self.b, self.rect = m, arts, board, arts[name]
        self.out = []

    def uv(self, p):
        (x, y, _), (w, h), (u0, v0, u1, v1) = self.b.at, self.b.size, self.rect
        a, c = min(max((p.x - x) / w, 0), 1), min(max((y - p.y) / h, 0), 1)
        return u0 + a * (u1 - u0), v1 - c * (v1 - v0)

    def at(self, px, py):
        u, v = self.b.uv(px, py)
        return self.b.at[0] + u, self.b.at[1] - v

    def plate(self, notch=None):
        (x, y, z), (w, h), t = self.b.at, self.b.size, self.b.thick
        pts = [(x, y), (x, y - h), (x + w, y - h), (x + w, y)]
        if notch:
            (a, _), (c, d) = self.at(notch[0], self.b.o[1]), self.at(notch[1], notch[2])
            pts += [(c, y), (c, d), (a, d), (a, y)]
        ob = geo.prism("pcb", pts, "z", z - t, z, self.m["print"])
        u0, v0, u1, v1 = self.arts["under"]
        paint(ob, self.uv)
        data = ob.data.uv_layers["art"].data
        for f in ob.data.polygons:
            if f.normal.z < -0.5:
                for i in f.loop_indices:
                    p = ob.data.vertices[ob.data.loops[i].vertex_index].co
                    data[i].uv = (
                        u0 + (p.x - x) / max(w, 210) * (u1 - u0),
                        v0 + (p.y - y + h) / max(h, 214) * (v1 - v0),
                    )
        self.out.append(ob)

    def block(self, px, py, w, h, tall, lift=0.0, r=0.0):
        x, y = self.at(px, py)
        k = self.b.k
        ob = geo.box("ic", (w * k, h * k, tall), (x, y, self.b.at[2] + lift), self.m["print"], r, 1)
        self.out.append(paint(ob, self.uv))
        return ob

    def parts(self, table):
        for cx, cy, w, h, tall, kind, _ in table:
            if tall:
                lift = 0.5 if kind in ("qfp", "so", "sov") else 0
                self.block(cx, cy, w, h, tall - lift, lift, 0.4 if w * h > 3000 else 0)

    def caps(self, spots):
        for x, y in spots:
            self.block(x, y, 24, 15, 2.6)

    def sockets(self, rows):
        for x, y, w, d, tall, kind in rows:
            ob = self.block(x, y, w, d, tall, 0)
            if kind == "hdr":
                k = self.b.k
                cx, cy = self.at(x, y)
                well = geo.box("s", (w * k - 3, d * k - 3, tall), (cx, cy, self.b.at[2] + 2), None, 0)
                geo.cut(ob, [well], self.m["print"])
                paint(ob, self.uv)

    def posts(self, spots, tall):
        for q in spots:
            z = self.b.at[2]
            self.out.append(geo.cylinder("post", 2.7, z, z + tall, "z", self.m["steel"], self.at(*q), 6))
            self.out.append(geo.cylinder("hole", 1.5, z + tall, z + tall + 0.1, "z", self.m["dark"], self.at(*q), 8))

    def screws(self, spots):
        for q in spots:
            z, c = self.b.at[2], self.at(*q)
            self.out.append(geo.cylinder("screw", 3.6, z, z + 2.2, "z", self.m["steel"], c, 14, 0.7))
            for s in ((4, 0.9), (0.9, 4)):
                self.out.append(geo.box("slot", (*s, 0.1), (*c, z + 2.2), self.m["dark"], 0))


# --- the boards ----------------------------------------------------------------


def cheap_box(size, at, mat):
    return geo.box("b", size, at, mat, 0)


def mainboard(m, arts, rear):
    r = Raiser(m, arts, lay.MAIN, "main")
    z = lay.MAIN.at[2]
    r.plate()
    r.parts(lay.MAIN_PARTS)
    r.caps(lay.MAIN_CAPS)
    r.sockets(lay.MAIN_SOCKETS)
    r.posts(lay.MAIN_POSTS, 14)
    r.screws(lay.MAIN_SCREWS)
    out = r.out
    y0, y1 = lay.SIMM_Y
    for px in lay.SIMM_X:
        x, y = r.at(px, (y0 + y1) / 2)
        sock = cheap_box((6.6, 118, 9), (x, y, z), m["print"])
        geo.cut(sock, [geo.box("s", (2.2, 109, 8), (x, y, z + 3), None, 0)], m["print"])
        out.append(swatch(sock, arts["cream"]))
        for s in (-1, 1):
            out.append(swatch(cheap_box((5.4, 3.4, 17), (x, y + s * 56.6, z), m["print"]), arts["cream"]))
            out.append(cheap_box((3.4, 5, 0.8), (x, y + s * 56.2, z + 17), m["steel"]))
    # 20-way power inlet
    x, y = r.at(752, 690)
    p = geo.box("pwr", (44, 11, 10), (x, y, z), m["print"], 0.5, 1)
    geo.cut(p, [geo.box("s", (3.4, 3.4, 9), (x + (i - 4.5) * 4.2, y + s * 2.3, z + 3), None, 0) for i in range(10) for s in (-1, 1)],
            m["print"])  # fmt: skip
    out.append(swatch(p, arts["white"]))
    x, y = r.at(1352, 803)
    out.append(swatch(geo.box("pwr4", (22, 10, 11), (x, y, z), m["print"], 0.6, 1), arts["white"]))
    # amplifier's tab
    x, y = r.at(1510, 473)
    tab = geo.prism("tab", geo.rrect(20, 8, (0.1, 3, 3, 0.1), 3, x, y), "z", z + 2, z + 3.4, m["steel"])
    geo.cut(
        tab, [geo.cylinder("s", 1.7, z, z + 6, "z", None, (x + s * 6, y + 0.8), 10) for s in (-1, 0, 1)], m["steel"]
    )
    out.append(tab)
    # connector bodies behind the rear sheet
    yb = B - 6

    def body(x, w, d, h, mat, z0=0.0, art=None):
        ob = geo.box("body", (w, d, h), (x, yb - d / 2, z + z0), m[mat], 0.4, 1)
        out.append(swatch(ob, arts[art]) if art else ob)

    for x, w, h in ((-54, 48, 33), (65.5, 36, 33)):
        body(x, w, 12, h, "dark")
        ob = cheap_box((w - 8, 1.2, h - 4), (x, yb - 14, z), m["print"])
        out.append(swatch(ob, arts["simm_green"]))
    for x in (-6, -20.3):
        body(x, 13.6, 15, 28, "steel")
    for x in (31.8, 11):
        body(x, 16.2, 19, 17, "steel")
    for px in (197, 265, 331, 400, 467):
        body(-(px - 1127) * 0.1845, 11.8, 14, 11, "zinc")
    body(107, 10.4, 11, 11, "print", 0, "ywire")
    body(92.2, 14, 13, 13, "black")
    return out + rear


def graphics(m, arts, rear):
    r = Raiser(m, arts, lay.GFX, "gfx")
    z = lay.GFX.at[2]
    r.plate(lay.GFX_NOTCH)
    r.parts(lay.GFX_PARTS)
    r.caps(lay.GFX_CAPS)
    r.sockets([(x, y, w, 24, 11, "gio") for x, y, w in lay.GFX_SOCKETS])
    r.posts(lay.GFX_POSTS, 13)
    r.screws(lay.GFX_SCREWS)
    out = r.out
    cx, cy, w, _ = lay.GFX_SINK
    x, y = r.at(cx, cy)
    s = w * lay.GFX.k
    out.append(geo.box("sink", (s, s, 2.4), (x, y, z + 3.4), m["black"], 0.3, 1))
    n = 12
    for i in range(n):
        for j in range(n):
            at = (x + (i - (n - 1) / 2) * s / n, y + (j - (n - 1) / 2) * s / n, z + 5.6)
            out.append(cheap_box((2.0, 1.3, 9), at, m["black"]))
    for px, py in ((1465, 612), (1470, 665)):  # plugs down into the main board
        c = Raiser(m, arts, lay.MAIN, "main").at(px, py)
        out.append(swatch(cheap_box((68, 5, 11), (*c, z - lay.GFX.thick - 11), m["print"]), arts["chip"]))
    yb = B - 6
    out.append(geo.box("vid", (50, 13, 13), (138, yb - 6.5, z - 1), m["dark"], 0.5, 1))
    out.append(geo.box("din", (14, 13, 13), (174, yb - 6.5, z), m["black"], 0.5, 1))
    for px in (1262, 1303):
        c = r.at(px, 120)
        out.append(swatch(geo.box("x", (11, 12, 7), (*c, z), m["print"], 0.4, 1), arts["white"]))
    return out + rear


def cpu(m, arts):
    r = Raiser(m, arts, lay.CPU, "cpu")
    z, k = lay.CPU.at[2], lay.CPU.k
    r.plate()
    r.parts(lay.CPU_PARTS)
    r.caps(lay.CPU_CAPS)
    r.screws([(676, 777), (943, 779)])
    out = r.out
    x0, x1, cols = lay.CPU_SINK_X
    rows = [(a + (b - a) * (i + 0.5) / n) for a, b, n in lay.CPU_SINK for i in range(n)]
    y0, y1 = lay.CPU_SINK[0][0], lay.CPU_SINK[-1][1]
    c = r.at((x0 + x1) / 2, (y0 + y1) / 2)
    out.append(geo.box("base", ((x1 - x0) * k, (y1 - y0) * k, 5), (*c, z + 4), m["alu"], 0.6, 1))
    out.append(swatch(cheap_box((44, 44, 4), (*c, z), m["print"]), arts["chip"]))
    clip = [(765, 793)]
    for py in rows:
        for i in range(cols):
            px = x0 + (x1 - x0) * (i + 0.5) / cols
            if any(a - 8 < px < b + 8 for a, b in clip) and lay.CPU_SINK[1][0] <= py <= lay.CPU_SINK[1][1]:
                continue
            out.append(geo.cylinder("pin", 1.75, z + 8.8, z + 31, "z", m["alu"], r.at(px, py), 8))
    for q, w, h in (((779, 980), 28, 170), ((779, 908), 190, 14), ((779, 1050), 210, 14)):
        out.append(geo.box("clip", (w * k, h * k, 1), (*r.at(*q), z + 11), m["steel"], 0.2, 1))
    for py in (762, 793):
        a = Raiser(m, arts, lay.MAIN, "main").at(826, py)
        out.append(swatch(cheap_box((56, 5, 9), (*a, z - lay.CPU.thick - 9), m["print"]), arts["chip"]))
    # black carrier along the front edge
    x, y = r.at(802, 1243)
    out.append(geo.box("rail", (94, 7, 6), (x, y, z - 4), m["black"], 0.8, 1))
    return out


def simm(m, arts, i):
    """Module i, 1 nearest the power supply."""
    b = lay.MAIN
    y0, y1 = lay.SIMM_Y
    u, v = b.uv(lay.SIMM_X[i - 1], (y0 + y1) / 2)
    x, y, z = b.at[0] + u, b.at[1] - v, b.at[2] + 4
    a0, b0, a1, b1 = arts["simm"]

    def uv(p):
        t = 0.5 + (p.y - y) / 108
        return a0 + min(max(t, 0), 1) * (a1 - a0), b0 + min(max((p.z - z) / 25.4, 0), 1) * (b1 - b0)

    out = [paint(cheap_box((1.3, 108, 25.4), (x, y, z), m["print"]), uv)]
    for s in (-1, 1):
        for k in range(8):
            c = y - 54 + (40 + k * 126 + 59) / 10
            out.append(paint(cheap_box((2.6, 11.6, 13.6), (x + s * 1.95, c, z + 7.1), m["print"]), uv))
    return out


# --- metalwork -------------------------------------------------------------------


def holes(cx, cz, nx, nz, pitch, rad, y, skip=()):
    out = []
    for j in range(nz):
        for i in range(nx + (j % 2)):
            if (i, j) not in skip:
                at = (cx + (i - (nx - 1 + j % 2) / 2) * pitch, cz + (j - (nz - 1) / 2) * pitch * 0.86)
                out.append(geo.cylinder("s", rad, y - 4, y + 4, "y", None, at, 10))
    return out


def chassis(m, panel):
    z = m["zinc"]
    top, x1, w = 66.5, 194.6, 1.0
    floor = cheap_box((x1 - SPLIT, 333, w), ((x1 + SPLIT) / 2, (B + FRONT) / 2, 3.5), z)
    out = [floor, *panel]
    front = cheap_box((x1 - SPLIT, w, top - 3.5), ((x1 + SPLIT) / 2, FRONT + 0.5, 3.5), z)
    geo.cut(front, holes(4, 36, 6, 5, 8.2, 3.1, FRONT), z)
    geo.cut(front, holes(-36, 36, 2, 5, 8.2, 3.1, FRONT), z)
    geo.cut(front, [geo.box("s", (14, 8, 8), (x, FRONT, h), None, 2, 3) for x in (100, 143) for h in (18, 46)], z)
    out.append(front)
    for h in (18, 46):  # the release buttons and the arrows pressed beside them
        out.append(geo.box("btn", (12, 1.4, 6.4), (100, FRONT + 0.4, h + 0.8), z, 0.4, 1))
        arrow = [(66, h + 4), (72, h + 7), (72, h + 5), (86, h + 5), (86, h + 3), (72, h + 3), (72, h + 1)]
        out.append(geo.prism("arrow", arrow, "y", FRONT - 0.35, FRONT + 0.5, z))
    side = cheap_box((w, 333, top - 3.5), (x1 - 0.5, (B + FRONT) / 2, 3.5), z)
    mesh = []
    for j in range(8):
        for i in range(17):
            y, h = 152 - i * 9.4 - (j % 2) * 4.7, 14 + j * 5.6
            mesh.append(geo.cylinder("s", 2.7, x1 - 4, x1 + 4, "x", None, (y, h), 6))
    geo.cut(side, mesh, z)
    out.append(side)
    wall = cheap_box((w, 326, 56), (SPLIT + 0.8, B - 170, 3.5), z)
    geo.cut(wall, [geo.box("s", (8, 34, 30), (SPLIT, 14, 32), None, 0)], z)
    out.append(wall)
    # folded rims
    out.append(cheap_box((x1 - SPLIT, 12, w), ((x1 + SPLIT) / 2, B - 6, top), z))
    out.append(cheap_box((x1 - SPLIT, 8, w), ((x1 + SPLIT) / 2, FRONT + 4, top), z))
    out.append(cheap_box((5, 320, w), (x1 - 2.5, B - 170, top), z))
    for x, y in ((-84, FRONT + 6), (-60, 6), (20, -40)):
        out.append(geo.cylinder("screw", 3.4, 4.5 if y > FRONT + 9 else top, 7 if y > FRONT + 9 else top + 2.6, "z", m["steel"], (x, y), 14, 0.7))  # fmt: skip
    for x in (-68, 10):  # pressed slippers that hold the processor board
        for y in (-92, -140):
            out.append(geo.cylinder("slip", 5, 4, 6.5, "z", z, (x, y), 14, 0.8))
    for x, y in ((-170, 145), (170, 145), (-170, -140), (170, -140)):
        if x > SPLIT:
            out.append(geo.cylinder("foot", 9, 0.4, 3.5, "z", m["dark"], (x, y), 16, 0.6))
    return out


def psu(m, arts, rear):
    x0, x1, y0, y1, h = -194.4, SPLIT - 0.4, FRONT, B - 5, 67.0
    z, cx, cy = m["zinc"], (x0 + x1) / 2, (y0 + y1) / 2
    box = geo.box("psu", (x1 - x0, y1 - y0, h - 3.5), (cx, cy, 3.5), z, 0.9, 2)
    geo.cut(box, holes(cx + 2, 28, 7, 4, 9.0, 3.6, y0, ((0, 3), (6, 3))), m["dark"])
    cross = geo.rrect(9, 40, 1, 2, -138, 86)
    geo.cut(box, [geo.prism("s", cross, "z", h - 12, h + 2, None)], m["dark"])
    geo.cut(box, [geo.box("s", (20, 9, 14), (-138, 92, h - 12), None, 0)], m["dark"])
    out = [box, *rear, cheap_box((x1 - x0, 5.2, 0.9), (cx, B - 2.4, h - 0.5), z)]
    out.append(cheap_box((0.3, y1 - y0 - 4, 0.5), (cx + 24, cy, h - 0.35), m["dark"]))
    for name, w, d, x, y in (("warning", 54.4, 137.6, -160.5, -74), ("rating", 42, 99, -168, 62)):
        out.append(geo.decal(name, w, d, (x, y, h + 0.12), (1, 0, 0), (0, 1, 0), m["print"], arts[name]))
    # front-panel buttons and light, reached through the plastic
    for x, zz, mat in ((-172.7, 58, "ivory"), (-121, 60, "ivory"), (-107, 60, "ivory"), (-172, 48, "ivory")):
        out.append(geo.cylinder("btn", 2.6, y0 - 5, y0, "y", m[mat], (x, zz), 12, 0.6))
    for x, zz in ((-189, 58), (-189, 12), (-100, 12), (-100, 30)):
        out.append(geo.cylinder("scr", 2.6, y0 - 1.2, y0, "y", m["steel"], (x, zz), 12, 0.4))
    # loom to the main board
    b = lay.MAIN
    u, v = b.uv(752, 690)
    px, py, pz = b.at[0] + u, b.at[1] - v, b.at[2]
    out.append(swatch(geo.box("plug", (41, 9, 15), (px, py, pz + 5), m["print"], 0.6, 1), arts["white"]))
    colours = "rkrkykrkrbwkrkkw"
    for i, c in enumerate(colours):
        a, r = i % 4, i // 4
        end = (px - 17 + 2.2 * i, py + (2.3 if i % 2 else -2.3), pz + 19)
        s = math.sin(i * 1.9)
        pts = [(SPLIT - 8, 8 + a * 3.0, 44 + r * 3.1), (SPLIT + 7, 6 + a * 3.2, 45 + r * 3.0),
               (SPLIT + 24 + i, 7 + a * 2.6 + s * 2, 47 + r * 2.6 - i * 0.3), (end[0] + 9 - i * 0.35, 2 + a * 1.4, 44 - i * 0.5),
               (end[0] + 1.5, end[1] + 1.5, pz + 27), end]  # fmt: skip
        out.append(swatch(geo.tube("wire", pts, 1.35, m["print"], 6, 5), arts[c + "wire"]))
    return out


def bracket(m, z0, tall, notches):
    """One of the two stacked drive carriers: a plate with folded, notched rails."""
    x0, x1, y0, y1 = 70.0, 191.0, -153.5, -47.5
    z, cx, cy = m["zinc"], (x0 + x1) / 2, (y0 + y1) / 2
    plate = cheap_box((x1 - x0, y1 - y0 - 1, 1), (cx, cy, z0), z)
    geo.cut(plate, [geo.box("s", (15, 13, 8), (92, cy - 20, z0 - 3), None, 2, 2)], z)
    out = [plate]
    for s in (-1, 1):
        y = cy + s * (y1 - y0) / 2
        wall = cheap_box((x1 - x0, 1, tall), (cx, y - s * 0.5, z0), z)
        geo.cut(
            wall,
            [geo.cylinder("s", 2.2, y - 5, y + 5, "y", None, (x, z0 + tall * 0.45), 10) for x in (88, 130, 172)],
            z,
        )
        rim = cheap_box((x1 - x0, 15, 1), (cx, y - s * 7.5, z0 + tall - 1), z)
        if notches:
            geo.cut(
                rim,
                [geo.box("s", (19, 11, 6), (x, y - s * 6.5, z0 + tall - 4), None, 2.4, 2) for x in (90, 130, 168)],
                z,
            )
        out += [wall, rim]
    return out


def hdd(m, arts):
    x0, x1, y0, y1, z0 = 40.0, 186.0, -151.3, -49.7, 7.2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    base = geo.box("hda", (146, 101.6, 17), (cx, cy, z0 + 3), m["alu"], 1.6, 2)
    lid = geo.prism("cap", geo.rrect(134, 97, 9, 4, cx + 4, cy), "z", z0 + 20, z0 + 24.6, m["steel"], 1.2, 2)
    hub = geo.cylinder("hub", 17, z0 + 24.6, z0 + 25.2, "z", m["steel"], (cx + 26, cy), 32, 0.4)
    out = [base, lid, hub]
    for x, y in ((-56, 42), (-56, -42), (66, 42), (66, -42), (5, 44), (5, -44)):
        out.append(geo.cylinder("scr", 2.4, z0 + 24.6, z0 + 25.4, "z", m["dark"], (cx + x, cy + y), 10))
    out.append(geo.decal("label", 52, 30, (cx - 22, cy, z0 + 24.75), (0, 1, 0), (-1, 0, 0), m["print"], arts["disk"]))
    pcb = cheap_box((140, 98, 1.4), (cx, cy, z0 + 1.2), m["print"])
    out.append(swatch(pcb, arts["simm_green"]))
    out.append(geo.box("plug", (8, 62, 8), (x0 + 2, cy + 12, z0 + 2), m["black"], 0.4, 1))
    out.append(swatch(geo.box("plug", (9, 23, 9), (x0 + 2, cy - 34, z0 + 2), m["print"], 0.4, 1), arts["white"]))
    return out


def scsi(m, arts):
    """Ribbon from the main board's header to the disk, its terminator, and the disk's power."""
    b = lay.MAIN
    u, v = b.uv(1184, 806)
    hx, hy, hz = b.at[0] + u, b.at[1] - v, b.at[2]
    cy, w = -88.6, 63.0
    V = geo.Vector
    # centre and direction of the ribbon's width, header first
    keys = [((hx, hy, hz + 13), (1, 0, 0)), ((hx, hy, hz + 21), (1, 0, 0)), ((hx - 5, hy - 10, hz + 27), (1, -0.05, 0)),
            ((hx - 22, hy - 22, hz + 26), (0.9, 0.35, -0.25)), ((22, hy - 34, 35), (0.45, 0.8, -0.35)),
            ((15, -84, 33), (0.05, 1, -0.06)), ((13, cy, 24), (0, 1, 0)), ((18, cy, 16), (0, 1, 0)), ((30, cy, 13.4), (0, 1, 0))]  # fmt: skip
    pts = [V(k[0]) for k in keys]
    dirs = [V(k[1]).normalized() for k in keys]
    per, path = 5, []
    for i in range(len(keys) - 1):
        a, p, q, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for s in range(per + (i == len(keys) - 2)):
            t = s / per
            c = 0.5 * (2 * p + (q - a) * t + (2 * a - 5 * p + 4 * q - d) * t * t + (3 * p - a - 3 * q + d) * t**3)
            path.append((c, dirs[i].lerp(dirs[i + 1], t).normalized()))
    u0, v0, u1, v1 = arts["ribbon"]
    loops = []
    for i, (c, wd) in enumerate(path):
        run = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized()
        n = run.cross(wd).normalized() * 0.5
        loops.append([c + wd * w / 2 + n, c - wd * w / 2 + n, c - wd * w / 2 - n, c + wd * w / 2 - n])
    strip = geo.loft("ribbon", loops, m["print"])
    lay_ = strip.data.uv_layers.new(name="art")
    for lp in strip.data.loops:
        side = lp.vertex_index % 4 in (0, 3)
        lay_.data[lp.index].uv = (u0 if side else u1, v0 + (v1 - v0) * (0.2 + 0.6 * ((lp.vertex_index // 4) % 2)))
    out = [strip]
    out.append(geo.box("idc", (80, 7, 12), (hx, hy, hz + 3), m["black"], 0.6, 1))
    out.append(geo.box("idc", (13, 68, 9), (34, cy, 9), m["black"], 0.6, 1))
    out.append(geo.box("term", (15, 76, 27), (21, cy, 36), m["black"], 2.2, 2))
    u, v = b.uv(1352, 803)
    sx, sy = b.at[0] + u, b.at[1] - v
    for i, c in enumerate("rkky"):
        d = (i - 1.5) * 4.4
        pts = [(sx + d, sy, hz + 13), (sx + d, sy, hz + 24), (sx - 14 + d * 0.5, sy - 12, hz + 30), (58, sy - 22 + d * 0.4, 44),
               (4 + i, -76, 50 - i * 2), (-1 + i, -108, 34 - i * 2), (12, -122 + d * 0.6, 15), (36, -134.5 + d, 13)]  # fmt: skip
        out.append(swatch(geo.tube("wire", pts, 1.25, m["print"], 6, 5), arts[c + "wire"]))
    out.append(swatch(geo.box("plug", (20, 8, 10), (sx, sy, hz + 5), m["print"], 0.6, 1), arts["white"]))
    out.append(swatch(geo.box("plug", (12, 21, 7), (33, -134.5, 9.6), m["print"], 0.6, 1), arts["white"]))
    return out


# --- the set -----------------------------------------------------------------------

# name: Finnish, English, one sentence, moves (step, (x, y, z) in mm)
INFO = {
    "panel_lid": ("Muovikuori", "Plastic cover", "Yksi kuori ilman ruuveja: takana oleva salpa vapauttaa sen.",
                  [(1, (0, -46, 0)), (2, (0, 0, 400)), (2, (0, 190, 0))]),
    "drive_cage_top": ("Ylempi levykehikko", "Upper drive bracket", "Tyhjänäkin mukana, koska se tukee kannen päällä seisovaa näyttöä.",
                       [(3, (-6, 0, 0)), (3, (0, 0, 150)), (3, (190, 0, 0))]),
    "cable_scsi": ("SCSI-kaapeli", "SCSI cable", "Lattakaapeli, sen päätevastus ja levyn virtajohto.", [(4, (0, 0, 130)), (4, (70, -210, 0))]),
    "hdd": ("Kiintolevy", "Hard disk", "3,5 tuuman SCSI-levy, jolta IRIX käynnistyy.", [(5, (0, 0, 95)), (5, (190, -30, 0))]),
    "drive_cage": ("Alempi levykehikko", "Lower drive bracket", None, [(6, (-6, 0, 0)), (6, (0, 0, 70)), (6, (196, -30, -48))]),
    "card_cpu": ("Suoritinkortti", "CPU module", "MIPS-suoritin nastajäähdyttimen alla, irtoaa kahdella ruuvilla.",
                 [(7, (0, 0, 110)), (7, (-20, -205, 0))]),
    **{f"ram_{i}": ("Muistikampa", "Memory module", "Kahdeksan 72-nastaista kampaa, neljän ryhmissä.",
                    [(8, (0, 0, 120)), (8, (-9 * (4.5 - i), 0, 0))]) for i in range(1, 9)},
    "card_graphics": ("Näytönohjain", "Graphics board", "Newport-kortti, jonka REX3-piiri on mustan jäähdyttimen alla.",
                      [(9, (0, 0, 190)), (9, (60, 40, 0))]),
    "psu": ("Virtalähde", "Power supply", "Sonyn 171 W:n virtalähde, jossa ovat myös etupaneelin painikkeet.",
            [(10, (0, -7, 0)), (10, (0, 0, 80)), (10, (-150, 0, -40))]),
    "mainboard": ("Emolevy", "Main board", "Ohjainpiiri MC, videopiiri VINO, äänipiiri HAL2 ja kaikki takaliittimet näyttöä lukuun ottamatta.",
                  [(11, (0, -14, 0)), (11, (0, 0, 60))]),
    "base": ("Peltirunko", "Metal chassis", None, []),
}  # fmt: skip


def parts(a, arts):
    """name -> objects, everything in place."""
    m = materials(a)
    arts["simm_green"] = arts["green"]
    rear = sgi_rear.rear(m, arts, B, thin=True)
    out = {
        "panel_lid": sgi.cover(m, arts, 3.0),
        "base": chassis(m, rear["panel"]),
        "psu": psu(m, arts, rear["psu"]),
        "mainboard": mainboard(m, arts, rear["board"]),
        "card_graphics": graphics(m, arts, rear["gfx"]),
        "card_cpu": cpu(m, arts),
        "hdd": hdd(m, arts),
        "drive_cage": bracket(m, 5.2, 27, True),
        "drive_cage_top": bracket(m, 35.5, 29, True),
        "cable_scsi": scsi(m, arts),
    }
    for i in range(1, 9):
        out[f"ram_{i}"] = simm(m, arts, i)
    return out


STEPS = (
    ("Salpa auki ja kuori eteenpäin", "Release the latch, slide the cover forward"),
    ("Kuori pois", "Lift the cover off"),
    ("Ylempi levykehikko", "Upper drive bracket"),
    ("SCSI- ja virtakaapeli", "SCSI and power cable"),
    ("Kiintolevy", "Hard disk"),
    ("Alempi levykehikko", "Lower drive bracket"),
    ("Suoritinkortti", "CPU module"),
    ("Muistikammat", "Memory modules"),
    ("Näytönohjain", "Graphics board"),
    ("Virtalähde", "Power supply"),
    ("Emolevy", "Main board"),
)
BIG = ("panel_lid", "base", "psu", "mainboard", "card_graphics")


def motions(moves):
    """Moves of one step follow each other."""
    out = []
    for step in sorted({s for s, _ in moves}):
        run = [by for s, by in moves if s == step]
        far = [max(math.dist(by, (0, 0, 0)), 40) for by in run]
        t = 0.0
        for by, d in zip(run, far, strict=True):
            out.append(move(step, by, (round(t, 3), round(t + d / sum(far), 3))))
            t += d / sum(far)
    return out


def indy_open_art(a):
    return indy_inside_art.artwork(a)


def indy_open(a, arts):
    made = []
    for name, objs in parts(a, arts).items():
        fi, en, note, moves = INFO[name]
        size = 2048 if name in BIG else 256 if name.startswith("ram") else 1024
        made.append(Part(name, fi, en, objs, motions(moves), ao=(size, size), note=note or ""))
    return {"parts": made, "steps": STEPS, "at": (-60, 95, 0),
            "replaces": ["system", "monitor", "keyboard", "mouse", "cables"]}  # fmt: skip
