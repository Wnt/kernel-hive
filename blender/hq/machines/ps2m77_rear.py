"""Rear of the IBM PS/2 Model 77: plastic cover, fan, mains inlet, card slots and the planar's ports.

`u` runs from the left edge as seen from behind, `v` down from the top, both in mm; the unit's x is
220 - u and its z is 165 - v. Every part looks towards +y. The sizes were taken from a rectified photo of a
Model 57 and then checked on a Model 77 through a solved camera: see ps2m77.sources.md.
"""

import math

import geo
import ports

from machines.ps2m77_unit import D, FOOT, W

FACE = D - 1.2  # outer face of the plastic cover
WALL = 2.5
STEEL = FACE - 8.5  # outer face of the steel frame behind it
PLATE = FACE - 20.0  # outer face of the card brackets, deeper than the frame
RIGHT, UP = (-1, 0, 0), (0, 0, 1)
FAN = (73.6, 66.8)
PITCH = 20.4
SLOTS = (106.3, 85.9, 65.5, 45.1, 24.7)  # v of slots 1 to 5
WIN = (313.0, 407.0, 14.0, 114.5)
NOTCH = (150.0, 417.0, 127.5)
PORT_V = 135.7
PLUGS = {"scsi": 184.8, "serial_b": 270.0, "serial_a": 306.0, "parallel": 354.5, "keyboard": 393.0, "mouse": 411.0}
VIDEO_U = 381.0


def X(u):
    return W / 2 - u


def Z(v):
    return 165.0 - v


def rect(u0, u1, v0, v1, r=0.8, seg=2, g=0.0):
    return geo.rrect(u1 - u0 + 2 * g, v1 - v0 + 2 * g, max(r + g, 0.1), seg, X((u0 + u1) / 2), Z((v0 + v1) / 2))


def octagon(g=0.0, r=3.0):
    """Outline of the fan opening, g mm larger."""
    u0, u1, v0, v1, c = 30 - g, 118 + g, 25 - g, 112 + g, 21 + g * 0.6
    p = [(u0 + c, v0), (u1 - c, v0), (u1, v0 + c), (u1, v1 - c), (u1 - c, v1), (u0 + c, v1), (u0, v1 - c), (u0, v0 + c)]
    return ports.rounded([(X(u), Z(v)) for u, v in p], r, 2)


def through(pts, a=FACE - 9, b=FACE + 9):
    return geo.prism("s", pts, "y", a, b, None)


def mark(m, arts, name, u, v, w, h, y=FACE + 0.07, turn=0.0):
    t = math.radians(turn)
    r, up = (-math.cos(t), 0, math.sin(t)), (math.sin(t), 0, math.cos(t))
    return geo.decal("d_" + name, w, h, (X(u), y, Z(v)), r, up, m["decal"], arts[name][0])


def well(name, opening, inner, mat, depth, floor=None):
    """Wall of an opening behind the cover, open at the back, or with a floor and the window in it. Both outlines
    are functions of a margin in mm, so that the wall can be given a thickness."""
    ob = geo.prism(name, opening(1.3), "y", FACE - depth - (1.5 if floor else 0), FACE - WALL + 0.4, mat)
    pocket = [geo.xz(opening(0.0), FACE + 9), geo.xz(opening(0.0), FACE - WALL), geo.xz(inner(0.0), FACE - depth)]
    if not floor:
        pocket.append(geo.xz(inner(0.0), FACE - depth - 5))
    geo.cut(ob, [geo.loft("s", pocket, None)], mat)
    if floor:
        geo.cut(ob, [through(floor, FACE - 20, FACE + 9)], mat)
    return ob


