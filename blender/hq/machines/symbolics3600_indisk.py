"""The Fujitsu M2351 "Eagle" of the opened Symbolics 3600, 474 MB on 10.5 inch disks: the photo of the cabinet with its door open shows the front of
this drive as page 307 of the field maintenance manual draws it. Forms after the drawings of PDF pages 289, 291, 292, 296, 302, 303 and 307,
sizes scaled to the front in the photo. Colours of what the photo does not show are ESTIMATES."""

import math

import geo

from machines import symbolics3600_layout as lay
from machines.symbolics3600_inkit import Work
from machines.symbolics3600_inside import drive as front

X0, X1, Z0, Z1 = lay.DISK
Y = lay.DISK_Y[0]
YB = lay.DISK_Y[1]
CX, CY, R = 50.0, -142.0, 146.0  # axis of the disks and radius of the casting
FOOT, LID = 208.0, 392.0  # foot and top of the casting, below its fins
REAR = 90.0
HINGE = (X0 + 2, 0.0, 244.0)  # the card cage folds outwards about its lower edge
CAGE_Y = (-306.0, 14.0)
SUPPLY = (X0 + 6, 58.0, 104.0, YB - 4)
KEEP = ("operator", "bracket", "supply_board", "choke", "inlet", "mesh", "flat", "w", "drive_foot", "drive_shelf")


def outline(r, n=20, back=REAR):
    """Half round to the front, straight sides, square at the rear."""
    pts = [(CX + r * math.cos(t), CY + r * math.sin(t)) for t in (math.pi + math.pi * i / n for i in range(n + 1))]
    return [*pts, (CX + r, back), (CX - r, back)]


def chassis(m, arts):
    """What stays when the disks are out: sheet frame, blower, power amplifier, operator panel, supply and interface board."""
    out = []
    for o in front(m, arts, False):
        if o.name.split(".")[0] in ("drive_box", "drive_board") or not o.name.startswith(KEEP):
            geo.bpy.data.objects.remove(o)
        else:
            out.append(o)
    s = Work(arts)
    # frame: two side sheets with their feet turned in, cross members, uprights at the rear
    for x, d in ((X0, 1), (X1, -1)):
        a, b = sorted((x, x + d * 1.6))
        s.block(a, b, Y + 28, YB, 182, 242, "sheet")
        a, b = sorted((x, x + d * 24))
        s.block(a, b, Y + 28, YB, 182, 183.6, "sheet")
        a, b = sorted((x, x + d * 1.6))
        s.block(a, b, YB - 26, YB, 242, 330, "sheet")
        for y in (-250, -90, 60, 220):
            s.hex(x, y, 214, 4, -d * 2.2, "x")
    for y, w in ((-24, 34), (96, 30), (YB - 16, 32)):
        s.block(X0 + 2, X1 - 2, y - w / 2, y + w / 2, 183.6, 188, "sheet2")
    s.block(X0 + 2, X1 - 2, YB - 1.6, YB, 188, 214, "sheet")
    for x, y in (
        (CX - 128, -296),
        (CX + 128, -296),
        (CX - 128, 70),
        (CX + 128, 70),
    ):  # rubber feet under the disk enclosure
        s.block(x - 20, x + 20, y - 18, y + 18, 183.6, 186, "sheet2")
        s.rod(x, y, 0, 15, 186, 196, "rubber", "z", 16)
        s.rod(x, y, 0, 9, 196, 203, "bright", "z", 12)
    # sheet behind the front board, with its turned edges
    s.block(X0 + 2, X1 - 2, Y + 24, Y + 26, 274, 414, "sheet")
    s.block(X0 + 2, X1 - 2, Y + 26, Y + 42, 412.4, 414, "sheet")
    for x in (X0 + 2, X1 - 3.6):
        s.block(x, x + 1.6, Y + 26, Y + 56, 242, 414, "sheet")
    s.put_board("amp", (1, 0, 0), (0, 0, 1), (X0 + 6, Y + 19, 276.5))
    s.block(X0 + 8, X0 + 60, Y + 19, Y + 24, 278, 410, "dark")
    old = s.frame((1, 0, 0), (0, 0, 1), (100, Y + 1.86, 351))
    s.label("lamps", 50, 46, 27, 27, 0)
    s.m = old
    line_blower(s)
    supply(s)
    s.put_board("iface", (1, 0, 0), (0, 1, 0), (69, 112, 372))
    for x, y in ((74, 117), (201, 117), (74, 284), (201, 284)):
        s.rod(x, y, 0, 3.2, 188, 370.4, "bright", "z", 6)
    # leads from the supply to the interface board and forward under the deck
    s.loom(
        [(40, 240, 356), (62, 262, 392), (96, 276, 402), (130, 274, 386)],
        ["wred", "cable", "wyellow", "cable"],
        1.7,
        3.4,
        (0, 1, 0),
    )
    s.loom(
        [(-150, 110, 226), (-150, 40, 212), (-164, -120, 206), (-168, -300, 216), (-160, -352, 262)],
        ["wred", "wred", "cable", "cable", "wblue", "wyellow", "wwhite"],
        1.6,
        3.2,
        (1, 0, 0),
        5,
        (2,),
    )
    return [*out, s.make("drive_inside", m["inside"], 40)]


