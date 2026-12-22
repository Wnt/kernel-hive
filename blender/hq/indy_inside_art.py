"""Printed boards, chip markings and warning labels inside the Indy: one colour atlas."""

import random

import art
import indy_layout as lay

K = 10  # pixels a millimetre on the boards
SIZE = 4096
CHIP, LEG, SILK = (38, 38, 41), (164, 164, 158), (206, 208, 198)
MASK = {"main": (50, 52, 43), "gfx": (56, 48, 40), "cpu": (24, 60, 50)}
PLAIN = {"red": (142, 30, 34), "wht": (222, 220, 208), "sil": (176, 176, 170), "blk": (30, 30, 32),
         "org": (222, 78, 34), "cap": (214, 134, 38)}  # fmt: skip


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


class Painter:
    def __init__(self, board, mask, seed):
        self.b, self.mask = board, mask
        w, h = (round(v * K) for v in board.size)
        self.im = art.Image.new("RGB", (w, h), mask)
        self.d = art.ImageDraw.Draw(self.im)
        self.rng = random.Random(seed)
        self.used = []

    def rect(self, cx, cy, w, h):
        x, y = self.b.uv(cx, cy)
        s = self.b.k * K / 2
        return x * K - w * s, y * K - h * s, x * K + w * s, y * K + h * s

    def free(self, r, gap=3):
        return not any(
            r[0] < u[2] + gap and u[0] < r[2] + gap and r[1] < u[3] + gap and u[1] < r[3] + gap for u in self.used
        )

    def routing(self, n):
        """Bundles of copper under the solder mask and a field of vias."""
        w, h, r = *self.im.size, self.rng
        for _ in range(n):
            x, y, tint = r.randrange(w), r.randrange(h), mix(self.mask, (150, 88, 60), r.uniform(0.15, 0.5))
            lanes, a, b, c = (
                r.randint(2, 9),
                r.randint(60, 420),
                r.choice((-1, 1)) * r.randint(12, 60),
                r.randint(40, 300),
            )
            flat = r.random() < 0.5
            for i in range(lanes):
                o = i * 7
                p = [(0, o), (a, o), (a + abs(b), o + b), (a + abs(b) + c, o + b)]
                self.d.line([(x + q, y + s) if flat else (x + s, y + q) for q, s in p], fill=tint, width=2)
        pitch = 19
        for gy in range(8, h, pitch):
            for gx in range(8, w, pitch):
                if r.random() < 0.34:
                    self.d.ellipse((gx - 3, gy - 3, gx + 3, gy + 3), fill=mix(self.mask, (176, 170, 148), 0.8))
                    self.d.point((gx, gy), fill=(20, 20, 18))

    def ref(self, x, y, s, px=15):
        self.d.text((x, y), s, font=art.font("Nimbus Sans", px), fill=SILK)

    def legs(self, r, sides, pitch=6.5, out=11):
        x0, y0, x1, y1 = r
        if "v" in sides:
            n = int((x1 - x0 - 8) / pitch)
            for i in range(n):
                x = x0 + 5 + (x1 - x0 - 10) * (i + 0.5) / n
                self.d.line((x, y0 - out, x, y1 + out), fill=LEG, width=3)
        if "h" in sides:
            n = int((y1 - y0 - 8) / pitch)
            for i in range(n):
                y = y0 + 5 + (y1 - y0 - 10) * (i + 0.5) / n
                self.d.line((x0 - out, y, x1 + out, y), fill=LEG, width=3)

    def lines(self, r, rows, ink=(190, 190, 184), upright=None):
        x0, y0, x1, y1 = r
        w, h = x1 - x0, y1 - y0
        turn = h > w * 1.25 if upright is None else upright
        if turn:
            w, h = h, w
        tile = art.Image.new("RGBA", (round(w), round(h)), (*ink, 0))
        d = art.ImageDraw.Draw(tile)
        big = rows[0] in ("LSI", "Bt", "PHILIPS", "DALLAS", "VAC", "CRYSTAL", "SIEMENS")
        y = h * 0.16
        for i, s in enumerate(rows):
            px = h * (0.2 if big and i == 0 else 0.105) if h > 90 else h * 0.62 / len(rows)
            f = art.font("Nimbus Sans:bold", px)
            if f.getlength(s) > w * 0.86:
                px *= w * 0.86 / f.getlength(s)
                f = art.font("Nimbus Sans:bold", px)
            d.text((w * 0.12, y), s, font=f, fill=(*ink, 255))
            if s == "LSI":
                d.rectangle(
                    (w * 0.12 - 6, y - 4, w * 0.12 + f.getlength(s) + 6, y + px * 1.12), outline=(*ink, 255), width=3
                )
            y += px * 1.3
        tile = tile.rotate(90, expand=True) if turn else tile
        self.im.paste(tile, (round(x0), round(y0)), tile)

    def part(self, p):
        cx, cy, w, h, _, kind, rows = p
        r = self.rect(cx, cy, w, h)
        if kind in ("qfp", "so", "sov", "dip", "prom"):
            long_h = h > w
            sides = {"qfp": "vh", "so": "h" if long_h else "v", "sov": "v"}.get(kind, "v")
            wide = kind in ("dip", "prom")
            self.legs(r, sides, 25 if wide else (6 if kind == "qfp" else 9), 8 if wide else 10)
            self.d.rectangle(r, fill=CHIP)
            self.d.rectangle([r[0] + 3, r[1] + 3, r[2] - 3, r[3] - 3], outline=(52, 52, 55), width=2)
            if w > 30 and h > 24:
                self.d.ellipse((r[0] + 9, r[3] - 19, r[0] + 19, r[3] - 9), fill=(22, 22, 24))
        elif kind == "lab":
            self.d.rectangle(r, fill=(228, 226, 216))
        elif kind == "bar":
            self.d.rounded_rectangle(r, 12, fill=(222, 158, 40))
            up = r[3] - r[1] > r[2] - r[0]
            a, b = (r[1], r[3]) if up else (r[0], r[2])
            q = a + 40
            while q < b - 40:
                t = self.rng.choice((2, 3, 5))
                self.d.rectangle(
                    (r[0] + 9, q, r[2] - 9, q + t) if up else (q, r[1] + 9, q + t, r[3] - 9), fill=(40, 32, 20)
                )
                q += t + self.rng.choice((3, 4, 7))
        else:
            self.d.rectangle(r, fill=PLAIN[kind])
        if kind == "prom":
            q = (r[0] + 110, r[1] + 12, r[2] - 110, r[3] - 12)
            self.d.rounded_rectangle(q, 14, fill=(232, 231, 224))
            self.lines(q, rows, (48, 48, 50))
        elif rows:
            dark = kind in ("lab", "wht")
            self.lines(r, rows, (60, 60, 64) if dark else (220, 205, 200) if kind == "red" else (182, 182, 176))
        self.used.append([r[0] - 12, r[1] - 12, r[2] + 12, r[3] + 12])

    def caps(self, spots):
        for x, y in spots:
            r = self.rect(x, y, 24, 15)
            self.d.rectangle([r[0] - 5, r[1] + 5, r[2] + 5, r[3] - 5], fill=LEG)
            self.d.rectangle(r, fill=PLAIN["cap"])
            self.d.rectangle([r[0], r[1], r[0] + 8, r[3]], fill=(150, 84, 26))
            self.used.append(list(r))

    def smalls(self, n):
        """Unlabelled resistors, capacitors and their silk-screened names in the gaps."""
        r, w, h = self.rng, *self.im.size
        for _ in range(n):
            x, y = r.randrange(20, w - 60), r.randrange(20, h - 60)
            up, a, b = r.random() < 0.5, *r.choice(((18, 10), (18, 10), (26, 14)))
            q = [x, y, x + (b if up else a), y + (a if up else b)]
            if not self.free(q, 5):
                continue
            body = r.choice(((34, 34, 36), (34, 34, 36), (150, 128, 96), (120, 116, 108)))
            self.d.rectangle(q, fill=LEG)
            self.d.rectangle([q[0], q[1] + 5, q[2], q[3] - 5] if up else [q[0] + 5, q[1], q[2] - 5, q[3]], fill=body)
            if r.random() < 0.4:
                self.ref(q[2] + 4, q[1] - 2, f"{r.choice('RRC')}{r.randint(1, 180)}", 13)
            self.used.append(q)

    def ring(self, x, y, rad, inner=(190, 186, 170)):
        u, v = (c * K for c in self.b.uv(x, y))
        self.d.ellipse((u - rad, v - rad, u + rad, v + rad), fill=inner)
        self.used.append([u - rad, v - rad, u + rad, v + rad])

    def socket(self, x, y, w, h, kind):
        r = self.rect(x, y, w, h)
        self.legs((r[0] + 14, r[1], r[2] - 14, r[3]), "v", 12.7, 14)
        self.d.rectangle(r, fill=(22, 22, 24))
        n, gold = 48 if kind == "gio" else 25, (206, 168, 88)
        for i in range(n):
            u = r[0] + 40 + (r[2] - r[0] - 80) * (i + 0.5) / n
            for v in (0.33, 0.67):
                q = r[1] + (r[3] - r[1]) * v
                self.d.rectangle(
                    (u - 2, q - 7, u + 2, q + 7) if kind == "gio" else (u - 3, q - 3, u + 3, q + 3), fill=gold
                )
        self.used.append([r[0], r[1] - 14, r[2], r[3] + 14])

    def edge(self, tint=(150, 118, 60)):
        self.d.rectangle((0, 0, self.im.width - 1, self.im.height - 1), outline=tint, width=7)


