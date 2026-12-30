"""The BBC Micro Model B coming apart: parts, steps and motions (docs/lab/HQ-MODELS.md, "Machines that open").

Order after the Service Manual 1.4 and the three dismantling videos listed in sources.md, "Inside".
The board is an issue 7 with disc interface and Econet, as in the closed model's rear panel. The
closed machine's own objects are sorted here by the real part they belong to; the board is in
board.py, the leads in leads.py, the insides of the case in shell.py."""

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines.bbc import (
    board as bbc_board, inart as bbc_inart, leads as bbc_leads, model as bbc, psu as bbc_psu, shell as bbc_shell,
    slim as bbc_slim
)
from machines.bbc import case
from machines.bbc import layout as lay
from machines import place
from machines.bbc.shell import CASE_LOW, CASE_REAR, KEY_SCREWS, PSU_SCREWS

DX, DY, DZ = bbc.AT_PC
STEPS = ["Undo the four case screws", "Lift the lid off", "Undo the screws underneath and unplug the keyboard", "Take the keyboard out", "Pull the power leads off the board",
         "Take the power supply out", "Turn the power supply over", "Undo the board screws and the video socket", "Lift the main board out", "Pull the chips"]  # fmt: skip

MAINS = (-178.0, 340.0, 17.0, 3.4)  # where the cord leaves the supply: x, y, z, radius


def open_art(a):
    out = bbc.art(a)
    return out | bbc_inart.artwork(a, bbc.key_list(), bbc.U, bbc.ESC, bbc.EDGE)


def materials(a):
    violet = pl.material("violet", "#d9b8d4", 0.2)
    violet.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55
    violet.blend_method = "BLEND"
    return bbc.materials(a) | {
        "violet": violet,
        "nylon": pl.material("nylon", "#e6e4dc", 0.5),
        "void": pl.material("void", "#070708", 0.9),
        "kbplate": pl.material("kbplate", "#0c0c0e", 0.7),
        "lacquer": pl.material("lacquer", "#ffffff", 0.14, tex=f"{a}/bbc_inside.png"),
        "board": pl.material("board", "#ffffff", 0.55, tex=f"{a}/bbc_board_top.png"),
        "solder": pl.material("solder", "#ffffff", 0.5, tex=f"{a}/bbc_board_back.png"),
        "kb": pl.material("kb", "#ffffff", 0.5, tex=f"{a}/bbc_kb.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/bbc_inside.png"),
        "passivated": pl.material("passivated", "#ffffff", 0.27, 0.6, tex=f"{a}/bbc_steel.png"),
        "tin": pl.material("tin", "#b2b1aa", 0.52, 0.7),
    }


def middle(o):
    """Middle of the object's box in machine millimetres."""
    v = [p.co for p in o.data.vertices]
    c = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]
    return c[0] - DX, c[1] - DY, c[2] - DZ


def sort(objs):
    """The closed computer's own objects by the part they belong to."""
    out = {
        n: []
        for n in (
            "base",
            "screws_case",
            "screws_keyboard",
            "screws_psu",
            "psu",
            "outlet",
            "board",
            "video",
            "lamps",
        )
    }
    near = lambda c, spots: any(abs(c[0] - x) < 6 and abs(c[1] - y) < 6 for x, y in spots)  # noqa: E731
    for o in objs:
        n, c = o.name.split(".")[0], middle(o)
        if n in ("screw", "cross"):
            if c[1] > case.D - 2:
                to = "screws_case"
            else:
                to = "screws_case" if near(c, CASE_LOW) else "screws_keyboard" if near(c, KEY_SCREWS) else "screws_psu"
        elif n in ("psuplate", "switchframe", "rocker", "d_psu1", "d_On", "d_Off", "d_volts", "gland"):
            to = "psu"
        elif n == "outlet" or (n == "pin" and c[1] > 150):
            to = "outlet"
        elif n in ("washer", "nut", "bnc", "bayonet") or (n in ("sleeve", "centre") and c[0] < 150):
            to = "video"
        elif n in case.LAMPS:
            to = "lamps"
        elif n in ("base", "deck", "lip", "foot", "rearfilm") or n.startswith("d_"):
            to = "base"
        elif n == "keybed":
            geo.bpy.data.objects.remove(o)
            continue
        else:  # headers with their pins and latches, and the sockets at the rear
            to = "board"
        out[to].append(o)
    return out


