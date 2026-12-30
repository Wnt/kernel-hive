"""The Lisa's circuit boards as solids: processor, system I/O, memory, motherboard, video and supply.

Each is built lying on its back in the frame of `lisa_layout` (x right, y down the page, parts up) and
then stood up where it belongs in the cabinet by `lisa_inside`.
"""

import geo
from machines.indy import boards as ib
from machines.indy.boards import paint, swatch
from machines.lisa import board_art as art_, layout as lay
import pipeline as pl


def materials(a, m):
    m["print"] = pl.material("print", "#ffffff", 0.5, tex=f"{a}/lisa_boards.png", shine=f"{a}/lisa_shine.png")
    m["zinc"] = pl.material("zinc", "#c2c8c6", 0.38, 0.5, grain=a, normal=0.07, speck=f"{a}/galv.png")
    m["alu"] = pl.material("alu", "#b9b7b0", 0.44, 0.6, grain=a, normal=0.2)
    m["cage"] = pl.material("cage", "#2b2a2b", 0.62, grain=a, normal=0.9)
    m["marks"] = pl.material("marks", "#ffffff", 0.42, tex=f"{a}/lisa_marks.png", blend=True)
    m["bulb"] = pl.material("bulb", "#141415", 0.22)
    return m


class Face(ib.Face):
    """The Indy's raised board face, plus parts that lie on two leads."""

    def log(self, x, y, up, ln, th):
        """Round body on its side: four facets, two ends."""
        r = th / 2
        prof = ((-r, 0.35 * th), (-0.52 * r, th), (0.52 * r, th), (r, 0.35 * th))
        a, b = -ln / 2, ln / 2

        def at(t, v, h):
            return ((x + v, y - t) if up else (x + t, y + v)) + (h,)

        ends = []
        for t in (a, b):
            ends.append([at(t, v, h) for v, h in ((-r, 0), *prof, (r, 0))])
        for i in range(5):
            if i in (0, 4) and th < 4:
                continue
            q = [ends[0][i + 1], ends[1][i + 1], ends[1][i], ends[0][i]]
            self.quad(q, [p[:2] for p in q])
        e = 0.3
        for t, ring, flip in ((a, ends[0], False), (b, ends[1], True)):
            uv = at(t * (1 - e), 0, 0)[:2]
            pts = [ring[i] for i in ((0, 1, 2, 3, 4, 5) if not flip else (5, 4, 3, 2, 1, 0))]
            q = [(*self.b.place(px, py), self.z + self.s * h) for px, py, h in pts]
            n = self.k._add(q)
            self.k.poly(list(range(n, n + 6)), [self.uv(*uv)] * 6)

    def axial(self, table):
        for kind, x, y, up in table:
            ln, th, _, _ = art_.AXIAL[kind]
            self.log(x, y, up, ln, th)


def outline(m, f, u, pts, thick=1.6):
    """Bare board of any outline (x, y down) with both pictures on it."""
    ob = geo.prism("bits", [(x, -y) for x, y in pts][::-1], "z", -thick, 0, m["print"])
    paint(ob, lambda p: f.uv(p.x, -p.y))
    data = ob.data.uv_layers["art"].data
    w = f.b.size[0]
    for face in ob.data.polygons:
        if face.normal.z < -0.5:
            for i in face.loop_indices:
                p = ob.data.vertices[ob.data.loops[i].vertex_index].co
                data[i].uv = u.uv(w - p.x, -p.y) if u else f.uv(3, 40)
    return ob


def lever(k, x, y, col, way):
    """Ejector at a top corner: riveted foot, arm along the edge. way = 1 points to the right."""
    k.at(x, -y)
    k.box(9, 9, 6.4, col, way * 1.5, 0, -3.8, floor=True)
    k.box(27, 3, 6.4, col, way * 19, 5.6, -3.8, floor=True)
    k.box(6, 7, 6.4, col, way * 5, 3.4, -3.8, floor=True)
    k.tube([(2.4, 2.6), (2.4, 3.3), (1.2, 3.6)], "silver", n=12)
    k.at()


def shape(board, edge, step=None):
    w, h = board.size
    s = h - lay.EDGE
    a, b = edge
    pts = [(0, step[1]), (step[0], step[1]), (step[0], 0)] if step else [(0, 0)]
    return [*pts, (w, 0), (w, s), (b, s), (b, h - 1), (b - 1, h), (a + 1, h), (a, h - 1), (a, s), (0, s)]


def crystals(k, table):
    for x, y, w, h, turn in table:
        k.at(x, -y, 0, rz=-turn)
        k.box(w, h, 3.6, "silver", z=0.4, taper=0.7)
    k.at()


