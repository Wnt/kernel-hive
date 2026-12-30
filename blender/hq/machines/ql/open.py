"""The Sinclair QL as separate parts, for openable.py: case, keyboard, heat sink, the two Microdrives, main board.

SOURCES    order of the work and screws: QL Service Manual, October 1985, section 2; shapes: photos of an opened British machine
           with the Issue 6 board.  All in sources.md.
ESTIMATE   heights of the keyboard's layers, posts and ribs of the case, place of the loudspeaker (+- 5 mm).
The closed machine's own objects are used for the case, the keys and the sockets; only the drives' stand-ins are left out.
"""

import math

import bits
import geo
import inside
import openable as op
import pipeline as pl
from machines import place
from machines.ql import case
from machines.ql import inart as ql_inart
from machines.ql import layout as lay
from machines.ql import openboard as board
from machines.ql import opendrive as drive

STEPS = ["Undo the eight case screws", "Lift the top half off", "Take the keyboard apart", "Take the heat sink off", "Lift the Microdrives out", "Take a Microdrive apart",
         "Slide off the expansion cover and lift the main board out", "Lift the chips off"]  # fmt: skip
ON_BOARD = (
    "jack",
    "tip",
    "powerblock",
    "pin",
    "dinblock",
    "dincollar",
    "dinface",
    "sleeve",
    "insulator",
    "ser",
    "contact",
)
GONE = ("board", "modulator", "sill", "guide", "roller")  # stand-ins of the closed model
FLANGE = [(425.5, 7.2), (302.5, 7.2), (172.0, 7.2), (45.0, 7.2)]
REAR = case.SCREWS[:4]


def open_art(a):
    return ql_inart.artwork(a)


def materials(a):
    have = {n: geo.bpy.data.materials[n] for n in ("case", "led", "amber") if n in geo.bpy.data.materials}
    return have | {
        "boards": pl.material("boards", "#ffffff", 0.42, tex=f"{a}/ql_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/ql_inside.png"),
        "dark": pl.material(
            "dark", "#000000", 1.0, 1.0
        ),  # a black metal reflects nothing: the closed model's dark inside
        "chassis": pl.material("chassis", "#1b1b1d", 0.42),
        "sink": pl.material("sink", "#1c1c1e", 0.5, 0.25),
        "alu": pl.material("alu", "#c3c4c3", 0.34, 0.8),
        "plated": pl.material("plated", "#a19f98", 0.4, 0.75),
        "steel": pl.material("steel", "#9da0a1", 0.38, 0.75),
        "rubbermat": pl.material("rubbermat", "#b9b287", 0.42),
    }


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in"])


# --- case ------------------------------------------------------------------------------------


