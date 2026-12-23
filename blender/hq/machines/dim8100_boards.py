"""Circuit boards inside the Dell Dimension 8100 and what stands on them, from the places in dim8100_layout.py.
Sources: dim8100.sources.md, "Inside"."""

import math

import geo

from machines import dim8100_case as case
from machines import dim8100_layout as lay
from machines import ibm5160_boards as kits

ROOM = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
MAIN = ((0, 0, -1), (0, 1, 0), (1, 0, 0))  # a runs up, h to the rear, parts look to -X
CARD = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # a runs to the front, h to the open side, parts look down
MAIN_AT = (lay.BOARD_X, lay.Y0, lay.Z0)


class Kit(kits.Kit):
    def __init__(self, arts, origin=(0, 0, 0), axes=ROOM):
        super().__init__({"xt": arts["dim"]}, origin, axes)

    def bx(self, x0, x1, y0, y1, z0, z1, col, **faces):
        """Box by its limits; faces: xn, xp, yn, yp, zn, zp = colour, print, or None for an open side."""
        q = {
            "xn": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), "xp": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
            "yn": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), "yp": ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
            "zp": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), "zn": ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)),
        }  # fmt: skip
        for side, pts in q.items():
            c = faces.get(side, col)
            if c is None:
                continue
            if c in self.rects:
                self.quad(pts, c)
            else:
                n = self._add(pts)
                self.poly([n, n + 1, n + 2, n + 3], c)

    def band(self, path, rect, w):
        """Ribbon cable: path = (point, direction of its width); printed across, both faces."""
        pts = kits.smooth([p for p, _ in path], 6)
        side = [v.normalized() * (w / 2) for v in kits.smooth([s for _, s in path], 6)]
        u0, v0, u1, v1 = self.rects[rect][0]
        u = (u0 + u1) / 2
        for lift in (0.0, 0.8):
            rows = []
            for i, (p, s) in enumerate(zip(pts, side, strict=True)):
                d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
                out = d.cross(s).normalized() * lift
                rows.append(self._add([p - s + out, p + s + out]))
            for a, b in zip(rows, rows[1:], strict=False):
                q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q if lift else q[::-1], uv if lift else uv[::-1])

    def twist(self, pts, r, cols, turns=9, n=3):
        """Leads twisted round each other."""
        path = kits.smooth(pts, 7)
        for j, col in enumerate(cols):
            q = []
            for i, p in enumerate(path):
                d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                s = d.cross(geo.Vector((0.3, 0.9, 0.2))).normalized()
                t = 2 * math.pi * (turns * i / len(path) + j / len(cols))
                q.append(p + (s * math.cos(t) + s.cross(d) * math.sin(t)) * r * 1.2)
            self.wire(q, r, col, n + 1)


def sheet(k, b, pts):
    """Board 1.6 mm thick, printed on both sides; component side at z = 0."""
    edge = {"board": "pcbd", "sblive": "pcby"}.get(b.name, "pcbg")
    for z, name in ((0.0, b.name), (-1.6, b.name + "_b")):
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (x / b.w if z == 0 else 1 - x / b.w), v0 + (v1 - v0) * y / b.h) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def header(k, i):
    n, col, ln = i["n"], i["col"], i["n"] * 2.54
    if col == "bare":
        k.box(ln, 5, 2.4, "black")
    else:  # shroud with its notch
        w, d = ln + 6, 8.6
        k.box(w, d, 2.6, col)
        for s in (-1, 1):
            k.box(1.3, d, 9, col, x=s * (w - 1.3) / 2)
        k.box(w, 1.2, 9, col, y=(d - 1.2) / 2)
        for s in (-1, 1):
            k.box(w / 2 - 2.5, 1.2, 9, col, x=s * (w / 4 + 1.2), y=-(d - 1.2) / 2)
    for j in range(n):
        for y in (-1.27, 1.27):
            k.box(0.64, 0.64, 8.2, "gold", x=(j - (n - 1) / 2) * 2.54, y=y)


