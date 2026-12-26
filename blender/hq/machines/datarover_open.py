"""The DataRover 840 opened: the stand folds, the unit turns on its face with the rear edge to the visitor, then batteries, screws, back case,
card cage, black film, main board, battery frame, speaker and display. The case, stand, buttons, picture and stylus are the closed machine's own
objects (`openable.closed`), hollowed here. Boards and units: datarover_inboard.py; pictures: datarover_inart.py; sources: datarover.sources.md.

Everything but the stylus hangs from the front case, so that it turns with it. Motions are written in the lying frame of datarover_layout.py as the
visitor sees the unit on its face: `go` takes right, away and up. ESTIMATE: wall thickness, posts, the strip board of the controls, the display's back."""

import math

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import datarover_inart as pictures
from machines import datarover_inboard as inner
from machines import datarover_layout as lay
from machines import datarover_unit as unit
from machines.datarover_unit import block, inset
from machines.palm_open import stem, take

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

STEPS = [
    "Lay the stylus aside, fold the stand and turn the machine on its face",
    "Unlock the battery doors and take out both batteries",
    "Undo the five screws, lift off the back case and unhook the cover",
    "Pull out the two dummy cards and lift off the card cage",
    "Peel off the black film",
    "Unplug the main board and turn it over",
    "Take out the battery frame and turn the display to the front",
]
WALL = 1.9


def open_art(a):
    return pictures.artwork(a)


def lean():
    from machines import datarover as machine

    return machine.pose()


def way(x, y, z):
    return tuple(lean().to_3x3() @ Vector((x, y, z)))


def spot(x, y, z):
    return tuple(lean() @ Vector((x, y, z)))


def go(step, right, away, up, span=(0, 1)):
    return op.move(step, way(right, -away, -up), span)


def roll(step, at, axis, deg, span=(0, 1)):
    return op.hinge(step, spot(*at), way(*axis), deg, span)


def carry(step, right, away, up, high, a=0.0, b=1.0):
    """Up by `high`, across, and down so that it ends `up` over where it was."""
    t = b - a
    return [go(step, 0, 0, high, (a, a + 0.35 * t)), go(step, right, away, 0, (a + 0.25 * t, a + 0.8 * t)), go(step, 0, 0, up - high, (a + 0.72 * t, b))]


# --- the case, hollow ------------------------------------------------------


def within(pts, d):
    """The outline drawn in by d, without the points that would cross over where its edges are shorter than that."""
    pts = list(pts)
    while True:
        q = inset(pts, d)
        n = len(pts)
        bad = [i for i in range(n) if (pts[(i + 1) % n][0] - pts[i][0]) * (q[(i + 1) % n][0] - q[i][0]) + (pts[(i + 1) % n][1] - pts[i][1]) * (q[(i + 1) % n][1] - q[i][1]) <= 0]
        if not bad:
            return q
        del pts[bad[0]]


def front_hole():
    """What is cut out of the front half; it leaves walls round the hinge pocket and the notches of the cover."""
    pts = within(unit.outline(), WALL)
    ob = geo.loft("c", [geo.xy(pts, z) for z in (-15.6, -3.42)], None)
    b0, b1 = lay.BLOCK
    keep = [block("c", (b0 - 1.7, -9.0, -20), (b1 + 1.7, 5, 0), None)]
    keep += [block("c", (x0 - 1.4 if x0 < 80 else b1 - 3, -6.5, -6.0), (b0 + 3 if x0 < 80 else x1 + 1.4, 5, 0), None) for x0, x1 in lay.BARRELS]
    for k in keep:
        geo.cut(ob, [k])
    return ob


def back_hole():
    rest = lay.right_part()
    pts = within([(47.3, rest[-1][1]), (47.3, rest[0][1]), *rest[1:]], WALL)

    def ring(z, d=0.0):
        return geo.xy(unit.shrink(pts, unit.taper(z) + d), z)

    ob = geo.loft("c", [ring(-29.2, 0.6), ring(-28.4), ring(-14.2)], None)
    a, b = lay.STRUT
    for lo, hi in (((a - 1.6, -106, -32), (b + 1.6, 5, -27.6)), ((a - 1.6, -9.0, -32), (b + 1.6, 5, 0))):
        geo.cut(ob, [block("c", lo, hi, None)])
    return ob


