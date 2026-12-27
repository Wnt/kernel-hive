"""The Atari 1040STF opened: seven screws, the top case, the keyboard, the drive, then the shielded electronics as one piece, which
comes apart into power supply, two shields and main board. Case, keys, sockets and the drive's front are the closed machine's own
objects (`openable.closed`). Places: atarist_layout.py; board: atarist_board.py; drive and power supply: atarist_units.py; pictures: atarist_inart.py; sources:
atarist.sources.md, "Inside". Coordinates as in atarist_case.py until everything is moved to its place on the desk.

ESTIMATE: all heights inside the case, the posts, the drive's underside, the underside of the power supply."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import atarist_board as board
from machines import atarist_case as case
from machines import atarist_inart as pictures
from machines import atarist_layout as lay
from machines import place
from machines.atarist_units import bored, drive, drive_cover, psu, psu_shield, slab, tray_sides

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

X, Y = lay.X, lay.Y
Z1, Z2, Z3 = lay.SHIELD_Z
LID_SCREWS = (
    (157, 283),
    (49.5, 273),
    (-56, 254.5),
    (-188, 261),
)  # as the holes underneath; the posts stand where the board has its holes
FRONT_SCREWS = ((228, 28), (45.5, 17.5), (-228, 28))
DRIVE_SCREWS = ((127.5, 271), (199, 178), (128, 178))
LID_FOOT = 12.2  # the lid's posts stand on the board: ESTIMATE
LID_POSTS = [(X(x), Y(y)) for x, y, *_ in lay.HOLES[:4]]


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names, where=None):
    """Remove the objects with these names (and, if given, for which where(centre) holds) from the list and return them."""

    def hit(o):
        if stem(o) not in names:
            return False
        if not where:
            return True
        n = len(o.data.vertices)
        return where(sum((v.co for v in o.data.vertices), Vector()) / n)

    out = [o for o in obs if hit(o)]
    obs[:] = [o for o in obs if o not in out]
    return out


def drop(obs):
    for o in obs:
        bpy.data.objects.remove(o)


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "base", "void", "rim", "prints") if n in bpy.data.materials}
    sheet = {n: pl.material(n, "#ffffff", r, tex=f"{a}/{f}.png") for n, r, f in (
        ("board", 0.42, "atarist_board"), ("under", 0.4, "atarist_under"), ("keyback", 0.4, "atarist_keyback"), ("bits", 0.46, "atarist_inside"))}  # fmt: skip
    return keep | sheet | {
        "darksteel": pl.material("darksteel", "#ffffff", 0.55, 0.25, tex=f"{a}/atarist_psushield.png"),
        "zinc": pl.material("zinc", "#aab5bb", 0.4, 0.55), "tin": pl.material("tin", "#8c8b84", 0.42, 0.75),
        "frame": pl.material("frame", "#cfccbf", 0.55, grain=a, normal=0.12), "drivetop": pl.material("drivetop", "#3b3a39", 0.5, 0.35), "drivebody": pl.material("drivebody", "#a7a9a8", 0.42, 0.7),
    }  # fmt: skip


def tool(x0, x1, y0, y1):
    """Upright cutter through a sheet; PX and PY of the board's photo."""
    return slab(X(x0), X(x1), Y(y1), Y(y0), -5, 90)


# --- case ---------------------------------------------------------------------------------------


def post(mat, x, y, z0, z1, r, rib=0.0, hole=None):
    out = [geo.cylinder("post", r, z0, z1, "z", mat, (x, y), 14)]
    if rib:
        out += [
            slab(x - rib, x + rib, y - 0.6, y + 0.6, z0, z1 - 3, mat, "rib"),
            slab(x - 0.6, x + 0.6, y - rib, y + rib, z0, z1 - 3, mat, "rib"),
        ]
    if hole:
        z, dark, q = hole
        out.append(geo.cylinder("hole", q, z - 0.03, z + 0.03, "z", dark, (x, y), 10))
    return out


