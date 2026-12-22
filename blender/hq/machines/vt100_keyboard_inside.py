"""Insides of the VT100 keyboard: circuit board with its switches, speaker, cable plug and the ribs of the lower shell.

Keyboard frame of vt100_keys.py.  The board is parallel to the black panel: `on_slope` places what is built flat.
"""

import math

import bits
import geo
import pipeline as pl
from machines import vt100_boards as vb
from machines import vt100_keyboard_art as ka
from machines import vt100_keys as vk
from machines.vt100_case import materials

DEPTH = 22.0  # top of the board below the face of the panel
THICK = 1.6
FRAME = 13.0
SCREWS = ((-203.5, 0.0), (128.0, 16.6))  # on the slope: x, y from the top key row
SPK = (-35.7, 142.6)
J2 = (100.0, 38.8)


def flat(x, y):
    """Photo pixel -> (x, y) on the slope."""
    return ((x - 107) / 46 - vk.MID) * vk.U, (168 - y) / ka.K


def drop_to(x, y, z):
    """Point on the slope -> keyboard frame."""
    c, s = math.cos(math.radians(vk.TILT)), math.sin(math.radians(vk.TILT))
    return x, vk.ROW0 + y * c - z * s, vk.ztop(vk.ROW0) + y * s + z * c


def under(y):
    """Height of the board's lower face at depth y of the keyboard."""
    return vk.ztop(y) - (DEPTH + THICK) / math.cos(math.radians(vk.TILT))


def metals(a):
    return {
        **materials(a),
        "boards": pl.material("kboards", "#ffffff", 0.42, tex=f"{a}/vt100_keyboard_board.png"),
        "bits": pl.material("kbits", "#ffffff", 0.46, tex=f"{a}/vt100_keyboard_bits.png"),
    }


def kit(arts):
    return bits.Kit(arts["kin_uv"], arts["kin_rects"])


def frames(k):
    """Two black mouldings that hold the switches: floor, a lattice of ribs, one square post for each key."""
    z = -DEPTH
    for x0, y0, x1, y1 in ((22, 165, 822, 376), (22, 143, 246, 165), (590, 143, 822, 165), (862, 143, 1048, 376)):
        (ax, ay), (bx, by) = flat(x0, y0), flat(x1, y1)
        k.at((ax + bx) / 2, (ay + by) / 2, z).box(bx - ax, ay - by, 5.0, "socket")
    walls = [(22, 376, 822, 376), (22, 143, 22, 376), (822, 143, 822, 376), (22, 143, 246, 143), (246, 165, 590, 165), (246, 143, 246, 165),
             (590, 143, 590, 165), (590, 143, 822, 143), (862, 143, 1048, 143), (862, 376, 1048, 376), (862, 143, 862, 376),
             (1048, 143, 1048, 376)]  # fmt: skip
    for y in (190, 236, 282, 328):
        walls += [(22, y, 822, y), (862, y, 1048, y)]
    for x0, y0, x1, y1 in walls:
        (ax, ay), (bx, by) = flat(x0, y0), flat(x1, y1)
        k.at((ax + bx) / 2, (ay + by) / 2, z).box(abs(bx - ax) + 1.3, abs(ay - by) + 1.3, FRAME, "socket")
    for x, y in ka.STEMS:
        cx, cy = flat(x, y)
        k.at(cx, cy, z)
        if y != 397:
            for s in (-1, 1):
                k.box(1.1, 18, FRAME - 1.5, "socket", x=s * 8.2)
        k.box(14.4, 14.4, FRAME - 0.5, "socket", taper=0.5)
        k.box(10.8, 10.8, 5.6, "chip", z=FRAME - 0.5, taper=0.5)
        k.box(7.4, 7.4, 0.05, "black", z=FRAME + 5.1)
        for s in (-1, 1):
            k.box(1.2, 3.6, 0.08, "gold", x=s * 1.3, z=FRAME + 5.15)
    for x, y in ((40, 168), (40, 351), (811, 168), (811, 351)):
        k.at(*flat(x, y), z).tube(
            [(4.6, 0), (4.6, FRAME + 0.3), (2.4, FRAME + 0.3), (2.4, FRAME - 3)], "socket", "z", 14
        )


def space(k):
    """Brackets and the bent wire that keeps the space bar level."""
    z = -DEPTH
    for x in (250, 575):
        cx, cy = flat(x, 392)
        k.at(cx, cy, z).box(17, 17, 6, "socket", taper=0.6)
        k.box(5, 8, FRAME - 1, "socket", y=5)
    p = [
        (276, 407),
        (238, 405),
        (232, 392),
        (238, 378),
        (250, 376),
        (575, 376),
        (584, 378),
        (590, 392),
        (588, 405),
        (558, 407),
    ]
    k.at().wire([(*flat(x, y), z + FRAME - (4 if y > 400 else 1)) for x, y in p], 0.8, "crystal", 6)


