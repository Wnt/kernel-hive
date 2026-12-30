"""The CPC 6128 opened: case, keyboard, main board Z70290 and the 3-inch drive (opendrive.py) as separate parts.

SCALED     board: layout.py and openboard.py. Case, posts, leads, keyboard back: video still sisus-* (Amstrad 6128, English keys) and gallery 04.
           Order and tools: exploded view on p. 3 of the service manual; which screws: closed model and dataserve-retro.co.uk.
ESTIMATED  heights of the parts, the right half of the keyboard's back plate, plungers, place of the speaker behind the seven tall slots,
           course of the ribbon under the drive.
All in the case's own frame (case.py); the closed machine's objects are taken from `cpc.build`.
"""

import math

import bits
import geo
import openable as op
import pipeline as pl
from keyboard import U, tilt_onto
from machines.cpc import case
from machines.cpc import inart as cpc_inart, keys as cpc_keys, ports as cpc_ports
from machines.cpc import layout as lay
from machines.cpc import openboard as main
from machines.cpc import opendrive as drv

X, Y, ZB = lay.X, lay.Y, lay.ZB
DRIVE = (201.0, -case.D / 2 + 2.0, case.SPLIT + 0.1)
STEPS = ["Remove the screws", "Turn the lid over", "Unplug the keyboard, speaker and lamp", "Take the keyboard out of the lid", "Set the lid and keyboard aside",
         "Unscrew the drive bracket and the earth wire", "Lift out the disc drive", "Unscrew and lift out the main board", "Lift the chips off the board", "Turn the disc drive over", "Take the disc drive apart"]  # fmt: skip
ON_BOARD = {
    "gland",
    "dcblock",
    "dcpin",
    "dinbody",
    "dingap",
    "dincore",
    "dinslots",
    "deshell",
    "pin",
    "jackring",
    "jackhole",
}
FRONT = {"driveface", "fingerpad", "flap", "led", "eject", "rib"}
CONTROLS = {"slide", "sliderib", "wheel"}
DROP = {"board", "finger", "slideback", "wheelback"}  # the whole board brings its own fingers


def open_art(a):
    return cpc_inart.artwork(a)


def materials(a, arts):
    return {
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/cpc_board.png"),
        "metal": pl.material("metal", "#ffffff", 0.36, 0.85, tex=f"{a}/cpc_inside.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/cpc_inside.png"),
        "alu": pl.material("alu", "#a9abab", 0.5, 0.6),
        "sheet": pl.material("sheet", "#a7afac", 0.46, 0.25),
        "zinc": pl.material("zinc", "#8f9696", 0.5, 0.6),
        "tin": pl.material("tin", "#c4c2bc", 0.34, 0.85),
        "case": geo.bpy.data.materials["case"],
        "tray": geo.bpy.data.materials["tray"],
        "void": geo.bpy.data.materials["void"],
    }


def kind(o):
    return o.name.split(".")[0]


def cord(m):
    """The fixed 12 V lead with its coil, lying behind the computer when the monitor is away."""
    f = case.FACE
    pts = [(-62.8, f + 11, 15.5), (-61, f + 22, 11), (-55, f + 36, 1.0), (-62, f + 58, -0.6)]
    out = [
        cpc_ports.lead(
            pts,
            ((-74, f + 76, 3.4), (-168, f + 88, 3.4), 11, 5.6),
            [(-186, f + 82, 0), (-204, f + 72, -1), (-222, f + 66, 0.4), (-232, f + 63.6, 1.4)],
            2.2,
            m["cable"],
        )
    ]
    plug = cpc_ports.turn(cpc_ports.dc_plug(m), (0, 0, 0))
    out += cpc_ports.turn(plug, (-263, f + 56.4, 1.5), -76)
    for o in out:
        geo.shade(o, math.radians(75 if kind(o) == "lead" else 40))
    return out


# --- keyboard and lid -----------------------------------------------------------------


def onto(o):
    y = cpc_keys.KD - case.D / 2
    return tilt_onto(o, case.TILT, y, case.deck(y) - 2.2)