def stand(k, b):
    """Everything that rises from the board."""
    for i in b.items:
        kind, w, d = i["kind"], i["w"], i["d"]
        k.at(i["a"], i["h"], 0, i.get("turn") or 0)
        if kind == "box":
            k.at(i["a"], i["h"], 0)
            if i.get("turn") == -90 and w != d:
                w, d = d, w
            name = f"ic:{b.name}:{i['text'][0]}" if i["text"] else None
            k.box(w, d, i["z"], i["col"], z=i["lift"], top=name, taper=0.25 if i["z"] < 4 else 0)
        elif kind == "can":
            top = i["top"]
            r, z = i["d"] / 2, i["z"]
            k.tube(
                [(r * 0.95, 0), (r, 0.8), (r * 0.94, 1.5), (r, 2.1), (r, z - 0.5), (r * 0.86, z, top)],
                i["col"],
                "z",
                14 if r > 3 else 10,
            )
        elif kind in ("pci", "agp", "rimm", "vrmslot"):
            h = {"pci": 14.0, "agp": 14.4, "rimm": 12.0, "vrmslot": 13.5}[kind]
            col = {"pci": "cream", "agp": "agp", "rimm": "black", "vrmslot": "black"}[kind]
            ln = d - 15 if kind == "rimm" else d
            k.box(w, ln, h, col, top=kind)
            if kind == "rimm":
                for s in (-1, 1):  # nylon latches
                    k.box(w, 7.5, 13, "black", y=s * (d / 2 - 4))
                    k.box(4.4, 5, 20, "nylon", y=s * (d / 2 - 3.6))
                    k.box(4.4, 3.4, 4, "nylon", y=s * (d / 2 - 0.6), z=18)
            if kind == "agp":  # retention pads at both ends
                for s in (-1, 1):
                    k.box(12, 13, 3, "black", y=s * (d / 2 + 8))
        elif kind == "socket":
            k.box(w, d, 3.8, "ivory", top="socket")
            k.box(9, d - 4, 6.4, "ivory", x=w / 2 + 3)
            k.lead(
                [(-w / 2 - 1.6, -d / 2 + 5, 4), (-w / 2 - 1.6, d / 2 - 2, 4), (-w / 2 + 3, d / 2 + 1, 4)],
                0.9,
                "steel",
                6,
            )
        elif kind == "clamp":  # frame that holds the cooler
            k.box(w, 5, 11, "black")
            for s in (-1, 1):
                k.box(8, 11, 24, "black", x=s * (w / 2 - 7), taper=1.5)
                k.box(11, 13, 4, "black", x=s * (w / 2 - 7))
                k.at(i["a"] + s * (w / 2 - 20), i["h"], 11).tube([(3, 0), (3, 1.4), (1.8, 2.2)], "steel", "z", 10)
                k.at(i["a"], i["h"], 0)
        elif kind == "mch":  # black cooler over the bridge, set square to the chip
            k.box(w, d, 1.2, "bga")
            k.box(37, 37, 5, "black", z=1.2)
            for j in range(10):
                k.box(1.3, 37, 19, "black", x=(j - 4.5) * 3.9, z=6)
            for s in (-1, 1):
                k.lead([(0, s * 1.4, 8), (0, s * 19, 8), (0, s * 25, 2), (0, s * 27, 0.5)], 0.7, "steel", 6)
            k.lead([(0, -18, 8), (0, 18, 8)], 0.7, "steel", 6)
        elif kind == "atx":
            n = i["n"]
            ln, wd = n * 4.2 + 1.6, 9.8
            k.box(wd, ln, 1.6, "nylon")
            for s in (-1, 0, 1):
                k.box(1.0, ln, 11.5, "nylon", x=s * (wd - 1) / 2)
            for j in range(n + 1):
                k.box(wd, 0.9, 11.5, "nylon", y=(j - n / 2) * 4.2)
            for j in range(n):
                for s in (-1, 1):
                    k.box(1, 1, 8, "gold", x=s * 2.2, y=(j - (n - 1) / 2) * 4.2)
        elif kind == "header":
            header(k, i)
        elif kind == "battery":
            k.tube([(12.6, 0), (12.6, 3.6), (10.6, 3.6)], "black", "z", 24)
            for s in (-1, 1):
                k.box(5, 4, 5.8, "black", y=s * 11.4)
        elif kind == "db25":  # D-shells of the parallel and the serial port on one moulding
            k.box(w, d - 6, 33, "magenta", y=-3)
            for j in range(13):
                k.box(0.8, 8, 0.8, "steel", x=(j - 6) * 2.77, y=-d / 2 - 1, z=30)
                k.box(0.8, 0.8, 30, "steel", x=(j - 6) * 2.77, y=-d / 2 - 5)
            for s in (-1, 1):
                k.box(9, d - 4, 34.4, "steel", x=s * (w / 2 - 8), y=-1)
        elif kind == "coil":
            for j in range(12):
                t = 2 * math.pi * j / 12
                k.at(i["a"] + 4 * math.cos(t), i["h"] + 4 * math.sin(t), 0.2, math.degrees(t)).box(
                    5.4, 1.6, 6.4, "copper", taper=0.7
                )
        elif kind == "clip":
            k.box(3.2, d, 0.6, "steel")
            k.box(3.2, 1, 7, "steel", y=d / 2 - 2)
            k.box(3.2, 8, 0.8, "steel", y=d / 2 - 6, z=6.4)
    k.at()
    for a, h, turn, col, tall in b.small:
        if tall and col != "pad":
            u, v = (0.95, 0.5) if turn else (0.5, 0.95)
            k.box(2 * u, 2 * v, 0.55, "solder", x=a, y=h)
            k.box(1.04, 1.04, 0.85, col, x=a, y=h)


