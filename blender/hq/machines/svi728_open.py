"""The Spectravideo SVI-728 opened: the upper half turns over towards the user with the keyboard in it, the shield and the heat sink
come off, the two boards leave the lower half together, the keyboard comes apart into its layers.
Case, keys and connector faces are the closed machine's own objects (`openable.closed`). Boards: svi728_board.py; places:
svi728_layout.py; pictures: svi728_inart.py; sources: svi728.sources.md, "Inside".
ESTIMATE: posts and lengths of the screws, thickness of the layers of the keyboard, height of the shield."""

import math

import geo
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import place
from machines import svi728_board as pcb
from machines import svi728_case as case
from machines import svi728_inart as pictures
from machines import svi728_layout as lay

try:
    import bpy
except ImportError:
    bpy = None

REAR = ((186.0, 202.0), (-75.9, 202.0), (-184.4, 202.0))  # posts of the three deep screws
JOINT = 38.0  # there the posts of the two halves meet
KB_LOW, KB_BOARD = -8.0, -9.6  # upper and lower side of the keyboard's board under the plane the keys stand on


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def centre(o):
    v = [q.co for q in o.data.vertices]
    return [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]


def pick(obs, want):
    """Remove the objects for which want(name, x, y, z of the middle) holds from the list and return them."""
    out = [o for o in obs if want(stem(o), *centre(o))]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "void", "plate")}
    sheet = {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.42, 0, "svi728_board"), ("under", 0.36, 0, "svi728_under"), ("boards", 0.48, 0, "svi728_boards"), ("bits", 0.46, 0, "svi728_inside"), ("tinbits", 0.4, 0.6, "svi728_inside"))}  # fmt: skip
    return keep | sheet


def dye(ob, mat, spot):
    """One flat colour of the atlas on the whole object."""
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for q in pl.layer(ob.data, "art").data:
        q.uv = spot
    ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
    return ob


# --- the two halves of the case ------------------------------------------------------------------


def post(m, x, y, z0, z1, r, bore, down=False):
    """Round post with a hole in its free end."""
    e = z0 if down else z1
    ob = geo.cylinder("post", r, z0, z1, "z", m["case"], (x, y), 16)
    geo.cut(
        ob,
        [geo.cylinder("t", bore, e - (0.1 if down else 5), e + (5 if down else 0.1), "z", None, (x, y), 12)],
        m["void"],
    )
    return ob


def lower(m, obs, plain):
    """Posts for the boards, the plate and the upper half; ribs along the front."""
    for o in pick(obs, lambda n, x, y, z: n == "boss" and y > 190):
        bpy.data.objects.remove(o)
    shell = next(o for o in obs if stem(o) == "lower")
    # room for the right latch of the expansion port when the board is pushed to the right: ESTIMATE
    geo.cut(shell, [geo.box("t", (6.2, 9, 7.0), (35.9, 208.6, 10.2), None, 0)], m["case"])
    new = []
    for x, y in REAR:
        ob = geo.cylinder("post", 4.7, 1.6, JOINT, "z", m["case"], (x, y), 18)
        geo.cut(ob, [geo.cylinder("t", 3.35, 0, 11.0, "z", None, (x, y), 14)], m["void"])
        geo.cut(ob, [geo.cylinder("t", 1.7, 10.0, JOINT + 1, "z", None, (x, y), 12)], m["void"])
        new.append(ob)
    top = lay.Z0 - 0.05
    for x, y in [
        *[(lay.X(a), lay.Y(b)) for a, b in [*lay.SCREWS, *lay.STANDOFFS]],
        *[(lay.RX(a), lay.RY(b)) for a, b in lay.R_SCREWS],
    ]:
        new.append(post(m, x, y, 2.3, top, 3.3, 1.5))
    for x, y in lay.SINK["screws"]:
        new.append(post(m, x, y, 2.3, lay.SINK["z"] - 0.05, 3.4, 1.5))
    for x in (-118, -52, 60, 128):
        new.append(geo.box("rib", (1.6, 60, 1.8), (x, 66, 2.3), m["case"], 0))
    plain(new)
    return [*obs, *new]


