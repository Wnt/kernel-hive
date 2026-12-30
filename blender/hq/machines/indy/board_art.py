"""The Indy's circuit boards drawn face by face from the tables in `indy_layout`."""

import base64
import json
import math
import os
import random
import struct

import art
from machines.indy import layout as lay
import sgi_art

TOP, UNDER, SS = 9.5, 5.0, 2  # pixels a millimetre in the atlas, oversampling while drawing
CHIP, LEG, SILK, GOLD = (43, 43, 46), (158, 160, 157), (214, 218, 210), (206, 168, 88)
MASK = {"main": (38, 64, 54), "gfx": (34, 68, 60), "cpu": (36, 68, 62)}
RIM = {"main": (78, 98, 62), "gfx": (44, 112, 72), "cpu": (78, 98, 62)}
PLAIN = {"relay": (150, 40, 34), "cream": (222, 220, 206), "coil": (186, 186, 180), "black": (34, 34, 36), "ferrite": (62, 60, 60),
         "orange": (232, 96, 34), "cap": (222, 150, 48), "blue": (120, 186, 214), "xtal": (196, 180, 142), "tant": (52, 54, 58),
         "res": (50, 48, 48), "tab": (44, 44, 47)}  # fmt: skip
SHINY = {"coil", "xtal"}
POINTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json")))


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


def rows(name, key, fmt):
    raw = base64.b64decode(POINTS[name][key])
    return [struct.unpack_from("<" + fmt, raw, i) for i in range(0, len(raw), struct.calcsize("<" + fmt))]


