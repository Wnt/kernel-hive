"""The circuit boards inside the VT52, built flat and then turned to where they hang or stand.

A board lies with its upper left corner at (0, 0), x to the right and y upward as in its drawing, parts toward +z; `stand`
turns the finished meshes into the machine frame.  Places: vt52_layout.py.
"""

import math

import bits
import geo
from inside import smooth
from machines import vt52_layout as lay
from machines.vt100_boards import axial, ring, stand

T = 1.6


def pcb(m, br, name, under, w, h, pts=None):
    """Board of any outline with its picture above and the solder side below."""
    pts = pts or [(0, -h), (w, -h), (w, 0), (0, 0)]
    ob = geo.prism("bits_" + name, pts, "z", -T, 0, m["boards"])
    la = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    for f in ob.data.polygons:
        r = br[name] if f.normal.z > 0.5 else br[under] if f.normal.z < -0.5 else None
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            la.data[li].uv = (r[0] + (r[2] - r[0]) * c.x / w, r[1] + (r[3] - r[1]) * (c.y + h) / h) if r else br["edge"]
    return ob


def dips(k, table, kind="", turn=0):
    for x, y, n, wd in table:
        k.at(x, -y, 0, turn).dip(n, wd, f"t{n}{kind}")


def disc(k, x, y, turn=0, dia=6.2):
    """Terracotta disc capacitor standing across the board."""
    k.at(x, -y, dia / 2 + 1.0, turn)
    k.tube([(dia * 0.3, -1.1), (dia / 2, -0.4), (dia / 2, 0.4), (dia * 0.3, 1.1)], "terracotta", "x", 10)
    for s in (-1, 1):
        k.box(0.5, 0.5, 2.0, "pin", y=s * 1.8, z=-dia / 2 - 1)


def resistor(k, x, y, turn=90):
    axial(k, x, y, (6.2, 1.2, 10.0, f"band{round(x * 7) % 5}", *([True] if turn else [])))


def edge_row(k, spans, y, h=9.0):
    """White edge connector in blocks, slotted for every contact."""
    for x0, x1, n in spans:
        w = (x1 - x0) / n
        for i in range(n):
            k.at(x0 + (i + 0.5) * w, y).box(w - 1.2, 7.6, h, "white", z=-1.0, taper=0.3)
            for j in range(round(w / 3.96)):
                k.box(1.1, 4.4, 0.05, "slot", x=(j + 0.5) * 3.96 - w / 2 + 0.4, z=h - 1)


def header(k, x, y, n, along_y, h=8.5):
    k.at(x, -y, 0, 90 if along_y else 0)
    k.box(n * 2.54, 3.2, h, "black", z=0.1)
    for i in range(n):
        k.box(1.1, 1.1, 0.06, "gold", x=(i - (n - 1) / 2) * 2.54, z=h + 0.1)


def finish(obs, y0):
    """Flat boards hang under the machine, components down, front edge at y0."""
    return stand(obs, (1, 0, 0), (0, -1, 0), (0, 0, -1), (-lay.HALF, y0, lay.LOGIC_Z))


