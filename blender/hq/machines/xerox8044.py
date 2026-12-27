"""Laser printer of the Xerox 8044 Print Server (Xerox 8000 Network System, 1981-82), first build with the output bin inside the left side.

Origin on the floor under the middle of the footprint, front -Y, millimetres. 560 wide, 660 deep, 910 high. Measures and what they rest
on: xerox8044_layout.py and xerox8044.sources.md. The print server was three units: this printer, a processor in a box like the Star's and
a terminal. Only the printer is modelled.

The paper for a live printout is the node `paper`: one US Letter sheet, 215.9 x 279.4 mm, face up in the output bin, blank white, of its own
material. The operator's text has letterhead lie in the cassette face down with its head to the rear and its holes to the right, so a sheet
runs long edge first and comes out of the machine to the left (-X) with the page's LEFT edge ahead; the page's top points to the rear.
First UV set: u = 0 at the page's left (outermost) edge, u = 1 at its right; glTF v = 0 at the page's top (rear), v = 1 at its bottom.
xerox8044.json gives the edge that leaves the exit slot last as `paper_out`.
"""

import math

import geo
import openable
import pipeline as pl
from machines import paint, xerox8044_art
from machines import xerox8044_case as case
from machines import xerox8044_inside as inside
from machines import xerox8044_layout as lay
from machines import xerox8044_open as opened


def art(a):
    return xerox8044_art.artwork(a, lay)


def materials(a):
    return {
        "case": pl.material("case", "#d2c6ae", 0.56, grain=a, normal=0.7),
        "sheet": pl.material("sheet", "#ffffff", 0.55, tex=f"{a}/x44_sheet.png"),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/x44_paper.png"),
        "dark": pl.material("dark", "#121212", 0.7),
    }


def paper(m):
    """The printed sheet; Blender's v runs the other way from glTF's."""
    (x0, z0), (x1, z1) = lay.sheet()
    h = lay.PAPER[1] / 2
    ya, yb = lay.SHEET_Y - h, lay.SHEET_Y + h
    n = 8
    verts, faces = [], []
    for i in range(n + 1):  # a sheet of paper lies with a slight bow
        t = i / n
        z = z0 + (z1 - z0) * t + 2.2 * math.sin(math.pi * t)
        x = x0 + (x1 - x0) * t
        verts += [(x, ya, z), (x, yb, z)]
    for i in range(n):
        faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = geo.bpy.data.meshes.new("paper")
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="art").data
    for f in me.polygons:
        for li in f.loop_indices:
            v = me.loops[li].vertex_index
            uv[li].uv = (v // 2 / n, v % 2)
    me.materials.append(m["paper"])
    ob = geo.bpy.data.objects.new("paper", me)
    geo.bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(60))
    return ob


def pieces(a, arts):
    """({part: objects}, {lamp: objects}, materials): what a visitor sees of the closed machine."""
    m = materials(a)
    lid, live = case.top(m, arts)
    out = {
        "frame": [*case.frontplate(m, arts), *case.base(m, arts), *case.cables(m)],
        "panel_top": lid,
        "panel_front": case.door(m, arts),
        "panel_left": case.left(m, arts),
        "panel_right": case.right(m, arts),
        "panel_rear": case.rear(m, arts),
        "cassette_1": case.cassette(m, arts, 0),
        "cassette_2": case.cassette(m, arts, 1),
        "fills": [*case.fills(m, arts), *inside.closed_engine(m, arts)],
    }
    for part, obs in out.items():
        for o in obs:
            o["part"] = part  # xerox8044_open.py sorts by it
    return out, live, m


def open_art(a):
    return {}


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]  # a part like any other here
    return opened.kit(a, arts, openable.closed(kit, "printer", "paper"))