class Painter:
    """Draws one face of a board in millimetres. `metal` is the same picture for the
    material: white where bare metal shines."""

    def __init__(self, board, name, ppm, points, seed):
        self.k, self.mask, self.rim, self.pts = ppm * SS, MASK[name], RIM[name], points
        self.out = tuple(round(v * ppm) for v in board.size)
        self.w, self.h = board.size
        size = (self.out[0] * SS, self.out[1] * SS)
        self.im = art.Image.new("RGB", size, self.mask)
        self.metal = art.Image.new("L", size, 0)
        self.d, self.m = art.ImageDraw.Draw(self.im), art.ImageDraw.Draw(self.metal)
        self.rng = random.Random(seed)

    def box(self, x, y, w, h):
        k = self.k
        return ((x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k)

    def rect(self, x, y, w, h, fill, r=0.0, shine=0, **kw):
        q = self.box(x, y, w, h)
        self.d.rounded_rectangle(q, r * self.k, fill=fill, **kw)
        self.m.rounded_rectangle(q, r * self.k, fill=shine)

    def disc(self, x, y, r, fill, shine=0):
        q = self.box(x, y, 2 * r, 2 * r)
        self.d.ellipse(q, fill=fill)
        self.m.ellipse(q, fill=shine)

    def line(self, pts, fill, w):
        self.d.line(
            [(x * self.k, y * self.k) for x, y in pts], fill=fill, width=max(1, round(w * self.k)), joint="curve"
        )

    def text(self, x, y, s, mm, rot=0, ink=SILK, bold=True, centre=True, fit=None):
        """`mm` is the height of the capitals; `rot` turns anticlockwise."""
        f = art.font("Nimbus Sans" + (":bold" if bold else ""), max(6, mm * self.k * 1.39))
        w = f.getlength(s)
        if fit and w > fit * self.k:
            f = art.font("Nimbus Sans" + (":bold" if bold else ""), max(5, mm * self.k * 1.39 * fit * self.k / w))
        x0, y0, x1, y1 = f.getbbox(s)
        tile = art.Image.new("L", (x1 - x0 + 4, y1 - y0 + 4), 0)
        art.ImageDraw.Draw(tile).text((2 - x0, 2 - y0), s, font=f, fill=255)
        tile = tile.rotate(rot, expand=True)
        at = (round(x * self.k - tile.width / 2), round(y * self.k - tile.height / 2))
        if not centre:
            at = (round(x * self.k), at[1])
        self.im.paste(ink, at, tile)

    # --- copper, solder, silk ---------------------------------------------

    def ground(self):
        """Rim, planes under the mask, tracks between neighbouring vias, vias."""
        k, r = self.k, self.rng
        self.d.rectangle((0, 0, self.im.width, self.im.height), fill=self.rim)
        self.d.rounded_rectangle(
            (1.2 * k, 1.2 * k, self.im.width - 1.2 * k, self.im.height - 1.2 * k), 0.8 * k, fill=self.mask
        )
        via = [(x / 10, y / 10, s) for x, y, s in rows(self.pts, "via", "HHB")] if self.pts else []
        track = mix(self.mask, (132, 150, 104), 0.3)
        cell = {}
        for x, y, _ in via:
            cell.setdefault((int(x // 8), int(y // 8)), []).append((x, y))
        for x, y, _ in via:
            if r.random() < 0.3:
                continue
            c = (int(x // 8), int(y // 8))
            near = [q for i in (-1, 0, 1, 2) for j in (-1, 0, 1, 2) for q in cell.get((c[0] + i, c[1] + j), ())]
            a, b = r.choice(near)
            dx, dy = a - x, b - y
            n = min(abs(dx), abs(dy))
            if n < 0.3 or max(abs(dx), abs(dy)) < 2.5:
                continue
            bend = (
                (x + math.copysign(n, dx), y + math.copysign(n, dy))
                if r.random() < 0.5
                else (a - math.copysign(n, dx), b - math.copysign(n, dy))
            )
            self.line([(x, y), bend, (a, b)], track, 0.2)
        for x, y, s in via:
            self.via(x, y, 0.2 + s * 0.028)

    def via(self, x, y, r):
        self.disc(x, y, r, mix((172, 158, 120), self.mask, 0.2), 150)
        self.disc(x, y, r * 0.42, mix(self.mask, (0, 0, 0), 0.6))

    def smalls(self):
        """Resistors and capacitors of a millimetre or two, where the photo shows them."""
        for x, y, w, h, kind in rows(self.pts, "small", "HHBBB"):
            x, y, w, h = x / 10, y / 10, w / 10, h / 10
            self.rect(x, y, w, h, LEG, 0.1, 200)
            body = (132, 98, 66) if kind & 1 else self.rng.choice(((40, 40, 42), (40, 40, 42), (108, 100, 88)))
            self.rect(x, y, *((w, max(0.4, h - 0.7)) if kind & 2 else (max(0.4, w - 0.7), h)), body)
        for x, y, w, h in POINTS[self.pts]["cap"]:
            self.tantalum(x, y, w, h)
        for x, y, mm, rot, s in POINTS[self.pts]["text"]:
            self.text(x, y, s, max(0.85, min(mm, 1.4)), rot, bold=False)

    def tantalum(self, x, y, w, h, col="cap"):
        wide = w > h
        self.rect(x, y, *((w + 1, h * 0.6) if wide else (w * 0.6, h + 1)), LEG, 0, 200)
        self.rect(x, y, w, h, PLAIN[col], 0.15)
        self.rect(
            *((x - w / 2 + 0.5, y, 0.7, h) if wide else (x, y - h / 2 + 0.5, w, 0.7)),
            mix(PLAIN[col], (90, 44, 10), 0.6),
        )

    def ring(self, x, y, r=2.9, hole=1.6):
        self.disc(x, y, r, (188, 188, 176), 190)
        for i in range(10):
            a = i * math.pi / 5
            self.disc(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8, 0.16, (70, 70, 60))
        self.disc(x, y, hole, (14, 14, 14))

    def hole(self, x, y, r=1.6):
        self.disc(x, y, r + 0.4, (150, 138, 84))
        self.disc(x, y, r, (14, 14, 14))

    def pins(self, x, y, nx, ny, px, py):
        for i in range(nx):
            for j in range(ny):
                a, b = x + (i - (nx - 1) / 2) * px, y + (j - (ny - 1) / 2) * py
                self.disc(a, b, min(0.62, px * 0.42, py * 0.46), (196, 198, 194), 255)
                self.disc(a - 0.1, b - 0.1, 0.2, (240, 240, 236), 255)

    def cube(self, x, y, s, rot=0):
        t = sgi_art.cube_flat(round(s * self.k), SILK).rotate(rot, expand=True)
        self.im.paste(SILK, (round(x * self.k - t.width / 2), round(y * self.k - t.height / 2)), t.getchannel("A"))

    # --- parts --------------------------------------------------------------

    def legs(self, x, y, w, h, sides, pitch, out, wide):
        """Row of legs on each side; the board between them lies in their shadow."""
        dark = mix(self.mask, (0, 0, 0), 0.62)
        for up in sides:
            ln, half = (w, h / 2) if up == "v" else (h, w / 2)
            n = max(2, int((ln - 0.6) / pitch) + 1)
            for s in (-1, 1):
                c = s * (half + out / 2)
                self.rect(*((x, y + c, ln, out) if up == "v" else (x + c, y, out, ln)), dark)
                for i in range(n):
                    t = (i - (n - 1) / 2) * pitch
                    self.rect(*((x + t, y + c, wide, out) if up == "v" else (x + c, y + t, out, wide)), LEG, 0, 170)
                foot = s * (half + out - 0.12)
                for i in range(n):
                    t = (i - (n - 1) / 2) * pitch
                    self.rect(
                        *((x + t, y + foot, wide, 0.3) if up == "v" else (x + foot, y + t, 0.3, wide)),
                        (192, 193, 188),
                        0,
                        200,
                    )

    def marking(self, x, y, w, h, rot, lines, ink):
        if not lines:
            return
        a, b = (w, h) if rot % 180 == 0 else (h, w)
        step = min(b * 0.8 / len(lines), a * 0.13 if len(lines) > 3 else b * 0.3)
        big = lines[0] in ("PHILIPS", "Bt445", "DALLAS", "CRYSTAL", "VAC", "[LSI]")
        t = math.radians(rot)
        k = self.k
        tile = art.Image.new("L", (round(a * k), round(b * k)), 0)
        d = art.ImageDraw.Draw(tile)
        v = (b - step * (len(lines) + (0.5 if big else 0))) / 2
        for i, s in enumerate(lines):
            mm = step * (0.95 if big and i == 0 else 0.56)
            boxed = s.startswith("[")
            s = s.strip("[]")
            f = art.font("Nimbus Sans:bold", max(5, mm * k * 1.39))
            wide = f.getlength(s)
            if wide > a * 0.84 * k:
                f = art.font("Nimbus Sans:bold", max(5, mm * k * 1.39 * a * 0.84 * k / wide))
            x0, y0, x1, y1 = f.getbbox(s) if s else (0, 0, 0, 0)
            u = a * 0.12 * k + (0.4 * k if boxed else 0)
            d.text((u, v * k - y0), s, font=f, fill=255)
            if boxed:
                d.rectangle(
                    (u - 0.45 * k, v * k - 0.4 * k, u + x1 + 0.45 * k, v * k + (y1 - y0) + 0.4 * k),
                    outline=255,
                    width=max(1, round(0.22 * k)),
                )
            v += step * (1.5 if big and i == 0 else 1)
        tile = tile.rotate(math.degrees(t), expand=True)
        self.im.paste(ink, (round(x * k - tile.width / 2), round(y * k - tile.height / 2)), tile)

    def part(self, p):
        x, y, w, h, _, kind, rot, lines = p
        kind, _, sub = kind.partition(":")
        ink = (176, 178, 174)
        if kind == "box":
            if sub in ("cap", "tant"):
                self.tantalum(x, y, w, h, sub)
            elif sub == "tab":
                self.rect(x, y - 0.6, w, h, PLAIN["coil"], 0.2, 230)
                self.rect(x, y + 0.6, w, h - 1.2, PLAIN[sub], 0.2)
            else:
                if sub in ("orange", "ferrite", "blue", "res"):
                    self.rect(x, y, *((w + 0.7, h * 0.86) if w > h else (w * 0.86, h + 0.7)), LEG, 0, 200)
                self.rect(x, y, w, h, PLAIN[sub], 0.3, 170 if sub in SHINY else 0)
                if sub in SHINY:
                    self.rect(x, y, w - 0.9, h - 0.9, mix(PLAIN[sub], (255, 255, 255), 0.22), 0.5, 150)
            ink = {"relay": (226, 200, 192), "black": ink, "res": SILK, "ferrite": ink, "tant": ink}.get(
                sub, (74, 72, 70)
            )
        else:
            pitch, out, wide = {"qfp": (0.5 if w * h > 700 else 0.65, 1.5, 0.27), "plcc": (1.27, 0.7, 0.6), "so": (1.27, 1.35, 0.46),
                                "ssop": (0.65, 1.1, 0.3), "tsop": (0.8, 1.5, 0.36), "dip": (2.54, 1.0, 1.2)}[kind]  # fmt: skip
            sides = sub or ("v" if kind == "dip" else "vh")
            span = 2.6 if kind == "qfp" else 0
            self.legs(x, y, w - span, h - span, "", pitch, out, wide)
            for s in sides:
                a, b = (w - span, h) if s == "v" else (w, h - span)
                self.legs(x, y, a, b, s, pitch, out, wide)
            q = self.k * 0.13
            c = self.box(x, y, w + 2 * out + 0.9, h + 2 * out + 0.9)
            for u, v, su, sv in ((c[0], c[1], 1, 1), (c[2], c[1], -1, 1), (c[0], c[3], 1, -1), (c[2], c[3], -1, -1)):
                self.d.line([(u + su * self.k, v), (u, v), (u, v + sv * self.k)], fill=SILK, width=max(1, round(q)))
            self.disc(x - w / 2 - out * 0.7, y + h / 2 + out * 0.8, 0.4, SILK)
            self.rect(x, y, w, h, CHIP, 0.25)
            self.rect(x, y, w - 0.7, h - 0.7, mix(CHIP, (90, 90, 94), 0.16), 0.3)
            dot = (math.cos(math.radians(rot + 225)), -math.sin(math.radians(rot + 225)))
            e = 0.42 - min(0.1, 1.2 / max(w, h))
            if w > 6 and h > 6:
                self.disc(
                    x + math.copysign(w * e, dot[0]), y + math.copysign(h * e, dot[1]), min(0.8, h * 0.07), (30, 30, 32)
                )
            if kind == "qfp" and w > 25:
                for u, v in ((-1, -1), (1, -1), (1, 1)):
                    self.disc(x + u * w * 0.41, y + v * h * 0.41, 0.8, mix(CHIP, (90, 90, 94), 0.05))
        self.marking(x, y, w, h, rot, lines if kind != "dip" or lines[0] != "PROM" else (), ink)

    def label(self, q):
        x, y, w, h, kind, s = q
        paper = (232, 232, 226)
        if kind == "bar":
            up = h > w
            self.rect(x, y, w, h, (236, 166, 32), 1)
            n, p = max(w, h), -max(w, h) / 2 + 1
            while p < n * 0.12:
                t = self.rng.choice((0.16, 0.16, 0.3, 0.44))
                self.rect(
                    *((x - w * 0.16, y + p, w * 0.5, t) if up else (x + p, y - h * 0.16, t, h * 0.5)), (44, 34, 16)
                )
                p += t + self.rng.choice((0.2, 0.3, 0.5))
        elif kind == "silver":
            self.rect(x, y, w, h, (206, 210, 210), 0)
        else:
            self.rect(x, y, w, h, paper, 0.9 if kind in ("prom", "hand") else 0.3)
            if kind == "stamp":
                a, b = s.split(" ")
                self.disc(x, y, min(w, h) * 0.42, (52, 52, 58))
                self.disc(x, y, min(w, h) * 0.37, paper)
                self.text(x, y - 1.3, a, 1.9, 0, (52, 52, 58))
                self.text(x, y + 2, b, 1.6, 0, (52, 52, 58))
            elif s:
                for i, t in enumerate(s.split(" ")):
                    self.text(
                        x,
                        y + (i - (len(s.split(" ")) - 1) / 2) * 3.4,
                        t,
                        2.0 if kind != "prom" else 1.9,
                        0,
                        (70, 70, 74),
                        bold=kind == "text",
                        fit=w * 0.9,
                    )

    def empty(self, q):
        """Place whose chip was never fitted: tinned pads, outline and the holes inside."""
        x, y, w, h, n = q
        square = abs(w - h) < 3
        for s in (-1, 1):
            for i in range(n):
                t = (i - (n - 1) / 2) * (w - 1.6) / n
                self.rect(x + t, y + s * (h / 2 + 1), (w - 1.6) / n * 0.55, 1.7, (176, 184, 184), 0, 220)
                if square:
                    self.rect(x + s * (w / 2 + 1), y + t, 1.7, (h - 1.6) / n * 0.55, (176, 184, 184), 0, 220)
        self.d.rectangle(self.box(x, y, w, h), outline=SILK, width=max(1, round(0.16 * self.k)))
        for i in range(int(w / 1.6)):
            for j in range(int(h / 1.6)):
                if self.rng.random() < 0.4:
                    self.via(x + (i + 0.5) * 1.6 - w / 2, y + (j + 0.5) * 1.6 - h / 2, 0.36)

    def socket(self, x, y, w, h, kind):
        n, black = (48, (30, 31, 34)) if kind == "gio" else (round(w / 2.9), (30, 31, 34))
        if kind == "gio":
            self.legs(x, y, w - 2, h, "v", 1.27, 1.7, 0.5)
        self.rect(x, y, w, h, black, 0.2)
        if kind == "gio":
            self.rect(x, y, w - 1.4, h - 2.2, (12, 12, 13))
            for i in range(n):
                u = x + (i - (n - 1) / 2) * (w - 4) / n
                for v in (-0.9, 0.9):
                    self.rect(u, y + v, 0.5, 1.0, (150, 124, 82), 0, 190)
        else:
            self.rect(x, y, w - 2.4, h - 2.2, (14, 14, 15))
            for i in range(n):
                for v in (-1.27, 1.27):
                    self.rect(x + (i - (n - 1) / 2) * 2.54, y + v, 0.66, 0.66, GOLD, 0, 235)

    def silk(self, items):
        for x, y, rot, s, mm in items:
            self.text(x, y, s.strip("*"), mm, rot, bold=s.startswith("*"))

    def done(self):
        """A little unevenness, then down to the size of the atlas."""
        import numpy as np

        im = np.asarray(self.im.resize(self.out, art.Image.LANCZOS)).astype(float)
        n = np.random.default_rng(3).standard_normal(im.shape[:2])
        im = np.clip(im * (1 + 0.022 * n[..., None]), 0, 255).astype("uint8")
        return art.Image.fromarray(im), self.metal.resize(self.out, art.Image.LANCZOS)


def main_board():
    p = Painter(lay.MAIN, "main", TOP, "main", 4)
    p.ground()
    for x in lay.SIMM_X:
        y0, y1 = lay.SIMM_Y
        p.rect(x, (y0 + y1) / 2, 7.4, y1 - y0, mix(p.mask, (0, 0, 0), 0.45))
    for e in lay.MAIN_EMPTY:
        p.empty(e)
        x, y = e[:2]
        p.d.polygon([(a * p.k, b * p.k) for a, b in ((x - 1.2, y + 0.9), (x + 1.2, y + 0.9), (x, y - 1.2))], fill=SILK)
    p.smalls()
    for q in lay.MAIN_PARTS:
        p.part(q)
    for q in lay.MAIN_LABELS:
        p.label(q)
    for s in lay.MAIN_SOCKETS:
        p.socket(*s[:4], s[5])
    for q in (*lay.MAIN_POSTS, *lay.MAIN_SCREWS):
        p.ring(*q)
    p.cube(*lay.MAIN_CUBE, 90)
    p.silk([(x, y, r, s, 1.3) for x, y, r, s in lay.MAIN_SILK] + [(214.4, 171.6, 0, "ASSY NO 030-", 1.2)])
    p.rect(228, 171.6, 13, 2.6, (226, 226, 220), 0.4)
    p.text(228, 171.6, "8123-014", 1.4, 0, (60, 60, 60))
    return p.done()


def main_under():
    p = Painter(lay.MAIN, "main", UNDER, "mainb", 8)
    p.ground()
    for q in lay.MAIN_PINS:
        p.pins(*q)
    p.smalls()
    for q in lay.MAIN_UNDER:
        p.part(q)
    for x, y, *_ in lay.MAIN_EMPTY:
        p.empty((x, lay.MAIN.size[1] - y, 22 if x > 240 or x < 230 else 3.6, 8.4, 28 if x > 240 or x < 230 else 5))
    for x, y in (*lay.MAIN_POSTS, *lay.MAIN_SCREWS):
        p.ring(x, lay.MAIN.size[1] - y)
    return p.done()


def gfx_board():
    p = Painter(lay.GFX, "gfx", TOP, "gfx", 11)
    p.ground()
    p.smalls()
    for q in lay.GFX_PARTS:
        p.part(q)
    for q in lay.GFX_LABELS:
        p.label(q)
    for s in lay.GFX_SOCKETS:
        p.socket(*s[:4], s[5])
    for q in (*lay.GFX_RINGS, *lay.GFX_POSTS):
        p.ring(*q)
    for q in lay.GFX_HOLES:
        p.hole(*q)
    x, y, s = lay.GFX_CROSS
    p.rect(x, y, s, s / 3, (226, 230, 224))
    p.rect(x, y, s / 3, s, (226, 230, 224))
    p.cube(*lay.GFX_CUBE)
    p.silk(lay.GFX_SILK)
    return p.done()


def gfx_under():
    p = Painter(lay.GFX, "gfx", UNDER, "gfxb", 12)
    p.ground()
    p.smalls()
    for q in lay.GFX_UNDER_EMPTY:
        p.empty(q)
    for q in lay.GFX_PINS:
        p.pins(*q)
    for q in lay.GFX_UNDER:
        p.part(q)
    for q in lay.GFX_UNDER_LABELS:
        p.label(q)
    for s in lay.GFX_UNDER_SOCKETS:
        p.socket(*s[:4], s[5])
    x, y = 83, lay.GFX.size[1] - 62.4
    p.rect(x, y, 6, 2, (226, 230, 224))
    p.rect(x, y, 2, 6, (226, 230, 224))
    return p.done()


def cpu_board():
    p = Painter(lay.CPU, "cpu", TOP, "cpu", 23)
    p.ground()
    for row in range(8):  # plated holes of the two processor connectors
        for i in range(39 if row % 2 else 40):
            y = 3.6 + (row % 4) * 1.9 + (8.9 if row > 3 else 0)
            p.disc(22.4 + (i + (row % 2) / 2) * 1.24, y, 0.56, (150, 148, 126), 200)
            p.disc(22.4 + (i + (row % 2) / 2) * 1.24, y, 0.34, (56, 60, 52), 60)
    p.smalls()
    for q in lay.CPU_PARTS:
        p.part(q)
    for q in lay.CPU_LABELS:
        p.label(q)
    for q in lay.CPU_RINGS:
        p.ring(*q, 3.4, 1.7)
    for q in lay.CPU_HOLES:
        p.hole(*q)
    p.cube(*lay.CPU_CUBE)
    p.silk(lay.CPU_SILK)
    return p.done()


def cpu_under():
    p = Painter(lay.CPU, "cpu", UNDER, None, 24)
    p.ground()
    for q in lay.CPU_PINS:
        p.pins(*q)
    for s in lay.CPU_UNDER_SOCKETS:
        p.socket(*s[:4], s[5])
    for q in lay.CPU_UNDER:
        p.part(q)
    r = p.rng
    for i in range(17):  # the soldered pins of the ceramic processor package
        for j in range(17):
            if 3 < i < 13 and 3 < j < 13:
                if i % 3 == 0 and j % 3 == 0:
                    p.rect(44.8 + (i - 8) * 2.54, 73.7 + (j - 8) * 2.54, 2.2, 1.1, (124, 104, 78), 0, 60)
                continue
            p.disc(44.8 + (i - 8) * 2.54, 73.7 + (j - 8) * 2.54, 0.6, (196, 198, 194), 255)
    for q in lay.CPU_HOLES:
        p.hole(q[0], lay.CPU.size[1] - q[1])
    for _ in range(420):
        p.via(r.uniform(4, 85), r.choice((r.uniform(5, 48), r.uniform(98, 104))), 0.3)
    return p.done()
