"""Rear of the hp workstation c3700, measured from the handbook's orthogonal drawing: bare plate with its punched fields, pocket of
the six card slots with the graphics card in slot 2, connector plate of the system board, sign strips, labels, lock bracket.
Colours and labels after the photos of a c3700; faces look to +Y.
"""

import math

import geo
import ports as pt
import ultra_ports as up

from machines import c3700_layout as lay
from machines import dl380g9_kit as kit
from machines.c3700_kit import strip, upright
from machines.dim8100_live import tag

R, P = lay.R, lay.POCKET
BACK = (-1, 0, 0)


def pic(m, arts, name, x0, x1, z0, z1, y, mat="print"):
    return kit.pic(m, arts, name, x0, x1, z0, z1, y, BACK, mat)


def screw(m, arts, x, z, y, r=3.3):
    out = kit.screw(m, arts, x, z, y, r, 1.6, 12)
    kit.paint(out[0], m, arts, "torxgold")
    return out


def plate(m, arts):
    """The large plate: field of holes over the card space and the double field of the fans."""
    x, z0, z1 = 112.2, 14.6, 441.6
    a, b, c, d = lay.CAGE
    outer = [(-x, z0), (x, z0), (x, c), (a, c), (a, z1), (-x, z1)]
    holes = [kit.disc(u, v, lay.HOLE, 8, math.pi / 8) for u, v in lay.rows()]
    holes += [kit.disc(u, v, 1.75, 6) for u, v in lay.HOLES if v > 17]
    ix, iz = lay.INLET
    holes += [kit.rect(ix - 16.0, ix + 16.0, iz - 11.4, iz + 11.4, 1.5, 2), kit.rect(*lay.IO)]
    out = [kit.sheet("rear", outer, holes, R, R - 1.0, m["galv"], walls=False)]
    out += [
        kit.turned("rivet", [(4.4, R), (4.0, R + 1.4), (2.4, R + 2.4), (0.6, R + 2.7)], m["black"], u, v, 14)
        for u, v in lay.RIVETS
    ]
    for u, v in ((8.0, 309.5), (46.0, 290.0), (75.0, 16.5)):
        out += screw(m, arts, u, v, R)
    out += up.inlet(m, ix, iz, R - 4.0)
    out.append(kit.block("fill_field", -110.8, -28, R - 9, R - 8.4, 315, 440, m["dark"]))
    out.append(kit.block("fill_inside", -100, 44, R - 42, R - 41.4, 58, 302, m["dark"]))
    out.append(kit.block("fill_low", -60, 46, R - 3.4, R - 2.8, 15.5, 57, m["dark"]))
    out += [
        kit.block("fill_low", *q, m["dark"])
        for q in (
            (46, 111, R - 3.4, R - 2.8, 15.5, 22),
            (-96, -59, R - 3.4, R - 2.8, 50, 58),
            (-96, -59, R - 3.4, R - 2.8, 15.5, 23),
            (62, 111, R - 3.4, R - 2.8, 297, 305),
            (-60, -18, R - 3.4, R - 2.8, 301.6, 312),
        )
    ]
    out.append(kit.block("fill_low", -110, -95, R - 3.4, R - 2.8, 15.5, 310, m["dark"]))
    return out


