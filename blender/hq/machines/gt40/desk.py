"""LK40 keyboard and the cables of the GT40 set.

The keyboard is built with x from its middle, y from its front edge (0) to the rear (168.3), z from the desk.
"""

import math

import geo
import keyboard as kb
from apple import coil, helix
from machines.gt40 import art as gt40_art, cpu as gt40_cpu, display as gt40_display
from machines.gt40.display import corners
from parts import mark

W, D, H = 422.3, 168.3, 76.2
FOOT, SKIN = 6.0, 3.4  # rubber feet; the light U-shaped base
FRONT, BEND = 48.4, 100.0  # height of the front edge; where the slope ends
TILT = math.atan2(H - FRONT, BEND)
U = kb.U
Y_TOP = 105.6  # rear edge of the top row, in plan
EXIT = (-182.0, D, 20.0)
SWITCH = (171.0, 36.0)


def ztop(y):
    return min(H, FRONT + y * math.tan(TILT))


def lay(ob):
    """From the flat key plane (origin: rear edge of the top row) onto the slope."""
    return geo.move(ob, (0, Y_TOP, ztop(Y_TOP - 5.6) + 5.6 * math.tan(TILT)), (math.degrees(TILT), 0, 0))


def outline(grow):
    """Openings for the main keys (with the space bar) and for the cursor pad, flat, y up."""
    x0 = gt40_art.KX - W / 2
    u = [(x0 + a * U, x0 + (a + len(k)) * U) for a, k in gt40_art.ROWS]
    g = grow
    sx, sw, sh = gt40_art.SPACE
    s0, s1 = sx - W / 2, sx - W / 2 + sw
    main = [(u[0][0] - g, g)]
    for r in range(1, 4):
        for x in (u[r - 1][0], u[r][0]):
            main.append((x - g, -r * U + (g if u[r][0] < u[r - 1][0] else -g)))
    b = -4 * U - g
    main += [(u[3][0] - g, b), (s0 - g, b), (s0 - g, b - sh - 0.8), (s1 + g, b - sh - 0.8), (s1 + g, b), (u[3][1] + g, b)]
    for r in range(3, 0, -1):
        for x in (u[r][1], u[r - 1][1]):
            main.append((x + g, -r * U + (g if u[r][1] > u[r - 1][1] else -g)))
    main.append((u[0][1] + g, g))
    p = gt40_art.PX - W / 2
    pad = [(p - g, g), (p - g, -4 * U - g), (p + 2 * U + g, -4 * U - g), (p + 2 * U + g, g)]
    return main, pad