def upper(m, obs, plain):
    """Inside of the upper half: posts, ribs across the slots, the box behind the cartridge door."""
    new, c = [], m["case"]
    roof = case.H - case.WALL + 0.2
    for x, y in REAR:
        new.append(post(m, x, y, JOINT + 0.1, roof, 4.4, 1.6, True))
        new.append(geo.box("rib", (1.4, 7.0, 22), (x, 207.8, roof - 22), c, 0))
    for x, y in case.SCREWS:
        new.append(post(m, x, y, 19.15, case.deck(y) - 2.3, 3.1, 1.6, True))
    for x in (84.0, 118.0):  # ribs across the slots
        new.append(geo.box("rib", (2.4, 41, 3.0), (x, 171.8, roof - 6.6), c, 0))
    for x in (48.4, 153.0):
        new.append(geo.box("rib", (1.6, 45, 2.6), (x, 171.8, roof - 2.4), c, 0))
    new.append(geo.box("rib", (106, 1.4, 2.6), (100.7, 194.6, roof - 2.4), c, 0))
    # rim round the cartridge door; its spring
    x0, x1, y0, y1 = -73.4, 48.0, 165.0, 198.6
    for x in (x0, x1):
        new.append(geo.box("rib", (1.4, y1 - y0, 5.0), (x, (y0 + y1) / 2, roof - 5.0), c, 0))
    new.append(geo.box("rib", (x1 - x0, 1.4, 5.0), ((x0 + x1) / 2, y1, roof - 5.0), c, 0))
    for x in (-68.0, 42.4):
        new.append(geo.box("rib", (3.0, 5.0, 5.4), (x, 167.6, roof - 5.4), c, 0))
    for x, d in [*lay.LID_SCREWS, *lay.LID_FRONT]:  # posts of the keyboard, square to its slope
        y = place_y(d)
        new.append(
            slope(
                post(
                    m,
                    x,
                    d,
                    -0.75,
                    (case.deck(y) - 2.2 - plane(y)) * 0.99,
                    2.4 if abs(x) > 180 or d < 0 else 2.7,
                    1.2,
                    True,
                )
            )
        )
    plain(new)
    return [*obs, *new]


def place_y(d):
    return case.KEY_AT[0] + d * math.cos(math.radians(case.TILT))


def plane(y):
    """Height of the plane the keys stand on."""
    return case.KEY_AT[1] + (y - case.KEY_AT[0]) * math.tan(math.radians(case.TILT))


def slope(ob):
    """From the flat frame of the keyboard into the machine."""
    geo.move(ob, (0, *case.KEY_AT), (case.TILT, 0, 0))
    return ob


def case_screws(uv, m, heads):
    k = Kit(uv)
    for x, y in case.SCREWS:
        k.at(x, y, 17.0).tube([(1.5 if i % 2 else 1.2, i * 1.0) for i in range(14)] + [(0.3, 14.2)], "steel", "z", 6)
    for x, y in REAR:
        k.at(x, y, 11.0, 0, 180).tube([(3.0, 0), (3.0, 1.4), (2.0, 2.2)], "steel", "z", 14)
        for w, d in ((3.4, 0.8), (0.8, 3.4)):
            k.box(w, d, 0.03, "void", z=2.2)
        k.at(x, y, 11.0).tube([(1.5 if i % 2 else 1.2, i * 1.8) for i in range(20)] + [(0.3, 36.0)], "steel", "z", 6)
    return [*heads, k.make("bits_casescrews", m["tinbits"])]


# --- sheet metal ---------------------------------------------------------------------------------


