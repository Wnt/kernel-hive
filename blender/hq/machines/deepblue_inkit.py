"""Shapes for the inside of Deep Blue: boards with the parts that deepblue_inlay.py lists, fans, sheet metal with holes, plugs and flat cables."""

import math

import geo
from geo import Matrix, Vector

from machines import deepblue_inlay as plan
from machines import deepblue_layout as lay
from machines.deepblue_shape import Sheet

W, H, L = lay.BODY
SLOT = 7  # the node that comes apart: left column of the fifth drawer from the top
X0 = -lay.THIN[0] / 2 - 0.4 + 8 - W / 2
Z0 = lay.ROWS[4] + 6
STAND = Matrix(
    ((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))
)  # a card on edge along the depth, its parts looking to the right


def lean(way, tol):
    """The same way with only the corners that its bends need."""
    a, b = way[0], way[-1]
    if len(way) < 3:
        return [a, b]
    e = (b - a).normalized()
    far, k = max(((v - a - e * (v - a).dot(e)).length, i) for i, v in enumerate(way))
    return [a, b] if far < tol else lean(way[: k + 1], tol)[:-1] + lean(way[k:], tol)


class Inner(Sheet):
    def __init__(self, arts):
        super(Sheet, self).__init__(arts["dbi_flat"], {k: (v[0],) for k, v in arts["dbi"].items()})

    def poly(self, idx, col):
        """Wide faces of plated sheet carry its picture, not one flat colour."""
        if col == "zinc" and len(idx) == 4:
            a, b, c = (self.v[i] for i in idx[:3])
            if min((b - a).length, (c - b).length) > 50:
                u0, v0, u1, v1 = self.rects["sheet"][0]
                col = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                if (b - a).length < (c - b).length:
                    col = col[1:] + col[:1]
        super().poly(idx, col)

    def wire(self, pts, r=0.35, col="pin", n=4):
        pts = [Vector(p) for p in pts]
        super().wire(lean(pts, 0.35) if len(pts) > 5 else pts, r, col, n)

    def node(self):
        return self.at(lay.FRAMES["left"] + X0, lay.Y0 - lay.FACE, Z0)

    def tray(self):
        return self.at(lay.FRAMES["left"], lay.Y0 - lay.FACE, lay.SWITCH_Z)

    def inset(self, x, y, z, stand=False):
        """Goes on in the frame of a board whose lower left corner is at (x, y, z); returns what `self.m` was."""
        old = self.m
        self.m = old @ Matrix.Translation((x, y, z)) @ (STAND if stand else Matrix.Identity(4))
        return old

    # --- boards ---------------------------------------------------------------------------------------------------------------------
    def plate_uv(self, name, w, h, pts, z, flip=False):
        """Flat outline in the plane of the board, with the picture `name` that covers w x h."""
        u0, v0, u1, v1 = self.rects[name][0]
        pts = pts[::-1] if flip else pts
        uv = [(u0 + (u1 - u0) * ((w - u if flip else u) / w), v0 + (v1 - v0) * v / h) for u, v in pts]
        n = self._add([(u, v, z) for u, v in pts])
        self.poly(list(range(n, n + len(pts))), uv)

    def bare(self, name, w, h, outline=None, under="board", t=1.6, holes=()):
        """A board: face at z = 0, its back a picture or a colour."""
        pts = outline or [(0, 0), (w, 0), (w, h), (0, h)]
        self.plate_uv(name, w, h, pts, 0)
        if under in self.rects:
            self.plate_uv(under, w, h, pts, -t, True)
        else:
            n = self._add([(u, v, -t) for u, v in reversed(pts)])
            self.poly(list(range(n, n + len(pts))), under)
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            n = self._add([(*a, -t), (*b, -t), (*b, 0), (*a, 0)])
            self.poly([n, n + 1, n + 2, n + 3], "edge")

    def populated(self, name, **kw):
        w, h, parts, _ = plan.BOARDS[name]
        self.bare(name, w, h, **kw)
        for kind, u, v, a, b, _, *more in parts:
            getattr(self, "p_" + kind)(u, v, a, b, *more)
        for u, v, up, col in plan.small(name):
            a, b = (1.2, 2.2) if up else (2.2, 1.2)
            self.box(a, b, 0.9, col, u, v, 0)

    def carded(self, name, under, w, h, tongue):
        """A plug-in card: its foot is the tongue with the contacts, in two parts."""
        a, b, n = tongue
        g, e = a + (b - a) * n, plan.EDGE
        self.populated(name, outline=[(0, e), (a, e), (a, 1), (a + 1, 0), (g - 1, 0), (g - 1, e), (g + 1, e), (g + 1, 0), (b - 1, 0), (b, 1), (b, e), (w, e), (w, h), (0, h)], under=under)  # fmt: skip

    def p_so(self, u, v, a, b):
        self.box(a, b, 2.3, "chip", u, v, 0.2, "t_so" if a > b else "chip2", 0.25)

    def p_qfp(self, u, v, a, b):
        self.box(a, b, 3.2, "chip", u, v, 0.3, "t_qfp", 0.4)

    def p_plcc(self, u, v, a, b):
        self.box(a + 2.4, b + 2.4, 4.6, "cream", u, v, 0)
        self.box(a - 1.4, b - 1.4, 1.0, "chip", u, v, 4.6, "t_plcc", 0.3)

    def p_tcm(self, u, v, a, b):
        self.box(a, b, 1.4, "ceramic", u, v, 1.2)
        self.box(a - 2, b - 2, 3.0, "steel2", u, v, 2.6, "t_tcm", 0.8)

    def p_pga(self, u, v, a, b):
        self.box(a + 1, b + 1, 3.4, "dark", u, v, 0)
        self.box(a, b, 3.0, "ceramic", u, v, 3.8, "t_chess")
        self.box(21, 21, 0.9, "gold", u, v, 6.8)
        self.box(19.6, 19.6, 0.5, "steel2", u, v, 7.7, None, 0.3)

    def p_osc(self, u, v, a, b):
        self.box(a, b, 0.8, "steel2", u, v, 0.2)
        self.box(a - 1.6, b - 1.6, 5.0, "bright", u, v, 1.0, None, 0.6)

    def p_tant(self, u, v, a, b):
        self.box(a, b, 3.4, "tant", u, v, 0.1, None, 0.3)

    def p_can(self, u, v, a, b):
        old = self.inset(u, v, 0)
        r = a / 2
        self.tube(
            [(r, 0.3), (r, 1.4), (r * 0.93, 1.9), (r, 2.6), (r, b - 0.6), (r * 0.84, b, "steel2")], "sleeve", "z", 14
        )
        self.m = old

    def p_coil(self, u, v, a, b):
        self.box(a, b + 1, 1.2, "dark", u, v, 0)
        self.rod(0, v, b / 2 + 1.2, b / 2 - 1.4, u - a / 2, u + a / 2, "fin", "x", 10)
        for i in range(7):
            x = u + (i - 3) * a / 8.4
            self.rod(0, v, b / 2 + 1.2, b / 2, x - a / 22, x + a / 22, "copper", "x", 10)

    def trough(self, u, v, a, b, h, col, floor, wall=1.3, deep=0.7):
        """Shrouded connector: rim, inner walls, a floor with a picture of the contacts."""
        z1, z0 = h, h * (1 - deep)

        def r(q, z):
            return [(u + sx * (a / 2 - q), v + sy * (b / 2 - q), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

        n = self._add(r(0, 0) + r(0, z1) + r(wall, z1) + r(wall, z0))
        for k in (0, 4, 8):
            for i in range(4):
                j = (i + 1) % 4
                self.poly([n + k + i, n + k + j, n + k + 4 + j, n + k + 4 + i], col)
        q = [n + 12, n + 13, n + 14, n + 15]
        if floor in self.rects:
            u0, v0, u1, v1 = self.rects[floor][0]
            uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            tall = self.long[floor] != (a > b)
            self.poly(q, uv[1:] + uv[:1] if tall else uv)
        else:
            self.poly(q, floor)

    long = {"p_dark": True, "p_white": True, "c_white": False, "c_dark": False}

    def p_hdr(self, u, v, a, b, col, h):
        self.trough(u, v, a, b, h, col, "p_white" if col == "white" else "p_dark")
        if col == "dark" and max(a, b) > 36:  # latches at both ends
            for s in (-1, 1):
                x, y = (u + s * (a / 2 + 1.6), v) if a > b else (u, v + s * (b / 2 + 1.6))
                self.box(3 if a > b else 5, 5 if a > b else 3, h + 5, "fin", x, y, 0, None, 0.4)

    def p_cells(self, u, v, a, b, col, h):
        self.trough(u, v, a, b, h, col, "c_white" if col == "white" else "c_dark", 1.0, 0.25)

    def p_slot(self, u, v, a, b, col, h):
        self.trough(u, v, a, b, h, col, "void", a * 0.32 if a < b else b * 0.32, 0.8)
        n = int(max(a, b) / 2.54)
        for i in range(0, n, 2):
            t = (i - (n - 1) / 2) * 2.54
            for s in (-1, 1):
                x, y = (u + s * a * 0.2, v + t) if a < b else (u + t, v + s * b * 0.2)
                self.quad([(x - 0.9, y - 0.9, h + 0.05), (x + 0.9, y - 0.9, h + 0.05), (x + 0.9, y + 0.9, h + 0.05), (x - 0.9, y + 0.9, h + 0.05)], self.spot("gold"))  # fmt: skip

    def spot(self, col):
        u, v = self.uv[col]
        return (u, v, u, v)

    def p_jack(self, u, v, a, b, col, h):
        self.box(a, b, h, col, u, v, 0)
        self.box(a * 0.5, b + 1, h * 0.7, "bright", u, v, 0)

    def p_dipsock(self, u, v, a, b):
        self.box(a + 2, b + 1.4, 3.4, "dark", u, v, 0)
        self.box(a - 1.6, b, 3.4, "chip", u, v, 3.8, None, 0.4)
        self.box(a - 4, a - 2, 0.12, "white", u, v + b * 0.16, 7.2)

    def p_sink(self, u, v, a, b, n, h, along, col="fin"):
        """Heat sink on its chip."""
        self.box(a * 0.8, b * 0.8, 3, "ceramic", u, v, 0)
        self.sink(u - a / 2, u + a / 2, v - b / 2, v + b / 2, 3, h, n, along, col)

    def p_sinkchip(self, u, v, a, b):
        self.p_qfp(u, v, a, b)
        self.sink(u - a * 0.38, u + a * 0.38, v - b * 0.38, v + b * 0.38, 3.5, 12, 9, "y", "fin")

    def p_round(self, u, v, a, b, discs):
        """Cooler of round discs on a stem."""
        self.box(a * 0.9, b * 0.9, 3, "ceramic", u, v, 0.4)
        old = self.inset(u, v, 3.4)
        prof, z, r = [], 0.0, a / 2
        for _ in range(discs):
            prof += [(r, z), (r, z + 1.4), (r * 0.4, z + 1.4), (r * 0.4, z + 3.1)]
            z += 3.1
        self.tube([*prof, (r, z), (r, z + 1.4)], "alu", "z", 20)
        self.m = old

    def sink(self, x0, x1, y0, y1, z, h, n, along="y", col="fin"):
        """Block with n fins."""
        self.block(x0, x1, y0, y1, z, z + h * 0.16, col)
        z0, t = z + h * 0.16, 1.2
        for i in range(n):
            if along == "y":
                x = x0 + (x1 - x0 - t) * i / (n - 1) + t / 2
                self.box(t, y1 - y0, h * 0.84, col, x, (y0 + y1) / 2, z0)
            else:
                y = y0 + (y1 - y0 - t) * i / (n - 1) + t / 2
                self.box(x1 - x0, t, h * 0.84, col, (x0 + x1) / 2, y, z0)

    # --- sheet metal, fans, cables --------------------------------------------------------------------------------------------------
    def stud(self, x, y, z0, z1, r=2.6, col="steel2"):
        """Hexagonal post with its screw."""
        self.rod(x, y, 0, r, z0, z1, col, "z", 6)
        self.rod(x, y, 0, r * 1.1, z1 + 1.6, z1 + 3, "bright", "z", 8)

    def screws(self, *at, r=2.6):
        for x, y, z in at:
            self.rod(x, y, 0, r, z, z + 1.6, "bright", "z", 8)
            self.box(r * 1.5, 0.6, 0.06, "dark", x, y, z + 1.6)

    def fan(self, x, y, z, a, d=25.4, col="black"):
        """Fan of a mm square, face to the front at depth y: frame with a round bore, hub, seven blades, the struts behind."""
        n, r = 24, a * 0.465
        c, e = (x + a / 2, z + a / 2), a / 2

        def ring(q, y):
            return [(c[0] + q * math.cos(i * math.tau / n), y, c[1] + q * math.sin(i * math.tau / n)) for i in range(n)]

        edge = []
        for i in range(n):
            co, si = math.cos(i * math.tau / n), math.sin(i * math.tau / n)
            f = e / max(abs(co), abs(si))
            edge.append((c[0] + f * co, c[1] + f * si))
        k = self._add([(p, y, q) for p, q in edge] + ring(r, y) + ring(r, y + d) + [(p, y + d, q) for p, q in edge])
        for b in range(4):
            for i in range(n):
                j = (i + 1) % n
                g, m = k + b * n, k + ((b + 1) % 4) * n
                self.poly([g + i, g + j, m + j, m + i], col if b != 1 else "black2")
        self.rod(c[0], 0, c[1], a * 0.2, y + 3, y + d - 2, "black2", "y", 16)
        self.rod(c[0], 0, c[1], a * 0.13, y + 2.6, y + 3.1, "grey", "y", 12)
        for i in range(7):
            t0 = i * math.tau / 7
            p = [(a * 0.19, t0, y + 5), (r * 0.96, t0 + 0.2, y + 5), (r * 0.96, t0 + 0.85, y + d - 6), (a * 0.19, t0 + 0.7, y + d - 6)]  # fmt: skip
            q = [(c[0] + g * math.cos(t), yy, c[1] + g * math.sin(t)) for g, t, yy in p]
            for s in (q, q[::-1]):
                m = self._add(s)
                self.poly([m, m + 1, m + 2, m + 3], "dark" if s is q else "chip2")
        for sx in (-1, 1):
            self.box(r * 1.9, 2.4, 3, col, c[0], y + d - 1.4, c[1] - 1.5 + sx * a * 0.1)
            for sz in (-1, 1):
                self.rod(c[0] + sx * a * 0.43, 0, c[1] + sz * a * 0.43, 2.2, y - 1.2, y + 0.2, "bright", "y", 8)

    def ribbon(self, pts, wide, col="ribbon"):
        """Flat cable through the points; `wide` is the vector across it."""
        w = Vector(wide)
        u0, v0, u1, v1 = self.rects[col][0]
        v0, v1 = v0 + (v1 - v0) * 0.1, v1 - (v1 - v0) * 0.1
        path = self.smooth(pts, 4)
        for a, b in zip(path, path[1:]):
            q = [a, a + w, b + w, b]
            t = (b - a).cross(w).normalized() * 0.35
            for s, o in ((q, 0), (q[::-1], 1)):
                n = self._add([p + (t if o else -t) for p in s])
                uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                self.poly([n, n + 1, n + 2, n + 3], uv[::-1] if o else uv)

    @staticmethod
    def smooth(pts, per):
        p = [Vector(q) for q in pts]
        p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
        out = []
        for i in range(1, len(p) - 2):
            a, b, c, d = p[i - 1 : i + 3]
            for s in range(per):
                t = s / per
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))  # fmt: skip
        return [*out, p[-2]]

    def loom(self, pts, cols, r=1.5, gap=2.9, across=(1, 0, 0), per=4, ties=()):
        """Leads side by side through the same points, held by ties."""
        w = Vector(across).normalized() * gap
        for i, c in enumerate(cols):
            o = w * (i - (len(cols) - 1) / 2) + Vector((0, 0, 0.8 * (i % 2)))
            self.cord([Vector(p) + o for p in pts], r, c, 5, per)
        for i in ties:
            p, k = Vector(pts[i]), len(cols) * gap / 2 + 1
            self.block(p.x - (k if abs(w.x) > 0.1 else 2), p.x + (k if abs(w.x) > 0.1 else 2), p.y - (k if abs(w.y) > 0.1 else 2), p.y + (k if abs(w.y) > 0.1 else 2), p.z - 2.6, p.z + 3.2, "white")  # fmt: skip


__all__ = ["Inner", "geo", "W", "H", "L", "SLOT", "X0", "Z0"]
