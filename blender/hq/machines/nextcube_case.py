"""NeXTcube N1000A, the case: magnesium shell of one cubic foot with its band of seven fins, the ribbed drive
front, the rear cover with its four screws, and what one sees through the cover's openings: the socket
strips of the CPU board and of the NeXTdimension. Local frame: middle x 0, front y 0, desk z 0.

Rear measures are read off a squared-up photograph at 5 px a millimetre: rx() and rz() take its pixels.
Sources: nextcube.sources.md."""

import math

import geo
import parts as small
import ports

from machines import next_bits as bits
from machines import nextcube_art

S = 305.0  # one foot
Z0, Z1 = 4.0, 305.0
MID = (Z0 + Z1) / 2
H = Z1 - Z0
WALL = 5.0
BAND = (104.0, 201.0)  # the finned middle, between two sharp grooves
FIN, PITCH, DEEP = 3.0, 14.83, 8.0
GW, GH, GTOP = 151.0, 145.0, Z1 - 13.2  # drive front
RIDGES, RP = 20, 7.06
COVER = 6.0  # thickness of the rear cover
STRIP = S - 8.0  # depth of the socket strips
SCREWS = ((193, 53), (1308, 50), (203, 1440), (1313, 1443))
SLOTS = ((50, 165), (220, 335), (1165, 1283), (1340, 1455))  # board places, left to right as seen from behind
CPU_X, ND_X = -92.6, 96.4


def rx(px):
    return S / 2 - px / 5


def rz(py):
    return Z1 - py / 5


def ring(i, y, r=1.6):
    return geo.xz(geo.rrect(S - 2 * i, H - 2 * i, max(r - i * 0.3, 0.6), 2, 0, MID), y)


def shell(m):
    """The whole casting: outside with its fins, open rear, inner walls."""
    lp = [ring(i, y) for i, y in reversed(geo.edge_arc(1.6, 3))][::-1]
    lp.sort(key=lambda q: q[0].y)
    a, b = BAND
    lp += [ring(0, a - 0.5), ring(0.5, a), ring(DEEP, a), ring(DEEP, a + 2.4)]
    for i in range(7):
        y = a + 2.4 + i * PITCH
        lp += [ring(DEEP, y), ring(0.7, y), ring(0, y + 0.7), ring(0, y + FIN - 0.7), ring(0.7, y + FIN), ring(DEEP, y + FIN)]
    lp += [ring(DEEP, b), ring(0.5, b), ring(0, b + 0.5), ring(0, S - 1.6)]
    lp += [ring(i, S - y) for i, y in reversed(geo.edge_arc(1.6, 3))][1:]
    lp += [ring(3.0, S), ring(3.2, S - COVER - 1), ring(DEEP + 3.4, S - COVER - 4), ring(DEEP + 3.4, WALL)]
    ob = geo.loft("shell", lp, m["case"])
    geo.cut(ob, [geo.prism("c", geo.rrect(GW, GH, 1.2, 2, 0, GTOP - GH / 2), "y", -5, 40, None)], m["case"])
    return bits.shaded(ob, 28)


def feet(m):
    return [geo.box("foot", (34, 16, Z0 + 0.6), (sx * 104, y, 0), m["rubber"], 1.0, 1) for sx in (-1, 1) for y in (40, 262)]


def ridge(x0, x1, zt, y0, m, deep=3.6, out=1, h=4.0, mat="case"):
    """One rib of a grille: it slopes out from its foot to a narrow front edge. `out` -1 faces the front, 1 the rear."""
    y = y0 - out * deep
    q = [(y, zt), (y0 - out * 0.35, zt - h * 0.62), (y0, zt - h * 0.7), (y0, zt - h * 0.92), (y0 - out * 0.35, zt - h), (y, zt - h)]
    ob = geo.prism("ridge", q, "x", x0, x1, m[mat])
    return bits.shaded(ob, 20)


OPT = (67.4, GTOP - 113.6, GTOP - 127.2)  # optical slot: half width, top, foot
FLOP = 46.4