def discs(k, table):
    for x, y, d in table:
        k.at(x, -y, 4.4, rx=18)
        k.tube([(d * 0.3, -1.1), (d * 0.5, -0.4), (d * 0.5, 0.4), (d * 0.3, 1.1)], "orange", n=12)
    k.at()


def cpu(m, arts):
    f, u = Face(arts, lay.CPU, "cpu"), Face(arts, lay.CPU, "cpu_under")
    f.parts([r for r, _ in lay.CPU_CHIPS])
    f.axial(lay.CPU_AXIAL)
    k = f.k
    crystals(k, [(13.6, 201.6, 12, 13.4, 0)])
    discs(k, lay.CPU_DISCS)
    lever(k, 4, 3, "brown", 1)
    lever(k, 275.4, 3, "blue", -1)
    return [outline(m, f, u, shape(lay.CPU, lay.CPU_EDGE)), f.make(m)]


def io(m, arts):
    f, u = Face(arts, lay.IO, "io"), Face(arts, lay.IO, "io_under")
    f.parts([r for r, _ in lay.IO_CHIPS])
    f.axial(lay.IO_AXIAL)
    k = f.k
    crystals(k, lay.IO_CANS)
    discs(k, lay.IO_DISCS)
    for x, y, w, h in lay.IO_SMALL:
        f.block(x, y, w, h, 5.2, 0, 0.3)
    # empty socket: a frame with two bars
    for x, y, w, h in (
        (209.2, 65.6, 3, 31),
        (224.8, 65.6, 3, 31),
        (217, 65.6, 13, 5),
        (217, 51, 13, 2),
        (217, 80.2, 13, 2),
    ):
        k.box(w, h, 4, "socket", x, -y)
    f.block(175.4, 69, 2.6, 20, 6)
    f.block(222, 201.6, 3.6, 22, 7)
    # choke and the converter's large capacitor
    k.at(243.4, -23, 5.4)
    k.tube(
        [(1.2, -18), (3.4, -16.5), (4.9, -14, "winding"), (5.1, 14), (3.4, 16.5, "chip"), (1.2, 18)], "chip", "x", 14
    )
    k.at(251, -9.6, 5.8)
    k.tube([(4.8, -12, "silver"), (5.6, -11.6), (5.6, 11), (4.8, 11.6, "silver")], "chip", "x", 14)
    # four cells under their tie, over the printed frame
    bx, by, bw, bh = lay.IO_BATTERY
    for i in range(4):
        k.at(bx - 1, -(by - bh / 2 + 9 + i * 13.6), 7.4)
        k.tube(
            [
                (3, -24.6, "silver"),
                (3, -23.8, "battery"),
                (6.7, -23.6),
                (6.7, 23.6),
                (3, 24, "silver"),
                (2.4, 24.8, "silver"),
            ],
            "battery",
            "x",
            14,
        )
    k.at()
    k.box(3.4, 56, 0.8, "cream", bx + 10, -by + 1.4, 14)
    # rocker of the battery switch hangs over the edge
    x, y, w, h = lay.IO_SWITCH
    k.box(w, h + 5, 11, "socket", x, -y + 3, 0.2)
    k.box(6, 7, 5, "socket", x, -y - 7, 3)
    lever(k, 4, 3, "red", 1)
    lever(k, 275.4, 3, "brown", -1)
    return [outline(m, f, u, shape(lay.IO, lay.IO_EDGE)), f.make(m)]


def memory(m, arts):
    f, u = Face(arts, lay.MEM, "mem"), Face(arts, lay.MEM, "mem_under")
    f.parts([r for r, _ in lay.MEM_CHIPS])
    f.axial(lay.MEM_AXIAL)
    for x, y, w, h in lay.MEM_SIPS:
        f.block(x, y, w, h, 6.4)
    lever(f.k, 4, lay.MEM_STEP[1] + 3, "brown", 1)
    lever(f.k, 275.4, 3, "yellow", -1)
    return [outline(m, f, u, shape(lay.MEM, lay.MEM_EDGE, lay.MEM_STEP)), f.make(m)]


def card_socket(k, x, y, ln, pitch=2.54, along="x", tall=13.6):
    """Edge connector, standing: two cheeks, the slot, a contact each side of it."""
    k.at(x, -y, 0, rz=90 if along == "y" else 0)
    for s in (-1, 1):
        k.box(ln, 3.3, tall, "socket", 0, s * 2.95)
        k.box(5, 9.2, tall, "socket", s * (ln / 2 - 1.2))
    k.box(ln, 2.8, 4, "socket")
    n = int((ln - 9) / pitch)
    for i in range(n):
        t = (i - (n - 1) / 2) * pitch
        for s in (-1, 1):
            c = k._add(
                [
                    (t - 0.7, s * 1.25, tall - 4),
                    (t + 0.7, s * 1.25, tall - 4),
                    (t + 0.7, s * 1.7, tall + 0.02),
                    (t - 0.7, s * 1.7, tall + 0.02),
                ]
            )
            k.poly([c, c + 1, c + 2, c + 3] if s < 0 else [c + 3, c + 2, c + 1, c], "gold")
    k.at()