def cover(m, arts):
    """The plastic rear cover with everything moulded into it."""
    k = m["cream"]
    u0, u1, v0, v1 = 4.5, 435.0, 1.5, 151.0
    a, b, c = NOTCH
    p = [(u0, v0), (u1, v0), (u1, v1), (b, v1), (b, c), (a, c), (a, v1), (u0, v1)]
    ob = geo.prism("rearcover", ports.rounded([(X(u), Z(v)) for u, v in p], 0.9, 1), "y", FACE - WALL, FACE, k)
    geo.bevel(ob, 0.5, 1)
    window = rect(*WIN, 1.6, 3)
    inlet, switch = rect(34.5, 64, 119.5, 142.5, 1.2), rect(86, 116, 120.5, 143, 1.2)
    geo.cut(ob, [through(q) for q in (octagon(), window, inlet, switch)], k)
    geo.cut(ob, [geo.cylinder("s", 7.5, FACE - 9, FACE + 9, "y", None, (X(u), Z(14)), 28) for u in (142, 260)], k)
    geo.cut(ob, [through(rect(13, 38, 11, 30, 9.4, 8), FACE - 0.7, FACE + 2)], k)
    out = [ob, well("fanwall", octagon, lambda g: octagon(g - 0.6), k, 5.0)]
    w = WIN
    out.append(well("slotwall", lambda g: rect(*w, 1.6, 3, g), lambda g: rect(w[0] + 0.6, w[1] - 0.6, w[2] + 0.6, w[3] - 1.5, 1.2, 3, g), k, 11))
    # the two pockets have a floor with a window
    out.append(well("inletwell", lambda g: rect(34.5, 64, 119.5, 142.5, 1.2, 2, g), lambda g: rect(34.9, 63.6, 119.9, 141.8, 0.8, 2, g), k, 5.8, rect(35.4, 63.1, 120.4, 141.2, 0.6)))
    out.append(well("switchwell", lambda g: rect(86, 116, 120.5, 143, 1.2, 2, g), lambda g: rect(86.8, 115.5, 121, 142.4, 0.8, 2, g), k, 3.6, rect(98.5, 111.5, 128.6, 139.4, 0.4)))
    # the switch's floor is a part that can be broken out: slits along its foot and its outer side
    for u, wd in ((93.2, 11.6), (107.8, 14.0)):
        out.append(geo.box("slit", (wd, 0.2, 0.8), (X(u), FACE - 3.55, Z(142.2)), m["void"], 0))
    for v, h in ((131.4, 9.6), (141.4, 8.0)):
        out.append(geo.box("slit", (0.8, 0.2, h), (X(115.0), FACE - 3.55, Z(v)), m["void"], 0))
    for u in (142, 260):  # sleeves of the cover screws
        c0 = ports.circle(7.5, 28, X(u), Z(14))
        out.append(geo.loft("sleeve", [geo.xz(c0, FACE - 0.3), geo.xz(c0, FACE - 8.4)], k, False, False))
    # inward lip round the notch of the ports
    for x0, x1, z0, z1 in ((X(b), X(a), Z(c), Z(c) + 1.6), (X(a), X(a) + 1.6, Z(v1), Z(c)), (X(b) - 1.6, X(b), Z(v1), Z(c))):
        out.append(geo.box("notchlip", (x1 - x0, 5.6, z1 - z0), ((x0 + x1) / 2, FACE - WALL - 2.7, z0), k, 0))
    return out + marks(m, arts)


def marks(m, arts):
    out = [mark(m, arts, "i_emblem", 25.4, 20.6, 19.5, 6.2, FACE - 0.62, 37)]
    for name, u, w, h in (("i_scsi", 182, 7.4, 7.2), ("i_serial", 270, 9.6, 7), ("i_serial", 305.5, 9.6, 7), ("i_printer", 354, 7.6, 7.5),
                          ("i_keyboard", 393, 11.2, 7), ("i_mouse", 409.8, 4.5, 7.9)):  # fmt: skip
        out.append(mark(m, arts, name, u, 121.8, w, h))
    out.append(mark(m, arts, "i_display", 426.2, 108.5, 11, 7.8))  # beside the 1: slot 1 has the display adapter
    out.append(mark(m, arts, "i_mains", 48, 116.4, 8, 5))
    for n, v in zip("12345", (108.5, 85, 65, 45, 25.5), strict=True):
        out.append(mark(m, arts, "n" + n, 418, v, 6, 8))
    for u, v, s in ((145, 60, 15.5), (146, 91, 15.5), (415, 12, 12.4), (415, 97, 12.4)):
        out.append(mark(m, arts, "ko14", u, v, s, s))
    for v in (68, 86):
        out.append(mark(m, arts, "ko9", 14.5, v, 10, 10))
    return out