def front(m, arts, inside=True):
    """Drive front: 20 ribs, three columns of air slots, the blank of the unused floppy slot, the open optical slot."""
    y = 4.2
    zc = GTOP - GH / 2
    plate = geo.prism("front", geo.rrect(GW - 0.9, GH - 0.9, 1.0, 2, 0, zc), "y", y, y + 3.4, m["case"])

    def z(i):
        return GTOP - 2.4 - i * RP

    holes = []
    for i in range(3, 15):
        zz = z(i) - 5.5
        holes += [bits.hole(24.0, 2.5, x, zz, y - 2, y + 6, 1.1) for x in (-33.7, 0, 33.7)]
    holes.append(bits.hole(6.0, 3.0, 65.0, z(12) - 5.5, y - 2, y + 6, 1.4))
    geo.cut(plate, holes, m["dark"])
    w, t, b = OPT
    geo.cut(plate, [bits.hole(2 * w, t - b, 0, (t + b) / 2, y - 2, y + 6, 0.5, 1)], m["dark"])
    out = [plate]
    for i in range(RIDGES):
        if i == 2:  # the blank stands a hair apart from the ribs on either side
            out += [ridge(-GW / 2 + 1.2, -FLOP - 0.9, z(i), 0.7, m, out=-1), ridge(FLOP + 0.9, GW / 2 - 1.2, z(i), 0.7, m, out=-1)]
            out.append(geo.box("blank", (2 * FLOP + 0.9, 0.5, 6.6), (0, y - 0.1, z(i) - 6.2), m["groove"], 0))
            out.append(geo.box("blank", (2 * FLOP, 1.0, 6.0), (0, y - 0.2, z(i) - 5.9), m["case"], 0.3, 1))
            out.append(ridge(-FLOP, FLOP, z(i), 1.0, m, out=-1))
        elif i in (16, 17):  # short stubs beside the optical slot
            out += [ridge(-GW / 2 + 1.2, -w - 0.6, z(i), 0.7, m, out=-1), ridge(w + 0.6, GW / 2 - 1.2, z(i), 0.7, m, out=-1)]
        else:
            out.append(ridge(-GW / 2 + 1.2, GW / 2 - 1.2, z(i), 0.7, m, out=-1))
    if inside:  # the drive's own mouth, 40 mm deep, with its two dust flaps
        out += mouth(m, y + 3.2)
        out.append(geo.box("backing", (120, 1, 96), (0, y + 30, GTOP - 112), m["void"], 0))
    return out


def mouth(m, y0, y1=46.0):
    w, t, b = OPT
    w, t, b = w + 1, t + 0.8, b - 0.8
    q = [(-w, b), (w, b), (w, t), (-w, t)]
    out = []
    for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1], strict=True):
        n = (-(z1 - z0), 0, x1 - x0)
        out.append(geo.face("mouth", [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], n, m["dark"]))
    out.append(geo.face("mouth", [(x, y1, z) for x, z in q], (0, -1, 0), m["black"]))
    flap = geo.box("flap", (2 * w - 3, 0.8, t - b - 1.4), (0, y0 + 8.0, b + 0.7), m["black"], 0.2, 1)
    return [*out, flap]


def badge(m, arts):
    return bits.badge(m, arts, 24.7, (0, 0, Z0 + 28.5), (1, 0, 0), (0, 0, 1), 1.6)


def cover(m, arts):
    """Rear cover: openings of the four board places, the ribbed fan field, the printed field with its mains opening."""
    y = S - 0.6
    ob = geo.prism("cover", geo.rrect(S - 6.6, H - 6.6, 1.6, 2, 0, MID), "y", y - COVER, y, m["case"], 0.5, 1)
    cuts = []
    for a, b in SLOTS:
        cuts.append(bits.hole((b - a) / 5, 261, rx((a + b) / 2), rz(748), y - COVER - 2, y + 2, 0.8, 1))
    cuts.append(bits.hole(30.6, 21.4, rx(753.5), rz(1298.5), y - COVER - 2, y + 2, 3.6, 3))
    geo.cut(ob, cuts, m["case"])
    fx, fz, fw, fh = rx(748), rz(431), 156.4, 138.0
    geo.cut(ob, [bits.hole(fw, fh, fx, fz, y - 3.8, y + 2, 1.2)], m["case"])
    line = geo.prism("c", geo.rrect(157.2, 117.6, 0.8, 1, rx(750), rz(1116)), "y", y - 0.3, y + 1, None)
    geo.cut(ob, [line], m["case"])
    slots = []
    for i in range(17):
        zz = rz(151 + 36.25 * i)
        wide = 1 < i < 15
        for a, b in (((448 if wide else 520), 605), (637, 853), (885, (1043 if wide else 972))):
            slots.append(bits.hole((b - a) / 5, 2.7, rx((a + b) / 2), zz, y - COVER - 2, y - 2, 1.2, 1))
    geo.cut(ob, slots, m["dark"])
    out = [bits.shaded(ob, 30)]
    for i in range(19):
        out.append(ridge(fx - fw / 2 + 0.7, fx + fw / 2 - 0.7, rz(86 + 36.25 * i), y - 0.2, m))
    for n, (a, b, c, d) in nextcube_art.CUTS.items():
        out.append(bits.rear_print(m, arts, n, c - a, rx(357) - (a + c) / 2, rz(822) - (b + d) / 2, y - 0.3))
    return out


