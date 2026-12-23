"""The main board of the Amiga 3000 with everything on it, and the slot board that stands in it. Places come from a3000_layout.py;
frame as in a3000_unit.py. Heights of the small parts are ESTIMATED from photographs taken at a slant."""

import math

import bits
import geo
import pipeline as pl

from machines import a3000_layout as lay
from machines import a3000_rear as rear

ZB, TH = lay.ZB, lay.TH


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
            uv[li].uv = (0.93, 0.02) if side else ((c.x - lay.BX[0]) / w, (c.y - lay.BY[0]) / h)
    return ob


# --- chips --------------------------------------------------------------------


class Loose(bits.Kit):
    """Chips that come out of their sockets: the same chip without the socket, which stays on the board."""

    def box(self, w, d, h, col, *a, **kw):
        if col != "socket":
            super().box(w, d, h, col, *a, **kw)


def dips(kits, sock, uv, rects):
    for part, _, x, y, pins, wide, turn, socket, lines in lay.CHIPS:
        k = kits.setdefault(part, Loose(uv, rects)) if part else sock
        k.at(x, y, ZB, turn)
        k.dip(pins, wide, f"chip{pins}" + "|".join(lines), bool(socket))
        if socket:
            ln = pins * 1.27 + 0.6
            sock.at(x, y, ZB, turn)
            for s in (-1, 1):  # open frame: two rails and three bridges
                sock.box(3.4, ln, 3.6, "socket", s * wide / 2, 0)
                for i in range(pins // 2):
                    c = (s * wide / 2, (i - (pins / 2 - 1) / 2) * 2.54)
                    sock.quad(
                        [
                            (c[0] - 0.5, c[1] - 0.45, 3.63),
                            (c[0] + 0.5, c[1] - 0.45, 3.63),
                            (c[0] + 0.5, c[1] + 0.45, 3.63),
                            (c[0] - 0.5, c[1] + 0.45, 3.63),
                        ],
                        (*uv["pin"], *uv["pin"]),
                    )
            for t in (-1, 0, 1):
                sock.box(wide - 3.2, 2.4, 2.4, "socket", 0, t * (ln / 2 - 1.2))


def square(k, sock, x, y, n, socket, label):
    """PLCC with n pins a side, in a socket with an open well or straight on the board."""
    c = n * 0.635 + 1.3  # half the chip
    z = ZB + (3.2 if socket else 0.3)
    k.at(x, y, z).box(2 * c, 2 * c, 4.2, "chip", top=label, taper=0.5, floor=True)
    for t in range(4):
        k.at(x, y, z, 90 * t)
        for i in range(n):
            k.box(0.6, 0.4, 3.0, "pin", (i - (n - 1) / 2) * 1.27, c + 0.15, 0.0 if socket else -0.25)
    if not socket:
        return
    a, q = c + 2.9, c + 0.4
    for t in range(4):
        sock.at(x, y, ZB, 90 * t)
        sock.box(2 * a, a - q, 7.8, "socket", 0, (a + q) / 2)
        for i in range(n):
            sock.box(0.7, 0.14, 5.4, "pin", (i - (n - 1) / 2) * 1.27, q - 0.07, 2.0)
    sock.at(x, y, ZB).box(2 * q, 2 * q, 1.0, "socket")


def cpu(k):
    """68030 in a plastic flat pack: 33 gull-wing legs a side."""
    x, y = lay.CPU
    k.at(x, y, ZB + 0.4).box(24.2, 24.2, 3.6, "chip", top="cpu", taper=0.5, floor=True)
    for t in range(4):
        k.at(x, y, ZB, 90 * t)
        for i in range(33):
            u, w = (i - 16) * 0.635, 0.19
            n = k._add(
                [(u + s * w, d, z) for d, z in ((12.0, 2.3), (12.7, 2.3), (13.2, 0.15), (14.3, 0.1)) for s in (-1, 1)]
            )
            for j in (0, 2, 4):
                k.poly([n + j, n + j + 1, n + j + 3, n + j + 2], "pin")


# --- everything soldered down -----------------------------------------------------


def standing(k, w, h, th, label, z=1.6):
    """Circuit on a ceramic strip, standing on one row of legs; its print looks to the front."""
    k.box(w, th, h, "chip", z=z)
    k.quad(
        [
            (-w / 2, -th / 2 - 0.04, z),
            (w / 2, -th / 2 - 0.04, z),
            (w / 2, -th / 2 - 0.04, z + h),
            (-w / 2, -th / 2 - 0.04, z + h),
        ],
        label,
    )
    for i in range(int(w / 2.54)):
        k.box(0.5, 0.35, 1.8, "pin", (i - (int(w / 2.54) - 1) / 2) * 2.54)


def small(k):
    for i, (x, y, t) in enumerate(lay.RESISTORS):
        k.at(x, y, ZB, 0 if t else 90).axial(6.2, 1.15, 11.2, strip=f"res{i % 4}", n=6)
    for x, y, t in lay.CAPS:
        k.at(x, y, ZB, 0 if t else 90).axial(3.7, 1.3, 7.6, "amber", n=6)
    for x0, x1, y, n, col in lay.FILTERS:
        for i in range(n):
            k.at(x0 + i * (x1 - x0) / (n - 1), y, ZB + 2.0).tube(
                [(0.8, -4.6), (1.5, -3.6), (1.5, 3.6), (0.8, 4.6)], "brown" if col == "amber" else col, "y", 7
            )
    for x, y in lay.SIDE_FILTERS:
        k.at(x, y, ZB + 1.9).tube([(0.8, -5.0), (1.4, -4.2), (1.4, 4.2), (0.8, 5.0)], "brown", "x", 7)
    for x, y, ln, t, col in lay.PACKS:
        k.at(x, y, ZB, 0 if t else 90).box(ln, 2.2, 5.6, col, z=0.7, taper=0.3)
    for i, (x, y, _) in enumerate(lay.CRYSTALS):
        k.at(x, y, ZB).box(20.2, 12.8, 0.8, "plate", z=0.5)
        k.box(19, 11.6, 4.8, "plate", z=1.2, top=f"xtal{i}", taper=0.6)
    for x, y, w, t in lay.HYBRIDS:
        standing(k.at(x, y, ZB, 0 if t else -90), w, 17.0, 2.4, "hybrid")
    for x, y, dia, h in lay.CANS:
        k.at(x, y, ZB, 40)
        k.can(dia, h, "navy", "sleeve")
        for t in (0, 90):
            k.at(x, y, ZB, 40 + t).box(dia * 0.6, 0.4, 0.05, "capgrey", z=h + 0.4)
    for i, (x, y, t) in enumerate(lay.LYING):
        c = "sky" if i % 3 else "navy"
        k.at(x, y, ZB + 2.7, t).tube(
            [(2.0, -5.4), (2.5, -5.0), (2.5, -4.1), (2.25, -3.7), (2.5, -3.3), (2.5, 5.0), (2.0, 5.4, "captop")],
            c,
            "x",
            10,
        )
        for s in (-1, 1):
            k.wire([(-5.3, s, 0), (-6.8, s, -0.4), (-7.4, s, -2.8)], 0.28)
    for x, y in lay.DISCS:
        k.at(x, y, ZB, 0).box(5, 2.6, 6.4, "amber", z=1.2, taper=0.8)
    for x, y, n, t in lay.JUMPERS:
        k.at(x, y, ZB, 0 if t else 90).box(n * 2.54, 2.5, 2.4, "socket")
        for i in range(n):
            k.box(0.64, 0.64, 8, "gold", (i - (n - 1) / 2) * 2.54)
        k.box(5.0, 2.5, 6.0, "black", -1.27, 0, 2.6)
    for x, y in lay.TO92:
        k.at(x, y, ZB).box(4.6, 3.6, 4.6, "transistor", z=2.2, taper=0.3)
        for s in (-1, 0, 1):
            k.box(0.45, 0.45, 2.4, "pin", s * 1.27)
    for x, y, col in ((lay.bx(224.5), lay.by(314), "trimblue"), (lay.bx(101), lay.by(442), "trimyellow")):
        k.at(x, y, ZB).tube([(3.4, 0.4), (3.4, 4.2), (2.9, 4.6)], col, "z", 12)
        k.box(2.6, 0.7, 0.08, "black", z=4.6)
    k.at(lay.bx(91), lay.by(466), ZB + 1.8, 80).tube(
        [(1.2, -4.2), (1.5, -3.9), (1.5, 4.0), (1.1, 4.2)], "crystal", "x", 9
    )
    x, y = lay.BATTERY  # barrel battery lying along the board
    k.at(x, y, ZB + 7.4).tube(
        [(4, -10.4, "captop"), (6.3, -10.0), (7.0, -9.0), (7.0, 9.0), (6.3, 10.0), (4, 10.4, "captop")],
        "battery",
        "y",
        20,
        "varta",
    )
    for s in (-1, 1):
        k.wire([(0, s * 10.3, 1), (0, s * 11.4, 0), (0, s * 11.4, -7.4)], 0.6, "captop")


def sockets(k):
    """Slot connectors, memory sockets, headers."""
    for _, x, y, ln, n in lay.SLOTS:
        k.at(x, y, ZB, -90).box(ln, 9.4, 15.6, "black", top=f"slot{n}")
    x, y, ln = lay.FAST
    k.at(x, y, ZB).box(ln, 7.8, 14.6, "black", top="fast")
    for s in (-1, 1):
        k.box(3.0, 6.4, 17.0, "black", s * (ln / 2 + 1.4), 0, 0, taper=0.4)
    for x, y, step, rows in lay.ZIP:
        for r in range(rows):
            k.at(x, y - r * step, ZB).box(26.4, step - 0.35, 3.8, "socket", top="zip")
            if r % 4 == 0:
                k.box(25.4, 2.7, 9.2, "chip", 0, 0, 4.4, taper=0.2)
                for i in range(20):
                    k.box(0.4, 0.3, 0.7, "pin", (i - 9.5) * 1.27, 0.8 if i % 2 else -0.8, 3.8)
    x, y = lay.POWER
    k.at(x, y, ZB).box(16.2, 21.8, 12.6, "white", taper=0.2)
    for i in range(3):
        for j in range(5):
            k.box(3.4, 3.2, 0.06, "black", (i - 1) * 5.0, (j - 2) * 4.1, 12.6)
    for x, y, n in (lay.SCSI, lay.FLOPPY):
        k.at(x, y, ZB).box(n * 2.54 + 6.5, 8.6, 1.4, "black")
        for s in (-1, 1):
            k.box(n * 2.54 + 6.5, 1.1, 8.8, "black", 0, s * 3.75)
            k.box(1.3, 8.6, 8.8, "black", s * (n * 1.27 + 2.6), 0)
        for i in range(n):
            for s in (-1, 1):
                k.box(0.6, 0.6, 7.2, "gold", (i - (n - 1) / 2) * 2.54, s * 1.27)
    x, y = lay.LED
    k.at(x, y, ZB).box(8.4, 5.4, 3.0, "socket")
    for i in range(3):
        k.box(0.64, 0.64, 8, "gold", (i - 1) * 2.54)


def ports_inside(k):
    """What the rear panel hides: bodies, legs and brackets of the connectors, from the panel in to the board."""
    y1 = rear.REAR - 0.3
    for v, z, w, label, tall in (
        (51.6, 14.4, 53, "cna", 0),
        (112.7, 14.5, 50, "cnb", 0),
        (179.0, 14.6, 53, "cnc", 1),
        (238.4, 14.8, 50, "cna", 0),
        (282.2, 15.0, 31, None, 0),
    ):
        x, top = rear.X(v), z + (31.2 if tall else 6.6)
        k.at(x, 0, 0)
        k.box(w, 3.0, top - ZB, "black", 0, y1 - 1.6, ZB)
        k.box(w - 1, 0.7, top - ZB + 0.6, "plate", 0, y1 - 0.2, ZB)
        d = 20.0 if tall else 13.0
        k.box(w - 16, d, top - ZB - 0.8, "black", 0, y1 - 3 - d / 2, ZB + 0.3, taper=0.3)
        if label:
            k.label(label, 15, 8.4, 0, y1 - 3 - d / 2, top - 0.46)
        for s in (-1, 1):  # board locks
            k.box(6.4, 11, 1.0, "black", s * (w / 2 - 4), y1 - 8, ZB)
            k.box(4.4, 8, 0.9, "solder", s * (w / 2 - 4), y1 - 8.4, ZB + 1.0)
            k.box(4.4, 0.8, 5.4, "plate", s * (w / 2 - 4), y1 - 4.0, ZB + 1.0)
        n = 13 if w > 40 else 8
        for i in range(n):
            u = (i - (n - 1) / 2) * (2.77 if n > 8 else 1.6)
            k.box(0.5, 0.5, 4.5, "pin", u, y1 - 3.4 - d, ZB)
    x = rear.X(312.2)  # scan-doubler switch and the two sound sockets
    k.at(x, 0, 0).box(9.6, 9.6, 13.2, "plate", 0, y1 - 8.6, ZB, taper=0.2)
    k.wire([(0, y1 - 13, ZB + 8), (0, y1 - 24, ZB + 7), (0, y1 - 26, ZB)], 0.7, "gold")
    for v, col in ((331.4, "red"), (344.6, "white")):
        k.at(rear.X(v), 0, 0).box(11.4, 15.6, 13.6, col, 0, y1 - 8.0, ZB, taper=0.3)
        k.box(4.0, 1.4, 9, "plate", 0, y1 - 16.4, ZB)


def side_inside(k):
    """Backs of the keyboard and mouse sockets on the right edge."""
    x1 = 166.4
    for y in (257.0, 286.4):
        k.at(x1, y, 0, -90)  # now +y runs out of the side
        k.box(28.6, 2.6, 13.4, "black", 0, -1.4, ZB)
        k.box(16.4, 10.4, 11.6, "black", 0, -7.8, ZB + 0.3, taper=0.3)
        for s in (-1, 1):
            k.box(5.6, 6.4, 1.6, "plate", s * 11, -6.0, ZB)
        for i in range(5):
            k.box(0.5, 0.5, 4, "pin", (i - 2) * 2.77, -13.4, ZB)
    k.at(x1, rear.KBD[0], 0, -90).box(18.6, 14.0, 19.6, "black", 0, -7.2, ZB, taper=0.4)
    k.box(14.6, 0.5, 14, "plate", 0, -14.4, ZB)


def mainboard(m, uv, rects):
    """(objects of the bare board, {part: objects} of what comes off it)."""
    sock, kits = bits.Kit(uv, rects), {}
    dips(kits, sock, uv, rects)
    for part, ref, x, y, n, socket, _ in lay.PLCC:
        square(kits.setdefault(part, Loose(uv, rects)), sock, x, y, n, socket, "sq" + ref)
    cpu(kits["ic_cpu"])
    kits["ic_dmac"] = join(kits["ic_dmac"], kits.pop("ic_scsi"))
    small(sock)
    sockets(sock)
    ports_inside(sock)
    side_inside(sock)
    return [board(m), sock.make("bits_small", m["bits"])], {
        p: [k.make("bits_" + p, m["bits"])] for p, k in kits.items()
    }


def join(a, b):
    n = len(a.v)
    a.v += b.v
    a.f += [[i + n for i in f] for f in b.f]
    a.t += b.t
    return a


def screws(uv, rects, mat):
    """Six screws with wide washers hold the board on the spacers of the pan."""
    k = bits.Kit(uv, rects)
    for x, y in lay.HOLES:
        k.at(x, y, ZB + 0.05).tube(
            [(1.4, -3.6), (1.4, 0), (4.6, 0), (4.6, 0.7), (3.3, 0.8), (3.3, 1.8), (2.3, 2.6)], "solder", "z", 14
        )
        for w, d in ((3.2, 0.7), (0.7, 3.2)):
            k.box(w, d, 0.06, "black", z=2.6)
    return k.make("bits_fix", mat)


# --- slot board -------------------------------------------------------------------


def slotboard(m, uv, rects):
    """Stands in the two long sockets; four levels of connectors look to the left."""
    x, t = lay.DX, 0.8
    y0, z0, z1, zf = lay.DREAR, lay.DZ0, lay.DZ1, lay.FZ
    (a0, al, _), (b0, bl, _) = lay.FINGERS
    s0, sz = lay.STEP7
    u = [
        (0, z1),
        (0, z0),
        (a0, z0),
        (a0, zf),
        (a0 + al, zf),
        (a0 + al, z0),
        (b0, z0),
        (b0, zf),
        (b0 + bl, zf),
        (b0 + bl, z0),
        (lay.DLEN, z0),
        (lay.DLEN, z1),
        (s0 + 4.4, z1),
        (s0 + 4.4, sz),
        (s0, sz),
        (s0, z1),
    ]
    ob = geo.prism("bits_slotboard", [(y0 - a, z) for a, z in reversed(u)], "x", x - t, x + t, m["daughter"])
    lays = pl.layer(ob.data, "art").data
    h = z1 - zf
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            v = 1 - (z1 - c.z) / (2 * h) - (0.5 if f.normal.x > 0.5 else 0)
            lays[li].uv = ((y0 - c.y) / lay.DLEN, v) if abs(f.normal.x) > 0.5 else (0.51, 0.6)
    k = bits.Kit(uv, rects)

    def on(a, z):  # local frame on the component side: x along the board to the front, y up, z out to the left
        k.at(x - t, y0 - a, z)
        k.m = k.m @ TURN
        return k

    for a, ln, z, n, _ in lay.DCONN:
        on(a + ln / 2, z).box(ln, 9.2, 15.4, "black", top=f"slot{n}")
    for a, z in lay.DCANS:
        k.m = on(a, z).m @ UP3
        k.tube(
            [(2.4, -6.6), (3.1, -6.0), (3.1, -5.0), (2.8, -4.6), (3.1, -4.2), (3.1, 6.2), (2.4, 6.6, "captop")],
            "navy",
            "x",
            12,
        )
        for s in (-1, 1):
            k.wire([(s * 6.4, 0, 0), (s * 9.4, 0, 0), (s * 10, 0, -3.2)], 0.3)
    for a, b, z, col in lay.DPACKS:
        on((a + b) / 2, z).box(b - a, 2.2, 5.0, col, z=0.3, taper=0.3)
    for a, z in lay.DCAPS:
        on(a, z).box(2.1, 4.4, 3.0, "amber", taper=0.5)
    for a, z, _ in lay.DCHIPS:
        on(a, z)
        k.m = k.m @ QUARTER
        k.dip(14, 7.62, next(n for n in rects if n.startswith("chip14")))
    for i, (a, z) in enumerate(lay.DRES):
        on(a, z).axial(6.2, 1.15, 10.4, strip=f"res{i % 4}", n=6)
    return [ob, k.make("bits_slots", m["bits"])]


if bits.Matrix:
    # columns: where the local x, y and z point: to the front, up, to the left
    TURN = bits.Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    UP3 = bits.Matrix.Translation((0, 0, 3.2))
    QUARTER = bits.Matrix.Rotation(math.radians(90), 4, "Z")
