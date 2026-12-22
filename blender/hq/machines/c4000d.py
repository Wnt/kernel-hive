"""Home-built PC in a black Corsair 4000D Airflow, 2020, with monitor, keyboard and mouse. Sources: c4000d.sources.md."""

import geo
import ultra_ports as up
from machines import c4000d_art, paint, place
from machines import c4000d_case as case
from machines import c4000d_in as inside
from machines import c4000d_rear as rear
from machines import h500_desk as desk

AT, MON, KEYS, MOUSE = (-292, 20, 0), (142, 20, 0), (120, -225, 0), (408, -238, 0)


def art(a):
    return c4000d_art.artwork(a, rear.shield_jacks(), rear.shield_ports(), rear.card_ports())


def build(a, arts):
    m = case.materials(a)
    m = {**desk.materials(a, dict(m)), **m, "keys": geo_keys(a)}
    front, panel = case.front(m, arts)
    roof, flt = case.roof(m, arts)
    right, glass = case.side(m, case.W), case.side(m, -case.W)
    unit = [*front, *roof, *case.chassis(m, arts), *rear.wall(m, arts), *rear.fitted(m, arts), *inside.fitted(m, arts)]
    unit.sort(key=lambda o: ORDER.index(o.data.materials[0].name) if o.data.materials[0].name in ORDER else -1)
    for parts in (unit, panel, flt, right, glass):
        place(parts, AT)
    mon, screen = desk.monitor(m, arts)
    mon.append(letterbox(m, arts, screen))
    place([*mon, screen], MON)
    keys, mouse = place(desk.keyboard(m, arts), KEYS), place(desk.mouse(m, arts), MOUSE, -5)

    def at(p):
        return tuple(p[i] + AT[i] for i in range(3))

    def far():
        drop_glass()
        return [*place(far_case(m), AT), *place(desk.far_monitor(m), MON), *place(desk.far_keyboard(m), KEYS), *place(desk.far_mouse(m), MOUSE, -5)]

    return {
        "groups": {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": leads(m, arts)},
        "glass": screen,
        "panels": {
            "panel_glass": {"of": "system", "parts": glass, "pivot": at((-115, 220, 30)), "axis": (0, 0, 1), "deg": 20, "move": (-170, 0, 0), "order": 1},
            "panel_right": {"of": "system", "parts": right, "pivot": at((115, 220, 30)), "move": (170, 0, 0), "order": 1},
            "panel_front": {"of": "system", "parts": panel, "pivot": at((0, -220, 30)), "move": (0, -150, 0), "order": 1},
            "panel_filter": {"of": "system", "parts": flt, "pivot": at((0, 0, 466)), "move": (0, 0, 120), "order": 1},
        },
        "bays": {"system": tuple(at(p) for p in inside.BAY)},
        "ground": paint(m["black"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "far_size": 2048,
    }


ORDER = ("net", "veil", "lat", "lat2", "decal", "dec2")  # see-through sheets are drawn in this order: filters lie behind the punched steel


def letterbox(m, arts, screen):
    """The still is 16:10: narrow the picture to that on the 16:9 panel and lay unlit panel behind it."""
    back = screen.copy()
    back.data = screen.data.copy()
    back.name = "unlit"
    geo.bpy.context.collection.objects.link(back)
    geo.move(case.sw(back, m, arts, "void"), (0, 0.25, 0))
    k = desk.PIC_H * 1.6 / desk.PIC_W
    for v in screen.data.vertices:
        v.co.x *= k
    return back


def geo_keys(a):
    import pipeline as pl

    return pl.material("keys", "#ffffff", 0.48, tex=f"{a}/h500_keys.png")


def usb_at(m, arts, n, y):
    """Plug n of the lower blue row, standing on its end."""
    x, z = rear.ring_at("usb3", n)
    x += AT[0]
    return (x, z), [geo.move(geo.move(ob, rot=(0, 90, 0)), (x, y, z)) for ob in up.usb_plug(m, arts, 1.9)]


def leads(m, arts):
    back = AT[1] + case.B
    y = back - rear.POCKET + 1
    out = []
    (x0, z0), p = usb_at(m, arts, 4, y)
    out += p
    (x1, z1), p = usb_at(m, arts, 0, y)
    out += p
    kx, ky, kz = (p + q for p, q in zip(desk.KCORD, KEYS, strict=True))
    out.append(geo.tube("kcable", [(kx, ky - 3, kz), (kx, ky + 14, 8), (kx - 8, ky + 36, 2.2), (60, -70, 2.2), (-90, 40, 2.2), (-130, 200, 2.2), (-150, back + 66, 2.2), (x0 + 26, back + 100, 14),
                                   (x0 + 4, back + 108, 120), (x0, back + 100, z0 - 70), (x0, back + 76, z0 - 12), (x0, y + 46, z0)], 1.9, m["cable"], 7, 5))  # fmt: skip
    out.append(geo.tube("mcable", [(MOUSE[0] + 5, MOUSE[1] + 60, 12), (MOUSE[0] + 7, MOUSE[1] + 80, 6), (416, -90, 1.9), (380, 60, 1.9), (300, 230, 1.9), (120, back + 40, 1.9), (-60, back + 90, 1.9),
                                   (x1 + 60, back + 118, 20), (x1 + 8, back + 120, 160), (x1, back + 112, z1 - 80), (x1, back + 84, z1 - 12), (x1, y + 46, z1)], 1.9, m["cable"], 7, 5))  # fmt: skip
    dx, dz = rear.card_at("dp", 1)
    dx += AT[0]
    dy = back - rear.POCKET + 1.6
    out += [geo.move(o, (dx, dy, dz)) for o in desk.dp_plug(m)]
    mx, my = MON[0] - 60, MON[1] + 26
    out.append(geo.tube("vcable", [(mx, my, 184), (mx, my + 1, 150), (mx - 4, my + 24, 90), (mx - 14, my + 84, 24), (mx - 50, 190, 3.2), (10, back + 20, 3.2), (-120, back + 90, 3.2), (dx + 60, back + 110, 30),
                                   (dx + 6, back + 116, 120), (dx, back + 104, dz - 50), (dx, back + 74, dz - 6), (dx, dy + 52, dz)], 3.1, m["cable"], 9, 6))  # fmt: skip
    return out


def drop_glass():
    """The far bake makes see-through paint solid: take the pane off, so the picture shows what stands behind it, and turn the gloom
    behind the punched steel into a black board close enough for the bake to find in the holes."""
    ob = geo.bpy.data.objects["system"]
    slot = {n: next(i for i, q in enumerate(ob.data.materials) if n in q.name) for n in ("glass", "veil")}
    ob.data.materials[slot["veil"]].blend_method = "OPAQUE"
    for q in ob.data.materials:
        if "print" in q.name:
            q["flat"] = [0.02] * 3  # the roof under the net is black, though its sheet's paint is white
    back = AT[1] + case.B
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    for f in [f for f in bm.faces if f.material_index == slot["veil"]]:
        for v in f.verts:
            if abs(v.co.y - back + 29.2) < 0.5:
                v.co.y = back - 6
    geo.bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == slot["glass"]], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def far_case(m):
    """Hollow case: skin, tray, and the parts behind the glass as plain blocks."""
    k = m["black"]
    W, F, B, S = case.W, case.F, case.B, case.S

    def b(w, d, h, x, y, z):
        return geo.box("f", (w, d, h), (x, y, z), k, 0)

    fr = [(-W, 1.5), (-94, 1.5), (-69, 16.2), (69, 16.2), (94, 1.5), (W, 1.5), (W, 465), (-W, 465)]
    c = inside.B
    out = [geo.prism("f", fr, "y", F, S, k), b(2 * W, B - S, 6.6, 0, (S + B) / 2, 459.4), b(2 * W, B - S, 98, 0, (S + B) / 2, 29), b(28, B - S, 332, W - 14, (S + B) / 2, 127),
           b(2 * W - 28, 14, 332, -14, B - 7, 127), b(3, 20, 332, -W + 1.5, S + 10, 127), b(3, 16, 332, -W + 1.5, B - 9, 127), b(3, B - S - 36, 17, -W + 1.5, (S + B) / 2, 442),
           b(35, 27, 325, 69, c - 295.5, 127), b(109, 267, 39, 18.5, c - 157, 214.5), b(83, 67, 126, -31, c - 139.5, 274), b(120, 25, 120, -5, c - 186.5, 277), b(38, 7, 146, 61, c - 224, 266),
           b(120, 26, 120, -34, B - 26, 312), b(120, 25, 120, 0, S + 17, 172), b(40, 40, 30, 70, c - 60, 340)]  # fmt: skip
    out += [b(49, 35, 29, s * 90, B - 18, 0) for s in (-1, 1)]
    return out
