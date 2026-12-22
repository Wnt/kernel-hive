"""Rear panel of the Macintosh Quadra 800 with every port, in the computer's own frame (quadra800_case.py), seen from +y.
The port column lies on its side: connectors and marks are built upright round x = z = 0 and turned a quarter, so that their
upper side looks to the viewer's right (-x). Positions: quadra800.sources.md."""

import math

import geo
import ports
from commodore import plate
from machines.quadra800_case import BOW, HW, Y1, YB, Z0, Z1
from parts import mark

FACE, COLUMN, SEAT = 387.5, 381.0, 377.6  # main panel, sunk port column, plane the connectors stand on
CX = HW - 24.8  # middle of the port column
RX = lambda v: HW - v  # noqa: E731  millimetres from the viewer's left edge -> x
#       height over the case bottom, kind
PORTS = {"power": 279.5, "video": 250.5, "scsi": 201.5, "ether": 156.5, "printer": 129.0, "modem": 110.0, "adb": 92.0, "adb2": 73.6, "speaker": 56.0, "mic": 40.0}
INLET, OUTLET = (RX(113.4), Z0 + 262.4), (RX(150.6), Z0 + 262.0)
SLOTS = (76.3, 51.6, 27.8)
GR = (RX(185.0), RX(45.0), Z0 + 98.6, Z0 + 238.6)  # grille: x0, x1, z0, z1
SCREWS = ((RX(3.6), 330.0), (RX(191.6), 330.4), (RX(3.6), 20.6), (RX(191.4), 21.6))


def turn(parts, z, y=0.0, x=CX, deg=-90):
    for o in parts:
        geo.move(o, (x, y, Z0 + z), (0, deg, 0))
    return parts


def arch(r):
    """Round below, square above."""
    top = r - 0.6
    return [(r, top - 1.4), (r - 1.4, top), (-r + 1.4, top), (-r, top - 1.4)] + [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in range(180, 361, 20)]


def through(pts, y0=370.0, y1=386.0):
    return geo.prism("c", pts, "y", y0, y1, None)


def rect(x0, x1, z0, z1, y0, y1, r=0.0):
    """Cutter over rx0..rx1 (from the viewer's left) and heights over the case bottom."""
    return geo.prism("c", geo.rrect(x1 - x0, z1 - z0, max(r, 0.05), 3 if r else 1, RX((x0 + x1) / 2), Z0 + (z0 + z1) / 2), "y", y0, y1, None)


def shell(m):
    k = m["case"]
    cz = (Z0 + Z1) / 2
    ring = [(196, 349, 2.0, Y1), (196, 349, 2.0, YB - 1.4), (195.2, 348.2, 2.0, YB - 0.4), (193.4, 346.4, 1.6, YB)]
    body = geo.loft("rear", [geo.xz(geo.rrect(w, h, r, 3, 0, cz), y) for w, h, r, y in ring], k)
    geo.cut(body, [rect(12.0, 185.4, 12.0, 337.4, FACE, YB + 9, 1.5)], k)
    geo.cut(body, [rect(12.0, 33.8, 12.0, 337.4, COLUMN, YB + 9, 1.5)], k)
    geo.cut(body, [rect(3, 193, 3, 346, Y1 - 9, 378.4)], k)
    geo.cut(body, [rect(37, 183, 14, 335, 378.0, FACE - 3)], k)
    # the port column
    tools = []
    for n, z in PORTS.items():
        pts = {"video": geo.rrect(40.4, 14.4, 1.8, 2), "scsi": geo.rrect(53.8, 14.4, 1.8, 2), "ether": geo.rrect(29.0, 14.6, 1.2, 2), "power": ports.circle(5.6, 16), "speaker": arch(5.7), "mic": arch(5.7)}.get(n, arch(6.9))
        tools += turn([through(pts)], z)
    geo.cut(body, tools, k)
    # main panel
    x0, x1, z0, z1 = GR
    geo.cut(body, [geo.prism("c", geo.rrect(x1 - x0, z1 - z0, 0.6, 1, (x0 + x1) / 2, (z0 + z1) / 2), "y", 370, 400, None)], k)
    tools = [geo.prism("c", geo.rrect(w, h, 0.8, 2, *q), "y", 370, 400, None) for q, w, h in ((INLET, 20.8, 27.8), (OUTLET, 25.6, 33.2))]
    tools += [rect(47, 131.4, z - 8.7, z + 8.7, 370, 400, 0.6) for z in SLOTS]
    tools += [rect(166, 173, 55.6, 58.2, 370, 400, 1.2), rect(166, 172.4, 17.2, 39.4, 370, 400, 0.3)]
    geo.cut(body, tools, k)
    geo.cut(body, [rect(138, 160, 17, 86.5, FACE - 0.6, FACE + 9, 2.0)], k)
    return body


