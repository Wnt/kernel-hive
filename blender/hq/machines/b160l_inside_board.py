"""Main board of the HP Visualize B160L with its modules.

Parts stand where hBn5U5xAd3Y 15m40s shows them (B132L, same board); see b160l_layout.py for how that was measured.
"""

import bits
import geo
import pipeline as pl
from inside import chip, legs, plated, shroud, small, tant, turned_top
from machines import b160l_layout as lay

ZB = lay.ZB


def shaped(m, br, name, rect, pts, area, ztop, thick=1.6):
    """Circuit board with an outline of its own; area = x0, x1, y0, y1 of the whole picture."""
    ob = geo.prism("bits_" + name, pts, "z", ztop - thick, ztop, m["boards"])
    la = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = br[rect]
    x0, x1, y0, y1 = area
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            la[li].uv = (
                (u0 + (u1 - u0) * (c.x - x0) / (x1 - x0), v0 + (v1 - v0) * (c.y - y0) / (y1 - y0))
                if f.normal.z > 0.5
                else br["under" if f.normal.z < -0.5 else "edge"]
            )
    return ob


def upright(m, br, name, rect, x, y0, y1, z0, z1, thick=1.3, flip=False):
    """Board standing in the y-z plane; the picture was stored on its side, its left edge up."""
    ob = geo.prism(
        "bits_" + name, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x - thick / 2, x + thick / 2, m["boards"]
    )
    la = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = br[rect]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            s, t = (y1 - c.y) / (y1 - y0), (z1 - c.z) / (z1 - z0)
            s = 1 - s if flip else s
            la[li].uv = (u0 + (u1 - u0) * t, v0 + (v1 - v0) * s) if abs(f.normal.x) > 0.5 else br["edge"]
    return ob


def module_socket(k, x, y0, y1, col, face, tall, latch0, latch1):
    """Socket along y; latches lean out at its ends."""
    k.at(x, (y0 + y1) / 2, ZB).box(6.2, y1 - y0, tall, col, z=0.1, top=face)
    k.box(1.5, y1 - y0 - 6, 0.05, "black", z=tall + 0.12)
    for y, s, c in ((y0, -1, latch0), (y1, 1, latch1)):
        k.at(x, y, ZB)
        k.box(6.0, 6, tall + 1.5, c, y=s * 3, z=0.1, taper=0.3)
        k.box(4.0, 4, 9, c, y=s * 4.4, z=tall + 1.4, taper=0.4)
        k.box(4.0, 8, 2.2, c, y=s * 7.4, z=tall + 9, taper=0.4)


def mainboard(m, uv, rects, br):
    area = (lay.BX0, lay.BX1, lay.BY0, lay.BY1)
    ob = shaped(m, br, "main", "main", lay.OUTLINE, area, ZB)
    k = bits.Kit(uv, rects)
    for ref, q in lay.CHIPS.items():
        k.at(q[0][0], q[0][1], ZB)
        chip(k, lay.ROMS.get(ref, ref), q)
    for x, y, w, h in lay.TANT:
        k.at(x, y, ZB)
        tant(k, w, h)
    for x, y, along, _ in lay.CRYSTALS:
        k.at(x, y, ZB).box(*((11, 5) if along > 0 else (5, 11)), 3.4, "crystal", z=0.2, taper=0.5)
    for x, y, w, h in lay.BLACKS:
        k.at(x, y, ZB).box(w, h, 2.6, "black", z=0.2, taper=0.3)
    for i, (x, y, along) in enumerate(lay.SMD):
        k.at(x, y, ZB)
        small(k, along, 2.8, 1.6, i % 3 == 0)
    sockets(k)
    behind(k)
    front(k)
    levers(k)
    return [ob, *shield(m), k.make("bits_mainparts", m["bits"])]


