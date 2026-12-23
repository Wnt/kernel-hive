"""Picture tube of the VIP7801 with its coil and neck socket, and the monitor board beside it.

The tube is the usual 12-inch 90-degree one behind the closed model's own glass; the board follows the monitor of the older
VIP7200: ESTIMATE.  Bulb frame: x, d behind the front plane, s up the front; `lean` lays it into the cabinet.
"""

import math

import bits
import geo
import pipeline as pl
from machines import vip7801_layout as lay
from machines.vip7801_case import APEX, RADIUS, TUBE, lean, on_front

CX, CS = TUBE


def at(d, x=0.0, s=0.0):
    """Cabinet point on the tube's axis, d behind the front plane."""
    return (CX + x, *on_front(CS + s, d))


def way(x, d, s):
    """Direction in the bulb frame -> cabinet frame."""
    (y0, z0), (y1, z1) = on_front(0, 0), on_front(s, d)
    return (x, y1 - y0, z1 - z0)


def loop(w, h, r, d, face=False):
    return [
        geo.Vector((CX + x, geo.tube_y(x, z, 0, APEX, RADIUS) + d if face else d, CS + z))
        for x, z in geo.rrect_n(w, h, r, 6, 6)
    ]


def crt(m, uv, rects):
    out = [
        geo.loft("rim", [loop(243, 171, 10, 0.9, True), loop(256, 184, 15, 1.7, True), loop(279, 220, 33, 0.4, True), loop(281, 222, 34, 3, True), loop(281, 222, 34, 62)], m["black"], False, False),
        geo.loft("band", [loop(281, 222, 34, 58), loop(283, 224, 35, 58), loop(283, 224, 35, 76), loop(279, 220, 34, 76)], m["steel"], False, False),
        geo.loft("bulb", [loop(279, 220, 34, 75), loop(276, 217, 40, 85), loop(262, 205, 50, 100), loop(236, 186, 62, 117), loop(202, 164, 70, 133), loop(162, 138, 64, 148),
                          loop(122, 112, 54, 160), loop(90, 88, 43.9, 169), loop(66, 66, 32.9, 177)], m["bulb"], False, True),
    ]  # fmt: skip
    k = bits.Kit(uv, rects)
    k.at(CX, 0, CS)
    k.tube([(39, 161), (41, 163), (40, 170), (33, 183), (27, 193), (26, 198)], "yoke", "y", 28)
    for i in range(12):  # wedges of the coil former
        a = math.radians(i * 30)
        k.at(CX, 0, CS, 0, -math.degrees(a)).box(3.4, 1.6, 1, "collar", x=38, y=166)
    k.at(CX, 0, CS)
    k.tube([(42, 159), (43.5, 159.6), (43.5, 163.4), (41, 164)], "collar", "y", 28)
    k.tube(
        [(27, 196), (29, 197), (29, 202), (20, 203), (20, 211), (17, 212), (17, 217), (14.4, 217.4)], "collar", "y", 24
    )
    k.tube([(14.3, 199), (14.3, 250)], "glass", "y", 20)
    for y, r in ((221, 20.5), (225.4, 21.5)):  # centring rings
        k.tube([(14.5, y), (r, y), (r, y + 1.8), (14.5, y + 1.8)], "tin", "y", 24)
    k.tube([(14.6, 233), (17, 233.2), (17, 238), (14.6, 238.2)], "tin", "y", 18)
    for sx in (-1, 1):  # ears of the band
        for sv in (-1, 1):
            k.at(CX + sx * 133, 64.2, CS + sv * 102.4).box(16, 1.4, 15, "tin", z=-7.5, floor=True)
            k.at(CX + sx * 135, 0, CS + sv * 104.5).tube([(4.4, 65.6), (4.4, 68.4), (2.6, 69.4)], "solder", "y", 6)
    return [lean(o) for o in [*out, k.make("bits_crt", m["bits"], 50)]]


ANODE = at(100, -139, 20)
SOCKET, COIL = at(259), at(199.5, -28.5)


def leads(m, uv, rects):
    """What is pulled off the tube: the socket of its neck and the rubber cup of the high voltage."""
    k = bits.Kit(uv, rects)
    prof = [(7, 248.5), (17.5, 249), (18, 250), (18, 254), (17, 255), (8, 255.2), (8, 258), (6, 259)]
    k.at(CX, 0, CS).tube(prof, "wwhite", "y", 24)
    k.at(CX - 131, 97, CS + 20, -24, -90).tube([(16, -2), (15, 1.8), (9, 3.6), (8, 7), (5, 9)], "cap", "z", 20)
    k.at(CX - 28.5, 196, CS).box(5, 7, 12, "wwhite", z=-6, floor=True)
    return [lean(k.make("bits_leads", m["bits"], 50))]