def base_posts(m):
    """Low bosses under the lower shield: the board has only screw holes, and the drive's pillars stand on the board (W, F)."""
    out = [bored(m["base"], x, y, 5.4, 7.4, 4.6, 6.9) for x, y in LID_SCREWS]
    out += [bored(m["base"], x, y, 5.4, 7.4, 5.0, 6.9) for x, y in DRIVE_SCREWS]
    out += [
        bored(m["base"], x, y, 14.0 if y < 20 else 10.4, 17.6, 3.6, 15.0) for x, y in FRONT_SCREWS
    ]  # from the sloping floor up
    for x, y in ((X(98), Y(490)), (X(637), Y(490)), (X(108), Y(787)), (X(1352), Y(1019))):  # carry the lower shield
        out += post(m["base"], x, y, 5.4, 7.4, 3.0)
    return out


def lid_inside(m, obs):
    """The real strip lets the keyboard's frame reach under it: its hidden front wall ends higher; and the screw posts."""
    wall = next(o for o in obs if stem(o) == "strip")
    geo.cut(wall, [slab(-231, 231, 110, 122.5, 30, 54.9)], wall.data.materials[0])
    geo.cut(wall, [slab(-234.4, 234.4, 150, 162, 10, 60)])  # as the cheeks below
    rear = next(o for o in obs if stem(o) == "block")
    geo.cut(rear, [slab(-234.4, 234.4, 286, 290.9, 10, 48.9)])  # inside the rear corners; the lip that shows stays
    for o in take(obs, "web", where=lambda c: 110 < c.y < 125 and abs(c.x) < 50):
        geo.move(o, (0, 0, 4.4))
        obs.append(o)
    for o in take(
        obs, "web", where=lambda c: abs(c.x) > 200
    ):  # hidden cheeks: thinner, or they rub on the tray when the lid tilts
        geo.cut(o, [slab(-234.4, 234.4, 150, 170, 10, 70)])
        obs.append(o)
    new = []
    for x, y in LID_POSTS:
        new += post(m["case"], x, y, LID_FOOT, 66.6, 2.6, 0, (LID_FOOT, m["void"], 1.2))
    for x, y in FRONT_SCREWS:
        s = (y + 5 * case.SIN) / case.COS
        new += post(
            m["case"], x, y, 17.7, case.deck(0, s, -2.6).z, 3.2 if x == 45.5 else 3.0, 0, (17.7, m["void"], 1.2)
        )
    return [*obs, *new]


def screws(m, uv, places, length, r, name):
    """Self-tapping screws, heads down: (x, y, height of the head)."""
    k = bits.Kit(uv)
    for x, y, z in places:
        k.at(x, y, z).tube(
            [
                (r * 0.7, 0),
                (r, 0.5),
                (r, 1.6),
                (1.4, 1.7),
                *((1.4 if i % 2 else 1.05, 2.0 + i * (length - 4.0) / 12) for i in range(1, 13)),
                (0.2, length),
            ],
            "screwdark",
            "z",
            10,
        )
        k.at(x, y, z, 0, 180)
        for w, d in ((r * 1.3, 0.55), (0.55, r * 1.3)):
            k.box(w, d, 0.02, "void")
    return k.make(name, m["bits"], 65)


# --- keyboard -------------------------------------------------------------------------------------

S0, S1, HWK = 5.0, 149.0, 222.0


def frame_outline(d=0.0):
    """Outline (x, s) with the round notch for the middle screw and the small ones at the corners."""
    n = [
        (45.5 + (8.0 + d) * math.cos(math.radians(a)), 13.5 + (8.0 + d) * math.sin(math.radians(a)))
        for a in range(180, -1, -20)
    ]
    h = HWK - d
    return [
        (-h + 7, S0 + d),
        (37.5 - d, S0 + d),
        *n,
        (53.5 + d, S0 + d),
        (h - 7, S0 + d),
        (h - 7, S0 + 9 + d),
        (h, S0 + 9 + d),
        (h, S1 - d),
        (-h, S1 - d),
        (-h, S0 + 9 + d),
        (-h + 7, S0 + 9 + d),
    ]


def dloop(pts, n):
    return [case.deck(x, s, n) for x, s in pts]


