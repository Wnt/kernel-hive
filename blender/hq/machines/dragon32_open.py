"""The Dragon 32 comes apart: lid, keyboard, cartridge cover, main board, power board and the parts on them.

Order as owners take it down: four screws behind the seals underneath, lid straight up, keyboard with its ribbon, cartridge cover,
main board, power board. Sources, and what is only estimated: dragon32.sources.md, "Inside". The two boards:
dragon32_inside.py and dragon32_power.py; their places and artwork: dragon32_layout.py and dragon32_inart.py.
"""

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import dragon32 as closed
from machines import dragon32_art as prints
from machines import dragon32_case as case
from machines import dragon32_inart as inart
from machines import dragon32_inside as ins
from machines import dragon32_layout as lay
from machines import dragon32_power as pwr
from machines.dragon32_layout import ZB, X, Y

try:
    from mathutils import Vector
except ImportError:
    Vector = None

STEPS = ["Break the seals and remove the four screws underneath", "Lift the lid straight up", "Unplug the ribbon and lift the keyboard out",
         "Unscrew the cartridge cover", "Unplug the power cable from the main board", "Remove the board screws and slide the main board out",
         "Slide the power board out", "Take the heat sink, modulator and sockets off the boards", "Pull the chips and the keycaps"]  # fmt: skip
CORNERS = [(s * 151.0, y) for s in (-1, 1) for y in (14.0, 341.0)]
BRACKETS = ((-148.5, 80.5), (146.5, 60.0))  # x, and along the slope


def open_art(a):
    return inart.artwork(a)


def materials(a):
    return {
        **{n: geo.bpy.data.materials[n] for n in ("case", "plate", "smooth")},
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/dragon32_board.png"),
        "boardback": pl.material("boardback", "#ffffff", 0.38, tex=f"{a}/dragon32_back.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/dragon32_inside.png"),
        "cover": pl.material("cover", "#17181a", 0.42),
        "alu": pl.material("alu", "#b6b5b2", 0.42, 0.5),
        "steel": pl.material("steel", "#a9a9a4", 0.4, 0.75),
        "modtin": pl.material("modtin", "#a19d95", 0.42, 0.5),
    }


def middle(o):
    v = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [(min(q[i] for q in v) + max(q[i] for q in v)) / 2 - closed.AT_PC[i] for i in range(3)]


def floor(y):
    """Inner face of the skirt beside the belly."""
    return min(33.3, 13.6 + 0.1209 * y)


# --- lower half ----------------------------------------------------------------------------------


def base_extra(m, lower):
    """Posts for the screws, for both boards and for the keyboard's brackets, and the ribs that the keyboard rests on."""
    p = []
    for x, y in CORNERS:
        hole = geo.cylinder("t", 3.6, floor(y) - 8, floor(y) + 1.5, "z", None, (x, y), 16)
        geo.move(hole, closed.AT_PC)
        geo.cut(lower, [hole])
        z0, z1 = floor(y) - 0.3, case.seam(y) - 1.2
        lp = [
            geo.xy(ins.ring(x, y, r), z)
            for r, z in ((3.6, z0), (5.4, z0), (5.0, z1), (2.3, z1), (2.3, z0 + 3.4), (3.6, z0 + 3.4))
        ]
        p.append(geo.loft("post", lp, m["case"], closed=True))
    for x, y in [(X(a), Y(b)) for a, b in lay.HOLES] + lay.PWR_SCREWS:
        lp = [geo.xy(ins.ring(x, y, r, 14), z) for r, z in ((3.8, 2.2), (3.2, 5.5), (1.6, 5.5), (1.6, 2.6))]
        p.append(geo.loft("post", lp, m["case"], False, True))
    for x, v in BRACKETS:
        y = v * case.C + 11.0 * case.S
        p.append(geo.cylinder("post", 4.0, floor(y) - 0.3, 29.6 + 0.2166 * y, "z", m["case"], (x, y), 16))
    for s in (-1, 1):  # under the ends of the keyboard's board
        for y in (42.0, 62.0, 96.0, 119.0):
            top, rim = 30.3 + 0.2166 * y, case.seam(y) - 1.6
            for z0, z1, far in ((floor(y) - 0.4, rim, 161.6), (rim, top, 159.4)):  # the lid's lip passes above the rim
                a, b = sorted((s * 144.0, s * far))
                lp = [(y - 0.8, z0), (y + 0.8, z0), (y + 0.8, z1), (y - 0.8, z1)]
                p.append(geo.prism("rib", lp, "x", a, b, m["case"]))
    for x0, x1, y in ((-128.0, 108.0, 277.2), (112.0, 136.0, 168.0), (112.0, 136.0, 262.0)):  # low ribs of the floor
        p.append(geo.box("rib", (x1 - x0, 1.4, 1.6), ((x0 + x1) / 2, y, 2.3), m["case"], 0))
    return p


