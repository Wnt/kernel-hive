"""Honeywell DPS 8/70M (Multics), the "freestanding single system module" of the System Manual 58009906: I/O multiplexer, main
memory unit with system controller, and CPU, three cabinets in a row. Desk frame: origin on the floor in the middle of the row,
front -Y, millimetres. A cabinet is 1030 x 826 x 1854 with its two end panels of 33, as the Site Preparation Manual DU34-00 gives for
CPU68LA, IOM and MMU; the row is 2958. All other measures are solved from six photos, to that height (dps8_racks.sources.md).

The terminal is a machine of its own, `dps8` (see "with" in the .json). A plain desk left of the row carries it. There is no screen.

How it opens (section A-A of the CPU Installation Manual 58009917, figure 3-4):
1. panel_<unit>_front_left / _front_right: each front door turns about a pin 18 mm before its outer edge, 90 degrees between two
   cabinets, 115 at the ends of the row. The left one is unlatched and opens first, as the right one laps behind it; the unit's configuration panel hangs on it.
2. panel_<unit>_rear_left / _rear_right: the same from behind (left and right as seen from the front).
3. panel_end_left, panel_end_right: the louvred end panels come off sideways, 250 mm (ESTIMATE: no picture shows how).
The roof stays on. Only what the open doors show is modelled inside; the room between is an empty bay.
"""

import commodore as cbm
import geo
import pipeline as pl
from machines import dps8_racks_art as print_art
from machines import dps8_racks_case as case
from machines import dps8_racks_inside as inside
from machines import dps8_racks_layout as lay
from machines import dps8_racks_live as live
from machines import paint, place
from machines.dps8_racks_inside_art import open_art
from machines.dps8_racks_open import open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

try:
    import bpy
except ImportError:
    bpy = None

MID = -lay.D / 2


def art(a):
    return print_art.artwork(a)


DESK = (-2338.0, -1003.0, 1200.0, 850.0, 720.0)  # centre x and y, width, depth, height: for the terminal, all ESTIMATE


def desk(m, top="white", legs="frame", plain=False):
    """A plain white table beside the row (one stands before it in front-06; its legs are not in the picture)."""
    x, y, w, d, h = DESK
    r = 0 if plain else 3
    out = [geo.box("desktop", (w, d, 28), (x, y, h - 28), m[top], r, 2)]
    for s in (-1, 1):
        cx = x + s * (w / 2 - 60)
        out.append(geo.box("foot", (40, d - 60, 28), (cx, y, 0), m[legs], r, 1))
        out.append(geo.box("post", (30, 60, h - 56), (cx, y, 28), m[legs], r, 1))
        out.append(geo.box("arm", (30, d - 160, 24), (cx, y, h - 52), m[legs], r, 1))
    out.append(geo.box("rail", (w - 150, 20, 60), (x, y, h - 120), m[legs], r, 1))
    return out


def far_signs(ob, mat, uv):
    """The far version's second draw. bake_far makes one material at about 2.5 mm a pixel, too coarse for the strips and the gaps
    between the doors: those, and all that is simply black, sample a sheet of their own. The kit has no place for such a part, so
    it travels as `glass`: an empty mesh until the near file has been written, and left out of the bake."""
    verts, faces, uvs = [], [], []

    def quad(pts, r):
        faces.append(range(len(verts), len(verts) + len(pts)))
        verts.extend(pts)
        uvs.extend([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])][: len(pts)])

    black = uv["black"]
    p0, p1 = lay.PLATE

    def upright(x0, x1, z0, z1, y, r, back=False):  # y in cabinet terms, seen from the front or from behind
        c = [(x0, y + MID, z0), (x1, y + MID, z0), (x1, y + MID, z1), (x0, y + MID, z1)]
        quad([c[1], c[0], c[3], c[2]] if back else c, r)

    def box(x0, x1, y0, y1, z0, z1, ends=True):
        c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4):
            (a, b), (d, e) = c[i], c[(i + 1) % 4]
            quad([(a, b, z0), (d, e, z0), (d, e, z1), (a, b, z1)], black)
        if ends:
            quad([(*p, z1) for p in c], black)
            quad([(*p, z0) for p in reversed(c)], black)

    for unit, x, _, _ in lay.CABINETS:
        upright(x - p1 - 2.5, x - p0 + 2.5, *lay.STRIP, -4, uv[unit + "0"])
        upright(x + p0 - 2.5, x + p1 + 2.5, *lay.STRIP, -4, uv[unit + "1"])
        for s in (-1, 1):
            c = x + s * (lay.HALF - 20)
            for y0, y1 in ((-27 + MID, 2 + MID), (lay.D - 2 + MID, lay.D + 27 + MID)):
                for z in (124, 1797):
                    box(c - 9, c + 9, y0, y1, z, z + 20)
            for y in (lay.PAD[1] + MID, lay.D - lay.PAD[1] + MID):
                c = x + s * lay.PAD[0]
                box(c - 6, c + 6, y - 6, y + 6, 9, 127, False)
                ring = [(c + 18.5 * q, y + 18.5 * r) for q, r in case.unit(6)]
                for i in range(6):
                    (a, b), (d, e) = ring[i], ring[(i + 1) % 6]
                    quad([(a, b, 0), (d, e, 0), (d, e, 9), (a, b, 9)], black)
                quad([(*p, 9) for p in (ring[0], ring[1], ring[2], ring[3])], black)
                quad([(*p, 9) for p in (ring[3], ring[4], ring[5], ring[0])], black)
    x = lay.PITCH
    upright(x + p0, x + p1, *lay.BLUE, -3, uv["blue"])
    for i in range(1, 6):
        x, w = -1.5 * lay.PITCH + i * lay.HALF, 3.2 if i % 2 else 5.0  # a little over true width, to show from afar
        upright(x - w, x + w, *lay.DOOR[2:4], -1.5, black)
        upright(x - w, x + w, *lay.DOOR[2:4], lay.D + 1.5, black, True)
    me = ob.data
    me.from_pydata(verts, [], [list(f) for f in faces])
    layer = me.uv_layers.get("art") or me.uv_layers.new(name="art")
    layer.data.foreach_set("uv", [c for p in uvs for c in p])
    me.materials.clear()
    me.materials.append(mat)
    ob.hide_render = True