FRAME = [
    (-231, -108),
    (-231, -88),
    (-241, -88),
    (-241, -24),
    (-231, -22),
    (-231, 15),
    (121, 15),
    (129, 7),
    (129, -88),
    (121, -90),
    (121, -108),
    (-1, -108),
    (-1, -105),
    (-17, -105),
    (-17, -108),
]


def inset(d):
    """FRAME drawn in by d; its corners are square enough for this."""
    n, out = len(FRAME), []
    for i, p in enumerate(FRAME):
        a, b = FRAME[i - 1], FRAME[(i + 1) % n]
        e1, e2 = (
            geo.Vector((p[0] - a[0], p[1] - a[1])).normalized(),
            geo.Vector((b[0] - p[0], b[1] - p[1])).normalized(),
        )
        n1, n2 = geo.Vector((e1.y, -e1.x)), geo.Vector((e2.y, -e2.x))
        w = (n1 + n2) / max(0.5, 1 + n1.dot(n2))
        out.append((p[0] + w.x * d, p[1] + w.y * d))
    return out


def keyboard(m, uv, rects, plate):
    """Black frame with the plungers; its back is covered by the metal plate."""
    body = geo.prism("frame", FRAME, "z", -8.6, -2.6, m["tray"], 0.4, 1)
    k = bits.Kit(uv, rects)
    for key, _ in cpc_keys.keys():
        x, y = key.x + key.w / 2, -(key.y + key.h / 2)
        k.at(x, y, -1.0).tube([(5.6, -0.4), (5.6, 1.4), (4.4, 1.4)], "socket", "z", 10)
        k.tube([(3.2, 1.4), (3.2, 5.6), (2.6, 6.2)], "black", "z", 8)
        if key.w > 2.1 * U:  # wire that keeps a long key level
            s = key.w / 2 - 9
            k.wire([(-s, 0, 4), (-s, 5, 1.6), (s, 5, 1.6), (s, 0, 4)], 0.7, "silver", 5)
    k.at(-88, -60, -8.62).box(
        280, 92, 0.05, "brown", floor=True, x=35, y=12, z=-0.02
    )  # contact foil, seen when the plate is off
    for i in range(11):
        k.box(270, 0.7, 0.04, "silver", x=35, y=-28 + i * 8, z=-0.07, floor=True)
    for x, y in ((-226, -99), (-226, 8), (-56, 9), (114, 8), (114, -99), (30, -101)):
        k.at(x, y, -8.6, 0, 180).tube([(3.4, 0), (3.4, 0.2)], "black", "z", 12)
    rim = [*plate, *(onto(o) for o in (body, k.make("bits_frame", m["bits"])))]  # the key plate is in its place already
    return rim


def back_plate(m, uv, rects):
    """Grey sheet hooked on tabs of the frame."""
    pts = [
        (-228, -104),
        (-228, -86),
        (-237, -84),
        (-237, -26),
        (-228, -24),
        (-228, 12),
        (119, 12),
        (126, 5),
        (126, -86),
        (118, -88),
        (118, -104),
    ]
    ob = geo.prism("backplate", pts, "z", -10, -9, m["sheet"], 0.2, 1)
    k = bits.Kit(uv, rects)
    holes = [(-210, -96), (-190, -92), (-200, -40), (-174, 4), (-196, 5), (-211, 4), (-150, -96), (-120, -42), (-118, 4), (-90, -96), (-74, 4), (-40, -40), (-30, -96), (0, 4), (30, -96), (42, -40),
             (62, 4), (92, -96), (100, 4), (108, -40)]  # fmt: skip
    for i, (x, y) in enumerate(holes):
        k.at(x, y, -10, 0, 180).box(6 if i % 3 else 4, 4, 0.05, "black")
        k.box(2.6, 1.6, 0.5, "socket")
    for x, y in ((-224, -101.4), (-226, 8), (-56, 9), (114, 8), (114, -99), (30, -100)):
        k.at(x, y, -10, 0, 180).screw(3.0, 0, 1.6)
    k.at(-150, -60, -10.06, 0, 180).label("kbdlabel", 38, 24)
    return [onto(ob), onto(k.make("bits_plate", m["bits"]))]


