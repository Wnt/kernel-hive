"""HP L1950g 19-inch monitor (2008), in its own frame: x 0 the middle, y 0 the front of the bezel, z 0 the desk, rear +Y.

Head 414 x 347 x 58 mm, screen opening 378 x 303, total height 378 to 508 (here 440), foot 301 x 293: MEASURED (HP's own
specification). Places on the back SCALED from HP's rear view of the family; the double-hinged stand SCALED by eye from video
frames of an L1950g. It does not come apart here. Sources: dc5800.sources.md.
"""

import math

import geo
import ports
import ultra_ports as up
from parts import mark, wide

from machines import dc5800_front as front
from machines.dc5800_live import tag

W, H, T = 414.0, 347.0, 58.0
TOPZ = 440.0
PANEL = (378.0, 303.0)
RASTER = (377.8, 302.8)  # all of the panel: the page fits each picture into it, with bars where the shapes differ
CZ = TOPZ - 18.0 - PANEL[1] / 2
LOW = TOPZ - H
RIM = 29.0  # depth of the flat rim of the back
CEIL = TOPZ - 266.0  # roof of the socket recess
A, B = (112.0, 97.0), (251.0, 18.0)  # (y, z) of the upper and the lower hinge
ARM = 112.0
POWER, VGA = 103.0, -103.0  # x of the two sockets in use
BACK, UP = (-1, 0, 0), (0, 0, 1)


def rr(w, h, r, x=0.0, z=0.0, seg=5):
    return geo.rrect(w, h, r, seg, x, z)