def main_board():
    p = Painter(lay.MAIN, MASK["main"], 4)
    p.routing(420)
    for x in lay.SIMM_X:
        y0, y1 = lay.SIMM_Y
        r = p.rect(x, (y0 + y1) / 2, 30, y1 - y0)
        p.d.rectangle(r, fill=mix(p.mask, (0, 0, 0), 0.25))
        p.used.append(list(r))
    for s in lay.MAIN_SOCKETS:
        p.socket(*s[:4], s[5])
    p.used.append(list(p.rect(752, 690, 164, 46)))
    p.used.append(list(p.rect(1140, 128, 960, 70)))
    for q in lay.MAIN_PARTS:
        p.part(q)
    p.caps(lay.MAIN_CAPS)
    for x, y in (*lay.MAIN_POSTS, *lay.MAIN_SCREWS):
        p.ring(x, y, 44)
    p.smalls(2600)
    p.edge()
    return p.im


def gfx_board():
    p = Painter(lay.GFX, MASK["gfx"], 11)
    p.routing(300)
    for x, y, w in lay.GFX_SOCKETS:
        p.socket(x, y, w, 24, "gio")
    for q in lay.GFX_PARTS:
        p.part(q)
    p.caps(lay.GFX_CAPS)
    for x, y in (*lay.GFX_POSTS, *lay.GFX_SCREWS):
        p.ring(x, y, 40)
    u, v = (c * K for c in lay.GFX.uv(1285, 620))
    for a, b in ((30, 10), (10, 30)):
        p.d.rectangle((u - a, v - b, u + a, v + b), fill=(226, 226, 220))
    u, v = (c * K for c in lay.GFX.uv(1003, 97))
    p.d.text((u, v), "SiliconGraphics", font=art.font("Nimbus Sans:bold:italic", 30), fill=SILK)
    p.d.text((u, v + 32), "Computer Systems", font=art.font("Nimbus Sans:bold", 18), fill=SILK)
    p.d.text((180, 1628), "ASSY NO: 030", font=art.font("Nimbus Sans", 24), fill=SILK)
    p.smalls(1500)
    p.edge()
    return p.im


