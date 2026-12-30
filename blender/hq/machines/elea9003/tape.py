"""One magnetic tape unit of the ELEA 9003, in its own frame: front -Y, middle of the floor at the origin; `placed` sets it under the duct."""

import math

import geo
from machines.elea9003 import art as print_art
from machines.elea9003 import layout as lay
from machines import place

W, D, H = lay.TAPE["w"], lay.TAPE["d"], lay.H
F = -D / 2  # plane of the glazed door
G = 250.0  # half width of the pale front
Z0, Z1 = 612.0, 1526.0  # the door
LOW = 252.0  # lower edge of the body, level with the front
BLOCK, STEP = F + 75, F + 124  # the front box, G to each side, ends at BLOCK; the green body is as narrow up to STEP, then wider
DECK = F + 92  # the plate that carries the reels
REELS = ((0, 1329), (0, 765))
CTRL0, CTRL1 = (F - 16, 426.0), (F + 12, 598.0)  # (y, z) of the lower and the upper edge of the control panel


def placed(obs):
    return place(obs, (*lay.TAPE["at"], 0), 90)


def at(x, y, z):
    """Where a point of the unit's own frame stands in the console frame."""
    return lay.TAPE["at"][0] - y, lay.TAPE["at"][1] + x, z


def case(m, arts):
    w = W / 2
    out = []
    for s in (-1, 1):
        out.append(geo.box("side", (3, D / 2 - STEP, H - LOW), (s * (w - 1.5), (D / 2 + STEP) / 2, LOW), m["el_teal"], 1, 1))
        out.append(geo.box("side", (w - G, 3, H - LOW - 1), (s * (w + G) / 2, STEP + 1.5, LOW), m["el_teal"], 0.6, 1))
        out.append(geo.box("side", (3, STEP - BLOCK + 2, H - LOW), (s * (G - 1.5), (STEP + BLOCK) / 2 + 1, LOW), m["el_teal"], 0.6, 1))
        # the side of the front box: pale beside door and control panel, black beside the sheet below; the top block is black too
        x0, x1 = sorted((s * (G - 3), s * G))
        out.append(geo.box("jamb", (3, BLOCK - F - 16, Z1 - Z0 + 1), (s * (G - 1.5), (BLOCK + F + 16) / 2, Z0 + 1), m["el_cream"], 0.6, 1))
        ctrl = [(CTRL1[0] + 5, 598), (CTRL0[0] + 5, 426), (BLOCK, 426), (BLOCK, 598)]
        low = [(CTRL0[0] + 5, 425), (F + 19, 252), (BLOCK, 252), (BLOCK, 425)]
        out += [geo.prism("jamb", ctrl, "x", x0, x1, m["el_grey"], 0.4, 1), geo.prism("jamb", low, "x", x0, x1, m["el_black"], 0.4, 1)]
        for y, z, dy, dz in ((F + 34, Z0 + 62, 1.2, 790), (F + 52, Z0 + 62, 1.2, 790), (F + 43, Z0 + 62, 18, 1.2), (F + 43, Z1 - 63, 18, 1.2)):
            out.append(geo.box("hingeline", (0.4, dy, dz), (s * (G + 0.1), y, z), m["el_seam"], 0))
    out.append(geo.box("rear", (W - 6, 3, H - LOW - 10), (0, D / 2 - 2, LOW), m["el_teald"], 1, 1))
    out.append(geo.box("top", (W, D / 2 - STEP, 5), (0, (D / 2 + STEP) / 2, H - 5), m["el_teal"], 1.5, 2))
    out.append(geo.box("top", (2 * G, STEP - BLOCK + 2, 5), (0, (STEP + BLOCK) / 2 + 1, H - 5), m["el_teal"], 0.8, 1))
    out.append(geo.box("top_front", (2 * G, BLOCK - F - 1, 72), (0, (BLOCK + F + 1) / 2, H - 73), m["el_black"], 2, 2))
    out.append(geo.box("bottom", (W - 6, D / 2 - STEP - 10, 4), (0, (D / 2 + STEP) / 2, LOW), m["el_black"], 1, 1))
    out.append(geo.box("bottom", (2 * G - 6, STEP - F - 24, 4), (0, (STEP + F + 24) / 2, LOW), m["el_black"], 0.6, 1))
    for y in (-162, 168):  # the two ribbed vents
        out.append(geo.decal("vent", 480, 96, (0, y, H + 0.4), (1, 0, 0), (0, 1, 0), m["print"], arts["vent"]))
        for d in (-49, 49):
            out.append(geo.box("ventrim", (484, 2, 1.4), (0, y + d, H - 0.6), m["el_teald"], 0))
    out.append(geo.box("header", (2 * G, 6, 66), (0, F + 2, H - 70), m["el_cream"], 1.5, 2))
    for s in (-1, 1):
        for y, deep in ((F + 208, 200), (D / 2 - 50, 90)):
            out.append(geo.box("base", (70, deep, LOW), (s * (w - 44), y, 0), m["el_foot"], 2, 1))
    out.append(geo.box("plinth", (W - 60, 8, LOW - 105), (0, F + 114, 105), m["el_foot"], 0))
    # lower front: control panel sloping out, plain sheet sloping back, the air grille under it
    g = G
    prof = [CTRL1, CTRL0, (F + 14, 252), (F + 18, 252), (CTRL0[0] + 4, 425), (CTRL1[0] + 4, 598)]
    out.append(geo.prism("lower", prof, "x", -g, g, m["el_cream"], 0.8, 1))
    out.append(geo.box("grille", (2 * g - 26, 14, 118), (0, F + 40, 132), m["el_grey"], 1.5, 1))
    out.append(geo.decal("grille_p", 2 * g - 50, 92, (0, F + 32.6, 189), (1, 0, 0), (0, 0, 1), m["print"], arts["airgrille"]))
    out.append(geo.box("sill", (2 * g, 60, 14), (0, F + 44, Z0 - 13), m["el_cream"], 1, 1))
    out.append(geo.box("sill_dark", (2 * G - 8, 6, 60), (0, F + 60, Z0 - 40), m["el_void"], 0))
    out.append(geo.box("inner_floor", (2 * G - 8, 88, 4), (0, F + 52, Z0 - 2), m["el_inner"], 0))
    out.append(geo.box("crack", (2 * g, 1.2, 1.4), (0, CTRL0[0] - 0.1, CTRL0[1] - 1), m["el_seam"], 0))
    return out


