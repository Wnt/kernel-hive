"""Deskpro EN SFF, rear: supply panel, card slots, connector panel with its ledge, latch corner. Unit frame of
deskproen_case.py. Positions are written as a viewer behind the machine reads them (x to the viewer's right) and
turned round by X(). Standard connector sizes come from ports.py.
"""

import geo
import parts
import ports

from machines.deskproen_art import IO, IO_H, IO_W
from machines.deskproen_case import D, H

BACK = D - 1.6  # faces of the supply panel and of the slot bracket
IOY = 351.0  # connector panel, sunk
SLOT = 350.0  # blank slot covers
IOZ = 13.4  # middle line of the D-shaped connectors


def X(v):
    return -v


def rect(x0, x1, z0, z1, r=0.3, seg=1):
    return geo.rrect(x1 - x0, z1 - z0, r, seg, X((x0 + x1) / 2), (z0 + z1) / 2)


def panel(name, x0, x1, z0, z1, y, mat, t=1.0, r=0.3):
    """Sheet facing the rear at depth y."""
    return geo.prism(name, rect(x0, x1, z0, z1, r), "y", y - t, y, mat)


def hole(x0, x1, z0, z1, r=0.3, seg=1):
    return geo.prism("c", rect(x0, x1, z0, z1, r, seg), "y", 330, 390, None)


def supply(m, arts):
    """Panel of the power supply with its folded edge, louvres, inlet, voltage switch and label."""
    y, p = BACK, m["psu"]
    ob = panel("psu", -154.6, 11.7, 24.4, H - 1.8, y, p)
    geo.cut(ob, [hole(-134.2, -121.2, 63.0, 69.0), hole(-140.4, -111.6, 36.6, 58.6, 1.5, 2)], m["black"])
    geo.cut(ob, [hole(-124, -110.5, 23, 28.6)], p)
    out = [ob, geo.box("psuside", (1.0, 24, 62), (X(11.2), y - 12, 24.4), p, 0.3, 1), geo.box("psufloor", (120, 24, 1.0), (X(-48.5), y - 12.4, 24.4), p, 0.3, 1)]
    for a, b in ((-99.6, -51.4), (-43.6, 3.6)):
        for i in range(10):
            z = 78.2 - 5.3 * i  # lower, open edge: the metal bulges out towards it
            half = lambda s, e: [(e + s * q, d, z + h) for q, d, h in ((1.6, 0.0, 4.5), (0.3, 0.0, 3.3), (0.0, 0.0, -0.1))]  # noqa: E731
            bulge = lambda s, e: [(e + s * q, d, z + h) for q, d, h in ((3.0, 0.4, 3.7), (1.7, 1.0, 2.2), (2.4, 1.8, 0.0))]  # noqa: E731
            base, f = ([geo.Vector((X(q), y + d - 0.1, zz)) for q, d, zz in [*g(1, a), *reversed(g(-1, b))]] for g in (half, bulge))
            f.insert(3, geo.Vector((X(a + 9), y + 2.4, z)))  # pressed out with ends that taper and round off
            f.insert(4, geo.Vector((X(b - 9), y + 2.4, z)))
            base.insert(3, geo.Vector((X(a + 9), y - 0.1, z - 0.1)))
            base.insert(4, geo.Vector((X(b - 9), y - 0.1, z - 0.1)))
            ob = geo.loft("louvre", [base, f], p, False, True)
            geo.shade(ob, 0.6)
            out.append(ob)
            out.append(geo.box("louvregap", (b - a - 6, 0.3, 0.6), (X((a + b) / 2), y + 0.1, z - 0.6), m["void"], 0))
    # inlet C14: black frame, deep well, chamfered corners below
    cx, cz = X(-126.0), 47.6
    s = [(geo.rrect(28.4, 21.6, 2.6, 2, cx, cz), y - 1), (geo.rrect(28.4, 21.6, 2.6, 2, cx, cz), y + 1.2), (geo.rrect(27.4, 20.6, 2.4, 2, cx, cz), y + 1.8)]
    well = ports.at(ports.iec_outline(24.4, 16.6, 5.0), cx, cz)
    ring = geo.prism("inlet", s[1][0], "y", y - 1, y + 1.8, m["black"], 0.5, 1)
    geo.cut(ring, [geo.prism("c", well, "y", y - 6, y + 6, None)], m["black"])
    out.append(ring)
    out.append(geo.loft("inletwell", [geo.xz(well, y + 0.5), geo.xz(well, y - 15)], m["black"], False, True))
    out += ports.blades(m, cx, cz, y)
    out.append(geo.box("vsel", (13.4, 2, 6.6), (X(-127.7), y - 2.6, 62.7), m["switch"], 0.2, 1))
    out.append(geo.box("vselknob", (4.0, 1.4, 5.4), (X(-123.8), y - 1.2, 63.3), m["switch"], 0.4, 1))
    out.append(parts.wide(m, arts, "v230", 5.6, (X(-131.0), y - 1.5, 65.9), (0, 0, -1), (-1, 0, 0)))
    for x, z in ((-144.8, 65.8), (-110.6, 65.7), (-145.4, 47.4), (-106.4, 47.4)):
        out += ports.screw(m, arts, X(x), z, y, 3.0, 1.5, n=20)
    out.append(parts.wide(m, arts, "psu", 39.4, (X(-130.4), y + 0.12, 78.0), (-1, 0, 0)))
    out.append(parts.wide(m, arts, "earth", 6.8, (X(-104.0), y + 0.12, 35.2), (-1, 0, 0)))
    return out