def grille(m):
    """Nineteen bars that bow outwards round 18 openings, four upright ribs behind them; the lowest five are closed.
    Only the front of a bar has the colour of the case: its deeper part lies in the dark of the housing."""
    import bpy

    x0, x1, z0, z1 = GR
    k, n = m["case"], 6
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]

    def y(x):
        return FACE + BOW * 0.5 * (1 + math.cos(math.pi * (x - cx) / hw))

    bar, lit = 2.5, 3.4
    p, pitch = [], (z1 - z0 + bar) / 18.0
    vs, fs, tone = [], [], []
    for i in range(19):
        z = z0 - bar + i * pitch
        a = len(vs)
        for x in xs:
            vs += [(x, 379.6, z + bar), (x, y(x) - lit, z + bar), (x, y(x), z + bar), (x, y(x), z), (x, y(x) - lit, z), (x, 379.6, z)]
        for j in range(n):
            for e in range(5):
                q = a + 6 * j + e
                fs.append((q, q + 6, q + 7, q + 1))
                tone.append(0 if e in (1, 2, 3) else 1)
    me = bpy.data.meshes.new("bar")
    me.from_pydata(vs, [], fs)
    me.materials.append(k)
    me.materials.append(m["black"])
    me.polygons.foreach_set("material_index", tone)
    me.update()
    ob = bpy.data.objects.new("bar", me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(38))
    p.append(ob)
    for i in range(1, 5):
        x = x0 + (x1 - x0) * i / 5
        p.append(geo.box("rib", (2.2, 2.6, z1 - z0), (x, y(x) - 3.7, z0), k, 0))
        p.append(geo.box("rib", (2.2, y(x) - 385.4, z1 - z0), (x, (y(x) - 5.0 + 380.4) / 2, z0), m["black"], 0))
    p.append(geo.box("back", (x1 - x0 + 2, 1.2, 5 * pitch), (cx, 380.4, z0 - 1), m["back"], 0))
    p.append(geo.box("fill_grille", (x1 - x0 + 2, 0.6, 13 * pitch + 2), (cx, 378.4, z0 + 5 * pitch - 1), m["void"], 0))
    # edges of the power supply's sheet behind the openings
    for x in (x0 + 9, x0 + 41, x0 + 68, x0 + 100, x0 + 124):
        p.append(geo.box("fill_strut", (2.4, 0.5, 13 * pitch), (x, 379.2, z0 + 5 * pitch), m["sheet"], 0))
    return p


def nubus(m):
    p, k = [], m["case"]
    for z in SLOTS:
        c, h = (RX(88.6), Z0 + z), 21.4
        ring = [(89, h, 2.2, FACE - 0.2), (89, h, 2.2, FACE + 0.5), (88, h - 1, 2.0, FACE + 1.0), (85.4, h - 3.0, 1.2, FACE + 1.0), (85.2, h - 3.4, 0.6, FACE - 1.4)]
        p.append(geo.loft("slotframe", [geo.xz(geo.rrect(w, q, r, 2, *c), y) for w, q, r, y in ring], k, False, False))
        p.append(geo.box("slotcover", (76.2, 3.0, 16.6), (RX(85.5), FACE - 1.2, Z0 + z - 8.3), k, 0.5, 1))
        a, b = RX(124.0), RX(131.6)  # the finger scoop slopes up to the frame
        lo, hi = Z0 + z - 9.2, Z0 + z + 9.2
        p.append(geo.hull("scoop", [(a, FACE - 4.6, lo), (a, FACE - 4.6, hi), (a, FACE - 6, hi), (a, FACE - 6, lo)],
                          [(b, FACE + 0.6, lo), (b, FACE + 0.6, hi), (b, FACE - 3, hi), (b, FACE - 3, lo)], k))  # fmt: skip
        p.append(geo.box("fill_slot", (84, 0.8, 19), (RX(88), FACE - 7.4, Z0 + z - 9.5), m["void"], 0))
    return p


