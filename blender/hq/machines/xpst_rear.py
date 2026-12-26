"""Rear panel of the T500: steel sheet, fan guards, port shield, slot covers, supply face and the plugs.

Local frame as in xpst_case.py. Places are kept as measured from behind: u to the right, z up from the
foot of the sheet; X(u) and Z(z) turn them into the frame.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import xpst_labels as lab
from machines import xpst_live as live
from machines.xpst_case import D, SHEET

F = SHEET
PS2 = ((4.4, 290.5), (20.0, 290.3))
VGA = (71.6, 114.3)
USB = (1.0, 9.8)  # 1.3 port widths apart
SLOTS = (132.1, 111.9, 91.8, 71.5, 51.4, 30.7, 9.8)
FAN, HUB = (83.8, 254.0), (87.4, 357.0)


def X(u):
    return 64.0 - u


def Z(z):
    return z + 27.0


def rr(u, z, w, h, r=0.6, seg=1):
    return geo.rrect(w, h, r, seg, X(u), Z(z))


def hole(pts, y=F):
    return geo.prism("c", pts, "y", y - 6, y + 4, None)


def printed(ob, rect, box, mat, turn=False):
    """Every face that looks to +Y samples the sheet over `box` (x0, x1, z0, z1); the rest its rim."""
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    x0, x1, z0, z1 = box
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = min(max((x1 - c.x) / (x1 - x0), 0.004), 0.996), min(max((c.z - z0) / (z1 - z0), 0.002), 0.998)
        if turn:  # drawn upright, kept lying: turned a quarter to the left
            a, b = 1 - b, a
        lay[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * a, rect[1] + (rect[3] - rect[1]) * b)
    return ob


def clip(poly, edge):
    """Convex clipping of one polygon by another (both counter-clockwise)."""
    out = poly
    for i, a in enumerate(edge):
        b = edge[(i + 1) % len(edge)]
        src, out = out, []
        for j, p in enumerate(src):
            q = src[(j + 1) % len(src)]
            dp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            dq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
            if dp >= 0:
                out.append(p)
            if (dp >= 0) != (dq >= 0):
                t = dp / (dp - dq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        if not out:
            return []
    return out


def fan_holes():
    """Square-punched guard: seven by seven inside a rounded octagon, the middle left solid."""
    cx, cz, st = X(FAN[0]), Z(FAN[1]), 12.55
    edge = geo.rrect(86, 84, 35, 8, cx, cz)
    out = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            if abs(i) <= 1 and abs(j) <= 1:
                continue
            q = [(cx + i * st + a * 5.35, cz + j * st + b * 5.35) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            q = clip(q, edge)
            if len(q) > 2:
                out.append(hole(q))
    for a in (-1, 1):  # the corners of the solid plate are cut open
        for b in (-1, 1):
            p = [(cx + a * 17.8, cz + b * 17.8), (cx + a * 11.2, cz + b * 17.8), (cx + a * 17.8, cz + b * 11.2)]
            out.append(hole(p if a * b > 0 else p[::-1]))
    return out


def ring_holes():
    """Supply fan: three rings of slots between four crossed arms."""
    cx, cz, out = X(HUB[0]), Z(HUB[1]), []
    for r0, r1, arm in ((20.2, 25.0, 3.4), (28.6, 34.6, 3.6), (38.6, 45.2, 3.8)):
        for k in range(4):
            a0, a1 = math.radians(-61 + 90 * k), math.radians(-61 + 90 * (k + 1))
            p = []
            for r, rev in ((r1, False), (r0, True)):
                d = arm / 2 / r
                s = [a0 + d + (a1 - a0 - 2 * d) * i / 6 for i in range(7)]
                p += [(cx + r * math.cos(t), cz + r * math.sin(t)) for t in (reversed(s) if rev else s)]
            out.append(hole(ports.rounded(p, 1.2, 1) if r0 > 25 else p))
    return out


def dee(u, z):
    """Opening of a PS/2 socket's steel shroud: round to the left, square to the right."""
    return [
        (X(u) - 6.3, Z(z) - 6.4),
        *[(X(u) + 6.7 * math.cos(math.radians(a)), Z(z) + 6.7 * math.sin(math.radians(a))) for a in range(-80, 81, 16)],
        (X(u) - 6.3, Z(z) + 6.4),
    ]


