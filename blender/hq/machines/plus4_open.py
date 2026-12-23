"""The Commodore Plus/4 opened: the upper case comes off with the keyboard on its underside, the keyboard leaves the case, the main
board its tray and shield, the large parts the board. Case, keys and socket faces are the closed machine's own objects
(`openable.closed`). Board: plus4_board.py; places: plus4_layout.py; pictures: plus4_inart.py; sources: plus4.sources.md, "Inside".
ESTIMATE: lengths of the screws, the posts inside the case, the switches under the keys, thickness of the keyboard."""

import math

import geo
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import place
from machines import plus4_board as pcb
from machines import plus4_case as case
from machines import plus4_inart as pictures
from machines import plus4_keys as kb
from machines import plus4_layout as lay

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

PLATE = -11.2  # underside of the keyboard's plate below the key field
COS = math.cos(math.radians(kb.SLOPE))
CASE_REAR = [(136.5, 197.6), (-8.9, 197.6), (-138, 197.6)]
CASE_FRONT = [(141.5, 19.0), (-141.5, 19.0)]


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    """Remove the objects with these names from the list and return them."""
    out = [o for o in obs if stem(o) in names]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "void", "flat")}
    sheet = {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.42, 0, "plus4_board"), ("under", 0.36, 0, "plus4_under"), ("bits", 0.46, 0, "plus4_inside"), ("tinbits", 0.38, 0.7, "plus4_inside"),
        ("kbback", 0.42, 0.6, "plus4_kbback"))}  # fmt: skip
    return keep | sheet | {"film": pl.material("film", "#1d3c86", 0.25)}


# --- keyboard ---------------------------------------------------------------------------------


def on_plate(x, d, z=0.0):
    """Point of the machine for x, `d` mm from the front edge of the keyboard's plate and `z` above its underside."""
    y = lay.KB[2] + d * COS
    return x, y, kb.field(y) + PLATE + z


def keyboard_plate(m, uv):
    """Steel plate, phenolic board and black frame; the picture of its underside comes from the place."""
    w, h, _ = lay.KB
    ob = geo.prism("bits_kbplate", geo.rrect(w, h, 3.0, 2, 0, h / 2), "z", 0, 0.9, m["bits"])
    geo.cut(
        ob, [geo.cylinder("h", 4.6, -2, 3, "z", None, (x, (y - lay.KB[2]) / COS), 18) for x, y in CASE_FRONT], m["bits"]
    )
    ob.data.materials.append(m["kbback"])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        f.material_index = 1 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = (c.x / w + 0.5, c.y / h) if f.material_index else uv["steel"]
    return ob


def keyboard_works(m, uv, rects):
    """What carries the keys: frame, switch housings, stems, the holder of the lamp, screws."""
    w, h, _ = lay.KB
    k = Kit(uv, rects)
    for d0, d1, half in (
        (11.0, h - 2.5, w / 2 - 2.5),
        (2.5, 11.0, 135.8),
    ):  # the front corners leave room for two posts of the case
        k.at(0, (d0 + d1) / 2, 0).box(2 * half - 3, d1 - d0, 1.4, "phenol", z=0.9)
        k.box(2 * half, d1 - d0, 1.6, "frame", z=2.3, floor=True)
    top = 3.9

    def spot(x, y):  # machine x, y to the plate's own frame
        return x, (y - lay.KB[2]) / COS

    for q in kb.key_list():
        x, y = spot(q["x"] + q["w"] / 2, kb.YTOP - (q["row"] + 0.5) * kb.U * COS)
        k.at(x, y).box(14.6, 14.6, 4.6, "frame", z=top, taper=0.9)
        k.box(5.6, 5.6, 6.0, "stem", z=top + 4.6)
    y = spot(0, kb.YTOP - 4.5 * kb.U * COS)[1]
    for x in (-58.8, 0.0, 64.6):
        k.at(x, y).box(8.0 if x else 14.6, 8.0 if x else 14.6, 4.6, "frame", z=top, taper=0.6)
        k.box(3.0, 5.0, 6.0, "stem", z=top + 4.6)
    k.at().wire([(-58.8, y - 5, top + 5.4), (64.6, y - 5, top + 5.4)], 0.6, "steel")
    x, y = spot(-134.6, 27.2)
    k.at(x, y).box(8.4, 4.4, 1.9, "frame", z=top, taper=0.2)
    for sx, sy in lay.KB_SMALL:
        k.at(sx, sy, 0, 0, 180).tube([(1.9, 0), (1.9, 0.3), (1.1, 0.6)], "brass" if sx == -143.5 else "steel", "z", 7)
    for sx, sy in lay.KB_RIVETS:
        k.at(sx, sy, 0, 0, 180).tube([(1.1, 0), (0.9, 1.6)], "steel", "z", 6)
    return k.make("bits_kbworks", m["bits"])


