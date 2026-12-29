"""The primary I/O drawer of the RS/6000 S80 in pieces, after the exploded drawing in IBM's service guide: chassis, blower, covers, disks, drives, supply
and the I/O tray that comes out at the rear. `f` sheets carry the printed faces of the closed machine, `s` sheets the metal and the boards."""

import math

from machines import rs6000s80_drawer as drw
from machines import rs6000s80_inlay as plan
from machines import rs6000s80_layout as lay
from machines.rs6000s80_kit import plane

UNIT, ROW = lay.PRIMARY
Z = lay.DRAWERS[ROW] - 10 * lay.U
F, L, RL = lay.FACE, drw.L, drw.RL
YB = drw.depth_back(UNIT)
px, qx = drw.px, drw.qx
fz = lambda q: Z + lay.fz(q)  # noqa: E731
rz = lambda q: Z + lay.rz(q)  # noqa: E731
BLOWERS = ((189, 567), (576, 954))
MEDIA = (px(194), px(489), fz(953), fz(532))
DISKS = (px(505), px(955), fz(952), fz(580))
BAYS = [(px(a + 2), px(b - 2), fz(511), fz(376)) for a, b in BLOWERS] + [(px(197), px(486), fz(950), fz(535)), (px(503), px(954), fz(950), fz(535))]  # fmt: skip
CD, TAPE, FDD = ((px(a), px(b), fz(c), fz(d)) for a, b, c, d in ((210, 473, 826, 747), (211, 472, 909, 832), (250, 433, 742, 691)))  # fmt: skip
PANEL = (qx(1190), qx(1962), rz(241), rz(114))  # the access panel over the tray
TRAY = (qx(1190), qx(1962), rz(458), rz(243))
SUPPLY = [(qx(x), qx(x + 366), rz(715), rz(487)) for x in (1190, 1594)]
IN = (RL + 20, RL + 462)  # inner width of the chassis; it lies the same from both sides


def cut(s, name, whole, part, y, holes=()):
    """Part of a printed face, with holes; `whole` is the field the picture covers."""
    x0, x1, z0, z1 = whole
    for pts, *_ in plane(*part, y, holes):
        (a, _, c), (b, _, d) = pts[0], pts[2]
        s.front(
            a,
            b,
            c,
            d,
            y,
            s.bit(name, ((a - x0) / (x1 - x0), (c - z0) / (z1 - z0), (b - x0) / (x1 - x0), (d - z0) / (z1 - z0))),
        )


def screw(f, x, z, y):
    f.rod(x, 0, z, 6.2, y, y - 7, "case2", n=16)
    f.bolt(x, z, y - 6.9, 4.6, 1.2, "zinc")


def chassis_front(f, s):
    whole = (L, L + lay.PANEL_W, Z + 0.6, Z + 8 * lay.U - 0.6)
    cut(f, "face", whole, whole, F, BAYS)
    f.sides(*whole[:2], F, F + 3, *whole[2:], "case", False)
    for x in (166.5, 976):
        drw.handle(f, px(x), fz(866), fz(467))
    for x0, x1, z0, z1 in BAYS[2:]:  # the two cages
        y1 = F + plan.CAGE_D
        s.well(x0, x1, z0, z1, F + 0.5, y1, "steel", "shade")
    x0, x1, z0, z1 = BAYS[2]
    s.block(x0, x1, F + 6, y1 - 4, FDD[2] - 4, FDD[2] - 2.6, "steel2b")
    s.block(x0, x1, F + 6, y1 - 4, CD[2] - 1.4, CD[2] - 0.4, "steel2b")
    # indicator card with its loudspeaker over the media cage
    s.block(x0 + 12, x1 - 12, F + 10, F + 96, z1 - 9, z1 - 7.4, "board")
    s.rod((x0 + x1) / 2 + 22, F + 56, 0, 30, z1 - 26, z1 - 9, "shade", "z", 24)
    s.block(px(323), px(435), F - 3, F + 8, fz(669), fz(635), "case2")
    # diskette drive
    y = F - 7.6
    cut(f, "media1", MEDIA, FDD, y)
    s.sides(FDD[0] + 0.5, FDD[1] - 0.5, y, F + 150, FDD[2] + 0.5, FDD[3] - 0.5, "steel")
    for a, b, c, d, e in ((259, 424, 714, 712, 1.2), (259, 424, 703, 701, 1.2), (381, 402, 734, 724, 2.4)):
        f.block(px(a), px(b), y - e, y + 0.4, fz(c), fz(d), "case")
    # guides and connectors of the disks
    for col in (0, 1):
        x0, x1 = (px(505 + 225 * col + 1), px(505 + 225 * col + 222))
        for i in range(6):
            z0 = fz(638 + 61.4 * i)
            s.block((x0 + x1) / 2 - 36, (x0 + x1) / 2 + 36, F + 205, F + 214, z0 + 8, z0 + 18, "slotb")
            for x in (x0 - 1.4, x1 + 0.4):
                s.block(x, x + 1.0, F + 8, F + 200, z0 - 1.2, z0 + 0.2, "steel2b")
        s.block(x0 + 4, x1 - 4, F + 214, F + 216, fz(948), fz(584), "board")