def knurled(name, x, z, prof, mat, n=36, tip=True):
    """Turned part with a ribbed grip: (radius, y, depth of the ribs)."""
    def ring(r, y, rib=0.0):
        rs = [(r - rib * (i % 2), 2 * math.pi * i / n) for i in range(n)]
        return [geo.Vector((x + q * math.cos(t), y, z + q * math.sin(t))) for q, t in rs]

    ob = geo.loft(name, [ring(*p) for p in prof], mat, False, tip)
    geo.shade(ob, math.radians(30))
    return ob


def slotted(m, ob, x, z, y, turn, w, depth):
    s = geo.box("s", (30, 2 * depth, w), (x, y, z - w / 2), None, 0)
    geo.cut(ob, [geo.move(s, (0, 0, 0), (0, turn, 0), (x, 0, z))], m["void"])
    return ob


def thumbscrews(m):
    """The two black screws that hold the cover: knurled collar, then a smooth slotted head."""
    out = []
    for u, turn in ((142, 28), (260, 8)):
        x, z = X(u), Z(14)
        prof = [(4.4, FACE - 8), (4.4, FACE + 0.6), (7.2, FACE + 1, 0.5), (6.9, FACE + 5.6, 0.5), (6.2, FACE + 6), (6.0, FACE + 11), (5.4, FACE + 11.7)]
        ob = knurled("thumb", x, z, prof, m["screwblack"])
        out.append(slotted(m, ob, x, z, FACE + 12, turn, 1.8, 4.2))
    return out


# --- on the steel frame -------------------------------------------------------------------------


def frame(m, arts):
    """Steel rear wall of the frame with its openings, and all that shows through the plastic cover."""
    ob = geo.prism("rearframe", geo.rrect(W - 8, 142, 2, 1, 0, 19 + 71), "y", STEEL - 1, STEEL, m["steelgrey"])
    geo.cut(ob, [through(octagon(1.5), STEEL - 9, STEEL + 9)], m["steelgrey"])
    geo.cut(ob, [through(rect(WIN[0] - 2, WIN[1] + 3, WIN[2] - 1, WIN[3] + 1, 0.5, 1), STEEL - 9, STEEL + 9)], m["steelgrey"])
    geo.cut(ob, [through(rect(35.8, 65, 118.6, 139, 0.5, 1), STEEL - 9, STEEL + 9)], m["steelgrey"])
    out = [ob, *fan(m), *inlet(m), *slots(m, arts), *planar(m, arts), *ledge(m)]
    # voltage selector: a red slider in its dark slot
    out.append(geo.box("vswitch", (17, 1, 14), (X(105), FACE - 6.6, Z(140.5)), m["dark"], 0))
    out.append(geo.box("vslider", (10.6, 1.4, 7.4), (X(105.6), FACE - 6.2, Z(136.4)), m["red"], 0.3, 1))
    out.append(mark(m, arts, "volt", 106.6, 132.6, 6.2, 2.4, FACE - 5.45, -90))
    # the dark gap between the wrap of the sheet cover and the plastic cover
    for x, z, w, h in ((-W / 2 + 3.6, 14, 4.4, 148), (W / 2 - 3.6, 14, 4.4, 148), (0, 161.8, W - 6, 4)):
        out.append(geo.box("rim", (w, 1, h), (x, FACE - 6.8, z), m["gap"], 0))
    return out


