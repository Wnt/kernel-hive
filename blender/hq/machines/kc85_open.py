"""KC 85/4 that comes apart: `kc85_open.open_kit` for build.py, the parts from kc85_boards.py, kc85_upper.py and kc85_psu.py.

Order of the work, from the photos of an opened machine (kc85.sources.md, "Inside"): the blank covers and the two button
caps pull off; two screws a side hold each of the bent sheets; the supply lead ends in a plug on the main board; the upper board is
held by three screws and hangs on three ribbons; the guide rails of the module shafts lie between the two frames; the main
board is screwed from below, so the unit is raised and its lower sheet taken off first."""

import bits
import geo
import openable as op
import pipeline as pl
from machines import kc85_boards as boards
from machines import kc85_case as case
from machines import kc85_inart as inart
from machines import kc85_layout as lay
from machines import kc85_psu as psu
from machines import kc85_upper as higher
from machines import tv_fidelity14 as tv

try:
    from mathutils import Vector
except ImportError:
    Vector = tuple

STEPS = [
    "Unplug the keyboard, pull off the slot covers and button caps",
    "Undo the side screws and lift off the lid",
    "Unplug the supply lead from the main board",
    "Undo three screws and lift out the upper board with its ribbons",
    "Lift out the guide rails of the two module shafts",
    "Raise the unit off its lower sheet",
    "Undo four screws from below and lift out the main board",
    "Lift out the power supply",
    "Lift the chips off the board",
    "Take the power supply and the upper board apart",
]
RAISE = 84


def path(step, at, legs):
    """Motions through the poses (y, z, tilt about the x axis through `at`), each with the span of the step it takes."""
    out, p = [], (0, 0, 0)
    for q, span in legs:
        out.append(op.move(step, (0, q[0] - p[0], q[1] - p[1]), span))
        if q[2] != p[2]:
            out.append(op.hinge(step, at, (1, 0, 0), q[2] - p[2], span))
        p = q
    return out


# Both units are nearly as long as the gap between the frames is wide, so they come out tilted. Poses tried out against the meshes.
BOARD_OUT = [
    ((5, 0, 0), (0.2, 0.28)),  # back out of the round holes of the front panel
    ((5, 20, -22), (0.28, 0.45)),
    ((18, 20, -22), (0.45, 0.55)),
    ((18, 66, -22), (0.55, 0.72)),
    ((0, 96, -22), (0.72, 0.85)),
    ((0, 130, 0), (0.85, 1)),
]
PLUG, ASIDE = (
    (*psu.PLUG, lay.Z_MAIN + 7.3),
    (113.0, 128.0, 49.1),
)  # the supply plug on its pins, and lying on the heat sink
REST = [
    op.move(3, (0, 0, 60), (0, 0.35)),
    op.move(3, (ASIDE[0] - PLUG[0], ASIDE[1] - PLUG[1], 0), (0.3, 0.75)),
    op.hinge(3, PLUG, (1, -1, 1), 120, (0.3, 0.75)),  # flat, its wires towards the front, the end of the sleeve up
    op.move(3, (0, 0, ASIDE[2] - PLUG[2] - 60), (0.75, 1)),
]
SUPPLY_OUT = [
    ((2.4, 0, 0), (0, 0.08)),
    ((4.8, -1, 18), (0.08, 0.35)),
    ((17, 38, 19), (0.35, 0.6)),
    ((17, 76, 0), (0.6, 0.8)),
]


def open_art(a):
    return inart.artwork(a)


def materials(a):
    tex = f"{a}/kc85_inside.png"
    return {
        "bits": pl.material("bits", "#ffffff", 0.48, tex=tex),
        "mainpcb": pl.material("mainpcb", "#ffffff", 0.4, tex=f"{a}/kc85_mainboard.png"),
        "upperpcb": pl.material("upperpcb", "#ffffff", 0.7, tex=f"{a}/kc85_upperboard.png"),
        "galv": pl.material("galv", "#a9adac", 0.42, metal=0.45),
        "passivated": pl.material("passivated", "#b3a67c", 0.4, metal=0.45),
        "alu": pl.material("alusink", "#b9bbba", 0.45, metal=0.35),
        "shade": shade("kc85_shade", "#08080a"),
        "shadegreen": shade("kc85_shadegreen", "#0c1c12"),
        "mould": pl.material("mould", "#c6c4b8", 0.55),
    }


