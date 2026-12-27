"""Acorn BBC Micro Model B with a Microvitec Cub 653, for the station bbcmicro; armeval.py builds on it.
Desk set: computer, monitor, RGB lead, two mains cords. Without a disc drive; the ARM
Evaluation System with its box is armeval.py. Every size and its source is in bbc.sources.md; the case is in
bbc_case.py, the monitor and leads in bbc_cub.py, the printed matter in bbc_art.py.

How the case opens (Service Manual 1.4):
  1. four fixing screws come out, two in the upper corners of the rear label and two in
     the front corners of the recess underneath (some prints mark them FIX); they stay in the model with the lower case.
  2. panel_lid, with key panel, clear strip and speaker slots, lifts straight up, 180 mm.
The keyboard, lamps and all connectors stay with the lower case. The room for the main board
is bay "computer"; the power unit's place on the left (seen from the front) is not in it.
"""

import math

import geo
import pipeline as pl
from commodore import paint as paint_faces
from commodore import swatch
from machines import bbc_art as prints
from machines import bbc_case as case
from machines import bbc_cub as cub
from machines import paint, place

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

U = 19.05
AT_PC, AT_MON = (0, -330, 8), (0, 128, 14)
ESC = -129.05  # x of the ESCAPE key's middle
EDGE = 115.3 / case.COS  # upper edge of the number row, measured up the slope
SKIRT, TOP_Z, BACK = -3.5, 9.0, 0.7


def key_list():
    """x: middle in key units from ESCAPE; row 0 is the red row."""
    out = []

    def row(r, x, ents, tone="k"):
        for e in ents:
            label, w, t = e if isinstance(e, tuple) else (e, 1, tone)
            out.append({"x": x + w / 2, "row": r, "w": w * U, "label": label, "tone": t})
            x += w

    row(0, 1.75, [f"f{i}" for i in range(10)], "r")
    row(0, 11.75, ["BREAK"])
    cur = lambda s: (s, 1, "b")  # noqa: E731
    row(1, -0.5, ["ESCAPE", "!1", '"2', "#3", "$4", "%5", "&6", "'7", "(8", ")9", "0", "=-", "~^", "|\\", cur("left"), cur("right")])
    row(2, -0.5, [("TAB", 1.5, "k"), *"QWERTYUIOP@", "{[", "£_", cur("up"), cur("down")])
    row(3, -0.75, ["CAPS\nLOCK", "CTRL", *"ASDFGHJKL", "+;", "*:", "}]", ("RETURN", 2, "k")])
    row(4, -0.75, ["SHIFT\nLOCK", ("SHIFT", 1.5, "k"), *"ZXCVBNM", "<,", ">.", "?/", ("SHIFT", 1.5, "k"), "DELETE", cur("COPY")])
    return out


def top_size(w):
    return w - 6.1, 12.6


def art(a):
    return prints.artwork(a, key_list(), top_size)


def keycaps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, pic in zip(key_list(), arts["keys"], strict=True):
        cx, cy = ESC + k["x"] * U, EDGE + (0.5 - k["row"]) * U
        tw, th = top_size(k["w"])
        lift, tilt = ((0.9, 5), (0.5, 3), (0, 0.5), (0, -1.5), (0.3, -4))[k["row"]]
        tilt = math.tan(math.radians(tilt))
        z1 = TOP_Z + lift

        def ring(w, h, r, z, dy, d=0.0, top=True, cx=cx, cy=cy, tilt=tilt, tw=tw):
            out = []
            for px, py in geo.rrect(w, h, r, 3):
                zz = z + (py * tilt if top else 0) - d * (1 - min(1, (2 * px / tw) ** 2))
                out.append(Vector((cx + px, cy + dy + py, zz)))
            return out

        bw, bh = k["w"] - 0.9, U - 0.9
        rings = [
            ring(bw, bh, 0.9, SKIRT, 0, top=False),
            ring(tw + 1.5, th + 1.5, 2.3, z1 - 1.1, BACK),
            ring(tw + 0.7, th + 0.7, 2.1, z1 - 0.3, BACK),
            ring(tw - 0.4, th - 0.4, 1.9, z1, BACK, 0.02),
            ring(tw * 0.78, th - 1.6, 1.7, z1, BACK, 0.75),
            ring(tw * 0.42, th - 2.6, 1.2, z1, BACK, 0.75),
        ]
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])
        faces = []
        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            faces += [(bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])), i >= 2) for j in range(n)]
        faces.append((bm.faces.new(vs[-1]), True))
        u0, v0, u1, v1 = pic["top"]
        for f, is_top in faces:
            f.smooth = True
            for lp in f.loops:
                if is_top:
                    s = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
                    t = min(max((lp.vert.co.y - cy - BACK) / th + 0.5, 0), 1)
                    lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
                else:
                    lp[lay].uv = pic["blank"]
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(50))
    return ob