def far(m, arts):
    """Covers with real recesses for front and bin; the printed sheet carries the colours."""
    W, D = lay.W, lay.D
    s = case.slab
    body = s("f", (-W, W), (-D, lay.REAR_Y[1]), (lay.Z0, lay.DOOR_TOP), m["case"])
    rw, r0, r1 = lay.RECESS
    fw, f0, f1 = lay.FLOOR
    ring = [
        geo.xz(geo.rrect(2 * w, b - a, r, 2, 0, (a + b) / 2), y)
        for w, a, b, r, y in ((rw + 3, r0 - 3, r1 + 3, 24, -D - 1), (fw, f0, f1, 10, lay.DEEP))
    ]
    geo.cut(body, [geo.loft("c", ring, None)])
    y0, y1, z0, z1 = lay.OPENING
    ex = lay.EXIT
    hole = [
        (-W - 5, z0),
        (lay.RAMP[1][0], lay.RAMP[1][1]),
        (lay.RAMP[1][0], lay.tray(lay.RAMP[1][0]) - 4),
        (ex, lay.tray(ex)),
        (ex, z1),
        (-W - 5, z1),
    ]
    geo.cut(body, [geo.prism("c", hole, "y", y0, y1, None)])
    prof = [(-D, lay.LID), (D, lay.LID), (D, lay.H), (lay.RIDGE, lay.H), (-D, lay.LIP)]
    out = [body, geo.prism("f", prof, "x", -W, W, m["case"])]
    out.append(s("f", (-W + 4, W - 4), (-D + 5, D - 12), (lay.DOOR_TOP - 1, lay.LID + 1), m["dark"]))
    out += [s("f", (x - 22, x + 22), (y - 20, y + 20), (4, lay.Z0 + 1), m["dark"]) for x, y in lay.CASTERS]
    k = case.Kit(arts)
    f = k.at()._add([(x, lay.DEEP - 0.5, z) for x, z in ((-fw, f0), (fw, f0), (fw, f1), (-fw, f1))])
    k.poly([f, f + 1, f + 2, f + 3], "red")
    f = k._add([(x, lay.DEEP - 1.0, z) for x, z in lay.HOLE])
    k.poly([f + i for i in range(len(lay.HOLE))], "bindark")
    for (x0, x1, a, b), *_ in lay.TRAYS:
        case.plate(k, (x0, x1), (lay.TRAY_Y[0], lay.DEEP), (a, b), "red")
        p, q, c, d = lay.TAB
        k.at()
        f = k._add([(x0 + x, lay.TRAY_Y[0] - 0.6, a + z) for x, z in ((p, c), (q, c), (q, d), (p, d))])
        k.poly([f, f + 1, f + 2, f + 3], "redlow")
    x0, x1, y, z, t = lay.LEVER
    case.plate(k, (x0, x1), (y, lay.DEEP), (z, z + t), "lever")
    x0, x1, a, b = lay.STRIP
    k.at().quad([(x0, -D - 0.6, a), (x1, -D - 0.6, a), (x1, -D - 0.6, b), (x0, -D - 0.6, b)], "strip")
    _, x, p, w, a, b = lay.GRILLE
    k.at()
    ya, yb = -D + 8.5, lay.DEEP - 10  # the grille as one dark field in the slope
    f = k._add([(-182, yb, a), (184, yb, a), (184, ya, b), (-182, ya, b)])
    k.poly([f, f + 1, f + 2, f + 3], "strip")
    x0, x1, a, b = lay.CONSOLE
    f = k._add(
        [
            (x0, a, lay.slope(a) + 0.8),
            (x1, a, lay.slope(a) + 0.8),
            (x1, b, lay.slope(b) + 0.8),
            (x0, b, lay.slope(b) + 0.8),
        ]
    )
    k.poly([f, f + 1, f + 2, f + 3], "console")
    dark = [lay.WINDOW, *[(x - 7.8, x + 7.8, y - 7.8, y + 7.8) for x, y in lay.KEYS.values()]]
    for i, (x0, x1, a, b) in enumerate(dark):
        f = k._add(
            [
                (x0, a, lay.slope(a) + 1.6),
                (x1, a, lay.slope(a) + 1.6),
                (x1, b, lay.slope(b) + 1.6),
                (x0, b, lay.slope(b) + 1.6),
            ]
        )
        k.poly([f, f + 1, f + 2, f + 3], "keyface" if i else "window")
    x0, x1, a, b = lay.CARDS
    f = k._add(
        [(x0, a, lay.slope(a)), (x1, a, lay.slope(a)), (x1, b, lay.slope(b)), (x0, b, lay.slope(b))]
        + [(x, y, lay.slope(y) + 7) for x, y in ((x0, a), (x1, a), (x1, b), (x0, b))]
    )
    k.poly([f + 4, f + 5, f + 6, f + 7], "flip")
    for i in range(4):
        j = (i + 1) % 4
        k.poly([f + i, f + j, f + 4 + j, f + 4 + i], "fliplow")
    x0, ex = lay.EDGE[0], lay.EXIT
    a, b = lay.tray(x0), lay.tray(ex)
    case.bar(k.at(), [(x0, a - 3), (ex + 1, b - 3), (ex + 1, b), (x0, a)], y0, y1, "binbrown")
    f = k._add([(ex - 0.6, y, z) for y, z in ((y1, b), (y0, b), (y0, z1), (y1, z1))])
    k.poly([f, f + 1, f + 2, f + 3], "bindark")
    x0, x1, a, b = lay.MESH
    y = lay.REAR_Y[1] + 0.5
    f = k._add([(x1, y, a), (x0, y, a), (x0, y, b), (x1, y, b)])
    k.poly([f, f + 1, f + 2, f + 3], "strip")
    out.append(k.make("f", m["sheet"]))
    return out


def build(a, arts):
    parts, live, m = pieces(a, arts)
    sheet = paper(m)
    body = [o for v in parts.values() for o in v]
    controls = {}
    for name, (x, y) in lay.LAMPS.items():
        controls[name] = {"of": "printer", "parts": live[name], "at": (x, y, lay.slope(y)), "on": "#ff3a24"}
    x0, x1, y0, y1 = lay.WINDOW
    y = (y0 + y1) / 2
    controls["lamp_warming"] = {
        "of": "printer",
        "parts": live["lamp_warming"],
        "at": ((x0 + x1) / 2, y, lay.slope(y)),
        "on": "#ff3a24",
    }
    controls["door_front"] = {
        "of": "printer", "parts": parts["panel_front"], "at": (-lay.W, -lay.D, 440), "name": "Front door", "open": {"axis": (0, 0, 1), "deg": -100, "time": 0.9},
    }  # fmt: skip
    for i, name in enumerate(("tray_paper", "tray_paper2")):
        (tx0, tx1, tz0, tz1), p, q = lay.TRAYS[i]
        controls[name] = {
            "of": "printer", "parts": parts[f"cassette_{i + 1}"], "at": ((tx0 + tx1) / 2, lay.TRAY_Y[0], (tz0 + tz1) / 2),
            "name": f"Paper cassette, {p} 1/2 by {q} inches", "open": {"move": (0, -(250 - 40 * i), 0), "time": 0.9}, "behind": "door_front",
        }  # fmt: skip
    return {
        "groups": {"printer": body}, "glass": sheet, "ground": paint(m["dark"]), "far": lambda: far(m, arts), "controls": controls,
        "ao_size": {"printer": (2048, 2048)}, "under": 60, "far_size": 2048,
    }  # fmt: skip
