"""DEC VT52 DECscope. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it comes apart (VT52 maintenance manual; the machine of the reference pictures):
0. switch off, pull the mains cord.
1. panel_access: the right lid lifts straight off its ribs.
2. panel_top: the left lid with the slots over its edge lifts straight up.
3. panel_back: loosen four hex screws in keyholes, push the louvred sheet up and pull it back.
"""

import geo
from machines import paint, place
from machines.vt52 import art as vt52_art, case as vt52_case, keys as vt52_keys, rear as vt52_rear

AT = (0, -345, 0)


def art(a):
    return vt52_art.artwork(a)


def shift(box):
    return tuple(tuple(p + q for p, q in zip(c, AT, strict=True)) for c in box)


def build(a, arts):
    m = vt52_case.materials(a)
    housing, left, right = vt52_case.shell(m)
    funnel, _ = vt52_case.funnel(m)
    glass, edge = vt52_case.tube(m)
    dark = m["void"]
    core = [geo.box("fill_core", (424, 312, 268), (0, 421, 40), dark, 0),
            geo.prism("fill_front", [(158, 60), (262, 60), (262, 330), (212, 330)], "x", 57, 218, dark),
            geo.prism("fill_slots", [(187, 343), (183, 349), (186, 356.2), (585, 356.2), (585, 343)], "x", -219, 219, dark),
            # behind the slots over the screen lies the cream moulding, only those over the copier bay look into the dark
            geo.prism("fill_slots", [(186.6, 343), (182.6, 349), (185.6, 356.2), (187, 356.2), (188, 343)], "x", -219, 41, m["case"]),
            geo.box("fill_seam", (3.4, 398, 0.6), (vt52_case.SEAM_X, 390, 357.4), m["case"], 0),  # floor of the joint between the lids
            geo.box("fill_dark", (456, 3, 58), (0, 262.5, 286), dark, 0),  # behind the holes of the ceiling
            geo.box("fill_dark", (3, 78, 45), (-227.5, 223, 297), dark, 0),
            geo.prism("fill_edge", [(190, 338), (190, 341), (585, 341), (585, 338)], "x", -230, -205, dark),
            geo.loft("fill_back", [[geo.Vector((s * (224 - (z - 125) * 0.08), y, z)) for y, z in ((560, 125), (676, 125), (605, 338), (560, 338))] for s in (-1, 1)], dark)]  # fmt: skip
    fixed = [*housing, *funnel, edge, vt52_case.floor_print(m, arts), vt52_case.notch(m), *vt52_case.paper(m), *vt52_case.key_panel(m, arts),
             *vt52_rear.switches(m, arts), vt52_rear.type_plate(m, arts), *vt52_rear.lever(m), *vt52_rear.base(m),
             *vt52_rear.underside(m, arts), *core]  # fmt: skip
    back = vt52_rear.back(m)
    keys = vt52_keys.keys(m, arts)
    cables = vt52_rear.cords(m)
    place([*fixed, left, right, *back, *keys, *cables, glass], AT)

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c = m["case"]
        ob = vt52_case.body("f", 0.0, c, fine=False)
        pts = [(-222, 0.4), (49, 0.4), (47.6, vt52_case.V340), (-219, vt52_case.V340)]
        end = [(-209, 33), (39, 33), (39, 210), (-209, 210)]
        rec = geo.loft("s", [geo.xz(pts, -0.8), geo.xz(pts, 0), geo.xz(end, 76), geo.xz(end, 86)], None)
        for v in rec.data.vertices:
            if v.co.z < 1:
                v.co.z = vt52_case.FLOOR_K * v.co.y + 0.5
        geo.cut(ob, [vt52_case.lean(rec)], c)
        low = geo.loft("f", vt52_rear.base_loops(0)[1::2], c)
        u = 19.05
        rows = []
        for x0, x1, r in ((-224.6, 80.3, 1), (-224.6, 70.8, 2), (-229.3, 75.5, 3), (-229.3, 75.5, 4), (-176.4, -5, 5)):
            rows.append((x0, x1, r))
        rows += [(92.7, 168.9, r) for r in range(1, 6)]
        tops = []
        for x0, x1, r in rows:
            y = -(r - 1) * u
            lo = [geo.Vector((x, y + d, -1.2)) for x, d in ((x0, -9.1), (x1, -9.1), (x1, 9.1), (x0, 9.1))]
            hi = [geo.Vector((x, y + d, 9)) for x, d in ((x0 + 3, -5), (x1 - 3, -5), (x1 - 3, 7.5), (x0 + 3, 7.5))]
            tops.append(vt52_keys.lay(geo.loft("f", [lo, hi], c)))
        ledge = vt52_case.lean(geo.box("f", (169, 19, 5), (146, -9, 11.6), c, 0))
        feet = [geo.box("f", (20, 20, 17), (x, y, 0), c, 0) for x, y in vt52_rear.FEET]
        return place([ob, low, *tops, ledge, *feet], AT)

    room = ((-205, 275, 40), (205, 570, 325))
    return {
        "groups": {"terminal": fixed, "keyboard": keys, "cables": cables},
        "panels": {
            "panel_access": {"of": "terminal", "parts": [right], "pivot": (146, 86, 360), "move": (0, 0, 260), "order": 1},
            "panel_top": {"of": "terminal", "parts": [left], "pivot": (-90, 43, 360), "move": (0, 0, 200), "order": 2},
            "panel_back": {"of": "terminal", "parts": back, "pivot": (0, 300, 230), "move": (0, 170, 0), "order": 3},
        },
        "bays": {"terminal": shift(room)},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (),
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.vt52.open import open_art, open_kit  # noqa: E402,F401
