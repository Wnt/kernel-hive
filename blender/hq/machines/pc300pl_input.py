"""IBM KB-7953 keyboard and IBM ScrollPoint mouse of the PC 300PL. Each in its own frame: z 0 the desk, the user at -Y.

Heights of the keyboard and the size of the mouse are ESTIMATES (photo requests 89 and 88). Sources: pc300pl.sources.md.
"""

import math

import commodore as cbm
import geo
import keyboard as kb
from parts import mark, wide

from machines import pc300pl_legends as prints
from machines.ibm_live import tag
from machines.pc300pl_case import slab, trim

U = kb.U
# plates seen from above: x0, x1, y0, y1
MAIN, BACK = (-225.6, 137.6, -81.0, 62.0), (-192.0, 226.0, -80.0, 82.0)
KX, KY = -218.6, 55.9  # left edge of the keys, rear edge of the function row
RISE, NOSE, PROUD = 0.115, 13.5, 4.5  # slope of the top, height at the front, main plate over the rear one
SLOPE = math.degrees(math.atan(RISE))
SINK = 6.5
CORD = (194.0, 82.0, 15.0)


def ztop(y):
    return NOSE + (y + 80) * RISE


def keys():
    """(keys with legends, low steps of the stepped keys, clusters for the wells)."""
    leg, caps, slabs, wells = prints.legend, [], [], []

    def run(x, y, spec, row, well=True):
        n = len(caps)
        for ent in spec:
            s, w, h = (*((ent,) if isinstance(ent, str) else ent), 1, 1)[:3]
            tw = w
            if s == "Caps Lock":
                slabs.append(kb.Key(x * U, y * U, w * U, U, (), "k", row, 0))
                tw = 1.3
            caps.append(kb.Key(x * U, y * U, tw * U, h * U, leg(s) if s else (), "k", row, 0.7 if s else 0))
            x += w
        if well:
            wells.append(caps[n:])

    run(0, 0, ["Esc"], 0)
    for x, a in ((2, 1), (6.55, 5), (11, 9)):
        run(x, 0, [f"F{a + i}" for i in range(4)], 0)
    run(15.5, 0, ["Print\nScreen\nSysRq", "Scroll\nLock", "Pause\nBreak"], 0)
    n = len(caps)
    run(0, 1.5, ["~\n`", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n–", "+\n=", ("BKSP", 2)], 1, False)
    run(0, 2.5, [("TAB", 1.5), *"QWERTYUIOP", "{\n[", "}\n]", ("¦\n\\", 1.5)], 2, False)
    run(0, 3.5, [("Caps Lock", 1.75), *"ASDFGHJKL", ":\n;", "\"\n'", ("ENTER", 2.25)], 3, False)
    run(0, 4.5, [("SHIFT", 2.25), *"ZXCVBNM", "<\n,", ">\n.", "?\n/", ("SHIFT", 2.75)], 4, False)
    run(0, 5.5, [("Ctrl", 1.5), ("WIN", 1.25), ("Alt", 1.25), ("", 5.75), ("Alt", 1.25), ("WIN", 1.25), ("MENU", 1.25), ("Ctrl", 1.5)], 4, False)
    wells.append(caps[n:])
    n = len(caps)
    run(15.5, 1.5, ["Insert", "Home", "Page\nUp"], 1, False)
    run(15.5, 2.5, ["Delete", "End", "Page\nDown"], 2, False)
    wells.append(caps[n:])
    run(16.5, 4.5, ["arr:u"], 4)
    run(15.5, 5.5, ["arr:l", "arr:d", "arr:r"], 4)
    n, x = len(caps), 19.0
    run(x, 1.5, ["Num\nLock", "/", "*", "-"], 1, False)
    run(x, 2.5, ["num:7|Home", "num:8|u", "num:9|PgUp", ("+", 1, 2)], 2, False)
    run(x, 3.5, ["num:4|l", "num:5|", "num:6|r"], 3, False)
    run(x, 4.5, ["num:1|End", "num:2|d", "num:3|PgDn", ("Enter", 1, 2)], 4, False)
    run(x, 5.5, [("num:0|Ins", 2), "num:.|Del"], 4, False)
    wells.append(caps[n:])
    return caps, slabs, wells


def light(ob, ring=12):
    """Two of the six rings of every cap taken out (the inner one of the dish, whose bend lives in the normals, and
    one of the rounded edge): 48 triangles less a key. `plain` of keyboard.py leaves 24 more a key, over the limit here."""
    import bmesh

    me = ob.data
    uv, nor = {}, {}
    lay = me.uv_layers.active.data
    for p in me.polygons:
        q = [me.loops[i].vertex_index for i in p.loop_indices]
        if {v // ring % 6 for v in q} == {3, 4}:
            for i, v in zip(p.loop_indices, q, strict=True):
                uv[v], nor[v] = tuple(lay[i].uv), geo.Vector(me.corner_normals[i].vector)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    v = bm.verts
    keep = bm.verts.layers.int.new("was")
    for x in v:
        x[keep] = x.index + 1
    bmesh.ops.weld_verts(bm, targetmap={x: v[x.index + (ring if x.index // ring % 6 == 2 else -ring)] for x in v if x.index // ring % 6 in (2, 5)})
    lay = bm.loops.layers.uv.active
    for f in bm.faces:
        for lp in f.loops:
            if lp.vert[keep] - 1 in uv:
                lp[lay].uv = uv[lp.vert[keep] - 1]
    bm.verts.index_update()
    was = {x.index: x[keep] - 1 for x in bm.verts}
    bm.verts.layers.int.remove(keep)
    bm.to_mesh(me)
    bm.free()
    geo.shade(ob, math.radians(60))
    new = [geo.Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        q = [was[me.loops[i].vertex_index] for i in p.loop_indices]
        if all(i in nor for i in q):
            for i, w in zip(p.loop_indices, q, strict=True):
                new[i] = nor[w]
    me.normals_split_custom_set(new)
    return ob


def seat(ob):
    geo.move(ob, (KX, 0, 0))
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) + PROUD - SINK)


def keyboard(m, arts):
    k = m["cream"]

    def plate(name, p, lift, foot):
        x0, x1, y0, y1 = p
        a, b = ztop(y0) + lift, ztop(y1) + lift
        prof = [(y0, foot), (y0, a - 2.4), (y0 + 0.7, a - 0.7), (y0 + 2.4, a + 0.2), (y1 - 2.4, b - 0.2), (y1 - 0.7, b - 0.8), (y1, b - 2.4), (y1, foot)]
        ob = geo.prism(name, prof, "x", x0, x1, k, 0.9, 2)
        return ob

    rear, main = plate("krear", BACK, 0, 2.5), plate("kmain", MAIN, PROUD, 5.5)
    out = [rear, main, geo.box("kbase", (388, 146, 6), (5, 0, 1.4), k, 1.0, 1)]
    caps, slabs, wells = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    for s in slabs:
        s.rect = white
    for i, w in enumerate(wells):
        geo.cut(main if i != len(wells) - 1 else rear, [seat(kb.well(w, -2.0, 40, 0.9, 1.8))], m["well"])
    for ob in (rear,):  # what lies under the main plate is not seen: hollow it so that the wells reach through
        geo.cut(ob, [geo.box("s", (MAIN[1] - BACK[0] + 5, 130, 60), ((MAIN[1] + BACK[0]) / 2 - 5.5, -10, 8), None, 0)], m["well"])
    mats = {"k": m["key"]}
    sculpt = {0: (0.8, 5), 1: (0.6, 4), 2: (0.1, 1.5), 3: (-0.2, -1), 4: (0.1, -3)}
    out.append(seat(kb.caps("caps_low", slabs, mats, white, (3.4, 3.4), 7.4, 0.3, sculpt, 1.2, False, 2, False)))
    out.append(seat(light(kb.caps("caps", caps, mats, white, prints.TOP, 14.4, 0.9, sculpt, 1.6, True, 2, False))))
    up = geo.Vector((0, 1, RISE)).normalized()
    n = geo.Vector((0, -RISE, 1)).normalized()

    def on(x, y):
        return geo.Vector((x, y, ztop(y))) + n * 0.12

    out.append(wide(m, arts, "logo_key", 24.5, on(-165.4, 71.6) + n * 0.1, (1, 0, 0), up))
    for i, (name, x) in enumerate((("lamp_num", 150.0), ("lamp_caps", 168.6), ("lamp_scroll", 187.0))):
        c = geo.cylinder("kled", 1.5, -0.3, 0.45, "z", m["dimgreen"], (0, 0), 12)
        out += tag(name, geo.move(c, (x, 46.4, ztop(46.4)), (SLOPE, 0, 0)))
        out.append(mark(m, arts, f"led{i}", 7.2, on(x + 2.2, 38.6), (1, 0, 0), up))
    for i in range(4):  # level grooves along the rear edge
        z = 8.5 + 4.6 * i
        out.append(slab("kgroove", [[(x, BACK[3] + 0.05, zz) for x in (BACK[1] - 2, BACK[0] + 2)] for zz in (z, z + 1.0)], None, m["line"]))
    for s in (-1, 1):
        out.append(geo.box("kfoot", (22, 6, 1.6), (s * 178, -66, 0), m["rubber"], 0.4, 1))
        out.append(geo.box("kfoot", (22, 6, 1.6), (s * 178, 60, 0), m["rubber"], 0.4, 1))
    out.append(cbm.plate(m, arts, "key_label", 92, 58, (10, -20, 1.3), (-1, 0, 0), (0, 1, 0)))
    x, y, z = CORD
    st = [(5.0, -1), (5.0, 0.6), (3.6, 1.0), (3.4, 6)]
    out.append(geo.loft("kboot", [geo.xz([(x + r * math.cos(2 * math.pi * i / 14), z + r * math.sin(2 * math.pi * i / 14)) for i in range(14)], y + d) for r, d in st], m["cord"], False, True))
    return out


def far_keys(k):
    def body(p, lift, foot):
        x0, x1, y0, y1 = p
        return geo.prism("f", [(y0, foot), (y0, ztop(y0) + lift), (y1, ztop(y1) + lift), (y1, foot)], "x", x0, x1, k)

    f = KY - 6.5 * U
    out = [trim(body(BACK, 0, 2.6), (0, 0, -1)), trim(body(MAIN, PROUD, 5.6), (0, 0, -1))]
    for x0, x1, y1 in ((0, 15, KY), (15.5, 18.5, KY), (19, 23, KY - 1.5 * U)):
        h = PROUD + 7
        prof = [(f, ztop(f)), (f + 1.5, ztop(f) + h), (y1 - 2, ztop(y1) + h), (y1, ztop(y1))]
        out.append(geo.prism("f", prof, "x", KX + x0 * U, KX + x1 * U, k))
        trim(out[-1], geo.Vector((0, RISE, -1)).normalized())
    return out


# --- mouse: t runs from the front edge (cord) to the tail, u across from -1 to 1

LEN = 118.0
TAIL = 0.64  # from here on the outline is a half ellipse, nearly a half circle
HALF = ((0, 28.0), (0.02, 28.7), (0.1, 29.6), (0.3, 31.4), (0.5, 32), (TAIL, 32))  # outline measured from straight above
TALL = ((0, 15), (0.02, 17), (0.1, 21.5), (0.3, 30.5), (0.5, 36.4), (0.6, 37.6))
LOW = 8.0
TS = (0, 0.02, 0.06, 0.12, 0.2, 0.3, 0.4, 0.52, *(TAIL + (1 - TAIL) * math.sin(math.radians(a)) for a in (0, 14, 28, 41, 53, 64, 74, 82, 87)))


def table(tab, t):
    for (a, p), (b, q) in zip(tab, tab[1:], strict=False):
        if t <= b:
            s = (t - a) / (b - a)
            return p + (q - p) * s
    return tab[-1][1]


def half(t):
    """Half the width."""
    return smooth(HALF, t) if t < TAIL else HALF[-1][1] * math.sqrt(max(0.0, 1 - ((t - TAIL) / (1 - TAIL)) ** 2))


def tall(t):
    """Height of the back; falls to the desk in one round sweep."""
    return smooth(TALL, t) if t < 0.6 else 3 + 34.6 * math.sqrt(max(0.0, 1 - ((t - 0.6) / 0.4) ** 2.3))


def low(t):
    """Lower edge of the top moulding: level along the sides, down at the tail, where the joint goes out of sight."""
    s = min(1.0, max(0.0, (t - 0.66) / 0.2))
    return LOW - (LOW - 1.2) * s * s * (3 - 2 * s)


def nose(t, f):
    """How far the front edge and the button joint fall back at the sides; f is x over the half width."""
    return 6.0 * f * f * max(0.0, 1 - t / 0.45)


def smooth(tab, t, d=0.03):
    if t < 0.05:
        return table(tab, t)
    return sum(table(tab, t + d * i / 2) for i in range(-2, 3)) / 5


def skin(t, u, lift=0.0):
    a = math.pi / 2 * (1 - u)
    c, s = math.cos(a), max(0.0, math.sin(a))
    hw, lo = half(t), low(t)
    f = math.copysign(abs(c) ** 0.72, c)
    z = lo + max(0.0, tall(t) - lo) * s**0.62
    return geo.Vector((hw * f, LEN / 2 - LEN * t - nose(t, f), z + lift))


def mouse(m, arts):
    k = m["cream"]
    us = [-1 + 2 * i / 20 for i in range(21)]
    ts = TS
    loops = [[skin(t, u) for u in us] for t in ts]
    for t, lp in zip(ts, loops, strict=True):  # close underneath
        lp += [geo.Vector((half(t) * f, LEN / 2 - LEN * t - nose(t, f), low(t) - 0.6)) for f in (0.92, 0.5, 0, -0.5, -0.92)]
    # the front face starts from its own lower edge: straight strips, no hollow
    loops.insert(0, [geo.Vector((v.x, v.y, low(0) - 0.6)) for v in loops[0]])
    top = geo.loft("mtop", loops, k)
    geo.shade(top, math.radians(50))
    out = [top]

    def plan(inset, z):
        """Outline seen from above, `inset` inside the skin; z over the desk, never above the top moulding's edge."""
        right = [geo.Vector(((half(t) - inset) * f, max(LEN / 2 - LEN * t - nose(t, f), inset - LEN / 2) - (inset if t == 0 else 0), min(z, low(t) + z - LOW if z > 2.5 else low(t))))
                 for t, f in ((0, 0.4), (0, 0.75), *((t, 1) for t in ts))]
        for v in right:
            v.x = max(v.x, 0.6)
        return [*right, *(geo.Vector((-v.x, v.y, v.z)) for v in reversed(right))]

    base = geo.loft("mbase", [plan(2.2, 0.8), plan(0.9, 2.0), plan(0.5, LOW - 0.9), plan(1.4, LOW - 0.8)], k)
    out += [base, geo.loft("mgap", [plan(1.9, LOW - 1.2), plan(1.9, LOW + 0.3)], m["dark"], False, False)]
    # splits: across behind the buttons, and between the buttons up to the stick
    split = [[skin(0.3 + d, u, 0.12) for u in (-1 + i / 12 for i in range(25))] for d in (-0.0028, 0.0028)]
    out.append(slab("msplit", split, None, m["line"]))
    mid = [[skin(t, d, 0.07) + geo.Vector((0, 0, 0)) for t in (0.0, 0.02, 0.06, 0.1, 0.16, 0.22, 0.27, 0.3)] for d in (-0.0035, 0.0035)]
    out.append(slab("msplit", mid, None, m["line"]))
    # dished seat and the blue stick
    c = skin(0.115, 0)
    lean = 24.0
    n = 24

    def oval(a, b, z):
        return [geo.Vector((a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n), z)) for i in range(n)]

    dish = geo.loft("s", [oval(3, 2.4, -3.4), oval(5.2, 4.8, -2.2), oval(6.6, 6.2, 0.25), oval(7.4, 7.0, 3)], None)
    geo.cut(top, [geo.move(dish, c, (-lean, 0, 0))], k)
    stick = geo.loft("mstick", [oval(3.0, 3.0, -4), oval(3.2, 3.2, -0.5), oval(4.2, 4.0, 0.2), oval(4.4, 4.2, 1.4), oval(4.0, 3.8, 2.8), oval(2.8, 2.6, 3.8), oval(1.2, 1.1, 4.1)], m["stick"], True, True)
    geo.shade(stick, math.radians(60))
    out.append(geo.move(stick, c, (-lean, 0, 0)))
    rect, asp = arts["logo_mouse"]
    w, h = 18.5, 18.5 / asp

    def on(u, v):
        p = skin(0.435 - v * h / LEN * 1.05, 0.0, 0.14)
        q = skin(0.435, 0.25)
        return geo.Vector((u * w, p.y, p.z - (skin(0.435, 0).z - q.z) * (u * w / q.x) ** 2))

    out.append(geo.wrap_decal("d_logo", on, m["decal"], rect, 6, 3))
    out.append(cbm.plate(m, arts, "mouse_label", 36, 21.6, (0, -34, 0.7), (-1, 0, 0), (0, 1, 0)))
    out.append(geo.cylinder("mring", 15, 0.3, 1.4, "z", m["greyknob"], (0, 6), 28))
    out.append(geo.cylinder("mball", 9, 0.1, 1.5, "z", m["dark"], (0, 6), 20))
    for y in (48, -52):
        out.append(geo.box("mpad", (22, 6, 0.8), (0, y, 0), m["dark"], 0.2, 1))
    st = [(4.2, -3), (4.2, 1.5), (3.4, 2.0), (3.0, 11), (2.3, 11.4)]
    boot = [geo.xz([(r * math.cos(2 * math.pi * i / 14), 10.5 + r * math.sin(2 * math.pi * i / 14)) for i in range(14)], LEN / 2 + d) for r, d in st]
    out.append(geo.loft("mboot", boot, m["cord"], False, True))
    return out


def far_mouse(k):
    us = [-1, -0.6, 0, 0.6, 1]
    loops = [[*(skin(t, u) for u in us), geo.Vector((skin(t, 1).x * 0.95, skin(t, 1).y, 0.6)), geo.Vector((-skin(t, 1).x * 0.95, skin(t, 1).y, 0.6))] for t in (0, 0.12, 0.35, 0.6, 0.8, 0.93, 0.99)]
    return [trim(geo.loft("f", loops, k), (0, 0, -1))]
