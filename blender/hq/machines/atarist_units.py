"""Disk drive with its connector cover, power supply and its shield, for the open Atari 1040STF. Places: atarist_layout.py; sources:
atarist.sources.md, "Inside". ESTIMATE: heights, the underside of the drive and of the power supply."""

import bits
import geo
import pipeline as pl
from machines import atarist_board as board
from machines import atarist_case as case
from machines import atarist_layout as lay

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

X, Y = lay.X, lay.Y
Z1, Z2, Z3 = lay.SHIELD_Z
DRIVE_POSTS = [(X(x), Y(y)) for x, y, *_ in lay.HOLES[4:8]]


def slab(x0, x1, y0, y1, z0, z1, mat=None, name="k"):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0)


def bored(mat, x, y, z0, z1, r, seat):
    """Boss with a bore for the shank of a screw, wider up to `seat` for its head."""
    ob = geo.cylinder("post", r, z0, z1, "z", mat, (x, y), 14)
    geo.cut(ob, [board.disc(x, y, 1.7, z0 - 1, z1 + 1, 10)])
    geo.cut(ob, [board.disc(x, y, 2.9, z0 - 1, seat, 10)])
    return ob


def tray_sides(obs):
    """The port wall on the left thinner behind its outer skin, where cartridge cheeks and MIDI sockets slide forward on their
    way out. The notch on the right for the front of the drive is in the closed model's tray already."""
    by = {o.name.split(".")[0]: o for o in obs}
    geo.cut(by["port_wall"], [slab(-223.95, -220, 160, 283, 9.6, 41)])
    return obs


def psu_shield(m, uv):
    """Dark perforated hood with four cut corners; the rear is open towards the mains inlet."""
    x0, x1, y0, y1, z0, z1, t = X(8), X(668), Y(500), Y(16), Z1 + 1.0, 57.0, 0.8
    mat = m["darksteel"]
    ob = slab(x0, x1, y0, y1, z0, z1, mat, "hood")
    geo.cut(ob, [slab(x0 + t, x1 - t, y0 + t, y1 + 9, 0, z1 - t)])
    geo.cut(ob, [board.disc(X(163 + 44.6 * i), Y(75 + 44.3 * j), 2.1, 50, 60, 8) for i in range(9) for j in range(8)])
    geo.cut(ob, [board.disc(X(x), Y(y), 7.4, 40, 60, 20) for x, y in ((50, 84), (660, 116), (38, 476), (640, 474))])
    for q in (
        (x0 - 3, x0 + 3, Y(365), y1 + 5, Z2 + 1.0),
        (x1 - 3, x1 + 3, Y(365), y1 + 5, Z2 + 1.0),
        (x0 - 3, x0 + 3, y0 + 3, Y(420), 34),
        (X(540), X(640), y0 - 3, y0 + 3, 40),
    ):
        geo.cut(ob, [slab(*q[:4], 0, q[4])])
    flange = slab(X(60), X(540), Y(545), y0 + 0.4, Z1 + 0.9, Z1 + 1.7, mat, "hood")
    side = slab(x1 - 0.4, X(712), Y(350), Y(20), Z2 + 0.9, Z2 + 1.7, mat, "hood")
    tabs = [
        slab(X(a), X(b), Y(588), Y(546), Z1 - 0.2 + 1.1, Z1 + 1.7, mat, "hood") for a, b in ((114, 186), (428, 500))
    ]
    out = [ob, flange, side, *tabs]
    for o in out:
        art = pl.layer(o.data, "art").data
        for f in o.data.polygons:
            for li in f.loop_indices:
                p = o.data.vertices[o.data.loops[li].vertex_index].co
                side_ = abs(f.normal.z) < 0.5
                art[li].uv = ((p.x - x0) / 175 + 0.02, (p.y - y0 + 14 + (p.z - z0 if side_ else 0)) / 175)
    k = bits.Kit(uv)
    k.at(X(700), Y(157), Z2 + 1.7).screw(2.6)
    k.at(X(-2), Y(300), Z2 + 0.9).screw(2.4)
    return [*out, k.make("bits_hoodscrews", m["bits"], 65)]


# --- drive ------------------------------------------------------------------------------------------