def coupler(m, at, w, h, outlet):
    """Mains connector set back in its opening, earth to the viewer's right."""
    x, z = at
    y = FACE - 5.5
    chamfered = ports.iec_outline(h - 3.6, w - 3.6, 5.0)
    p = [geo.box("iecbody", (h + 1.4, 3, w + 1.4), (0, y - 1.5, -(w + 1.4) / 2), m["iec"], 0)]
    if outlet:
        geo.cut(p[0], [geo.prism("c", ports.iec_outline(h - 3.6, w - 4.2, 5.8), "y", y - 1.6, y + 5, None)], m["black"])
        p.append(ports.turned("iecnose", [(ports.iec_outline(h - 8.4, w - 9.6, 4.6), y - 2), (ports.iec_outline(h - 8.4, w - 9.6, 4.6), y - 0.2)], m["iec"], 0, 0, False, True))
        for dx, dz in ((-7, 2.0), (7, 2.0), (0, -2.0)):
            p.append(geo.box("iecslot", (2.4, 0.3, 4.8), (dx, y - 0.3, dz - 2.4), m["void"], 0))
    else:
        geo.cut(p[0], [geo.prism("c", chamfered, "y", y - 6, y + 5, None)], m["iec"])
        ring = [(chamfered, y - 0.4), (chamfered, y - 6.7)]
        p.append(ports.turned("iecwell", ring, m["iec"], 0, 0, False, True))
        p.append(ports.plate("iecfloor", chamfered, 0, 0, y - 6.5, m["iecfloor"]))
        p += ports.blades(m, 0, 0, y - 0.6)
    for o in p:
        geo.move(o, (x, 0, z), (0, 90, 0))
    return p


def sockets(m, arts):
    p = []
    m = {**m, "print": m["plate"], "dark": m["black"]}
    chrome = {**m, "steel": m["chrome"]}
    p += turn(ports.dsub(m, arts, 15, 0, 0, SEAT - 0.6, "db15"), PORTS["video"])
    p += turn(ports.dsub(m, arts, 25, 0, 0, SEAT - 0.6, "db25"), PORTS["scsi"])
    for n, a in (("printer", "din8"), ("modem", "din8"), ("adb", "din4"), ("adb2", "din4")):
        p += turn(ports.minidin(chrome, arts, 0, 0, SEAT + 1.4, a), PORTS[n])
        p += turn([geo.box("shield", (16, 0.6, 16), (0, SEAT - 1.2, -8), m["case"], 0)], PORTS[n])
    for n in ("speaker", "mic"):
        p += turn(ports.jack(chrome, 0, 0, SEAT - 0.4, 4.2, 2.2, 2.6, "steel"), PORTS[n])
        p += turn([geo.box("shield", (13, 0.6, 13), (0, SEAT - 1.4, -6.5), m["black"], 0)], PORTS[n])
    for n, w in (("video", 44), ("scsi", 58)):
        p += turn([geo.box("shield", (w, 0.6, 14), (0, SEAT - 1.2, -7), m["black"], 0)], PORTS[n])
    # Ethernet: the tongue in its D shell between sheet-metal latches, all in a bright metal surround
    y = SEAT - 2.0
    q = [geo.box("shield", (31, 0.8, 17), (0, y - 5.0, -8.5), m["chrome"], 0), geo.box("eside", (24.4, 5, 3.0), (0, y - 3, 4.2), m["chrome"], 0), geo.box("eside", (24.4, 5, 3.0), (0, y - 3, -7.2), m["chrome"], 0), geo.box("ebody", (20, 6.4, 9.4), (0, y - 4.6, -4.7), m["black"], 0.4, 1)]
    q += ports.turned("eshell", [(ports.dshape(18.2, 6.6, 1.2), y), (ports.dshape(18.2, 6.6, 1.2), y + 3.4), (ports.dshape(17.2, 5.6, 1.0), y + 3.4), (ports.dshape(17.2, 5.6, 1.0), y)], m["chrome"]),  # fmt: skip
    q.append(ports.plate("eface", ports.dshape(17.2, 5.6, 1.0), 0, 0, y + 2.4, m["plate"], arts["aaui"][0], (17.4, 5.8)))
    for s in (-1, 1):
        for dz in (-3.0, 1.0):
            q.append(geo.box("elatch", (1.5, 6, 2.0), (s * 10.9, y - 2.4, dz), m["chrome"], 0.2, 1))
        q.append(geo.cylinder("epost", 1.5, y - 4, y + 1.4, "y", m["black"], (s * 12.6, 0), 10))
    p += turn(q, PORTS["ether"])
    # push button of the power switch, slotted so that it can be locked with a turn
    b = [geo.cylinder("swbtn", 4.7, SEAT - 4, COLUMN + 3.6, "y", m["button"], (0, 0), 24, 0.5), geo.box("swslot", (7.6, 0.16, 1.3), (0, COLUMN + 3.56, -0.65), m["gap"], 0),
         geo.box("shield", (14, 0.6, 14), (0, SEAT - 2.6, -7), m["gap"], 0)]  # fmt: skip
    p += turn(b, PORTS["power"])
    return p


