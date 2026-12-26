"""Sheet-metal case of the IBM PC 300PL 6862: tray, sides, and the rear with its grille, slots, lock and port panel.

Seen from behind, +X is on the viewer's left. `Z` turns heights read off the straight rear photo (camera fit) into heights
over the desk. Sources: pc300pl.sources.md.
"""

import math

import commodore as cbm
import geo
import ports
from machines.ibm_live import tag
from machines.pc300pl_case import facing
from parts import mark

FACE, SHIELD, SLOTS = 421.0, 413.0, 399.0  # rear sheet, port panel, slot covers
X0, X1, BASE = -219.0, 216.8, 1.8
TOP, TOP_L = 123.5, 113.7  # sheet height; lower behind the ribbed module
R, U = (-1, 0, 0), (0, 0, 1)
PORTS = {"mic": 24.1, "in": 9.0, "out": -5.7, "eth": -22.9, "lpt": -60.9, "usb": -96.4, "ser": -123.7, "ps2": -147.5, "vga": -176.2}


def Z(z):
    return BASE + (z + 4.0) * 0.955


FAN = (157.4, Z(54.6))
ROW1, ROW2 = Z(11.0), Z(30.4)
KBD, MOUSE, VGA = (PORTS["ps2"], Z(11.6)), (PORTS["ps2"], Z(28.4)), (PORTS["vga"], Z(10.6))


def tray(m):
    """Bottom, sides and front wall, 1 mm sheet, open at the top."""
    k, d = m["zinc"], FACE - 26
    bottom = geo.box("tbottom", (X1 - X0, d, 1.0), ((X0 + X1) / 2, 26 + d / 2, BASE), k, 0)
    out = [bottom]
    side = geo.box("tside", (1.0, d, TOP_L - BASE), (X0 + 0.5, 26 + d / 2, BASE), k, 0)
    out += [side, geo.box("tside", (1.0, d, TOP - BASE), (X1 - 0.5, 26 + d / 2, BASE), k, 0)]
    out.append(geo.box("tfront", (X1 - X0, 1.0, TOP_L - BASE), ((X0 + X1) / 2, 26.5, BASE), k, 0))
    # the drives stand in openings of the front sheet
    holes = [geo.box("s", (146.4, 9, 60), (135, 26.5, 75.4), None, 0), geo.box("s", (102, 9, 25.8), (-14, 26.5, 86.0), None, 0)]
    geo.cut(out[-1], holes)
    for x in (-142, 153):
        for y in (77, 385):
            ring = [geo.xy(ports.circle(r, 16, x, y), z) for r, z in ((19, BASE - 0.05), (15, BASE + 0.7), (13, BASE + 0.75))]
            geo.cut(bottom, [geo.cylinder("s", 18.4, -2, 6, "z", None, (x, y), 16)])
            out.append(geo.loft("dimple", ring, m["zinc"], False, False))
            out.append(geo.cylinder("foot", 13.2, 0, BASE + 1.5, "z", m["rubber"], (x, y), 16, 0))
    return out


