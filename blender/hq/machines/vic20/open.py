"""The VIC-20 opened: main board ASSY NO. 324003 (FAB 324002-02 REV D, 1981, PAL) of the unit with the two-pin 9 V inlet.

SCALED     every place on the board from layout.py; keyboard underside, lid, base and the sheets over the power
           supply from the dismantled West German unit on the-liberator.net, squared up to the same frame.
ESTIMATED  heights of the sheets and small parts (3 mm), the sheet under the board, print of five small chips.
Sources item by item: sources.md, "Inside".
"""

import math

from machines.c64 import desk as c64
import geo
import openable as op
from machines.vic20 import case
from machines.vic20 import inart as vic20_inart
from machines.vic20 import inside
from machines.vic20 import layout as lay
from machines.vic20.inside import at, CX, CY, kit, made, MATS, RECTS, UV
from machines.vic20.layout import X, Y, ZB

STEPS = ["Remove the screws", "Open the lid", "Unplug and lift the lid off", "Take the keyboard out", "Fold the foil card open", "Lift the main board out", "Take the heat sinks off",
         "Pull the chips", "Take the connectors off"]  # fmt: skip
LIP = (-84.6, 9.0)  # y of the card's front, z of its sheet under the board, in the case frame
RISE = 22.5  # mm the flap lies over the board


def open_art(a):
    return vic20_inart.artwork(a)


# --- card, base and lid ------------------------------------------------------------


def card():
    """Foil-faced card: (sheet under the board, flap folded back over it)."""
    fy, fz = LIP[0] + CY, LIP[1]
    x0, x1 = X(30), X(1985)
    under = geo.box("under", (x1 - x0, Y(112) - fy, 0.5), ((x0 + x1) / 2, (Y(112) + fy) / 2, fz - 0.5), MATS["card"], 0)
    geo.cut(under, [bore_low(x, y) for x, y in lay.SCREWS if x < 1960])
    geo.cut(
        under,
        [
            geo.box(
                "t",
                (X(2100) - X(1262), Y(60) - Y(650), 8),
                ((X(2100) + X(1262)) / 2, (Y(60) + Y(650)) / 2, fz - 4),
                None,
                0,
            )
        ],
    )
    outline = [(X(x), Y(y)) for x, y in reversed(lay.FLAP)]
    top = geo.prism("flap", outline, "z", ZB + RISE, ZB + RISE + 0.5, MATS["card"])
    front = geo.box(
        "flapfront", (x1 - x0, 0.5, ZB + RISE + 0.5 - fz), ((x0 + x1) / 2, Y(1103) - 0.25, fz), MATS["card"], 0
    )
    foil = geo.prism("foil", outline, "z", ZB + RISE + 0.5, ZB + RISE + 0.62, MATS["foil"])
    skin = geo.box("foil", (x1 - x0, 0.12, ZB + RISE + 0.6 - fz), ((x0 + x1) / 2, Y(1103) - 0.56, fz), MATS["foil"], 0)
    return [under, front, skin], [top, foil]


def bore_low(x, y):
    return geo.cylinder("t", 5.2, 4, 12, "z", None, (X(x), Y(y)), 16)


def posts():
    """Eight posts on the floor carry the board."""
    out = []
    for x, y in lay.SCREWS:
        c = (X(x), Y(y))
        out.append(geo.loft("post", [geo.xy([(c[0] + r * math.cos(math.tau * i / 16), c[1] + r * math.sin(math.tau * i / 16)) for i in range(16)], z)
                                     for r, z in ((4.6, 5.0), (3.7, ZB - lay.THICK - 0.1), (1.3, ZB - lay.THICK - 0.1), (1.3, 6.5))], MATS["case"], False, True))  # fmt: skip
    return out


