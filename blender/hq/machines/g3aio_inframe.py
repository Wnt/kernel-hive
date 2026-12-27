"""Sheet steel and plastic inside the Power Macintosh G3 All-in-One: main chassis, chassis carrier with its cable bracket, shield over the
tube, and the drives. Machine's own frame. Places: g3aio_layout.py; grades: g3aio.sources.md, "Inside"."""

import math

import geo
import pipeline as pl
from machines import g3aio_form as f
from machines import g3aio_layout as lay
from machines.g3aio_case import skin
from machines.g3aio_inboard import kit

try:
    from mathutils import Vector
except ImportError:
    Vector = None


def holes(ob):
    """Lay the repeating field of holes on a sheet: 44 x 32 mm of steel to one picture, seen square to each face."""
    uv = pl.layer(ob.data, "art").data
    me = ob.data
    for q in me.polygons:
        a = max(range(3), key=lambda i: abs(q.normal[i]))
        i, j = [(1, 2), (0, 2), (0, 1)][a]
        for n in q.loop_indices:
            co = me.vertices[me.loops[n].vertex_index].co
            uv[n].uv = (co[i] / 44.0, co[j] / 32.0)
    return ob


def sheet(name, m, x0, x1, y0, y1, z0, z1, pierced=True):
    ob = geo.box(
        name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["perf" if pierced else "zinc"], 0
    )
    return holes(ob) if pierced else ob


def chassis(m, arts):
    """Main chassis: a tall rear part with the deck for the tube's electronics, a lower front part, a channel in the floor."""
    p = []
    t = 1.2
    for s in (-1, 1):
        a, b = sorted((s * 157.0, s * (157.0 - t)))
        p.append(sheet("side", m, a, b, lay.STEP, 433, 98.5, lay.DECK))
        a, b = sorted((s * 113.4, s * (113.4 - t)))
        p.append(sheet("side", m, a, b, 34, lay.STEP, lay.FLOOR, lay.FRONT_DECK))
        a, b = sorted((s * 122.0, s * (122.0 - t)))
        p.append(sheet("side", m, a, b, lay.STEP, 433, lay.FLOOR, 98.5))
        a, b = sorted((s * 157.0, s * 122.0))
        p.append(sheet("shelf", m, a, b, lay.STEP, 433, 98.5 - t, 98.5, False))
        a, b = sorted((s * 157.0, s * 113.4))
        wall = sheet("step", m, a, b, lay.STEP, lay.STEP + t, 98.5, lay.DECK, False)
        p.append(wall)
    p += [
        sheet("floor", m, -122, 122, lay.STEP, 433, lay.FLOOR - t, lay.FLOOR, False),
        sheet("floor", m, -113.4, 113.4, 34, lay.STEP, lay.FLOOR - t, lay.FLOOR, False),
        sheet("deck", m, -113.4, 113.4, 34, lay.STEP, lay.FRONT_DECK - t, lay.FRONT_DECK),
        sheet("riser", m, -113.4, 113.4, lay.STEP, lay.STEP + t, lay.FRONT_DECK - t, lay.DECK, False),
        sheet("rail", m, -157, 157, 426, 433, 257, 276, False),
    ]
    deck = sheet("deck", m, -157, 157, lay.STEP, 433, lay.DECK - t, lay.DECK, False)
    geo.cut(
        deck,
        [
            geo.cylinder("c", 36, lay.DECK - 9, lay.DECK + 9, "z", None, (0, 292), 32),
            geo.box("c", (50, 24, 9), (-52, 386, lay.DECK - 4), None, 0),
        ],
        m["zinc"],
    )
    front = sheet("front", m, -113.4, 113.4, 34, 34 + t, lay.FLOOR - t, lay.FRONT_DECK, False)
    cuts = [
        geo.box("c", (x1 - x0 + 6, 20, z1 - z0 + 8), ((x0 + x1) / 2, 34, z0 - 3), None, 0)
        for x0, x1, _a, _b, z0, z1 in (lay.CD_BODY, lay.ZIP_BODY, lay.FLOPPY_BODY)
    ]
    geo.cut(front, cuts, m["zinc"])
    p += [deck, front]
    k = kit(arts)
    for x in (-83, 83):  # tabs that take the two upper screws of the door
        k.at(x, 429.5, 252).box(16, 6, 24, "tin")
        k.at(x, 433.4, 249 + 13, 0, 0, -90).screw(3.4, 0, 0.4)
    k.at(20, 433.15, 266.5, 180, 0, 90).label("l_chassis", 54, 12)
    # fan under its grille
    k.at(0, 292, lay.DECK - 24).tube([(38, 0), (38, 22)], "blackplastic", "z", 28)
    k.at(0, 292, lay.DECK - 1).tube([(16, 0), (15, 1.2)], "conecap", "z", 20)
    for i in range(7):
        a = 2 * math.pi * i / 7
        k.poly_bar(
            (15 * math.cos(a), 15 * math.sin(a), -1.4),
            (34 * math.cos(a + 0.5), 34 * math.sin(a + 0.5), -1.4),
            11,
            1.2,
            "conecap",
        )
    for r in (12, 20, 28, 35):
        k.at(0, 292, lay.DECK + 0.5).lead(
            [(r * math.cos(i * math.pi / 8), r * math.sin(i * math.pi / 8), 0) for i in range(17)], 0.7, "tin", 4, 1
        )
    for x, y in ((-146, 60 + 160), (146, 220), (-146, 400), (146, 400)):
        k.at(x, y, lay.DECK).screw(3, 0, 1.6)
    p.append(k.make("bits_chassis", m["inside"]))
    return p


