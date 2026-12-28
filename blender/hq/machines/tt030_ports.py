"""Connectors, disk drive front, lamps and marks of the Atari TT030. Coordinates of tt030_case.py.
Positions are read off photographs of the rear and the left side straightened to millimetres (tt030.sources.md)."""

import math

import geo
from machines import tt030_case as case
from machines.atarist_case import block, slab
from machines.atarist_ports import dee, inlet_at, mark, pic
from ultra_ports import grow, shell

try:
    from mathutils import Vector
except ImportError:
    Vector = None

Y = case.REAR
SHEET = Y - 3.4  # the shield behind the openings
BACK, UP = (-1, 0, 0), (0, 0, 1)


def disc(m, name, x, y, z, r, mat, n=12):
    """Small round face looking to the rear."""
    ob = geo.loft(
        name,
        [geo.xz([(x + r * math.cos(i * math.tau / n), z + r * math.sin(i * math.tau / n)) for i in range(n)], y)],
        m[mat],
        True,
        False,
    )
    if ob.data.polygons[0].normal.y < 0:
        ob.data.flip_normals()
    return ob


def jack(m, x, z, y, tall=5.0):
    """Hexagonal jack nut with a rounded shoulder and its thread."""
    hexa = lambda q: [  # noqa: E731
        (x + q * math.cos(t * math.pi / 3 + 0.5), z + q * math.sin(t * math.pi / 3 + 0.5)) for t in range(6)
    ]
    return [
        geo.loft(
            "nut",
            [geo.xz(hexa(2.75), y - 0.3), geo.xz(hexa(2.75), y + tall - 0.4), geo.xz(hexa(2.35), y + tall)],
            m["steel"],
            False,
            True,
        ),
        disc(m, "nh", x, y + tall + 0.03, z, 1.35, "void", 10),
    ]


def dsub(m, arts, name, x, z, w, screw, y=SHEET, h=7.9, flip=False, tall=5.0):
    """D connector on a plate at depth y: flange, shell with its seat, face, two jack nuts. Male ones have their pins stand in the well."""
    face = dee(x, z, w, h, 2.2, flip)
    male = name.endswith("m")
    seat = dee(x, z, w + 3.0, h + 3.0, 3.2, flip)
    out = [geo.loft("seat", [geo.xz(seat, y), geo.xz(grow(seat, -0.5), y + 0.9), geo.xz(grow(face, 0.6), y + 1.1)], m["steel"], False, False),
           shell(m, face, 0.6, y + 0.8, y + 6.4, 5.6)]  # fmt: skip
    deep = y + 1.4 if male else y + 5.9
    out.append(pic(m, arts, name, geo.xz(face, deep), (x, deep, z), BACK, UP, "prints"))
    if male:
        for n, dz in ((5, 1.42), (4, -1.42)):
            out += [
                geo.box("pin", (1.0, 4.0, 1.0), (x + (i - (n - 1) / 2) * 2.77, y + 3.4, z + dz - 0.5), m["pin"], 0.3, 1)
                for i in range(n)
            ]
    for s in (-1, 1):
        out += jack(m, x + s * screw / 2, z, y, tall)
    return out


def din(m, arts, name, at, out, r_open, r_face, right, n=24):
    """Round socket: black flange in the opening, collar and a sunk insert that carries the print. `out` is the way it faces."""
    o, w, r = Vector(at), Vector(out), Vector(right)
    u = Vector((0, 0, 1))

    def ring(q, d):
        return [o + (r * math.cos(math.tau * i / n) + u * math.sin(math.tau * i / n)) * q + w * d for i in range(n)]

    body = geo.loft(
        "din",
        [
            ring(r_open + 0.4, -1.4),
            ring(r_face + 1.1, -1.1),
            ring(r_face + 0.7, -0.7),
            ring(r_face, -0.9),
            ring(r_face, -3.0),
        ],
        m["socket"],
        False,
        False,
    )
    if sum(p.normal.dot(w) * p.area for p in body.data.polygons) < 0:
        body.data.flip_normals()
    return [body, pic(m, arts, name, ring(r_face, -3.0), o - w * 3.0, right, (0, 0, 1), "prints")]


