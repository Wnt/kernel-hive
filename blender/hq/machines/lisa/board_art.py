"""The Lisa's circuit boards drawn face by face from the tables in `lisa_layout`."""

import json
import os

import art
from machines.indy import board_art as ib
from machines.indy.board_art import GOLD, LEG, mix, Painter, SILK
from machines.lisa import layout as lay

TOP, UNDER = 6.4, 3.4  # pixels a millimetre
TIN = (196, 198, 192)
MASKS = {"lisa_cpu": (28, 52, 44), "lisa_io": (38, 84, 44), "lisa_mem": (30, 62, 40), "lisa_mother": (22, 64, 48), "lisa_psu": (28, 108, 68),
         "lisa_video": (34, 62, 44)}  # fmt: skip
OLIVE = (112, 108, 34)
# body length, thickness, colour and span of the leads for the parts that lie on the board
AXIAL = {"cap": (3.8, 2.4, (62, 168, 140), 9.4), "res": (6.4, 2.4, (186, 138, 100), 11.4), "elco": (11.4, 5.6, (126, 122, 196), 17), "tin": (13, 5.2, (176, 176, 172), 18.6),
         "coil": (6.6, 2.7, (64, 112, 52), 11.4), "diode": (5, 2.4, (44, 42, 44), 11), "choke": (15, 7.4, (40, 38, 40), 20)}  # fmt: skip
BANDS = ((120, 60, 30), (190, 40, 30), (214, 120, 30), (40, 40, 40), (214, 190, 60), (110, 60, 130))

ib.POINTS.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json"))))
ib.MASK.update(MASKS)
ib.RIM.update({k: mix(v, (70, 170, 100), 0.4) for k, v in MASKS.items()})