def dbox(name, x0, x1, s0, s1, n0, n1, mat):
    q = [(x0, s0), (x1, s0), (x1, s1), (x0, s1)]
    return geo.loft(name, [dloop(q, n0), dloop(q, n1)], mat)


def under_deck(k, x, s, turn=0):
    """Set the kit on the back of the keyboard's board: local x towards the machine's left, y to the rear, z away from the keys."""
    o = case.deck(x, s, -12.6)
    ax, ay, az = Vector((-1, 0, 0)), case.deck(0, 1, 0) - case.deck(0, 0, 0), case.deck(0, 0, 0) - case.deck(0, 0, 1)
    k.m = Matrix(
        ((ax.x, ay.x, az.x, o.x), (ax.y, ay.y, az.y, o.y), (ax.z, ay.z, az.z, o.z), (0, 0, 0, 1))
    ) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    return k


def keyboard(m, uv, rects):
    """Light plastic frame, the board on its back, the bracket with the two sockets, and the lead to the main board."""
    out = [
        geo.loft(
            "kframe",
            [dloop(frame_outline(0.3), -6.5), dloop(frame_outline(0.3), -4.95), dloop(frame_outline(0.6), -4.75)],
            m["frame"],
        )
    ]
    rim, inner = frame_outline(), frame_outline(1.6)
    wall = geo.loft(
        "kframe",
        [dloop(rim, -13.2), dloop(rim, -5.0), dloop(inner, -5.0), dloop(inner, -13.2)],
        m["frame"],
        closed=True,
    )
    out.append(wall)
    ob = geo.loft("bits_keyboard", [dloop(frame_outline(1.8), -12.6), dloop(frame_outline(1.8), -11.2)], m["keyback"])
    ob.data.materials.append(m["bits"])
    art = pl.layer(ob.data, "art").data
    down = case.deck(0, 0, 0) - case.deck(0, 0, 1)
    for f in ob.data.polygons:
        f.use_smooth = False
        back = f.normal.dot(down) > 0.5
        f.material_index = 0 if back else 1
        for li in f.loop_indices:
            p = ob.data.vertices[ob.data.loops[li].vertex_index].co
            s = p.y * case.COS + (p.z - case.SEAM[0]) * case.SIN
            art[li].uv = ((HWK - p.x) / 444, 1 - (S1 - s) / 146) if back else uv["pcbedge"]
    out.append(ob)
    k = bits.Kit(uv, rects)
    label = [case.deck(x, s, -4.7) for x, s in ((60, 24), (96, 24), (96, 39), (60, 39))]
    k.at().quad(label, "frame_label")
    u = lambda v: HWK - v  # noqa: E731  from the picture's frame to x
    under_deck(k, u(114), S1 - 24, 90).dip(40, 15.24, "ic_hd6301")
    under_deck(k, u(72), S1 - 21, 90).dip(16, 7.62)
    under_deck(k, u(150), S1 - 18, 12).box(4.6, 11.0, 3.6, "crystal", taper=0.3)
    for i in range(8):
        under_deck(k, u(86.5 + i * 2.5), S1 - 44.5, 90).axial(3.8, 0.9, 11, "diode", n=6)
    for i in range(8):
        under_deck(k, u(107.5 + i * 2.6), S1 - 44.5, 90).axial(
            5.8, 1.1, 12, strip="res_bko" if "res_bko" in rects else "res_brr", n=6
        )
    for i in range(6):
        for v in (24, 48):
            under_deck(k, u(v + i * 2.9), S1 - 29, 90).axial(4.6, 1.2, 8, "copper", n=6)
    under_deck(k, u(100), S1 - 74).box(42.0, 25.0, 0.5, "plate", z=0.9)
    under_deck(k, u(100), S1 - 74).tube([(2.4, 1.4), (2.4, 2.2), (1.4, 2.9)], "screwdark", "z", 10)
    for v, w in (
        (14, 88),
        (18, 126),
        (40, 132),
        (90, 134),
        (150, 130),
        (150, 45),
        (215, 132),
        (215, 60),
        (290, 132),
        (290, 40),
        (360, 130),
        (360, 60),
        (428, 128),
        (428, 20),
        (12, 40),
        (250, 14),
    ):
        under_deck(k, u(v), S1 - w).tube([(2.3, 0), (2.3, 0.7), (1.3, 1.4)], "screwdark", "z", 10)
    # lead of eight wires with its plug, hanging through the opening of the shield down to J9
    px_, py_ = X(lay.HEADERS["J9"][0]), Y(lay.HEADERS["J9"][1])
    k.at(px_, py_, 14.8).box(6.0, 20.6, 9.0, "socket", taper=0.3, floor=True)
    for i in range(8):
        y = py_ + (i - 3.5) * 2.54
        way = [
            (px_, y, 23.0),
            (px_ - 0.5, y, 29.0),
            (px_ - 3 - i * 0.6, y - 1, 36.0),
            (px_ - 8 - i * 0.9, y - 6, 43.0),
            (px_ - 9 - i * 1.6, 127.0, case.deck(0, 125, -12.6).z - 0.5),
        ]
        k.at().wire(board.geo_curve([Vector(p) for p in way], 3), 0.65, "yellow" if i in (2, 5) else "black", 5)
    out.append(k.make("bits_keyparts", m["bits"], 65))
    # bracket and the bodies of the two sockets
    top = case.deck(0, 113.5, -12.6).z
    out += [
        slab(143.0, 213.0, 112.2, 113.0, 15.2, top + 0.8, m["zinc"], "bracket"),
        slab(143.0, 213.0, 113.0, 120.5, 15.2, 16.0, m["zinc"], "bracket"),
    ]
    k = bits.Kit(uv, rects)
    for x in case.SOCKETS:
        k.at(x, 116.6, 16.1).box(31.0, 6.6, 12.6, "socket", taper=0.3)
        for i in range(9):
            z = case.deck(0, 118, -12.6).z
            k.at().wire(
                [
                    (x + (i - 4) * 1.4, 119.6, 22.0),
                    (x + (i - 4) * 1.4, 121.0 + (i % 2) * 2, 26.0),
                    (x + (i - 4) * 1.4, 121.0 + (i % 2) * 2, z),
                ],
                0.35,
            )
        for s in (-1, 1):
            k.at(x + s * 12.6, 112.1, 22.0, 0, 0, 90).tube([(2.4, 0), (2.4, 0.8), (1.2, 1.2)], "screwdark", "z", 8)
    out.append(k.make("bits_sockets", m["bits"], 65))
    return out


