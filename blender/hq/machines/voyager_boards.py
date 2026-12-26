"""Boards of the SPARCstation Voyager with what stands on them: CPU board, video board, I/O board, infrared board, DC/DC converter, and the
memory card, the clock chip and the card cage that come off the CPU board. Places: voyager_inlayout.py. Heights ESTIMATE unless
voyager.sources.md, "Inside", names a photo.
"""

import math

import geo

from machines import gateway_boards
from machines import voyager_inlayout as lay
from machines import voyager_layout as L
from machines.dc5800_units import bx, pic
from machines.voyager_inprints import IR_SMALL, io_small

REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))  # a to the right as seen from behind, h up, parts to the rear
FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


class Boards(gateway_boards.Kit):
    def ribbon(self, *args):
        """The shared one turns its two faces towards each other, which bakes black: here they look outwards."""
        poly = self.poly
        self.poly = lambda q, uv: poly(q[::-1], uv[::-1])
        try:
            super().ribbon(*args)
        finally:
            del self.poly
        return self


def Kit(arts, at=(0, 0, 0), rows=FLAT):
    return Boards({"gwin": arts["inside"]}, (at, rows))


def feet(k, x, y, w, h, side, n, up, strip):
    """Sloping rows of legs round a body: one strip a side, cut from the picture of 52 legs to the chip's own number."""
    e = 1.7
    u0, v0, u1, v1 = k.rects[strip][0]
    for i in range(4):
        across = i % 2 == 0
        if side == "h" and not across or side == "v" and across:
            continue
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]
        a, half = (w, h / 2) if across else (h, w / 2)
        a = (a - 1.0) / 2
        pts = [(-a, -half - e, 0.1), (a, -half - e, 0.1), (a, -half + 0.1, up), (-a, -half + 0.1, up)]
        k.quad([(x + c * p - s * t, y + s * p + c * t, z) for p, t, z in pts], (u0, v0, u0 + (u1 - u0) * n / 52, v1))


def chips(k, put, table, strip="legs"):
    for name, x0, y0, x1, y1, side, n, t in table:
        x, y, w, h = lay.field(put, x0, y0, x1, y1)
        k.at(x, y, 0).box(w, h, t - 0.4, "chip", z=0.4, top=name, taper=0.3)
        k.at()
        if min(w, h) > 4 and n > 2:
            feet(k, x, y, w, h, side, n, t * 0.55, strip)


def blocks(k, put, table):
    for name, x0, y0, x1, y1, t in table:
        x, y, w, h = lay.field(put, x0, y0, x1, y1)
        k.at(x, y, 0)
        if name == "crys":
            up = h > w
            a, b = (w, h) if up else (h, w)
            r = a / 2
            pts = [(r * math.cos(q), b / 2 - r + r * math.sin(q)) for q in (math.pi * i / 6 for i in range(7))]
            pts += [(-r * math.cos(q), -b / 2 + r - r * math.sin(q)) for q in (math.pi * i / 6 for i in range(7))]
            pts = [(p if up else -q, q if up else p) for p, q in pts]
            m = len(pts)
            lo, hi = k._add([(p, q, 0.3) for p, q in pts]), k._add([(p, q, t) for p, q in pts])
            for i in range(m):
                j = (i + 1) % m
                k.poly([lo + i, lo + j, hi + j, hi + i], "crystal")
            k.poly([hi + i for i in range(m)], "crystal")
            continue
        col = {"tmr": "chip", "relay": "relay", "xfmr": "xfmr", "rnet": "tantd", "r68": "chip"}.get(name, name)
        col = "ivory" if name == "white" else col
        k.box(w, h, t, col, z=0.1, top=name if name in k.rects else None, taper=0.3)


def tants(k, put, table):
    for x0, y0, x1, y1 in table:
        x, y, w, h = lay.field(put, x0, y0, x1, y1)
        k.at(x, y, 0).box(w, h, 2.6 if w * h > 14 else 1.7, "tant", z=0.15, taper=0.25)


