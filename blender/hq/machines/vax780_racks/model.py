"""DEC VAX-11/780: the two cabinets the Computer History Museum shows (102696007) and an empty table in front.
World frame: floor z = 0 (not a desk top), middle of the pair x = 0, middle of its depth y = 0, front -Y, millimetres.
Left the single expansion cabinet, right the double CPU cabinet, 29 mm apart as photographed; the expansion cabinet has
no end panel on its right side there. The VT100 is its own model, set on the table through "with" in the .json.
Sizes, photos, estimates: sources.md.

How it comes apart (VAX-11/780 Installation Manual EK-SI780-IN-002, 1.2; Unit Assy drawing 11780-0-0):
1. panel_door_exp, panel_door_left, panel_door_right: front doors, key and two flush latches, 100 deg on their outer front edges.
2. panel_back_exp, panel_back_left, panel_back_right: rear doors (names as seen from the FRONT), key, 100 deg, then lift off.
3. panel_plenum_cpu: loosen the thumb screws, exhaust plenum straight back 250 mm.
4. panel_top_exp, panel_top_cpu: quarter-turn fastener under the front edge, push forward and lift off, 250 mm up.
5. panel_end_exp, panel_end_right: the outer end panels, straight out sideways 250 mm. The CPU cabinet's left one stays:
   the neighbour stands 29 mm from it."""

import math

import geo
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines.vax780_racks import art as vax780_art, inside as vax780_inside
from machines.vax780_racks import case as vc
from machines.vax780_racks import live
from machines.vax780_racks import rear as vr
from machines.vax780_racks.case import slab

try:
    import bpy
except ImportError:
    bpy = None

GAP = 29.0
WIDE = vc.EXP_W + GAP + vc.CPU_W
EXP = (-WIDE / 2, -vc.DEPTH / 2, 0.0)
CPU = (-WIDE / 2 + vc.EXP_W + GAP, -vc.DEPTH / 2, 0.0)
TABLE = (1100.0, 800.0, 720.0)
DESK = (-520.0, -1520.0)  # middle of the table on the floor, clear of the opening front doors
EDGE = vc.END + vc.JOINT  # a door's edge, from the outside of the end panel beside it
GREY = [(310, 58, 200), (310, 44, 165), (310, 38, 138), (311, 30, 96), (318, 24, 52), (338, 26, 20), (376, 38, 9.5), (440, 80, 8), (500, 190, 8), (520, 420, 8),
        (500, 660, 8), (470, 860, 8), (380, 960, 8), (300, 950, 8)]  # the expansion cabinet's cord


def art(a):
    return vax780_art.artwork(a) | {"live": live.artwork(a)}


def open_art(a):
    return vax780_inside.open_art(a)


def open_kit(a, arts):
    return vax780_inside.open_kit(a, arts)


def table(m):
    """Plain laminate-topped table on a square tube frame."""
    w, d, h = TABLE
    t, k = m["table"], m["black"]
    out = [slab("top", -w / 2, w / 2, -d / 2, d / 2, h - 28, h, t, 3, 2)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - 45), sy * (d / 2 - 45)
            out.append(slab("leg", x - 15, x + 15, y - 15, y + 15, 12, h - 28, k, 2, 1))
            out.append(geo.cylinder("glide", 14, 0, 14, "z", k, (x, y), 10))
        x = sx * (w / 2 - 45)
        out.append(slab("apron", x - 12, x + 12, -d / 2 + 60, d / 2 - 60, h - 68, h - 28, k, 1.5, 1))
    for y in (-d / 2 + 45, d / 2 - 45):
        out.append(slab("apron", -w / 2 + 60, w / 2 - 60, y - 12, y + 12, h - 68, h - 28, k, 1.5, 1))
    return place(out, (*DESK, 0))


