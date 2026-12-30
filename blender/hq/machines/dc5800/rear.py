"""Rear wall of the HP Compaq dc5800 Microtower: supply plate, stamped sheet, port field, slot covers. `u` is the distance
to the viewer's right as seen from behind (x = -u). Machine frame as in front.py. Sources: sources.md.
"""

import math

import commodore as cbm
import geo
import ports
from machines.ultra20 import ports as up

from machines.dc5800 import mark as hp
from machines.dc5800.front import bare, D, jack, patches, turn, usb
from machines.dc5800.live import tag

Y = D - 1.6  # face of the main sheet
BACKWARD, UP = (-1, 0, 0), (0, 0, 1)
FAN = (-22.7, 144.3, 42.6)
PSU = (22.9, 331.5)
# u, z of what the cables need
IEC, VGA = (-44.6, 351.0), (43.1, 147.0)
MOUSE = (61.5, 174.3)  # the green round socket
USB = ((38.7, 118.3), (47.1, 118.3), (55.6, 118.3), (64.0, 118.3), (56.2, 99.6), (64.1, 99.6))


def flip(pts):
    return [(-u, z) for u, z in pts]


def hole(pts, y0=-6, y1=6):
    return geo.prism("c", flip(pts), "y", Y + y0, Y + y1, None)


def rr(w, h, r, u, z, seg=2):
    return geo.rrect(w, h, r, seg, u, z)


def dplate(u, a, b):
    """Outline of a D-connector's opening between heights a and b: a 10.3 mm field with a round lug at either end."""
    r = 3.25
    top = [(u + r * math.cos(math.radians(t)), b - r + r * math.sin(math.radians(t))) for t in range(0, 181, 30)]
    low = [(u + r * math.cos(math.radians(t)), a + r + r * math.sin(math.radians(t))) for t in range(180, 361, 30)]
    x = 5.15
    return [(u + x, a + 6.1), (u + x, b - 6.1), (u + r, b - 6.1), *top, (u - r, b - 6.1), (u - x, b - 6.1), (u - x, a + 6.1), (u - r, a + 6.1), *low, (u + r, a + 6.1)]


SERIAL, GRAPHICS, BLANK = (42.9, 167.6, 199.4), (43.1, 131.1, 162.9), (63.3, 128.0, 165.8)


def wall(m):
    """The big sheet with every opening punched through."""
    z = m["zinc"]
    out = [(-79.6, 3.2), (79.6, 3.2), (79.6, 369.4), (-79.6, 369.4)]
    ob = geo.prism("wall", flip(out), "y", Y - 1, Y, z)
    k = m["zinc"]
    # supply bay, with small tabs left along its edges
    geo.cut(ob, [hole([(-64, 297), (-8, 297), (-8, 291.6), (63, 291.6), (63, 372), (-64, 372)])], k)
    cells = hp.guard(*FAN)
    geo.cut(ob, [hole(c) for c in cells], k)
    geo.cut(ob, [hole(ports.circle(2.0, 16, FAN[0], FAN[1]))], k)
    geo.cut(ob, [hole(rr(3.6, 6.5, 0.3, 74.9, 251 - 3.25 - 8.33 * i, 1)) for i in range(18)], k)
    holes = [(48.5, 199.8), (36.5, 165.6), (47.6, 165.6), (68.9, 181.8), (36.4, 130.6), (51.6, 130.6), (34.5, 95.8), (69, 206), (36, 205.6), (68.6, 130.6), (-49, 275.3), (-24, 275.3)]
    geo.cut(ob, [hole(ports.circle(1.05, 14, u, q)) for u, q in holes], k)
    # sockets
    c = [dplate(*SERIAL), dplate(*GRAPHICS)]
    c += [ports.circle(4.0, 28, 49.7, 207.7), ports.circle(4.0, 28, 62.1, 207.7), ports.circle(6.4, 32, 61.5, 191.2), ports.circle(6.4, 32, 61.5, 174.3)]
    c += [rr(6.4, 13.8, 0.4, u, q, 1) for u, q in USB] + [rr(12.4, 14.4, 0.4, 43.4, 99.6, 1)]
    geo.cut(ob, [hole(p) for p in c], k)
    geo.cut(ob, [hole(rr(1.0, 7.8, 0.3, 63.5, 147.6, 1))], k)
    # card slots, latch notch, clip holes at the slots' ends
    geo.cut(ob, [hole(rr(99.4, 80.6, 1.0, 16.2, 47.3))], k)
    geo.cut(ob, [hole([(-78, 66), (-66.5, 66), (-66.5, 63.6), (-78, 63.6)])], k)
    geo.cut(ob, [hole(rr(1.6, 3.4, 0.4, 73.6, q, 1)) for q in (86.5, 74, 66, 53.5, 45.5, 33, 25, 12.6)], k)
    return bare(ob, 1, -1, Y - 1)


