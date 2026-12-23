"""The Panasonic FS-A1GT comes apart: batteries, upper half, keyboard, disk drive, transformer and the DFUP0466ZAUa main board.

The order follows three films of opened machines (fsa1gt.sources.md, "Inside"). Case, keys, sockets and mains cord are the
closed machine's own objects; what lies inside is built in fsa1gt_board.py and fsa1gt_units.py from fsa1gt_layout.py.
"""

import math

import bits
import geo
import inside
import openable as op
import pipeline as pl
from machines import fsa1gt_board as pcb
from machines import fsa1gt_case as case
from machines import fsa1gt_layout as lay
from machines import fsa1gt_units as units
from machines import place

try:
    import bpy
except ImportError:
    bpy = None

ZB = lay.ZB
FLOOR = 4.6  # inner floor of the tray
SEAM = 9.9


def open_art(a):
    from machines import fsa1gt_inart

    return fsa1gt_inart.artwork(a)


def materials(a):
    return {
        "board": pl.material("board_top", "#ffffff", 0.42, tex=f"{a}/fsa1gt_board.png"),
        "under": pl.material("board_under", "#ffffff", 0.4, tex=f"{a}/fsa1gt_under.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/fsa1gt_inside.png"),
    }


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Pull the objects with these names out of the list."""
    out = [o for o in obs if stem(o) in names]
    for o in out:
        obs.remove(o)
    return out


def drop(obs):
    for o in obs:
        bpy.data.objects.remove(o)


def span(o, axis):
    q = [v.co[axis] for v in o.data.vertices]
    return min(q), max(q)


def painter(m, uv):
    def flat(ob, col):
        """The whole object in one colour of the inside atlas."""
        ob.data.materials.clear()
        ob.data.materials.append(m["bits"])
        at = pl.layer(ob.data, "art").data
        for p in ob.data.polygons:
            p.material_index = 0
        for q in at:
            q.uv = uv[col]
        return ob

    return flat


# --- lower half ----------------------------------------------------------------------------------------


def split_base(base):
    """Sort the closed lower half: what stays, what belongs to the board, the drive, the cover and the screws."""
    drop(take(base, "kplate", "backing", "slotback", "drivebox", "driveback"))
    out = {
        "shutter": take(base, "shutter"),
        "bails": take(base, "bail"),
        "cover": take(base, "d_u_battery"),
        "screws": take(base, "d_u_screw"),
    }
    names = (
        "pflange",
        "dshell",
        "pback",
        "ptongue",
        "pin",
        "pscrew",
        "pslot",
        "dinring",
        "dingroove",
        "dinface",
        "dinpins",
        "board",
        "jackbody",
        "jackring",
        "ring",
        "mdring",
        "mdface",
        "connector",
        "dface",
    )
    out["board"] = take(base, *names)
    for o in take(
        base, "jrecess"
    ):  # the foot of each controller socket belongs to the tray, the rest to the socket on the board
        foot = o.copy()
        foot.data = o.data.copy()
        bpy.context.collection.objects.link(foot)
        lo, hi = span(o, 2)
        for v in o.data.vertices:
            v.co.z = SEAM if v.co.z < (lo + hi) / 2 else hi
        for v in foot.data.vertices:
            v.co.z = lo if v.co.z < (lo + hi) / 2 else SEAM - 0.2
        base.append(foot)
        out["board"].append(o)
    return out


def lower(m, uv, base, flat):
    tray = next(o for o in base if stem(o) == "lower")
    mat = tray.data.materials[0]
    x0, x1, y0, y1 = lay.BAY
    a0, a1, b0, b1 = lay.LATCH
    geo.cut(tray, [geo.box("t", (x1 - x0, y1 - y0, 12), ((x0 + x1) / 2, (y0 + y1) / 2, 0), None, 0)], mat)
    geo.cut(
        tray, [geo.box("t", (a1 - a0 + 0.4, b1 - b0, 1.6), ((a0 + a1) / 2 - 0.2, (b0 + b1) / 2, 1.5), None, 0)], mat
    )
    geo.cut(tray, [geo.cylinder("t", 3.0, 0, 9, "z", None, q, 14) for q in (*case.SCREWS, *lay.CORNER_SCREWS)], mat)
    geo.cut(
        tray, [geo.box("t", (6, 37.1, 6), (197.6, 154.05, 9.8), None, 0)], mat
    )  # room for the rear controller socket
    geo.cut(
        tray, [geo.box("t", (6, 34.0, 6), (197.6, 46.0, 9.8), None, 0)], mat
    )  # and for the front one on its way out
    geo.cut(
        tray, [geo.box("t", (154, 6, 8), (107, 201.5, 8.3), None, 0)], mat
    )  # the rear sockets pass over the rim here, behind the panel
    panel = next(o for o in base if stem(o) == "sockets")
    geo.cut(
        panel, [geo.box("t", (64, 6.4, 2.4), (103, 203.2, 8.2), None, 0)], panel.data.materials[0]
    )  # groove for the edge of the board, behind the holes
    k = bits.Kit(uv)
    # room for the batteries: closed above, open below
    xm, ym, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    top, t = 17.0, 1.4
    p = [geo.box("bay", (w + 2 * t, d + 2 * t, top - FLOOR + 0.2), (xm, ym, FLOOR - 0.2), mat, 0.6, 1)]
    geo.cut(p[0], [geo.box("t", (w, d, top - t), (xm, ym, 0), None, 0)], mat)
    for y, s in ((y0, 1), (y1, -1)):  # contact springs
        k.at(lay.CELLS[0], y + s * 0.25, lay.CELLS[1]).box(9.0, 0.4, 8.6, "steel", z=-4.3)
        k.box(4.4, 1.4, 4.4, "steel", y=s * 0.8, z=-2.2)
    # posts
    post = lambda x, y, z, r=3.6, n=12: p.append(geo.cylinder("post", r, FLOOR - 0.2, z, "z", mat, (x, y), n))  # noqa: E731
    for u, v in lay.SCREWS:
        under = (u, v) in lay.STARS[:-1]  # these go through a tab of the shield
        post(lay.X(u), lay.Y(v), lay.Z0 - (1.3 if under else 0.1), 2.6 if under else 3.6)
    for x, y in lay.CASE_FRONT:
        post(x, y, 10.4, 4.6)
    post(*lay.KEY_POST, 2.6)
    post(-138.6, 82.2, 27.2, 2.6)  # left screw of the keyboard
    for x, y in lay.CORNER_SCREWS:
        post(x, y, 26.0, 4.0)
    for x, y, z in lay.FRAME_FEET[1:]:
        post(x, y, z, 3.0)
    for x, y in lay.EARS:
        post(x, y, 19.2, 4.4)
    for x, y in ((-163.0, 196.4), (-192.8, 106.0)):  # corner posts beside the transformer
        post(x, y, 26.0, 2.6)
    post(-178.0, 20.0, lay.Z0, 2.8)
    rib = lambda x, y, w, d, z: p.append(geo.box("rib", (w, d, z - FLOOR + 0.2), (x, y, FLOOR - 0.2), mat, 0))  # noqa: E731
    rib(-196.2, 158, 1.8, 82, 24.0)
    rib(-131.6, 60, 1.4, 92, 8.0)
    # vents: rows of slits in the floor, dark, as the prints below show them
    for x, y, nx, ny, px, py, w, d in (
        (148.5, 163.5, 9, 3, 6.2, 16.0, 2.6, 13.0),
        (74, 163.5, 9, 3, 6.2, 16.0, 2.6, 13.0),
        (-129.5, 150.5, 6, 8, 7.4, 7.6, 3.0, 4.6),
        (-175, 150.5, 4, 8, 7.4, 7.0, 3.0, 4.4),
        (-183, 60, 4, 6, 5.6, 6.6, 2.6, 4.2),
    ):
        for i in range(nx):
            for j in range(ny):
                k.at(x + (i - (nx - 1) / 2) * px, y + (j - (ny - 1) / 2) * py, FLOOR + 0.03).box(w, d, 0.02, "void")
    # power switch behind its knob, the wires to it and the cord from its grip
    k.at(-187.6, 88.5, FLOOR).box(13.6, 24, 13.4, "black", taper=0.3)
    k.box(9.0, 30, 1.2, "brown", z=0)
    k.at(-198.6, 88.4, 12.6).box(9.4, 5.0, 5.0, "cream")
    for y in (81.0, 96.0):
        k.at(-184.6, y, FLOOR + 13.4).tube([(2.2, 0), (2.2, 1.0), (1.5, 1.6)], "brass", "z", 12)
        k.box(2.6, 0.5, 0.05, "black", z=1.6)
    k.at()
    inside.cable(
        k,
        [
            (-145, 201, 12),
            (-143, 190, 12.4),
            (-141.4, 172, 13),
            (-141, 146, 13),
            (-141, 124, 14),
            (-146, 109, 20.6),
            (-162, 100.5, 21.8),
            (-176, 97.5, 21.4),
            (-184, 96.2, 19.8),
        ],
        2.2,
        "black",
        8,
        5,
    )
    k.at(-141.2, 130, 13.6).tube([(3.2, -2.0), (3.2, 2.0)], "black", "y", 8)  # cable tie
    p.append(k.make("bits_base", m["bits"]))
    return [*base, *p]


def battery_cover(m, decal):
    x0, x1, y0, y1 = lay.BAY
    a0, a1, b0, b1 = lay.LATCH
    g, mat = 0.35, bpy.data.materials["base"]
    pts = [
        (x0 + g, y0 + g),
        (x1 - g, y0 + g),
        (x1 - g, b0 + g),
        (a1 - g, b0 + g),
        (a1 - g, b1 - g),
        (x1 - g, b1 - g),
        (x1 - g, y1 - g),
        (x0 + g, y1 - g),
    ]
    p = [geo.prism("cover", pts, "z", case.BOTTOM, case.BOTTOM + 1.0, mat)]
    for x in (x0 + 3, x1 - 3):  # rims that hold the cells
        p.append(geo.box("rim", (1.2, y1 - y0 - 8, 1.7), (x, (y0 + y1) / 2, case.BOTTOM + 0.9), mat, 0))
    return [*p, *decal]


def case_screws(m, uv, decals, which):
    """Case screws under the front edge and in the rear corners, or the pair that holds the board; each takes its printed recess along."""
    k = bits.Kit(uv)
    spots, top = {
        "front": (case.SCREWS[:3], 14.6),
        "corner": (lay.CORNER_SCREWS, 34.0),
        "board": (case.SCREWS[3:], 20.0),
    }[which]
    own = [o for o in decals if (span(o, 1)[0] > 60) == (which == "board")]
    if which == "corner":  # the closed model has no print for these two: use copies of its others
        for i, (x, y) in enumerate(lay.CORNER_SCREWS):
            o = own[i] = own[i].copy()
            o.data = o.data.copy()
            bpy.context.collection.objects.link(o)
            d = (x - sum(span(o, 0)) / 2, y - sum(span(o, 1)) / 2)
            for v in o.data.vertices:
                v.co.x, v.co.y = v.co.x + d[0], v.co.y + d[1]
        own = own[:2]
    for x, y in spots:
        k.at(x, y, 0).tube([(2.7, 2.0), (2.7, 3.4), (1.6, 4.4)], "steel", "z", 14)
        k.tube([(1.5 if j % 2 else 1.2, 4.2 + j * (top - 4.6) / 14) for j in range(15)] + [(0.3, top)], "steel", "z", 8)
    return [k.make("bits_casescrews", m["bits"]), *own]


# --- upper half -----------------------------------------------------------------------------------------


TIP = -(90 - case.STRIP_A)


def behind(x, deep, h):
    """Place behind the front strip: along it, depth, height on it."""
    a = math.radians(-TIP)
    return (
        x,
        case.STRIP0[0] + deep * math.cos(a) + h * math.sin(a),
        case.STRIP0[1] - deep * math.sin(a) + h * math.cos(a),
    )


LAMP_AT = (
    behind(17.8, 13.4, 8.4),
    behind(4.6, 17.0, 6.0),
)  # where the ribbons leave the lamp board and the switch board


def front_boards(m, uv, rects, flat):
    """Lamp board on three clips and switch board on two screws, behind the dark strip; seen from behind when the lid is off."""
    out = []
    k = bits.Kit(uv, rects)
    here = lambda x, deep, h: k.at(*behind(x, deep, h), 0, 0, TIP)  # noqa: E731
    for pts, deep in ((lay.LED_BOARD, 12.0), (lay.SWITCH_BOARD, 14.8)):
        ob = geo.prism("bits_frontboard", pts, "y", deep, deep + 1.4, m["bits"])
        out.append(flat(geo.move(ob, (0, *case.STRIP0), (TIP, 0, 0)), "ledpcb"))

    def face(x, deep, h):
        """Frame on the rear side of a board: x to the left as seen from behind, y up, z out of the board."""
        here(x, deep, h)
        k.m = k.m @ bits.Matrix.Rotation(-math.pi / 2, 4, "X") @ bits.Matrix.Rotation(math.pi, 4, "Z")

    for name, x, deep, h in (("ledname", 125, 13.42, 25.4), ("swname", -98, 16.22, 24.0)):
        face(x, deep, h)
        k.label(name, 22.0, 2.7)

    def joints(spots, deep):
        for x, h in spots:
            here(x, deep, h).box(1.3, 0.5, 1.3, "tin", z=-0.6)

    joints([(x + s * 1.3, 19.5) for x in lay.LEDS for s in (-1, 1)], 13.6)
    joints([(68.4, 18.6), (72.0, 18.6), *((8.6 + 2.3 * i, 22.0) for i in range(9))], 13.6)
    joints([(-27.6 + 2.3 * i, 26.0) for i in range(6)], 16.4)
    joints(
        [(x, 12.4) for x in (-92, -89, -86, -64, -61, -58, -29, -25, -21, -17, -13)]
        + [(-122, 19.8), (-118, 19.8), (-4, 16), (2, 16), (-4, 22), (2, 22)],
        16.4,
    )
    for x in lay.LEDS:  # lamps, microphone, slider, switch and push button on the front side
        here(x, 9.4, 18.0).box(4.4, 5.0, 4.4, "white", z=-1.0)
    here(70.4, 8.6, 18.6).tube([(4.6, 3.3), (4.6, -3.3)], "steel", "y", 18)
    here(-75.4, 11.0, 9.0).box(38, 7.4, 6.4, "steel")
    here(-21.0, 11.0, 8.4).box(17, 7.4, 8.0, "steel")
    here(-3.0, 11.0, 14.6).box(9, 7.4, 9.0, "black")
    here(-119.0, 10.0, 18.0).box(5.0, 9.4, 5.0, "white")
    # the switch board's ribbon, laid along it to the middle of the machine
    here(-8.8, 16.6, 6.0).box(38.0, 0.5, 11.0, "flat")
    for x in (46.5, 102.0, 163.0):  # clips of the strip, hooked over the board
        here(x, 13.0, 15.6).box(2.6, 3.4, 1.8, "black")
        here(x, 14.3, 17.0).box(2.6, 1.2, 1.6, "black")
    for x in (-87.9, -19.2):
        face(x, 16.2, 18.7)
        k.screw(2.5, 0, 1.5)
    return [*out, k.make("bits_lid", m["bits"])]


def upper(m, uv, rects, top, flap, flat):
    mat = bpy.data.materials["case"]
    rear = next(o for o in top if stem(o) == "rear")
    # a rib inside the moulding, never seen on the closed machine, stands where the drive goes
    geo.cut(rear, [geo.box("t", (5.6, 4.0, 45), (199.6, 140.2, 11), None, 0)], mat)
    hump = next(o for o in top if stem(o) == "hump")
    geo.cut(hump, [geo.box("t", (4.0, 50, 47.5), (201.3, 118, 2), None, 0)], mat)  # way for the drive's flap
    deck = next(o for o in top if stem(o) == "deck")
    geo.cut(deck, [geo.box("t", (5, 4, 30), (199.4, 95.6, 11), None, 0)], mat)  # hidden corner behind the hump
    p = []
    for x, y in case.SCREWS[:3]:
        z = case.deck_z(y) - 3.6
        p.append(geo.cylinder("post", 3.0, 11.6, z, "z", mat, (x, y), 12))
    # shaft under the flap: guides a cartridge to the upper slot
    shaft = geo.box("bits_shaft", (119, 27.4, 18.4), (-46, 164.4, 43.2), m["bits"], 0)
    geo.cut(shaft, [geo.box("t", (116.4, 24.8, 30), (-46, 164.4, 44.6), None, 0)], m["bits"])
    geo.cut(
        shaft, [geo.box("t", (84, 12.4, 30), (lay.X(lay.SLOT[0]), lay.Y(lay.SLOT[1]) - 0.6, 30), None, 0)], m["bits"]
    )
    shaft.data.materials.clear()
    shaft.data.materials.append(mat)
    for q in shaft.data.polygons:
        q.material_index = 0
    p.append(shaft)
    for x, y in lay.CORNER_SCREWS:
        p.append(geo.cylinder("post", 3.0, 26.4, 62.0, "z", mat, (x, y), 12))
    p += front_boards(m, uv, rects, flat)
    return [*top, *flap, *p]


# --- plugs ------------------------------------------------------------------------------------------------


def plugs(m, uv):
    out = {}
    k = out["plug_lamps"] = bits.Kit(uv)
    for u, v, w, n in lay.LAMP_PLUGS:
        k.at(lay.X(u), lay.Y(v), ZB + 2.0).box(w - 2.2, 3.8, 8.0, "white", taper=0.2)
    k = out["plug_power"] = bits.Kit(uv)
    u, v = lay.POWER_IN
    k.at(lay.X(u), lay.Y(v), ZB + 2.2).box(11.6, 6.6, 10.4, "white", taper=0.2)
    k = out["plug_battery"] = bits.Kit(uv)
    u, v = lay.BATTERY_IN
    k.at(lay.X(u), lay.Y(v), ZB + 2.0).box(2.8, 6.8, 6.4, "white", taper=0.2)
    k = out["plug_drive"] = bits.Kit(uv)
    u, v, w = lay.FLEX
    k.at(lay.X(u), lay.Y(v), ZB + 4.9).box(w - 2.4, 0.5, 6.0, "flat", y=0.6)
    k.box(w - 2.4, 0.7, 2.2, "flatblue", y=0.6, z=0.6)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def leads(home):
    """Loose leads, drawn by the player from part to part."""
    H = lambda x, y, z: (x + home[0], y + home[1], z + home[2])  # noqa: E731
    E, X, Y = op.end, lay.X, lay.Y
    out = []
    for (u, v, w, n), at in zip(lay.LAMP_PLUGS, LAMP_AT, strict=True):
        s = (w - 4) / (n - 1)
        out.append(
            {
                "wires": ["#9a9ca0"] * n,
                "r": 0.5,
                "flat": True,
                "reach": [30, 26],
                "a": E("panel_top", H(*at), (0, 1, -0.35), (s, 0, 0)),
                "b": E("plug_lamps", H(X(u), Y(v), ZB + 9.9), (0, -0.1, 1), (s, 0, 0)),
            }
        )
    u, v = lay.POWER_IN
    x1, cy = lay.TRAFO[1], (lay.TRAFO[2] + lay.TRAFO[3]) / 2
    out.append(
        {
            "wires": ["#e8b81c", "#e4e0d4", "#e8b81c"],
            "r": 1.05,
            "reach": [16, 20],
            "a": E("transformer", H(x1 + 17.2, cy + 6, 46), (0.7, 0, 0.7), (0, 8, 0)),
            "b": E("plug_power", H(X(u), Y(v), ZB + 12.4), (0, 0, 1), (3.96, 0, 0)),
        }
    )
    out.append(
        {
            "wires": ["#285cb0", "#e4e0d4"],
            "r": 1.2,
            "a": E("transformer", H(x1 + 15.0, cy - 15, 38), (0.5, -0.6, -0.4), (0, 4, 0)),
            "b": E("base", H(-181, 88.5, FLOOR + 14), (0.7, 0, 0.6), (0, 6, 0)),
        }
    )
    u, v = lay.BATTERY_IN
    out.append(
        {
            "wires": ["#c4202c", "#285cb0"],
            "r": 0.7,
            "reach": [9, 9],
            "a": E("base", H(lay.BAY[1] + 1.2, 44, 14.6), (1, 0.5, 0), (0, 3, 0)),
            "b": E("plug_battery", H(X(u) - 1.4, Y(v), ZB + 5.8), (-1, 0, 0.1), (0, 5, 0)),
        }
    )
    u, v, w = lay.FLEX
    n = 24
    fx, fy, fz = units.FFC
    out.append(
        {
            "wires": ["#ced2d8"] * n,
            "r": 0.14,
            "flat": True,
            "reach": [20, 18],
            "a": E("drive", H(fx - 2.4, fy, fz + 0.4), (-1, 0, -0.1), (0, -1.25, 0)),
            "b": E("plug_drive", H(X(u), Y(v) + 0.6, ZB + 10.6), (0, 0, 1), (1.25, 0, 0)),
        }
    )
    return out


# --- the whole ------------------------------------------------------------------------------------------------


def open_kit(a, arts):
    from machines import fsa1gt as machine

    c, home = op.closed(machine.build(a, arts), "system", "keys", "cables"), machine.AT_PC
    base, keys, wires, top, flap = (
        place(c[n], tuple(-q for q in home)) for n in ("system", "keys", "cables", "panel_top", "panel_slot")
    )
    cord = take(wires, "cord")
    drop(wires)
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, {k: (tuple(v[0]), v[1]) for k, v in arts["in"].items()}
    uv |= {"smdc": uv["smd"], "smdr": uv["smddark"], "tin": uv["pin"]}
    flat = painter(m, uv)
    own = split_base(base)
    ic = pcb.chips(m, uv, rects)
    obs = {
        "base": lower(m, uv, base, flat), "battery_cover": battery_cover(m, own["cover"]), "batteries": units.batteries(m, uv, rects), "screws_case": case_screws(m, uv, own["screws"], "front"), "screws_corner": case_screws(m, uv, own["screws"], "corner"), "screws_rear": case_screws(m, uv, own["screws"], "board"),
        "panel_top": upper(m, uv, rects, top, flap, flat), "keyboard": [*keys, *units.keyboard_base(m, uv, flat)], "drive": [*units.drive(m, uv, rects), *own["shutter"]], "drive_frame": units.drive_frame(m, uv, flat), "shield": units.shield(m, uv, flat),
        "transformer": units.transformer(m, uv, rects), "screws_board": pcb.screws(m, uv), "clips_printer": own["bails"], "cable_mains": cord, **plugs(m, uv),
        "mainboard": [pcb.board(m, uv), ic.pop("").make("bits_logic", m["bits"]), *pcb.loose(m, uv, rects, flat), *own["board"]],
        **{n: [k.make("bits_" + n, m["bits"])] for n, k in ic.items()},
    }  # fmt: skip
    for g in obs.values():
        place(g, home)
    return {
        "parts": parts(obs, home), "steps": lay.STEPS, "replaces": ["system", "keys"], "at": (0, 0, 0), "cables": leads(home),
        "motions": [op.move(1, (0, 0, 118), (0, 0.25)), op.move(3, (0, 0, -118), (0, 0.22))],
    }  # fmt: skip


def parts(obs, home):
    P, go = op.Part, op.move
    hx, hy, hz = home
    side, back = (1, 0, 0), (hx, hy + 207, hz + 40)
    down = go(3, (0, 0, 118), (0, 0.22))  # what already lies on the desk stays there while the machine comes down
    dx0, dx1, dy0, dy1, dz0, dz1 = lay.DRIVE
    mid = (hx + (dx0 + dx1) / 2, hy + (dy0 + dy1) / 2, hz + (dz0 + dz1) / 2)
    off = go(5, (0, 0, 120), (0.15, 0.5)), go(5, (176, 0, 0), (0.45, 0.85)), go(5, (0, -10, -92), (0.75, 1))
    out = [
        go(7, (0, -5.8, 0), (0.1, 0.2)),
        go(7, (-7.6, 0, 0), (0.2, 0.3)),
        go(7, (0, -5.1, 0), (0.3, 0.4)),
        go(7, (0, 0, 130), (0.4, 1)),
    ]

    def up(z, a=0.0, b=1.0):
        return [go(8, (0, 0, z), (a, b))]

    M = "mainboard"
    return [
        P("base", "Lower case", obs["base"], ao=(1024, 1024), note="A plain tray. The power switch, the panel round the rear sockets and the collar of the rear cartridge slot stay on it."),
        P("cable_mains", "Mains cord", obs["cable_mains"], parent="base", note="Brings the mains voltage to the built-in power supply."),
        P("battery_cover", "Battery cover", obs["battery_cover"], [go(1, (0, 0, -60), (0.25, 0.5)), go(1, (-112, -40, 0), (0.45, 0.8)), go(1, (0, 0, -57), (0.75, 1)), down], note="It opens from below, so the batteries can be changed without opening the case."),
        P("batteries", "Backup batteries", obs["batteries"], [go(1, (0, 0, -40), (0.45, 0.68)), go(1, (-80, -40, 0), (0.64, 0.92)), go(1, (0, 0, -81), (0.84, 1)), down], note="Two AAA cells in line. They keep the 32 KB of backed-up memory alive when the machine is off."),
        P("screws_case", "Front case screws", obs["screws_case"], [go(2, (0, 0, -46), (0, 0.5)), go(2, (0, -50, 0), (0.45, 0.85)), go(2, (0, 0, -70), (0.8, 1)), down], note="Three short screws under the front edge."),
        P("screws_corner", "Rear case screws", obs["screws_corner"], [go(2, (0, 0, -46), (0, 0.5)), go(2, (0, -302, 0), (0.45, 0.85)), go(2, (0, 0, -70), (0.8, 1)), down], note="Two longer ones in the rear corners. These five hold the two halves of the case together."),
        P("screws_rear", "Slot screws", obs["screws_rear"], [go(2, (0, 0, -46), (0, 0.5)), go(2, (24, -280, 0), (0.45, 0.85)), go(2, (0, 0, -70), (0.8, 1)), down], note="These two do not hold the case: they fix the main board beside the cartridge slots, and could stay until the board comes out."),
        P("panel_top", "Upper case", obs["panel_top"], [go(3, (0, 0, 118), (0.22, 0.55)), go(3, (0, 46, 0), (0.5, 0.75)), op.hinge(3, back, side, -104, (0.55, 1))], ao=(2048, 2048), note="Lifts off with two small boards behind the dark strip: the lamp board on three clips, the switch board on two screws. The box under the flap guides a cartridge into the upper slot."),
        P("plug_lamps", "Lamp board plugs", obs["plug_lamps"], [go(3, (0, 0, 40), (0.2, 0.34)), go(3, (0, 0, 70), (0.34, 0.62)), go(3, (6, 46, 66), (0.55, 1))], note="They join the small board of the lamps to the main board."),
        P("keyboard", "Keyboard", obs["keyboard"], [go(4, (0, 0, 70), (0, 0.45)), go(4, (0, -215, 0), (0.35, 0.85)), go(4, (0, 0, -62), (0.75, 1))], ao=(2048, 1024), planar=("keyw", "keyg"), note="88 keys on a black frame, closed from below by a steel plate. Three screws hold it, and two film tails plug into the main board under the number pad."),
        P("drive", "Disk drive", obs["drive"], [*off, go(9, (0, 0, 96), (0, 0.45)), op.hinge(9, mid, (0, math.cos(math.radians(30)), math.sin(math.radians(30))), 180, (0.4, 1))], ao=(1024, 512), note="3.5 inch, 720 KB, made by Matsushita. A rubber belt turns the disk, so an old drive often needs a new belt."),
        P("plug_drive", "Drive lead", obs["plug_drive"], [go(5, (0, 0, 26), (0, 0.14)), go(5, (0, 0, 94), (0.15, 0.5)), go(5, (176, 0, 0), (0.45, 0.85)), go(5, (22, -10, -73), (0.75, 1)), go(9, (0, -80, 30), (0, 0.3)), go(9, (232, 0, 1), (0.25, 0.75)), go(9, (0, 80, 0), (0.75, 1))], note="Joins the disk drive to the main board."),
        P("drive_frame", "Drive frame", obs["drive_frame"], list(off), note="Steel tray on four screws that carries the drive over the main board. The small spring at its front corner earths the keyboard."),
        P("transformer", "Mains transformer", obs["transformer"], [go(6, (0, 0, 70), (0.2, 0.6)), go(6, (-104, 0, 0), (0.5, 0.88)), go(6, (0, -20, -66), (0.78, 1))], note="Turns 100 V mains into low voltage. The rest of the power supply sits on the main board."),
        P("plug_power", "Power plug", obs["plug_power"], [go(6, (0, 0, 44), (0, 0.2)), go(6, (0, 0, 40), (0.2, 0.6)), go(6, (-104, 0, 0), (0.5, 0.88)), go(6, (24, -56, -66), (0.78, 1))], note="Brings the voltages of the power supply to the main board."),
        P("plug_battery", "Battery plug", obs["plug_battery"], [go(6, (0, 0, 14), (0, 0.2)), go(6, (-12, 0, 0), (0.2, 0.4))], note="Joins the batteries that keep the memory alive when the power is off."),
        P("shield", "Shield plate", obs["shield"], parent="base", note="Steel sheet under the main board. Its three raised tabs sit on the posts of the front case screws."),
        P(M, "Main board", obs[M], out, ao=(2048, 2048), note="Marked DFUP0466ZAUa. Voltage regulators, sockets and the upper cartridge slot all sit on it; some 240 small parts are on its lower side."),
        P("screws_board", "Board screws", obs["screws_board"], [go(7, (0, 0, 24), (0, 0.1))], M, note="They hold the main board to the lower case."),
        P("clips_printer", "Printer socket clips", obs["clips_printer"], [go(7, (0, 26, 0), (0, 0.1))], M, note="Wire clips that hold the printer plug."),
        P("ic_cpu", "R800 processor", obs["ic_cpu"], up(34, 0, 0.8), M, note="ASCII's 16-bit processor, which understands Z80 code. It gave the MSX turbo R its name and its speed."),
        P("ic_system", "S1990 system controller", obs["ic_system"], up(34, 0.05, 0.85), M, note="Links the two processors to the rest of the machine; only one of them runs at a time."),
        P("ic_engine", "T9769C MSX-ENGINE", obs["ic_engine"], up(34, 0.1, 0.9), M, note="Made by Toshiba. It holds a Z80 compatible processor for older MSX programs, and a sound generator."),
        P("ic_vdp", "V9958 video processor", obs["ic_vdp"], up(36, 0.05, 0.9), M, note="Yamaha's picture chip, the same as in the MSX2+."),
        P("ic_fm", "YM2413 sound chip", obs["ic_fm"], up(30, 0.15, 0.95), M, note="FM synthesis with nine voices, known on the MSX as MSX-MUSIC."),
        P("ic_fdc", "Disk controller", obs["ic_fdc"], up(34, 0.1, 0.9), M, note="Toshiba TC8566AF."),
        P("ic_rom", "ROM chips", obs["ic_rom"], up(36, 0.1, 0.95), M, note="One is marked PROG, the other FNT/DIC: letter shapes and the word processor's dictionary. Two places beside them are empty."),
        P("ram_main", "512 KB main memory", obs["ram_main"], up(28, 0.15, 1), M, note="Four Fujitsu chips. The sister model FS-A1ST has 256 KB."),
        P("ram_video", "128 KB video memory", obs["ram_video"], up(28, 0.2, 1), M, note="Four Fujitsu chips for the picture."),
        P("ram_backup", "32 KB backed-up memory", obs["ram_backup"], up(28, 0.2, 1), M, note="Keeps its contents as long as the two batteries last."),
    ]  # fmt: skip
