"""The Commodore CBM 720 opened. The keyboard comes off, the display is taken apart on top of the case (four screws in its back, as in the
photographs of a dismantled 8296-D, which has the same cabinet), then the upper case turns up on the long hinge at the front of the tray
and stands on its rod; after that the power supply, the case, the main board, the keyboard's halves and the large chips.
Case, keys and connector faces are the closed machine's own objects (`openable.closed`). Board: cbm710_board.py; inside of the display:
cbm710_inmon.py; places: cbm710_layout.py; pictures: cbm710_inart.py; sources and ESTIMATEs: cbm710.sources.md, "Inside"."""

import math

import geo
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import cbm610_board, cbm610_open, place
from machines import cbm610_keys as keys
from machines import cbm710_board as pcb
from machines import cbm710_case as case
from machines import cbm710_inart as pictures
from machines import cbm710_inmon as inmon
from machines import cbm710_layout as lay
from machines import cbm710_monitor as mon
from machines import cbm710_rear as rear

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

take, stem, X = cbm610_open.take, cbm610_open.stem, (1, 0, 0)
LEAD = "#3a2a22"
VIDEO = "#e8b428 #1c1c1e #2a9a58 #1c1c1e #2f62b4 #1c1c1e".split()
POWER = "#e07028 #e07028 #2f62b4 #e8b428 #c8242e #1c1c1e".split()