def keyboard(m, arts):
    prof = [(1.0, FOOT + SKIN), (1.0, FRONT - 3.5), (1.9, FRONT - 1.0), (4.4, ztop(4.4)), (BEND, H - 0.2), (D - 3, H), (D - 0.6, H - 2.4), (D - 0.6, FOOT + SKIN)]
    inner = [(2.6, FOOT + SKIN), (2.6, FRONT - 3.9), (5.2, ztop(4.4) - 1.2), (BEND, H - 1.8), (D - 2.2, H - 1.8), (D - 2.2, FOOT + SKIN)]
    ring = [*prof, *reversed(inner)]
    lid = geo.prism("lid", ring, "x", -W / 2 + SKIN + 0.4, W / 2 - SKIN - 0.4, m["kgrey"])
    for hole in outline(0.7):
        geo.cut(lid, [lay(geo.prism("s", hole, "z", -9, 9, None))], m["kgrey"])
    for s in (-1, 1):  # its lower corners follow the bend of the base
        q, r = s * (W / 2 - SKIN), 21.6
        arc = [(q - s * r + s * r * math.sin(t), FOOT + SKIN + r - r * math.cos(t)) for t in (math.pi / 2 * i / 8 for i in range(9))]
        geo.cut(lid, [geo.prism("s", [*arc, (q + s * 9, FOOT + SKIN + r), (q + s * 9, 5), (q - s * r, 5)], "y", -9, D + 9, None)])
    # the switch and the cord stay on the base when the lid is lifted (photo of the open keyboard): its rear wall is cut
    # out from below round both
    for x, w, z in ((SWITCH[0], 15.0, SWITCH[1] + 11), (EXIT[0], 9.0, EXIT[2] + 4.5)):
        geo.cut(lid, [geo.box("s", (w, 9, z - 5), (x, D - 1, 5), None, 0)], m["kgrey"])
    lid.name = "lid"
    # the front face, a panel of its own under the edge of the lid; as charcoal as the lid in the colour photos
    q, r = W / 2 - SKIN - 0.5, 21.2
    front = corners([(-q, FOOT + SKIN + 0.1, r), (q, FOOT + SKIN + 0.1, r), (q, FRONT - 1.6, 0), (-q, FRONT - 1.6, 0)], 8)
    lid = [lid, geo.prism("lidfront", front, "y", 0.5, 1.2, m["kgrey"])]
    well = [(5, FOOT + 19), (5, FRONT - 14), (BEND, H - 14), (D - 8, H - 14), (D - 8, FOOT + 19)]
    out = [*lid, geo.prism("fill_well", well, "x", -W / 2 + 8, W / 2 - 8, m["gap"])]
    # base: one sheet bent to a U, its flanks cut to the profile of the lid
    big = corners([(-W / 2, FOOT, 25), (W / 2, FOOT, 25), (W / 2, 90, 0), (-W / 2, 90, 0)], 8)
    small = corners([(-W / 2 + SKIN, FOOT + SKIN, 21.6), (W / 2 - SKIN, FOOT + SKIN, 21.6), (W / 2 - SKIN, 90, 0), (-W / 2 + SKIN, 90, 0)], 8)
    n = len(big)
    path = [*big[: n - 2], big[n - 2], big[n - 1]]
    order = [path[-1], *path[:-1]]  # from the upper left corner round the bottom to the upper right
    sm = [small[-1], *small[:-1]]
    base = geo.prism("kbase", [*order, *reversed(sm)], "y", 0, D, m["case"])
    off = [(-5, FRONT + 0.6), (0, FRONT + 0.6), (BEND, H + 0.4), (D + 5, H + 0.4), (D + 5, 120), (-5, 120)]
    geo.cut(base, [geo.prism("s", off, "x", -W, W, None)])
    geo.bevel(base, 0.5, 1, 40)
    out.append(base)
    for x in (-1, 1):
        for y in (25.4, D - 25.4):
            r = [geo.xy(geo.rrect(2 * q, 2 * q, q * 0.99, 2, x * (W / 2 - 25.4), y), z) for q, z in ((9.5, FOOT + 0.2), (9.2, 4.2), (7.0, 1.8), (3.6, 0.2))]
            out.append(geo.loft("kfoot", r, m["dark"]))
    ks = gt40_art.keys()
    kb.assign(ks, arts["keys"])
    shape = {i: (0.0, 0) for i in range(4)} | {4: (-0.8, 0)}
    cap = kb.caps("caps", ks, {"a": m["key"]}, arts["keys"]["white"], gt40_art.TOPCUT, 13.5, 0.6, shape, 1.6, True, 2, skirt=False, plain=True)
    out.append(lay(geo.move(cap, (0, 0, -3.5))))
    # rear: black rocker for on and off, in an opening of the lid; cord grip
    x, z = SWITCH
    rock = [(D - 5, z - 9.5), (D + 1.0, z - 9.5), (D + 1.6, z - 9), (D + 0.9, z), (D + 4.6, z + 9), (D + 4.2, z + 9.5), (D - 5, z + 9.5)]
    out += [geo.box("rockgap", (17, 0.5, z + 11 - FOOT - SKIN), (x, D - 1.6, FOOT + SKIN), m["void"], 0),
            geo.prism("rocker", rock, "x", x - 6, x + 6, m["dark"]),
            mark(m, arts, "on", 2.4, (x, D + 3.15, z + 4.8), (-1, 0, 0), (0, 0.38, 0.925)),
            geo.box("kgrip", (8.6, 1.6, EXIT[2] - FOOT - SKIN), (EXIT[0], D - 1.2, FOOT + SKIN), m["dark"], 0),
            geo.cylinder("kgrip", 7.0, D - 1, D + 5, "y", m["dark"], (EXIT[0], EXIT[2]), 16, 1.2)]  # fmt: skip
    return out


KPOS, KTURN = (432.0, -211.0, 0.0), -38.0


