"""The Oric Atmos opened: it is turned over, the red half comes off, then the main board (oric_openboard.py) and the keyboard.

SCALED     boards: oric_layout.py. Bosses and posts of the upper half, floor of the red half: video stills of an opened Atmos
           (case/ylakuoren-sisapuoli-FxXm*, case/pohjan-sisapuoli-FxXm*, internals/avattu-emolevy-vLXb*), see oric.sources.md, "Inside".
ESTIMATED  heights of the posts, lengths of the screws, places of the mould marks.

The machine is opened lying on its keys, so the black upper half is the top part here and everything else hangs from it. Moves
of the children are given in the desk's directions with the machine turned over (`w`); `turn_over` brings them there.
"""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines import oric_case as case
from machines import oric_inart as inart
from machines import oric_layout as lay
from machines import oric_openboard as boards

STEPS = ["Turn the computer upside down", "Peel off the label and remove the screws", "Lift off the red bottom", "Unscrew the main board",
         "Lift the main board off the keyboard plug", "Lift the chips and modules off the board", "Unscrew the keyboard and lift it out", "Turn the keyboard over", "Pull off the keycaps"]  # fmt: skip
MODULATOR = {"modulator", "flange", "sleeve", "insul", "bore"}
CONNECTORS = {"din", "core", "way", "slot", "contact", "joint", "header", "pin", "jack"}
LIES = 20.5  # height of the seam over the desk once the machine lies on its keys


def open_art(a):
    return inart.artwork(a)


def materials(a):
    mats = geo.bpy.data.materials
    return {
        "board": pl.material("mainboard", "#ffffff", 0.4, tex=f"{a}/oric_board.png"),
        "keyboard": pl.material("keyboard", "#ffffff", 0.4, tex=f"{a}/oric_keyboard.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/oric_inside.png"),
        "metal": pl.material("metal", "#ffffff", 0.36, 0.35, tex=f"{a}/oric_inside.png"),
        "glue": pl.material("glue", "#0a0a0b", 0.14),
        "case": mats["case"],
        "red": mats["red"],
    }


def kind(o):
    return o.name.split(".")[0]


# --- the two halves of the case -------------------------------------------------------------


def post(m, x, y, z0, z1, r, bore=1.5, flare=0.5, mat="case", deep=5.0):
    """Hollow post from the shell at z1 down to its end at z0."""

    def c(q, z):
        return geo.xy(
            [(x + q * math.cos(math.tau * i / 18), y + q * math.sin(math.tau * i / 18)) for i in range(18)], z
        )

    e = 1 if z1 > z0 else -1
    return geo.loft(
        "post", [c(r + flare, z1), c(r, z0 + e * 0.4), c(r - 0.3, z0), c(bore, z0), c(bore, z0 + e * deep)], m[mat]
    )


def upper_inside(m):
    """Posts for the six case screws, three tall ones for the main board, five bosses for the keyboard."""
    out = [post(m, x, y, -5.0, case.LEDGE - case.WALL + 0.4, 3.2) for x, y in case.SCREWS]
    o, _, _, n = (geo.Vector(q) for q in lay.frame())
    for px, py in lay.SCREWS:
        x, y = -lay.X(px), lay.frame()[0][1] + lay.Y(py)
        solder = o.z + (y - o.y) * -math.tan(math.radians(lay.LEAN)) - n.z * lay.THICK * 1.0
        out.append(post(m, x, y, solder + 0.05, case.TOP - case.WALL + 0.4, 2.6 if abs(x) < 20 else 3.0, 1.4, 0.35))
    for px, py in lay.KEY_BOLTS:
        out.append(post(m, lay.KX(px), lay.KY(py), lay.KZ[1] + 0.05, case.TOP - case.WALL + 0.4, 3.3, 1.4))
    z = case.TOP - case.WALL
    for x, y in ((-110, 152), (-62, 140), (48, 152), (118, 140)):  # marks of the ejector pins
        out.append(
            geo.loft(
                "mark",
                [
                    geo.xy(
                        [(x + r * math.cos(math.tau * i / 20), y + r * math.sin(math.tau * i / 20)) for i in range(20)],
                        z + q,
                    )
                    for r, q in ((4.2, 0.1), (4.0, -0.25), (3.4, -0.15))
                ],
                m["case"],
            )
        )
    return out


def lower_inside(m, uv):
    """Collars round the screw holes and the mark where the plastic was let in."""
    z = case.RED + case.WALL
    out = [post(m, x, y, z + 0.25, z - 0.4, 4.6, 2.2, 0.3, "red", 0.2) for x, y in case.SCREWS]
    k = bits.Kit(uv)  # dark ends of the holes
    for x, y in case.SCREWS:
        k.at(x, y, z + 0.07).tube([(1.8, 0), (1.8, 0.02)], "black", "z", 14)
    out.append(k.make("bits_holes", m["bits"]))

    def c(r, h):
        return geo.xy(
            [(0.8 + r * math.cos(math.tau * i / 20), 52 + r * math.sin(math.tau * i / 20)) for i in range(20)],
            lambda x, y: case.belly(y) + case.WALL + h,
        )

    out.append(geo.loft("gate", [c(5.4, -0.2), c(5.0, 0.8), c(3.0, 1.3), c(0.6, 1.4)], m["red"]))
    return out