def rut(m, br, uv, rects):
    k = bits.Kit(uv, rects)
    dips(k, lay.RUT)
    for i, (x, y) in enumerate(lay.discs(lay.RUT, lay.BW, lay.RUT_D)):
        disc(k, x, y, 0 if i % 3 else 20)
    for x, y in (
        (90, 150),
        (118, 126),
        (262, 214),
        (300, 118),
        (318, 222),
        (330, 196),
        (346, 236),
        (352, 208),
        (360, 236),
        (182, 176),
    ):
        resistor(k, x, -y)
    for x, y in lay.ROTARY:  # speed switches: two brown wafers, a brass plate with ears, a split shaft
        k.at(x, -y)
        k.tube([(14.5, 2.0), (15.5, 2.2), (15.5, 3.8), (14.5, 4.0)], "bakelite", "z", 24)
        k.tube([(13.5, 5.0), (16.4, 5.2), (16.4, 6.6), (13.5, 6.8)], "redbrown", "z", 24)
        k.tube([(9.0, 6.8), (15.4, 7.0), (15.4, 8.2), (6.0, 8.4), (6.0, 9.6), (4.6, 9.8)], "brass", "z", 24)
        k.box(40, 11, 1.2, "brass", z=7.0)
        for s in (-1, 1):
            k.at(x + s * 16.6, -y, 8.2).screw(2.2)
        k.at(x, -y).tube([(4.6, 9.6), (4.6, 14), (3.1, 14.2), (3.1, 21), (2.6, 21.6)], "silver", "z", 16)
        k.box(0.8, 6.0, 0.06, "black", z=21.6)
        for i in range(12):
            a = math.radians(30 * i)
            k.at(x + 16 * math.cos(a), -y + 16 * math.sin(a)).box(1.0, 1.0, 5.6, "tin")
    for x, y in lay.SLIDES:
        k.at(x, -y).box(12, 23, 8.5, "zincs", z=0.4, taper=0.5)
        k.box(9, 34, 0.9, "zincs", z=7.6)
        k.box(4.2, 9, 0.5, "black", z=8.8)
        k.box(3.2, 3.6, 3.0, "black", z=9.0, y=2)
    header(k, *lay.PLUG_KEYS, 11, True)
    for s in (-1, 1):
        k.at(lay.CARD_EIA[0] + s * 67, -lay.CARD_EIA[1]).box(4.4, 27, 9.5, "black", z=0.1)
    x, y = lay.CRYSTAL
    k.at(416, -196).box(19, 13, 9, "black", z=0.8, taper=0.7)
    k.at(396, -198).box(24, 9, 8, "socket", z=0.3, taper=0.2)
    k.at(86, -193).tube([(4.4, 0.8), (4.4, 1.4), (4.0, 1.6), (4.0, 6.0), (3.4, 6.6)], "captop", "z", 14)
    axial(k, 332, -134, (9, 2.4, 15, "captop"))
    edge_row(k, lay.SEAM_X, -lay.RUT_D + 4.2)
    nut(k, 238, 164)
    ob = pcb(m, br, "rut", "under_plain", lay.BW, lay.RUT_D)
    return finish([ob, k.make("bits_rutparts", m["bits"])], lay.RUT_Y)


def nut(k, x, y):
    """Black plastic wing nut on the end of its post."""
    k.at(x, -y).tube([(5.6, 0.1), (5.6, 3.0), (3.4, 3.4), (3.4, 6.6)], "black", "z", 14)
    k.box(13, 2.2, 6.4, "black", z=2.0, taper=0.4)
    k.tube([(1.9, 6.6), (1.9, 8.4)], "white", "z", 8)


def dp(m, br, uv, rects):
    k = bits.Kit(uv, rects)
    dips(k, [q for q in lay.DP if q[2] < 24])
    dips(k, [q for q in lay.DP if q[2] == 24], "b")
    dips(k, lay.MEMORY, "m")
    for i, (x, y) in enumerate(lay.discs([*lay.DP, *lay.MEMORY], lay.BW, lay.DP_D)):
        disc(k, x, y, 0 if i % 4 else 25)
    for x, y in ((106, 262), (206, 110), (301, 214), (356, 104), (28, 236), (60, 268), (232, 201)):
        resistor(k, x, -y)
    header(k, *lay.HEADER_DP, 11, False)
    edge_row(k, [(lay.EDGE_DP[0], lay.EDGE_DP[1], 1)], -lay.EDGE_DP[2])
    axial(k, lay.SILVER_DP[0], -lay.SILVER_DP[1], (17, 3.6, 24, "captop", True))
    x, y = lay.SHIELD_DP
    k.at(x, -y).box(24, 22, 11, "zincs", z=0.6, taper=0.6)
    k.tube([(7.2, 11.6), (7.2, 12.2), (6.0, 12.4)], "crystal", "z", 20)
    for px, py in lay.NUTS:
        nut(k, px, py)
    for x in (lay.SEAM_X[0], lay.SEAM_X[1]):  # the other half of the seam: fingers under the white blocks
        k.at((x[0] + x[1]) / 2, -1.6).box(x[1] - x[0], 3.0, 0.08, "gold")
    for s in (-1, 1):  # sockets of the character generator card
        k.at(lay.CARD_CHAR[0] + s * 70, -lay.CARD_CHAR[1]).box(4.4, 29, 9.5, "black", z=0.1)
    for i, x in enumerate(lay.LEADS_DP):  # ribbons of the supply, soldered along the rear edge
        for j in range(9):
            k.at().wire(
                [
                    (x + (j - 4) * 3.0, -lay.DP_D + 9, -0.2),
                    (x + (j - 4) * 3.0, -lay.DP_D + 8, 3.0),
                    (x + (j - 4) * 1.4, -lay.DP_D + 1, 4.0),
                ],
                0.9,
                LEAD[(j + i) % 9],
                5,
            )
    ob = pcb(m, br, "dp", "under_plain", lay.BW, lay.DP_D)
    return finish([ob, k.make("bits_dpparts", m["bits"])], lay.DP_Y)


