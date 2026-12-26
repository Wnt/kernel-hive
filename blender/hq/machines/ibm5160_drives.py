"""Power supply and the two drives of the IBM 5160. Sources: ibm5160.sources.md, "Inside"."""

import math

import geo

try:
    import bpy
except ImportError:
    bpy = None

from machines import ibm5160_layout as lay
from machines import ibm5160_rear as rear
from machines import ibm5160_unit as unit
from machines.ibm5160_boards import BX, BY, BZ, TOP, Kit, chips, sheet, small

# --- power supply ---------------------------------------------------------------------------

PX0, PX1, PY0, PZ0, PZ1 = 5.0, 221.0, 258.0, 5.6, 124.0


def power_supply(m, arts):
    z = m["bracket"]
    y1 = rear.FACE - 1.4
    pts = [(PX0, PY0), (PX1, PY0), (PX1, 353), (232.6, 353), (232.6, y1), (PX0, y1)]
    box = geo.prism("psubox", pts, "z", PZ0, PZ1, z, 0.8, 2)
    slots = []
    cx, cy = 164.0, 313.0  # fan under the top: eight columns of three slots, two shorter columns outside them
    places = [((j - 1) * 30.0, (i - 3.5) * 8.3) for i in range(8) for j in range(3)] + [
        (sx * 15.0, sy * 37.5) for sx in (-1, 1) for sy in (-1, 1)
    ]
    for x, y in places:
        slots.append(geo.prism("s", geo.rrect(26.5, 6.0, 2.9, 3, cx + x, cy + y), "z", PZ1 - 7, PZ1 + 3, None))
    geo.cut(box, slots, m["pit"])
    # notches in the underside, where the case's two hooks take it and where the side rail of the pan stands
    hooks = [geo.box("s", (27.6, 30, 7), (x, PY0 + 12, PZ0 - 0.5), None, 0) for x in (70, 180)]
    geo.cut(
        box, [*hooks, geo.box("s", (2.6, y1 - PY0 + 4, 10.5), (215.4, (PY0 + y1) / 2, PZ0 - 0.5), None, 0)], m["pit"]
    )
    out = [box, *rear.supply(m, arts), *rear.switch(m, arts)]
    for x, y in (
        (cx - 41, cy - 40),
        (cx + 41, cy - 40),
        (cx - 41, cy + 40),
        (cx + 41, cy + 40),
        (26, y1 - 5),
        (113, y1 - 5),
        (214, y1 - 5),
        (226, 362),
    ):
        out.append(geo.cylinder("psuscrew", 3.2, PZ1 - 0.2, PZ1 + 1.4, "z", m["steel"], (x, y), 14, 0.5))
    k = Kit(arts)
    k.at(cx, cy, PZ1 - 6.9).tube([(37, 0), (37, 0.3), (17, 0.4, "chip"), (17, 1.5)], "black", "z", 24)
    for i in range(7):
        k.at(cx, cy, PZ1 - 6.4, i * 360 / 7).box(9, 20, 0.5, "chip", y=26)
    k.at(61, 331, PZ1 + 0.12, 180).label("caution", 96, 132)
    k.at(166, y1 - 25.2, PZ1 + 0.12, -90).label("astec", 50, 75)
    k.at(PX0 - 0.1, 296, 70, ry=-90).tube([(9, 0), (9, 1.5), (6, 1.6)], "wblack", "z", 14)  # bush for the leads
    out.append(k.make("bits_psu", m["inside"]))
    return out


WIRES = ["wred", "wred", "wred", "wwhite", "wblack", "wblack", "wblack", "wblack", "wblue", "wyellow", "worange"]


def power_leads(m, arts):
    """P8 and P9 on the system board, and one plug for each drive."""
    k = Kit(arts)
    a, h = lay.POWER
    x, z = BX + h, BZ
    for i, c in enumerate(WIRES):
        y = BY - a + (i - 5) * 3.96
        s = i - 5
        k.at().lead(
            [
                (PX0 + 1, 300 + s * 0.8, 70 + (i % 3) * 2.4),
                (PX0 - 9, 302 + s * 1.2, 72 + (i % 3) * 2.4),
                (PX0 - 17, 322 + s * 3, 62),
                (x - 1.0, y, z + 34),
                (x + 0.4, y, z + 14),
            ],
            0.95,
            c,
        )
    for y in (BY - a - 11.9, BY - a + 11.9):
        k.at(x + 0.5, y, z + 4.6).box(6.4, 22.8, 12.4, "nylon")
    drives = (((-68.0, 254.0, 52.0), (-1.4, 0, 0)), ((98.0, 252.0, 54.0), (1.2, 0, 0)))
    for (px, py, pz), _ in drives:
        for i, c in enumerate(("wyellow", "wblack", "wblack", "wred")):
            o = (i - 1.5) * 5.08
            right = px > 0  # round the corner of the supply, not through it
            mid = (PX0 - 13, 255 if right else 268, 60 + i * 2)
            k.at().lead(
                [
                    (PX0 + 1, 284 + i, 66 + i),
                    (PX0 - 8, 280 + i * 2, 64 + i * 2),
                    mid,
                    ((px + mid[0]) / 2 + o * 0.4, 253.5 if right else 256.5, 57 + i * 0.6),
                    (px + o, py - 2, pz + 0.6),
                    (px + o, py - 8, pz),
                ],
                0.95,
                c,
            )
        k.at(px, py - 9, pz - 4).box(21, 12, 8.4, "nylon")
    return [k.make("bits_leads", m["inside"])]