def chassis_rear(f, s):
    whole = (RL, RL + lay.PANEL_W, Z + 0.6, Z + 8 * lay.U - 0.6)
    a, b = SUPPLY[0], SUPPLY[1]
    cut(f, "back1", whole, whole, YB, [PANEL, TRAY, a])
    f.sides(*whole[:2], YB, YB + 3, *whole[2:], "zinc2", False)
    f.block(b[0] + 117 * lay.RPX[0], b[0] + 251 * lay.RPX[0], YB - 5, YB, rz(692), rz(686), "zinc")
    top = Z + 8 * lay.U
    y0, y1 = YB + 3, YB + lay.DRAWER_D - 4
    for x in (IN[0], IN[1] - 1.4):
        s.block(x, x + 1.4, y0, y1, Z + 1, top - 1, "steel")
    s.block(*IN, y0, y1, Z + 1, Z + 2.4, "steel")
    mid = YB + 448  # joint of the two top covers
    s.block(*IN, y0, mid - 0.6, top - 2.2, top - 0.8, "steel")
    s.block(*IN, mid + 0.6, y1, top - 2.2, top - 0.8, "steel")
    s.block(IN[0] + 2, IN[1] - 2, y0, YB + plan.PSU_D + 40, TRAY[2] - 2.6, TRAY[2] - 1.2, "steel2b")
    s.block(a[1] + 1, b[0] - 1, y0, YB + plan.PSU_D, Z + 2.4, TRAY[2] - 2.6, "steel")
    s.sides(b[0], b[1], y0, YB + plan.PSU_D, b[2], b[3], "steel")
    # lower air baffle with the fan monitor card, in front of the tray
    y = YB + plan.PSU_D + 40
    s.block(IN[0] + 2, IN[1] - 2, y, y + 92, TRAY[2] - 2.6, TRAY[2] - 1.2, "steel2b")
    s.block(-60, 60, y + 14, y + 66, TRAY[2] + 4, TRAY[2] + 5.6, "board")
    for x in (-40, -12, 24):
        s.block(x, x + 16, y + 30, y + 44, TRAY[2] + 5.6, TRAY[2] + 11, "slotw" if x == 24 else "chip")
    x0, x1 = SUPPLY[0][0] + 10, SUPPLY[0][1] - 10  # what the first supply plugs into
    s.block(x0, x1, YB + plan.PSU_D + 58, YB + plan.PSU_D + 66, SUPPLY[0][3] - 26, SUPPLY[0][3] - 8, "slotb")


def blower(f, s):
    """The left blower of the drawer: a frame, a sheet box and the round inlet of the fan."""
    (a, b), z0, z1 = BLOWERS[0], fz(513), fz(374)
    drw.blower(f, px(a), px(b), z0, z1)
    x0, x1 = px(a) + 5, px(b) - 5
    s.block(x0, x1, F + 2, F + plan.BLOWER_D, z0 + 4, z1 - 5, "steel")
    c, y, t = (x0 + x1) / 2 + 12, F + 122, z1 - 5
    s.rod(c, y, 0, 48, t, t + 1.8, "steel2b", "z", 32)
    s.rod(c, y, 0, 43, t + 0.2, t + 2.0, "void", "z", 32)
    s.rod(c, y, 0, 19, t + 0.3, t + 3, "fan", "z", 20)
    s.block(x1 - 40, x1 - 22, F + plan.BLOWER_D, F + plan.BLOWER_D + 9, z0 + 30, z0 + 44, "slotw")