class Lisa(Painter):
    def part(self, p):
        """The kit's chip, with the white, blue and labelled packages this machine has."""
        x, y, w, h, tall, kind, rot, lines = p
        body = {"BECKMAN": (222, 220, 210), "BOURNS": (52, 108, 190)}.get(lines[0] if lines else "")
        label = bool(lines) and lines[0].startswith("341-")
        grey = bool(lines) and (lines[0].startswith("MBM") or lines[0] == "APPLE")
        super().part((x, y, w, h, tall, kind, rot, ("PROM",) if body or label or grey or not lines else lines))
        if grey:
            self.rect(x, y, w, h, (104, 92, 100), 0.25)
            self.marking(x, y, w, h, rot, lines, (206, 200, 200))
        if body:
            self.rect(x, y, w, h, body, 0.3)
            self.marking(x, y, w, h, rot, lines, (44, 44, 48) if lines[0] == "BECKMAN" else (206, 222, 240))
        if label:
            self.rect(
                x,
                y,
                w - 1.6 if w > 8 else w,
                h * (0.78 if w > 8 else 0.94),
                (214, 190, 146) if w > 8 else (226, 224, 212),
                0.2,
            )
            self.marking(x, y, w * 0.9, h * 0.8, rot, lines, (50, 44, 40))
        self.disc(x, y - h / 2 + 0.5, 0.9 if w < 10 else 1.4, (22, 22, 24))  # the notch at leg one

    def chips(self, table):
        for row, name in table:
            self.part(row)
            x, y, w, h = row[:4]
            if name:
                self.text(x - w / 2 - 2.9, y + min(4, h * 0.1), name, 1.7 if w < 10 else 2.0, 270)

    def lead(self, kind, x, y, up):
        ln, th, col, span = AXIAL[kind]
        a = (0, span / 2) if up else (span / 2, 0)
        for s in (-1, 1):
            self.disc(x + s * a[0], y + s * a[1], 0.85, TIN, 210)
        self.rect(x, y, *((0.6, span) if up else (span, 0.6)), LEG, 0, 200)
        frame = (th + 1.4, ln + 1.8) if up else (ln + 1.8, th + 1.4)
        self.d.rectangle(self.box(x, y, *frame), outline=SILK, width=max(1, round(0.2 * self.k)))
        self.rect(x, y, *((th, ln) if up else (ln, th)), col, 0.4, 170 if kind == "tin" else 0)
        if kind in ("res", "coil"):
            for i, t in enumerate((-0.32, -0.14, 0.04, 0.3)):
                c = (206, 168, 84) if i == 3 else self.rng.choice(BANDS)
                self.rect(*((x, y + t * ln, th, 0.7) if up else (x + t * ln, y, 0.7, th)), c)
        elif kind in ("elco", "tin"):
            ink = (52, 48, 120) if kind == "elco" else (70, 70, 72)
            self.text(x, y, "10\u00b5F 16V", 1.5, 90 if up else 0, ink, fit=ln * 0.8)
            self.rect(*((x, y - ln * 0.4, th, 0.5) if up else (x - ln * 0.4, y, 0.5, th)), ink)
        elif kind == "diode":
            self.rect(*((x, y - ln * 0.32, th, 0.7) if up else (x - ln * 0.32, y, 0.7, th)), (200, 200, 196))

    def edge(self, a, b, h, pitch=2.54):
        """Bare laminate with the gold contact fingers below the board's shoulder."""
        self.rect((a + b) / 2, h - lay.EDGE / 2, b - a, lay.EDGE, (108, 104, 56))
        n = round((b - a) / pitch)
        for i in range(n):
            self.rect(a + (i + 0.5) * (b - a) / n, h - lay.EDGE / 2 - 0.4, pitch * 0.72, lay.EDGE - 0.4, GOLD, 0, 235)

    def apple(self, x, y, mm, s="apple computer inc."):
        """The word mark with the bitten apple, height of the letters in mm."""
        import apple_art

        n = round(mm * 2.3 * self.k)
        f = art.font("Nimbus Sans:bold", mm * self.k * 1.5)
        w = f.getlength(s)
        self.im.paste(SILK, (round(x * self.k - w / 2 - n), round(y * self.k - n * 0.62)), apple_art.apple_mask(n))
        self.d.text((x * self.k - w / 2, y * self.k + mm * self.k * 0.5), s, font=f, fill=SILK, anchor="ls")

    def wires(self, runs):
        for run in runs:
            pts = []
            q = [run[0], *run, run[-1]]
            for i in range(1, len(q) - 2):
                for j in range(8):
                    t = j / 8
                    pts.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
                                     for a, b, c, d in zip(q[i - 1], q[i], q[i + 1], q[i + 2], strict=True)))  # fmt: skip
            self.line([*pts, run[-1]], (44, 120, 200), 0.75)

    def blank(self, q):
        """A place without its chip: outline and two rows of tinned holes."""
        x, y, pins, name = q
        n = pins // 2
        for s in (-1, 1):
            for i in range(n):
                self.disc(x + s * 3.81, y + (i - (n - 1) / 2) * 2.54, 0.85, TIN, 210)
        self.d.rectangle(self.box(x, y, 5.4, n * 2.54), outline=SILK, width=max(1, round(0.25 * self.k)))
        self.text(x, y, name, 2, 270)


def _start(board, name, seed, edge):
    p = Lisa(board, name, TOP, name if name in ib.POINTS else None, seed)
    p.ground()
    p.edge(*edge, board.size[1])
    return p


def _fill(p, chips, axial, blanks, silk):
    for q in blanks:
        p.blank(q)
    for q in axial:
        p.lead(*q)
    p.chips(chips)
    p.silk([(x, y, r, "*" + s, mm) for x, y, r, s, mm in silk])


def _frames(p, *boxes):
    for x, y, w, h in boxes:
        p.d.rectangle(p.box(x, y, w, h), outline=SILK, width=max(1, round(0.4 * p.k)))


def cpu():
    p = _start(lay.CPU, "lisa_cpu", 5, lay.CPU_EDGE)
    _frames(p, (66, 219, 51, 12.4), (266, 217, 14.6, 3.4))
    for x in (51, 82, 140.6, 6):
        p.disc(x, 124.6 if x > 100 else 218.4, 1.8, (120, 84, 40))
    _fill(p, lay.CPU_CHIPS, lay.CPU_AXIAL, lay.CPU_EMPTY, lay.CPU_SILK)
    p.apple(140, 220, 3.6)
    p.disc(5.4, 98.6, 4.6, (232, 104, 40))
    p.text(5.4, 98.6, "A", 3, 0, (40, 30, 30))
    p.rect(273.4, 25, 6.6, 12.6, (226, 226, 220), 1)
    p.d.ellipse(p.box(270.4, 48, 12, 12), outline=(96, 128, 134), width=round(0.8 * p.k))
    p.text(270.4, 48, "E.T", 2.6, 0, (96, 128, 134))
    p.rect(13.6, 201.6, 12.4, 14, (168, 160, 146), 1.6, 190)
    p.text(13.6, 201.6, "20.37504", 1.8, 270, (60, 58, 56))
    p.rect(12.6, 182, 9, 4.4, (32, 28, 28), 0.4)
    p.wires(lay.CPU_WIRES)
    return p.done()