def scatter(k, parts):
    for x, y, w, h, c in parts:
        k.at(x, y, 0).box(w * (0.62 if w > h else 1), h * (0.62 if h > w else 1), 0.9, c)


def plcc(k, put, box, name, w, h):
    """Square socket with its chip sunk in it, a white label on the chip."""
    x, y, a, b = lay.field(put, *box)
    for u, v, p, q in (
        (0, b / 2 - 1.6, a, 3.2),
        (0, -b / 2 + 1.6, a, 3.2),
        (a / 2 - 1.6, 0, 3.2, b - 6.4),
        (-a / 2 + 1.6, 0, 3.2, b - 6.4),
    ):
        k.at(x + u, y + v, 0).box(p, q, 4.4, "carrier", z=0.1)
    k.at(x, y, 0).box(a - 6.4, b - 6.4, 3.0, "sock", z=0.1)
    k.box(w, h, 0.12, "white", z=3.1, top=name)
    for i in range(8):
        for s in (-1, 1):
            u = (i - 3.5) * (a - 8) / 8
            k.at(x + u, y + s * (b / 2 - 3.0), 0).box(0.6, 0.8, 3.7, "tin", z=0.1)
            k.at(x + s * (a / 2 - 3.0), y + u, 0).box(0.8, 0.6, 3.7, "tin", z=0.1)