def expander(m, arts):
    """Single cabinet: front door of 40 slot columns; end panel on the left only."""
    w, e = vc.EXP_W, vc.END
    p = {
        "door_exp": vc.front_door(m, arts, EDGE, 682, 40, 354, 682 - 37),
        "top_exp": vc.cover(m, e + 12, w - 1),
        "end_exp": vc.end_panel(m, -1),
        "back_exp": vr.turned(vr.door(m, arts, 9, w - EDGE, [(425, 4, 25), (951, 2, 25)], "r", 45, 112), w),
    }
    body = [*vc.frame(m, arts, w, e, w, True), *vc.header(m, e, w - 1.6, 8, 6.4, 12, 0, 684)]
    for rear in (False, True):
        body.append(slab("fill_joint", *vc.joint(3, EDGE - 0.4, rear=rear, z1=1500 if rear else 1425), m["void"]))
    # power controller at the foot: a plate with a recess for the conduit box and the breakers; its cord leaves under the door
    plate = slab("frontplate", e + 60, w - 58, 50, 52, 137, 300, m["zinc"])
    geo.cut(plate, [slab("c", 204, 460, 40, 60, 164, 290, None)])
    body.append(slab("rail", e + 54, w - 56, 46, 50, 299, 317, m["zinc"]))  # the bar over it
    body += [plate, slab("recess", 200, 464, 84, 86, 160, 294, m["zinc"]), slab("wirebox", 284, 350, 46, 84, 188, 262, m["steel"], 1.5, 1)]
    body.append(slab("breakers", 392, 446, 78, 84, 190, 280, m["white"], 1, 1))
    for x in (404, 419, 434):
        for z in (208, 246):
            body.append(slab("breaker", x - 5, x + 5, 70, 79, z, z + 20, m["ink"], 0.8, 1))
    body.append(vr.cord(m, GREY, 7.6, "cord"))
    body += vr.plug(m, (300, 950, 26.2), (-1, 0))
    body.append(slab("fill_core", e + 34, w - 40, 122, 632, 100, 1490, m["void"]))
    body.append(slab("fill_front", e + 56, w - 56, 88, 122, 100, 1452, m["void"]))
    body.append(slab("fill_rear", e + 56, w - 56, 632, 700, 246, 1452, m["void"]))
    return body, p


def black_cord(at):
    """Path of the 869D's cord from its gland `at`, as seen from behind."""
    x, y, z = at
    return [(x, y, z), (x, y - 1, z - 30), (x - 6, y - 14, 34), (x - 30, y - 60, 13), (x - 90, y - 160, 11.5), (x - 60, y - 290, 11.5), (x + 60, y - 330, 11.5), (x + 160, y - 300, 11.5)]


