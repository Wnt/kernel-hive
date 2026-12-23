"""The main board of the Amiga 500 (ASSY 312510, revision 5) with everything soldered or plugged on it, and the
backs of its rear connectors. Places come from a500_layout.py; frame as in a500_case.py."""

import math

import bits
import geo
import pipeline as pl
from machines import a500_layout as lay

ZB, TH = lay.ZB, lay.TH


class Loose(bits.Kit):
    """Chips that come out of their sockets: the same chip without the socket, which stays on the board."""

    def box(self, w, d, h, col, *a, **kw):
        if col != "socket":
            super().box(w, d, h, col, *a, **kw)


def board(m):
    ob = geo.prism("bits_board", lay.BOARD, "z", ZB - TH, ZB, m["board"])
    ob.data.materials.append(m["solder"])
    uv = pl.layer(ob.data, "art").data
    w, h = lay.BX[1] - lay.BX[0], lay.BY[1] - lay.BY[0]
    for f in ob.data.polygons:
        side = abs(f.normal.z) < 0.5
        f.material_index = 0 if f.normal.z > 0.5 else 1
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv[li].uv = (0.2, 0.06) if side else ((c.x - lay.BX[0]) / w, (c.y - lay.BY[0]) / h)
    return ob


def chips(uv, rects, mat):
    """{part: [object]} and the sockets as one more kit under "sockets"."""
    kits, sock = {}, bits.Kit(uv, rects)
    for part, _, x, y, pins, wide, turn, socket, lines in lay.CHIPS:
        k = kits.setdefault(part, Loose(uv, rects))
        k.at(x, y, ZB, turn)
        k.dip(pins, wide, "chip" + "|".join(lines), bool(socket))
        if socket:
            ln = pins * 1.27 + 0.6
            sock.at(x, y, ZB, turn)
            for s in (-1, 1):  # open frame: two rails and three bridges
                sock.box(3.6, ln, 3.6, "socket", s * wide / 2, 0)
                for i in range(pins // 2):
                    sock.box(1.0, 0.9, 0.05, "pin", s * wide / 2, (i - (pins / 2 - 1) / 2) * 2.54, 3.6)
            for t in (-1, 0, 1):
                sock.box(wide - 3.4, 2.4, 2.4, "socket", 0, t * (ln / 2 - 1.2))
    return {p: [k.make("bits_" + p, mat)] for p, k in kits.items()}, sock


def agnus(uv, rects, sock, mat):
    """Fat Agnus in its 84-pin square socket, held by a steel clip from corner to corner."""
    x, y = lay.AGNUS
    a, q = 18.9, 15.0
    sock.at(x, y, ZB)
    for t in range(4):  # the socket's four walls round an open well
        sock.at(x, y, ZB, 90 * t)
        sock.box(2 * a, a - q, 8.4, "socket", 0, (a + q) / 2)
        for i in range(21):
            sock.box(0.7, 0.4, 5.8, "pin", (i - 10) * 1.27, q - 0.1, 2.2)
    sock.at(x, y, ZB).box(2 * q, 2 * q, 1.2, "socket")
    for s in (-1, 1):
        sock.at(x + s * (a - 1.2), y + s * (a - 1.2), ZB, 45).box(2.6, 4.4, 5.4, "socket")
    k = bits.Kit(uv, rects)
    k.at(x, y, ZB + 3.4).box(28.6, 28.6, 4.6, "chip", top="agnus", taper=0.4, floor=True)
    for t in range(4):
        k.at(x, y, ZB + 3.4, 90 * t)
        for i in range(21):
            k.box(0.6, 0.5, 3.4, "pin", (i - 10) * 1.27, 14.35, 0.2)
    c = bits.Kit(uv, rects)
    prof = [
        (-27.5, 5.0),
        (-27.5, 9.4),
        (-19, 9.8),
        (-12.5, 9.6),
        (-10.8, 8.5),
        (-9, 9.6),
        (9, 9.6),
        (10.8, 8.5),
        (12.5, 9.6),
        (19, 9.8),
        (27.5, 9.4),
        (27.5, 5.0),
    ]
    c.at(x, y, ZB, 45)
    for (u0, z0), (u1, z1) in zip(prof, prof[1:], strict=False):
        w = 4.0 if abs(u0 + u1) / 2 < 9 or abs(u0 + u1) / 2 > 12.5 else 3.2
        n = c._add(
            [
                (u0, -w, z0),
                (u1, -w, z1),
                (u1, w, z1),
                (u0, w, z0),
                (u0, -w, z0 - 0.5),
                (u1, -w, z1 - 0.5),
                (u1, w, z1 - 0.5),
                (u0, w, z0 - 0.5),
            ]
        )
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (3, 2, 6, 7), (5, 6, 2, 1), (4, 0, 3, 7)):
            c.poly([n + i for i in f], "plate")
    for s in (-1, 1):  # the slots the hooks of the socket catch in
        c.at(x, y, ZB, 45).box(2.2, 4.0, 0.06, "black", s * 23.4, 0, 9.62)
    return [k.make("bits_agnus", mat), c.make("bits_clip", mat)]