def open_art(a):
    return pictures.artwork(a)


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "tray", "band", "void", "plate", "panel")}
    sheet = {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.42, 0, "cbm710_board"), ("under", 0.36, 0, "cbm710_under"), ("bits", 0.46, 0, "cbm710_inside"), ("tinbits", 0.34, 0.75, "cbm710_inside"))}  # fmt: skip
    keep["paint"] = pl.material("paint", "#a3a79d", 0.62, 0.1)  # conductive paint inside case and cabinet
    keep["grey"] = pl.material("greypaint", "#5c5d5c", 0.55, 0.2)  # inside the keyboard's lower half
    keep["zinc"] = pl.material("zinc", "#b9a573", 0.36, 0.7)
    keep["bare"] = pl.material("bare", "#8e8e88", 0.5, 0.3)
    keep["clear"] = pl.material("clear", "#cfd8d6", 0.06)
    keep["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.28
    keep["clear"].blend_method = "BLEND"
    return keep | sheet


def paint_inside(obs, m, centre, way):
    """The grey paint on the faces that look into the case, but not on outer faces that happen to look at `centre`: their normal
    must not point along `way`."""
    w = Vector(way)
    for o in obs:
        was = [f.material_index for f in o.data.polygons]
        cbm610_open.paint_inside([o], m, centre)
        for f, i in zip(o.data.polygons, was, strict=True):
            if f.normal.dot(w) > 0.25:
                f.material_index = i


def box_of(o):
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    return [Vector([f(q[i] for q in p) for i in range(3)]) for f in (min, max)]


def middle(o):
    a, b = box_of(o)
    return (a + b) / 2


def pick(obs, test):
    """Remove the objects that pass the test from the list and return them."""
    out = [o for o in obs if test(o)]
    obs[:] = [o for o in obs if o not in out]
    return out


# --- base and upper case ----------------------------------------------------------------------------


def base(m, uv, obs, plain):
    """Tray with the connector panel, posts for the board, the lower leaf of the hinge, the bracket and the clip of the rod."""
    paint_inside([o for o in obs if stem(o) == "shell_tray"], m, (0, 220, 30), (0, 0, -1))
    for o in obs:
        if stem(o) in ("panel", "panellip"):
            o.data.materials.append(m["bare"])
            for f in o.data.polygons:
                if f.normal.y < -0.9 or (stem(o) == "panellip" and f.normal.z > 0.9):
                    f.material_index = len(o.data.materials) - 1
    new = []
    for u, v in lay.SCREWS:
        x, y = lay.X(u), min(lay.Y(v), 371.0)
        new += [
            geo.cylinder("post", 3.6, 2.4, lay.Z0 - 0.05, "z", m["paint"], (x, y), 16),
            geo.cylinder("hole", 1.6, lay.Z0 - 0.08, lay.Z0 - 0.02, "z", m["void"], (x, y), 12),
        ]
    x, y, z, ln, _ = lay.ROD
    new.append(geo.cylinder("post", 5.0, 2.4, z - 9, "z", m["paint"], (x, y - ln + 28), 16))
    plain(new)
    k = Kit(uv)
    k.at(-20, lay.PIVOT[0] + 3.2, 12).box(200, 1.2, 14, "hinge", floor=True)  # leaf on the tray's front wall
    k.at(-20, lay.PIVOT[0], lay.PIVOT[1]).tube([(1.9, -100), (1.9, 100)], "hinge", "x", 10)
    for q in (-80, -28, 28, 80):
        k.at(-20 + q, lay.PIVOT[0] + 3.8, 18).tube([(3.0, 0.6), (3.0, 0), (1.4, 0), (1.4, 3)], "steel", "y", 10)
    k.at(x - 5, y, 6).box(1.6, 26, z + 6, "hinge", floor=True)  # bracket of the rod
    k.at(x - 2.4, y, 5).box(6, 26, 1.6, "hinge", floor=True)
    k.at(x, y, z).tube([(3.4, -5), (3.4, -3), (1.6, -3), (1.6, 2.4), (3, 2.4), (3, 3.4)], "steel", "x", 12)
    for s in (-1, 1):  # spring clip at the front
        k.at(x + s * 3.4, y - ln + 28, z - 9).box(0.8, 8, 13, "hinge", floor=True)
    k.at(x, y - ln + 28, z - 9).box(7.6, 8, 0.8, "hinge", floor=True)
    x, z = 137.4, 55.6  # behind the reset button and the sound socket
    k.at(x, rear.Y - 1.2, z).tube([(3.0, -11), (5.4, -10.4), (5.4, 0)], "black", "y", 16)
    return [*obs, *new, k.make("bits_base", m["bits"])]


def rod(m, uv):
    x, y, z, ln, _ = lay.ROD
    k = Kit(uv)
    k.at(x, 0, z).tube([(2.4, y - ln), (2.4, y + 4)], "brass", "y", 12)
    k.at(x, y - ln, z).tube([(2.0, -1.4), (3.0, 0), (3.0, 3)], "steel", "y", 12)
    return [k.make("bits_rod", m["bits"])]


def upper(m, uv, obs, plain):
    skin = [o for o in obs if stem(o) in ("shell_base", "hood")]
    paint_inside(skin, m, (0, 230, 70), (0, 0, 1))
    new = []
    for s in (-1, 1):  # ribs across the hood beside the display's foot
        new.append(geo.box("rib", (3, 210, 7), (s * 150, 215, case.TOP - 9.6 - 7), m["paint"], 0))
    plain(new)
    k = Kit(uv)
    k.at(-20, lay.PIVOT[0] + 1.6, lay.PIVOT[1] + 1.4).box(200, 1.2, 15, "hinge", floor=True)
    for q in (-80, -28, 28, 80):
        k.at(-20 + q, lay.PIVOT[0] + 2.8, lay.PIVOT[1] + 9).tube(
            [(3.0, 0), (3.0, 1.2), (1.4, 1.2), (1.4, 6)], "steel", "y", 10
        )
    x = lay.ROD[0]  # hole plate that takes the rod
    k.at(x, 330, 52).box(16, 14, 1.6, "hinge", floor=True)
    k.at(x - 9, 330, 48).box(1.6, 14, 14, "hinge", floor=True)
    return [*obs, *new, k.make("bits_upper", m["bits"])]


# --- power supply -----------------------------------------------------------------------------------


def hollow_hump(m, shell):
    """The closed model's hump is solid and its cabinet shut behind it: make way for the neck of the tube."""
    body, hump = (next(o for o in shell if stem(o) == n) for n in ("mshell", "mshell_hump"))

    def tool(e):
        return geo.loft(
            "t",
            [
                mon.hump_loop(0, e, -30),
                mon.hump_loop(0.0, e, 0),
                mon.hump_loop(0.5, e, 0),
                mon.hump_loop(0.78, e, 0),
                mon.hump_loop(0.93, e + 3, 0),
                mon.hump_loop(0.96, e + 5, 0),
            ],
            None,
        )

    geo.cut(body, [tool(5.0)])
    geo.cut(hump, [tool(4.6)], m["paint"])


def supply(m, uv, rects, obs):
    """Perforated box behind the inlet; no photograph shows the 720's own from close by."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    k = Kit(uv, rects)
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z1 - z0
    k.at(cx, cy, z0).box(w, d, h, "alu", floor=True)
    e = 0.06
    k.at(0, 0, 0)
    k.quad(
        [(x1 - 2, y1 - 2, z0 - e), (x1 - 2, y0 + 2, z0 - e), (x0 + 2, y0 + 2, z0 - e), (x0 + 2, y1 - 2, z0 - e)],
        "psutop",
    )
    k.quad(
        [(x1 - 2, y0 + 2, z1 + e), (x1 - 2, y1 - 2, z1 + e), (x0 + 2, y1 - 2, z1 + e), (x0 + 2, y0 + 2, z1 + e)],
        "psutop",
    )
    k.quad(
        [(x1 + e, y0 + 1, z0 + 1), (x1 + e, y1 - 1, z0 + 1), (x1 + e, y1 - 1, z1 - 1), (x1 + e, y0 + 1, z1 - 1)],
        "psuside",
    )
    k.quad(
        [(x0 - e, y1 - 1, z0 + 1), (x0 - e, y0 + 1, z0 + 1), (x0 - e, y0 + 1, z1 - 1), (x0 - e, y1 - 1, z1 - 1)],
        "psuside",
    )
    for x in (x0 + 8, x1 - 8):  # studs that hang it on the hood
        for y in (y0 + 20, 286):
            k.at(x, y, z1).tube([(4, 0), (4, case.TOP - case.WALL - z1 - 1.0)], "steel", "z", 10)
        cbm610_open.head(k, x, y0 + 8, z0 - 0.1, 2.8)
    b = Kit(uv, rects)
    b.at(x1 - 14, y0 - 0.1, z0 + 14).tube([(6, -3), (7, -3), (7, 0)], "black", "y", 14)  # grommet of the leads
    return [*obs, k.make("bits_psu", m["tinbits"]), b.make("bits_psuparts", m["bits"])]


# --- keyboard ----------------------------------------------------------------------------------------


def opening(obs):
    """Way for the lead through the rear wall; it lies against the base when the machine is closed."""
    for o in obs:
        if stem(o) in ("key_top", "key_tray"):
            geo.cut(
                o,
                [
                    geo.prism(
                        "t", geo.rrect(76, 17, 5, 3, lay.PLUG[0], 15.6), "y", case.FOOT[0] - 8, case.FOOT[0] + 5, None
                    )
                ],
            )


def key_works(m, uv, rects, caps):
    """The closed model's caps on their switches, the black plate and the brown board under it."""
    k = Kit(uv, rects)
    for q in keys.key_list():
        k.at(q["x"] + q["w"] / 2, -q["v"] - q["h"] / 2, lay.KB_Z[0] + 1.2)
        k.box(14.4, 14.4, 2.6, "socket", taper=0.7)
        k.box(6.0, 6.0, 8.0, "socket", z=2.6)
    x0, x1, y0, y1 = lay.KB_PLATE
    corner = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]  # noqa: E731
    slab = cbm610_board.slab
    plate = slab(
        "bits_kbplate",
        corner(x0, x1, y0, y1),
        lay.KB_Z[0],
        lay.KB_Z[0] + 1.2,
        [],
        m,
        ("bits", "bits"),
        lambda *_: uv["blackplate"],
        uv["blackplate"],
    )
    a0, a1, b0, b1 = lay.KB_BOARD
    r = rects["kbback"][0]

    def at(x, y, side):
        return (
            (r[0] + (r[2] - r[0]) * (x - a0) / (a1 - a0), r[1] + (r[3] - r[1]) * (y - b0) / (b1 - b0))
            if side
            else uv["phenol"]
        )

    brown = slab(
        "bits_kbboard",
        corner(a0, a1, b0, b1),
        lay.KB_Z[1],
        lay.KB_Z[1] + 1.6,
        [],
        m,
        ("bits", "bits"),
        at,
        uv["phenoledge"],
    )
    for x in (-150, -50, 50, 150):
        k.at(x, -70, lay.KB_Z[1] + 1.6).box(8, 100, lay.KB_Z[0] - lay.KB_Z[1] - 1.6, "phenoledge")
    k.at(126, -14, lay.KB_Z[1] - 5).box(20, 8, 5, "black", floor=True)
    return [*caps, *(case.lay(o) for o in (plate, brown, k.make("bits_kbworks", m["bits"])))]