def raised(m, name, pts, y=0.9, r=0.8):
    ob = geo.prism(name, flip(pts), "y", Y - 0.4, Y + y, m["zinc"])
    geo.bevel(bare(ob, 1, -1, Y - 0.4), r, 2, 30)
    return ob


def beads(m):
    """The long pressing: capsule, channel down beside the fan, side branch and the strip over the slots."""
    r = ports.rounded
    p = [(-66.5, 282.7), (75, 282.7), (75, 268), (29.3, 268), (29.3, 237.5), (67, 237.5), (67, 222.5), (29.3, 222.5), (29.3, 91.6), (-33, 91.6), (-33, 95.2), (24.5, 95.2), (24.5, 268), (-66.5, 268)]
    out = [raised(m, "bead", r(p, 7.0, 5))]
    geo.cut(out[0], [hole(ports.circle(1.2, 12, u, 275.3)) for u in (-49, -24)], m["zinc"])
    out += [raised(m, "bead", rr(2.6, b - a, 1.3, u, (a + b) / 2, 3), 1.0, 0.9) for u, a, b in ((-56.5, 20.8, 74), (-51.9, 17.7, 77.7))]
    out.append(raised(m, "tabplate", rr(24.5, 84, 2.0, -54.0, 47.5), 0.5, 0.3))
    knock = geo.prism("knock", flip(dplate(*BLANK)), "y", Y - 0.8, Y + 0.22, m["zinc"], 0.15, 1)
    geo.cut(knock, [hole(rr(1.0, 7.8, 0.3, 63.5, 147.6, 1))], m["dark"])
    out.append(knock)
    # turned lip under the supply fan and the drawn loop round the thumbscrew
    out.append(geo.box("lip", (54, 2.4, 1.2), (-24, Y + 0.6, 287.4), m["zinc"], 0.4, 1))
    return out


def screws(m, arts):
    out = []
    y = Y
    for u, q in ((-63.7, 185.7), (18.2, 185.7), (-63.7, 103.3), (18.2, 103.3)):
        out += ports.screw(m, arts, -u, q, y, 3.0, 1.5)
    for u, q in ((-68.8, 294), (68.2, 359), (68.2, 295)):
        out += ports.screw(m, arts, -u, q, y, 2.7, 1.9)
    for u, q in ((-12.4, 367.0), (58.3, 367.0), (-12.8, 295.5), (58.3, 295.5), (-24.8, 351), (-27.7, 330.3), (-61.4, 330)):
        out += ports.screw(m, arts, -u, q, Y - 0.6, 2.7, 1.5)
    return out