def sockets(k):
    for x in lay.SIMMS:
        module_socket(k, x, *lay.SIMM_Y, "simmblk", "simmslot", 7.4, "white", "simmblk")
    for x in lay.CACHES:
        module_socket(k, x, *lay.CACHE_Y, "white", "cacheslot", 7.8, "white", "white")
    x, y, w = lay.CPU  # ceramic carrier soldered down, gilt lid up
    k.at(x, y, ZB).box(w, w, 3.0, "ceramic", z=0.8, top="cpu", taper=0.15)
    k.box(w - 5, w - 5, 0.8, "solder")
    for x, y in lay.POSTS:
        k.at(x, y, ZB).tube([(2.6, 0), (2.6, 4.2), (1.2, 4.3, "black")], "brass", "z", 12)
    for (x, y, w, h), face in ((lay.J23, "hm50"), (lay.J24, "hm25")):  # 2 mm connectors to the backplane
        k.at(x, y, ZB).box(w, h, 13.4, "hm", z=0.2)
        for j in range(int(h / 10) + 1):
            k.box(w - 1, 0.5, 0.06, "ribbon", y=(j - int(h / 10) / 2) * 10, z=13.6)
        k.at(x - w / 2 - 0.02, y, ZB + 7).quad([(0, h / 2, -6), (0, -h / 2, -6), (0, -h / 2, 6), (0, h / 2, 6)], face)
    x, y, w, h = lay.HEADER
    k.at(x, y, ZB)
    shroud(k, w, h, 9.0, "ribbon", 1.3)
    for i in range(25):
        for s in (-1, 1):
            k.box(0.64, 0.64, 6, "gold", x=s * 1.27, y=(i - 12) * 2.54, z=1.6)
    for s in (-1, 1):
        k.box(5, 6, 9.4, "ribbon", y=s * (h / 2 + 3.2), z=0.1, taper=0.4)
        k.box(4, 8, 2.8, "ribbon", y=s * (h / 2 + 5.4), z=9.2, taper=0.4)
    x, y, w, h = lay.FOIL
    k.at(x, y, ZB).box(w, h, 7.0, "white", z=0.1, taper=0.2)
    k.box(0.8, h - 3, 0.05, "black", z=7.1)
    x, y, w, h = lay.DRIVE_POWER
    k.at(x, y, ZB).box(w, h, 7.0, "black", z=0.1)
    x, y, w, h = lay.CD_SOUND
    k.at(x, y, ZB).box(w, h, 6.4, "wred", z=0.1)
    x, y, w, h = lay.VIDEO_PLUG
    k.at(x, y, ZB)
    shroud(k, w, h, 6.0, "white", 1.1)
    k.box(0.9, h - 6, 4.6, "latch", z=1)
    for s in (-1, 1):
        k.box(w + 1, 2.6, 7.4, "white", y=s * (h / 2 + 0.6), z=0.1)
    x, y, w = lay.PINSINK  # pin-fin heat sink
    k.at(x, y, ZB).box(w - 3, w - 3, 2.6, "chip", z=0.2)
    k.box(w, w, 2.2, "black", z=2.8)
    for i in range(10):
        for j in range(10):
            k.box(1.5, 1.5, 7.6, "black", x=(i - 4.5) * 3.35, y=(j - 4.5) * 3.35, z=5.0, taper=0.12)
    k.at(x, y, ZB).wire(
        [
            (-w / 2 - 2, -w / 2 - 2, 0),
            (-w / 2 - 2, -w / 2 - 2, 5.4),
            (0, 0, 5.4),
            (w / 2 + 2, w / 2 + 2, 5.4),
            (w / 2 + 2, w / 2 + 2, 0),
        ],
        0.5,
        "tin",
    )
    x, y = lay.BATTERY
    k.at(x, y, ZB).tube([(13.0, 0.1), (13.0, 2.4), (12.4, 2.4, "black"), (12.3, 1.2)], "white", "z", 32)
    k.tube([(11.8, 1.6), (11.8, 3.4), (11.4, 3.6)], "captop", "z", 32)
    k.at(x, y, ZB)
    turned_top(k, 11.4, 3.63, "battery", 32)
    k.box(3.4, 13, 0.5, "tin", y=7.4, z=3.9)
    k.box(5, 3.4, 4.4, "white", y=13.4, z=0.1)
    x, y, w, h = lay.WARNING
    k.at(x, y, ZB + 0.05).label("warning", w, h)
    # large blue capacitor lying down, jumper block, metal crystal
    k.at(-27.4, 186, ZB + 5.2, 24).tube(
        [(4.6, -9), (5.0, -8.4), (5.0, 8), (4.7, 8.8), (4.3, 9.2, "captop")], "capblue", "y", 18
    )
    k.at(*lay.at(-37, 165), ZB).box(5.2, 7.8, 2.4, "black", z=0.1)
    for i in range(3):
        for s in (-1, 1):
            k.box(0.64, 0.64, 5.4, "gold", x=s * 1.27, y=(i - 1) * 2.54, z=2)
    for x, y in lay.HOLES:
        k.at(x + 4.4, y, ZB).tube([(1.9, 0), (1.9, 1.0), (1.2, 1.3)], "tin", "z", 10)


