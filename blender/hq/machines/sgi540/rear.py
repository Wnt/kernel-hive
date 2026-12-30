"""Rear of the Silicon Graphics 540: plastic panel with its three vent fields, supply inlet, socket plate, serial digital video plate and six PCI slots.

Every place is read off the straight rear photo with `R`; connectors have their standard sizes."""

import commodore as cbm
import geo
import ports

from machines.sgi540 import kit as k
from machines.fuel.kit import chain, inset, sheet, smooth
from machines.sgi540.art import MESH
from machines.sgi540.kit import PANEL, R, STEEL

Y = PANEL
IO = STEEL + 1.0  # face of the socket plate
SMOOTH = (
    (118, 170),
    (150, 128),
    (230, 101),
    (315, 91),
    (400, 88),
    (480, 91),
    (560, 100),
    (630, 122),
    (657, 150),
    (668, 250),
    (676, 450),
    (684, 700),
    (690, 1100),
    (686, 1400),
    (672, 1680),
    (640, 1930),
)
VENTS = [  # (left, bottom, tops at both ends, right edges of the openings, their width, ribs)
    ("psu", 326, 658, (303, 342), (357, 405, 452, 500, 548, 595, 643), 17, (483,)),
    ("case", 314, 1249, (803, 806), (377, 441, 508, 571, 631), 22, (951, 1101)),
    ("pci", 499, 1880, (1469, 1471), (553, 616), 20, (1605, 1744)),
]
USB = ((143, 925), (167, 925))
SLOT0, PITCH = 1499.0, 58.75  # upper edge of the first slot, photo pixels


def spot(px, pz):
    return R(px, pz)


def quad(x0, z0, x1, z1):
    (a, b), (c, d) = R(x1, z1), R(x0, z0)
    return [(a, b), (c, b), (c, d), (a, d)]


def box(name, x0, z0, x1, z1, y0, y1, mat, r=0.0):
    (a, b), (c, d) = R(x1, z1), R(x0, z0)
    return geo.box(name, (c - a, y1 - y0, d - b), ((a + c) / 2, (y0 + y1) / 2, b), mat, r, 1)


def upright(obs, x, z):
    """Connector built at 0, 0 facing the rear, turned a quarter so that its first pin side points up."""
    return [geo.move(o, (x, 0, z), (0, 90, 0)) for o in obs]


def decal(m, arts, name, px, pz, h, y, mat="decal", w=None):
    rect, asp = arts[name]
    x, z = R(px, pz)
    return geo.decal("d_" + name, w or h * asp, h, (x, y + 0.12, z), (-1, 0, 0), (0, 0, 1), m[mat], rect)


def outline():
    return chain(
        smooth([R(*p) for p in SMOOTH], 14),
        [R(632, 1953), R(100, 1945)],
        smooth([R(97, 1920), R(86, 1500), R(80, 1100), R(94, 620), R(108, 300), R(118, 170)], 24),
        r=4,
        step=22,
    )