def far_solids(m):
    k, w = m["white"], 1.5 * lay.PITCH
    f, b, h = lay.TRIM, lay.D - lay.TRIM, lay.H
    e = w + lay.END
    lo, hi = lay.DOOR[2:4]
    s = case.Sheet(lambda x, y, z: case.Vector((x, y, z)))

    def quad(ax, at, u0, u1, v0, v1, o):  # at right angles to axis ax; hidden faces are left out, they would eat the bake
        c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        out = tuple(o if i == ax else 0 for i in range(3))
        s.add([tuple(at if i == ax else p[i - (i > ax)] for i in range(3)) for p in c], out)

    for y, t, o in ((0, f, -1), (lay.D, b, 1)):
        quad(1, y, -w, w, lo, hi, o)  # doors; gaps of a few pixels come from the bake, faces for them bake badly
        quad(1, t, -e, e, hi, h, o)  # trims and the edges of the end panels
        quad(1, t, -e, e, lay.FOOT, lo, o)
        for x in (-1, 1):
            quad(1, t, *sorted((x * w, x * e)), lo, hi, o)
        quad(2, hi, -w, w, *sorted((y, t)), 1)
        quad(2, lo, -w, w, *sorted((y, t)), -1)
        for x in (-w, w):
            quad(0, x, *sorted((y, t)), lo, hi, 1 if x > 0 else -1)
    quad(2, h, -e, e, f, b, 1)
    for x in (-e, e):
        quad(0, x, f, b, lay.FOOT, h, 1 if x > 0 else -1)
    out = [s.build("f", k)]
    for _, x, _, _ in lay.CABINETS:
        for s in (-1, 1):
            for y in (lay.CASTOR[1], lay.D - lay.CASTOR[1]):
                c = x + s * lay.CASTOR[0]
                out.append(geo.cylinder("f", 38.5, c - 17, c + 17, "x", k, (y + 14, 38.5), 10))
    return place(out, (0, MID, 0)) + desk({"k": k}, "k", "k", True)


def build(a, arts, opened=False):
    """`opened`: for the machine that comes apart, whose doors keep their own paints and which has no controls."""
    m = case.materials(a)
    groups, panels, bays = {}, {}, {}
    for i, (unit, x, word, number) in enumerate(lay.CABINETS):
        fixed = case.chassis(m) + case.top(m) + inside.fronts(m, arts, 70 + i, unit) + inside.rears(m, arts) + inside.fill(m, x) + ([] if opened else live.power_lamps(m))
        box_left, box_right = inside.door_boxes(m, arts, unit)
        doors = {
            ("front", -1): case.door(m, -1) + case.strip(m, arts, -1, word, number) + box_left,
            ("front", 1): case.door(m, 1) + case.strip(m, arts, 1, word, number) + box_right + (case.badge(m) if unit == "cpu" else []),
            ("rear", -1): case.door(m, -1, True), ("rear", 1): case.door(m, 1, True),
        }  # fmt: skip
        for obs in (fixed, *doors.values()):
            cbm.swatch([o for o in obs if o.name.split(".")[0] in case.INKED], arts["flat"], m["lettering"])
            cbm.swatch(obs, arts["flat"], m["print"])
            if obs in (doors["front", -1], doors["front", 1]) and not opened:
                live.one_sheet(obs, a, arts["flat"], obs is doors["front", -1] or unit != "cpu")
            place(obs, (x, MID, 0))
        for (face, s), obs in doors.items():
            outer = x and (x > 0) == (s > 0)
            turn = (115 if outer else 90) * s * (1 if face == "front" else -1)
            y = -18 if face == "front" else lay.D + 18
            panels[f"panel_{unit}_{face}_{'left' if s < 0 else 'right'}"] = {
                "of": unit, "parts": obs, "pivot": (x + s * (lay.HALF - 20), y + MID, 900), "axis": (0, 0, 1), "deg": turn, "order": (1 if face == "front" else 3) + (s > 0)}  # fmt: skip
        groups[unit] = fixed
        bays[unit] = ((x - 427, 215 + MID, 200), (x + 427, 636 + MID, 1737))
    for s, unit, n in ((-1, "iom", "left"), (1, "cpu", "right")):
        obs = place(case.end_panel(m, s), (s * lay.PITCH, MID, 0))
        panels[f"panel_end_{n}"] = {"of": unit, "parts": obs, "pivot": (s * 1.5 * lay.PITCH, 0, 900), "move": (s * 250, 0, 0), "order": 5}
    groups["desk"] = desk(m)
    signs = bpy.data.objects.new("signs", bpy.data.meshes.new("signs"))  # empty in near and case, see far_signs
    bpy.context.collection.objects.link(signs)
    sheet = pl.material("dr_signs", "#ffffff", 0.9, tex=f"{a}/dps8_racks_signs.png")
    return {
        "groups": groups, "glass": signs, "panels": panels, "bays": bays, "ground": paint(m["door"]), "far": lambda: far_signs(signs, sheet, arts["signs"]) or far_solids(m), "far_size": 2048,
        "controls": {} if opened else live.controls(groups, panels), "ao_size": {u: (512, 512) if u == "desk" else (2048, 2048) for u in groups},
    }  # fmt: skip