def key_plug(m, uv):
    """Flat brown plug with a steel shell."""
    x, y, z = lay.PLUG
    k = Kit(uv)
    k.at(x, y - 17, z).box(53, 21, 11.4, "plug", z=-5.7, taper=0.8, floor=True)
    k.at(x, y - 3.2, z).box(39.0, 5.4, 8.0, "steel", z=-4.0, floor=True)
    k.at(x, y - 27, z).tube([(3.2, -7), (4.6, -6), (4.6, 0)], "plug", "y", 12)
    return [k.make("bits_kbplug", m["bits"])]


# --- plugs and loose leads ---------------------------------------------------------------------------

CN10 = (lay.X(238 + 3.5 * pictures.PX), lay.Y(347))
CN5 = (lay.X(lay.POWER_IN[0]), lay.Y(lay.POWER_IN[1]))
CN8 = (lay.X(1014) + 1.27, lay.Y(228))


def plugs(m, uv):
    zb, out = lay.ZB, {}
    k = out["plug_video"] = Kit(uv).at(*CN10, zb)
    k.box(19.0, 6.0, 12.5, "white", z=2.8, taper=0.2, floor=True)
    k = out["plug_power"] = Kit(uv).at(*CN5, zb)
    k.box(15.0, 22.0, 9.0, "orangeplug", z=10.2, taper=0.3, floor=True)
    k.box(16.6, 23.0, 7.0, "orangeplug", z=19.2, taper=0.5, floor=True)
    for i in range(6):
        k.box(3.6, 3.6, 0.05, "void", 3.2 if i % 2 else -3.2, (i // 2 - 1) * 6.4, 26.22)
    k = out["plug_reset"] = Kit(uv).at(*CN8, zb)
    k.box(6.2, 4.2, 10.0, "black", z=2.8, floor=True)
    k = out["plug_display"] = Kit(uv).at(0, lay.MON[2] - 7.4, lay.MON[5] + 3)
    k.box(20.0, 11.0, 6.4, "white", z=-3.2, taper=0.2, floor=True)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def wires(home):
    H = lambda x, y, z: (x + home[0], y + home[1], z + home[2])  # noqa: E731
    E = op.end
    x, y, z = lay.PLUG
    s, c = math.sin(math.radians(case.SLOPE)), math.cos(math.radians(case.SLOPE))
    a, b = -11.0, lay.KB_Z[1] - 5
    x0, x1, y0, _, z0, _ = lay.PSU
    return [
        {"wires": [LEAD], "r": 3.0, "a": E("keys", H(126, a * c - b * s, case.DECK + a * s + b * c), (0, 0.5, -0.8), (0, 0, 0)), "b": E("plug_keyboard", H(x, y - 33, z), (0, -1, 0), (0, 0, 0)), "reach": [18, 18]},
        {"wires": VIDEO, "r": 0.8, "a": E("plug_display", H(0, lay.MON[2] - 12.6, lay.MON[5] + 3), (0, -0.3, -0.95), (2.6, 0, 0)), "b": E("plug_video", H(*CN10, lay.ZB + 14), (0.93, -0.36, 0), (0, 2.6, 0)), "reach": [150, 75]},
        {"wires": POWER, "r": 1.1, "a": E("power_supply", H(x1 - 14, y0 - 3, z0 + 14), (0.3, -1, -0.2), (1.7, 0, 0)), "b": E("plug_power", H(*CN5, lay.ZB + 26), (0, 0, 1), (0, 3.2, 0))},
        {"wires": ["#c4242c", "#1c1c1e"], "r": 0.7, "a": E("base", H(137.4, rear.Y - 12, 55.6), (0, -1, -0.2), (2.6, 0, 0)), "b": E("plug_reset", H(*CN8, lay.ZB + 12.6), (0, 0, 1), (2.4, 0, 0))},
    ]  # fmt: skip


# --- the whole -----------------------------------------------------------------------------------------


def open_kit(a, arts):
    from machines import cbm710 as machine

    c, home = op.closed(machine.build(a, arts), "system", "keyboard", "monitor"), machine.AT_PC
    away = tuple(-q for q in home)
    system, board, screen = (place(c[n], away) for n in ("system", "keyboard", "monitor"))
    place(c["screen"], away)
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    sw = {k: tuple(v) for k, v in arts["swatch"].items()}

    def plain(obs):
        swatch(obs, {"void": sw["void"]}, bpy.data.materials["deep"])

    # the closed machine's objects, sorted into parts
    lid = take(system, "shell_base", "hood", "band", "fin", "plate_badge", "mesh")
    faces = take(system, "dflange", "dshell", "dface", "pin", "ear", "earhole")
    inlet = take(system, "panel_plate", "swbezel", "rocker") + pick(
        system, lambda o: stem(o).startswith("iec") or stem(o) == "blade"
    )
    inlet += pick(
        system, lambda o: stem(o) in ("d_t", "screw", "cross") and -132 < middle(o).x < -38 and middle(o).z > 38
    )
    sheet = next(o for o in system if stem(o) == "panel")
    geo.cut(sheet, [geo.box("t", (91, 8, 60), (-85, rear.Y, 35.8), None, 0)])
    front = take(screen, "front", "rim", "mask", "seam")
    geo.cut(next(o for o in front if stem(o) == "front"), [case.dish(85, 120, 170)])
    shaft, stand = take(screen, "pin"), take(screen, "neck", "ball")
    bolts = take(screen, "screw", "cross")
    shell = take(screen, "mshell", "mshell_hump", "mshell_seat", "p_volts")
    cabinet = next(o for o in shell if stem(o) == "mshell")
    geo.cut(cabinet, [case.dish(85, 120, 170)])
    geo.cut(
        cabinet, [geo.box("t", (170, case.AXIS[1] - 180, 50), (0, (case.AXIS[1] + 180) / 2, 120), None, 0)]
    )  # room to slide off the foot
    ring = bmesh.new()
    line = next(o for o in front if stem(o) == "seam")
    ring.from_mesh(line.data)
    bmesh.ops.delete(ring, geom=[f for f in ring.faces if f.calc_center_median().z < 172], context="FACES")
    ring.to_mesh(line.data)
    ring.free()
    hollow_hump(m, shell)
    paint_inside([o for o in shell if stem(o) == "mshell"], m, (0, 210, 300), (0, 1, 0))
    paint_inside([o for o in front if stem(o) == "front"], m, (0, 210, 300), (0, -1, 0))
    opening(board)
    top = take(board, "key_top", "key_plate")
    low = take(board, "key_tray", "key_foot", "screw", "cross", "key_seam")
    paint_inside([o for o in low if stem(o) == "key_tray"], {**m, "paint": m["grey"]}, (0, -60, 25), (0, 0, -1))
    paint_inside([o for o in top if stem(o) == "key_top"], m, (0, -60, 20), (0, 0, 1))
    print(
        "[hq] cbm710 left over:",
        sorted({stem(o) for o in screen}),
        "keys:",
        sorted({stem(o) for o in board}),
        "base:",
        sorted({stem(o) for o in system}),
        "inlet:",
        sorted({stem(o) for o in inlet}),
        flush=True,
    )

    shanks = Kit(uv)
    for x, z in ((-88, 383.8), (88, 383.8)):
        p = mon.on_back(x, z, -1)
        shanks.at(p.x, p.y, p.z).tube([(1.4, -16), (1.4, 0)], "steel", "y", 8)
    for x in (-119.5, 119.5):
        shanks.at(x, mon.NOTCH, 181.5).tube([(1.4, -14), (1.4, 0)], "steel", "y", 8)
    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    obs = {
        "base": base(m, uv, system, plain), "rod": rod(m, uv), "case_top": upper(m, uv, lid, plain), "power_supply": supply(m, uv, rects, inlet),
        "keyboard_bottom": low, "keyboard_top": top, "keys": key_works(m, uv, rects, board), "plug_keyboard": key_plug(m, uv),
        "monitor_back": shell, "screws_monitor": [*bolts, shanks.make("bits_shanks", m["tinbits"])], "monitor_front": front, "crt": [*take(screen, "tube_edge"), *inmon.tube(m, uv, rects)],
        "chassis": [*inmon.frame(m, uv), inmon.board(m, uv, rects), *shaft, *stand, inmon.foot(m, uv)], "screen": c["screen"],
        "mainboard": [pcb.board(m, uv), *pcb.small_parts(m, uv, rects), *logic, *faces], "screws_board": pcb.screws(m, uv), **plugs(m, uv), **ic,
    }  # fmt: skip
    for g in obs.values():
        place(g, home)

    P, go, turn = op.Part, op.move, op.hinge
    hy, hz = home[1], home[2]
    pivot = (0, hy + lay.PIVOT[0], hz + lay.PIVOT[1])
    tilt = turn(5, pivot, X, lay.TILT, (0, 0.75))
    x0, x1, y0, y1, z0, z1 = lay.PSU
    psu = ((x0 + x1) / 2, (y0 + y1) / 2 + hy, (z0 + z1) / 2 + hz)
    foot = (lay.ROD[0], lay.ROD[1] + hy, lay.ROD[2] + hz)
    kfront = (0, case.NOSE + hy, 14 + hz)
    M = "mainboard"

    def up(z, a=0.0, b=1.0):
        return [go(10, (0, 0, z), (a, b))]

    parts = [
        P("base", "Base", obs["base"], ao=(1024, 1024), note="The connector panel stays on it; slots at both sides of the floor let in cool air."),
        P("rod", "Stay rod", obs["rod"], [turn(5, foot, X, -lay.ROD[4], (0.6, 1)), turn(7, foot, X, lay.ROD[4], (0.3, 0.5))], rests=("case_top", "base"), note="It holds the upper case open, like the rod under the bonnet of a car."),
        P("case_top", "Upper case", obs["case_top"], [tilt, go(7, (0, 0, 130), (0, 0.3)), go(7, (-475, 0, 0), (0.35, 0.75)), go(7, (0, 79, -158), (0.7, 1)), turn(7, pivot, X, -lay.TILT - 3.35, (0.62, 1))], ao=(1024, 1024), note="It turns on a long hinge at the front. The display stands on it."),
        P("keyboard_bottom", "Keyboard base", obs["keyboard_bottom"], [go(1, (0, -70, 0), (0.05, 0.4)), go(1, (-475, 5, 0), (0.35, 1))], ao=(1024, 512), note="The keyboard is a unit of its own: it docks against the case or stands on the desk."),
        P("keyboard_top", "Keyboard cover", obs["keyboard_top"], [go(9, (0, 0, 210), (0, 0.4)), go(9, (0, 268, 0), (0.35, 0.72)), go(9, (0, 0, -224), (0.7, 1)), turn(9, kfront, X, 70, (0.4, 0.75))], "keyboard_bottom", ao=(1024, 512), note="One moulding with openings for the four blocks of keys."),
        P("keys", "Keys", obs["keys"], [go(9, (0, 0, 14), (0.3, 0.7))], "keyboard_bottom", ao=(1024, 1024), planar=("key",), note="94 keys, with a number pad and four editing keys of its own."),
        P("plug_keyboard", "Keyboard plug", obs["plug_keyboard"], [go(1, (0, -22, 0), (0.1, 0.4)), go(1, (-336, 0, 0), (0.42, 0.95)), go(1, (0, -22, -12.4), (0.8, 1))], note="A 25-way plug that goes into a socket at the front of the main board."),
        P("monitor_back", "Back of the display", obs["monitor_back"], [go(2, (0, 265, 0), (0.2, 0.5)), go(2, (475, 0, 0), (0.5, 0.78)), go(2, (0, -195, -159), (0.76, 1))], ao=(1024, 1024), note="The hump makes room for the neck of the picture tube."),
        P("screws_monitor", "Display screws", obs["screws_monitor"], [go(2, (0, 34, 0), (0, 0.18))], "monitor_back", note="Four screws hold the two halves of the cabinet together."),
        P("monitor_front", "Front of the display", obs["monitor_front"], [go(3, (0, -75, 0), (0, 0.15)), go(3, (0, 0, 310), (0.13, 0.35)), go(3, (0, 460, 0), (0.33, 0.6)), go(3, (0, 0, -469), (0.58, 0.8))], ao=(1024, 1024), note="A deep black mask keeps the light of the room off the glass."),
        P("crt", "Picture tube", obs["crt"], [go(3, (0, -270, 0), (0.5, 0.72)), go(3, (475, 0, 0), (0.7, 0.88)), go(3, (0, -229, -188), (0.84, 1))], ao=(512, 512), note="A 12 inch tube with a green phosphor, type M31-336."),
        P("screen", "Picture", obs["screen"], parent="crt", note="80 characters on a line, 25 lines."),
        P("chassis", "Display chassis", obs["chassis"], [go(4, (0, 0, 115), (0.38, 0.55)), go(4, (0, -192, 0), (0.52, 0.7)), go(4, (475, 0, 0), (0.68, 0.88)), go(4, (0, 0, -258), (0.86, 1))], ao=(1024, 1024), note="A zinc-plated frame with the tube's high-voltage board, on the foot that lets the display turn and tilt."),
        P("plug_display", "Display lead", obs["plug_display"], [go(4, (0, -14, 0), (0, 0.15)), go(4, (0, 0, -65), (0.15, 0.36)), tilt, go(5, (0, 54.8, 12.5), (0, 0.75)), go(6, (0, 77, -64), (0, 0.15)), go(6, (0, 72, 60), (0.15, 0.3)), go(6, (-380, 0, 0), (0.3, 0.5)), go(6, (0, 140, -125), (0.5, 0.7)), turn(6, pivot, X, -lay.TILT, (0.1, 0.3))], note="It carries supply and picture up through the foot of the display."),
        P("plug_video", "Video plug", obs["plug_video"], [go(6, (0, 0, 125), (0, 0.15)), go(6, (0, 141, 0), (0.15, 0.3)), go(6, (-478, 0, 0), (0.3, 0.6)), go(6, (0, 140, -142), (0.6, 0.8))], note="Joins the display to the main board."),
        P("power_supply", "Power supply", obs["power_supply"], [tilt, go(6, (0, 57, -48), (0.4, 0.5)), go(6, (0, 178, 92), (0.5, 0.6)), go(6, (0, 0, 268), (0.6, 0.72)), go(6, (-390, -818, 0), (0.7, 0.9)), go(6, (0, 0, -351), (0.88, 1)),
          turn(6, pivot, X, -lay.TILT, (0.62, 0.74)), turn(6, psu, (0, 0, 1), 90, (0.74, 0.9))], ao=(1024, 512), note="It hangs in the upper case, with the mains inlet and the switch on its rear end."),
        P("plug_power", "Power plug", obs["plug_power"], [go(6, (0, 0, 70), (0, 0.2)), go(6, (0, 40, 290), (0.5, 0.72)), go(6, (-470, -708, 0), (0.7, 0.9)), go(6, (0, 0, -383), (0.88, 1))], note="Brings the voltages of the power supply to the main board."),
        P("plug_reset", "Reset plug", obs["plug_reset"], [go(8, (0, 0, 72), (0, 0.12)), go(8, (0, 92, 0), (0.1, 0.22)), go(8, (0, 0, -24), (0.2, 0.26))], note="Joins the red reset button at the back to the main board."),
        P(M, "Main board", obs[M], [go(8, (0, -13, 0), (0.26, 0.4)), go(8, (0, 0, 100), (0.4, 0.62)), go(8, (0, -340, 0), (0.6, 0.86)), go(8, (0, 0, -110), (0.85, 1))], ao=(2048, 1024), note="Assembly 8256068, marked EEC-2V: the European board of the B series."),
        P("screws_board", "Board screws", obs["screws_board"], [go(8, (0, 0, 22), (0.1, 0.26))], M, note="Six screws hold the main board to the base."),
        P("ic_cpu", "6509 processor", obs["ic_cpu"], up(34, 0, 0.8), M, note="MOS 6509: a 6502 that can switch between sixteen banks of 64 KB."),
        P("ic_crtc", "Video controller", obs["ic_crtc"], up(34, 0.05, 0.85), M, note="MOS 6545A-1, which times the lines and characters of the picture."),
        P("ic_sid", "SID sound chip", obs["ic_sid"], up(34, 0.1, 0.9), M, note="MOS 6581, the sound chip of the Commodore 64."),
        P("ic_port", "Port chips", obs["ic_port"], up(34, 0.1, 0.9), M, note="Two 6525, a 6526 with timers and a clock, and a 6551 for the RS-232 port."),
        P("ic_rom", "ROM chips", obs["ic_rom"], up(28, 0.05, 0.9), M, note="BASIC, the operating system and the shapes of the letters."),
        P("ram", "256 KB RAM", obs["ram"], up(26, 0.2, 1), M, note="Thirty-two chips of 64 kilobits, twice as many as in a CBM 710."),
    ]  # fmt: skip
    return {
        "parts": parts, "steps": lay.STEPS, "replaces": ["system", "keyboard", "monitor"], "at": (0, 0, 0), "cables": wires(home),
        "motions": [go(2, (0, -65, 0), (0, 0.2)), go(2, (0, 65, 0), (0.8, 1))],
    }  # fmt: skip
