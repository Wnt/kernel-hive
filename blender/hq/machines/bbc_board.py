"""BBC Micro: main board (Acorn 203,000 issue 7), its chips, and the keyboard with its own board.

Machine millimetres as in bbc_case.py. Places come from bbc_layout.py; heights of the parts are
scaled from the oblique photos of the open machine (bbc.sources.md, "Inside")."""

import math

import bits
import geo
import pipeline as pl
from machines import bbc_case as case
from machines import bbc_layout as lay

X, Y, ZB = lay.X, lay.Y, lay.ZB


def planar(ob, uvs):
    """uvs(face) gives a function from a point to its place in the picture."""
    data = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        q = uvs(f)
        for li in f.loop_indices:
            data[li].uv = q(ob.data.vertices[ob.data.loops[li].vertex_index].co)


def board(m):
    a, b, c = lay.NOTCH
    pts = [(0, lay.H), (a, lay.H), (a, c), (b, c), (b, lay.H), (lay.W, lay.H), (lay.W, 0), (0, 0)]
    ob = geo.prism("bits_board", [(X(x), Y(y)) for x, y in pts], "z", ZB - 1.6, ZB, m["board"])
    ob.data.materials.append(m["solder"])
    for f in ob.data.polygons:
        f.material_index = int(f.normal.z < -0.5)
    flat = lambda c: ((c.x * lay.PXMM + lay.XM) / lay.W, 1 - (lay.YM - c.y) * lay.PXMM / lay.H)  # noqa: E731
    planar(ob, lambda f: flat if abs(f.normal.z) > 0.5 else lambda c: (0.02, 0.45))
    return ob


def small_parts(k):
    for turned, spots in ((0, lay.CAPS), (90, lay.CAPS_V)):
        for i, (x, y) in enumerate(spots):
            k.at(X(x), Y(y), ZB + 3.0, turned, 0, (i * 7 % 5 - 2) * 4)
            k.tube([(1.7, -1.1), (2.6, 0), (1.7, 1.1)], "ochre", "y", 8)
            for s in (-1, 1):
                k.wire([(s * 1.6, 0, -1.2), (s * 2.5, 0, -3.2)], 0.28, "pin", 3)
    for x, y, dia, turned in lay.DISCS:
        k.at(X(x), Y(y), ZB, 90 * turned).disc(dia, 12 if turned else 66)
    for i, (x, y, col) in enumerate(lay.BEADS):
        k.at(X(x), Y(y), ZB, i * 50).tube([(1.0, 1.6), (2.2, 2.8), (2.4, 4.4), (1.4, 6.0), (0.4, 6.4)], col, "z", 10)
        for s in (-1, 1):
            k.wire([(s * 0.7, 0, 1.8), (s * 1.3, 0, -0.2)], 0.28, "pin", 3)
    for x, y, turned, band in lay.AXIAL:
        k.at(X(x), Y(y), ZB, 90 * turned)
        if band == "d":
            k.axial(4.4, 1.0, 12.2, strip="diode")
        else:
            k.axial(6.4, 1.2, 12.2, strip=f"res{band}")
    for i, (x, y, way) in enumerate(lay.STANDING):
        k.at(X(x), Y(y), ZB, way).tube([(0.7, 1.2), (1.2, 1.7), (1.2, 7.0), (0.7, 7.5)], "resistor", "z", 8)
        k.tube([(1.24, 2.4), (1.24, 3.0)], ("red", "brown", "yellow")[i % 3], "z", 8)
        k.tube([(1.24, 3.6), (1.24, 4.2)], ("brown", "black", "red")[i % 3], "z", 8)
        k.wire([(0, 0, 7.4), (0.6, 0, 8.4), (2.0, 0, 8.4), (2.5, 0, 7.4), (2.5, 0, -0.2)], 0.28, "pin", 4)
    for x, y, turn in lay.TRANSISTORS:
        k.at(X(x), Y(y), ZB, turn)
        half = [(2.3 * math.cos(math.radians(t)), 2.3 * math.sin(math.radians(t))) for t in range(-35, 216, 25)]
        lo, hi = (k._add([(px, py, z) for px, py in half]) for z in (2.8, 7.4))
        n = len(half)
        for i in range(n):
            k.poly([lo + i, lo + (i + 1) % n, hi + (i + 1) % n, hi + i], "transistor")
        k.poly([hi + i for i in range(n)], "transistor")
        k.poly([lo + i for i in reversed(range(n))], "transistor")
        for q in (-1.27, 0, 1.27):
            k.wire([(q, 0, 2.9), (q, 0, -0.2)], 0.25, "pin", 3)
    for x, y, turned, ln, dia in lay.LYING:
        r = dia / 2
        k.at(X(x), Y(y), ZB + r + 0.2, 90 * turned)
        h = ln / 2
        k.tube(
            [
                (r * 0.8, -h),
                (r, -h + 0.6),
                (r, -h + 1.6),
                (r * 0.9, -h + 2.1),
                (r, -h + 2.6),
                (r, h - 0.4),
                (r * 0.8, h),
            ],
            "blue",
            "x",
            14,
            "lying",
        )
        for s in (-1, 1):
            k.wire([(s * h, 0, 0), (s * (h + 1.6), 0, 0), (s * (h + 2.4), 0, -r - 0.4)], 0.32)
    for i, (x, y) in enumerate(lay.CANS):
        k.at(X(x), Y(y), ZB, 40 * i, 0, 4 * i - 5).tube(
            [(2.4, 0.4), (2.6, 0.9), (2.6, 8.6), (2.2, 9.2, "white")], "redcan", "z", 14
        )