def cpu_board():
    p = Painter(lay.CPU, MASK["cpu"], 23)
    p.routing(60)
    for row in range(6):  # the soldered side of the two processor connectors
        for i in range(40):
            u, v = 150 + i * 13.6, 72 + row * 16 + (row // 2) * 14
            p.d.ellipse((u - 5, v - 5, u + 5, v + 5), fill=(178, 178, 166))
    p.used.append([130, 50, 710, 220])
    p.d.text(
        (130, 8), "Silicon Graphics Inc   Copyright 1994   Made in USA", font=art.font("Nimbus Sans", 24), fill=SILK
    )
    for q in lay.CPU_PARTS:
        p.part(q)
    p.caps(lay.CPU_CAPS)
    p.ring(676, 777, 42)
    p.ring(943, 779, 42)
    p.smalls(700)
    p.edge((70, 110, 80))
    return p.im


def under(size, mask, seed):
    """Solder side at 4 pixels a millimetre."""
    r, (w, h) = random.Random(seed), (round(v * 4) for v in size)
    im = art.Image.new("RGB", (w, h), mask)
    d = art.ImageDraw.Draw(im)
    for _ in range(260):
        x, y, n = r.randrange(w), r.randrange(h), r.randint(20, 160)
        d.line((x, y, x + n, y) if r.random() < 0.5 else (x, y, x, y + n), fill=mix(mask, (150, 100, 64), 0.4), width=2)
    for y in range(6, h, 9):
        for x in range(6, w, 9):
            if r.random() < 0.36:
                d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(170, 168, 154))
    return im