def cpu(m, arts):
    k = Kit(arts, (0, lay.CPU_Y, 0), REAR)
    gateway_boards.sheet(k, "cpu", lay.CPU, lay.CPU_BOX)
    e0, e1, low = lay.EDGE
    bx(k, e0, e1, low, 40.2, -1.6, 0.0, "edge")
    for i in range(80):  # gold contacts of the edge
        k.at(e0 + 1.1 + 1.225 * i, (low + 39) / 2, 0.02).box(0.8, 39 - low - 0.6, 0.05, "gold")
    chips(k, lay.rear, lay.CHIPS)
    blocks(k, lay.rear, lay.BLOCKS)
    tants(k, lay.rear, lay.TANTS)
    scatter(k, lay.cpu_small())
    plcc(k, lay.rear, lay.SOCKET, "boot", 8.0, 9.0)
    # carrier of the timekeeper
    x, y, w, h = lay.field(lay.rear, *lay.CLOCK[0])
    for s in (-1, 1):
        k.at(x + s * (w / 2 - 1.6), y, 0).box(3.2, h, 6.4, "sock", z=0.1)
        for i in range(14):
            k.at(x + s * (w / 2 + 0.1), y + (i - 6.5) * 2.54, 0).box(0.7, 0.7, 4.6, "tin", z=0.1)
        k.at(x, y + s * (h / 2 - 1.4), 0).box(w - 6.4, 2.8, 5.0, "sock", z=0.1)
    # frame that takes the memory card from above, its connector at the lower end
    a0, a1, h0, h1 = lay.HOLDER
    c0, c1, d0, _ = lay.CARD
    bx(k, a0, c0 - 0.3, h0 + 12, h1, 0.2, 13.4, "plastic")
    bx(k, c1 + 0.3, a1, h0 + 12, h1, 0.2, 13.4, "plastic")
    bx(k, a0, a1, h0 + 3.6, d0 - 0.3, 0.2, 13.8, "plastic")
    bx(k, c0 - 0.3, c1 + 0.3, d0 - 0.3, h1 - 30, 0.2, 3.8, "plastic")
    for i in range(44):
        k.at(a0 + 15 + i * 1.72, h0 + 2.0, 0.3).box(0.6, 3.6, 5.0, "tin")
    # power plug's header with its five bent pins
    p0, p1, q0, _ = lay.MOLEX
    for i in range(5):
        a, b = lay.rear(p0 + 11 + i * (p1 - p0 - 22) / 4, 362)
        k.at().wire([(a, b + 8.4, 9.0), (a, b, 9.0), (a, b - 3.4, 0)], 0.6, "tin", 5)
    # connector of the flex cable, along the lower edge of the card cage
    a0, a1 = lay.FLEX_A
    h0, h1 = lay.FLEX_H
    bx(k, a0, a1, h0, h1 - 2.0, 0.1, 3.2, "tin")
    pic(k, "flexsock", ((a0 + a1) / 2, (h0 + h1) / 2 - 1.0, 3.24), (1, 0, 0), (0, 1, 0), a1 - a0 - 6, 6.6)
    # floppy cable: plug, bend, and its run behind the I/O connectors
    a, b = lay.rear(1455, 870)
    k.at(a, b, 0).box(31, 5.4, 6.0, "ivory", z=0.2)
    k.at().ribbon([(a, b - 24, 12.6), (a, b - 14, 12.4), (a, b - 6, 9.5), (a, b - 2, 5.0)], 26, (1, 0, 0), 5)
    k.at().quad(
        [(a - 13, b - 0.4, 6.3), (a + 13, b - 0.4, 6.3), (a + 13, b + 0.6, 6.3), (a - 13, b + 0.6, 6.3)], "ribbon"
    )
    # speaker header
    a, b = lay.rear(1522, 858)
    k.at(a, b, 0).box(6.6, 12.6, 5.6, "red", z=2.4)
    for s in (-1, 1):
        k.at().wire(
            [(a + s * 1.3, b + 6, 5.2), (a + s * 1.3, b + 10.5, 5.2), (a + s * 1.3, b + 10.5, 0)], 0.4, "gold", 4
        )
    for px, py in ((1010, 340), (815, 756), (582, 825), (1000, 692), (1520, 628), (1236, 800)):  # jumpers
        a, b = lay.rear(px, py)
        for s in (-1, 1):
            k.at(a + s * 1.27, b, 0).box(0.7, 0.7, 5.6, "gold")
        k.at(a, b, 0).box(5, 2.5, 2.4, "plastic", z=0.1)
    # bracket at the right edge with three copper springs that touch the metal of the case
    a0, a1, h0, h1 = lay.CONTACTS
    bx(k, a0, a1, h0, h1, 4.2, 5.0, "alu")
    bx(k, a0, a0 + 0.9, h0, h1, -1.0, 4.4, "alud")
    bx(k, 141.0, a0 + 8, h1 - 1, h1 + 11, 0.2, 1.2, "alu")
    a, b = lay.rear(1562, 465)
    k.at(a, b, 1.2).tube([(3.4, 0), (3.0, 1.4), (1.0, 1.6)], "tin", "z", 12)
    for i in range(3):
        c = h1 - 12 - i * 21.5
        arc = [(a0 + 8 + 7.2 * math.cos(q), 5.0 + 5.0 * math.sin(q)) for q in (math.pi * j / 8 for j in range(9))]
        for (u, v), (p, q) in zip(arc, arc[1:], strict=False):
            n = k.at()._add([(u, c - 7, v), (u, c + 7, v), (p, c + 7, q), (p, c - 7, q)])
            k.poly([n, n + 1, n + 2, n + 3], "copper")
            k.poly([n + 3, n + 2, n + 1, n], "copperd")
    return [k.make("bits_cpu", m["inside"])]


def processor(m, arts):
    k = Kit(arts, (0, lay.CPU_Y, 0), REAR)
    x, y, w, h = lay.field(lay.rear, *lay.PGA[:4])
    k.at(x, y, 0).box(w, h, 2.8, "ceramicd", z=1.4, top="pga", floor=True)
    k.box(w - 4, h - 4, 1.3, "sock", z=0.1)
    x, y = lay.rear(*lay.PGA[4:6])
    r = lay.PGA[6] * lay.K
    k.at(x, y, 0).tube([(r, 4.2), (r, 5.6)], "lid", "z", 40)
    k.coin(r - 0.1, 5.64, "lid", 40)
    return [k.make("bits_cpuchip", m["inside"])]