def base_extra(m, arts, low, bed):
    """Posts and loudspeaker on the floor; the sockets' openings are open at the top, so that the board can be lifted."""

    def notches():
        wide = [case.bx(a, b, 127, 137, 12, 30) for a, b, *_ in case.HOLES.values()]
        return wide + [case.bx(x - 9.0, x + 9.0, 127, 137, 15, 30) for x in case.SER.values()]

    geo.cut(low, notches(), m["case"])
    x0, x1, y0, y1 = case.BASE
    rim = lambda i, z: geo.xy([(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)], z)  # noqa: E731
    lip = geo.loft(
        "rim", [rim(-0.9, 21.0), rim(-0.9, 21.6), rim(1.9, 21.6), rim(1.9, 21.0)], m["case"], closed=True
    )  # joins wall and flange
    flange = next(o for o in bed if len(o.data.vertices) > 40)
    n, u0, u1, w = 26, 321.5, 426.0, 1.95  # the slots of the front vent run on up through the edge
    slots = [case.bx(q, q + w, 9.4, 17.0, 19.0, 26.0) for q in (u0 + i * (u1 - u0 - w) / (n - 1) for i in range(n))]
    geo.cut(lip, notches() + slots, m["case"])
    slots = [case.bx(q, q + w, 9.4, 17.0, 19.0, 26.0) for q in (u0 + i * (u1 - u0 - w) / (n - 1) for i in range(n))]
    wells = [geo.prism("t", geo.rrect(20, 6, 2.95, 4, x, 7.2), "z", 21.9, 26, None) for x in (343.0, 411.0)]
    geo.cut(flange, slots, m["case"])
    geo.cut(flange, wells, m["case"])
    blacken(m, low, lip)
    out = [lip, case.bx(457.6, 458.0, 103.0, 116.0, 9.2, 20.6, m["dark"], 0, "reset_gap"), case.bx(31.0, 52.5, 108.4, 111.6, 2.5, 3.0, m["dark"], 0, "under_slit"),
           case.bx(15.8, 16.6, 13.6, 20.0, 15.0, 20.6, m["dark"], 0, "end_gap")]  # fmt: skip

    def post(x, y, z, r=3.7, n=20):
        out.append(geo.cylinder("post", r, 2.0, z, "z", m["case"], (x, y), n, 0.2))
        out.append(geo.cylinder("hole", 1.6, z - 0.1, z + 0.02, "z", m["chassis"], (x, y), 12))

    for x, y in REAR:
        post(x, y, 27.6 if x > 400 else 23.8)
    for i, dx in enumerate((0, lay.PITCH)):
        for (x, y), z in zip(lay.FIX_TOP, (26.2, 26.2), strict=True):
            post(x + dx, y, z, 3.0)
        x, y = case.SCREWS[5 - i]
        post(x, y, 18.0, 2.4)
    for x, y in lay.BOARD_SCREWS:
        post(x, y, lay.ZB - lay.THICK, 3.2)
    for x, y0, y1 in ((40, 113, 131), (75, 113, 131)):  # ribs of the rear wall beside the expansion slot
        out.append(case.bx(x, x + 1.4, y1 - 5, y1, 2.0, 18, m["case"], 0, "rib"))
    k = kit(arts)
    x, y, r = lay.SPEAKER
    k.at(x, y, 2.2).tube(
        [
            (r, 0),
            (r, 4.0),
            (r - 1.0, 4.4),
            (r - 1.6, 4.4, "copper"),
            (r - 3.0, 3.4, "copper"),
            (3.6, 2.6, "copper"),
            (3.0, 3.4, "copper"),
            (0.8, 3.8, "copper"),
        ],
        "black",
        "z",
        28,
    )
    for s, c in ((-1, "red"), (1, "black")):  # its two leads run to the board
        inside.cable(
            k.at(),
            [(x + s * 2.0, y + r - 1.0, 5.4), (x + 3 + s * 2, 48, 3.4), (x + 8 + s * 1.2, 58, 3.2)],
            0.55,
            c,
            6,
            5,
        )
    return [*out, k.make("bits_speaker", m["bits"])]