def panel(m, arts):
    """The plastic panel, its openings and the slanted slats of the vents."""
    ring = outline()
    ob = geo.prism("rearpanel", ring, "y", Y - 3.0, Y, m["slate"])
    cut = []
    for _name, x0, z1, (ta, tb), rights, _w, _ribs in VENTS:
        cut.append(
            geo.prism(
                "s", [R(x0, z1), R(rights[-1] + 1, z1), R(rights[-1] + 1, tb), R(x0, ta)], "y", Y - 9, Y + 9, None
            )
        )
    cut.append(box("s", 107, 757, 239, 1383, Y - 9, Y + 9, None, 1.0))
    cut.append(box("s", 304, 1284, 617, 1427, Y - 9, Y + 9, None, 1.0))
    cut.append(box("s", 121, 1492, 428, 1874, Y - 9, Y + 9, None, 1.0))
    cut.append(box("s", 233, 390, 319, 498, Y - 9, Y + 9, None, 1.0))
    for q in ((223, 182), (618, 194), (221, 619), (601, 766)):
        x, z = R(*q)
        cut.append(geo.cylinder("s", 5.9, Y - 9, Y + 9, "y", None, (x, z), 18))
    geo.cut(ob, cut, m["slate"])
    slats = []
    for _name, x0, z1, (ta, tb), rights, w, ribs in VENTS:
        left = x0
        for r in rights:
            f0, f1 = (left - x0) / (rights[-1] - x0), (r - x0) / (rights[-1] - x0)
            a, b = R(left, z1), R(r - w, z1)
            t0, t1 = R(0, ta + (tb - ta) * f0)[1], R(0, ta + (tb - ta) * f1)[1]
            loop = [
                [(a[0], Y - 0.2, z), (b[0], Y - 7.0, zz), (b[0], Y - 8.2, zz), (a[0], Y - 1.6, z)]
                for z, zz in ((a[1], a[1]), (t0, t1))
            ]
            slats.append(geo.loft("rearslat", loop, m["slate"]))
            if r != rights[-1]:
                p, q = R(r, z1), R(r + 7, z1)
                slats.append(
                    geo.prism(
                        "rearslat",
                        [(p[0], p[1]), (q[0], p[1]), (q[0], t1), (p[0], t1)],
                        "y",
                        Y - 7.5,
                        Y - 0.1,
                        m["slate"],
                    )
                )
                left = r + 7
        for z in ribs:
            slats.append(box("rearslat", x0, z - 1.5, rights[-1], z + 1.5, Y - 6.0, Y - 0.15, m["slate"]))
    for q in (
        ("s1", 107, 757, 239, 1383),
        ("s2", 304, 1284, 617, 1427),
        ("s3", 121, 1492, 428, 1874),
    ):  # walls of the three plate openings
        a = chain(quad(*q[1:]), r=1, step=60)
        b = inset(a, -1.2)
        slats.append(
            geo.loft(
                "rearwall",
                [
                    geo.xz(a, Y - 0.2),
                    geo.xz(b, Y - 0.2),
                    geo.xz(b, STEEL + 0.4),
                    geo.xz(a, STEEL + 0.4),
                    geo.xz(a, Y - 0.2),
                ],
                m["slate"],
                False,
                False,
            )
        )
    strip = geo.prism(
        "rearstrip",
        [(x, z) for x, z in chain(quad(245, 752, 298, 1393), r=2, step=60)],
        "y",
        Y - 0.5,
        Y + 0.7,
        m["slate"],
        0.4,
        1,
    )
    out = [ob, *slats, strip]
    for name, px, pz, h in (("net", 288, 795, 5.4), ("fire", 286, 846, 6.0), ("fire", 286, 881, 6.0), ("usb", 262, 929, 4.6), ("usb", 286, 929, 4.6), ("serial", 282, 1007, 6.0), ("par", 281, 1058, 5.0),
                            ("display", 282, 1110, 4.6), ("mic", 258, 1177, 6.0), ("phones", 281, 1177, 6.0), ("sound_l", 258, 1233, 5.0), ("sound_l", 282, 1233, 5.0), ("sound_r", 258, 1275, 5.0),
                            ("sound_r", 282, 1275, 5.0), ("camera", 258, 1317, 5.6), ("camera", 282, 1317, 5.6), ("camera_s", 258, 1358, 5.6), ("camera_s", 282, 1358, 5.6)):  # fmt: skip
        out.append(decal(m, arts, name, px, pz, h, Y + 0.7))
    out.append(decal(m, arts, "lock", 412, 194, 5.0, Y))
    out.append(decal(m, arts, "plate", 478, 729, 36.5, Y))
    out.append(box("sticker", 440, 182, 561, 231, Y - 0.2, Y + 0.25, m["white"], 0.1))
    return out