def right_blower(f):
    a, b = BLOWERS[1]
    drw.blower(f, px(a), px(b), fz(513), fz(374))


def media_cover(f):
    y = F - 9
    cut(f, "media1", MEDIA, MEDIA, y, [CD, TAPE, FDD])
    f.sides(*MEDIA[:2], y, F - 0.4, *MEDIA[2:], "case", False)
    for h in (CD, TAPE, FDD):
        f.sides(*h[:2], y, y + 4, *h[2:], "case2", False)
    for x in (227, 456):
        screw(f, px(x), fz(562), y)


def drive(f, s, box, slot, deep):
    """CD-ROM or tape drive: its face from the printed cover, a sheet-steel body behind."""
    y = F - 7.6
    x0, x1, z0, z1 = (box[0] + 0.6, box[1] - 0.6, box[2] + 0.6, box[3] - 0.6)
    cut(f, "media1", MEDIA, (x0, x1, z0, z1), y, [slot] if slot else [])
    s.sides(x0 + 1, x1 - 1, y, F + deep, z0 + 0.6, z1 - 0.6, "steel")
    if slot:
        a, b, c, d = slot
        f.well(a, b, c, d, y, F + 150, "dark", "void")
        f.block(px(419), px(448), y - 2, y + 0.5, fz(811), fz(806), "case")
    for x in (x0 + 24, x1 - 60):  # sockets at the back
        s.block(x, x + 34, F + deep, F + deep + 4, z0 + 8, z0 + 18, "slotb")


def disk_box(i, col):
    x0 = 507 + 225 * col
    return (px(x0), px(x0 + 221), fz(580 + 61.4 * i + 58), fz(580 + 61.4 * i))


def disk(f, s, i, col, whole=False):
    """Hot-swap disk in its carrier; `whole` shows the drive on it."""
    x0, x1, z0, z1 = disk_box(i, col)
    y, c = F + 6, (x0 + x1) / 2
    cut(f, "disks", DISKS, (x0, x1, z0, z1), y)
    f.sides(x0, x1, y, y + 14, z0, z1, "case2")
    f.block(x0 + 26, x1 - 1.5, y - 5, y, z1 - 17, z1 - 3, "case")
    cut(f, "disks", DISKS, (x0 + 26, x1 - 1.5, z1 - 17, z1 - 3), y - 5.2)
    if not whole:
        s.block(c - 50, c + 50, y + 14, y + 160, z0 + 4, z1 - 5, "steel")
        return
    for a in (x0 + 2, x1 - 6):  # rails of the carrier
        f.block(a, a + 4, y + 14, y + 176, z0 + 1, z0 + 15, "case2")
    f.block(x0 + 2, x1 - 2, y + 168, y + 176, z0 + 1, z0 + 6, "case2")
    s.block(c - 50.8, c + 50.8, y + 18, y + 164, z0 + 3, z1 - 6, "tin")
    s.level(c - 50.8, c + 50.8, y + 18, y + 164, z1 - 5.7, "disk_top")
    s.block(c - 34, c + 34, y + 164, y + 170, z0 + 8, z0 + 18, "slotb")
    s.block(c - 46, c + 46, y + 24, y + 158, z0 + 1.8, z0 + 3, "board")


def access_panel(f, s):
    whole = (RL, RL + lay.PANEL_W, Z + 0.6, Z + 8 * lay.U - 0.6)
    cut(f, "back1", whole, PANEL, YB)
    s.sides(*PANEL[:2], YB, YB + 9, *PANEL[2:], "steel2b", False)