def lid_extra(m, arts):
    """Inside of the top half: screw posts, ribs, tubes for the keys, lamps and their leads."""
    out = []
    for x, y in REAR:
        z0, z1 = (27.8, 41.6) if x > 400 else (26.6, 35.2)
        out.append(geo.cylinder("lidpost", 3.7, z0, z1, "z", m["case"], (x, y), 20, 0.2))
        out.append(geo.cylinder("hole", 1.5, z0 - 0.02, z0 + 0.1, "z", m["chassis"], (x, y), 12))
    for x, y in FLANGE:
        out.append(geo.cylinder("lidpost", 3.0, 23.2, 30.9 if x > 400 else 35.2, "z", m["case"], (x, y), 18, 0.2))
    x0 = 8.0
    for i in range(9):  # ribs between the keyboard and the front and rear walls
        x = x0 + 14 + i * 36
        out.append(case.bx(x, x + 1.3, 2.0, 12.4, 28.0, 35.2, m["case"], 0, "rib"))
        out.append(case.bx(x, x + 1.3, 128.4, 136.0, 24.6, 35.2, m["case"], 0, "rib"))
    for x in (352.0, 372.0, 426.0, 446.0):  # stiffeners under the drive housing
        out.append(case.bx(x, x + 1.0, 68, 84, 40.6, 41.4, m["case"], 0, "rib"))
    out.append(case.bx(330, 449, 92.0, 93.0, 40.6, 41.4, m["case"], 0, "rib"))
    k = kit(arts)
    for _, x, y, _ in ql_inart.key_places():  # guide of every key, below the grid
        k.at(x, y, 0).tube([(4.3, 31.3), (4.3, 29.9), (5.0, 29.9), (5.0, 31.3)], "case", "z", 8)
        k.tube([(4.3, 32.41), (4.3, 32.44)], "black", "z", 8)
    for dx in (0, lay.PITCH):  # plugs of two blind holes above each drive
        for x, y in ((lay.FIX_TOP[0][0] + dx, 45.0),):
            k.at(x, y, 0).tube([(3.2, 41.4), (3.2, 40.9)], "black", "z", 16)
            k.box(5.6, 0.7, 0.04, "coil", z=40.84, floor=True)
    out += blinds(m)
    yp = 9.4
    c = lambda pts, col, r=0.6: inside.cable(k.at(), pts, r, col, 6, 4)  # noqa: E731
    for i, col in enumerate(("red", "black")):  # power lamp, front left corner
        c(
            [
                (12.8, 8.0 + i, 32.6),
                (18, yp + i, 29.6),
                (60, yp + i, 28.6),
                (170, 11.2 + i, 28.4),
                (300, yp + i, 28.6),
                (320.2, 14 + i, 28.2),
                (320.5 + i * 0.7, 40, 28.0),
                (320.5 + i * 0.7, 92, 27.0),
                (LEADS[0], LEADS[1] + 1 + i, 21.4),
            ],
            col,
        )
    k.at(12.85, 7.8, 31.6).tube([(1.4, 0), (1.4, 2.4)], "red", "z", 10)
    for x in (339.7, 409.1):  # lamps of the drives
        k.at(x, 9.3, 27.0).tube([(1.5, 0), (1.5, 2.6), (1.1, 3.2)], "red", "z", 10)
        k.box(4.4, 5.0, 1.0, "case", z=2.9)
    c([(409, 9.0, 27.2), (396, 5.6, 27.6), (356, 5.4, 27.8), (345, 6.0, 27.6), (341, 8.6, 27.2)], "wiregrey")
    c(
        [
            (409, 10.0, 27.2),
            (396, 4.4, 28.4),
            (356, 4.2, 28.4),
            (332, 5.0, 28.4),
            (322.0, 16, 28.0),
            (320.6, 42, 27.0),
            (320.6, 88, 26.4),
            (LEADS[0], LEADS[1], 21.4),
        ],
        "wiregrey",
    )
    c(
        [
            (339, 9.6, 27.0),
            (331, 8.0, 27.4),
            (322.4, 18, 27.0),
            (320.8, 44, 25.6),
            (320.8, 88, 25.2),
            (LEADS[0], LEADS[1] - 1, 21.4),
        ],
        "wirewhite",
        0.8,
    )
    return [*out, k.make("bits_lid", m["bits"])]


def blacken(m, *obs):
    """The edges of the openings in the wall catch no light in the closed model; here they are matt black."""
    holes = [q[:2] for q in case.HOLES.values()] + [(x - 9, x + 9) for x in case.SER.values()]
    for ob in obs:
        ob.data.materials.append(m["dark"])
        for f in ob.data.polygons:
            (x, y, z), n = f.center, f.normal
            rear = 126 < y and 5 < z < 25 and abs(n.y) < 0.6 and any(a - 1.6 < x < b + 1.6 for a, b in holes)
            vent = 9 < y < 17 and 6 < z < 21.7 and abs(n.y) < 0.6 and 321 < x < 427
            end = x < 18.1 and 17.5 < y < 112.5 and 2.4 < z < 21.7 and abs(n.x) < 0.6
            slit = 32 < x < 51.5 and 109 < y < 111 and abs(n.z) < 0.6
            if rear or vent or end or slit:
                f.material_index = len(ob.data.materials) - 1


def blinds(m):
    """Black screens right behind the vents and the mouths of the drives, as in the closed model, whose inside is dark.
    They rise with the lid; the real machine has none."""
    v = [
        (318, 430, 15.4, 15.7, 5.6, 27.0),
        (326.5, 450.0, 134.4, 134.8, 24.6, 35.4),
        (329.6, 443.0, 123.6, 124.0, 36.6, 41.4),
    ]
    v += [(a - 1.4, b + 1.4, 17.0, 17.4, 30.9, 41.2) for a, b in case.SLOTS]
    v += [(317, 325.2, 126.3, 126.6, 8, 27), (334.0, 341, 126.3, 126.6, 8, 27), (325.2, 334.0, 126.3, 126.6, 19.8, 27)]
    v += [
        (370, 387.5, 125, 125.3, 24.3, 27),
        (387.5, 412, 125, 125.3, 20.8, 27),
        (387.3, 396.0, 125, 125.3, 8, 20.8),
        (408.0, 412, 125, 125.3, 8, 20.8),
        (412, 457, 125, 125.3, 18.2, 27),
    ]
    v += [(x + a, x + b, 126.3, 126.6, 8, 27) for x in (424.6, 450.6) for a, b in ((-10, -5.3), (5.3, 9))]
    return [case.bx(*q, m["dark"], 0, "blind") for q in v]