def fans(m):
    """What one sees of the two large fans through the punched plate."""
    out = []
    for x, z in lay.FANS:
        y = R - 3.0
        out.append(
            kit.sheet(
                "fill_fan",
                kit.rect(x - 60, x + 60, z - 60, z + 60, 3),
                [kit.disc(x, z, 57.0, 28)],
                y,
                y - 1,
                m["fanframe"],
                rim=False,
                walls=False,
            )
        )
        out.append(kit.turned("fill_tube", [(56.8, y - 36), (56.8, y - 1.2)], m["dark"], x, z, 24, False, False))
        wall = out[-1].data
        if sum((p.center.x - x) * p.normal.x + (p.center.z - z) * p.normal.z for p in wall.polygons) > 0:
            wall.flip_normals()  # seen from inside
        out.append(kit.turned("fill_hub", [(23, y - 30), (23, y - 5), (22, y - 4)], m["blade"], x, z, 20))
        for i in range(7):
            a = 2 * math.pi * i / 7
            q = [(22, a, y - 5), (55, a + 0.35, y - 5), (55, a + 0.95, y - 30), (22, a + 0.7, y - 30)]
            out.append(
                strip(
                    "fill_blade",
                    [[(x + r * math.cos(t), d, z + r * math.sin(t)) for r, t, d in e] for e in (q[:2], (q[3], q[2]))],
                    m["blade"],
                    (0, 1, 0),
                )
            )
        for k in range(4):  # struts to the motor
            t = math.pi / 4 + math.pi / 2 * k
            c, s = math.cos(t), math.sin(t)
            u = (-s * 2.2, c * 2.2)
            out.append(
                geo.face(
                    "fill_strut",
                    [
                        (x + c * a + u[0] * e, y - 2.6, z + s * a + u[1] * e)
                        for a, e in ((20, -1), (57, -1), (57, 1), (20, 1))
                    ],
                    (0, 1, 0),
                    m["fanframe"],
                )
            )
    return out


def pocket(m, arts):
    """Set-back plate of the slots with its raised bars, the ledges round it, blank covers and the numbers."""
    a, b, c, d = lay.CAGE
    x0, x1 = lay.SLOT_X
    g = m["galv"]
    holes = [kit.rect(x0 + 0.8, x1, *q) for q in lay.SLOTS] + [
        kit.disc(104.3, z, 1.9, 8) for z in (432.2, 370.8, 310.8)
    ]
    out = [kit.sheet("pocket", kit.rect(a, b, c, d), holes, P, P - 1.2, g)]
    out += [kit.pill("bar", -9.6, 90.5, z - 2.0, z + 2.0, P - 0.1, 2.4, g, 3) for z in lay.BARS]
    out.append(kit.block("ledge", a - 13.3, a, R, R + 1.1, c, d, g, 0.4))
    out.append(kit.block("ledge", a - 1.1, a, P - 1, R + 1.0, c, d, g))
    out.append(kit.block("ledge", a - 1, b, P - 1, R + 0.9, c - 1.1, c, g))
    under = kit.sheet(
        "ledgelow",
        kit.rect(a, b - 0.5, 295.6, c - 0.3, 1.0, 1),
        [kit.disc(u, v, 2.2, 10) for u, v in lay.LEDGE_HOLES],
        R + 1.1,
        R,
        g,
    )
    out.append(under)
    out += [
        kit.turned("ledgehole", [(2.3, R + 1.2), (0.4, R + 1.2)], m["dark"], u, v, 10, False, True)
        for u, v in lay.FLANGE_HOLES
    ]
    out.append(kit.block("fill_slots", a + 1, b - 1, P - 4.4, P - 3.8, c + 1, d - 1, m["dark"]))
    for i, (lo, hi) in enumerate(lay.SLOTS):
        z = (lo + hi) / 2
        if i != 1:
            out.append(
                kit.sheet(
                    "cover", kit.rect(x0 + 1.4, x1 + 6, lo - 1.4, hi + 1.4), [], P - 1.4, P - 2.2, m["blank"], rim=False
                )
            )
            out += [
                kit.pill("coverbar", x0 + 12, x1 - 6, z + q - 1.6, z + q + 1.6, P - 1.45, 1.1, m["blank"], 2)
                for q in (-3.1, 3.1)
            ]
        out.append(geo.prism("slotscrew", kit.disc(P + 8.4, hi + 2.0, 1.7, 8), "x", x0, x0 + 6.6, m["torxgold"]))
        out.append(pic(m, arts, f"slot{i + 1}", 90.6, 101.6, 408.8 - 19.9 * i + 6.6, 408.8 - 19.9 * i + 17.6, P + 0.12))
    # blue strip behind the numbers
    out.insert(
        0,
        kit.paint(
            kit.block("numbers", 90.6, 101.6, P, P + 0.08, lay.SLOTS[5][0], lay.SLOTS[0][1] + 1, m["print"]),
            m,
            arts,
            "signblue",
        ),
    )
    return out


