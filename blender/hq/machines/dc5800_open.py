"""HP Compaq dc5800 Microtower taken apart. The closed model gives the skins, the bezel, the rear wall and the sockets' faces; this
file adds the inside, set up as in the machine the closed model follows (sisus-01.jpg and sisus-02.jpg show its inside): board
461536-001 with a Core 2 Duo and four memory modules, 300 W supply, DVD writer, card reader and one SATA disk.
Sources, sizes and estimates: dc5800.sources.md, "Inside".
"""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import dc5800_board as board
from machines import dc5800_inart as inart
from machines import dc5800_leads as leads
from machines import dc5800_units as unit
from machines.dc5800_front import outward
from machines.dc5800_units import bx, pic, slab
from machines.ibm5160_boards import Kit

AT = (312, -190, 0)  # the tower's place on the desk, as in dc5800.py


def open_art(a):
    return {"inside": inart.artwork(a)}


# --- sheet metal ----------------------------------------------------------------------------------------


def rim(m):
    """Folded edge of the chassis on the open side, with the slots that the access panel's hooks slide into."""
    z, out = m["galv"], []

    def wedge(c, h, up):
        """Hook slot: a narrow neck that widens towards the front or the foot."""
        q = [(-20, -0.8), (-10, -0.8), (-4, -3.4), (14, -3.4), (14, 3.4), (-4, 3.4), (-10, 0.8), (-20, 0.8)]
        return [(c + a, h + b) if not up else (h + b, c + a) for a, b in q]

    def clip(c, h, up):
        q = geo.rrect(19.6, 6.4, 3, 3)
        return [(c + a, h + b) if not up else (h + b, c + a) for a, b in q]

    for lo, hi, wedges, clips in (
        (359.5, 374.7, (172, 281, 391), (50, 100, 134, 208, 241)),
        (4.2, 18.6, (70, 168, 273, 384), (39.5, 98, 134, 206, 238, 310, 342)),
    ):
        ob = slab("rim", 78.5, 79.5, 27.6, 426.0, lo, hi, z)
        h = (lo + hi) / 2
        geo.cut(
            ob,
            [geo.prism("c", wedge(c, h, False), "x", 70, 90, None) for c in wedges]
            + [geo.prism("c", clip(c, h, False), "x", 70, 90, None) for c in clips],
        )
        if lo > 300:  # ESTIMATE: the upper fold is shallower where the power supply comes out past it
            geo.cut(ob, [geo.prism("c", [(266, 350), (412, 350), (412, 369.8), (266, 369.8)], "x", 70, 90, None)])
        out.append(ob)
        for c in clips:  # sprung tongue in each slot
            out.append(slab("tongue", 78.2, 79.2, c - 6, c + 10.2, h - 1.6, h + 1.6, z))
    front = [
        (27.6, 18),
        (40, 18),
        (40, 60),
        (36, 80),
        (35, 130),
        (35, 226),
        (34, 238),
        (34, 330),
        (39, 345),
        (39, 360),
        (27.6, 360),
    ]
    rear = [(413, 18), (426, 18), (426, 360), (413, 360)]
    for pts, y, cs in ((front, 32.4, (48, 112, 200, 262, 318)), (rear, 419.5, (84, 122, 160, 198, 236, 274, 312))):
        ob = geo.prism("rim", pts, "x", 78.5, 79.5, z)
        geo.cut(ob, [geo.prism("c", clip(c, y, True), "x", 70, 90, None) for c in cs])
        out.append(ob)
        for c in cs:
            out.append(slab("tongue", 78.2, 79.2, y - 1.4, y + 1.4, c - 10.2, c + 5, z))
    out.append(slab("rimlip", 70, 79, 412.6, 413.6, 20, 358, z))
    return out


