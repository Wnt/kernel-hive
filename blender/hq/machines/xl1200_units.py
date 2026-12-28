"""Frame, drives, supply, fan and backplane of the opened XL1200. No picture of an open XL1200 was found, so all of it is an ESTIMATE:
the three places behind the front cover, the seven slots and the one fan are the manual's words; the look of the supply follows the Todd
supply of the sister machine XL1201, the backplane's header, bus bars and capacitors that machine's backplane."""

import geo

from machines import xl1200_board as plan
from machines import xl1200_dim as dim
from machines.xl1200_boards import Boards
from machines.xl1200_dim import CARDS, DRIVE, HALF, slab

BAY = (-6.5, 81.5)  # inner faces of the drive frame
BAY_Y = (DRIVE + 14, -180.0)
PLACES = [(434.5, 580.5), (284.0, 430.0), (134.0, 280.0)]
CAGE = (-44.0, 102.4)
CAGE_Y = (-78.0, CARDS - 4)
BACK_Y = -92.0  # face of the backplane towards the cards
SUPPLY = (-112.0, -16.0, -375.5, -112.0, 132.0, 560.0)
FAN = (dim.slot(3), 120.0, 74.0)


def kit(arts):
    return Boards(arts)


def frame(m, arts):
    """Floor, posts, frame for the drives, and the card cage with its guides."""
    s = kit(arts)
    f0, f1 = dim.SEAM + 3, dim.BACK - 4
    s.block(-HALF + 4, HALF - 4, f0, f1, dim.DECK + 0.2, dim.DECK + 2, "chassis")
    x0, x1 = BAY
    y0, y1 = BAY_Y
    for x in (x0 - 1.6, x1):  # drive frame
        s.block(x, x + 1.6, y0, y1, dim.DECK + 2, 584, "chassis")
    for z in (130.4, 281.2, 431.4, 582.4):
        s.block(x0, x1, y0, y1, z, z + 1.6, "chassis")
    s.block(x0 - 14, x0 - 1.6, y0, y0 + 1.6, dim.DECK + 2, 584, "chassis")
    s.block(x1 + 1.6, HALF - 5, y0, y0 + 1.6, dim.DECK + 2, 584, "chassis")
    s.block(-HALF + 5, -HALF + 15, y0, y0 + 1.6, dim.DECK + 2, 584, "chassis")
    for z in (dim.DECK + 2, 574):  # cross rails in front and before the cards
        s.block(-HALF + 5, x0 - 1.6, y0, y0 + 1.6, z, z + 10, "chassis")
    s.block(
        -HALF + 5, x0 - 1.6, y0 + 1.6, SUPPLY[3], SUPPLY[4] - 2.2, SUPPLY[4] - 0.4, "chassis"
    )  # shelf of the supply
    for x in (11.4, 62.6):  # ears that hold the switch panel
        s.block(x, x + 2, dim.MID + 7, dim.MID + 34, 584, 616, "chassis")
    c0, c1 = CAGE
    a, b = CAGE_Y
    s.block(c1, c1 + 1.6, a, b, dim.DECK + 2, 146, "chassis")
    f0, f1 = FAN[1] - 106, FAN[1] + 106  # the left sheet is open where the fan slides out
    for y0, y1, z0, z1 in ((a, f0, 70, 124), (f1, b, 70, 124), (a, b, dim.DECK + 2, 70), (a, b, 124, 146)):
        s.block(c0 - 1.6, c0, y0, y1, z0, z1, "chassis")
    for x in (c0 - 1.6, c1):
        s.block(x, x + 1.6, a, b, 548, 584, "chassis")
        for y in (a, b - 18):
            s.block(x, x + 1.6, y, y + 18, 146, 548, "chassis")
        s.block(x, x + 1.6, 116, 128, 146, 548, "chassis")
    for z in (149.0, 548.0):  # four rails above and below, the guides between them
        for y in (a + 4, 40, 160, b - 14):
            s.block(c0, c1, y, y + 9, z, z + 6, "aluplate")
        for i in range(7):
            x = dim.slot(i) + 5.2
            lo = z + 6 if z < 300 else z - 5
            for t in (-3.0, 1.6):
                s.block(x + t, x + t + 1.4, a + 6, b - 6, lo, lo + 5, "nylon")
    for i in range(7):  # screws of the rails
        for y in (a + 8, b - 9):
            s.hex(dim.slot(i), y, 554, 2.2, 1.4)
    # rear corner posts, and the box with the mains parts in the plinth
    for x in (-HALF + 5, HALF - 15):
        s.block(x, x + 10, dim.BACK - 8, dim.BACK - 5, dim.DECK + 2, 584, "chassis")
    s.block(-HALF + 5, HALF - 5, dim.BACK - 12, dim.BACK - 5, 578, 584, "chassis")
    x, z = dim.HALF - 44.0, 20.0
    s.block(x - 24, x + 24, dim.BACK - 44, dim.BACK - 3, z - 10, z + 11, "dark")
    s.block(24 - 13, 24 + 13, dim.BACK - 40, dim.BACK - 19, 11, 31, "dark")
    return [s.make("bits_frame", m["inside"], 40)]