LEADS = (321.0, 94.0)  # the leads of the lamps bend here when the plug is laid aside


def led_plug(m, arts):
    k = kit(arts)
    x, y = lay.LED_PLUG
    k.at(x, y, lay.ZB + 5.65).box(2.6, 15.4, 7.6, "black", taper=0.05, floor=True)
    for i, col in enumerate(("wirewhite", "wiregrey", "red", "black", "wiregrey")):
        inside.cable(
            k.at(),
            [
                (x, y + (i - 2) * 2.54, 20.6),
                (x + 1.4, y + (i - 2) * 2.54, 21.4),
                (x + 8.0, y + (i - 2) * 1.8 - 1.6, 21.3),
                (LEADS[0], LEADS[1] + i - 2, 21.4),
            ],
            0.6,
            col,
            6,
            3,
        )
    return [k.make("bits_ledplug", m["bits"])]


def shafts(m, arts, spots, col="black"):
    k = kit(arts)
    for x, y, z, ln in spots:
        k.at(x, y, z).tube([(1.5, 0), (1.5, ln), (0.5, ln + 1.2)], col, "z", 8)
    return k.make("bits_shafts", m["bits"])


# --- keyboard ----------------------------------------------------------------------------------


def stems(m, arts):
    k = kit(arts)
    for _, x, y, _ in ql_inart.key_places():
        k.at(x, y, 0).tube([(2.4, 29.55), (3.4, 29.6), (3.4, 33.2)], "black", "z", 7)
    return k.make("bits_stems", m["bits"])


def sleeves(m, arts):
    """White clips that hold the keys from below, and the wires that keep the wide keys level."""
    k = kit(arts)
    for name, x, y, _ in ql_inart.key_places():
        k.at(x, y, 0).tube([(3.5, 29.8), (3.5, 28.9), (5.4, 28.9), (6.2, 29.3), (6.2, 29.8)], "sleeve", "z", 11)
        for s in (-1, 1):
            board.dab(k, 1.0, 4.6, s * 4.6, 0, 28.84, "black", True)
        if name in ("SHIFT", "ENTER"):
            k.box(19.0, 1.2, 0.8, "sleeve", z=29.0, floor=True)
        if name == "SPACE":
            z = 29.3
            k.at().wire(
                [
                    (x - 44, y - 1, z),
                    (x - 34, y - 1, z),
                    (x - 27, y + 6.6, z),
                    (x + 27, y + 6.6, z),
                    (x + 34, y - 1, z),
                    (x + 44, y - 1, z),
                ],
                0.6,
                "copper",
                6,
            )
    return [k.make("bits_sleeves", m["bits"])]


def bosses():
    """Holes that every layer of the keyboard has for the screw posts and for the screws of the plate."""
    return [(*q, 4.4) for q in REAR[1:]] + [(*q, 2.4) for q in lay.PLATE_SCREWS]