def raised(name, pts, axis, at, by, mat):
    """Flat pressing: an outline standing `by` proud of a sheet at `at`, with sloping sides."""
    place = {"x": geo.yz, "z": geo.xy}[axis]
    c = geo.Vector((sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
    small = [
        (
            c.x + (p[0] - c.x) * (1 - 2.0 / max(6.0, abs(p[0] - c.x) + 2)),
            c.y + (p[1] - c.y) * (1 - 2.0 / max(6.0, abs(p[1] - c.y) + 2)),
        )
        for p in pts
    ]
    return geo.loft(name, [place(pts, at), place(small, at + by)], mat, cap0=False)


def tray(m):
    """Sheet behind the board, with its pressings and the spare drive screws parked above the board."""
    z, x = m["galv"], -76.0
    out = [slab("tray", x - 1, x, 27.6, 425.4, 5.0, 368.0, z), slab("roof", -78.4, 78.4, 27.6, 425.4, 368.4, 369.2, z)]
    out.append(raised("press", geo.rrect(28, 86, 13, 6, 194, 312), "x", x, 2.4, z))
    out.append(raised("press", geo.rrect(166, 24, 9, 5, 326, 234), "x", x, 2.0, z))
    out.append(raised("press", geo.rrect(150, 34, 9, 5, 330, 262), "x", x, 2.0, z))
    out.append(raised("press", geo.rrect(256, 190, 12, 5, 290, 116), "x", x, 1.6, z))
    return out


def floor(m):
    z = m["galv"]
    out = [raised("press", geo.rrect(74, 300, 34, 8, 12, 222), "z", 4.2, 1.2, z)]
    for px in (-58, 58):  # rings pressed round the feet
        for y in (52, 384):
            ring = [
                geo.xy(geo.rrect(2 * r, 2 * r, r * 0.999, 6, px * 0.93, y), h)
                for r, h in ((14.5, 4.2), (13.4, 5.2), (12.0, 5.2), (11, 4.2))
            ]
            out.append(geo.loft("ring", ring, z, False, False))
    return out


def cages(m):
    """Cage of the two 5.25 in and one 3.5 in bays above, cage of the two disk bays below."""
    z = m["galv"]
    out = []
    for x0, x1 in ((73.6, 74.6), (-74.6, -73.6)):
        p = slab("cage", x0, x1, 27, 147, 248.6, 369, z)
        cuts = [
            slab("c", x0 - 5, x1 + 5, 30, 150, 285.4, 290.2, None),
            slab("c", x0 - 5, x1 + 5, 30, 150, 252.8, 256.4, None),
        ]
        cuts += [geo.cylinder("c", 2.0, x0 - 5, x1 + 5, "x", None, (62, h), 10) for h in (300, 341)]
        cuts += [slab("c", x0 - 5, x1 + 5, 84, 98, h, h + 7, None) for h in (331, 312)]
        geo.cut(p, cuts)
        out.append(p)
    for h in (285.4, 252.8):  # bridges across the slots
        out.append(slab("bridge", 74.6, 76.0, 63, 69, h - 6, h + 11, z, 0.5, 1))
    out.append(slab("bridge", 74.6, 76.0, 63, 69, 332, 348, z, 0.5, 1))
    # disk cage: front and rear plate, shelves at the foot and between the bays
    for y0, y1 in ((36.0, 37.0), (144.0, 145.0)):
        p = geo.prism("cage", [(-74, 163), (74, 163), (74, 214), (62, 226), (62, 248), (-74, 248)], "y", y0, y1, z)
        cuts = [
            geo.prism("c", geo.rrect(w, h, min(w, h) * 0.45, 3, a, b), "y", y0 - 5, y1 + 5, None)
            for a, b, w, h in (
                (-46, 226, 26, 9),
                (-6, 226, 26, 9),
                (34, 226, 26, 9),
                (-46, 238, 16, 6),
                (0, 239, 16, 6),
                (40, 239, 16, 6),
            )
        ]
        cuts.append(
            slab("c", -50, 90, y0 - 5, y1 + 5, 175.6, 186.4, None)
        )  # guide of the disk's screws, open to the side
        cuts.append(slab("c", -50, 90, y0 - 5, y1 + 5, 203, 212, None))
        geo.cut(p, cuts)
        out.append(p)
    out.append(slab("shelf", -74, 74, 37, 144, 163, 164, z))
    for y0, y1 in ((37, 48), (133, 144)):
        out.append(slab("shelf", -74, 72, y0, y1, 197.6, 198.4, z))
    return out


def standing(m, arts):
    """Prints and small parts that stay in the case."""
    k = Kit(arts)
    pic(k, "sheet", (0, 88, 248.55), (1, 0, 0), (0, 1, 0), 147, 118)
    pic(k, "sheet", (0, 88, 248.65), (1, 0, 0), (0, 1, 0), 147, 118)
    for i, h in ((1, 353), (2, 312), (3, 270)):
        pic(k, f"n{i}", (74.66, 47, h), (0, 1, 0), (0, 0, 1), 6, 7.4)
    for i, h in ((4, 220), (5, 183)):
        bx(k, 73, 74.4, 27.6, 36, h - 14, h + 14, "tin")
        pic(k, f"n{i}", (74.46, 31.8, h), (0, 1, 0), (0, 0, 1), 5, 6.4)
    pic(k, "floor", (30, 246, 5.46), (0, 1, 0), (-1, 0, 0), 40, 16)
    pic(k, "release", (79.62, 418.6, 38), (0, 1, 0), (0, 0, 1), 12.6, 21)
    x = -74.0
    for y in (257, 269, 281, 293):  # spare screws for a second disk, and the blue ones for 3.5 in drives
        k.at(x, y, 262).tube([(3.0, 0), (3.0, 1.6), (2.2, 2.2), (1.0, 2.2)], "ink", "x", 12)
    for y in (319, 334.5, 350, 365):
        k.at(x, y, 262).tube([(5.4, 0), (5.4, 1.6), (4.0, 1.8)], "tin", "x", 16)
        k.at(x, y, 262).tube([(3.9, 1.6), (3.9, 3.0), (3.2, 3.2)], "bluering", "x", 14)
        k.at(x, y, 262).tube([(2.6, 3.0), (2.6, 4.2), (1.4, 4.4), (1.2, 3.4, "hole")], "tin", "x", 12)
    for p in board.lay.SCREWS:  # threaded stand-offs under the board
        _, y, h = board.spot(board.lay.at(*p))
        k.at(-76, y, h).tube([(3.4, 0), (3.0, 6.3)], "tin", "x", 10)
    for y, h in ((96, 60), (96, 130)):
        k.at(-76, y, h).tube([(3.4, 0), (2.6, 1.6)], "tin", "x", 12)
    # leads of the front sockets start behind their bracket
    bx(k, -9.6, 9.6, 12.2, 13.8, 139, 176, "pcbg")
    bx(k, -7, 7, 13.8, 24, 141, 152, "ink")
    return [k.make("bits_case", m["inside"])]


# --- the whole ------------------------------------------------------------------------------------------

STEPS = ["Loosen the thumbscrew and slide the access panel off", "Swing the front bezel off", "Unscrew the rear fan and take it out", "Release the DVD writer and the card reader",
         "Unplug the cables and take out the power supply", "Take out the hard disk and the air ducts", "Unscrew the processor cooler", "Take out the system board", "Unplug the memory, the processor and the battery"]  # fmt: skip


def base(o):
    return o.name.split(".")[0]


def mid(o):
    v = [p.co for p in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 - AT[i] for i in range(3)]


def sort(objs):
    """Closed objects of the case by the part they leave with."""
    out = {n: [] for n in ("chassis", "psu", "screws_rear", "board", "optical", "reader")}
    for o in objs:
        n, (x, y, z) = base(o), mid(o)
        if n == "strip" and x > 0:
            geo.bpy.data.objects.remove(o)
            continue
        key = "chassis"
        if n in ("psu", "ring", "hub", "spoke", "volt", "iec") or (n == "pin" and z > 330):
            key = "psu"
        elif n in ("screw", "d_cross") and y > 400 and (z > 285 or (95 < z < 195 and -30 < x < 72)):
            key = "screws_rear"
        elif y > 400 and n in (
            "dshell",
            "dface",
            "jack",
            "pin",
            "flange",
            "bore",
            "mdring",
            "mdface",
            "usbs",
            "usbb",
            "usbt",
            "usbc",
            "rjs",
            "rjb",
            "rjc",
            "rjlamp",
            "ajack",
            "ahole",
        ):
            key = "board"
        elif n in ("dvd", "groove", "door", "eject", "dled", "d_drive"):
            key = "optical"
        elif n in ("reader", "d_reader") or (
            y < 60 and z > 250 and n in ("lamp", "lip", "usbs", "usbb", "usbt", "usbc")
        ):
            key = "reader"
        out[key].append(o)
    return out


def lining(objs, m):
    """Inner side of the rear wall: the closed model has only its outer faces, which would show their own shade in here."""
    out = []
    for o in objs:
        if base(o) not in ("wall", "cover") or mid(o)[1] < 400:
            continue
        bm = geo.bmesh.new()
        top = max(v.co[1] for v in o.data.vertices)
        for p in o.data.polygons:
            if p.normal[1] > 0.9 and p.center[1] > top - 0.05:
                c = [o.data.vertices[i].co for i in p.vertices]
                bm.faces.new([bm.verts.new((q[0] - AT[0], q[1] - AT[1] - 1.05, q[2] - AT[2])) for q in c])
        geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
        out.append(outward(geo._link("lining", bm, m["galv"]), (0, 100, 150)))
    return out


def during(a, b, fn, *args):
    return fn(*args, span=(a, b))


def materials(m, a):
    m["inside"] = pl.material("inside", "#ffffff", 0.52, tex=f"{a}/d5_inside.png")
    m["galv"] = pl.material("galv", "#b4babe", 0.44, 0.5, normal=0.1, grain=a)
    m["inmetal"] = pl.material("inmetal", "#ffffff", 0.36, 0.55, tex=f"{a}/d5_inside.png")
    return m


def open_kit(a, arts):
    from machines import dc5800

    old = op.closed(dc5800.build(a, arts), "system")
    m = {q.name.split(".")[0]: q for q in geo.bpy.data.materials}
    m = materials(m, a)
    m["dark"] = m["dark"] if "dark" in m else pl.material("dark", "#141416", 0.6)
    arts = arts | {"xt": arts["inside"]["xt"]}
    was = sort(old["system"])
    for o in was["chassis"]:  # sheets that show only once the case is open take the tone of the inside
        if base(o) in ("floorpan", "strip") or (base(o) == "wall" and mid(o)[1] < 60):
            o.data.materials.clear()
            o.data.materials.append(m["galv"])
            o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    parts, mv = [], op.move

    def add(pid, name, new, motions, note="", have=(), **kw):
        cbm.swatch(new, arts["swatch"], m["plate"])
        for o in new:
            geo.move(o, AT)
        parts.append(op.Part(pid, name, [*have, *new], motions, note=note, **kw))

    def put(p):
        return tuple(q + r for q, r in zip(p, AT, strict=True))

    add(
        "chassis",
        "Chassis",
        rim(m) + tray(m) + floor(m) + cages(m) + standing(m, arts) + lining(was["chassis"], m),
        [],
        "Steel case with a cage for the DVD writer and card reader and one for two disks.",
        was["chassis"],
        ao=(1536, 768),
    )
    add(
        "panel_side",
        "Access panel",
        [],
        [
            during(0, 0.25, mv, 1, (0, 13, 0)),
            during(0.25, 0.6, mv, 1, (190, 0, 0)),
            during(0.6, 0.72, mv, 1, (55, 280, 0)),
            during(0.73, 0.87, op.hinge, 1, put((79, 217, 190)), (0, 0, 1), 90),  # turned to stand along the back wall
            during(0.87, 1, mv, 1, (-555, 198, 0)),
        ],
        "Held by one thumbscrew; no tools needed.",
        old["panel_side"],
        ao=(512, 512),
    )
    add(
        "panel_bezel",
        "Front bezel",
        [],
        [
            during(0, 0.08, mv, 2, (0, -15, 4)),
            during(0, 0.55, op.hinge, 2, put((0, 25.6, 368)), (1, 0, 0), -28),
            during(0.3, 0.7, mv, 2, (0, -175, -4)),
            during(0.7, 1, mv, 2, (-250, 20, 0)),
        ],
        "Black plastic front. It swings out at the foot and lifts off.",
        old["panel_bezel"],
        ao=(768, 768),
    )
    add(
        "cable_data",
        "Data cables",
        leads.data_leads(m, arts),
        [
            during(0, 0.08, mv, 5, (100, 0, -15)),  # the data cables' ends off the board and drives, out to the open side
            during(0.08, 0.16, mv, 5, (130, 0, 0)),
            during(0.16, 0.24, mv, 5, (0, 0, 100)),
            during(0.24, 0.3, mv, 5, (20, 15, 0)),
            during(0.32, 0.368, mv, 5, (0, 0, 204)),
            during(0.36, 0.4, mv, 5, (-77, -1, 0)),
        ],
        "Two SATA cables and the leads of the front panel.",
    )
    add(
        "psu",
        "Power supply",
        unit.supply(m, arts),
        [
            during(0.4, 0.48, mv, 5, (0, -18, 0)),
            during(0.58, 0.86, mv, 5, (313, 0, 0)),
            during(0.86, 0.93, mv, 5, (0, 0, 289)),
            during(0.93, 1, mv, 5, (-140, -27, 0)),
        ],
        "300 watts, with a fan of its own.",
        was["psu"],
        ao=(512, 512),
    )
    add(
        "cable_power",
        "Power leads",
        leads.power_leads(m, arts),
        [
            during(0.3, 0.4, mv, 5, (0, 8, 0)),
            during(0.4, 0.48, mv, 5, (0, 9.1, 0)),
            during(0.86, 0.96, mv, 5, (0, -17.1, 0)),
        ],
        "A 24-pin plug for the board, four pins for the processor, and one string for the drives.",
        parent="psu",
    )
    add(
        "latch_drives",
        "Drive latch",
        unit.latch(m, arts),
        [
            during(0, 0.25, mv, 4, (26, 0, 0)),
            during(0.25, 0.6, mv, 4, (20, -425, 0)),
            during(0.6, 1, mv, 4, (0, 0, -150)),
        ],
        "Holds the drives without tools.",
    )
    add(
        "drive_optical",
        "DVD writer",
        unit.optical(m, arts),
        [
            during(0.3, 0.4, mv, 4, (0, 0, 1)),
            during(0.4, 0.55, mv, 4, (0, -40, 0)),
            during(0.55, 1, mv, 4, (0, -290, -1)),
        ],
        "Writes and reads DVDs and CDs.",
        was["optical"],
        ao=(512, 512),
    )
    add(
        "card_reader",
        "Card reader",
        unit.reader(m, arts),
        [during(0.3, 1, mv, 4, (0, -250, 0))],
        "Reads the memory cards of cameras, and has a USB socket.",
        was["reader"],
        ao=(256, 256),
    )
    add(
        "drive_disk",
        "Hard disk",
        unit.disk(m, arts),
        [during(0, 0.4, mv, 6, (175, 0, 0)), during(0.4, 0.8, mv, 6, (0, -292, -60))],
        "3.5-inch SATA disk on rubber-ringed screws.",
        ao=(512, 512),
    )
    add(
        "duct_front",
        "Front air duct",
        unit.duct_front(m, arts),
        [
            during(0.38, 0.48, mv, 6, (0, 13.4, 0)),
            during(0.48, 0.8, mv, 6, (200, 0, 0)),
            during(0.75, 1, mv, 6, (0, -183, -34)),
        ],
        "Leads air from the grille to the processor.",
        ao=(512, 512),
    )
    add(
        "fan_front",
        "Front fan",
        unit.fan_front(m, arts),
        [
            during(0.38, 0.48, mv, 6, (0, 13.4, -2)),
            during(0.48, 0.8, mv, 6, (200, 0, 0)),
            during(0.8, 1, mv, 6, (0, -128, -17)),
        ],
        "92 mm. It blows through the processor cooler, which has no fan of its own.",
        ao=(256, 256),
    )
    add(
        "duct_cpu",
        "Processor air duct",
        unit.duct_cpu(m, arts),
        [
            during(0, 0.3, mv, 6, (200, 0, 0)),
            during(0.3, 0.45, mv, 6, (0, 30, -30)),
            during(0.82, 1, mv, 6, (0, -85, -24)),
        ],
        "Leads the front fan's air through the cooler.",
        ao=(256, 256),
    )
    add(
        "fan_rear",
        "Rear fan",
        unit.fan_rear(m, arts),
        [
            during(0.36, 0.42, mv, 3, (4, 0, 0)),
            during(0.42, 0.5, mv, 3, (0, -14, 0)),
            during(0.5, 0.8, mv, 3, (186, 0, 0)),
            during(0.8, 1, mv, 3, (0, 0, -92)),
            during(0.6, 1, mv, 6, (0, -92, 0)),
        ],
        "Blows the warm air out.",
        ao=(256, 256),
    )
    add(
        "screws_rear",
        "Rear screws",
        [],
        [during(0, 0.3, mv, 3, (0, 60, 0))],
        "They hold the power supply and the rear fan.",
        was["screws_rear"],
    )
    add(
        "heatsink_cpu",
        "Processor cooler",
        unit.cooler(m, arts),
        [during(0, 0.6, mv, 7, (200, 0, 0)), during(0.6, 1, mv, 7, (0, -5, -51))],
        "Two copper heat pipes carry the heat up into the fins.",
        ao=(512, 512),
    )
    add("mainboard", "System board", [board.board(m, arts)], [during(0, 0.08, mv, 8, (0, -6, 0)), during(0.08, 0.34, op.hinge, 8, put((-34, 432, 0)), (0, 0, 1), 30), during(0.34, 0.36, mv, 8, (0, -14, 100)),
         during(0.36, 0.6, mv, 8, (200, 0, 30)), during(0.6, 0.92, op.hinge, 8, put((-34, 432, 0)), (0, 0, 1), -30), during(0.6, 0.92, mv, 8, (-30, 312, 0)), during(0.88, 1, mv, 8, (0, 0, -80))],
        "Intel Q33 chipset with its own graphics. The print names it Cheetah REV.A.", was["board"], ao=(768, 768))  # fmt: skip
    ob, at = board.lever(m, arts)
    add(
        "socket_lever",
        "Socket lever",
        [ob],
        [during(0, 0.15, op.hinge, 9, put(at), (0, 1, 0), -120)],
        "Holds the socket clamp down.",
        parent="mainboard",
    )
    ob, at = board.clamp(m, arts)
    add(
        "socket_clamp",
        "Socket clamp",
        [ob],
        [during(0.15, 0.35, op.hinge, 9, put(at), (0, 1, 0), 80)],
        "Presses the processor onto 775 springs.",
        parent="mainboard",
    )
    add(
        "ic_cpu",
        "Intel Core 2 Duo processor",
        [board.processor(m, arts)],
        [during(0.35, 1, mv, 9, (75, 0, 0))],
        "Its pins are in the socket; the chip has flat gold pads.",
        parent="mainboard",
    )
    add(
        "heatsink_bridge",
        "Chipset cooler",
        [board.bridge(m, arts)],
        [during(0.3, 1, mv, 9, (60, 0, 0))],
        "Sits on the Q33 with the built-in graphics.",
        parent="mainboard",
    )
    for i in range(4):
        add(
            f"ram_{i + 1}",
            f"Memory module {i + 1}",
            [board.memory(m, arts, i)],
            [during(0.1 * i, 0.6 + 0.1 * i, mv, 9, (62, 0, 0))],
            "DDR2. The board takes up to 8 GB." if not i else "DDR2, like the first module.",
            parent="mainboard",
        )
    add(
        "battery",
        "Battery",
        [board.cell(m, arts)],
        [during(0.3, 1, mv, 9, (45, 0, 0))],
        "Keeps the clock running and the settings stored.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0)}