def lid_inside():
    """Posts for the case screws and the keyboard, tabs with ribs at the rear edge, grooves of the closed vents."""
    out = []

    def post(x, y, z0, z1, r=3.4):
        rings = [
            geo.xy(
                [
                    (CX + x + q * math.cos(math.tau * i / 16), CY + y + q * math.sin(math.tau * i / 16))
                    for i in range(16)
                ],
                z,
            )
            for q, z in ((1.4, z0 + 7), (1.4, z0), (r, z0), (r + 0.9, z1))
        ]
        out.append(geo.loft("post", rings, MATS["case"], True, False))

    for x, y in case.SCREWS:
        post(x, y, 16.4, case.ztop(y) - 5, 4.4)
    s = math.sin(math.radians(case.SLOPE))
    for y, xs in ((25.4, (-150, -52, 41, 144)), (-82.0, (-152, -26, 40, 155))):
        for x in xs:
            z = case.ztop(y)
            post(x, y, z - 16.6 + s, z - 2.0, 2.9)
    for x in (-184, 28, 176):  # tabs that hook into the base
        out.append(geo.box("tab", (22, 1.6, 16), (CX + x, CY + 97.0, 25.6), MATS["case"], 0.4, 1))
        for q in (-9, 9):
            out.append(
                geo.prism(
                    "rib",
                    [(CY + a, z) for a, z in ((97.0, 28), (93.0, 62), (89.0, 62), (92.0, 28))],
                    "x",
                    CX + x + q - 0.7,
                    CX + x + q + 0.7,
                    MATS["case"],
                )
            )
    k = kit()
    for i in range(4):
        y = 75.0 - i * 3.2
        for x0, x1 in ((16, 67), (73, 124)):
            k.at(CX + (x0 + x1) / 2, CY + y, case.ztop(y) - case.WALL - 0.2, 0, 180).box(x1 - x0, 1.4, 0.05, "tan")
    k.at(CX + 154.4, CY + case.BADGE, case.ztop(case.BADGE) - 2.5, 0, 180).tube(
        [(5.2, 0), (5.2, 3.0), (3.4, 6.0)], "black", "z", 16
    )
    return [*out, made(k, "lid")]


# --- keyboard ---------------------------------------------------------------------


def tilt(ob):
    case.tilted(ob)
    return geo.move(ob, (CX, CY, 0))


def tilt_point(x, y, z):
    ob = tilt(geo.box("tmp", (0.1, 0.1, 0.1), (x, y, z - 0.05), None, 0))
    c = sum((v.co for v in ob.data.vertices), geo.Vector()) / 8
    geo.bpy.data.objects.remove(ob)
    return tuple(c)


TAB = (64.0, 134.0)  # columns of the tab with the twenty wires, in the frame of the keys


