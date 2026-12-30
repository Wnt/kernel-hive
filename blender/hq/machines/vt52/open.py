"""The VT52 DECscope as separate parts with their motions: what goes where, and in which step.

Order of the work: VT52 maintenance manual, 5.3.  The closed model's own objects are sorted into the real parts by name;
the insides come from inside.py, tube.py and boards.py.  Desk frame, millimetres.
The unit is turned upside down on the way, as the manual asks; its parts then move in the frame of the turned housing.
"""

import openable as op
from machines.vt52 import boards as vb
from machines.vt52 import inside as vi
from machines.vt52 import layout as lay
from machines.vt52 import rear as vt52_rear
from machines.vt52 import tube as vt
from machines.vt52.inart import open_art
from machines.vt100.open import base, share

AT = (0.0, -345.0, 0.0)
TILT = 13.284  # slope of the keyboard in the machine, degrees
STEPS = (
    "Undo four screws and take off the louvred back plate",
    "Lift off the two top covers",
    "Turn the terminal upside down",
    "Take off the bottom sheets and the base",
    "Unplug the two logic boards, lift them out and part them",
    "Take out the monitor and power supply board",
    "Lift out the keyboard",
    "Lift out the picture tube",
    "Slide out the transformer plate",
)
PLATE = (
    "switchpanel",
    "switchplate",
    "slider",
    "platescrew",
    "breakernut",
    "breakerneck",
    "breaker",
    "d_switch",
    "d_listed",
)
TUB = ("base", "grip", "backsheet", "backscrew", "well", "foot")
SHEETS = ("screenback", "d_perf", "coversheet", "strainplate", "d_crib", "basescrew", "screenscrew")


def sort(obs):
    """The fixed objects of the closed terminal by the part that carries them."""
    out = {n: [] for n in ("housing", "plate", "tub", "sheets", "edge")}
    for o in obs:
        n = base(o)
        low = min(v.co.z for v in o.data.vertices) < 60
        if n == "d_slot":
            part = "sheets" if low else "plate"
        else:
            part = (
                "plate"
                if n in PLATE
                else "tub"
                if n in TUB
                else "sheets"
                if n in SHEETS
                else "edge"
                if n == "tube_edge"
                else "housing"
            )
        out[part].append(o)
    return out


def desk(obs):
    for o in obs:
        for v in o.data.vertices:
            v.co.y += AT[1]
        o.data.update()
    return obs


def machine(obs):
    for o in obs:
        for v in o.data.vertices:
            v.co.y -= AT[1]
        o.data.update()


def turned(step, by, span=(0, 1)):
    """A move given as seen on the desk, for a part of the housing that lies on its back."""
    return op.move(step, (-by[0], by[1], -by[2]), span)


def roll(step, x, z, span, deg=180):
    return op.hinge(step, (x, 0, z), (0, 1, 0), deg, span)