def screw(m, arts, x, z, y, r=2.6):
    """Pan-head cross screw facing the rear."""
    ring = lambda q, d: geo.xz(  # noqa: E731
        [(x + q * math.cos(i * math.tau / 12), z + q * math.sin(i * math.tau / 12)) for i in range(12)], y + d
    )
    return [geo.loft("screw", [ring(r, -0.2), ring(r, 0.7), ring(r * 0.7, 1.4)], m["steel"], False, False),
            pic(m, arts, "cross", ring(r * 0.7, 1.4), (x, y + 1.4, z), BACK, UP, "prints", 0.75)]  # fmt: skip


def rear(m, arts):
    """All that sits in the base's rear panel."""
    out = []
    for a, b in case.PLATES.values():
        out.append(block("sheet", a - 1, b + 1, SHEET - 0.6, SHEET, 11.6, 27.6, m["sheet"]))
    out += dsub(m, arts, "db25f", 201.6, 18.4, 38.4, 47.04)
    out += dsub(m, arts, "db19f", 63.8, 18.2, 30.1, 38.7)
    out += dsub(m, arts, "db25f", 8.6, 18.2, 38.4, 47.04)
    out += dsub(m, arts, "hd15f", -38.4, 18.2, 16.3, 25.0)
    out += dsub(m, arts, "db9m", -74.8, 18.2, 16.9, 25.0)
    out += dsub(m, arts, "db9m", -111.0, 18.2, 16.9, 25.0)
    out += din(m, arts, "din14", (101, Y, 24.5), (0, 1, 0), 10.3, 7.7, BACK, 28)
    for x, c in ((-197, "rcawhite"), (-211, "rcared")):
        out += rca(m, x, 19.7, c)
    out += inlet_at(m, -98, Y + 0.6, 41.2)
    y = Y + 0.06
    for n, x, z in (("w_SCSI", 204, 7.2), ("i_scsi", 193.4, 7.4), ("w_Floppy", 104.8, 7.2), ("i_floppy", 93.6, 7.4), ("w_ACSI", 67.6, 7.2), ("i_harddisk", 57.6, 7.4), ("w_Printer", 13.4, 7.2), ("i_printer", 1.6, 7.4),
                    ("w_Monitor", -35.4, 7.2), ("i_monitor", -47.2, 7.4), ("w_Modem 2", -69.0, 7.2), ("i_phone", -82.6, 7.4), ("w_Modem 1", -105.8, 7.2), ("i_phone", -119.6, 7.4), ("w_R", -190.6, 7.2), ("w_Audio", -204, 7.2), ("w_L", -217, 7.2),
                    ("w_VME", 21.4, 55.6), ("i_O", -79, 56), ("w_Power", -93, 56), ("i_ac", -104, 56), ("i_I", -118, 56)):  # fmt: skip
        out.append(mark(m, arts, n, (x, y, z), BACK, UP))
    out += vme(m, arts)
    return out


def rca(m, x, z, colour):
    """Phono socket set back in its round opening."""
    o = Vector((x, Y, z))
    ring = lambda q, d, n=18: [  # noqa: E731
        o + Vector((q * math.cos(i * math.tau / n), d, q * math.sin(i * math.tau / n))) for i in range(n)
    ]
    return [geo.loft("rcaback", [ring(6.4, -4.4), ring(4.6, -4.4), ring(4.6, -1.2), ring(4.2, -0.9)], m["void"], False, False), geo.loft("rca", [ring(4.15, -3.4), ring(4.15, 0.6), ring(3.7, 0.9), ring(3.4, 0.9), ring(3.4, -3.4)], m["steel"], False, False),
            geo.loft("rcacore", [ring(3.4, -1.6), ring(1.5, -1.6), ring(1.5, -4.2)], m[colour], False, True)]  # fmt: skip


