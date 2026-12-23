"""A cabinet of the ELEA 9003 (two thick wings, "ali", on a narrow core) and the overhead cable duct on its posts."""

import geo
from machines import elea9003_layout as lay
from machines.elea9003_art import LOUVRE, SLOT
from machines.elea9003_console import alu

HW = lay.W / 2
Y0, Y1 = lay.CAB
MID = (Y0 + Y1) / 2
LONG = Y1 - Y0
CORE = HW - lay.WING - 2  # half width of the core


BACK = 30  # the plinth stands this far behind the faces of its body
LOW = lay.FOOT - LOUVRE[1]  # its lower edge


def run(z):
    """How far from the end of the cabinet the slope of a foot stands at height z."""
    return 65 + 185 * min(z, lay.FOOT - 20) / (lay.FOOT - 20)


def plinth_side(e):
    """Outline of the plinth from the joint in the middle to one foot, as (y, z); e = -1 toward the console."""
    end = Y0 if e < 0 else Y1
    return [(MID, LOW), (end - e * run(LOW), LOW), (end - e * run(lay.FOOT), lay.FOOT - 20), (end - e * run(lay.FOOT), lay.FOOT), (MID, lay.FOOT)]


def plinth(m, arts, x0, x1):
    """The louvred plinth that hangs between the feet of a body, seen from both sides: painted slots, some slats real."""
    a, b = plinth_side(-1), plinth_side(1)
    whole = [a[1], b[1], b[2], b[3], a[3], a[2]]
    out = [geo.prism("plinth", whole, "x", x0 + BACK + 1, x1 - BACK - 1, m["el_foot"])]
    u0, v0, u1, v1 = arts["louvre"]
    for s, x in ((-1, x0 + BACK), (1, x1 - BACK)):
        for e, p in ((-1, a), (1, b)):
            ob = geo.face("louvre", [(x, y, z) for y, z in p], (s, 0, 0), m["print"])
            uv = ob.data.uv_layers.new(name="art").data
            for lp in ob.data.loops:
                _, y, z = ob.data.vertices[lp.vertex_index].co
                uv[lp.index].uv = (u0 + (u1 - u0) * abs(y - MID) / LOUVRE[0], v0 + (v1 - v0) * (z - LOW) / LOUVRE[1])
            out.append(ob)
            for i in range(6, int((LONG / 2 - run(lay.FOOT) - 8) / SLOT), 8):  # slats between two slots
                out.append(geo.box("slat", (3, SLOT - 4.4, 108), (x + s * 1.4, MID + e * (6 + SLOT * i - 1.9), LOW + 21), m["el_louvre"], 0))
    return out


def foot(m, x0, x1, s):
    """Foot under one end of a wing (s = -1 the end toward the console): upright outside, sloping inside."""
    y = Y0 if s < 0 else Y1
    p = [(y, 0), (y - s * 65, 0), (y - s * 250, lay.FOOT - 20), (y - s * 250, lay.FOOT), (y, lay.FOOT)]
    return geo.prism("wingfoot", p, "x", x0, x1, m["el_foot"], 1.2, 1)