def case_screws(m, uv, given):
    """Shanks for the heads of the closed model, and the sixth screw that hides under the label."""
    k = bits.Kit(uv)
    for x, y in case.SCREWS:
        k.at(x, y, case.RED + 2.2).tube([(1.6, 0), (1.6, 6.5), (0.4, 8.5)], "steel", "z", 8)
    x, y = case.SCREWS[2]
    s = case.screw(
        {"screw": geo.bpy.data.materials["screw"], "void": geo.bpy.data.materials["void"]}, x, y, case.RED + 0.5
    )
    return [*given, *s, k.make("bits_screws", m["bits"])]


# --- the kit --------------------------------------------------------------------------------


def turned_axis():
    """Half a turn about this line lays the tilted machine flat on its keys, its rear still away from the viewer."""
    t = math.radians(case.TILT) / 2
    return (0.0, math.cos(t), math.sin(t))


def thin_faces(obs, stand):
    """The closed model has deep blocks behind the round sockets; in the real ones only the front plate is that wide."""
    back = stand.inverted()
    for o in obs:
        if kind(o) == "din":
            for v in o.data.vertices:
                p = back @ v.co
                if p.y < 154.2:
                    v.co = stand @ geo.Vector((p.x, 154.2, p.z))


def flat_floor(obs, stand):
    """Plain shading for the floor inside the red half: smooth normals smear where the round loudspeaker recess runs out into it."""
    turn = stand.to_3x3().inverted()
    back = stand.inverted()
    for o in obs:
        if kind(o) == "lower":
            for f in o.data.polygons:
                p, n = back @ f.center, turn @ f.normal
                if n.z > 0.9 and abs(p.x) < case.BX and p.z > case.belly(p.y) + 1 and p.z < case.RED:
                    f.use_smooth = False