def mainboard(m, arts):
    b = lay.main()
    k = Kit(arts, MAIN_AT, MAIN)
    (sa, sh), w, h = lay.STEP, b.w, b.h
    k.at()
    sheet(k, b, [(0, 0), (w, 0), (w, h), (sa, h), (sa, sh), (0, sh)])
    stand(k, b)
    return k.make("bits_main", m["inside"])


def card(m, arts, which, slot):
    b = {"geforce": lay.graphics, "sblive": lay.sound, "modem": lay.modem}[which]()
    z = case.SLOT_Z[slot] + lay.CARD_DZ
    k = Kit(arts, (lay.CARD_X, lay.CARD_Y, z), CARD)
    k.at()
    pts = [(0, b.low)]
    for n, (x0, x1) in enumerate(b.edge):
        pts += [
            (x0, b.low if n == 0 else b.gold),
            (x0, 0.8),
            (x0 + 0.8, 0),
            (x1 - 0.8, 0),
            (x1, 0.8),
            (x1, b.gold if n + 1 < len(b.edge) else b.low),
        ]
    pts += [(b.w, b.low), (b.w, b.h), (0, b.h)]
    sheet(k, b, pts)
    stand(k, b)
    if which == "geforce":
        k.at(5.5, 21.3, 0).box(15, 31, 12.4, "blue")
    if which == "sblive":
        for h, c in ((88, "jyellow"), (78.7, "jblue"), (69.6, "jpink"), (60.3, "jgreen"), (51.2, "black")):
            k.at(5.6, h, 0).box(15.4, 8.8, 11, c)
        k.at(4.6, 25.1, 0).box(13, 39, 12.2, "orange")
        for s in (-1, 1):
            k.at(4.6, 25.1 + s * 17, 0).box(14, 6, 12.8, "steel")
    k.at(4, b.h - 4, 0).box(9, 6, 1.2, "steel")  # lug of the bracket and its screw
    k.at(5, b.h - 4, 1.2).tube([(2.4, 0), (2.4, 0.9), (1.5, 1.6)], "steel", "z", 10)
    return k.make("bits_" + which, m["inside"])


