"""Drawn circuit boards of the NWS-3260 in one sheet, `nws_boards.png`: both sides of the main board, the serial card,
the supply's small board and the memory modules.  Places come from nws3260_layout.py; lot and serial numbers are left out.
"""

import math

import art
from inside_art import PAD, Board, mix

from machines import nws3260_art as shell_art
from machines import nws3260_layout as lay

WHITE = (214, 216, 204)
YELLOW = (206, 178, 52)
MASK, COPPER = (11, 68, 48), (68, 110, 44)
INK = (32, 32, 34)


class Sheet(Board):
    """Board whose chips may have another number of leads on the x sides than on the y sides."""

    def chip(self, ref, q, name=True, turn=180):
        (x, y, w, h), kind, n = q[0], q[1], q[2]
        nx, ny = n if isinstance(n, tuple) else (n, n)
        o = {"qfp": 1.8, "plcc": 0.9, "sov": 1.5}[kind]
        for s in (-1, 1):
            if kind != "sov":
                for i in range(nx):
                    self.rect(
                        x + s * (w / 2 + o * 0.6), y + ((i + 0.5) / nx - 0.5) * h * 0.93, o, h * 0.5 / nx, fill=PAD
                    )
            for i in range(ny):
                self.rect(x + ((i + 0.5) / ny - 0.5) * w * 0.93, y + s * (h / 2 + o * 0.6), w * 0.5 / ny, o, fill=PAD)
        if kind == "sov":
            for s in (-1, 1):
                self.rect(x + s * (w / 2 + 0.7), y, 0.3, h, fill=WHITE)
            self.dot(x + w / 2 + 1.2, y, 0.8, WHITE)
        if name:
            self.word(x + w * 0.2, y - h / 2 - o - 1.5, ref, 1.2, turn, WHITE)
            self.word(x + w / 2 + 0.6, y + h / 2 + o + 0.4, "1", 0.9, turn, WHITE)

    def frame(self, x, y, w, h, ink=WHITE, px=3):
        self.rect(x, y, w, h, outline=ink, width=px)

    def hole(self, x, y, r=4.4, ring=(150, 156, 150)):
        self.dot(x, y, r, ring)
        self.dot(x, y, 1.9, (20, 20, 22))
        for i in range(8):
            a = math.pi / 4 * i
            self.dot(x + 5.6 * math.cos(a), y + 5.6 * math.sin(a), 0.35, PAD)

    def stream(self, x, y, w, h, n, ink, flat=True):
        """Parallel tracks that fill a field."""
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            if flat:
                self.rect(x, y + t * h, w, 0.14, fill=ink)
            else:
                self.rect(x + t * w, y, 0.14, h, fill=ink)


def frame_of():
    xs, ys = [p[0] for p in lay.OUTLINE], [p[1] for p in lay.OUTLINE]
    return min(xs), max(xs), min(ys), max(ys)