def screw_shafts(uv, m):
    """Threads of the closed model's screw heads, and the screws only seen inside."""
    kits = {n: bits.Kit(uv) for n in ("screws_case", "screws_under", "screws_board")}

    def thread(k, ln, r=1.5, col="black"):
        k.tube([(r, 0), (r, ln - 2), (0.4, ln)], col, "z", 10)

    for x, y in CASE_LOW:
        thread(kits["screws_case"].at(x, y, case.roof(y)), 17)
    for x, z in CASE_REAR:
        thread(kits["screws_case"].at(x, case.D + 0.4, z, 0, 0, 90), 14)
    for x, y in KEY_SCREWS:
        thread(kits["screws_under"].at(x, y, case.roof(y)), 15)
    for x, y in PSU_SCREWS:
        thread(kits["screws_under"].at(x, y, 0), 7.5, 1.6, "pin")
    k = kits["screws_board"]
    for px, py in lay.SCREWS:
        k.at(lay.X(px), lay.Y(py), lay.ZB)
        k.tube([(3.7, 0.05), (3.7, 0.8), (3.3, 1.2), (2.4, 2.6)], "darksteel", "z", 18)
        k.box(3.2, 0.7, 0.05, "black", z=2.6)
        k.box(0.7, 3.2, 0.05, "black", z=2.6)
        k.at(lay.X(px), lay.Y(py), lay.ZB + 0.1, 0, 180)
        thread(k, 6.6, 1.3, "pin")
    return {n: k.make("bits_" + n, m["bits"]) for n, k in kits.items()}


