"""Picture tube, monitor board, power supply and fan of the Kaypro II; case frame. Leads and yoke: kaypro_leads.py.

Tube and monitor board: ebay-2026-12-22/kaypro-ii/267699528229/06 and /08. Power supply: the Astec AA12350 of another
unit (video-frames/kaypro/internals/virtalahde-kortti-eOtCtfeDpNw-05m00s.jpg), because the photographed unit shows only
a corner of its own. ESTIMATE: depth of the tube, the parts of the monitor board that the tube hides, the solder sides, the
80 mm of the fan (photographs 07 and 08 disagree)."""

import math

import bits
import geo
import pipeline as pl

from machines import kaypro_case as kc
from machines import kaypro_layout as lay
from machines import kaypro_leads as kl

TX, TZ = kc.TUBE


def oval(w, h, r, y, bow=3.4):
    return geo.xz(kc.barrel(w, h, r, bow, TX, TZ), y)


def paint(ob, m, uv, col):
    """Give a turned or lofted object one flat colour of the atlas, so that it shares the draw of the small parts."""
    ob.data.materials.clear()
    ob.data.materials.append(m["bits"])
    for li in pl.layer(ob.data, "art").data:
        li.uv = uv[col]
    return ob


def tube(m, uv):
    """Glass with its steel band and ears, and the black cone."""

    def rim(w, h, r, d):
        return [
            geo.Vector((px, geo.tube_y(px - TX, pz, TZ, *kc.GLASS) + d, pz))
            for px, pz in kc.barrel(w, h, r, 3.4, TX, TZ)
        ]

    out = [
        geo.loft(
            "skirt",
            [rim(194.5, 146.5, 9, 0.3), oval(200, 152, 12, kc.PANEL + 22), oval(201, 153, 13, kc.PANEL + 30)],
            None,
            False,
            False,
        )
    ]
    out.append(
        geo.loft(
            "band",
            [
                oval(w, h, 13, kc.PANEL + d)
                for w, h, d in ((201, 153, 27), (204, 156, 27.4), (204, 156, 47.6), (199, 151, 48))
            ],
            None,
            False,
            False,
        )
    )
    cone = [oval(200, 152, 13, kc.PANEL + 47), oval(192, 146, 16, kc.PANEL + 58), oval(168, 128, 24, kc.PANEL + 78, 4), oval(134, 104, 30, kc.PANEL + 97, 4), oval(98, 78, 28, kc.PANEL + 112, 3),
            oval(66, 58, 24, kc.PANEL + 124, 2), oval(44, 42, 18, kc.PANEL + 132, 1)]  # fmt: skip
    ob = geo.loft("cone", cone, None)
    geo.shade(ob, math.radians(60))
    out.append(ob)
    for sx in (-1, 1):  # ears of the band, bolted to the front panel
        for sz in (-1, 1):
            x, z = TX + sx * 99.0, TZ + sz * 76.0
            pts = [
                (x - sx * 14, z + sz * 0),
                (x - sx * 2, z - sz * 14),
                (x + sx * 4.4, z + sz * 0.5),
                (x + sx * 1, z + sz * 5.5),
            ]
            ear = geo.prism("ear", pts, "y", kc.PANEL + 34, kc.PANEL + 36, None)
            out.append(ear)
            out.append(geo.cylinder("nut", 4.0, kc.PANEL + 36, kc.PANEL + 40, "y", None, (x - sx * 1.0, z), 6))
    colour = {"skirt": "skirt", "band": "band", "cone": "aquadag", "ear": "band", "nut": "pin"}
    return [paint(o, m, uv, colour[o.name.split(".")[0]]) for o in out]


def top_quad(k, w, h, name):
    k.quad([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], name)