def supply(f, s):
    """The left power supply seen from the rear."""
    whole = (RL, RL + lay.PANEL_W, Z + 0.6, Z + 8 * lay.U - 0.6)
    x0, x1, z0, z1 = SUPPLY[0]
    cut(f, "back1", whole, SUPPLY[0], YB)
    f.block(x0 + 117 * lay.RPX[0], x0 + 251 * lay.RPX[0], YB - 5, YB, rz(692), rz(686), "zinc")
    y1 = YB + plan.PSU_D
    s.sides(x0 + 0.6, x1 - 0.6, YB, y1, z0 + 0.6, z1 - 0.6, "steel")
    q = [(x1, y1 + 0.3, z0), (x0, y1 + 0.3, z0), (x0, y1 + 0.3, z1), (x1, y1 + 0.3, z1)]
    s.turned(q, (0, 1, 0), s.corners("supply"))
    s.block(x0 + 16, x1 - 16, y1, y1 + 8, z1 - 24, z1 - 10, "slotb")
    for k in (0.22, 0.42):  # sockets of the two fans
        s.block(x0 - 0.2, x0 + 3, y1 - 26, y1 - 8, z0 + (z1 - z0) * k, z0 + (z1 - z0) * k + 13, "slotw")


def supply_fans(s):
    """Two fans in a common frame on the inner end of the supply."""
    x0, x1, z0, z1 = SUPPLY[0]
    y, y1 = YB + plan.PSU_D + 1, YB + plan.PSU_D + 40
    c, zc = (x0 + x1) / 2, z0 + 48
    for k in (-1, 1):
        x = c + k * 47
        for a, b, p, q in ((-45, 45, -45, -42), (-45, 45, 42, 45), (-45, -42, -42, 42), (42, 45, -42, 42)):
            s.block(x + a, x + b, y, y1, zc + p, zc + q, "fan")
        for d, way in ((y1 - 0.4, 1), (y + 0.4, -1)):
            pts = [
                (x + 41.5 * math.cos(t), d, zc + 41.5 * math.sin(t)) for t in [2 * math.pi * i / 28 for i in range(28)]
            ]
            s.turned([(p, d - way * 14, q) for p, _, q in pts], (0, way, 0), "void")
            for i in range(28):
                a, b = pts[i], pts[(i + 1) % 28]
                s.turned(
                    [a, b, (b[0], b[1] - way * 14, b[2]), (a[0], a[1] - way * 14, a[2])],
                    (x - a[0], 0, zc - a[2]),
                    "fan",
                )
        for sx in (-1, 1):  # corners between the round opening and the frame
            for sz in (-1, 1):
                arc = [
                    (x + sx * 41.5 * math.cos(t), y1, zc + sz * 41.5 * math.sin(t))
                    for t in [math.pi / 2 * i / 6 for i in range(7)]
                ]
                for a, b in zip(arc, arc[1:]):
                    s.turned([a, b, (x + sx * 42, y1, zc + sz * 42)], (0, 1, 0), "fan")
        s.rod(x, 0, zc, 17, y + 4, y1 - 2, "slotb", n=20)
        for i in range(7):
            t = 2 * math.pi * i / 7
            at = lambda r, u, d, x=x: (x + r * math.cos(u), d, zc + r * math.sin(u))  # noqa: E731
            s.turned([at(17, t, y1 - 7), at(40, t + 0.2, y1 - 5), at(40, t + 0.85, y1 - 12), at(17, t + 0.7, y1 - 13)], (0, 1, 0), "shade")  # fmt: skip
        for r in (12, 24, 36):  # wire guard
            p = [
                (x + r * math.cos(t), y1 + 2.4, zc + r * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(21)]
            ]
            s.wire(p, 0.7, "guard", 4)
    s.block(c - 46, c + 46, y, y1, zc + 45, zc + 52, "steel")
    s.cord([(c - 60, y1 - 10, zc + 47), (x0 + 6, y1 - 14, zc + 52), (x0 + 3, y + 2, zc + 30)], 1.6, "wwire", 5)


def board_z():
    return TRAY[2] + 9.0