def fan(m):
    """Bright wire guard with six rings, the fan's seven blades and hub in the dark behind it."""
    cx, cz = X(FAN[0]), Z(FAN[1])
    y, blk = STEEL + 1.6, m["fan"]
    out = []

    def torus(r, n, k=4, rad=0.75):
        loops = [[geo.Vector((cx + (r + rad * math.cos(2 * math.pi * j / k)) * math.cos(t), y + rad * math.sin(2 * math.pi * j / k),
                              cz + (r + rad * math.cos(2 * math.pi * j / k)) * math.sin(t))) for j in range(k)]
                 for t in (2 * math.pi * i / n for i in range(n))]  # fmt: skip
        ob = geo.loft("guard", loops, m["steel"], False, False, True)
        geo.shade(ob, math.radians(80))
        return ob

    out += [torus(7.4 + 6.73 * i, 24 + 6 * i) for i in range(6)]
    for s in (-1, 1):  # two bent wires: from the upper to the lower corner of one side, past the hub
        pts = [(32, 32), (8.4, 7.8), (3.4, 0), (8.4, -7.8), (32, -32)]
        out.append(geo.tube("guard", [(cx + s * a, y - 1.3, cz + b) for a, b in pts], 0.85, m["steel"], 6, 4))
    y0 = STEEL - 24
    out.append(geo.loft("duct", [geo.xz(ports.circle(45.5, 40, cx, cz), q) for q in (STEEL - 0.5, y0)], blk, False, True))
    plate = geo.prism("fanplate", octagon(3), "y", STEEL - 2, STEEL - 0.8, blk)
    geo.cut(plate, [geo.cylinder("s", 45.4, STEEL - 9, STEEL + 9, "y", None, (cx, cz), 40)], blk)
    out.append(plate)
    out.append(geo.cylinder("hub", 17, y0 + 1, STEEL - 5, "y", blk, (cx, cz), 24, 1.2))
    for i in range(7):
        t = 2 * math.pi * i / 7
        pts = []
        for r, w in ((15, 0.34), (28, 0.36), (43, 0.34)):
            a = [t + f * w + (r - 15) * 0.012 for f in (-1, 1)]
            pts.append([(cx + r * math.cos(q), STEEL - 14 + f * 7, cz + r * math.sin(q)) for f, q in zip((-1, 1), a, strict=True)])
        lps = [[geo.Vector(a), geo.Vector(b), geo.Vector((b[0], b[1] + 1, b[2])), geo.Vector((a[0], a[1] + 1, a[2]))] for a, b in pts]
        out.append(geo.loft("blade", lps, blk))
    return out


def guard_far(mat):
    """Far bake only: the rings of the guard as flat bands, wide enough for its texture."""
    c, out = (X(FAN[0]), Z(FAN[1])), []
    for i in range(6):
        r = 7.4 + 6.73 * i
        out.append(geo.loft("ring", [geo.xz(ports.circle(r + d, 40, *c), STEEL + 3.4) for d in (1.25, -1.25)], mat, False, False))
    return out


MAINS = (50.4, 128.8)


def inlet(m):
    """IEC C14 behind its window: the housing's face with the well and three pins."""
    x, z, y = X(MAINS[0]), Z(MAINS[1]), FACE - 7.6
    body = geo.box("inlet", (32, 18, 28), (x, y - 9, z - 15), m["dark"], 0.6, 1)
    geo.cut(body, [geo.prism("s", ports.at(ports.iec_outline(24.2, 16.4, 4.6), x, z), "y", y - 15, y + 5, None)], m["void"])
    return [body, *ports.blades(m, x, z, y)]


def slots(m, arts):
    """Bars of the frame, steel blanks with their knurled screws, and the XGA-2 adapter's plate in slot 1."""
    out = []
    u0, u1 = WIN[0] - 2, WIN[1] + 3
    x0, x1 = X(u1), X(u0)
    y = PLATE
    for i in range(6):
        z = Z(SLOTS[0] + PITCH / 2 - PITCH * i)
        prof = [(y - 1, z - 2.6), (y + 4.6, z - 2.6), (y + 5.2, z - 2.0), (y + 5.2, z + 2.0), (y + 4.6, z + 2.6), (y - 1, z + 2.6)]
        out.append(geo.prism("slotbar", prof, "x", x0, x1, m["stainless"], 0))
    out.append(geo.box("slotpost", (15.5, 4.2, 103), (x1 - 7.7, y + 2.2, Z(116)), m["stainless"], 0))
    for s, x in ((-1, x0), (1, x1)):  # the frame is folded inwards round the slots
        out.append(geo.box("fold", (1, STEEL - y + 1, 102.5), (x + s * 0.5, (y - 1 + STEEL) / 2, Z(115.5)), m["stainless"], 0))
    for v in (WIN[2] - 1, WIN[3] + 1):
        out.append(geo.box("fold", (x1 - x0, STEEL - y + 1, 1), ((x0 + x1) / 2, (y - 1 + STEEL) / 2, Z(v) - 0.5), m["stainless"], 0))
    for i, v in enumerate(SLOTS):
        z = Z(v)
        out.append(geo.box("bracket", (x1 - x0 - 12, 0.9, 16.4), ((x0 + x1 - 12) / 2, y - 0.8, z - 8.2), m["bright"], 0))
        x = X(322.5)
        out.append(geo.box("clip", (11, 1.2, 9.6), (x - 1.6, y + 4.8, z - 4.8), m["steel"], 0.3, 1))
        out.append(knurled("slotgrip", x, z, [(3.9, y + 5), (3.9, y + 11.4, 0.0), (3.6, y + 11.5)], m["steel"], 18, False))
        head = geo.cylinder("slotscrew", 4.1, y + 11.4, y + 14, "y", m["screwblack"], (x, z), 14)
        out.append(slotted(m, head, x, z, y + 14, 35 - 24 * i, 1.1, 1.3))
    return out + ports.dsub(m, arts, 9, X(VIDEO_U), Z(SLOTS[0]), y + 0.1, "hd15")


