"""Siemens SIMATIC IPC427C, printed SIMATIC MICROBOX PC: fanless industrial box PC, version with PROFIBUS/CAN.
Desk frame: origin at the desk-top centre, front -Y, millimetres. The unit lies on its two DIN rail clamps as in
drawing 15-1 of Siemens' manual, ports to the visitor, painted cover up. Its station is `qnx` (QNX Neutrino 6.5); the box has
no screen of its own, so the kit has no `glass`, keyboard or cables.

How it opens, in this order (manual pages 63-79):
  1 panel_battery       battery cover, its screw and the cell come forward, 45 mm
  2 panel_cover_screws  six T10 screws rise 45 mm
  3 panel_cover         the painted cover lifts 110 mm
  4 panel_cf            CompactFlash cover turns 180 degrees about the black plug and leaves with the rear panel, 190 mm
  4 panel_rear          rear panel with its four screws, lugs and plug, 190 mm backwards
  5 panel_drive         2.5 inch drive in its holder slides 110 mm out through the rear
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import paint, place
from machines import simatic_art as print_art
from machines import simatic_case as case
from machines import simatic_inside as inside
from machines import simatic_live as live
from machines import simatic_ports as front
from machines import simatic_print as cover_art

FOOT = 8.41
UNIT = (-case.W / 2, -case.D / 2, FOOT)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cover": pl.material("cover", "#ffffff", 0.5, tex=f"{a}/si_cover.png", normal=0.12, **g),
        "zinc": pl.material("zinc", "#b2b9b9", 0.42, 0.48, speck=f"{a}/si_zinc.png", normal=0.04, **g),
        "bluezinc": pl.material("bluezinc", "#969ea6", 0.42, 0.55),
        "alu": pl.material("alu", "#b9bab8", 0.5, 0.5, normal=0.1, **g),
        "steel": pl.material("steel", "#c4c5c1", 0.34, 0.85),
        "screw": pl.material("screw", "#9ea3a1", 0.5, 0.5),
        "dim": pl.material("dim", "#2b2d2e", 0.85),
        "nickel": pl.material("nickel", "#959283", 0.36, 0.8),
        "chromate": pl.material("chromate", "#b3bd62", 0.38, 0.6),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/si_print.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/si_decals.png", blend=True),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `print`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    m["brass"], m["peach"] = m["gold"], m["contact"]
    return m


def darken(mat, k):
    """Metal is baked as plain paint for the far version; without its reflections it must be a tone darker."""
    sock = mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    if sock.links:
        sock = sock.links[0].from_node.inputs["B"]
    sock.default_value = (*(c * k for c in sock.default_value[:3]), 1)
    if "flat" in mat:
        mat["flat"] = [c * k for c in mat["flat"]]


def back_slots(arts):
    """Close every opening 4-5 mm behind its sheet on the finished machine: the far version's bake reaches no deeper.
    Black walls, and just before them the coloured parts that the slots show. Runs after near.glb is written, as
    `far` is the last thing build.py asks the kit for."""
    import bmesh
    import bpy

    me = bpy.data.objects["system"].data
    ink = [x.name.split(".")[1] for x in me.materials].index("print")  # named system.<material> by now
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.loops.layers.uv["art"]

    def quad(pts, col):
        f = bm.faces.new([bm.verts.new((x + UNIT[0], y + UNIT[1], z + FOOT)) for x, y, z in pts])
        f.material_index = ink
        u0, v0, u1, v1 = arts[col][0] if col in arts else arts["swatch"][col] * 2
        for lp, uv in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), strict=True):
            lp[lay].uv = uv

    def ports(x0, x1, z0, z1, col="void", y=4.3):
        quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], col)

    def top(x0, x1, y0, y1, col="void", z=40.5):
        quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col)

    for x0, x1, z0 in ((4, 81, 5), (81, 183, 16), (183, 258, 5)):
        ports(x0, x1, z0, 43, y=4.5)
        quad([(x1, 128.4, z0), (x0, 128.4, z0), (x0, 128.4, 43), (x1, 128.4, 43)], "void")
    for r in ((6, 41, 10.4, 12, "pcb"), (66, 80, 10.4, 12, "pcb"), (31.5, 35.5, 18, 31, "disc_blue"), (37.5, 41, 18, 31, "disc_blue"), (47, 53, 20, 34, "wire_red"),
              (54, 61, 19, 26.5, "box_red"), (66.5, 69.6, 17, 27.5, "disc_blue"), (72, 75, 17, 27.5, "copper"), (48.4, 58.6, 13, 18.6, "greendark"),
              (119, 125, 20.6, 23.4, "tantal"), (131.5, 138, 20.6, 23.4, "tantal"), (241.6, 246, 4, 20, "teal")):  # fmt: skip
        ports(*r)
    for x, z in front.USB:  # flat fronts for the sockets, whose small parts smear in the bake
        ports(x - 6, x + 6, z - 2.6, z + 2.6, y=-0.35)
        ports(x - 5.4, x + 5.4, z - 0.6, z + 1.3, "slate_dk", y=-0.4)
    x, z = front.COM
    quad([(x - 7, -6.1, z - 3.6), (x + 7, -6.1, z - 3.6), (x + 8, -6.1, z + 3.6), (x - 8, -6.1, z + 3.6)], "dark")
    for n, h in ((5, 1.42), (4, -1.42)):
        for i in range(n):
            a = x + (i - (n - 1) / 2) * 2.77
            ports(a - 0.45, a + 0.45, z + h - 0.45, z + h + 0.45, "gold", y=-6.2)
    top(4, 258, 2.2, 17, z=40.4)
    top(124.8, 160, 1.8, 16, "usbcan")
    for x0, x1 in ((168.8, 186), (189.6, 206.8)):
        top(x0, x1, 2.4, 15.9, "cangrey")
    for col, x0, x1, y0, y1 in (("tested", 168.8, 186, 10.2, 15.8), ("bluetag", 192, 205, 8.4, 15)):
        quad([(x1, y1, 40.6), (x0, y1, 40.6), (x0, y0, 40.6), (x1, y0, 40.6)], col)
    bm.to_mesh(me)
    bm.free()


def far_solids(m, arts):
    import bpy

    back_slots(arts)
    tone = {"zinc": 0.72, "bluezinc": 0.55, "alu": 0.7, "steel": 0.45, "screw": 0.6, "nickel": 0.6, "chromate": 0.8}
    for mat in bpy.data.objects["system"].data.materials:  # copies named system.<material>
        k = tone.get(mat.name.split(".")[1])
        if k:
            darken(mat, k)
    z, c = m["zinc"], case
    prof = [(1, 0), *c.LOW, (261, 0), (261, 43), (259, c.H), (3, c.H), (1, 43)]
    out = [geo.prism("f", prof, "y", 0, c.D, z)]
    x0, y0, w, d = cover_art.COVER
    out.append(geo.box("f", (w, d, 1.5), (x0 + w / 2, y0 + d / 2, 45), z, 0))
    for i in range(13):
        x = 87.5 + 7.32 * i
        out.append(geo.hull("f", [(x - 1.1, 2, 0), (x + 1.1, 2, 0), (x + 1.1, 131, 0), (x - 1.1, 131, 0)],
                            [(x - 2, 2, 12), (x + 2, 2, 12), (x + 2, 131, 12), (x - 2, 131, 12)], z))  # fmt: skip
    for x in (43.5, 218.5):
        out.append(geo.box("f", (50, 50, FOOT), (x, 69.6, -FOOT), z, 0))
    out.append(geo.box("f", (26, 5.4, 9), (front.DVI[0], -2.7, front.DVI[1] - 4.5), z, 0))
    for x, h in (front.COM, front.BUS):
        out.append(geo.box("f", (18, 5.8, 9.4), (x, -2.9, h - 4.7), z, 0))
    return place(out, UNIT)


def build(a, arts):
    m = materials(a)
    box = case.front(m, front.openings()) + case.sides(m) + case.heatsink(m) + case.clamps(m) + case.stickers(m, arts)
    body = box + front.build(m, arts) + inside.build(m, arts) + inside.rails(m) + inside.shades(m)
    rear = case.rear(m)
    hot = [p for p in body if p.name.startswith("d_hot") and max(v.co.y for v in p.data.vertices) > case.D]
    body, rear = [p for p in body if p not in hot], rear + hot
    doors = {
        "battery": (front.battery(m, arts), {"move": (0, -45, 0), "order": 1}),
        "cover_screws": (case.cover_screws(m), {"move": (0, 0, 45), "order": 2}),
        "cover": (case.cover(m, cover_art.COVER), {"move": (0, 0, 110), "order": 3}),
        "cf": (case.cf_cover(m), {"axis": (0, 1, 0), "deg": 180, "move": (0, 190, 0), "order": 4}),
        "rear": (rear, {"move": (0, 190, 0), "order": 4}),
        "drive": (inside.drive(m, arts["swatch"], arts), {"move": (0, 110, 0), "order": 5}),
    }
    for group in (body, *(p for p, _ in doors.values())):
        cbm.swatch(group, arts["swatch"], m["print"])
        place(case.outward(group), UNIT)
    ux, uy, uz = UNIT
    live.tag("door_card", *doors["cf"][0])
    pivot = {"cf": (case.CF[0] + ux, case.D + uy, case.CF[1] + uz)}
    return {
        "controls": live.controls({"system": [*body, *(p for parts, _ in doors.values() for p in parts)]}, live.LAMPS, live.PARTS, {"door_card": pivot["cf"]}),
        "groups": {"system": body}, "ground": paint(m["zinc"]), "far": lambda: far_solids(m, arts),
        "ao_size": {"system": (3072, 3072)}, "far_size": 2048,
        "panels": {f"panel_{n}": {"of": "system", "parts": p, "pivot": pivot.get(n, (0, 0, uz + 20)), **d} for n, (p, d) in doors.items()},
        # the room for PC/104 cards above the main board; everything below it is modelled as real parts
        "bays": {"system": ((ux + 84, uy + 28, uz + 37), (ux + 250, uy + 118, uz + 43))},
    }  # fmt: skip


from machines.simatic_open import open_art, open_kit  # noqa: E402, F401