def processor(m, arts):
    """Double cabinet: two doors of 38 slot columns, the console control panel in the strip, end panels on both sides."""
    w, e = vc.CPU_W, vc.END
    mid = 590.5
    right = place(vc.end_panel(m, 1), (w, 0, 0))
    p = {
        "door_left": vc.front_door(m, arts, EDGE, mid - 1.5, 38, 299, mid - 34),
        "door_right": vc.front_door(m, arts, mid + 1.5, w - EDGE, 38, 880),
        "top_cpu": vc.cover(m, e + 7, w - e - 7),
        "end_right": right,
        "back_right": vr.turned(vr.door(m, arts, EDGE, mid - 1.5, [(1200, 4, 38)], "l"), w),
        "back_left": vr.turned(vr.door(m, arts, mid + 1.5, w - EDGE, [(1200, 4, 38)], "r", mid + 40), w),
        "plenum_cpu": vr.turned(vr.plenum(m, EDGE, w - EDGE, 80, vc.PITCH, 51.5, 7.5), w),
    }
    body = [*vc.frame(m, arts, w, e, w - e), *vc.header(m, e, w - e, 6, 6, 7, 7), *vc.end_panel(m, -1)]
    for rear in (False, True):
        for x0, x1 in ((3, EDGE - 0.4), (w - EDGE + 0.4, w - 3)):
            body.append(slab("fill_joint", *vc.joint(x0, x1, rear=rear, z1=1500 if rear else 1425), m["void"]))
    for y0, y1, z0, z1 in ((14, 16, 110, 1422), (vc.DEPTH - 14, vc.DEPTH - 12, vr.DOOR0 + 1, 1499)):  # between the pairs of doors
        body.append(slab("fill_joint", mid - 1.3, mid + 1.3, y0, y1, z0, z1, m["void"]))
    for x in (55, w - 55):
        body.append(slab("fill_post", x - 25, x + 25, 709, 710, 1185, 1455, m["void"]))
    for x in (64, w - 64):  # the posts must not shine through the outermost slots
        for z0, z1 in ((590, 800), (1180, 1390)):
            body.append(slab("fill_post", x - (34 if x < mid else 16), x + (16 if x < mid else 34), 44.4, 45.6, z0, z1, m["void"]))
    for z0, z1 in ((1398, 1416), (112, 130)):  # catches the doors close against
        body.append(slab("catch", 520, 660, 34, 48, z0, z1, m["zinc"], 1, 1))
    geo.cut(next(o for o in body if o.name.startswith("strip")), vc.rocker_holes())
    front = vc.controls(m, arts)
    body += front
    a = 43.0  # left end of the 869 panel, from behind
    unit, out = vr.power869(m, arts, a + 241.3)
    b = w - 43 - 482.6
    low = [*unit, slab("filler", a + 484, b - 1.5, vr.PANEL_Y, vr.PANEL_Y + 2, vr.PANEL_Z - 66.5, vr.PANEL_Z + 66.5, m["steel"])]
    mids = [(870, 21, 0), (889, 21, 0), (910, 21, 0), (931, 21, 0), (959, 33, 0), (989, 33, 0), (1019, 33, 0), (1051, 33, 0), (1077.5, 13, 0), (1089.5, 13, 0)]
    low += vr.io_panel(m, b, b + 482.6, [(b + 241.3 + (x - 1004) * 1.5, g, d) for x, g, d in mids], filled=(6,))
    x, y, z = out
    low.append(vr.cord(m, black_cord(out), 10.5, "cordblack"))
    low += vr.plug(m, (x + 160, y - 300, 26.2), (1, 0))
    body += vr.turned(low, w)
    body.append(slab("fill_core", e + 34, w - e - 34, 122, 632, 100, 1490, m["void"]))
    body.append(slab("fill_front", e + 56, w - e - 56, 50, 122, 100, 1452, m["void"]))
    body.append(slab("fill_rear", e + 56, w - e - 56, 632, 700, 246, 1452, m["void"]))
    body.append(slab("fill_plenum", 32, w - 32, 700, 748.5, 242, 594, m["void"]))
    return body, p


