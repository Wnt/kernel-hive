"""Rear of the Archimedes 310: moulded bezel, the three plates, connectors, power supply face.

Case frame of arc310_unit.py. Everything looks towards +Y, so the viewer has +x on the left. Positions
were read off a square view computed from photographs 198715282909/06.jpg and /07.jpg.
"""

import math

import geo
import ports
from commodore import paint, plate
from parts import mark

from machines import arc310_art as print_art
from machines import arc310_unit as unit

D, HW = unit.D, unit.HW
R, UP = (-1, 0, 0), (0, 0, 1)
PF = D - 1.2  # face of the plates
SF = D - 5.0  # face of the power supply
A = (-85.8, 171.2, 8.9, 87.9)  # opening for the plates
B = (-165.9, -95.6, 17.2, 81.7)  # window over the power supply
RGB, SERIAL, PRINTER = (93.8, 20.6), (43.6, 20.4), (-17.6, 19.6)
HEAD, MONO = (139.6, 18.4), (121.2, 22.6)
INLET, OUTLET, SWITCH = (-117.3, 36.6), (-117.2, 63.0), (-151.4, 65.6)


def block(x0, x1, z0, z1, y0, y1, mat, r=0.0):
    return geo.box("b", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)


def bezel(m):
    """Cream rear moulding: a deep frame with two openings and a ribbed strip above and below the window."""
    k = m["cream"]
    w = HW - 0.2
    pts = [(w - 2, 0), (w, 2), (w, 22.4), (w - 0.6, 24.2), (w - 4.2, 27.4), (w - 4.2, 90.6)]
    ob = geo.prism("rearbezel", [*pts, *[(-a, b) for a, b in pts[::-1]]], "y", 393.6, D, k, 0.6, 2)
    geo.cut(ob, [block(*A, 380, 420, None)], k)
    geo.cut(ob, [block(*B, 380, 420, None, 0.4)], k)
    # shallow steps that frame window and strips, as in the photograph
    geo.cut(ob, [block(-172.0, -171.4, 9.5, 88, D - 0.7, D + 3, None), block(-86.6, -86.0 + 0.1, 9.5, 88, D - 0.9, D + 3, None)], k)
    x0, x1 = -165.6, -95.9
    geo.cut(ob, [block(x0, x1, 82.7, 87.3, D - 0.9, D + 3, None), block(x0, x1, 9.9, 16.2, D - 0.9, D + 3, None)], k)
    for x in unit.RECESS:  # foot of the lid's screw recesses
        w = unit.recess(x, 99, 0.12)
        geo.cut(ob, [geo.prism("s", w, "y", D - 5.6, D + 4, None)], k)
    out = [ob]
    for z0, z1 in ((82.7, 87.3), (9.9, 16.2)):
        prof, x = [], x0
        while x < x1 - 1.5:
            prof += [(x + 0.1, D - 0.86), (x + 0.42, D - 0.1), (x + 1.5, D - 0.1), (x + 1.82, D - 0.86)]
            x += 1.94
        ring = [*prof, (x1, D - 1.4), (x0, D - 1.4)]
        out.append(geo.loft("rearribs", [[geo.Vector((a, b, z)) for a, b in ring] for z in (z0, z1)], k, False, False))
    return out