def cooler(m, arts):
    """Sixteen plates lying one above the other, thick at their ends, on a copper-free aluminium base."""
    b = lay.main()
    a, h = b.mm(*lay.CPU)
    k = Kit(arts, MAIN_AT, MAIN).at(a, h, 0)
    k.box(72, 86, 7, "alu", z=9.2)
    for j in range(16):
        x = (j - 7.5) * 4.6
        if j == 15:
            k.box(0.9, 86, 47, "alu", x=x + 0.6, z=16.2)
        k.box(0.9, 62, 46.6, "alu", x=x, z=16.2)
        k.box(3.6, 60, 14, "aludark", x=x + 2.3 if j < 15 else x - 2.3, z=16.2)
        for s in (-1, 1):
            k.box(2.6, 11.5, 47, "alu", x=x, y=s * 37.2, z=16.2)
    for s in (-1, 1):  # spring clips at both sides
        k.box(20, 2, 26, "aludark", y=s * 44.6, z=10)
        k.box(28, 5, 2.4, "aludark", y=s * 45.4, z=34)
    return k.make("bits_cooler", m["inside"])


def cpu(m, arts):
    a, h = lay.main().mm(*lay.CPU)
    k = Kit(arts, MAIN_AT, MAIN).at(a, h, 0)
    k.box(53.3, 53.3, 1.6, "pcbg", z=5.2, top="cpu", floor=True)
    k.box(28.6, 28.6, 2.2, "steel", z=6.8)
    n = k.rects["cpu"][0]
    u = [n[0] + (n[2] - n[0]) * t for t in (12.2 / 53, 40.8 / 53)]
    v = [n[1] + (n[3] - n[1]) * t for t in (12.2 / 53, 40.8 / 53)]
    k.quad(
        [(-14.3, -14.3, 9.02), (14.3, -14.3, 9.02), (14.3, 14.3, 9.02), (-14.3, 14.3, 9.02)], (u[0], v[0], u[1], v[1])
    )
    for i in range(20):  # every other pin of the outer rows
        for j in range(20):
            if max(abs(i - 9.5), abs(j - 9.5)) > 6:
                k.box(0.6, 0.6, 1.3, "gold", x=(i - 9.5) * 2.5, y=(j - 9.5) * 2.5, z=3.9)
    return k.make("bits_cpu", m["inside"])


def vrm(m, arts):
    """Regulator board standing in its own slot: ridged heat sink above, capacitors below."""
    a, h = lay.main().mm(*lay.VRM)
    k = Kit(arts, MAIN_AT, MAIN).at(a, h, 0)
    x0, x1, z0, z1 = -0.8, 0.8, 6.0, 63.0
    k.bx(x0, x1, -50, 50, z0, z1, "pcbg", xn="vrm")
    k.bx(x1, x1 + 5, -46, 46, 20, 62, "alu")
    for j in range(5):
        k.bx(x1 + 5 + j * 2.0, x1 + 5.9 + j * 2.0, -46, 46, 24, 64.6, "alu")
    k.bx(x1 + 5, x1 + 14, -46, 46, 24, 30, "alu")
    for j in range(8):
        keep = k.m
        k.m = keep @ kits.Matrix.Translation((x0, -40.5 + j * 11.4, 52))
        k.tube([(4.0, -10.5, "steel"), (4.0, -10.4), (4.0, -0.5), (3.6, 0)], "purple" if j % 3 else "orange", "x", 12)
        k.m = keep
    for j in range(6):
        k.bx(x0 - 4.4, x0, -44 + j * 16, -34 + j * 16, 31, 41, "chip")
    return k.make("bits_vrm", m["inside"])


def rimm(m, arts, slot, blank=False, name="rimm"):
    a, h = lay.main().mm(lay.RIMMS[slot], 228.5)
    k = Kit(arts, MAIN_AT, MAIN).at(a, h, 0)
    face = "module_blank" if blank else "module"
    k.bx(-0.65, 0.65, -66.6, 66.6, 4.6, 39.5, "pcbg", xn=face, xp=face)
    if not blank:
        for s in (-1, 1):
            x = sorted((s * 0.65, s * 3.6))
            k.bx(*x, -61, 61, 13.5, 39, "blue", **{"xp" if s > 0 else "xn": "ram"})
    return k.make("bits_" + name, m["inside"])