# --- shields --------------------------------------------------------------------------------------


def sheet(name, pts, z0, z1, mat, cuts=()):
    ob = geo.prism(name, [(X(x), Y(y)) for x, y in pts], "z", z0, z1, mat)
    for c in cuts:
        geo.cut(ob, [c])
    return ob


def upper_shield(m):
    """Zinc-plated lid of the electronics: low over the memory, raised over the sockets at the rear, open for power supply and drive."""
    z, st, t = m["zinc"], lay.STEP_Y, 0.8
    psu, drv = lay.PSU_OPEN, lay.DRIVE_OPEN
    x, y, w, h = lay.OVAL
    main = [(-16, st), (1800, st), (1800, 700), (1478, 700), (1478, 900), (-16, 900)]
    cuts = [tool(psu[0], psu[1], 300, psu[3]), tool(drv[0], drv[1], 300, drv[3]), tool(1735, 1795, 562, 672), geo.prism("k", geo.rrect(w / lay.KX, h / lay.KY, w / lay.KX / 2.01, 4, X(x), Y(y)), "z", 0, 90, None),
            tool(108, 192, 556, 588), tool(422, 506, 556, 588), tool(265, 350, 548, 570)]  # fmt: skip
    out = [sheet("upper", main, Z1, Z1 + t, z, cuts)]
    rear = sheet(
        "upper",
        [(-16, 6), (1800, 6), (1800, st), (-16, st)],
        Z2,
        Z2 + t,
        z,
        [
            tool(psu[0], psu[1], -40, 400),
            tool(drv[0], drv[1], drv[2], 400),
            tool(1512, 1558, -10, 66),
            tool(1062, 1104, 60, 104),
            tool(-40, 8, 20, 240),
        ],
    )
    slots = [tool(a - 20, a + 20, 156, 244) for a, _ in lay.SLOTS3]
    geo.cut(rear, slots)
    out.append(rear)
    for a, b in ((-16, psu[0]), (psu[1], drv[0])):  # the step
        out.append(slab(X(a), X(b), Y(st) - 0.4, Y(st) + 0.4, Z1, Z2 + t, z, "upper"))
    for a, b in lay.SLOTS3:  # spring tongues that press on the sheet beneath
        f = slab(X(a - 11), X(a + 11), Y(242), Y(168), Z2 + 0.1, Z2 + 0.6, z, "tongue")
        out.append(geo.move(f, rot=(4, 0, 0), about=(X(a), Y(242), Z2)))
    y0, y1 = Y(1056), Y(900)
    slope = geo.prism(
        "upper",
        [(y0, Z3), (y0 + 10, Z3), (y1, Z1), (y1, Z1 + t), (y0 + 10, Z3 + t), (y0, Z3 + t)],
        "x",
        X(-16),
        X(1478),
        z,
    )
    geo.cut(slope, [tool(a - 20, a + 20, 820, 940) for a, _ in lay.SLOTS2])
    geo.cut(
        slope,
        [
            geo.prism(
                "k",
                [
                    (X(a), Y(b))
                    for a, b in ((1192, 1003), (1222, 1003), (1262, 965), (1262, 955), (1218, 955), (1192, 978))
                ],
                "z",
                0,
                60,
                None,
            )
        ],
    )
    geo.cut(out[0], [tool(a - 20, a + 20, 818, 940) for a, _ in lay.SLOTS2])
    out.append(slope)
    for a, _ in lay.SLOTS2:
        out.append(slab(X(a - 11), X(a + 11), Y(938), Y(834), Z1 - 0.9, Z1 - 0.4, z, "tongue"))
    # turned-down edges
    out += [slab(X(-16), X(-16) + t, Y(900), Y(505), 13.5, Z1 + t, z, "skirt"), slab(X(1478) - t, X(1478), Y(900), Y(700), 13.5, Z1 + t, z, "skirt"), slab(X(1478), X(1800), Y(700), Y(700) + t, 16.5, Z1 + t, z, "skirt"),
            slab(X(-16), X(740), y0, y0 + t, 13.5, Z3 + t, z, "skirt"), slab(X(765), X(1478), y0, y0 + t, 13.5, Z3 + t, z, "skirt"), slab(X(1800) - t, X(1800), Y(700), Y(520), 13.5, Z1 + t, z, "skirt"),
            slab(X(drv[0]), X(1800), Y(66) - t, Y(66), Z2 - 9, Z2 + t, z, "skirt")]  # fmt: skip
    for a in (X(-16), X(1478) - t):
        out.append(
            geo.prism(
                "skirt", [(y0, 13.5), (y1, 13.5), (y1, Z1 + 0.4), (y0 + 10, Z3 + 0.4), (y0, Z3 + 0.4)], "x", a, a + t, z
            )
        )
    return out