def io():
    p = _start(lay.IO, "lisa_io", 6, lay.IO_EDGE)
    # wide copper under the mask: the rim on the left and the converter's corner
    for x, y, w, h in (
        (4, 110, 8, 216),
        (255, 58, 48, 62),
        (120, 1.6, 236, 3.2),
        (20, 224.6, 40, 5),
        (120, 88, 220, 2.2),
        (120, 150, 200, 2),
    ):
        p.rect(x, y, w, h, OLIVE, 1)
    r = p.rng
    for _ in range(150):  # tracks run in bundles across the board
        x, y, n = r.uniform(12, 200), r.uniform(14, 220), r.randint(2, 5)
        ln = r.uniform(12, 50)
        for i in range(n):
            q = (
                [(x, y + i * 1.27), (x + ln, y + i * 1.27)]
                if r.random() < 0.75
                else [(x + i * 1.27, y), (x + i * 1.27, y + ln * 0.5)]
            )
            p.line([(min(a, 226), min(b, 219)) for a, b in q], mix(p.mask, OLIVE, 0.72), 0.34)
    for x, y, s in ib.rows("lisa_io", "via", "HHB"):
        p.via(x / 10, y / 10, 0.2 + s * 0.07)
    bx, by, bw, bh = lay.IO_BATTERY
    p.rect(bx, by, bw, bh, (44, 116, 58), 0)
    _frames(p, lay.IO_BATTERY, (175, 8.6, 50, 12.4))
    for x, y in ((264, 164), (264, 219), (226, 171), (226, 213)):
        p.disc(x, y, 3.4 if x > 230 else 2, (150, 60, 50) if x > 230 else TIN)
    for x in (204, 213, 222, 230, 239, 248, 258, 266):  # rows of unused holes
        for i in range(8):
            p.disc(x, 93.4 + i * 2.6, 0.7, TIN, 200)
    _fill(p, lay.IO_CHIPS, lay.IO_AXIAL, (), lay.IO_SILK)
    p.rect(217, 65.6, 18, 31, (26, 26, 28), 0.4)
    for y in (57.4, 73.4):
        p.rect(217, y, 11, 11, p.mask)
    for s in (-1, 1):
        for i in range(12):
            p.rect(217 + s * 7.6, 65.6 + (i - 5.5) * 2.54, 1.5, 1.3, (120, 112, 90), 0, 160)
    p.apple(50, 223, 3.6)
    p.rect(175.4, 69, 2.6, 20, (222, 222, 210), 0.2)
    p.rect(222, 201.6, 3.6, 22, (222, 222, 210), 0.2)
    p.rect(243.4, 23, 32, 9, (176, 34, 46), 1.4)
    for i in range(30):
        p.rect(228 + i * 1.05, 23, 0.4, 9, (120, 20, 32))
    p.rect(251, 9.6, 24, 11.4, (34, 34, 38), 0.6)
    p.text(251, 9.6, "\u21e8  \u21e8", 4, 0, (190, 190, 190))
    p.disc(163.6, 153.6, 3, (196, 90, 50))
    for x, y, w, h in lay.IO_SMALL:
        p.rect(x, y, w, h, (46, 42, 40), 0.6)
    for x, y, w, h, _ in lay.IO_CANS:
        p.rect(x, y, w, h, (176, 174, 166), 1, 200)
        p.text(x, y, "NYMPH", 1.8, 0, (70, 70, 70))
    p.rect(272.6, 44, 6, 14, (228, 228, 222), 0.4)
    p.wires(lay.IO_WIRES)
    return p.done()