def speaker(m, uv):
    """40 mm loudspeaker on edge behind the seven tall slots, looking out to the rear."""
    k = bits.Kit(uv)
    k.at(147, 0, 23.0).tube([(9, 70), (9, 74.4)], "steelgrey", "y", 20)
    k.tube(
        [
            (9, 74.4),
            (17.6, 78.6),
            (18.4, 78.8),
            (18.4, 80.8),
            (17, 80.9),
            (15.4, 80),
            (6, 77.6, "black"),
            (4.8, 78.6, "black"),
            (2, 79.4, "black"),
        ],
        "steelgrey",
        "y",
        28,
    )
    for i, c in enumerate(("white", "black")):
        k.at(147 + (i * 2 - 1) * 5, 76.2, 36).box(2.4, 1.6, 2.6, "amber")
        k.at().wire([(142 + i * 10, 76, 37.4), (138 + i * 3, 73, 39), (126, 72 + i * 1.4, 39.4)], 0.6, c, 5)
    return [k.make("bits_speaker", m["bits"])]


def lid_inside(m, uv, rects):
    """Lamp on its small board, the two pairs of leads along the rear, screw bosses."""
    k = bits.Kit(uv, rects)
    k.at(112, 67.4, 34.6).box(17, 12, 1.4, "green", floor=True)
    k.box(5, 3, 5.4, "white", z=1.4)
    k.at(106, 67.4, 34.6, 0, 180).screw(2.2, 0, 1.4)
    for i, c in enumerate(("white", "black", "blue", "black")):
        a = [(126, 72 + i * 1.4, 39.4)] if i < 2 else [(116, 66 + i, 33.6), (113, 71 + i, 37)]
        k.at().wire(
            [
                *a,
                (90, 73.6 + i, 38.8),
                (0, 74 + i, 38.6 + (i % 2)),
                (-120, 74 + i, 38.8 - (i % 2)),
                (-214, 73 + i * 1.1, 38.6),
                (-226, 66 + i * 1.1, 37.4),
            ],
            0.6,
            c,
            5,
        )
    rib = geo.box("lidrib", (2.6, 1.4, 33), (150.6, -70, 7.4), m["case"], 0)  # closes the gap beside the drive
    for x in (70, -30, -130, -205):
        k.at(x, 76, 36.6).box(2, 7.4, 1, "black", floor=True)
        k.box(2, 1, 4.4, "black", y=-3.4)
    # dark walls behind the openings of the rear edge, so that no light falls in there
    dark = [
        geo.box("lidshade", (b - a, 0.8, 27.6), ((a + b) / 2, 71, 11.4), m["tray"], 0)
        for a, b in ((-236, -72), (-13, 60))
    ]
    dark += [
        geo.box("lidshade", (b - a, 8, 0.6), ((a + b) / 2, 75.4, ZB + 1.6), m["void"], 0)
        for a, b in ((-236, -72), (-13, 60))
    ]
    lid = [rib, *dark, k.make("bits_lidleads", m["bits"])]
    for u, v in case.SCREWS:
        x, y = case.under(u, v)
        if (u, v) in ((213, 146), (98, 142), (246, 6)):
            continue
        top = (case.deck(y) if y < case.BAND and x < case.STEP else 41.4) - 2.3
        lid.append(geo.cylinder("lidboss", 4.6, 25.2, top, "z", m["case"], (x, y), 16))
    return lid


# --- base ------------------------------------------------------------------------------