def clock(m, arts):
    k = Kit(arts, (0, lay.CPU_Y, 0), REAR)
    x, y, w, h = lay.field(lay.rear, *lay.CLOCK[1])
    k.at(x, y, 6.8).box(w, h, 8.2, "chip", top="clock", taper=0.4, floor=True)
    k.box(w * 0.48, 24, 0.1, "wyellow", x=1.6, y=-1.5, z=8.22, top="clocktag")
    for s in (-1, 1):
        for i in range(14):
            k.at(x + s * (w / 2 - 0.5), y + (i - 6.5) * 2.54, 3.6).box(0.5, 0.6, 3.4, "tin", floor=True)
    return [k.make("bits_clock", m["inside"])]


def memory(m, arts):
    k = Kit(arts, (0, lay.CPU_Y, 0), REAR)
    a0, a1, h0, h1 = lay.CARD
    bx(k, a0, a1, h0, h1, 4.4, 7.7, "tin", "memory")
    pic(k, "pins68", ((a0 + a1) / 2, h0 - 0.02, 6.05), (-1, 0, 0), (0, 0, 1), 78, 3.2)
    bx(k, a0 + 2, a1 - 2, h1 - 2.6, h1 + 0.02, 4.38, 7.72, "card")
    return [k.make("bits_memory", m["inside"])]


def cage(m, arts, blanks):
    """Silver box for two cards; the card blanks and the eject buttons of the closed model stand in its mouth."""
    k = Kit(arts, (0, lay.CPU_Y, 0), REAR)
    a0, a1, h0, h1 = lay.CAGE
    x0 = -168.0
    bx(k, a0, a1, h0 + 9.4, h1, 0.6, 19.6, "cage")
    bx(k, x0, a0, h0 + 2, h1, 2.0, 19.6, "cage")
    bx(k, -172.4, x0, h0 + 1, h1 + 0.4, 1.4, 20.0, "sock")
    for i in range(9):  # copper springs along the outer edge
        bx(k, a0 + 3, a0 + 11, 71.4 + i * 6.4, 71.4 + i * 6.4 + 5.7, 19.6, 20.4, "copper")
    for a, b in ((a0 + 7, h1 - 4.2), (a0 + 7, 70.4)):
        k.at(a, b - 2.4 if b < 80 else b, 19.6).tube([(2.6, 0), (2.4, 0.9), (0.6, 1.0)], "tin", "z", 12)
        k.box(4.0, 0.6, 0.06, "hole", z=1.0)
    return [*blanks, k.make("bits_cage", m["inside"])]


