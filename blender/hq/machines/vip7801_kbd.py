"""Inside of the VIP7801 keyboard: black plate with the key switches, the board under it and the plug of the cord.

After photos of an opened VIP7300 keyboard, the later sister with the same 108 keys.  Deck frame of vip7801_keys.py.
"""

import bits
import geo
from inside import plate, smooth
from machines import vip7801_keys as vk
from machines import vip7801_layout as lay
from machines.vip7801_inart import key_middles
from machines.vip7801_inside import underside

PLATE = -4.4  # top of the closed model's plate
RES = ("wbrown", "wgreen", "wbrown", "wgreen", "wred", "wgreen")


def switches(m, br, uv, rects):
    x0, x1, y0, y1, z = lay.KBOARD
    x2, x3, y2, y3 = lay.KPLATE
    metal = geo.box("kplate", (x3 - x2, y3 - y2, 1.2), (0, (y2 + y3) / 2, PLATE - 1.2), m["black"], 0)
    cuts = [geo.box("s", (13, 8, 9), (s * 220, y, -9), None, 0) for s in (-1, 1) for y in (12, -84)]
    geo.cut(metal, cuts, m["black"])
    under = br | {"under": br["edge_green"], "edge": br["edge_tan"]}
    rear = plate(m, under, "kbd", "keys", x0, x1, 36.0, y1, z)
    front = plate(m, under | {"flat": (*br["edge_tan"], *br["edge_tan"])}, "kbdf", "flat", x0, x1, y0, 36.0, z)
    for ob in (rear, front):
        underside(ob, br["keys_under"], x0, x1, y0, y1)
    k = bits.Kit(uv, rects)
    for x, y, w in key_middles():
        k.at(x, y, z).box(14.6, 14.6, PLATE - 1.2 - z, "socket")
        k.at(x, y, PLATE).box(12.4, 12.4, 2.6, "socket", taper=0.8)
        k.box(5, 5, 7, "wwhite", z=2.6)
        if w == 8:
            for s in (-1, 1):
                k.at(x + s * 48, y, PLATE).box(8, 8, 8, "socket", taper=0.5)
    at = lay.kphoto

    def on(px, py, turn=0):
        k.at(*at(px, py), z, turn)
        return k

    on(640, 213, -90).dip(40, 15.24)
    cx, cy = at(1628, 172)  # ribbon connector with its two latches
    k.at(cx, cy, z).box(42, 9, 6.6, "seablue", taper=0.3)
    k.box(34, 5.4, 0.06, "black", z=6.6)
    for s in (-1, 1):
        k.box(4.4, 10, 9.4, "seablue", x=s * 20, taper=0.4)
        k.box(3, 5, 6, "seablue", x=s * 21, y=7, z=3)
        for i in range(10):
            k.box(0.5, 0.5, 0.6, "gold", x=(i - 4.5) * 2.54, y=s * 1.3, z=6.6)
    on(1890, 164).axial(11, 2.9, 20, "seablue", n=12)
    on(226, 160, 90).axial(6, 1.6, 11, "tin")
    for px, py, c in (
        (422, 198, "wgreen"),
        (2050, 226, "wgreen"),
        *((2137 + i * 19 + (18 if i > 1 else 0), 205, RES[i]) for i in range(6)),
    ):
        on(px, py, 90).axial(6, 1.15, 10.5, "resistor")
        k.box(2.5, 1.6, 0.9, c, z=1.5)
    for px, py, c in ((290, 226, "orangecap"), (2096, 190, "orangecap")):
        on(px, py).box(9, 2.8, 7.4, c, z=1.4, taper=0.9)
    for px, a, b in (
        (408, 228, 288),
        (450, 228, 288),
        (470, 228, 288),
        (803, 176, 236),
        (837, 176, 236),
        (1460, 124, 224),
        (1807, 148, 206),
        (1865, 222, 280),
        (2007, 198, 256),
        (2111, 200, 256),
        (2173, 178, 236),
    ):
        p, q = at(px, a), at(px, b)
        k.at().wire(
            [(*p, z - 0.2), (p[0], p[1] - 0.7, z + 0.8), (q[0], q[1] + 0.7, z + 0.8), (*q, z - 0.2)], 0.35, "tin"
        )
    for i in range(5):
        (ax, ay), (bx, _) = at(1520 + i * 8, 220 + i * 11), at(1680 - i * 6, 0)
        k.at().wire(
            [(ax, ay, z - 0.2), (ax + 0.7, ay, z + 0.8), (bx - 0.7, ay, z + 0.8), (bx, ay, z - 0.2)], 0.35, "tin"
        )
    for x, c in ((129.4, "ledgreen"), (206 - 9, "ledred")):  # lamps on black stand-offs
        k.at(x, 48.8, z).tube([(3.2, 0), (3.2, 7.4), (2.4, 7.4)], "black", "z", 12)
        k.tube([(2.4, 7.4), (2.4, 9.4), (1.6, 10.8), (0.6, 11.3)], c, "z", 12)
    return [vk.lay(o) for o in (metal, rear, front, k.make("bits_switches", m["bits"]))]


def cord_end(m, uv, rects):
    """Grey ribbon from the cord to the plug that sits on the board; it stays in the lower shell."""
    k = bits.Kit(uv, rects)
    x, y, z = vk.EXIT
    n = 10
    for i in range(n):
        o = i * 1.27
        pts = [
            (x + 4, y - 8, 15.2 + o * 0.1),
            (x + 18, y - 9, 16 + o * 0.9),
            (x + 60, y - 9.5, 16 + o),
            (40, y - 9.5, 16 + o),
            (62, y - 9.5, 16 + o),
        ]
        k.at().wire(smooth(pts, 4), 0.62, "seablue" if i else "wred", 4)
    k.at(70, y - 9.5, 14.6).box(16, 7, 16, "seablue", taper=0.4, floor=True)
    return [k.make("bits_cordend", m["bits"])]