def vme(m, arts):
    """The plate of the double serial board that fills the VME slot of the later machines."""
    x0, x1, z0, z1 = case.VME
    y = Y - 0.7
    out = [block("vmeplate", x0 + 0.35, x1 - 0.35, y - 1.4, y, z0 + 0.35, z1 - 0.35, m["vme"])]
    out += dsub(m, arts, "db9m", 31.6, 40.6, 16.9, 25.0, y, tall=5.0)
    out += dsub(m, arts, "db9m", -5.4, 40.6, 16.9, 25.0, y, tall=5.0)
    out += [*screw(m, arts, 74.3, 37.6, y), *screw(m, arts, -48.4, 37.2, y)]
    for n, x, z in (("Serial 2", 59.8, 34.0), ("Serial 1", -26.4, 34.0), ("pc", 48.2, 36.2), ("pc", -38.0, 36.2)):
        out.append(mark(m, arts, n, (x, y + 0.05, z), BACK, UP))
    return out


def switch(m):
    """Mains rocker high on the rear, belongs to the top cover's opening but sits on the power supply in the base."""
    a, b, z0, z1 = case.SWITCH
    prof = [
        (a + 0.5, Y - 9),
        (b - 0.5, Y - 9),
        (b - 0.5, Y - 3.2),
        (b - 3.6, Y - 3.2),
        (b - 4.0, Y + 0.9),
        ((a + b) / 2, Y - 1.4),
        (a + 3.4, Y - 2.8),
        (a + 3.0, Y - 3.2),
        (a + 0.5, Y - 3.2),
    ]
    ob = geo.loft("rocker", [geo.xy(prof, z0 + 0.5), geo.xy(prof, z1 - 0.5)], m["rocker"])
    geo.bevel(ob, 0.3, 1, 40)
    return [ob, block("fill_switch", a - 1, b + 1, Y - 10, Y - 9, z0 - 1, z1 + 1, m["void"])]


def left(m, arts):
    """Reset, LAN, MIDI pair, cartridge edge and keyboard jack in the port panel."""
    x, out, r = -case.HW + 0.25, [], (0, -1, 0)
    out.append(geo.box("reset", (9, 6.2, 6.2), (x + 3.2, 226.6, 13.6), m["reset"], 0.6, 2))
    out += din(m, arts, "minidin8", (x, 211.6, 17.7), (-1, 0, 0), 6.7, 4.6, r, 20)
    for y in (191.9, 170.9):
        out += din(m, arts, "din5", (x, y, 21.1), (-1, 0, 0), 8.7, 6.1, r)
    # keyboard jack: a black block with the stepped mouth of a modular socket
    face = [(66.95, 11.55), (82.65, 11.55), (82.65, 27.45), (66.95, 27.45)]
    mouth = [
        (68.9, 14.6),
        (72.0, 14.6),
        (72.0, 13.2),
        (77.6, 13.2),
        (77.6, 14.6),
        (80.7, 14.6),
        (80.7, 22.4),
        (68.9, 22.4),
    ]
    out.append(block("jack", x + 0.4, x + 13, face[0][0], face[1][0], face[0][1], face[2][1], m["socket"]))
    geo.cut(out[-1], [geo.prism("k", mouth, "x", x - 5, x + 9.5, None)], m["void"])
    out += [
        geo.box("pin", (6.5, 0.45, 0.5), (x + 4.6, 74.8 + (i - 2.5) * 1.02, 20.9), m["pin"], 0, 0) for i in range(6)
    ]
    # cartridge edge connector, set back; bright shield on both sides, floor's edge below
    y0, y1, top = case.CART
    out.append(block("edge", x + 4, x + 16, 96.6, 141.6, 12.8, 24.0, m["black"]))
    pts = [Vector((x + 3.95, y, z)) for y, z in ((96.6, 12.8), (141.6, 12.8), (141.6, 24.0), (96.6, 24.0))]
    out.append(pic(m, arts, "edge", pts, (x + 3.95, 119.1, 18.4), r, UP))
    for a, b in ((y0 - 3, 96.6), (141.6, y1 + 3)):
        out.append(block("sheet", x + 5, x + 6, a, b, 11, 27, m["sheet"]))
    out.append(block("sheet", x + 2.4, x + 16, y0 - 3, y1 + 3, case.CART[2] + 0.1, case.CART[2] + 0.8, m["sheet"]))
    for n, y, z in (
        ("w_Reset", 229.4, 6.6),
        ("i_slashes", 218.8, 7.0),
        ("w_LAN", 209.6, 6.6),
        ("w_Out", 197.8, 6.6),
        ("i_out", 190.4, 6.8),
        ("w_MIDI", 182.2, 6.6),
        ("i_note", 174.4, 6.8),
        ("i_in", 169.4, 6.8),
        ("w_In", 163.6, 6.6),
        ("w_Keyboard", 77.6, 6.6),
        ("w_Cartridge", 118.6, 27.6),
    ):
        out.append(
            mark(m, arts, n, (x - 0.07, y, z), r, UP, 0.62 if n[2:] in ("out", "note", "in", "slashes") else 1.0)
        )
    return out