def rim(m):
    """Frame between the panel and the edge of the case."""
    out = [k.section_point(i, 1.0) for i in range(len(k.AT_REAR))]
    case = k.inward(out, 3.2)
    left = [
        (-98.0, k.FOOT + 0.5),
        (-100, 100),
        (-105.5, 185),
        (-110, 320),
        (-113, 438),
        (-111.5, 523),
        (-107, 624),
        (-104, 648),
        (-90, 652),
    ]
    ring = chain([(x, z + k.rise(577, z)) for x, z in case][::-1], left[::-1], r=3, step=22)
    hole = outline()
    a = geo.prism("rearframe", ring, "y", Y - 4, 576.0, m["slate"])
    geo.cut(a, [geo.prism("s", hole, "y", Y - 30, 600, None)], m["slate"])
    geo.bevel(a, 1.2, 1, 50)
    return [a]


def screw_in(m, arts, px, pz, y, r=3.6):
    x, z = R(px, pz)
    return ports.screw(m, arts, x, z, y, r, 1.8, "steel", 12)


def latch(m):
    """Blue button that lets the side cover go, with the lock's slot under it."""
    x, z = R(400, 118)
    out = [geo.cylinder("latchbutton", 8.0, Y - 1, Y + 8.5, "y", m["blue"], (x, z), 28, 1.2)]
    tail = [(x + 1, z - 7.9), (x + 12.5, z - 7.4), (x + 13, z - 4), (x + 7, z + 3), (x + 2, z + 7.6), (x - 3, z)]
    out.append(geo.prism("latchbutton", tail, "y", Y - 1, Y + 4.5, m["blue"], 1.0, 1))
    out.append(box("lockslot", 368, 165, 395, 181, Y - 0.6, Y + 0.4, m["steel"], 0.3))
    out.append(box("lockslot", 371, 169, 392, 176, Y - 0.6, Y + 0.5, m["void"]))
    return out


def usb(m, px, pz):
    x, z = R(px, pz)
    y = IO
    o = [
        (geo.rrect(5.6, 13.2, 0.5, 1), y - 4),
        (geo.rrect(5.6, 13.2, 0.5, 1), y + 0.6),
        (geo.rrect(4.6, 12.2, 0.4, 1), y + 0.6),
        (geo.rrect(4.6, 12.2, 0.4, 1), y - 5),
    ]
    return [ports.turned("usb", o, m["steel"], x, z), ports.plate("usb", geo.rrect(4.7, 12.3, 0.4, 1), x, z, y - 4.6, m["void"]),
            geo.box("usb", (1.8, 5.2, 10.6), (x + 0.9, y - 2.6, z - 5.3), m["black"], 0.2, 1)]  # fmt: skip


def firewire(m, px, pz):
    x, z = R(px, pz)
    y = IO
    hole = [(-5.6, -2.3), (3.4, -2.3), (5.6, -0.9), (5.6, 0.9), (3.4, 2.3), (-5.6, 2.3)]
    body = geo.box("firewire", (13.4, 6, 7.0), (x, y - 2.0, z - 3.5), m["black"], 0.4, 1)
    geo.cut(body, [geo.prism("s", [(x - a, z + b) for a, b in hole], "y", y - 4, y + 5, None)], m["void"])
    return [body, geo.box("firewire", (8.2, 4.0, 1.3), (x + 0.6, y - 1.8, z - 0.65), m["dark"], 0.1, 1)]