def head(m, arts):
    s, k, mid = m["bezel"], m["mon"], TOPZ - H / 2

    def lp(w, h, r, y, z=mid):
        return geo.xz(rr(w, h, r, 0, z, 7), y)

    pw, ph = PANEL
    face = [lp(W, H, 13, 9.0), lp(W, H, 13, 2.2), lp(W - 1.2, H - 1.2, 12.4, 0.7), lp(W - 4, H - 4, 11, 0.0), lp(pw + 6.4, ph + 6.4, 2.0, 0.1, CZ)]
    lip = [face[-1], lp(pw + 5.6, ph + 5.6, 1.6, 0.8, CZ), lp(pw, ph, 0.6, 3.4, CZ)]
    out = [geo.loft("bezel", face, s, False, False), front.outward(geo.loft("lip", lip, m["lip"], False, False), (0, -60, CZ))]
    # back shell: rim with its groove, slope, flat back
    a, b, c = 157.0, 56.0, 290.0
    zp = TOPZ - (b + c) / 2
    zr = TOPZ - 168
    shell = [lp(W - 2.4, H - 2.4, 12, 8.0), lp(W - 2.4, H - 2.4, 12, 9.4), lp(W - 1.0, H - 1.0, 12.6, 10.2), lp(W - 1.0, H - 1.0, 12.6, RIM - 2.4), lp(W - 5, H - 5, 11, RIM),
             lp(394, 314, 30, RIM, zr), lp(391.6, 311.6, 29, RIM - 1.4, zr), lp(389, 309, 28, RIM + 0.6, zr),
             lp(2 * a + 3, c - b + 3, 21, T - 2.6, zp), lp(2 * a - 3, c - b - 3, 18, T, zp)]  # fmt: skip
    body = geo.loft("shell", shell, k)
    geo.shade(body, math.radians(24))
    dark = m["void"]
    side = [geo.box("c", (27, 60, 188), (q * 171, 48, TOPZ - 268), None, 0) for q in (-1, 1)]
    top = [geo.box("c", (51, 60, 28), (q * 104.5, 56, TOPZ - 52), None, 0) for q in (-1, 1)]
    geo.cut(body, [*side, *top, geo.box("c", (246, 60, 48), (0, RIM + 1 + 30, TOPZ - 314), None, 0)], dark)
    geo.cut(body, [geo.box("c", (134, 60, 29), (0, 64, TOPZ - 53), None, 0)], k)
    out.append(body)

    def slope(d, x0=157.0, x1=197.0):
        """Depth of the sloping side at distance d from the middle."""
        return T - (T - RIM) * min(1, max(0, (d - x0) / (x1 - x0)))

    for q in (-1, 1):  # louvres: bars that follow the slope
        for i in range(34):
            z = TOPZ - 79.0 - 5.53 * i
            y0, y1 = slope(157.5) - 0.6, slope(184.5) - 0.6
            pts = [(q * 157.4, 22), (q * 184.6, 22), (q * 184.6, y1), (q * 157.4, y0)]
            out.append(front.bare(geo.prism("bar", pts, "z", z - 4.0, z - 1.0, k), 1, -1, 22))
        for i in range(11):
            x = q * (79.2 + 5.06 * i)
            pts = [(22, TOPZ - 52), (22, TOPZ - 24), (RIM + 11, TOPZ - 24), (T - 2.6, TOPZ - 52)]
            out.append(front.bare(geo.prism("bar", pts, "x", x - 1.35, x + 1.35, k), 1, -1, 22))
    # handle: a scoop with rounded corners standing out over the slope, thin walls round a deep opening
    z0, z1 = TOPZ - 57, TOPZ - 20
    hz = (z0 + z1) / 2

    def grip(w, h, top, low, y):
        return geo.xz(geo.rrect(w, h, (top, top, low, low), 6, 0, hz), y)

    scoop = [grip(152, 38, 10, 2, 30), grip(145, 38, 11, 2.5, T - 1), grip(143.4, 35.4, 10.4, 2, T + 1), grip(136, 29, 7.4, 5, T + 1), grip(134.6, 28, 7, 5, T - 0.4), grip(131, 26, 7, 5, 34)]
    handle = geo.loft("handle", scoop, k, False, True)
    geo.shade(handle, math.radians(40))
    out.append(handle)
    out += [geo.face("slot", geo.xz(rr(2.4, 1.8, 0.1, (i - 7.5) * 7.4, z0 + 9, 1)[::2], 34.2), (0, 1, 0), dark) for i in range(16)]
    out.append(mark(m, arts, "hpwhite", 17, (0, T - 13, z1 + 0.6), BACK, (0, -1, 0)))
    out.append(geo.prism("hpplate", rr(35, 23.5, 1.0, 0, TOPZ - 75, 2), "y", T - 0.5, T + 0.8, m["badge"]))
    out.append(mark(m, arts, "hpdark", 21.6, (0, T + 0.86, TOPZ - 75), BACK))
    # holes of the accessory rails, corner screws, lock slot, lip at the foot
    at = [(x + d, 7.6) for x in (-153, 0, 153) for d in (-9, 0, 9)] + [(x + d, H - 9) for x in (-153, 153) for d in (-9, 0, 9)]
    at += [(9 * (i - 4), H - 9) for i in range(9)] + [(q * 202.5, z + d) for q in (-1, 1) for z in (60, 168, 273) for d in (-9, 0, 9)]
    out += [geo.face("railhole", geo.xz(ports.circle(2.1, 8, x, TOPZ - z), RIM + 0.05), (0, 1, 0), dark) for x, z in at]
    for q in (-1, 1):
        for z in (7.6, H - 9):
            out.append(geo.face("screwwell", geo.xz(ports.circle(3.6, 14, q * 198, TOPZ - z), RIM + 0.05), (0, 1, 0), dark))
            out.append(geo.face("screwhead", geo.xz(ports.circle(2.4, 12, q * 198, TOPZ - z), RIM + 0.09), (0, 1, 0), m["badge"]))
    out.append(geo.cylinder("lockring", 6.5, RIM - 1, RIM + 1.0, "y", k, (89, TOPZ - 330), 14))
    out.append(geo.prism("lockslot", rr(7, 3, 1.2, 89, TOPZ - 330, 2), "y", RIM, RIM + 1.06, dark))
    out.append(geo.box("lip", (232, 12, 3), (0, 20, LOW - 2), k, 0.6, 1))
    return out


