"""The Atari 800XL comes apart: lid with keyboard and bezel, the board between its two shields, and the parts on it.

Order of the field service manual FD100740 (June 1985): six screws from below, tip the cover up by its left side,
disconnect the keyboard ribbon, four board screws, lift the front of the board and take it out. Sources, and what is
only estimated: atari800xl.sources.md, "Inside". The board and what sits on it: atari800xl_inside.py.
"""

import math

import geo
import keyboard as kb
import openable as op
import pipeline as pl
from commodore import swatch
from machines import atari800xl as closed
from machines import atari800xl_art as prints
from machines import atari800xl_case as case
from machines import atari800xl_inart as inart
from machines import atari800xl_inside as ins
from machines import atari800xl_layout as lay
from machines.atari800xl_layout import X, Y

try:
    from mathutils import Vector
except ImportError:
    Vector = None

STEPS = ["Pull off the expansion port cover", "Lift the computer and remove the six screws", "Raise the left side of the lid",
         "Unplug the keyboard ribbon and lift the lid off", "Take the keyboard, bezel and cartridge door out of the lid",
         "Remove the four board screws and lift the board out", "Take off the metal shields", "Lift off the RF modulator and the cartridge guide",
         "Pull the chips", "Take the connectors off the board"]  # fmt: skip
PCB = -9.5  # solder side of the keyboard's board, under the plane the keys stand on
EARS = ((-171.6, 113.0), (-171.0, 38.0), (166.0, 113.0), (127.5, 36.5))


def open_art(a):
    return inart.artwork(a)


def materials(a):
    """The closed machine's own plastics and aluminium, and three pictures and a sheet metal of the inside."""
    return {
        **{n: geo.bpy.data.materials[n] for n in ("case", "alu", "plate", "socket")},
        "board": pl.material("board", "#ffffff", 0.45, tex=f"{a}/atari800xl_board.png"),
        "boardback": pl.material("boardback", "#ffffff", 0.45, tex=f"{a}/atari800xl_back.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/atari800xl_inside.png"),
        "tin": pl.material("steel_dull", "#7c7f7d", 0.62, 0.8),
        "modtin": pl.material("modtin", "#b6b8b4", 0.4, 0.85),
    }