def line_blower(s):
    """Blower with one long wheel behind the filter, its motor at the right (page 296, item 7)."""
    y, z, x0, x1 = Y + 52, 232, X0 + 8, 142
    s.block(x0, x0 + 2, Y + 14, Y + 84, 197, 266, "sheet2")
    s.block(x1 - 2, x1, Y + 14, Y + 84, 197, 266, "sheet2")
    s.block(x0 + 2, x1 - 2, Y + 82, Y + 84, 197, 240, "sheet2")
    s.block(x0 + 2, x1 - 2, Y + 14, Y + 84, 197, 198.6, "sheet2")
    s.block(x0 + 2, x1 - 2, Y + 14, Y + 26, 264, 266, "sheet2")
    n, r = 30, 25.0
    for i in range(n):  # blades, seen from both sides
        t, u = math.tau * i / n, math.tau * i / n + 0.2
        q = [
            (x, y + g * math.cos(e), z + g * math.sin(e))
            for x, g, e in ((x0 + 5, r, t), (x1 - 5, r, t), (x1 - 5, r - 5, u), (x0 + 5, r - 5, u))
        ]
        s.sheet(q, "sheet2")
    for i in range(6):
        x = x0 + 5 + i * (x1 - x0 - 12) / 5
        s.rod(0, y, z, r + 0.3, x, x + 1.6, "sheet", "x", 14)
    s.rod(0, y, z, 4, x0, x1 + 8, "bright", "x", 8)
    s.rod(0, y, z, 28, x1 + 4, 206, "black2", "x", 24)
    s.rod(0, y, z, 12, 206, 210, "bright", "x", 14)


