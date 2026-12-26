"""IBM 3211 Printer with its 3811 Control Unit (announced 30 June 1970): 2000 lines a minute, the line printer of the MVS machine. Stands on the floor.

Origin on the floor under the middle of the footprint, front -Y, millimetres. Printer 1450 wide, 740 deep, 1360 high; with the 3811 at its
right end 2156 wide. Measures and what they rest on: ibm3211_layout.py and ibm3211.sources.md.

How the paper travels: unprinted fan-fold forms lie behind the white-framed window at the front. The sheet climbs through the lower
tractors, past the print line (1106 mm above the floor, under the top plate) and the upper tractors, comes into sight behind the hood's
window, bends over a roller and runs to the rear under the hood, where the power stacker folds it on a pile in the rear opening.

The paper for a live printout is the node `paper`: the printed sheet behind the hood's window, 377.8 mm (14 7/8 in) wide and 340 mm long
along its curve, of its own material, blank white. The page's code draws bars, holes, folds and text. First UV set: u 0..1 from left to right as
seen from the front; glTF v = 0 at the end that came out first (rear, under the hood), v = 1 at the end nearest the print line; v grows evenly with
the length of the curve. ibm3211.json gives the lower edge as `paper_out` and the top of the pile in the stacker as `paper_stack`.

Opens in near.glb: `lid_cover`, the motorized cover, by the COVER key, and `door_forms`, the frame round the forms window.
Not modelled: glass in the window. IBM's photo shows no reflection; the museum photo shows a grey pane
in the top. Left out so that the paper reads well.
"""

import math

import geo
import openable
import pipeline as pl
from machines import ibm3211_art, paint, place
from machines import ibm3211_case as case
from machines import ibm3211_inside as inside
from machines import ibm3211_layout as lay
from machines import ibm3211_open as opened


def art(a):
    return ibm3211_art.artwork(a, lay)


def materials(a):
    g = {"grain": a}
    return {
        "front": pl.material("front", "#26282c", 0.5, normal=0.25, **g),
        "white": pl.material("white", "#dcdcd6", 0.5, normal=0.25, **g),
        "black": pl.material("black", "#18191b", 0.45, normal=0.25, **g),
        "sheet": pl.material("sheet", "#ffffff", 0.7, tex=f"{a}/i32_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.9, tex=f"{a}/i32_decals.png", blend=True),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/i32_paper.png"),
        "dark": pl.material("dark", "#0e0e10", 0.7),
    }


def paper(m):
    """The printed sheet in the hood's window; Blender's v runs the other way from glTF's."""
    path, total, run = lay.SHEET, lay.length(lay.SHEET), 0.0
    verts, vs = [], []
    for i, p in enumerate(path):
        run += math.dist(path[i - 1], p) if i else 0
        verts += [(lay.PX0, *p), (lay.PX1, *p)]
        vs.append(run / total)
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(path) - 1)]
    me = geo.bpy.data.meshes.new("paper")
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="art").data
    for f in me.polygons:
        for li in f.loop_indices:
            v = me.loops[li].vertex_index
            uv[li].uv = (v % 2, vs[v // 2])
    me.materials.append(m["paper"])
    ob = geo.bpy.data.objects.new("paper", me)
    geo.bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(60))
    return ob


def pieces(a, arts):
    """({part: objects}, {control: objects}, materials): what a visitor sees of the closed machine."""
    m = materials(a)
    console, live = case.console(m, arts)
    out = {
        "base": [*case.base(m, arts), *case.rear(m, arts), *case.side(m, True)],
        "panel_cover": case.cover(m, arts),
        "panel_console": console,
        "panel_top": case.top(m),
        "panel_front": [case.front(m, "flap", lay.FLAP)],
        "panel_left": [case.front(m, "column", lay.COLUMN), case.front(m, "low_l", lay.LOW_L), *case.names(m, arts, 0)],
        "panel_right": [case.front(m, "low_r", lay.LOW_R)],
        "panel_control": [case.front(m, "control", lay.CONTROL), *case.names(m, arts, 1)],
        "panel_window": case.door(m, arts),
        "panel_side": case.side(m),
        "paper": [paper(m)],
        "web": inside.web(m, arts),
        "supply": inside.supply(m, arts),
        "carriage": inside.carriage(m, arts),
        "gate": inside.gate(m, arts),
        "hammers": inside.hammers(m, arts),
        "cartridge": inside.cartridge(m, arts),
        "ribbon": inside.ribbon(m, arts),
        "stacker": inside.stacker(m, arts),
    }
    for part, obs in out.items():
        for o in obs:
            o["part"] = part  # ibm3211_open.py sorts by it
    return out, live, m


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]  # a part like any other here
    return opened.kit(a, arts, openable.closed(kit, "printer", "paper"))