def on_ctrl(x, v, up=0.0):
    """Point on the control panel: v measured down from its upper edge."""
    (y0, z0), (y1, z1) = CTRL0, CTRL1
    n = math.hypot(y1 - y0, z1 - z0)
    uy, uz = (y0 - y1) / n, (z0 - z1) / n
    return x, y1 + uy * v + uz * up, z1 + uz * v - uy * up


def controls(m, arts):
    w, h = print_art.CTRL
    up = [a - b for a, b in zip(on_ctrl(0, 0), on_ctrl(0, 1), strict=True)]
    out = [geo.decal("ctrl_p", w, h - 4, on_ctrl(0, h / 2, 0.5), (1, 0, 0), up, m["print"], arts["ctrl"])]
    tilt = math.degrees(math.atan2(CTRL1[0] - CTRL0[0], CTRL1[1] - CTRL0[1]))

    def knob(x, v, parts):
        c = on_ctrl(x - w / 2, v)
        for name, r, a, b, mat in parts:
            ob = geo.cylinder(name, r, -b, -a, "y", m[mat], (0, 0), 14 if r > 8 else 10, 0.8)
            out.append(geo.move(ob, c, (-tilt, 0, 0)))

    for x, v in ((170, 96), (322, 84), (440, 84)):
        knob(x, v, (("skirt", 22, 0, 8, "el_rubber"), ("knob", 15, 8, 30, "el_rubber")))
        out.append(geo.move(geo.box("grip", (9, 14, 40), (0, -30, -20), m["el_rubber"], 2, 1), on_ctrl(x - w / 2, v), (-tilt, 0, 0)))
    for x, v in ((62, 46), (112, 46)):
        knob(x, v, (("lampring", 8.5, 0, 5, "el_rubber"), ("lamp", 6.5, 5, 14, "el_steel")))
    knob(60, 130, (("nut", 7, 0, 4, "el_steel"), ("lever", 2.6, 4, 24, "el_steel")))
    return out