def open_kit(a, arts):
    from machines import oric

    c = op.closed(oric.build(a, arts), "system", "keys")
    m = materials(a)
    uv, rects = arts["in_uv"], arts["in"]
    stand = case.matrix(oric.AT_PC)
    turn3 = stand.to_3x3()

    def w(x, y, z):
        """Desk direction, machine turned over -> the frame its parts move in."""
        return tuple(turn3 @ geo.Vector((-x, y, -z)))

    def at(x, y, z):
        return tuple(stand @ geo.Vector((x, y, z)))

    def seat(obs):
        for o in obs:
            o.data.transform(stand)
        return obs

    sort = {}
    for o in c["system"]:
        n = kind(o)
        g = (
            "modulator"
            if n in MODULATOR
            else "board"
            if n in CONNECTORS
            else "screws"
            if n in ("screw", "cross")
            else "label"
            if n == "p_warranty"
            else "bottom"
        )
        sort.setdefault(g, []).append(o)
    if len(sort["modulator"]) < 5:
        raise RuntimeError("the closed model has changed: parts of the aerial socket are missing")
    caps = [o for o in c["panel_keys"] if kind(o) == "caps"]
    for o in c["panel_keys"]:
        if o not in caps:  # the real keyboard takes the place of the stand-in under the caps
            geo.bpy.data.objects.remove(o)
    thin_faces(sort["board"], stand)
    flat_floor(sort["bottom"], stand)
    parts = boards.main_board(m, uv, rects)
    screw_mesh = case_screws(m, uv, [])
    seat(screw_mesh)
    groups = {n: seat(obs) for n, obs in parts.items()}

    P, up, turn = op.Part, op.move, op.hinge
    axis, mid = turned_axis(), at(0, case.D / 2, 0)
    drop = LIES - mid[2]
    red = at(0, case.D / 2, -20)
    kb = at(0, 83, 2)
    lift = lambda h, step=6, span=(0, 1): [up(step, w(0, 0, h), span)]  # noqa: E731
    ps = [
        P("panel_top", "Upper case", [*c["panel_top"], *seat(upper_inside(m))],
          [up(1, (0, 0, 150), (0, 0.4)), turn(1, mid, axis, 180, (0.15, 0.85)), up(1, (0, 0, drop - 150), (0.62, 1))],
          ao=(2048, 2048), mates=("mainboard", "keyboard"), note="Everything hangs from this half: the keyboard on five bosses, the main board on three tall posts."),
        P("panel_bottom", "Red bottom", [*sort["bottom"], *seat(lower_inside(m, uv))],
          [up(3, w(0, 0, 8), (0, 0.08)), up(3, w(0, 4, 0), (0.08, 0.14)), up(3, w(0, 0, 28), (0.14, 0.32)), up(3, w(0, 232, 0), (0.3, 0.65)), turn(3, red, (-1, 0, 0), -100, (0.6, 1)), up(3, w(0, -84, 8), (0.6, 1))],
          "panel_top", ao=(1024, 1024), mates=(), note="The loudspeaker faces the slots; the square hole leads to the reset button."),
        P("panel_label", "Warranty label", sort["label"], [up(2, w(0, 0, 40), (0, 0.25)), up(2, w(-72, -40, 0), (0.15, 0.6)), up(2, w(0, 0, -67.6), (0.5, 0.85))], "panel_top", note="Hides the front middle screw, so opening the case always leaves a trace."),
        P("screws_case", "Case screws", [*sort["screws"], *screw_mesh], [up(2, w(0, 0, 110), (0.35, 1)), up(3, w(0, 0, -100), (0.75, 1))], "panel_top", note="Six Pozidriv screws."),
        P("mainboard", "Main board", [*sort["board"], *groups["fixed"]],
          [up(5, w(0, 0, 118), (0, 0.45)), up(5, w(130, -176, 0), (0.35, 0.8)), up(5, w(0, 0, -128), (0.7, 1))],
          "panel_top", ao=(2048, 1024), mates=("speaker", "modulator", "regulator"), note="Still printed ORIC-1, issue 4: the Atmos kept the board of its forerunner. One ROM place is empty."),
        P("screws_board", "Main board screws", groups["screws_board"], [up(4, w(0, 0, 30)), up(6, w(0, 0, 10))], "mainboard", note="Only the rear edge is screwed down; the front rests on foam."),
        P("ic_ula", "ULA HCS 10017", groups["ic_ula"], lift(26), "mainboard", note="Tangerine's own chip: makes the picture and the timing of the whole computer. It sits in a socket."),
        P("ic_rom", "16 KB ROM", groups["ic_rom"], lift(26), "mainboard", note="Extended BASIC 1.1 and the system, in a socket."),
        P("ic_cpu", "6502A processor", groups["ic_cpu"], lift(26), "mainboard", note="Made by Synertek, runs at 1 MHz. Soldered to the board; shown apart here."),
        P("ic_via", "6522A interface chip", groups["ic_via"], lift(26), "mainboard", note="Serves the keyboard, the printer port and the tape, and passes data to the sound chip."),
        P("ic_sound", "AY-3-8912 sound chip", groups["ic_sound"], lift(26), "mainboard", note="Three voices and noise; its spare port selects the keyboard columns."),
        P("ram", "64 KB RAM", groups["ram"], lift(20), "mainboard", note="Eight 4164 chips; 48 KB is free for use, the ROM lies over the rest. Soldered; shown apart here."),
        P("ic_logic", "Support logic", groups["ic_logic"], lift(14), "mainboard", note="Gates, buffers, the colour PROM and the relay that starts the tape recorder."),
        P("speaker", "Loudspeaker", groups["speaker"], lift(44), "mainboard", ao=(512, 512), mates=(), note="Its magnet fills a square hole in the board."),
        P("modulator", "TV modulator", [*sort["modulator"], *groups["modulator"]], lift(32), "mainboard", note="Made by Astec: puts the picture on a television channel."),
        P("regulator", "Voltage regulator", groups["regulator"], lift(34), "mainboard", note="Brings the 9 volts of the mains adaptor down to 5; the black fins shed the heat."),
        P("keyboard", "Keyboard", seat(boards.keyboard(m, uv, rects)),
          [up(7, w(0, 0, 118), (0.22, 0.52)), up(7, w(286, 6, 26), (0.48, 0.84)), turn(8, kb, tuple(turn3 @ geo.Vector((0, 1, 0))), 180, (0.1, 0.8)), up(8, w(0, 0, -138), (0.65, 1))],
          "panel_top", ao=(1024, 1024), mates=(), note="Real key switches on a board of their own; the grey ribbon plugs onto long pins of the main board."),
        P("screws_keyboard", "Keyboard screws", seat(boards.keyboard_bolts(m, uv, rects)), [up(7, w(0, 0, 170), (0, 0.25)), up(7, w(0, 0, -146), (0.82, 1))], "panel_top", note="Five screws hold the keyboard to the upper case."),
        P("keycaps", "Keycaps", [*caps, *seat(boards.cap_stems(m, uv, rects))], [up(9, tuple(turn3 @ geo.Vector((0, 66, 62))))], "keyboard", ao=(2048, 1024), mates=("panel_top", "keyboard"), planar=("key",),
          note="Each is pushed onto the plunger of its switch."),
    ]  # fmt: skip
    return {"parts": ps, "steps": STEPS, "replaces": ["system", "keys"], "cables": [], "at": (0, 0, 0), "motions": []}