def mat(m):
    """Translucent rubber mat with a dome under every key."""
    x0, x1, y0, y1 = lay.PLATE
    ob = geo.box("mat", (x1 - x0 - 4, 97.0, 0.7), ((x0 + x1) / 2, 62.8, 26.62), m["rubbermat"], 0)
    geo.cut(
        ob, [geo.cylinder("t", r, 20, 40, "z", None, (x, y), 14) for x, y, r in bosses() if y < 108], m["rubbermat"]
    )
    v, f, n = [], [], 12
    prof = ((7.2, 27.3), (6.6, 27.9), (4.4, 28.0), (3.7, 28.7), (2.6, 28.8))
    for _, x, y, _ in ql_inart.key_places():
        i0 = len(v)
        v += [
            (x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z)
            for r, z in prof
            for i in range(n)
        ]
        for q in range(len(prof) - 1):
            f += [
                (i0 + q * n + i, i0 + q * n + (i + 1) % n, i0 + q * n + n + (i + 1) % n, i0 + q * n + n + i)
                for i in range(n)
            ]
        f.append(tuple(i0 + (len(prof) - 1) * n + i for i in range(n)))
    me = geo.bpy.data.meshes.new("domes")
    me.from_pydata(v, [], f)
    me.materials.append(m["rubbermat"])
    domes = geo.bpy.data.objects.new("domes", me)
    geo.bpy.context.collection.objects.link(domes)
    geo.shade(domes)
    return [ob, domes]


TAILS = [(9, 253.9), (11, 286.2)]


def membrane(m, arts):
    x0, x1, y0, y1 = lay.PLATE
    x0, x1, y0, y1 = x0 + 1, x1 - 1, y0 + 1.4, y1 - 0.5
    a, b, c = lay.NOTCH
    pts = [
        (x0, y0),
        (x1, y0),
        (x1, y1),
        (b + 0.4, y1),
        (b + 0.4, y1 - 5.4),
        (a - 0.4, y1 - 5.4),
        (a - 0.4, y1),
        (x0, y1),
    ]
    out = [
        board.sheet(
            "membrane", pts, 26.55, 0.3, m["boards"], arts["boards"], "membrane", "membrane", (x0, x1, y0, y1), bosses()
        )
    ]
    k = kit(arts)  # one strip of yellow tape over both tails; where it crosses them it is drawn on them
    for a, b in ((236.0, 241.6), (266.4, 268.4), (296.6, 311.0)):
        k.at((a + b) / 2, 105.5, 22.6).box(b - a, 9.0, 0.08, "tape", floor=True)
    return [*out, *(tail(m, arts, n, x, y1 - 5.6) for n, x in TAILS), k.make("bits_tape", m["bits"])]


def tail(m, arts, n, x, y):
    """Flat tail: round the plate's rear edge, forward along its underside, down into the socket on the board."""
    line = inside.smooth(
        [
            (0, y, 26.3),
            (0, y + 2.6, 25.9),
            (0, y + 3.4, 24.6),
            (0, y + 1.8, 23.3),
            (0, y - 4, 22.9),
            (0, 82, 22.7),
            (0, 50, 22.6),
            (0, 27, 22.6),
            (0, 24.2, 21.4),
            (0, 24.2, 18.6),
            (0, 27, 17.2),
            (0, 42, 17.0),
            (0, 50.6, 16.8),
            (0, lay.ROW_Y, 15.2),
            (0, lay.ROW_Y, 12.6),
        ],
        5,
    )
    w = n * 2.54 + 2.0

    def bend(y):  # keeps clear of the screw post
        return (-4.4 if n > 9 else 0.0) * min(max((y - 66.0) / 34.0, 0.0), 1.0)

    out, t = [], 0.12
    for i, p in enumerate(line):
        d = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
        ln = math.hypot(d.y, d.z)
        out.append((p.y, p.z, d.z / ln * t, -d.y / ln * t))
    total, run = 0, [0.0]
    for p, q in zip(line, line[1:], strict=False):
        total += (q - p).length
        run.append(total)
    u0, v0, u1, v1 = arts["boards"][f"tail{n}"]
    v, f, uv = [], [], []
    for py, pz, ny, nz in out:
        u = x + bend(py)
        v += [
            (u - w / 2, py + ny, pz + nz),
            (u + w / 2, py + ny, pz + nz),
            (u - w / 2, py - ny, pz - nz),
            (u + w / 2, py - ny, pz - nz),
        ]
    for i in range(len(out) - 1):
        a, b = 4 * i, 4 * i + 4
        s, e = (v1 + (v0 - v1) * run[j] / total for j in (i, i + 1))
        f += [(a, b, b + 1, a + 1), (a + 3, b + 3, b + 2, a + 2)]
        uv += [(u0, s), (u0, e), (u1, e), (u1, s), (u1, s), (u1, e), (u0, e), (u0, s)]
    me = geo.bpy.data.meshes.new("bits_tail")
    me.from_pydata(v, [], f)
    la = me.uv_layers.new(name="art").data
    for i, q in enumerate(uv):
        la[i].uv = q
    me.materials.append(m["boards"])
    ob = geo.bpy.data.objects.new("bits_tail", me)
    geo.bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(60))
    return ob