def mainboard(k=8):
    x0, x1, y0, y1 = frame_of()
    b = Sheet(x1 - x0, y1 - y0, MASK, lambda x, y: ((x - x0) * k, (y1 - y) * k), 7, COPPER, k)
    b.fabric(300, dots=0.16)
    w, tr = b.word, mix(MASK, COPPER, 0.8)
    for q in (
        (-143, 60, 14, 100, 0),
        (-60, 5, 60, 12, 1),
        (38, 82, 20, 24, 0),
        (86, 88, 20, 34, 0),
        (120, 40, 10, 60, 0),
        (30, 192, 46, 80, 0),
        (70, 44, 60, 8, 1),
    ):
        b.stream(*q[:4], 16, tr, bool(q[4]))
    for i in range(9):  # short wide tracks beside the DMA chip
        b.rect(34 + i * 0.9, 100 - i * 1.6, 13 - i, 0.7, fill=(150, 158, 140))
    b.rect(-51, 210, 78, 48, fill=(196, 194, 176))  # white field round the two processors
    for x, y, side, _n in lay.PGA.values():
        b.rect(x, y, side + 3, side + 3, fill=(38, 44, 36))
    for q in lay.HOLES:
        b.hole(*q)
    for x, y, _ln in lay.OVALS:
        b.dot(x, y, 8.0, (6, 74, 52))
    for ref, q in lay.CHIPS.items():
        b.chip(ref, q)
    for x, y in lay.SMDCANS:
        b.rect(x, y, 6.6, 6.6, outline=WHITE, width=2)
        b.rect(x, y, 2.2, 7.4, fill=PAD)
    for x, y in lay.TANTS:
        b.two(x, y, 5.4, 2.8, True)
    for i in range(170):  # small two-ended parts between the chips are on the other side; here only vias in rows
        x, y = b.rng.uniform(x0 + 6, x1 - 6), b.rng.uniform(y0 + 6, y1 - 6)
        n, flat = b.rng.randint(4, 11), b.rng.random() < 0.6
        for j in range(n):
            b.dot(x + (j * 1.27 if flat else 0), y + (0 if flat else j * 1.27), 0.32, (150, 156, 120), (20, 30, 20))
    # sockets and headers: frames, pin numbers
    for ref, q in (
        ("CN6", lay.CN6),
        ("CN9", lay.CN9),
        ("CN11", lay.CN11),
        ("CN12", lay.CN12),
        ("CN13", lay.CN13),
        ("IC129", lay.IC123),
        ("CN10", lay.CN10),
        ("CN8", lay.CN8),
        ("CN7", lay.CN7),
    ):
        x, y, cw, ch = q
        b.frame(x, y, cw + 2, ch + 2)
        w(
            x + (0 if cw > ch else cw / 2 + 3),
            y - (ch / 2 + 2.4 if cw > ch else 0),
            ref,
            1.3,
            180 if cw > ch else 90,
            WHITE,
        )
    for i, y in enumerate(lay.SIMMY):
        w(-32.0, y - 2, f"IC{53 - i}", 1.2, 180, WHITE)
        b.dot(-36.0, y - 1.4, 1.1, WHITE)
    b.frame(lay.SIMMX - 1, 84, 101, 88, px=2)
    b.frame(lay.CN1[0], 143, 79, 13)
    w(108, 134.4, "CN1", 1.3, 180, WHITE)
    for q in lay.OSC.values():
        b.frame(*q[:2], q[2] + 2, q[3] + 2)
    for q in ((-131.5, 174.8),):  # ringed A: the parts side
        b.dot(*q, 6.6, WHITE)
        b.dot(*q, 6.1, MASK)
        w(*q, "A", 8.0, 180, WHITE)
    b.frame(-144.2, 175.8, 8, 4.2)
    w(-144.2, 175.8, "A NO.", 1.6, 180, WHITE)
    b.frame(80.5, 117.8, 7.6, 3)
    w(80.5, 117.8, "LOT NO.", 1.3, 180, WHITE)
    b.rect(45.4, 118.8, 19, 3.6, fill=(206, 208, 196))
    # maker's prints, read from the rear
    s = shell_art.sony(round(4.4 * k), WHITE)
    s = s.resize((round(23 * k), round(4.6 * k)), art.Image.LANCZOS).rotate(180)
    a, c = b.px(82, 43.2)
    b.im.paste(s, (round(a - s.width / 2), round(c - s.height / 2)), s)
    w(73.7, 73.2, "1-637-775-12", 2.7, 180, WHITE, "Helvetica:bold")
    w(91, 66, "MPU-16", 2.7, 180, WHITE, "Helvetica:bold")
    w(50.6, 45.5, "MADE IN JAPAN", 1.7, 180, WHITE)
    w(104, 80.5, "TPB-J.V0", 1.7, 180, WHITE)
    # DIP arrow, grid letters along the front, numbers down the right
    arrow = [(-20, 42.4), (-12.6, 47), (-12.6, 44.6), (-4, 44.6), (-4, 40.2), (-12.6, 40.2), (-12.6, 37.8)]
    b.d.line([b.px(*p) for p in [*arrow, arrow[0]]], fill=WHITE, width=5)
    w(-8.6, 42.4, "DIP", 2.0, 180, WHITE)
    for i, ch in enumerate("QPNMLKJHGFEDCBA"):
        x = -125.6 + i * 17.8
        w(x, 8.4 if x < -30 else 9.6, ch, 2.7, 180, WHITE)
        if i:
            b.rect(x - 8.9, 7.6, 0.8, 5.4, fill=WHITE)
    for i in range(7):
        w(137.0 + i * 0.9, 15.1 + i * 16.3, str(i + 2), 2.9, 180, WHITE)
        b.rect(137.6 + i * 0.9, 23.2 + i * 16.3, 5.2, 0.8, fill=WHITE)
    for i, t in enumerate(("10", "11", "12", "13", "14", "15", "16", "17", "18")):
        w(43.3 if not i else 13.6 if i < 7 else 21.6, 145.2 + i * 12.5, t, 2.9, 180, WHITE)
    # label with the revision boxes
    b.rect(49.6, 18.0, 19, 3.2, fill=(196, 190, 184))
    b.rect(49.6, 14.4, 20, 3.0, fill=(226, 226, 220))
    for i, ch in enumerate("ABCDEFGHI"):
        w(57.6 - i * 2, 18.0, ch, 1.3, 180, INK)
    for x, y in ((-11.6, 4.4), (-11.6, -1.6), (121.4, 135.1), (115.8, 134.6)):  # lands of the two added wires
        b.dot(x, y, 1.7, WHITE)
        b.dot(x, y, 1.2, PAD)
    for q in lay.LEDS:
        b.rect(q[0], q[1], 3.8, 2.4, fill=PAD)
    for i in range(4):
        w(-143.8, 76.6 - 5.0 * i, f"LED{i}", 1.2, 180, WHITE)
    return b.im