DIAG = [(-0.3 + 3.8 * i, 188.4) for i in range(4)]  # A to D


def port_holes():
    out = [hole(dee(u, z)) for u, z in PS2]
    out += [hole(rr(u, 270.8, 7.0, 14.6, 0.4)) for u in USB]
    out += [hole(ports.circle(0.95, 12, X(u), Z(z))) for u, z in DIAG]
    return out


JACKS = ((3.7, 179.2), (3.7, 166.9), (3.7, 154.9))


def sheet(m):
    """The steel rear wall, one plate with everything punched in it."""
    s = m["steel"]
    body = [
        (X(131), Z(0)),
        (X(-24), Z(0)),
        (X(-24), Z(318)),
        (X(33.6), Z(318)),
        (X(33.6), Z(402)),
        (X(136), Z(402)),
        (X(136), Z(300)),
        (X(131), Z(300)),
    ]
    ob = geo.prism("sheet", body, "y", F - 1.2, F, s)
    cuts = [*port_holes(), *(hole(ports.circle(4.7, 18, X(u), Z(z))) for u, z in JACKS)]
    cuts += [hole(rr(57.9, 301.5, 7, 3.2, 1.5, 3)), hole(rr(101, 212, 5, 6, 0.3))]
    cuts += [hole(rr(u, z, 12.5, 8.2, 4.05, 3)) for u, z in ((43, 286.7), (42.1, 216.5))]
    cuts += [
        hole(
            [
                (X(108), Z(z - 7.2)),
                (X(7 if i else -0.5), Z(z - 7.2)),
                (X(7 if i else -0.5), Z(z + 7.2)),
                (X(108), Z(z + 7.2)),
            ]
        )
        for i, z in enumerate(SLOTS)
    ]
    geo.cut(ob, cuts, s)
    geo.cut(ob, fan_holes(), s)
    geo.cut(ob, ring_holes(), s)
    geo.shade(ob, math.radians(30))
    return ob


def behind(m, arts):
    """What shows through the punchings: darkness, the case fan's motor label and wires."""
    out = [geo.box("fill_ports", (44, 0.6, 156), (X(13), F - 9, Z(146)), m["void"], 0)]
    x, z = X(FAN[0]), Z(FAN[1])
    out.append(
        ports.plate("fill_label", ports.circle(21.5, 30), x, z + 2, F - 11, m["plate"], arts["fanlabel"][0], (44, 44))
    )
    out.append(
        ports.turned(
            "fill_hub",
            [(ports.circle(25, 30), F - 16), (ports.circle(25, 30), F - 11.6), (ports.circle(21.5, 30), F - 11.2)],
            m["black"],
            x,
            z + 2,
        )
    )
    for i, c in enumerate(("red", "vgablue", "red")):
        out.append(
            geo.tube(
                "fill_wire",
                [(X(60 + 2 * i), F - 12, Z(296)), (X(63 + 2 * i), F - 9, Z(284)), (X(70 + 2 * i), F - 10, Z(270))],
                0.8,
                m[c],
                4,
                3,
            )
        )
        out.append(
            geo.tube(
                "fill_wire",
                [(X(56 + 2 * i), F - 12, Z(390)), (X(64 + 2 * i), F - 10, Z(362)), (X(58 + 2 * i), F - 13, Z(330))],
                0.9,
                m[c],
                4,
                3,
            )
        )
    for o in out:
        if o.name.startswith("fill_wire"):
            o.vertex_groups.new(name="wires").add(range(len(o.data.vertices)), 1.0, "REPLACE")
    return out


def upright(obs, u, z):
    """Connectors are built lying down; here they stand, long row to the viewer's right."""
    return [geo.move(o, (0, 0, 0), (0, -90, 0), (X(u), F, Z(z))) for o in obs]


def flange(m, n, u, z, y):
    """Steel mounting plate of an upright D connector, its ends drawn in round the jack posts."""
    w, _h, s = ports.DSUB[n]
    a, b = w / 2 + 3.2, s / 2 + 4.0
    p = [(b - 1.5, -3.6), (b, -2), (b, 2), (b - 1.5, 3.6), (a + 0.6, 3.6), (a - 3.0, 6.4), (-a + 3.0, 6.4), (-a - 0.6, 3.6), (-b + 1.5, 3.6), (-b, 2), (-b, -2), (-b + 1.5, -3.6),
         (-a - 0.6, -3.6), (-a + 3.0, -6.4), (a - 3.0, -6.4), (a + 0.6, -3.6)]  # fmt: skip
    pts = [(X(u) + q, Z(z) + r) for q, r in p]
    k = geo.prism("shade", [(X(u) + q * 1.012, Z(z) + r * 1.07) for q, r in p], "y", y - 0.3, y + 0.06, m["dark"])
    return [k, geo.prism("flange", pts, "y", y - 0.2, y + 0.35, m["shiny"])]