def controls(m, arts):
    """Marks and buttons of the bezel: three joined buttons, lamp, power button, all flush in the lower edge."""
    out = [geo.prism("logoplate", rr(14.9, 9.6, 1.0, 0, TOPZ - 7.4, 3), "y", -0.35, 0.8, m["steel"], 0.25, 1), geo.decal("p_badge", 14.2, 8.9, (0, -0.42, TOPZ - 7.4), (1, 0, 0), UP, m["plate"], front.inset(arts["badge"][0], 0.35 / 14.6, 0.25 / 9.4)), wide(m, arts, "lcdname", 22.9, (-175.65, -0.06, LOW + 6.0)), mark(m, arts, "tco", 11.4, (186, -0.06, TOPZ - 8.6))]
    for x0, x1, sign in ((43, 77, "kmenu"), (77, 111, "kminus"), (111, 145, "kplus"), (162, 188, "kpower")):
        c = (x0 + x1) / 2
        out.append(geo.prism("gap", ports.rounded([(x0, LOW + 0.9), (x1, LOW + 0.9), (x1, LOW + 9.0), (x0, LOW + 9.0)], 0.9, 2), "y", -0.05, 1.0, m["ledgrey"]))
        out.append(geo.prism("button", ports.rounded([(x0 + 0.4, LOW + 0.9), (x1 - 0.4, LOW + 0.9), (x1 - 0.4, LOW + 8.5), (x0 + 0.4, LOW + 8.5)], 0.8, 2), "y", -0.45, 0.8, m["bezel"], 0.25, 1))
        out.append(mark(m, arts, sign, 5.4, (c, -0.52, LOW + 4.8)))
    out += tag("lamp_monitor", geo.cylinder("lamp", 0.9, -0.12, 0.6, "y", m["dark"], (153.5, LOW + 5), 10))
    return out


def down(parts, x, y):
    """Sockets built looking to the rear, turned to look down from the roof of the recess."""
    for p in parts:
        geo.move(p, (x, y, CEIL), (-90, 0, 0))
    return parts


def sockets(m, arts):
    y = 45.0
    out = [geo.box("roof", (244, T - RIM - 3, 1.2), (0, (T + RIM) / 2 - 0.6, CEIL - 0.6), m["steel"], 0), geo.box("label", (243, 0.8, 47), (0, RIM + 1.2, TOPZ - 313.4), m["mon"], 0)]
    out += down(up.inlet({**m, "black": m["dark"]}, 0, 0, 0.4), POWER, y)
    for q in (-3.9, 3.9):  # two USB sockets one behind the other, then the square one to the computer
        out += down([up.shell(m, rr(13.4, 5.6, 0.3, 0, q, 1), 0.5, -0.5, 1.6, 3.2), geo.face("usb", geo.xz(rr(13.4, 5.6, 0.3, 0, q, 1), -1.4), (0, 1, 0), m["void"]), geo.box("tongue", (11, 4, 1.8), (0, -0.6, q - 1.9), m["tongue"], 0)], -8, y)
    b = [(-4.2, -3.9), (4.2, -3.9), (4.2, 2.1), (2.4, 3.9), (-2.4, 3.9), (-4.2, 2.1)]
    out += down([up.shell(m, b, 0.6, -0.5, 1.4, 3.2), geo.face("usbb", geo.xz(b, -1.4), (0, 1, 0), m["void"]), geo.box("tongue", (4.6, 4, 2.8), (0, -0.6, -1.4), m["tongue"], 0)], -30, y)
    dvi = up.chamfer(0, 0, 24.4, 7.2, 0.7, 1.7)
    out += down([up.shell(m, dvi, 0.9, -0.5, 5.4, 1.4), up.plate(m, arts, "dvid", dvi, 4.1), *up.standoff(m, -16.4, 0, 0), *up.standoff(m, 16.4, 0, 0)], -64, y)
    out += down(ports.dsub(m, arts, 9, 0, 0, 0, "vga", posts=False), VGA, y)
    return out


def profile(name, pts, w, mat, r=1.6, seg=2, x=0.0):
    ob = geo.prism(name, pts, "x", x - w / 2, x + w / 2, mat)
    geo.bevel(ob, r, seg, 35)
    return ob