def behind(k):
    """Bodies of the rear connectors, in front of the port sheet (c90)."""
    y1 = 208.4
    for x, w, h in ((152.0, 40, 11.4), (102.0, 30, 13)):
        k.at(x, y1 - 6.2, ZB).box(w, 11.6, h, "socket", z=0.3, taper=0.3)
        for i in range(13):
            k.wire([((i - 6) * w / 15, -5.4, 8), ((i - 6) * w / 15, -7.8, 7), ((i - 6) * w / 15, -8.2, 0)], 0.34)
    k.at(65, y1 - 7.6, ZB).box(14, 14, 41, "socket", z=0.3, taper=0.3)  # keyboard and mouse, one over the other
    k.at(-40.6, y1 - 7.6, ZB).box(31, 14, 43, "socket", z=0.3, taper=0.3)  # two serial ports
    for i in range(9):
        q = (i - 4) * 2.77
        k.wire([(q, -7, 36), (q, -11, 35), (q, -11, 0)], 0.42)
        k.wire([(q, -7, 18), (q, -9, 17), (q, -9, 0)], 0.42)
    k.at(-40.6, y1 - 0.8, ZB).box(33, 1.2, 44, "tin", z=0.2)
    # sound: small board on tall pins with the two jacks
    x = 152.8
    k.at(x, y1 - 12, ZB + 27).box(30, 23, 1.6, "darkgreen", floor=True)
    for s in (-1, 1):
        k.box(12, 14.4, 11, "socket", x=s * 8.2, y=3.6, z=1.6, taper=0.3)
        k.box(4, 0.2, 5, "tin", x=s * 8.2, y=-3.7, z=4)
    k.at(x, y1 - 21.6, ZB).box(16, 5, 5, "socket", z=0.1)
    for i in range(6):
        for s in (0, 1):
            k.box(0.64, 0.64, 24, "gold", x=(i - 2.5) * 2.54, y=s * 2.54 - 1.27, z=4.6)
    k.at(121, y1 - 14, ZB).box(26, 9, 7, "socket", z=0.1)  # flat connector beside it
    k.box(22, 2, 0.06, "gold", z=7.1)


def front(k):
    """Switches, volume control and jacks along the front edge."""
    for x, c in ((lay.POWER[0], "switch"), (lay.MUTE[0], "switch")):
        k.at(x, -194.4, ZB).box(8.4, 13, 9.6, c, z=0.3, taper=0.3)
        k.box(8.6, 4.4, 9.8, "alu", y=-8, z=0.2)
        k.at(x, -207, ZB + 5.2).tube([(2.2, -2), (2.2, 5)], "tin", "y", 10)
    k.at(lay.VOLUME[0], -199, ZB).box(12, 9, 2.4, "black", z=0.1)
    for (x, _), body, low in zip(lay.JACKS, (179.2, 191.4), (0.6, 3.0), strict=True):  # the right one clears the case's wall
        k.at(body, -198.6, ZB).box(11.6, 13, 9.4, "black", z=0.1, taper=0.2)
        k.box(8.2 - low, 10, 8 - low, "black", x=x - body, y=-10.6, z=low, floor=True)
        k.box(4.4, 0.2, 3.6, "tin", y=6.6, z=3.6)
        k.box(4, 7, 0.06, "tin", x=1.6, z=9.5)
    k.at(lay.POWER_LAMP[0], -200, ZB).box(6, 9, 6.6, "natural", z=0.1, taper=0.3)
    k.at(lay.POWER_LAMP[0], -212.6, ZB + 4.2).box(5.4, 17.4, 1.2, "natural", floor=True)  # light guide to the lamp's window
    for x in lay.STATUS.values():
        k.at(x, -201, ZB).box(2.2, 7, 6, "smdr", z=0.1)
        k.at(x, -212.6, ZB + 3.1).box(1.2, 17.4, 3.2, "natural", floor=True)  # and theirs