def plates(m, arts):
    """Two blank expansion plates and the connector plate, each held by a screw at both ends."""
    x0, x1 = A[0] + 0.3, A[1] - 0.4
    out = []
    for z0, z1 in ((62.7, 87.5), (37.0, 62.3), (9.2, 36.6)):
        out.append(block(x0, x1, z0, z1, PF - 1.5, PF, m["lid"], 0.3))
        for x in (168.0, -83.0):
            out += ports.screw(m, arts, x, {62.7: 70.3, 37.0: 44.3, 9.2: 18.4}[z0], PF, 3.0, 2.0)
    low = out[-5]
    holes = [geo.cylinder("s", 6.2, PF - 9, PF + 5, "y", None, c, 28) for c in (HEAD, MONO)]
    holes += [block(c[0] - w / 2, c[0] + w / 2, c[1] - 6.6, c[1] + 6.2, PF - 9, PF + 5, None) for c, w in ((RGB, 20.4), (SERIAL, 20.4), (PRINTER, 42.4))]
    geo.cut(low, holes, m["lid"])
    # behind the holes: the dark inside, as a sheet of its own
    out.append(block(-60, 150, 11, 34, PF - 12.4, PF - 11.4, m["void"]))
    out[-1].name = "fill_ports"
    for (cx, cz), n, name in ((RGB, 9, "de9f"), (SERIAL, 9, None), (PRINTER, 25, "db25f")):
        w, h, sp = ports.DSUB[n]
        flange = geo.prism("flange", geo.rrect(sp + 6, 12.6, 1.5, 2, cx, cz), "y", PF - 2.6, PF - 1.8, m["steel"])
        out.append(flange)
        sub = ports.dsub(m, arts, n, cx, cz, PF - 1.8, name, male=name is None, posts=False)
        paint(sub[0], m["dark"], lambda f, me=sub[0].data: min(me.vertices[v].co.y for v in f.vertices) < PF - 2.2)  # inside of the shell
        out += sub
        for s in (-1, 1):
            c = ports.circle
            p = [(c(2.6, 10), PF - 1.8), (c(2.6, 10), PF + 5.6), (c(2.1, 10), PF + 6.2), (c(1.3, 10), PF + 6.2), (c(1.3, 10), PF + 3)]
            out.append(ports.turned("jackpost", p, m["steel"], cx + s * sp / 2, cz, False, True))
    # 3.5 mm jack and phono socket stand behind the plate, in round holes
    x, z = HEAD
    c = ports.circle
    out.append(ports.turned("hjack", [(c(5.6, 15), PF - 6), (c(5.6, 15), PF - 5.4), (c(3.3, 15), PF - 5.4), (c(3.3, 15), PF - 0.6), (c(2.9, 15), PF - 0.2), (c(1.8, 15), PF - 0.2), (c(1.8, 15), PF - 6)],
                            m["steel"], x, z, False, False))  # fmt: skip
    ob = out[-1]  # black body with a bright collar round the hole
    paint(ob, m["black"], lambda f: max(math.hypot(ob.data.vertices[v].co.x - HEAD[0], ob.data.vertices[v].co.z - HEAD[1]) for v in f.vertices) > 3.5)
    paint(ob, m["dark"], lambda f: max(math.hypot(ob.data.vertices[v].co.x - HEAD[0], ob.data.vertices[v].co.z - HEAD[1]) for v in f.vertices) < 2.0)
    out.append(ports.plate("hhole", c(1.8, 16), x, z, PF - 5, m["void"]))
    out.append(ports.plate("hback", c(7.5, 20), x, z, PF - 6.1, m["black"]))
    x, z = MONO
    # its bright seat fills the hole just behind the plate, the insulator is pale
    out.append(ports.turned("phono", [(c(6.1, 15), PF - 2), (c(6.1, 15), PF - 0.9), (c(4.15, 15), PF - 0.9), (c(4.15, 15), PF + 2.4), (c(3.8, 15), PF + 2.8), (c(3.35, 15), PF + 2.8), (c(3.35, 15), PF - 4)],
                            m["steel"], x, z, False, False))  # fmt: skip
    out.append(ports.turned("phonoin", [(c(3.3, 12), PF + 1.8), (c(1.7, 12), PF + 1.8), (c(1.7, 12), PF - 3)], m["white"], x, z, False, True))
    out.append(ports.plate("phhole", c(1.75, 12), x, z, PF + 0.4, m["void"]))
    out.append(ports.plate("phback", c(7.5, 20), x, z, PF - 6.1, m["black"]))
    y = PF + 0.06
    for n, tx, tz, h in (("t_head", 139.0, 32.0, 0), ("t_ohm", 139.6, 28.0, 0), ("t_mono", 120.8, 12.9, 0), ("t_rgb", 93.2, 32.9, 0), ("t_rs", 43.4, 32.6, 0), ("t_par", -18.4, 31.6, 0)):
        rect, asp = arts[n]
        w = {"t_head": 24.8, "t_ohm": 6.9, "t_mono": 24.0, "t_rgb": 28.7, "t_rs": 9.7, "t_par": 34.8}[n]
        out.append(geo.decal("d_" + n, w, w / asp, (tx, y, tz), R, UP, m["decal"], rect))
    out.append(plate(m, arts, "sticker", 28.6, 23.4, (-64.6, y, 21.6), R, UP))
    return out