F0 = case.LID_Y[0]  # plane of the lid fronts
DOOR = F0 + 9.0
ROOM = (-39.0, 52.6, 70.7, 77.0)


def drive(m):
    """The disk drive's cream front in the lid's cross-shaped opening: rim, two finger recesses, dust flap and the room behind it."""
    rim = [case.bezel_line(d) for d in (0.75, 1.0, 1.9, 2.15)]
    out = [
        geo.loft(
            "bezel",
            [
                geo.xz(rim[0], F0 + 8),
                geo.xz(rim[0], F0 + 0.1),
                geo.xz(rim[1], F0 - 0.2),
                geo.xz(rim[2], F0 - 0.2),
                geo.xz(rim[3], F0 + 0.2),
                geo.xz(rim[3], DOOR + 0.6),
            ],
            m["rim"],
            False,
            False,
        )
    ]
    big = max(out[0].data.polygons, key=lambda p: -p.center.y)
    if big.normal.y > 0:
        out[0].data.flip_normals()
    x0, x1, z0, z1 = ROOM
    a, b = -12.2, 24.6
    out.append(
        geo.prism(
            "scoop",
            [
                (F0 + 2.0, 81.6),
                (F0 + 6.0, 81.0),
                (DOOR, 79.4),
                (DOOR, z1),
                (DOOR + 1, z1),
                (DOOR + 1, 82.2),
                (F0 + 2.0, 82.2),
            ],
            "x",
            a,
            b,
            m["rim"],
        )
    )
    out.append(
        geo.prism(
            "scoop",
            [
                (F0 + 2.0, 60.8),
                (F0 + 2.0, 61.3),
                (F0 + 5.6, 62.4),
                (DOOR - 1.6, 65.0),
                (DOOR - 0.6, 68.6),
                (DOOR - 0.6, z0),
                (DOOR + 1, z0),
                (DOOR + 1, 60.8),
            ],
            "x",
            a,
            b,
            m["rim"],
        )
    )
    leaf = [
        (x0 + 0.5, 71.6),
        (x0 + 5, 71.6),
        (x0 + 5, 70.9),
        (x1 - 5, 70.9),
        (x1 - 5, 71.6),
        (x1 - 0.5, 71.6),
        (x1 - 0.5, 76.6),
        (x0 + 0.5, 76.6),
    ]
    out.append(geo.prism("dustflap", leaf, "y", DOOR + 0.2, DOOR + 1.3, m["flap"]))
    room = block("fill_room", x0, x1, DOOR + 0.8, DOOR + 48, z0, z1, m["void"])
    bm = geo.bmesh.new()  # open in front and seen from inside
    bm.from_mesh(room.data)
    geo.bmesh.ops.delete(bm, geom=[min(bm.faces, key=lambda f: f.calc_center_median().y)], context="FACES")
    geo.bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(room.data)
    bm.free()
    out.append(room)
    for p, q in ((x0 + 0.1, x0 + 3.6), (x1 - 3.6, x1 - 0.1)):
        out.append(block("driveworks", p, q, DOOR + 9, DOOR + 46, z0 + 0.1, z0 + 2.2, m["black"]))
    mid = (x0 + x1) / 2
    out.append(geo.cylinder("driveworks", 12.4, z0 + 0.1, z0 + 1.4, "z", m["steel"], (mid, DOOR + 38), 20, 0))
    out.append(block("driveworks", mid - 7, mid + 7, DOOR + 20, DOOR + 46, z1 - 2.0, z1 - 0.4, m["sheet"]))
    gap = block("fill_gap", -45, 58, F0 + 3.0, F0 + 5.2, 58.4, 84.6, m["void"])
    geo.cut(gap, [geo.prism("k", case.bezel_line(0.9), "y", 20, 80, None)])
    geo.cut(gap, [geo.prism("k", case.EJECT, "y", 20, 80, None)])
    e = case.EJECT
    key = geo.loft("eject", [geo.xz(e, F0 + 6), geo.xz(e, F0 - 1.4), geo.xz(grow(e, -0.5), F0 - 1.9)], m["rim"])
    return [*out, gap, key]