def loaded_board(m, arts):
    ob = vb.board(m, arts["kin_board"], "keys", ka.W, ka.H)
    x0, y0 = flat(ka.X0, ka.Y0)
    geo.move(ob, (x0, y0, -DEPTH))
    for y, s in ((ka.Y0, 1), (ka.Y1, -1)):  # locating notches
        cx, cy = flat(953, y)
        geo.cut(ob, [geo.box("s", (5.6, 8.4, 9), (cx, cy, -DEPTH - 5), None, 0)])
    k = kit(arts)
    z = -DEPTH
    for x, y, pins in ka.CHIPS:
        k.at(*flat(x, y), z, -90).dip(pins, 15.24 if pins == 40 else 7.62)
    for x, y, col in ka.RES:
        k.at(*flat(x, y), z, 90).axial(6.4, 1.2, 10, col, n=8)
        for j, d in enumerate((-1.9, -0.8, 0.3, 2.0)):
            vb.ring(k, 1.26, d, 1.55, "gold" if j == 3 else ("wbrown", "wred", "worange")[(j + round(x)) % 3])
    k.at(*flat(651, 82), z, 90).axial(17, 3.7, 26, "captop", n=14)
    k.at(*flat(681, 70), z, 90).axial(13, 2.2, 20, "capgrey", n=10)
    for x, y, col, d in (
        (557, 63, "redbrown", 9),
        (621, 95, "redbrown", 8),
        (621, 110, "redbrown", 8),
        (772, 117, "wred", 9),
    ):
        n = len(k.v)
        vb.drop(k, *flat(x, y), col, d)
        for v in k.v[n:]:  # `drop` stands on z = 0
            v.z += z
    cx, cy = flat(694, 124)  # regulator lying on the board
    k.at(cx, cy, z).box(9, 10, 4.4, "transistor", z=0.6, taper=0.3)
    k.box(6.5, 10.2, 1.2, "tin", x=-7.4, z=0.6)
    for i in (-1, 0, 1):
        k.wire([(4.4, i * 2.5, 2.2), (9, i * 2.5, 2.2), (10.5, i * 2.5, -0.2)], 0.4)
    k.at(cx - 8, cy, z + 1.8).tube([(3, 0), (3, 1.4), (2, 2.2)], "captop", "z", 12)
    for x0, x1, y in ka.LINKS:
        (ax, ay), (bx, _) = flat(x0, y), flat(x1, y)
        k.at().wire(
            [(ax, ay, z - 0.2), (ax + 0.8, ay, z + 0.9), (bx - 0.8, ay, z + 0.9), (bx, ay, z - 0.2)], 0.35, "tin"
        )
    for x in ka.LEDS:
        cx, cy = flat(x, 157)
        k.at(cx, cy, z).box(9.5, 8, FRAME - 1, "socket", taper=0.3)
        k.tube([(2.5, FRAME - 1), (2.5, 15.6), (1.8, 17.2), (0.7, 17.9)], "wred", "z", 12)
    k.at(*flat(538, 157), z).box(9.5, 8, FRAME - 1, "socket", taper=0.3)
    k.at(J2[0], J2[1], z).box(14.6, 4, 7.5, "nylon", y=-5, taper=0.2)
    k.box(14.6, 13, 1.4, "nylon", y=2)
    for i in range(5):
        k.box(0.7, 12, 0.7, "gold", x=(i - 2) * 2.54, y=2.6, z=3.6)
    frames(k)
    space(k)
    return [ob, k.make("bits_keyboard", m["bits"])]


def cable_plug(m, arts):
    k = kit(arts)
    k.at(J2[0], J2[1] + 4.4, -DEPTH).box(13.4, 11, 5.6, "redbrown", z=1.5, taper=0.2)
    for i in range(5):
        k.box(1.4, 5, 0.05, "gold", x=(i - 2) * 2.54, y=0.6, z=7.1)
    return [k.make("bits_plug", m["bits"])]