def pod_hole():
    end = [q for q in within(unit.outline(), 1.5) if q[0] < 44]

    def ring(z, d=0.0):
        p = unit.shrink(end, unit.taper(z) + d)
        return geo.xy([*p, (45.4, p[-1][1]), (45.4, p[0][1])], z)

    return geo.loft("c", [ring(-32.2, 0.6), ring(-31.4), ring(-14.2)], None)


def hollow(ob, *holes):
    for h in holes:
        geo.cut(ob, [h()])
    bm, seen = bmesh.new(), set()  # slivers left at the corners
    bm.from_mesh(ob.data)
    for v in list(bm.verts):
        if v in seen:
            continue
        isle, todo = {v}, [v]
        while todo:
            for e in todo.pop().link_edges:
                for w in e.verts:
                    if w not in isle:
                        isle.add(w)
                        todo.append(w)
        seen |= isle
        if max(max(c) - min(c) for c in zip(*(w.co for w in isle), strict=True)) < 4:
            bmesh.ops.delete(bm, geom=list(isle), context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def front_case(m, obs):
    case = next(o for o in obs if stem(o) == "case_front")
    hollow(case, front_hole)
    new = []
    for x, y, q in lay.SCREWS:
        lo = -12.8 if y < -100 else -14.7 if q == lay.FLOOR else -13.6
        top = -6.0 if x in (78.4, 136.5) else -3.2
        new.append(unit.rod("post", "z", lo, top, (x, y), 2.15, m["case"], 18))
        new.append(unit.rod("hole", "z", lo - 0.03, lo + 0.03, (x, y), 0.95, m["void"], 14))
    for x0, y0, x1, y1 in ((48, -106.6, 48.9, -103), (45.0, -40, 45.7, -30), (180.6, -80, 181.6, -30), (90, -108.8, 91, -104), (128, -107.6, 129, -104)):
        new.append(block("rib", (x0, y0, -13.5), (x1, y1, -3.3), m["case"]))
    return [*obs, *new]


def back_case(m, obs, rects):
    case, pod = (next(o for o in obs if stem(o) == n) for n in ("case_back", "case_pod"))
    hollow(case, back_hole)
    hollow(pod, pod_hole)
    new = []
    for x, y, q in lay.SCREWS:  # tunnels for the screws
        top = -21.8 if y < -100 else -15.0
        tube = unit.rod("tunnel", "z", q + 1.4, top, (x, y), 3.1, m["case"], 20)
        geo.cut(tube, [unit.rod("c", "z", q - 2, q + 4.4, (x, y), 2.46, None, 22)], m["void"])
        new.append(tube)
    new.append(block("lining", (146.0, -99.0, -22.8), (182.0, -98.0, -15.0), m["case"]))  # rear wall of the stylus slot
    new.append(block("lining", (146.0, -105.0, -22.9), (182.0, -98.0, -21.8), m["case"]))
    for x in (12, 22, 32):
        new.append(block("rib", (x, -88.0, -32.4), (x + 0.9, -26.0, -31.9), m["case"]))
    for y in (-36, -50, -64, -78):
        new.append(block("rib", (6.5, y, -32.4), (45.6, y + 0.9, -31.9), m["case"]))
    new.append(block("foam", (64.0, -96.0, -29.4), (71.0, -85.0, -22.6), m["foam"], 0.2, 1))
    pts = [(166.0, -52.0, -27.6), (170.5, -49.6, -27.8), *((172.0 + 1.6 * math.cos(t), -46.0 + 1.6 * math.sin(t), -27.8 + 0.06 * i) for i, t in enumerate(-1.6 + math.pi * j / 6 for j in range(26))), (170.5, -42.4, -27.0), (166.0, -40.0, -27.2)]
    new.append(geo.tube("spring", pts, 0.42, m["steel"], 6, 1))
    rect, k = rects["t_abs"]
    new.append(geo.decal("d_abs", 30, 30 / k, (141.0, -56, -29.14), (0, 1, 0), (-1, 0, 0), m["print"], rect))
    return [*obs, *new]


def doors(m, main, small, bus):
    for obs in (main, small):
        for o in obs:
            if stem(o).startswith("door_"):
                hollow(o, pod_hole if min(v.co.z for v in o.data.vertices) < -20 else front_hole)
    for o in bus:
        hollow(o, back_hole, front_hole)
    main.append(block("tongue", (40.0, -23.0, -32.3), (45.2, -20.0, -31.0), m["case"], 0.2, 1))
    for x in (15, 30):
        main.append(block("rib", (x, -23.4, -32.5), (x + 0.8, -3.0, -31.8), m["case"]))
        small.append(block("rib", (x, -107.0, -32.5), (x + 0.8, -90.6, -31.8), m["case"]))
    small.append(block("tongue", (10.0, -90.0, -32.3), (17.0, -86.6, -31.0), m["case"], 0.2, 1))


def screw_of(m, uv, i, head):
    x, y, q = lay.SCREWS[i]
    k = inner.Kit(uv)
    ln = 13.0
    k.at(x, y, q + 4.4).tube([(0.95 if j % 2 else 0.7, j * (ln - 1.0) / 21) for j in range(22)] + [(0.2, ln)], "screwblack", "z", 8)
    return [head, k.make("bits_shank", m["bits"])]


# --- the whole -------------------------------------------------------------


def materials(a):
    png = f"{a}/datarover_inside.png"
    return {n: bpy.data.materials[n] for n in ("case", "void", "plate")} | {
        "bits": pl.material("roverbits", "#ffffff", 0.46, tex=png),
        "print": pl.material("roverprint", "#ffffff", 0.5, tex=png, blend=True),
        "plastic": pl.material("roverblack", "#1c1d21", 0.55),
        "film": pl.material("roverfilm", "#08080a", 0.12),
        "steel": pl.material("roversteel", "#aaa69e", 0.32, 0.8),
        "foam": pl.material("roverfoam", "#80808c", 0.9),
    }


def parted(a, arts):
    """The closed machine's objects by the piece they belong to, back in the lying frame with the stand still unfolded."""
    from machines import datarover as machine

    kit = machine.build(a, arts)
    kit["glass"]["of"] = "screen"
    kit["groups"]["system"].append(kit.pop("glass"))
    c, up, by = op.closed(kit, "system"), lean().inverted(), {}
    for o in c["system"]:
        o.data.transform(machine.pen_pose().inverted() if o["of"] == "stylus" else up)
        by.setdefault(o["of"], []).append(o)
    return by


def open_kit(a, arts):
    by = parted(a, arts)
    m = materials(a)
    m["plasticgloss"] = m["plastic"]
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    front, back = by["front"], by["back"]
    edge, bus = take(front, "panel_edge"), take(front, "bus_door")
    flaps, ejects = take(front, "card_flap"), take(front, "eject", "steel_eject")
    walls = take(front, "tel_door", "tel_strip", "d_handset", "jack", "jack_hole", "switch_light", "switch_seat")
    back += take(front, "reset")
    heads = take(back, "screw")
    flaps.sort(key=lambda o: -max(v.co.z for v in o.data.vertices))
    doors(m, by["main"], by["backup"], bus)
    obs = {
        "panel_front": [*front_case(m, front), *by["option_l"], *by["option_r"]],
        "panel_back": back_case(m, back, rects), "panel_strut": by["strut"], "panel_block": by["block"], "panel_cover": by["cover"], "panel_stylus": by["stylus"],
        "panel_battery": by["main"], "panel_backup": by["backup"], "panel_bus": bus, "battery": inner.pack(m), "battery_backup": inner.cell(m, uv, rects),
        **{f"screw_{i + 1}": screw_of(m, uv, i, h) for i, h in enumerate(heads)},
        "card_1": inner.blank(m, 0, [flaps[0]]), "card_2": inner.blank(m, 1, [flaps[1]]), "cage": [*inner.cage(m, uv, rects), *ejects],
        "film": inner.film(m), "mainboard": inner.board(m, uv, rects), "jacks": [*inner.jacks(m, uv, rects), *walls], "ic_cpu": inner.processor(m, uv, rects), "ic_rom": inner.roms(m, uv, rects), "ic_glacier": inner.glaciers(m, uv, rects),
        "holder": inner.holder(m, uv, rects), "speaker": inner.speaker(m, uv, rects), "control_board": inner.control_board(m, uv, rects),
        "display": [*inner.display(m, uv, rects), *edge], "screen": by["screen"],
    }  # fmt: skip
    from machines import datarover as machine

    for n, g in obs.items():
        swatch(g, arts["swatch"], m["plate"])
        for o in g:
            o.data.transform(machine.pen_pose() if n == "panel_stylus" else lean())

    P, F, B = op.Part, "panel_front", "mainboard"
    X, Y = (1, 0, 0), (0, 1, 0)
    mid = (92.5, -56.0, -17.0)
    at, turned = spot(*mid), 180 - lay.stance()[0]
    pen = machine.pen_pose() @ Vector((57.5, 0, 0))
    left, right, far = -205.0, 190.0, 130.0
    names = ("Screw beside the battery lock", "Rear screw beside the hinge", "Second rear screw", "Front screw", "Corner screw")
    parts = [
        P(F, "Front case", obs[F], [op.move(1, (0, 0, 70), (0.42, 0.62)), op.hinge(1, at, X, turned, (0.55, 0.92)), op.move(1, (-at[0], -at[1], 18.0 - at[2]), (0.6, 0.95)), op.move(1, (0, 0, -70), (0.82, 1))], ao=(1536, 1024),
          note="Holds the two OPTION buttons, the microphone and the speaker's grille. A tap with OPTION held down means something else."),
        P("panel_stylus", "Stylus", obs["panel_stylus"], [op.move(1, (45 - pen[0], -192 - pen[1], 0), (0, 0.3)), op.hinge(1, tuple(pen), (0, 0, 1), -machine.PEN[1], (0, 0.3))], note="It has no electronics. The glass over the display feels its pressure."),
        P("panel_block", "Hinge block", obs["panel_block"], [roll(1, (92.5, *lay.HINGE), X, -lay.BLOCK_TURN, (0.05, 0.35)), go(3, 0, -16, 0, (0.5, 0.6)), *carry(3, left - 14, far + 134, 0, 95, 0.58, 1)], F, ao=(512, 256), note="Hinged at both edges, so that the cover can swing right round behind the machine. Its catch uncovers the reset button."),
        P("panel_cover", "Cover", obs["panel_cover"], [], "panel_block", ao=(512, 512), note="Protects the display in a bag and props the machine up on a desk."),
        P("panel_back", "Back case", obs["panel_back"], [*carry(3, left, 20, -10.5, 120, 0.2, 0.75), roll(3, (92.5, -55, -23), Y, 180, (0.35, 0.65))], F, ao=(1536, 1024), note="The step in it makes room for the battery."),
        P("panel_strut", "Strut", obs["panel_strut"], [roll(1, (92.5, *lay.FOOT), X, -lay.STRUT_TURN, (0.3, 0.45))], "panel_back", ao=(512, 512), note="Folds out of the underside. The tab of the cover stands in one of the three pits at its end."),
        P("panel_battery", "Main battery door", obs["panel_battery"], [go(2, -22, 0, 0, (0, 0.2)), *carry(2, left + 73.5, -122, -9, 55, 0.12, 0.6), roll(2, (21, -13, -21), Y, 180, (0.3, 0.52))], F, ao=(512, 512), note="Wraps round the corner of the case. The slide beside it locks one door or the other, never both open."),
        P("battery", "Lithium-ion battery", obs["battery"], [go(2, 0, -84, 0, (0.3, 0.62)), go(2, -34, -20, -10, (0.6, 0.85))], F, ao=(512, 512), note="A standard 7.2 volt camcorder battery. The box promises eight hours of continuous use."),
        P("panel_backup", "Backup battery door", obs["panel_backup"], [go(2, -22, 0, 0, (0.3, 0.45)), *carry(2, left + 73.5, -157, -9, 50, 0.4, 0.9), roll(2, (21, -101, -24), Y, 180, (0.5, 0.75))], F, ao=(512, 256), note="Can only be opened while the main battery is locked in."),
        P("battery_backup", "CR123A backup cell", obs["battery_backup"], carry(2, -102, -146, -12.8, 55, 0.55, 1), F, note="A lithium photo cell that keeps the memory while the main battery is changed."),
        *(P(f"screw_{i + 1}", names[i], obs[f"screw_{i + 1}"], [*carry(3, left - 30 + 14 * i - (x - 92.5), -66 + y + 56, 1.05 - 1 + q + 4.4, 60, 0.02 * i, 0.26 + 0.02 * i), roll(3, (x, y, q + 4.4), X, 90, (0.12 + 0.02 * i, 0.22 + 0.02 * i))], F, note="One of the five screws that hold the two halves together.") for i, (x, y, q) in enumerate(lay.SCREWS)),
        P("panel_bus", "Magic Bus door", obs["panel_bus"], [go(3, 14, 0, 0, (0.7, 0.8)), *carry(3, 21, -84, -11.4, 30, 0.75, 1)], F, note="Behind it is the Magic Bus port, for a keyboard among other things."),
        P("card_1", "Dummy card", obs["card_1"], [go(4, 84, 0, 0, (0, 0.3)), go(4, 165 - 55.4 - 84, -30, 0, (0.25, 0.45)), go(4, 0, 0, -14.6, (0.35, 0.5))], F, ao=(256, 256), note="Keeps dust out of the first PC Card slot."),
        P("card_2", "Second dummy card", obs["card_2"], [go(4, 84, 0, 0, (0.05, 0.35)), go(4, 235 - 55.4 - 84, -30, 0, (0.3, 0.5)), go(4, 0, 0, -20.4, (0.4, 0.55))], F, ao=(256, 256), note="Keeps dust out of the second slot."),
        P("cage", "PC Card cage", obs["cage"], carry(4, right - 40, 60, -11.2, 60, 0.45, 1), F, ao=(1024, 512), note="Takes two PC Cards. The steel levers push a card out when its button is pressed."),
        P("film", "Black film", obs["film"], carry(5, right - 39.5, far + 5, -14.6, 45), F, note="Keeps metal cards from touching the processor and the memory chips."),
        P(B, "Main board", obs[B], [*carry(6, 0, far, 3.4, 75), roll(6, (112.1, -51, -9.6), X, 180, (0.3, 0.72))], F, ao=(1536, 1024), note="Made by Oki for General Magic. On the far side are the 4 MB of memory and a UCB1100, one small chip for sound, touch and the modem."),
        P("jacks", "Jacks and switches", obs["jacks"], parent=B, ao=(1024, 512), note="Power, headphones, telephone line, backlight switch and reset. The telephone jack hangs on two leads: the modem is software."),
        P("ic_cpu", "Toshiba TMPR3902U processor", obs["ic_cpu"], parent=B, note="A MIPS R3900 core running at 36.9 MHz."),
        P("ic_rom", "System ROM", obs["ic_rom"], parent=B, note="Two Oki chips, 8 MB together. Magic Cap 3.1 runs straight from them."),
        P("ic_glacier", "Glacier chips", obs["ic_glacier"], parent=B, note="Two identical chips of General Magic's own, marked with its rabbit in the hat. No published paper found so far says how they share the work."),
        P("holder", "Battery frame", obs["holder"], carry(7, 12, -127, -9.4, 60, 0, 0.45), F, ao=(1024, 1024), note="Holds both batteries, their contacts and the strip board of the controls."),
        P("control_board", "Control board", obs["control_board"], [*carry(7, 187, 128, -5.0, 50, 0.14, 0.6), roll(7, (21.4, -44.6, -8.5), Y, 180, (0.26, 0.45))], F, note="Behind the contrast wheel, the power switch, the microphone and the left OPTION button."),
        P("speaker", "Speaker", obs["speaker"], carry(7, 6, 172, -2.6, 45, 0.2, 0.68), F, note="Sits behind the grille beside the logo."),
        P("display", "Display and touch glass", obs["display"], [*carry(7, 21, -124, -3.4, 95, 0.45, 1), roll(7, (106.9, -55.3, -5.0), X, 180, (0.6, 0.88))], F, ao=(1024, 1024), note="A backlit LCD of 480 by 320 dots in four greys under a glass that feels the stylus."),
        P("screen", "Picture", obs["screen"], parent="display", note="What the machine shows."),
    ]  # fmt: skip

    def end(node, p, d, spread):
        return op.end(node, spot(*p), way(*d), way(*spread))

    z = inner.BACK
    wires = [
        {"wires": ["#b3181c", "#1b1b1d"], "r": 0.6, "a": op.end("speaker", spot(36.0, -86.0, -11.2), (-0.568, 0.794, -0.218), way(3.2, 0, 0)), "b": op.end(B, spot(81.4, -14.2, z - 5.2), (-0.644, -0.283, -0.71), way(1.6, 0, 0)), "reach": [42, 110]},
        {"wires": ["#1b1b1d"] * 7, "r": 0.5, "a": op.end("control_board", spot(41.4, -72.6, -11.0), (0.57, 0.754, 0.327), way(0, 1.1, 0)), "b": op.end(B, spot(54.8, -55.0, z - 1.8), (-0.834, 0.268, 0.483), way(0, 1.3, 0)), "reach": [17, 59]},
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": (0, 0, 0), "cables": wires, "motions": []}
