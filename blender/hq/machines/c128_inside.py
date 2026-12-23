"""The main board of the Commodore 128 (W-7794V-0) with everything soldered or plugged on it, the can round its video
chips, the RF modulator and the backs of the connectors. Places come from c128_layout.py; frame as in c128_case.py."""

import math

import bits
import geo
import pipeline as pl
from machines import c128_layout as lay
from machines.a500_inside import Loose
from machines.a500_units import upright

ZB, TH = lay.ZB, lay.TH


def board(m):
    ob = geo.prism("bits_board", lay.BOARD, "z", ZB - TH, ZB, m["board"])
    x, y, w, h = lay.POST
    holes = [
        geo.prism("c", geo.rrect(w, h, 6, 5, x, y), "z", 0, 30, None),
        geo.prism("c", geo.rrect(lay.OVAL[2], lay.OVAL[3], 6.2, 6, *lay.OVAL[:2]), "z", 0, 30, None),
    ]
    geo.cut(ob, holes, m["board"])
    ob.data.materials.clear()
    ob.data.materials.append(m["board"])
    ob.data.materials.append(m["solder"])
    uv = pl.layer(ob.data, "art").data
    w, h = lay.BX[1] - lay.BX[0], lay.BY[1] - lay.BY[0]
    for f in ob.data.polygons:
        side = abs(f.normal.z) < 0.5
        f.material_index = 0 if f.normal.z > 0.5 else 1
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv[li].uv = (0.3, 0.02) if side else ((c.x - lay.BX[0]) / w, (c.y - lay.BY[0]) / h)
    return ob


