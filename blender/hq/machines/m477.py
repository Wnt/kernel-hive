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
    k = m["white"]
    b = case.block
    d = case.deck
    X = case.X
    def plan(i):
        return case.inset(-X, X, -238, 217, (14, 22, 22, 14), i, 3)

    body = geo.loft("f", [geo.xy(plan(1), lambda x, y: 5.2 if y < -215 else 1), geo.xy(plan(0), 6), geo.xy(plan(0), lambda x, y: d(y) - 4), geo.xy(plan(3.5), lambda x, y: d(y))], k)
    out = [body, b(-150, 112, 6, 216, 270, 307, k, 0, "f"), geo.prism("f", [(217, 20), (234, 20), (234, 288), (226, 301), (217, 301)], "x", case.DX0, case.DX1, k)]
    out.append(geo.loft("f", [geo.xy(case.rr(-X, case.XL, -128.5, 217, (6, 1, 20, 3), 2), z) for z in (262, 332)], k))
    out.append(geo.loft("f", [geo.xy(case.rr(case.XR, X, -67, 217, (3, 20, 1, 6), 2), z) for z in (262, 332)], k))
    out.append(b(-150, 112, 212, 217, 305, 332, k, 0, "f"))
    tray = case.rr(-146, 89, -145, 6, (12, 1, 1, 12), 2)
    out.append(geo.loft("f", [geo.xy(tray, lambda x, y: d(y) - 1), geo.xy(tray, lambda x, y: d(y) + 7.8)], k, False, True))
    S = top
    out.append(geo.loft("f", [geo.xy(case.inset(-S.SX, S.SX, S.SF, S.SB, 18, i, 3), z) for i, z in ((9, 331), (0, 343), (0, 363), (2, 364.6))], k))
    prof = [(-209, 363), (8, 363), (61, 379), (124, 389), (134, 397), (131, 403), (-168, 403), (-200, 401), (-209, 396)]
    ob = geo.prism("f", prof, "y", S.FF, S.FB, k)
    x0, y0, y1 = S.WELL
    geo.cut(ob, [geo.prism("c", [(x0, 382), (21, 382), (150, 404.5), (150, 420), (x0, 420)], "y", y0, y1, None)])
    out.append(ob)
    out.append(b(-170, -9, 210, 226, 355, 399, k, 0, "f"))
    secs = [[geo.Vector(q) for q in ((14, y, 364), (209, y, 364), (205, y, h), (110, y, 367 + (h - 367) * 0.52), (14, y, 366))] for y, h in ((-56, 384), (45, 377.8), (149, 384))]
    out.append(geo.loft("f", secs, k))
    out.append(b(-56, 4, 101, 105, 382, 413, k, 0, "f"))
    out.append(b(-56, 4, 3, 7, 382, 413, k, 0, "f"))
    pane = geo.loft("f", [geo.xz(geo.rrect(w, h, 8, 2), y) for w, h, y in ((128.6, 99, 0.35), (128.6, 99, 10), (108, 78, 16))], k)
    out.append(top.tilted(pane))
    out.append(geo.prism("f", [(-90, 330), (-90, 351), (-140, 351), (-164, 336), (-155, 330)], "x", -209, -80, k))
    return place(out, AT)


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

    return {
        "groups": {"system": body, "scanner": scanner, "cables": cords},
        "glass": glass,
        "ground": paint(m["white"]),
        "far": lambda: far_solids(m),
        "noao": ("cables",),
        "far_size": 2048,
        "under": 40,
        "ao_size": {"system": (2048, 2048), "scanner": (2048, 2048)},
        "panels": {
            "panel_scanner_lid": {"of": "scanner", "parts": lid, "pivot": at(0, 214, 354), "axis": (1, 0, 0), "deg": -64, "order": 1},
            "panel_front_door": {"of": "system", "parts": front, "pivot": at(0, -229, 69), "axis": (1, 0, 0), "deg": 90, "order": 1},
            "panel_paper_tray": {"of": "system", "parts": tray, "pivot": at(0, -238, 5), "move": (0, -260, 0), "order": 1},
            "panel_rear_door": {"of": "system", "parts": back, "pivot": at(0, 224, 21), "axis": (1, 0, 0), "deg": -90, "order": 1},
        },
        "bays": {"system": (at(-190, -204, 68), at(190, 188, 240))},
    }