def spacebar(m, blank):
    """Eight units wide: long front slope, gently hollow crown, short back."""
    cx, cy, w = ESC + 6.75 * U, EDGE - 4.5 * U, 8 * U - 0.9
    prof = [(-9.1, SKIRT), (-5.2, 7.4), (-4.4, 8.3), (-3.2, 8.7)]
    prof += [(-3.2 + 9.4 * i / 5, 8.7 - 0.5 * math.sin(math.pi * i / 5)) for i in range(1, 5)]
    prof += [(6.2, 8.7), (7.2, 8.2), (7.8, 7.2), (9.1, SKIRT)]
    ends = [(0.0, 0.8), (0.3, 0.3), (1.0, 0.0)]
    rows = []
    for s, seq in ((-1, ends), (1, ends[::-1])):
        for x, i in seq:
            rows.append([Vector((cx + s * (w / 2 - x - max(0, z - SKIRT) * 0.2), cy + y * (1 - i / 9), z - i * (z > 0))) for y, z in prof])
    ob = geo.loft("space", rows, m["key"])
    bm = bmesh.new()  # its underside would share the top's place in the planar AO map
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    for d in pl.layer(ob.data, "art").data:
        d.uv = blank
    geo.shade(ob, math.radians(40))
    return ob


GLOSS = ("glassblack", "backing", "clear", "clearlit", "slotwall", "acryl", "lampred")  # shiny plastics; all other swatches are satin


def materials(a):
    g = {"grain": a}
    atlas = f"{a}/bbc_prints.png"
    m = {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()}
    m |= {
        "case": pl.material("case", "#cfc5ab", 0.62, normal=0.5, **g),
        "seam": pl.material("seam", "#4a4538", 0.8),
        "film": pl.material("film", "#1d1e23", 0.42),
        "key": pl.material("key", "#ffffff", 0.4, tex=f"{a}/bbc_keys.png", grain=a, normal=0.08),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "cab": pl.material("cab", "#dcd9cc", 0.5, normal=0.1, **g),
        "cabline": pl.material("cabline", "#8f8c80", 0.7),
        "bezel": pl.material("bezel", "#3b322c", 0.55, normal=0.2, **g),
        "cable": pl.material("cable", "#1d1d1e", 0.5),
        "lampon": pl.material("lampon", "#74191a", 0.25),
        "screen": pl.material("screen", "#2a2c2e", 0.12),
        "tube": pl.material("tube", "#2a2c2e", 0.12),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=atlas, blend=True),
        "prints": pl.material("prints", "#ffffff", 0.5, tex=atlas),
        "gloss": pl.material("gloss", "#ffffff", 0.1, tex=atlas),
    }
    # what the far model finds behind a print: the strip's backing, the monitor's control plate
    for n, under in (("gloss", "backing"), ("prints", "ctrl")):
        m[n]["flat"] = m[under]["flat"]
    # The desk would shade the underside to black, and it is there to be looked at with the
    # machine turned over: these copies take no baked shadow.
    for n in ("case", "film", "prints", "cab", "bezel"):
        m["under_" + n] = m[n].copy()
        m["under_" + n].name = "under_" + n
        m["under_" + n]["noao"] = True
    return m