def kpoint(x, y, z):
    c, s = math.cos(math.radians(KTURN)), math.sin(math.radians(KTURN))
    return (KPOS[0] + x * c - y * s, KPOS[1] + x * s + y * c, KPOS[2] + z)


# --- cables ---------------------------------------------------------------------------------------------------


def pen_cord(m):
    """Black cord of the pen: over from the top of its sleeve, coiled down beside the control panel in one loop that rests on
    the lower wall of the mask, then straight up into the plug."""
    d = gt40_display
    px, py, pz = d.PEN_END
    jx, jy, jz = d.JACK_AT
    steps = [(3.4, jy - 4), (4.7, jy - 5), (4.7, jy - 14)]  # smooth collar
    for i in range(4):  # ribbed sleeve
        y = jy - 14.6 - i * 3.0
        steps += [(4.9 - 0.2 * i, y), (4.9 - 0.2 * i, y - 1.8), (3.9 - 0.2 * i, y - 2.0), (3.9 - 0.2 * i, y - 2.9)]
    steps += [(2.8, jy - 26.8), (1.7, jy - 27.4)]
    plug = d.turned("pplug", steps, (jx, jz), m["sleeve"], n=12)
    r = 1.8
    x = d.PX + 65.5
    top = [(px, py, pz - 3), (px, py, pz + 6), (px + 1.5, py - 4, pz + 15), (px + 8, py - 9, pz + 18), (x - 1, py - 10, pz + 8), (x + 2, py - 7, pz - 6), (x, py - 2, pz - 14)]
    coiled = [(x, py - 2, pz - 14), (x + 0.5, py - 1, 340), (x + 0.5, py - 1, 280), (x, py - 3, 226), (x - 3, 49, 201), (x - 12, 35, 188), (x - 25, 25, 182.5),
              (x - 38, 27, 184), (x - 46, 36, 190), (x - 50, 45, 198)]  # fmt: skip
    ring = helix(coiled, 4.0, 61, 9)
    top[-1:] = [tuple(ring[0]), tuple(ring[2])]  # the straight ends run into the first and the last turn
    ex, ey, ez = ring[-1]
    end = [tuple(ring[-3]), (ex, ey, ez), (ex, ey - 1, ez + 7), (jx + 3, jy - 42, jz - 18), (jx + 1.5, jy - 37, jz - 7), (jx, jy - 31, jz - 1), (jx, jy - 25, jz)]
    return [plug, geo.tube("pcord", top, r, m["cord"], 6, 4), geo.tube("pcoil", ring, r, m["cord"], 6, 1), geo.tube("pcord", end, r, m["cord"], 6, 4)]