def supply(m):
    """Supply's own rear plate, painted a bluish grey, with its fan guard and inlet, 0.6 mm behind the sheet."""
    k, y = m["supply"], Y - 0.6
    u0, z0 = PSU
    plate = geo.prism("psu", flip([(-65, 291), (64.5, 291), (64.5, 369.4), (-65, 369.4)]), "y", y - 1, y, k)
    s, c = 38.7, 13.5
    square = [(u0 - s, z0 - s + c), (u0 - s + c, z0 - s), (u0 + s - c, z0 - s), (u0 + s, z0 - s + c), (u0 + s, z0 + 37.4 - c), (u0 + s - c, z0 + 37.4), (u0 - s + c, z0 + 37.4), (u0 - s, z0 + 37.4 - c)]
    geo.cut(plate, [hole(square)], k)
    geo.cut(plate, [hole(rr(27.5, 19.6, 1, *IEC))], m["dark"])
    out = [plate]

    def ring(r, w=2.2, n=48):
        loops = [ports.circle(q, n, -u0, z0) for q in (r + w / 2, r - w / 2)]
        a, b = loops
        return geo.loft("ring", [geo.xz(a, y - 1), geo.xz(a, y), geo.xz(b, y), geo.xz(b, y - 1)], k, False, False, True)

    out += [ring(26), ring(36.2), geo.cylinder("hub", 15.6, y - 1, y, "y", k, (-u0, z0), 40)]
    geo.cut(out[-1], [hole(ports.circle(1.6, 10, u0 + a, z0 + b)) for a in (-6, 6) for b in (-7, 7)], m["dark"])
    for i in range(8):
        a = math.pi * i / 4
        end = 38.9 if i % 2 == 0 else 46.6
        if i == 2:
            end = 37.6
        d, n = (math.cos(a), math.sin(a)), (-math.sin(a) * 1.1, math.cos(a) * 1.1)
        q = [(u0 + d[0] * r + g * n[0], z0 + d[1] * r + g * n[1]) for r, g in ((15, -1), (end, -1), (end, 1), (15, 1))]
        out.append(geo.prism("spoke", flip(q), "y", y - 0.96, y - 0.04, k))
    iec = up.inlet({**m, "black": m["dark"]}, 0, 0, 0)
    for p in iec:
        for v in p.data.vertices:
            v.co.x *= 30.4 / 31.2
            v.co.z *= 22.0 / 24.1
    out += turn(iec, -IEC[0], IEC[1], y + 0.2)
    sw = [ports.circle(2.4, 16, -(-44.7 + a), 330) for a in (-2.9, 2.9)]
    out += [geo.prism("volt", p, "y", y - 0.6, y + 0.3, m["red"]) for p in sw]
    out.append(geo.box("volt", (4, 0.8, 2.6), (44.7, y - 0.2, 328.7), m["red"], 0))
    # pressed hooks and slots along the supply's edges
    for u, q, w, h in [(e, z, 1.5, 9.5) for e in (-64.4, 66.6) for z in (349, 329.6, 309.6)] + [(-52, 298, 11, 1.1), (-34.6, 298, 11, 1.1)]:
        out.append(geo.face("hook", geo.xz(flip(rr(w, h, 0.4, u, q, 1)), Y + 0.04), (0, 1, 0), m["dark"]))
    return out


# stamped signs, (u, top, u, bottom)
SIGNS = ((33.2, 203.6, 46.9, 200.0), (52.4, 203.8, 60.0, 197.4), (64.6, 203.8, 71.9, 197.4), (49.6, 185.6, 55.3, 182.4), (49.5, 171.2, 56.0, 168.2), (33.6, 162.0, 38.1, 158.0),
         (50.9, 150.1, 56.8, 146.1), (36.8, 130.2, 43.0, 126.2), (48.3, 110.6, 54.1, 107.4))  # fmt: skip


