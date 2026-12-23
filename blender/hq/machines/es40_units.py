"""Metalwork and units inside the AlphaServer ES40: walls and guides of the chassis, fans, power supplies, media
and drive cages. Frame: x to the right from the front, y back from the cabinet's front, z up, millimetres.
Places follow the closed model's openings and the figures of the two guides: es40.sources.md, "Inside"."""

import math

import geo

from machines import es40_layout as lay
from machines.es40_boards import kit, small

WALL = 50.0  # between the card cage on the left and the PCI side on the right
FLOOR = 571.0  # shelf that carries fans 5 and 6 and the system board


def window(name, x0, x1, z0, z1, y, t, holes, mat):
    """Sheet across the machine with rectangular holes (x0, x1, z0, z1)."""
    ob = geo.box(name, (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, y, z0), mat, 0)
    geo.cut(ob, [geo.box("s", (b - a, t + 9, d - c), ((a + b) / 2, y, c), None, 0) for a, b, c, d in holes], mat)
    return ob


def side(name, x, y0, y1, z0, z1, t, holes, mat):
    """The same from front to back; holes are (y0, y1, z0, z1)."""
    ob = geo.box(name, (t, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), mat, 0)
    if holes:
        geo.cut(ob, [geo.box("s", (t + 9, b - a, d - c), (x, (a + b) / 2, c), None, 0) for a, b, c, d in holes], mat)
    return ob


def card_guides(k, y, s, xs, z0=590.0, z1=700.0):
    """Channels that hold the edges of the cards; s is the way they point."""
    for x in xs:
        for e in (-2.4, 2.4):
            k.at(x + e - (0.8 if e < 0 else -0.8), y + s * 5, z0).box(1.4, 9, z1 - z0, "zinc", floor=True)


def shelf(mat):
    ob = geo.box("shelf", (270, 728, 1.2), (-86, 326, FLOOR - 1.2), mat, 0)
    geo.cut(ob, [geo.box("s", (134, 45, 9), (-68, 241, FLOOR - 5), None, 0)], mat)  # for the plugs of the harness
    return ob


