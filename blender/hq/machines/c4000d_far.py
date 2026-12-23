"""Far version of the Corsair 4000D: the plain hollow shape, and what the finished machine must change before its picture is baked onto it.

The bake looks straight in from 14 mm outside the plain shape and draws about a texel a millimetre. So thin metal rims are widened,
see-through layers are made solid or taken away, and wires that stand free of everything are left out."""

import math

import geo
from machines import c4000d_board as bd
from machines import c4000d_in as inside
from machines import c4000d_rear as rear
from machines.c4000d_case import B, F, S, W


def prepare(arts, at):
    """Change the joined near model in place; `at` is where the case stands, x and y."""
    ob = geo.bpy.data.objects["system"]
    slot = {
        n: next(i for i, q in enumerate(ob.data.materials) if q.name.split(".")[-1] == n)
        for n in ("glass", "veil", "print", "steel", "black")
    }
    ob.data.materials[slot["veil"]].blend_method = "OPAQUE"
    ob.data.materials[slot["print"]]["flat"] = [
        0.02
    ] * 3  # the roof under the net is black, though its sheet's paint is white
    ax, ay = at
    back = ay + B
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.loops.layers.uv["art"]
    hub = rear.R(149.3, 94)
    gone = []
    for f in bm.faces:
        c = f.calc_center_median()
        if f.material_index == slot["glass"]:
            gone.append(f)  # the bake would paint the pane solid
        elif f.material_index == slot["steel"] and -79 < c.x - ax < -70:
            gone.append(f)  # wire clips of the cooler
        elif f.material_index == slot["veil"] and abs(c.y - back + 29.2) < 0.5:
            for v in f.verts:
                v.co.y = back - 3.3  # gloom close behind the grille, in front of the fan
        elif (
            f.material_index == slot["print"]
            and abs(c.y - back + 4.4) < 0.1
            and math.hypot(c.x - ax - hub[0], c.z - hub[1]) < 20
        ):
            gone.append(f)  # the fan's label: drawn anew below
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")

    # what lies behind a see-through strip is asked for once a face: cut the strips across the hub, so its white half gets faces of its own
    for z in (hub[1] - 16, hub[1]):
        strips = [
            f
            for f in bm.faces
            if "lat2" in ob.data.materials[f.material_index].name
            and abs(f.calc_center_median().x - ax - hub[0]) < 19
            and f.calc_center_median().z > 280
        ]
        geo.bmesh.ops.bisect_plane(
            bm,
            geom=[*strips, *{e for f in strips for e in f.edges}, *{v for f in strips for v in f.verts}],
            plane_co=(0, 0, z),
            plane_no=(0, 0, 1),
        )

    def patch(pts, y, mat, swatch=None):
        f = bm.faces.new([bm.verts.new((x + ax, y + ay, z)) for x, z in pts])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        f.material_index = slot[mat]
        if swatch:
            u0, v0, u1, v1 = arts["sw_" + swatch][0]
            for lp in f.loops:
                lp[lay].uv = (u0 + u1) / 2, (v0 + v1) / 2

    def block(x, z, w, h, y, mat, swatch=None):
        patch(
            [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)],
            y,
            mat,
            swatch,
        )

    def rim(x, z, w, h, y, t=1.1):
        for s in (-1, 1):
            block(x + s * (w - t) / 2, z, t, h, y, "steel")
            block(x, z + s * (h - t) / 2, w - 2 * t, t, y, "steel")

    block(hub[0], hub[1] - 9, 38, 18, B - 3.2, "steel")
    y = B - rear.POCKET + 1.2
    for kind, h, c, _t in rear.RING:
        if kind not in ("usb2", "usb3", "hdmi", "dp", "rj"):
            continue
        x, z = rear.R(rear.BOARD + h, rear.IO[1] - 79.4 + c)
        w, d = rear.SIZE[kind]
        block(x, z, w - 1, d - 1, y - 0.1, "print", "deep")
        rim(x, z, w + 0.4, d + 0.4, y)
        if kind == "usb3":
            block(x + 0.8, z, 1.8, d - 3, y - 0.05, "print", "blue")
    for kind, w, d in (("dp", 17.4, 6.4), ("hdmi", 15.4, 6.2)):
        for i in range(len(rear.CARD[kind])):
            x, z = rear.card_at(kind, i)
            block(x, z, w - 1, d - 1, y - 0.1, "print", "deep")
            rim(x, z, w, d, y)
    for rx, dz in ((10.8, 36), (219, 36), (11, 407.5), (219, 407)):  # case screws: lime ring round a black head
        x, z = rear.R(rx, dz)
        for r, e, mat, sw in ((5.6, 12.7, "print", "lime"), (4.1, 12.8, "black", None)):
            patch(
                [(x + r * math.cos(math.pi * i / 6), z + r * math.sin(math.pi * i / 6)) for i in range(12)],
                B + e,
                mat,
                sw,
            )
    bm.to_mesh(ob.data)
    bm.free()


def on_board(f, pts):
    return [(B - d, z) for d, z in inside.of(f, pts)]


def shell(m):
    """Skin, tray, and the parts behind the glass as plain blocks."""
    k = m["black"]

    def b(w, d, h, x, y, z):
        return geo.box("f", (w, d, h), (x, y, z), k, 0)

    fr = [(-W, 1.5), (-94, 1.5), (-69, 16.2), (69, 16.2), (94, 1.5), (W, 1.5), (W, 465), (-W, 465)]
    c = inside.B
    out = [geo.prism("f", fr, "y", F, S, k), b(2 * W, B - S, 6.6, 0, (S + B) / 2, 459.4), b(2 * W, B - S, 98, 0, (S + B) / 2, 29), b(28, B - S, 332, W - 14, (S + B) / 2, 127),
           b(2 * W - 28, 14, 332, -14, B - 7, 127), b(3, 20, 332, -W + 1.5, S + 10, 127), b(3, 16, 332, -W + 1.5, B - 9, 127), b(3, B - S - 36, 17, -W + 1.5, (S + B) / 2, 442),
           b(35, 27, 325, 69, c - 295.5, 127), b(109, 267, 39, 18.5, c - 157, 214.5), b(120, 25, 120, inside.FAN_X, c - 186.5, 277), b(38, 7, 146, 61, c - 224, 266),
           b(120, 26, 120, -34, B - 26, 312), b(120, 25, 120, 0, S + 17, 172)]  # fmt: skip
    # cooler in its real outline, the board's two heat sinks
    out.append(geo.prism("f", [inside.fin_at(p) for p in inside.FIN], "x", inside.STACK[0] - 0.4, inside.STACK[1], k))
    vrm = [(35, 185), (110, 185), (165, 480), (165, 680), (190, 860), (190, 965), (35, 965)]
    top = [
        (190, 300),
        (520, 25),
        (830, 40),
        (930, 75),
        (900, 160),
        (470, 160),
        (470, 760),
        (445, 878),
        (225, 878),
        (190, 800),
    ]
    out += [
        geo.prism("f", on_board(bd.one, vrm), "x", inside.X - 32, 87, k),
        geo.prism("f", on_board(bd.one, top), "x", inside.X - 26, 87, k),
    ]
    for s in (-1, 1):
        low = [(s * W, B - 33), (s * W, B - 3), (s * 80, B - 3), (s * 80, B - 33)]
        out.append(
            geo.hull(
                "f",
                [(x, y, 0) for x, y in low],
                [(x, y, 29) for x, y in ((s * W, B - 35), (s * W, B), (s * 66, B), (s * 66, B - 35))],
                k,
            )
        )
    return out