def video_at():
    return X(VIDEO_U), PLATE + 0.1, Z(SLOTS[0])


def port_at(name):
    return X(PLUGS[name]), STEEL, Z(PORT_V)


def planar(m, arts):
    """Ports of the planar in the notch. No video connector: the 77 has it on a card."""
    y, z = STEEL, Z(PORT_V)
    x0, x1 = X(NOTCH[1] + 6), X(NOTCH[0] - 6)
    out = [geo.box("portplate", (x1 - x0, 0.8, 24), ((x0 + x1) / 2, y - 0.15, Z(146)), m["bright"], 0)]
    out.append(geo.box("portlip", (x1 - x0, 3.4, 1), ((x0 + x1) / 2, y + 1.7, Z(143.6)), m["bright"], 0))
    x = X(PLUGS["scsi"])
    out.append(ports.dshell(m, 42.0, 7.0, x, z, y))
    out.append(ports.plate("dface", ports.dshape(42.1, 7.1), x, z, y + 4.6, m["print"], arts["scsi"][0], (42.4, 7.4)))
    out += [ports.standoff(m, x + s * 27.8, z, y, 8) for s in (-1, 1)]
    for n in ("serial_b", "serial_a"):
        out += ports.dsub(m, arts, 9, X(PLUGS[n]), z, y, male=True)
    out += ports.dsub(m, arts, 25, X(PLUGS["parallel"]), z, y, "db25")
    for n, s in (("keyboard", 1), ("mouse", -1)):
        x = X(PLUGS[n])
        arc = [(6.0 * math.cos(t), 6.0 * math.sin(t)) for t in (math.radians(65 + 230 * i / 14) for i in range(15))]
        pts = [(s * a, b) for a, b in arc]  # round towards the other port, a tab on the far side
        pts += [(s * 7.6, -3.4), (s * 7.6, 3.4)]
        out.append(geo.prism("dinflange", [(x + a, z + b) for a, b in pts], "y", y, y + 1.6, m["dark"], 0.3, 1))
        ring = [(ports.circle(4.9, 20), y + 1.55), (ports.circle(4.9, 20), y + 2.3), (ports.circle(4.55, 20), y + 2.3), (ports.circle(4.55, 20), y + 1.55)]
        out.append(ports.turned("dinring", ring, m["steel"], x, z))
        out.append(ports.plate("dinface", ports.circle(4.55, 20), x, z, y + 1.75, m["print"], arts["minidin"][0], (9.6, 9.6)))
    return out


def ledge(m):
    """Rear edge of the base: it slopes out under the ports and ends in a rounded lip."""
    k = m["cream"]
    prof = [(D - 14, Z(144)), (D - 11.5, Z(144)), (D - 9, Z(147)), (D - 4, Z(151.6)), (D - 1.4, Z(152)), (D, Z(153.4)), (D, FOOT + 1), (D - 1, FOOT), (D - 14, FOOT)]
    out = [geo.prism("ledge", prof, "x", -W / 2 + 1.2, W / 2 - 1.2, k, 0)]
    out += [geo.box("upturn", (3.0, 2.4, 14), (s * (W / 2 - 2.5), D - 1.2, FOOT + 1), k, 0.7, 1) for s in (-1, 1)]
    return out