def mother(m, arts):
    """Its rear edge looks to the ports, its front edge plugs into the chassis."""
    f = Face(arts, lay.MOTHER, "mother")
    w, h = lay.MOTHER.size
    pts = [(0, 7.4)]
    for x, wd in lay.MOTHER_FRONT:
        pts += [(x - wd / 2, 7.4), (x - wd / 2, 0), (x + wd / 2, 0), (x + wd / 2, 7.4)]
    pts += [(w, 7.4), (w, h), (0, h)]
    k = f.k
    for x, y, ln in lay.MOTHER_CARDS:
        card_socket(k, x, y, ln)
    for x in lay.MOTHER_SLOTS:
        card_socket(k, x, 60, 88, along="y")
        k.at(x, -107.4)
        k.box(6.4, 6, 11, "yellow", z=0.2, taper=0.6)
        k.box(3, 7, 4, "yellow", z=11)
        k.at(x, -11)
        for s in (-1, 1):
            k.wire([(s * 1.6, 0, 0), (s * 1.6, 3, 16), (s * 1.6, 8, 22)], 0.45, "silver")
    k.at()
    f.block(96, 97, 20, 5, 7)
    f.block(200, 101, 34, 3, 6)
    f.block(262, 101, 30, 3, 6)
    for x in (120, 128, 136, 144):
        k.at(x, -98)
        k.tube([(3, 0), (3, 8), (2.4, 8.6, "silver" if x % 16 else "orange")], "chip" if x % 16 else "orange", n=10)
    k.at()
    return [outline(m, f, None, pts), f.make(m)]


def video(m, arts):
    """Deflection and high voltage for the tube."""
    f = Face(arts, lay.VIDEO, "video")
    w, h = lay.VIDEO.size
    f.axial(lay.VIDEO_AXIAL)
    k = f.k
    for x in lay.VIDEO_POTS:  # trimmers along the upper edge, knobs up
        k.at(x, -5.6, 0)
        k.box(8, 6, 9, "chip", z=0)
        k.at(x, -5, 6, rx=-90)
        k.tube([(4.8, -3.6), (4.8, 3.4, "silver"), (3.4, 4.2, "chip"), (3.0, 4.2)], "chip", n=14)
        k.box(4.4, 0.8, 0.3, "silver", z=4.1)
    for x, y in ((52, 26), (70, 52)):
        k.at(x, -y - 14, 11.4)
        k.tube(
            [(8, -21, "silver"), (9.4, -20.4, "capblue"), (9.4, 17, "chip"), (9.4, 20), (8, 20.8, "silver")],
            "capblue",
            "y",
            18,
        )
        for t in (-10, 4):
            k.box(0.2, 7, 0.1, "white", 0, t, 9.36)
    k.at()
    # flyback transformer: ferrite core, potted coil, taped winding
    k.box(34, 26, 8, "chip", 30, -140, 1)
    k.box(9, 26, 34, "sigma", 16, -140, 1)
    k.box(30, 26, 7, "sigma", 30, -140, 30)
    k.at(33, -140, 9)
    k.tube([(13, 0), (13.6, 1), (13.6, 19), (12.4, 21)], "chip", n=20)
    k.tube([(14.2, 6), (14.2, 14)], "tape", n=20)
    k.at()
    k.box(24, 22, 18, "lam", 68, -112, 1)
    k.box(18, 26, 12, "tape", 68, -112, 4)
    for i in range(2):
        k.at(62 + i * 12, -148)
        k.tube([(5, 0), (5, 16, "silver"), (4.4, 16.6)], "capblue", n=14)
    k.at()
    sink = geo.prism(
        "sink", [(44, -58), (62, -58), (62, -56.6), (45.4, -56.6), (45.4, -50), (44, -50)], "z", 2, 34, m["alu"]
    )
    out = [outline(m, f, None, [(0, 0), (w, 0), (w, h), (0, h)]), sink]
    k.box(10, 4.4, 15, "chip", 53, -60.4, 12)
    k.box(28, 5.4, 9, "cream", 30, -176, 0.4)
    k.box(18, 5.4, 9, "cream", 66, -176, 0.4)
    return [*out, f.make(m)]


