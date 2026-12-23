"""The Fuel's rear and case. Each unit that comes off is a function of its own, and its objects carry the unit's name:

side_panel, side_screws, top_cover, psu, io_panel, pci_blank_1..4, pci_cover, gfx_bracket, rear_fan, chassis.

`P(rx, ry)` turns millimetres read from the straightened rear photo (origin at the upper red corner, rx to the viewer's right) into the machine's x and z.
"""

import math

import geo
import ports

from machines.fuel_kit import D

Q = 0.9875  # the photo was straightened with a corner at 213 mm
Y = 487.5  # rear face of the zinc sheet
TOP = 479.0
XS = 105.5  # half width of the case


def P(rx, ry):
    return (105.5 - rx * Q, TOP - ry * Q)


def quad(rx0, ry0, rx1, ry1):
    (a, b), (c, d) = P(rx0, ry0), P(rx1, ry1)
    return c, a, d, b  # x0, x1, z0, z1


def slab(name, rx0, ry0, rx1, ry1, y0, y1, mat, r=0.0, seg=2):
    x0, x1, z0, z1 = quad(rx0, ry0, rx1, ry1)
    return geo.prism(name, geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2) if r else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], "y", y0, y1, mat)


def shape(name, pts, y0, y1, mat, r=0.0):
    p = [P(*q) for q in pts]
    return geo.prism(name, ports.rounded(p, r, 3) if r else p, "y", y0, y1, mat)


def named(obs, name):
    for i, ob in enumerate(obs):
        ob.name = f"{name}_{i}_{ob.name.split('.')[0]}"
    return obs


def sign(m, arts, name, w, rx, ry, y):
    rect, asp = arts[name]
    x, z = P(rx, ry)
    return geo.decal("d_" + name, w, w / asp, (x, y + 0.1, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect)


def head(m, arts, rx, ry, y, r=3.4, h=1.9, mat="steel"):
    """Pan-head screw with its cross."""
    x, z = P(rx, ry)
    return ports.screw(m, arts, x, z, y, r, h, mat, 14)


def sideways(obs, x, z):
    """Turn a connector built lying down so that its upper edge looks to the viewer's right."""
    for ob in obs:
        geo.move(ob, (0, 0, 0), (0, -90, 0), (x, 0, z))
    return obs


def square_holes():
    """The square vent holes of the zinc sheet, (rx, ry), read from the photo."""
    out = [(46 + 8.2 * i, 418) for i in range(9)]
    out += [(37.7 + 8.22 * i, 426.2) for i in range(18)]
    out += [(37.7 + 8.22 * i, 434) for i in range(18) if i != 11]
    for ry in (442, 450, 458, 465.6):
        out += [(37.7 + 8.22 * i, ry) for i in range(4) if not (i == 3 and ry == 450)]
    return out


def tray_holes():
    """Vent holes in the graphics bracket."""
    return [(112, 441.6), (112, 449.6), (112, 457.6), (112, 465.4), (120.3, 465.4), (128.4, 465.4), (177.6, 442), (177.6, 449.8), (177.6, 457.6), (177.6, 465.6)]


def fan_cells(cx, cz, r, hub, pitch=12.2, bar=2.3):
    """Square mesh inside a circle: each opening as a polygon."""
    out = []
    n = 6
    for i in range(-n, n):
        for j in range(-n, n):
            x0, x1, z0, z1 = i * pitch + bar / 2, (i + 1) * pitch - bar / 2, j * pitch + bar / 2, (j + 1) * pitch - bar / 2
            poly = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
            if min(math.hypot(*p) for p in poly) > r - 1:
                continue
            for k in range(48):  # clip by the polygon that stands for the circle
                a = 2 * math.pi * (k + 0.5) / 48
                nx, nz = math.cos(a), math.sin(a)
                cut = []
                for p, q in zip(poly, [*poly[1:], poly[0]], strict=True):
                    dp, dq = p[0] * nx + p[1] * nz - r, q[0] * nx + q[1] * nz - r
                    if dp <= 0:
                        cut.append(p)
                    if dp * dq < 0:
                        t = dp / (dp - dq)
                        cut.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                poly = cut
                if len(poly) < 3:
                    break
            if len(poly) < 3:
                continue
            far = max(math.hypot(*p) for p in poly)
            area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, [*poly[1:], poly[0]], strict=True))) / 2
            if far > hub + 1.5 and area > 7:
                out.append([(cx + x, cz + z) for x, z in poly])
    return out


# --- chassis ------------------------------------------------------------------------------------------------------