def slots(m, arts):
    """Bracket with three square windows, three blank covers, the column at the right and the roof over the connectors."""
    z, out = m["zinc"], []
    br = panel("slotbar", 12.6, 31.8, 27.2, 84.6, BACK, z)
    geo.cut(br, [hole(22.2, 27.2, c - 3.0, c + 3.0) for c in (75.6, 53.0, 31.4)], m["void"])
    out += [br, geo.box("barside", (1.0, 19, 57.4), (X(31.4), BACK - 9.6, 27.2), z, 0.3, 1)]
    out.append(panel("slotback", 31.8, 146.5, 27.4, H - 2.0, SLOT, z))
    for i, c in enumerate((79.0, 58.7, 38.4)):
        out.append(geo.prism("cover", geo.rrect(103 - i * 0.6, 12.6, [0.4, 0.4, 2.2, 2.2], 2, X(84.0), c), "y", SLOT - 0.4, SLOT + 1.0, z, 0.3, 1))
        out.append(geo.box("hook", (5.4, 1.6, 0.8), (X(71.8), SLOT + 0.7, c - 10.4), m["steel"], 0.3, 1))
        out.append(ports.turned("thread", [(ports.circle(1.7 - 0.35 * (k % 2), 8), SLOT + k * 0.8) for k in range(4)], m["steel"], X(34.6), c - 10.6, False, True))
        out.append(geo.box("notch", (6.5, 1.4, 9.6), (X(141), SLOT + 0.5, c - 7.6), z, 0.6, 1))
    out.append(geo.box("slotroof", (134, 19, 1.0), (X(79), BACK - 9.6, H - 2.4), z, 0.3, 1))
    out.append(panel("column", 144.2, 152.6, 16.4, H - 3, BACK - 0.4, z, 1.0, 1.0))
    out.append(geo.box("columnside", (1.0, 19, 68), (X(144.6), BACK - 10, 16.4), z, 0.3, 1))
    return out


def slotted(x, half, z=IOZ, h=11.6):
    """Opening with round ends for a D-shaped connector and its two posts."""
    return geo.prism("c", geo.rrect(2 * half, h, h / 2 - 0.05, 5, X(x), z), "y", 330, 390, None)