def unshaded(m, parts):
    """Swap in the copies without baked shadow; plain swatches must be merged already."""
    for ob in parts:
        for s in ob.material_slots:
            if s.material.name in ("case", "film", "prints"):
                s.material = m["under_" + s.material.name]


def build(a, arts):
    m = materials(a)
    top = case.lid(m, arts)
    rest = case.base(m, arts)
    low, below = rest[0], rest[1:]
    rest += [*case.rear(m, arts, low), *case.supply(m, arts, low), *case.keybed(m), *case.lamps(m), *case.fills(m)]
    caps = [case.tilted(keycaps(m, arts)), case.tilted(spacebar(m, arts["capblank"]))]
    mon, glass = cub.monitor(m, arts)
    for parts, at in ((top, AT_PC), (rest, AT_PC), (caps, AT_PC), (mon, AT_MON), ([glass], AT_MON)):
        place(parts, at)
    leads = cub.leads(m, AT_PC, AT_MON)
    uv = arts["swatch"]
    for parts in (top, rest, mon, leads):
        swatch(parts, {n: uv[n] for n in GLOSS}, m["gloss"])
        swatch(parts, {n: v for n, v in uv.items() if n not in GLOSS}, m["prints"])
    unshaded(m, [*below, *(p for p in rest if p.name.split(".")[0] in ("insert", "contact", "key"))])
    unshaded(m, [p for p in mon if p.name.startswith("under_")])
    for ob in mon:
        n = {"cabinet": "under_cab", "bezel": "under_bezel", "badgeblock": "under_bezel", "lampblock": "under_bezel"}.get(ob.name.split(".")[0])
        if n:
            paint_faces(ob, m[n], lambda f: f.normal.z < -0.7 and f.center.z < AT_MON[2] + 8)
    # the underside, and the rim of the recess, which lies in the same plane as the deck's walls
    rim = lambda c: abs(c.x) < 201 and AT_PC[1] + 43 < c.y < AT_PC[1] + 167  # noqa: E731
    paint_faces(low, m["under_case"], lambda f: f.center.z < 13 and (f.normal.z < -0.25 or (abs(f.normal.z) < 0.25 and rim(f.center))))

    def far():
        c = m["case"]
        prof = [(1, 1), (1, 34), (4, 36.6), (case.BREAK, 61.9), (342, 65.8), (344, 63), (344, 1)]
        out = [geo.prism("f", prof, "x", -204, 204, c)]
        for x0, x1, r0, r1 in ((-138.6, 163.4, 0, 1), (-94, 114.6, -1, 0), (-143, 163.4, 1, 4), (-76, 76, 3.98, 5)):
            pts = [(x0, EDGE - r1 * U + 0.6), (x1, EDGE - r1 * U + 0.6), (x1, EDGE - r0 * U - 0.6), (x0, EDGE - r0 * U - 0.6)]
            top = [(x + (2.6 if x == x0 else -2.6), y + (3 if y == pts[0][1] else -2)) for x, y in pts]
            out.append(case.tilted(geo.loft("f", [geo.xy(pts, -1), geo.xy(top, 9)], c)))
        return [*place(out, AT_PC), *place(cub.far(m), AT_MON)]

    x, y, z = AT_PC
    return {
        "controls": case.controls(rest, mon, AT_PC, AT_MON),
        "groups": {"computer": rest, "keys": caps, "monitor": mon, "cables": leads},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": ("cables",),
        "ao_size": {"keys": (2048, 1024), "computer": (2048, 2048), "monitor": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {"panel_lid": {"of": "computer", "parts": top, "pivot": (x, y + case.D, z + 60), "move": (0, 0, 180), "order": 1}},
        "bays": {"computer": ((x - 108, y + 122, z + 6.5), (x + 196, y + 326, z + 38))},
    }  # fmt: skip


from machines.bbc_open import open_art, open_kit  # noqa: E402, F401
