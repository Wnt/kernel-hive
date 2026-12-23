"""The PalmPilot Professional opened: stylus, battery cover, cells, memory door, screws, the back that opens like a book, memory card,
main board, battery tray, buttons and display. Case, buttons, glass and stylus are the closed machine's own objects (`openable.closed`).
Boards and units: palm_inboard.py; places: palm_layout.py; pictures: palm_inart.py; sources: palm.sources.md, "Inside".

The handheld leans in its cradle, which is another near group and stays away. The whole unit turns about its own long axis in step 1, so that
the back faces the visitor at the same lean. All shapes and motions here are written in palm_unit's upright frame; `desk` leans them.
ESTIMATE: posts, length of the screws, depth of the inner frame, thickness of the display, most of the board's front, card's rear."""

import math

import geo
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import palm_cradle as dock
from machines import palm_inart as pictures
from machines import palm_inboard as inner
from machines import palm_layout as lay
from machines import palm_unit as unit

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

SEAM = unit.SEAM
SPAN = ((0.15, 0.55), (0.3, 0.75), (0.5, 0.95))  # the three screws one after the other
POSTS = [(-33.6, 4.2), (33.6, 4.2)]


def open_art(a):
    return pictures.artwork(a)


def lean():
    from machines import palm as machine

    return (
        Matrix.Translation((*machine.AT[:2], machine.AT[2] + dock.SKIRT))
        @ Matrix.Rotation(math.radians(-dock.TILT), 4, "X")
        @ Matrix.Translation((0, unit.T, dock.SEAT))
    )


def way(x, y, z):
    """A direction of the upright frame on the desk."""
    t = math.radians(dock.TILT)
    return (x, y * math.cos(t) + z * math.sin(t), -y * math.sin(t) + z * math.cos(t))


def go(step, by, span=(0, 1)):
    return op.move(step, way(*by), span)


def turn(step, at, axis, deg, span=(0, 1)):
    return op.hinge(step, tuple(lean() @ Vector(at)), way(*axis), deg, span)


def roll(step, at, a):
    """Half a turn of the whole unit about its long axis through `at`, from the part `a` of the step on. The player adds the hinge point of
    the root in metres, not millimetres, so the hinge here goes through the origin and moves carry the unit along the arc that is missing."""
    axis, p = Vector(way(0, 0, 1)), lean() @ Vector(at)
    p -= axis * p.dot(axis)
    side, mid = axis.cross(p), (a + 1) / 2
    return [
        op.hinge(step, (0, 0, 0), tuple(axis), 180, (a, 1)),
        op.move(step, tuple(2 * p), (a, 1)),
        op.move(step, tuple(-side), (a, mid)),
        op.move(step, tuple(side), (mid, 1)),
    ]


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names):
    out = [o for o in obs if stem(o) in names]
    obs[:] = [o for o in obs if o not in out]
    return out


def drop(obs):
    for o in obs:
        bpy.data.objects.remove(o)


def flat(ob, uv):
    """One plain colour of the closed atlas on the whole object, also where it was cut."""
    for d in pl.layer(ob.data, "art").data:
        d.uv = uv


def hollow(y0, y1, inset=1.8):
    return geo.loft("c", [geo.xz(unit.inset(unit.upper(), inset), y) for y in (y0, y1)], None)


def closed_parts(a, arts):
    from machines import palm as machine

    kit = machine.build(a, arts)
    kit["groups"]["system"].append(
        kit.pop("glass")
    )  # a flat panel has no tube_edge, so `closed` would leave the picture out
    c = op.closed(kit, "system")
    up = lean().inverted()
    for obs in c.values():
        for o in obs:
            o.data.transform(up)
    return c


# --- the two halves of the case --------------------------------------------


def halves(m, base):
    """The tab round the contacts is one body in the closed model; it is parted at the seam and hollowed."""
    tab = take(base, "tab")[0]
    front, back = geo.halve(tab, "y", SEAM, 0.12)
    geo.cut(front, [hollow(-16.2, -6)])
    geo.cut(front, [unit.block("c", (-31.4, -11.6, 1.2), (31.4, -6, 20), None)])
    geo.cut(back, [unit.block("c", (-31.4, -9, 1.2), (31.4, -5.4, 20), None)])
    geo.cut(back, [hollow(-9, -5.1)])
    return front, back