def upright_stems(m, uv):
    """White stems of the function and cursor keys, upright in the machine."""
    k = Kit(uv)
    for _, x0, x1 in kb.FKEYS:
        x, y = (x0 + x1) / 2, 130.8
        z = kb.field(y) + PLATE + 3.6
        k.at(x, y, z).box(13, 8.6, 5.0, "frame", taper=0.5)
        k.box(5.0, 3.0, 33.6 - z, "stem", y=3.0, z=5.0)
    cx, cy = kb.CROSS
    for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        x, y = cx + a * 8.6, cy + b * 8.6
        z = kb.field(y) + PLATE + 3.8
        k.at(x, y, z).box(8.4, 8.4, 3.4, "frame", taper=0.3)
        k.box(4.2, 4.2, 3.4, "stem", z=3.4)
    return k.make("bits_stems", m["bits"])


def ribbon(m, uv, rects):
    """The flat lead: out of a slot at the left end of the plate, one loop, down into its socket on the main board."""
    hx, hy0, hy1, n = lay.HEADER
    x1, ya, yb = lay.X(hx), lay.Y(hy1) - 2.4, lay.Y(hy0) + 2.4
    k = Kit(uv, rects)
    u0, v0, u1, v1 = rects["ribbon"][0]
    vm = (v0 + v1) / 2
    way = [
        (-149.8, None, 0.6),
        (-149.8, None, -1.8),
        (-149.2, 18.4, 0),
        (-147.0, 16.9, 0),
        (-141, 16.5, 0),
        (-130, 17.3, 0),
        (-122.6, 18.2, 0),
        (-119.6, 18.0, 0),
        (x1, 17.2, 0),
        (x1, lay.ZB + 5.0, 0),
    ]

    def at(i, y):
        x, z, d = way[i]
        return Vector((x, y, kb.field(y) + PLATE + d if z is None else z))

    for side in (0.0, 0.18):
        for i in range(len(way) - 1):
            a, b = at(i, ya), at(i + 1, ya)
            nn = Vector((-(b.z - a.z), 0, b.x - a.x)).normalized() * side
            q = [at(i, ya) + nn, at(i + 1, ya) + nn, at(i + 1, yb) + nn, at(i, yb) + nn]
            t = [(u0, vm), (u0, vm), (u1, vm), (u1, vm)]
            if not side:
                q, t = q[::-1], t[::-1]
            j = k._add(q)
            k.poly([j, j + 1, j + 2, j + 3], t)
    y0, y1 = lay.Y(hy1), lay.Y(hy0)
    for i in range(n):
        k.at(x1, y0 + (y1 - y0) * i / (n - 1), lay.ZB + 2.2).box(0.5, 0.9, 3.4, "pin")
    return k.make("bits_ribbon", m["bits"])


def keyboard(m, uv, rects, obs, lamp):
    for o in take(obs, "kbplate", "kbunder", "kbrim"):
        bpy.data.objects.remove(o)
    new = [keyboard_plate(m, uv), keyboard_works(m, uv, rects)]
    for o in new:
        geo.move(o, on_plate(0, 0), (kb.SLOPE, 0, 0))
    return [*obs, *lamp, *new, upright_stems(m, uv), ribbon(m, uv, rects)]