def fan(m):
    """Stamped grille: frame with gaps, two rings, eight spokes, hub plate. Black behind."""
    k, (x, z) = m["zinc"], FAN
    y0, y1 = FACE - 1.0, FACE

    def ring(r0, r1, a0=0.0, a1=360.0, n=36):
        full = a1 - a0 >= 360
        t = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + (not full))]
        lps = [[geo.Vector((x + r * math.cos(a), y, z + r * math.sin(a))) for a in t] for r, y in ((r0, y0), (r0, y1), (r1, y1), (r1, y0))]
        if full:
            return geo.loft("fring", lps, k, False, False, True)
        sec = [[lps[j][i] for j in range(4)] for i in range(len(t))]
        return geo.loft("fring", sec, k)

    out = [ring(23.2, 25.6), ring(33.6, 36.0)]
    # the outer frame is a dodecagon-like band; eight tabs join it to the sheet
    p = [math.radians(15 + 30 * i) for i in range(12)]
    lps = [[geo.Vector((x + r * math.cos(a), y, z + r * math.sin(a))) for a in p] for r, y in ((43.2, y0), (43.2, y1), (46.0, y1), (46.0, y0))]
    out.append(geo.loft("fband", lps, k, False, False, True))
    out.append(geo.cylinder("fhub", 15.6, y0, y1, "y", k, (x, z), 28))
    for i in range(8):
        a = 45 * i + 2
        s = geo.box("fspoke", (30.6, 1.0, 2.6), (x + 29.3, (y0 + y1) / 2, z - 1.3), k, 0)
        out.append(geo.move(s, (0, 0, 0), (0, a, 0), (x, 0, z)))
        s = geo.box("ftab", (5.4, 1.0, 7.0), (x + 46.3, (y0 + y1) / 2, z - 3.5), k, 0)
        out.append(geo.move(s, (0, 0, 0), (0, a, 0), (x, 0, z)))
    for i in range(7):  # fan blades in the dark
        b = geo.box("blade", (26, 0.8, 15), (x + 28, FACE - 13, z - 7.5), m["dark"], 0)
        geo.move(b, (0, 0, 0), (34, 0, 0), (x + 28, FACE - 13, z))
        out.append(geo.move(b, (0, 0, 0), (0, 360 / 7 * i + 12, 0), (x, 0, z)))
    out.append(geo.cylinder("fmotor", 18, FACE - 20, FACE - 8, "y", m["dark"], (x, z), 24, 1.0))
    out.append(geo.cylinder("fill_fan", 56, FACE - 24, FACE - 22, "y", m["void"], (x, z), 24))
    return out, fan_hole()


def fan_hole():
    """The opening follows the twelve-sided frame, so that the outer gaps are narrow bands of even width."""
    return geo.prism("s", [(FAN[0] + 49.6 * math.cos(a), FAN[1] + 49.6 * math.sin(a)) for a in (math.radians(15 + 30 * i) for i in range(12))], "y", FACE - 5, FACE + 5, None)


def window(x0, x1, z0, z1, r=1.0):
    return geo.rrect(abs(x1 - x0), z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2)