def sheet(name, pts, tools, m, uv, height, col="tinplate", thick=0.7):
    """Flat sheet with openings, bent to height(y)."""
    ob = geo.prism(name, pts, "z", 0, thick, m["tinbits"])
    for t in tools:
        if t:
            geo.cut(ob, t, m["tinbits"])
    dye(ob, m["tinbits"], uv[col])
    for v in ob.data.vertices:
        v.co.z += height(v.co.y)
    for f in ob.data.polygons:
        f.use_smooth = False
    return ob


def vents(field):
    x0, x1, step, rows, r = field
    out = []
    for y, off in rows:
        for i in range(int((x1 - x0 - off) / step) + 1):
            out.append(geo.cylinder("t", r, -2, 3, "z", None, (x0 + off + i * step, y), 7))
    return out


def shield(m, uv):
    cuts = [
        geo.box("t", (x1 - x0, y1 - y0, 6), ((x0 + x1) / 2, (y0 + y1) / 2, -2), None, 0)
        for x0, x1, y0, y1 in lay.SHIELD_CUTS
    ]
    round_ = [geo.cylinder("t", r, -2, 3, "z", None, (x, y), 16) for x, y, r in lay.SHIELD_HOLES]
    fix = [geo.cylinder("t", 1.8, -2, 3, "z", None, q, 10) for q in studs()]
    ob = sheet(
        "bits_shield", lay.SHIELD_OUT, [[c] for c in cuts] + [round_, fix, vents(lay.SHIELD_VENTS)], m, uv, lay.shield_z
    )
    k = Kit(uv)
    for x0, x1, y, s in ((-168.0, 160.0, 205.4, 1), (12.0, 172.0, 66.2, -1)):  # folded edges
        k.at((x0 + x1) / 2, y, lay.shield_z(y) - 3.0).box(x1 - x0, 0.6, 3.2, "tinplate", floor=True)
    return [ob, k.make("bits_shieldedge", m["tinbits"])]


def studs():
    x, y = lay.R_SCREWS[3]
    return [*[(lay.X(a), lay.Y(b)) for a, b in lay.STANDOFFS], (lay.RX(x), lay.RY(y))]


def front_shield(m, uv):
    z = lay.FRONT_Z
    ob = sheet("bits_frontshield", lay.FRONT_OUT, [vents(lay.FRONT_VENTS)], m, uv, lambda y: z)
    k = Kit(uv)
    top = lay.shield_z(86.0) - 0.2
    k.at(-64.0, 83.2, z).box(70.0, 0.7, top - z, "tinplate", floor=True)  # step up to the higher shield
    for x, w in ((-172.6, 4.0), (-98.0, 4.0)):  # foam round the gap for the flat lead
        k.at(x, 71.0, z + 0.7).box(w, 17.0, 3.4, "foam", taper=0.5)
    k.at(-135.2, 60.4, z + 0.7).box(70.0, 3.2, 3.4, "foam", taper=0.5)
    return [ob, k.make("bits_foam", m["bits"])]


def heatsink(m, uv):
    s = lay.SINK
    (x0, x1), (y0, y1), z = s["x"], s["y"], s["z"]
    tools = [geo.cylinder("t", 1.8, -2, 3, "z", None, q, 10) for q in s["screws"]]
    tools += [geo.cylinder("t", 1.8, -2, 3, "z", None, (lay.RX(x), 52.6), 10) for x in lay.REGULATORS]
    for x in (s["screws"][0][0], s["screws"][1][0]):  # larger holes beside the screws
        tools += [geo.cylinder("t", 2.6, -2, 3, "z", None, (x, y), 14) for y in (52.6, 29.4)]
    ob = sheet("bits_sink", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [tools], m, uv, lambda y: z, "alu", 0.9)
    k = Kit(uv)

    def louvre(cx, cy, w, d):
        k.at(cx, cy, z + 0.88).box(w, d, 1.5, "alu", taper=1.3)

    for a, b in (s["left"], s["right"]):
        for y in s["rows"]:
            louvre((a + b) / 2, y, b - a, 5.0)
    xs, a, b = s["up"]
    for x in xs:
        louvre(x, (a + b) / 2, 5.0, b - a)
    k.at((x0 + x1) / 2, y0 + 0.4, z - 4.0).box(x1 - x0 - 4, 0.8, 4.4, "alu", floor=True)  # folded front edge
    k.at((x0 + x1) / 2, y1 - 0.4, z + 0.8).box(x1 - x0 - 30, 0.8, 1.6, "alu", floor=True)
    return [ob, k.make("bits_louvres", m["tinbits"])]