def levers(k):
    """White levers in the two notches that push the board out of its connectors (P79zeH299dA 00m05s)."""
    for x, y, s in ((171, 146, 1), (170.6, -80, 1)):
        k.at(x, y, ZB + 0.2)
        a = [(-8, 0), (-2, -5), (24, -11), (24, -7), (3, 2), (-2, 9), (-9, 7)]
        lo, hi = k._add([(q[0], q[1] * s, 0) for q in a]), k._add([(q[0], q[1] * s, 3.4) for q in a])
        n = len(a)
        k.poly([hi + i for i in range(n)], "white")
        k.poly([lo + i for i in reversed(range(n))], "white")
        for i in range(n):
            j = (i + 1) % n
            k.poly([lo + i, lo + j, hi + j, hi + i], "white")
        k.at(x - 4, y + 3, ZB + 3.6).tube([(2.6, 0), (2.4, 0.9), (1.2, 1.0)], "tin", "z", 12)


def shield(m):
    """Aluminium screen over the network parts, with the socket's can standing out of it."""
    x0, x1, y0, y1, z = lay.SHIELD
    s = m["zinc"]
    p = [geo.box("shield", (x1 - x0, y1 - y0, 0.8), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.8), s, 0.3, 1)]
    p.append(geo.box("shield", (x1 - x0, 0.8, z - ZB - 1), ((x0 + x1) / 2, y0 + 0.4, ZB + 0.4), s, 0.2, 1))
    p.append(geo.box("shield", (0.8, y1 - y0, z - ZB - 1), (x1 - 0.4, (y0 + y1) / 2, ZB + 0.4), s, 0.2, 1))
    p.append(geo.box("can", (16.4, 15, 12.6), (43.8, y1 - 7.4, z), s, 0.4, 1))
    for i in range(18):  # pressed air holes
        x, y = x0 + 7 + (i % 9) * 6.2, y0 + 8 + (i // 9) * 7
        if x < 34:
            p.append(geo.cylinder("dot", 1.7, z - 0.02, z + 0.03, "z", m["dark"], (x, y), 10))
    return plated(p, m)


def heatsink(m, uv, rects):
    """Black extrusion held by four sprung screws (15m40s); the B160L's own heat sink is not in any picture."""
    x, y, w, d = lay.SINK
    k = bits.Kit(uv, rects)
    z = ZB + 4.5
    k.at(x, y, z).box(w, d, 4.4, "black", floor=True)
    n = 11
    for i in range(n):
        q = (i - (n - 1) / 2) * (w - 2) / (n - 1)
        dd = d - (18 if i in (0, 1, n - 2, n - 1) else 0)
        k.at(x + q, y, z + 4.4).box(1.7, dd, 21.0, "black", taper=0.3)
        k.box(0.9, dd - 0.8, 0.04, "zincdark", z=21.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(x + sx * 22.4, y + sy * 35.2, z + 4.4)
            for j in range(5):
                k.tube([(2.4, j * 1.7), (2.7, j * 1.7 + 0.5), (2.4, j * 1.7 + 1.0)], "tin", "z", 10)
            k.tube([(1.3, -4.4), (1.3, 9), (3.0, 9), (3.0, 10.6), (2.2, 11.6)], "tin", "z", 14)
            k.box(3.4, 0.6, 0.05, "black", z=11.62)
    return [k.make("bits_sink", m["bits"])]


def module(m, uv, rects, br, name, rect, x, y0, y1, tall, table, chips, deep=1.9):
    """Module standing in its socket, chips towards the processor."""
    z0 = ZB + 3.0
    ob = upright(m, br, name, rect, x, y0, y1, z0, z0 + tall, 1.3)
    k = bits.Kit(uv, rects)
    for s in (-1, 1):
        for u, v, w, h in table:
            k.at(x + s * 0.65, y1 - u, z0 + v, 0, s * 90, 0)
            legs(k, chips, (w * 0.9, w * 0.9), (h / 2, w / 2), 1.0, 0.4, 0.3, 0.45, (0, 2))
            k.box(h, w, deep, "chip", z=0.15, taper=0.15)
        for i, (u, _, w, _) in enumerate(table):
            k.at(x + s * 0.65, y1 - u - w / 2 - 1.8, z0 + 8 + (i % 3) * 6, 0, s * 90)
            small(k, 1, 2.6, 1.5)
    return [ob, k.make("bits_" + name + "2", m["bits"])]