def chips(uv, rects, mat):
    """{part: [object]} and everything that stays on the board, begun with the sockets, as an unfinished kit."""
    kits, sock = {}, bits.Kit(uv, rects)
    for part, _, x, y, pins, wide, rear, socket, lines in lay.CHIPS:
        w, turn, ln = 15.24 if wide else 7.62, 0 if rear else 180, pins * 1.27 + 0.6
        if part != "socket":
            k = kits.setdefault(part, Loose(uv, rects))
            k.at(x, y, ZB, turn)
            k.dip(pins, w, "chip" + "|".join(lines), bool(socket))
        if socket:
            sock.at(x, y, ZB, turn)
            for s in (-1, 1):  # open frame: two rails and three bridges
                sock.box(3.6, ln, 3.6, "socket", s * w / 2, 0)
                for i in range(pins // 2):
                    sock.box(1.0, 0.9, 0.05, "pin", s * w / 2, (i - (pins / 2 - 1) / 2) * 2.54, 3.6)
            for t in (-1, 0, 1):
                sock.box(w - 3.4, 2.4, 2.4, "socket", 0, t * (ln / 2 - 1.2))
    return {p: [k.make("bits_" + p, mat)] for p, k in kits.items()}, sock


def lying(k, x, y, turn, lines=None):
    """TO-220 part flat on the board, its tab to local -y."""
    k.at(x, y, ZB, turn).box(10.2, 9, 4.4, "transistor", 0, 1.4, 0.3, taper=0.3)
    k.box(10.2, 15, 1.2, "tin", 0, -2.4, 0.2)
    k.tube([(1.9, 1.4), (1.9, 1.45)], "black", "z", 10)
    k.at(x, y, ZB, turn)
    for i in (-1, 0, 1):
        k.wire([(i * 2.54, 5.8, 2.4), (i * 2.54, 9.4, 2.4), (i * 2.54, 10.6, 0)], 0.45)


def small(k):
    """Everything soldered down that has no name of its own."""
    for i, (x, y, up, kind) in enumerate(lay.AXIAL):
        k.at(x, y, ZB, 90 * up)
        if kind == "b":
            k.axial(6.0, 1.8, 10.8, "bead")
        else:
            ln, r, strip = {
                "r": (6.2, 1.2, f"res{i % 4}"),
                "p": (6.2, 1.2, "pink"),
                "l": (6.6, 1.5, "inductor"),
                "d": (4.2, 0.95, "glass"),
                "k": (5.0, 1.3, "diode"),
            }[kind]
            k.axial(ln, r, 10.8, strip=strip)
    for i, (x, y, turn, size) in enumerate(lay.DISCS):
        k.at(x, y, ZB, turn).disc(5.2 + 1.7 * size, 18 + i * 37 % 34, 2.3)
    for x, y, ln, up in lay.PACKS:
        k.at(x, y, ZB, 90 * up).box(ln, 2.3, 5.6, "pack", z=0.8, taper=0.2)
        n = round(ln / 2.54)
        for i in range(n):
            k.box(0.5, 0.35, 0.9, "pin", (i - (n - 1) / 2) * 2.54, 0)
    for x, y, dia, h in lay.CANS:
        k.at(x, y, ZB, 0, 0, 0 if dia > 6 else 8).can(dia, h, "navy", None if dia > 7 else "sleeve")
        for t in (0, 90) if dia > 7 else ():
            k.at(x, y, ZB, t).box(dia * 0.68, 0.5, 0.06, "capgrey", z=h + 0.38)
    x, y = lay.AXCAP
    k.at(x, y, ZB + 6.2, 180)
    k.tube(
        [
            (5.0, -13.2),
            (6, -12.6),
            (6, -9.8),
            (5.5, -9.2),
            (6, -8.6),
            (6, 12.6),
            (5.0, 13.2, "captop"),
            (4.6, 12.9, "captop"),
        ],
        "navy",
        "x",
        20,
        "axcap",
    )
    for s in (-1, 1):
        k.wire([(s * 13, 0, 0), (s * 15.4, 0, 0), (s * 16.2, 0, -1), (s * 16.2, 0, -6.4)], 0.42)
    for x, y, turn in lay.TO92:
        k.at(x, y, ZB, turn)
        pts = [(2.3 * math.cos(math.radians(a)), 2.3 * math.sin(math.radians(a))) for a in range(-40, 221, 20)]
        c = len(pts)
        n = k._add([(*p, z) for z in (2.6, 7.2) for p in pts])
        for i in range(c):
            j = (i + 1) % c
            k.poly([n + i, n + j, n + c + j, n + c + i], "transistor")
        k.poly([n + c + i for i in range(c)], "transistor")
        for s in (-1, 0, 1):
            k.box(0.45, 0.45, 2.7, "pin", s * 1.27, 0.2)
    k.at(*lay.BRIDGE, ZB).box(13, 13, 6.4, "black", z=2.2, taper=0.3)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        k.box(0.9, 0.9, 2.4, "pin", a * 5, b * 5)
    lying(k, *lay.REG, 0)
    lying(k, lay.Q9[0], lay.Q9[1] - 6, 180)
    k.at(*lay.OSC, ZB).box(13, 20, 0.7, "tin", z=0.3)
    k.box(12, 19, 4.6, "tin", z=0.9, top="osc", taper=0.4)
    k.at(*lay.XTAL, ZB).box(12, 5, 13, "tin", 0, 2, 0.6, taper=0.5)
    k.at(*lay.TRIM, ZB).box(7, 7, 4, "yellow", z=0.5)
    k.tube([(2, 4.5), (2, 5.1), (1.6, 5.2)], "brass", "z", 12)
    x, y = lay.COIL  # filter coil under cream cloth tape, which stands up through a slot of the shield
    k.at(x, y, ZB).tube([(4.8, 0.4), (5.2, 1), (5.2, 11), (4.6, 12.4)], "cloth", "z", 12)
    for dx, dy, turn in ((0, 5.4, 12), (0.4, -5.6, -9)):
        k.at(x + dx, y + dy, ZB, turn).box(9.4, 0.5, 13.6, "cloth", z=0.3)
    x, y = lay.CN5
    k.at(x, y, ZB).box(5.6, 47, 2.6, "socket")
    for s in (-1, 1):
        k.box(6.2, 2.4, 8, "socket", 0, s * 24.6)
    for i in range(13):
        for s in (-1, 1):
            if (i, s) != (0, 1):  # 25 leads: one place stays empty (ESTIMATE: which one)
                k.box(0.64, 0.64, 6, "gold", s * 1.27, (i - 6) * 2.54, 2.6)
    k.at(*lay.CN13, ZB).box(3.2, 8.4, 3, "white")
    for i in range(3):
        k.box(0.64, 0.64, 5.6, "pin", 0, (i - 1) * 2.54, 3)
    wire = [
        (-66, -86.4, 1),
        (-62, -92, 1),
        (-20, -93.6, 1),
        (4, -88.4, 1.2),
        (18, -92.6, 1),
        (60, -94, 1),
        (100, -92.6, 1),
        (103, -84, 1),
        (101.4, -46, 1.4),
        (103, -42, 1.4),
    ]
    k.at(0, 0, ZB).wire(wire, 0.75, "cream", 5)  # a factory change, laid across the board by hand
    contacts(k)


def contacts(k):
    """What the ports need behind the wall: gilt edge contacts, legs, housings, brackets."""
    for cx, n, y in ((-161.0, 12, 157.0), (44.8, 6, 157.0)):
        for i in range(n):
            for z in (ZB, ZB - TH - 0.06):
                k.at(cx + (i - (n - 1) / 2) * 3.96, y - 5.4, z).box(2.6, 10, 0.06, "gold", floor=True)
    for i in range(22):  # expansion port
        for q, z in ((0, 6.6), (3, 3.2)):
            k.at(115.0 + (i - 10.5) * 2.54, 0, ZB).wire(
                [(0, 128.4, z), (0, 121.4 + q, z - 0.6), (0, 121.4 + q, 0)], 0.42, "gold"
            )
    k.at(114.5, 132.4, ZB).box(64, 9, 11, "black", z=0.3)
    for s in (-1, 1):  # RGBI: the bracket's feet
        k.at(-102.35 + s * 13.2, 148.6, ZB).box(4.4, 11.4, 1, "plate")
        k.box(4.4, 1, 9, "plate", 0, 5.2, 1)
    k.at(-102.35, 149.6, ZB).box(16.6, 8.4, 11, "black", z=0.6)
    for i in range(5):
        u = -102.35 + (i - 2) * 2.77
        k.at(u, 0, ZB).wire([(0, 145.6, 8), (0, 137.4, 7), (0, 137.4, 0)], 0.45)
        if i < 4:
            k.wire([(1.4, 145.6, 5), (1.4, 140.2, 4.2), (1.4, 140.2, 0)], 0.45)
    for x in (6.3, -13.9):  # the two DIN sockets with their long open contacts
        k.at(x, 150.4, ZB)
        for s in (-1, 1):
            k.box(6.0, 14.6, 15.6, "black", s * 5.6, 0, 0.2, taper=0.3)
            k.wire([(s * 3.4, -7.4, 9), (s * 6, -11.6, 5), (s * 6, -11.8, 0)], 0.5)
        k.box(6, 14, 8, "black", 0, 0, 0.2)
        k.box(18.4, 2.6, 17, "black", 0, 6, 0.1)
        k.wire([(0, -7, 6), (0, -13.4, 5), (0, -13.8, 0)], 0.6)
    for y in (13.1, 45.3):  # control ports: the housings stand on the board's edge
        k.at(190.6, y, ZB).box(10, 31, 7.4, "black", z=0.2, taper=0.3)
        k.at(198.4, y, 0).box(5.4, 31, 6.8, "black", 0, 0, ZB + 0.2)
        k.box(3.4, 20, 13.4, "black", 0.6, 0, 7.0)
        for i in range(5):
            k.at(186, y + (i - 2) * 2.77, ZB).wire([(0, 0, 4.8), (-4.4, 0, 4.2), (-4.4, 0, 0)], 0.45)
    k.at(191.2, 124.2, ZB).box(14, 20.6, 13, "black", z=0.2, taper=0.3)  # power
    k.box(8, 6, 0.1, "socket", -1, 0, 13.2)
    k.at(191.0, 103.3, ZB).box(14, 14.4, 11.6, "black", z=0.4, taper=0.3)  # rocker
    for s in (-1, 1):
        for q in (0, 1):
            k.wire([(-7, s * 3.6, 9 - 5 * q), (-10 - 3 * q, s * 3.6, 8 - 5 * q), (-10 - 3 * q, s * 3.6, 0)], 0.7)
    k.at(187.4, 88.4, ZB).box(14, 6.4, 5.4, "tin", z=0.5, taper=0.2)  # reset switch
    k.box(4, 2.6, 3, "blue", 8.6, 0, 1.4)
    for x, y in lay.SCREWS[1:3]:  # earth plates under the shield's rear screws
        k.at(x, y, ZB).box(9.6, 9, 0.5, "tin")


def rim(m):
    """Folded sheet-metal strip round the left side and the front of the board. ESTIMATE where it runs on underneath."""
    t = m["tin"]
    z = ZB - TH - 1.0
    p = [
        geo.box("strip", (409.6, 8.6, 0.9), (2.0, -96.2, z), t, 0),
        geo.box("strip", (7.0, 236, 0.9), (-202.0, 20.0, z), t, 0),
        upright("fold", (206.6, -100.6), (-205.6, -100.6), z, ZB + 1.0, t),
        upright("fold", (-205.6, -100.4), (-205.6, 132), z, ZB + 1.0, t),
    ]
    p.append(
        geo.prism(
            "corner",
            [(-205.4, 118), (-193.4, 118), (-186.6, 145.2), (-191, 149.4), (-205.4, 135.6)],
            "z",
            ZB + 0.02,
            ZB + 0.7,
            t,
        )
    )
    for x, y, a, b in ((-198.6, -91.4, 12.4, 17), (200.2, -90.4, 11.6, 19.4), (2.2, -91.0, 13, 18.6)):
        p.append(geo.box("corner", (a, b, 0.7), (x, y, ZB + 0.02), t, 0))
    for x in (-120, -40, 80, 160):
        p.append(geo.box("clip", (5, 3.4, 0.8), (x, -98.6, ZB + 0.1), t, 0))
    return p


def can(m, uv, rects):
    """(walls that stay on the board, lid) of the shield can round the two video chips."""
    x0, x1, y0, y1 = lay.CAN
    t = m["tin"]
    walls = [
        upright("can", a, b, ZB, lay.CANTOP - 0.1, t, 0.7)
        for a, b in (
            ((x0, y0), (x1, y0)),
            ((x1, y0), (x1, y1)),
            ((x1, y1), (x0, y1)),
            ((x0, y1), (x0, y0)),
            ((lay.SPLIT, y0), (lay.SPLIT, y1)),
        )
    ]
    z, c = lay.CANTOP, m["lid"]
    lid = [
        geo.prism(
            "canlid", geo.rrect(x1 - x0 + 2.2, y1 - y0 + 2.2, 0.8, 2, (x0 + x1) / 2, (y0 + y1) / 2), "z", z, z + 0.7, c
        )
    ]
    for a, b, n, ax in ((x0, x1, 8, "x"), (y0, y1, 5, "y")):
        w = (b - a) / n
        for i in range(n):
            q = a + (i + 0.5) * w
            for e, s in ((y0, -1), (y1, 1)) if ax == "x" else ((x0, -1), (x1, 1)):
                size, at = (
                    ((w - 2.4, 0.5, 6.4), (q, e + s * 0.95, z - 6.3))
                    if ax == "x"
                    else ((0.5, w - 2.4, 6.4), (e + s * 0.95, q, z - 6.3))
                )
                lid.append(geo.box("clip", size, at, c, 0))
    k = bits.Kit(uv, rects)
    for u in range(17):
        for v in range(9):
            if (u, v) == (8, 4):
                continue
            x, y = -58.4 + (u - 8) * 6.6, 71.6 + (v - 4) * 6.6
            for up in (1, -1):
                zz = z + 0.74 if up > 0 else z - 0.04
                n = k._add(
                    [
                        (x + 1.0 * math.cos(math.tau * i / 8), y + up * 1.0 * math.sin(math.tau * i / 8), zz)
                        for i in range(8)
                    ]
                )
                k.poly([n + i for i in range(8)], "black")
    k.at(-58.4, 71.6, z + 0.7).tube([(4.0, 0), (3.6, 0.9), (2.0, 0.9), (1.9, -0.1, "black")], "canlid", "z", 16)
    k.at(-58.4, 38.4, z + 0.76).label("canmark", 18, 4.5)
    # raised pads underneath carry white heat paste for the two chips
    k.at(-104.2, 72, z, 0, 0, 180).box(12, 44, 2.6, "tin", taper=1.0)
    k.box(9, 38, 0.5, "paste", z=2.6)
    k.at(-9.3, 71.5, z, 0, 0, 180).box(12, 44, 2.6, "tin", taper=1.0)
    k.box(9, 38, 0.5, "paste", z=2.6)
    return walls, [*lid, k.make("bits_canlid", m["bits"])]


def modulator(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = -83.4, -30.4, 115.4, 154.6, ZB + 0.6, 33.4
    ob = geo.box("tin", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["zinc"], 0.8, 2)
    ring = geo.prism("c", geo.rrect(48, 27, 2, 3, -57, 137.6), "z", z1 - 0.35, z1 + 2, None)
    geo.cut(ring, [geo.prism("c", geo.rrect(47, 26, 2, 3, -57, 137.6), "z", z1 - 3, z1 + 4, None)])
    geo.cut(ob, [ring], m["zinc"])
    holes = [
        geo.box("c", (10, 6, 9), (-64.6, 144.2, z1 - 7), None, 0),
        geo.box("c", (4, 7.6, 9), (-80.0, 140.6, z1 - 7), None, 0),
    ]
    holes += [
        geo.cylinder("c", r, z1 - 7, z1 + 2, "z", None, (x, y), 14)
        for x, y, r in ((-78.6, 131.6, 2.6), (-71.6, 137.4, 1.9), (-61.4, 137.2, 2.6), (-38.6, 143.6, 2.6))
    ]
    geo.cut(ob, holes, m["void"])
    k = bits.Kit(uv, rects)
    k.at(-46.8, 129.6, z1 + 0.05).label("modulator", 22, 5.2)
    k.at(-78.6, 131.6, z1 - 3).tube([(1.8, 0), (1.8, 1.6), (1.4, 1.8)], "brass", "z", 10)
    k.at(-61.4, 137.2, z1 - 2).tube([(2.3, 0), (2.3, 1.2)], "white", "z", 10)
    for i in range(5):  # clips of the cover along the front
        k.at(-78 + i * 10.4, y0 - 0.3, z1 - 5).box(7.4, 0.6, 4, "zinc")
    for x in (x0 - 0.3, x1 + 0.3):
        for y in (122, 146):
            k.at(x, y, ZB).box(0.7, 6, 12, "tin")
    for i in range(6):
        k.at(-76 + i * 7.6, y0 + 3, ZB).box(0.8, 0.8, 1.4, "pin", z=-0.2)
    return [ob, k.make("bits_modulator", m["bits"])]


def hood(m):
    """Bright steel hood of the expansion port, with its two pressed grooves."""
    z1, s = 30.2, m["tin"]
    x0, x1, y0, y1 = 78.6, 152.4, 128.0, 159.4
    top = geo.box("hood", (x1 - x0, y1 - y0, 0.8), ((x0 + x1) / 2, (y0 + y1) / 2, z1 - 0.8), s, 0)
    p = [
        top,
        upright("hood", (x0, y0), (x0, y1), ZB, z1 - 0.7, s, 0.8),
        upright("hood", (x1, y1), (x1, y0), ZB, z1 - 0.7, s, 0.8),
    ]
    for x in (90, 141):
        p.append(geo.prism("groove", geo.rrect(3.2, 20, 1.5, 3, x, 143.6), "z", z1 - 0.2, z1 + 0.7, s, 0.5, 2))
    p.append(geo.box("foot", (6, 26, 0.7), (x0 - 2.6, 143, ZB + 0.05), s, 0))
    return p
