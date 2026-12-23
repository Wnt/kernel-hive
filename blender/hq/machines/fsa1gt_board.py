"""Main board of the Panasonic FS-A1GT with everything on it. Places from fsa1gt_layout.py, pictures from fsa1gt_inart.py.
Heights of the parts are ESTIMATE from oblique film frames; the rows of pins follow the counts in the table."""

import math

import geo
import inside
import pipeline as pl
from bits import Kit, Matrix
from machines import fsa1gt_layout as lay
from machines import fsa1gt_under as solder
from machines.fsa1gt_layout import ZB, X, Y


def board(m, uv):
    ob = geo.prism("bits_board", [(X(u), Y(v)) for u, v in reversed(lay.OUTLINE)], "z", lay.Z0, ZB, m["board"])
    drill = lambda x, y, r: geo.cylinder("h", r, lay.Z0 - 2, ZB + 2, "z", None, (x, y), 14)  # noqa: E731
    a, b, c, d = lay.WINDOW
    room = geo.prism(
        "h",
        geo.rrect((c - a) / lay.KU, (d - b) / lay.KV, 1.6, 3, X((a + c) / 2), Y((b + d) / 2)),
        "z",
        lay.Z0 - 2,
        ZB + 2,
        None,
    )
    geo.cut(
        ob,
        [*(drill(X(u), Y(v), 1.75) for u, v in lay.SCREWS), room],
        m["board"],
    )
    ob.data.materials.clear()
    for n in ("board", "under", "bits"):
        ob.data.materials.append(m[n])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        side = 0 if f.normal.z > 0.5 else 1 if f.normal.z < -0.5 else 2
        f.material_index, f.use_smooth = side, False
        for li in f.loop_indices:
            q = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = (
                (lay.U(q.x) / lay.W, 1 - (lay.V(q.y) + lay.TONGUE) / (lay.H + lay.TONGUE))
                if side < 2
                else uv["pcbedge"]
            )
    return ob


def screws(m, uv):
    k = Kit(uv)
    for u, v in lay.SCREWS:
        k.at(X(u), Y(v), ZB).screw(2.9, 0.05, 1.7)
        k.tube([(1.4 if i % 2 else 1.15, -5.4 + i * 0.68) for i in range(9)], "steel", "z", 8)
    return [k.make("bits_boardscrews", m["bits"])]


# --- chips --------------------------------------------------------------------------------------------