def io_plate(m, arts):
    """System board's socket plate with the flat panel card in its opening beside the network socket."""
    plate = box("ioplate", 107, 757, 239, 1383, IO - 1.2, IO, m["zinc"])
    out = [plate]
    x, z = R(152, 792)
    holes = [geo.box("s", (15.9, 8, 13.9), (x, IO, z - 6.95), None, 0)]
    for q in USB:
        a, b = R(*q)
        holes.append(geo.box("s", (5.5, 8, 13.1), (a, IO, b - 6.55), None, 0))
    for px in (142, 185):
        a, b = R(px, 1353)
        holes.append(geo.cylinder("s", 5.6, IO - 5, IO + 5, "y", None, (a, b), 20))
    geo.cut(plate, holes, m["void"])
    out += ports.rj45(m, x, z, IO + 0.4, up=True)
    for q in ((149, 843), (149, 879)):
        out += firewire(m, *q)
    for q in USB:
        out += usb(m, *q)
    x, z = R(145, 1002)
    out += upright(ports.dsub(m, arts, 9, 0, 0, IO, None, True), x, z)
    x, z = R(201, 1055)
    out += upright(ports.dsub(m, arts, 25, 0, 0, IO, "db25"), x, z)
    x, z = R(145, 1106)
    out += upright(ports.dsub(m, arts, 9, 0, 0, IO, "hd15"), x, z)
    for px in (144, 184):
        x, z = R(px, 1171)
        out += ports.jack(m, x, z, IO, 4.0, 1.8, 2.2, "greenjack")
    for pz, core in ((1228, "rcawhite"), (1269, "rcared"), (1309, "rcayellow")):
        for px in (143, 183):
            x, z = R(px, pz)
            out += cbm.rca(m, x, z, IO, 1, core, 5.6)
    for px in (142, 185):
        x, z = R(px, 1353)
        out += ports.minidin(m, arts, x, z, IO)
    for q in ((163, 1196), (163, 1248), (163, 1290)):
        out += screw_in(m, arts, *q, IO, 2.4)
    # flat panel card: its bracket fills the opening, with the 36-way socket of the 1600SW
    px, pz = 197, 824
    out.append(box("lcdcard", px - 14, pz - 58, px + 14, pz + 62, IO, IO + 1.0, m["zinc"], 0.4))
    x, z = R(px, pz)
    shell = [
        (geo.rrect(31.0, 8.6, 1.4, 2), IO + 0.8),
        (geo.rrect(31.0, 8.6, 1.4, 2), IO + 4.6),
        (geo.rrect(29.0, 6.6, 1.0, 2), IO + 4.6),
        (geo.rrect(29.0, 6.6, 1.0, 2), IO + 1.2),
    ]
    out += upright([ports.turned("lcdport", shell, m["steel"]), ports.plate("lcdport", geo.rrect(29.1, 6.7, 1, 2), 0, 0, IO + 1.6, m["void"]),
                    ports.plate("lcdport", geo.rrect(26, 4.4, 0.4, 1), 0, 0, IO + 3.6, m["print"], arts["lcd36"][0], (26, 4.4))], x, z)  # fmt: skip
    for dz in (-53, 54):
        out += screw_in(m, arts, px, pz + dz, IO + 1.0, 2.6)
    return out


def bnc(m, px, pz):
    x, z = R(px, pz)
    y = STEEL + 0.8
    hexa = ports.circle(8.6, 6)
    out = [ports.turned("bnc", [(hexa, y), (hexa, y + 2.4)], m["steel"], x, z, False, True)]
    c = ports.circle
    out.append(
        ports.turned(
            "bnc",
            [
                (c(6.4, 16), y + 2),
                (c(6.4, 16), y + 4),
                (c(4.9, 16), y + 4.2),
                (c(4.9, 16), y + 14),
                (c(4.1, 16), y + 14),
                (c(4.1, 16), y + 8),
            ],
            m["steel"],
            x,
            z,
        )
    )
    out.append(ports.plate("bnc", c(4.2, 16), x, z, y + 9, m["gold"]))
    out.append(geo.cylinder("bnc", 1.0, y + 8, y + 12.4, "y", m["gold"], (x, z), 8))
    for s in (-1, 1):
        out.append(
            geo.cylinder("bnc", 1.0, z + s * 4.6, z + s * 6.0, "z", m["steel"], (x, y + 11.6), 8)
            if s > 0
            else geo.cylinder("bnc", 1.0, z - 6.0, z - 4.6, "z", m["steel"], (x, y + 11.6), 8)
        )
    return out