def io(m, arts):
    """Connector panel, sunk 18 mm behind the rear edge, and the ledge with the printed strip in front of it."""
    y, z = IOY, m["zinc"]
    ob = panel("iopanel", -105, 141.0, 1.0, 27.2, y, z)
    cuts = [slotted(IO["a"], 17.2), slotted(IO["lpt"], 28.6), slotted(IO["b"], 17.2), slotted(IO["vga"], 17.2)]
    cuts += [hole(IO["lan"] - 8.0, IO["lan"] + 8.0, 7.0, 20.8)]
    cuts += [hole(IO["usb"] - 7.1, IO["usb"] + 7.1, c - 2.9, c + 2.9, 0.4) for c in (19.4, 10.9)]
    cuts += [geo.cylinder("c", 6.6, 330, 390, "y", None, (X(IO[k]), 13.6), 24) for k in ("kb", "ms")]
    cuts += [geo.cylinder("c", 4.0, 330, 390, "y", None, (X(IO[k]), 9.4), 20) for k in ("out", "mic")]
    geo.cut(ob, cuts)
    out = [ob, geo.box("fill_io", (244, 0.8, 25), (X(18), y - 5, 1.4), m["void"], 0)]
    f = y - 0.6  # connectors are fixed behind the sheet and reach out through it
    for k, pins in (("a", 9), ("lpt", 25), ("b", 9), ("vga", 9)):
        fw = {9: 31.0, 25: 53.2}[pins]
        out.append(geo.prism("flange", geo.rrect(fw, 12.4, 2, 2, X(IO[k]), IOZ), "y", f - 1.0, f - 0.2, m["steel"]))
    out += ports.dsub(m, arts, 9, X(IO["a"]), IOZ, f - 0.3, male=True)
    out += ports.dsub(m, arts, 9, X(IO["b"]), IOZ, f - 0.3, male=True)
    out += ports.dsub(m, arts, 25, X(IO["lpt"]), IOZ, f - 0.3, "db25")
    out += ports.dsub(m, arts, 9, X(IO["vga"]), IOZ, f - 0.3, "vga", size=(16.0, 7.9, 24.99))
    out += ports.rj45(m, X(IO["lan"]), 13.9, y - 0.8, 15.2, 13.2, up=True)
    for c in (19.4, 10.9):  # USB A: shell, dark mouth, contact tongue
        x = X(IO["usb"])
        s = [(geo.rrect(13.6, 5.4, 0.4, 1), y - 0.8), (geo.rrect(13.6, 5.4, 0.4, 1), y + 0.3), (geo.rrect(12.6, 4.5, 0.3, 1), y + 0.3), (geo.rrect(12.6, 4.5, 0.3, 1), y - 9)]
        o = ports.turned("usb", s, m["steel"], x, c)
        out += [o, ports.plate("usbback", geo.rrect(12.6, 4.5, 0.3, 1), x, c, y - 4.5, m["void"]), geo.box("tongue", (11, 6, 1.7), (x, y - 3.4, c + 0.2), m["under"], 0.1, 1), parts.wide(m, arts, "usbpins", 10, (x, y - 0.35, c + 1.05), (-1, 0, 0))]
    for k in ("kb", "ms"):
        c = ports.circle  # broad dull metal shell round the grey insert
        out.append(ports.turned("mdring", [(c(6.5, 20), y - 0.6), (c(6.5, 20), y + 0.9), (c(5.9, 20), y + 1.5), (c(4.5, 20), y + 0.9), (c(4.4, 20), y - 0.8)], m["dull"], X(IO[k]), 13.6))
        out.append(ports.plate("mdface", c(4.45, 20), X(IO[k]), 13.6, y - 0.2, m["print"], arts["minidin"][0], (9.6, 9.6)))
    for k in ("out", "mic"):
        out += ports.jack(m, X(IO[k]), 9.4, y - 0.4, 3.9, 1.8, 2.4, "black")
    # the ledge leans back from the sill up to the connectors, so that its printed strip faces a viewer (V/10)
    pts = [(y + 0.1, 6.6), (y + 2.6, 6.6), (y + 13.6, 1.9), (y + 18.2, 1.9), (y + 18.2, 0.9), (y + 0.1, 0.9)]
    out.append(geo.prism("ledge", pts, "x", X(141), X(-105), z))
    n = geo.Vector((0, 4.7, 11.0)).normalized()
    out.append(geo.decal("p_io", IO_W, IO_H, geo.Vector((X(16.0), y + 8.1, 4.25)) + n * 0.12, (-1, 0, 0), (0, -n.z, n.y), m["plate"], arts["io"][0]))
    out.append(geo.box("sill", (262, 1.0, 3.2), (X(9), D - 2.2, 0.6), m["lid"], 0.3, 1))
    wall = [(X(141.0), y - 0.5), (X(151.6), BACK - 0.6), (X(152.4), BACK - 0.6), (X(141.8), y - 1.4)]
    out.append(geo.prism("iowall", wall, "z", 1.0, 22, z))
    out.append(panel("iotab", 147.4, 152.4, 3.0, 24.6, BACK + 0.2, z, 1.0, 1.4))
    return out


def corner(m, arts):
    """Latch corner at the viewer's left: plate with a tab under the big screw, slot, green lever behind its clip."""
    y, z = BACK - 0.8, m["zinc"]
    ob = panel("latch", -152.6, -122.0, 1.0, 23.6, y, z)
    geo.cut(ob, [geo.prism("c", geo.rrect(6.4, 3.2, 1.55, 4, X(-137.0), 16.4), "y", 330, 390, None)], m["void"])
    out = [ob, panel("latchtab", -152.4, -139.8, 20, 34.2, BACK + 1.0, z, 1.0, 2.6), geo.box("fill_latch", (9, 0.6, 5), (X(-137), y - 3, 14), m["void"], 0)]
    out += ports.screw(m, arts, X(-147.0), 28.4, BACK + 1.0, 4.5, 1.6, n=20)
    for x, zz in ((-147.4, 5.2), (-128.4, 4.8)):
        out += ports.screw(m, arts, X(x), zz, y, 3.1, 2.4, n=20)
    clip = panel("clip", -127.6, -116.4, 3.4, 21.6, BACK + 0.8, z, 1.0, 1.6)
    out += [clip, geo.box("clipside", (1.0, 17, 17), (X(-116.8), BACK - 7.6, 4.0), z, 0.3, 1)]
    out.append(geo.cylinder("cliprivet", 1.25, BACK + 0.4, BACK + 1.1, "y", m["green"], (X(-124.0), 12.4), 12, 0))
    lever = geo.box("lever", (13, 8, 1.4), (X(-116.4), BACK - 5.0, 21.4), m["green"], 0.6, 2)  # a broad ribbon that dips to the right
    out.append(geo.move(lever, (0, 0, 0), (0, 14, 0), (X(-116.4), BACK - 5, 22)))
    out.append(panel("cliptab", -117.2, -110.2, 7.6, 16.8, BACK - 3.0, z, 1.0, 1.4))
    out += ports.screw(m, arts, X(-113.4), 12.2, BACK - 3.0, 2.9, 1.8, n=16)
    return out


def rear(m, arts):
    return supply(m, arts) + slots(m, arts) + io(m, arts) + corner(m, arts)