def panel(m, arts):
    """The rear sheet, everything cut out of it and everything on it."""
    k = m["zinc"]
    pts = [(X1, BASE), (X1, TOP), (-122, TOP), (-124, TOP_L), (X0, TOP_L), (X0, BASE)]
    sheet = geo.prism("rsheet", pts, "y", FACE - 1.0, FACE, k)
    grille, hole = fan(m)
    slot_w, agp_w = (32.0, -63.0, 32.6, 115.0), (-153.8, -197.0, Z(52.2), Z(99.5))
    io = [(33.4, 10.8), (33.4, 31.0), (-85.0, 31.0), (-85.0, 51.0), (-194.5, 51.0), (-194.5, 10.8)]
    cuts = [hole, geo.prism("s", window(*slot_w), "y", FACE - 5, FACE + 5, None), geo.prism("s", window(*agp_w, 1.5), "y", FACE - 5, FACE + 5, None),
            geo.prism("s", ports.rounded(io, 1.2), "y", FACE - 5, FACE + 5, None)]  # fmt: skip

    def hol(x, z, r, n=12):
        return geo.cylinder("s", r, FACE - 5, FACE + 5, "y", None, (x, z), n)

    def sq(x, z, w, h):
        return geo.box("s", (w, 10, h), (x, FACE, z - h / 2), None, 0)

    cuts += [hol(43.6, Z(37.5), 2.0), sq(214.3 - 1.5, 113.0, 5.6, 4.2), sq(45.1, 113.0, 5.6, 4.2), sq(-115.8, 113.0, 7.2, 4.4)]
    cuts += [sq(214.5, Z(56.5), 2.4, 5.4), sq(-207.2, Z(55), 2.4, 6.6), sq(-73.1, Z(57.4), 2.0, 9.0)]
    cuts += [hol(x, Z(62.5), 1.6) for x in (-85.3, -118.6)]
    cuts += [hol(x, Z(z), 1.25, 10) for x, z in ((-75.8, 105.2), (-76, 79), (-75.7, 43.8), (-124.6, 100.5), (-141.5, 58.3), (-206.1, 95), (-205.8, 66.3), (-206.7, 13.2), (50.3, 17.0))]
    for x in (-90.2, -105.6):
        cuts.append(geo.box("s", (5.4, 10, 1.7), (x, FACE, Z(88.6) - 0.85), None, 0))
    cuts.append(geo.box("s", (5.4, 10, 1.7), (-101.8, FACE, Z(62.5) - 0.85), None, 0))
    cuts.append(sq(88.1, Z(23.0), 31.0, 24.0))
    geo.cut(sheet, cuts)
    out = [sheet, *grille, geo.box("fill_rear", (430, 0.6, 106), (0, FACE - 24.6, 4), m["void"], 0)]
    out.append(geo.box("fill_sq", (180, 0.6, 18), (125, FACE - 6, 107), m["void"], 0))
    out.append(geo.box("fill_sq", (60, 0.6, 57), (-103, FACE - 6, 53), m["void"], 0))
    out.append(geo.box("fill_sq", (58, 0.6, 14.5), (-96, FACE - 6.2, 110.5), m["void"], 0))
    out.append(geo.box("fill_sq", (90, 0.6, 7), (-172, FACE - 6.2, 109.5), m["void"], 0))
    out.append(geo.box("fill_sq", (326, 0.6, 7), (52, FACE - 30, 118), m["void"], 0))
    out += [geo.box("fill_sq", (7, 0.6, 30), (s * 213.5, FACE - 3, 46), m["void"], 0) for s in (-1, 1)]
    # knock-outs: thin raised outlines
    for x in (-90.2, -105.6):
        c = ports.circle(5.0, 20)
        out.append(ports.turned("knock", [(c, FACE), (ports.circle(4.8, 20), FACE + 0.35), (ports.circle(4.3, 20), FACE + 0.05)], k, x, Z(88.6)))
    d = [ports.dshape(24.5 - i, 11.0 - i, 2.5, 3) for i in (0, 0.5, 1.4)]
    out.append(ports.turned("knock", [(p, y) for p, y in zip(d, (FACE, FACE + 0.35, FACE + 0.05), strict=True)], k, -101.8, Z(62.5)))
    out.append(geo.box("nib", (3.2, 0.5, 3), (-101.8, FACE + 0.1, Z(62.5) + 5.4), k, 0.1, 1))
    return out + supply(m, arts) + slots(m, slot_w) + lock(m, arts) + riser(m, agp_w) + io_panel(m, arts)