def tape_body(m, arts):
    """3M half-height unit standing on its side, a plate over the free half of the place."""
    s = kit(arts)
    z0, z1 = PLACES[0]
    x0, x1 = BAY
    y = DRIVE + 9.4
    s.block(x0 + 1, x0 + 42, y, y + 176, z0 + 1, z1 - 1, "drivebox")
    s.block(x0 + 42, x0 + 43.6, y + 8, y + 172, z0 + 4, z1 - 4, "board")
    for i in range(5):
        for j in range(4):
            s.block(x0 + 43.6, x0 + 46.4, y + 22 + i * 30, y + 40 + i * 30, z0 + 18 + j * 32, z0 + 26 + j * 32, "chip")
    s.block(x0 + 20, x0 + 34, y + 176, y + 182, z0 + 40, z0 + 106, "dark")
    for a in (-1.27, 1.27):
        s.block(x0 + 27 + a - 0.4, x0 + 27 + a + 0.4, y + 182, y + 184, z0 + 43, z0 + 103, "gold")
    s.block(x0 + 20, x0 + 32, y + 176, y + 184, z0 + 10, z0 + 32, "nylon")
    for zz in (z0 + 24, z1 - 24):
        for yy in (y + 50, y + 130):
            s.hex(x0 + 1, yy, zz, 2.6, -1.2, "x")
    return [s.make("bits_tape", m["inside"], 40)]


def disk(m, arts):
    """Full-height 5.25 inch disk on its side: casting, seals, its board at the right, the two edge contacts of ESDI at the rear."""
    s = kit(arts)
    z0, z1 = PLACES[1]
    x0, x1 = BAY
    y = DRIVE + 12.0
    s.block(x0 + 2, x1 - 3, y, y + 4, z0 + 0.6, z1 - 0.6, "dark")  # plain front, behind the cover
    s.block(x1 - 6, x1 - 2.8, y - 0.4, y, z0 + 12, z0 + 17, "red")
    s.block(x0 + 6, x1 - 18, y + 4, y + 196, z0 + 4, z1 - 4, "cast")
    for k in range(9):
        s.block(x0 + 3.4, x0 + 6, y + 18 + k * 19, y + 21 + k * 19, z0 + 14, z1 - 14, "cast2")
    s.block(x0 + 4.6, x0 + 6, y + 90, y + 150, z0 + 40, z1 - 40, "aluplate")
    s.block(x1 - 12, x1 - 10.4, y + 6, y + 200, z0 + 3, z1 - 3, "board")
    old = s.frame((0, 1, 0), (0, 0, 1), (x1 - 10.3, y + 14, z0 + 10))
    for i in range(8):
        for j in range(8):
            if (i * 5 + j * 3) % 7:
                s.box(17 if (i + j) % 3 else 12, 6.6, 3.4, "chip", 12 + i * 21, 8 + j * 15, 0)
    s.box(28, 28, 4, "dark", 80, 66, 0.1)
    s.m = old
    s.block(x1 - 12, x1 - 10.4, y + 200, y + 208, z0 + 24, z0 + 70, "gold")
    s.block(x1 - 12, x1 - 10.4, y + 200, y + 208, z0 + 82, z0 + 108, "gold")
    s.block(x1 - 24, x1 - 12, y + 192, y + 204, z1 - 32, z1 - 9, "nylon")
    for zz in (z0 + 22, z1 - 22):
        for yy in (y + 46, y + 125):
            s.hex(x0 + 6, yy, zz, 2.8, -2.6, "x")
    return [s.make("bits_disk", m["inside"], 40)]