def shield(m, arts):
    """Port label with its sockets, audio bands, game port and spring fingers."""
    u0, u1, z0, z1 = lab.LABEL
    y, th = F, 0.4
    pl_ = [(X(u1), Z(189.5)), (X(17.2), Z(189.5)), (X(17.2), Z(z0)), (X(u0), Z(z0)), (X(u0), Z(z1)), (X(u1), Z(z1))]
    ob = geo.prism("label", pl_, "y", y - 0.1, y + th, m["steel"])
    geo.cut(ob, port_holes(), m["steel"])
    out = [printed(ob, arts["ports"][0], (X(u1), X(u0), Z(z0), Z(z1)), m["plate"], True)]
    a0, a1, b0, b1 = lab.AUDIO
    ob = geo.prism(
        "audio", [(X(a1), Z(b0)), (X(a0), Z(b0)), (X(a0), Z(b1)), (X(a1), Z(b1))], "y", y - 0.1, y + th, m["steel"]
    )
    geo.cut(ob, [hole(ports.circle(4.7, 18, X(u), Z(z))) for u, z in JACKS], m["steel"])
    out.append(printed(ob, arts["audio"][0], (X(a1), X(a0), Z(b0), Z(b1)), m["plate"]))
    mm = {**m, "steel": m["shiny"], "print": m["plate"]}
    for u, z in PS2:
        d = dee(u, z)
        out.append(geo.loft("shroud", [geo.xz(d, y + 0.7), geo.xz([(X(u) + (a - X(u)) * 0.93, Z(z) + (b - Z(z)) * 0.93) for a, b in d], y + 0.7),
                                       geo.xz([(X(u) + (a - X(u)) * 0.9, Z(z) + (b - Z(z)) * 0.9) for a, b in d], y - 2.2)], m["shiny"], False, True))  # fmt: skip
        n = 18
        ring = [
            (ports.circle(5.2, n), y - 2.1),
            (ports.circle(5.2, n), y - 0.1),
            (ports.circle(4.7, n), y + 0.2),
            (ports.circle(4.5, n), y - 0.2),
        ]
        out.append(ports.turned("sock", ring, m["black"], X(u), Z(z)))
        out.append(
            ports.plate("sockf", ports.circle(4.55, n), X(u), Z(z), y - 0.2, m["plate"], arts["minidin"][0], (9.2, 9.2))
        )
    for u in USB:
        w, h = 5.7, 13.4
        o = [
            (rr(u, 270.8, w + 1.1, h + 1.1, 0.5), y - 3.6),
            (rr(u, 270.8, w + 1.1, h + 1.1, 0.5), y + 0.8),
            (rr(u, 270.8, w, h, 0.3), y + 0.8),
            (rr(u, 270.8, w, h, 0.3), y - 4.1),
        ]
        out.append(geo.loft("usb", [geo.xz(p, q) for p, q in o], m["shiny"], False, False))
        out.append(ports.plate("usbf", geo.rrect(w, h, 0.3, 1), X(u), Z(270.8), y - 4.0, m["void"]))
        out.append(geo.box("tongue", (2.0, 3.9, 11.6), (X(u) - 1.0, y - 2.0, Z(270.8) - 5.8), m["white"], 0.2, 1))
        for i in range(4):
            out.append(geo.box("pin", (0.2, 3.4, 1.1), (X(u) + 0.08, y - 2.1, Z(265.6) + 2.55 * i), m["gold"], 0))
    for n, u, z, art_name, male in (
        (9, 4.0, 243.1, None, True),
        (25, 23.1, 225.2, "db25", False),
        (15, 23.5, 168.4, "da15", False),
    ):
        f = flange(m, n, u, z, y + (th if n != 15 else 0))
        c = ports.dsub(mm, arts, n, X(u), Z(z), y + 0.5, art_name, male)
        out += upright(f + c, u, z)
    for i, (u, z) in enumerate(DIAG):  # a little sunk behind the label
        out += live.tag(
            f"lamp_diag_{i}", geo.cylinder("diag", 1.0, y - 2.5, y + 0.15, "y", m["diagoff"], (X(u), Z(z)), 12)
        )
    for u, z in JACKS:
        out += ports.jack({"black": m["void"], "j": m["black"]}, X(u), Z(z), y - 0.4, 4.5, 1.85, 1.3, "j")
    for z in (291, 244.5, 206, 154.5):  # spring fingers of the shield hooked over the sheet
        out.append(geo.box("clip", (3.2, 1.2, 3.0), (X(33.6), y + 0.1, Z(z) - 1.5), m["shiny"], 0.4, 1))
        out.append(geo.box("clipd", (1.1, 0.5, 5.4), (X(33.2), y - 0.1, Z(z) - 2.7), m["void"], 0))
    out.append(geo.box("edge", (0.7, 0.3, 152), (X(33.0), y - 0.1, Z(148.6)), m["void"], 0))
    return out


