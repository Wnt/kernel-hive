"""IBM PC 300PL type 6862 (Pentium II, 1998) for the stations nt4, netbsd14 and oberon: desktop case, G42 display,
KB-7953 keyboard, ScrollPoint mouse and their cords. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the computer opens:
  1 panel_monitor, panel_cords   the display with its own two cords; it stands on the cover and rides up with it
  1 panel_cover   the whole plastic: lid, ribbed module, ribbed front, bezels and blue bar; unlocked at the rear it goes up
                  320 mm and forward 52 on one slanted line. Both drives stay in the sheet-metal chassis.
No photo shows the cover on its way off: the latches at the rear edge are photographed, the direction is an inference.
"""

import math
import sys

import commodore as cbm
import geo
import panels
import pipeline as pl
import ports

from machines import paint, place
from machines import pc300pl_art as print_art
from machines import pc300pl_case as case
from machines import pc300pl_input as inp
from machines import pc300pl_live as live
from machines import pc300pl_monitor as mon
from machines import pc300pl_rear as rear

UNIT = (0, -95, 0)
MON = (0, UNIT[1] + 18, case.H + 0.3)  # on its feet: level with the lid, the far bake would take the foot's underside for the outside
KEYS = (-14, -232, 0)
MOUSE = (292, -232, 0)
LIFT = (0, -52, 320)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#c9c6b6", 0.6, normal=0.4, **g),
        "mon": pl.material("mon", "#c9c6b8", 0.58, normal=0.3, **g),
        "bar": pl.material("bar", "#5a5fa8", 0.55, normal=0.3, **g),
        "zinc": pl.material("zinc", "#b0b2b2", 0.48, 0.1),
        "tin": pl.material("tin", "#e2ded6", 0.32, 0.62),
        "steel": pl.material("steel", "#d8d8d4", 0.36, 0.35),
        "key": pl.material("key", "#d6d3c6", 0.55, tex=f"{a}/pc_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/pc_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/pc_plates.png"),
        "screen": pl.material("screen", "#151a1b", 0.12),
        "tube": pl.material("tube", "#151a1b", 0.12),
    }
    m["print"] = m["plate"]
    m["plate"]["flat"] = m["cream"]["flat"]  # the paint the far bake puts under prints on parts folded into the sheet
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def ps2_plug(m, x, y, z, mat):
    out = [geo.move(p, (0, y, 0)) for p in ports.minidin_plug(m, x, z, 0.8, mat, 14)]
    return out, (x, y + 31, z)


def cables(m):
    ux, uy = UNIT[0], UNIT[1]
    face, c = uy + rear.SHIELD, m["cord"]
    """(cords of the keyboard and mouse, cords of the display)."""
    out = []
    # keyboard cord: along the gap, up the left side, round to the lower socket
    x, z = rear.KBD
    p, e = ps2_plug(m, ux + x, face, z, "lilac")
    kx, ky, kz = (a + b for a, b in zip(inp.CORD, KEYS, strict=True))
    out += p
    out.append(geo.tube("cord", [(kx, ky + 3, kz), (kx, ky + 10, kz - 1), (kx - 14, ky + 19, 6), (kx - 60, ky + 21, 2.8), (-120, ky + 21, 2.8), (-226, ky + 26, 2.8), (-252, ky + 62, 2.8), (-256, uy + 200, 2.8),
                                 (-262, uy + 410, 2.8), (-236, uy + 482, 2.8), (e[0] - 32, uy + 500, 3), (e[0] - 5, uy + 478, 8), (e[0], e[1] + 8, e[2] - 1), (e[0], e[1] - 2, e[2])], 2.4, c, 7, 4))  # fmt: skip
    # mouse cord: along the right side to the upper socket
    x, z = rear.MOUSE
    p, e = ps2_plug(m, ux + x, face, z, "cord")
    out += p
    mx, my = MOUSE[0], MOUSE[1] + inp.LEN / 2
    out.append(geo.tube("cord", [(mx, my + 9, 10.5), (mx, my + 18, 9.5), (mx - 4, my + 50, 2.6), (mx - 24, my + 130, 2.4), (mx - 30, uy + 300, 2.4), (mx - 44, uy + 440, 2.4), (170, uy + 520, 2.4), (20, uy + 530, 2.4),
                                 (e[0] + 50, uy + 522, 2.6), (e[0] + 8, uy + 496, 14), (e[0], e[1] + 10, e[2] - 1), (e[0], e[1] - 2, e[2])], 2.2, c, 7, 4))  # fmt: skip
    own, out = out, []
    # display: fixed video cord with its ferrite, fixed mains cord
    vx, vz = rear.VGA
    out += [geo.move(q, (0, face, 0)) for q in ports.dsub_plug(m, vx, vz, 0, 31, 16.5, 40, "cord", 24.99, 8.0, 3.4, 10)]
    out += [geo.box("hoodrib", (31.8, 1.4, 17.2), (vx, face + 12 + 4 * i, vz - 8.6), c, 0.3, 1) for i in range(6)]
    back, foot = MON[1] + mon.D - mon.BOW, MON[2] + mon.STAND
    sx, sz = mon.VIDEO[0], foot + mon.VIDEO[1]
    path = [(sx, back - 18, sz), (sx, back + 4, sz), (sx - 2, back + 34, sz - 14), (sx - 12, back + 66, 130), (sx - 32, back + 100, 52), (sx - 62, back + 134, 12), (sx - 112, back + 160, 4.2), (sx - 170, back + 172, 4.2), (vx + 16, back + 156, 5), (vx + 1, face + 104, 10), (vx, face + 74, vz - 1), (vx, face + 54, vz)]
    out.append(geo.tube("video", path, 3.8, c, 8, 3))
    out.append(ferrite(m, (sx - 21, back + 82.5, 90), (-20, 34, -78)))
    hx, hz = mon.MAINS[0], foot + mon.MAINS[1]
    out.append(ports.grip("relief", ports.relief(13, back - 18, back + 22, 6, 9.5), c, hx, hz))
    path = [(hx, back + 18, hz), (hx + 2, back + 40, hz - 12), (hx + 10, back + 66, 130), (hx + 22, back + 78, 44), (hx + 34, back + 92, 6), (hx + 48, back + 120, 4), (hx + 52, back + 150, 12), (hx + 52, back + 166, 16.6)]
    out.append(geo.tube("mains", path, 3.8, c, 8, 3))
    return own, out + schuko(m, (hx + 52, back + 162, 16.6))