def keyboard():
    """Black frame, plungers and brown contact board; z from the surface of the key panel."""
    u = c64.U
    out = [geo.box("frame", (380, 5 * u + 5, 7.4), (0, -2.5 * u - 0.5, -15.2), MATS["dark"], 0.6, 1)]
    holes = [
        geo.box("t", (16.2 * u, 4 * u + 2, 6), (-37.2 + case.KEYS, -2 * u, -13.6), None, 0),
        geo.box("t", (172, u, 6), (-52.2 + case.KEYS, -4.5 * u - 0.6, -13.6), None, 0),
    ]
    for h in holes:
        geo.cut(out[0], [h])
    geo.cut(out[0], [geo.box("t", (1.5 * u + 2, 4 * u + 2, 6), (139.8 + 0.75 * u, -2 * u, -13.6), None, 0)])
    k = kit()
    k.at().box(380, 5 * u + 3, 1.6, "phenol", y=-2.5 * u - 1, z=-17, floor=True)
    k.at((TAB[0] + TAB[1]) / 2, 6, -17).box(TAB[1] - TAB[0], 11, 1.6, "phenol", floor=True)
    for x0, x1, y in (
        (-190, 60, 6.2),
        (138, 190, 6.2),
        (-190, 190, -5 * u - 3.6),
    ):  # bars in two pieces at the rear, one at the front
        k.at((x0 + x1) / 2, y, -24.5).box(x1 - x0, 9.0, 7.4, "black", floor=True)
        n = max(2, round((x1 - x0) / 66))
        for i in range(n):
            k.at(x0 + (x1 - x0) * (i + 0.5) / n, y, -24.5, 0, 180).screw(2.5, 0, 1.3)
    for i in range(24):
        k.at(-178 + (i % 8) * 49 + (i // 8) * 7, -9 - (i // 8) * 37, -17, 0, 180).screw(1.9, 0, 1.1)
    for i in range(20):  # a loop of each wire goes through the edge of the tab
        x = TAB[0] + 3 + i * 3.36
        k.at().wire(
            [(x, 9.6, -17), (x, 9.2, -19.0), (x + 0.2, 6.0, -19.6), (x + 0.3, 3.0, -18.0), (x + 0.3, 2.6, -17)],
            0.7,
            f"w{i % 10}",
        )
    lock = (-161.0, -2.5 * u)
    k.at(*lock, -17, 0, 180).tube([(8.2, 0), (8.2, 4.2), (7.2, 5.0)], "black", "z", 20)
    for s in (-1, 1):  # yellow pair from the tab to the SHIFT LOCK switch
        pts = [
            (98 + s * 17, 2.8, -17.6),
            (100 + s * 12, -22, -17.8),
            (60, -25 + s, -17.8),
            (-40, -16 + s, -17.8),
            (-120, -18 + s * 1.5, -17.8),
            (-152 + s * 4, -30, -18),
            (lock[0] + s * 3, lock[1] + 4, -22.2),
        ]
        smooth = geo.tube("tmp", pts, 0.55, None, 4, 5)
        n = k.at()._add([v.co for v in smooth.data.vertices])
        for f in smooth.data.polygons:
            k.poly([n + i for i in f.vertices], "wyellow")
        geo.bpy.data.objects.remove(smooth)
    for key in c64.key_list():
        x, y = key["x"] + key["w"] / 2 + (case.KEYS if key["x"] < 130 else 0), -(key["row"] + 0.5) * u
        k.at(x, y, -12.4).tube([(5.4, 0), (5.4, 5.6), (3.4, 5.6), (3.4, 10.6)], "black", "z", 10)
        k.tube([(2.0, 10.6), (2.0, 12.6)], "chip", "z", 8)
    for x in (-110, -52, 5):
        k.at(x, -4.5 * u, -12.4).tube([(3.4, 0), (3.4, 10)], "black", "z", 10)
    return [tilt(out[0]), tilt(made(k, "keyboard"))]


# --- the kit ------------------------------------------------------------------------


def plugs():
    k = kit()
    at(k, *lay.KEYHEADER, ZB + 3.6).box(5.6, 51.6, 9.0, "black", floor=True)
    key = made(k, "keyplug")
    k = kit()
    x, y = lay.CN3
    k.at(X(x) - 1.3, Y(y) + 8.4, ZB + 1.4).box(5.4, 9.4, 3.2, "black", floor=True)
    lamp = made(k, "lampplug")
    k = kit()
    at(k, *lay.CN2, ZB + 3.6).box(6.2, 4.4, 7.4, "ivory", y=0.3, floor=True)
    return key, lamp, made(k, "acplug")


def sort_closed(got):
    """The closed machine's own objects by the part they belong to."""
    base, side, din, screws = [], [], [], []
    for o in got["system"]:
        n = o.name.split(".")[0]
        if n in ("panel", "dsub", "pin", "swplate", "swhole", "slider", "dot", "inlet", "divider", "pin9v", "d"):
            side.append(o)
        elif n.startswith("din"):
            din.append(o)
        elif n in ("screw", "cross"):
            screws.append(o)
        else:
            base.append(o)
    lid = got["panel_top"]
    caps = [o for o in got["panel_keys"] if o.name.split(".")[0] in ("caps", "space")]
    plate = [o for o in got["panel_keys"] if o not in caps]
    return base, side, din, screws, lid, caps, plate


def open_kit(a, arts):
    from machines.vic20 import model as vic20

    MATS.update(inside.materials(a))
    UV.update(arts["in_uv"])
    RECTS.update(arts["in"])
    base, side, din, screws, lid, caps, plate = sort_closed(op.closed(vic20.build(a, arts), "system", "keys"))
    for o in base:
        if o.name.startswith("boss"):  # the screw goes through
            x, y = (sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in (0, 1))
            geo.cut(o, [geo.cylinder("t", 2.4, 8, 20, "z", None, (x, y), 16)])
    MATS["case"] = next(x for o in base for x in o.data.materials if x and x.name.split(".")[0] == "case")
    k = kit()
    for x, y in case.SCREWS:
        k.at(CX + x, CY + y, 7.0).tube([(1.5, 0), (1.5, 15), (0.4, 17.5)], "pin", "z", 10)
    screws.append(made(k, "shanks"))
    k = kit()
    for x, y in lay.SCREWS:
        at(k, x, y).screw(3.0, 0, 1.8)
    for x, y in lay.FEET:
        at(k, x, y).screw(2.6, 0, 1.6)
    under, flap = card()
    key, lamp, ac = plugs()
    ic = inside.chips()

    P, up = op.Part, op.move
    back = (CX, CY + c64.REAR - 1.5, c64.PART)
    tongue = (CX, CY + 98.0, ZB)
    fold = (CX, CY + LIP[0], ZB + RISE + 0.3)
    parts = [
        P("base", "Base", base + posts(), ao=(1024, 1024), note="Seven posts carry the main board. The slots under the power supply let cool air in."),
        P("screws_base", "Case screws", screws, [up(1, (0, 0, -38), (0.4, 1))], note="Three screws along the front edge, driven in from below."),
        P("panel_lid", "Lid", lid + lid_inside(), [up(2, (0, 6, 0), (0.1, 0.4)), op.hinge(2, back, (1, 0, 0), -92), op.hinge(3, back, (1, 0, 0), 92, (0, 0.9)), up(3, (0, -6, 440))],
          ao=(2048, 1024), mates=("keycaps", "keyboard"), note="Hooks on tabs along the rear edge and carries the keyboard."),
        P("keyboard", "Keyboard", keyboard() + plate, [up(4, (0, 0, -136))], "panel_lid",
          note="The brown board holds the contacts. The keys are read as an 8 × 8 matrix; RESTORE has a line of its own."),
        P("keycaps", "Keycaps", caps, [up(4, (0, 0, 40), (0.45, 1))], "keyboard", ao=(2048, 1024), mates=("panel_lid", "keyboard"), planar=("key",),
          note="Graphics characters are printed on the front of the caps."),
        P("cable_keyboard", "Keyboard cable", [key], [up(3, (0, 0, 280))], note="Twenty wires from the keyboard to the main board."),
        P("cable_led", "Power lamp cable", [lamp], [up(3, (0, 7, 0), (0, 0.12)), up(3, (0, 0, 372), (0.12, 1))], note="Feeds the red power lamp in the upper case."),
        P("card", "Foil card", under, [up(6, (0, 0, 36), (0.5, 0.64)), up(6, (0, -212, 0), (0.62, 0.86)), up(6, (0, 0, -30), (0.86, 1))], note="Foil-faced card that wraps round the board and keeps radio noise in."),
        P("card_flap", "Foil card flap", flap, [op.hinge(5, fold, (1, 0, 0), 178), op.hinge(6, fold, (1, 0, 0), -178, (0.82, 1))], "card", note="The half of the card that lies over the chips."),
        P("mainboard", "Main board", [inside.board(), *inside.small_parts(), *inside.power_parts(), inside.sockets()],
          [op.hinge(6, tongue, (1, 0, 0), -10, (0, 0.2)), up(6, (0, -8, 0), (0.1, 0.25)), up(6, (0, 0, 104), (0.28, 0.7)), op.hinge(6, tongue, (1, 0, 0), 10, (0.5, 0.75))],
          ao=(2048, 1024), note="ASSY 324003, revision D, from 1981: the PAL board for the 9 volt AC supply."),
        P("screws_board", "Board screws", [made(k, "boardscrews")], [up(6, (0, 0, 30), (0, 0.08)), up(6, (0, 0, 14), (0.08, 0.3))], "mainboard", note="Seven screws hold the board, two more the side panel."),
        P("sink_lower", "Front heat sink", inside.lower_sink(), [up(7, (0, 0, 132), (0, 0.8))], "mainboard", note="Bolted to the bridge rectifier, which turns the 9 volts AC into DC."),
        P("cable_ac", "9 V lead", [ac], [up(7, (0, 0, 30), (0.2, 0.5)), up(7, (-128, -20, 0), (0.32, 0.72))], "mainboard", note="Feeds the 9 volts AC to the user port at the back."),
        P("regulator", "5 volt regulator", inside.regulator(), [up(7, (0, 0, 106), (0.5, 0.95))], "mainboard", note="Makes the 5 volts for all the chips. It gets hot, hence the heat sinks."),
        P("sink_upper", "Rear heat sink", inside.upper_sink(), [up(7, (0, 0, 80), (0.62, 1))], "mainboard", note="One bent sheet: it cools the regulator and spreads the heat over the cartridge slot."),
        P("tray", "Cartridge guide", inside.tray(), [up(7, (0, 0, 46), (0.7, 1))], "mainboard", note="Holds an inserted cartridge down on a felt pad."),
        P("connector_cartridge", "Expansion port", inside.cartridge(), [up(9, (0, 0, 24))], "mainboard", note="44 contacts for game cartridges and memory expansions."),
        P("connector_side", "Side panel", side + inside.side_bodies(), [up(9, (56, 0, 0))], "mainboard", note="Control port, power switch and the two-pin 9 V AC inlet."),
        P("connector_rear", "Video and serial sockets", din + inside.din_bodies(), [up(9, (0, 46, 0))], "mainboard", note="Picture and sound go to the TV modulator or a monitor, the disk drive plugs into the serial bus."),
    ]  # fmt: skip
    names = {
        "ic_cpu": ("6502 CPU", 40, "8-bit processor at 1.1 MHz."),
        "ic_vic": (
            "6561 VIC",
            46,
            "Video Interface Chip, PAL version. It draws the picture, makes the sound and gave the machine its name.",
        ),
        "ic_via": (
            "6522 VIA chips",
            40,
            "They read the keyboard and joystick and run the serial bus, the recorder and the user port.",
        ),
        "ic_rom": ("BASIC and KERNAL ROMs", 32, "8 KB of BASIC V2 and 8 KB of operating system."),
        "ic_chargen": ("Character ROM", 36, "Shapes of the characters on screen, 4 KB."),
        "ram": ("RAM", 26, "Ten chips make 5 KB. The eleventh holds the colours."),
        "ic_logic": ("Support logic", 14, "Helper chips for addresses, buses and the clock."),
    }
    for n, (en, dz, note) in names.items():
        aside = [up(8, (-1.2, 0, 0), (0.15, 0.3))] if n == "ram" else []  # clear of the discs that lean over its pins
        parts.append(
            P(n, en, ic[n], [*aside, up(8, (0, 0, dz), (0, 0.85) if dz > 30 else (0.2, 1))], "mainboard", note=note)
        )
    tab = (TAB[0] + TAB[1]) / 2
    a0 = tilt_point(tab, 7.5, -19.4)
    colours = ["#{:02x}{:02x}{:02x}".format(*c) for c in vic20_inart.WIRES]
    cables = [
        {"wires": [colours[i % 10] for i in range(20)], "r": 0.6, "a": op.end("keyboard", a0, (-0.246, 0.892, -0.38), (3.36, 0, 0)),
         "b": op.end("cable_keyboard", (X(lay.KEYHEADER[0]), Y(lay.KEYHEADER[1]), ZB + 12.4), (0.25, 0.49, 0.835), (0, -2.45, 0)), "reach": [91, 92]},
        {"wires": ["#b02a24", "#1c1c1e"], "r": 0.6, "a": op.end("panel_lid", (CX + 154.4, CY + case.BADGE, case.ztop(case.BADGE) - 8.4), (0.1, -0.1, -1), (1.5, 0, 0)),
         "b": op.end("cable_led", (X(lay.CN3[0]) - 1.3, Y(lay.CN3[1]) + 13.0, ZB + 3), (-0.1, 0.8, 0.5), (1.6, 0, 0))},
        {"wires": ["#d8763a", "#e4e0d4"], "r": 0.7, "a": op.end("mainboard", (X(lay.CN1[0]), Y(lay.CN1[1]), ZB + 9.5), (0.11, -0.99, 0.05), (1.7, 0, 0)),
         "b": op.end("cable_ac", (X(lay.CN2[0]) - 2.6, Y(lay.CN2[1]), ZB + 8.4), (-1, -0.1, 0), (0, 1.7, 0)), "reach": [94, 21]},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "keys"],
        "cables": cables,
        "at": (0, 0, 0),
        "motions": [up(1, (0, 0, 55), (0, 0.5))],
    }