def tray(f, s):
    """The I/O tray, seen from the rear: bulkhead, floor, card guides and the I/O planar with its slots."""
    whole = (RL, RL + lay.PANEL_W, Z + 0.6, Z + 8 * lay.U - 0.6)
    x0, x1, z0, z1 = TRAY
    cut(f, "back1", whole, TRAY, YB)
    s.turned([(a, YB + 1.4, b) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], (0, 1, 0), "steel")
    y1 = YB + plan.TRAY_D
    s.block(x0 + 1, x1 - 1, YB + 1.5, y1, z0 + 0.4, z0 + 1.8, "steel")
    for a in (x0 + 1, x1 - 2.4):
        s.block(a, a + 1.4, YB + 1.5, y1, z0 + 1.8, z0 + 30, "steel")
    w, d = plan.PLANAR
    bx = qx(plan.BOARD_X)
    zb = board_z()
    # the picture's foot is the edge deep in the machine
    q = [(bx, YB + 4 + d, zb), (bx + w, YB + 4 + d, zb), (bx + w, YB + 4, zb), (bx, YB + 4, zb)]
    s.turned(q, (0, 0, 1), s.corners("planar"))
    s.block(bx, bx + w, YB + 4, YB + 4 + d, zb - 1.8, zb - 0.1, "edge")
    for i, (x, a, b) in enumerate(plan.slot_places()):
        p, r = YB + 4 + d - b, YB + 4 + d - a
        s.block(bx + x - 4.2, bx + x + 4.2, p, r, zb, zb + 11, "slotw" if i + 1 in plan.LONG else "slotb")
        s.block(bx + x - 1.1, bx + x + 1.1, p + 2, r - 2, zb + 11, zb + 11.3, "void")
        e = y1 - 26  # plastic guide for the far end of a long card
        s.block(bx + x - 5, bx + x + 5, e - 8, e, z0 + 34, z1 - 12, "slotb")
        s.block(bx + x - 1.4, bx + x + 1.4, e - 8.6, e - 8, z0 + 34, z1 - 12, "void")
    e = y1 - 26
    s.plate(
        plane(
            x0 + 1,
            x1 - 1,
            z0 + 2,
            z1 - 6,
            e,
            [(bx + x - 9, bx + x + 9, z0 + 12, z0 + 28) for x, _, _ in plan.slot_places()],
        )
    )
    m = qx(1612)
    s.block(m - 48, m + 56, YB + 3, YB + 24, zb, z0 + 34, "tin")  # shells of the sockets on the rear edge
    s.block(m - 46, m - 14, YB + 3, YB + 18, z0 + 42, z1 - 26, "shade")
    for x, y, w1, d1, h, col in ((-150, 330, 40, 12, 16, "slotw"), (-100, 338, 56, 10, 12, "slotb"), (-30, 340, 34, 12, 14, "slotw"), (150, 326, 14, 40, 16, "slotb"), (176, 300, 11, 11, 13, "shade"), (28, 250, 12, 12, 16, "shade"), (44, 250, 12, 12, 16, "shade")):  # fmt: skip
        s.block(x, x + w1, YB + y, YB + y + d1, zb, zb + h, col)


def adapter(s, i, pic, plug=None):
    """A PCI card in slot `i`, its component side to the left as seen from the rear."""
    x, _, _ = plan.slot_places()[i]
    x += qx(plan.BOARD_X)
    w, h = plan.PCI
    y0, z0 = YB + 12, board_z() + 5
    y1, z1 = y0 + w, z0 + h
    # contacts of the card begin 24 mm from its bracket
    s.turned([(x - 0.8, y0, z0), (x - 0.8, y1, z0), (x - 0.8, y1, z1), (x - 0.8, y0, z1)], (-1, 0, 0), s.corners(pic))
    s.turned([(x + 0.8, y0, z0 + 7), (x + 0.8, y1, z0 + 7), (x + 0.8, y1, z1), (x + 0.8, y0, z1)], (1, 0, 0), "board")
    s.turned([(x - 0.8, y0, z1), (x + 0.8, y0, z1), (x + 0.8, y1, z1), (x - 0.8, y1, z1)], (0, 0, 1), "edge")
    s.turned([(x - 0.8, y1, z0 + 7), (x + 0.8, y1, z0 + 7), (x + 0.8, y1, z1), (x - 0.8, y1, z1)], (0, 1, 0), "edge")
    s.block(x - 9, x + 9, YB + 3, YB + 4, z0 + 2, TRAY[3] - 4, "tin")
    s.block(x - 9, x + 9, YB + 4, YB + 12, TRAY[3] - 5, TRAY[3] - 4, "tin")
    if plug:
        s.block(x - 8, x - 0.8, y0 - 6, y0 + 12, z0 + 26, z0 + 26 + plug, "tin")