def small(k):
    """Everything soldered down that has no name of its own."""
    for i, (x, y, up, kind) in enumerate(lay.AXIAL):
        k.at(x, y, ZB, 90 * up)
        if kind == "r":
            k.axial(6.2, 1.2, 11.2, strip=f"res{i % 4}")
        elif kind == "b":
            k.axial(6.0, 1.7, 11.2, "bead")
        elif kind == "d":
            k.axial(5.0, 1.3, 11.2, strip="diode")
        else:
            k.axial(3.9, 1.45, 11.2, "amber" if kind == "a" else "teal")
    for i, (x, y, turn) in enumerate(lay.DISCS):
        k.at(x, y, ZB, turn).disc(9.0, 12 + i * 37 % 26, 2.3)
    for x, y, ln, up, col in lay.PACKS:
        k.at(x, y, ZB, 90 * up).box(ln, 2.4, 6.2, col, z=0.6)
        n = round(ln / 2.54)
        for i in range(n):
            k.box(0.5, 0.35, 0.8, "pin", (i - (n - 1) / 2) * 2.54, 0)
    for x, y, dia, h in lay.BIG:
        r = dia / 2
        k.at(x, y, ZB, 200)
        k.tube(
            [
                (r * 0.92, 0.4),
                (r, 1),
                (r * 0.94, 2.2),
                (r, 3),
                (r, h - 0.7),
                (r * 0.93, h, "navy"),
                (r * 0.86, h, "captop"),
                (r * 0.8, h - 0.35, "captop"),
            ],
            "navy",
            "z",
            24,
            "bigcap",
        )
        for t in (0, 90):
            k.at(x, y, ZB, t).box(r * 1.4, 0.5, 0.06, "capgrey", z=h - 0.36)
    for x, y, turn in lay.LYING:
        k.at(x, y, ZB + 2.9, turn)
        k.tube(
            [(2.2, -5.4), (2.6, -5), (2.6, -4.2), (2.35, -3.8), (2.6, -3.4), (2.6, 5.2), (2.2, 5.6, "captop")],
            "navy",
            "x",
            12,
            "sleeve",
        )
        for s in (-1, 1):
            k.wire([(-5.3, s * 1.0, 0), (-7.0, s * 1.0, -0.4), (-7.6, s * 1.2, -3)], 0.28)
    for x, y in lay.UPRIGHT:
        k.at(x, y, ZB, 30, 0, 12).can(5.6, 11.5, "navy", "sleeve")
    for x, y, turn in lay.TO92:
        k.at(x, y, ZB, turn)
        pts = [(2.3 * math.cos(math.radians(a)), 2.3 * math.sin(math.radians(a))) for a in range(-40, 221, 20)]
        n = k._add([(*p, z) for z in (2.6, 7.2) for p in pts])
        c = len(pts)
        for i in range(c):
            j = (i + 1) % c
            k.poly([n + i, n + j, n + c + j, n + c + i], "transistor")
        k.poly([n + c + i for i in range(c)], "transistor")
        for s in (-1, 0, 1):
            k.box(0.45, 0.45, 2.7, "pin", s * 1.27, 0.2)
    x, y, ln, d, h = lay.HYBRID  # a thick-film strip on a row of legs, leaning over the two chips
    k.at(x, y + 3.6, ZB, 0, 0, 24).box(ln, 1.8, h, "black", z=1.6)
    for i in range(20):
        k.at(x + (i - 9.5) * 2.54, y + 3.8, ZB).box(0.5, 0.4, 2.6, "pin")
    x, y = lay.OSC
    k.at(x, y, ZB).box(20.2, 12.8, 0.8, "plate", z=0.5)
    k.box(19, 11.6, 5.2, "plate", z=1.2, top="osc", taper=0.5)
    headers(k)
    choke(k)


def headers(k):
    for name, (x0, y, n, rows) in lay.HEADERS.items():
        cx, cy = x0 + (n - 1) * 1.27, y - (rows - 1) * 1.27
        k.at(cx, cy, ZB).box(n * 2.54, rows * 2.54, 2.6, "socket")
        for i in range(n):
            for j in range(rows):
                if (
                    name != "KB" or i != 5
                ):  # one pin of the keyboard header is left out as the key (ESTIMATE: which one)
                    k.at(x0 + i * 2.54, y - j * 2.54, ZB + 2.6).box(
                        0.64, 0.64, 6, "gold" if name != "FLOPPY" else "pin"
                    )
    x, y0, n = lay.CNX  # memory slot: two rows of pins rise from the board and bend through a black strip into the bay
    k.at(x + 1.0, y0 - (n - 1) * 1.27, ZB).box(2.4, n * 2.54, 8.0, "socket")
    for i in range(n):
        for u, z in ((-1.8, 3.4), (-4.2, 5.9)):
            k.at(x, y0 - i * 2.54, ZB).box(0.64, 0.64, z, "gold", u)
            k.box(12.4 - u, 0.64, 0.64, "gold", (12.4 + u) / 2, 0, z - 0.3)