def deck(m, arts):
    """What one sees through the door: two reels, the head cover, the way of the tape."""
    out = [geo.box("deck", (2 * G - 8, 4, Z1 - Z0 - 4), (0, DECK + 2, Z0 + 2), m["el_inner"], 0)]
    for p in ([(-128, Z1 - 30), (128, Z1 - 30), (92, 1120), (-92, 1120)], [(-88, 1002), (88, 1002), (130, Z0 + 44), (-130, Z0 + 44)]):
        out.append(geo.prism("plate", p, "y", DECK - 3, DECK, m["el_cream"]))  # the pale plates behind the reels
    for s in (-1, 1):
        out.append(geo.box("lining", (2, DECK - F - 17, Z1 - Z0 - 4), (s * (G - 4.5), (DECK + F + 17) / 2, Z0 + 2), m["el_grey"], 0))
    out.append(geo.box("ceiling", (2 * G - 6, DECK - BLOCK + 6, 4), (0, (DECK + BLOCK) / 2, Z1 - 2), m["el_inner"], 0))  # seen with the door open
    for (x, z), art, big in zip(REELS, ("reel1", "reel2"), (True, False), strict=True):
        y = DECK - 34
        out.append(geo.cylinder("flange", 133.5, y, y + 2.2, "y", m["el_reel"], (x, z), 48))
        out.append(geo.cylinder("pack", 112, y + 2.2, y + 16, "y", m["el_tape"], (x, z), 32))
        out.append(geo.cylinder("flange", 133.5, y + 16, y + 18, "y", m["el_reel"], (x, z), 48))
        out.append(geo.cylinder("axle", 26, y + 18, DECK, "y", m["el_dull"], (x, z), 16))
        out.append(disc(x, y - 0.3, z, 133, m["print"], arts[art], 20 if big else -25))
        if big:
            out.append(geo.cylinder("hub", 38, y - 12, y, "y", m["el_rubber"], (x, z), 24, 1.5))
            out.append(geo.cylinder("hubknob", 24, y - 34, y - 12, "y", m["el_dull"], (x, z), 16, 2))
        else:
            out.append(geo.cylinder("hub", 40, y - 6, y, "y", m["el_dull"], (x, z), 28, 1.5))
    # the head cover, dark, with a slanting lower edge
    a, b = (-130, 1126), (120, 1126)
    p = [a, (a[0] + 12, 1020), (a[0] + 34, 996), (b[0] - 34, 996), (b[0] - 12, 1020), b]
    front = [(x * 0.92, F + 26, 1061 + (z - 1061) * 0.86) for x, z in p]
    out.append(geo.hull("headcover", [(x, DECK, z) for x, z in p], front, m["el_black"], 3, 2))
    out.append(geo.decal("cover_p", 62, 12, (28, F + 25.4, 1040), (1, 0, 0), (0, 0, 1), m["print"], arts["cover"]))
    for x, z0, z1 in ((142, Z0 + 20, 1500), (172, Z0 + 20, 1500)):  # the light guides of the tape
        out.append(geo.box("guide", (9, 26, z1 - z0), (x + 20, DECK - 13, z0), m["el_steel"], 1, 1))
    out.append(ribbon("ribbon", [(62, 1232), (-100, 1168), (-104, 1120)], m["el_tape"]))
    out.append(ribbon("ribbon", [(108, 800), (74, 958), (70, 1002)], m["el_tape"]))
    for x, z in ((-100, 1158), (64, 958)):
        out.append(geo.cylinder("roller", 11, DECK - 32, DECK, "y", m["el_steel"], (x, z), 14, 1))
    return out


def ribbon(name, path, mat):
    y0, y1 = DECK - 30, DECK - 19
    n = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        k = math.hypot(b[0] - a[0], b[1] - a[1])
        n.append((p[0] + 0.8 * (b[1] - a[1]) / k, p[1] - 0.8 * (b[0] - a[0]) / k))
    return geo.prism(name, path + n[::-1], "y", y0, y1, mat)


def disc(x, y, z, r, mat, rect, turn, n=40):
    """A round print that faces the front."""
    ob = geo.face("reelface", [(x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], (0, -1, 0), mat)
    uv = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = rect
    t = math.radians(turn)
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = (c.x - x) / 267, (c.z - z) / 267
        uv[lp.index].uv = (u0 + (u1 - u0) * (0.5 + a * math.cos(t) + b * math.sin(t)), v0 + (v1 - v0) * (0.5 - a * math.sin(t) + b * math.cos(t)))
    return ob


def glazed_door(m):
    """Light frame with the lock strip on the left; the pane goes to the common glass."""
    w = 2 * G
    x0, x1 = -w / 2, w / 2
    out = []
    for x, k in ((x0 + 21, 42), (x1 - 15, 30)):
        out.append(geo.box("stile", (k, 16, Z1 - Z0 - 6), (x, F + 6, Z0 + 3), m["el_cream"], 2, 2))
    for z, h in ((Z0 + 3, 40), (Z1 - 37, 34)):
        out.append(geo.box("rail", (w - 72, 15.4, h), ((x0 + 42 + x1 - 30) / 2, F + 6.2, z), m["el_cream"], 1.6, 1))
    out.append(geo.box("bead", (w - 72, 4, 3), ((x0 + 42 + x1 - 30) / 2, F + 2, Z0 + 43), m["el_dull"], 0))
    for z in (Z0 + 34, Z1 - 40):
        out.append(geo.cylinder("latchknob", 11, F - 12, F - 2, "y", m["el_dull"], (x0 + 20, z), 18, 1.5))
    out.append(geo.box("tab", (16, 14, 62), (x1 - 4, F - 6, 1040), m["el_white"], 2, 2))
    return out


def pane(mat):
    w = 2 * G
    return geo.box("pane", (w - 70, 3, Z1 - Z0 - 78), (6, F + 8, Z0 + 42), mat, 0)