def open_kit(a, arts):
    m = materials(a)
    uv, rects = arts["in_uv"], arts["in"]
    keep = bbc.materials
    bbc.materials = lambda _: m  # the closed machine's own objects share these materials
    try:
        c = op.closed(bbc.build(a, arts), "computer", "keys", "cables")
    finally:
        bbc.materials = keep
    s = sort(c["computer"])
    for o in [o for o in c["panel_lid"] if o.name.startswith("slotback")]:
        c["panel_lid"].remove(o)
        geo.bpy.data.objects.remove(o)
    for o in c["panel_lid"]:  # the three lamps look through holes in the panel
        if o.name.split(".")[0] in ("lid", "film"):
            y = 19.5 / case.COS
            holes = [case.tilted(geo.cylinder("t", 2.7, -6, 3, "z", None, (x, y), 16)) for x in case.LAMPS.values()]
            geo.cut(o, place(holes, bbc.AT_PC), m["case"])
    cord = [o for o in c["cables"] if abs(middle(o)[0] + 178) < 90 and case.D < middle(o)[1] < 850]
    for o in c["cables"]:
        if o not in cord:
            geo.bpy.data.objects.remove(o)

    spots = [(bbc.ESC + q["x"] * bbc.U, bbc.EDGE + (0.5 - q["row"]) * bbc.U) for q in bbc.key_list()]
    spots += [(bbc.ESC + (6.75 + d) * bbc.U, bbc.EDGE - 4.5 * bbc.U) for d in (-2.6, 0, 2.6)]
    socket, nut = bbc_leads.video(m)
    new = {
        "base": bbc_shell.base_inside(m, s["base"]),
        "lid": bbc_shell.lid_inside(m),
        "board": bbc_board.main_board(m, uv, rects),
        "keyboard": bbc_board.keyboard(m, uv, rects, spots),
        "speaker": bbc_board.speaker(m, uv),
        "psu": bbc_psu.supply(m, uv, rects, []),
        "loom": bbc_leads.loom(m, uv),
        "ribbon": bbc_leads.ribbon(m, uv),
        "plug": bbc_leads.speaker_plug(m, uv),
        "socket": socket,
        "stub": [geo.cylinder("cordin", MAINS[3], MAINS[1], 347.0, "y", m["cord"], (MAINS[0], MAINS[2]), 14)],
        "nut": nut,
    }
    screws = screw_shafts(uv, m)
    ic = bbc_board.chips(m, uv, rects)
    for parts in [*new.values(), *ic.values(), screws.values()]:
        place(parts, bbc.AT_PC)
        swatch(parts, {n: v for n, v in arts["swatch"].items() if n not in bbc.GLOSS and n != "tin"}, m["prints"])

    P, up = op.Part, op.move
    at = lambda x, y, z: (x + DX, y + DY, z + DZ)  # noqa: E731
    keys_out = [up(4, (0, 0, 95), (0, 0.45)), up(4, (0, -262, 0), (0.35, 0.85)), up(4, (0, 0, -80), (0.75, 1))]
    psu_out = [
        up(6, (0, -5.2, 0), (0.15, 0.35)),
        up(6, (0, 0, 130), (0.3, 0.65)),
        up(6, (0, -61.2, 0), (0.42, 0.65)),
        up(6, (-212, 0, 0), (0.62, 1)),
    ]
    # the sockets leave the rear wall, the rear edge rises, and the header latches draw back from under the shelf
    front = at(0, 100, 9)
    board_out = [up(9, (-0.8, -9, 0), (0, 0.2)), op.hinge(9, front, (1, 0, 0), 13, (0.15, 0.45)), up(9, (0, 30, 5), (0.45, 0.66)),
                 up(9, (0, 0, 145), (0.65, 1)), op.hinge(9, front, (1, 0, 0), -13, (0.78, 1))]  # fmt: skip
    fold = at(0, lay.Y(lay.PL13[1]), lay.ZB + 2)
    parts = [
        P("base", "Lower case", [*s["base"], *new["base"]], ao=(1024, 1024), note="The bus connectors open into the recess under the keyboard."),
        P("screws_case", "Case screws", [*s["screws_case"], screws["screws_case"]], [], note="Two long screws that reach up through the case into the front of the lid."),
        P("panel_lid", "Lid", [*c["panel_lid"], *new["lid"]], [up(2, (0, 0, 160), (0, 0.6)), up(2, (0, 150, 190), (0.5, 1))], ao=(1024, 1024),
          note="Four screws hold it: two at the rear and two underneath."),
        P("keyboard", "Keyboard", [*new["keyboard"], *new["plug"], *s["lamps"]], keys_out, ao=(1024, 512), note="It has a circuit board and four chips of its own."),
        P("keycaps", "Keycaps", c["keys"], [up(4, (0, 0, 34), (0.8, 1))], "keyboard", ao=(1024, 512), planar=("key",), note="73 keys and the space bar. The red ones, f0 to f9, can be given commands of their own."),
        P("speaker", "Loudspeaker", new["speaker"], [up(4, (0, 0, 34), (0.8, 1))], "keyboard", note="It sits under the slots at the left of the name strip."),
        P("screws_under", "Keyboard and power supply screws", [*s["screws_keyboard"], *s["screws_psu"], screws["screws_under"]], [up(3, (0, 0, -42), (0, 0.6))], note="Two hold the keyboard and three hold the power supply, all from below."),
        P("psu", "Power supply", [*new["psu"], *s["psu"], *s["outlet"]], [*psu_out, op.hinge(7, at(-157.7, 0, 29), (0, 1, 0), 180)], ao=(1024, 1024),
          note="It gives +5 V, −5 V and +12 V. The six-way outlet feeds a disc drive."),
        P("cable_power", "Power leads", new["loom"], [up(5, (0, 0, 24)), up(6, (0, 0, 110), (0, 0.3)), up(6, (0, -195, 0), (0.1, 0.45)), up(6, (-330, 0, 0), (0.6, 1))],
          note="They push on to tabs at four places on the board."),
        P("cable_mains", "Mains cord", [*cord, *new["stub"]], note="It is clamped in the power supply and runs out through the opening at the rear."),
        P("mainboard", "Main board", [*new["board"], *s["board"]],
          board_out,
          ao=(1536, 768), note="Acorn part 203,000, issue 7, with the disc interface and Econet fitted."),
        P("cable_keyboard", "Keyboard cable", new["ribbon"], [op.hinge(3, fold, (1, 0, 0), -12, (0.5, 1)), op.hinge(10, fold, (1, 0, 0), 38, (0, 0.35))], "mainboard",
          note="Soldered to the main board; its housing slides on to seventeen pins of the keyboard."),
        P("connector_video", "Video socket", [*s["video"], *new["socket"]], [up(8, (0, 46, 0), (0.35, 0.9))], note="It goes in from the rear and is held by a nut inside."),
        P("screws_board", "Board screws", [screws["screws_board"]], [up(8, (0, 0, 40), (0, 0.8)), up(9, (0, 0, 190), (0, 1))], note="They hold the main board to the lower case."),
        P("nut_video", "Video socket nut", new["nut"], [up(8, (0, -10, 0), (0, 0.3)), up(8, (0, 0, 26), (0.3, 0.7))], "mainboard",
          note="The nut and its solder tag hang on by two white wires to the board."),
    ]  # fmt: skip
    rear_screws = [o for o in s["screws_case"] if middle(o)[1] > 200]
    parts[1].objs = [o for o in s["screws_case"] if o not in rear_screws]
    names = {
        "ic_cpu": ("6502A processor", 58, "Runs at 2 MHz."),
        "ic_crtc": ("6845 display controller", 44, "Times the picture and tells which memory to show."),
        "ic_vidproc": ("Video processor", 58, "Acorn's own chip: turns bytes from memory into coloured dots."),
        "ic_serproc": ("Serial processor", 44, "Acorn's own chip for the cassette and RS423 ports."),
        "ic_teletext": ("SAA5050 teletext generator", 34, "Draws the letters and blocks of screen mode 7."),
        "ic_via": ("6522 interface adapters", 34, "One for the machine itself, one for the printer and user ports."),
        "ic_disc": ("8271 disc controller", 48, "Runs the disc drives."),
        "ic_sound": ("SN76489 sound chip", 34, "Three tone channels and one of noise."),
        "rom": (
            "Operating system, BASIC and DNFS ROMs",
            44,
            "16 KB each. The two sockets beside them are free for more.",
        ),
        "ram": ("32 KB RAM", 24, "Sixteen chips of 16 kilobits."),
    }
    for n, (en, dz, note) in names.items():
        lift = [up(10, (0, 0, dz), (0, 0.8) if dz > 40 else (0.2, 1))]
        if n in (
            "ic_via",
            "ic_disc",
        ):  # they stand under the keyboard cable: wait until it is folded, then go behind it
            lift = [up(10, (0, 0, dz), (0.35, 1)), up(10, (0, 20, 0), (0.4, 0.65))]
        parts.append(P(n, en, ic[n], lift, "mainboard", note=note))
    parts = split_case_screws(parts, rear_screws, screws)
    for p in parts:
        bbc_slim.trim(p)
    bbc_slim.sheet(parts, "bbc_prints", a)
    return {"parts": parts, "steps": STEPS, "replaces": ["computer", "keys"], "cables": cables(at), "at": (0, 0, 0),
            "motions": [up(1, (0, 0, 60), (0, 0.5))]}  # fmt: skip