def far_solids(m):
    """Silhouette for the bake. Black feet, base, cords and all four aprons are real shapes here too."""
    c, out = m["cream"], []

    def b(at, *q):
        out.append(place([slab("f", *q, c)], at)[0])

    for at, x0, x1, wide in ((EXP, 20, 691, 692), (CPU, 20, 1161, 1181)):
        for i, x in enumerate((0, wide - 20)):
            if at is EXP and i:
                continue
            out.append(place([geo.prism("f", geo.rrect(762, 1430, [4, 28, 28, 4], 2, 381, 815), "x", x, x + 20, c)], at)[0])
        g0, g1 = (12, 0) if at is EXP else (7, 7)
        if at is EXP:  # its doors stop short of the open side
            b(at, x0, 682, vc.DOOR_Y, 44, 109, 1426)
            b(at, x0, x1, 44, 718, 109, 1426)
            b(at, x0, 683, 718, 753, 109, 1426)
        else:
            b(at, x0, x1, vc.DOOR_Y, 753, 234, 1426)
            b(at, x0, x1, vc.DOOR_Y, 716.5, 109, 234)
        b(at, x0, x1, vc.STRIP_Y + 1.5, 753, 1425, 1500)  # behind the strip: its prints take their ground from what they hit first
        b(at, x0 + g0, x1 - g1, vc.COVER_Y, 756, vc.COVER0, vc.COVER1)
        b(at, x0, x1, 10, vc.STRIP_Y + 1.5, 1425, 1433)
        b(at, 16, wide - 6 if at is EXP else 1165, vc.BASE_Y, vc.BASE_Y + 3, 59, 109)
        for x in (x0 + 26, x1 - 30):
            b(at, x - 24, x + 28, vc.BASE_Y + 3, 730, 63, 94)
            for y, ya, yb in ((56, 45, 120), (724, 660, 752)):
                b(at, x - 36, x + 36, ya, yb, 30, 65)
                foot = [geo.cylinder("f", 25, 0, 14, "z", c, (x, y), 12), geo.cylinder("f", 6, 14, 30, "z", c, (x, y), 4)]
                out.extend(place(foot, at))
    b(CPU, 708.7, 832.7, 716.5, 752, 100.5, 221.5)  # terminal cover box of the 869D
    lead = place([geo.tube("f", GREY[1:], 7.6, c, 5, 2), geo.prism("f", ring6(950, 26.2, 24), "x", 222, 291, c)], EXP)
    gland = (43 + 241.3 + 126 + 12, vr.PANEL_Y - 17, vr.PANEL_Z - 80)
    lead += place(vr.turned([geo.tube("f", black_cord(gland), 10.5, c, 5, 2),
                             geo.prism("f", ring6(gland[1] - 300, 26.2, 24), "x", gland[0] + 169, gland[0] + 238, c)], vc.CPU_W), CPU)  # fmt: skip
    tw, td, th = TABLE
    at = (*DESK, 0)
    b(at, -tw / 2, tw / 2, -td / 2, td / 2, th - 28, th)
    for s in (-1, 1):
        for t in (-1, 1):
            x, y = s * (tw / 2 - 45), t * (td / 2 - 45)
            b(at, x - 15, x + 15, y - 15, y + 15, 0, th - 28)
        x, y = s * (tw / 2 - 45), s * (td / 2 - 45)
        b(at, x - 12, x + 12, -td / 2 + 60, td / 2 - 60, th - 68, th - 28)
        b(at, -tw / 2 + 60, tw / 2 - 60, y - 12, y + 12, th - 68, th - 28)
    return out + lead


def ring6(a, b, r):
    return [(a + r * math.cos(math.tau * (i + 0.5) / 6), b + r * math.sin(math.tau * (i + 0.5) / 6)) for i in range(6)]