def sdi_plate(m, arts):
    y = STEEL + 0.8
    out = [box("sdiplate", 304, 1284, 578, 1427, STEEL - 0.6, y, m["zinc"])]
    out.append(box("sdiplate", 576, 1339, 601, 1369, STEEL - 0.6, y, m["zinc"], 0.4))
    for px in (333, 393, 467, 527):
        out += bnc(m, px - 1, 1303) + bnc(m, px - 2, 1397)
    out += screw_in(m, arts, 589, 1354, y, 3.0)
    rect, _ = arts["sdi"]
    x, z = R(430, 1350)
    out.append(geo.decal("d_sdi", 82.0, 15.6, (x, y + 0.1, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out


def slot_z(i):
    """Upper and lower photo edge of PCI slot i, 0 at the top."""
    a = SLOT0 + PITCH * i
    return a, a + 36.8


def pci(m, arts):
    frame = box("pciframe", 121, 1492, 428, 1874, STEEL - 3.4, STEEL + 0.4, m["zinc"])
    geo.cut(
        frame, [box("s", 145, slot_z(i)[0], 424, slot_z(i)[1], STEEL - 9, STEEL + 9, None) for i in range(6)], m["dark"]
    )
    out = [frame]
    for i in range(6):
        a, b = slot_z(i)
        out.append(box(f"pciblank_{i + 1}", 141, a - 3, 427, b + 3, STEEL - 4.6, STEEL - 3.3, m["zincwarm"]))
    return out


def inlet(m):
    """Supply inlet, lying on its side."""
    x, z = R(277, 444)
    out = [box("inlet", 233, 390, 319, 498, STEEL - 1, STEEL + 1.2, m["steel"])]
    geo.cut(out[0], [box("s", 243, 400, 314, 494, STEEL - 9, STEEL + 9, None)], m["dark"])
    hole = ports.iec_outline(24.6, 16.8, 4.4)
    ring = ports.iec_outline(30.0, 21.4, 4.4)
    body = ports.turned(
        "inlet", [(ring, STEEL - 1), (ring, STEEL + 3.4), (hole, STEEL + 3.4), (hole, STEEL - 13)], m["black"]
    )
    floor = ports.plate("inlet", hole, 0, 0, STEEL - 12.5, m["void"])
    return out + [geo.move(o, (x, 0, z), (0, -90, 0)) for o in (body, floor, *ports.blades(m, 0, 0, STEEL + 3.0))]


def steel(m, arts):
    """Steel seen through the vents, and the heads in the panel's round openings."""
    out = []
    for name, x0, z1, (ta, _tb), rights, _w, _ribs in VENTS:
        a = R(rights[-1] + 5, z1 + 5)
        b = R(x0 - 4, ta - 5)
        pts = [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])]
        out.append(sheet("mesh_" + name, pts, lambda x, z: STEEL - 0.6, m["mesh"], MESH, 400.0))
    for q in ((223, 182), (618, 194), (221, 619), (601, 766)):
        x, z = R(*q)
        out.append(geo.cylinder("rearscrew", 6.6, STEEL - 0.4, STEEL + 1.0, "y", m["steel"], (x, z), 18))
        out += ports.screw(m, arts, x, z, STEEL + 1.0, 3.7, 2.2, "steel", 12)
    out.append(geo.prism("fill_rear", inset(outline(), 3), "y", STEEL - 10, STEEL - 9, m["void"]))
    return out


def rear(m, arts):
    bent = k.shear([*panel(m, arts), *rim(m), *latch(m)])
    return bent + io_plate(m, arts) + sdi_plate(m, arts) + pci(m, arts) + inlet(m) + steel(m, arts)
