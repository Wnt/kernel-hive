"""Main board of the Commodore CBM 610 with everything on it, for cbm610_open.py. Places: cbm610_layout.py; pictures:
cbm610_inart.py. Frame of the case (cbm610_case.py). ESTIMATE: heights of the parts and the bodies behind the rear sockets."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import cbm610_layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

X, Y, ZB = lay.X, lay.Y, lay.ZB
WIRE = 0.33


def slab(name, pts, z0, z1, holes, m, faces, uv, edge):
    """Plate with round holes; the upper and the lower face take their picture from the place."""
    ob = geo.prism(name, pts, "z", z0, z1, m[faces[0]])
    if holes:
        geo.cut(ob, [geo.cylinder("h", r, z0 - 2, z1 + 2, "z", None, (x, y), 14) for x, y, r in holes], m[faces[0]])
    ob.data.materials.clear()
    names = list(dict.fromkeys((*faces, "bits")))
    for n in names:
        ob.data.materials.append(m[n])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        side = 0 if f.normal.z > 0.5 else 1 if f.normal.z < -0.5 else 2
        f.material_index = names.index((*faces, "bits")[side])
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = uv(c.x, c.y, side) if side < 2 else edge
    return ob


def board(m, uv):
    pts = [(X(u), Y(v)) for u, v in reversed(lay.OUTLINE)]
    holes = [(X(q[0]), Y(q[1]), 1.9) for q in [*lay.SCREWS, *lay.HOLES]]
    return slab(
        "bits_board",
        pts,
        lay.Z0,
        ZB,
        holes,
        m,
        ("board", "under"),
        lambda x, y, _: (lay.U(x) / lay.W, 1 - lay.V(y) / lay.H),
        uv["pcbedge"],
    )


def screws(m, uv):
    k = Kit(uv)
    for u, v in lay.SCREWS:
        k.at(X(u), Y(v), ZB).screw(3.3, 0.02, 1.9)
        k.tube([(1.5 if i % 2 else 1.2, -9.0 + i * 0.9) for i in range(11)], "steel", "z", 8)
    return [k.make("bits_boardscrews", m["tinbits"])]


# --- chips -----------------------------------------------------------------------------------------


def chips(m, uv, rects):
    """{part id: objects}; the chips without an id stay on the board."""
    kits = {}
    for name, _, u, v, pins, wide, socket, lines in lay.CHIPS:
        k = kits.setdefault(name, Kit(dict(uv), rects))
        k.uv["chip"] = uv["ceramic"] if socket == 3 else uv["chipbody"]
        k.at(X(u), Y(v), ZB).dip(
            pins, 15.24 if wide else 7.62, "f_" + "|".join(lines), False, {0: 0.0, 1: 3.6, 2: 4.0, 3: 11.0}[socket]
        )
    return {n: [k.make("bits_" + (n or "logic"), m["bits"])] for n, k in kits.items()}


def sockets(k):
    """Sockets under the processor, the PLA (white) and the three ROMs, which stand on adapters over 24-pin places."""
    for name, _, u, v, pins, _, socket, _ in lay.CHIPS:
        if not socket:
            continue
        ln = pins * 1.27 + 0.6
        k.at(X(u), Y(v), ZB)
        if socket < 3:
            k.box(17.4, ln, 3.6 if socket == 1 else 4.0, "socket" if socket == 1 else "white", z=0.02)
            continue
        k.at(X(u), Y(v + 10), ZB).box(17.4, 31.2, 4.4, "socket", z=0.02)
        k.at(X(u), Y(v), ZB).box(17.8, ln + 0.4, 1.6, "phenoledge", z=4.4, floor=True)
        k.box(17.4, ln, 5.0, "socket", z=6.0)
        for s in (-1, 1):
            for i in range(pins // 2):
                k.box(1.3, 0.8, 0.05, "goldpin", s * 7.62, (i - (pins / 2 - 1) / 2) * 2.54, 11.0)


# --- small parts ------------------------------------------------------------------------------------


def between(k, u0, v0, u1, v1):
    """Origin half way between two pads, x along the line; returns their distance."""
    a, b = (X(u0), Y(v0)), (X(u1), Y(v1))
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZB, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return math.dist(a, b)


def axials(k):
    for u0, v0, u1, v1, look in lay.AXIAL:
        span = between(k, u0, v0, u1, v1)
        col = {"c": "teal", "g": "sky", "y": "yellow", "coil": "coil", "d": "glass", "b": "bead"}.get(look, "resistor")
        ln, r = {
            "c": (5.0, 1.15),
            "g": (6.0, 1.3),
            "y": (6.2, 1.25),
            "coil": (7.0, 1.75),
            "b": (7.4, 1.65),
            "d": (4.2, 0.95),
        }.get(look, (6.3, 1.15))
        k.axial(ln, r, span, col, None if look == "b" else "a_" + look, n=8 if look in ("coil", "b") else 6)


def cans(k):
    """Upright electrolytics; in the opened machines most of them lean."""
    for u, v, dia, h, way, lean in lay.CANS:
        k.at(X(u), Y(v), ZB, way, lean).can(dia, h, "navy", None, 0.8)


def transistor(k, x, y, rz):
    k.at(x, y, ZB, rz)
    pts = [(2.4 * math.cos(t), 2.4 * math.sin(t)) for t in (math.radians(-35 + 250 * i / 8) for i in range(9))]
    n = k._add([(px, py, q) for q in (3.4, 8.0) for px, py in pts])
    for i in range(9):
        j = (i + 1) % 9
        k.poly([n + i, n + j, n + 9 + j, n + 9 + i], "transistor")
    k.poly([n + 9 + i for i in range(9)], "transistor")
    k.poly([n + i for i in reversed(range(9))], "transistor")
    for q in (-1.27, 0, 1.27):
        k.wire([(q * 1.2, 0, -0.2), (q, 0, 3.6)], 0.25)


def discs(k):
    for u0, v0, u1, v1, lean in lay.DISCS:
        between(k, u0, v0, u1, v1)
        for s in (-1, 1):
            k.wire([(s * 4.9, 0, -0.2), (s * 3.6, 0, 1.4), (s * 3.6, math.copysign(1.5, lean), 2.2)], 0.3)
        k.m = k.m @ Matrix.Translation((0, 0, 1.4)) @ Matrix.Rotation(math.radians(-lean), 4, "X")
        k.box(12.6, 4.4, 8.6, "orange", z=1.0, taper=0.5, floor=True)
    was = k.uv["disc"]
    k.uv["disc"] = k.uv["bluedisc"]
    for j, (a, b, v, fitted) in enumerate(lay.OVALS):
        for i in range(8 if fitted else 0):
            between(k, a + 49.3 * i, v, b + 49.3 * i, v)
            k.disc(6.0, (4, 9, -5)[(i + j) % 3], 2.6)
    k.uv["disc"] = was


def pins(k, u, v, n, rows, col, h=8.6):
    """Plastic strip with gold pins, `n` along x and `rows` deep."""
    x0, y0 = X(u), Y(v)
    k.at(x0 + (n - 1) * 1.27, y0, ZB).box(n * 2.54, rows * 2.54, 2.5, col, z=0.02)
    for i in range(n):
        for r in range(rows):
            k.at(x0 + i * 2.54, y0 + (r - (rows - 1) / 2) * 2.54, ZB).box(0.64, 0.64, h, "goldpin", z=2.4)


def headers(k):
    for q in lay.HEADERS:
        pins(k, *q, "cream")
    u, v, n = lay.P10
    k.at(X(u), Y(v) - (n - 1) * 1.27, ZB).box(2.5, n * 2.54, 2.5, "black", z=0.02)
    for i in range(n):
        k.at(X(u), Y(v + 10 * i), ZB).box(0.64, 0.64, 8.0, "goldpin", z=2.4)
    a, b, c, d = lay.J5
    x, y = (X(a) + X(b)) / 2, (Y(c) + Y(d)) / 2
    k.at(x, y, ZB).box(13.4, 24.4, 9.0, "redplug", z=0.02, taper=0.3)
    for i in range(6):
        k.at(x + (3.0 if i % 2 else -3.0), y + (i // 2 - 1) * 7.6, ZB).box(2.0, 2.0, 0.06, "void", z=9.0)
    for (u, v), n in ((((lay.J6[0] + lay.J6[1]) / 2, (lay.J6[2] + lay.J6[3]) / 2), 3), (lay.J7, 2), (lay.J9, 2)):
        k.at(X(u), Y(v), ZB).box(n * 2.54, 2.6, 2.4, "nylon", z=0.02)
        for i in range(n):
            k.at(X(u) + (i - (n - 1) / 2) * 2.54, Y(v), ZB).box(0.64, 0.64, 5.4, "goldpin", z=2.2)


def clock_can(k):
    """Tin box of the main clock, soldered to its earth area by lugs."""
    u0, u1, v0, v1, h = lay.CAN
    w, d = (u1 - u0) * lay.MM, (v1 - v0) * lay.MM
    k.at((X(u0) + X(u1)) / 2, (Y(v0) + Y(v1)) / 2, ZB).box(w - 0.8, d - 0.8, h - 4.5, "tin", z=1.0)
    k.box(w, d, 5.0, "tin", z=h - 5.0, top="canlid", taper=0.5, floor=True)
    for s in (-0.3, 0.25):
        k.box(3.0, 2.4, 0.5, "solder", w / 2 + 1.2, s * d, 0.02)
    for s in (-0.36, -0.1, 0.16, 0.4):  # slits in the skirt of the lid
        for q in (-1, 1):
            k.box(0.5, 0.06, 3.6, "void", s * w, q * (d / 2 + 0.02), h - 5.0)


def crystal(k):
    u0, u1, v = lay.CRYSTAL
    k.at((X(u0) + X(u1)) / 2, Y(v) + 12.6, ZB).box(18.6, 19.0, 8.6, "crystalgrey", z=0.6, top="crystal", taper=1.5)
    for u in (u0, u1):
        k.at(X(u), 0, 0).wire([(0, Y(v), ZB - 0.2), (0, Y(v), ZB + 4.4), (0, Y(v) + 3.4, ZB + 4.6)], 0.4)


def cartridge(k):
    """Socket for cartridges: the body hangs in the notch of the board, its two rows of bent leads come down on the board."""
    u, v, n = lay.SOCKET
    x, y0, y1 = X(u), 125.6, 150.4
    k.at(x, (y0 + y1) / 2, 0).box(45.0, y1 - y0, 10.4, "black", z=18.0, top="black", floor=True)
    k.label("amp", 42.0, 12.0, 0, -5.5, 28.45)
    k.at(x, y1, 23.2).box(39.4, 0.1, 1.9, "void", 0, 0.06, -0.95, floor=True)
    for i in range(n):
        q = x + (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            k.at(q, y1, 23.2 + s * 2.2).box(1.1, 0.1, 1.7, "gold", 0, 0.08, -0.85, floor=True)
        for r, z in ((0, 21.0), (20, 25.6)):
            yy = Y(v + r)
            k.at(q, 0, 0).wire([(0, y0 + 0.4, z), (0, yy + 0.8, z), (0, yy, z - 0.9), (0, yy, ZB - 0.2)], WIRE)


def bracket(k):
    """Tin sheet over the cartridge socket, on two feet beside the notch."""
    x0, x1, z = X(642), X(926), 31.0
    k.at((x0 + x1) / 2, 140.6, 0).box(x1 - x0, 22.0, 0.8, "tin", z=z, floor=True)
    for x, s in ((x0, -1), (x1, 1)):
        k.at(x, 140.6, 0).box(0.8, 22.0, z - ZB, "tin", z=ZB)
        k.at(x + s * 4.4, 137.0, ZB).box(9.0, 9.0, 0.8, "tin", z=0.05)
        k.at(x + s * 4.8, 137.0, ZB).screw(2.6, 0.85, 1.6)


def rear_sockets(k):
    """Bodies behind the faces of the two sockets that are soldered to the board: serial port and video."""
    x = 147.6
    k.at(x, 150.6, 0).box(47.0, 12.0, 12.4, "black", z=ZB + 0.05, taper=0.3)
    for i in range(9):
        k.at(x + (i - 4) * 4.6, 144.55, 0).box(2.6, 0.1, 6.0, "socket", z=ZB + 3.4)
    for r, n in ((0, 13), (1, 12)):
        for i in range(n):
            q = X(1330.6 + (i - 6) * 10.8 + (5.4 if r else 0))
            k.at(q, 0, 0).wire(
                [(0, 145.0, ZB + 4.6 - r), (0, Y(44 + r * 11) - 0.2, ZB + 3.0), (0, Y(44 + r * 11), ZB - 0.2)], 0.25
            )
    x = 109.3
    k.at(x, 150.6, 0).box(16.6, 14.6, 17.4, "black", z=ZB + 0.05, taper=0.3)
    k.at(x, 141.0, 0).box(14.0, 4.6, 3.2, "nylon", z=ZB + 0.05)
    for q in (-5.6, -1.9, 1.9, 5.6):
        k.at(x + q, 141.0, 0).box(1.5, 3.6, 5.6, "nylon", z=ZB + 3.0, taper=0.3)


def regulator(k):
    k.at(X(966), Y(78), ZB, 45).box(10.2, 4.4, 9.2, "transistor", z=4.4, taper=0.3, floor=True)
    k.box(10.2, 1.3, 6.2, "plate", 0, 1.6, 13.6)
    k.box(3.6, 0.06, 3.6, "void", 0, 0.9, 14.8)
    for q in (-2.54, 0, 2.54):
        k.box(0.9, 0.6, 4.7, "pin", q, 0, -0.2)


def small_parts(m, uv, rects):
    k = Kit(dict(uv), rects)
    axials(k)
    cans(k)
    discs(k)
    for u, v, rz in lay.TRANSISTORS:
        transistor(k, X(u), Y(v), rz)
    headers(k)
    sockets(k)
    crystal(k)
    cartridge(k)
    rear_sockets(k)
    regulator(k)
    metal = Kit(uv, rects)
    clock_can(metal)
    bracket(metal)
    return [k.make("bits_small", m["bits"]), metal.make("bits_tin", m["tinbits"])]


__all__ = ["board", "chips", "screws", "slab", "small_parts"]