def split_case_screws(parts, rear_screws, screws):
    """Two screws leave to the rear and two downwards."""
    shafts = screws["screws_case"]
    behind = geo.part(shafts, geo.box("t", (600, 60, 100), (0, DY + 345, DZ + 10), None, 0))
    low = parts[1]
    low.objs = [*low.objs, behind[0]]
    low.name, low.id, low.motions = "Case screws below", "screws_case", [op.move(1, (0, 0, -44), (0.35, 1))]
    far = op.Part(
        "screws_rear", "Case screws at the rear", [*rear_screws, behind[1]], [op.move(1, (0, 46, 0), (0.35, 1))], note="Two screws in the rear wall that hold the back edge of the lid."
    )
    return [*parts[:2], far, *parts[2:]]


def cables(at):
    sx, sy, _ = lay.PL15
    px, py, pz = bbc_leads.START
    tag = lambda dx, y, z: at(136.8 + dx, y, z)  # noqa: E731
    board = lambda x, y: at(lay.X(x), lay.Y(y), lay.ZB)  # noqa: E731
    return [
        {"wires": ["#b3202a", "#1c1c1f"], "r": 0.8, "a": op.end("speaker", at(-121.2, 160.6, case.panel(160.6) + lay.KB_Z + 1.4), (0.15, 1, 0.2), (-1.8, 0, 0)),
         "b": op.end("keyboard", at(lay.X(sx), lay.Y(sy), lay.ZB + 9), (-0.35, 1, 0.12), (1.8, 0, 0))},
        {"wires": ["#b3202a", "#1c1c1f", "#b3202a", "#1c1c1f", "#b3202a", "#1c1c1f", "#6a4c86"], "r": 0.95,
         "a": op.end("psu", at(-116.6, 181, 32), (0.8, -0.1, 0.5), (0, 0.5, 0.9)), "b": op.end("cable_power", at(px, py, pz), (-0.3, -0.7, 0.4), (0.9, 0.3, 0.3))},
        {"wires": ["#f6f4ec"], "r": 0.9, "a": op.end("nut_video", tag(-4.5, 341.4, 27), (-0.5, -0.7, 0.7), (1, 0, 0)),
         "b": op.end("mainboard", board(2330, 120), (0, 0.1, 1), (1, 0, 0))},
        {"wires": ["#f6f4ec"], "r": 0.9, "a": op.end("nut_video", tag(0, 332, 17), (-0.3, -1, 0.5), (1, 0, 0)),
         "b": op.end("mainboard", board(2425, 150), (0, -0.2, 1), (1, 0, 0))},
        {"wires": ["#dedbd0"], "r": MAINS[3], "a": op.end("psu", at(*MAINS[:3]), (0, 1, 0), (1, 0, 0)), "b": op.end("base", at(*MAINS[:3]), (0, -0.3, 1), (1, 0, 0))},
    ]  # fmt: skip