# --- keyboard ------------------------------------------------------------------------------------


def template(m, uv):
    """Black plate that guides the key shafts, with the rim it is screwed down by."""
    w, y0, y1 = lay.KB_TUB
    ob = geo.prism("bits_template", geo.rrect(w, y1 - y0, 4.0, 3, 0, (y0 + y1) / 2), "z", KB_LOW - 0.4, -0.9, m["bits"])
    bw, b0, b1 = lay.KB_PCB
    geo.cut(
        ob,
        [
            geo.prism(
                "t",
                geo.rrect(bw + 1.0, b1 + 11.0 - b0, 2.0, 2, 0, (b0 - 10.0 + b1 + 1.0) / 2),
                "z",
                KB_LOW - 3,
                -3.2,
                None,
            ),
        ],
        m["bits"],
    )
    posts = [geo.box("t", (9.4, 12.0, 12), (x, -19.6, -8), None, 0) for x, _ in case.SCREWS]
    geo.cut(ob, posts, m["bits"])  # room for the posts of the front screws
    dye(ob, m["bits"], uv["template"])
    k = Kit(uv)
    for x, y in lay.key_spots():  # lower ends of the key shafts
        k.at(x, y, -3.2, 0, 180).tube([(4.6, 0), (4.4, 0.9)], "stem", "z", 8)
        k.at(x, y, -1.0).box(8.4, 8.4, 2.6, "stem", taper=0.5)
    return [ob, k.make("bits_shafts", m["bits"])]


def rubber(m, uv):
    """Rubber sheet with a dome under every key."""
    bw, b0, b1 = lay.KB_PCB
    k = Kit(uv)
    u0, u1, v0, v1 = lay.LAMP_CUT
    w, c0, c1 = bw / 2 - 1.5, b0 + 1.5, b1 - 1.5
    for x0, x1, y0, y1 in ((-w, w, v1, c1), (-w, w, c0, v0), (-w, u0, v0, v1), (u1, w, v0, v1)):
        k.at((x0 + x1) / 2, (y0 + y1) / 2, KB_LOW + 0.05).box(x1 - x0, y1 - y0, 1.1, "rubber", floor=True)
    for x, y in lay.key_spots():
        k.at(x, y, KB_LOW + 1.1).tube([(5.2, 0), (4.2, 1.1), (2.6, 1.8), (1.5, 1.0)], "rubber", "z", 9)
        k.at(x, y, KB_LOW + 0.03, 0, 180)
        n = k._add([(2.5 * math.cos(a), 2.5 * math.sin(a), 0) for a in (math.tau * i / 8 for i in range(8))])
        k.poly([n + i for i in range(8)], "carbon")
    return k.make("bits_rubber", m["bits"])


