"""CONTROL DATA 501 Line Printer (1964): a drum printer of 1000 lines a minute and 136 columns, from the time of the CDC 6600. Stands on the floor.

Origin on the floor under the middle of the footprint, front -Y, millimetres. The cabinet is 1080 wide, 673 deep and 1298 high; the stacker stands
out 332 behind it. Measures and what they rest on: cdc501_layout.py and cdc501.sources.md.

How the paper travels: the unprinted fan-fold forms lie behind the front doors. The form climbs at the front, passes between the lower side of
the drum and the hammer bank, bends to the rear over the upper tractors and leaves through a slot under the top's rear edge. It lies on the
stacker with the print up.

The paper for a live printout is the node `paper`: the sheet from the slot over the stacker, 377.8 mm (14 7/8 in) wide, of its own material, blank
white. The page's code draws bars, holes, folds and text. The print faces up and is read by someone who stands in FRONT of the machine and looks to the
rear; from behind it is upside down. First UV set: u 0..1 from left to right of the print, which is left to right as seen from the front; glTF v = 0 at the
end that came out first (rear), v = 1 at the slot; v grows evenly with the length of the curve. cdc501.json gives the slot as `paper_out`.

Opens in near.glb: `door_left` and `door_right`, hinged at their outer edges.
"""

import math

import geo
import openable
import pipeline as pl
from machines import cdc501_art, paint, place
from machines import cdc501_case as case
from machines import cdc501_inside as inside
from machines import cdc501_layout as lay
from machines import cdc501_open as opened


def art(a):
    return cdc501_art.artwork(a, lay)


def materials(a):
    g = {"grain": a}
    out = {
        "light": pl.material("light", "#d8d3c5", 0.5, normal=0.25, **g),
        "dark": pl.material("dark", "#2c2d30", 0.5, normal=0.3, **g),
        "black": pl.material("black", "#0e0e10", 0.7),
        "metal": pl.material("metal", "#b4b6b6", 0.32, metal=0.7),
        "sheet": pl.material("sheet", "#ffffff", 0.6, tex=f"{a}/cdc501_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.9, tex=f"{a}/cdc501_decals.png", blend=True),
        "glass": pl.material("glass", "#ffffff", 0.16, tex=f"{a}/cdc501_glass.png", blend=True),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/cdc501_paper.png"),
    }
    out["glass"]["far"] = (0.006, 0.007, 0.009)  # the far version has it as plain dark paint
    return out


def paper(m):
    """The printed sheet on the stacker; Blender's v runs the other way from glTF's."""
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
    """({part: objects}, {lamp: objects}, materials) of the closed machine."""
    m = materials(a)
    ends, live = case.ends(m, arts)
    out = {
        "frame": [*case.frame(m, arts), *case.rear(m, arts), *inside.blocks(m, arts), *inside.heap(m, arts)],
        "door_left": case.door(m, arts, lay.LEFT),
        "door_right": case.door(m, arts, lay.RIGHT),
        "panel_lid": case.lid(m),
        "panel_ends": ends,
        "panel_left": case.side(m, False),
        "panel_right": case.side(m, True),
        "paper": [paper(m)],
        "supply": inside.supply(m, arts),
        "web": inside.web(m, arts),
        "web_up": inside.web_up(m, arts),
        "ribbon": inside.ribbon(m, arts, 0),
        "ribbon_inner": inside.ribbon(m, arts, 1),
        "drum": inside.drum(m, arts),
        "hammers": inside.hammers(m, arts),
        "tractor_left": inside.tractors(m, arts, False),
        "tractor_right": inside.tractors(m, arts, True),
        "reader": inside.reader(m, arts),
    }
    for part, obs in out.items():
        for o in obs:
            o["part"] = part  # cdc501_open.py sorts by it
    return out, live, m


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]  # a part like any other here
    return opened.kit(a, arts, openable.closed(kit, "printer", "paper"))


def far(m):
    """Cabinet, doors as one flat plane set back so far that the bake reaches frames and glass, plinth, stacker with its pile."""

    def box(x0, x1, y0, y1, z0, z1, mat):
        return case.span("f", x0, x1, y0, y1, z0, z1, mat, 0)

    body = box(0, lay.W, 0, lay.D, lay.Z0, lay.H, m["light"])
    geo.cut(body, [box(lay.PW, lay.W - lay.PW, -20, lay.DY + 12, 111, lay.HEAD, None)])
    x0, x1, z0, z1 = lay.SLOT
    geo.cut(body, [box(x0, x1, 640, 700, z0, z1, None)])
    px, py, pz = lay.PLINTH
    sx0, sx1, sz0, sz1 = lay.STACKER
    out = [body, box(px, lay.W - px, py, 640, pz, lay.Z0, m["dark"])]
    out.append(box(lay.POST[0], lay.POST[1], lay.POST[2], lay.DY + 14, 113, lay.HEAD - 1, m["dark"]))
    out.append(box(sx0, sx1, lay.D - 6, lay.DEEP, sz0, sz1, m["dark"]))
    out.append(box(lay.PX0, lay.PX1, *lay.PILE, m["sheet"]))
    x0, x1, z0, z1 = lay.PLATE
    out.append(box(x0, x1, -7.6, 4, z0, z1, m["sheet"]))
    for z in lay.ROWS:
        out.append(box(lay.COLS[0] - 20.6, lay.COLS[3] + 20.6, -6, 4, z - 13.8, z + 13.8, m["sheet"]))
    out += [box(x - 13, x + 13, y - 12, y + 40, 0, pz, m["dark"]) for x in (110, lay.W - 110) for y in (140, 560)]
    return place(out, lay.SHIFT)


def build(a, arts):
    parts, live, m = pieces(a, arts)
    sheet = parts.pop("paper")[0]
    body = [o for v in parts.values() for o in v] + inside.lining(m)
    place([*body, sheet], lay.SHIFT)
    controls = {}
    for i, (_, lamp) in enumerate(lay.KEYS):
        if lamp:
            controls[lamp] = {
                "of": "printer",
                "parts": live[lamp],
                "at": opened.at(lay.COLS[i % 4], -8.5, lay.ROWS[i // 4]),
                "on": lay.WHITE,
            }
    hx, hy = lay.HINGE
    for name, x, deg, word in (("door_left", hx, -lay.SWING, "Left"), ("door_right", lay.W - hx, lay.SWING, "Right")):
        controls[name] = {
            "of": "printer", "parts": parts[name], "at": opened.at(x, hy, 660), "name": f"{word} front door",
            "open": {"axis": (0, 0, 1), "deg": deg, "time": 1.0},
        }  # fmt: skip
    return {
        "groups": {"printer": body}, "glass": sheet, "ground": paint(m["black"]), "far": lambda: far(m), "controls": controls,
        "ao_size": {"printer": (2048, 2048)}, "under": 60, "far_size": 2048,
    }  # fmt: skip