def backs(m, arts):
    """Everything behind the machine; order and course from the rear photo."""
    d, c = gt40_display, gt40_cpu
    ry, by = d.RY, c.BODY[1]
    out = []

    def hood(u, v, w, y=None):
        x, z = d.U(u), d.V(v)
        return geo.box("hood", (w, 12, 9.6), (x, ry + 16, z - 4.8), m["hood"], 2.8, 2), (x, ry + 22, z)

    # keyboard cord: plug, straight tail, coil down over the fan cap, then along the desk
    h, (x, y, z) = hood(*d.KBD, 24)
    out.append(h)
    out.append(geo.tube("kcord", [(x, y, z), (x - 1, y + 13, z - 8), (x - 6, y + 17, z - 26), (x - 8, y + 24, z - 48)], 3.0, m["cord"], 6, 4))
    k = kpoint(EXIT[0], EXIT[1] + 4, EXIT[2])
    k2 = kpoint(EXIT[0] - 2, EXIT[1] + 26, 14)
    hang = [(x - 8, y + 24, z - 48), (x - 6, 546, 300), (x - 9, 545, 200), (x - 13, 545, 145), (x - 15, 552, 80), (x + 2, 574, 30), (x + 36, 590, 13)]
    lie = [(x + 36, 590, 13), (x + 90, 590, 12), (215, 560, 12), (285, 440, 12), (322, 270, 12), (350, 150, 12), k2]
    out.append(coil("kcoil", hang, 8.6, 3.0, 14, m["cord"], 5, 10))
    out.append(coil("kcoil", lie, 8.8, 3.0, 40, m["cord"], 5, 8))
    out.append(geo.tube("kcord", [k2, (0.5 * (k[0] + k2[0]), 0.5 * (k[1] + k2[1]), 18), k], 3.0, m["cord"], 6, 4))
    # scope cable: grey, from INPUT down into the card cage; a branch to the power control box
    h, (x, y, z) = hood(*d.INP, 36)
    out.append(h)
    sx, sz = c.rx(c.SLOT[0]), c.rz(c.SLOT[1])
    out.append(geo.tube("scope", [(x + 24, y + 29, z - 24), (x + 29, y + 31, z - 36), (x + 40, y + 34, z - 60), (x + 58, y + 38, z - 120), (x + 60, 575, 190),
                                  (x + 58, 575, 140), (x + 44, 552, 96), (x + 12, 520, 58), (sx + 50, 508, 40), (sx + 12, 494, 46), (sx - 5, 474, 61), (sx - 9, 456, 75),
                                  (sx - 9, by + 6, sz - 1.5), (sx - 9, by - 5, sz - 1.5)], 5.6, m["wire"], 8, 4))  # fmt: skip
    out.append(geo.tube("braid", [(x + 6, y + 1, z - 2), (x + 20, y + 26, z - 18), (x + 29, y + 31, z - 36)], 6.1, m["cord"], 10, 4))
    for q in ((x + 40, y + 34, z - 60), (x + 60, 575, 190), (sx + 50, 508, 40)):
        out.append(geo.box("tie", (15, 14, 2.6), (q[0], q[1], q[2] - 1.3), m["tag"], 0.8, 1))
    bx, bt, bw, bh, bd = d.BOX
    mx = bx - bw / 2 - 12
    out.append(geo.tube("branch", [(x + 42, y + 34, z - 62), (x + 14, y + 36, z - 110), (x + 8, y + 34, z - 150), (x + 26, y + 32, z - 186), (x + 60, y + 24, z - 168),
                                   (mx - 14, ry + 34, bt - 64), (mx, ry + 31, bt - 46)], 1.7, m["wire"], 6, 5))  # fmt: skip
    # control box to the lower outlet: twin lead and round plug
    lx, lz = d.U(d.LOWSOCK[0]), d.V(d.LOWSOCK[1])
    out.append(geo.cylinder("rplug", 17.4, ry + 5, ry + 20, "y", m["cord"], (lx, lz), 18, 2.0))
    out.append(geo.tube("twin", [(lx, ry + 18, lz - 6), (lx, ry + 27, lz - 20), (lx - 3, ry + 26, lz - 48), (lx + 4, ry + 28, lz - 62), (lx + 24, ry + 30, lz - 58),
                                 (bx - bw / 2 - 4, ry + 30, bt - 74), (bx - bw / 2 + 6, ry + 30, bt - 70)], 3.4, m["cord"], 8, 4))  # fmt: skip
    # processor cord: grey, laid in the recess in four turns, the first in front and shallow, the last far out; up to the control box
    gx, gz = c.rx(c.CORD[0]), c.rz(c.CORD[1])
    turn = [(gx, by + 8, gz), (gx + 3, by + 30, gz - 6)]
    shape = ((131, 58, 31), (137, 57, 48), (131, 61, 57), (147, 62, 60))  # of each turn: middle, half its width, how far below z 70
    for i in range(1, 47):
        t = (i - 2.7) / 12.86  # turns, counted from one lowest point to the next
        n = max(0, min(2, int(t)))
        f = max(0.0, min(1.0, t - n))
        ox, r, low = (p + (q - p) * f for p, q in zip(shape[n], shape[n + 1], strict=True))
        a = math.radians(195 + i * 28)
        turn.append((ox + r * math.cos(a), by + 45 - 34 * i / 46, 70 + (low if math.sin(a) < 0 else 42) * math.sin(a)))
    turn += [(122, 480, 121), (98, 512, 122), (81, 538, 130), (74, 546, 146)]
    out.append(geo.tube("pwr", turn, 4.4, m["wire"], 7, 2))
    # inside the display cover it is black: along the floor and in a wide bend round the box. Where grey meets black is not seen
    out.append(geo.tube("pwr2", [(74, 546, 143), (75, 546, 154), (88, 544, 161.8), (130, 543, 161.8), (176, 541, 162.4), (203, 534, 172), (217, 526, 194), (221, 518, 220), (218, 513, 243), (207, 511, 256)],
                        4.4, m["cord"], 7, 3))  # fmt: skip
    # mains cord: flat black, to the plug on the desk
    tail = [(bx - 20, ry + 31, bt - bh - 8), (bx - 24, 533, 172), (bx - 50, 531, 162), (72, 534, 161.4), (50, 543, 158), (45, 546, 140), (37, 548, 100), (30, 556, 50), (24, 578, 12), (16, 620, 4.2),
            (-20, 660, 4.0), (-90, 672, 4.0), (-128, 668, 9), (-140, 667, 11)]  # fmt: skip
    out.append(geo.tube("mains", tail, 3.8, m["cord"], 8, 4))
    out.append(geo.box("mplug", (34, 30, 22), (-154, 667, 0.6), m["cord"], 6, 2))
    for y, zz in ((-6.4, 15), (6.4, 15)):
        out.append(geo.box("pin", (17, 1.6, 6.4), (-179, 667 + y, zz - 3.2), m["brass"], 0.3, 1))
    out.append(geo.cylinder("pin", 2.4, -188, -170, "x", m["brass"], (667, 6.2), 10, 0.6))
    # BC05-C-25 communications cable, ending in its 25-way connector
    out.append(geo.tube("bc05", [(sx + 10, by - 5, sz - 2.6), (sx + 10, by + 6, sz - 2.6), (sx + 13, 455, 73), (sx + 19, 464, 48), (sx + 17, 486, 22), (sx + 6, 530, 6), (sx - 10, 590, 4.2),
                                 (sx - 40, 640, 4.2), (sx - 66, 664, 7.5), (sx - 80, 672, 9)], 4.0, m["wire"], 8, 4))  # fmt: skip
    a = -28.0
    con = [geo.box("dhood", (40, 54, 15), (0, 0, 0.8), m["grey"], 2.0, 2), geo.box("dshell", (39.6, 8, 9), (0, 30, 3.8), m["steel"], 1.6, 1),
           geo.box("dflange", (53, 1.6, 12.5), (0, 27.6, 2.0), m["steel"], 0.6, 1), mark(m, arts, "dsub", 7.0, (0, 34.2, 8.3), (-1, 0, 0), (0, 0, 1))]  # fmt: skip
    for s in (-1, 1):
        con.append(geo.cylinder("dscrew", 1.6, 26, 33, "y", m["steel"], (s * 23.5, 8.3), 8))
    for p in con:
        geo.move(p, (sx - 104, 690, 0), (0, 0, 52))
    # thin serial harness from the bar connector to the card cage
    out.append(geo.tube("serial", [(c.rx(790) - 14, by + 10, c.rz(505) - 4), (c.rx(790) - 34, by + 24, 16), (c.rx(993), by + 34, 9), (sx + 42, by + 30, 16),
                                   (sx + 4, by + 24, 36), (sx - 21, by + 15, 62), (sx - 24, by + 8, sz - 4.5), (sx - 24, by - 4, sz - 4.5)], 1.9, m["wire"], 6, 4))  # fmt: skip
    return out + con


def far(m):
    c = m["case"]
    low = [(-W / 2 + a, FOOT + b) for a, b in ((0, 25), (7.3, 7.3), (25, 0))]
    low += [(-x, z) for x, z in reversed(low)]
    out = [geo.loft("f", [geo.xz([(-W / 2, h), *low, (W / 2, h)], y) for y, h in ((0, FRONT), (BEND, H), (D, H))], c)]
    x0 = gt40_art.KX - W / 2
    for r, (a, ks) in enumerate(gt40_art.ROWS):
        out.append(lay(geo.box("f", (len(ks) * U - 3, U - 4, 11), (x0 + (a + len(ks) / 2) * U, -(r + 0.5) * U, -1), c, 0)))
    out.append(lay(geo.box("f", (2 * U - 3, 4 * U - 4, 11), (gt40_art.PX - W / 2 + U, -2 * U, -1), c, 0)))
    sx, sw, sh = gt40_art.SPACE
    out.append(lay(geo.box("f", (sw - 3, sh - 3, 10), (sx - W / 2 + sw / 2, -4 * U - sh / 2, -1), c, 0)))
    return out