def keyboard_screws(m, uv):
    k = Kit(uv)
    for x, d in lay.KB_SCREWS:
        k.at(0, 0, 0)
        k.tube([(2.9, -0.05), (2.9, -0.9), (2.3, -1.8), (0.9, -2.2)][::-1], "steel", "z", 14)
        for w, e in ((3.2, 0.7), (0.7, 3.2)):
            k.box(w, e, 0.02, "void", z=-2.23, floor=True)
        k.tube([(1.5 if i % 2 else 1.2, i * 0.65) for i in range(12)] + [(0.3, 8.0)], "steel", "z", 8)
        ob = k.make("bits_kbscrew", m["tinbits"])
        geo.move(ob, on_plate(x, d), (kb.SLOPE, 0, 0))
        k = Kit(uv)
        yield ob


# --- case ---------------------------------------------------------------------------------------


def tapped(m, x, y, z0, z1, r, axis=1):
    """Post with a screw hole in the end that looks down (axis 1) or up (-1)."""
    e = z0 if axis > 0 else z1
    return [
        geo.cylinder("post", r, z0, z1, "z", m["case"], (x, y), 16),
        geo.cylinder("hole", r * 0.42, e - 0.03, e + 0.03, "z", m["void"], (x, y), 12),
    ]


def upper(m, obs, plain):
    new = []
    # under their rims the slanted openings of the function keys widen, so that the keyboard comes straight out: ESTIMATE
    y, z = kb.bevel_frame(0.32)
    lean, half = math.atan2(8.8, 11), (kb.FH + 1.2) / 2
    y, z = y - half * math.cos(lean), z - half * math.sin(lean)
    cut = [(y + 2, z - 0.3), (y, z - 0.3), (y - 1.1, z - 1.3), (y - 1.1, z - 12), (y + 12, z - 12)]
    tools = [geo.prism("relief", cut, "x", x0 - 0.7, x1 + 0.7, None) for _, x0, x1 in kb.FKEYS]
    geo.cut(max(obs, key=lambda o: len(o.data.polygons)), tools, m["case"])
    for x, y in CASE_FRONT:
        new += tapped(m, x, y, case.part(y) + 0.4, 19.4, 3.6)
    for x, _ in CASE_REAR:  # half posts on the rear wall
        new += tapped(m, x, 193.2, 38.6, 50.5, 3.4)
        new.append(geo.box("rib", (1.4, 3.6, 10), (x, 195.4, 40.5), m["case"], 0))
    for x, d in lay.KB_SCREWS:
        _, y, z = on_plate(x, d, 4.0)
        z1 = 19.4 if y < 60 else 40.2
        post = tapped(m, x, y, z, z1, 2.9)
        if any(x0 < x < x1 for _, x0, x1 in kb.FKEYS) and y > 60:  # the key in front of it needs the room
            bpy.data.objects.remove(post.pop())
            geo.cut(post[0], [geo.box("c", (8, 20, 24), (x, 129.8, 20), None, 0)], m["case"])
        new += post
    plain(new)
    return [*obs, *new]


def lower(m, obs, plain):
    """Posts for the board, rings round the corner screws."""
    for o in obs:  # the caps of the two switches: only what sits in the openings
        if stem(o) in ("knob", "rocker"):
            for v in o.data.vertices:
                v.co.x = max(v.co.x, 142.6)
    new = []
    for x, y in lay.BOARD_SCREWS:
        new += tapped(m, lay.X(x), lay.Y(y), 2.3, lay.Z0 - 1.05, 3.2, -1)
    for x, y in CASE_FRONT:
        new += tapped(m, x, y, 5.6, 12.4, 4.6, -1)
    for x in (-95, -48, 48, 95):  # ribs that stiffen the floor
        new.append(geo.box("rib", (1.6, 116, 1.6), (x, 100, 2.4), m["case"], 0))
    plain(new)
    return [*obs, *new]