def ferrite(m, at, along):
    a = geo.Vector(along).normalized()
    q = geo.Vector((0, 0, 1)).rotation_difference(a).to_matrix().to_4x4()
    ob = geo.cylinder("ferrite", 9.5, -17, 17, "z", m["cord"], (0, 0), 16, 2.0)
    ob.data.transform(geo.Matrix.Translation(geo.Vector(at)) @ q)
    return ob


def schuko(m, at):
    """Straight Schuko plug lying on the desk, pins to the rear."""
    x, y, z = at
    s = [(4.8, 0), (6.5, -3), (6.5, -20), (11, -26), (16.6, -34), (16.6, -51), (15.6, -52)]
    out = [geo.loft("schuko", [geo.xz(ports.circle(r, 20, x, z), y - d) for r, d in s], m["cord"])]
    geo.shade(out[0], math.radians(38))
    return out + [geo.cylinder("spin", 2.4, y + 51, y + 71, "y", m["steel"], (x + q * 9.5, z), 10) for q in (-1, 1)]


def pocket(ob, x, z):
    """Drop the walls and the floor a cut leaves: they would stand in front of the real recess and shade it."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gone = []
    for f in bm.faces:
        c = f.calc_center_median()
        deep = max(v.co.y - case.bow(v.co.x) for v in f.verts) > 1.5
        if deep and all(x[0] < v.co.x < x[1] and z[0] < v.co.z < z[1] for v in f.verts) and c.y < 4:
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def far_solids(m):
    """Few, large, flat faces: the rear is one plane at the sheet, so that ports, slots and fan are baked as one picture."""
    k, w, trim = m["cream"], case.W, case.trim
    y1 = rear.FACE - 0.5  # just inside the sheet: a far face in front of it would shade it
    out = []

    def bowed(x0, z0, z1, back, n):
        f = [(x, case.bow(x) + 0.5) for x in case.spread(x0, w / 2, (w / 2 - x0) / n)]
        out.append(geo.prism("f", [*f, (w / 2, back), (x0, back)], "z", z0, z1, k))

    bowed(case.STEP_X, case.SEAM_Z, case.H, y1, 6)
    bowed(case.SEAM_X, case.LOW_Z, case.SEAM_Z, y1, 3)
    out.append(geo.box("f", (-case.STEP_X * -1 + w / 2, y1, case.STEP_Z - 1.5), ((case.STEP_X - w / 2) / 2, y1 / 2, 1.5), k, 0))
    out.append(geo.box("f", (221 - case.STEP_X, y1, case.SEAM_Z - 1.5), ((221 + case.STEP_X) / 2, y1 / 2, 1.5), k, 0))
    for ob in out:
        trim(ob, (0, 1, 0), (0, 0, -1))
    trim(out[1], (0, 0, 1), (-1, 0, 0))
    trim(out[2], (1, 0, 0))
    trim(out[3], (0, 0, 1), (-1, 0, 0))
    out.append(geo.face("f", [(-w / 2, y1, 1.5), (w / 2, y1, 1.5), (w / 2, y1, case.H), (case.STEP_X, y1, case.H), (case.STEP_X, y1, case.STEP_Z), (-w / 2, y1, case.STEP_Z)], (0, 1, 0), k))
    lip = geo.box("f", (w / 2 - case.STEP_X, case.REAR - y1, 2.5), ((w / 2 + case.STEP_X) / 2, (case.REAR + y1) / 2, case.H - 2.5), k, 0)
    out.append(trim(lip, (0, -1, 0)))
    y0 = case.bow(case.SEAM_X)
    out.append(trim(geo.hull("f", [(51, y0, 28.5), (51, y0, 69), (-14, -1, 69), (-14, -1, 40)], [(51, 0, 28.5), (51, 0, 69), (-14, 0, 69), (-14, 0, 40)], k), (0, 1, 0), (1, 0, 0)))
    f = [(x, case.bow(x) + 1.7) for x in case.spread(-110, 36, 50)]
    out.append(trim(geo.prism("f", [*f, (36, 0), (-110, 0)], "z", 50, 68.4, k), (0, 1, 0)))
    # the recess of the diskette slot, which the baked light needs as a real hollow
    o = [(-75, 108.6), (37.2, 108.6), (37.2, 97.4), (5, 97.4), (5, 80.8), (-50, 80.8), (-69, 86.4)]
    i = [(-59, 106.6), (36.4, 106.6), (36.4, 96.6), (0.6, 96.6), (0.2, 95.8), (-46, 95.8), (-58.6, 96.4)]
    y = case.bow(-10) + 16
    geo.cut(out[0], [geo.prism("s", o, "y", -40, 3, None)])
    pocket(out[0], (-76, 38), (80.5, 108.9))
    a, b = [geo.Vector((x, case.bow(x) + 0.5, z)) for x, z in o], geo.xz(i, y)
    out += [case.facing(geo.loft("f", [a, b], k, False, False), (-14, y - 8, 96), True), geo.face("f", b, (0, -1, 0), k)]
    place(out, UNIT)
    out += place(mon.far(k), MON) + place(inp.far_keys(k), KEYS) + place(inp.far_mouse(k), MOUSE)
    return out


def build(a, arts):
    m = materials(a)
    cover = case.plastic(m, arts)
    body = rear.metal(m, arts) + case.cd_drive(m, arts)
    core = geo.box("fill_core", (424, 356, 100), (0, 212, 5), m["void"], 0)
    geo.cut(core, [geo.box("s", (140, 160, 20), (132.5, 90, 96), None, 0)], m["void"])  # room for the CD tray
    body.append(core)
    parts, glass = mon.monitor(m, arts)
    keys, rat, (cords, video) = inp.keyboard(m, arts), inp.mouse(m, arts), cables(m)
    for group in (cover, body, parts, keys, rat, cords, video):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*cover, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE)
    uy = UNIT[1]
    # the border of the tube has to stay in `groups` for near and far; only the case that opens carries it on the panel
    opens, edge = "--case" in sys.argv, parts[-1]
    up = {"pivot": (0, uy, 64), "move": LIFT, "order": 1}
    kit = {
        "groups": {"system": body, "monitor": [] if opens else [edge], "keyboard": keys, "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"system": (4096, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (1024, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_cover": {"of": "system", "parts": cover, **up},
            "panel_monitor": {"of": "monitor", "parts": parts if opens else parts[:-1], **up},
            "panel_cords": {"of": "cables", "parts": video, **up},
        },
        "controls": live.controls({"system": [*body, *cover], "monitor": parts, "keyboard": keys}, UNIT),
        # the drives fill the front right: free room behind them and to their left
        "bays": {"system": ((-214, uy + 215, 6), (214, uy + 380, 110)), "board": ((-214, uy + 32, 6), (-72, uy + 215, 110))},
    }  # fmt: skip
    if opens:  # the picture rides with the display
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(LIFT, 0.001)
        clear(cover, body, uy)
    return kit


def clear(cover, body, uy):
    """Say whether the cover meets the chassis anywhere on its way off."""
    from mathutils.bvhtree import BVHTree

    def tree(ob, d=(0, 0, 0)):
        return BVHTree.FromPolygons([v.co + geo.Vector(d) for v in ob.data.vertices], [p.vertices[:] for p in ob.data.polygons])

    still = [(o.name, tree(o)) for o in body if not o.name.startswith("fill_")]
    hit = {}
    for i in range(1, 81):
        d = [v * i / 80 for v in LIFT]
        for o in cover:
            if not o.name.startswith("fill_"):
                t = tree(o, d)
                for n, s in still:
                    if t.overlap(s):
                        hit.setdefault((o.name.split(".")[0], n.split(".")[0]), []).append(round(d[2]))
    print("[hq] cover lift:", hit or "clear", flush=True)


from machines.pc300pl_open import open_art, open_kit  # noqa: E402, F401