def arc(c, r, a0, a1, n=8):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def level(z, w, y0, y1, seg=5):
    """Level cut of the upright: nearly square to the head, round to the rear."""
    r = min(w * 0.49, (y1 - y0) * 0.8)
    f = min(3.0, (y1 - y0) * 0.19)
    return geo.xy(geo.rrect(w, y1 - y0, (r, r, f, f), seg, 0, (y0 + y1) / 2), z)


# upright, from its rounded top down to the swivel joint: height, width, front and rear edge
POST = [(324, 14, 63.8, 68), (322.6, 28, 63.8, 74), (318, 42, 63.8, 79), (310, 54, 63.8, 81), (298, 61, 63.8, 82), (280, 64, 63.8, 82.5), (250, 64, 63.8, 84), (214, 63, 64, 90),
        (197, 62, 66, 98), (180, 61, 69, 106), (164, 60, 73, 111), (150, 59.5, 76, 112.5), (136.6, 59, 78, 110)]  # fmt: skip


def stand(m, arts):
    k = m["mon"]
    zv = TOPZ - 156.0
    out = [geo.prism("vesa", rr(118, 118, 8, 0, zv, 4), "y", T - 0.4, T + 6, k, 1.4, 1)]
    for x in (-50, 50):
        for z in (-50, 50):
            out += ports.screw(m, arts, x, zv + z, T + 6, 3.4, 0.8, "dark", 12)

    ob = geo.loft("post", [level(*q) for q in POST], k)
    geo.shade(ob, math.radians(50))
    out.append(ob)
    # block under the swivel joint, down to the upper hinge
    neck = [(79, 135.8), (109, 135.8), *arc(A, 16.5, 65, -180, 12), (90, 118)]
    out.append(profile("neck", neck, 60, k, 2.0, 1))
    out.append(geo.box("joint", (56, 26, 1.6), (0, 93.4, 135.4), m["void"], 0))
    out.append(geo.cylinder("pin", 16.0, -33, 33, "x", k, A, 24))
    # arm: two cheeks round the upper hinge, a full-width blade with a scoop between them
    ln = math.dist(A, B)
    d = ((A[0] - B[0]) / ln, (A[1] - B[1]) / ln)  # upwards along the arm
    n = (-d[1], d[0])  # to the front and below
    tilt = math.degrees(math.atan2(d[1], d[0]))

    def at(s, t):
        return (B[0] + d[0] * s + n[0] * t, B[1] + d[1] * s + n[1] * t)

    side = [*arc(B, 16.5, tilt + 270, tilt + 90, 10), *arc(A, 17, tilt + 90, tilt - 90, 10)]
    arm = profile("arm", side, ARM, k, 1.6, 2)
    geo.cut(arm, [geo.prism("c", [at(ln - 64, -30), at(ln - 64, -17), at(ln - 54, -7), at(ln - 42, 1.5), at(ln - 30, 7), at(ln - 19.5, 10), at(ln - 19.5, 30), at(ln + 40, 30), at(ln + 40, -30)], "x", -33.4, 33.4, None)], k)
    out.append(arm)
    for q in (-1, 1):  # clips on the sides of the arm
        c = at(46, 2)
        clip = geo.box("clip", (9, 12, 44), (q * (ARM / 2 + 3.5), 0, -22), k, 2.4, 1)
        geo.move(clip, (0, c[0], c[1]), (90 - tilt, 0, 0))
        out.append(clip)
    # tongue from the tray to the lower hinge
    out.append(profile("tongue", [(186, 5), (186, 15.4), (206, 15.8), (226, 20), *arc(B, 15, 100, -90, 10)], ARM - 4, k, 1.2, 1))
    return out + foot(m)