def backing(m, arts):
    """Aluminium plate that closes the keyboard from below; its front edge is folded down."""
    x0, x1, y0, y1 = lay.PLATE
    a, b, c = lay.NOTCH
    z = lay.PLATE_Z
    ob = geo.prism(
        "plate", [(x0, y0), (x1, y0), (x1, y1), (b, y1), (b, c), (a, c), (a, y1), (x0, y1)], "z", z, z + 1.0, m["alu"]
    )
    holes = [(*q, 1.9) for q in REAR[1:]] + [(*q, 1.0) for q in lay.PLATE_HOLES]
    geo.cut(ob, [geo.cylinder("t", r, z - 3, z + 3, "z", None, (x, y), 14) for x, y, r in holes], m["alu"])
    lip = case.bx(x0 + 5.0, x1, y0, y0 + 1.0, z - 7.6, z + 0.5, m["alu"], 0, "lip")
    k = kit(arts)
    for x, y in lay.PLATE_SCREWS:
        k.at(x, y, z, 0, 180).screw(2.3, 0, 1.3)
    return [ob, lip, k.make("bits_plate", m["bits"])]


# --- kit -------------------------------------------------------------------------------------------


def sort(objs):
    """Objects of the near group "system": base, case screws, the two drive screws from below, sockets on the board."""
    out = {n: [] for n in ("base", "case", "drive", "rear", "gone")}
    for o in objs:
        n = o.name.split(".")[0]
        p = [o.matrix_world @ v.co for v in o.data.vertices]
        x, y = (sum(q[i] for q in p) / len(p) - at for i, at in ((0, -236), (1, -330)))
        if n in GONE:
            out["gone"].append(o)
        elif n in ("screw", "cross"):
            out["drive" if any(math.dist((x, y), q) < 4 for q in case.SCREWS[4:]) else "case"].append(o)
        elif n in ON_BOARD or (n == "bore" and y > 100 and abs(x - 329.6) < 4):
            out["rear"].append(o)
        else:
            out["base"].append(o)
    return out