def dip(k, ref, pins, wide, pitch, tall):
    """Chip along x, pin 1 at the front left; its legs reach into the board."""
    ln, b = pins / 2 * pitch, (wide - 1.4) / 2
    a, z0, zp = ln / 2 + 0.4, 0.45, 0.45 + tall * 0.42
    k.box(2 * a, 2 * b, zp - z0, "chip", z=z0, taper=-0.12, floor=True)
    k.box(2 * a, 2 * b, z0 + tall - zp, "chip", z=zp, taper=0.3, top=ref)
    q, r = pitch * 0.26, 0.24
    for s in (-1, 1):
        for i in range(pins // 2):
            x = (i + 0.5) * pitch - ln / 2
            y0, y1 = s * (b - 0.1), s * (wide / 2 + 0.2)
            n = k._add([(x - q, y0, zp), (x + q, y0, zp), (x + q, y1, zp - 0.1), (x - q, y1, zp - 0.1), (x + q, y1, zp - 1.4), (x - q, y1, zp - 1.4),
                        (x + r, y1, zp - 1.9), (x - r, y1, zp - 1.9), (x + r, y1, -1.5), (x - r, y1, -1.5)])  # fmt: skip
            for f in ((0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7), (7, 6, 8, 9)):
                k.poly([n + j for j in (f if s < 0 else f[::-1])], "tin")


def chips(m, uv, rects):
    """{part id: Kit}; chips without an id stay on the board, under ''."""
    kits = {}
    for part, ref, u, v, w, d, nx, ny, _, _ in lay.QFP:
        k = kits.setdefault(part, Kit(uv, rects))
        k.at(X(u), Y(v), ZB)
        inside.legs(k, nx, (d * 0.93, w * 0.93), (w / 2, d / 2), 1.5, 0.75, 0.9, 0.5, (1, 3))
        inside.legs(k, ny, (d * 0.93, w * 0.93), (w / 2, d / 2), 1.5, 0.75, 0.9, 0.5, (0, 2))
        k.box(w, d, 1.35, "chip", z=0.25, taper=-0.12, floor=True)
        k.box(w, d, 1.35, "chip", z=1.6, taper=0.2, top=f"{ref}_{u}")
    for part, ref, u, v, w, d, n, _, _ in lay.SOP:
        k = kits.setdefault(part, Kit(uv, rects))
        k.at(X(u), Y(v), ZB)
        inside.legs(k, n // 2, (d, w * 0.95), (w / 2, d / 2), 1.0, 0.5, 0.75, 0.62, (1, 3))
        k.box(w, d, 0.95, "chip", z=0.15, taper=-0.1, floor=True)
        k.box(w, d, 0.95, "chip", z=1.1, taper=0.18, top=f"{ref}_{u}")
    for part, ref, u, v, pins, wide, pitch, turn, tall, _ in lay.DIP:
        k = kits.setdefault(part, Kit(uv, rects))
        k.at(X(u), Y(v), ZB, turn)
        dip(k, f"{ref}_{u}", pins, wide, pitch, tall)
    return kits


# --- round and small parts --------------------------------------------------------------------------------


def cans(k):
    for u, v, dia, h, way, lean, col in lay.CANS:
        k.at(X(u), Y(v), ZB + 0.3)
        k.m = (
            k.m
            @ Matrix.Rotation(math.radians(way), 4, "Z")
            @ Matrix.Rotation(math.radians(lean), 4, "Y")
            @ Matrix.Rotation(math.radians(-way), 4, "Z")
        )
        r, n = dia / 2, 24 if dia > 12 else 14
        cap = {"bigcan": "bigcan", "capdark": "capdark"}.get(col, "captop")
        k.tube(
            [
                (r * 0.9, 0.2),
                (r, 0.8),
                (r * 0.94, 1.6),
                (r, 2.3),
                (r, h - 0.7),
                (r * 0.94, h, col),
                (r * 0.8, h, cap),
                (r * 0.78, h - 0.25, cap),
            ],
            col,
            "z",
            n,
        )
        if col == "sky":  # pale stripe of the minus lead
            for j in range(3):
                k.box(0.12, 1.3, 1.5, "captop", x=r, z=2.8 + j * 2.4)
        elif cap == "bigcan":
            k.box(5.6, 0.12, 8.0, "captop", y=-r, z=h - 13)
            k.box(4.8, 4.0, 0.06, "grey", y=-r * 0.62, z=h - 0.2)
    for u, v, dia, ln, turn in lay.LYING:
        k.at(X(u), Y(v), ZB + dia / 2 + 0.2, turn)
        r = dia / 2
        k.tube(
            [
                (r * 0.86, -ln / 2, "captop"),
                (r, -ln / 2 + 0.5),
                (r, ln / 2 - 1.8),
                (r * 0.93, ln / 2 - 1.2),
                (r, ln / 2 - 0.6),
                (r * 0.8, ln / 2),
            ],
            "sky",
            "x",
            14,
        )
        k.box(ln * 0.8, 1.2, 0.08, "captop", z=r - 0.02)


def coils(k):
    u, v, dia, h = lay.CHOKE
    r = dia / 2
    k.at(X(u), Y(v), ZB)
    k.tube([(r * 0.95, 0.4), (r, 1.0), (r, h - 1.6), (r * 0.92, h - 0.4), (r * 0.8, h)], "choke", "z", 24)
    inside.turned_top(k, r * 0.8, h + 0.02, "choke", 24)
    u, v = lay.TOROID
    k.at(X(u), Y(v), ZB + 8.6)  # stands on edge, wound with bare-looking enamelled wire
    ring = lambda a, q=5.6: (q * math.cos(a), 0, q * math.sin(a))  # noqa: E731
    n = 22
    for i in range(n):
        a = math.tau * i / n
        k.wire([ring(a), ring(a + math.tau / n * 0.5)], 2.9 if i % 11 else 2.3, "copper" if i % 11 else "black", 8)
        k.wire([ring(a + math.tau / n * 0.5), ring(a + math.tau / n)], 2.45, "chokedark" if i % 2 else "brown", 8)
    for s in (-1, 1):
        k.wire([(s * 5.8, 0, -4), (s * 6.4, 0, -8.8)], 0.5, "copper")


def power(k):
    for u, v in lay.DIODES:
        k.at(X(u + 20), Y(v), ZB).axial(9.4, 2.65, 22, "black", n=12)
        k.at(X(u + 20), Y(v), ZB + 3.0).tube([(2.7, 2.9), (2.7, 3.9)], "captop", "x", 12)
    for u, v in lay.REGS:
        k.at(X(u), Y(v), ZB)
        k.box(10.2, 4.4, 9.4, "transistor", z=4.0, taper=0.3)
        k.box(10.0, 1.3, 15.2, "zinc", y=1.7, z=3.9)
        k.tube([(1.8, 0.98), (1.8, 1.02)], "void", "y", 10)
        for i in (-1, 0, 1):
            k.box(0.8, 0.5, 4.3, "tin", i * 2.54, 0, -0.2)
    u, v = lay.RESISTOR
    k.at(X(u), Y(v), ZB).axial(15, 2.7, 26, "white", n=12)
    colour = {"blackbead": "black"}
    for u, v, turn, col in lay.AXIAL:
        k.at(X(u), Y(v), ZB, turn).axial(6.0, 1.15 if col != "ferrite" else 1.7, 10, colour.get(col, col))
    for u, v in lay.FERRITES:
        k.at(X(u), Y(v), ZB).axial(5.2, 1.25, 10.5, "ferrite", n=8)
        k.at(X(u), Y(v), ZB + 1.6).tube([(1.3, -1.2), (1.3, 1.2)], "smd", "x", 8)
    for u, v, w, d, h, col in lay.FILM:
        k.at(X(u), Y(v), ZB).box(w, d, h, col, z=0.4, taper=0.35)
    for u, v, n, turn, _ in lay.SIP:
        k.at(X(u), Y(v), ZB, turn).box(n * 2.54 + 0.6, 2.3, 4.8, "black", z=0.6, taper=0.15)
        for i in range(n):
            k.box(0.5, 0.4, 1.4, "tin", (i - (n - 1) / 2) * 2.54, -0.9, 0)
    u, v, _ = lay.CRYSTAL
    k.at(X(u), Y(v), ZB).box(12.6, 4.4, 3.2, "crystalpink", z=0.2, taper=0.7)
    k.label("crystal", 9.2, 3.1, 0, 0, 3.43)
    u, v, _ = lay.OSC
    k.at(X(u), Y(v), ZB).box(17.9, 7.0, 2.4, "smd", z=0.1, taper=0.3)
    k.box(11.4, 5.2, 0.2, "grey", -1.4, 0, 2.5)
    k.label("osc", 9.5, 4.4, -1.4, 0, 2.72)


def small(k):
    for u, v, along, dark in lay.CHIPS_SMD:
        k.at(X(u), Y(v), ZB)
        inside.small(k, along, 2.9, 1.5, dark)
    for u, v, turn in lay.NETS:
        k.at(X(u), Y(v), ZB, 90 if turn else 0)
        k.box(4.6, 2.2, 0.8, "smddark", z=0.05)
        for i in range(4):
            for s in (-1, 1):
                k.box(0.6, 0.5, 0.84, "tin", (i - 1.5) * 1.2, s * 1.2, 0.03)
    for u, v, turn in lay.FERRITE_SMD:
        k.at(X(u), Y(v), ZB).box(6.4, 3.2, 2.0, "ferritesmd", z=0.05, taper=0.2)


# --- sockets ------------------------------------------------------------------------------------------------


def sockets(k):
    u, v = lay.POWER_IN
    k.at(X(u), Y(v), ZB)
    inside.shroud(k, 14.0, 9.0, 8.0, "nylon", 1.0)
    for i in (-1, 0, 1):
        k.box(1.1, 1.1, 6.4, "tin", i * 3.96, 0, 1.6)
    u, v = lay.BATTERY_IN
    k.at(X(u), Y(v), ZB, 90)
    inside.shroud(k, 8.6, 4.6, 5.2, "nylon", 0.8)
    for i in (-1, 0, 1):
        k.box(0.7, 0.7, 4.0, "tin", i * 2.5, 0, 1.6)
    for u, v, w, n in lay.LAMP_PLUGS:
        k.at(X(u), Y(v), ZB)
        inside.shroud(k, w, 5.8, 5.6, "cream", 0.8)
        for i in range(n):
            k.box(0.6, 0.6, 4.2, "tin", (i - (n - 1) / 2) * 2.0, 0, 1.6)
    u, v, w = lay.FLEX
    k.at(X(u), Y(v), ZB).box(w, 6.2, 4.6, "black", z=0.1)
    k.box(w - 1.4, 1.9, 1.5, "foam", 0, -1.6, 4.7)
    for i in range(26):
        k.box(0.55, 0.9, 0.12, "tin", (i - 12.5) * 1.25, 1.9, 4.7)
    for u, v in lay.KEY_PLUGS:  # sockets for the film tails: two rows of contacts, a slot between them
        k.at(X(u), Y(v), ZB).box(6.4, 52, 6.4, "black", z=0.1, taper=0.2)
        k.box(1.0, 49, 0.06, "void", z=6.5)
        for i in range(20):
            for s in (-1, 1):
                k.box(1.3, 0.8, 0.08, "tin", s * 1.8, (i - 9.5) * 2.45, 6.5)


def cartridge(m, uv, flat):
    """Upper slot: low foot screwed down by two of the case screws, a tall shaft with a pale rim.
    The pale plate behind it covers the rear slot's contacts."""
    x, y = X(lay.SLOT[0]), Y(lay.SLOT[1])
    foot = geo.prism(
        "bits_foot",
        [(x - 47, y + 4.8), (x + 52, y + 4.8), (x + 52, y + 13), (x + 39, y + 20), (x - 39, y + 20), (x - 47, y + 13)],
        "z",
        ZB + 0.05,
        ZB + 2.4,
        m["bits"],
    )
    geo.cut(foot, [geo.cylinder("h", 2.4, 5, 20, "z", None, q, 14) for q in lay.CASE_HOLES], m["bits"])
    k = Kit(uv)
    k.at(x, y - 2.4, ZB).box(87, 14, 9.0, "black", taper=0.5)
    k.at(x, y, ZB + 3.0).box(74, 9.6, 27.0, "black", 0, -0.6, 0)
    inside.shroud(k, 74, 9.6, 1.6, "slotrim", 1.5, 27.0, 0.05)
    k.box(66, 2.2, 0.06, "void", 0, -0.6, 27.1)
    for i in range(25):
        for s in (-1, 1):
            k.box(1.2, 1.7, 0.1, "gold", (i - 12) * 2.54, -0.6 + s * 2.1, 27.1)
    # the rear slot's own housing between the foot and the bare connector
    k.at(x - 1, 180.4, ZB + 2.4).box(76, 6.6, 5.4, "slotplate", taper=0.3)
    for u in (x - 44, x + 49):
        k.at(u, 174.6, ZB + 2.4).tube([(2.3, 0), (2.3, 0.9), (1.4, 1.5)], "screwred", "z", 12)
    return [flat(foot, "slotplate"), k.make("bits_cartridge", m["bits"])]


def ports(k):
    """Housings behind the sockets of the rear panel and of the right edge."""

    def block(x0, x1, y0, y1, z1, col, z0=ZB + 0.05):
        k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, taper=0.25)

    block(32.4, 71.6, 188.5, 203.9, 21.8, "black")
    block(92.6, 109.2, 186.0, 200.8, 27.0, "black")
    block(111.8, 128.4, 186.0, 200.8, 27.0, "black")
    block(78.8, 88.2, 190.0, 200.8, 18.4, "black")
    block(135.4, 152.6, 186.0, 200.4, 26.0, "steel")
    block(159.4, 172.6, 188.0, 201.2, 23.4, "black")
    for x0, x1, n in ((34, 70, 14), (94, 108, 5), (113, 127, 5), (137, 151, 8), (161, 171, 4)):
        for i in range(n):
            k.at(x0 + (x1 - x0) * (i + 0.5) / n, 186.4, ZB).box(0.6, 3.2, 0.5, "tin", y=-0.8, z=0.1)
    block(175.8, 190.4, 36.0, 58.0, 19.8, "black")
    block(175.8, 195.4, 144.0, 170.0, 22.0, "black")
    for y in (47.0, 157.0):
        for i in range(9):
            k.at(174.4, y + (i - 4) * 2.2, ZB).box(3.4, 0.6, 0.6, "tin", z=2.4)


def socket_plates(m, uv, flat):
    """Steel sheet behind the rear sockets and the brackets of the two controller sockets."""
    ob = geo.prism(
        "bits_socketplate", [(31.0, 10.6), (175.6, 10.6), (175.6, 27.4), (31.0, 27.4)], "y", 200.85, 201.15, m["bits"]
    )
    holes = [
        geo.cylinder("h", r, 199, 203, "y", None, q, 20)
        for *q, r in ((166, 17, 6.9), (144, 17, 9), (120, 17, 8.4), (101, 17, 8.4), (83.5, 15, 5))
    ]
    geo.cut(ob, [*holes, geo.box("h", (39.6, 4, 12.4), (52, 201, 10.7), None, 0)], m["bits"])
    k = Kit(uv)
    for x, y0, y1, foot in ((190.55, 32.5, 61.5, 28.0), (195.52, 142.5, 171.5, 170.0)):
        k.at(x, (y0 + y1) / 2, ZB + 0.1).box(0.2, y1 - y0, 13.6, "sheet")
        k.at(184.0, foot, ZB + 0.02).box(9.0, 9.0, 0.5, "sheet")  # foot under the board's screw
        k.at(189.2 if x < 191 else 191.4, foot, ZB + 0.02).box(2.8 if x < 191 else 8.2, 9.0, 0.5, "sheet")
    k.at(189.4, 30.8, ZB + 0.02).box(2.4, 3.6, 13.0, "sheet")
    return [flat(ob, "sheet"), k.make("bits_brackets", m["bits"])]


def loose(m, uv, rects, flat):
    """Everything that stays on the board, but the board itself and the chips."""
    k = Kit(uv, rects)
    cans(k)
    coils(k)
    power(k)
    small(k)
    sockets(k)
    ports(k)
    solder.parts(k, lay.Z0)
    return [k.make("bits_loose", m["bits"]), *cartridge(m, uv, flat), *socket_plates(m, uv, flat)]