def simm():
    """Side of a 72-pin SIMM, 108 x 25.4 mm: eight chips and the gold edge."""
    im = art.Image.new("RGB", (1080, 254), (30, 74, 52))
    d = art.ImageDraw.Draw(im)
    for i in range(72):
        x = 40 + i * 13.9 + (12 if i > 35 else 0)
        d.rectangle((x, 226, x + 9, 253), fill=(204, 166, 84))
    for i in range(8):
        x = 40 + i * 126
        for k in range(10):
            d.rectangle((x + 8 + k * 11, 34, x + 12 + k * 11, 196), fill=LEG)
        d.rectangle((x, 46, x + 118, 184), fill=CHIP)
        for k, s in enumerate(("TOSHIBA", "TC5117400")):
            d.text((x + 10, 80 + k * 28), s, font=art.font("Nimbus Sans:bold", 20), fill=(178, 178, 172))
    return im


def warning():
    """The power supply's yellow label, 68 x 172 mm, reading up the long side."""
    im = art.Image.new("RGB", (1376, 544), (24, 24, 24))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, 1359, 527), 24, fill=(244, 200, 22))
    head, body = art.font("Nimbus Sans:bold", 27), art.font("Nimbus Sans", 18)
    left = (
        ("CAUTION!", "HAZARDOUS AREA", "DO NOT REMOVE THIS COVER\nTRAINED SERVICE PEOPLE ONLY.\nNO SERVICEABLE COMPONENTS INSIDE."),
        ("ATTENTION!", "ZONE DANGEREUSE", "NE PAS OUVRIR LES COUVERCLES SOUS AUCUN PRETEXTE.\nRESERVE AU PERSONNEL AUTORISE.\nIL N'Y A PAS DE COMPOSANTS QUI PUISSENT ETRE\nENTRETENUS PAR L'UTILISATEUR."),
        ("VORSICHT!", "GEFAHRENZONE", "ABDECKUNGEN UNTER KEINEN UMSTANDEN ABNEHMEN.\nZUTRITT NUR FUR AUSGEBILDETES PERSONAL.\nES SIND KEINE VOM BENUTZER WARTBAREN BAUTEILE VORHANDEN."),
    )  # fmt: skip
    right = (
        ("ATTENZIONE!", "PERICOLO", "NON APRIRE IL COPERCHIO IN NESSUN CASO.\nSOLO PERSONALE ADDESTRATO.\nNON CI SONO COMPONENTI CHE POSSONO ESSERE\nSOTTOPOSTI A SERVIZIO DALL'UTENTE."),
        ("PRECAUCION!", "AREA PELIGROSA", "LAS CUBIERTAS NO DEBEN ABRIRSE BAJO\nNINGUNA CIRCUNSTANCIA.\nSOLO PERSONAL DE MANTENIMIENTO CUALIFICADO."),
    )  # fmt: skip
    for x, col in ((44, left), (712, right)):
        y = 34
        for a, b, t in col:
            d.text((x, y), a, font=head, fill=(20, 20, 20))
            d.text((x + 610 - head.getlength(b), y), b, font=head, fill=(20, 20, 20))
            d.multiline_text((x, y + 32), t, font=body, fill=(20, 20, 20), spacing=3)
            y += 58 + 22 * (t.count("\n") + 1)
    d.multiline_text((250, 456), "NOTE: FOR SAFETY CONSIDERATIONS, POWER SUPPLY MUST\nBE INSTALLED IN COMPUTER BEFORE POWER IS CONNECTED.", font=body, fill=(20, 20, 20), spacing=3)  # fmt: skip
    return im.rotate(90, expand=True)


def bars(d, x, y, w, h, seed):
    r, q = random.Random(seed), x
    while q < x + w:
        t = r.choice((3, 3, 5, 8))
        d.rectangle((q, y, q + t, y + h), fill=(24, 24, 26))
        q += t + r.choice((3, 5, 7))