def key_board(m, uv, area):
    bw, b0, b1 = lay.KB_PCB

    def at(x, y, side):
        u0, v0, u1, v1 = area[("kb_top", "kb_under")[side]]
        return u0 + (u1 - u0) * min(max(x / bw + 0.5, 0.002), 0.998), v0 + (v1 - v0) * min(
            max((y - b0) / (b1 - b0), 0.004), 0.996
        )

    ob = pcb.slab(
        "bits_keyboard",
        geo.rrect(bw, b1 - b0, 2.0, 2, 0, (b0 + b1) / 2),
        KB_BOARD,
        KB_LOW,
        [],
        at,
        m,
        "boards",
        "boards",
        uv["phenol"],
    )
    k = Kit(uv)
    for x, d in lay.KB_SCREWS:
        k.at(x, d, KB_BOARD, 0, 180).tube([(1.9, 0), (1.8, 0.6), (1.1, 1.2)], "steel", "z", 10)
        for w, e in ((2.0, 0.5), (0.5, 2.0)):
            k.box(w, e, 0.02, "void", z=1.2)
    for x, d in lay.LAMPS:
        k.at(x, d, KB_LOW).tube([(1.5, 0), (1.5, 2.6), (0.9, 3.6)], "lacquer", "z", 8)
        for s in (-1, 1):
            k.at(x + s * 1.27, d, KB_BOARD, 0, 180).tube([(0.7, 0), (0.3, 0.8)], "steel", "z", 6)
    n, (x0, y) = lay.FLAT[3], lay.KB_LEAD  # ends of the flat lead
    for i in range(n):
        x = x0 + (i / (n - 1) - 0.5) * 53.0
        k.at(x, y, KB_BOARD).wire([(0, 0, 0.2), (0, 0, -0.8), (0, -2.6, -1.2)], 0.4, "clear")
    k.at(x0, y - 1.4, KB_BOARD, 0, 180).box(56.0, 4.4, 1.6, "hotglue", taper=0.9)
    return [ob, k.make("bits_kbscrews", m["bits"])]


def keyboard_screws(m, uv):
    k = Kit(uv)
    for x, d in [*lay.LID_SCREWS, *lay.LID_FRONT]:
        z = -3.2 if d < 0 else KB_LOW - 0.4
        k.at(x, d, z - 0.05, 0, 180).tube([(2.4, 0), (2.4, 0.6), (1.7, 1.5), (0.7, 1.8)], "steel", "z", 12)
        for w, e in ((2.8, 0.6), (0.6, 2.8)):
            k.box(w, e, 0.02, "void", z=1.8)
        ln = 2.6 - z
        k.at(x, d, z).tube([(1.1 if i % 2 else 0.9, i * ln / 5) for i in range(5)] + [(0.3, ln)], "steel", "z", 6)
    return k.make("bits_kbfix", m["tinbits"])


# --- the whole ------------------------------------------------------------------------------------


def closed_parts(a, arts):
    from machines import svi728 as machine

    return op.closed(machine.build(a, arts), "system", "keys"), machine.AT_PC