def chassis(m, arts):
    """Zinc-plated sheet: rear wall with its openings, floor, and the edges round the two open sides. The rear wall stays when units come out."""
    x0, x1 = -XS + 2.2, XS - 1.4
    wall = geo.prism("rearwall", [(x0, 4), (x1, 4), (x1, TOP - 1.4), (x0, TOP - 1.4)], "y", Y - 1, Y, m["zinc"])
    tools = [shape("c", [(12, 16.7), (65, 16.7), (72, 9.4), (131, 9.4), (146, 23.3), (146, 79.6), (131, 94), (12, 92.4)], Y - 5, Y + 5, None)]
    tools.append(slab("c", 13.5, 169, 55, 325.5, Y - 5, Y + 5, None))
    for ry in PCI:
        tools.append(slab("c", 25, ry - 5.5, 121, ry + 5.5, Y - 5, Y + 5, None))
    tools.append(slab("c", 69.5, 440.5, 178.5, 468.5, Y - 5, Y + 5, None))
    tools += [slab("c", rx - 2.75, ry - 2.7, rx + 2.75, ry + 2.7, Y - 5, Y + 5, None) for rx, ry in square_holes()]
    cx, cz = P(133.4, 251.5)
    tools += [geo.prism("c", p, "y", Y - 5, Y + 5, None) for p in fan_cells(cx, cz, 60, 21)]
    for rx, ry in ((158, 18.5), (158, 80)):
        tools.append(slab("c", rx - 1.7, ry - 2, rx + 1.7, ry + 2, Y - 5, Y + 5, None, 1.2))
    tools.append(slab("c", 80, 314.5, 86.5, 320, Y - 5, Y + 5, None, 2.4))
    geo.cut(wall, tools)
    hub = geo.cylinder("fanhub", 21.5, Y - 1, Y + 0.12, "y", m["zinc"], (cx, cz), 40)
    out = [wall, hub]
    # pressed ribs of the slot field, and the long one under the fan
    for ry in (349.6, 369.9, 390.2, 410.4):
        a, b, c, d = quad(20.5, ry - 1.4, 121, ry + 1.4)
        out.append(geo.box("rib", (b - a, 1.6, d - c), ((a + b) / 2, Y - 0.1, c), m["zinc"], 0.75, 2))
    a, b, c, d = quad(88, 320.4, 186, 322.6)
    out.append(geo.box("rib", (b - a, 1.4, d - c), ((a + b) / 2, Y - 0.1, c), m["zinc"], 0.65, 2))
    # spring tabs beside the I/O panel
    for ry in (177.5, 214, 247.5, 281, 316.5):
        out.append(slab("tab", 56.6, ry - 10, 61.2, ry + 10, Y, Y + 0.5, m["zinc"], 1.8))
    # rails at the foot, one a step prouder than the other
    out.append(slab("rail", 24, 471.8, 112, 479.6, Y - 1, Y + 1.2, m["zinc"], 1))
    out.append(slab("rail", 124, 473.8, 185, 482.6, Y - 1, Y + 6.2, m["zinc"], 0.8))
    out.append(slab("raillip", 123.6, 473.4, 185.4, 474.6, Y - 1, Y + 7, m["steelplate"]))
    # padlock loop: a steel tongue with a keyhole that passes the side panel's slot
    lx, lz = P(190, 63.5)
    ring = [(lx + 8.4 * math.cos(math.radians(a)), lz + 8.2 * math.sin(math.radians(a))) for a in range(-90, 91, 12)]
    tongue = geo.prism("loop", [(lx - 16, lz + 7.4), (lx - 16, lz - 7.4), (lx - 4, lz - 7.4), *ring, (lx - 4, lz + 7.4)], "y", Y, Y + 1.4, m["steel"])
    hole = [(lx + 1 + 4.6 * math.cos(math.radians(a)), lz + 4.6 * math.sin(math.radians(a))) for a in range(-155, 156, 10)]
    geo.cut(tongue, [geo.prism("c", [*hole, (lx - 10, lz + 1.9), (lx - 10, lz - 1.9)], "y", Y - 2, Y + 4, None)])
    out.append(tongue)
    for rx, ry in ((149, 23), (149, 88.5), (31.3, 12.5)):
        out += head(m, arts, rx, ry, Y, 3.2)
    out += head(m, arts, 20.3, 158.2, Y, 3.6)
    out += head(m, arts, 128.4, 434, Y, 3.2)
    # rear label
    a, b, c, d = quad(26.9, 108.5, 180.9, 159.8)
    out.append(geo.box("labelcard", (b - a, 0.3, d - c), ((a + b) / 2, Y + 0.15, c), m["label"], 0))
    out.append(geo.decal("p_label", b - a, d - c, ((a + b) / 2, Y + 0.36, (c + d) / 2), (-1, 0, 0), (0, 0, 1), m["print"], arts["label"][0]))
    # floor, inner edges
    out.append(geo.box("floor", (2 * XS - 2.4, Y - 61, 1), (0, (Y + 61) / 2, 3.2), m["zinc"], 0))
    out.append(geo.box("sill", (1, Y - 61, 22), (-XS + 2, (Y + 61) / 2, 3.2), m["zinc"], 0))
    out.append(geo.box("sill", (1, Y - 61, 20), (-XS + 2, (Y + 61) / 2, TOP - 21.4), m["zinc"], 0))
    out.append(geo.box("sill", (13, Y - 61, 1), (-XS + 8, (Y + 61) / 2, TOP - 2.4), m["zinc"], 0))
    front = geo.prism("frontwall", [(x0, 4), (x1, 4), (x1, TOP - 1.4), (x0, TOP - 1.4)], "y", 61, 62, m["zinc"])
    geo.cut(front, [geo.box("c", (149.5, 20, 86), (6.5, 61, 382), None, 0), geo.box("c", (150, 20, 170), (0, 61, 30), None, 0)])  # openings behind the bezel: ESTIMATE
    out.append(front)
    out.append(geo.box("post", (1, 42, TOP - 26), (-XS + 2, 82, 12), m["zinc"], 0))
    # the clips along the rear edge that hold the side panel
    for ry in (26, 163, 225, 285, 353, 398, 443, 482):
        x, z = P(203, min(ry, 474))
        out.append(geo.box("clip", (5, 2.2, 9), (x + 1.4, Y + 0.6, z - 4.5), m["steel"], 0.8, 1))
    for s in (-1, 1):
        for y in (100, 440):  # ribbed rubber feet
            x = s * 72
            rings = [[(x + r * math.cos(2 * math.pi * i / 20), y + r * math.sin(2 * math.pi * i / 20), z) for i in range(20)]
                     for r, z in ((16.5, 3.4), (15.6, 0.6), (13, 0), (11.8, 0.9), (9.4, 0.9), (8.6, 0))]  # fmt: skip
            out.append(geo.loft("foot", rings, m["rubber"]))
    return named(out, "chassis")