def supply(m, arts):
    """Raised plate of the power supply, one outline with the ring round the grille; switch, inlet, black hex screws."""
    y, r = FACE, 52.4
    a0, a1 = math.asin((Z(56) - FAN[1]) / r), math.asin((FAN[1] - Z(6.5)) / r)  # where its edges run into the ring
    arc = [math.pi - a0 - (math.pi - a0 + math.pi - a1) * i / 32 for i in range(33)]
    pts = [(74, Z(56)), (72, Z(54)), (72, Z(6.5)), *((FAN[0] + r * math.cos(a), FAN[1] + r * math.sin(a)) for a in reversed(arc))]
    out = [geo.prism("splate", pts, "y", y - 2.0, y + 0.55, m["zinc"], 0.8, 1)]
    geo.cut(out[0], [fan_hole()])
    half = [(72 + 2.9 * math.cos(math.radians(a)), Z(44.6) + 2.9 * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
    out.append(geo.prism("shalf", half, "y", y, y + 1.4, m["steel"]))  # the second screw, half under the sheet
    out.append(geo.box("shalfx", (1.9, 0.1, 0.7), (72.95, y + 1.42, Z(44.6) - 0.35), m["dark"], 0))
    geo.cut(out[0], [geo.box("s", (31.0, 10, 24.0), (88.1, y, Z(23.0) - 12.0), None, 0)])
    x, z = 88.0, Z(44.6)
    out += [geo.box("vswell", (15.2, 1, 7.6), (x, y + 0.2, z - 3.8), m["dark"], 0), geo.box("vsw", (13.6, 1.0, 6.2), (x, y + 0.6, z - 3.1), m["red"], 0.2, 1)]
    out += [geo.box("vsk", (4.6, 1.2, 5.0), (x + 1.5, y + 1.3, z - 2.5), m["red"], 0.3, 1)]
    x, z = 88.1, Z(23.0)
    body = geo.box("inlet", (32.0, 18, 25.0), (x, y - 6.6, z - 12.5), m["dark"], 0.8, 2)
    geo.cut(body, [geo.prism("s", ports.at(ports.iec_outline(24.4, 17.0, 5.0, down=False), x, z), "y", y - 13, y + 6, None)], m["void"])
    out += [body, *ports.blades(m, x, z, y + 1.0, down=False)]
    for a, b in ((105.0, 44.9), (113.5, 11.0)):
        out += ports.screw(m, arts, a, Z(b), y + 0.3, 2.9, 1.3)
    for a, b in ((206.4, 81.2), (67.6, 81.5), (204.5, 15.1), (90.8, 4.6)):
        q = max(Z(b), 9.0)
        lp = [geo.xz(ports.circle(r, 12, a, q), y + d) for r, d in ((4.6, 0), (4.6, 1.0), (4.0, 1.1), (4.0, 4.0), (3.3, 4.7))]
        out.append(geo.loft("hexscrew", lp, m["dark"], False, True))
        out.append(geo.box("hexslot", (5.0, 0.2, 0.9), (a, y + 4.72, q - 0.45), m["void"], 0))
    return out


def slots(m, w):
    """Recess with four horizontal covers."""
    k, st = m["zinc"], m["tin"]
    x0, x1, z0, z1 = w
    c = window(x0, x1, z0, z1)
    out = [facing(geo.loft("swalls", [geo.xz(c, FACE - 0.5), geo.xz(c, SLOTS)], k, False, False), ((x0 + x1) / 2, FACE - 5, (z0 + z1) / 2), True)]
    cx, ww = (x0 + x1) / 2, x0 - x1
    out.append(geo.box("sback", (ww, 1.0, z1 - z0), (cx, SLOTS - 0.5, z0), k, 0))
    out.append(geo.box("sledge", (ww, 12, 1.4), (cx, SLOTS + 16, z0 + 0.1), k, 0.4, 1))
    for i in range(4):
        z = Z(39.9) + 20.32 * 0.985 * i
        out.append(geo.box("scover", (ww - 3, 1.2, 12.4), (cx, SLOTS + 0.6, z - 6.2), st, 0.2, 1))
        if i == 3:  # the uppermost place: a cover without a rail over it
            break
        out.append(geo.box("sdimple", (17, 0.7, 2.4), (x0 - 10.5, SLOTS + 1.3, z - 1.2), st, 0.35, 1))
        # rolled edge above each cover, with the square finger holes and slits
        zr = z + 6.8
        out.append(geo.box("srail", (ww - 1, 4.5, 6.0), (cx, SLOTS + 2.2, zr), k, 0.9, 2))
        for j, t in enumerate((0.05, 0.33, 0.61, 0.89)):
            x = x0 - 2 - (ww - 4) * t - 2
            out.append(geo.box("shole", (4.0, 0.3, 2.2), (x, SLOTS + 4.42, zr + 4.0), m["void"], 0))
            if j < 3:
                out.append(geo.box("sslit", (15.5, 0.3, 0.9), (x - 13.0, SLOTS + 4.42, zr + 4.6), m["void"], 0))
                out.append(geo.box("sslit", (24, 0.3, 0.7), (x - 11.0, SLOTS + 4.42, zr + 0.5), m["void"], 0))
    return out


def lock(m, arts):
    """Cover lock: bell collar, cylinder, upright keyway, and the two stamped padlocks."""
    x, z, y = -134.8, Z(80.6), FACE
    c = ports.circle
    out = [ports.turned("bell", [(c(12.2, 32), y), (c(11.9, 32), y + 1.4), (c(10.6, 32), y + 3.4), (c(9.0, 32), y + 4.4), (c(8.4, 32), y + 4.3), (c(8.3, 32), y + 2)], m["steel"], x, z)]
    out.append(geo.cylinder("lcyl", 8.1, y, y + 5.0, "y", m["steel"], (x, z), 32, 0.4))
    out.append(geo.box("lkey", (2.0, 0.2, 8.6), (x, y + 5.0, z - 4.3), m["void"], 0))
    out += [geo.box("lkeyb", (3.4, 0.3, 1.6), (x, y + 5.02, z + s * 4.6 - 0.8), m["steel"], 0.1, 1) for s in (-1, 1)]
    out.append(mark(m, arts, "locked", 6.2, (-117.6, y + 0.08, Z(79.6)), R, U))
    out.append(mark(m, arts, "unlocked", 6.2, (-134.4, y + 0.08, Z(62.0)), R, U))
    return out


def riser(m, w):
    """Window over the upright cards: a deep flange on the right and two blank covers."""
    x0, x1, z0, z1 = w
    k, st = m["zinc"], m["tin"]
    y = FACE - 16
    c = window(x0, x1, z0, z1, 1.5)
    out = [facing(geo.loft("rwalls", [geo.xz(c, FACE - 0.5), geo.xz(c, y)], k, False, False), ((x0 + x1) / 2, FACE - 5, (z0 + z1) / 2), True)]
    out.append(geo.box("rback", (x0 - x1, 1, z1 - z0), ((x0 + x1) / 2, y - 0.5, z0), k, 0))
    for a, b in ((x0 - 1, x0 - 12.5), (x0 - 21.5, x0 - 33.5)):
        out.append(geo.box("rcover", (a - b, 1.0, z1 - z0 - 1), ((a + b) / 2, y + 0.5, z0 + 0.5), st, 0.2, 1))
    out.append(geo.box("rpost", (8.2, 4.0, z1 - z0), (x0 - 17, y + 2, z0), k, 0.5, 1))
    out.append(geo.cylinder("rscrew", 1.7, z1 - 5.5, z1, "z", m["dark"], (x0 - 21, y + 5), 10))
    for x in (x0 - 5, x0 - 21, x0 - 28):
        out.append(geo.box("rhole", (3.2, 0.3, 2.4), (x, y + 4.4, z0 + 0.6), m["void"], 0))
    out.append(geo.box("rlow", (x0 - x1 - 1, 4.0, 3.4), ((x0 + x1) / 2, y + 2.2, z0), k, 0.4, 1))
    return out


def io_panel(m, arts):
    """Bright port shield with all sockets, and the two printed strips."""
    st, y = m["steel"], SHIELD
    p = [(34.4, 9.0), (34.4, 32.5), (-84, 32.5), (-84, 52), (-196, 52), (-196, 9.0)]
    plate = geo.prism("ioshield", p, "y", y - 0.6, y, m["tin"])
    out = [plate]
    edge = ports.rounded([(33.4, 10.8), (33.4, 31.0), (-85.0, 31.0), (-85.0, 51.0), (-194.5, 51.0), (-194.5, 10.8)], 1.2)
    out.append(geo.loft("ioedge", [geo.xz(edge, FACE - 0.5), geo.xz(edge, y)], m["dark"], False, False))
    holes = []
    for n in ("mic", "in", "out"):
        x = PORTS[n]
        out += ports.jack(m, x, ROW1 + 0.6, y, 4.2, 1.8, 1.2, "collar")
        out.append(ports.plate("jring", [*ports.circle(2.7, 16)], x, ROW1 + 0.6, y + 1.22, m["black"]))
        out.append(ports.plate("jhole", ports.circle(1.75, 12), x, ROW1 + 0.6, y + 1.26, m["void"]))
    holes.append(geo.box("s", (13.2, 6, 12.8), (PORTS["eth"], y, Z(12.4) - 6.4), None, 0))
    out += ethernet(m, PORTS["eth"], Z(12.4), y)
    out += ports.dsub(m, arts, 25, PORTS["lpt"], ROW1, y, "db25")
    x, z = PORTS["usb"], Z(12.3)
    holes.append(geo.box("s", (12.6, 6, 15.2), (x, y, z - 7.6), None, 0))
    frame = [(ports.at(geo.rrect(w, h, 0.5, 1), 0, 0), yy) for w, h, yy in ((13.6, 16.2, y - 0.2), (13.6, 16.2, y + 0.9), (12.4, 15.0, y + 0.9), (12.4, 15.0, y - 8))]
    out.append(ports.turned("usbframe", frame, st, x, z, False, False))
    out.append(ports.plate("usbback", geo.rrect(12.6, 15.2, 0.3, 1), x, z, y - 6, m["void"]))
    out.append(geo.box("usbmid", (12.6, 6.6, 2.6), (x, y - 2.9, z - 1.3), m["dark"], 0.2, 1))
    for s in (-1, 1):
        out.append(geo.box("usbtongue", (11.0, 6.4, 1.9), (x, y - 3.2, z + s * 4.2 + 0.4), m["dark"], 0.2, 1))
        out += [geo.box("usbpin", (1.0, 5.6, 0.12), (x + (j - 1.5) * 2.4, y - 3.4, z + s * 4.2 + 0.32), m["gold"], 0) for j in range(4)]
    for z in (ROW1, ROW2):
        plug = ports.dsub(m, arts, 9, PORTS["ser"], z, y, male=True)
        for p in plug:  # the pins end well inside the shell
            if p.name.startswith("pin"):
                geo.move(p, (0, -2.2, 0))
        out += plug
    for x, z in (KBD, MOUSE):
        holes.append(geo.cylinder("s", 5.0, y - 3, y + 3, "y", None, (x, z), 20))
        out += ports.minidin(m, arts, x, z, y, "ps2", 4.75, 0.8)
    out.append(ports.turned("kbdring", [(ports.circle(7.6, 24), y), (ports.circle(7.4, 24), y + 0.4), (ports.circle(5.8, 24), y + 0.4)], st, *KBD))
    out += ports.dsub(m, arts, 9, *VGA, y, "vga")
    geo.cut(plate, holes)
    out.append(cbm.plate(m, arts, "strip_low", 226, 8.2, (33.4 - 113 + 0.6, FACE + 0.1, 6.2), R, U))
    out.append(cbm.plate(m, arts, "strip_high", 69, 6.4, (-125.6, FACE - 2.0, 46.8), R, U))
    return out


def ethernet(m, x, z, y):
    """RJ-45 as in the photo: bright frame, lamps in the upper corners, contacts at the bottom."""
    st = m["steel"]
    fr = [(geo.rrect(w, h, 0.5, 1), yy) for w, h, yy in ((14.6, 14.2, y - 0.2), (14.6, 14.2, y + 0.8), (13.2, 12.8, y + 0.8), (13.2, 12.8, y - 0.3))]
    out = [ports.turned("rjframe", fr, st, x, z)]
    body = geo.box("rj", (13.4, 12, 13.0), (x, y - 5.8, z - 6.5), m["dark"], 0)
    o = [(-5.9, -5.0), (5.9, -5.0), (5.9, 2.0), (3.4, 2.0), (3.4, 4.6), (-3.4, 4.6), (-3.4, 2.0), (-5.9, 2.0)]
    geo.cut(body, [geo.prism("c", ports.at(o, x, z), "y", y - 10.5, y + 3, None)], m["void"])
    out.append(body)
    out += [geo.box("rjc", (0.5, 3, 0.4), (x + (i - 3.5) * 1.15, y - 6.5, z - 4.8), m["pins"], 0) for i in range(8)]
    out.append(geo.box("rjlip", (13.2, 0.6, 1.8), (x, y + 0.3, z - 6.6), st, 0.1, 1))
    for s, c, name in ((1, "amber", "lamp_socket"), (-1, "dimgreen", "lamp_link")):  # +X is the viewer's left
        out += tag(name, geo.box("rjled", (3.0, 1.0, 2.3), (x + s * 4.9, y + 0.1, z + 3.8), m[c], 0.2, 1))
    return out


# Underside, measured from the photo of it: rows of half-round tabs, square holes, round holes (x, y)
TABS = [(x, y) for x in (-19, -79, -166) for y in (154, 308)]
SQUARES = [(212, 54), (212, 227), (212, 394), (65, 55), (54, 404), (51, 144), (51, 155), (51, 184), (51, 196), (52, 352), (52, 364), (52, 387), (30, 193), (8, 82), (8, 142), (8, 172), (4, 156), (4, 196), (5, 338), (5, 363),
           (5, 387), (-185, 54), (-182, 213), (-182, 390), (-187, 129), (-187, 159), (-184, 285), (-182, 315), (-201, 141), (-201, 171), (-199, 219), (-199, 279), (-199, 309)]  # fmt: skip
ROUNDS = [(134, 338, 3.6), (-167, 108, 3.0), (-189, 352, 2.0), (-189, 322, 2.0), (5, 73, 1.4)]


def under(m, arts):
    """Rating label, tray holes (dark patches just under the sheet) and the two long embosses."""
    polys = [[(x + a, y + b) for a, b in ((-2.4, -3.6), (-2.4, 3.6), (2.4, 3.6), (2.4, -3.6))] for x, y in SQUARES]
    polys += [ports.circle(r, 10, x, y)[::-1] for x, y, r in ROUNDS]
    for x, y in TABS:
        for c, s in ((-24.5, 1), (-3.5, -1), (5.5, 1), (26.0, -1)):  # each tab is a D, in facing pairs
            d = [(-4.8, -s), (-4.8, 4 * s), (-2.6, 8 * s), (0, 9 * s), (2.6, 8 * s), (4.8, 4 * s), (4.8, -s)]
            polys.append([(x + a, y + c + b) for a, b in (d if s > 0 else d[::-1])])
    out = [patches("uhole", polys, BASE - 0.08, m["void"])]
    for x, y in ((193, 364), (75, 362)):
        rings = [geo.xy(geo.rrect(w, h, 9.4, 4, x, y), z) for w, h, z in ((20, 68, BASE + 0.4), (19.6, 67.6, BASE - 0.1), (16.5, 64.5, BASE - 0.9), (16, 64, BASE - 1.0))][::-1]
        out.append(geo.loft("emboss", rings, m["zinc"]))
        geo.shade(out[-1], math.radians(25))
    out.append(cbm.plate(m, arts, "unit_label", 94, 38.5, (99.7, 122.7, BASE - 0.1), (0, 1, 0), (1, 0, 0)))
    return out


def patches(name, polys, z, mat):
    """Flat polygons facing down, as one object."""
    import bmesh

    bm = bmesh.new()
    for p in polys:
        f = bm.faces.new([bm.verts.new((*q, z)) for q in p])
        f.normal_update()
        if f.normal.z > 0:
            f.normal_flip()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def metal(m, arts):
    return tray(m) + panel(m, arts) + under(m, arts)