def slots(m, arts):
    s, out = m["steel"], []
    dec = m["decal"]
    for i, z in enumerate(SLOTS):
        card = i in (1, 5)
        a = 0.2 if i == 0 else 8.0
        w, mat = 106.6 - a, m["bracket"] if card else s
        xm = X(a + w / 2)
        out.append(geo.box("cover", (w, 0.9, 13.5), (xm, F - 0.95, Z(z) - 6.75), mat, 0))
        if not card:
            for q in (-4.3, 4.3):
                out.append(geo.box("bead", (w - 21, 1.5, 1.7), (xm - 1, F - 0.55, Z(z + q) - 0.85), s, 0.6, 1))
        # the raised bridge above every opening, with the nick in its middle
        zr = z + 10.4
        n = 8
        sec = [(math.cos(math.pi * k / n), math.sin(math.pi * k / n)) for k in range(n + 1)]
        loops = []
        for u, k in ((-1.5, 0.35), (0.2, 0.85), (2.5, 1.0), (103, 1.0), (106, 1.0)):
            loops.append(
                [geo.Vector((X(u), F - 0.2 + 2.0 * k * b, Z(zr) + 2.75 * (0.6 + 0.4 * k) * c)) for c, b in sec]
            )
        r = geo.loft("bridge", loops, s)
        geo.shade(r, math.radians(50))
        out.append(r)
        rc, asp = arts["nick"]
        out.append(geo.decal("d_nick", 5, 3, (X(52), F + 1.92, Z(zr)), (-1, 0, 0), (0, 0, 1), dec, rc))
        # end of the bracket screw, driven in from the side
        prof = [(0.8, 101.6), *[(1.65 if k % 2 else 1.2, 102.2 + 0.9 * k) for k in range(4)]]
        out.append(
            geo.loft(
                "thread",
                [[geo.Vector((X(u), F + 1.4 + b, Z(zr - 2.6) + a)) for a, b in ports.circle(q, 6)] for q, u in prof],
                m["steelp"],
            )
        )
    return out


def cards(m, arts):
    """VGA receptacle of the graphics card and the modem's line socket."""
    mm = {**m, "steel": m["shiny"], "print": m["plate"]}
    x, z = X(VGA[0]), Z(VGA[1])
    y = F - 0.1
    out = [geo.prism("vflange", geo.rrect(20.6, 12.2, 3.2, 3, x, z), "y", y - 0.4, y + 0.5, m["shiny"])]
    out += ports.dsub(mm, arts, 15, x, z, y, "hd15", size=(16.9, 8.3, 24.99))
    k = 0.3
    for u, zz, w, h in ((92.5, VGA[1], 8.4, 10.6),):
        q = geo.rrect(w, h, 1, 2, X(u), Z(zz))
        out.append(geo.pipe("emb", [*q, q[0]], k, F - 0.05, m["bracket"], 4))
    jx, jz = X(76.7), Z(34.6)
    ob = geo.prism("rj11", geo.rrect(14, 9.8, 0.4, 1, jx, jz), "y", y - 0.2, y + 0.7, m["black"])
    out.append(ob)
    pts = [
        (-4.9, 3.4),
        (-4.9, -2.2),
        (-3.0, -2.2),
        (-3.0, -3.3),
        (-1.6, -3.3),
        (-1.6, -4.1),
        (1.6, -4.1),
        (1.6, -3.3),
        (3.0, -3.3),
        (3.0, -2.2),
        (4.9, -2.2),
        (4.9, 3.4),
    ]
    out.append(ports.plate("rjh", pts, jx, jz, y + 0.74, m["void"]))
    for i in range(4):
        out.append(geo.box("rjp", (0.45, 0.1, 1.9), (jx - 1.9 + 1.27 * i, y + 0.76, jz + 0.4), m["gold"], 0))
    q = [(-1.3, 1.2), (-1.3, -1.2), (0.2, -1.2), (1.5, 0), (0.2, 1.2), (-1.3, 1.2)]
    out.append(geo.pipe("emb", [(X(65.8) + a, jz + b) for a, b in q], 0.2, F - 0.05, m["bracket"], 4))
    return out