def lower_shield(m, cheeks):
    """Flat tray of zinc-plated sheet under the board, its lugs reach through the upper one."""
    z = m["zinc"]
    pts = [(-20, 1064), (-20, 505), (-12, 505), (-12, 2), (1802, 2), (1802, 744), (1480, 744), (1480, 1064)]
    ob = sheet("lower", pts, 7.6, 8.4, z)
    geo.cut(ob, [board.disc(X(x), Y(y), 5.2, 0, 30, 14) for x, y, *_ in lay.HOLES[:8]])
    geo.cut(
        ob,
        [
            geo.prism("k", geo.rrect(9, 5, 2.4, 3, X(x), Y(y)), "z", 0, 30, None)
            for x, y in ((180, 1040), (640, 1000), (1300, 1040), (900, 640), (200, 640), (1620, 700))
        ],
    )
    out = [ob]
    walls = [
        (-20, 1480, 1060, 1064, 13.3),
        (-20, -16, 505, 1064, 13.3),
        (1476, 1480, 744, 1064, 13.3),
        (1480, 1802, 740, 744, 13.3),
        (1798, 1802, 2, 744, 24.0),
    ]
    out += [slab(X(a), X(b), Y(d), Y(c), 7.6, h, z, "lower") for a, b, c, d, h in walls]
    # rear wall between the sockets
    out += [
        slab(a, b, 288.2, 288.9, 7.6, h, z, "lower")
        for a, b, h in (
            (-213, 221, 12.0),
            (-187, -109, 17.5),
            (-78, -65, 34),
            (-41, 19, 34),
            (42.5, 47.5, 34),
            (97, 99, 34),
        )
    ]
    for x, y, zt, along in (
        (330, 1062, Z3 + 3.4, 1),
        (1120, 1062, Z3 + 3.4, 1),
        (-18, 640, Z1 + 3.4, 0),
        (-18, 860, Z1 + 3.4, 0),
        (1479, 980, 25.6, 0),
        (1650, 742, 14.4, 1),
    ):  # lugs, each twisted a little to lock
        w = (4.0, 0.7) if along else (0.7, 4.0)
        out.append(geo.box("lug", (*w, zt - 9 - 3), (X(x), Y(y), 9), z, 0))
        tip = geo.box("lug", (*w, 3.0), (X(x), Y(y), zt - 3), z, 0)
        out.append(geo.move(tip, rot=(0, 0, 28), about=(X(x), Y(y), 0)) if zt > 20 else tip)
    return [*out, *cheeks]