def shade(name, colour):
    """What one sees in the dark behind slots, from outside only: its back is not drawn, so from inside nothing is hidden."""
    m = pl.material(name, colour, 0.95)
    m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    m.use_backface_culling, m.blend_method = True, "BLEND"  # the bake leaves such faces out
    return m


def vents(m, low):
    """Dark faces close behind the cooling slots of a sheet: the green of the boards, black over the supply."""
    z, up = (2.0, -1) if low else (69.45, 1)
    a, b = case.VENTY[-1] - 4, case.VENTY[0] + 4
    out = []
    for i in range(4):
        x0, x1 = case.VENTX[4 * i] - 7, case.VENTX[4 * i + 3] + 7
        q = [Vector(p) for p in ((x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z))]
        out.append(geo.face("shade", q, (0, 0, up), m["shade" if i == 3 else "shadegreen"]))
    return out


def rear_slots(m):
    """The same behind the two slots of the rear panel, above and below the board's edge, which comes through between them."""
    y, out = case.PR - 1.6, []
    for u0, v0, u1, v1 in case.OPEN.values():
        x0, x1 = case.rx(u1) - 2, case.rx(u0) + 2
        for z0, z1 in ((case.rz(v1) - 2, lay.Z_UP - 0.1), (lay.Z_UP + 1.7, case.rz(v0) + 2)):
            q = [Vector(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
            out.append(geo.face("shade", q, (0, 1, 0), m["shade"]))
    return out


def kind(o):
    return o.name.split(".")[0]


def rails(m, uv):
    """Four galvanised channels between the frames: low at the rear, under the upper board, higher in the module shafts."""
    out, g = [], m["galv"]
    k = bits.Kit(uv)
    a, b, step = 16.0, 241.0, 123.0
    # x of the web, side the flange points to
    for web, s in ((-176.4, 1), (-50.2, -1), (-32.6, 1), (89.6, -1)):
        w = 7.2
        mid = web + s * w / 2
        out.append(geo.box("rail_in", (1.0, b - a, 11), (web, (a + b) / 2, 31), g, 0.2, 1))
        out.append(geo.box("rail_in", (w, b - a, 1.0), (mid, (a + b) / 2, 41.2), g, 0.2, 1))
        out.append(geo.box("rail_in", (1.0, step - a, 20), (web, (a + step) / 2, 41.6), g, 0.2, 1))
        out.append(geo.box("rail_in", (w, step - a, 1.0), (mid, (a + step) / 2, 61.0), g, 0.2, 1))
        k.at(mid, b - 4.5, 42.2)
        k.tube([(2.3, 0), (2.3, 1.2), (1.8, 1.7)], "tin", "z", 10)
    for (x, y), web in zip(
        (lay.upper(*q) for q in lay.SCREWS), (89.6, -32.6, -176.4), strict=True
    ):  # lugs that hold the upper board
        lo, hi = sorted((x - 3.5 if web > x else x + 3.5, web))
        out.append(geo.box("rail_in", (hi - lo, 8, 1.0), ((lo + hi) / 2, y, lay.Z_UP - 1.05), g, 0.1, 1))
        out.append(geo.box("rail_in", (1.0, 8, lay.Z_UP - 1.05 - 41.8), (web, y, 41.8), g, 0.1, 1))
    out.append(k.make("bits_railscrews", m["bits"]))
    return out


def frame_lugs(m):
    """Corner and middle lugs of the two mouldings, which take the screws of the partition and the rails."""
    out = []
    for y, s in ((case.BEZEL, 1), (case.D - case.BEZEL, -1)):
        for x, w in ((-184.0, 8), (-41.5, 12), (181.0, 12)):
            out.append(geo.box("lug", (w, 4, 4), (x, y + s * 2, 65.2), m["mould"], 0.4, 1))
        for x in (-184.0, 90.0):
            out.append(geo.box("lug", (8, 4, 4), (x, y + s * 2, 2.4), m["mould"], 0.4, 1))
    for x in (-172.0, -52.0, -30.0, 87.0):  # shelves under the ends of the rails
        out.append(geo.box("lug", (9, 6.0, 9), (x, 242.6, 30.8), m["mould"], 0.4, 1))
    return out


def aerial(objs, at):
    """(what stays in the rear frame, the plug block, its loose lead). The curl of lead on the desk is drawn as a loose cable."""
    from machines import kc85

    x, y, z = (tv.AERIAL[0][i] + kc85.AT_TV[i] - at[i] for i in range(3))  # where the block's own origin lies
    stay, block, sleeve = [], [], None
    for o in objs:
        if kind(o) == "caps_aerial":
            geo.bpy.data.objects.remove(o)
        elif kind(o) != "caps_sleeve":
            block.append(o)
        elif min(v.co.x for v in o.data.vertices) > -100:
            stay.append(o)
        else:
            sleeve = o.data.materials[0]
            geo.bpy.data.objects.remove(o)
    end = (x + 64, y + 20.6, z - 0.8)
    block.append(geo.tube("caps_sleeve", [(x + 39, y + 17.6, z), (x + 52, y + 18.4, z), end], 2.3, sleeve, 8, 4))
    x, y, z = case.AERIAL[0], case.PR, case.AERIAL[1]
    lead = {
        "wires": ["#a9a8a2"],
        "r": 1.45,
        "a": op.end("cable_aerial", end, (1, 0.3, -0.1), (0, 0, 0)),
        "b": op.end("base", (x - 7, y + 37, z - 32), (-4, 10, -18), (0, 0, 0)),
        "reach": [110, 30],
    }
    return stay, block, lead


def open_kit(a, arts):
    from machines import kc85

    closed = kc85.build(a, arts)
    c = op.closed(closed, "system", "cables")
    ax, ay, az = kc85.AT_PC
    for obs in c.values():
        for o in obs:
            geo.move(o, (-ax, -ay, -az))
    m, uv, rects = materials(a), arts["in_uv"], arts["in"]

    def span(o, i):
        q = [v.co[i] for v in o.data.vertices]
        return min(q), max(q)

    # leads: which of the closed model's objects belong to which
    lead = {"keyboard": [], "aerial": [], "mains": [], "tv": []}
    for o in c["cables"]:
        to = (
            "tv"
            if kind(o) in ("grommet", "tvmains")
            else "keyboard"
            if span(o, 1)[1] < 40
            else "mains"
            if span(o, 0)[0] > 120
            else "aerial"
        )
        lead[to].append(o)

    base, low, buttons, green, red, sockets = [], [], [], [], [], []
    screws = {-1: [], 1: []}
    for o in c["system"]:
        n = kind(o)
        if n == "sheet":
            low.append(o)
        elif n in ("screw", "cross"):
            screws[1 if span(o, 0)[0] > 0 else -1].append(o)
        elif n == "button":
            buttons.append(o)
        elif n == "caps_led":
            (green if span(o, 0)[1] < 50 else red).append(o)
        elif n in ("collar", "p_din", "earth"):  # the round sockets are soldered to the main board
            sockets.append(o)
        elif n in ("keying", "edge", "green", "pin", "strip", "p_ribs"):
            geo.bpy.data.objects.remove(o)
        else:
            base.append(o)
    lid = [o for o in c["panel_lid"] if kind(o) == "sheet"]
    for o in c["panel_lid"]:
        if o not in lid:
            screws[1 if span(o, 0)[0] > 0 else -1].append(o)

    P, up, turn = op.Part, op.move, op.hinge
    ic = boards.chips(m, uv, rects)
    sleeve = next(o for o in lead["keyboard"] if kind(o) == "caps_sleeve")
    sx, sy = span(sleeve, 0)[0] + 3, span(sleeve, 1)[0]
    down = lambda step=6: up(step, (0, 0, -RAISE), (0, 0.45))  # noqa: E731 stays on the desk while the unit rises
    aerial_stub, aerial_block, aerial_lead = aerial(lead["aerial"], kc85.AT_PC)
    for o in lead["tv"]:  # the lead of the television is not part of this unit
        geo.bpy.data.objects.remove(o)
    around = ("base", "panel_lid", "panel_bottom", "mainboard", "board_upper")
    ps = [
        P("base", "Frames and connector panels", [*base, *frame_lugs(m), *rear_slots(m)], ao=(1024, 1024), note="Two alike plastic mouldings, front and rear, held together by the steel parts between them."),
        P("cable_keyboard", "Keyboard lead", lead["keyboard"], [up(1, (0, -7, 0), (0, 0.15)), turn(1, (sx, sy, 0), (0, 0, 1), -16, (0.15, 0.6)), down()], note="The keyboard sends its key codes as a train of pulses over this one lead."),
        P("cable_aerial", "Aerial plug", aerial_block, [up(1, (0, 0, -55.7), (0, 0.6)), down()], note="Goes into the aerial socket of the television. The other end of its lead is wound round a spool on the upper board; it is unsoldered from the modulator first."),
        P("cable_mains", "Mains lead and end of the aerial lead", [*lead["mains"], *aerial_stub], [], "base", note="The mains lead cannot be unplugged: inside it leads to the fuse and the mains switch, and is unsoldered there first."),
        P("panel_cover_c", "Cover of slot C", c["panel_cover_c"], [up(1, (0, -60, 0), (0.1, 0.6)), up(1, (0, 0, -45.8), (0.6, 1)), down()], note="Pulls out to make room for a plug-in module."),
        P("panel_cover_8", "Cover of slot 8", c["panel_cover_8"], [up(1, (0, -60, 0), (0.1, 0.6)), up(1, (0, 0, -45.8), (0.6, 1)), down()], note="The same as the cover of slot C. The slots are named after their addresses, 08 and 0C."),
        P("button_caps", "Button caps", buttons, [up(1, (0, -92, 0), (0, 0.35)), up(1, (0, 0, -23.1), (0.35, 0.6)), down()], note="Pushed onto the keys of the reset and the mains switch."),
        P("panel_lid", "Lid", [*lid, *vents(m, False)], [up(2, (0, 0, 120), (0.35, 0.8)), up(2, (0, 130, 40), (0.7, 1)), up(4, (0, 30, 180)), up(6, (0, 0, 40), (0, 0.45))], ao=(1024, 1024), mates=("base", "panel_bottom", "board_upper", "mainboard"), note="A sheet of steel bent round both edges, with 192 cooling slots."),
        P("screws_left", "Left side screws", screws[-1], [up(2, (-36, 0, 0), (0, 0.3))], note="The upper two hold the lid, the lower two its twin below."),
        P("screws_right", "Right side screws", screws[1], [up(2, (36, 0, 0), (0, 0.3))], note="The same as on the left: two for the lid and two for the lower sheet."),
        P("board_upper", "Upper board", higher.upper_board(m, uv, rects),
          [turn(4, (0, 250, lay.Z_UP), (1, 0, 0), -12, (0.1, 0.28)), up(4, (0, -17, 3), (0.28, 0.42)), up(4, (0, 0, 247), (0.42, 0.9)), turn(4, (0, 250, lay.Z_UP), (1, 0, 0), 12, (0.6, 0.85)), up(4, (0, 60, 40), (0.75, 1))], ao=(1024, 1024), mates=("base",),
          note="Board 4484.898-02903. Connects the module shafts, the expansion interface and the television: colour circuit, modulator and buzzer."),
        P("screws_upper", "Upper board screws", higher.upper_screws(m, uv), [up(4, (0, 0, 30), (0, 0.1))], "board_upper", note="Three, locked with red lacquer."),
        P("cable_ribbons", "Ribbon cables", higher.ribbons(m, uv, rects), [up(10, (0, 0, -34))], "board_upper", ao=(256, 256), mates=(*around, "edge_connectors", "psu"), note="Three ribbons of 26 ways carry the whole bus and the picture signals between the boards."),
        P("edge_connectors", "Edge connectors", higher.tongues(m, uv, rects), [], "board_upper", ao=(256, 256), mates=(*around, "cable_ribbons"), note="Two bare edges of the upper board, for the expansion interface and for a television with a TV-RGB input."),
        P("rails", "Module guide rails", rails(m, uv), [up(5, (0, 0, 205), (0, 0.85)), up(5, (0, 20, 0), (0.7, 1))], ao=(512, 512), note="Galvanised steel. Each pair guides a plug-in module to its connector on the upper board."),
        P("panel_bottom", "Lower sheet", [*low, *vents(m, True)], [down(), up(6, (0, 0, -7.4), (0.6, 1))], ao=(1024, 1024), note="The twin of the lid."),
        P("mainboard", "Main board", [*boards.main_board(m, uv, rects), *green, *sockets],
          path(7, (0, 12, lay.Z_MAIN), BOARD_OUT),
          ao=(1536, 1536), note="Board 4484.880-02902 with 64 KB of work memory, 64 KB of picture memory and the processor."),
        P("screws_main", "Main board screws", boards.main_screws(m, uv), [up(7, (0, 0, -16), (0, 0.2))], "mainboard", note="Four screws from below hold the main board."),
        P("supply_plug", "Supply plug", psu.supply_plug(m, uv, rects), REST, "psu_board", note="Feeds the main board with 5 and 12 volts and a small negative voltage."),
        P("psu", "Power supply", psu.chassis(m, uv, rects),
          [*path(8, (0, 20, 30), SUPPLY_OUT), up(8, (118, -3, 34), (0.75, 1))],
          ao=(512, 512), note="A steel partition keeps it apart from the boards. The mains fuse sits at the rear."),
        P("psu_transformer", "Mains transformer", psu.transformer(m, uv, rects), [up(10, (0, 0, 96), (0, 0.8))], "psu", ao=(512, 512), note="EI 78 core, 220 volts to 15.5 volts at 2 amperes."),
        P("psu_board", "Regulator board", [*psu.regulator(m, uv, rects), *red], [up(10, (0, 0, 12), (0.2, 0.35)), up(10, (0, -135, 0), (0.35, 0.8)), up(10, (0, 0, 40), (0.78, 1))], "psu", ao=(1024, 512), note="Switching regulator with a B260D controller; it also carries the mains switch."),
    ]  # fmt: skip
    names = {
        "ic_cpu": (
            "cpu",
            "UB880D processor",
            40,
            "East Germany's Z80, made by Mikroelektronik Erfurt; here at 1.77 MHz.",
        ),
        "ic_pio": (
            "pio",
            "UB855D parallel port",
            34,
            "Two ports: they switch the memory and drive the lamp and the sound volume.",
        ),
        "ic_ctc": (
            "ctc",
            "UB857D counter",
            34,
            "Four counters for sound, cassette tape, the keyboard and blinking colours.",
        ),
        "ic_rom": ("rom", "20 KB ROM", 34, "CAOS 4.2 in two erasable chips, and BASIC in a mask-programmed one."),
        "ic_ram": ("ram", "128 KB RAM", 26, "Sixteen U2164D of 64 kilobits, half of them for the picture."),
        "ic_logic": (
            "logic",
            "Logic chips",
            17,
            "Counters, gates and selectors from Frankfurt (Oder), with two Tesla memories from Czechoslovakia.",
        ),
    }
    for i, (g, en, h, note) in names.items():
        ps.append(P(i, en, ic[g], [up(9, (0, 0, h))], "mainboard", note=note))
    return {
        "parts": ps,
        "steps": STEPS,
        "replaces": ["system", "cables"],
        "at": kc85.AT_PC,
        "cables": [psu.supply_cable(op), aerial_lead],
        "motions": [up(6, (0, 0, RAISE), (0, 0.45))],
    }


__all__ = ["open_art", "open_kit"]