def shield(m, arts):
    """Pierced steel over the tube: a tent from the front frame to an upright rear plate, with the opening for the mains recess."""
    rows, ends, tops = [], [], []
    for y in (62, 90, 160, 230, 300, 370, 418, 430):
        w = f.lid_side(y) - 9
        ends.append(min(f.wave(y) - 12, 424))
        tops.append(min(f.at(f.CREST, y) - 24, 470))
        h, e = min(tops), min(ends)  # never higher than farther forward: the housing slides off to the rear over it
        rows.append(
            [
                Vector((-w, y, e - 34)),
                Vector((-w, y, e)),
                Vector((-w * 0.62, y, h)),
                Vector((0, y, h - 1)),
                Vector((w * 0.62, y, h)),
                Vector((w, y, e)),
                Vector((w, y, e - 34)),
            ]
        )
    ob = skin("shield", rows, m["perf"], (0, 0, 1), 0.9)
    last = rows[-1]
    pts = [(p.x, p.z) for p in last[1:-1]]
    pts = [(-152.0, 279.0), *[(max(-152.5, min(152.5, x)), z) for x, z in pts], (152.0, 279.0)]
    rear = geo.prism("shieldrear", pts, "y", 431.2, 432.2, m["perf"])
    geo.cut(
        rear,
        [geo.box("c", (40, 20, 104), (121.5, 432, 270), None, 0), geo.box("c", (74, 20, 26), (64, 432, 270), None, 0)],
        m["perf"],
    )
    return [holes(ob), holes(rear)]