def case_screws(m, uv, heads):
    """The closed model's heads with their shanks."""
    k = Kit(uv)
    for places, z, ln in ((CASE_REAR, 30.4, 14.0), (CASE_FRONT, 5.4, 14.0)):
        for x, y in places:
            k.at(x, y, z).tube([(1.5 if i % 2 else 1.2, i * ln / 15) for i in range(15)] + [(0.3, ln)], "steel", "z", 8)
    return [*heads, k.make("bits_casescrews", m["tinbits"])]


# --- the whole -------------------------------------------------------------------------------------


def closed_parts(a, arts):
    from machines import plus4 as machine

    kit = machine.build(a, arts)
    for o in kit["groups"]["computer"]:
        if o.name.startswith("fill_edge50"):  # the face of the expansion socket is real enough to keep
            o.name = "edge50"
    return op.closed(kit, "computer", "keys"), machine.AT_PC


def open_kit(a, arts):
    c, home = closed_parts(a, arts)
    away = tuple(-q for q in home)
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]

    def plain(obs):
        swatch(obs, arts["swatch"], m["flat"])

    base, top, keys = (place(c[n], away) for n in ("computer", "panel_top", "panel_keyboard"))
    heads = take(base, "scr", "cross")
    faces = take(base, "sq", "dingroove", "dinface", "dinpins", "pins", "body", "shell", "gap", "core")
    aerial, edge = (
        take(base, "rf", "rfcore", "rfhole", "hl"),
        take(base, "edge50"),
    )  # the caps of the two switches stay in the case
    lamp = take(top, "lamp")
    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    obs = {
        "base": lower(m, base, plain), "screws_case": case_screws(m, uv, heads), "panel_top": upper(m, top, plain), "screws_keyboard": list(keyboard_screws(m, uv)),
        "keyboard": keyboard(m, uv, rects, keys, lamp), "screws_board": pcb.board_screws(m, uv),
        "mainboard": [pcb.board(m, uv), pcb.small_parts(m, uv, rects), pcb.video_shield(m, uv, rects), *logic], "shield": pcb.bottom_shield(m, uv, rects),
        "shield_ted": pcb.video_lid(m, uv, rects), "rf_modulator": pcb.modulator(m, uv, rects, aerial), "connectors": pcb.socket_bodies(m, uv, faces),
        "port_expansion": pcb.expansion(m, uv, rects, edge), **ic,
    }  # fmt: skip
    for g in obs.values():
        place(g, home)

    P, go = op.Part, op.move
    hx, hy, hz = home
    pivot, side = (hx, hy + 200, hz + 36), (1, 0, 0)
    # both halves of the lid rise, go back and stand up on the rear edge
    tip = [go(2, (0, 0, 62), (0, 0.4)), go(2, (0, 34, -38), (0.45, 1)), op.hinge(2, pivot, side, -80, (0.35, 1))]
    out, c80, s80 = 62, math.cos(math.radians(80)), math.sin(math.radians(80))
    turn = [
        go(3, (0, -out * s80, -out * c80), (0.2, 0.5)),
        go(3, (0, 0.6 * c80, -0.6 * s80), (0.2, 0.26)),  # the slanted function keys need this much to the rear
        go(3, (176, 0, 0), (0.42, 0.8)),
        go(3, (0, 158, 236), (0.5, 1)),
        op.hinge(3, pivot, side, 132, (0.55, 1)),
    ]
    free = [go(5, (3.2, -3.4, 0), (0, 0.12)), op.hinge(5, (hx + 145, 0, hz + 12), (0, 1, 0), 11, (0.1, 0.38)), go(5, (-10, 0, 0), (0.3, 0.5)), go(5, (0, 0, 96), (0.44, 1)),
            op.hinge(5, (hx + 145, 0, hz + 12), (0, 1, 0), -11, (0.6, 1)), go(5, (6.8, 3.4, 0), (0.7, 1))]  # fmt: skip

    def up(z, a=0.0, b=1.0):
        return [go(7, (0, 0, z), (a, b))]

    M = "mainboard"
    parts = [
        P("base", "Base", obs["base"], ao=(1024, 1024), note="All the sockets sit on the board; the case only has openings for them."),
        P("screws_case", "Case screws", obs["screws_case"], [go(1, (0, 0, -44), (0.4, 1))], note="Three under the rear edge, two at the front corners."),
        P("panel_top", "Upper case", obs["panel_top"], [*tip, go(3, (-172, 0, 60), (0.35, 0.85))], ao=(2048, 1024), note="The ribs hide two rows of slots that let the heat out."),
        P("keyboard", "Keyboard", obs["keyboard"], [*tip, *turn], ao=(2048, 1024), planar=("key", "fkey"), note="67 keys, four function keys and four arrow keys on one steel plate; a flat lead with 18 wires joins it to the board."),
        P("screws_keyboard", "Keyboard screws", obs["screws_keyboard"], [go(3, (0, 0, -17), (0, 0.2))], "keyboard", note="Eight screws hold the keyboard to the inside of the upper case."),
        P(M, "Main board", obs[M], free, ao=(2048, 2048), note="Only a handful of large chips; Commodore designed most of them for this family of computers."),
        P("screws_board", "Board screws and earth springs", obs["screws_board"], [go(4, (0, 0, 24))], M, note="Two copper springs touch the plate of the keyboard and earth it."),
        P("shield", "Bottom shield", obs["shield"], [go(6, (0, 0, 40), (0, 0.6))], ao=(1024, 512), note="A tinned plate against radio interference, with a plastic film that keeps the solder joints off it."),
        P("shield_ted", "Lid of the video shield", obs["shield_ted"], [go(6, (0, 0, 52), (0.4, 1))], M, note="The copper strip under it presses on the video chip and carries its heat away."),
        P("ic_ted", "TED video and sound chip", obs["ic_ted"], up(32, 0, 0.8), M, note="MOS 7360: 121 colours, two voices, the timers and the keyboard, all in one chip."),
        P("ic_cpu", "8501 processor", obs["ic_cpu"], up(34, 0.05, 0.85), M, note="A 6502 with an extra port of seven lines, made for this family."),
        P("ic_acia", "8551 serial port", obs["ic_acia"], up(34, 0.1, 0.9), M, note="A real RS-232 chip for modems. The cheaper Commodore 16 does not have it."),
        P("ic_port", "6529 port chips", obs["ic_port"], up(24, 0.1, 0.9), M, note="One drives the rows of the keyboard, the other the user port."),
        P("ic_pla", "PLA", obs["ic_pla"], up(24, 0.15, 0.95), M, note="Decides which chip answers at which address."),
        P("ic_kernal", "KERNAL ROM", obs["ic_kernal"], up(24, 0.1, 0.9), M, note="16 KB: the operating system."),
        P("ic_basic", "BASIC ROM", obs["ic_basic"], up(24, 0.05, 0.9), M, note="16 KB: BASIC 3.5."),
        P("ic_func", "Built-in software", obs["ic_func"], up(24, 0.15, 1), M, note="32 KB in two chips: word processor, spreadsheet, database and graphs, always at hand."),
        P("ram", "64 KB RAM", obs["ram"], up(24, 0.2, 1), M, note="Eight chips of 64 kilobits. BASIC can use 60671 bytes of it."),
        P("rf_modulator", "TV modulator", obs["rf_modulator"], up(44, 0, 0.8), M, note="Turns the picture into an aerial signal for an ordinary television."),
        P("connectors", "Rear sockets", obs["connectors"], [go(7, (0, 26, 0), (0, 0.5)), go(7, (0, 0, 14), (0.4, 1))], M, note="From the left as you see them here: video, two joysticks, cassette, serial bus and power."),
        P("port_expansion", "Expansion port", obs["port_expansion"], [go(7, (0, 0, 30), (0, 0.7))], M, note="For cartridges and for the fast 1551 disk drive."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": lay.STEPS,
        "replaces": ["computer", "keys"],
        "at": (0, 0, 0),
        "motions": [go(1, (0, 0, 60), (0, 0.4))],
    }