def wing(m, arts, s, stripe):
    """One wing, a tray that opens toward the core. s = -1 is the left one."""
    z0, h = lay.FOOT, lay.H - lay.FOOT
    xo, xi = s * HW, s * (CORE + 1)
    xm, w = (xo + xi) / 2, abs(xo - xi)
    out = [alu(m, "wing", (2.5, LONG - 5, h - 4), (xo - s * 1.3, MID, z0), 0.8)]
    for y in (Y0 + 1.3, Y1 - 1.3):
        out.append(alu(m, "wing_end", (w, 2.5, h - 4), (xm, y, z0), 0.8))
    for y in (Y0 + 0.4, Y1 - 0.4):  # dark line where the sheets meet
        out.append(geo.box("edge", (2, 1.6, h - 6), (xo - s * 1.2, y, z0 + 1), m["el_seam"], 0))
    out.append(geo.box("wing_top", (w - 6, LONG - 8, 3), (xm, MID, lay.H - 9), m["el_black"], 0.6, 1))
    for k in (-0.28, 0.0, 0.28):  # grooves in the dark top
        out.append(geo.box("ridge", (16, LONG - 60, 5), (xm + k * w, MID, lay.H - 7), m["el_foot"], 1, 1))
    out.append(geo.box("wing_floor", (w - 6, LONG - 8, 3), (xm, MID, z0), m["el_black"], 0.6, 1))
    for e in (-1, 1):
        out.append(foot(m, min(xo, xi), max(xo, xi), e))
        y = Y0 if e < 0 else Y1
        out.append(alu(m, "tongue", (0.28 * w, 2.2, 0.64 * lay.FOOT + 3), (xm, y + e * 0.9, 0.36 * lay.FOOT), 0.5))
    out += plinth(m, arts, min(xo, xi), max(xo, xi))
    if stripe:
        y = Y0 + 150 + 75
        x = xo + s * 0.6
        out.append(geo.box("stripe", (1.6, 150, h - 6), (x, y, z0 + 1), m["el_red"], 0.4, 1))
        out.append(geo.box("plate", (3, 150, 37), (xo + s * 2.2, y, 1165), m["el_dull"], 0.5, 1))
        out.append(geo.decal("plate_p", 150, 37, (xo + s * 3.85, y, 1183.5), (0, s, 0), (0, 0, 1), m["print"], arts["plate"]))
        out.append(geo.cylinder("bolt", 7.5, min(x, x + s * 3.4), max(x, x + s * 3.4), "x", m["el_steel"], (y, 1272), 18, 0.9))
        out.append(geo.move(geo.box("slot", (0.5, 1.8, 14), (x + s * 3.5, y, 1265), m["el_void"], 0), (0, 0, 0), (12, 0, 0), (x, y, 1272)))
    return out


def core(m, arts):
    """The fixed middle: a frame, open on both long sides."""
    z0, h = lay.FOOT, lay.H - lay.FOOT
    w = 2 * CORE - 6
    out = []
    for y in (Y0 + 2, Y1 - 2):
        out.append(alu(m, "core_end", (w, 2.5, h - 4), (0, y, z0), 0.8))
    for x in (-1, 1):
        for y in (Y0 + 20, Y1 - 20):
            out.append(geo.box("post", (24, 30, h - 14), (x * (CORE - 17), y, z0 + 2), m["el_dull"], 1, 1))
    out.append(geo.box("core_top", (w, LONG - 8, 4), (0, MID, lay.H - 7), m["el_black"], 0.8, 1))
    out.append(geo.box("core_floor", (w, LONG - 8, 4), (0, MID, z0), m["el_black"], 0.8, 1))
    for e in (-1, 1):
        out.append(foot(m, -w / 2, w / 2, e))
        out[-1].name = "corefoot"
    return out + plinth(m, arts, -w / 2, w / 2)


def tower(m, x, y):
    """A post of the cable duct: eight-sided, dark blue-black, with a loose cap."""
    def ring(w, d, c):
        a, b = w / 2, d / 2
        return [(x - a, y - b + c), (x - a + c, y - b), (x + a - c, y - b), (x + a, y - b + c), (x + a, y + b - c), (x + a - c, y + b), (x - a + c, y + b), (x - a, y + b - c)]

    return [
        geo.prism("mast", ring(200, 180, 22), "z", lay.H - 3, 2028, m["el_navy"], 1.5, 1),
        geo.prism("neck", ring(180, 160, 20), "z", 2026, 2044, m["el_void"]),
        geo.prism("cap", ring(206, 186, 14), "z", 2042, 2148, m["el_navy"], 2, 2),
        geo.box("lid", (212, 192, 4), (x, y, 2148), m["el_navy"], 1, 1),
    ]


def duct(m, arts):
    x0, y = lay.POST
    out = tower(m, x0, y) + tower(m, x0 - lay.SPAN, y)
    a, b = x0 - lay.SPAN + 100, x0 - 100
    out.append(geo.box("duct", (b - a, 120, 96), ((a + b) / 2, y, 2046), m["el_teal"], 1.6, 2))
    out.append(geo.box("duct_lid", (b - a, 126, 3), ((a + b) / 2, y, 2142), m["el_teald"], 0.8, 1))
    x = (a + b) / 2 + 60
    for s in (-1, 1):
        out.append(geo.box("sign", (258, 6, 63), (x, y + s * 62, 2063), m["el_black"], 1, 1))
        out.append(geo.decal("sign_p", 257, 62.5, (x, y + s * 65.2, 2094.5), (-s, 0, 0), (0, 0, 1), m["print"], arts["sign"]))
    return out