LEAD = ("wbrown", "wred", "worange", "wyellow", "wgreen", "wblue", "wpurple", "wgrey", "wwhite")


def card(m, br, uv, rects, name, chips, at, y0, cord=False):
    """Plug-in card, 6 x 2 in: its solder side is the one that shows, its chips face the board below it."""
    ob = pcb(m, br, name, "card", 152.4, 50.8)
    k = bits.Kit(uv, rects)
    for x, y, n, wd in chips:
        k.at(x, -y, -T, 90, 180).dip(n, wd, f"t{n}")
    for s in (-1, 1):
        k.at(76.2 + s * 69, -25.4, -T - 4.4).box(4, 29, 4.4, "black", floor=True)
    if cord:  # the cord to the computer is tied to this card
        k.at(20, -25, 2.4).tube([(6.6, -7), (8.2, -6), (6.6, 0), (8.2, 6), (6.6, 7)], "rubber", "x", 14)
        for i in range(6):
            k.at().wire(
                smooth([(28, -23 - i, 3), (36, -20 - i * 2, 6), (44, -14 - i * 3.4, 4), (46, -14 - i * 3.4, 0)], 3),
                0.7,
                LEAD[i],
                5,
            )
    x, y = at
    return finish(
        [
            o
            for o in stand(
                [ob, k.make("bits_" + name + "parts", m["bits"])],
                (1, 0, 0),
                (0, 1, 0),
                (0, 0, 1),
                (x - 76.2, 25.4 - y, 15.8),
            )
        ],
        y0,
    )


def keyboard(m, br, uv, rects):
    """Lies along the deck, chips up; the keys and their black frame are the closed model's own."""
    pts = [(x - lay.KEY_X0, q - lay.KEY_Q1) for x, q in lay.KEY_OUT]
    ob = pcb(m, br, "keys", "under_keys", lay.KEY_W, lay.KEY_H, pts)
    k = bits.Kit(uv, rects)

    def at(x, q):
        return x - lay.KEY_X0, lay.KEY_Q1 - q

    dips(k, [(*at(q[0], q[1]), q[2], q[3]) for q in lay.KEY_CHIPS], "", 90)
    for x, q in ((-60, 83), (110, 83), (128, 55), (186, 66), (186, 44), (22, -88)):
        disc(k, at(x, q)[0], at(x, q)[1], 0)
    x, y = at(*lay.KEY_CAP)
    axial(k, x, -y, (21, 4.4, 30, "captop"))
    for x, y0, y1, d in ((-226, 10, -58, 14), (76, 10, -58, 8)):  # black frame that carries the switches
        a, b = at(x, y0)[1], at(x, y1)[1]
        k.at(at(x, 0)[0], -(a + b) / 2).box(d, b - a, 9.0, "keyframe", z=0.1)
    for i in range(10):
        x, y = at(lay.KEY_LEAD[0], lay.KEY_LEAD[1] - i * 3.4)
        k.at().wire([(x, -y, -0.2), (x + 2, -y, 2.2), (x + 9, -y + (i - 4.5) * 1.4, 3.4)], 0.8, LEAD[i % 9], 5)
    c, s = math.cos(lay.TILT), math.sin(lay.TILT)
    z = 87.2 + 0.2361 * lay.KEY_ROW - lay.KEY_DROP * c
    y = lay.KEY_ROW + lay.KEY_DROP * s
    return stand(
        [ob, k.make("bits_keyparts", m["bits"])],
        (1, 0, 0),
        (0, c, s),
        (0, -s, c),
        (lay.KEY_X0, y + lay.KEY_Q1 * c, z + lay.KEY_Q1 * s),
    )


def watt(k, x, y, up=True):
    """Two-watt carbon resistor with four rings."""
    k.at(x, y, 0, 90 if up else 0).axial(13, 3.2, 20, "bobbin", n=10)
    for j, (dx, c) in enumerate(((-4, "wyellow"), (-2, "wpurple"), (0, "worange"), (3.6, "gold"))):
        ring(k, 3.3, dx, 3.55, c if j else ("wyellow", "worange", "wbrown")[round(x) % 3], 1.0)