def front_case(m, base, tab):
    obs = take(base, "front", "d_logo", "d_threecom", "ledge", "lip")
    case = next(o for o in obs if stem(o) == "front")
    geo.cut(
        case, [unit.block("c", (-31.4, -8.6, 3.0), (31.4, -6, 14), None)]
    )  # the board's lower edge lies on the seam
    new = [tab]
    for x, z in POSTS:
        new.append(geo.cylinder("post", 2.3, -12.0, SEAM - 0.1, "y", m["case"], (x, z), 18))
        new.append(geo.cylinder("hole", 0.9, SEAM - 0.13, SEAM - 0.06, "y", m["void"], (x, z), 12))
    for u, z, r in lay.HOLES[:2]:  # pins that place the board
        new.append(geo.cylinder("pin", r - 0.25, -16.2, lay.TOP + 0.9, "y", m["case"], (-u, z), 14, 0.2))
    for x in (-24, 0, 24):  # catches of the upper edge
        new.append(unit.block("catch", (x - 4.5, -10.5, 116.6), (x + 4.5, -7.2, 117.6), m["case"], 0.2))
    return [*obs, *new]


def back_case(m, base, tab, rects):
    obs = take(base, "back", "label", "hole", "bulge", "foot", "channel")
    case = next(o for o in obs if stem(o) == "back")
    geo.cut(case, [hollow(-9.2, -6.9, 0.45)])  # laps over the front's lip
    geo.cut(
        case, [unit.block("c", (-35.6, -3.2, 74.3), (31.1, -1.3, 116.2), None)]
    )  # the opening under the memory door
    new = [tab]
    x, y, z = -lay.SOUNDER[0], -2.5, lay.SOUNDER[1]
    for (cx, cz), r, h in (((x, z), 10.8, 1.1), ((15.5, 60), 6.9, 1.0)):
        ring = [
            geo.xz([(cx + q * math.cos(i * math.pi / 20), cz + q * math.sin(i * math.pi / 20)) for i in range(40)], v)
            for q, v in ((r, y + 0.1), (r, y - h), (r - 0.7, y - h), (r - 0.7, y + 0.1))
        ]
        new.append(geo.loft("ring", ring, m["case"], closed=True))
    post = geo.cylinder("boss", 2.6, -5.6, -2.3, "y", m["case"], (-27.5, 51.6), 20)
    new.append(post)
    new.append(geo.cylinder("hole", 1.1, -5.66, -5.58, "y", m["void"], (-27.5, 51.6), 14))
    for lo, hi in (
        ((-37.4, -3.3, 46.6), (-17.6, -2.4, 47.3)),
        ((6.0, -3.3, 46.6), (14.5, -2.4, 47.3)),
        ((-37.4, -3.6, 71.6), (32.0, -2.4, 72.4)),
        ((32.2, -4.4, 50.5), (33.0, -2.4, 92.5)),
        ((14.9, -4.4, 20.5), (15.6, -2.4, 45.0)),
    ):
        new.append(unit.block("rib", lo, hi, m["case"], 0.15))
    d = geo.decal("d_back", 20, 12.7, (23.6, y - 0.03, 31.5), (0, 0, 1), (-1, 0, 0), m["print"], rects["t_back"][0])
    return [*obs, *new, d]


def memory_door(m, base, rects):
    lid = take(base, "memory_door")
    new = [unit.block("tongue", (x - 3.5, -3.0, 73.0), (x + 3.5, -1.55, 75.6), m["case"], 0.2) for x in (-2.0,)]
    for x in (-34.2, 29.8):
        new.append(unit.block("rib", (x - 0.4, -2.3, 78), (x + 0.4, -1.55, 112), m["case"], 0.15))
    d = geo.decal("d_door", 40, 30, (-2.2, -1.63, 95), (1, 0, 0), (0, 0, 1), m["print"], rects["t_door"][0])
    return [*lid, *new, d]


# --- small things ----------------------------------------------------------


def screws(m, uv, heads):
    """The closed model's heads with their shanks, left to right as seen from behind and the one under the label last."""
    out = {}
    for i, (x, y, z, ln) in enumerate((*((x, -6.5, z, 4.4) for x, z in POSTS[::-1]), (-27.5, -2.4, 51.6, 5.6))):
        head = min(
            heads,
            key=lambda o: math.dist(
                (x, z), tuple(sum(v.co[a] for v in o.data.vertices) / len(o.data.vertices) for a in (0, 2))
            ),
        )
        k = Kit(uv)
        k.at(x, y, z).tube(
            [(0.25, -ln), *((0.95 if i % 2 else 0.72, -ln + 0.4 + i * (ln - 0.4) / 13) for i in range(14))],
            "screwblack",
            "y",
            10,
        )
        out[f"screw_{i + 1}"] = [head, k.make("bits_shank", m["bits"])]
    return out


