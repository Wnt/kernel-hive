"""Inside of the Kaypro II keyboard: Key Tronic switches in a steel plate over a board with capacitor pads.

From retrocmp.de Kaypro II #4037, photographs of the plate from below and of the board from above. Frame of the key
field as in kaypro_keys.py. ESTIMATE: the depth of the switches and the gap under them."""

import math

import bits
import geo

from machines import kaypro_keys as kk
from machines import kaypro_layout as lay
from machines.kaypro_units import paint

U = kk.U
PLATE, BOARD = -8.2, -15.4  # tops of the steel plate and of the board under the aluminium


def px(x, y):
    """Photograph of the board to the key field."""
    return 9.5 + (x - 227) / lay.KPX, -28.6 - (y - 958) / lay.KPX


def switches(m, uv, rects):
    """Steel plate with notched ends, a housing under every key, and the foil pads that look down at the board."""
    k = bits.Kit(uv, rects)
    x0, x1, y0, y1 = -20.0, 400.0, -121.0, 3.0
    ob = geo.box("swplate", (x1 - x0, y1 - y0, 1.2), ((x0 + x1) / 2, (y0 + y1) / 2, PLATE - 1.2), None, 0)
    notch = [geo.box("s", (9, 6, 6), (x, y, PLATE - 3), None, 0) for x in (x0, x1) for y in (-12, -38, -64, -90, -112)]
    notch += [geo.cylinder("s", 3.6, PLATE - 4, PLATE + 3, "z", None, (92 + i * 15.0, -9.5), 12) for i in range(8)]
    geo.cut(ob, notch, None)
    paint(ob, m, uv, "zinc")
    for key in kk.layout():
        x, y = key.x + key.w / 2, -(key.y + key.h / 2)
        if key.name == "":
            for s in (-1, 1):  # the wire of the space bar
                k.at(x + s * 58, y, PLATE - 5).box(7, 11, 4, "chip", floor=True)
            k.at(x, y + 7, PLATE - 3).box(108, 2, 1.8, "cream", floor=True)
        k.at(x, y, PLATE - 4.6).box(16.0, 15.4, 3.4, "chip", floor=True)
        k.at(x, y, PLATE).box(12.6, 12.6, 5.4, "chip", taper=0.6)
        k.at(x, y, PLATE - 4.65, rx=180)
        n = k._add([(5.7 * math.cos(math.pi * i / 5), 5.7 * math.sin(math.pi * i / 5), 0) for i in range(10)])
        k.poly([n + i for i in range(10)], "foil")
    return [ob, k.make("bits_switch", m["bits"])]


def board(m, uv, rects):
    k = bits.Kit(uv, rects)
    x0, y1 = px(lay.KSIZE[0], lay.KSIZE[1])
    x1, y0 = px(lay.KSIZE[2], lay.KSIZE[3])
    w, d = x1 - x0, y1 - y0
    # outline with its notched rear edge: only the two contact tongues reach all the way back
    tongues = [
        ((a - lay.KSIZE[0]) / lay.KPX - 1.6, (a - lay.KSIZE[0]) / lay.KPX + n * 2.7 + 0.4) for a, n in lay.KTONGUES
    ]
    edge = [(0, 0), (w, 0), (w, d - 7)]
    for q0, q1 in reversed(tongues):
        edge += [(q1, d - 7), (q1, d), (q0, d), (q0, d - 7)]
    edge.append((0, d - 7))
    k.at(x0, y0, BOARD)
    top, low = k._add([(a, b, 0) for a, b in edge]), k._add([(a, b, -1.6) for a, b in edge])
    c = len(edge)
    for name, first, order in (("p_keys", top, 1), ("p_solder", low, -1)):
        u0, v0, u1, v1 = rects[name][0]
        k.poly(
            [first + i for i in range(c)][::order],
            [(u0 + (u1 - u0) * a / w, v0 + (v1 - v0) * b / d) for a, b in edge][::order],
        )
    for i in range(c):
        j = (i + 1) % c
        k.poly([low + i, low + j, top + j, top + i], "boardedge")

    def at(a, b, dz=0.0, **kw):
        return k.at(*px(a, b), BOARD + dz, **kw)

    for i, (a, b, pins, text) in enumerate(lay.KCHIPS):
        at(a, b, rz=90).dip(pins, 15.24 if pins == 40 else 7.62, f"k{i}" if text else None)
    for s in (-1, 1):  # empty 24-way socket
        at(784, 754 + s * 35).box(30.6, 2.6, 3.4, "socket")
        at(784 + s * 64, 754).box(2.6, 13, 3.4, "socket")
    at(1065, 730).tube([(8, 0), (8, 4.2), (7, 4.8), (2, 4.8, "socket")], "black", "z", 24)  # sounder
    at(1337, 763).box(11, 13.6, 4.2, "crystalcase", z=0.3, taper=0.8)
    for a, b in ((1283, 697), (1285, 768)):
        at(a, b).disc(6.0, 62, 2.2)
    for a, b in ((531, 720), (1742, 729)):
        at(a, b).box(3.0, 8, 4, "wgreen", taper=0.8)
    for a, b, up, c in ((447, 726, 1, 0), (463, 726, 1, 3), (479, 726, 1, 2), (495, 726, 1, 2), (511, 726, 1, 0), (657, 690, 1, 2), (262, 785, 1, 2), (433, 777, 1, 2), (775, 675, 0, 2),
                        (845, 675, 0, 2), (873, 745, 1, 0), (686, 745, 1, 1), (1010, 672, 0, 1), (1080, 672, 0, 2), (1115, 735, 1, 3), (1168, 772, 0, 3), (1380, 727, 1, 0), (1392, 727, 1, 0),
                        (1675, 730, 1, 1), (1692, 730, 1, 3), (1715, 726, 1, 2)):  # fmt: skip
        at(a, b, rz=90 * up).axial(5.0, 1.0, 9, strip=f"res{c}", n=6)
    for i in range(5):
        at(566 + i * 14, 680).box(0.7, 0.7, 5.2, "gold")
    at(1128, 1312).tube([(6.2, 0), (6.2, 0.3)], "white", "z", 20)
    return [k.make("bits_keyboard", m["bits"])]