def supply(m, arts):
    """Painted end of the power supply: inlet, voltage slide, four screws; and the bracket under it."""
    y, p = F - 0.7, m["psu"]
    out = [geo.box("psu", (50.4, 1.0, 83), (X(8), y - 1.0, Z(318.4)), p, 0)]
    x, z = X(15), Z(377)
    o, i = ports.iec_outline(33.5, 27.5, 7.5, 1.2), ports.iec_outline(27.4, 21.0, 5.6, 1.2)
    w = ports.iec_outline(25.2, 18.6, 5.2, 1.0)
    out.append(
        ports.turned(
            "inlet",
            [
                (o, y - 0.6),
                (o, y + 2.0),
                (ports.iec_outline(32.6, 26.6, 7.2, 1.2), y + 2.6),
                (i, y + 2.6),
                (w, y + 1.6),
                (w, y - 0.45),
            ],
            m["black"],
            x,
            z,
        )
    )
    out.append(ports.plate("inletf", w, x, z, y - 0.3, m["void"]))
    for dx, dz, h in ((-7, 2.0, 4), (7, 2.0, 4), (0, -2.2, 4.6)):
        out.append(geo.box("blade", (1.9, 1.7, h), (x + dx, y + 0.4, z + dz - h / 2), m["shiny"], 0.3, 1))
    sx, sz = X(15.1), Z(354.5)
    out.append(geo.box("selframe", (25, 1.0, 13.2), (sx - 1, y + 0.3, sz - 7.2), m["cream"], 0.4, 1))
    out.append(cbm.plate(m, arts, "selector", 18, 8, (sx, y + 0.84, sz), (-1, 0, 0), (0, 0, 1)))
    for u, zz in ((-3, 355), (33 - 2.2, 355), (-5, 391.5), (33.6, 391.5)):
        out += screw(m, arts, X(u), Z(zz), y, 3.4, "copper")
    # bead and the two hooks of the bracket
    out.append(geo.box("bead", (37, 2.6, 6.2), (X(14.4), F - 0.4, Z(303.2)), m["steel"], 1.2, 2))
    for u in (8.6, 26.5):
        out.append(geo.box("hook", (13.5, 1.4, 5.4), (X(u), F + 0.3, Z(314.2)), m["steel"], 0.5, 1))
        out.append(ports.plate("hookd", geo.rrect(9.6, 1.9, 0.9, 2), X(u + 0.6), Z(316.6), F + 1.03, m["void"]))
    out.append(geo.box("step", (0.8, 1.0, 88), (X(33.9), F + 0.1, Z(319)), m["steel"], 0.3, 1))
    cx, cz = X(HUB[0]), Z(HUB[1])
    arc = [(cx + 47.4 * math.cos(math.radians(a)), cz + 47.4 * math.sin(math.radians(a))) for a in range(-75, 96, 9)]
    out.append(geo.pipe("rim", arc, 0.5, F, m["dark"], 4))
    out.append(geo.box("lip", (45, 2.2, 1.6), (X(85), F + 0.4, Z(309.6)), m["steel"], 0.4, 1))
    out.append(ports.plate("lipd", geo.rrect(43, 1.7, 0.4, 1), X(85), Z(308.6), F + 0.06, m["void"]))
    return out


