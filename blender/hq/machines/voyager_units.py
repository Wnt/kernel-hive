"""What fills the SPARCstation Voyager besides its boards: sheet metal, power supply, disk, diskette drive, speaker, the display's plug.
Places: voyager_inlayout.py. Sources and estimates: voyager.sources.md, "Inside".
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines import voyager_inlayout as lay
from machines import voyager_layout as L
from machines.dc5800_units import bx, pic
from machines.voyager_boards import FRONT, Kit
from machines.voyager_case import bx as solid
from machines.voyager_rear import PY


def wall(m):
    """Upright sheet between the video board and the CPU board, with its cut-outs."""
    top, foot = 200.0, 46.0
    outer = [
        (-173, 2.0),
        (56, 2.0),
        (56, foot),
        (62, 52.0),
        (166, 52.0),
        (166, 2.0),
        (173, 2.0),
        (173, 196),
        (170, top),
        (90, top),
        (90, 178),
        (69, 178),
        (69, top),
        (-2, top),
        (-4, top + 1.6),
        (-26, top + 1.6),
        (-28, top),
        (-57, top - 1),
        (-59, 178),
        (-74, 178),
        (-77, top),
        (-170, top),
        (-173, 196),
    ]
    holes = [
        kit.disc(-26, 193, 2.4, 12),
        kit.disc(-143, 112, 5, 14),
        kit.disc(20, 168, 3, 12),
        kit.disc(-110, 160, 4.4, 16),
        kit.disc(121, 160, 4.4, 16),
        geo.rrect(15, 14, 1.5, 2, -135.5, 53.4),
        geo.rrect(9, 20, 2, 2, -165.5, 180),
        geo.rrect(9, 20, 2, 2, 165.5, 180),
    ]
    a, b = lay.WALL
    return kit.sheet("wall", outer, holes, a, b, m["steel"], axis="y", back=True)


def chassis(m, arts, feet):
    """Floor, tunnel of the power supply and the wall: one riveted assembly that stays on the desk."""
    s = m["steel"]
    out = [*feet, wall(m), solid(-L.XB + 0.6, L.XB - 3, L.F + 4, 46.5, 1.0, 2.0, s, 0, 1, "floor")]
    x0, x1, y0, y1, z0, z1 = lay.TUNNEL
    out += [
        solid(x0, x1, y0, y0 + 0.9, z0, z1, s, 0, 1, "tunnel"),
        solid(x0, x1, y0, y1, z1 - 0.9, z1, s, 0.3, 1, "tunnel"),
        solid(x0, x1, y1 - 0.9, y1, z0, z1, s, 0, 1, "tunnel"),
    ]
    out.append(solid(x0, 8, y1, lay.WALL[0], z1 - 0.9, z1, s, 0, 1, "shelfsheet"))
    out.append(solid(-173.6, -172.8, 0.4, lay.WALL[0], 46.0, 199, s, 0, 1, "side"))
    k = Kit(arts)
    pic(k, "tunnel", ((x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.05), (1, 0, 0), (0, 1, 0), x1 - x0, y1 - y0)
    for x in (-150, -47.6, 53):  # copper springs that touch the front cover
        arc = [(y0 - 3.2 * math.sin(math.pi * i / 6), z1 - 2 - 13 * i / 6) for i in range(7)]
        for (p, q), (r, t) in zip(arc, arc[1:], strict=False):
            n = k.at()._add([(x - 5, p, q), (x - 5, r, t), (x + 5, r, t), (x + 5, p, q)])
            k.poly([n, n + 1, n + 2, n + 3], "copper")
            k.poly([n + 3, n + 2, n + 1, n], "copperd")
    a, b = lay.WALL
    for x, z in (*(lay.front(*q) for q in lay.VPINS), (30, 100), (-60, 62)):
        k.at(x, a, z, rx=90).tube([(2.6, 0), (2.6, 2.8)], "tin", "z", 10)
    for x, z in (*((-u, v) for u, v in (lay.rear(*q) for q in lay.PINS)), (-120, 142), (100, 142)):
        k.at(x, b, z, rx=-90).tube([(2.6, 0), (2.6, 5.3)], "tin", "z", 10)
    for x in (-111, 121):  # posts for the display's two captive screws
        k.at(x, 13.7, 178).tube([(3.0, 0), (3.0, 18), (1.7, 18, "hole")], "tin", "z", 14)
        bx(k, x - 6, x + 6, 15.6, 17.1, 180, 194, "alud")
    # locking lever of the diskette drive with its screw
    bx(k, 47, 61, 15.0, 17.1, 100, 128, "alud")
    k.at(54, 15.0, 114, rx=90).tube([(2.9, 0), (2.7, 1.2), (0.8, 1.3)], "tin", "z", 12)
    for x, z in ((-160, 190), (-96, 190), (-160, 152), (-90, 152), (160, 192), (20, 160), (90, 154)):
        k.at(x, a, z, rx=90).tube([(2.3, 0), (2.1, 0.35)], "alud", "z", 12)
    return [*out, k.make("bits_chassis", m["inside"])]


def ledge(m):
    """Strip between the base and the tower; here it belongs to the bottom front cover."""
    lip = solid(
        L.GAP0 + 1, L.GAP1 - 1, 5.05, 5.75, 44.6, 47.7, m["lavender"], 0, 1, "ledge"
    )  # behind the front cover's lower edge
    return [solid(-172, 172, -6.7, 5.1, 44.6, L.HB, m["lavender"], 0, 1, "ledge"), lip]


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.SUPPLY
    k = Kit(arts)
    bx(k, x0, x0 + 42, y0, y1, z0, z1, "psu")
    bx(k, x0 + 42, x1 - 24, y0 - 0.3, y1 + 0.3, z0 - 0.3, z1 + 0.3, "alu")
    bx(k, x1 - 24, x1, y0, y1, z0, z1, "psu")
    pic(k, "supply", ((x0 + x1) / 2, (y0 + y1) / 2, z1 + 0.36), (1, 0, 0), (0, 1, 0), x1 - x0, y1 - y0)
    pic(k, "supplylabel", ((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.36), (1, 0, 0), (0, -1, 0), 74, 46)
    # inlet for the mains plug, in the outer end; the door's plug stands in it
    bx(k, x0 - 0.1, x0 + 0.1, -50, -28, 14, 30, "hole")
    ring = [
        (
            x0 - 2.0 - 1.4 * math.sin(math.pi * i / 8),
            -13 + 9 * math.cos(math.pi * i / 8),
            9 - 5 * math.sin(math.pi * i / 8),
        )
        for i in range(9)
    ]
    k.at().wire([(x0 + 0.4, -4, 9), *ring, (x0 + 0.4, -22, 9)], 0.8, "tin", 6)
    # plug at the inner end that meets the base
    bx(k, x1, x1 + 1.8, -42, -18, 12, 26, "plastic")
    bx(k, x1 + 1.78, x1 + 1.82, -40, -20, 14, 24, "gold")
    return [k.make("bits_supply", m["inside"])]


def disk(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.DISK
    k = Kit(arts)
    bx(k, x0 + 2, x1 - 2, y0 + 2.4, y1 - 1, z0 + 0.8, z0 + 2.4, "wgreen")
    bx(k, x0, x1, y0 + 1, y1, z0 + 2.4, z1 - 1.4, "plastic")
    c, h = 8, z1
    pts = [
        (x0 + c, y0 + 3),
        (x1 - c, y0 + 3),
        (x1 - 1.6, y0 + 3 + c),
        (x1 - 1.6, y1 - 2),
        (x0 + 1.6, y1 - 2),
        (x0 + 1.6, y0 + 3 + c),
    ]
    lo, hi = k.at()._add([(x, y, h - 1.5) for x, y in pts]), k._add([(x, y, h) for x, y in pts])
    for i in range(6):
        k.poly([lo + i, lo + (i + 1) % 6, hi + (i + 1) % 6, hi + i], "disk")
    k.poly([hi + i for i in range(6)], "disk")
    pic(k, "disklabel", ((x0 + x1) / 2, -4, h + 0.03), (-1, 0, 0), (0, -1, 0), 50, 46)
    for x in (x0 + 6, (x0 + x1) / 2, x1 - 6):
        for y in (y0 + 13, y1 - 8):
            k.at(x, y, h).tube([(1.9, 0), (1.7, 0.7), (0.5, 0.75)], "tin", "z", 10)
    for i in range(22):  # its row of pins
        for j in (0, 1):
            k.at(x0 + 10 + i * 2.0, y0 + 0.2, z0 + 3.8 + 2 * j).box(0.5, 2.2, 0.5, "gold")
    # mounting plate with its two ears and screws
    bx(k, x0 - 7, x1 + 5, y0 + 14, y1 - 6, z0 - 0.3, z0 + 0.7, "alu")
    for x in (x0 - 3.6, x1 + 2.4):
        k.at(x, -18, z0 + 0.7).tube([(2.7, 0), (2.4, 1.6), (0.7, 1.7)], "tin", "z", 12)
    return [k.make("bits_disk", m["inside"])]


def diskette(m, arts, old):
    """Metal body of the diskette drive behind the closed model's bezel, flap and slot."""
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    k = Kit(arts)
    bx(k, x0, x1, y0, y1, z0, z1, "floppy")
    bx(k, x0 + 0.6, x1 - 6, y0 - 0.5, y0 + 0.1, z0 + 3, z1 - 3, "alu")
    pic(k, "drivetag", (105, y0 - 0.56, 132), (-1, 0, 0), (0, 0, -1), 62, 23)
    bx(k, x0 - 1.2, x0 + 0.2, y0 + 1.4, y1 - 1.4, z0 + 6, z0 + 34, "ivory")
    bx(k, 140.2, 175.0, 14.0, 15.4, z0 - 3, z1 + 1, "floppy")
    for x in (80, 126):
        for z in (z0 - 2.2, z1):
            bx(k, x - 5, x + 5, y1 - 1.2, y1 - 0.1, z, z + 2.2, "alud")
    for o in old:
        if o.name.startswith("drive"):  # bare metal: the closed model shows only its dark slot
            grey = [i for i, q in enumerate(o.data.materials) if q.name.startswith("cage")]
            uv = o.data.uv_layers.get("art") or o.data.uv_layers.new(name="art")
            for p in o.data.polygons:
                if p.material_index in grey:
                    for i in p.loop_indices:
                        uv.data[i].uv = arts["inside"]["patch"]["floppy"]
            for i in grey:
                o.data.materials[i] = m["inside"]
    return [*old, k.make("bits_diskette", m["inside"])]


