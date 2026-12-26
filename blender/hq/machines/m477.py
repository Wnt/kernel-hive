"""HP Color LaserJet Pro MFP M477fdw (2015), colour laser multifunction printer, for the station hpm477.
Millimetres, front -Y; 416 W x 472 D x 400 H (HP's data sheet), 414 to the top of the feeder's paper guide.

How it opens (no tools, any order):
  panel_scanner_lid   lid with the document feeder; its front edge lifts 64 degrees (656 mm over all, HP) on the two hinges at the rear
  panel_front_door    front door with tray 1; turns 90 degrees forwards and down about its lower edge. The power button stays
  panel_paper_tray    tray 2, slides 260 mm forwards and comes out
  panel_rear_door     rear door with the outer half of the duplex path; turns 90 degrees backwards and down about its lower edge
The room behind the front door, where the four toner cartridges sit in their drawer, is empty.
Touch panel, arm and scanner unit stay on the printer. Sources of every size: m477.sources.md.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import m477_art as ma
from machines import m477_case as case
from machines import m477_live as live
from machines import m477_rear as rear
from machines import m477_top as top
from machines import paint, place

AT = (0, 2, 0)  # front door at -236, rear door at +236


def art(a):
    return ma.artwork(a)


def materials(a):
    m = {n: pl.material(n, c, 0.5) for n, c in ma.SWATCH.items()}  # folded into "print"
    return m | {
        "white": pl.material("white", "#e9ebeb", 0.42, normal=0.1, grain=a),
        "door": pl.material("door", "#e2e4e5", 0.42, normal=0.1, grain=a),
        "dark": pl.material("dark", "#383b41", 0.5, normal=0.16, grain=a),
        "gloss": pl.material("gloss", "#0c0d10", 0.07),
        "pane": pl.material("pane", "#2c3133", 0.06),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/m477_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/m477_print.png"),
        "screen": pl.material("screen", "#101114", 0.08),
    }


def far_solids(m):
    """Silhouette with every opening that shows. Faces under a printed mark stand 0.6 mm back, or the bake would hit them first."""
    k = m["white"]
    b, d, X, S = case.block, case.deck, case.X, top
    G = 0.6

    def plan(i):
        return case.inset(-X + 0.2, X - 0.2, case.F + G, case.YB - G, (14, 22, 22, 14), i, 3)

    body = geo.loft("f", [geo.xy(plan(1), lambda x, y: 5.2 if y < -215 else 1), geo.xy(plan(0), 6), geo.xy(plan(0), lambda x, y: d(y) - 4.5), geo.xy(plan(1.2), lambda x, y: d(y) - 1.7), geo.xy(plan(4), lambda x, y: d(y) - 0.4)], k)
    case.cuts(body, b(-260, 260, -89, 139, -5, 16.6))  # raised between the feet
    out = [body, b(-150, 112, 3.4, 216, 270, 306.8, k, 0, "f")]
    r = case.B - G
    out.append(geo.prism("f", [(216, 20), (r, 20), (r, 288), (r - 6.5, 299.8), (r - 8, 301), (216, 301)], "x", case.DX0, case.DX1, k))
    out.append(geo.loft("f", [geo.xy(case.rr(-X, case.XL, case.YL + G, 217 - G, (9, 1, 22, 3), 3), z) for z in (262, 332)], k))
    out.append(geo.loft("f", [geo.xy(case.rr(case.XR, X, case.YR + 0.2, 217 - G, (3, 22, 1, 9), 3), z) for z in (262, 332)], k))
    out.append(b(-150, 112, 212, 217 - G, 305, 332, k, 0, "f"))
    tray = case.rr(-146, 89, -145, 6, (13, 1, 1, 13), 2)
    out.append(geo.loft("f", [geo.xy(tray, lambda x, y: d(y) - 1), geo.xy(tray, lambda x, y: d(y) + 7.6)], k, False, True))
    out.append(geo.loft("f", [geo.xy(case.inset(-S.SX, S.SX, S.SF, S.SB, 18, i, 3), z) for i, z in ((9, 331), (1, 336.4), (0, 339), (0, 362.5), (2, 364.6))], k))
    # feeder: body with the hole of its tray, the two wings, floor, ramp and guides
    fr = (0.3, 0.3, 24, 5)
    ob = geo.loft("f", [geo.xy(case.inset(S.FX0, S.JOIN + 3, S.FF, S.FB, fr, i, 4), lambda x, y, z=z: S.crown(x) - z) for i, z in ((0, 40), (0, 3), (0.9, 0.9), (3, 0))], k)
    x0, y0, y1 = S.WELL
    case.cuts(ob, b(S.JOIN, 60, -150, 260, 340, 430), geo.prism("c", case.rr(x0, 60, y0, y1, (0.3, 0.3, 6, 6), 3), "z", 382, 430, None))
    out.append(ob)
    for q in (0, 1):
        foot = (4, 14.7, 20) if q == 0 else (26, 35, 42)
        out.append(S.wing(m, q, 1, [S.JOIN, *foot, 61, 117.6, 126, 131, 133.6]))
    out.append(b(S.JOIN, 14, y0, y1, 363, 382, k, 0, "f"))
    out.append(geo.prism("f", [(13, 378), (21.4, 381.8), (21.4, 386.2), (131.6, 402.2), (133.4, 401.4), (133.4, 389.6), (30, 376)], "y", y0, y1, k))
    for y in (103, 5):
        out.append(b(-56, 4, y - 1.6, y + 1.6, 382, 413, k, 0, "f"))
    out.append(b(-170, -9, 210, 226 - 0.2, 355, 393, k, 0, "f"))
    out.append(geo.prism("f", [(205, 392), (225.8, 392), (225.8, 393.6), (213, 399.8), (205, 399.8)], "x", -170, -9, k))
    out.append(b(14, 209.4, -74.6, 169.2, 363, 365.8, k, 0, "f"))
    secs = [[geo.Vector(q) for q in ((14, y, 364), (206.8 - e, y, 364), (204.5 - e, y, h - 1), (202 - e, y, h), (110, y, 367 + (h - 367) * 0.52), (14, y, 366))]
            for y, h, e in ((-56, 384.2, 4), (-51, 383.6, 0), (-5, 379.4, 0), (46, 377.8, 0), (98, 379.4, 0), (145, 383.6, 0), (149.8, 384.2, 4))]  # fmt: skip
    out.append(geo.loft("f", secs, k))
    pane = geo.loft("f", [geo.xz(geo.rrect(w, h, 9, 2), y) for w, h, y in ((127.6, 98, 0.35), (128.6, 99, 1.2), (128.6, 99, 10), (108, 78, 16))], k)
    out.append(top.tilted(pane))
    out += S.arm(m, 7, True)
    geo.weigh(out)  # flat faces shade flat
    return place(out, AT)


def far_marks(a, arts):
    """Model name and rear mark at full sharpness: too fine for the baked picture. One sheet, one draw."""
    ink = pl.material("farmarks", "#ffffff", 0.45, tex=f"{a}/m477_farmarks.png", blend=True)
    rect, k = arts["far_marks"], arts["name"][1]
    name = geo.decal("m", 71.4, 71.4 / k, (-111.2, case.F + 0.5, 84.5), (1, 0, 0), (0, 0, 1), ink, rect["name"])
    big = geo.decal("m", 94, 94, (-14.2, case.B + 0.06, 151.2), (-1, 0, 0), (0, 0, 1), ink, rect["bighp"])
    return [geo.join(place([name, big], AT), "farmarks")]


def without_marks(a):
    """The far bake must not see the marks that far_marks() adds."""
    import bpy

    for mat in bpy.data.materials:
        for n in mat.node_tree.nodes if mat.use_nodes else ():
            if n.type == "TEX_IMAGE" and n.image and "m477_decals" in (n.image.filepath + n.image.name):
                n.image = bpy.data.images.load(f"{a}/m477_decals_far.png", check_existing=True)


def far(a, m):
    without_marks(a)
    return far_solids(m)


# What a visitor can press or take paper from: nodes of their own in the near version, by the names of their objects.
TOUCH = {
    "button_power": ("power", "d_power"), "button_toner": ("catch", "d_toner"), "output_tray": ("outtray", "dot"),
    "key_back": ("d_back",), "key_home": ("d_home",), "key_help": ("d_help",),
}  # fmt: skip


def loose(*groups):
    """Take the touchable objects out of these lists; returns {node name: [objects]}."""
    out = {}
    for node, names in TOUCH.items():
        out[node] = [o for g in groups for o in g if o.name.split(".")[0] in names]
        if len({o.name.split(".")[0] for o in out[node]}) != len(names):
            raise ValueError(f"{node}: {names} not all modelled")
        for g in groups:
            g[:] = [o for o in g if o not in out[node]]
    return out


def build(a, arts):
    m = materials(a)
    shell = case.shell(m, arts)
    body = [*shell, *rear.cut_shell(shell[0], m), *case.upper(m), *case.deck_signs(m, arts), *case.usb_front(m), *case.out_tray(m)]
    body += [*case.power_button(m, arts), *case.rear_plate(m, arts), *case.base_strip(m)]
    body += [*rear.io_plate(m, arts), *rear.telephone(m, arts), *rear.inlet(m)]
    front, tray, back = case.front_door(m, arts), case.paper_tray(m, arts), case.rear_door(m, arts)
    pan, glass = top.panel(m, arts)
    scanner = [*top.base(m), *top.arm(m), *pan]
    lid = top.lid(m, arts)
    cords = rear.leads(m)
    for group in (body, front, tray, back, scanner, lid, cords):
        cbm.swatch(group, arts["swatch"], m["print"])
        place(group, AT)
    place([glass], AT)

    def at(x, y, z):
        return (x + AT[0], y + AT[1], z)

    mark = live.power_mark(case.F)
    place(mark, AT)
    controls = live.controls(body, mark)
    touch = loose(body, scanner)
    touch["button_power"] += mark
    return {
        "controls": controls,
        "groups": {"system": body, "scanner": scanner, "cables": cords, **touch},
        "glass": glass,
        "ground": paint(m["white"]),
        "far": lambda: far(a, m),
        "far_extra": lambda: far_marks(a, arts),
        "noao": ("cables", "key_back", "key_home", "key_help"),
        "far_size": 2048,
        "under": 40,
        "ao_size": {"system": (2048, 2048), "scanner": (2048, 2048), "output_tray": (512, 512), "button_power": (256, 256), "button_toner": (256, 256)},
        "panels": {
            "panel_scanner_lid": {"of": "scanner", "parts": lid, "pivot": at(0, 214, 354), "axis": (1, 0, 0), "deg": -64, "order": 1},
            "panel_front_door": {"of": "system", "parts": front, "pivot": at(0, -238, 67.8), "axis": (1, 0, 0), "deg": 90, "order": 1},
            "panel_paper_tray": {"of": "system", "parts": tray, "pivot": at(0, -238, 5), "move": (0, -260, 0), "order": 1},
            "panel_rear_door": {"of": "system", "parts": back, "pivot": at(0, 234, 20), "axis": (1, 0, 0), "deg": -90, "order": 1},
        },
        "bays": {"system": (at(-190, -204, 68), at(190, 188, 240))},
    }


from machines.m477_open import open_art, open_kit  # noqa: E402, F401