# --- the whole -------------------------------------------------------------------------------------------


def open_kit(a, arts):
    from machines import atarist as machine

    c = op.closed(machine.build(a, arts), "computer", "keys")
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    home, away = machine.AT_PC, tuple(-q for q in machine.AT_PC)
    pc, keys, lid = (place(c[n], away) for n in ("computer", "keys", "panel_top"))

    drop(take(pc, "bay_top", "bay_back", "galv", "p_cross"))  # stand-ins of the closed model, made anew here
    mains = take(pc, "iec", "rocker", "dot") + take(pc, "pin", where=lambda p: p.y > 250)
    ports = take(pc, "db9", "db9s") + take(pc, "pin", where=lambda p: p.y < 130)
    sockets = take(
        pc,
        "flange",
        "shell",
        "nut",
        "nh",
        "h",
        "din",
        "p_db25m",
        "p_db25f",
        "p_db19f",
        "p_din14",
        "p_din13",
        "p_din5",
        "reset",
        "edge",
        "p_edge",
    )
    sockets += take(
        pc, "shield", where=lambda p: 195 < p.y < 210
    )  # plate under the cartridge connector, above the board
    cheeks = take(pc, "shield")
    for v in (v for o in cheeks for v in o.data.vertices if v.co.x > -208):
        v.co.x = -210.9  # their hidden ends would reach into the board
    front = take(pc, "bezel", "shutter", "eject", "dustflap", "driveworks")
    marks = take(pc, "d_i_floppy", where=lambda p: p.x > 200)  # the disk sign sits on the lid's side
    print(
        "[hq] base keeps",
        sorted({stem(o) for o in pc}),
        "lid",
        sorted({stem(o) for o in lid}),
        "keys",
        sorted({stem(o) for o in keys}),
        flush=True,
    )
    for o in keys:
        if stem(o) == "keyplate":
            o.data.materials[0] = m["frame"]
    caps = take(keys, "caps")
    ic = board.chips(m, uv, rects)
    tin, can = board.shifter_box(m)
    group = {
        "base": [*tray_sides(pc), *base_posts(m)], "panel_top": [*lid_inside(m, lid), *marks],
        "screws_case": [screws(m, uv, [*((x, y, 6.5) for x, y in LID_SCREWS), *((x, y, 14.0) for x, y in FRONT_SCREWS)], 15.0, 2.7, "bits_casescrews")],
        "keyboard": [*keyboard(m, uv, rects), *keys, *ports], "keycaps": caps, "psu_shield": psu_shield(m, uv), "drive_cover": drive_cover(m, uv, rects),
        "drive": drive(m, uv, rects, front), "screws_drive": [screws(m, uv, [(x, y, 6.5) for x, y in DRIVE_SCREWS], 22.0, 2.5, "bits_drivescrews")],
        "shield_bottom": lower_shield(m, cheeks), "shield_top": upper_shield(m), "psu": psu(m, uv, rects, mains),
        "mainboard": [board.slab(m, uv), *tin, board.fixed(m, uv, rects), *sockets], "shifter_can": can, **ic,
    }  # fmt: skip
    for obs in group.values():
        swatch(obs, arts["swatch"], m["prints"])
        place(obs, home)
    return {
        "parts": parts(group),
        "steps": lay.STEPS,
        "replaces": ["computer", "keys"],
        "at": (0, 0, 0),
        "motions": [op.move(1, (0, 0, lay.LIFT), (0, 0.45))],
    }