def lamps(m, lid, which):
    """Light pipes that end a little inside their slits."""
    out = []
    for k in which:
        pts = case.slant(*case.LAMPS[k], d=-0.1)
        out.append(geo.loft("lens_" + k, [geo.xz(pts, F0 + 5.6), geo.xz(pts, F0 + 1.2)], m["lens"]))
        back = grow(case.slant(*case.LAMPS[k]), 1.4)
        out.append(geo.prism("fill_lens", back, "y", F0 + 5.4, F0 + 6.4, m["void"]))
    return out


def badge(m, arts):
    b = case.BADGE
    y = F0 + 0.36
    pts = geo.xz(b, y)
    return [pic(m, arts, "badge", pts, (sum(p[0] for p in b) / 4, y, sum(p[1] for p in b) / 4), (1, 0, 0), UP, "badge")]


def under(m, arts):
    """Rating label, screws in their square holes and the recesses' plugs, all looking down."""
    r, u = (-1, 0, 0), (0, 1, 0)
    pts = [(x, y, 2.92) for x, y in geo.rrect(208, 56.4, 2.6, 3, -2.2, 143.4)]
    out = [pic(m, arts, "rating", pts, (-2.2, 143.4, 2.92), r, u, "under_prints")]
    for a, y in case.SCREWS:
        ring = [(a + 2.9 * math.cos(i * math.tau / 10), y + 2.9 * math.sin(i * math.tau / 10), 4.4) for i in range(10)]
        out.append(pic(m, arts, "cross", ring, (a, y, 4.4), r, u, "under_prints"))
    return out


def fills(m):
    v = m["void"]
    return [
        block("fill_rear", -228, 228, 276.4, 277.6, 6, 28, v),
        block("fill_vme", -54, 80, 276.4, 277.6, 28, 54, v),
        block("fill_iec", -120, -78, 266, 267, 28, 56, v),
        block("fill_grille", -194, -124, 274, 275, 12, 76, v),
        block("fill_vents", 226, 227, 55, 192, 6, 11, v),
        block("fill_left", -230.5, -229.5, 60, 250, 5.7, 32, v),
    ]


def controls(top, cover, pc, mon, at_pc, at_mon, led):
    """Lamps, dust flap and eject button in desk millimetres. The flap hangs from its upper edge and swings inwards."""
    from commodore_live import named

    def at(p, o=at_pc):
        return tuple(round(a + b, 2) for a, b in zip(p, o, strict=True))

    mid = lambda k: (case.LAMPS[k][0] + 3.7, F0 + 1.2, 63.6)  # noqa: E731
    green = "#3fe01c"
    return {
        "lamp_power": {"of": "computer", "parts": named(top, "lens_power"), "at": at(mid("power")), "on": green},
        "lamp_fd0": {"of": "computer", "parts": named(top, "lens_fd0"), "at": at(mid("fd0")), "on": green},
        "lamp_hd": {"of": "computer", "parts": named(cover, "lens_hd"), "at": at(mid("hd")), "on": green},
        "lamp_monitor": {"of": "monitor", "parts": named(mon, "led"), "at": at(led, at_mon), "on": green},
        "flap_fd0": {"of": "computer", "parts": named(top, "dustflap"), "at": at(((ROOM[0] + ROOM[1]) / 2, DOOR + 1.3, 76.6)), "name": "Dust flap of the disk drive", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.2}},
        "button_eject": {"of": "computer", "parts": named(top, "eject"), "at": at((40.7, F0 - 1.9, 63.6)), "press": (0, 2.5, 0), "works": "flap_fd0", "name": "Eject button"},
    }  # fmt: skip


__all__ = ["slab"]