def sink(m, uv, rects):
    """Channel of blackened steel: web on the board, two flanges out to the sloping rear plate, a tongue on top."""
    from machines.vt52_rear import back_y

    y0, y1, z0, z1, w = lay.MON_Y + 9.0, lay.MON_Y + 11.0, 141.0, 346.0, lay.SINK
    b = m["sink"]
    out = [geo.box("sink", (2 * w, 2, z1 - z0), (0, (y0 + y1) / 2, z0), b, 0)]
    out.append(
        geo.prism(
            "sink",
            [(-105, 588), (105, 588), (105, 598), (w, 598), (w, y1), (-w, y1), (-w, 598), (-105, 598)],
            "z",
            z1,
            z1 + 2,
            b,
        )
    )
    k = bits.Kit(uv, rects)

    def rear(z):
        return back_y(z) - 3.2

    for s in (-1, 1):
        lo, hi = 122.0, 333.0
        wall = [(y0, lo), (rear(lo), lo), (rear(hi), hi), (y0, hi)]
        x0, x1 = sorted((s * w, s * (w + 2)))
        out.append(geo.prism("sink", wall, "x", x0, x1, b))
        x0, x1 = sorted((s * w, s * (w + 28)))
        cut = [(s * w, lo), (s * (w + 28), lo), (s * (w + 28), hi - 9), (s * w, hi)]
        out.append(
            geo.loft(
                "sink",
                [[geo.Vector((x, rear(z) + d, z)) for x, z in (cut if s < 0 else cut[::-1])] for d in (-2, 0)],
                b,
            )
        )
        a = [(x0 + 2, lo + 3), (x1 - 1, lo + 3), (x1 - 1, hi - 11), (x0 + 2, hi - 11)]
        p = [(x, rear(z) + 0.12, z) for x, z in a]
        k.at().quad([p[1], p[0], p[3], p[2]], "paste")
        for z in (143, 173, 217, 261, 305):
            k.at(s * 42, rear(z) + 0.1, z, 0, 0, 18.5).tube([(2.2, 0.25), (0, 0.3)], "black", "y", 10)
    for z in (262, 208):  # power transistors in steel cans, bolted to the web
        k.at(0, y1, z, 0, 0, -90).tube(
            [(13.4, 0), (13.4, 1.2), (11.4, 1.4), (11.2, 8), (10.2, 8.8)], "crystal", "z", 24
        )
        for q in (-1, 1):
            k.at(q * 7.5, y1, z + q * 13, 0, 0, -90).tube(
                [(4.6, 0), (4.6, 1.6), (2.8, 1.7), (2.8, 4.2), (1.4, 4.3), (1.4, 6)], "silver", "z", 8
            )
    for z in (235, 165):
        k.at(2, y1, z, 0, 0, -90).box(16, 11, 1.2, "bobbin")
        k.box(10, 9.4, 4.4, "transistor", x=-2, z=1.2, taper=0.3)
        k.at(6, y1 + 1.2, z, 0, 0, -90).tube([(2.6, 0), (2.6, 2.6), (1.2, 2.7), (1.2, 4.4)], "silver", "z", 8)
    return [*out, k.make("bits_sink", m["bits"])]