def card(m, arts):
    """Bracket of the graphics card in slot 2 with its DVI, stereo and blue VGA sockets."""
    lo, hi = lay.CARD
    z, x0, x1 = (lo + hi) / 2, *lay.SLOT_X
    y = P - 1.0
    b = m["bronze"]
    out = [kit.block("bracket", x0 + 1.4, x1 + 6, y - 0.9, y, lo - 1.6, hi + 1.6, b)]
    dvi = up.dvi(m, arts, 0, 0, y)
    out += turnover(dvi, lay.DVI, z)
    out += turnover(pt.minidin(m, arts, 0, 0, y + 1.5, "stereo"), lay.STEREO, z)
    out += turnover(pt.dsub(m, arts, 9, 0, 0, y, "vga", size=(16.9, 8.3, 24.99)), lay.VGA, z)
    for n, w, h, x in (("dvitext", 8.4, 1.05, lay.DVI), ("stereotext", 8.4, 1.5, lay.STEREO + 8.0)):
        up_, right = ((0, 0, 1), BACK) if n == "dvitext" else ((-1, 0, 0), (0, 0, -1))
        at = (x, y + 0.1, lo + 0.1) if n == "dvitext" else (x, y + 0.1, z)
        out.append(geo.decal("d_" + n, w, h, at, right, up_, m["decal"], arts[n][0]))
    return out


def turnover(obs, x, z):
    for ob in obs:
        geo.move(ob, (x, 0, z))
    return obs


def high_density(m, arts, y):
    """68-way socket of the LVD port."""
    f = [(24.0, 2.6), (-24.0, 2.6), (-22.6, -2.6), (22.6, -2.6)]

    def s(d):
        return pt.rounded([(a + (d if a > 0 else -d), b + (d if b > 0 else -d)) for a, b in f], 0.8 + d * 0.5, 2)

    out = [
        pt.turned(
            "hdshell",
            [(s(2.2), y), (s(1.4), y + 1.0), (s(1.4), y + 5.4), (s(0.2), y + 5.4), (s(0.2), y + 1)],
            m["steel"],
        )
    ]
    out.append(pt.plate("hdface", s(0.25), 0, 0, y + 4.2, m["print"], arts["scsi68"][0], (48.6, 5.7)))
    return out + [pt.standoff(m, q * 28.9, 0, y, 4.0, 2.4) for q in (-1, 1)]


def network(m, arts, y):
    """Socket with a lamp on either side of the catch."""
    out = pt.rj45(m, 0, 0, y + 0.8, 18.0, 16.0)
    for s, n in ((-1, "link"), (1, "net")):
        lens = kit.block("lanlamp", s * 5.4 - 1.7, s * 5.4 + 1.7, y + 0.5, y + 1.6, -6.9, -4.6, m["print"], 0.15)
        out += tag(f"lamp_{n}", kit.paint(lens, m, arts, "lanoff"))
    return out