def springs(base):
    """The closed model's springs, parted every half turn: whole, their turns fall over one another in the shade map."""
    obs = take(base, "spring")
    for o in obs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        half = {f: min(v.index for v in f.verts) // 6 // 6 for f in bm.faces if len(f.verts) == 4}  # rings of six
        cuts = [e for e in bm.edges if len({half[f] for f in e.link_faces if f in half}) == 2]
        bmesh.ops.split_edges(bm, edges=cuts)
        bm.to_mesh(o.data)
        bm.free()
    return obs


def tray(m, uv, base, inner_uv):
    """Battery tray of the closed model in the open frame between display and board (6sOor8-CGVA 01m13s)."""
    obs = take(base, "tray", "rib", "d_cells")
    box = next(o for o in obs if stem(o) == "tray")
    (x0, _, z0), (x1, _, z1) = unit.CELLS
    geo.cut(box, [unit.block("c", (x0 - 2, -2.55, z0 - 2), (x1 + 2, 0, z1 + 2), None)])
    geo.cut(
        box, [unit.block("c", (x1 - 0.5, lay.TOP - 0.2, z0 + 0.8), (x1 + 2, 0, z1 - 0.8), None)]
    )  # the springs' wires go out here
    flat(box, inner_uv)
    dark = m["button"]
    lo, hi = -11.5, SEAM - 0.4
    bars = (  # the open frame, seen from the front: x and z of two corners each, front and rear side
        ((31.8, 77.5), (38.0, 111.9), lo, lo + 1.0), ((31.8, 77.5), (32.6, 111.9), lo, hi), ((37.2, 77.5), (38.0, 111.9), lo, hi),  # upper half of the stylus channel
        ((31.8, 24.0), (38.0, 46.4), lo, lo + 1.0), ((31.8, 24.0), (32.6, 46.4), lo, hi), ((37.2, 24.0), (38.0, 46.4), lo, hi),  # lower half
        ((33.2, 20.6), (34.4, 111.0), lo + 0.4, hi - 0.4),  # slim bar that the flat lead goes round
        ((-37.6, 109.4), (33.0, 111.9), lo, hi), ((-37.6, 104.6), (-17.0, 110.0), lo + 1.0, hi), ((-37.6, 47.0), (-34.6, 111.9), lo, hi),
        ((15.0, 20.6), (33.4, 22.8), lo, hi), ((x1 + 0.8, 20.6), (19.6, 39.6), lo, lo + 1.4),
        ((-35.0, 49.8), (-27.5, 53.4), lo + 1.0, hi),  # arm with the boss of the third screw
    )  # fmt: skip
    new = [unit.block("frame", (a[0], y0, a[1]), (b[0], y1, b[1]), dark, 0.15) for a, b, y0, y1 in bars]
    x, z = -27.5, 51.6
    new.append(geo.cylinder("post", 1.75, -10.6, -5.9, "y", dark, (x, z), 16))
    new.append(geo.cylinder("hole", 0.8, -5.93, -5.86, "y", m["void"], (x, z), 12))
    for u in (-8.5, 20.0):  # clips that hold on to the edge of the board
        new.append(unit.block("clip", (-u - 3, lay.TOP + 0.15, z1 + 0.9), (-u + 3, lay.TOP + 0.9, z1 + 2.0), dark, 0.2))
        new.append(unit.block("clip", (-u - 3, -8.6, z1 + 0.5), (-u + 3, lay.TOP + 0.9, z1 + 1.1), dark, 0.1))
    return [*obs, *new]


# --- the whole -------------------------------------------------------------


def materials(a):
    png = f"{a}/palm_inside.png"
    return {n: bpy.data.materials[n] for n in ("case", "button", "void", "plate")} | {
        "bits": pl.material("palmbits", "#ffffff", 0.48, tex=png),
        "print": pl.material("palmprint", "#ffffff", 0.5, tex=png, blend=True),
    }


def open_kit(a, arts):
    c = closed_parts(a, arts)
    m = materials(a)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    base, pen, cover = c["system"], c["panel_stylus"], c["panel_battery"]
    drop(take(base, "board", "mask", "pad", "wall"))  # stand-ins: the real board and display follow
    tab_front, tab_back = halves(m, base)
    picture = take(base, "screen")
    buttons = take(base, "button", *("d_" + n for n, _ in unit.BUTTONS))
    obs = {
        "panel_stylus": pen, "panel_battery": cover, "cell_1": inner.aaa(m, uv, rects, 39.2, False), "cell_2": inner.aaa(m, uv, rects, 26.6, True),
        "panel_memory": memory_door(m, base, rects), **screws(m, uv, take(base, "screw")), "panel_back": back_case(m, base, tab_back, rects), "speaker": inner.sounder(m, uv, rects),
        "panel_front": front_case(m, base, tab_front), "tray": tray(m, uv, base, arts["swatch"]["inner"]),
        "mainboard": [*inner.board(m, uv, rects), *take(base, "wheel", "contact"), *springs(base)], "ic_cpu": [inner.processor(m, uv, rects)], "memory_card": inner.memory_card(m, uv, rects),
        "display": [*inner.display(m, uv, rects), *take(base, "panel_edge", "silk")], "screen": picture, "cable_display": inner.flat_lead(m, uv, rects),
        "keypad": inner.keypad(m, uv, rects, buttons), "button_power": take(base, "power", "sun"),
    }  # fmt: skip
    if base:
        raise ValueError(f"left over from the closed machine: {[o.name for o in base]}")
    stand = lean()
    for g in obs.values():
        swatch(g, arts["swatch"], m["plate"])
        for o in g:
            o.data.transform(stand)

    P = op.Part
    long, out = (0, 0, 1), (0, 1, 0)
    B, D = "mainboard", "display"
    px, py = unit.PEN
    parts = [
        P("panel_front", "Front case", obs["panel_front"], [go(7, (0, -34, 0), (0.15, 0.55)), go(7, (178, 0, 0), (0.45, 1)), turn(7, (0, -8.7, 60), long, 180, (0.5, 1)), go(7, (0, 30, 0), (0.85, 1))], ao=(1024, 1024),
          note="Two screws at the bottom, one behind the label and a few catches hold the whole machine together."),
        P("panel_stylus", "Stylus", obs["panel_stylus"], [go(1, (0, 0, 103.3), (0, 0.4)), go(1, (62 - px, 0, 0), (0.35, 0.7)), go(1, (0, 0, -103.3), (0.6, 1)), go(7, (116, 0, 0), (0, 0.5)), go(7, (0, 0, 80), (0.35, 0.85)), turn(7, (px, py, 68.7), out, 90, (0.55, 1))],
          note="A plain plastic pen: the glass feels its pressure, not the pen itself."),
        P("panel_battery", "Battery cover", obs["panel_battery"], [go(2, (-62, 0, 0), (0, 0.3)), go(2, (0, 30, 0), (0.25, 0.5)), go(2, (164.5, 0, 136), (0.4, 0.9)), turn(2, (-12.5, -1, 32.8), long, 180, (0.45, 0.9)), go(2, (0, -28, 0), (0.8, 1))], ao=(512, 256), note="Slides off without tools."),
        P("cell_1", "AAA cell", obs["cell_1"], [go(2, (0, 24, 0), (0.4, 0.6)), go(2, (104, 0, 104.8), (0.55, 0.95)), go(2, (0, -18, 0), (0.85, 1))], note="Two of these run the machine; it has no charger."),
        P("cell_2", "Second AAA cell", obs["cell_2"], [go(2, (0, 24, 0), (0.45, 0.65)), go(2, (104, 0, 104.8), (0.6, 1)), go(2, (0, -18, 0), (0.85, 1))], note="The same size as the first. The backup capacitor saves the memory while they are changed."),
        P("panel_memory", "Memory door", obs["panel_memory"], [go(3, (0, 0, 50), (0, 0.5)), go(3, (0, 10, 0), (0.3, 0.6)), go(3, (-84, 0, 8), (0.4, 1)), go(8, (-90, 0, 0), (0, 0.6)), turn(8, (-2.2, -0.8, 95), long, 180, (0, 0.8))], ao=(512, 512),
          note="Behind it the memory card can be changed without opening the case."),
        *(P(f"screw_{i + 1}", n, obs[f"screw_{i + 1}"], [go(4, (0, 20, 0), (0, SPAN[i][0] + 0.05)), go(4, (50 - x, 0, 146 - 8 * i - z), SPAN[i]), turn(4, (x, -6, z), long, 90, SPAN[i]), go(4, (0, -20, 0), (0.85, 1))],
            note=("Hidden under the label. It h" if i == 2 else "H") + "olds the two halves of the case together.")
          for i, (n, (x, z)) in enumerate(zip(("Left case screw", "Right case screw", "Screw from under the label"), (*POSTS[::-1], (-27.5, 51.6)), strict=True))),
        P("panel_back", "Back case", obs["panel_back"], [go(5, (0, 13, 0), (0, 0.35)), turn(5, (-41.5, 0, 60), long, 180, (0.25, 1)), go(5, (-5, -28, 0), (0.7, 1)), go(8, (-90, 0, 0), (0, 0.6))], ao=(1024, 1024),
          note="The bulge on the back makes room for the backup capacitor."),
        P("speaker", "Sounder", obs["speaker"], parent="panel_back", note="A piezo disc glued to the back; the alarm sounds through a small hole beside it."),
        P("tray", "Inner frame with battery tray", obs["tray"], ao=(1024, 1024), note="An open frame between display and board. The tray reaches through an opening in the main board."),
        P(B, "Main board", obs[B], [go(8, (0, 26, 0), (0.25, 0.6)), go(8, (-86, 0, 0), (0.5, 1)), go(8, (0, -26, 0), (0.8, 1))], ao=(1024, 1024), note="The ten gold contacts at its lower edge are the HotSync connector itself."),
        P("ic_cpu", "DragonBall processor", obs["ic_cpu"], parent=B, note="Motorola MC68328 at 16 MHz: a 68000 with the display and serial controllers on the same chip."),
        P("memory_card", "Memory card", obs["memory_card"], [go(6, (0, 0, 3.2), (0, 0.15)), go(6, (0, 22, 0), (0.1, 0.45)), go(6, (0, 0, 46), (0.4, 1)), go(6, (0, -14, 0), (0.8, 1))], B,
          note="1 MB of RAM in two Toshiba chips, and the system software in the third."),
        P(D, "Display and touch glass", obs[D], [go(9, (0, -44, 0), (0.1, 0.45)), go(9, (89, 0, 0), (0.35, 0.8)), turn(9, (0.9, -13, 60), long, 180, (0.5, 1)), go(9, (0, 40, 0), (0.8, 1))], ao=(1024, 1024),
          note="Its driver board sits on the back. Only the upper part is an LCD. The writing area is print on the touch glass, with the cells behind it."),
        P("screen", "Picture", obs["screen"], parent=D, note="What the machine shows: 160 by 160 dots."),
        P("cable_display", "Display cable", obs["cable_display"], [go(8, (6, 0, 0), (0, 0.15)), turn(8, (33.8, -11.9, 63.4), long, -70, (0.12, 0.3)), go(8, (-6, 0, 0), (0.15, 0.3))], D, note="Goes from the driver board round the edge of the main board into the brown connector."),
        P("keypad", "Buttons", obs["keypad"], [go(9, (0, 32, 0), (0, 0.35)), go(9, (0, 0, 134), (0.3, 0.8)), turn(9, (0, -12, 12), long, 180, (0.6, 1)), go(9, (0, -28, 0), (0.8, 1))],
          note="Rubber keys on one mat; each of the four round ones also switches the machine on."),
        P("button_power", "Power button", obs["button_power"], [go(7, (-5.8, 0, 0), (0, 0.15)), go(7, (0, 5.5, 0), (0.6, 0.8)), go(7, (5.8, 0, 0), (0.8, 1))], "keypad", note="Held down, it lights the display."),
    ]  # fmt: skip
    red, black = lay.J1
    u, z, r = lay.SOUNDER

    def lead(node, x, y, zz, d):
        p = lean() @ Vector((x, y, zz))
        return op.end(node, tuple(p), way(*d), (0, 0, 0))

    def wire(colour, pad, x, dz):
        return {
            "wires": [colour],
            "r": 0.42,
            "a": lead(B, -pad[0], lay.TOP + 0.5, pad[1], (0, 1, 0)),
            "b": lead("speaker", -(u + x), -3.5, z + dz, (-0.25, -1, 0)),
            "reach": [9.0, 13.0],
        }

    return {
        "parts": parts,
        "steps": lay.STEPS,
        "replaces": ["system"],
        "at": (0, 0, 0),
        "cables": [wire("#b3201c", red, r - 1.2, -1.0), wire("#1d1d1f", black, r - 3.8, 0.8)],
        "motions": [op.move(1, (0, 0, 22), (0, 0.6)), *roll(1, (0, -8.7, 60), 0.4)],
    }