def inner(m, arts):
    """What stays in the chassis: shelf, wall, guides, stands of the fans, rails under the supplies, I/O module."""
    z = m["zinc"]
    out = [
        # the wall stops at the back of the media cage, which reaches past it to the left
        side("wall", WALL + 0.6, -38, 690, 404, FLOOR + 1, 1.2, [(230, 292, 408, 560)], z),
        # further right than its lower part: the system board slides left until its connector is out of this wall, and the side of the chassis stops it after 11 mm
        side("wall", WALL + 6.2, 166, 690, FLOOR + 1, 750, 1.2, [(484, 654, 574, 604)], z),
        shelf(z),
        window("fanstand", -198, 49, FLOOR, 746, 176, 1.2, [(-158, 10, 575, 743)], z),
        window("fanstand5", -190, -62, FLOOR, 706, 72, 1.2, [(-182, -70, 578, 690)], z),
        window("guidefront", -204, 49, FLOOR, 746, 194, 1.2, [(lay.slot_x(y) + 5, lay.slot_x(y) + 46, 584, 736) for y in lay.CPU_SLOTS.values()], z),
        window("fanstand1", 53, 222, 405, 693, 186, 1.2, [(78, 198, 415, 535), (78, 198, 545, 665)], z),
        window("supplyfront", -222, 49, 404, FLOOR - 2, 300, 1.2, [(-214 + 89 * i, -138 + 89 * i, 412, 560) for i in range(3)], z),
    ]  # fmt: skip
    k = kit(arts)
    card_guides(k, 195, 1, [lay.slot_x(y) for y in lay.CPU_SLOTS.values()])
    k.at()
    for s, y in ((1, 683.0), (-1, 684.2)):  # perforated sheet behind the memory, seen from both sides
        n = 4
        for i in range(n):  # one tile a quarter
            x0, x1 = -204 + 253 * i / n, -204 + 253 * (i + 1) / n
            p = (
                [(x0, y, 582), (x1, y, 582), (x1, y, 746), (x0, y, 746)]
                if s > 0
                else [(x1, y, 582), (x0, y, 582), (x0, y, 746), (x1, y, 746)]
            )
            k.quad(p, "perf2")
    card_guides(k, 682, -1, [lay.slot_x(y) for y in lay.MMB_SLOTS.values()])
    for i in range(4):  # dividers and rails of the supply bay
        k.at(-219.5 + 89 * i, 500, 404).box(1.2, 380, 14, "zinc")
    k.at(-86, 240, 404).box(262, 6, 8, "zinc")  # rail of fans 3 and 4
    for i in range(3):  # blind-mating power connectors behind the supplies' front ends
        k.at(-176 + 89 * i, 306, 520).box(46, 9, 18, "black", floor=True)
    for i in range(9):  # heavy leads of the harness, from the supplies' plugs up to the system board
        x0, x1 = -190 + 5 * (i % 3) + 89 * (i // 3), -120 + 9 * i
        k.at().lead(
            [(x0, 303, 540), (x0 + 6, 296, 549), ((x0 + x1) / 2, 288, 551 + i % 3 * 3), (x1, 262, 554), (x1, 250, 566)],
            1.9,
            "orange" if i % 3 else "black",
            6,
            5,
        )
    for s in (1, -1):  # sheet of square holes between fans 1 and 2 and the PCI cards, with the cards' black guides
        for i in range(4):
            for j in range(7):
                x0, x1, h = 52 + 42.5 * i, 52 + 42.5 * (i + 1), 405 + 41 * j
                p = [
                    (x0, 344 - s * 0.4, h),
                    (x1, 344 - s * 0.4, h),
                    (x1, 344 - s * 0.4, h + 41),
                    (x0, 344 - s * 0.4, h + 41),
                ]
                k.at().quad(p if s > 0 else [p[1], p[0], p[3], p[2]], "mesh")
    for h in lay.SLOT_Z:
        for e in (-3, 2):
            k.at(146, 346.6, h + e).box(120, 4.2, 1.4, "black", floor=True)
    # board of the I/O connectors, behind the ports of the rear
    k.at(132, 646, 748).box(140, 96, 1.6, "pcbg", floor=True)
    for x, y, w, d, c in (
        (90, 640, 14, 14, "chip"),
        (120, 632, 20, 8, "chip"),
        (160, 636, 14, 14, "chip"),
        (128, 604, 60, 8, "black"),
    ):
        k.at(x, y, 743.8).box(w, d, 4.2, c, floor=True)
    out.append(k.make("bits_inner", m["inside"]))
    return out


def middle_frame(m, arts):
    """Bracket between processors and memory: a frame of four windows with guides on both faces."""
    xs = [lay.slot_x(y) for y in lay.CPU_SLOTS.values()]
    edge = [-196, *[(a + b) / 2 for a, b in zip(sorted(xs), sorted(xs)[1:], strict=False)], 42]
    holes = [(a + 5, b - 5, 594, 736) for a, b in zip(edge, edge[1:], strict=False)]
    y = 464.0
    out = [window("midframe", -199, 46, 581, 746, y, 1.4, holes, m["zinc"])]
    k = kit(arts)
    k.at(-76, y, 744).box(245, 9, 1.6, "zinc", floor=True)
    k.at(-76, y, 581).box(245, 9, 1.4, "zinc", floor=True)
    for x in xs:
        k.at(x, y - 2.2, 592).box(7, 3, 110, "zincdark", floor=True)
    for x in [lay.slot_x(q) for q in lay.MMB_SLOTS.values()]:
        k.at(x, y + 3.2, 592).box(7, 4.6, 110, "zincdark", floor=True)
    for x in (-150, -40, 30):  # captive screws
        k.at(x, y, 745.6).tube([(3.6, 0), (3.6, 4), (2.8, 4.4)], "pin", "z", 10)
    out.append(k.make("bits_midframe", m["inside"]))
    return out


# --- fans --------------------------------------------------------------------------------------------


def fan(k, x, y, z, size, deep, blades=7, label="fan", guard=False):
    """Axial fan blowing front to back, in its square black frame; middle at x, y, z."""
    k.at(x, y - deep / 2, z, rx=-90)  # local z runs to the rear
    n, r, a = 32, size * 0.475, size / 2
    ring, square = [], []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        c, s = math.cos(t), math.sin(t)
        q = a / max(abs(c), abs(s))
        lim = a * 1.32  # cut corners
        q = min(q, lim)
        ring.append((r * c, r * s))
        square.append((q * c, q * s))
    rows = {}
    for name, pts in (("r", ring), ("s", square)):
        for end, zz in (("0", 0), ("1", deep)):
            rows[name + end] = k._add([(u, v, zz) for u, v in pts])
    for i in range(n):
        j = (i + 1) % n
        for a0, a1, flip in (("s0", "r0", False), ("r1", "s1", False), ("s1", "s0", False), ("r0", "r1", False)):
            p, q = rows[a0], rows[a1]
            f = [p + i, q + i, q + j, p + j]
            k.poly(f[::-1] if flip else f, "blade")
    h = size * 0.17
    k.tube([(h * 0.94, 2.5), (h, 4), (h, deep - 7)], "blade", "z", 20)
    k.label(label, h * 1.7, h * 1.7, z=deep - 6.95)
    q = h * 0.65
    k.quad([(q, -q, 2.45), (-q, -q, 2.45), (-q, q, 2.45), (q, q, 2.45)], label)
    for i in range(blades):  # swept, pitched blades, seen from both sides
        t0 = 2 * math.pi * i / blades
        inner_, outer = [], []
        for j in range(5):
            t = t0 + j / 4 * 1.7 * math.pi / blades
            zz = 6 + (deep - 16) * j / 4
            inner_.append((h * 0.98 * math.cos(t), h * 0.98 * math.sin(t), zz))
            t += 0.24
            outer.append((r * 0.965 * math.cos(t), r * 0.965 * math.sin(t), zz + 1))
        for back in (False, True):  # two skins with points of their own
            p, q = k._add(inner_), k._add(outer)
            for j in range(4):
                f = [p + j, q + j, q + j + 1, p + j + 1]
                k.poly(f[::-1] if back else f, "chip")
    if guard:
        finger_guard(k, r, -0.4)
    for i in range(4):  # struts at the outlet
        t = math.pi / 4 + i * math.pi / 2
        c, s = math.cos(t), math.sin(t)
        k.poly_bar((h * 0.8 * c, h * 0.8 * s, deep - 7), (r * 1.01 * c, r * 1.01 * s, deep - 7), 5, 4, "blade")


def finger_guard(k, r, z):
    """Bright wire rings and spokes over a fan; local z is the fan's axis."""
    n = 28
    for j in range(6):
        q = r * (0.22 + 0.155 * j)
        a, b, c = (
            k._add([(u * math.cos(2 * math.pi * i / n), u * math.sin(2 * math.pi * i / n), v) for i in range(n)])
            for u, v in ((q - 0.8, z), (q, z - 1.0), (q + 0.8, z))
        )
        for i in range(n):
            w = (i + 1) % n
            k.poly([a + w, a + i, b + i, b + w], "guard")
            k.poly([b + w, b + i, c + i, c + w], "guard")
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2
        k.poly_bar(
            (0.2 * r * math.cos(t), 0.2 * r * math.sin(t), z - 1.6),
            (1.22 * r * math.cos(t), 1.22 * r * math.sin(t), z - 1.6),
            1.8,
            1.4,
            "guard",
        )


def fan_frame(k, x, y, z, w, h, pin):
    """Zinc carrier round a fan, with its pull pin at (x, z) offset `pin`."""
    for sx, sz, bw, bh in ((0, -h / 2, w, 1.2), (0, h / 2 - 1.2, w, 1.2)):
        k.at(x + sx, y, z + sz).box(bw, 30, bh, "zinc", floor=True)
    for s in (-1, 1):
        k.at(x + s * w / 2, y, z - h / 2).box(1.2, 30, h, "zinc", floor=True)
    k.at(x + pin[0], y - 8, z + pin[1], ry=90 if pin[0] else 0).tube(
        [(3, 0), (3, 7), (5.4, 7.2), (5.4, 13), (4.6, 14)], "pin", "z", 12
    )


def fans_system(m, arts):
    k = kit(arts)
    fan(k, -74, 146, 659, 168, 51, label="fangreen")
    fan_frame(k, -74, 146, 659, 172, 171.6, (40, 0))
    fan(k, -126, 48, 634, 112, 38)
    fan_frame(k, -126, 48, 634, 115, 115, (20, 0))
    k.at(-126, 40, 691.4).box(115, 46, 1.4, "zinc", floor=True)  # carriers end in a plate to lift them by
    k.at(-74, 132, 744.6).box(172, 60, 1.4, "zinc", floor=True)
    for x, y, z in ((-70, 62, 690), (10, 160, 744)):
        k.at(x, y, z - 14).box(12, 8, 12, "ivory", floor=True)
    return [k.make("bits_fan56", m["inside"])]


def fans_pci(m, arts):
    k = kit(arts)
    for z in (476, 604):
        fan(k, 138, 208, z, 119, 38)
        fan_frame(k, 138, 208, z, 122, 122, (62, 30))
        k.at(206, 200, z + 30).box(16, 1.4, 60, "zinc", floor=True)
    return [k.make("bits_fan12", m["inside"])]


def fans_supply(m, arts):
    k = kit(arts)
    for x in (-150, -20):
        fan(k, x, 262, 484, 119, 38, guard=True)
        fan_frame(k, x, 262, 484, 122, 122, (0, 58))
    k.at(-85, 262, 420).box(262, 32, 1.4, "zinc", floor=True)
    k.at(47, 252, 440).box(1.4, 30, 60, "zinc", floor=True)
    return [k.make("bits_fan34", m["inside"])]


# --- supplies, cages, control panel --------------------------------------------------------------------


def supply_body(m, arts, i):
    """Long zinc box behind the face that the closed model shows."""
    x, y0, y1, z0, z1 = -175.2 + 88.9 * i, 322.0, 697.4, 406.0, 567.0
    k = kit(arts)
    a = 42.6
    k.at(x, (y0 + y1) / 2, z0).box(2 * a, y1 - y0, z1 - z0, "zinc", floor=True)
    for s in (-1, 1):  # vents near the front end, on both sides and the top
        u = x + s * (a + 0.15)
        ys = (y0 + 20, y0 + 170) if s > 0 else (y0 + 170, y0 + 20)
        k.at().quad([(u, ys[0], z0 + 40), (u, ys[1], z0 + 40), (u, ys[1], z0 + 120), (u, ys[0], z0 + 120)], "vents")
    k.at(x, y0 + 100, z1 + 0.15, 90).label("vents", 150, 62)
    k.at().quad(
        [
            (x + 30, y0 - 0.2, z0 + 20),
            (x - 30, y0 - 0.2, z0 + 20),
            (x - 30, y0 - 0.2, z0 + 96),
            (x + 30, y0 - 0.2, z0 + 96),
        ],
        "vents",
    )
    k.at(x, y0 - 5, 521).box(44, 10, 16, "black", floor=True)
    k.at(x, 697.5, 482).box(82, 0.5, 95, "void", floor=True)  # dark inside behind the grille
    for j in range(7):
        k.at(x - 18 + 6 * j, y0 - 10.4, 526).box(2.2, 1, 7, "gold", floor=True)
    for s in (-1, 1):
        for y in (y0 + 200, y1 - 14):
            k.at(x + s * a, y, z1 - 12, ry=s * 90).tube([(3, 0), (3, 0.6), (2, 1.2)], "pin", "z", 8)
    return [k.make(f"bits_psu{i}", m["inside"])]


def media_cage(m, arts):
    """Zinc cage of the removable media: open rear, slots in its sides, the drives inside."""
    z = m["zinc"]
    holes = [(20 + dy, 58 + dy, h, h + 18) for dy in (0, 74) for h in (587, 628, 670)]
    out = [side("mediaside", x, -38.5, 160, 575, 743, 1.2, holes, z) for x in (32.0, 184.0)]
    k = kit(arts)
    for h in (576.6, 621.4, 667.0, 712.6, 741.8):
        k.at(107.6, 60, h).box(150.6, 196, 1.2, "zinc", floor=True)
    for h, d in ((579, 176),):  # the CD-ROM drive; the two places above it are free
        k.at(107.6, d / 2 - 28, h).box(146, d, 38, "drivemetal", floor=True)
        k.at(90, d - 26.5, h + 6).box(56, 3, 9, "black", floor=True)
        k.at(154, d - 26.5, h + 6).box(21, 3, 9, "ivory", floor=True)
    k.at(109.5, 52, 714).box(101.6, 144, 25.4, "drivemetal", floor=True)
    k.at(98, 125.4, 719).box(52, 3, 8, "black", floor=True)
    out.append(k.make("bits_media", m["inside"]))
    return out


DX = -225.5  # the guides draw the cage on the right; the machine that was followed has it on the left


def drive_cage(m, arts):
    """Box of the six disk places, with its backplane at the rear. DX: it stands on the left."""
    z = m["zinc"]
    out = [
        side("cageside", x, -38.5, 160, 404.6, 556.8, 1.2, [(40, 100, h, h + 14) for h in (440, 480, 520)], z)
        for x in (15.0 + DX, 207.0 + DX)
    ]
    k = kit(arts)
    for h in (404.6, 555.6):
        k.at(111 + DX, 61, h).box(191, 199, 1.2, "zinc", floor=True)
    for i in range(2):  # perforated fields in the lid
        for j in range(3):
            k.at(47 + DX + 64 * j, 14 + 90 * i, 556.95).label("perf2", 58, 72)
    for i in range(4):  # 3.5-inch disks behind their carriers
        x = -126.6 + 29.5 * i
        k.at(x, 78, 428).box(25.4, 147, 101.6, "drivemetal", floor=True)
        k.at(x - 13.0, 78, 431).box(0.6, 138, 95, "label", floor=True)
        k.at(x, 154, 436).box(6, 12, 80, "black", floor=True)
    k.at(111 + DX, 158, 405.4).box(189, 1.6, 150, "pcbg", floor=True)
    r = kit(arts, (205.5 + DX, 158.9, 405.4), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # its parts, seen from the rear
    small(r, lay.cage_board())
    r.at().quad([(0, 0, 0), (189, 0, 0), (189, 150, 0), (0, 150, 0)], "cage")
    out.append(r.make("bits_cageboard", m["inside"]))
    for x in (24 + DX, 198 + DX):
        for h in (413, 548):
            k.at(x, 158.6, h, rx=-90).screw(3, 0, 1.6)
    out.append(k.make("bits_drives", m["inside"]))
    return out


def panel_back(m, arts):
    """Rear of the control panel: its little board, two tabs and the cable."""
    k = kit(arts)
    k.at(-40, -38.6, 590).box(84, 1.6, 84, "pcbg", floor=True)
    k.at(-40, -35, 640).box(60, 5.4, 22, "black", floor=True)
    for x, h, w in ((-63, 610, 12), (-37, 612, 18), (-15, 606, 10)):
        k.at(x, -36.4, h).box(w, 2.4, 9, "chip", floor=True)
    for x in (-73, -7):
        k.at(x, -37, 690).box(14, 9, 4, "black", floor=True)
    k.at().ribbon([(-40, -33, 632), (-40, -24, 624), (-42, -18, 606), (-44, -14, 592)], 22, (1, 0, 0), 4)
    return [k.make("bits_ocp", m["inside"])]