def cover(m):
    """The red sheet that stays on the case: top and the viewer's right side, one sheet, with flanges folded round the rear."""
    t = 1.1
    x0, x1, y0 = -XS + 11.6, XS, 59.6
    ob = geo.prism("top", [(x0, TOP), (x1 - 1.4, TOP), (x1 - 0.4, TOP - 0.4), (x1, TOP - 1.4), (x1, 3.4), (x1 - t, 3.4), (x1 - t, TOP - t), (x0, TOP - t)], "y", y0, D - 1.1, m["panel"])
    out = [ob]
    # rear flanges: 11.5 wide at the side, 8.8 at the top, mitred
    a, b = 11.4, 8.7
    side = [(x1, 3.4), (x1, TOP - 1.4), (x1 - 1, TOP - 0.6), (x1 - a, TOP - b), (x1 - a, 3.4)]
    head_ = [(x0, TOP), (x0, TOP - b), (x1 - a - 0.35, TOP - b), (x1 - 1.5, TOP - 0.4), (x1 - 1.9, TOP)]
    for p in (side, head_):
        out.append(geo.prism("flange", p, "y", D - 1.1, D, m["panel"], 0.5, 1))
    out.append(geo.box("flangein", (1, 5, TOP - b - 4), (x1 - a + 0.5, D - 3.4, 3.4), m["panel"], 0))
    out.append(geo.box("flangein", (x1 - a - x0, 5, 1), ((x1 - a + x0) / 2, D - 3.4, TOP - b), m["panel"], 0))
    for rx, ry in ((5.8, 20), (5.8, 226), (5.8, 306), (5.8, 427), (58, 4.6)):  # slots
        x, z = P(rx, ry)
        out.append(geo.prism("slot", geo.rrect(2.2, 3.2, 1.0, 3, x, z), "y", D, D + 0.06, m["void"]))
    for rx, ry in ((5.8, 31.5), (5.8, 237), (5.8, 318), (5.8, 355), (5.8, 438), (50, 4.6), (150, 4.6)):  # clinched rivets
        x, z = P(rx, ry)
        c = [(ports.circle(r, 12), y) for r, y in ((2.6, D - 0.2), (2.4, D + 0.35), (1.6, D + 0.35), (1.1, D - 0.1))]
        out.append(ports.turned("rivet", c, m["panel"], x, z, False, True))
    x, z = P(6, 456)
    out.append(geo.prism("slot", ports.circle(1.6, 14, x, z), "y", D, D + 0.06, m["void"]))
    return named(out, "top_cover")