def ring(inset, z):
    """Outline of the tray: 301 wide at the front, 284 at the rear, large corners, front edge gently bowed."""
    y0, y1 = -26.0 + inset, 206.0 - inset
    a, b = max(58 - 0.8 * inset, 8), max(66 - 0.8 * inset, 8)
    pts = []
    for sx, sy, r, t0 in ((1, 1, b, 0), (-1, 1, b, 90), (-1, -1, a, 180), (1, -1, a, 270)):
        cx, cy = sx * (150.5 - inset - r), (y1 - r if sy > 0 else y0 + 7 + r)
        pts += [(cx + r * math.cos(math.radians(t0 + 7.5 * i)), cy + r * math.sin(math.radians(t0 + 7.5 * i))) for i in range(13)]
        if (sx, sy) == (-1, -1):
            w = 150.5 - inset - r
            pts += [(w * q, y0 + 7 * q * q) for q in (-0.66, -0.33, 0, 0.33, 0.66)]
    return geo.xy([(x * (1 - 0.057 * (y - y0) / (y1 - y0)), y) for x, y in pts], z)


def foot(m):
    s, k = m["alu"], m["mon"]
    out = [geo.loft("footring", [ring(3, 0.8), ring(0, 3.8), ring(1.4, 8.4), ring(6, 11.6), ring(16, 13.6), ring(26, 14.0)], s, True, False)]
    out.append(geo.loft("tray", [ring(25.4, 13.0), ring(26, 14.6), ring(28, 14.4), ring(33, 9.0)], k, False, True))
    out.append(geo.box("bridge", (ARM - 4, 34, 6), (0, 189, 9.6), k, 1.2, 1))  # black over the rear of the silver ring
    return out


def monitor(m, arts):
    glass, border = geo.crt_glass(*PANEL, 0, 2.9, CZ, RASTER, m["screen"], m["tube"])
    board = geo.box("backing", (PANEL[0] + 4, 3, PANEL[1] + 4), (0, 5, CZ - PANEL[1] / 2 - 2), m["void"], 0)
    return [*head(m, arts), *controls(m, arts), *sockets(m, arts), *stand(m, arts), border, board], glass


def far(k):
    b, mid = geo.box, TOPZ - H / 2
    rim = [geo.xz(rr(w, h, r, 0, mid, 3), y) for w, h, r, y in ((W - 1, H - 1, 12.5, 0.6), (W, H, 13, 2.0), (W, H, 13, RIM - 2), (W - 5, H - 5, 11, RIM))]
    # opening of the screen: the picture is a mesh of its own at y 2.9, so the head is closed just behind it
    rim = [geo.xz(rr(*PANEL, 0.6, 0, CZ, 3), y) for y in (3.3, 0.7)] + rim
    back = [geo.xz(rr(w, h, r, 0, z, 3), y) for w, h, r, z, y in ((394, 314, 30, TOPZ - 168, RIM - 1), (317, 237, 21, TOPZ - 173, T - 2.6), (311, 231, 18, TOPZ - 173, T))]
    recess = b("f", (244, T - RIM + 0.4, 34), (0, (T + RIM) / 2, CEIL - 34), k, 0)
    top = [geo.xz(rr(w, h, 9, 0, TOPZ - 38.5, 3), y) for w, h, y in ((152, 38, 34), (144, 36, T + 1))]
    out = [geo.loft("f", rim, k), geo.loft("f", back, k, False, True), geo.loft("f", top, k, False, True), recess]
    out.append(geo.loft("f", [level(*POST[i], 3) for i in (0, 2, 4, 6, 7, 8, 10, 12)], k))
    out.append(geo.prism("f", rr(118, 118, 8, 0, TOPZ - 156, 2), "y", T - 1, T + 6, k))
    out.append(geo.prism("f", [*arc(B, 16.5, 60, -120, 4), *arc(A, 17, 240, 60, 4)], "x", -ARM / 2, ARM / 2, k))
    out.append(geo.prism("f", [(79, 137), (109, 137), (A[0] + 14, A[1]), (A[0] - 14, A[1])], "x", -30, 30, k))
    out.append(geo.loft("f", [ring(i, z)[::2] for i, z in ((3, 0.8), (0, 5), (6, 11.6), (25, 14))], k, False, True))
    return out


SOCKET_Y = 45.0
__all__ = ["CEIL", "POWER", "SOCKET_Y", "VGA", "far", "monitor"]