def supply(m, arts):
    f = Face(arts, lay.PSU, "psu_board")
    w, h = lay.PSU.size
    a, b = 58, 146
    pts = [(18, 0), (w, 0), (w, h), (18, h), (18, b), (0, b), (0, a), (18, a)]
    f.axial([("res", *q) for q in lay.PSU_RES])
    k = f.k
    for x, y, d, tall, top in lay.PSU_CANS:
        k.at(x, -y)
        r = d / 2
        body = "orange" if 58 <= x <= 90 and y > 155 else "chip"
        k.tube([(r * 0.92, 0), (r, 0.8), (r, tall - 1), (r * 0.9, tall, top)], body, n=20)
    # main transformer on its side: core, copper band, two rows of black pin bobbins
    k.at(99, -110)
    k.box(74, 66, 30, "chip", z=2, taper=1)
    k.box(75, 30, 34, "copper", z=2.6, taper=0.6)
    k.box(40, 46, 32.4, "tape", z=1)
    for s in (-1, 1):
        for i in range(8):
            k.box(6, 9, 33, "chip", -30 + i * 8.6, s * 35, 0.5, taper=0.8)
    # switching transistor on its angled plate
    k.at(154, -94)
    k.box(26, 44, 2, "lam", z=7)
    k.box(26, 2, 20, "chip", 0, -22, 0)
    k.box(26, 2, 20, "chip", 0, 22, 0)
    k.at(154, -90, 9)
    k.tube([(13, 0), (13, 1.6, "silver"), (9.6, 1.6), (9.6, 7.4), (8.8, 8.4, "silver")], "silver", n=22)
    for s in (-1, 1):
        k.at(154, -90 + s * 15, 9)
        k.tube([(3, 0), (3, 1.6), (1.6, 2.4)], "silver", n=10)
    k.at()
    for x, y, bw, bd, t, c in ((56, 72, 12, 20, 4.6, "chip"), (52, 90, 18, 14, 4.6, "chip"), (125, 176, 27, 13, 17, "sigma"), (134, 175, 5, 12, 18, "white"),
                               (106, 206, 5, 13, 11, "blue"), (94, 206, 5, 13, 11, "blue"), (62, 226, 40, 50, 34, "lam"), (112, 238, 28, 20, 22, "cream"),
                               (142, 222, 22, 26, 26, "tape"), (134, 220, 9, 24, 29, "lam"), (152, 220, 5, 26, 24, "chip"), (112, 212, 6, 16, 12, "white"),
                               (90, 24, 11, 6, 9, "cream"), (165, 107, 5, 10, 12, "cream"), (42, 204, 5, 18, 16, "silver"), (32, 198, 4, 4, 6, "blue"), (32, 204, 4, 4, 6, "blue"),
                               (178, 28, 9, 21, 11, "sigma"), (104, 40, 24, 8, 7, "chip")):  # fmt: skip
        k.box(bw, bd, t, c, x, -y, 0.3)
    k.box(26, 34, 2, "winding", 62, -226, 33.4)
    for s in (-1, 1):
        k.box(3, 38, 3, "tape", 62 + s * 6, -226, 33.6)
    for x, y in ((98, 222), (108, 222)):  # toroid chokes
        k.at(x, -y, 9, ry=90)
        k.tube([(5, -3.6), (8.4, -3.2, "copper"), (8.4, 3.2), (5, 3.6, "chip")], "chip", n=16)
    for x, y in ((112, 40), (138, 44), (152, 44)):
        k.at(x, -y, 5, rz=90)
        k.tube([(2.4, -8), (3.6, -7.6), (3.6, 7.6), (2.4, 8)], "blueres", "x", 12)
    for y in (58, 80):  # trimmers whose shafts reach through the rear plate
        k.at(174, -y, 9, ry=90)
        k.tube([(6.6, -5), (7, -4.4, "silver"), (7, 4.4), (4, 5, "brown")], "silver", n=16)
    k.at()
    runs = (((70, 192, 3), (86, 186, 14), (104, 190, 3), "kwire"), ((122, 192, 3), (144, 190, 14), (150, 176, 3), "kwire"), ((146, 226, 8), (158, 200, 26), (172, 206, 22), "wwire"),
            ((150, 236, 6), (160, 222, 22), (172, 222, 20), "kwire"), ((58, 172, 26), (76, 162, 32), (92, 176, 28), "wwire"))  # fmt: skip
    V = geo.Vector
    out = [outline(m, f, None, pts), f.make(m)]
    for *run, col in runs:
        out.append(swatch(geo.tube("wire", [V((x, -y, z)) for x, y, z in run], 1.3, m["print"], 6, 5), arts[col]))
    return out


def stand(parts, loc, rot):
    for p in parts:
        geo.move(p, loc, rot)
    return parts


def smooth(pts, per=5):
    """Catmull-Rom through the points, for wires."""
    out = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for s in range(per + (i == len(pts) - 2)):
            t = s / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return out