def carrier(m, arts):
    """Steel box round the logic board on a frame of beige plastic that also holds the drives."""
    x0, x1, y0, y1, z0, z1 = lay.CARRIER
    t = 1.0
    p = [sheet("cside", m, x0, x0 + t, y0, y1, z0, z1), sheet("cside", m, x1 - t, x1, y0, y1, z0, z1)]
    p.append(sheet("cfloor", m, x0, x1, y0, y1, z0, z0 + t, False))
    wall = sheet("cfront", m, x0, x1, y0, y0 + t, 100, z1, False)
    geo.cut(
        wall,
        [geo.box("c", (66, 9, 60), (-66, y0, 136), None, 0), geo.box("c", (92, 9, 60), (74, y0, 141), None, 0)],
        m["zinc"],
    )
    p.append(wall)
    b = m["base"]
    floor = geo.box("cframe", (221, 392, 2.0), (0, 236, 71), b, 0)
    geo.cut(floor, [geo.box("c", (62, 78, 9), (x, y, 68), None, 0) for x in (-76, 0, 76) for y in (92, 190, 316)], b)
    p.append(floor)
    for s in (-1, 1):
        for y0r, y1r in (
            ((40, 232), (394, 432)) if s > 0 else ((40, 432),)
        ):  # the hard disk leaves through the gap on the right
            p.append(geo.box("crail", (2.2, y1r - y0r, 24), (s * 109.2, (y0r + y1r) / 2, 72), b, 0.4, 1))
        p.append(geo.box("cpost", (24, 190, 2.4), (s * 98, 130, 136), b, 0.4, 1))
        p.append(geo.box("cpost", (2.2, 190, 40), (s * 78, 130, 96), b, 0.4, 1))
    p.append(geo.box("cpost", (10, 190, 2.4), (0.8, 130, 136), b, 0.4, 1))
    p.append(geo.box("cpost", (2.4, 160, 24), (0.8, 116, 138), b, 0.4, 1))
    for a, c in ((-114, -100), (-32, 27)):
        p.append(geo.box("cgasket", (c - a, 3.4, 4), ((a + c) / 2, y0 + 0.4, z1), m["blackplastic"], 0.8, 1))
    # lip of the bottom, held by the two lower screws: it closes the rear of the tub
    slope = [(436.0 - 6.0 * (z - 67.0) / 31.5, z) for z in (70.2, 98.5)]
    p.append(geo.prism("clip", [*slope, *((y - 2.2, z) for y, z in reversed(slope))], "x", -118.7, 118.7, m["base"]))
    return p


def bracket(m, arts):
    """Cable support bracket across the box, with the folded grey ribbons and the black power lead that it holds down."""
    y0, y1 = 223.4, 434.6
    ob = geo.box("bracket", (24, y1 - y0, 1.0), (28, (y0 + y1) / 2, 168), m["perf"], 0)
    p = [holes(ob)]
    for s in (-1, 1):
        p.append(holes(geo.box("bracket", (1.0, y1 - y0, 6), (28 + s * 11.6, (y0 + y1) / 2, 163), m["perf"], 0)))
    k = kit(arts)
    grey = 50.0
    k.at().ribbon(
        [
            (-66, 180, 150),
            (-66, 206, 152),
            (-62, 232, 170),
            (-48, 262, 190),
            (-24, 290, 183),
            (6, 312, 174),
            (36, 330, 172),
            (62, 352, 168),
            (72, 376, 156),
            (74, 392, 140),
            (74, 395, 136),
        ],
        grey,
        (0.35, -0.94, 0),
        4,
    )
    k.at().ribbon(
        [
            (66, 178, 146),
            (72, 190, 149),
            (96, 212, 152),
            (107, 230, 153),
            (111, 252, 153),
            (117, 272, 148),
            (120, 278, 138),
        ],
        26,
        (0.93, -0.36, 0),
        4,
    )
    k.at().ribbon(
        [(20, 372, 170), (48, 378, 172), (84, 380, 160), (90, 392, 146), (90, 402, 137)], 50, (0.98, 0.0, 0.1), 4
    )
    k.at(74, 394.6, lay.Z + 9.4).box(56, 8, 7, "simmdark", floor=True)
    k.at(90, 405, lay.Z + 9.4).box(56, 5, 7, "simmdark", floor=True)
    k.at().lead(
        [
            (-72, 196, 168),
            (-60, 214, 186),
            (-20, 246, 196),
            (30, 276, 186),
            (66, 300, 182),
            (92, 332, 178),
            (104, 356, 170),
        ],
        5.2,
        "blackplastic",
        9,
        6,
    )
    for i, c in enumerate(("wyellow", "wblack", "wblack", "wred")):
        k.at().lead([(104, 356 + i, 170 + i * 2), (110, 350 + i * 3, 158), (112, 344 + i * 5, 146)], 1.0, c, 5, 4)
    k.at(112, 352, 134).box(12, 24, 14, "molex", floor=True)
    k.at(28, 300, 169).box(30, 62, 4, "molex", taper=1.0)
    p.append(k.make("bits_ribbons", m["inside"]))
    return p