def monitor(m, br, uv, rects):
    k = bits.Kit(uv, rects)
    for x, y, ln, r, span, col, up in lay.MON_BIG:
        k.at(x, -y, 0, 90 if up else 0).axial(ln, r, span, col, n=16)
        ring(k, r * 1.02, ln / 2 - 2.6, r + 0.35, "black", 1.0)
    for x, y, col in lay.MON_DROPS:
        k.at(x, -y, 5.6).tube([(2.2, -9.6), (4.2, -8.4), (4.8, -6), (4.8, 6), (4.2, 8.4), (2.2, 9.6)], col, "y", 12)
        k.box(0.6, 23, 0.6, "pin", z=-5.3)
    for x, y, up in lay.MON_WATT:
        watt(k, x, -y, up)
    for x, y in lay.MON_RES:
        if abs(x - lay.HALF) > lay.SINK + 1:
            resistor(k, x, -y)
    for x, y, n in lay.MON_DIPS:
        k.at(x, -y).dip(n, 7.62, f"t{n}")
    for x, y in lay.MON_CANS:
        k.at(x, -y).tube([(4.6, 0.8), (4.6, 1.4), (4.1, 1.6), (4.1, 6.4), (3.4, 7.0)], "captop", "z", 14)
    for x, a, b in lay.MON_WIRES:
        k.at().wire([(x, -a, 0), (x, -a - 2, 1.3), (x, -b + 2, 1.3), (x, -b, 0)], 0.8, "bluewire", 5)
    for x, y in lay.MON_LUGS:
        k.at(x, -y, 3.4).tube([(1.4, -5), (3.4, -4.4), (3.4, 2.6), (1.6, 3.0), (1.6, 5)], "silver", "x", 12)
        for s in (-1, 1):
            k.at(x, -y).wire([(s * 4, 0, 3.4), (s * 9, s * 1.2, 3.6), (s * 11, s * 1.2, 0)], 0.6, "pin", 5)
    x, y, w, h = lay.SLIDER  # brightness: the lever comes out through the rear plate
    k.at(x, -y).box(w, h, 10, "black", z=0.3, taper=0.2)
    k.box(w + 4, h * 0.5, 1.0, "silver", z=10.3)
    k.box(w * 0.86, 2.2, 0.06, "black", z=11.3)
    for x, y, c in lay.TRIM:
        k.at(x, -y).tube([(4, 0.4), (4, 6), (7.8, 6.2), (7.8, 9.4), (6.6, 9.8)], c, "z", 18)
        k.box(8, 1.2, 0.06, "black", z=9.8)
    x, y = lay.COIL  # deflection transformer: brown former, copper wire, ferrite rod
    k.at(x, -y + 2).box(38, 40, 3, "bobbin", z=0.4)
    k.box(38, 40, 3, "bobbin", z=26)
    k.at(x, -y + 2, 4).tube([(12, 0), (12, 21)], "copperwire", "z", 22, "winding")
    k.tube([(6, 24), (6, 42), (5, 43)], "lilac", "z", 16)
    k.at(x, -y - 34, 0).tube([(9, 3), (18.5, 4), (20, 8), (20, 18), (18.5, 22), (9, 23)], "white", "z", 28)
    k.tube([(8.8, 22), (8.8, 34), (6, 35)], "white", "z", 20)
    k.at(x, -y - 16).box(10.5, 66, 2.6, "bakelite", z=43, floor=True)
    for s in (-1, 1):
        k.at(x, -y - 16 + s * 26, 45.6).screw(3.6)
        k.at(x, -y - 16 + s * 26).tube([(2.2, 34 if s < 0 else 29), (2.2, 43)], "solder", "z", 8)
    x, y = lay.HV  # high voltage rectifier in its white shell
    k.at(x, -y).tube(
        [(12, 0.3), (17.6, 1), (18.4, 3), (18.4, 25), (17, 27), (9, 28), (8.4, 33), (7, 34)], "white", "z", 28
    )
    k.at(x, -y, -T).tube([(7.8, -34), (8.6, -33), (8.6, 0)], "black", "z", 18)
    x, y = lay.OUTPUT  # output transistor on its aluminium angle
    k.at(x, -y).box(25, 39, 2, "silver", z=0.4)
    for s in (-1, 1):
        k.box(25, 1.8, 27, "silver", y=s * 18.6, z=0.4)
    k.tube([(12.8, 2.4), (12.8, 3.8), (10.6, 4), (10.4, 10), (9.4, 10.6)], "crystal", "z", 24)
    x, y = lay.YELLOW
    k.at(x, -y).box(33, 13, 11, "yellow", z=0.8, taper=1.0)
    x, y = lay.GREY
    k.at(x, -y).box(25, 21, 17, "wgrey", z=0.6, taper=0.5)
    k.at(lay._m(1555, 0)[0], -lay._m(0, 545)[1]).box(9, 13, 9, "silver", z=0.6, taper=0.5)
    for x in lay.PLUGS_MON:  # pins at the lower edge that take the white plugs
        for i in range(10):
            k.at(x + (i - 4.5) * 3.96, -lay.MH + 8).box(1.0, 14, 0.9, "tin", z=2.4, y=-4)
            k.box(0.9, 0.9, 3.0, "tin", y=2.6)
    k.at(lay._m(972, 0)[0] - 4, -lay._m(0, 985)[1]).box(20, 20, 16, "bobbin", z=0.5, taper=0.5)
    x, y = lay.BLOCK  # two screws that take the red leads of the large capacitors
    k.at(x, -y).box(19, 13, 11, "black", z=0.3, taper=0.3)
    for s in (-1, 1):
        k.at(x + s * 4.5, -y, 11.2).screw(3.2)
        k.at(x + s * 4.5, -y - 8.5, 8).box(4.6, 9, 3.4, "wred", floor=True)
    leads(k)
    ob = pcb(m, br, "monitor", "under_plain", lay.BW, lay.MH)
    return stand(
        [ob, k.make("bits_monparts", m["bits"])], (-1, 0, 0), (0, 0, 1), (0, 1, 0), (lay.HALF, lay.MON_Y, lay.MON_TOP)
    )