def speaker(m, arts):
    x0, x1, z0, z1 = lay.SPEAKER
    k = Kit(arts, (0, 16.6, 0), FRONT)
    c, h = 9.0, 9.6
    pts = [
        (x0 + c, z0),
        (x1 - c, z0),
        (x1, z0 + c),
        (x1, z1 - c),
        (x1 - c, z1),
        (x0 + c, z1),
        (x0, z1 - c),
        (x0, z0 + c),
    ]
    lo, hi = k.at()._add([(x, z, 0) for x, z in pts]), k._add([(x, z, h - 2) for x, z in pts])
    for i in range(8):
        k.poly([lo + i, lo + (i + 1) % 8, hi + (i + 1) % 8, hi + i], "plastic")
    k.poly([hi + i for i in range(8)], "plastic")
    k.poly([lo + i for i in reversed(range(8))], "plastic")
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    k.at(x, z, h - 2).tube(
        [
            (18, 0),
            (17.4, 1.4),
            (16.2, 1.6),
            (15.0, 0.6),
            (13.4, 1.8),
            (11.6, 1.5, "lid"),
            (7.4, -0.9 + 1.0, "plastic"),
            (5.4, 1.4),
            (2.6, 1.9),
        ],
        "plastic",
        "z",
        36,
    )
    for s, col in ((-1, "wblack"), (1, "wyellow")):  # leads through the wall to a plug for the CPU board
        k.at().lead(
            [
                (-134.8 + s, z0 + 4, 0.4),
                (-135.4 + s, 53.4, -0.4),
                (-135.4 + s, 53.4, -8),
                (-135.4 + s * 1.3, 53.4, -13.2),
            ],
            0.7,
            col,
            5,
            4,
        )
    bx(k, -139.2, -131.6, 48.6, 57.6, -18.6, -13.0, "white")
    return [k.make("bits_speaker", m["inside"])]