def choke(k):
    """Filter coil of the supply on its black holder, behind the power socket."""
    x, y = lay.CHOKE
    k.at(x, y - 1.4, ZB).box(15.6, 15.5, 3.2, "black")
    k.box(3, 15, 9, "black", -6.2, 0, 3.2)
    k.box(3, 15, 9, "black", 6.2, 0, 3.2)
    n = 24
    for i in range(n):  # ring core standing up
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        s = k._add([(r * math.cos(t), q, 9.6 + r * math.sin(t)) for q in (-3, 3) for t in (a, b) for r in (3.4, 6.8)])
        for f in ((0, 1, 3, 2), (6, 7, 5, 4), (1, 5, 7, 3), (0, 2, 6, 4)):
            k.poly([s + j for j in f], "black")
    for i in range(16):  # and its turns of wire, eight on each side
        t = math.radians((i % 8) * 15 - 52 + 180 * (i > 7))
        c, z = math.cos(t), math.sin(t)
        k.wire(
            [(e * c, q, 9.6 + e * z) for e, q in ((7.4, -3.5), (7.4, 3.5), (2.9, 3.5), (2.9, -3.5), (7.4, -3.5))],
            0.42,
            ("brass", "red", "brass", "darkgreen")[i % 4],
            5,
        )
    for s in (-1, 1):
        k.wire([(s * 4, -3.6, 5), (s * 5, -6, 4.4), (s * 5.6, -7, 0)], 0.5, "brass")
        k.wire([(s * 4, 3.6, 13), (s * 4.6, 7, 9), (s * 5, 8.2, 0)], 0.5, "red")


CONN = (
    ("RGB", -173.3, 23, "cna"),
    ("PAR", -100.6, 25, None),
    ("SER", -42.9, 25, "cnb"),
    ("DISK", 15.8, 23, "cnc"),
    ("JOY2", 92.9, 9, "cnd"),
    ("JOY1", 130.5, 9, "cnd"),
)
SPAN = {9: (16.5, 25.0, 5), 23: (36, 44.3, 12), 25: (39, 47.0, 13)}


def connector_backs(k):
    """What the case hides: black bodies, two rows of legs, board locks, tin brackets of the sound sockets."""
    for _, x, pins, label in lay_conn():
        w, screws, n = SPAN[pins]
        k.at(x, 0, 0)
        k.box(screws + 9.5, 3.2, 12.2, "black", 0, 147.3, ZB + 0.6)
        k.box(screws + 8.5, 0.8, 12.8, "plate", 0, 148.8, ZB + 0.3)
        if label:
            k.box(w - 0.6, 8.6, 11.0, "black", 0, 142.0, ZB + 1.6)
            k.label(label, min(16, w - 2), 8.0, 0, 142.0, ZB + 12.66)
        else:
            k.box(w - 0.6, 2.6, 11.0, "black", 0, 145.0, ZB + 1.6)
        for i in range(n):
            u = (i - (n - 1) / 2) * 2.77
            back = 137.8 if label else 144
            k.wire(
                [(u, back, ZB + 9.6), (u, 136.4 if label else 138.4, ZB + 8.6), (u, 136.4, ZB)],
                0.42,
                "pin" if label else "gold",
            )
            if i:
                k.wire(
                    [(u - 1.4, back, ZB + 5.0), (u - 1.4, 139.2, ZB + 4.4), (u - 1.4, 139.2, ZB)],
                    0.42,
                    "pin" if label else "gold",
                )
        for s in (-1, 1):
            u = s * screws / 2
            k.box(6.4, 10.4, 1.0, "black", u, 141.5, ZB + 0.1)
            k.box(3.2, 0.8, 5.0, "plate", u, 145.6, ZB + 1.1)
            for t in (-1, 1):
                k.box(0.9, 7.0, 0.7, "plate", u + t * 1.5, 142.4, ZB + 1.2)
            k.box(4.0, 2.2, 1.1, "solder", u, 138.0, ZB + 0.05)
    for x, z in ((67.6, 17.0), (50.9, 17.0), (-206.0, 19.3)):
        for s in (-1, 1):  # bracket open to the front, with the centre contact on a long tongue
            k.at(x, 0, 0).box(0.6, 13.5, z + 5.6 - ZB, "plate", s * 7.0, 142.4, ZB)
        k.box(14.6, 0.6, z + 5.6 - ZB, "plate", 0, 148.9, ZB)
        k.wire([(0, 148.6, z), (0, 146.2, z + 0.4), (0, 137.6, z - 1.2), (0, 135.8, ZB)], 1.1, "solder")
        k.at(x, 148.6, z).tube([(4.6, -0.9), (4.6, 0), (3.0, 0.1)], "plate", "y", 16)
    k.at(-138.8, 0, 0).box(15.6, 13.6, 16.4, "black", 0, 141.8, ZB, taper=0.5)
    k.box(16.4, 2.4, 1.2, "white", 0, 146.6, ZB + 16.4)
    for s in (-1, 1):
        k.box(2.6, 5.0, 1.2, "white", s * 6.9, 143.4, ZB + 16.4)
    k.box(2.6, 12.0, 0.08, "dimple", 0, 140.6, ZB + 16.42)


def lay_conn():
    return CONN