def at(x, y, z):
    return tuple(p + q for p, q in zip((x, y, z), lay.SHIFT, strict=True))


def far(m):
    """Body with the forms window, hood with its window; both openings run into dark recesses."""

    def box(x0, x1, y0, y1, z0, z1, mat):
        return geo.box("f", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0)

    a, b, c, d = lay.DOOR_IN
    body = box(0, lay.W, 0.5, lay.D - 3, lay.Z0, lay.SLAB, m["front"])
    geo.cut(body, [box(a, b, -20, 330, c, d, None)])
    x0, x1, z0, z1 = lay.OUTLET
    geo.cut(body, [box(x0, x1, 440, 800, z0, z1, None)])
    ix, iy = lay.PLINTH
    x0, x1, z0, z1 = lay.WINDOW
    prof = [(case.lean(lay.Z1), lay.Z1), (lay.HREAR, lay.Z1), (lay.HREAR, lay.HTOP), (case.lean(lay.HTOP), lay.HTOP)]
    hood = geo.prism("f", prof, "x", lay.HX0, lay.HX1, m["white"])
    geo.cut(hood, [box(x0, x1, 60, 304, z0, z1, None)])  # as deep as the dark shield behind the roller
    _, _, y0, y1 = lay.SKYLIGHT
    geo.cut(hood, [box(x0, x1, y0, y1, 1330, 1400, None)])
    out = [
        body,
        hood,
        box(0, lay.W, 0, lay.D, lay.SLAB, lay.Z1, m["black"]),
        box(ix, lay.W - ix, iy, lay.D - iy, 0, lay.Z0, m["black"]),
    ]
    ry, rz, r = lay.ROLL
    out.append(geo.cylinder("f", r, lay.PX1 - 4, 1000, "x", m["sheet"], (ry, rz), 14))
    front = lay.SUPPLY  # the forms: supply with its sheet, pile with the sheet that comes down on it
    thick = [*front, (8.5, 122.0), (262.0, 122.0), (lay.PLANE + 5, 690.0)]
    y0, y1, z0, z1 = lay.PILE
    out.append(geo.prism("f", thick, "x", lay.PX0, lay.PX1, m["paper"]))
    out += [
        box(lay.PX0, lay.PX1, y0 + 30, y1, z0, z1, m["paper"]),
        box(lay.PX0, lay.PX1, 572, 578, z1, 1100, m["paper"]),
    ]
    return place(out, lay.SHIFT)


def build(a, arts):
    parts, live, m = pieces(a, arts)
    sheet = parts.pop("paper")[0]
    body = [o for v in parts.values() for o in v]
    body.append(geo.box("fill_floor", (lay.SPLIT - 60, 640, 3), (lay.SPLIT / 2, 372, 940), m["dark"], 0))
    geo.cut(body[-1], [geo.box("c", (lay.PX1 - lay.PX0 + 20, 30, 30), (inside.XM, lay.PLANE, 930), None, 0)])
    geo.cut(body[-1], [geo.box("c", (470, 300, 30), (inside.XM, 580, 930), None, 0)])
    place([*body, sheet], lay.SHIFT)
    s, c = math.sin(lay.LEAN), math.cos(lay.LEAN)
    controls = {}
    for i, (_, name, colour) in enumerate(lay.KEYS):
        if not name:
            continue
        x, z = lay.COLS[i % 5], lay.ROWS[i // 5]
        d = {"of": "printer", "parts": live[name], "at": at(x, case.lean(z), z)}
        d |= {"press": (0, 1.2 * c, -1.2 * s), "works": "lid_cover"} if name == "button_cover" else {"on": colour}
        controls[name] = d
    controls["lid_cover"] = {
        "of": "printer", "parts": parts["panel_cover"], "at": at((lay.HSEAM + lay.HX1) / 2, lay.HREAR - 2, lay.HTOP - 2), "name": "Motorized cover",
        "open": {"axis": (1, 0, 0), "deg": -50, "time": 2.4},
    }  # fmt: skip
    controls["door_forms"] = {
        "of": "printer", "parts": parts["panel_window"], "at": at(lay.DOOR[1], 0, (lay.DOOR[2] + lay.DOOR[3]) / 2), "name": "Forms window",
        "open": {"axis": (0, 0, 1), "deg": 95, "time": 0.8},
    }  # fmt: skip
    return {
        "groups": {"printer": body}, "glass": sheet, "ground": paint(m["black"]), "far": lambda: far(m), "controls": controls,
        "ao_size": {"printer": (2048, 2048)}, "under": 60, "far_size": 2048,
    }  # fmt: skip