def mem():
    p = Lisa(lay.MEM, "lisa_mem", TOP, None, 7)
    p.ground()
    r = p.rng
    for y in (28, 56, 86, 115.6, 146):  # power planes between the rows
        for a, b in ((8, 106), (168, 276)):
            p.rect((a + b) / 2, y - 1, b - a, 5.4, OLIVE, 1)
    p.rect(3, 90, 6, 124, OLIVE, 1)
    p.rect(277, 90, 4.8, 124, OLIVE, 1)
    p.rect(137, 88, 56, 130, mix(p.mask, (12, 34, 28), 0.7), 1)
    for _ in range(120):
        x, y = r.uniform(110, 160), r.uniform(24, 146)
        p.line([(x, y), (x + r.uniform(-5, 5), y + 8), (x + r.uniform(-5, 5), y + 14)], mix(p.mask, OLIVE, 0.6), 0.32)
    for _ in range(560):
        p.via(r.uniform(6, 274), r.uniform(29, 150), r.uniform(0.35, 0.6))
    p.edge(*lay.MEM_EDGE, lay.MEM.size[1], 3.9)
    _frames(p, (56, 91, 100, 121), (222, 91, 108, 121), (238, 7.6, 42, 9.6), (244, 19.4, 15, 3.6))
    _fill(p, lay.MEM_CHIPS, lay.MEM_AXIAL, lay.MEM_EMPTY, lay.MEM_SILK)
    p.rect(261, 20, 13, 7, (228, 228, 222), 0.8)
    for x, y, w, h in lay.MEM_SIPS:
        p.rect(x, y, w, h, (206, 206, 200), 0.2)
    for x, y in ((226, 7.6), (256, 7.6)):
        p.disc(x, y, 1.6, (120, 84, 40))
    word = Lisa(lay.Board((62, 9), (0, 0, 0)), "lisa_mem", TOP, None, 1)  # the word mark reads upwards
    word.d.rectangle((0, 0, word.im.width, word.im.height), fill=(0, 0, 0))
    word.apple(33, 5, 4)
    t = word.im.rotate(90, expand=True).convert("L").point(lambda v: 255 if v > 120 else 0)
    p.im.paste(SILK, (round(131.6 * p.k), round(84 * p.k)), t)
    return p.done()


def mother():
    p = Lisa(lay.MOTHER, "lisa_mother", 5.0, None, 9)
    p.ground()
    r, track = p.rng, mix(p.mask, (70, 130, 80), 0.5)
    for i in range(40):
        p.line([(6 + i * 1.6, 8), (6 + i * 1.6, 106)], track, 0.4)
    for i in range(46):
        x = 104 + i * 3.4
        p.line([(x, 8), (x, 100)], track, 0.4)
    for _ in range(260):
        p.via(r.uniform(4, 362), r.uniform(4, 108), r.uniform(0.35, 0.6))
    for x, w in lay.MOTHER_FRONT:
        p.rect(x, 3.6, w, 7.2, (108, 104, 56))
        n = round(w / 3.96)
        for i in range(n):
            p.rect(x + (i - (n - 1) / 2) * 3.96, 3.6, 2.9, 7.2, GOLD, 0, 235)
    p.rect(96, 97, 20, 5, (214, 160, 50), 0.4)
    p.rect(200, 101, 34, 3, (206, 206, 200), 0.3)
    p.rect(262, 101, 30, 3, (206, 206, 200), 0.3)
    for x in (120, 128, 136, 144):
        p.disc(x, 98, 3, (196, 112, 54) if x % 16 else (120, 120, 116))
    p.silk([(110, 92, 0, "*I/O", 3), (82, 104, 0, "*J10 VIDEO OUT", 1.8), (40, 109, 0, "*I/O EXPANSION", 2.4), (270, 66, 0, "*CPU", 2.6), (290, 30, 0, "*MEMORY", 2.6)]
           + [(x, 110, 0, f"*{i + 1}", 2.6) for i, x in enumerate((10, 33, 56))])  # fmt: skip
    return p.done()