def coupler(m, x, z, male, y=SF):
    """IEC 60320 socket in its black housing: the C14 inlet with pins, or the C13 outlet with its tongue."""
    w, h, ch = (29.0, 21.6, 2.4) if male else (30.6, 24.0, 6.6)
    ow, oh, oc = (24.0, 16.2, 4.2) if male else (26.6, 19.0, 4.6)
    body = geo.prism("iec", [(x + a, z + b) for a, b in ports.iec_outline(w, h, ch, 2.4, not male)], "y", y - 14, y + 1.6, m["socket"], 0.6, 2)
    well = [(x + a, z + b) for a, b in ports.iec_outline(ow, oh, oc, 1.6, not male)]
    geo.cut(body, [geo.prism("s", well, "y", y - 12.6, y + 6, None)], m["dark"])
    if male:
        return [body, *ports.blades(m, x, z, y + 3.0, down=False)]
    tongue = geo.prism("tongue", [(x + a, z + b) for a, b in ports.iec_outline(21.4, 13.6, 3.6, 1.4, True)], "y", y - 13, y + 0.2, m["socket"], 0.5, 1)
    geo.cut(tongue, [geo.box("s", (2.4, 14, 4.8), (x + dx, y, z + dz - 2.4), None, 0) for dx, dz in ((-7, 2.0), (7, 2.0), (0, -2.0))], m["void"])
    return [body, tongue]


def supply(m, arts):
    """Grey-white plate of the power supply behind the window: outlet above, inlet below, mains switch."""
    x0, x1, z0, z1 = B[0] - 3, B[1] + 3, B[2] - 3, B[3] + 3
    sheet = block(x0, x1, z0, z1, SF - 1, SF, m["psu"])
    for (x, z), male in ((OUTLET, False), (INLET, True)):  # the housings below cover the edges of these holes
        hole = [(x + a, z + b) for a, b in ports.iec_outline(27.4, 19.8, 5.0, 1.6, not male)]
        geo.cut(sheet, [geo.prism("s", hole, "y", SF - 9, SF + 5, None)], m["psu"])
    out = [sheet]
    out += coupler(m, *OUTLET, False) + coupler(m, *INLET, True)
    x, z = SWITCH
    out.append(geo.box("swframe", (23, 15, 20.6), (x, SF - 5.5, z - 10.3), m["socket"], 0.8, 2))
    pad = geo.prism("rocker", [(SF - 3, z + 9), (SF + 5.0, z + 9), (SF + 2.4, z - 9), (SF - 3, z - 9)], "x", x - 8.6, x + 10.2, m["socket"], 0.5, 2)
    out.append(pad)
    rect = arts["rocker"][0]
    out.append(geo.decal("d_rocker", 23, 20.5, (x, SF + 3.78, z), R, (0, 0.1444, 1), m["decal"], rect))
    for cx, cz in ((-98.4, 63.2), (-135.2, 63.8), (-98.0, 36.0), (-134.8, 36.6)):
        out += ports.screw(m, arts, cx, cz, SF, 1.6, 0.6, "tin", 10)
    for n, (a, b, c, d) in print_art.SUPPLY.items():  # its sheet starts at x -95.2, z 81.9
        out.append(mark(m, arts, n, d - b, (-95.2 - (a + c) / 2, SF + 0.05, 81.9 - (b + d) / 2), R, UP))
    return out


def rear(m, arts):
    return bezel(m) + plates(m, arts) + supply(m, arts)