def base_inside(m, uv):
    k, t = bits.Kit(uv), m["tray"]
    out = []
    for u, v in case.SCREWS:  # posts the lid is screwed to
        x, y = case.under(u, v)
        if (u, v) == (98, 142):  # the well of the case itself reaches up through the board
            continue
        if (u, v) == (213, 146):  # comes up through the board
            z1, r = ZB - 1.7, 4.6
        elif u == 246:
            z1, r = 19, 3.0
        else:
            z1, r = 25, 6.4
        out.append(
            geo.loft(
                "post",
                [
                    geo.xy(geo.rrect(2 * q, 2 * q, q * 0.999, 5, x, y), z)
                    for q, z in ((r + 0.4, 2.4), (r, z1), (2.4, z1), (2.4, z1 - 5), (0.1, z1 - 5))
                ],
                t,
                False,
                False,
            )
        )
        k.at(x, y, z1 - 4.9).tube([(2.2, 0), (2.2, 0.1)], "black", "z", 10)
    x, y, z = DRIVE
    for q in (28, 128):  # posts under the ends of the drive's angle
        out.append(
            geo.loft(
                "post",
                [
                    geo.xy(geo.rrect(2 * r, 2 * r, r * 0.999, 4, x - 56, y + q), h)
                    for r, h in ((5.0, 2.4), (4.0, z + 9.3), (0.1, z + 9.3))
                ],
                t,
                False,
                False,
            )
        )
    for px, py in lay.SCREWS:
        out.append(geo.cylinder("post", 3.4, 2.4, ZB - 1.65, "z", t, (X(px), Y(py)), 12))
    for px in (940, 2035):  # snap hooks at the front edge of the board
        out += [
            geo.box("hook", (4, 1.8, 10.4), (X(px), Y(1115) - 1.6, 2.4), t, 0.2, 1),
            geo.box("hook", (4, 2.6, 1), (X(px), Y(1115) - 1.0, 11.4), t, 0.2, 1),
        ]
    out += [
        geo.box("hook", (5, 2.4, 12.4), (113, 4.6, 2.4), t, 0.3, 1),
        geo.box("hook", (5, 6, 1.4), (113, 6.6, 13.9), t, 0.3, 1),
    ]  # over the hole in the floor; holds the ribbon down
    for i in range(4):  # date marks of the mould
        k.at(82 + i * 15, -26, 2.5).tube([(5.2, 0), (5.2, 0.25), (4.6, 0.25), (4.6, 0.02)], "socket", "z", 20)
        k.tube([(1.5, 0), (1.3, 0.7)], "socket", "z", 10)
    glyphs = ("DEF", "-", "fgbc", "acdefG", "bc", "abcdg")  # D-4G13 in strokes, moulded in the floor
    for i, g in enumerate(glyphs):
        x0, y0 = 91 + i * 4.6, -42.5
        for q, cx, cy, w, h in (("a", 1.4, 6, 2.8, 0.6), ("g", 1.4, 3, 2.8, 0.6), ("d", 1.4, 0, 2.8, 0.6), ("f", 0, 4.5, 0.6, 3.6), ("e", 0, 1.5, 0.6, 3.6),
                                ("b", 2.8, 4.5, 0.6, 3.6), ("c", 2.8, 1.5, 0.6, 3.6), ("-", 1.4, 3, 2.2, 0.6), ("G", 2.1, 3, 1.4, 0.6),
                                ("D", 0, 3, 0.6, 6.6), ("E", 0.8, 6, 1.6, 0.6), ("E", 0.8, 0, 1.6, 0.6), ("F", 2.8, 3, 0.6, 3.8)):  # fmt: skip
            if q in g:
                k.at(x0 + cx, y0 + cy, 2.5).box(w, h, 0.4, "socket", floor=True)
    for s in (-1, 1):  # the corners of the D
        k.at(91 + 2.2, -42.5 + 3 + s * 2.45, 2.5, s * -45).box(1.7, 0.6, 0.4, "socket", floor=True)
    out.append(geo.box("floorshade", (302, 11.6, 0.2), (-89, 76.6, 2.4), m["void"], 0))
    out.append(geo.box("shade", (300, 0.8, 6.6), (-90, 70, 2.4), t, 0))
    out += [geo.box("rib", (1.4, 6, 9), (x_, 78.6, 2.4), t, 0, 1) for x_ in (62, 92, 128)]
    out.append(geo.box("rib", (118, 1.2, 1.6), (194, -72, 2.4), t, 0, 1))
    out.append(k.make("bits_base", m["bits"]))
    return out