def drive(m, uv, rects, front):
    from machines.atarist_ports import ROOM, notch

    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    k = bits.Kit(uv, rects)
    body = slab(x0, x1 - 3, y0, y1, z0, z1 - 3.0, m["drivebody"], "drive")
    ry0, ry1, rz0, rz1 = ROOM  # the room behind the dust flap
    geo.cut(body, [slab(x1 - 51, x1 + 2, ry0, ry1, rz0, rz1, None, "k")], m["void"])
    top = geo.box(
        "drive", (x1 - x0 - 4, y1 - y0 + 0.6, 3.0), ((x0 + x1 - 4) / 2, (y0 + y1) / 2, z1 - 3.0), m["drivetop"], 0.6, 1
    )
    rib = geo.box("drive", (92, 30, 0.7), (x0 + 58, (y0 + y1) / 2 + 2, z1), m["drivetop"], 0.3, 1)
    for x, y in ((x0 + 12, y0 + 12), (x0 + 12, y1 - 14), (x1 - 34, y0 + 12), (x1 - 34, y1 - 14)):
        k.at(x, y, z1).box(12, 11, 0.12, "capgrey")
    k.at(x0 + 105, (y0 + y1) / 2 + 2, z1 + 0.7).box(1.6, 18, 0.15, "white")
    # grey front with the opening for the disk
    face = geo.prism(
        "bezelback",
        [(y0 - 1.6, z0 + 0.5), (y1 - 0.2, z0 + 0.5), (y1 - 0.2, z1 - 0.8), (y0 - 1.6, z1 - 0.8)],
        "x",
        x1 - 3,
        x1 + 0.6,
        m["rim"],
    )
    slot = geo.prism("k", case.soft(notch(1.2), (0.6,) * 12, 1), "x", x1 - 9, x1 + 9, None)
    geo.cut(face, [slot], m["void"])
    # rear: pin header for the ribbon and the power plug's shroud
    k.at(x0, 219, z0 + 4.4).box(2.4, 44, 5.4, "socket", x=-0.4, floor=True)
    k.at(x0, 256, z0 + 3.4).box(2.4, 11, 6.0, "header", x=-0.4, floor=True)
    for x, y in DRIVE_POSTS[:1] + DRIVE_POSTS[2:]:
        k.at(x, y, z0, 0, 180).tube([(1.6, 0), (1.6, 0.05)], "void", "z", 10)
    k.at((x0 + x1) / 2 - 8, (y0 + y1) / 2, z0, 0, 180).box(118, 84, 0.3, "darkgreen")
    k.tube([(26, 0.3), (26, 1.2), (25, 1.5)], "plate", "z", 28)
    k.tube([(7, 1.5), (7, 1.9)], "tin", "z", 16)
    return [body, top, rib, face, *front, k.make("bits_drive", m["bits"], 65)]


def drive_cover(m, uv, rects):
    """Plate C070543 over the plugs at the drive's rear."""
    x0, x1, y0, y1, z0, z1 = X(1035), X(1205), Y(550), Y(20), Z1 + 0.9, 49.0
    ob = geo.box("bits_cover", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["bits"], 0.8, 2)
    geo.cut(ob, [slab(x0 + 0.8, x1 + 5, y0 + 0.8, y1 - 0.8, 0, z1 - 0.8)])
    geo.cut(ob, [slab(x0 - 5, x1 + 5, Y(365), y1 + 5, 0, Z2 + 0.9)])
    geo.cut(ob, [geo.prism("k", geo.rrect(25, 13, 6, 4, X(1118), Y(76)), "z", 40, 60, None)])
    art = pl.layer(ob.data, "art").data
    plain = [
        (rects["cover"][0][0] + rects["cover"][0][2] * 3) / 4,
        rects["cover"][0][1] * 0.98 + rects["cover"][0][3] * 0.02,
    ]
    u0, v0, u1, v1 = rects["cover"][0]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            p = ob.data.vertices[ob.data.loops[li].vertex_index].co
            art[li].uv = (
                (u0 + (u1 - u0) * (p.x - x0) / (x1 - x0), v0 + (v1 - v0) * (p.y - y0) / (y1 - y0))
                if f.normal.z > 0.6 and p.z > z1 - 1
                else plain
            )
    foot = slab(X(1050), X(1195), Y(578), y0 + 0.6, z0, z0 + 0.8, m["zinc"], "coverfoot")
    k = bits.Kit(uv)
    k.at(X(1142), Y(565), z0 + 0.8).screw(2.4)
    return [ob, foot, k.make("bits_coverscrew", m["bits"], 65)]


# --- power supply -------------------------------------------------------------------------------------


