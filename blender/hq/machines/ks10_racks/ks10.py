"""DECSYSTEM-2020: the KS10 cabinet, a plain table beside it and the console cable. `ks10_racks` builds it;
this file is a part, not a machine of its own. Frame: floor z = 0, front -Y, x = 0 in the cabinet's middle,
millimetres. Sizes: sources.md. The table is ours, not DEC's: a user's VT52 stands on it.

How the cabinet comes apart (KS10-Based DECSYSTEM-2020 Installation Manual EK-0KS10-IN-001, 4.6):
0. take off the ground wire of each door.
1. panel_frontdoor: quarter turn with a hexagon key at the right, swings 110 degrees on its
   two sprung pins, then it lifts off.
2. panel_backdoor: the same from behind, 110 degrees; its hinge is on the same side of the room.
3. panel_left, panel_right: end panels, straight out sideways 180 mm.
The orange cap and header stay (how they are fixed is not shown in any picture).
"""

import commodore as cbm
import geo
from machines import paint, place
from machines.ks10_racks import case as ks10_case, live as ks10_racks_live, rear as ks10_rear

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

CAB = (0, 700, 0)  # the cabinet's own origin (middle of its door's face, on the floor)
TABLE = (595.0, 1495.0, 650.0, 1550.0, 730.0)  # x from, to, y front, rear, height: clear of the opened end panel
JOINT = (2262.0, 1380.0, 7.2)  # face of the plug on the LA36's own cord (la36_mech.cords), the LA36 standing at (2000, 955)


def put(p):
    return tuple(q + c for q, c in zip(p, CAB, strict=True))


def dark_slots(mat):
    """Far bake only (build.py calls `far` after the near model is written): black sheets close behind both
    doors, as the bake looks 40 mm deep at most and would paint the empty slots over with the door's colour."""
    ob = bpy.data.objects["cabinet"]
    ob.data.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    back = ob.matrix_basis.inverted()
    for y, z0, z1, s in ((6, 636, 763, 1), (756, 90, 1480, -1)):
        q = [put((s * x, y, z)) for x, z in ((-315, z0), (315, z0), (315, z1), (-315, z1))]
        bm.faces.new([bm.verts.new(back @ geo.Vector(p)) for p in q]).material_index = len(ob.data.materials) - 1
    bm.to_mesh(ob.data)
    bm.free()


def slots(mat):
    """Far version: each slot its own strip just in front of the door, so that every one is baked equally
    dark; a strip in the door's colour covers the bridge between two rows."""
    out = []

    def sheet(x0, x1, z0, z1, y, s):
        out.append(geo.face("f", [(s * x0, y, z0), (s * x1, y, z0), (s * x1, y, z1), (s * x0, y, z1)], (0, -s, 0), mat))

    for rows, y, s in ((ks10_case.FRONT_ROWS, -0.6, 1), (ks10_case.BACK_ROWS, 762.6, -1)):
        rows = sorted(rows)
        for low, high in zip(rows[::2], rows[1::2], strict=True):
            for x in low[2]:
                if s > 0 or low[0] < 1300 or x < 234:  # not under the card
                    sheet(x - 3.4, x + 3.4, low[0] + 1, high[1] - 1, y, s)
            sheet(low[2][0] - 5, low[2][-1] + 5, low[1] - 0.6, high[0] + 0.6, y - s * 0.5, s)
    return out


def table(top, leg, fine=True):
    """A neutral office table: laminate top, square steel legs, rails under the top."""
    x0, x1, y0, y1, h = TABLE
    b = ks10_case.sh.box
    r = (3.0, 2) if fine else (0, 1)
    out = [b("top", x0, x1, y0, y1, h - 26, h, top, *r)]
    for x in (x0 + 25, x1 - 65):
        for y in (y0 + 25, y1 - 65):
            out.append(b("leg", x, x + 40, y, y + 40, 6 if fine else 0, h - 26, leg, *((2.0, 1) if fine else (0, 1))))
            if fine:
                out.append(b("glide", x + 4, x + 36, y + 4, y + 36, 0, 6, leg))
    for y in (y0 + 32, y1 - 58):
        out.append(b("rail", x0 + 64, x1 - 64, y, y + 26, h - 72, h - 26, leg))
    for x in (x0 + 32, x1 - 58):
        out.append(b("rail", x, x + 26, y0 + 64, y1 - 64, h - 72, h - 26, leg))
    return out