def io(m, arts):
    """Connector plate of the system board between its two lips."""
    a, b, c, d = lay.IO
    y, g = R - 0.4, m["galv"]
    holes = [kit.disc(u, v, 1.7, 8) for u, v in ((66.4, 230.2), (66.9, 119.0), (93.9, 233.8))]
    holes += [
        kit.rect(lay.LAN[0] - 8.0, lay.LAN[0] + 8.0, lay.LAN[1] - 9.0, lay.LAN[1] + 9.0),
        kit.rect(73.8, 92.4, 236.4, 253.4),
        kit.disc(*lay.TOC, 2.6, 12),
        kit.disc(lay.TOC[0], lay.TOC[1] - 5.9, 1.5, 10),
    ]
    out = [kit.sheet("ioplate", kit.rect(a, b, c, d), holes, y, y - 1.0, g)]
    for x in (a, b - 1.0):
        out.append(kit.block("iolip", x, x + 1.0, y - 1, R + 6.2, c, d, g))
    out.append(kit.block("fill_io", a + 1, b - 1, y - 13.4, y - 12.8, c + 2, d - 2, m["dark"]))
    for x, z in lay.COM:
        out += upright(pt.dsub(m, arts, 9, 0, 0, y, male=True), x, z)
    out.append(
        kit.sheet(
            "usbcage",
            kit.rect(74.0, 92.2, 236.6, 253.2),
            [kit.rect(x - 2.7, x + 2.7, 238.6, 251.2) for x, _ in lay.USB],
            y + 0.9,
            y - 9,
            m["steel"],
        )
    )
    out += upright(
        [
            o
            for _ in lay.USB
            for o in [
                pt.plate(
                    "usbface", kit.rect(-6.4, 6.4, -2.7, 2.7), 0, 0, y - 1.2, m["print"], arts["usb"][0], (12.6, 5.4)
                )
            ]
        ],
        0,
        0,
    )
    for ob, (x, z) in zip([o for o in out if o.name.startswith("usbface")], lay.USB, strict=True):
        geo.move(ob, (x, 0, z))
    out.append(kit.turned("tocbutton", [(2.2, y - 2.5), (2.2, y - 0.9), (1.6, y - 0.5)], m["toc"], *lay.TOC, 14))
    out += upright(network(m, arts, y), *lay.LAN)
    out += upright(pt.dsub(m, arts, 25, 0, 0, y, "par"), *lay.PAR)
    for x, z in lay.AUDIO:
        out += pt.jack(m, x, z, y + 1.6, 4.0, 2.0, 1.9)
    out += upright(high_density(m, arts, y), *lay.LVD)
    out += upright(pt.scsi50(m, arts["scsi50"][0], 0, 0, y), *lay.NSE)
    out.append(kit.block("cableclip", 60.6, 75.0, y, y + 8.0, 189.0, 203.6, m["clip"], 1.4, 2))
    return out


def signs(m, arts):
    out = []
    for n, box in (
        ("signs", lay.SIGNS),
        ("locksign", lay.LOCKSIGN),
        ("label", (20.6, 48.6, 5.0 + 11.4, 151.0 + 11.4)),
        ("lan", (40.6, 48.6, 164.0, 225.0)),
    ):
        out.append(pic(m, arts, n, *box, R + 0.15))
    return out


def lock(m):
    """Bracket for a padlock: base plate, two arms and the pin with its spring."""
    g, s = m["galv"], m["steel"]
    out = [kit.block("lockbase", -111.0, -88.0, R, R + 1.4, 274.0, 303.0, g, 0.4)]
    for z in (279.0, 292.5):
        arm = kit.block("lockarm", -108.0, -93.5, R + 1, R + 25.0, z, z + 1.6, g, 0.3)
        geo.cut(arm, [geo.cylinder("c", 3.4, z - 3, z + 5, "z", None, (-100.6, R + 17.0), 14)], g)
        out.append(arm)
    out.append(kit.block("lockarm", -93.6, -92.0, R + 1, R + 25.0, 279.0, 294.1, g, 0.3))
    out.append(geo.cylinder("lockpin", 2.6, 274.6, 298.0, "z", s, (-100.6, R + 9.0), 14, 0.5))
    out.append(geo.cylinder("lockspring", 3.6, 281.2, 291.6, "z", m["steelgrey"], (-100.6, R + 9.0), 12))
    for x, z in ((-107.6, 276.2), (-107.6, 300.4), (-91.0, 300.4)):
        out.append(kit.turned("lockrivet", [(1.9, R + 1.4), (1.5, R + 2.3), (0.3, R + 2.5)], s, x, z, 10))
    return out


def rear(m, arts):
    return [*plate(m, arts), *fans(m), *pocket(m, arts), *card(m, arts), *io(m, arts), *signs(m, arts), *lock(m)]