def supply(s):
    """Supply at the rear left: two finned blocks, board with three relays, transformer; the indicator board on its posts (pages 296, 303)."""
    x0, x1, y0, y1 = SUPPLY
    xm = x0 + 132
    s.block(x0, xm, y0, y1, 189, 356, "sheet")
    s.block(xm, x1, y0 + 60, y1, 189, 336, "sheet2")
    s.block(x0 - 3, x1, y0 - 8, y1, 188, 189.4, "sheet")
    s.sink(x0, xm, y0 + 72, y1, 356, 48, 13, "y", "fin")
    s.sink(x0, xm, y0, y0 + 68, 356, 26, 13, "y", "fin")
    s.block(xm + 2, x1, y0 + 62, y1 - 2, 340, 341.6, "board")
    for i in range(3):
        s.box(24, 20, 22, "cream", xm + 18, y0 + 82 + 32 * i, 341.6, None, 1.0)
        s.box(18, 14, 0.4, "grey", xm + 18, y0 + 82 + 32 * i, 363.6)
    for i in range(4):
        s.rod(xm + 42, y0 + 76 + 16 * i, 0, 6, 341.6, 362, "bluecap", "z", 12)
    # transformer in front of the smaller box
    a, b, c, d = xm + 6, x1 - 4, y0 + 6, y0 + 56
    s.block(a, b, c + 8, d - 8, 192, 300, "core")
    s.block(a + 14, b - 14, c, d, 208, 284, "winding")
    s.block(a - 2, b + 2, c + 6, c + 8, 190, 204, "sheet")
    for sx in (a + 5, b - 5):
        for z in (199, 293):
            s.hex(sx, c + 8, z, 3.6, -3, "y")
    s.loom(
        [(a + 20, c + 4, 284), (a + 16, c - 4, 318), (xm + 6, y0 + 66, 344)],
        ["wyellow", "wyellow", "wred", "cable"],
        1.6,
        3.4,
        (1, 0, 0),
    )
    old = s.inset((xm + x1) / 2, y0 + 128, 0)  # indicator board on posts, its words not repeated
    for sx in (-24, 24):
        for sy in (-34, 34):
            s.rod(sx, sy, 0, 2.6, 341.6, 384, "bright", "z", 6)
    s.box(62, 82, 1.6, "board", 0, 0, 384, floor=True)
    s.box(30, 8, 9, "dark", 0, 34, 385.6)
    for sx in (-20, 20):
        s.box(9, 7, 8, "grey", sx, -34, 385.6)
        s.rod(sx, 0, 390, 1.6, -48, -38, "bright", "y", 6)
    for i in range(2):
        s.box(8, 14, 5, "sred", -8 + 10 * i, -30, 385.6)
    for i, c in enumerate(("green", "green", "sred", "sred", "yellow")):
        s.rod(-16 + 8 * i, -14 + 5 * (i % 2), 0, 2, 385.6, 391, c, "z", 8)
    for i in range(4):
        s.p_dip_at(-12 + 24 * (i % 2), 4 + 14 * (i // 2), 385.6)
    s.m = old


def enclosure(m, arts):
    """Sealed casting of the disks and the arm: ribs round it, fins on top, hub of the spindle, cap over the arm (pages 289, 292)."""
    s = Work(arts)
    s.plate([(CX - 158, -306), (CX + 158, -306), (CX + 158, REAR + 8), (CX - 158, REAR + 8)], 204, 206.4, "sheet")
    s.block(CX - 158, CX + 158, -306, -304, 194, 204, "sheet")
    for sx in (-1, 1):
        for y in (-292, -190, -60, 80):
            s.hex(CX + sx * 149, y, 206.4, 5, 3.4)
    s.plate(outline(R - 12), FOOT, LID, "cast")
    for i in range(8):  # ribs round the casting
        z = FOOT + 6 + i * 23.4
        s.plate(outline(R), z, z + 6.4, "cast2" if i % 2 else "cast")
    for y in (CY + 36, CY + 47):  # joint of the two halves, a pair of flanges with their bolts
        s.block(CX - R - 6, CX + R + 6, y, y + 9, FOOT - 2, LID + 8, "cast")
    for sx in (-1, 1):
        for i in range(5):
            s.hex(CX + sx * (R + 1), CY + 36, FOOT + 16 + 38 * i, 3.6, -3.2, "y")
    # bosses on the top: hub, four caps round it, the arm's cap at the rear left
    round_ = [(CX, CY, 56), *[(CX + a * 78, CY + b * 62, 25) for a in (-1, 1) for b in (-1, 1)], (CX - 100, 48, 36)]
    y = CY - R + 14
    while y < REAR - 6:
        if CY + 28 < y < CY + 62:
            y += 11.6
            continue
        half = math.sqrt(max(0, (R - 6) ** 2 - min(0, y - CY) ** 2))
        free = sorted(
            (x - math.sqrt(r * r - (y - v) ** 2), x + math.sqrt(r * r - (y - v) ** 2))
            for x, v, r in round_
            if abs(y - v) < r
        )
        a = CX - half
        for p, q in [*free, (CX + half, 0)]:
            if p - a > 8:
                s.box(p - a, 4.6, 13, "cast", (a + p) / 2, y, LID, None, 0.9)
            a = max(a, q)
        y += 11.6
    s.rod(CX, CY, 0, 54, LID, LID + 9, "cast2", "z", 36)
    s.rod(CX, CY, 0, 50, LID + 9, LID + 13, "sheet", "z", 36)
    s.rod(CX, CY, 0, 28, LID + 13, LID + 14.5, "sheet2", "z", 28)
    s.rod(CX, CY, 0, 2.5, LID + 14.5, LID + 14.7, "dark", "z", 8)
    for i in range(8):
        t = math.tau * (i + 0.5) / 8
        s.hex(CX + 42 * math.cos(t), CY + 42 * math.sin(t), LID + 13, 4.2, 4)
    for i in range(4):
        t = math.tau * i / 4
        s.hex(CX + 20 * math.cos(t), CY + 20 * math.sin(t), LID + 14.5, 3.4, 3)
    for x, v, r in round_[1:]:
        n = 4 if r > 30 else 3
        s.rod(x, v, 0, r - 3, LID, LID + 11, "sheet", "z", 22)
        for i in range(n):
            t = math.tau * i / n + 0.6
            s.hex(x + (r - 10) * math.cos(t), v + (r - 10) * math.sin(t), LID + 11, 3.4, 3)
    for x, v in (
        (CX - R + 12, REAR - 10),
        (CX + R - 12, REAR - 10),
        (CX - R + 14, CY - 30),
        (CX, CY - R + 8),
    ):  # lugs to lift it by
        s.box(18, 16, 26, "cast", x, v, LID - 4, None, 1.2)
        s.rod(x, v, 0, 3, LID + 22, LID + 22.2, "dark", "z", 10)
    # the heads' board under its cover plate at the right, with the socket of the flat cable
    x = CX + R - 2
    s.block(x, x + 8, -38, REAR - 4, 226, 382, "sheet")
    for v in (-32, 26, REAR - 10):
        for z in (232, 304, 376):
            s.hex(x + 8, v, z, 3, 2.4, "x")
    old = s.frame((0, 1, 0), (0, 0, 1), (x + 8, 20, 304))
    s.trough(0, 0, 12, 74, 9, "dark", "p_dark", 1.4)
    for q in (-41, 41):
        s.box(8, 5, 13, "fin", 0, q, 0)
    s.m = old
    s.rod(CX, CY, 0, 70, 186, 204, "black2", "z", 32)  # motor of the spindle, in the hole of the frame
    s.rod(CX, CY, 0, 40, 184.4, 186, "sheet2", "z", 24)
    s.rod(CX - 90, 40, 0, 44, 189, 204, "sheet2", "z", 24)
    s.box(46, 24, 0.5, "white", CX - 60, REAR - 34, LID + 13.2)
    return [s.make("disk_enclosure", m["inside"], 40)]


def cage(m, arts):
    """Card cage at the left: servo, logic and read-write boards on edge, their panel with the hour meter below (pages 291, 300)."""
    s = Work(arts)
    y0, y1 = CAGE_Y
    xs = (X0 + 22, X0 + 41, X0 + 60)
    s.block(X0 + 4, X0 + 72, y0 - 4, y1 + 4, 246, 247.8, "board")
    s.block(X0 + 4, X0 + 5.6, y0 - 4, y1 + 4, 247.8, 300, "sheet")
    for y in (y0 - 5.6, y1 + 4):
        s.block(X0 + 4, X0 + 72, y, y + 1.6, 246, 412, "sheet")
        for x in xs:
            for d in (-3.6, 2.4):
                s.block(x + d - 0.6, x + d + 0.6, *((y + 1.6, y + 9) if y < y0 else (y - 7.4, y)), 256, 410, "black2")
    s.block(X0 + 4, X0 + 72, y0 - 4, y0 + 10, 410.4, 412, "sheet")
    for x in xs:
        hidden = () if x == xs[-1] else ("tant", "res", "cdip", "can", "dip")
        s.block(x - 4, x + 4, y0 + 20, y1 - 20, 247.8, 255, "cream")
        s.put_board("rw", (0, 1, 0), (0, 0, 1), (x, y0, 252), "solder", hidden)
        for y in (y0 + 14, y1 - 14):  # levers to draw the boards out
            s.box(3, 22, 7, "white", x - 0.8, y, 408)
    s.rod(X0 + 34, y1 - 60, 0, 8, 240, 246, "black2", "z", 14)  # hour meter
    s.box(30, 14, 7, "white", X0 + 40, y1 - 92, 239)
    for y in (y0 + 40, y1 - 40):
        s.rod(X0 + 3, 0, 244, 3, y - 9, y + 9, "bright", "y", 10)
    return [s.make("disk_cards", m["inside"], 40)]


ENDS = {  # where the flat cables start: point, way out, step across
    "heads": ((CX + R + 15, 20, 304), (1, 0, 0), (0, 0, 1.4)),
    "board": ((69 + 121, 112 + 105, 382), (0, 0, 1), (0, 1.4, 0)),
}