def underside(k=5):
    """As it is seen from below with the front edge up: x to the right, y down."""
    x0, x1, y0, y1 = frame_of()
    b = Sheet(x1 - x0, y1 - y0, (16, 100, 74), lambda x, y: ((x - x0) * k, (y - y0) * k), 9, COPPER, k)
    b.fabric(130, dots=0.22)

    def pins(x, y, n, m, p=2.54, q=2.54):
        for i in range(n):
            for j in range(m):
                b.rect(x + (i - (n - 1) / 2) * p, y + (j - (m - 1) / 2) * q, 1.3, 1.3, fill=(214, 216, 210))

    b.rect(0, 129.7, 310, 4.6, fill=YELLOW)
    for i, y in enumerate(lay.SIMMY):
        pins(lay.SIMMX, y, 30, 1)
        b.rect(-84, y - 3.4, 98, 0.4, fill=YELLOW)
        b.word(-131, y + 1.4, f"IC{53 - i}", 1.6, 0, YELLOW)
        b.dot(-34.2, y, 1.1, YELLOW)
        for s in (-1, 1):
            b.two(-83 + s * 33, y - 3.2, 2.2, 1.4, True, False)
    for x, y, side, n in lay.PGA.values():
        pins(x, y, n, n)
        c = (n - 8) * 2.54
        b.rect(x, y, c, c, fill=b.mask)
        b.frame(x, y, side, side, YELLOW, 2)
    for x, y, cw, _d in (lay.EPROM, lay.TIMER):
        n = round((cw - 1.5) / 2.54)
        for s in (-1, 1):
            pins(x, y + s * 7.62, n, 1)
        b.frame(x, y, cw, 13, YELLOW, 2)
    for s in (-1, 1):
        pins(lay.IC71[0], lay.IC71[1] + s * 3.81, 12, 1)
    pins(*lay.CN6[:2], 25, 2)
    pins(*lay.CN12[:2], 20, 2, 3.18)
    pins(*lay.CN13[:2], 5, 1, 2.0)
    pins(*lay.CN11[:2], 2, 17)
    pins(*lay.CN9[:2], 2, 25, 2.0, 2.0)
    pins(*lay.CN1[:2], 25, 4, 2.54, 1.9)
    pins(*lay.IC123[:2], 20, 1, 1.9)
    for i in range(8):
        b.dot(lay.CN10[0] + (i - 3.5) * 3.96, lay.CN10[1], 1.5, (206, 208, 204))
    for q in (lay.CN6, lay.CN9, lay.CN11, lay.CN12, lay.CN13, lay.CN10, lay.IC123):
        b.frame(*q, YELLOW, 2)
    for q in lay.HOLES:
        b.hole(*q)
    for x, y, _ln in lay.OVALS:
        b.dot(x, y, 7.6, (4, 78, 56))
    for (ax, ay), (bx, by), n, kind in lay.ROWS:
        flat = abs(bx - ax) > abs(by - ay)  # a row along x has its parts standing across it
        ln, wd = {"r": (3.2, 1.3), "b": (4.2, 2.2), "f": (5.4, 2.2)}[kind]
        for i in range(n):
            x, y = ax + (bx - ax) * i / (n - 1), ay + (by - ay) * i / (n - 1)
            w, h = (wd, ln) if flat else (ln, wd)
            b.rect(x, y, w, h, fill=PAD)
            mid = {"r": (44, 42, 42) if i % 4 else (150, 122, 98), "b": (22, 22, 24), "f": (186, 160, 128)}[kind]
            b.rect(x, y, w if flat else w * 0.6, h * 0.6 if flat else h, fill=mid)
    for ref, q in lay.UNDER.items():
        x, y, cw, ch = q[0]
        b.frame(x, y, cw + 1.4, ch, YELLOW, 2)
        for i in range(q[2]):
            for s in (-1, 1):
                b.rect(x + ((i + 0.5) / q[2] - 0.5) * cw * 0.93, y + s * (ch / 2 + 0.9), cw * 0.5 / q[2], 1.5, fill=PAD)
        b.word(x, y - ch / 2 - 3.2, ref.rstrip("B"), 1.4, 0, YELLOW)
    for i, ch in enumerate("QPNMLKJHGFEDCBA"):
        b.word(-125.6 + i * 17.8, 12.5, ch, 2.7, 0, YELLOW)
    for i in range(7):
        b.word(137.0 + i * 0.9, 15.1 + i * 16.3, str(i + 2), 2.9, 0, YELLOW)
    b.dot(-140, 179.9, 7.4, YELLOW)
    b.dot(-140, 179.9, 7.0, b.mask)
    b.word(-140, 179.9, "B", 8, 0, YELLOW)
    return b.im