def screw(m, arts, x, z, y, r, key, cross="cross"):
    n = 12
    ob = ports.turned(
        "screw",
        [(ports.circle(q, n), y + d) for q, d in ((r, -0.2), (r, 0.7), (r * 0.82, 1.5), (r * 0.5, 1.9))],
        m[key],
        x,
        z,
        False,
        True,
    )
    geo.shade(ob, math.radians(45))
    return [
        ob,
        geo.decal("d_cross", r * 1.35, r * 1.35, (x, y + 1.95, z), (-1, 0, 0), (0, 0, 1), m["decal"], arts[cross][0]),
    ]


def details(m, arts):
    """Push pins, lock slot, embossed field, tag label, case screw, thumbscrew and the base trim."""
    out, b = [], m["beige"]
    for u, z in ((43, 286.7), (42.1, 216.5)):
        x = X(u) + 1.6
        out.append(
            ports.turned(
                "pinhead",
                [(ports.circle(q, 18), F + d) for q, d in ((4.1, -1), (4.1, 1.4), (3.5, 2.1), (1.6, 2.3))],
                m["black"],
                x,
                Z(z),
                False,
                True,
            )
        )
        out.append(ports.plate("pinslot", geo.rrect(12.5, 8.2, 4.05, 4), X(u), Z(z), F - 0.5, m["dark"]))
    q = geo.rrect(9.6, 5.8, 2.8, 4, X(57.9), Z(301.5))
    out.append(geo.pipe("emb", [*q, q[0]], 0.7, F - 0.1, m["steel"], 5))
    r, asp = arts["lock"]
    out.append(geo.decal("d_lock", 5.4 * asp, 5.4, (X(70.5), F + 0.05, Z(301)), (-1, 0, 0), (0, 0, 1), m["decal"], r))
    q = geo.rrect(58.6, 53.1, 2.5, 3, X(69.7), Z(175.0))
    out.append(geo.pipe("emb", [*q, q[0]], 0.32, F - 0.08, m["steel"], 4))
    out.append(cbm.rounded(m, arts, "barcode", 36.5, 17.5, 1.4, (X(69), F + 0.08, Z(165)), (-1, 0, 0), (0, 0, 1)))
    out += screw(m, arts, X(-12), Z(122), F + 3.0, 3.9, "black", "cross")
    out.append(geo.cylinder("standoffb", 5.4, F - 1, F + 3, "y", m["dark"], (X(-12), Z(122)), 16))
    x, z = X(124.2), Z(187.8)
    out.append(geo.cylinder("shaft", 2.0, D - 1, D + 6.5, "y", m["brass"], (x, z), 12))
    n = 36

    def star(rr_, y, dent):
        return [
            geo.Vector(
                (
                    x + (rr_ - dent * (i % 2)) * math.cos(2 * math.pi * i / n),
                    y,
                    z + (rr_ - dent * (i % 2)) * math.sin(2 * math.pi * i / n),
                )
            )
            for i in range(n)
        ]

    k = geo.loft(
        "thumb",
        [
            star(5.2, D + 6, 0),
            star(6.8, D + 6.2, 0.45),
            star(6.8, D + 12.6, 0.45),
            star(6.0, D + 13.2, 0),
            star(4.6, D + 13.2, 0),
        ],
        m["knobc"],
        True,
        True,
    )
    out.append(k)
    hexa = ports.circle(2.5, 6)
    out.append(ports.plate("hex", hexa, x, z, D + 13.24, m["groove"]))
    out.append(
        ports.turned(
            "hexr",
            [(ports.circle(2.9, 6), D + 13.2), (ports.circle(2.7, 6), D + 13.7), (ports.circle(2.4, 6), D + 13.2)],
            m["knobc"],
            x,
            z,
        )
    )
    # moulded base trim under the sheet, its foot block and the cover's latch
    out.append(geo.box("trim", (116, 32.5, 13.5), (X(54), D - 17.25, 13.4), b, 1.4, 2))
    out.append(geo.box("trimb", (21, 33, 19), (X(121.5), D - 16.5, 3.5), b, 1.6, 2))
    return out


def latch(m):
    """The part of the cover that hooks into the foot; it goes with the cover."""
    return [geo.box("latch", (12.6, 22, 24), (X(139.6), D - 11, 3.0), m["beige"], 1.6, 2)]


def panel(m, arts):
    return [
        sheet(m),
        *behind(m, arts),
        *shield(m, arts),
        *slots(m, arts),
        *cards(m, arts),
        *supply(m, arts),
        *details(m, arts),
    ]