def case_screws(m):
    k = ins.kit()
    for x, y in CORNERS:
        z = floor(y) + 3.0
        k.at(x, y, z, 0, 180).tube([(3.2, 0), (3.2, 1.6), (2.2, 2.6)], "pin", "z", 14)
        for w, d in ((4.0, 0.7), (0.7, 4.0)):
            k.box(w, d, 0.05, "black", z=2.6)
        k.at(x, y, z).tube([(1.5, 0), (1.5, case.seam(y) - z + 7), (0.5, case.seam(y) - z + 8)], "pin", "z", 10)
    return [k.make("bits_screws", m["bits"])]


# --- upper half ----------------------------------------------------------------------------------


def lid_extra(m):
    """Posts with threaded inserts, the cross rib behind the keyboard, and the marks of the mould on the inside."""
    p, k = [], ins.kit()
    for x, y in CORNERS:
        z, top = case.seam(y) - 1.0, 42.0 if y < 100 else 78.6
        p.append(
            geo.loft(
                "post",
                [geo.xy(ins.ring(x, y, r), h) for r, h in ((2.6, z + 6), (2.6, z + 2.8), (4.2, z + 2.8), (4.9, top))],
                m["case"],
                True,
                False,
            )
        )
        k.at(x, y, z, 0, 180).tube(
            [(3.3, -3.2), (3.3, -0.4), (2.9, 0.0), (1.9, 0.0)], "tin", "z", 16
        )  # slotted metal thread
        k.tube([(1.8, 0.0), (1.8, 0.03)], "black", "z", 12)
        k.box(6.2, 0.9, 0.04, "black")
    p.append(geo.box("rib", (322.0, 1.8, 10.0), (0, 157.0, 64.6), m["case"], 0))
    for x in (-39.0, 40.0):
        p.append(geo.box("rib", (1.2, 12.0, 4.0), (x, 8.0, 37.6), m["case"], 0))
    p += lip()
    for s in (-1, 1):  # raised frame round each group of slots
        for w, d, a, b in (
            (99.4, 1.2, 73.1, 4.2),
            (99.4, 1.2, 73.1, 50.4),
            (1.2, 46.2, 23.7, 27.3),
            (1.2, 46.2, 122.5, 27.3),
        ):
            p += case.on_slope([geo.box("rib", (w, d, 2.6), (s * a, b, -4.8), m["case"], 0)])
    z = 83.9
    p.append(geo.box("rib", (300.0, 50.6, 0.7), (0, 238.0, z - 0.9), m["case"], 0))  # deeper field under the grooves
    w, h = prints.BADGE[0] + 5, prints.BADGE[1] + 5
    o, i = geo.rrect(w, h, 4, 4, *case.BADGE_AT), geo.rrect(w - 1.4, h - 1.4, 3.3, 4, *case.BADGE_AT)
    p.append(
        geo.loft(
            "rib",
            [geo.xy(o, z + 0.2), geo.xy(o, z - 0.9), geo.xy(i, z - 0.9), geo.xy(i, z + 0.2)],
            m["case"],
            closed=True,
        )
    )
    return [*p, k.make("bits_lid", m["bits"])]


def lip():
    """Dark strip inside the seam, all round: it hangs 0.6 mm below the lid's rim, so that nothing shows through the closed gap."""
    dark, p = geo.bpy.data.materials["void"], []
    ends = [(q, case.seam(q)) for q in (0.6, 163.5, 372.6)]
    for s in (-1, 1):
        lp = []
        for y, z in ends:
            x = 161.9 - 0.045 * (53 - z)
            lp.append(
                [Vector((s * a, y, z + b)) for a, b in ((x - 0.7, -1.0), (x, -1.0), (x, 3.0), (x - 0.7, 3.0))][::s]
            )
        p.append(geo.loft("lip", lp, dark))
    for y in (0.6, 372.0):
        z = case.seam(y)
        w = 161.9 - 0.045 * (53 - z)
        p.append(geo.box("lip", (2 * w, 0.6, 4.0), (0, y + 0.3, z - 1.0), dark, 0))
        for s in (-1, 1):  # the corner itself, only as high as the gap
            p.append(geo.box("lip", (2.4, 0.9, 0.9), (s * (w + 0.7), min(y + 0.4, 371.9), z + 0.07), dark, 0))
    return p