def open_kit(a, arts):
    c, home = closed_parts(a, arts)
    away = tuple(-q for q in home)
    m = materials(a)
    uv, rects, area = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"], arts["in_sheet"]
    flat = {n: q for n, q in arts["swatch"].items() if n not in ("steel", "nickel")}

    def plain(obs):
        swatch(obs, flat, m["plate"])

    base, top, keys = (place(c[n], away) for n in ("system", "panel_top", "panel_keys"))
    heads = pick(base, lambda n, x, y, z: n in ("screw", "cross") and y < 30)
    mine = {"lower", "tongue", "boss"}
    bails = pick(base, lambda n, x, y, z: n == "bail")
    rear = pick(base, lambda n, x, y, z: y > 198 and z > 1 and n not in mine and not n.startswith("d_"))
    aerial = pick(rear, lambda n, x, y, z: 77 < x < 100)
    phono = pick(rear, lambda n, x, y, z: 55 < x < 77)
    joy = pick(base, lambda n, x, y, z: x < -184 and n in ("de9", "pin"))
    power = pick(base, lambda n, x, y, z: x > 180 and n in ("inlet", "pin", "lever", "dot"))
    for o in pick(keys, lambda n, x, y, z: n == "frame"):
        bpy.data.objects.remove(o)

    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    kb = {
        "keyboard": template(m, uv),
        "keyboard_rubber": [rubber(m, uv)],
        "keyboard_board": key_board(m, uv, area),
        "screws_keyboard": [keyboard_screws(m, uv)],
    }
    for g in kb.values():
        for o in g:
            slope(o)
    kb["keyboard"] += keys
    fixings = [(lay.X(a), lay.Y(b)) for a, b in lay.SCREWS] + [(lay.RX(a), lay.RY(b)) for a, b in lay.R_SCREWS[:3]]
    plates = [(x, y) for x, y in lay.SINK["screws"]] + [(lay.RX(x), 52.6) for x in lay.REGULATORS]
    z = lay.SINK["z"] + 0.95
    sinks = [
        pcb.screws(plates[:2], uv, m, z, 7.0, "bits_sinkscrews"),
        pcb.screws(plates[2:], uv, m, z + 1.1, 5.0, "bits_regscrews"),
    ]
    guards = []
    for i, (x, y) in enumerate(studs()):
        guards.append(pcb.screws([(x, y)], uv, m, lay.shield_z(y) + 0.95, 6.0, f"bits_shieldscrew{i}"))
    obs = {
        "base": lower(m, base, plain), "screws_case": case_screws(uv, m, heads), "panel_top": upper(m, top, plain), **kb,
        "shield": shield(m, uv), "shield_front": front_shield(m, uv), "screws_shield": guards, "heatsink": heatsink(m, uv), "screws_heatsink": sinks,
        "mainboard": [pcb.main_slab(m, uv), pcb.main_parts(m, uv, rects), *logic, *joy, *rear], "screws_board": [pcb.screws(fixings, uv, m, lay.ZB + 0.05, 7.0, "bits_boardscrews")],
        "power_board": [pcb.rf_slab(m, uv, area), pcb.rf_parts(m, uv, rects), *pcb.phonos(m, uv, phono), *pcb.modulator(m, uv, rects, aerial), *power],
        "regulators": [pcb.regulators(m, uv, rects)], "cartridge_slot": pcb.slot_housing(m, plain),
        "clamp_left": [o for o in bails if centre(o)[0] < -112.7], "clamp_right": [o for o in bails if centre(o)[0] > -112.7], **ic,
    }  # fmt: skip
    for g in obs.values():
        place(g, home)
    return kit(obs, home)