def open_kit(a, arts):
    from machines.vt52 import model as vt52

    closed = op.closed(vt52.build(a, arts), "terminal", "keyboard", "cables")
    m = vi.metals(a)
    uv, rects, br = arts["in_uv"], arts["in_rects"], arts["in_boards"]
    o = sort(closed["terminal"])
    edited = [*o["tub"], *o["sheets"]]
    machine(edited)
    new = {"block": vi.open_base(m, o["tub"], o["sheets"])}
    desk(edited)
    vb.trim_frame(closed["keyboard"], AT[1])
    vi.cut_louvres(m, closed["panel_back"])
    dark = vi.shades(m)
    lever = vt52_rear.lever(m)
    lever[0].name = "lever"
    eia, char = lay.CARD_EIA, lay.CARD_CHAR
    new |= {
        "liner": vi.liner(m, uv, rects), "bay": vi.bay(m, uv, rects), "lid_left": vi.lid_ribs(m, -1), "lid_right": vi.lid_ribs(m, 1),
        "rut": vb.rut(m, br, uv, rects), "dp": vb.dp(m, br, uv, rects), "monitor": vb.monitor(m, br, uv, rects), "sink": vb.sink(m, uv, rects),
        "eia": vb.card(m, br, uv, rects, "eia", [(50, 20, 14, 7.62), (104, 22, 14, 7.62)], eia, lay.RUT_Y, True),
        "char": vb.card(m, br, uv, rects, "char", [(76, 20, 24, 15.24), (30, 22, 14, 7.62), (122, 18, 14, 7.62)], char, lay.DP_Y),
        "keys": vb.keyboard(m, br, uv, rects), "keyplug": vb.key_plug(m, uv, rects), "supply": vb.supply_plugs(m, uv, rects),
        "crt": vt.crt(m, uv, rects), "yoke": vt.yoke(m, uv, rects), "neck": vt.neck_socket(m, uv, rects), "anode": vt.anode_plug(m, uv, rects),
        "yokemate": vt.mate(m, uv, rects, "yoke", vt.YOKE_MATE, 16), "supplymate": vt.mate(m, uv, rects, "supply", vt.SUPPLY_MATE, 18),
        "caps": vi.capacitors(m, uv, rects), "transformer": vi.transformer(m, uv, rects), "lever": lever,
        **{"dark_" + n: v for n, v in dark.items()},
    }  # fmt: skip
    mine = desk([q for v in new.values() for q in v])
    share([q for v in closed.values() for q in v], mine)
    share([*new["liner"], *new["transformer"], *new["crt"]], mine)

    P, mv = op.Part, op.move

    def end(node, at, out, spread):
        return op.end(node, tuple(p + q for p, q in zip(at, AT, strict=True)), out, spread)

    parts = [
        P("housing", "Housing", [*o["housing"], *new["liner"], *new["dark_housing"]],
          [mv(3, (0, 0, 150), (0, 0.3)), roll(3, 0, 180, (0.25, 0.75)), mv(3, (0, 0, -150), (0.7, 1))], ao=(2048, 2048),
          note="One large plastic moulding. The roof over the picture tube and the shelves inside are part of it."),
        P("copier_bay", "Space for a copier", new["bay"], [], "housing", ao=(512, 512),
          note="DEC left this room for an optional printer that copied the screen on paper. In this machine it holds the transformer."),
        P("panel_back", "Louvred back plate", [*closed["panel_back"], *new["dark_panel_back"]],
          [mv(1, (0, 190, 0), (0, 0.4)), mv(1, (-464, 0, 0), (0.35, 0.8)), mv(1, (0, 0, -117), (0.7, 1))], ao=(512, 512),
          note="Painted steel. It also cools the power transistors, which press against it from inside."),
        P("panel_top", "Top cover", [*closed["panel_top"], *new["lid_left"], *new["dark_panel_top"]],
          [mv(2, (0, 0, 240), (0, 0.22)), op.hinge(2, (-93, 50, 345), (1, 0, 0), 90, (0.15, 0.42)), mv(2, (536, 470, 0), (0.18, 0.5)), mv(2, (0, 0, -374), (0.47, 0.68))], ao=(512, 512),
          note="Lifts straight up. Warm air leaves through the slots along its edge."),
        P("panel_access", "Copier cover", [*closed["panel_access"], *new["lid_right"], *new["dark_panel_access"]],
          [mv(2, (0, 0, 309), (0.45, 0.68)), op.hinge(2, (153, 92, 287), (1, 0, 0), 90, (0.6, 0.88)), mv(2, (236, 370, 0), (0.64, 1))], ao=(512, 512),
          note="Closes the space that was kept for the copier."),
        P("base", "Base", [*o["tub"], *new["block"], *new["dark_base"]], [turned(4, (0, 0, 620), (0.4, 0.65)), op.hinge(4, (0, -1, 59), (1, 0, 0), -90, (0.55, 0.75)), turned(4, (20, 477, 0), (0.62, 0.82)), turned(4, (0, 0, -580), (0.8, 1))], "housing",
          ao=(1024, 1024), note="Dark plastic with four rubber feet, held by five quarter-turn fasteners."),
        P("panel_bottom", "Bottom sheets", [*o["sheets"], *new["dark_panel_bottom"]],
          [turned(4, (0, 0, 330), (0, 0.2)), op.hinge(4, (2, -1, 28), (1, 0, 0), -90, (0.15, 0.4)), turned(4, (22, 396, 0), (0.18, 0.45)), turned(4, (0, 0, -380), (0.42, 0.6))], "housing", ao=(512, 512),
          note="The front one is punched full of holes to cool the logic boards. Three screws hold it."),
        P("board_rut", "Timing board", new["rut"], [turned(5, (0, 0, 230), (0.22, 0.42)), turned(5, (300, 0, 0), (0.38, 0.58)), op.hinge(5, (0, -181, 52), (0, 0, 1), 90, (0.52, 0.75)), turned(5, (125, 74, 0), (0.66, 0.85)), turned(5, (0, 0, -524), (0.8, 1))], "housing",
          ao=(1024, 512), note="Holds the program in read-only memory, the serial port and the clock. There is no microprocessor: ordinary logic chips do the work."),
        P("board_dp", "Data and memory board", new["dp"], [turned(5, (0, 0, 230), (0.22, 0.42)), turned(5, (-400, 0, 0), (0.38, 0.58)), op.hinge(5, (0, 107, 57), (0, 0, 1), 90, (0.52, 0.75)), turned(5, (-130, -126, 0), (0.66, 0.85)), turned(5, (0, 0, -524), (0.8, 1))], "housing", ao=(1024, 512),
          note="The arithmetic and the memory: fourteen grey chips keep the characters on the screen."),
        P("board_char", "Character generator card", new["char"], [turned(5, (0, 0, 400), (0, 0.22)), op.hinge(5, (109, 88.5, 49), (0, 0, 1), 90, (0.2, 0.5)), turned(5, (-203, 40, 0), (0.18, 0.5)), turned(5, (0, 0, -708), (0.84, 1))], "housing",
          note="Holds the dot patterns of the letters."),
        P("board_interface", "Interface card", new["eia"], [turned(5, (0, 0, 330), (0, 0.22)), op.hinge(5, (37, -95, 44), (0, 0, 1), 90, (0.2, 0.5)), turned(5, (-275, 64, 0), (0.18, 0.5)), turned(5, (0, 0, -638), (0.84, 1))], "housing",
          note="Matches the signals to the line that leads to the computer. The data cord is tied to it."),
        P("board_monitor", "Monitor and power supply board", [*new["monitor"], *new["lever"]],
          [turned(6, (0, 4, 0), (0.18, 0.26)), turned(6, (0, 0, 330), (0.26, 0.5)), turned(6, (0, -60, 0), (0.45, 0.6)), op.hinge(6, (0, lay.MON_Y + AT[1], 203), (1, 0, 0), 180, (0.56, 0.8)), turned(6, (-456, 0, 0), (0.58, 0.86)), turned(6, (0, 185, 0), (0.8, 1))], "housing", ao=(1024, 512),
          note="Drives the picture tube and makes the direct voltages. The white lever sets the brightness."),
        P("heatsink", "Heat sink", new["sink"], [], "board_monitor", ao=(256, 256), note="Carries heat from the power transistors to the steel back plate."),
        P("connector_supply", "Supply plugs", new["supply"], [turned(5, (0, 0, 24), (0, 0.12)), op.move(5, (0, 16, 0), (0.1, 0.22)), op.move(5, (0, 24, -17.6), (0.88, 1))], "board_dp", note="Two ribbons of wire bring power from the monitor board."),
        P("connector_keyboard", "Keyboard plug", new["keyplug"], [turned(5, (0, 0, 26), (0, 0.12)), turned(5, (106, 0, 0), (0.1, 0.2)), turned(5, (0, -60, -20), (0.18, 0.26)), op.move(7, (300, 0, 0), (0.3, 0.6)), op.move(7, (0, -18.8, 79.8), (0.6, 0.9))], "keyboard", note="Joins the keyboard to the logic boards."),
        P("connector_neck", "Tube socket", new["neck"], [op.move(6, (0, 26, -5.3), (0, 0.18)), op.move(6, (0, 67, -92), (0.5, 1))], "board_monitor", note="Fits over the pins at the end of the tube and feeds the electron gun."),
        P("connector_yoke", "Yoke plug", new["yokemate"], [op.move(6, (0, 9, 0), (0, 0.18)), op.move(6, (0, 41.5, -57), (0.5, 1))], "board_monitor", note="Joins the monitor board to the coils on the neck of the tube."),
        P("connector_transformer", "Transformer plug", new["supplymate"], [op.move(6, (-22, 10, 0), (0, 0.18)), op.move(6, (0, 8.7, -46), (0.5, 1))], "board_monitor", note="Brings the low voltages of the transformer to the board."),
        P("connector_anode", "High voltage lead", new["anode"], [turned(6, (0, -30, 0), (0, 0.18))], "crt", note="Carries about 11,000 volts. The tube must be discharged before anyone touches it."),
        P("capacitors", "Smoothing capacitors", new["caps"], [], "housing", ao=(256, 256), note="They even out the supply voltages. In this model they stay in the housing."),
        P("keyboard", "Keyboard", [*closed["keyboard"], *new["keys"]],
          [turned(7, (0, -4, 0), (0, 0.04)), turned(7, (0, 0, 340), (0, 0.35)), turned(7, (-473, -158, 0), (0.3, 0.8)), roll(7, -17.7, 100, (0.35, 0.75)), op.hinge(7, (0, -240, 100), (1, 0, 0), TILT, (0.4, 0.8)), turned(7, (0, 0, -592.5), (0.75, 1))], "housing",
          ao=(1024, 512), note="81 keys on one circuit board, with the chips that find out which key is down."),
        P("crt", "Picture tube", [*new["crt"], *o["edge"]],
          [turned(8, (0, 5, 0), (0, 0.06)), turned(8, (0, 0, 400), (0.05, 0.4)), turned(8, (334, 0, 0), (0.32, 0.64)), roll(8, -85, 190, (0.36, 0.66)), turned(8, (0, 0, -340), (0.62, 0.8)), turned(8, (0, 310, 0), (0.76, 0.93)), turned(8, (0, 0, -129), (0.92, 1))], "housing", ao=(1024, 1024),
          note="A 12-inch tube on two zinc-coated plates. The glass is under vacuum."),
        P("screen", "Screen", closed["screen"], [], "crt", note="Shows 24 lines of 80 characters in white."),
        P("yoke", "Deflection yoke", new["yoke"], [], "crt", note="Copper coils that steer the electron beam across the screen."),
        P("transformer", "Transformer plate", [*o["plate"], *new["transformer"]],
          [turned(9, (-316, 0, 0), (0, 0.5)), turned(9, (0, 0, 110), (0.35, 0.52)), roll(9, 180, 180, (0.42, 0.7)), turned(9, (0, 0, -110), (0.66, 0.8)), turned(9, (0, 216, 0), (0.76, 0.92)), turned(9, (0, 0, -109), (0.9, 1))], "housing", ao=(512, 512),
          note="Mains transformer, filter, circuit breaker and power switch on one bent steel plate. Its upright is the dark panel outside."),
        P("cable_cords", "Mains and data cords", closed["cables"], [mv(3, (285, 0, 0), (0, 0.22)), mv(3, (0, -750, 0), (0.2, 0.55)), mv(3, (-429, 0, 0), (0.5, 0.75)), op.hinge(3, (191, 222, 0), (0, 0, 1), 90, (0.6, 0.88)), mv(3, (0, 107, 0), (0.85, 1))],
          note="In the real terminal the mains cord stays fixed to the transformer plate; here it lies aside."),
    ]  # fmt: skip
    sup = [lay.HALF - x for x in lay.PLUGS_MON]
    rib = ("#6a4630", "#b0302a", "#d87838", "#d2b232", "#2f7a4a", "#4a5ea0", "#68428a", "#96969a", "#dedcd2")
    dpx = [x - lay.HALF for x in lay.LEADS_DP]
    pairs = [(min(sup, key=lambda s: abs(s - d)), d) for d in dpx]
    neck = vt.axis(334)
    hx, hz = lay.HALF - lay.HV[0], lay.MON_TOP - lay.HV[1]
    px, py = lay.PLUG_KEYS
    cables = [
        {"wires": list(rib), "r": 0.95, "a": end("connector_supply", (s, lay.MON_Y + 3, lay.MON_TOP - lay.MH - 6), (0, 0.1, -1), (-3.6, 0, 0)),
         "b": end("board_dp", (d, lay.DP_Y + lay.DP_D - 1, lay.LOGIC_Z - 4), (0, 1, -0.2), (1.4, 0, 0)), "reach": [22, 20]} for s, d in pairs
    ]  # fmt: skip
    cables += [
        {"wires": [*rib, "#1d1d1f"], "r": 0.8, "a": end("connector_keyboard", (px - lay.HALF, lay.RUT_Y + py, lay.LOGIC_Z - 17), (0.32, 0.4, 0.86), (0, 2.6, 0)),
         "b": end("keyboard", (208, 160, 113), (0.58, 0.38, 0.72), (0, 1.4, 0.3)), "reach": [168, 41]},
        {"wires": ["#1d1d1f", "#b0302a", "#dedcd2", "#4a5ea0", "#6a4630", "#d2b232"], "r": 0.95, "a": end("connector_neck", neck, (0, 1, -0.4), (2.6, 0, 0)),
         "b": end("board_monitor", (-88, lay.MON_Y - 3, 150), (0, -1, 0), (3, 0, 0)), "reach": [40, 50]},
        {"wires": ["#4a5ea0", "#dedcd2", "#b0302a", "#1d1d1f"], "r": 0.95, "a": end("connector_yoke", (-9, 523, 139), (0, 1, 0.1), (2.4, 0, 0)),
         "b": end("board_monitor", (-14, lay.MON_Y - 3, 175), (0, -1, 0), (2.4, 0, 0)), "reach": [30, 30]},
        {"wires": ["#8e527f", "#8e527f", "#34807c", "#34807c", "#2f7a4a"], "r": 1.4, "a": end("connector_transformer", (-26.4, 546, 122), (-1, 0.2, 0), (0, 2.4, 0)),
         "b": end("board_monitor", (-56, lay.MON_Y - 3, 122), (0, -1, 0), (3.2, 0, 0)), "reach": [18, 22]},
        {"wires": ["#6e2430"], "r": 2.3, "a": end("connector_anode", (hx, lay.MON_Y - 60, hz), (0, -1, 0), (0, 0, 0)), "b": end("crt", vt.axis(184, 91, -25), (0.75, 0.6, -0.2), (0, 0, 0)), "reach": [90, 40]},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["terminal", "keyboard", "screen", "cables"],
        "at": (0, 0, 0),
        "cables": cables,
    }


__all__ = ["open_art", "open_kit"]