# --- keyboard --------------------------------------------------------------------------------------


def keyboard(m):
    """Hi-Tek keyboard: a switch under every key, and the green solder side with its screws and three rubber pegs."""
    x0, x1, y0, y1 = inart.KB
    z = -11.0
    k = ins.kit()
    k.at().quad([(x1, y0, z - 0.03), (x0, y0, z - 0.03), (x0, y1, z - 0.03), (x1, y1, z - 0.03)], "keyback")
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z).box(x1 - x0, y1 - y0, 1.6, "tan")
    k.at()
    k.quad([(x0, y0, z + 1.62), (x1, y0, z + 1.62), (x1, y1, z + 1.62), (x0, y1, z + 1.62)], "keyfront")
    # the switches of a row stand in one black body, and the rows touch; a notched bar runs behind the number keys
    for v in (prints.ROW1, prints.ROW2, prints.ROW3, prints.ROW4):
        row = [(x - w / 2, x + w / 2) for _, x, r, w in prints.keys() if r == v]
        a, b = min(q[0] for q in row) + 0.6, max(q[1] for q in row) - 0.6
        k.at((a + b) / 2, v, z + 1.6).box(b - a, 19.1, 3.6, "black")
    k.at(-8.1, 35.6, z + 1.6).box(146.0, 16.6, 3.6, "black", floor=True)
    k.at(-8.1, 24.4, z + 1.6).box(
        158.0, 7.6, 1.0, "black"
    )  # ESTIMATE: ledge that keeps the gap in front of the space bar dark
    for x in (-88.0, 71.7):
        k.at(x, 33.4, z + 1.6).box(9.0, 11.0, 1.0, "black")
    k.at(-1.9, 121.2, z + 1.6).box(230.0, 3.0, 4.9, "black")
    for i in range(38):
        if i % 6 != 5:
            k.box(3.2, 2.2, 0.8, "black", x=-112.0 + 6.05 * i, y=0.3, z=4.9)
    for x, v in [(x, v) for _, x, v, _ in prints.keys()] + [(-74.0, 34.2), (-8.1, 34.2), (58.0, 34.2)]:
        k.at(x, v, z + 5.2).box(15.6, 14.6, 1.0, "socket", taper=0.4)
        k.box(6.4, 6.4, 2.4, "stem", z=1.0, taper=0.3)
    for x, v in inart.KEYSCREWS:
        k.at(x, v, z - 0.03, 0, 180).tube([(2.5, 0), (2.4, 0.7), (1.5, 1.4)], "tin", "z", 12)
        for w, d in ((2.2, 0.45), (0.45, 2.2)):
            k.box(w, d, 0.04, "black", z=1.4)
    for x, v in inart.PEGS:
        k.at(x, v, z, 0, 180).tube([(2.1, 0), (2.1, 1.6), (1.5, 2.6)], "black", "z", 12)
    ob = k.make("bits_keyboard", m["bits"])
    return [case.on_panel(ob)]


def crosses(m):
    """Cross slots of the two screws of the brackets."""
    k = ins.kit()
    for x, v in BRACKETS:
        for w, d in ((2.6, 0.6), (0.6, 2.6)):
            k.at(x, v, -6.68, 45).box(w, d, 0.05, "black")
    return [case.on_panel(k.make("bits_crosses", m["bits"]))]


def plugs(m):
    """Loose ends: the white sockets of the keyboard ribbon and of the power cable."""
    out = []
    for name, (x, y, n), pitch, w, d, h, z in (
        ("ribbon", lay.PL1, 2.54, 43.0, 5.6, 9.0, 2.6),
        ("power", lay.PL6, 3.96, 36.4, 5.0, 11.4, 3.4),
    ):
        k = ins.kit()
        a = -0.6 if name == "power" else 0
        k.at(X(x), Y(y) + a, ZB + z).box(w, d, h, "white", taper=0.2, floor=True)
        for i in range(n):
            q = (i - (n - 1) / 2) * pitch
            k.box(pitch * 0.5, 0.06, h * 0.55, "tindark", x=q, y=-d / 2 + 0.06, z=h * 0.3)
            k.box(1.3, 1.3, 0.05, "black", x=q, z=-0.04, floor=True)
        out.append([k.make(f"bits_{name}", m["bits"])])
    return out