def side_panel(m):
    """The panel that comes off, on the viewer's left from the front: side, a lip over the top, and the rear flange with its slots."""
    t, x0, y0 = 1.1, -XS, 59.6
    pts = [(x0, 3.4), (x0, TOP - 1.4), (x0 + 0.4, TOP - 0.4), (x0 + 1.4, TOP), (x0 + 11.2, TOP), (x0 + 11.2, TOP - t), (x0 + t, TOP - t), (x0 + t, 3.4)]
    out = [geo.prism("side", pts, "y", y0, D - 1.1, m["panel"])]
    xi = P(197, 0)[0]
    xm = P(193.6, 0)[0]
    zs = P(0, 303)[1]
    edge = [(x0, 3.4), (xm, 3.4), (xm, zs), (xi, zs + 3.4), (xi, P(0, 52)[1] - 21), (xi - 2.6, P(0, 52)[1] - 19), (xi - 2.6, P(0, 52)[1] + 1), (xi, P(0, 52)[1] + 3), (xi, TOP), (x0 + 1.4, TOP), (x0, TOP - 1.4)]
    fl = geo.prism("flange", edge, "y", D - 1.1, D, m["panel"], 0.5, 1)
    out.append(fl)
    out.append(slab("slot", 206.2, 52, 209.4, 70.5, D, D + 0.06, m["void"], 1.5))
    out.append(slab("slot", 206.5, 441, 209.2, 450.5, D, D + 0.06, m["void"], 1.2))
    out.append(slab("slot", 200.5, 400, 203.5, 409, D, D + 0.06, m["void"], 0.5))
    out.append(geo.box("fold", (1, 5, TOP - 3.4 - 1.2), (xi - 0.5 - 2.6, D - 3.6, 3.4), m["panel"], 0))
    for rx, ry in ((206.6, 141), (206.6, 150), (206.6, 158), (206.6, 166)):
        x, z = P(rx, ry)
        out.append(geo.prism("slot", ports.circle(1.1, 12, x, z), "y", D, D + 0.06, m["void"]))
    return named(out, "side_panel")


def side_screws(m):
    """Two captive thumbscrews in clear red plastic, knurled, with a six-lobed recess."""
    out = []
    for ry in (86.5, 368):
        x, z = P(205.2, ry)
        n = 56

        def ring(r, deep=0.0):
            return [(r - (deep if i % 2 else 0)) * math.cos(2 * math.pi * i / n) for i in range(n)], [(r - (deep if i % 2 else 0)) * math.sin(2 * math.pi * i / n) for i in range(n)]

        st = [(9.0, 0.35, D), (9.0, 0.35, D + 3.4), (8.2, 0.0, D + 4.4), (3.2, 0.0, D + 4.6)]
        loops = [[(x + a, y, z + b) for a, b in zip(*ring(r, d), strict=True)] for r, d, y in st]
        for k, y in ((1.0, D + 4.6), (0.86, D + 2.2)):
            loops.append([(x + k * (2.75 + 0.45 * math.cos(6 * t)) * math.cos(t), y, z + k * (2.75 + 0.45 * math.cos(6 * t)) * math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]])
        ob = geo.loft("knob", loops, m["knob"], True, True)
        geo.shade(ob, math.radians(38))
        out.append(ob)
    return named(out, "side_screws")


# --- units --------------------------------------------------------------------------------------------------------

PCI = (340.2, 360.6, 380.9, 401.0)


def psu(m, arts):
    """Rear plate of the power supply: inlet, fan openings in three broken rings."""
    y = Y - 1.1
    plate = shape("plate", [(11.2, 15.9), (64.7, 15.9), (71.7, 8.6), (131.4, 8.6), (146.8, 23), (146.8, 80), (131.4, 94.8), (11.2, 93.2)], y - 1, y, m["psuzinc"])
    cx, cz = P(101, 50.5)
    tools = []
    for r0, r1 in ((32.6, 40.4), (24.3, 31.0), (15.7, 22.6)):
        rm, w = (r0 + r1) / 2 * Q, (r1 - r0) / 2 * Q
        for k in range(4):
            a0 = 56 + 90 * k
            half = math.degrees((w + 1.5) / rm)  # the rounded ends stop short of the 3 mm bars
            b0, b1 = math.radians(a0 + half), math.radians(a0 + 90 - half)
            arc = [b0 + (b1 - b0) * i / 14 for i in range(15)]
            p = [((rm + w) * math.cos(t), (rm + w) * math.sin(t)) for t in arc]
            p += [(rm * math.cos(b1) + w * math.cos(b1 + q), rm * math.sin(b1) + w * math.sin(b1 + q)) for q in [math.pi * i / 6 for i in range(1, 6)]]
            p += [((rm - w) * math.cos(t), (rm - w) * math.sin(t)) for t in arc[::-1]]
            p += [(rm * math.cos(b0) - w * math.cos(b0 + q), rm * math.sin(b0) - w * math.sin(b0 + q)) for q in [math.pi * i / 6 for i in range(1, 6)]]
            # rx runs to the viewer's right, which is -x here
            tools.append(geo.prism("c", [(cx - a, cz + b) for a, b in p], "y", y - 6, y + 6, None))
    tools.append(slab("c", 13.2, 18.6, 50.4, 42.6, y - 6, y + 6, None))
    geo.cut(plate, tools)
    out = [plate]
    # inlet, IEC 60320 C14, its earth pin below
    ix, iz = P(31.6, 30.4)
    hole = [(px + ix, pz + iz) for px, pz in ports.iec_outline(24.2, 17.0, 5.2, 1.4)]
    shell = geo.box("inlet", (30, 7, 24), (ix, y - 1.5, iz - 12), m["black"], 1.2, 2)
    geo.cut(shell, [geo.prism("c", hole, "y", y - 9, y + 10, None)], m["dark"])
    out.append(shell)
    for tx in (14.6, 48.8):
        for ry in (24, 37):
            out.append(slab("inlettab", tx - 1.9, ry - 4, tx + 1.9, ry + 4, y - 1, y + 0.3, m["steel"], 0.6))
    inner = geo.loft("inletwell", [geo.xz(hole, y + 1.8), geo.xz(hole, y - 13)], m["dark"], False, True)
    out.append(inner)
    out += ports.blades(m, ix, iz, y + 1)
    out += head(m, arts, 51.2, 31, y, 2.6, 1.5)
    x, z = P(64.4, 87)
    out.append(geo.prism("hole", ports.circle(1.8, 14, x, z), "y", y, y + 0.06, m["void"]))
    back = geo.cylinder("fill_psufan", 43, y - 24, y - 15, "y", m["void"], (cx, cz), 36)
    out = named(out, "psu")
    out.append(back)
    return out