def far_signs(ob, mat, uv):
    """The far version's second draw. The bake has about 2 mm a pixel, too coarse for the strip, the slots, the latches and the
    joints of the doors: those sample a sheet of their own. The kit has no place for such a part, so it travels as `glass`: an
    empty mesh until the near file has been written, and left out of the bake (as in dps8_racks)."""
    verts, faces, uvs = [], [], []

    def quad(at, x0, x1, z0, z1, y, r, back=False):
        c = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
        if back:
            c = [c[1], c[0], c[3], c[2]]
        faces.append(tuple(range(len(verts), len(verts) + 4)))
        verts.extend((x + at[0], y + at[1], z) for x, z in c)
        uvs.extend([(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])])

    def crop(r, fu=1.0, fv=1.0):
        return (r[0], r[1], r[0] + (r[2] - r[0]) * fu, r[1] + (r[3] - r[1]) * fv)

    k, w, e, y = uv["black"], vc.CPU_W, vc.END, vc.DOOR_Y - 1.0
    va = vax780_art
    for at, n, mid in ((EXP, 40, 354), (CPU, 38, 299), (CPU, 38, 880)):
        for (_, hi), (lo, _) in (vc.UPPER, vc.LOWER):
            quad(at, mid - n * vc.PITCH / 2, mid + n * vc.PITCH / 2, lo, hi, y, crop(uv["front"], n / 40))
    for at, x in ((EXP, 645), (CPU, 555)):
        for z in (vc.TOP - 369, 372):
            quad(at, x - 16.5, x + 16.5, z - 38, z + 38, y, uv["latch"])
        z = vc.TOP - 429
        quad(at, x - 12, x + 12, z - 12, z + 12, y, uv["lock"])
    lo, hi = vc.DOOR0, 1426
    for at, x0, x1 in ((EXP, e, EDGE), (CPU, e, EDGE), (CPU, w - EDGE, w - e), (CPU, 589, 592)):
        quad(at, x0, x1, lo, hi, y, k)
    quad(CPU, *va.MAST, vc.STRIP0, vc.STRIP1, vc.STRIP_Y, uv["mast"])
    b = vc.DEPTH - vr.FACE + 1.0
    for at, x0, x1, z0 in ((EXP, e, EDGE, 112), (CPU, e, EDGE, 234), (CPU, w - EDGE, w - e, 234), (CPU, 589, 592, vr.DOOR0)):
        quad(at, x0, x1, z0, 1500, b, k, True)
    quad(CPU, EDGE, w - EDGE, vr.PLENUM1, vr.DOOR0, b, k, True)
    p = vc.PITCH / 2
    mid = (EDGE + 589) / 2
    for at, c, n, z, h in ((EXP, (EDGE + 683) / 2, 25, 425, 1.0), (EXP, (EDGE + 683) / 2, 25, 951, 110.5 / 228.5), (CPU, mid, 38, 1200, 1.0), (CPU, w - mid, 38, 1200, 1.0)):
        quad(at, c - n * p, c + n * p, z, z + 228.5 * h, b, crop(uv["back"], n / 80, h), True)
    for at, x in ((EXP, vc.EXP_W - 45), (CPU, w - 630.5)):  # the rear locks
        quad(at, x - 12, x + 12, 918, 942, b, uv["lock_back"], True)
    z = (vr.PLENUM0 + vr.PLENUM1 - 228.5) / 2
    quad(CPU, w / 2 + 2 - 80 * p, w / 2 + 2 + 80 * p, z, z + 228.5, b, uv["back"], True)
    me = ob.data
    me.from_pydata(verts, [], faces)
    layer = me.uv_layers.get("art") or me.uv_layers.new(name="art")
    layer.data.foreach_set("uv", [c for q in uvs for c in q])
    me.materials.clear()
    me.materials.append(mat)
    ob.hide_render = True