# --- the kit -------------------------------------------------------------------------------------


def sort(c):
    """The closed machine's own objects, by the part they belong to."""
    g = {n: [] for n in ("base", "seals", "side", "rear", "mod", "cart", "lid", "caps", "keys", "kscrews", "drop")}
    lone = ("rim", "foot", "p_rating", "peg", "lower", "mouth", "recess")
    for o in c["system"]:
        n, (x, y, _) = o.name.split(".")[0], middle(o)
        if n in lone:
            to = "base"
        elif n == "post":
            to = "drop" if abs(x) > 100 else "base"
        elif n == "d_seal":
            to = "seals"
        elif n in ("guide", "modulator", "dinback"):
            to = "drop"
        else:
            to = "cart" if x > 85 else "rear" if y > 345 else "mod" if n in ("sleeve", "insul", "bore") else "side"
        g[to].append(o)
    g["lid"] = c["panel_top"]
    g["base"] += c["words"]
    for o in c["keys"]:
        n = o.name.split(".")[0]
        g[
            "caps" if n.startswith("caps") else "drop" if n == "switches" else "kscrews" if n == "screw" else "keys"
        ].append(o)
    return g


def trim(g):
    """Cut away what the boards take the place of: hidden parts of the closed machine's connector bodies."""

    def off(o, *b):
        t = geo.box("t", (b[1] - b[0], b[3] - b[2], b[5] - b[4]), ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[4]), None, 0)
        geo.cut(o, [geo.move(t, closed.AT_PC)])

    for o in g["side"]:
        if o.name.startswith("dinblock"):  # its body is drawn anew, black
            off(o, -134.2, -100, 190, 260, 0, 40)
    for o in g["rear"]:
        if o.name.startswith("dinblock"):
            off(o, -100, -60, 340, 363.4, 0, 40)
            for i in range(len(o.data.materials)):  # grey on the closed machine; black in the photos of the inside
                o.data.materials[i] = geo.bpy.data.materials["black"]
    for o in g["mod"]:
        if o.name.startswith("sleeve"):  # shorter by a hair, so that the board gets past the wall
            for v in o.data.vertices:
                v.co.x = max(v.co.x, -137.65)
    for o in g["keys"]:
        if o.name.startswith("bracket") and middle(o)[0] > 0:  # round notch in the right one
            hole = case.on_panel(geo.cylinder("t", 4.2, -14, -4, "z", None, (153.4, 53.6), 20))
            geo.cut(o, [geo.move(hole, closed.AT_PC)])
    for o in g["base"]:
        if o.name.startswith("recess"):  # room for the plug when the board moves sideways
            off(o, -14.5, -3.6, 355, 375, 7.7, 19.8)


CHIPS = {
    "ic_cpu": (
        "MC6809E processor",
        44,
        "An 8-bit processor with many 16-bit instructions. The E means that its clock comes from outside, here from the SAM.",
    ),
    "ic_sam": (
        "SAM memory controller",
        44,
        "Motorola 6883, also sold as SN74LS783. Makes the clocks, refreshes the memory and shares it between processor and picture.",
    ),
    "ic_vdg": ("VDG video chip", 44, "Motorola MC6847. Draws 32 x 16 characters or up to 256 x 192 dots."),
    "ic_pia": (
        "Two PIAs",
        36,
        "6821 interface adapters: keyboard, joysticks, cassette, sound and printer all pass through them.",
    ),
    "rom_basic": ("BASIC ROM", 36, "Two chips of 8 KB with Microsoft Extended Color BASIC."),
    "ram": ("32 KB RAM", 26, "Sixteen 4116 chips of 16 kilobits each."),
}