def kit(obs, home):
    P, go = op.Part, op.move
    hx, hy, hz = home
    side, up3 = (1, 0, 0), (0, 0, 1)

    def at(x, y, z):
        return hx + x, hy + y, hz + z

    front = at(0, -7, 36)
    tip = [go(2, (0, 0, 60), (0, 0.32)), op.hinge(2, front, side, 180, (0.26, 1)), go(2, (0, -34, -44), (0.72, 1))]
    apart = [
        go(6, (0, 0, 95), (0.22, 0.45)),
        go(6, (-230, 0, 0), (0.36, 0.7)),
        op.hinge(6, front, side, -180, (0.5, 1)),
        go(6, (0, -205, -20), (0.5, 1)),
    ]
    printer = -112.7
    M, B, K = "mainboard", "power_board", "keyboard"
    swing = at(0, 207, 16)

    def rise(z, a=0.0, b=1.0):
        return [go(8, (0, 0, z), (a, b))]

    parts = [
        P("base", "Lower half", obs["base"], ao=(768, 768), note="The connectors belong to the boards; the case only has openings for them."),
        P("screws_case", "Case screws", obs["screws_case"], [go(1, (0, 0, -46), (0.4, 1))], note="Three along the front, three in deep holes at the rear."),
        P("panel_top", "Upper half", obs["panel_top"], [*tip, go(6, (216, 0, 0), (0.3, 0.75))], ao=(2048, 1024), note="The slots over the power supply let the heat out. The lid in the hump is for game cartridges."),
        P(K, "Keys and their guide plate", obs[K], [*tip, *apart], ao=(1536, 768), planar=("key",), note="A cap on a shaft for every key; the shafts slide in the black plate."),
        P("screws_keyboard", "Keyboard screws", obs["screws_keyboard"], [go(6, (0, 0, -26), (0, 0.2))], "keyboard_board", note="Ten self-tapping screws hold the keyboard in the upper half."),
        P("keyboard_rubber", "Rubber sheet", obs["keyboard_rubber"], [go(7, (0, -52, -46), (0.1, 0.9)), go(7, (0, 0, -14), (0, 0.1))], K, note="A dome under every key pushes it back up. A black pad in the dome closes the contact."),
        P("keyboard_board", "Keyboard circuit board", obs["keyboard_board"], [go(7, (0, -104, -92), (0.1, 1)), go(7, (0, 0, -28), (0, 0.1))], K, note="Only contacts and tracks. A clear flat lead joins it to the main board."),
        P("shield", "Metal shield", obs["shield"], [go(3, (0, 0, 78), (0.2, 0.5)), go(3, (-406, 0, -20), (0.45, 1)), op.hinge(3, at(0, 140, 36), side, 24, (0.6, 1))], note="Keeps radio interference in."),
        P("shield_front", "Front part of the shield", obs["shield_front"], [go(3, (0, 0, 14), (0.4, 0.5)), go(3, (0, -21, 0), (0.5, 0.58)), go(3, (0, 0, 16), (0.58, 0.64)), go(3, (404, 0, 0), (0.64, 1)), go(3, (0, 132, 0), (0.75, 1))], note="Lies over the memory chips and leaves a gap for the flat lead of the keyboard."),
        P("screws_shield", "Shield screws", obs["screws_shield"], [go(3, (0, 0, 24), (0, 0.2))], "shield", note="They hold the metal shield."),
        P("heatsink", "Heat sink plate", obs["heatsink"], [go(4, (0, 0, 70), (0.45, 0.75)), go(4, (226, 0, -30), (0.7, 1))], note="Aluminium. It cools the two voltage regulators that are screwed to it."),
        P("screws_heatsink", "Heat sink screws", obs["screws_heatsink"], [go(4, (0, 0, 26), (0, 0.22))], "heatsink", note="They hold the heat sink."),
        P(M, "Main board", obs[M], [go(5, (1.6, 0, 0), (0.16, 0.22)), op.hinge(5, swing, side, -8.5, (0.22, 0.36)), go(5, (0, -12, 1.5), (0.36, 0.46)), go(5, (0, 0, 118), (0.46, 0.9)), op.hinge(5, swing, side, 8.5, (0.7, 0.95)), go(5, (-14, 12, 0), (0.8, 1))],
          ao=(768, 768), note="Version 1.4. The four long chips are the processor, video, sound and port chips."),
        P("clamp_left", "Left printer clamp", obs["clamp_left"], [op.hinge(5, at(printer - 17.0, 206.6, 18), up3, -46, (0, 0.14))], M, note="A wire bail that locks the printer's plug."),
        P("clamp_right", "Right printer clamp", obs["clamp_right"], [op.hinge(5, at(printer + 17.0, 206.6, 18), up3, 46, (0, 0.14))], M, note="A wire bail that locks the printer's plug."),
        P("screws_board", "Board screws", obs["screws_board"], [go(5, (0, 0, 10.5), (0, 0.15))], M, note="Drops of red lacquer lock some of them."),
        P(B, "Power and video board", obs[B], [go(5, (-2.3, 0, 0), (0.5, 0.54)), go(5, (0, 0, 1.4), (0.54, 0.56)), go(5, (0, -3.2, 0), (0.56, 0.6)), op.hinge(5, at(87, 207, 0), up3, -1.3, (0.6, 0.64)), go(5, (0, -9, 0), (0.64, 0.7)), go(5, (0, 0, 118.1), (0.7, 1)),
                                                      op.hinge(5, at(87, 207, 0), up3, 1.3, (0.85, 1)), go(5, (18, 12.2, 0), (0.85, 1))], ao=(768, 768),
          note="Makes the supply voltages and the colour signal. The tin box turns the picture into an aerial signal for a television."),
        P("regulators", "Voltage regulators", obs["regulators"], [op.hinge(4, at(0, 72.4, 11.4), side, -82, (0.22, 0.45))], B, note="Their leads bend, so they can be turned up out of the way of the plate."),
        P("cartridge_slot", "Cartridge slot housing", obs["cartridge_slot"], rise(58, 0, 0.8), M, note="Guides a cartridge to the connector on the board."),
        P("ic_cpu", "Z80A processor", obs["ic_cpu"], rise(34, 0.05, 0.85), M, note="The MSX standard is built round this processor."),
        P("ic_vdp", "Video chip", obs["ic_vdp"], rise(38, 0.1, 0.9), M, note="TMS9129, with an aluminium plate on top."),
        P("ic_psg", "AY-3-8910 sound chip", obs["ic_psg"], rise(34, 0.1, 0.9), M, note="Three voices. It also reads the two joysticks."),
        P("ic_ppi", "8255 port chip", obs["ic_ppi"], rise(34, 0.15, 0.95), M, note="Reads the keyboard and selects the memory slots."),
        P("ic_rom", "ROM", obs["ic_rom"], rise(16, 0.15, 0.95), M, note="32 KB: the system and MSX BASIC. Three more places beside it are empty."),
        P("ram", "64 KB RAM", obs["ram"], rise(26, 0.2, 1), M, note="Eight chips of 64 kilobits."),
        P("vram", "Video memory", obs["vram"], rise(26, 0.2, 1), M, note="16 KB in two chips, only for the picture."),
    ]  # fmt: skip
    lx, ly = lay.KB_LEAD[0], place_y(lay.KB_LEAD[1] - 2.6)
    z0 = plane(ly) + KB_BOARD - 1.4
    lead = ["#e9eeea", "#a9a496"] * (lay.FLAT[3] - 1) + [
        "#e9eeea"
    ]  # pale conductors between strips that stand for the clear plastic
    cables = [
        {"wires": lead, "r": 0.5, "a": op.end("keyboard_board", at(lx, ly, z0), (0, 0.9, -0.45), (1.1, 0, 0)), "b": op.end(M, at(-132.6, 79.4, lay.ZB + 4.6), (0, -0.05, 1), (1.1, 0, 0)), "flat": True},
        {"wires": ["#e2e2dc"] * 7, "r": 0.8, "a": op.end(M, at(lay.X(lay.P13[0]) + 3, 133.6, lay.ZB + 3.4), (0.3, 0, 1), (0, 4.1, 0)), "b": op.end(B, at(lay.RX(lay.P1[0]) - 1, 131.4, lay.ZB + 1.4), (-0.3, 0, 1), (0, 4.2, 0))},
        {"wires": ["#d4d2c4"] * 5, "r": 0.55, "a": op.end(M, at(lay.X(lay.P14[0]) + 1, 160.6, lay.ZB + 1.4), (0.3, 0, 1), (0, 2.5, 0)), "b": op.end(B, at(lay.RX(lay.P2[0]) - 1, 160.1, lay.ZB + 1.4), (-0.3, 0, 1), (0, 2.5, 0))},
        {"wires": ["#e2703a"], "r": 0.7, "a": op.end(M, at(lay.X(2230), lay.Y(1246), lay.ZB + 2.0), (0.2, -0.3, 1), (0, 1, 0)), "b": op.end(B, at(lay.RX(84), lay.RY(905) - 6, lay.ZB + 0.6), (-0.2, 0.2, 1), (0, 1, 0))},
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": lay.STEPS,
        "replaces": ["system", "keys"],
        "at": (0, 0, 0),
        "cables": cables,
        "motions": [go(1, (0, 0, 60), (0, 0.4)), go(6, (0, 150, 0), (0, 0.7))],  # back, so that all of it fits on the table
    }