def supply(m, arts):
    """Two supplies of the sister's kind on one plate, one above the other: blue capacitors, transformer, plated cover, screw strips."""
    s = kit(arts)
    x0, x1, y0, y1, z0, z1 = SUPPLY
    s.block(x1 - 2, x1, y0, y1, z0, z1, "aluplate")
    for z in (z0, z1 - 2):
        s.block(x0 + 6, x1 - 2, y0, y1, z, z + 2, "aluplate")
    for lift in (0, 214):
        # frame of one: u along the depth to the front, v up, out to the left
        old = s.frame((0, -1, 0), (0, 0, 1), (x1 - 8, y1 - 1.5, z0 + 12 + lift))
        s.box(262, 186, 1.6, "psuboard", 131, 93, 0)
        for u in range(4):
            s.stud(8 + u * 82, 6 if u % 2 else 180, -6, 0)
        for u, v, r, h in ((40, 132, 22, 62), (40, 56, 22, 62)):
            s.rod(u, v, 0, r, 1.6, h, "capblue", "z", 20)
            s.rod(u, v, 0, r * 0.7, h, h + 0.5, "bright", "z", 20)
        s.box(70, 78, 58, "aluplate", 174, 140, 1.6)
        s.screws((152, 116, 59.6), (196, 116, 59.6))
        s.box(38, 46, 40, "core", 106, 130, 1.6)
        s.rod(106, 0, 24, 20, 112, 148, "winding", "y", 14)
        for u, v, c in ((82, 92, "winding"), (128, 84, "copper"), (150, 60, "winding")):
            t = s.inset(u, v, 1.6)
            s.torus(9, 4, 5, 12, 5, (c, c, "core"))
            s.m = t
        for u, v in ((222, 128), (222, 104), (206, 74), (182, 56)):
            s.rod(u, v, 0, 8, 1.6, 30, "sleeve", "z", 14)
            s.rod(u, v, 0, 7, 30, 30.4, "bright", "z", 14)
        s.box(150, 14, 30, "aluplate", 150, 12, 1.6)
        for i in range(5):
            s.box(11, 4, 18, "chip", 96 + i * 26, 22, 4)
        for i in range(16):
            s.p_res(76 + (i % 8) * 17, 34 + (i // 8) * 12, 9, 3)
        s.p_term(8, 100, 14, 60, 4)
        s.p_term(253, 96, 14, 130, 7)
        s.m = old
    return [s.make("bits_supply", m["inside"], 40)]


def fan(m, arts):
    """One wide fan lying under the cards, on a sheet that closes the cage below."""
    s = kit(arts)
    x, y, z = FAN
    c0, c1 = CAGE
    r = 66.0
    n = 32
    ring = [(x + r * geo.math.cos(geo.math.tau * i / n), y + r * geo.math.sin(geo.math.tau * i / n)) for i in range(n)]
    box = (x - 71.4, x + 71.4, y - 71.4, y + 71.4)  # square, so that every eighth point falls on a corner
    for zz, col in ((z + 40, "dark"), (z + 4, "dark")):  # square frame with a round hole, above and below
        for i in range(n):
            (a, b), (c, d) = ring[i], ring[(i + 1) % n]

            def out(p, q):
                k = min(
                    abs((box[1] if p > x else box[0]) - x) / max(abs(p - x), 1e-6),
                    abs((box[3] if q > y else box[2]) - y) / max(abs(q - y), 1e-6),
                )
                return x + (p - x) * k, y + (q - y) * k

            quad = [(a, b, zz), (*out(a, b), zz), (*out(c, d), zz), (c, d, zz)]
            rim = [quad[2], quad[1], (*quad[1][:2], zz - 4), (*quad[2][:2], zz - 4)]
            for q in (quad, [(p[0], p[1], p[2] - 4) for p in reversed(quad)], rim):
                k = s._add(q)
                s.poly([k, k + 1, k + 2, k + 3], col)
    for i in range(n):  # the duct
        (a, b), (c, d) = ring[i], ring[(i + 1) % n]
        for q in (
            [(c, d, z), (a, b, z), (a, b, z + 40), (c, d, z + 40)],
            [(a, b, z), (c, d, z), (c, d, z + 38), (a, b, z + 38)],
        ):
            k = s._add(q)
            s.poly([k, k + 1, k + 2, k + 3], "dark")
    s.rod(x, y, 0, 27, z + 6, z + 36, "black2", "z", 24)
    for i in range(7):
        t = geo.math.tau * i / 7
        c, d, e, f = geo.math.cos(t), geo.math.sin(t), geo.math.cos(t + 0.55), geo.math.sin(t + 0.55)
        s.sheet(
            [
                (x + 26 * c, y + 26 * d, z + 8),
                (x + 63 * c, y + 63 * d, z + 10),
                (x + 63 * e, y + 63 * f, z + 32),
                (x + 26 * e, y + 26 * f, z + 34),
            ],
            "black2",
            1.6,
        )
    for q in (30, 44, 58, 70):  # finger guard above
        pts = [
            (x + q * geo.math.cos(geo.math.tau * i / 24), y + q * geo.math.sin(geo.math.tau * i / 24), z + 43)
            for i in range(25)
        ]
        s.wire(pts, 0.9, "bright", 4)
    for t in (45, 135, 225, 315):
        c, d = geo.math.cos(geo.math.radians(t)), geo.math.sin(geo.math.radians(t))
        s.wire(
            [(x + 26 * c, y + 26 * d, z + 44.4), (x + 78 * c, y + 78 * d, z + 44.4), (x + 78 * c, y + 78 * d, z + 41)],
            1.0,
            "bright",
            4,
        )
    for a, b in ((c0 + 1, box[0]), (box[1], c1 - 1)):  # the sheet it is screwed to
        s.block(a, b, box[2], box[3], z, z + 2, "chassis")
    for a, b in ((box[2] - 30, box[2]), (box[3], box[3] + 30)):
        s.block(c0 + 1, c1 - 1, a, b, z, z + 2, "chassis")
    return [s.make("bits_fan", m["inside"], 40)]


def backplane(m, arts):
    s = kit(arts)
    w, h = 142.0, dim.PANEL[1] - dim.PANEL[0] - 4
    x0, z0 = -42.5, dim.PANEL[0] + 2
    s.frame((-1, 0, 0), (0, 0, 1), (x0 + w, BACK_Y - 1, z0))  # seen from the cards
    s.bare("back", w, h, under="board", t=3.2)
    for i in range(7):
        u = w - (dim.slot(i) - x0)
        for _x, z in plan.DIN:
            v = z + dim.BOARD_Z - z0
            s.box(9, 95, 4, "dingrey", u, v, 0)
            s.box(8, 86, 6, "dingrey", u, v, 4, "din")
    # its front side: bus bars with the leads of the supply, header for the drives, capacitors
    old = s.frame((-1, 0, 0), (0, 1, 0), (w, 0, -3.2))
    for u, col in ((22, "copper"), (118, "aluplate")):
        s.box(16, h - 60, 3, col, u, h / 2, 0.2)
        for k in range(4):
            s.hex(u, 60 + k * 88, 3.2, 5, 4)
    s.p_hdr(70, h - 34, 66, 9, "white", 9)
    s.p_hdr(70, h - 58, 66, 9, "white", 9)
    s.box(24, 11, 12, "nylon", 70, 60, 0)
    for k in range(4):
        s.q_can(52 + k * 12, 92, 4.6, 14, "", None)
    s.m = old
    return [s.make("bits_backplane", m["inside"], 40)]


def switch_foot(m):
    """Back of the panel with the two switches, and the angle it hangs on."""
    x0, x1, z0, z1 = dim.SWITCHES
    y = dim.MID + 6.4
    out = [slab("switch_back", x - 9, x + 9, y, y + 22, 598, 616, m["black"], 0.5, 1) for x in (27.0, 49.0)]
    out += [
        slab("switch_tab", x + d, x + d + 0.8, y + 22, y + 30, 604, 610, m["steel"])
        for x in (27.0, 49.0)
        for d in (-5, 4)
    ]
    out.append(slab("switch_plate", x0 + 1, x1 - 1, y - 0.4, y + 1, z0 + 1, z1 - 1, m["steel"]))
    return out


def ribs(m):
    """Stiffening ribs and catches inside the front cover."""
    y = dim.FRONT + 3
    out = [
        slab("rib", -HALF + 4, dim.RIDGE - 3, y, dim.SEAM - 1, z, z + 2, m["case"]) for z in (120, 240, 360, 480, 570)
    ]
    return out + [
        slab("catch", s * 104 - 5, s * 104 + 5, dim.SEAM - 3, dim.SEAM + 9, z, z + 14, m["steel"], 0.5, 1)
        for s in (-1, 1)
        for z in (90, 540)
    ]