def open_kit(a, arts):
    from machines.ql import model as ql

    c = op.closed(ql.build(a, arts), "system", "keys")
    m = materials(a)
    g = sort([*c["system"], *[o for o in c["panel_top"] if o.name.split(".")[0] in GONE]])
    top = [o for o in c["panel_top"] if o.name.split(".")[0] not in GONE]
    for o in g["gone"]:
        geo.bpy.data.objects.remove(o)
    at = ql.AT_PC
    back = tuple(-q for q in at)
    low = next(o for o in g["base"] if o.name.split(".")[0] == "lower")
    deck = next(o for o in top if o.name.split(".")[0] == "deck")
    bed_low = [o for o in g["base"] if o.name.split(".")[0] == "flange"]
    place([low, deck, *bed_low], back)
    geo.cut(
        deck, [case.bx(459.0, 466.0, 14.0, 126.0, 22.6, 60)], m["case"]
    )  # the closed model's hidden wall inside the ribbed end
    geo.cut(deck, [case.bx(455.0, 466.0, 17.0, 70.0, 19.0, 60)], m["case"])  # room for the last switch and its board
    for o in g["base"]:
        if o.name.split(".")[0] == "reset":  # its inner end, out of sight, lies over the edge of the board
            place([o], back)
            geo.cut(o, [case.bx(454.0, 457.7, 100.0, 120.0, 5.0, 20.0)], m["case"])
            place([o], at)
    house = next(o for o in top if o.name.split(".")[0] == "housing")
    place([house], back)
    geo.cut(deck, [case.bx(322.0, 329.6, 17.5, 86.0, 22.0, 36.4)], m["case"])  # room for the left edge of drive 1
    for o in top:
        if o.name.split(".")[0] == "ribs":  # room for the last screw and the board of drive 2
            place([o], back)
            geo.cut(o, [case.bx(451.0, 470.7, 17.0, 70.0, 20.0, 41.5)], m["case"])
            place([o], at)
    geo.cut(deck, [case.bx(328.4, 331.0, 17.5, 86.0, 36.0, 38.0)], m["case"])
    geo.cut(house, [case.bx(326.0, 331.0, 17.0, 86.0, 22.0, 36.2)], m["case"])
    geo.cut(house, [case.bx(327.9, 331.0, 17.0, 86.0, 22.0, 41.2)], m["case"])
    place([house], at)
    bed = [o for o in c["panel_keys"] if o.name.startswith("bed")]
    keys = [o for o in c["panel_keys"] if not o.name.startswith("bed")]
    card, shield = drive.card(m, arts)
    new = {
        "base": base_extra(m, arts, low, bed_low),
        "screws_case": [
            shafts(m, arts, [*((x, y, 1.4, 30.0) for x, y in REAR), *((x, y, 22.0, 6.4) for x, y in FLANGE)])
        ],
        "panel_top": lid_extra(m, arts),
        "plug_lamps": led_plug(m, arts),
        "keys": [stems(m, arts)],
        "key_clips": sleeves(m, arts),
        "key_mat": mat(m),
        "key_membrane": membrane(m, arts),
        "key_plate": backing(m, arts),
        "heatsink": board.heat_sink(m, arts),
        "screws_drives": drive.fix_screws(m, arts),
        "screws_below": [shafts(m, arts, [(x, y, 1.4, 17.6) for x, y in case.SCREWS[4:]])],
        "drive_chassis": drive.chassis(m, arts),
        "drive_motor": drive.motor(m, arts),
        "drive_head": drive.head(m, arts),
        "drive_board": card,
        "drive_shield": shield,
        "drive_two": drive.second(m, arts),
        "screws_board": board.board_screws(m, arts),
        "mainboard": board.mainboard(m, arts, []),
        "panel_expansion": [],
    } | board.chips(m, arts)
    for obs in new.values():
        place(obs, at)
    place([low, deck, *bed_low], at)
    for pid, obs in (
        ("base", g["base"]),
        ("screws_case", g["case"]),
        ("screws_below", g["drive"]),
        ("mainboard", g["rear"]),
        ("panel_top", [*top, *bed]),
        ("keys", keys),
        ("panel_expansion", c["panel_expansion"]),
    ):
        new[pid] += obs
    return {
        "parts": parts(new),
        "steps": STEPS,
        "replaces": ["system", "keys"],
        "cables": [],
        "at": (0, 0, 0),
        "motions": [op.move(1, (0, 0, 84), (0, 0.4))],
    }