def under(board, name, chips, axial, step=None, edge=None, pitch=2.54):
    """Solder side: the legs of every part, mirrored."""
    w, h = board.size
    p = Lisa(board, name, UNDER, None, 14)
    p.ground()
    r = p.rng
    if name in ib.POINTS:
        spots = [(x / 10, y / 10) for x, y, _ in ib.rows(name, "via", "HHB")]
    else:
        spots = [(r.uniform(6, w - 6), r.uniform(24, h - 14)) for _ in range(500)]
    col = mix(p.mask, OLIVE, 0.5 if name != "lisa_cpu" else 0.16)
    for x, y in spots:
        ln = r.uniform(4, 26)
        q = (x + ln, y) if r.random() < 0.6 else (x, y + ln * 0.6)
        p.line([(w - x, y), (w - q[0], min(q[1], h - 12))], col, 0.5)
    for x, y in spots:
        p.disc(w - x, y, 0.62, TIN, 200)
    for (x, y, cw, ln, *_), _ in chips:
        n = round((ln + 0.3) / 2.54)
        for s in (-1, 1):
            for i in range(n):
                p.disc(w - x + s * (cw + 1.2) / 2, y + (i - (n - 1) / 2) * 2.54, 0.86, TIN, 215)
    for kind, x, y, up in axial:
        o = AXIAL[kind][3] / 2
        for s in (-1, 1):
            p.disc(w - x + (0 if up else s * o), y + (s * o if up else 0), 0.86, TIN, 215)
    if edge:
        p.edge(w - edge[1], w - edge[0], h, pitch)
    return p.done()


def psu():
    p = Lisa(lay.PSU, "lisa_psu", 5.0, None, 21)
    p.ground()
    r = p.rng
    for _ in range(60):
        x, y, ln = r.uniform(24, 160), r.uniform(8, 240), r.uniform(10, 40)
        p.line(
            [(x, y), (min(x + ln, 180), y), (min(x + ln + 6, 184), min(y + 6, 246))],
            mix(p.mask, (150, 150, 60), 0.4),
            1.2,
        )
    for x, y, d, *_ in lay.PSU_CANS:
        p.d.ellipse(p.box(x, y, d + 2, d + 2), outline=SILK, width=round(0.3 * p.k))
    for x, y, up in lay.PSU_RES:
        p.lead("res", x, y, up)
    p.apple(48, 12, 4, "apple computer")
    p.rect(92, 11, 13, 6.4, (228, 228, 222), 1)
    p.silk([(180, 150, 270, "*POWER SUPPLY 620-0120", 3), (164, 196, 270, "WARNING: FOR CONTINUED PROTECTION AGAINST FIRE", 1.7),
            (160, 196, 270, "REPLACE ONLY WITH SAME TYPE AND RATING FUSE", 1.7), (28, 58, 0, "*1", 2.4), (28, 156, 0, "*22", 2.4)])  # fmt: skip
    a, b = 58, 146
    p.rect(9, (a + b) / 2, 18, b - a, (108, 104, 56))
    for i in range(22):
        p.rect(8, a + (i + 0.5) * 4, 16, 2.9, GOLD, 0, 235)
    return p.done()


def video():
    p = Lisa(lay.VIDEO, "lisa_video", 5.0, None, 22)
    p.ground()
    r = p.rng
    for _ in range(40):
        x, y = r.uniform(4, 70), r.uniform(8, 176)
        p.line(
            [(x, y), (x + r.uniform(4, 16), y), (x + r.uniform(4, 16), min(180, y + r.uniform(4, 20)))],
            mix(p.mask, (150, 150, 60), 0.4),
            1.4,
        )
    for q in lay.VIDEO_AXIAL:
        p.lead(*q)
    p.silk([(10 + 13 * i, 14, 0, f"*R{34 + i}", 1.6) for i in range(6)])
    p.text(44, 182, "ANALOG BOARD  \u00a9 1982 APPLE COMPUTER", 1.8)
    return p.done()


def pictures():
    c, i, m = (lay.CPU_CHIPS, lay.CPU_AXIAL), (lay.IO_CHIPS, lay.IO_AXIAL), (lay.MEM_CHIPS, lay.MEM_AXIAL)
    return {
        "cpu": cpu(), "io": io(), "mem": mem(), "mother": mother(), "psu_board": psu(), "video": video(),
        "cpu_under": under(lay.CPU, "lisa_cpu", *c, edge=lay.CPU_EDGE), "io_under": under(lay.IO, "lisa_io", *i, edge=lay.IO_EDGE),
        "mem_under": under(lay.MEM, "lisa_mem", *m, edge=lay.MEM_EDGE, pitch=3.9),
    }  # fmt: skip
