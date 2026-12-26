"""Far version of the ELEA 9003: plain solids whose colours are baked from the full model."""

import geo
from machines import elea9003_cabinet as cab
from machines import elea9003_console as con
from machines import elea9003_layout as lay
from machines import elea9003_tape as tape
from machines import elea9003_typewriter as tw

HW = lay.W / 2


def console(mat):
    yf, zf = lay.DESK
    side = [(lay.SEAM, lay.H), (0, lay.H), (0, lay.JOIN), (yf, zf), (yf + 7, zf - lay.EDGE), (207, lay.JOIN - 82), (lay.SEAM, lay.JOIN - 82)]
    out = [geo.prism("hood", side, "x", -HW, HW, mat)]
    out.append(geo.box("body", (lay.W, lay.BACK - lay.SEAM, lay.H - lay.FOOT), (0, (lay.SEAM + lay.BACK) / 2, lay.FOOT), mat, 0))
    out.append(geo.box("low", (lay.W - 14, 20, lay.JOIN - 82 - lay.FOOT), (0, 218, lay.FOOT), mat, 0))
    for s in (-1, 1):
        p = [(s * (HW - 4), 0), (s * (HW - 69), 0), (s * (HW - 281), lay.FOOT), (s * (HW - 4), lay.FOOT)]
        out.append(geo.prism("foot", p if s < 0 else p[::-1], "y", 214, lay.BACK, mat))
    out.append(geo.box("grille", (2 * HW - 160, 40, 205), (0, 350, 42), mat, 0))
    return out


def cabinet(mat):
    out = [geo.box("cab", (lay.W, cab.LONG, lay.H - lay.FOOT - 3), (0, cab.MID, lay.FOOT), mat, 0)]
    for x0, x1 in ((-HW, -cab.CORE), (cab.CORE, HW)):
        for y, s in ((cab.Y0, 1), (cab.Y1, -1)):
            out.append(geo.prism("foot", [(y, 0), (y + s * 65, 0), (y + s * 250, lay.FOOT), (y, lay.FOOT)], "x", x0, x1, mat))
    a, b = cab.plinth_side(-1), cab.plinth_side(1)
    out.append(geo.prism("plinth", [a[1], b[1], b[2], a[2]], "x", -HW + cab.BACK, HW - cab.BACK, mat))
    x, y = lay.POST
    for c in (x, x - lay.SPAN):
        out.append(geo.box("mast", (200, 180, 430), (c, y, lay.H - 3), mat, 0))
        out.append(geo.box("cap", (206, 186, 108), (c, y, 2042), mat, 0))
    out.append(geo.box("duct", (lay.SPAN - 200, 122, 98), (x - lay.SPAN / 2, y, 2046), mat, 0))
    return out


def unit(mat):
    w = tape.W
    F, D = tape.F, tape.D
    y = tape.DECK - 32
    p = [(D / 2, tape.LOW), (D / 2, lay.H), (F, lay.H), (F, tape.Z1 - 37), (y, tape.Z1 - 37), (y, tape.Z0 + 43), (F, tape.Z0 + 43), (F, tape.Z0), tape.CTRL1, tape.CTRL0, (F + 14, tape.LOW)]
    p[:2] = [(tape.STEP + 1, tape.LOW), (tape.STEP + 1, lay.H)]
    out = [geo.prism("unit", p, "x", -tape.G, tape.G, mat)]
    out.append(geo.box("body", (w, D / 2 - tape.STEP, lay.H - tape.LOW), (0, (D / 2 + tape.STEP) / 2, tape.LOW), mat, 0))
    for x0, x1 in ((-tape.G, -tape.G + 42), (tape.G - 30, tape.G)):  # the frame of the door before the recess
        out.append(geo.box("stile", (x1 - x0, y - F + 1, tape.Z1 - tape.Z0 - 80), ((x0 + x1) / 2, (y + F) / 2, tape.Z0 + 43), mat, 0))
    c = [(-125, 1120), (-112, 1025), (-90, 1002), (80, 1002), (102, 1025), (115, 1120)]
    out.append(geo.prism("cover", c, "y", F + 27, y + 1, mat))
    for s in (-1, 1):
        for y, deep in ((F + 208, 200), (D / 2 - 50, 90)):
            out.append(geo.box("base", (70, deep, tape.LOW), (s * (w / 2 - 44), y, 0), mat, 0))
    out.append(geo.box("plinth", (w - 60, 8, tape.LOW - 105), (0, F + 114, 105), mat, 0))
    out.append(geo.box("grille", (2 * tape.G - 26, 14, 118), (0, F + 40, 132), mat, 0))
    return tape.placed(out)


def printer(mat):
    out = [geo.prism("stand", geo.rrect(tw.SW, tw.SD, 40, 2), "z", 0, tw.TOP, mat)]
    p = [q for i, q in enumerate(tw.SHELL) if i in (0, 1, 3, 5, 7, 9, 11, 14)]
    ob = geo.prism("shell", p, "x", -tw.HX, tw.HX, mat)
    for v in ob.data.vertices:
        if v.co.z > 860:
            v.co.x *= 0.86
    out.append(ob)
    lip = [(-tw.HX, 676), (tw.HX, 676), (tw.HX, 712), (-tw.HX, 712)]
    out.append(geo.prism("lip", lip, "y", -232, -80, mat))
    out.append(geo.box("keys", (300, 110, 34), (0, -138, 712), mat, 0))
    out.append(geo.box("rear", (330, 120, 210), (0, 178, 700), mat, 0))
    out.append(geo.box("punch", (122, 210, 180), (-tw.HX - 65, 0, 680), mat, 0))
    x = -tw.SW / 2
    out.append(geo.box("chute", (30, 96, 290), (x - 15, 36, 40), mat, 0))
    out.append(geo.hull("chute", [(x, -12, 330), (x - 34, -12, 330), (x - 34, 84, 330), (x, 84, 330)], [(x, -20, 658), (x - 74, -20, 658), (x - 74, 92, 658), (x, 92, 658)], mat))
    web = [(150, 922), (142, 985), (190, 1040), (260, 1030), (326, 920), (350, 620), (306, 470), (266, 560), (252, 906), (249, 906), (263, 558), (306, 474), (346, 620), (323, 919), (258, 1027), (191, 1037), (145, 985), (153, 922)]
    out.append(geo.prism("web", web, "x", -107, 107, mat))
    return tw.placed(out)


def solids(mat):
    return console(mat) + con_keys(mat) + cabinet(mat) + unit(mat) + printer(mat)


def con_keys(mat):
    """The raised block of the desk keyboard."""
    s0, s1, _ = lay.KB
    return [con.lay_down(geo.box("keys", (358, 250, 8), (0, (s0 + s1) / 2, 0), mat, 0))]