def screws(m):
    """Captive thumbscrews in their round bosses."""
    p = []
    for x, z in SCREWS:
        p.append(ports.turned("boss", [(ports.circle(7.0, 14), COLUMN - 2), (ports.circle(7.0, 14), YB + 0.6), (ports.circle(6.4, 14), YB + 1.2), (ports.circle(5.0, 14), YB + 1.2), (ports.circle(5.0, 14), YB - 3)], m["case"], x, z))
        s = [(ports.circle(4.7, 12), YB - 4), (ports.circle(4.7, 12), YB + 4.0), (ports.circle(3.7, 12), YB + 12.4), (ports.circle(3.3, 12), YB + 13)]
        ob = ports.turned("thumb", s, m["button"], x, z, True, True)
        geo.cut(ob, [geo.box("c", (12, 6, 1.4), (x, YB + 13, z - 0.7), None, 0)], m["gap"])
        p.append(ob)
    return p


def marks(m, arts):
    p = []
    for n in ("power", "video", "scsi", "ether", "printer", "modem", "adb", "adb2", "speaker", "mic"):
        z = PORTS[n]
        s = 6.0
        p.append(mark(m, arts, "q_" + n.rstrip("2"), s, (RX(39.2), FACE + 0.06, Z0 + z), (0, 0, -1), (-1, 0, 0)))
        p.append(mark(m, arts, "q_" + n.rstrip("2"), s + 0.4, (HW + 0.06, 381.2, Z0 + z), (0, 1, 0), (0, 0, 1)))
    left = (-1, 0, 0)
    p.append(mark(m, arts, "q_wave", 8.2, (RX(130.6), FACE + 0.06, Z0 + 262), left))
    p.append(mark(m, arts, "q_mains", 6.4, (RX(174.6), FACE + 0.06, Z0 + 262.6), left))
    p.append(mark(m, arts, "q_chain", 7.2, (RX(169.4), FACE + 0.06, Z0 + 47.4), left))
    p.append(plate(m, arts, "rating", 117.5, 47.5, (RX(104.3), FACE + 0.12, Z0 + 310.3), left))
    return p


def panel(m, arts):
    return [shell(m), *grille(m), *nubus(m), *coupler(m, INLET, 20.8, 27.8, False), *coupler(m, OUTLET, 25.6, 33.2, True), *sockets(m, arts), *screws(m), *marks(m, arts),
            geo.box("fill_lock", (12, 0.6, 46), (RX(169.4), 380, Z0 + 15), m["void"], 0)]  # fmt: skip