def parts(o):
    P, mv = op.Part, op.move
    big, mid = (2048, 1024), (1024, 512)
    up = [mv(5, (0, 0, 74), (0.35, 0.65)), mv(5, (0, -215, -60), (0.6, 1))]
    return [
        P("base", "Lower case", o["base"], ao=big, note="The loudspeaker is glued to the floor behind the front vent."),
        P("screws_case", "Case screws", o["screws_case"], [mv(1, (0, 0, -52), (0.35, 0.8)), mv(1, (0, -70, 0), (0.75, 1))], note="Four long ones at the rear, four short ones along the front."),
        P("panel_top", "Top half of the case", o["panel_top"], [mv(2, (0, 0, 60), (0, 0.35)), mv(2, (0, 0, 120), (0.45, 0.8)), mv(2, (0, 330, 0), (0.6, 1))], ao=big, note="The keyboard is screwed to it from inside."),
        P("plug_lamps", "Lamp plug", o["plug_lamps"], [op.hinge(3, (LEADS[0] - 236, LEADS[1] - 330, 0), (0, 0, 1), -180, (0, 0.2))], "panel_top", note="Feeds the power lamp and the lamps of the two drives."),
        P("keys", "Keys", o["keys"], [mv(3, (0, 0, 56), (0.62, 1))], "panel_top", ao=big, planar=("key",), note="65 keys; each comes out upwards once its clip is off."),
        P("key_clips", "Key clips", o["key_clips"], [mv(3, (0, 0, -30), (0.42, 0.62))], "panel_top", note="White sleeves that hold the keys from below."),
        P("key_mat", "Rubber mat", o["key_mat"], [mv(3, (0, 0, -34), (0.2, 0.45))], "key_clips", ao=mid, note="A rubber dome under every key pushes it back up."),
        P("key_membrane", "Keyboard membrane", o["key_membrane"], [mv(3, (0, 0, -40), (0.2, 0.5))], "key_mat", note="Its two flat tails plug into the main board."),
        P("key_plate", "Backing plate", o["key_plate"], [mv(3, (0, -150, 0), (0.45, 0.65)), mv(3, (0, 0, -52), (0.62, 0.8)), mv(3, (0, 150, 0), (0.8, 1))], "key_membrane", ao=mid, note="Aluminium sheet, held by six screws."),
        P("heatsink", "Heat sink with 5 V regulator", o["heatsink"], [mv(4, (0, 0, 9), (0, 0.12)), mv(4, (0, 5, 0), (0.12, 0.2)), mv(4, (0, 0, 61), (0.2, 0.5)), mv(4, (170, -5, -40), (0.45, 1))], ao=(1024, 1024), note="The 7805 regulator makes the 5 volts for the whole computer."),
        P("screws_drives", "Drive screws", o["screws_drives"], [mv(5, (0, 0, 40), (0, 0.3))], "drive_chassis", note="Two from above and one from below hold each drive."),
        P("screws_below", "Drive screws, lower", o["screws_below"], [mv(5, (0, 0, -44), (0, 0.3))], note="One for each drive, put in from under the computer."),
        P("drive_chassis", "Microdrive 1", o["drive_chassis"], up, ao=(1024, 1024), note="Holds the cartridge; the lever of the switch feels the write-protect tab."),
        P("drive_motor", "Drive motor", o["drive_motor"], [mv(6, (0, 0, -52))], "drive_chassis", ao=(256, 256), note="Its rubber roller drives the endless tape directly."),
        P("drive_head", "Tape head", o["drive_head"], [mv(6, (0, 0, 40), (0.3, 1))], "drive_chassis", ao=(256, 256), note="Two tracks side by side."),
        P("drive_board", "Drive circuit board", o["drive_board"], [mv(6, (0, 34, 0), (0, 0.4)), mv(6, (0, 0, 26), (0.4, 1))], "drive_chassis", note="A flat cable of 14 ways joins it to the main board."),
        P("drive_shield", "Chip shield", o["drive_shield"], [mv(6, (0, 5.5, 0), (0.4, 0.55)), mv(6, (-10, 0, 0), (0.55, 0.7)), mv(6, (0, 24.5, 0), (0.7, 1))], "drive_board", note="A tin cover that keeps electrical noise away from the chip that reads the tape."),
        P("drive_two", "Microdrive 2", o["drive_two"], [*up, mv(5, (110, 0, 0), (0.6, 1))], ao=(1024, 1024), note="The same as drive 1, shown whole."),
        P("panel_expansion", "Expansion cover", o["panel_expansion"], [mv(7, (-95, 0, 0), (0, 0.3))], note="Behind it is the slot for memory and disk cards."),
        P("mainboard", "Main board", o["mainboard"], [mv(7, (0, 0, 84), (0.4, 1))], ao=big, note="Issue 6 of 1984."),
        P("screws_board", "Board screws", o["screws_board"], [mv(7, (0, 0, 30), (0.1, 0.35))], "mainboard", note="They hold the main board to the lower case."),
        P("ic_cpu", "68008 processor", o["ic_cpu"], [mv(8, (0, 0, 44))], "mainboard", note="A 32-bit Motorola design on an 8-bit bus, at 7.5 MHz."),
        P("ic_8301", "ZX8301 display chip", o["ic_8301"], [mv(8, (0, 0, 60))], "mainboard", note="Draws the picture and looks after the memory."),
        P("ic_8302", "ZX8302 peripheral chip", o["ic_8302"], [mv(8, (0, 0, 44))], "mainboard", note="Microdrives, network, clock and serial ports."),
        P("ic_8049", "8049 keyboard and sound controller", o["ic_8049"], [mv(8, (0, 0, 60))], "mainboard", note="A small computer of its own: it scans the keys and makes the sound."),
        P("roms", "48 KB ROM", o["roms"], [mv(8, (0, 0, 44))], "mainboard", note="Two chips, 32 and 16 KB, with the JM version of QDOS and SuperBASIC."),
    ]  # fmt: skip