def placed_parts(k):
    """The parts that occur once."""
    for x, y, nx, ny in lay.JUMPERS:
        for i in range(nx):
            for j in range(ny):
                k.at(X(x) + (i - (nx - 1) / 2) * 2.54, Y(y) + (j - (ny - 1) / 2) * 2.54, ZB)
                k.box(0.64, 0.64, 8.2, "gold")
        # the shunts join two pins each
        if ny == 1:
            k.at(X(x), Y(y), ZB).box(5.0, 2.4, 6.0, "bluebox", z=1.6)
        else:
            for i in range(nx):
                for j in range(ny // 2):
                    k.at(X(x) + (i - (nx - 1) / 2) * 2.54, Y(y) + (j * 2 - ny / 2 + 1) * 2.54, ZB).box(
                        2.4, 5.0, 6.0, "bluebox", z=1.6
                    )
    for x, y in lay.TABS.values():
        k.at(X(x), Y(y), ZB).box(0.8, 6.3, 8.0, "pin")
    # header strips: rows of pins through a low black bar
    for (x, y, n), col in ((lay.PL13, "socket"), (lay.PL14, "socket"), (lay.PL15, "red")):
        k.at(X(x), Y(y), ZB).box(n * 2.54, 2.4, 2.5, col)
        for i in range(n):
            k.at(X(x) + (i - (n - 1) / 2) * 2.54, Y(y), ZB).box(0.64, 0.64, 8.6, "pin")
    x, y, ln = lay.SIL
    k.at(X(x), Y(y), ZB, 90).box(ln, 1.9, 5.6, "silpack", z=0.6)
    x, y, ln = lay.SIL2
    k.at(X(x), Y(y), ZB, 90).box(ln, 1.9, 5.6, "silpack", z=0.6)
    k.at(X(lay.RELAY[0]), Y(lay.RELAY[1]), ZB).box(16, 10.2, 11, "bluebox", z=0.4, taper=0.25)
    k.at(X(lay.TRIM[0]), Y(lay.TRIM[1]), ZB).tube(
        [(3.9, 0.3), (3.9, 3.8), (2.6, 4.2), (1.5, 4.2, "brass"), (1.5, 5.4, "brass"), (0.4, 5.4, "brass")],
        "trimgreen",
        "z",
        16,
    )
    for (x, y), turned in ((lay.VR1, 0), (lay.VR2, 1)):
        k.at(X(x), Y(y), ZB, 90 * turned).box(9.5, 5.6, 6.6, "yellow", z=0.3, taper=0.15)
        k.tube([(1.2, 6.9), (1.2, 7.5)], "brass", "z", 10)
    # wire-wound resistor of the 5 V rail, standing askew
    k.at(X(lay.BIGRES[0]), Y(lay.BIGRES[1]), ZB + 6.2, 62)
    k.tube(
        [(1.8, -6.6), (2.6, -6.0), (2.6, -4.9), (2.3, -4.4), (2.3, 4.4), (2.6, 4.9), (2.6, 6.0), (1.8, 6.6)],
        "capgrey",
        "x",
        12,
    )
    k.tube([(2.36, -1.2), (2.36, 0.2)], "brown", "x", 12)
    k.wire([(6.6, 0, 0), (8.6, 0, 0.8), (9.4, -2, -1), (8.8, -3.4, -6.4)], 0.4)
    k.wire([(-6.6, 0, 0), (-8.0, 0, -0.6), (-8.4, 0, -6.4)], 0.4)
    k.at(X(940), Y(320), ZB, 90).box(6.4, 3.0, 6.6, "film", z=0.8, taper=0.5)
    k.at(X(48), Y(48), ZB).tube([(1.9, 0.01), (1.9, 0.03)], "black", "z", 12)


def sockets(k):
    spots = [(x, y, n) for _, _, x, y, n, _, s, _ in lay.CHIPS if s and n > 16] + [(x, y, 28) for _, x, y in lay.EMPTY]
    for x, y, n in spots:
        ln = n / 2 * 2.54
        k.at(X(x), Y(y), ZB)
        for s in (-1, 1):
            k.box(3.0, ln + 0.6, 3.6, "socket", x=s * 7.62)
            k.box(12.4, 1.8, 3.2, "socket", y=s * (ln / 2 - 0.6))
            for i in range(n // 2):
                cx, cy = s * 7.62, (i - (n / 2 - 1) / 2) * 2.54  # one face each: only the top shows
                q = k._add([(cx + u * 0.5, cy + v * 0.65, 3.64) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                k.poly([q, q + 1, q + 2, q + 3], "pin")
        k.box(12.4, 2.6, 3.2, "socket")


def rear_blocks(k):
    """Bodies behind the round sockets, the bracket of the 15-way socket, the aerial modulator."""
    for x, _ in case.DINS:
        k.at(x, 0, 0).box(20.0, 4.4, 21.0, "black", y=335.0, z=ZB - 0.2)
        k.at(x, 0, 17.0).tube([(8.7, 322.5), (9.0, 323.2), (9.0, 333)], "black", "y", 20)
        k.at(x, 0, ZB).box(17.0, 5.5, 5.0, "black", y=326)
        for i in range(5):
            k.at(x + (i - 2) * 3.0, 0, 0).wire([(0, 322.8, 15), (0, 320.4, 13), (0, 319.4, ZB - 0.2)], 0.45, "pin", 4)
    x = -4.9
    for s in (-1, 1):
        k.at(x + s * 18.2, 0, ZB).box(4.6, 14, 6.0, "black", y=331.5)
        k.box(4.6, 3.0, 13.2, "black", y=337.2)
    k.at(x, 0, ZB).box(32.0, 10.0, 11.6, "black", y=333.2, z=1.0)
    for i in range(15):
        row = i % 2
        k.at(x + (i - 7) * 1.4, 0, ZB).wire(
            [(0, 328.4, 5.2 + row * 2.8), (0, 325.6 - row * 2.4, 5.0 + row * 2.4), (0, 325.0 - row * 2.6, -0.2)],
            0.4,
            "gold",
            4,
        )


def crystals(m):
    """Two drawn cans with round ends: the 16 MHz one stands, the 17.73 MHz one lies on the board."""
    x, y = X(lay.XTAL1[0]), Y(lay.XTAL1[1])
    ring = lambda w, d, z: geo.xy(geo.rrect(w, d, min(w, d) / 2 - 0.01, 6, x, y), z)  # noqa: E731
    rows = [ring(4.9, 11.4, ZB + 0.5), ring(4.9, 11.4, ZB + 1.2), ring(4.0, 10.5, ZB + 1.3), ring(4.0, 10.5, ZB + 12.4)]
    out = [geo.loft("xtal", [*rows, ring(3.4, 9.9, ZB + 13.1), ring(2.2, 8.7, ZB + 13.4)], m["steel"])]
    x, y = X(lay.XTAL2[0]) - 0.6, Y(lay.XTAL2[1]) - 1.3
    lie = lambda w, h, q: geo.xz(geo.rrect(w, h, h / 2 - 0.01, 6, x, ZB + 2.5), q)  # noqa: E731
    rows = [lie(8.7, 2.2, y - 2.9), lie(9.9, 3.4, y - 2.6), lie(10.5, 4.0, y - 2.0), lie(10.5, 4.0, y + 2.0)]
    out.append(geo.loft("xtal", [*rows, lie(11.4, 4.8, y + 2.1), lie(11.4, 4.8, y + 2.7)], m["steel"]))
    for o in out:
        geo.shade(o)
    return out


def modulator(m, k):
    x0, x1, y0, y1 = lay.MODULATOR
    x0, x1, hi, lo = X(x0), X(x1), Y(y0), Y(y1)
    cx, cy = (x0 + x1) / 2, (lo + hi) / 2
    z = ZB + 21.0
    out = [geo.box("modcan", (x1 - x0, hi - lo - 0.6, 20.6), (cx, cy, ZB + 0.4), m["tin"], 0.7, 2)]
    for i in range(4):  # spring tongues of the lid along the front
        out.append(geo.box("modtab", (5.4, 0.7, 6.0), (x0 + 7 + i * 9, lo + 0.1, z - 7), m["tin"], 0.25, 1))
    k.at(cx - 1.6, cy - 0.6, z + 0.03).label("um1233", 30, 17)
    k.at(X(3010), Y(197), z).tube([(2.2, 0.05), (2.2, 0.08)], "black", "z", 14)
    k.tube([(1.0, 0.08), (1.0, 0.1)], "brown", "z", 8)
    return out


def main_board(m, uv, rects):
    k = bits.Kit(uv, rects)
    small_parts(k)
    placed_parts(k)
    sockets(k)
    rear_blocks(k)
    can = modulator(m, k)
    for ref, x, y, pins, _ in lay.ACROSS:
        k.at(X(x), Y(y), ZB, 90).dip(pins, 7.62, ref)
    for part, ref, x, y, pins, wide, socket, _ in lay.CHIPS:
        if part == "fixed":
            k.at(X(x), Y(y), ZB).dip(pins, 15.24 if wide else 7.62, ref, False, 3.6 if socket and wide else 0)
    for _, cx, n in lay.HEADERS:  # the angled pins behind the bus headers
        for i in range(n // 2):
            x = cx + (i - (n / 2 - 1) / 2) * 2.54
            for z, py in ((10.6, lay.PIN_ROW), (13.2, lay.PIN_ROW - 25)):
                k.at(x, 0, 0).wire([(0, 112.8, z), (0, Y(py), z), (0, Y(py), ZB - 0.2)], 0.32, "pin", 4)
    return [board(m), *can, *crystals(m), k.make("bits_fixed", m["bits"])]


def chips(m, uv, rects):
    out = {}
    for part, ref, x, y, pins, wide, socket, _ in lay.CHIPS:
        if part != "fixed":
            k = out.setdefault(part, bits.Kit(uv, rects))
            k.at(X(x), Y(y), ZB).dip(pins, 15.24 if wide else 7.62, ref, False, 3.6 if socket else 0)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


# --- keyboard: drawn flat, z = 0 is the surface of the key panel ---------------------------------


def keyboard(m, uv, rects, spots):
    """Board, key plate and the small parts along the rear edge. spots: middles of the keys."""
    x0, x1, y0, y1 = lay.KB
    z = lay.KB_Z
    pcb = geo.prism("bits_kb", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", z - 1.6, z, m["kb"])
    geo.cut(pcb, [geo.cylinder("t", r, z - 4, z + 4, "z", None, (x, y), 18) for x, y, r in lay.KB_HOLES], m["kb"])
    w, h = x1 - x0, y1 - y0
    top = lambda c: ((c.x - x0) / w, 0.5 + (c.y - y0) / h / 2)  # noqa: E731
    back = lambda c: ((c.x - x0) / w, (c.y - y0) / h / 2)  # noqa: E731
    planar(pcb, lambda f: top if f.normal.z > 0.5 else back if f.normal.z < -0.5 else lambda c: (0.5, 0.995))
    out = [pcb]
    # black steel plate, its rim folded down to the board
    pts = [(lay.KX(x, 5.0), lay.KY(y, 5.0)) for x, y in lay.PLATE]
    out.append(geo.prism("plate", pts, "z", lay.PLATE_Z - 1.2, lay.PLATE_Z, m["kbplate"], 0.5, 1))
    k = bits.Kit(uv, rects)
    for i, a in enumerate(pts):
        b = pts[(i + 1) % len(pts)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
        k.box(ln - 1, 1.0, 5.6, "black", y=0.6, z=lay.PLATE_Z - 6.4)
    for x, y in spots:
        k.at(x, y, 0).box(14.4, 14.4, 3.4, "void", z=lay.PLATE_Z, taper=0.8)
    for ref, px, py, n, _ in lay.KB_CHIPS:
        k.at(lay.KX(px), lay.KY(py), z, 90).dip(n, 7.62, ref)
    for x, y in lay.KB_DISCS:
        k.at(lay.KX(x), lay.KY(y), z).disc(8.4, 70)
    x, y = (lay.KX(lay.KB_CAN[0]), lay.KY(lay.KB_CAN[1]))
    k.at(x, y, z + 2.6, 24).tube([(2.0, -5.6), (2.5, -5), (2.5, 5), (2.0, 5.6)], "blue", "x", 14, "lying")
    for s in (-1, 1):
        k.wire([(s * 5.6, 0, 0), (s * 7.2, 0, 0), (s * 7.6, 0, -2.6)], 0.3)
    px, py, n = lay.KB_HEAD
    x, y = lay.KX(px), lay.KY(py)
    k.at(x, y, z).box(n * 2.54, 2.5, 2.5, "brown")
    for i in range(n):
        k.at(x + (i - (n - 1) / 2) * 2.54, y, z).wire(
            [(0, 0, -2.6), (0, 0, 3.6), (0, 0.4, 4.0), (0, 8.0, 4.0)], 0.32, "pin", 4
        )
    for a, b, c, d in lay.KB_LINKS:
        a, b, c, d = lay.KX(a), lay.KY(b), lay.KX(c), lay.KY(d)
        k.at(0, 0, 0).wire([(a, b, z - 0.2), (a, b, z + 0.9), (c, d, z + 0.9), (c, d, z - 0.2)], 0.28, "pin", 4)
    for x, y, r in lay.KB_HOLES[2:]:  # nuts of the two screws that hold the board
        k.at(x, y, z, 20).tube([(3.1, 0), (3.1, 2.2), (1.6, 2.2)], "black", "z", 6)
    out.append(k.make("bits_keyboard", m["bits"]))
    return [case.tilted(o) for o in out]


def speaker(m, uv):
    """Loudspeaker under a thin black plate: a round opening cut flat above and below, with eleven bars."""
    x0, x1, y0, y1 = lay.SPEAKER
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    zt, r, flat = -4.4, 25.4, 18.2
    out = [geo.box("cover", (x1 - x0, y1 - y0, 1.8), (cx, cy, zt - 1.8), m["black"], 0.7, 2)]
    pitch, w = 2 * r / 12, 1.5
    gaps = []
    for i in range(12):
        a, b = -r + i * pitch + (w / 2 if i else 0.2), -r + (i + 1) * pitch - (w / 2 if i < 11 else 0.2)
        arc = [(x, min(flat, math.sqrt(max(0.5, r * r - x * x)))) for x in (a + (b - a) * q / 3 for q in range(4))]
        pts = [(cx + x, cy - h) for x, h in arc] + [(cx + x, cy + h) for x, h in reversed(arc)]
        gaps.append(geo.prism("t", pts, "z", zt - 4, zt + 2, None))
    geo.cut(out[0], gaps, m["black"])
    k = bits.Kit(uv)
    k.at(cx, cy, 0)
    for i in range(1, 12):  # the bars are deeper than the plate
        x = -r + i * pitch
        k.box(w, 2 * min(flat, math.sqrt(r * r - x * x)) + 0.6, 2.2, "black", x=x, z=zt - 3.4)
    k.at(cx, cy - 2.4, 0)  # the loudspeaker: tinned rim, black cone, magnet on the board
    k.tube([(15, lay.KB_Z + 0.1), (24.6, -12.0), (26.0, -9.6), (26.0, -8.6), (24.9, -8.2), (24.4, -8.5), (23.0, -9.4, "void"), (9.0, -13.4, "void"), (6.0, -12.4, "void"), (0.4, -11.6, "void")], "crystal", "z", 36)  # fmt: skip
    for sx in (-1, 1):  # legs of the plate
        for sy in (-1, 1):
            k.at(cx + sx * 27.6, cy + sy * 19.0, 0).box(2.4, 2.4, zt - 1.7 - lay.KB_Z, "black", z=lay.KB_Z)
    for i, col in enumerate(("leadred", "leadblack")):  # the lead runs over the board to its rear edge
        k.at(0, 0, lay.KB_Z + 1.0).wire(
            [
                (x1 - 6, cy - 9 + i * 2, 1),
                (x1 + 2, cy - 6 + i * 2, 0),
                (x1 + 3 - i * 1.8, y1 - 10, 0),
                (x1 + 3 - i * 1.8, y1 - 3.7, 0.2),
            ],
            0.8,
            col,
            6,
        )
    out.append(k.make("bits_speaker", m["bits"]))
    return [case.tilted(o) for o in out]