def converter(m, arts):
    x0, x1, y, z0, z1 = lay.CONVERTER
    k = Kit(arts, (0, y, 0), REAR)
    a0, a1 = -x1, -x0
    gateway_boards.sheet(k, "converter", [(a0, z0), (a1, z0), (a1, z1), (a0, z1)], (a0, z0, a1, z1), "dcedge")
    # parts on its other side, seen only from the front and above: ESTIMATE
    for u, v, w, h, d, c in (
        (104, 176, 24, 22, 11, "coil"),
        (134, 162, 18, 18, 10, "chip"),
        (134, 184, 16, 16, 10, "coil"),
        (84, 184, 9, 20, 12, "alud"),
        (84, 160, 9, 14, 12, "alud"),
        (116, 158, 12, 9, 9, "tant"),
        (148, 174, 7, 24, 12, "alud"),
    ):
        bx(k, u - w / 2, u + w / 2, v - h / 2, v + h / 2, -1.6 - d, -1.65, c)
    for x, z in lay.STUDS:
        k.at(-x, z, 0).tube(
            [(2.7, lay.WALL[1] - y), (2.7, 4.6), (1.4, 4.6, "hole")], "tin", "z", 6
        )  # standoffs, screwed to the wall
    # plug and leads
    p0, p1, q0, q1 = lay.MOLEX
    (a, b), (c, d) = lay.rear(p0, q1), lay.rear(p1, q0)
    s = lay.CPU_Y - y  # from the converter's face to the CPU board's
    bx(k, a, c, b, d, s + 3.4, s + 13.8, "nylon")
    bx(k, (a + c) / 2 - 3, (a + c) / 2 + 3, b + 8, d - 1, s + 13.8, s + 16, "nylon")
    cols = ("worange", "wblack", "wblue", "wred", "wgreen", "wblack", "wyellow", "wblack")
    for i, col in enumerate(cols):
        u, v = a + 3 + (i % 4) * (c - a - 6) / 3, s + 6 + 4.6 * (i // 4)
        e = 162 + 4.4 * i
        k.at().lead(
            [
                (u, d - 1, v),
                (u + 1.5, d + 4.6 - 0.5 * i, v),
                (a0 - 9 + 0.6 * i, d + 1 - i, v - 1),
                (a0 - 3.4, e + 5, -4.5),
                (a0 + 1.5, e, -5.0),
            ],
            0.85,
            col,
            6,
            5,
        )
    return [k.make("bits_converter", m["inside"])]


def video(m, arts):
    k = Kit(arts, (0, lay.VIDEO_Y, 0), FRONT)
    gateway_boards.sheet(k, "video", lay.VIDEO, lay.VIDEO_BOX)
    chips(k, lay.front, lay.VCHIPS, "legsv")
    blocks(k, lay.front, lay.VBLOCKS)
    tants(k, lay.front, lay.VTANTS)
    scatter(k, lay.video_small())
    plcc(k, lay.front, lay.VSOCKET, "vboot", 7.2, 7.0)
    x, y, w, h = lay.field(lay.front, *lay.VPGA)
    k.at(x, y, 0).box(w, h, 2.8, "ceramicd", z=1.5, top="vpga")
    k.box(w - 4, h - 4, 1.4, "sock", z=0.1)
    for u, v in ((-15.5, 17), (-15.5, 13.6), (15.8, -13), (15.8, -16.4)):
        k.box(3.2, 1.8, 0.05, "gold", x=u, y=v, z=4.3)
    for b in lay.VCONN:
        x, y, w, h = lay.field(lay.front, *b)
        k.at(x, y, 0).box(w, h, 3.2, "brown", z=0.1)
        k.box(1.8, h - 10, 0.06, "sock", y=-3, z=3.3)
    # connector of the display on its angle bracket
    y0, y1 = -0.4, 6.8
    bx(k, -33.6, 43.6, 148.8, 150.2, y0, y1 + 1.4, "alu")
    bx(k, -33.6, -24, 139, 148.8, 0.2, 1.6, "alu")
    bx(k, 34, 43.6, 139, 148.8, 0.2, 1.6, "alu")
    bx(k, -20.6, 32.0, 143.0, 152.4, 2.4, 7.0, "sock")
    pic(k, "conn68", (5.7, 152.44, 4.7), (1, 0, 0), (0, 0, -1), 52, 4.4)
    for i in range(34):
        k.at(-18 + i * 1.42, 139.6, 1.6 + (i % 2) * 1.8).box(0.5, 7, 0.5, "tin")
    a, b = lay.front(430, 482)
    k.at(a, b, 0).box(6, 5.6, 4, "red", z=1)
    for s in (-1, 1):
        k.at().wire([(a - 9, b + s * 1.2, 2.6), (a + 5, b + s * 1.2, 2.6), (a + 5, b + s * 1.2, 0)], 0.35, "gold", 4)
    a, b = lay.front(46, 50)
    k.at(a, b, 0).tube([(3.0, 0), (2.7, 1.3), (0.8, 1.4)], "tin", "z", 14)
    return [k.make("bits_video", m["inside"])]


def io(m, arts, ports):
    """The board that lies in the base, with the sockets of the closed model at its rear edge."""
    k = Kit(arts, (0, 0, lay.IO_Z))
    gateway_boards.sheet(k, "io", lay.IO, lay.IO_BOX)
    x0, x1, y0, y1, top = lay.SOCKET_IO
    z = lay.IO_Z
    # the CPU board's edge stands in the gap between two walls
    g0, g1 = lay.CPU_Y - 1.75, lay.CPU_Y + 0.2
    bx(k, x0 - 3, x1 + 3, y0, g0, 0, top - z, "brown")
    bx(k, x0 - 3, x1 + 3, g1, y1, 0, top - z, "brown")
    for a, b in ((x0 - 3, x0 - 0.4), (x1 + 0.4, x1 + 3)):
        bx(k, a, b, g0, g1, 0, top - z, "brown")
    # bodies of the port sockets behind their faces: size of the shells, depth ESTIMATE
    P = L.PORT
    for n, w, h, d in (
        ("scsi", 46, 13, 12),
        ("net", 16, 14, 16),
        ("par", 27, 12, 11),
        ("video", 40, 14, 12),
        ("nt", 16, 14, 16),
        ("te", 16, 14, 16),
        ("serial", 40, 14, 12),
        ("kbd", 14, 14, 12),
        ("dc", 22, 11, 14),
        ("switch", 12, 12, 12),
    ):
        bx(
            k,
            P[n] - w / 2,
            P[n] + w / 2,
            63.2 - d,
            63.2,
            0.2,
            h,
            "tin" if n in ("net", "nt", "te", "video", "serial", "kbd") else "plastic",
        )
    bx(k, -5, 8, 27, 36, 0, 29, "ivory")  # header J0861
    bx(k, -3.6, 6.6, 28.4, 34.6, 29, 29.04, "hole")
    bx(k, 86, 152, 30, 37, 0, 4.2, "plastic")  # of the disk cable
    bx(k, 73.5, 91, 5.6, 11.4, 0, 6.6, "white")  # of the infrared board's cable
    scatter(k, [(x, y, w, h, c) for x, y, w, h, c in io_small()])
    for x, y in ((-140, 20), (-128, 34), (24, 24), (40, 14), (-60, 13)):
        k.at(x, y, 0).box(10, 6.4, 1.9, "chip", z=0.1, top="so14")
    return [*ports, k.make("bits_io", m["inside"])]


def ir(m, arts):
    """Infrared board under the disk, its lamps and eye behind the window in the corner of the base."""
    k = Kit(arts, (0, 0, lay.IR_Z))
    gateway_boards.sheet(k, "ir", lay.IR, lay.IR_BOX)
    scatter(k, IR_SMALL)
    for x in (108, 121, 134, 147):
        k.at(x, -57.4, 0).box(4.4, 2.8, 2.0, "tant", z=0.1)
    for x, y in ((151, -57.6), (157.4, -57.6), (163.8, -57.6)):  # three clear lamps lying on their backs
        k.at(x, y - 1.6, 3.2).tube([(2.5, 5.2), (2.5, 0.6), (1.9, -0.6), (0.8, -1.2)][::-1], "led", "y", 12)
    k.at(169.4, -57, 0).tube([(2.6, 0.2), (2.6, 6.2), (1.8, 7.0)], "plastic", "z", 14)
    k.at(84, -53, 0).box(17, 6, 6.4, "sock", z=0.1)
    k.box(15, 3.2, 2.6, "floppy", z=6.5)
    k.at().ribbon(
        [(84, 7.8, 9.4), (84, 5, 8.8), (84, -2, 6.0), (84, -20, 5.6), (84, -40, 7.0), (84, -47, 8.8), (84, -51, 8.6)],
        13,
        (1, 0, 0),
        4,
    )
    bx(k, 75, 90, 6.2, 10.8, 6.7, 10.4, "floppy")
    return [k.make("bits_ir", m["inside"])]


def scsi(m, arts):
    """Flat cable from the I/O board, under the disk, to the disk's front end, with its white pull tab."""
    k = Kit(arts)
    x = (lay.DISK[0] + lay.DISK[1]) / 2
    y0 = lay.DISK[2]
    k.at().ribbon(
        [
            (x, 34, 16.6),
            (x, 20, 17.4),
            (x, -10, 17.2),
            (x, -40, 17.2),
            (x, y0 - 2, 17.4),
            (x, y0 - 6.4, 19.6),
            (x, y0 - 6.0, 24),
            (x, y0 - 3.4, 25.6),
        ],
        50,
        (1, 0, 0),
        4,
    )
    bx(k, x - 27, x + 27, 30.6, 36.4, 13.9, 18.0, "plastic")
    bx(k, x - 28, x + 28, y0 - 5.0, y0 - 0.4, 21.6, 27.6, "floppy")
    bx(k, x - 25, x + 26, y0 - 6.6, y0 - 6.1, 19, 38.4, "white")
    bx(k, x - 25, x + 26, y0 - 6.6, y0 + 3, 38.4, 38.8, "white")
    return [k.make("bits_scsi", m["inside"])]


def flex(m, arts):
    """Film between the two boards: two heads on the video board, a bend down, and a tail under the card cage to the CPU board."""
    k = Kit(arts)
    y = 7.0
    zt, zb = 99.0, 47.4
    u0, v0, u1, v1 = arts["inside"]["rects"]["flex"][0]

    def uv(x, z):  # the picture is 122 x 57 mm from x 16, z 100
        return (u0 + (u1 - u0) * (x - 15.5) / 122, v1 - (v1 - v0) * (100 - z) / 57)

    arc = [(137.0 - 13 + 13 * math.sin(q), zt - 13 + 13 * math.cos(q)) for q in (math.pi / 2 * i / 7 for i in range(8))]
    top = [(16.0, 93.0), *arc, (137.0, 78.0), (128.0, 60.0), (127.0, zb)]
    low = [(85.0, zb), (85.0, 66.0), (80.0, 68.6), (38.0, 63.0), (16.0, 62.0)]
    for s in (0, 1):
        n = k.at()._add([(x, y + 0.45 * s, z) for x, z in top + low])
        idx = list(range(n, n + len(top + low)))
        k.poly(idx[::-1] if s == 0 else idx, [uv(*q) for q in ((top + low)[::-1] if s == 0 else top + low)])
    e = lay.CPU_Y + 3.6
    path = [
        (y, zb),
        (y + 1.2, zb - 3.0),
        (y + 4, zb - 4.4),
        (e - 2, zb - 4.4),
        (e + 4.2, zb - 4.2),
        (e + 5.6, zb - 0.4),
        (e + 2.0, zb + 2.0),
    ]
    wide = [(85, 127), (85, 127), (84, 128), (66, 143), (60, 149), (60, 149), (60, 149)]
    for i in range(len(path) - 1):
        (p, q), (r, s) = path[i], path[i + 1]
        (a, b), (c, d) = wide[i], wide[i + 1]
        n = k.at()._add([(a, p, q), (b, p, q), (d, r, s), (c, r, s)])
        k.poly([n, n + 1, n + 2, n + 3], "flex")
        k.poly([n + 3, n + 2, n + 1, n], "flex")
    a0, a1 = lay.FLEX_A
    h0, h1 = lay.FLEX_H
    bx(k, -a1, -a0, e, e + 1.8, h0, h1 - 1, "tin")
    pic(k, "headm", (-(a0 + a1) / 2, e + 1.84, (h0 + h1) / 2 - 0.5), (-1, 0, 0), (0, 0, 1), a1 - a0 - 1, 9.4)
    for i, b in enumerate(lay.VCONN):
        x, z, w, _ = lay.field(lay.front, *b)
        z = 69.6 + (0.8 if i else 0)
        o = [
            (x + (w / 2 + 0.2) * math.cos(t), z + s * 20 + s * (w / 2) * math.sin(t))
            for s, t in [(1, math.pi * j / 6) for j in range(7)] + [(-1, math.pi - math.pi * j / 6) for j in range(7)]
        ]
        f, r = 5.9, 6.95
        lo, hi = k.at()._add([(p, r, q) for p, q in o]), k._add([(p, f, q) for p, q in o])
        n = len(o)
        for j in range(n):
            g = (j + 1) % n
            k.poly([lo + j, lo + g, hi + g, hi + j], "mint")
        k.poly([hi + j for j in range(n)], "mint")
        k.poly([lo + j for j in reversed(range(n))], "brown")
        pic(k, "head", (x, f - 0.03, z), (0, 0, 1), (-1, 0, 0), 45, 6.4)
        bx(k, x - 0.8, x + 0.8, 7.5, 9.0, z - 17, z + 17, "sock")
    ob = k.make("bits_flex", m["inside"])
    geo.shade(ob, 0.6)
    return [ob]