def cabinet(a, arts):
    """The cabinet, the table and the console cable, whose far end takes the plug of the LA36's cord."""
    m = ks10_case.materials(a, arts)
    front, back = ks10_case.front_door(m), ks10_case.back_door(m, arts)
    left, right = [ks10_case.end_panel(m, -1)], [ks10_case.end_panel(m, 1)]
    cab = [*ks10_case.cap(m), *ks10_case.header(m, arts), *ks10_case.frame(m, arts), *ks10_case.feet(m),
           *ks10_rear.transition(m, arts), *ks10_rear.control(m, arts)]  # fmt: skip
    k = m["dark"]
    cab += ks10_racks_live.inside(arts, a)  # behind the front door
    cab += [geo.box("fill_cages", (440, 330, 900), (-60, 455, 320), k, 0),
            geo.box("fill_side", (0.6, 630, 1400), (-329.2, 385, 100), k, 0), geo.box("fill_side", (0.6, 630, 1400), (329.2, 385, 100), k, 0),
            geo.box("fill_lid", (640, 650, 2), (0, 400, 1503), k, 0), geo.box("fill_top", (640, 200, 142), (0, 400, 1318), k, 0),
            geo.box("fill_shaft", (150, 618, 1), (246, 381, 91), k, 0)]  # the cable space has no floor: lit ground showed through the rear slots  # fmt: skip
    desk = table(m["table"], m["char"])
    line = ks10_rear.cable(m, CAB, JOINT, TABLE[3])
    for g in (front, back, left, right, cab):
        place(g, CAB)
    ks10_racks_live.one_sheet(front, arts, a, CAB[1])
    for g in (front, back, left, right, cab, line, desk):
        cbm.swatch(g, arts["flat"], m["plain"])

    def far():
        dark_slots(m["dark"])
        c = m["cream"]
        b = ks10_case.sh.box
        x, w = ks10_case.IN, ks10_case.W / 2
        obs = []
        for s in (-1, 1):
            r = [geo.yz(geo.rrect(762 - 2 * i, 1464 - 2 * i, 34, 2, 381, 792), s * q) for i, q in ((8, w), (0, w - 8), (0, x))]
            obs.append(geo.loft("f", r, c))
            obs += [b("f", *sorted((s * 298, s * 340)), 2, 42, 0, 76, c), b("f", *sorted((s * 312, s * 344)), 42, 716, 44, 90, c),
                    b("f", *sorted((s * 205, s * 240)), 62, 130, 3, 85, c), b("f", *sorted((s * 205, s * 240)), 634, 702, 3, 85, c),
                    b("f", *sorted((s * 258, s * 296)), 694, 731, 0, 76, c)]  # fmt: skip
        # the doors run on over the joints at their sides, which the bake paints dark
        obs += [b("f", -327, 327, 0, 25, 82, 1324, c), b("f", -327, 327, 737, 762, 79, 1498, c), b("f", -326, 326, 25, 737, 88, 1332, c),
                b("f", -328, -314, 26, 60, 1332, 1467, c), b("f", -328, 142, 47, 737, 1332, 1467, c), b("f", 142, 328, 26, 737, 1332, 1467, c), b("f", -326, 326, 14, 752, 1470, 1522, c)]  # fmt: skip
        obs += slots(c)
        return [*place(obs, CAB), *table(c, c, False)]

    of = {"of": "cabinet"}
    panels = {
        "panel_frontdoor": {**of, "parts": front, "pivot": put((*ks10_case.PIN, 700)), "axis": (0, 0, 1), "deg": -110, "order": 1},
        "panel_backdoor": {**of, "parts": back, "pivot": put((-ks10_case.KNUCKLE[0], ks10_case.D - ks10_case.KNUCKLE[1], 790)), "axis": (0, 0, 1), "deg": 110, "order": 2},
        "panel_left": {**of, "parts": left, "pivot": put((-340, 381, 790)), "move": (-180, 0, 0), "order": 3},
        "panel_right": {**of, "parts": right, "pivot": put((340, 381, 790)), "move": (180, 0, 0), "order": 3},
    }
    return {
        "groups": {"cabinet": cab, "table": desk, "cables": line}, "panels": panels, "far": far,
        "controls": ks10_racks_live.controls(cab, front, put((*ks10_case.PIN, 700))), "ground": paint(m["cream"]),
        "bays": {"cabinet_low": (put((-278, 70, 320)), put((160, 660, 1180))), "cabinet_top": (put((-320, 100, 1340)), put((320, 660, 1460)))},
        "ao_size": {"cabinet": (2048, 2048), "cables": (1024, 1024), "table": (512, 512)}, "far_size": 2048,
    }  # fmt: skip