def monitor(m, br, uv, rects):
    """Upright board on a bent plate: two power transistors on heat sinks, high-voltage transformer, video parts."""
    x, y0, y1, z0, z1 = lay.MON
    g = m["zinc"]
    out = [geo.box("plate", (1.2, y1 - y0 + 6, z1 - z0 + 8), (x - 9, (y0 + y1) / 2, lay.DECK + 1.6), g, 0),
           geo.box("plate", (46, y1 - y0 + 6, 1.2), (x + 13.4, (y0 + y1) / 2, lay.DECK + 1.5), g, 0)]  # fmt: skip
    pcb = geo.prism("bits_mon", [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x - 1.6, x, m["boards"])
    la = pl.layer(pcb.data, "art").data
    u0, v0, u1, v1 = br["mon"]
    for f in pcb.data.polygons:
        for li in f.loop_indices:
            c = pcb.data.vertices[pcb.data.loops[li].vertex_index].co
            on = f.normal.x > 0.5
            la[li].uv = (
                (u0 + (u1 - u0) * (y1 - c.y) / (y1 - y0), v0 + (v1 - v0) * (c.z - z0) / (z1 - z0))
                if on
                else br["edge_tan" if f.normal.x < -0.5 else "edge_green"]
            )
    k = bits.Kit(uv, rects)
    k.m = bits.Matrix(
        ((0, 0, 1, x), (1, 0, 0, y0), (0, 1, 0, z0), (0, 0, 0, 1))
    )  # u to the rear, v up, parts toward the tube
    home = k.m.copy()

    def on(u, v, turn=0):
        k.m = home @ bits.Matrix.Translation((u, v, 0)) @ bits.Matrix.Rotation(math.radians(turn), 4, "Z")
        return k

    for u in (112, 150):  # transistors in round metal cans, each on a finned sink
        on(u, 84).box(32, 40, 3, "black", z=6)
        for s in (-1, 1):
            k.box(1.6, 40, 13, "black", x=s * 15, z=9)
        k.tube([(12.5, 9), (12.5, 10.4), (10, 10.6), (10, 16.4), (9, 17)], "tin", "z", 20)
        for s in (-1, 1):
            k.box(4, 4, 6, "phenol", x=s * 12, y=s * 14)
    # high-voltage transformer: ferrite frame, black ring winding
    on(34, 74).box(12, 58, 12, "cap", z=20)
    k.box(48, 12, 12, "cap", x=20, y=23, z=20)
    k.box(48, 12, 12, "cap", x=20, y=-23, z=20)
    for s in (-1, 1):
        k.box(10, 6, 20, "phenolic", y=s * 24)
    on(56, 74)
    base = k.m.copy()
    k.m = base @ bits.Matrix.Translation((0, 0, 26)) @ bits.Matrix.Rotation(math.radians(90), 4, "X")
    k.tube([(9, -16), (9, -11), (21, -10), (23, -7), (23, 7), (21, 10), (9, 11), (9, 16)], "collar", "z", 26)
    for u, v, d, h, c in (
        (88, 24, 18, 32, "blue"),
        (112, 22, 14, 26, "blue"),
        (134, 26, 12, 20, "cap"),
        (62, 18, 14, 24, "cap"),
        (166, 48, 8, 12, "cap"),
    ):
        on(u, v).can(d, h, c)
    r = (
        [(76 + i * 11, 50 + (i % 2) * 6, 90) for i in range(8)]
        + [(18 + i * 9, 26, 90) for i in range(4)]
        + [(100 + i * 14, 40, 0) for i in range(4)]
    )
    for i, (u, v, t) in enumerate(r):
        on(u, v, t).axial(7, 1.4 if i % 5 else 2.4, 13, "resistor" if i % 5 else "wwhite", n=6)
    for u, v in ((18, 46), (90, 100), (130, 54), (160, 34)):
        on(u, v).disc(9, 50, 2.6)
    for u, v, t in ((108, 8, 0), (140, 8, 0), (172, 84, 90)):
        on(u, v, t).box(24, 6, 9, "wwhite", taper=0.3)
    return [*out, pcb, k.make("bits_monitor", m["bits"], 50)]


def mon_at(u, v, out):
    x, y0, _, z0, _ = lay.MON
    return (x + out, y0 + u, z0 + v)