def build(a, arts):
    m = vc.materials(a)
    m["void"] = m["p_void"]  # one material less
    ebody, ep = expander(m, arts)
    cbody, cp = processor(m, arts)
    desk = table(m)
    for body in (ebody, cbody):  # the doors open: a simple inside takes the place of the black behind them
        for o in [q for q in body if q.name.split(".")[0] in ("fill_front", "fill_core", "fill_post") and min(v.co.y for v in q.data.vertices) < 600]:
            if not o.name.startswith("fill_core"):
                body.remove(o)
                bpy.data.objects.remove(o)
            else:
                for v in o.data.vertices:
                    v.co.y = max(v.co.y, live.BACK + 2)
    for o in [q for q in cbody if q.name.startswith("fill_joint") and 100 < q.data.vertices[0].co.x < vc.CPU_W - 100 and q.data.vertices[0].co.y < 100]:
        cbody.remove(o)  # the black behind the line between the two doors goes with the right one
        cp["door_right"].append(o)
    fields = [(rows[1][0] - 16, rows[0][1] + 16) for rows in (vc.UPPER, vc.LOWER)]
    for q in (ep["door_exp"], cp["door_left"], cp["door_right"]):
        live.one_sheet(q, arts, a)
        xs = [v.co.x for o in q if o.name.startswith("winframe") for v in o.data.vertices]
        q += live.shades(min(xs) + 2, max(xs) - 2, fields, vc.DOOR_Y + 4)
    for parts, at in ((ebody, EXP), (cbody, CPU), *((q, EXP) for q in ep.values()), *((q, CPU) for q in cp.values())):
        place(parts, at)
    for g in (ebody, cbody, *ep.values(), *cp.values()):
        swatch(g, arts["plain"], m["plain"])
    lamps, more, emore = live.inside(arts, a, CPU, EXP, place)
    cbody += [*more, *lamps.values()]
    ebody += emore

    def put(x, y, z, at):
        return (x + at[0], y + at[1], z)

    w, d = vc.CPU_W, vc.DEPTH
    turn = {"axis": (0, 0, 1)}
    x, f, b = EDGE, vc.DOOR_Y, d - vr.FACE
    spec = {
        "door_exp": (EXP, (x, f, 760), {**turn, "deg": -100}, 1),
        "door_left": (CPU, (x, f, 760), {**turn, "deg": -100}, 1),
        "door_right": (CPU, (w - x, f, 760), {**turn, "deg": 100}, 1),
        "back_exp": (EXP, (x, b, 800), {**turn, "deg": 100}, 2),
        "back_left": (CPU, (x, b, 1050), {**turn, "deg": 100}, 2),
        "back_right": (CPU, (w - x, b, 1050), {**turn, "deg": -100}, 2),
        "plenum_cpu": (CPU, (590, d, 400), {"move": (0, 250, 0)}, 3),
        "top_exp": (EXP, (346, 381, 1500), {"move": (0, 0, 250)}, 4),
        "top_cpu": (CPU, (590, 381, 1500), {"move": (0, 0, 250)}, 4),
        "end_exp": (EXP, (10, 381, 800), {"move": (-250, 0, 0)}, 5),
        "end_right": (CPU, (w - 10, 381, 800), {"move": (250, 0, 0)}, 5),
    }
    panels = {}
    for n, (at, pivot, how, order) in spec.items():
        parts = ep.get(n) or cp.get(n)
        panels["panel_" + n] = {"of": "expander" if at is EXP else "cpu", "parts": parts, "pivot": put(*pivot, at), **how, "order": order}

    signs = bpy.data.objects.new("signs", bpy.data.meshes.new("signs"))  # empty in near and case, see far_signs
    bpy.context.collection.objects.link(signs)
    sheet = pl.material("vax_signs", "#ffffff", 0.8, tex=f"{a}/vax780_racks_signs.png")

    def far():
        for n, c in (("steel", "#77777a"), ("zinc", "#857e64")):  # bare metal bakes as white paint: give it the grey it shows near
            for mat in bpy.data.materials:  # each group has its own copy by now, "cpu.steel"
                if mat.name.split(".")[-1] == n:
                    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = pl.srgb(c)
                    mat["flat"] = list(pl.srgb(c)[:3])
        far_signs(signs, sheet, arts["signs"])
        return far_solids(m)

    def room(at, lo, hi):
        return tuple(tuple(p + q for p, q in zip(c, at, strict=True)) for c in (lo, hi))

    return {
        "glass": signs, "groups": {"cpu": cbody, "expander": ebody, "table": desk}, "panels": panels,
        "bays": {"cpu": room(CPU, (76, 122, 272), (w - 76, 634, 1440)), "expander": room(EXP, (76, 122, 272), (636, 634, 1440))},
        "ground": paint(m["smoke"]), "far": far, "far_size": 2048,
        "controls": live.controls(cbody, lamps, ep | cp, live.doors(EDGE, vc.DOOR_Y, vc.CPU_W, EXP, CPU)), "noao": (),
        "ao_size": {"cpu": (2048, 2048), "expander": (2048, 2048), "table": (512, 512)},
    }  # fmt: skip