def parts(g):
    P, go = op.Part, op.move
    big, mid, small = (1024, 1024), (1024, 512), (512, 512)
    # The top case comes free on the left first (F): it turns about its lower right edge until the keys are clear, then slides to the
    # right off the drive's front, which sits 2 mm in the slot (its button 4 mm), and only then goes up.
    edge = (238, -330 + 230, 20)
    lift = [
        op.hinge(2, edge, (0, 1, 0), 10, (0, 0.4)),
        go(2, (-1.0, 0, 0), (0.12, 0.24)),
        go(2, (2.55, 0, 2), (0.36, 0.46)),
        go(2, (4, 0, 14), (0.46, 0.58)),
        go(2, (0, 0, lay.LID[2] - 16), (0.55, 0.88)),
        op.hinge(2, edge, (0, 1, 0), -10, (0.68, 0.92)),
        go(2, (-1.55, lay.LID[1], 0), (0.68, 1)),
    ]
    # The electronics slide forward until sockets, inlet and switch are out of the rear wall while the front rises over the tray's
    # sloping floor (F: lifted by the front edge); then a little to the right, off the port wall, and up.
    rear = (0, -330 + 295.0, 19.0)
    out = [
        go(6, (0, -2, 0), (0, 0.12)),
        op.hinge(6, rear, (1, 0, 0), -1.4, (0.02, 0.2)),
        go(6, (0, -6.5, 0), (0.12, 0.34)),
        op.hinge(6, rear, (1, 0, 0), -1.6, (0.33, 0.5)),
        go(6, (1.6, 0, 0), (0.33, 0.45)),
        go(6, (0, 0, lay.ASSEMBLY[2]), (0.48, 0.9)),
        op.hinge(6, rear, (1, 0, 0), 3, (0.62, 0.85)),
        go(6, (2.4, 0, 0), (0.7, 0.9)),
        go(6, (0, lay.ASSEMBLY[1] - 0.5, 0), (0.7, 1)),
    ]
    chip = lambda dz, a=0.0: [go(9, (0, 0, dz), (0.25 + a, 1))]  # noqa: E731
    return [
        P("base", "Base", g["base"], ao=big, note="All ten screws, seven for the top case and three for the disk drive, go in from below."),
        P("screws_case", "Case screws", g["screws_case"], [go(1, (0, 0, -48), (0.4, 1))], note="Seven screws, all from below."),
        P("panel_top", "Top case", g["panel_top"], lift, ao=big, note="Its ribbed roof lets the warm air of the power supply out."),
        P("keyboard", "Keyboard", g["keyboard"], [go(3, (0, 0, 85), (0, 0.5)), go(3, (0, lay.KEYS[1], 0), (0.4, 0.9)), go(3, (0, 0, lay.KEYS[2] - 85), (0.6, 1))], ao=mid,
          note="It has its own small processor, which also reads the mouse and the joysticks."),
        P("keycaps", "Key caps", g["keycaps"], [], "keyboard", ao=(1024, 512), mates=("keyboard",), note="The caps the fingers press. The slanted function keys are a mark of the ST."),
        P("psu_shield", "Shield of the power supply", g["psu_shield"], [go(4, (0, 0, 60), (0, 0.4)), go(4, (0, lay.HOOD[1], lay.HOOD[2] - 60), (0.25, 1))], ao=small, note="A metal cover that keeps hands off the mains voltage and radio noise in."),
        P("drive_cover", "Connector cover", g["drive_cover"], [go(5, (0, 0, lay.DRV[2] + 32), (0, 0.4))], ao=(256, 256), note="Covers the connectors at the back of the disk drive."),
        P("screws_drive", "Drive screws", g["screws_drive"], [go(5, (0, 0, -62), (0.15, 0.5))], note="They hold the disk drive in the case."),
        P("drive", "Disk drive", g["drive"], [go(5, (0, 0, lay.DRV[2]), (0.45, 0.9)), go(5, (lay.DRV[0], lay.DRV[1], 0), (0.7, 1))], ao=small,
          note="Double-sided 3.5 inch drive, 720 KB a disk. In the first ST machines it was a separate box."),
        P("shield_bottom", "Lower shield", g["shield_bottom"], out, ao=small, note="Sheet metal under the main board. With the upper shield it keeps radio noise in."),
        P("shield_top", "Upper shield", g["shield_top"], [go(8, lay.UPPER, (0, 0.7))], "shield_bottom", ao=big, note="Zinc-plated steel. It keeps the computer from disturbing radios and televisions nearby."),
        P("psu", "Power supply", g["psu"], [go(7, (0, 0, 60), (0, 0.35)), go(7, (0, lay.PSU[1] - 8, lay.PSU[2] - 60), (0.25, 1))], "shield_bottom", ao=small, note="Built in, so the 1040STF needed no power brick on the desk."),
        P("mainboard", "Main board", g["mainboard"], [go(8, (0, 0, lay.BOARD[2]), (0.3, 0.85)), go(8, (0, lay.BOARD[1], 0), (0.75, 1))], "shield_bottom", ao=big, note="C070523-001 revision D of 1987. The black posts carry the disk drive."),
        P("shifter_can", "Lid of the Shifter's box", g["shifter_can"], [go(9, (0, 0, 64), (0, 0.5))], "mainboard", note="A shield within the shield, round the chip that makes the picture."),
        P("ic_shifter", "Shifter", g["ic_shifter"], [go(9, (0, 0, 40), (0.45, 1))], "mainboard", note="Turns 32 KB of memory into the picture: 16 of 512 colours, or sharp black and white."),
        P("ic_cpu", "68000 processor", g["ic_cpu"], chip(32), "mainboard", note="Motorola's 16/32-bit processor at 8 MHz, the family of the first Macintosh and the Amiga."),
        P("ic_glue", "GLUE", g["ic_glue"], chip(28, 0.05), "mainboard", note="Named for its work: it holds the other chips together."),
        P("ic_mmu", "MMU", g["ic_mmu"], chip(28, 0.1), "mainboard", note="Shares the memory between the processor and the picture."),
        P("ic_dma", "DMA controller", g["ic_dma"], chip(34, 0.05), "mainboard", note="Moves data from the disks to memory without the processor."),
        P("ic_fdc", "WD1772 disk controller", g["ic_fdc"], [], "mainboard", note="It stays in its place here, under the ribbon of the drive."),
        P("ic_sound", "YM2149 sound chip", g["ic_sound"], chip(26, 0.1), "mainboard", note="Yamaha: three tones and noise. Its spare lines also serve the printer."),
        P("ic_acia", "Keyboard and MIDI ports", g["ic_acia"], chip(34, 0.15), "mainboard", note="Two 6850 chips. The built-in MIDI sockets brought the ST into music studios."),
        P("ic_mfp", "MFP 68901", g["ic_mfp"], chip(26, 0.05), "mainboard", note="Timers, interrupts and the modem port in one chip."),
        P("rom", "TOS ROMs", g["rom"], chip(34), "mainboard", note="Six chips of 32 KB: the whole operating system with its desktop is ready at power-on."),
        P("ram", "1 MB of memory", g["ram"], chip(24, 0.1), "mainboard", note="32 chips of 256 kilobits. The 1040ST was the first computer with a megabyte for under 1000 dollars."),
    ]  # fmt: skip