def leads(k):
    """Bundles in front of the board, as in the photo: transformer side blue, green and violet, tube side mixed."""
    k.at()
    x0, y0 = lay._m(1560, 385)
    for i, (c, x, y) in enumerate((("wpurple", 1240, 440), ("wteal", 1700, 560), ("bluewire", 1720, 690), ("wgrn", 1716, 912), ("wgrn", 1500, 905), ("wpurple", 1590, 860),
                                   ("bluewire", 1480, 860))):  # fmt: skip
        a, b = lay._m(x, y)
        k.wire(
            smooth(
                [
                    (x0 + 8 + i * 1.6, -y0 - 8, 0),
                    (x0 + 12 + i * 1.6, -y0 - 14, 9),
                    ((x0 + a) / 2 + 9, -(y0 + b) / 2, 17 + i),
                    (a, -b + 7, 9),
                    (a, -b, 0),
                ],
                5,
            ),
            1.0,
            c,
            5,
        )
    for i, (c, x, y) in enumerate(
        (
            ("wred", 700, 480),
            ("wteal", 630, 590),
            ("bobbin", 860, 610),
            ("wblack", 790, 560),
            ("wyellow", 690, 735),
            ("bobbin", 880, 690),
        )
    ):
        a, b = lay._m(x, y)
        k.wire(
            smooth(
                [
                    (a, -b, 0),
                    (a + 5, -b - 5, 12),
                    (150 + i * 3, -80 - i * 4, 18 + i),
                    (170 + i * 2, -112, 14),
                    (176 + i * 2, -122, 1),
                ],
                5,
            ),
            1.0,
            c,
            5,
        )
    for x, y in lay.CAP_HOLES[:2]:
        for s in (-1, 1):
            a, b = lay.BLOCK[0] + s * 4.5, lay.BLOCK[1] + 9
            k.wire(
                smooth([(x + s * 2, -y, -2), (x + s * 5, -y - 8, 8), (a + 4, -b - 20, 12), (a, -b, 9)], 5),
                1.3,
                "wred",
                5,
            )


def supply_plugs(m, uv, rects):
    """White plugs of the two ribbons that feed the logic boards."""
    k = bits.Kit(uv, rects)
    for x in lay.PLUGS_MON:
        k.at(x, -lay.MH + 0.5, 0.2).box(42, 12, 6.6, "nylonold", taper=0.4, floor=True)
    return stand(
        [k.make("bits_supplyplugs", m["bits"])], (-1, 0, 0), (0, 0, 1), (0, 1, 0), (lay.HALF, lay.MON_Y, lay.MON_TOP)
    )


def key_plug(m, uv, rects):
    k = bits.Kit(uv, rects)
    x, y = lay.PLUG_KEYS
    k.at(x, -y, 8.8).box(5.4, 29.6, 8.6, "nylonold", taper=0.4, floor=True)
    return finish([k.make("bits_keyplug", m["bits"])], lay.RUT_Y)


def trim_frame(keys, dy):
    """The dark board under the closed model's keys, cut to the outline of the real frame; the panel hides the rest."""
    ob = next(o for o in keys if o.name.split(".")[0] == "board" and min(v.co.x for v in o.data.vertices) < 0)
    for x0, x1 in ((-240, -180), (0, 84)):
        geo.cut(ob, [geo.box("s", (x1 - x0, 30, 60), ((x0 + x1) / 2, 23 + dy, 60), None, 0)], ob.data.materials[0])