def screws(m, arts):
    """Four hexagon-socket screws, in counterbores of the cover."""
    out, y = [], S - 0.6
    for px, py in SCREWS:
        c = ports.circle
        s = [(c(4.0, 20), y - 0.5), (c(4.0, 20), y + 0.5), (c(3.4, 20), y + 0.7), (c(2.0, 20), y + 0.7), (c(1.9, 20), y - 0.6)]
        out.append(ports.turned("cscrew", s, m["smooth"], rx(px), rz(py)))
        out.append(ports.plate("chex", c(2.0, 6), rx(px), rz(py), y - 0.4, m["black"]))
        out.append(ports.turned("cwell", [(c(5.0, 20), y + 0.06), (c(4.0, 20), y + 0.06)], m["groove"], rx(px), rz(py)))
    return out


# --- socket strips; every connector is built lying and then turned so that its long side stands ----


def stood(obs, x, z, y=0.0):
    for o in obs:
        geo.move(o, (x, y, z), (0, 90, 0))
    return obs


def sign(m, arts, name, h, x, z, y):
    """Print turned a quarter: it reads upwards."""
    return small.mark(m, arts, name, h, (x, y + 0.08, z), (0, 0, 1), (1, 0, 0))


def strip(m, x, name="strip"):
    """Black sheet strip that closes a board place."""
    return geo.box(name, (22.6, 1.2, 268), (x, STRIP - 0.6, rz(748) - 134), m["blank"], 0.2, 1)


def cpu_ports(m, arts, x=CPU_X, y=STRIP):
    out = [strip(m, x, "cpustrip")]
    f = x - 0.6
    out += stood(ports.dsub(m, arts, 15, 0, 0, 0, "dsub15"), f, rz(195), y)
    for py in (335, 415):
        ring = ports.minidin(m, arts, 0, 0, 1.4, "md8")
        out += stood([*ring, ports.turned("mdflange", [(ports.circle(7.0, 20), 0), (ports.circle(7.0, 20), 0.6), (ports.circle(5.6, 20), 0.6)], m["steel"])], f, rz(py), y)
    out += stood(scsi(m, arts), f, rz(602), y)
    out += stood(ports.dsub(m, arts, 9, 0, 0, 0, "dsub9"), f, rz(863), y)
    out += stood(ports.rj45(m, 0, 0, 1.2), f, rz(995), y)
    out += bnc(m, f, rz(1086), y)
    out += stood(ports.dsub(m, arts, 19, 0, 0, 0, "dsub19"), f, rz(1260), y)
    s = x + 8.4
    for n, h, py in (("i_dsp", 5.2, 195), ("i_B", 5.4, 335), ("i_A", 5.4, 415), ("i_scsi", 6.0, 602), ("i_paper", 3.4, 863), ("i_net", 4.0, 1050), ("i_screen", 6.0, 1257)):
        out.append(sign(m, arts, n, h, s + (1.0 if n == "i_scsi" else 0), rz(py), y))
    return out


def scsi(m, arts):
    """The 50-way SCSI socket: a D shell between two sheet blocks that take the plug's screws."""
    f, o, q = ports.dshape(35.4, 5.6, 0.8), ports.dshape(37.0, 7.2, 1.2), ports.dshape(38.6, 8.4, 1.4)
    out = [ports.turned("hdshell", [(q, 0), (q, 0.8), (o, 1.0), (o, 5.4), (f, 5.4), (f, 0.6)], m["steel"])]
    out.append(ports.plate("hdface", f, 0, 0, 4.4, m["print"], arts["hd50"][0], (35.8, 6.2)))
    for s in (-1, 1):
        b = geo.box("hdblock", (7.4, 5.0, 9.2), (s * 22.0, 2.5, -4.6), m["steel"], 0.4, 1)
        geo.cut(b, [geo.cylinder("c", 1.4, 1, 8, "y", None, (s * 22.0, 0), 12)], m["black"])
        out.append(b)
    return out


def bnc(m, x, z, y):
    c = ports.circle
    s = [(c(7.6, 6), y), (c(7.6, 6), y + 2.6), (c(5.6, 6), y + 2.6)]
    out = [ports.turned("bncnut", s, m["steel"], x, z, False, True)]
    t = [(c(4.8, 18), y + 2.6), (c(4.8, 18), y + 12.8), (c(4.1, 18), y + 13), (c(4.0, 18), y + 4)]
    out.append(ports.turned("bnc", t, m["steel"], x, z))
    out.append(ports.plate("bncfloor", c(4.05, 18), x, z, y + 6, m["ptfe"]))
    out.append(geo.cylinder("bncpin", 0.7, y + 5, y + 10, "y", m["gold"], (x, z), 8))
    return [*out, *(geo.cylinder("bncear", 1.0, x + a, x + b, "x", m["steel"], (y + 8.4, z), 8) for a, b in ((-6.0, -4.4), (4.4, 6.0)))]