def box(name, m, body, mat="zinc", lid=True):
    x0, x1, y0, y1, z0, z1 = body
    ob = geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m[mat], 0.6, 1)
    return ob


def emi(k, x0, x1, y, z, h):
    """Dark sprung steel over the nose of a drive, a row of fingers on top."""
    w = x1 - x0
    k.at((x0 + x1) / 2, y + 14, z + h).box(w + 1, 28, 0.8, "darksteel")
    for s in (-1, 1):
        k.box(0.8, 28, h, "darksteel", s * (w / 2 + 0.6), 0, -h)
    for i in range(6):
        k.box(9, 12, 1.0, "bronze", (i - 2.5) * (w - 10) / 6, 2, 0.8, taper=0.6)
        k.box(4, 8, 0.4, "darksteel", (i - 2.5) * (w - 10) / 6, 2, 1.8)


def zip_drive(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.ZIP_BODY
    cx = (x0 + x1) / 2
    ob = box("zipbody", m, lay.ZIP_BODY)
    geo.cut(ob, [geo.box("c", (97, 40, 9), (cx, y0, 147), None, 0)], m["void"])
    k = kit(arts)
    k.at(cx - 1, y0 + 92, z1 + 0.06, 90).label("l_zip", 84, 72)
    emi(k, x0, x1, y0 - 2, z0, z1 - z0)
    k.at(cx, y1, z0 + 5).box(66, 5, 9, "simmdark", y=2)
    k.at(cx + 40, y1, z0 + 5).box(12, 5, 8, "wwhite", y=2)
    k.at(cx, (y0 + y1) / 2, z0 - 0.1, 0, 180).label("analog_b", 90, 120)
    return [ob, k.make("bits_zip", m["inside"])]


def floppy_drive(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.FLOPPY_BODY
    cx = (x0 + x1) / 2
    ob = box("fdbody", m, lay.FLOPPY_BODY)
    geo.cut(ob, [geo.box("c", (94, 40, 8), (cx, y0, 147), None, 0)], m["void"])
    k = kit(arts)
    k.at(cx + 14, y1 - 24, z1 + 0.06, 180).label("l_floppy", 62, 27)
    k.at(cx - 22, y1 - 62, z1).tube([(8, 0), (7, 0.5)], "tin", "z", 20)
    emi(k, x0, x1, y0 - 2, z0, z1 - z0)
    k.at(cx + 8, y1, z0 + 5).box(34, 5, 8, "simmdark", y=2)
    for x in (x0 + 5, x1 - 5):
        k.at(x, y1 - 5, z1).screw(2.2, 0, 0.8)
    k.at(cx, (y0 + y1) / 2, z0 - 0.1, 0, 180).label("card_b", 90, 130)
    return [ob, k.make("bits_floppy", m["inside"])]


def cd_drive(m, arts, own):
    """Half-height drive: body, front with the tray, and its label; `own`: button and lamp of the closed model."""
    from machines.g3aio_front import BUSY, DEPTH, EJECT, TRAY, face, tray

    x0, x1, y0, y1, z0, z1 = lay.CD_BODY
    back = face(0, 105) + DEPTH
    tw, t0, t1 = TRAY
    ob = box("cdbody", m, lay.CD_BODY)
    geo.cut(ob, [geo.box("c", (tw + 2, 330, t1 - t0 + 1.4), (0, y0, t0 - 0.7), None, 0)], m["void"])
    nose = geo.box("cdnose", (x1 - x0, 3.0, z1 - z0), (0, back + 1.6, z0), m["case"], 0.5, 1)
    geo.cut(nose, [geo.box("c", (tw + 1.2, 20, t1 - t0 + 0.9), (0, back, t0 - 0.5), None, 0)], m["gap"])
    k = kit(arts)
    k.at(0, 130, z1 + 0.06, 180).label("l_cd", 100, 50)
    k.at(0, y1, z0 + 8).box(120, 5, 10, "simmdark", y=2)
    (ex, ez), (bx, bz) = EJECT, BUSY  # stem of the button and light pipe
    k.at(ex, (back + face(ex, ez) + 3) / 2, ez - 1.5).box(6, back - face(ex, ez) - 3, 3, "simmdark", floor=True)
    k.at(bx, 0, bz).tube([(0.9, face(bx, bz) + 3), (0.9, back)], "glass", "y", 8)
    for s in (-1, 1):
        for y in (60, 170):
            k.at(s * 73, y, z0 + 12, 0, 90 * s).screw(2.6, 0, 1.0)
    k.at(0, (y0 + y1) / 2, z0 - 0.1, 0, 180).label("analog_b", 130, 170)
    return [ob, nose, *own, k.make("bits_cd", m["inside"])], tray(m, back)


def hard_disk(m, arts):
    """Quantum Fireball SE, 4 GB, on its plastic carrier under the logic board."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    cast = geo.box("hdcast", (w, d, 17), (cx, cy, z0 + 3), m["alu"], 0.8, 2)

    def ring(i, r, z):
        return geo.xy(geo.rrect(w - 2 * i, d - 2 * i, r, 5, cx, cy), z)

    lid = geo.loft(
        "hdlid",
        [
            ring(0.6, 5, z0 + 20),
            ring(0.6, 5, z0 + 21.8),
            ring(1.4, 5, z0 + 22.4),
            ring(7, 14, z0 + 22.4),
            ring(9.4, 16, z0 + 24.6),
            ring(11, 15, z0 + 25.2),
        ],
        m["alu"],
        False,
        True,
    )
    k = kit(arts)
    k.at(cx - 12, cy - 22, z0 + 25.26, 90).label("l_disk", 72, 33)
    for x, y in ((cx + 24, cy - 22), (cx + 18, cy + 28)):
        k.at(x, y, z0 + 25.2).tube([(9, 0), (9, 0.06)], "capgrey", "z", 24)
    for x in (-46, 46):
        for y in (-68, 0, 68):
            k.at(cx + x, cy + y, z0 + 22.4).screw(2.6, 0, 1.2)
    k.at(cx, cy, z0 + 1.2).box(98, d - 4, 1.8, "module", floor=True)
    k.at(cx, cy, z0 + 1.1, 0, 180).label("card_b", 94, d - 8)
    k.at(cx, y0 - 1, z0 + 1.4).box(56, 6, 7, "simmdark", floor=True)
    p = [cast, lid, k.make("bits_disk", m["inside"])]
    b = m["base"]
    frame = geo.box("hdtray", (124, 160, 2.4), (cx, cy, z0 - 4.4), b, 0.3, 1)
    geo.cut(
        frame, [geo.box("c", (40, 60, 9), (cx + x, cy + y, z0 - 8), None, 0) for x in (-28, 28) for y in (-37, 37)], b
    )
    p.append(frame)
    for s in (-1, 1):
        p.append(geo.box("hdtray", (2.4, 160, 13), (cx + s * 60, cy, z0 - 4), b, 0.3, 1))
        p.append(geo.box("hdtray", (8, 26, 6), (cx + s * 55, cy + 50, z0 - 3), b, 0.3, 1))
        p.append(geo.box("hdtray", (8, 26, 6), (cx + s * 55, cy - 50, z0 - 3), b, 0.3, 1))
    return p