def psu(m, uv, rects, sockets):
    """Mitsumi switching supply; its inlet and mains switch are the closed machine's own."""
    x0, y0, z = -188.0, 168.5, 23.6
    k = bits.Kit(uv, rects)
    k.at(x0 + 63.5, y0 + 42.5, z - 1.6).box(127, 85, 1.6, "pcbbrown", top="psu_top", floor=True)

    def at(u, v, rz=0):
        return k.at(x0 + u, y0 + v, z, rz)

    at(13, 62).box(25, 15, 21, "black", taper=0.4)
    at(11, 45).box(22, 13, 12, "socket")
    for i in range(4):
        at(4 + i * 4.6, 45).tube([(7.4, -1.6), (7.8, -0.8), (7.8, 0.8), (7.4, 1.6)], "copper", "x", 12)
    at(11, 45).box(24, 6, 17, "black", taper=0.3)
    at(25, 34).can(22, 27, "sleeve", "can_sleeve")
    for u, v, rz in ((8, 32, 20), (7, 18, 80), (39, 73, 40)):
        at(u, v, rz).tube([(2.4, -2.0), (4.6, -1.0), (4.6, 1.0), (2.4, 2.0)], "orange", "y", 12)
        at(u, v, rz).tube([(4.4, 1.0), (4.4, 1.2)], "orange", "z", 8)
        k.m = k.m @ Matrix.Translation((0, 0, 5))
        k.tube([(2.4, -2.0), (4.6, -1.0), (4.6, 1.0), (2.4, 2.0)], "orange", "y", 12)
    at(30, 12).box(15, 7, 11, "white", taper=0.3)
    for u, v0, v1 in ((43, 28, 94), (95, 16, 88)):  # aluminium heat sinks on edge
        at(u, (v0 + v1) / 2).box(2.0, v1 - v0, 27.0, "heatsink", floor=True)
        for v in (v0 + 14, v1 - 20):
            at(u + 3.2, v).box(4.4, 10, 15, "transistor", z=6, taper=0.2)
            at(u + 3.2, v).box(7.0, 6, 1.0, "heatsink", z=21.4)
    at(76, 36).box(25, 36, 20, "black", taper=0.3)
    at(76, 36).box(13, 40, 25, "white", taper=0.3)
    for u, v, d, h in ((104, 75, 14, 25), (83, 64, 13, 26), (112, 55, 11, 24), (103, 38, 14, 25), (118, 34, 11, 20)):
        at(u, v).can(d, h, "cap", "can_cap")
    at(121, 62, 90).axial(17, 3.0, 24, "capgrey")
    for u, v in ((54, 14), (59, 14), (64, 14), (54, 52), (60, 52), (54, 66), (110, 14)):
        at(u, v, 90).axial(7, 1.6, 13, strip="res_brr", n=6)
    for u, v in ((50, 38), (57, 36)):
        at(u, v).tube([(3.0, 0.5), (3.0, 7), (2.4, 7.8)], "capgrey", "z", 10)
    for u, v in ((4, 4), (123, 4), (4, 81), (122, 81)):
        at(u, v).screw(2.6)
    # rear: plate that carries inlet, switch and mains wiring
    plate = slab(-186, -70, 283.6, 284.5, 24.5, 46.0, m["zinc"], "psuplate")
    geo.cut(plate, [slab(-174, -142, 280, 290, 21, 44.5), slab(-109, -79, 280, 290, 28, 38)])
    feet = [slab(a, b, 252, 284.5, z - 1.6, z - 0.8, m["zinc"], "psuplate") for a, b in ((-186, -176), (-80, -70))]
    k.at(-158, 271.5, 22.2).box(27, 13, 21.4, "black", taper=0.3)
    k.at(-94, 273.0, 27.0).box(29, 18, 13, "black", taper=0.3, floor=True)
    for i, (a, b, col) in enumerate(
        (
            ((-164, 264, 40), (-168, 246, 40), "white"),
            ((-152, 264, 40), (-100, 263, 36), "white"),
            ((-158, 264, 42), (-150, 250, 30), "black"),
            ((-88, 263, 36), (-140, 252, 30), "black"),
            ((-158, 266, 44), (-128, 279, 46), "earth"),
        )
    ):
        a, b = Vector(a), Vector(b)
        c = (a + b) / 2 + Vector((0, -5, 6 + i))
        k.at().wire(board.geo_curve([a, c, b, b + Vector((0, 0, -4))], 5), 1.1, col, 6)
    # low-voltage lead to J10 of the main board
    jx, jy = X(lay.HEADERS["J10"][0]), Y(lay.HEADERS["J10"][1])
    k.at(jx, jy, 15.6).box(15, 5.4, 8.0, "header", taper=0.3, floor=True)
    for i, col in enumerate(("wirered", "wirered", "black", "black", "wireblue", "black")):
        a = (i - 2.5) * 2.2
        k.at().wire(
            board.geo_curve(
                [
                    Vector((jx + a, jy, 23)),
                    Vector((jx + a, jy + 2.6, 32)),
                    Vector((jx + a + 1, jy + 12, 40)),
                    Vector((jx + a * 0.7 + 1, jy + 21, 36)),
                    Vector((jx + a * 0.7, jy + 23, z)),
                ],
                4,
            ),
            0.8,
            col,
            5,
        )
    for i in range(12):  # joints underneath
        for j in range(7):
            k.at(x0 + 7 + i * 10.2 + (j % 3) * 1.7, y0 + 6 + j * 12 + (i % 4), z - 1.6, 0, 180).tube(
                [(0.9, 0), (0.3, 1.0)], "solder", "z", 5
            )
    return [plate, *feet, *sockets, k.make("bits_psu", m["bits"], 65)]