def nd_ports(m, arts, x=ND_X, y=STRIP):
    out = [strip(m, x, "ndstrip")]
    f = x - 1.6
    out += stood(ports.dsub(m, arts, 9, 0, 0, 0, "dsub9"), f, rz(176), y)
    for py in (300, 443):
        flange = ports.turned("mdflange", [(ports.circle(7.0, 20), 0), (ports.circle(7.0, 20), 0.6), (ports.circle(5.6, 20), 0.6)], m["steel"])
        out += stood([*ports.minidin(m, arts, 0, 0, 1.4, "md4"), flange], f, rz(py), y)
    for py in (370, 525, 600):
        out += rca(m, f, rz(py), y)
    out += stood(bits.w3_plate(m, arts, 0, 0, 0, "w3"), f, rz(1235), y)
    s = x + 6.6
    out.append(sign(m, arts, "v_out", 2.5, s + 2.0, rz(252), y))
    out.append(sign(m, arts, "v_in", 2.5, s + 2.0, rz(525), y))
    for a, b in ((103, 212), (296, 405), (420, 488), (560, 630)):  # rules that hold the two groups together
        out.append(geo.box("rule", (0.35, 0.1, (b - a) / 5), (s + 1.4, y + 0.05, rz(b)), m["glide"], 0))
    for py in (103, 405, 420, 630):
        out.append(geo.box("rule", (1.8, 0.1, 0.35), (s + 0.5, y + 0.05, rz(py)), m["glide"], 0))
    out.append(sign(m, arts, "i_screen", 6.0, f, rz(1066), y))
    return out


def rca(m, x, z, y):
    c = ports.circle
    s = [(c(5.0, 20), y), (c(5.0, 20), y + 1.0), (c(4.2, 20), y + 1.0), (c(4.2, 20), y + 9), (c(3.8, 20), y + 9.3), (c(3.4, 20), y + 9), (c(3.3, 20), y + 2)]
    out = [ports.turned("rca", s, m["gold"], x, z)]
    out.append(ports.turned("rcacore", [(c(3.35, 16), y + 7.4), (c(1.7, 16), y + 7.6), (c(1.6, 16), y + 3)], m["black"], x, z, False, True))
    out.append(ports.turned("rcaring", [(c(1.75, 14), y + 7.7), (c(1.35, 14), y + 7.7), (c(1.3, 14), y + 5)], m["steel"], x, z))
    return out


def rear_fill(m, arts):
    """What stands behind the openings of the closed cover: sheet strips, the power inlet, darkness behind the fan field."""
    out = [strip(m, rx((a + b) / 2)) for a, b in (SLOTS[0], SLOTS[3])]
    y = S - COVER - 2.4
    out.append(geo.box("backing", (154, 1, 136), (rx(748), y - 20, rz(431) - 68), m["void"], 0))
    x, z = rx(753.5), rz(1298.5)
    fl = geo.prism("inlet", geo.rrect(34, 25, 3, 2, x, z), "y", y - 20, y, m["dark"], 0.4, 1)
    geo.cut(fl, [geo.prism("c", ports.at(ports.iec_outline(24.4, 17.0, 4.6, 1.8, False), x, z), "y", y - 16, y + 3, None)], m["black"])
    return [*out, fl, *ports.blades(m, x, z, y, False)]


def system(m, arts):
    out = [shell(m), *feet(m), *front(m, arts), badge(m, arts)]
    return out + cover(m, arts) + screws(m, arts) + cpu_ports(m, arts) + nd_ports(m, arts) + rear_fill(m, arts)


def far(mat):
    lp = [ring(1.2, 0, 0.5), ring(0, 1.2, 0.5), ring(0, BAND[0], 0.5), ring(DEEP - 1, BAND[0] + 0.5, 0.5), ring(DEEP - 1, BAND[1] - 0.5, 0.5), ring(0, BAND[1], 0.5), ring(0, S - 1.2, 0.5), ring(1.2, S - 0.2, 0.5)]
    lp = [[p for i, p in enumerate(q) if i % 3 == 1] for q in lp]
    out = [geo.loft("f", lp, mat)]
    for i in range(7):
        out.append(geo.box("f", (S, FIN, H), (0, BAND[0] + 2.4 + i * PITCH + FIN / 2, Z0), mat, 0))
    return out


__all__ = ["math", "system", "far"]