def port_field(m, arts):
    y = Y
    out = []
    # serial: male, nine pins, standing with its long side to the viewer's left
    out += turn(dsocket(m, arts, None), -42.9, 183.5, y + 0.2, 90)
    vga = dsocket(m, arts, "vga")
    out += turn(vga, -VGA[0], VGA[1], y + 0.2, 90)
    for (u, a, b), q in ((SERIAL, 183.5), (GRAPHICS, 147)):  # the sockets' own steel flanges, a little behind the sheet
        out.append(geo.prism("flange", flip(dplate(u, a - 0.4, b + 0.4)), "y", y - 1.2, y - 0.35, m["flange"]))
        out += [geo.face("bore", geo.xz(ports.circle(1.35, 10, -u, q + d * 12.5), y + 2.85), (0, 1, 0), m["void"]) for d in (-1, 1)]
    for u, c in ((49.7, "blue"), (62.1, "lime")):
        out += turn(jack(m, 3.7, 1.8, 1.2, c), -u, 207.7, y + 0.2)
    for q, n in ((191.2, "ps2k"), (174.3, "ps2m")):
        out += turn(minidin(m, arts, n), -61.5, q, y + 0.4, 90)
    for u, q in USB:
        out += usb(m, -u, q, y - 0.4, 90)
    # network socket lies on its side, latch to the viewer's left
    out += rj45(m, -43.4, 99.6, y - 0.3)
    for n, top, boxes in (("signs1", 212, SIGNS[:6]), ("signs2", 151, SIGNS[6:])):
        out += patches(m, arts, n, 42, 61, (-51, y + 0.06, top - 30.5), [(a - 30, top - b, c - 30, top - e) for a, b, c, e in boxes], -1)
    return out


def dsocket(m, arts, face):
    """Nine-pin sized D-socket: thin drawn shell with a rounded rim, its insert, and the two hexagon posts. `face` is the print of
    a female insert; without one it is the serial port, male, with nine gilt pins."""
    w, h, screws = ports.DSUB[9]

    def ring(g, y, r=2.0):
        return (ports.dshape(w + 2 * g, h + 2 * g, r + g, 4), y)

    out = [ports.turned("dshell", [ring(1.0, -0.4), ring(0.6, 1.0), ring(0.6, 5.2), ring(0.42, 5.6), ring(0.1, 5.6), ring(0, 0.4)], m["steel"])]
    if face:
        out.append(ports.plate("dface", ring(0.05, 0)[0], 0, 0, 4.9, m["print"], arts[face][0], (w + 0.4, h + 0.4)))
    else:
        out.append(ports.plate("dface", ring(0.05, 0)[0], 0, 0, 1.6, m["teal"]))
        for px, pz, _r in ports.rows(9):
            out.append(ports.turned("pin", [(ports.circle(0.5, 6), 1.5), (ports.circle(0.5, 6), 4.6), (ports.circle(0.2, 6), 5.1)], m["gold"], px, pz, False, True))
    return out + [ports.standoff(m, q * screws / 2, 0, 0) for q in (-1, 1)]


def minidin(m, arts, name):
    """PS/2 socket: rounded steel ring round the printed insert."""
    r, n = 4.75, 32
    s = [(r + 1.25, -1), (r + 1.25, 0.5), (r + 0.8, 1.0), (r + 0.2, 0.9), (r, -3)]
    return [ports.turned("mdring", [(ports.circle(a, n), y) for a, y in s], m["steel"]), ports.plate("mdface", ports.circle(r, n), 0, 0, -0.8, m["print"], arts[name][0], (9.6, 9.6))]


def rj45(m, x, z, y):
    w, h, t = 13.4, 11.4, 0.5
    parts = [ports.turned("rjs", [(geo.rrect(w + 2 * t, h + 2 * t, 0.4, 1), -8), (geo.rrect(w + 2 * t, h + 2 * t, 0.4, 1), 0.5), (geo.rrect(w, h, 0.2, 1), 0.5), (geo.rrect(w, h, 0.2, 1), -7)], m["steel"])]
    front = geo.prism("rjb", geo.rrect(w, h, 0.2, 1), "y", -8, -0.8, m["dark"])
    o = [(-5.9, 4.4), (5.9, 4.4), (5.9, -2.2), (3.0, -2.2), (3.0, -3.6), (1.6, -3.6), (1.6, -4.8), (-1.6, -4.8), (-1.6, -3.6), (-3.0, -3.6), (-3.0, -2.2), (-5.9, -2.2)]
    geo.cut(front, [geo.prism("c", o, "y", -7.6, 3, None)], m["void"])
    parts.append(front)
    parts += [geo.box("rjc", (0.45, 5.6, 0.3), ((i - 3.5) * 1.02, -4.4, 3.7), m["gold"], 0) for i in range(8)]
    for q, lens, name in ((-4.75, "lensgreen", "lamp_link"), (4.75, "lens", "lamp_net")):  # windows of the two lamps, beside the latch
        parts += tag(name, geo.box("rjlamp", (2.5, 0.5, 1.7), (q, -0.75, -4.95), m[lens], 0.15, 1))
    return turn(parts, x, z, y, -90)