def monitor(m, uv, rects):
    """Deflection board on three standoffs, as far as photograph 06 shows it."""
    k = bits.Kit(uv, rects)
    x0, x1, y0, y1 = lay.MONITOR
    z = lay.MONITOR_Z
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z).box(x1 - x0, y1 - y0, 1.6, "phenolic", floor=True)
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z + 1.65)
    top_quad(k, x1 - x0, y1 - y0, "p_monitor")
    for x, y in lay.STANDOFFS:
        k.at(x, y, 1.7).tube([(5, 0), (5, z - 1.8)], "nylon", "z", 12)
        k.at(x, y, z + 1.6).screw(3.4, 0, 1.8)

    def at(x, y, **kw):
        return k.at(x, y, z + 1.6, **kw)

    # flyback transformer: moulded pot, stopper with the anode lead, core
    at(-177, -76).tube([(19, 0), (19, 44), (17.6, 46), (6, 46.4), (6, 52), (5, 53)], "chip", "z", 28)
    at(-195, -76).tube([(5.4, 0), (5.4, 48), (3.4, 52), (2.0, 56)], "chip", "z", 12)
    at(-186, -76).box(14, 10.6, 44, "chip")
    at(-172, -76).box(30, 8, 6, "bead", z=47)
    # output transistor on its aluminium plate, with the paper label of the module
    at(-190, -141).box(3, 30, 46, "steel")
    at(-181, -141).box(18, 30, 3, "steel", z=43, floor=True)
    k.at(-191.6, -141, z + 24, rz=-90, rx=90)
    k.quad([(-13, -9, 0), (13, -9, 0), (13, 9, 0), (-13, 9, 0)], "l_monitor")
    for x, y, a in ((-199, -108, 80), (-197, -117, 70), (-200, -58, 80), (-140, -60, 0)):  # dipped film capacitors
        at(x, y, rz=a).box(18, 7, 13, "dipped", z=3, taper=1.6)
        for s in (-1, 1):
            at(x, y, rz=a).wire([(s * 6, 0, 4), (s * 6, 0, 0)], 0.5, "pin")
    at(-132, -165).tube([(9.6, 0), (9.6, 39), (9, 40, "captop")], "cap", "z", 20)
    at(-154, -172).tube([(8, 0), (8, 24), (7.4, 25)], "sheetwhite", "z", 18)
    at(-150, -152).box(13, 13, 26, "sheetwhite", taper=0.3)
    at(-112, -168).tube([(4.6, 0), (4.6, 14, "captop")], "cap", "z", 14)
    at(-100, -160).tube([(4, 0), (4, 12, "captop")], "cap", "z", 14)
    at(-118, -152).tube([(5, 0), (5, 24)], "wblue", "z", 12)
    # ESTIMATE from here: the tube hides this half
    at(-110, -110).box(26, 26, 5, "chip")
    at(-110, -110).tube([(9, 5), (9, 18), (6, 19)], "winding", "z", 18)
    for i, (x, y) in enumerate(
        ((-96, -80), (-96, -92), (-124, -74), (-150, -40), (-88, -68), (-92, -130), (-160, -110), (-146, -122))
    ):
        at(x, y).can(8 if i % 2 else 10, 13 + i % 3 * 3, "cap")
    for i in range(16):
        at(-150 + (i % 8) * 7.4, -72 - (i // 8) * 26, rz=90).axial(6.4, 1.2, 12, strip=f"res{i % 4}")
    for x, y in ((-134, -130), (-128, -108), (-104, -62)):
        at(x, y).tube([(2.4, 2), (2.4, 7)], "transistor", "z", 10)
    at(-170, -39).box(16, 5, 7, "white")
    for i in range(5):
        k.at(-170 + (i - 2) * 2.4, -35.4, z + 5.2).box(0.8, 3.0, 0.8, "pin", floor=True)
    at(-88, -180).box(13, 6, 3, "white")
    return [k.make("bits_monitor", m["bits"]), *kl.neck(m, uv, rects)]


def supply(m, uv, rects):
    """Astec AA12350: board on edge, its parts towards the front. u and v are millimetres on the squared-up photograph."""
    k = bits.Kit(uv, rects)
    x0, x1, z0, z1 = lay.PSU
    back = -17.0
    k.at((x0 + x1) / 2, back, (z0 + z1) / 2, rx=90).box(x1 - x0, z1 - z0, 1.6, "cream", z=-1.6, floor=True)
    k.at((x0 + x1) / 2, back - 0.05, (z0 + z1) / 2, rx=90)
    top_quad(k, x1 - x0, z1 - z0, "p_psu")
    k.at((x0 + x1) / 2, back + 1.65, (z0 + z1) / 2, rz=180, rx=90)
    top_quad(k, x1 - x0, z1 - z0, "p_solder")

    def at(u, v, h=0.0, turn=0.0):
        return k.at(x0 + u, back - h, z1 - v, ry=-turn, rx=90)

    for u, v in ((6, 5.5), (206, 6), (206, 98.5), (10, 98.5)):
        at(u, v).screw(3.2, 0, 1.8)
        at(u, v, -1.6).tube([(3, -11.6), (3, 0)], "nylon", "z", 10)
    # switching transistor in a TO-3 can on its finned heat sink
    for i in range(6):
        at(19, 25, 0, -24).box(40, 1.6, 30, "chip", y=-17 + i * 6.8)
    at(19, 25, 22, -24).box(38, 40, 3, "black", floor=True)
    at(19, 25, 25, -56).box(37, 24, 1.8, "steel", taper=0.3)
    at(19, 25, 26.8).tube([(10.6, 0), (10.6, 1), (9.8, 1.4), (9.8, 7), (9, 7.8)], "steel", "z", 22)
    for u, v in ((28, 14.5), (10.6, 40.5)):
        at(u, v, 26.8).screw(2.8, 0, 2)
    # transformer: core, copper foil, label
    at(70, 24).box(48, 44, 24, "transistor", taper=0.6)
    at(68.5, 24).box(27, 47, 33, "copperband", taper=1.4)
    at(68, 23, 33.1, 5)
    k.quad([(-13, -8, 0), (13, -8, 0), (13, 8, 0), (-13, 8, 0)], "l_volts")
    # screened box round the outputs: four walls
    for u, v, w, d in ((133, 2, 65, 1.2), (101.4, 41, 1.2, 78), (165.4, 41, 1.2, 78)):
        at(u, v).box(w, d, 30, "screenbox")
    for u, v, r, h in (
        (122, 14, 9.6, 27),
        (142.5, 14, 9.6, 27),
        (122, 32, 8.4, 25),
        (142, 32, 8.4, 25),
        (133, 42.6, 4.4, 14),
        (142.6, 43, 4.2, 12),
        (152.5, 44, 4.6, 14),
    ):
        at(u, v).tube([(r, 0), (r, h - 0.8), (r * 0.86, h, "captop")], "cap", "z", 18)
    for v, r in ((22, 8.6), (40.5, 8.6), (69, 8.8)):
        at(177, v).tube([(r, 0), (r, 26), (r * 0.84, 27, "captop")], "sky", "z", 18)
    at(181.6, 54).tube([(5, 0), (5, 17), (4.2, 17.6, "captop")], "cap", "z", 14)
    for u, v, r, h, a in (
        (11, 91, 8.6, 38, 0),
        (30, 81.6, 9, 40, 0),
        (47.6, 90, 9, 40, 0),
        (30, 100, 8.6, 36, 0),
        (26, 56, 4.6, 16, 0),
    ):  # mains capacitors
        at(u, v, 0, a).tube([(r, 0), (r, h - 0.8), (r * 0.84, h, "captop")], "cap", "z", 18)
    at(11, 91, 10).tube([(8.8, 0), (8.8, 16)], "wred", "z", 18)
    for i in range(5):
        at(112 + i * 2.6, 52.6, 0, 90).axial(7, 1.3, 12, strip="res3")
    for i in range(9):
        at(113 + i * 4.6 + (9 if i > 3 else 0), 67, 0, 90).axial(6.4, 1.2, 12, strip=f"res{i % 4}")
    for i in range(3):
        at(10 + i * 2, 60 + i * 4.6).axial(12 - 2 * i, 2.4 - i * 0.4, 19 - i * 2, "navy")
    at(139.6, 53).box(4, 11, 10, "dipped", taper=0.8)
    at(109, 67.4).box(4, 12, 10, "dipped", taper=0.8)
    at(125, 85 + 7).box(28, 22, 20, "kraft", taper=0.8)
    at(119.4, 92).box(7, 27, 22, "transistor", taper=0.3)
    at(84.5, 77.6).tube([(7.6, 3), (8, 4.6), (7.6, 6)], "capyellow", "z", 16)
    at(93.6, 92.6).box(6.6, 20, 14, "kraft", taper=0.4)
    at(80.6, 92.6).box(7, 17, 17, "chip", taper=0.4)
    for v in (81, 93.6):
        at(70, v).tube([(5.4, 0), (5.4, 9)], "chip", "z", 14)
    at(155, 91).box(19, 6.4, 8, "cream", taper=0.8)
    at(155, 99, 5).tube([(3.2, -14), (3.2, 14)], "glass", "x", 12)
    for s in (-1, 1):
        at(155 + s * 14, 99).box(8, 7, 9, "pin", taper=0.4)
    at(207, 52).box(5, 77, 4, "white")
    for i in range(10):
        at(207, 17 + i * 7.8, 4).box(1.1, 1.1, 7, "pin")
    at(191.4, 78, 0.12)
    top_quad(k, 14.6, 24, "l_astec")
    at(193, 31).tube([(5.4, 0), (5.4, 0.2)], "sheetwhite", "z", 18)
    kl.harness(k)
    return [k.make("bits_psu", m["bits"])]


def fan(m, uv, rects):
    """Fan in a cast frame on red grommets, behind the vents on the right: ringed motor towards the drives, label to the main board."""
    x, z = lay.FAN
    y0, y1, n = -48.0, -10.5, 40

    def ring(r, y):
        a = [2 * math.pi * (i + 0.5) / n for i in range(n)]
        return [geo.Vector((x + r * math.cos(q), y, z + r * math.sin(q))) for q in a]

    def square(h, y, r=7):
        pts = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            c, s = math.cos(a), math.sin(a)
            q = min(h / max(abs(c), abs(s)), (h - r) * (abs(c) + abs(s)) + r if abs(abs(c) - abs(s)) < 0.55 else 1e9)
            pts.append(geo.Vector((x + q * c, y, z + q * s)))
        return pts

    loops = [
        ring(36.5, y0),
        square(39.5, y0),
        square(39.5, y0 + 4),
        ring(38.4, y0 + 7),
        ring(38.4, y1 - 7),
        square(39.5, y1 - 4),
        square(39.5, y1),
        ring(36.5, y1),
    ]
    frame = paint(geo.loft("fan", loops, None, False, False, True), m, uv, "fan")
    k = bits.Kit(uv, rects)
    prof = [(3.0, 0.4, "bead"), (3.2, 1.6, "bead"), (4.0, 1.8), (16.6, 2.4), (17.4, 3.4, "fan"), (19.6, 3.4, "fan"), (20.2, 5.0, "bead"), (18.6, 5.4, "bead"), (18.6, 7.0, "fan"),
            (22.4, 7.4, "fan"), (23.0, 14.0, "bead"), (21.4, 14.6, "bead"), (21.4, 16.4, "fandark"), (19.0, 17.0), (19.0, 29.0), (14.0, 30.0)]  # fmt: skip
    k.at(x, y0, z).tube(prof, "fandark", "y", 28)
    for i in range(6):  # ribs on the cap of the motor
        a = 2 * math.pi * i / 6
        k.at(x + 10.5 * math.cos(a), y0 + 1.8, z + 10.5 * math.sin(a), ry=-math.degrees(a)).box(
            10, 1.4, 1.6, "fan", z=-0.8, floor=True
        )
    for i in range(5):  # blades
        a0 = 2 * math.pi * i / 5
        lo, hi = [], []
        for j in range(5):
            a, y = a0 + j * 0.2, y0 + 18 + j * 2.8
            lo.append((18.6 * math.cos(a), y, 18.6 * math.sin(a)))
            hi.append((35.0 * math.cos(a + 0.12), y, 35.0 * math.sin(a + 0.12)))
        k.at(x, 0, z)
        for j in range(4):
            q = [lo[j], hi[j], hi[j + 1], lo[j + 1]]
            for face in (q, q[::-1]):
                b = k._add(face)
                k.poly([b, b + 1, b + 2, b + 3], "fandark")
    for i in range(3):  # struts
        a = math.radians(90 + 120 * i)
        k.at(x + 29.5 * math.cos(a), y0 + 9.0, z + 29.5 * math.sin(a), ry=-math.degrees(a)).box(
            15, 4, 6, "fan", z=-3, floor=True
        )
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(x + sx * 34.6, 0, z + sz * 34.6).tube([(5.2, y1), (5.2, y1 + 6.6)], "grommet", "y", 6)
            k.at(x + sx * 34.6, 0, z + sz * 34.6).tube([(1.6, y0 - 1), (2.6, y0 - 0.6), (2.6, y0)], "solder", "y", 8)
    k.at(x - 39.5, -29, z, rz=-90, rx=90)
    k.quad([(-10, -13, 0.2), (10, -13, 0.2), (10, 13, 0.2), (-10, 13, 0.2)], "l_fan")
    for s in (-1, 1):  # its two leads, with push-on sleeves that sit on tabs of the bundle below
        c = x + kl.FAN_TAB[0] + s * 3.4
        kl.lead(
            k,
            [
                (x + 25 + s * 2, y0 + 3, z - 33),
                (c - 1, y0 - 10, z - 39),
                (c, y0 - 26, z - 40),
                (c, y0 - 31.5, z - 43.6),
                (c, y0 - 28, z - 47),
            ],
            0.9,
            "belt",
        )
        k.at(c, y0 - 22, z - 49.4).box(5.4, 12, 4.8, "pink", taper=0.5, floor=True)
    return [frame, k.make("bits_fan", m["bits"])]