def foot(m, arts, bracket):
    """The hinged foot of the display with the plug that drops into the video board, and its two captive screws."""
    k = Kit(arts)
    bx(k, -22.4, 33.8, 5.2, 8.4, 153.0, 167.6, "plastic")
    pic(k, "conn68", (5.7, 6.8, 152.97), (-1, 0, 0), (0, 1, 0), 52, 2.9)
    pic(k, "unitlabel", (6, 8.06, 184), (-1, 0, 0), (0, 0, 1), 58, 20)
    for x in (-90, 102):
        k.at(x, 5.6, 162).tube([(1.5, 0), (1.5, 6)], "tin", "z", 10)
    for i in range(6):
        k.at(-80 + 34.4 * i, 8.0, 174 if i % 2 else 198, rx=-90).tube(
            [(2.1, 0), (1.9, 0.8), (0.6, 0.85)], "tin", "z", 10
        )
    return [*bracket, k.make("bits_foot", m["inside"])]


def fit(m, front, base):
    """Openings of the hidden sides: the shelf lets the display's plug and screws through, the base's left arm the power supply."""
    for o in front:
        if o.name == "shelf":
            geo.cut(
                o,
                [
                    solid(-24, 35.4, 4.0, 8.55, 160, 170),
                    solid(-92, -88, 4.0, 7.6, 160, 170),
                    solid(100, 104, 4.0, 7.6, 160, 170),
                ],
            )
    for o in base:
        if o.name.startswith("baserear"):
            geo.cut(o, [solid(-180, -160, -10, 1.2, -2, 43.4)], m["shade"])


def openings(m, panel):
    """Holes in the port panel for the sockets of the I/O board; the closed model has the flanges lying on it."""
    P, z, e = L.PORT, L.PZ, 0.12
    for n, w, h in (
        ("scsi", 54.0, 10.4),
        ("par", 33.0, 10.4),
        ("video", 53.0, 11.6),
        ("serial", 53.0, 11.6),
        ("dc", 25.4, 8.6),
        ("kbd", 13.6, 13.6),
    ):
        zz = z + 0.4 if n == "kbd" else z
        geo.cut(
            panel,
            [solid(P[n] - w / 2 - e, P[n] + w / 2 + e, PY - 5, PY + 1.2, zz - h / 2 - e, zz + h / 2 + e)],
            m["lavender"],
        )