# --- drives ---------------------------------------------------------------------------------


def front_of(m, arts, which):
    """A drive front of the closed model, where it stands there."""
    f, at = {"fd": (unit.diskette, unit.FD), "hd": (unit.fixed_disk, unit.HD)}[which]
    obs = []
    for p in f(m, arts):
        if p.name.startswith("fill_"):  # the drive itself stands there
            bpy.data.objects.remove(p)
        else:
            obs.append(geo.move(p, at))
    return obs


def diskette_drive(m, arts):
    out = front_of(m, arts, "fd")
    x0 = unit.U0 + 161.5
    x1, z0 = x0 + 146.0, 37.4
    al = m["bracket"]
    out += [geo.box("tmside", (3.2, 186, 58), (x + s * 1.6, 142, z0), al, 0.6, 1) for x, s in ((x0, 1), (x1, -1))]
    deck = geo.box("tmdeck", (139.6, 150, 5), ((x0 + x1) / 2, 160, 74), al, 0.6, 1)
    out += [deck, geo.box("tmrear", (139.6, 3, 34), ((x0 + x1) / 2, 233, 44), al, 0.4, 1)]
    cx = (x0 + x1) / 2
    k = Kit(arts)
    for x in (x0 + 8, x1 - 8):  # black guides for the diskette and the frame behind the front
        k.at(x, 100, 79).box(9, 104, 16, "wblack")
        k.at(x, 56, 79).box(14, 14, 30, "wblack")
    k.at(cx, 52, 92).box(130, 7, 16, "wblack")
    k.at(cx, 52, 40).box(130, 7, 30, "wblack")
    # clamp arm: a cast frame with two diagonal struts, from the bar at the front to the hub
    for s in (-1, 1):
        k.at().poly_bar((cx + s * 23, 66, 104), (cx + s * 7, 94, 106), 5, 4, "cast")
        k.at(cx + s * 9, 62, 106.5).tube([(3, 0), (3, 1.6), (1.6, 2.2)], "solder", "z", 10)
    k.at(cx, 62, 102).box(50, 11, 4, "cast")
    k.at(cx, 96, 104).box(22, 12, 4, "cast")
    k.at(cx, 118, 82).tube([(20, 0), (20, 10), (12, 11), (12, 20)], "hub", "z", 20)
    k.at(cx + 38, 196, 40).tube([(17, 0), (17, 34), (14, 35)], "cast", "z", 18)  # spindle motor
    # under the drive: flywheel with its belt to the motor
    k.at(cx, 118, 39).tube([(45, 0), (45, 6), (40, 6.1), (40, 9)], "hub", "z", 32)
    for s in (-1, 1):
        k.at().poly_bar((cx + s * 44 * 0.95, 124 + s * 12, 42), (cx + 38 + s * 6, 199 + s * 2, 42), 1.0, 4.4, "belt")
    k.at(cx + 38, 196, 38.4).tube([(7, 0), (7, 6)], "hub", "z", 14)
    k.at(cx - 44, 176, 42).box(42, 42, 26, "hdblack")  # stepper
    b = lay.tandon()
    p = Kit(arts, (x1 - 7.5, 95.0, 110.0), TOP)
    sheet(p, b)
    chips(p, b)
    small(p, b)
    for i, (h, n) in enumerate(((122, 5), (110, 5), (99, 4), (90, 4), (79, 4))):  # red plugs of the drive's own leads
        p.at(140, h - 2, 0.2).box(11, 2.5 * n - 0.6, 9.5, "connred")
        for j in range(n - 1):
            w = h - 2 + (j - (n - 2) / 2) * 2.5
            p.at().lead(
                [(145, w, 5), (150, w - 1, 6 + i % 2), (151, w + 3, -4), (138, 60 + 4 * j + 6 * i, -26)],
                0.55,
                "wwhite" if j % 3 else "wred",
                4,
                3,
            )
    p.at(0, 21, 0.2).box(12, 27, 8, "wblack")
    for j in range(10):
        p.at(8.5, 9 + 2.54 * j, 0.6).box(9, 0.64, 0.64, "gold")
    for x, y in ((7, 126), (134, 126), (7, 5), (134, 5)):
        p.at(x, y, 0).screw(2.7)
        p.at(x, y, -31).tube([(2.6, 0), (2.6, 29.2)], "plate", "z", 8)
    p.at(141.6, 27, -1.6).box(5, 51, 1.6, "gold", floor=True)
    return [*out, k.make("bits_tm", m["inside"]), p.make("bits_tmpcb", m["inside"])]