def serial_card(k=8):
    w0, d0 = lay.CARD
    b = Sheet(w0, d0, (8, 58, 52), lambda u, v: ((u + w0 / 2) * k, v * k), 21, (24, 74, 66), k)
    b.fabric(26, dots=0.0)
    ink, w = (216, 220, 214), b.word
    b.frame(0, 11, 54, 16, ink)
    w(-2, 21.0, "CN2", 2.0, 180, ink)
    for u, v in lay.RSL["filters"]:
        b.frame(u, v, 2.6, 8.6, ink, 2)
    for i in range(10):
        w(-26.2 + 5.07 * i, 30.5, f"FL{10 - i}", 0.9, 90, ink)
    for ref, (u, v, n, _r) in lay.RSL["dips"].items():
        b.frame(u, v, n * 1.27 + 1.6, 6.6, ink, 2)
        for i in range(n // 2):
            for s in (-1, 1):
                b.dot(u + (i - (n / 2 - 1) / 2) * 2.54, v + s * 3.81, 0.8, PAD)
        w(u, v + 6.6, ref.replace("U", "IC"), 1.2, 180, ink)
    for u, v in lay.RSL["cans"]:
        b.dot(u, v, 4.4, ink)
        b.dot(u, v, 4.0, b.mask)
    for u, v in lay.RSL["discs"] + lay.RSL["diodes"]:
        b.frame(u, v, 6.6, 1.6, ink, 2)
    for u, v in lay.RSL["screws"]:
        b.dot(u, v, 4.6, PAD)
    w(-7.9, 71.3, "1-640-008-11", 3.0, 180, ink)
    w(23.4, 71.3, "RSL-01", 3.0, 180, ink)
    b.frame(4.6, 76.5, 8.2, 3.6, ink)
    w(4.6, 76.5, "LOT NO.", 1.4, 180, ink)
    b.frame(-3.6, 76.5, 6.2, 3.6, ink)
    b.rect(-23.4, 76.7, 20, 3.8, fill=(214, 214, 204))
    w(0, 81.9, "MADE IN JAPAN", 1.9, 180, ink)
    w(24.4, 81.9, "KS-110", 2.0, 180, ink)
    s = shell_art.sony(round(3.6 * k), ink).resize((round(20 * k), round(3.8 * k)), art.Image.LANCZOS).rotate(180)
    a, c = b.px(-0.8, 86.4)
    b.im.paste(s, (round(a - s.width / 2), round(c - s.height / 2)), s)
    arrow = [(-31, 83), (-26, 83), (-26, 90), (-24, 90), (-28.5, 95), (-33, 90), (-31, 90)]
    b.d.line([b.px(*p) for p in [*arrow, arrow[0]]], fill=ink, width=4)
    w(-28.5, 87.2, "DIP", 2.4, 90, ink)
    w(-0.8, 96.6, "CN 1", 2.0, 180, ink)
    for q in (-38.6, 38.6):  # two arrows towards the rear
        for o in (-0.7, 0.7):
            b.rect(q + o, 20, 0.35, 5, fill=ink)
        b.d.line([b.px(q - 1.8, 19.4), b.px(q, 17), b.px(q + 1.8, 19.4)], fill=ink, width=3)
    b.rect(-35, 66, 2.6, 18, fill=(70, 62, 60))
    b.rect(-32.2, 66, 2.6, 18, fill=(214, 200, 190))
    return b.im


def supply_board(k=8):
    x0, x1, y0, y1, _ = lay.PW4
    b = Sheet(x1 - x0, y1 - y0, (20, 104, 66), lambda u, v: (u * k, (y1 - y0 - v) * k), 3, (60, 140, 90), k)
    ink, w = (226, 230, 220), b.word
    for q in (
        (12, 24, 22, 32),
        (30.6, 12.6, 8.4, 14),
        (52, 9, 34, 17),
        (77.6, 13, 16, 14),
        (100, 26, 22, 34),
        (44.5, 39.6, 20, 9),
        (30.4, 34, 7.4, 4),
        (30.7, 23.8, 8, 7),
    ):
        b.frame(*q, ink, 3)
    w(13, 2.4, "CN202", 1.8, 0, ink)
    w(88, 13, "CN206", 1.9, 90, ink)
    w(101, 44.0, "MADE IN JAPAN", 1.8, 0, ink)
    w(106.4, 16.6, "PW-4", 3.0, 90, ink)
    w(111.4, 22, "1-635-67", 3.0, 90, ink)
    w(51, 32.2, "C203", 1.3, 0, ink)
    w(26, 38.6, "C202", 1.3, 90, ink)
    for i in range(10):
        b.dot(21, 11 + i * 2.6, 0.9, PAD)
        b.dot(91.6, 11 + i * 2.6, 0.9, PAD)
    for q in ((9.8, 43.0), (11.6, 3.4), (88, 41.6), (90, 4.4)):
        b.dot(*q, 3.2, PAD)
    return b.im


def module(k=10, rear=False):
    b = Sheet(88.9, 22, (16, 70, 46), lambda x, y: (x * k, (22 - y) * k), 5 + rear, (70, 130, 70), k)
    for i in range(5):  # fans of tracks
        for j in range(11):
            x = 8 + i * 17 + j * 0.8
            b.d.line([b.px(x, 19), b.px(x, 15), b.px(x + 3.4, 11.6), b.px(x + 3.4, 6)], fill=(96, 146, 92), width=2)
    for x in (3.4, 85.5):
        b.dot(x, 6.4, 1.6, (30, 30, 30))
    for i in range(30):
        b.rect(7.6 + i * 2.54, 1.8, 1.8, 3.4, fill=(196, 188, 160))
    if not rear:
        b.dot(35.5, 7.0, 1.7, WHITE)
        b.dot(35.5, 7.0, 0.8, b.mask)
        b.word(48.5, 7.8, "HB56A49A-8", 2.3, 0, WHITE)
        b.word(47, 4.9, "9108 XX", 1.9, 0, WHITE)
    return b.im


def boards(a):
    at = art.Atlas(4096, 2440, (30, 60, 40, 255), 6)
    out = {"main": at.add(mainboard())}
    x, y = at.x, at.y
    pics = [
        ("under", underside()),
        ("card", serial_card()),
        ("pw4", supply_board()),
        ("ram", module()),
        ("ramr", module(rear=True)),
    ]
    for (n, p), q in zip(pics, ((0, 0), (0, 1440), (732, 1440), (732, 1920), (732, 2160)), strict=True):
        px, py = x + q[0], y + q[1]
        at.im.paste(p, (px, py))
        W, H = at.im.size
        out[n] = (px / W, 1 - (py + p.height) / H, (px + p.width) / W, 1 - py / H)
    px, py = x + 1640, y + 2160
    art.ImageDraw.Draw(at.im).rectangle((px, py, px + 20, py + 20), fill=(96, 110, 66))
    small = at.im.convert("RGB").resize((3264, 1944), art.Image.LANCZOS)  # drawn larger, for crisp print
    small.save(f"{a}/nws_boards.png")
    return out | {"edge": ((px + 10) / 4096, 1 - (py + 10) / 2440)}