def middle(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [(min(q[i] for q in v) + max(q[i] for q in v)) / 2 - closed.AT_PC[i] for i in range(3)]


def tilt(o):
    return kb.tilt_onto(o, case.TILT, closed.KEY_Y, case.deck(closed.KEY_Y) - closed.SINK)


def flat_y(y):
    """Distance from the rear edge of the keys along the slope, for a y of the case."""
    return (y - closed.KEY_Y) / math.cos(math.radians(case.TILT))


def line(y):
    """Parting line between the cream moulding and the charcoal bezel."""
    return 24.4 + (y - 4) * (48.5 - 24.4) / (case.DECK_Y - 4)


# --- lower half ----------------------------------------------------------------------------------


def base_extra(m):
    """Screw bosses, the posts that carry the board and the ribs along the sides."""
    p = []
    for x, y in case.SCREWS:
        r, z0, z1 = (
            (3.6, 2.4, 4.5) if abs(x) < 100 else (3.2, 2.0, 4.5)
        )  # all stay below the board, which slides over them
        lp = [geo.xy(ins.ring(x, y, a), z) for a, z in ((r, z0), (r, z1), (1.4, z1), (1.4, z0 + 1))]
        p.append(geo.loft("boss", lp, m["case"], False, True))
    for i, (px, py) in enumerate(lay.SCREWS):
        x, y = X(px), Y(py)
        p.append(geo.cylinder("post", 2.8, 2.2, 4.4 if i < 3 else 5.2, "z", m["case"], (x, y), 14))
    for s in (-1, 1):
        for y in (58.0, 160.0):
            p.append(geo.box("rib", (1.4, 1.4, 15.0), (s * 187.1, y, 3.4), m["case"], 0))
    for y in (30.0, 176.0):  # the board rests on these along its long free edges
        p.append(geo.box("rib", (8.0, 1.6, 2.8), (178.0, y, 2.4), m["case"], 0))
    return p


def case_screws(m):
    k = ins.kit()
    for x, y in case.SCREWS:
        k.at(x, y, 2.5).tube([(1.6, 0), (1.6, 12.0), (0.4, 14.0)], "pin", "z", 10)
    return [k.make("bits_screws", m["bits"])]


# --- upper half ----------------------------------------------------------------------------------


def lid_extra(m):
    """Posts, and the cream frame under the bezel that carries the keyboard."""
    p = []

    def slab(x0, x1, y0, y1):
        z0, z1 = line(y0) - 0.1, line(y1) - 0.1
        return geo.prism("shelf", [(y0, z0 - 2.0), (y1, z1 - 2.0), (y1, z1), (y0, z0)], "x", x0, x1, m["case"])

    p += [slab(-186.5, 186.5, 4.4, 20.6), slab(-186.5, -175.6, 20.6, 130.0), slab(176.0, 186.5, 20.6, 130.0)]
    rear = [
        (129.6, line(129.6) - 2.1),
        (133.4, line(133.4) - 2.1),
        (133.4, 51.6),
        (131.6, 51.6),
        (131.6, line(131.6) - 0.1),
        (129.6, line(129.6) - 0.1),
    ]
    p.append(geo.prism("shelf", rear, "x", -186.5, 186.5, m["case"]))
    k = ins.kit()
    for x, y in case.SCREWS:
        top, low = 51.7 if y > 100 else line(y) - 1.6, 4.7
        p.append(
            geo.loft(
                "post",
                [
                    geo.xy(ins.ring(x, y, r), z)
                    for r, z in ((1.4, 26.0 if y > 100 else 21.0), (1.4, low), (3.2, low), (3.6, 13.0), (4.4, top))
                ],
                m["case"],
                True,
                False,
            )
        )
        if y > 100:
            s = math.copysign(1, x)
            p.append(geo.box("rib", (8.0, 1.4, 20.0), (x + s * 6.0, y - 2.0, 31.0), m["case"], 0))
            p.append(geo.box("rib", (1.4, 8.0, 20.0), (x - s * 1.0, y + 6.0, 31.0), m["case"], 0))
    for x, y in ((123, 12), (0.5, 12), (-153, 12), (-181, 76)):  # screws with washers that hold the bezel
        k.at(x, y, line(y) - 2.15, 0, 180).tube([(4.0, 0), (4.0, 0.6)], "plate", "z", 16)
        k.screw(2.6, 0.6, 1.6)
    for x, y in EARS:
        p.append(
            geo.loft(
                "post",
                [geo.xy(ins.ring(x, y, r), z) for r, z in ((3.2, case.deck(y) - 9.2), (3.6, line(y) - 1.4))],
                m["case"],
                True,
                False,
            )
        )
    for i in range(5):  # clips of the bezel along the cream field
        k.at(-150 + 76 * i, 135.6, 46.6).box(12.0, 2.4, 4.6, "black", floor=True)
    p.append(k.make("bits_lid", m["bits"]))
    return p


def bezel_lip(m, plate):
    """Black lip round the opening for the keys (the rim of the closed machine's key plate) and beside the function keys."""
    pts = [
        (-167.0, 44.2),
        (-110.9, 44.2),
        (-110.9, 26.7),
        (62.9, 26.7),
        (62.9, 44.2),
        (123.1, 44.2),
        (123.1, 118.9),
        (-167.0, 118.9),
    ]
    tool = tilt(geo.prism("t", [(x, flat_y(y)) for x, y in pts], "z", -20, 20, None))
    geo.move(tool, closed.AT_PC)
    geo.cut(plate, [tool])
    k = ins.kit()
    for x0, x1, y0, y1 in (
        (142.0, 146.45, 5.0, 131.9),
        (165.9, 167.2, 5.0, 131.4),
        (146.3, 165.9, 24.4, 26.8),
        (146.3, 165.9, 118.7, 119.7),
        (141.6, 167.2, 130.75, 131.7),
    ):
        k.at((x0 + x1) / 2, (flat_y(y0) + flat_y(y1)) / 2, 0).box(
            x1 - x0, flat_y(y1) - flat_y(y0), 5.3 if y0 > 130 else 4.6 if x1 < 147 else 3.0, "black", z=-5.4, floor=True
        )
    for (ax, ay), (bx, by) in zip(
        pts, pts[1:] + pts[:1], strict=True
    ):  # skirt that shuts the gap to the keyboard's board
        ay, by = flat_y(ay), flat_y(by)
        nx, ny = (0, -1 if bx > ax else 1) if ay == by else (1 if by > ay else -1, 0)
        k.at((ax + bx) / 2 + nx * 0.5, (ay + by) / 2 + ny * 0.5, 0).box(
            max(1.0, abs(bx - ax)), max(1.0, abs(by - ay)), 3.8, "black", z=-6.2, floor=True
        )
    return tilt(k.make("bits_lip", m["bits"]))


def square_off(o):
    """The closed machine's round sockets end in a disc wider than their block; here it is no wider than the block."""
    cx = middle(o)[0]
    for v in o.data.vertices:
        q = o.matrix_world @ v.co
        dx, dz = q.x - closed.AT_PC[0] - cx, q.z - closed.AT_PC[2] - middle(o)[2]
        r = math.hypot(dx, dz)
        if r > 9.0:
            q.x += dx * (8.1 / r - 1)
            q.z += dz * (8.1 / r - 1)
            v.co = o.matrix_world.inverted() @ q


def cartridge_door(m, flaps):
    """Two spring flaps on rods between a pair of aluminium brackets, seen from inside the lid."""
    p = list(flaps)
    k = ins.kit()
    for s in (-1, 1):
        p.append(geo.box("bracket", (11.4, 33.0, 2.2), (s * 45.8, 155.6, 49.3), m["alu"], 0.3, 1))
        for y in (141.6, 169.6):
            k.at(s * 46.2, y, 49.3, 0, 180).screw(2.7, 0, 1.7)
    for y in (140.4, 170.6):
        p.append(geo.cylinder("rod", 1.7, -40.6, 40.6, "x", m["alu"], (y, 48.0), 12))
        k.at(0, y, 48.0).tube(
            [(2.1, -5), *((2.4 if i % 2 else 2.0, -5 + i * 0.7) for i in range(1, 14)), (2.1, 5)], "pin", "x", 10
        )
        k.wire([(5, 0, 2.0), (8, 5 if y < 150 else -5, 1.6), (9, 10 if y < 150 else -10, 1.4)], 0.3)
    return [*p, k.make("bits_door", m["bits"])]


def keyboard(m, function_keys):
    """Brown board with 56 switches in two zinc rails, and the small board with the five function keys and the lamp."""
    x0, x1, y0, y1 = inart.KB
    k = ins.kit()
    k.at().box(x1 - x0, y1 - y0, 1.6, "brown", x=(x0 + x1) / 2, y=(y0 + y1) / 2, z=PCB)
    k.quad([(x1, y0, PCB), (x0, y0, PCB), (x0, y1, PCB), (x1, y1, PCB)], "keyback")
    k.box(33.0, y1 - y0, 1.6, "brown", x=157.6, y=(y0 + y1) / 2, z=PCB)
    k.box(33.0, y1 - y0, 0.02, "mask", x=157.6, y=(y0 + y1) / 2, z=PCB - 0.03, floor=True)
    k.box(15.0, 84.0, 3.0, "black", x=157.0, y=-43, z=PCB - 3.0, floor=True)
    for a0, a1, b0, b1 in (
        (-167.8, 123.4, 43.4, 123.0),
        (-110.0, 62.0, 27.4, 44.0),
        (146.0, 166.0, 24.0, 123.0),
    ):  # dark sheet under the keys
        k.box(
            a1 - a0,
            flat_y(b1) - flat_y(b0),
            0.3,
            "black",
            x=(a0 + a1) / 2,
            y=(flat_y(b0) + flat_y(b1)) / 2,
            z=PCB + 1.62,
        )
    for q in prints.keys():
        x, y = q.x + q.w / 2, -(q.y + q.h / 2)
        k.at(x, y, PCB + 1.6).box(18.2, 18.2, 6.2, "black", taper=0.8)
        k.box(6.0, 6.0, 4.0, "stem", z=6.2, taper=0.4)
        if q.w > 60:
            for s in (-1, 1):
                k.box(5.0, 5.0, 8.0, "black", x=s * 70)
    for i in range(5):
        y = flat_y(118.4 - 18.5 * i - 8.6)
        k.at(156.2, y, PCB + 1.6).box(15.0, 14.6, 5.6, "black", taper=0.6)
        k.box(6.0, 6.0, 2.2, "stem", z=5.6)
    k.at(173.4, flat_y(25.4), PCB + 1.6).tube([(1.6, 0), (1.6, 4.4), (1.1, 5.6), (0.4, 6.0)], "led", "z", 12)
    # rails folded round the front and rear edge
    for a, b in ((-173.0, 133.6), (135.4, 174.0)):
        for y, s in ((y1, 1), (y0, -1)):
            mid, ln = (a + b) / 2, b - a
            k.at(mid, y, 0).box(ln, 0.9, 6.4, "zinc", y=s * 0.45, z=PCB - 1.3, floor=True)
            k.box(ln, 7.4, 0.9, "zinc", y=-s * 3.0, z=PCB - 1.3, floor=True)
            k.box(ln, 3.0, 0.9, "zinc", y=-s * 0.6, z=PCB + 4.2, floor=True)
    for x in (-160, -30, 122):  # where the rails hold the board
        for y in (y1 - 4.0, y0 + 4.0):
            k.at(x, y, PCB + 1.6).screw(2.2, 0, 1.3)
            k.at(x, y, PCB - 1.3, 0, 180).tube([(1.3, 0), (0.9, 0.5)], "brass", "z", 8)
    for x, y in EARS:
        v = flat_y(y)
        k.at(x, v, PCB - 1.3).box(13.0, 15.0, 1.0, "zinc", floor=True)
        k.at(x, v, PCB - 1.3, 0, 180).screw(3.2, 0, 1.8)
    k.at(98.5, -46.5, PCB - 1.6).box(8.2, 60.0, 1.6, "foam", floor=True)
    for i in range(24):  # leads of the ribbon
        k.at(123, -17 - i * 2.54, PCB, 0, 180).tube([(1.0, 0), (0.4, 1.3)], "solder", "z", 6)
    return [tilt(k.make("bits_keyboard", m["bits"])), *function_keys]


def ribbon_end(m):
    """Stiff end of the ribbon: 24 bare leads that push into header J8."""
    k = ins.kit()
    x, y = X(lay.KEYS[0]), Y(lay.KEYS[1])
    k.at(x, y, 17.4).box(0.9, 61.6, 7.0, "ribbon", floor=True)
    for i in range(24):
        k.at(x, y + (i - 11.5) * 2.54, 12.4).box(0.5, 0.8, 5.0, "pin", floor=True)
    return [k.make("bits_ribbon", m["bits"])]


# --- the kit -------------------------------------------------------------------------------------


def sort(c):
    """The closed machine's own objects, by the part they belong to."""
    g = {
        n: []
        for n in ("base", "screws", "side", "rear", "phono", "bus", "ways", "lid", "bezel", "flaps", "function", "drop")
    }
    for o in c["system"]:
        n = o.name.split(".")[0]
        if n in ("djoy", "djoyfloor") or (n == "pin" and middle(o)[0] > 180):
            to = "side"
        elif n in ("pin", "sio", "siofloor", "din", "dincore", "dinkey", "contact", "contactpin", "rocker"):
            to = "rear"
        else:
            to = {"screw": "screws", "cross": "screws", "sleeve": "phono", "insul": "phono", "bore": "phono", "shield": "bus", "lug": "bus",
                  "way": "ways", "board": "drop", "modulator": "drop"}.get(n, "base")  # fmt: skip
        g[to].append(o)
    for o in c["panel_top"]:
        n = o.name.split(".")[0]
        if n == "alu":
            to = "function" if 28 < middle(o)[1] < 118 else "bezel"
        else:
            to = {"flapfront": "flaps", "flaprear": "flaps", "upper": "lid", "ledge": "lid", "p_badge": "lid"}.get(n, "bezel")
        g[to].append(o)
    for o in c["panel_keys"]:
        g.setdefault("lip" if o.name.startswith("keyplate") else "keys", []).append(o)
    return g


CHIPS = {
    "ic_cpu": ("6502C processor", 42, "Atari's own version of the 6502, with a pin that lets ANTIC stop it."),
    "ic_antic": (
        "ANTIC display processor",
        34,
        "Reads its own program from memory and fetches the picture line by line.",
    ),
    "ic_gtia": (
        "GTIA graphics chip",
        42,
        "Adds the colours and the sprites, called players and missiles. This is the PAL version.",
    ),
    "ic_pokey": ("POKEY sound chip", 34, "Four sound channels, the keyboard and the peripheral port."),
    "ic_pia": ("PIA", 42, "Reads the joysticks and switches the memory banks."),
    "rom_os": ("Operating system ROM", 34, "16 KB."),
    "rom_basic": ("BASIC ROM", 42, "Atari BASIC, 8 KB."),
    "ram": ("64 KB RAM", 26, "Eight chips of 64 kilobits."),
    "ic_logic": (
        "Memory manager and support logic",
        18,
        "The largest one decides which memory chip answers to each address.",
    ),
}


def open_kit(a, arts):
    ins.COL.update(arts["in_uv"])
    ins.RECTS.update(arts["in"])
    at = lambda x, y, z: tuple(q + d for q, d in zip((x, y, z), closed.AT_PC, strict=True))  # noqa: E731
    c = op.closed(closed.build(a, arts), "system", "keys")
    g = sort(c)
    m = materials(a)
    for o in g["drop"]:
        geo.bpy.data.objects.remove(o)
    sheet = [o for o in g["bus"] if o.name.startswith("shield")]
    for o in sheet:
        o.data.materials.clear()
        o.data.materials.append(m["tin"])
    # the shield of the expansion port passes through the step of the floor when the board slides forward
    for o in g["base"]:
        if o.name.split(".")[0] in ("lower", "field"):
            geo.cut(o, [geo.box("t", (84.0, 12.0, 5.0), at(48.0, 193.2, -1.5), None, 0)])
    for o in g["rear"]:
        if o.name.split(".")[0] == "din":
            square_off(o)
    new = {
        "base": base_extra(m), "screws": case_screws(m), "lid": lid_extra(m), "door": cartridge_door(m, []), "keyboard": keyboard(m, []),
        "ribbon": ribbon_end(m), "top": ins.shield_top(m), "bottom": ins.shield_bottom(m), "bus": ins.shield_bus(m), "board": ins.mainboard(m),
        "guide": ins.cartridge_guide(m), "mod": ins.modulator(m), "side": ins.side_connectors(m), "rear": ins.rear_connectors(m), "bscrews": ins.board_screws(m),
        "lip": [bezel_lip(m, g["lip"][0])],
        **ins.chips(m),
    }  # fmt: skip
    for obs in new.values():
        for o in obs:
            geo.move(o, closed.AT_PC)
    swatch([o for obs in new.values() for o in obs], arts["swatch"], m["plate"])

    P, up, turn = op.Part, op.move, op.hinge
    edge, y_axis, back, x_axis = at(190.0, 0, 21.0), (0, 1, 0), at(0, 205.7, 15.0), (1, 0, 0)
    lift = [
        up(3, (0, 0, 5), (0, 0.15)),
        turn(3, edge, y_axis, 46, (0.1, 1)),
        turn(4, edge, y_axis, -46, (0.15, 1)),
        up(4, (0, 0, 226), (0, 0.85)),
    ]
    away = [*lift, up(5, (0, 190, 115), (0.55, 1))]
    # square to the sloping deck until the caps are out of the bezel, down past the front of the lid, then forward
    slope = math.radians(case.TILT)
    out = (0, 18 * math.sin(slope), -18 * math.cos(slope))
    fetch = [
        up(5, out, (0, 0.12)),
        up(5, (0, 0, -46), (0.11, 0.36)),
        up(5, (0, -205 - out[1], 0), (0.33, 0.77)),
        up(5, (0, 0, -174 - out[2]), (0.6, 1)),
    ]
    # a nudge to the left out of the joystick openings, the front comes up over the lip of the case, and the board slides
    # forward out of the rear openings and from under the frame of the expansion port before it rises
    free = [
        up(6, (-1.1, 0, 0), (0.08, 0.14)),
        turn(6, back, x_axis, -3.4, (0.13, 0.24)),
        up(6, (0, -6.6, 0), (0.23, 0.33)),
        up(6, (-1.6, 0, 0), (0.32, 0.37)),
        up(6, (0, -7.6, 0), (0.33, 0.43)),
        up(6, (0, 0, 190), (0.42, 1)),
        turn(6, back, x_axis, 3.4, (0.6, 0.85)),
        up(6, (2.7, 14.2, 0), (0.68, 0.95)),
    ]
    main = "mainboard"
    parts = [
        P("base", "Lower case", [*g["base"], *new["base"]], ao=(1024, 1024), note="Vents in the bottom let air in under the board."),
        P("screws_base", "Case screws", [*g["screws"], *new["screws"]], [up(2, (0, 0, -42), (0.45, 1))], note="Six screws from below hold the two halves of the case together."),
        P("panel_bus", "Expansion port cover", c["panel_bus"], [up(1, (0, 46, 0))], note="Covers the Parallel Bus Interface, a direct line to the processor's bus."),
        P("panel_top", "Lid", [*g["lid"], *new["lid"]], away, ao=(1024, 1024), note="The wire on the inside earths the cartridge door."),
        P("bezel", "Keyboard bezel", [*g["bezel"], *g["lip"], *new["lip"]], [*away, up(5, (0, 0, 112), (0.6, 1))], ao=(1024, 512), note="The dark frame that fills the opening of the lid round the keys."),
        P("cartridge_door", "Cartridge door", [*g["flaps"], *new["door"]], [*away, up(5, (0, 0, -30), (0.7, 1))], ao=(512, 256), mates=("panel_top",), note="Two spring flaps that a cartridge pushes open."),
        P("keyboard", "Keyboard", [*new["keyboard"], *g["function"]], [*lift, *fetch], ao=(1024, 512), mates=("keycaps",),
          note="Made by Alps in Japan. The five metal function keys sit on a board of their own."),
        P("keycaps", "Keycaps", g["keys"], [up(5, (0, 0, 34), (0.75, 1))], "keyboard", ao=(1024, 512), mates=("keyboard", "bezel"), planar=("key",), note="62 keys. Each cap is pushed onto the stem of its switch."),
        P("cable_keyboard", "Keyboard ribbon", new["ribbon"], [up(4, (0, 0, 230), (0, 0.8)), *fetch, up(5, (34, 0, 0), (0.6, 1))], note="24 flat wires that plug straight into the main board."),
        P("screws_board", "Board screws", new["bscrews"], [up(6, (0, 0, 42), (0, 0.1))], main, note="Four screws hold the board and its shields to the case."),
        P("shield_top", "Upper shield", new["top"], [*free, up(7, (0, 0, 28), (0, 0.3)), up(7, (0, 60, 0), (0.29, 0.62)), up(7, (0, 0, 84), (0.6, 1))], ao=(1024, 512), note="Keeps radio noise in; the 270 holes let the heat out. Foam strips on it support the keyboard."),
        P("shield_bottom", "Lower shield", new["bottom"], [*free, up(7, (0, 0, -84))], note="A metal pan under the board. With the upper shield it closes the electronics in a box."),
        P("shield_bus", "Expansion port shield", [*g["bus"], *new["bus"]], [up(7, (0, 32, 0), (0, 0.6)), up(7, (0, 0, 34), (0.5, 1))], main, note="Metal cover with springs that carries the shielding on round the opening of the port."),
        P(main, "Main board", [*new["board"], *g["ways"]], free, ao=(1536, 768), note="Board CO61851 revision D, a PAL board from late 1984."),
        P("rf_modulator", "RF modulator", [*new["mod"], *g["phono"]], [up(8, (0, 0, 46))], main, note="Turns picture and sound into a TV aerial signal."),
        P("cartridge_guide", "Cartridge guide", new["guide"], [up(8, (0, 0, 52), (0.1, 1))], main, note="Leads the cartridge down to its connector on the board."),
        P("connector_side", "Joystick ports", [*g["side"], *new["side"]], [up(10, (0, 0, 9), (0, 0.3)), up(10, (44, 0, 0), (0.25, 1))], main, note="Two nine-pin sockets for joysticks, paddles and light pens."),
        P("connector_rear", "Rear sockets and power switch", [*g["rear"], *new["rear"]], [up(10, (0, 0, 9), (0, 0.3)), up(10, (0, 46, 0), (0.25, 1))], main,
          note="Power, monitor and the peripheral port for disk drives and printers."),
    ]  # fmt: skip
    for n, (name, dz, note) in CHIPS.items():
        parts.append(P(n, name, new[n], [up(9, (0, 0, dz), (0, 0.8) if dz > 36 else (0.2, 1))], main, note=note))
    # the ribbon leaves the back of the keyboard; the earth wire runs from the cartridge door to the rail
    q = tilt(geo.box("tmp", (0.1, 0.1, 0.1), (123, -46.2, PCB - 1.0), None, 0))
    start = q.data.vertices[0].co[:]
    geo.bpy.data.objects.remove(q)
    q = tilt(geo.box("tmp", (0.1, 0.1, 0.1), (EARS[0][0], flat_y(EARS[0][1]), PCB - 3.0), None, 0))
    ear = q.data.vertices[0].co[:]  # screw of the keyboard's bracket; the wire stays on its post in the lid
    geo.bpy.data.objects.remove(q)
    c1, s1 = math.cos(math.radians(case.TILT)), math.sin(math.radians(case.TILT))
    cables = [
        {"wires": ["#d9d7cf", "#b9b7b0"] * 12, "r": 1.12, "a": op.end("keyboard", at(*start), (0.45, 0.1, -0.9), (0, 2.54 * c1, 2.54 * s1)),
         "b": op.end("cable_keyboard", at(X(lay.KEYS[0]), Y(lay.KEYS[1]), 24.4), (0, 0, 1), (0, 2.54, 0))},
        {"wires": ["#1b1b1d"], "r": 0.9, "a": op.end("cartridge_door", at(-46.2, 169.6, 47.6), (-1, 0, -0.2), (0, 0, 0)),
         "b": op.end("panel_top", at(*ear), (0.3, 1, -0.5), (0, 0, 0))},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "keys"],
        "cables": cables,
        "at": (0, 0, 0),
        "motions": [up(2, (0, 0, 60), (0, 0.45))],
    }


__all__ = ["open_art", "open_kit"]