# outline of the ST-412's cover from above, x from its right edge, y from its front edge
ST = [(0, 0), (-128, -2), (-146, 17), (-146.5, 160), (-131, 181), (-109, 199), (-45, 200), (-20, 191), (0, 168)]
ST_SCREWS = [
    (-43, 2),
    (-92, 6),
    (-133, 10),
    (-134, 66),
    (-132.5, 89),
    (-143, 152),
    (-105, 194),
    (-48, 195),
    (-4, 150),
    (-4.5, 98),
]
STX, STY, STZ = unit.U0 + 464.0, 47.0, 117.0


def st_outline(inset):
    pts = [geo.Vector((STX + x, STY + y, 0)) for x, y in reversed(ST)]
    c = geo.Vector((STX - 73, STY + 99, 0))
    return [(p.x + (c.x - p.x) * inset / 73, p.y + (c.y - p.y) * inset / 99) for p in pts]


def fixed_disk(m, arts):
    out = front_of(m, arts, "hd")
    body = geo.prism("stbody", st_outline(1.5), "z", 66, 113.5, m["bracket"], 1.0, 2)
    c = (STX - 76, STY + 128)
    well = [
        geo.cylinder("s", 66.8, 84, 130, "z", None, c, 56),
        geo.prism("s", geo.rrect(92, 58, 8, 3, STX - 80, STY + 44), "z", 84, 130, None),
    ]
    for w in well:  # one at a time: they overlap
        geo.cut(body, [w], m["bracket"])
    out.append(body)
    x0, x1 = STX - 146, STX
    out += [geo.box("strail", (2.4, 188, 24), (x, STY + 96, 38), m["black"], 0) for x in (x0 + 1.2, x1 - 1.2)]
    out.append(geo.box("stlower", (136, 176, 22), (STX - 73, STY + 92, 44), m["black"], 0.6, 1))
    k = Kit(arts)
    for i, z in enumerate((87.5, 97.5)):  # two discs and the hub that clamps them
        k.at(c[0], c[1], z).tube([(65, 0), (65, 1.9)], "rust", "z", 48)
        n = [
            k._add(
                [(65 * math.cos(math.radians(7.5 * j)), 65 * math.sin(math.radians(7.5 * j)), 1.96) for j in range(48)]
            )
        ]
        u0, v0, u1, v1 = k.rects["platter"][0]
        uv = [
            (
                (u0 + u1) / 2 + (u1 - u0) / 2 * math.cos(math.radians(7.5 * j)),
                (v0 + v1) / 2 + (v1 - v0) / 2 * math.sin(math.radians(7.5 * j)),
            )
            for j in range(48)
        ]
        k.poly([n[0] + j for j in range(48)], uv)
    k.at(c[0], c[1], 99.5).tube([(20, 0), (20, 4), (17, 5), (10, 5.1), (10, 7)], "hub", "z", 28)
    for j in range(6):
        k.at(c[0] + 14 * math.cos(j * 1.047), c[1] + 14 * math.sin(j * 1.047), 104.4).screw(2.0, 0, 1.4)
    # head carriage on its two rails, four arms reaching over the discs
    k.at(STX - 80, STY + 34, 86).box(34, 26, 16, "cast")
    for s in (-1, 1):
        k.at(STX - 80 + s * 24, STY + 44, 90).box(5, 52, 5, "plate")
    for z in (86.2, 91.6, 96.2, 101.6):
        k.at().poly_bar((STX - 80, STY + 46, z), (STX - 79, STY + 78, z), 9, 0.7, "plate")
        k.at(STX - 79, STY + 80, z - 0.3).box(5, 6, 1.3, "chip")
    k.at(STX - 73, STY + 92, 41.4).box(138, 172, 1.6, "pcbg", floor=False)
    k.at(STX - 73, STY + 92, 41.3)
    k.quad([(-69, 86, 0), (69, 86, 0), (69, -86, 0), (-69, -86, 0)], "hddpcb")
    # contacts of the two cables and the power socket at the rear
    k.at(STX - 98, STY + 180, 41.4).box(45, 9, 1.6, "gold", floor=True)
    k.at(STX - 47, STY + 180, 41.4).box(27, 9, 1.6, "gold", floor=True)
    k.at(98.0, STY + 184, 48).box(24, 12, 11, "nylon")
    out.append(k.make("bits_st", m["inside"]))
    return out


def fixed_disk_cover(m, arts):
    lid = geo.prism("stlid", st_outline(0), "z", 113.7, STZ, m["bracket"], 0.7, 2)
    cuts = [geo.box("s", (3.4, 47, 2.2), (STX - 26.4 - 6.3 * i, STY + 33, STZ - 1.4), None, 0) for i in range(3)]
    geo.cut(lid, cuts, m["pit"])
    out = [lid]
    for x, y in ST_SCREWS:
        out.append(geo.cylinder("stscrew", 2.9, STZ - 0.2, STZ + 1.7, "z", m["steel"], (STX + x, STY + y), 12, 0.6))
    k = Kit(arts)
    k.at(STX - 66, STY + 52, STZ + 0.1, 180).label("warning", 46, 51)
    k.at(STX - 74, STY + 139, STZ + 0.1, 180).label("fragile", 51, 80)
    out.append(k.make("bits_stlid", m["inside"]))
    return out