# --- plugs -----------------------------------------------------------------


def ps2_plug(m, arts, u, z, key):
    """Moulded mini-DIN plug, seated. The mouse's is one smooth barrel, the keyboard's steps up half way."""
    x, zz, y = X(u), Z(z), F + 0.6
    if key == "teal":
        s = [(10.6, 10.6, 5.3, y), (10.6, 10.6, 5.3, y + 1.5), (12.2, 12.2, 6, y + 2.2), (12.4, 12.4, 6, y + 9), (12.0, 12.0, 6, y + 9.4), (12.0, 12.0, 6, y + 10.2), (12.4, 12.4, 6, y + 10.6),
             (12.6, 12.6, 6, y + 26), (11.6, 11.6, 5.8, y + 30), (9.0, 9.0, 4.5, y + 32.6), (6.0, 6.0, 3, y + 33.4)]  # fmt: skip
    else:
        s = [
            (10.8, 10.8, 5.4, y),
            (11.2, 11.2, 5.6, y + 0.8),
            (11.4, 11.4, 5.7, y + 11),
            (13.8, 13.0, 5.0, y + 12),
            (14.0, 13.2, 5.0, y + 27),
            (12.6, 12.0, 5.0, y + 29.4),
            (7.4, 7.4, 3.7, y + 30.2),
            (6.4, 6.4, 3.2, y + 36),
        ]
    loops = [geo.xz(geo.rrect(w, h, min(r, w * 0.495, h * 0.495), 3, x, zz), yy) for w, h, r, yy in s]
    ob = geo.loft("plug", loops, m[key], True, True)
    geo.shade(ob, math.radians(32))
    out = [ob, geo.cylinder("tip", 4.6, y - 1.5, y + 0.5, "y", m["shiny"], (x, zz), 16)]
    if key == "teal":
        out.append(
            geo.decal("d_plug", 9, 6.3, (x, y + 19, zz + 6.33), (0, 1, 0), (1, 0, 0), m["decal"], arts["plugmark"][0])
        )
    return out, (x, y + s[-1][3] - y - 0.6, zz)


def vga_plug(m):
    x, z, y = X(VGA[0]), Z(VGA[1]), F + 0.2
    s = [
        (30.4, 14.6, 2.6, 5.4),
        (31.4, 15.6, 3.2, 6.2),
        (31.4, 15.6, 3.2, 24),
        (30.0, 14.6, 3.6, 26.6),
        (17.5, 13.6, 5.5, 28.6),
        (15, 13, 6, 33),
    ]
    s += [
        (q, q, q / 2, 33.4 + d)
        for q, d in (
            (12.4, 0),
            (12.4, 2.4),
            (10.8, 2.7),
            (10.8, 3.7),
            (12.0, 4.0),
            (12.0, 6.4),
            (10.4, 6.7),
            (10.4, 7.7),
            (11.4, 8),
            (11.4, 10.4),
            (9.4, 10.8),
        )
    ]
    ob = geo.loft(
        "vplug",
        [geo.xz(geo.rrect(w, h, min(r, w * 0.495, h * 0.495), 4, x, z), y + d) for w, h, r, d in s],
        m["vgablue"],
    )
    geo.shade(ob, math.radians(34))
    out = [ob, geo.box("vnose", (17.6, 5.4, 8.8), (x, y + 2.9, z - 4.4), m["shiny"], 0.6, 1)]
    for q in (-1, 1):  # knurled thumbscrews
        n = 20
        star = [
            [
                geo.Vector(
                    (
                        x + q * 12.5 + (rr_ - 0.35 * (i % 2)) * math.cos(2 * math.pi * i / n),
                        y + d,
                        z + (rr_ - 0.35 * (i % 2)) * math.sin(2 * math.pi * i / n),
                    )
                )
                for i in range(n)
            ]
            for rr_, d in ((3.3, 23), (3.3, 37), (2.5, 37.8))
        ]
        out.append(geo.loft("vthumb", star, m["vgablue"], False, True))
        out.append(geo.cylinder("vscrew", 1.4, y + 2.6, y + 7, "y", m["shiny"], (x + q * 12.5, z), 8))
    return out, (x, y + 43.4, z)


__all__ = ["latch", "panel", "ps2_plug", "vga_plug"]