def screws(m, uv, given):
    """Seven from below with the heads of the closed model, two from the right."""
    k = bits.Kit(uv)
    for u, v in case.SCREWS:
        x, y = case.under(u, v)
        z = 5 if u == 213 else 11
        k.at(x, y, z - 0.1).tube([(1.5, 0), (1.5, 9), (0.3, 11)], "silver", "z", 8)
    side = bits.Kit(uv)
    for y in (-55, 7):
        side.at(251.4, y, 14, 0, 90).screw(3.2, 0, 2.2)
        side.at(251.4, y, 14, 0, -90).tube([(1.5, 0), (1.5, 6), (0.3, 8)], "silver", "z", 8)
    return [*given, k.make("bits_screws", m["bits"])], [side.make("bits_sidescrews", m["bits"])]


# --- the kit ----------------------------------------------------------------------------


def open_kit(a, arts):
    from machines.cpc import model as cpc

    c = op.closed(cpc.build(a, arts), "system")
    bx, by, bz = cpc.AT_BOX
    for obs in c.values():
        for o in obs:
            geo.move(o, (-bx, -by, -bz))
    m = materials(a, arts)
    old = {n: geo.bpy.data.materials.get(n) for n in ("cable", "chrome", "plug")}
    uv, rects = arts["in_uv"], arts["in"]
    sort = {}
    for o in c["system"]:
        n = kind(o)
        g = (
            "board"
            if n in ON_BOARD
            else "front"
            if n in FRONT
            else "controls"
            if n in CONTROLS
            else "screws"
            if n in ("screw", "cross")
            else "drop"
            if n in DROP
            else "base"
        )
        sort.setdefault(g, []).append(o)
    lid, caps, plate = [], [], []
    for o in c["panel_top"]:
        (caps if kind(o) in ("keycaps", "ledge") else plate if kind(o) == "keyplate" else lid).append(o)
    for o in sort["drop"]:
        geo.bpy.data.objects.remove(o)

    k = bits.Kit(uv, rects)
    main.inlet_wires(k)
    ic = main.chips(m, uv, rects)
    whole = [*main.board(m, uv, rects), *sort["board"], *ic.pop("fixed")]
    inner = k.make("bits_inlet", m["bits"])
    below, side = screws(m, uv, sort["screws"])
    works = [*drv.chassis(m), *drv.works(m, uv, rects)]
    units = {
        "drive": works,
        "motor": drv.motor(m, uv, rects),
        "fly": drv.flywheel(m, uv),
        "belt": drv.belt(m, uv),
        "pcb": drv.board(m, uv, rects),
        "frame": drv.frame(m, uv),
        "fixing": drv.frame_screws(m, uv),
    }
    for obs in units.values():
        for o in obs:
            geo.move(o, DRIVE)
    held = [DRIVE[i] + drv.FIXED[0][i] for i in range(3)]
    lead = cord({n: q or pl.material(n, "#3b3f44", 0.55) for n, q in old.items()})
    lead.append(inner)
    k = bits.Kit(uv)
    k.at(X(264), Y(790), ZB + 5.4).box(4.6, 29, 1.4, "socket", floor=True)
    tail = [k.make("bits_tail", m["bits"])]
    k = bits.Kit(uv)
    for x, y in ((40, 258), (590, 318)):
        k.at(X(x), Y(y), ZB + 3.4).box(6.4, 4.4, 5, "cream", y=-0.6, taper=0.3, floor=True)
    small = [k.make("bits_lidplugs", m["bits"])]

    P, up, turn = op.Part, op.move, op.hinge
    over = (-263, 0, 41)
    aside = (0, 190, 330)
    dx, dz = 176, 66
    roll = (DRIVE[0], 0, DRIVE[2] + 17)
    ps = [
        P("base", "Base", [*sort["base"], *base_inside(m, uv)], ao=(1024, 1024), note="The disc drive's end is left open at the front; the cooling slots run along both long edges."),
        P("screws_base", "Case screws", below, [up(1, (0, 0, -40), (0.4, 1))], note="Seven screws from below hold the lid."),
        P("screws_side", "Side screws", side, [up(1, (42, 0, 0), (0.4, 1))], note="Two short screws beside the disc drive."),
        P("panel_top", "Lid", [*lid, *lid_inside(m, uv, rects)],
          [up(2, (0, 0, 70), (0, 0.35)), turn(2, over, (0, 1, 0), -180, (0.25, 1)), up(2, (0, 0, -108), (0.8, 1)),
           up(5, (0, 0, 178), (0, 0.4)), turn(5, over, (0, 1, 0), 180, (0.28, 0.9)), up(5, (0, aside[1], aside[2] - 140), (0.35, 1))],
          ao=(2048, 1024), mates=("keycaps",), note="Lies on its keys beside the base while the leads are still plugged in."),
        P("keyboard", "Keyboard frame", keyboard(m, uv, rects, plate), [up(4, (0, 0, -95)), up(5, (0, -55, 0), (0.6, 1))], "panel_top", ao=(1024, 512), mates=(),
          note="74 keys, each on a plunger that presses a contact foil."),
        P("keycaps", "Keycaps", caps, [up(5, (0, 0, 32), (0.7, 1))], "keyboard", ao=(2048, 1024), mates=("panel_top", "keyboard"), planar=("key",), note="74 keys. Each cap sits on a plunger in the frame."),
        P("keyboard_plate", "Keyboard back plate", back_plate(m, uv, rects), [up(5, (0, 0, -34), (0.6, 1))], "keyboard", note="Holds the contact foil flat against the frame."),
        P("speaker", "Loudspeaker", speaker(m, uv), [up(5, (0, 0, -52), (0.6, 1))], "panel_top", note="Sits in the lid behind the tall slots and is fed by an amplifier on the main board."),
        P("cable_keyboard", "Keyboard tail", tail, [up(3, (0, 0, 34)), up(5, (0, 135, 150), (0.35, 1))], note="The flat end of the contact foil. It carries every key press to the main board."),
        P("cable_lid", "Speaker and lamp plugs", small, [up(3, (0, 0, 40)), up(5, (0, 150, 0), (0, 0.35)), up(5, (0, 0, 250), (0.35, 1))], note="The loudspeaker and the power lamp sit in the lid, so their leads must come off before it does."),
        P("drive", "3-inch disc drive", units["drive"], [up(7, (0, -14, 0), (0, 0.22)), up(7, (0, 0, dz), (0.2, 0.7)), up(7, (dx, 14, 0), (0.6, 1)), turn(10, roll, (0, 1, 0), 180)],
          ao=(1024, 1024), mates=("drive_motor", "drive_front"), note="Reads one side of a 3-inch disc at a time; turn the disc over for the other."),
        P("drive_front", "Drive front", sort["front"], [up(11, (0, -48, 0))], "drive", note="Slot with a flap, the lamp and the eject button."),
        P("drive_frame", "Mounting angle", units["frame"], [up(11, (-34, 0, 0))], "drive", note="Galvanised steel, screwed to two posts of the base."),
        P("drive_board", "Drive control board", units["pcb"], [up(11, (0, 0, -92), (0, 0.6)), up(11, (0, 74, 0), (0.5, 1))], "drive", ao=(512, 512), note="Marked PT NO. 30001. It runs both motors and amplifies the signal of the head."),
        P("drive_belt", "Drive belt", units["belt"], [up(11, (0, 0, -58), (0, 0.45)), up(11, (0, 14, 0), (0.45, 0.8))], "drive", note="A 230 mm rubber belt. Worn belts are the usual reason why these drives stop."),
        P("drive_flywheel", "Flywheel", units["fly"], [up(11, (0, 0, -34), (0.4, 1))], "drive", note="Turns the disc at 300 revolutions a minute."),
        P("drive_motor", "Drive motor", units["motor"], [up(11, (0, 0, 44), (0.3, 0.65)), up(11, (-74, 34, -30), (0.62, 1))], "drive", note="A small d.c. motor with a brass pulley."),
        P("screws_bracket", "Bracket screws", units["fixing"], [up(6, (0, 0, 34), (0, 0.6))], "drive_frame", note="The front one also holds the earth wire."),
        P("mainboard", "Main board", whole, [up(8, (0, 0, 118), (0.45, 1))], ao=(2048, 1024), note="Board Z70290. Three of its edges are the printer, expansion and second drive connectors."),
        P("cable_12v", "12 V lead", lead, [], "mainboard", note="Leads 12 volts from the monitor's supply to the disc drive."),
        P("controls", "Switch and volume control", [*sort["controls"], *main.controls(m, uv, rects)], [up(8, (0, 0, 42), (0, 0.3))], "mainboard", note="Both are read from the rear; the leads end in plugs on the main board."),
        P("cable_floppy", "Disc drive ribbon", main.ribbon(m, uv, rects), [up(8, (0, 0, 30), (0.02, 0.32))], "mainboard", note="26 ways, passing under the drive to its rear, with the power leads beside it."),
        P("screws_board", "Main board screws", main.screws(m, uv), [up(8, (0, 0, 22), (0.25, 0.45))], "mainboard", note="They fix the main board to the base, beside two of the case screws that pass through it."),
        P("cable_earth", "Earth wire", main.earth(m, uv, held), [turn(6, main.EARTH, (0, 1, 0), -38, (0.5, 1))], "mainboard", note="Joins the edge of the board to the metal frame of the drive."),
    ]  # fmt: skip
    names = {
        "ic_cpu": ("Z80A processor", 40, "Runs at 4 MHz."),
        "ic_gatearray": (
            "40010 gate array",
            44,
            "Amstrad's own chip: makes the colours and switches the memory banks.",
        ),
        "ic_crtc": ("6845 video controller", 40, "Counts out the lines and columns of the picture."),
        "ic_ppi": ("8255 interface chip", 28, "Connects the keyboard, the sound chip and the tape socket."),
        "ic_sound": ("AY-3-8912 sound chip", 40, "Three voices; it also reads the keyboard and the joystick."),
        "ic_fdc": ("765A disc controller", 40, "This board has Zilog's version of NEC's uPD765A."),
        "ic_separator": ("SED9420C data separator", 28, "Splits the signal from the disc into clock and data."),
        "ic_rom": ("48 KB ROM", 30, "Two chips: the system with BASIC 1.1, and the disc system AMSDOS."),
        "ram": ("128 KB RAM", 26, "Two rows of eight 64-kilobit chips."),
        "ic_logic": ("Support logic", 14, "Counters, buffers and gates, and the HAL that selects the second 64 KB."),
    }
    for n, (en, z, note) in names.items():
        ps.append(P(n, en, ic[n], [up(9, (0, 0, z), (0, 0.8) if z > 28 else (0.2, 1))], "mainboard", note=note))
    y0 = cpc_keys.KD - case.D / 2
    kb = geo.Vector((-234, -30, case.deck(y0) - 2.2 - 9.4 - (y0 + 30) * case.SLOPE))
    cables = [
        # the flat tail: single ways that touch, since the player bows the wires of one bundle apart
        *({"wires": ["#aeb6af" if i % 2 else "#969f99"], "r": 1.2,
           "a": op.end("keyboard", (kb[0], kb[1] + (i - 7) * 1.95, kb[2]), (-0.35, 0, -0.9), (0, 1, 0)),
           "b": op.end("cable_keyboard", (X(264), Y(790) + (i - 7) * 1.95, ZB + 6.7), (-0.45, 0, 0.5), (0, 1, 0))} for i in range(15)),
        {"wires": ["#d8d4c4", "#1c1c1e"], "r": 0.6, "a": op.end("panel_top", (-226, 66.6, 37.4), (-0.22, -0.1, -0.95), (0, 1.1, 0)),
         "b": op.end("cable_lid", (X(40), Y(258) - 0.6, ZB + 8.4), (0.3, 0.1, 0.6), (2.5, 0, 0))},
        {"wires": ["#2f3fae", "#1c1c1e"], "r": 0.6, "a": op.end("panel_top", (-226, 68.8, 37.4), (-0.22, -0.2, -0.95), (0, 1.1, 0)),
         "b": op.end("cable_lid", (X(590), Y(318) - 0.6, ZB + 8.4), (-0.4, 0.2, 0.4), (2.5, 0, 0))},
    ]  # fmt: skip
    return {
        "parts": ps,
        "steps": STEPS,
        "replaces": ["system"],
        "cables": cables,
        "at": cpc.AT_BOX,
        "motions": [up(1, (0, 0, 58), (0, 0.5))],
    }