def speaker(m, arts):
    """Lies on its face over the slots of the floor, magnet up."""
    k = kit(arts)
    k.at(*SPK, 15.4)
    k.tube([(20, 0.2), (28.5, 0), (28.5, 1.6), (25.5, 1.8), (19, 6.6), (16, 7.0)], "steelgold", "z", 32)
    for i in range(8):  # openings of the basket
        a = math.radians(i * 45 + 22)
        k.at(SPK[0] + 22.4 * math.cos(a), SPK[1] + 22.4 * math.sin(a), 15.4 + 4.35, math.degrees(a), 36.5).tube(
            [(3.4, 0), (3.4, 0.12)], "black", "z", 10
        )
    k.at(*SPK, 15.4).tube([(15.5, 7), (15.5, 15), (14.6, 16)], "steelgold", "z", 28)
    k.at(SPK[0], SPK[1] - 20, 21).box(20, 6, 1.2, "phenol")
    for s in (-1, 1):
        k.box(3, 7, 0.6, "tin", x=s * 7, y=-3, z=1.2)
    return [k.make("bits_speaker", m["bits"])]


TABS = [(SPK[0] + s * 7, SPK[1] - 25, 22.4) for s in (-1, 1)]


def speaker_plugs(m, arts):
    k = kit(arts)
    for x, y, z in TABS:
        k.at(x, y, z - 0.9).box(5, 9, 3, "faston", taper=0.5)
    return [k.make("bits_leads", m["bits"])]


def screws(m, arts):
    k = kit(arts)
    for x, y in SCREWS:
        px, py, pz = drop_to(x, y, -DEPTH)
        k.at(px, py, 0).tube([(4.2, 27), (4.2, 30.6), (1.75, 30.6), (1.75, pz + 9), (1.2, pz + 10)], "captop", "z", 14)
        k.box(6.4, 1.0, 0.1, "black", z=26.88, floor=True)
    return [k.make("bits_screws", m["bits"])]


def shell_inside(m, arts):
    """Ribs, posts and clips of the lower shell."""
    c = m["case"]
    out = []

    def rib(x, prof, t=1.8):
        out.append(geo.prism("rib", prof, "x", x - t / 2, x + t / 2, c))

    for i in range(9):  # gussets along the rear carry the board
        x = -203 + i * 50.3
        rear = [
            (187 + 13.8 * math.cos(math.radians(t)), 28.6 - 13.8 * math.sin(math.radians(t)))
            for t in (80, 60, 40, 20, 0)
        ]
        rib(x, [(168, 14.8), *rear, (188, under(188) - 0.2), (183, under(183) - 0.2)])
        out.append(geo.box("rib", (13, 1.8, 14), (x, 192, 16.6), c, 0))
        front = [(18.4 - 16.2 * math.cos(math.radians(t)), 31 - 16.2 * math.sin(math.radians(t))) for t in (30, 50, 70)]
        rib(-200 + i * 50, [(24, 14.8), (24, under(24) - 0.3), (14, under(14) - 0.3), *front])
    notch = flat(953, 35)[0]
    out.append(
        geo.box("post", (5, 5, under(181) + 6 - 14.6), (notch, drop_to(0, flat(0, 33)[1], 0)[1] + 4.6, 14.6), c, 0.3, 1)
    )
    for x, w, side in ((-203.5, 25, -1), (121, 34, 1)):  # screw posts, over the wells of the underside
        cx = x + side * w * 0.225
        ya, yb = 79, 157
        prof = [
            (ya, 36),
            (yb, 36),
            (yb, under(yb) - 0.3),
            (112, under(112) - 0.3),
            (112, under(112) - 3),
            (ya, under(ya) - 3),
        ]
        body = geo.prism("post", prof, "x", cx - w * 0.275, cx + w * 0.275, c)
        sx, sy = next(s for s in SCREWS if (s[0] > 0) == (side > 0))
        geo.cut(body, [geo.cylinder("s", 2.4, 20, 90, "z", None, (sx, drop_to(sx, sy, -DEPTH)[1]), 14)], c)
        out.append(body)
    for s in (-1, 1):  # clips over the speaker's rim
        out.append(geo.box("clip", (2, 9, 5.4), (SPK[0] + s * 30.2, SPK[1], 14.6), c, 0))
        out.append(geo.box("clip", (5.2, 9, 1.6), (SPK[0] + s * 28.6, SPK[1], 18.4), c, 0))
    out.append(geo.box("clip", (18, 2, 5), (SPK[0], SPK[1] + 30, 14.6), c, 0))
    for y in (177, 193):  # clamp for the cable
        out.append(geo.box("clamp", (14, 2.2, 21), (217, y, 14.6), c, 0))
    return out


def lid_inside(m):
    """Bosses that take the two screws."""
    out = []
    for (x, y), deep in zip(SCREWS, (DEPTH - FRAME - 0.8, DEPTH - 0.3), strict=True):
        ob = geo.cylinder("boss", 4.4, -deep, -2.2, "z", m["panel"], (x, y), 18)
        out.append(vk.lay(ob))
    return out