def slots(m):
    """Four blank covers with their beads, the lock flap with its louvres, and the clips at the far end."""
    k = m["slot"]
    out = []
    for i in range(4):
        z = 87.0 - 20.35 * i
        a, b = z - 18.6, z
        for name, w, h, r, u, n, y0, y1, e in (("cover", 97.6, b - a, 0.8, 16.0, 2, 1.4, 0.4, 0.2), ("press", 86, 11.6, 4.5, 12.0, 4, 0.5, 0.05, 0.35)):
            mid = (a + b) / 2 + (0.6 if name == "press" else 0)
            ob = bare(geo.prism(name, flip(rr(w, h, r, u, mid, n)), "y", Y - y0, Y - y1, k), 1, -1, Y - y0)
            geo.bevel(ob, e, 1)
            out.append(ob)
        # rolled lower edge of the opening: the bright bead between two covers
        bead = geo.cylinder("roll", 1.25, -63.2, 32.4, "x", k, (Y + 0.1, a - 0.9), 8, 0)
        out.append(bead)
    flap = [(-44.4, 0.0), (-44.4, 13.4), (-42.8, 15), (-34.6, 15), (-33.0, 13.4), (-33.0, 0.0)]
    ob = geo.loft("flap", [geo.xy([(-u, Y + d) for u, d in flap], z) for z in (4.8, 91.4)], k)
    geo.bevel(ob, 0.4, 1)
    for i in range(4):
        geo.cut(ob, [geo.box("c", (6, 7.0, 7.0), (45.6, Y + 6.5, 74 - 20.35 * i), None, 0)], m["void"])
    out.append(ob)
    out.append(geo.box("flapscrew", (6.4, 5.4, 1.4), (38.7, Y + 7.5, 91.2), m["steel"], 0.6, 1))
    for q in (80, 19):
        out.append(geo.box("clip", (3.4, 2.2, 13), (-70.6, Y + 0.8, q - 6.5), k, 0.5, 1))
    return out


def lock(m, arts):
    """On the turned edge of the access panel: loop for a padlock and the captive thumbscrew."""
    y = D - 0.2
    loop = [(q, y + r * math.sin(t), 256 + r * 1.35 * math.cos(t)) for q, r, t in ((74.0, 5.0, math.pi * i / 10) for i in range(11))]
    loop = [(a, b - 0.4 if i in (0, 10) else b, c) for i, (a, b, c) in enumerate(loop)]
    out = [geo.tube("loop", loop, 1.1, m["silver"], 6, 2)]
    c = ports.circle
    st = [(c(5.9, 24), y - 0.2), (c(5.9, 24), y + 5.2), (c(5.2, 24), y + 6.0), (c(3.4, 24), y + 6.0), (c(3.2, 24), y + 5.2)]
    out.append(ports.turned("thumb", st, m["steel"], 76, 188.8, False, True))
    out.append(geo.decal("d_cross", 4.4, 4.4, (76, y + 5.26, 188.8), BACKWARD, UP, m["decal"], arts["cross"][0]))
    return out


def rear(m, arts):
    return [wall(m), *beads(m), *screws(m, arts), *supply(m), *port_field(m, arts), *slots(m)]


__all__ = ["IEC", "MOUSE", "USB", "VGA", "Y", "cbm", "lock", "rear"]