def rating():
    """The power supply's rating label, 42 x 99 mm. Its serial number is left blank."""
    im = art.Image.new("RGB", (990, 420), (234, 234, 230))
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, px, bold=False):
        d.text((x, y), s, font=art.font("Nimbus Sans" + (":bold" if bold else ""), px), fill=(24, 24, 26))

    t(24, 18, "SONY", 58, True)
    t(230, 24, "MODEL NO.  APS-81", 26)
    t(24, 84, "(TOTAL 171W)   PART NO.  8-68-1179-31", 25)
    t(24, 118, "OUTPUT   +5VDC/25A   +3.3VDC/7A", 25)
    t(24, 150, "5VAUX/20mA   +12VDC/4.5A   -12VDC/0.75A", 25)
    t(24, 212, "SGI P/N:", 40)
    bars(d, 210, 190, 430, 84, 3)
    t(250, 280, "*060-0008-001*", 28)
    t(24, 340, "S/N:", 40)
    bars(d, 330, 322, 260, 70, 8)
    t(780, 40, "UL   CSA", 38, True)
    t(780, 110, "LEVEL 3", 20)
    d.rectangle((780, 150, 900, 205), outline=(24, 24, 26), width=4)
    t(795, 156, "TÜV", 44, True)
    t(760, 330, "MADE IN JAPAN", 24)
    return im.rotate(90, expand=True)


def disk():
    """Top label of the 3.5-inch disk."""
    im = art.Image.new("RGB", (520, 300), (226, 227, 224))
    d = art.ImageDraw.Draw(im)
    for i, (s, px) in enumerate(
        (("IBM", 60), ("DCAS-32160", 40), ("CAPACITY: 2 GB   SCSI", 28), ("5V 330mA   12V 200mA", 26))
    ):
        d.text((24, 16 + i * 56), s, font=art.font("Nimbus Sans:bold", px), fill=(28, 28, 32))
    bars(d, 24, 244, 300, 40, 5)
    return im.resize((416, 240), art.Image.LANCZOS)


def ribbon():
    im = art.Image.new("RGB", (512, 64), (152, 154, 156))
    d = art.ImageDraw.Draw(im)
    for i in range(50):
        x = i * 10.24
        d.rectangle((x, 0, x + 3, 64), fill=(108, 110, 114))
    d.rectangle((0, 0, 9, 64), fill=(170, 34, 40))
    return im


def galvanised(path, n=1024):
    """Tileable zinc bloom: soft grey crystals of a few millimetres, 180 mm a tile."""
    import numpy as np

    rng = np.random.default_rng(6)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
    out = np.full((n, n), 205.0)
    for lo, hi, gain in ((2, 9, 4), (40, 90, 4), (100, 240, 5)):
        h = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * ((f >= lo) & (f <= hi))).real
        out += gain * np.clip(h / h.std(), -2, 2)
    g = np.clip(out, 0, 255).astype("uint8")
    art.Image.fromarray(np.dstack([g, g, g])).save(path)


def artwork(a):
    galvanised(f"{a}/galv.png")
    at = art.Atlas(SIZE, SIZE, (40, 40, 40, 255), 8)
    out = {}
    pics = (("main", main_board()), ("cpu", cpu_board()), ("gfx", gfx_board()), ("warning", warning()),
            ("rating", rating()), ("under", under((210, 210), MASK["main"], 2)), ("simm", simm()), ("disk", disk()),
            ("ribbon", ribbon()))  # fmt: skip
    for name, pic in pics:
        out[name] = at.add(pic.convert("RGBA"))
    for name, c in (("chip", CHIP), ("white", (222, 218, 200)), ("cream", (226, 218, 192)), ("gold", (206, 168, 88)), ("green", (24, 86, 60)),
                    ("rwire", (178, 34, 40)), ("kwire", (28, 28, 30)), ("ywire", (222, 176, 40)),
                    ("bwire", (38, 92, 168)), ("wwire", (214, 212, 204))):  # fmt: skip
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        q = 6 / SIZE
        out[name] = (u0 + q, v0 + q, u1 - q, v1 - q)
    at.im.convert("RGB").save(f"{a}/indy_boards.png")
    return out