def io_panel(m, arts):
    """Bright aluminium plate with the connectors of the system board."""
    y = Y + 1.0
    plate = slab("plate", 12.5, 167.4, 56.4, 326.8, Y, y, m["alu"], 0.8)
    tools = [slab("c", rx - 2.8, 190.9, rx + 2.8, 204.3, Y - 5, y + 5, None) for rx in (20.2, 29.0)]
    tools += [slab("c", 16.5, 279, 29.2, 293.4, Y - 5, y + 5, None), slab("c", 17.2, 300, 26, 309.6, Y - 5, y + 5, None)]
    geo.cut(plate, tools)
    out = [plate]
    # keyboard and mouse: shielded mini-DIN sockets, round on one side and square on the other
    for rx in (22.6, 38.4):
        x, z = P(rx, 180.8)
        r = 6.9
        d = [(x + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(-90, 91, 12)]
        out.append(geo.prism("ps2shell", [*d, (x - 6.3, z + r), (x - 6.3, z - r)], "y", y - 1, y + 0.7, m["steel"], 0.4, 1))
        ring = [(ports.circle(5.5, 28), y + 0.7), (ports.circle(5.4, 28), y + 1.6), (ports.circle(4.9, 28), y + 1.6), (ports.circle(4.75, 28), y + 0.9)]
        out.append(ports.turned("ps2ring", ring, m["steel"], x, z))
        out.append(ports.plate("ps2face", ports.circle(4.8, 28), x, z, y + 0.95, m["print"], arts["ps2"][0], (9.6, 9.6)))
    for rx in (20.2, 29.0):  # two USB sockets on end
        x, z = P(rx, 197.6)
        o, i = geo.rrect(6.4, 14.2, 0.7, 2), geo.rrect(5.3, 13.1, 0.4, 2)
        out.append(ports.turned("usbshell", [(o, y - 1), (o, y + 1.0), (i, y + 1.0), (i, y - 5)], m["steel"], x, z, False, False))
        out.append(ports.plate("usbback", i, x, z, y - 4.6, m["void"]))
        out.append(geo.box("usbtongue", (1.8, 5.2, 11.6), (x - 0.7, y - 2.4, z - 5.8), m["black"], 0.2, 1))
        out += [geo.box("usbpin", (0.3, 4.6, 1.1), (x + 0.3, y - 2.5, z + q - 0.55), m["gold"], 0) for q in (-3.5, -1.0, 1.0, 3.5)]
    for rx, ry, n, male in ((23, 222.8, 9, True), (23, 259.3, 9, True), (42.4, 241.2, 25, False)):
        x, z = P(rx, ry)
        w, h, pitch = ports.DSUB[n]
        long = pitch + 7.8
        flange = [(-long / 2, 4), (-long / 2, -4), (-w / 2 - 2.6, -4), (-w / 2 - 0.6, -6.5), (w / 2 + 0.6, -6.5), (w / 2 + 2.6, -4), (long / 2, -4), (long / 2, 4),
                  (w / 2 + 2.6, 4), (w / 2 + 0.6, 6.5), (-w / 2 - 0.6, 6.5), (-w / 2 - 2.6, 4)]  # fmt: skip
        ob = [geo.prism("dflange", [(x + a, z + b) for a, b in ports.rounded(flange, 1.0, 2)], "y", y - 0.6, y + 0.7, m["steel"])]
        ob += ports.dsub(m, arts, n, x, z, y + 0.6, "db25", male, posts=False)
        for s in (-1, 1):
            q = x + s * pitch / 2
            hexa, tip = ports.circle(3.1, 6), ports.circle(2.5, 14)
            ob.append(ports.turned("jack", [(hexa, y), (hexa, y + 3.6), (ports.circle(2.7, 6), y + 4)], m["brass"], q, z, False, True))
            ob.append(ports.turned("jacktip", [(tip, y + 3.6), (tip, y + 5.6), (ports.circle(1.5, 14), y + 5.6), (ports.circle(1.4, 14), y + 3.0)], m["brass"], q, z))
            ob.append(ports.plate("jackhole", ports.circle(1.5, 16), q, z, y + 4.2, m["void"]))
        out += sideways(ob, x, z)
    x, z = P(22.8, 286.2)  # network, latch to the viewer's right, two lamps
    rj = ports.rj45(m, x, z, y + 0.9, 16.4, 15.0, "steel")
    for ob in rj:
        geo.move(ob, (0, 0, 0), (0, 90, 0), (x, 0, z))
    out += rj
    for ry, c in ((280.5, "green"), (291.8, "amber")):
        a, b = P(28.4, ry)
        out.append(geo.box("rjlamp", (2.4, 0.5, 3.2), (a, y + 1.6, b - 1.6), m[c], 0.2, 1))
    x, z = P(21.6, 304.8)  # USB type B, its two cut corners to the right
    o = ports.rounded([(5.0, -5.4), (5.0, 5.4), (-2.6, 5.4), (-5.0, 3.2), (-5.0, -3.2), (-2.6, -5.4)], 0.6, 2)
    i = ports.rounded([(4.1, -4.4), (4.1, 4.4), (-2.0, 4.4), (-4.0, 2.6), (-4.0, -2.6), (-2.0, -4.4)], 0.4, 2)
    out.append(ports.turned("usbb", [(o, y - 1), (o, y + 0.9), (i, y + 0.9), (i, y - 6)], m["steel"], x, z))
    out.append(ports.plate("usbbback", i, x, z, y - 5, m["void"]))
    out.append(geo.box("usbbcore", (3.0, 5.4, 5.6), (x, y - 2.8, z - 2.8), m["black"], 0.3, 1))
    a, b = P(28.6, 304.8)
    out.append(geo.prism("ear", [*[(a + 4.1 * math.cos(math.radians(t)), b + 4.1 * math.sin(math.radians(t))) for t in range(90, 271, 15)], (x - 4, b - 4.1), (x - 4, b + 4.1)], "y", y, y + 0.5, m["zinc"]))
    out += head(m, arts, 29.8, 304.8, y + 0.4, 2.9, 1.7)
    out += head(m, arts, 20.6, 320.2, y, 3.7, 2.0)
    for n, w, rx, ry in (("kbd", 6.8, 25.4, 170.5), ("mouse", 8.2, 41.2, 170.5), ("usb", 6.9, 36.4, 197.7), ("usb", 6.9, 44.9, 197.7), ("serial", 2.7, 31.1, 222.8), ("two", 1.9, 31.0, 230.8),
                         ("one", 1.0, 31.2, 251.7), ("serial", 2.7, 31.1, 259.5), ("par", 4.0, 51.6, 240.8), ("net", 7.3, 34.8, 286.8), ("l1", 13.6, 41.3, 305.4)):  # fmt: skip
        out.append(sign(m, arts, n, w, rx, ry, y))
    out = named(out, "io_panel")
    a, b, c, d = quad(14, 170, 55, 325)
    out.append(geo.box("fill_io", (b - a, 2, d - c), ((a + b) / 2, y - 13, c), m["void"], 0))
    return out


def pci_blank(m, i):
    """Slot cover `i` (1 at the top) with its long pressed rib and half-moon."""
    ry = PCI[i - 1]
    a, b, c, d = quad(23.8, ry - 6.4, 121.6, ry + 6.4)
    out = [geo.box("sheet", (b - a, 0.9, d - c), ((a + b) / 2, Y - 0.2, c), m["psuzinc"], 0.2, 1)]
    a, b, c, d = quad(27.4, ry - 3.9, 105, ry + 3.9)
    rib = [geo.xz(geo.rrect(b - a - k, d - c - k, 3.6 - k / 2.2, 3, (a + b) / 2, (c + d) / 2), y) for k, y in ((0, Y + 0.2), (1.6, Y + 0.5), (3.2, Y + 1.25), (4.6, Y + 1.45))]
    out.append(geo.loft("rib", rib, m["psuzinc"], False, True))
    x, z = P(109.6, ry)
    out.append(geo.box("slot", (1.8, 0.1, 8), (x, Y + 0.26, z - 4), m["void"], 0))
    moon = [[(x - 0.9 - k * 6.2 * math.cos(math.radians(t)), y, z + k * 4 * math.sin(math.radians(t))) for t in range(-90, 91, 30)] for k, y in ((1, Y + 0.25), (0.8, Y + 0.8), (0.4, Y + 1.5))]
    out.append(geo.loft("moon", moon, m["psuzinc"], False, True))
    return named(out, f"pci_blank_{i}")


def pci_cover(m, arts):
    """Hinged retainer beside the slots: barrel, flap, and the plate it closes on."""
    out = [shape("plate", [(128.6, 324.8), (166, 324.8), (171, 329.8), (171, 418), (166, 423), (128.6, 423)], Y, Y + 0.7, m["zinc"], 2.2)]
    out.append(slab("flap", 128.8, 333, 160.5, 418, Y + 0.7, Y + 1.5, m["zinc"], 1.2))
    a, z0 = P(125.2, 419)
    z1 = P(0, 327)[1]
    out.append(geo.box("leaf", (6.8, 1.2, z1 - z0), (a - 1.2, Y + 1.5, z0), m["zinc"], 0.4, 1))
    n = 9
    for i in range(n):
        lo = z0 + 4 + (z1 - z0 - 9) * i / n
        r = 2.7 if i % 2 else 2.4
        out.append(geo.cylinder("knuckle", r, lo + 0.15, lo + (z1 - z0 - 9) / n - 0.15, "z", m["zinc"], (a + 1.6, Y + 2.6), 10))
    out.append(geo.cylinder("pin", 1.3, z0 + 1, z1 - 2, "z", m["steelplate"], (a + 1.6, Y + 2.6), 12))
    out += head(m, arts, 168.4, 336.5, Y + 0.7, 3.3) + head(m, arts, 167.4, 406.7, Y + 0.7, 3.3)
    x, z = P(147, 420.6)
    out.append(geo.box("latch", (11, 0.7, 2.2), (x, Y + 0.9, z), m["zinc"], 0.3, 1))
    return named(out, "pci_cover")


def bnc(m, x, z, y):
    """BNC socket with its hexagon nut and two bayonet pins."""
    hexa = [(7.2 * math.cos(math.radians(30 + 60 * i)), 7.2 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    c = lambda r, n=22: ports.circle(r, n)  # noqa: E731
    out = [ports.turned("bncwasher", [(c(7.6), y), (c(7.6), y + 0.9), (c(4), y + 0.9)], m["steel"], x, z)]
    out.append(ports.turned("bncnut", [(hexa, y + 0.8), (hexa, y + 3.0), ([(a * 0.92, b * 0.92) for a, b in hexa], y + 3.5)], m["steel"], x, z, False, True))
    st = [(6.3, 3.4), (6.3, 6.2), (5.3, 6.8), (4.9, 7.0), (4.9, 17.2), (4.7, 17.5), (4.1, 17.5), (4.0, 17.2), (4.0, 9.5)]
    out.append(ports.turned("bncbarrel", [(c(r), y + q) for r, q in st], m["steel"], x, z, False, True))
    out.append(ports.turned("bncinsul", [(c(2.3, 14), y + 9.4), (c(2.3, 14), y + 14.6), (c(0.9, 14), y + 14.6), (c(0.8, 14), y + 11)], m["cream"], x, z, False, True))
    out.append(ports.turned("bncpin", [(c(0.9, 8), y + 11), (c(0.7, 8), y + 14.8), (c(0.3, 8), y + 14.8)], m["gold"], x, z, False, True))
    out.append(geo.cylinder("bnclug", 1.0, z - 6.0, z + 6.0, "z", m["steel"], (x, y + 12.6), 8))
    return out


def gfx_bracket(m, arts):
    """Bracket of the VPro graphics board (V10 and V12 look alike here) without the Dual Channel Display option: its two openings are blanked."""
    y = Y + 0.8
    plate = slab("plate", 67.4, 438.8, 179.8, 470.2, Y, y, m["bracket"], 1.4)
    tools = [slab("c", rx - 2.95, ry - 2.7, rx + 2.95, ry + 2.7, y - 4, y + 4, None) for rx, ry in tray_holes()]
    geo.cut(plate, tools)
    out = [plate]
    a, b = P(172.6, 463.2)
    out.append(geo.box("blanklatch", (7.4, 1.4, 8.2), (a, y + 0.7, b - 4.1), m["zinc"], 0.7, 1))
    x, z = P(89, 450)  # DVI-I
    o, i = geo.rrect(25.8, 9.4, 1.6, 3), geo.rrect(24.8, 8.4, 1.2, 3)
    out.append(ports.turned("dvishell", [(geo.rrect(28, 11, 2, 3), y), (o, y + 0.9), (o, y + 5.4), (i, y + 5.4), (i, y + 1)], m["steel"], x, z))
    out.append(ports.plate("dviface", i, x, z, y + 5.0, m["print"], arts["dvi"][0], (25.4, 8.2)))
    for s in (-1, 1):
        q = x + s * 16.5
        out.append(ports.turned("jack", [(ports.circle(2.8, 6), y), (ports.circle(2.8, 6), y + 4.6)], m["steel"], q, z, False, True))
        out.append(ports.turned("jacktip", [(ports.circle(2.4, 14), y + 4.6), (ports.circle(2.4, 14), y + 6.2), (ports.circle(1.6, 14), y + 6.2), (ports.circle(1.5, 14), y + 4.6)], m["brass"], q, z))
        out.append(ports.plate("jackhole", ports.circle(1.6, 16), q, z, y + 4.7, m["void"]))
    for rx, lead in ((89.4, -1), (155.6, 1)):  # blanks over the second and third DVI openings
        bx, bz = P(rx, 463.2)
        pts = [(-12.6, 4.1), (12.6, 4.1), (12.6, 1.5), (18, 1.5), (18, -1.5), (12.6, -1.5), (12.6, -2.4), (10.8, -4.1), (-10.8, -4.1), (-12.6, -2.4)]
        out.append(geo.prism("blank", [(bx + a * lead, bz + b) for a, b in ports.rounded(pts, 0.9, 2)], "y", y, y + 0.7, m["zinc"]))
    out += head(m, arts, 73, 463.6, y, 3.0, 1.8) + head(m, arts, 65.2, 450.4, Y, 3.2, 1.9) + head(m, arts, 184.2, 461.6, Y, 3.0, 1.8)
    for rx, ry in ((123.4, 448), (165.6, 448)):
        x, z = P(rx, ry)
        out += bnc(m, x, z, y)
    x, z = P(144.6, 447.6)
    ring = [(ports.circle(6.3, 28), y), (ports.circle(6.3, 28), y + 0.8), (ports.circle(5.4, 28), y + 1.4), (ports.circle(4.9, 28), y + 1.4), (ports.circle(4.75, 28), y + 0.5)]
    out.append(ports.turned("stereoring", ring, m["steel"], x, z))
    out.append(ports.plate("stereoface", ports.circle(4.8, 28), x, z, y + 0.55, m["print"], arts["din3"][0], (9.6, 9.6)))
    for n, w, rx, ry in (("display", 4.0, 88.8, 442.5), ("display", 4.0, 88.8, 457), ("t_r", 1.5, 93.3, 457.4), ("stereo", 5.2, 136, 442.2), ("t_genlock", 8.6, 155, 441.6),
                         ("t_swap", 13.2, 123.6, 458.2), ("display", 4.0, 153.2, 456.4), ("t_l", 1.4, 149.2, 457), ("t_m3", 7.2, 82.6, 463)):  # fmt: skip
        out.append(sign(m, arts, n, w, rx, ry, y))
    return named(out, "gfx_bracket")


def rear_fan(m):
    """The 120 mm fan behind the mesh: ivory frame, dark blades round a silvery hub ring, and its ivory push rivets."""
    cx, cz = P(133.4, 251.5)
    ring = [(ports.circle(r, 48), y) for r, y in ((63.5, Y - 1.2), (55.5, Y - 1.2), (55.5, Y - 9), (63.5, Y - 9))]
    out = [geo.loft("frame", [geo.xz(ports.at(p, cx, cz), y) for p, y in ring], m["cream"], closed=True)]
    for k in range(7):
        a = 2 * math.pi * k / 7
        pts = []
        for r, t0, t1 in ((22, 0.0, 0.62), (38, 0.1, 0.70), (54.5, 0.26, 0.92)):
            pts.append(((r, a + t0, Y - 6), (r, a + t1, Y - 14)))
        for q, p in zip(pts, pts[1:], strict=False):
            v = [(cx + r * math.cos(t), y, cz + r * math.sin(t)) for r, t, y in (q[0], q[1], p[1], p[0])]
            out.append(geo.loft("blade", [v, [(x, y - 1.2, z) for x, y, z in v]], m["blade"]))
    out.append(ports.turned("hubring", [(ports.circle(25.5, 40), Y - 14), (ports.circle(25.5, 40), Y - 4.4), (ports.circle(17, 40), Y - 4)], m["steelplate"], cx, cz, False, True))
    for rx, ry, r in ((77.5, 209, 4.4), (173, 198.5, 4.4), (79, 317, 4.6), (171.5, 305.5, 4.4), (80, 198.5, 2.4), (186.5, 199, 2.4), (188.5, 213, 2.4), (187, 290, 2.4), (80, 303.5, 2.4), (184.5, 305, 2.4)):
        x, z = P(rx, ry)
        out.append(ports.turned("rivet", [(ports.circle(r, 14), Y), (ports.circle(r, 14), Y + 1.6), (ports.circle(r - 0.8, 14), Y + 2.4)], m["cream"], x, z, False, True))
    out = named(out, "rear_fan")
    out.append(geo.cylinder("fill_fan", 63, Y - 19, Y - 17, "y", m["void"], (cx, cz), 36))
    return out


def fills(m):
    """Darkness behind the vents until the insides are made."""
    out = [geo.box("fill_back", (2 * XS - 8, 1, TOP - 14), (0, Y - 29.5, 7), m["void"], 0)]
    a, b, c, d = quad(33, 412, 188, 471)
    out += [geo.box("fill_vent", (b - a, 1.5, d - c), ((a + b) / 2, Y - 6.5, c), m["void"], 0)]
    a, b, c, d = quad(33, 424, 188, 428.6)
    out.append(geo.box("fill_tray", (b - a, 1, d - c), ((a + b) / 2, Y - 4.4, c), m["steelplate"], 0))
    return out