def open_kit(a, arts):
    ins.COL.update(arts["in_uv"])
    ins.RECTS.update(arts["in"])
    c = op.closed(closed.build(a, arts), "system", "keys", "words")
    g = sort(c)
    m = materials(a)
    for o in g["drop"]:
        geo.bpy.data.objects.remove(o)
    trim(g)
    old = next(o for o in g["keys"] if o.name.startswith("keyboardpcb"))
    g["keys"].remove(old)
    geo.bpy.data.objects.remove(old)
    lower = next(o for o in g["base"] if o.name.startswith("lower"))
    ribbon, power = plugs(m)
    new = {
        "base": base_extra(m, lower), "screws": case_screws(m), "lid": lid_extra(m), "keyboard": keyboard(m), "crosses": crosses(m), "ribbon": ribbon, "power": power,
        "cover": ins.cover(m), "coverscrews": ins.screws(m, "screws_cover", [(X(x), Y(y)) for x, y in (lay.HOLES[3], lay.HOLES[4])], ZB + 1.6, 5.0),
        "board": ins.mainboard(m), "bscrews": ins.screws(m, "screws_board", [(X(x), Y(y)) for x, y in lay.SCREWS], length=5.0), "side": ins.side_connectors(m),
        "cart": ins.cartridge_pins(m), "psu": pwr.power_board(m), "pscrews": ins.screws(m, "screws_power", lay.PWR_SCREWS, length=5.0), "sink": pwr.heat_sink(m),
        "mod": pwr.modulator(m), "rear": pwr.rear_connectors(m), **ins.chips(m),
    }  # fmt: skip
    for obs in new.values():
        for o in obs:
            geo.move(o, closed.AT_PC)
    swatch([o for obs in new.values() for o in obs], arts["swatch"], m["plate"])

    P, up = op.Part, op.move
    at = lambda x, y, z: tuple(q + d for q, d in zip((x, y, z), closed.AT_PC, strict=True))  # noqa: E731
    main, psu = "mainboard", "power_board"
    plug = at(X(lay.PL6[0]), Y(lay.PL6[1]) - 0.6, ZB + 9.1)
    out = [up(3, (0, 0, 70), (0.25, 0.65)), up(3, (0, -235, 0), (0.5, 1))]
    parts = [
        P("base", "Lower case", [*g["base"], *new["base"]], ao=(1024, 1024), note="The ribs along the sides carry the keyboard."),
        P("seals", "Seals", g["seals"], [up(1, (0, 0, -60), (0.3, 0.65))], note="Red labels over the four screws: opening the case ended the warranty."),
        P("screws_base", "Case screws", new["screws"], [up(1, (0, 0, -36), (0.5, 1))], note="Four screws, one near each corner, go up into the lid."),
        P("panel_top", "Lid", [*g["lid"], *new["lid"]], [up(2, (0, 0, 360)), up(3, (0, 170, 0), (0, 0.8))], ao=(1024, 1024), note="Four metal threads are set into the posts at its corners."),
        P("screws_keyboard", "Keyboard screws", [*g["kscrews"], *new["crosses"]], [up(3, (0, 0, 34), (0, 0.25)), *out], note="They fix a small bracket at each end of the keyboard."),
        P("keyboard", "Keyboard", [*g["keys"], *new["keyboard"]], out, ao=(1024, 512), mates=("keycaps",), note="A full-travel keyboard made by Hi-Tek, number 107044."),
        P("keycaps", "Keycaps", g["caps"], [up(9, (0, 0, 40))], "keyboard", ao=(1024, 512), mates=("keyboard", "panel_top"), planar=("key",), note="53 keys. Each cap is pushed onto the stem of its switch."),
        P("cable_keyboard", "Keyboard ribbon", new["ribbon"], [up(3, (0, 0, 18), (0, 0.25)), *out, up(3, (0, 26, 0), (0.6, 1))], note="Sixteen ways, for the eight columns and seven rows of the key matrix."),
        P("cover_cartridge", "Cartridge cover", new["cover"], [up(4, (0, 0, 60), (0.2, 0.7)), up(4, (125, 0, 30), (0.5, 1))], ao=(512, 512), note="Guides the cartridge to its socket and keeps fingers off the pins."),
        P("screws_cover", "Cover screws", new["coverscrews"], [up(4, (0, 0, 48), (0, 0.35)), up(4, (0, 0, 60), (0.2, 0.7)), up(4, (125, 0, 30), (0.5, 1))], note="Two screws hold the cartridge cover."),
        P("cable_power", "Power cable", new["power"], [up(5, (0, 0, 44), (0, 0.4)), up(5, (0, 33, -39), (0.45, 1)), op.hinge(5, plug, (1, 0, 0), 90, (0.5, 1)), *slide(up)], note="Nine wires: three voltages one way, picture and sound the other."),
        P("screws_board", "Main board screws", new["bscrews"], [up(6, (0, 0, 40), (0, 0.15))], main, note="They hold the main board to the lower case."),
        P(main, "Main board", new["board"], [up(6, (10.8, 0, 0), (0.15, 0.32)), up(6, (0, 0, 135), (0.3, 1)), up(6, (-10.8, 0, 0), (0.7, 1))], ao=(1536, 1024),
          note="Marked CPU UK 32K MKII, issue 6, part number 48127, from 1983."),
        P("connector_cartridge", "Cartridge connector", [*g["cart"], *new["cart"]], [up(8, (0, 0, 9), (0, 0.3)), up(8, (46, 0, 0), (0.25, 1))], main, note="Joins a cartridge straight to the processor's bus, so a game starts as soon as the power comes on."),
        P("connector_side", "Joystick, cassette and printer ports", [*g["side"], *new["side"]], [up(8, (0, 0, 9), (0, 0.3)), up(8, (-46, 0, 0), (0.25, 1))], main,
          note="The reset button behind them belongs to the main board too."),
        P("screws_power", "Power board screws", new["pscrews"], [up(7, (0, 0, 44), (0, 0.15))], psu, note="They hold the power board to the lower case."),
        P(psu, "Power board", new["psu"], slide(up), ao=(1024, 512), note="Turns the low-voltage AC from the outside transformer into +5, +12 and -5 volts."),
        P("heat_sink", "Heat sink with regulators", new["sink"], [up(8, (0, 0, 52))], psu, ao=(512, 512), note="The round LM309K makes the 5 volts for all the chips."),
        P("rf_modulator", "RF modulator", [*g["mod"], *new["mod"]], [up(8, (0, 0, 46))], psu, note="Astec UM1286. Turns picture and sound into a television channel."),
        P("connector_rear", "Rear sockets and power switch", [*g["rear"], *new["rear"]], [up(8, (0, 0, 9), (0, 0.3)), up(8, (0, 46, 0), (0.25, 1))], psu, note="Power comes in from the outside transformer here, and the picture goes out to a monitor."),
    ]  # fmt: skip
    for n, (name, dz, note) in CHIPS.items():
        parts.append(P(n, name, new[n], [up(9, (-3 if n == "ram" else 0, 0, dz), (0, 0.8) if dz > 36 else (0.2, 1))], main, note=note))
    q = case.on_panel(geo.box("tmp", (0.1, 0.1, 0.1), (-74.6, 123.9, -9.1), None, 0))
    start = q.data.vertices[0].co[:]
    geo.bpy.data.objects.remove(q)
    x, y, n = lay.PL1
    u, v, k = lay.PL6
    cables = [
        {"wires": ["#acabb0"] * n, "r": 0.45, "flat": True, "reach": [60, 60], "a": op.end("keyboard", at(*start), (0, 1, 0.25), (2.54, 0, 0)),
         "b": op.end("cable_keyboard", at(X(x), Y(y) + 1.0, ZB + 11.4), (0, 0.55, 1), (2.54, 0, 0))},
        {"wires": ["#acabb0"] * k, "r": 0.45, "flat": True, "reach": [25, 25], "a": op.end(psu, at(*lay.PL10, ZB + 1.6), (0, 0, 1), (3.96, 0, 0)),
         "b": op.end("cable_power", at(X(u), Y(v) - 0.6, ZB + 14.6), (0, 0.15, 1), (3.96, 0, 0))},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "keys", "words"],
        "cables": cables,
        "at": (0, 0, 0),
        "motions": [up(1, (0, 0, 64), (0, 0.4))],
    }


def slide(up):
    """Way of the power board: right by a hair, forward out of the rear openings, then up and back."""
    return [
        up(7, (1.3, 0, 0), (0.12, 0.2)),
        up(7, (0, -11.5, 0), (0.2, 0.36)),
        up(7, (0, 0, 175), (0.35, 0.95)),
        up(7, (0, 101.5, 0), (0.55, 1)),
    ]


__all__ = ["open_art", "open_kit"]
