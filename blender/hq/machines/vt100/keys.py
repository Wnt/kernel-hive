"""VT100 keyboard: two shells, black panel, 83 keys, indicator strip, coiled cord with its plug.

Built with x from the middle, y from the front edge (0) to the rear (203), z from the desk. The
panel and keys are laid out flat (origin: row 0, middle of the case) and set on the slope by `lay`.
"""

import math

import geo
import keyboard as kb
from apple import coil
from machines.vt100 import art as vt100_art
from machines.shared.apple_live import lamp
from machines.vt100.case import inset, round_off
from parts import mark

W, D, SEAM, WALL = 457.2, 203.2, 31.4, 2.5
SLOPE = 0.229
TILT = math.degrees(math.atan(SLOPE))
Y0 = 21.3  # front edge of the panel
ROW0 = 127.1  # y of the top row of keys
MID = 9.2  # middle of the case, in key pitches from the middle of ESC
U = kb.U
LAMPS = {"ON LINE": "lamp_online", "LOCAL": "lamp_local", "KBD LOCKED": "lamp_locked", "L1": "lamp_l1", "L2": "lamp_l2", "L3": "lamp_l3", "L4": "lamp_l4"}
EXIT = (W / 2, 185.0, SEAM)  # where the cord comes out


def ztop(y):
    return 51.9 + (y - Y0) * SLOPE


def lay(ob):
    return geo.move(ob, (0, ROW0, ztop(ROW0)), (TILT, 0, 0))


def flank(name, prof, mat, less=0.0):
    return geo.prism(name, prof, "x", -W / 2 + less, W / 2 - less, mat)


def upper(low):
    """Side outline above the parting line, traced from the square side view."""
    nose = [(0, low), (0.2, 34), (0.9, 38.5), (2.4, 42.3), (4.9, 45.6), (8.4, 48.2), (12.6, 49.9), (17, 50.95), (Y0, 51.9)]
    corner = round_off([(120, ztop(120), 0), (D, ztop(D), 20), (D, low, 0)])
    return [*nose, *corner[1:-1], (D, low)]


def lower(high):
    return round_off([(0, high, 0), (0, 12.6, 18.4), (D, 12.6, 16), (D, high, 0)])


def slab(z0, z1):
    return geo.box("s", (900, 600, z1 - z0), (0, 100, z0), None, 0)


def ring_key(m, rect, ret, low, high):
    """The L-shaped RETURN: outline drawn in through the same steps as the square caps."""
    (x0, x1, x2), (y0, y1, y2) = ret["x"], ret["y"]
    pts = [(x0, -y1), (x0, -y2), (x2, -y2), (x2, -y0), (x1, -y0), (x1, -y1)]
    pts = [((a - MID) * U, b * U) for a, b in pts]
    tilt = math.tan(math.radians(-8))
    cy = -(y0 + y2) / 2 * U
    loops = []
    for d, r, z in ((0.45, 0.7, low), (0.6, 0.8, low + 2), (2.3, 1.7, high - 0.9), (2.7, 1.5, high - 0.2), (3.1, 1.4, high)):
        q = round_off([(*p, r) for p in inset(pts, d)], 3)
        loops.append([geo.Vector((a, b, z + ((b - cy) * tilt if z > low + 3 else 0))) for a, b in q])
    ob = geo.loft("caps_ret", loops, m["key"])
    lay_uv = ob.data.uv_layers.new(name="art").data
    w, h = (x2 - x0) * U, (y2 - y0) * U
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = (c.x - (x0 - MID) * U) / w, (c.y + y2 * U) / h
        lay_uv[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * a, rect[1] + (rect[3] - rect[1]) * b)
    return ob


HOLE = [(-0.5, 0.5), (1.05, 0.5), (1.05, -0.5), (10.5, -0.5), (10.5, 0.5), (14.5, 0.5), (14.5, -0.5), (15.5, -0.5), (15.5, -1.5),
        (15.0, -1.5), (15.0, -3.5), (14.75, -3.5), (14.75, -4.5), (11.05, -4.5), (11.05, -5.5), (2.3, -5.5), (2.3, -4.5),
        (-1.2, -4.5), (-1.2, -2.5), (-0.5, -2.5)]  # fmt: skip
PAD = [(16.5, 0.5), (20.5, 0.5), (20.5, -4.5), (16.5, -4.5)]


def deck(m, arts):
    """Black panel with the key openings and the indicator strip: comes off with the upper shell."""
    y0, y1 = (Y0 - ROW0) * math.hypot(1, SLOPE), (169.8 - ROW0) * math.hypot(1, SLOPE)
    rim = geo.rrect(440, y1 - y0, 13, 6, 0, (y0 + y1) / 2)
    panel = geo.loft("deck", [geo.xy(rim, -2.4), geo.xy(rim, -0.25), geo.xy(inset(rim, 0.3), 0.05)], m["panel"])
    for hole in (HOLE, PAD):
        pts = inset([((x - MID) * U, y * U) for x, y in hole], -0.7)
        geo.cut(panel, [geo.prism("s", pts, "z", -9, 9, None)], m["dark"])
    w, h = vt100_art.STRIP
    x = (vt100_art.STRIP_X - MID) * U + w / 2
    geo.cut(panel, [geo.box("s", (w, h, 2), (x, 0.0, -0.35), None, 0)], m["panel"])
    parts = [panel, mark(m, arts, "strip", h, (x, 0.0, -0.27), (1, 0, 0), (0, 1, 0))]
    for name, u in vt100_art.UPPER.items():  # seen through the smoky strip: all but black when off
        parts.append(geo.cylinder(LAMPS[name], 1.5, -1, -0.2, "z", m["lampoff"], ((u - MID) * U, h / 2 - 7.6), 16))
    return [lay(p) for p in parts], [lay(geo.prism("s", inset(rim, -0.35), "z", -9, 9, None))]


def keys(m, arts):
    ks, steps, ret = vt100_art.keys()
    kb.assign(ks, arts["keys"])
    white = arts["keys"]["white"]
    low = [kb.Key(a * U, (r - 0.5) * U, (b - a) * U, U, [], "a", r, 0) for a, b, r in steps]
    for k in low:
        k.rect = white
    for k in [*ks, *low]:
        k.x -= MID * U
    shape = {0: (3.5, 0), 1: (2.0, -4), 2: (-0.2, -8), 3: (-0.4, -9), 4: (0.0, -10), 5: (-1.2, -9)}
    mats = {"a": m["key"]}
    top = kb.caps("caps", ks, mats, white, vt100_art.TOPCUT, 12.0, 0.4, shape, 1.7, True, 2)
    sunk = kb.caps("caps_low", low, {"a": m["step"]}, white, (4.0, 5.0), 8.2, 0.4, shape, 1.0, False, 2)
    for ob in (top, sunk):
        geo.move(ob, (0, 0, -4))
    return [lay(o) for o in (top, sunk, ring_key(m, arts["keys"]["ret"], ret, -4, 7.8))]


def foot(m, x, y):
    n = 5
    sq = geo.rrect(21, 21, 1.0, n, x, y)
    rd = geo.rrect(14, 14, 6.98, n, x, y)
    return [geo.box("kfootframe", (25, 25, 1.4), (x, y, 11.6), m["case"], 0.4, 1),
            geo.loft("kfoot", [geo.xy(rd, 0.0), geo.xy(inset(rd, -0.8), 0.8), geo.xy(sq, 11.0), geo.xy(sq, 12)], m["rubber"])]


def underside(m, arts, ob):
    """Cuts the lower shell and returns what sits on its floor. Seen from below the front is up."""
    c = m["case"]
    wells = ((-203.5, 117.5, 25, 105, 1), (121, 117.5, 34, 105, 1))
    geo.cut(ob, [geo.prism("s", geo.rrect(w - 0.4, h - 0.4, 1, 2, x, y), "z", 5, 20, None) for x, y, w, h, _ in wells], c)
    parts = []
    for x, y, w, h, side in wells:
        def lp(g, z, t=0.0, x=x, y=y, w=w, h=h, side=side):
            cx = x + side * w * t / 2
            return geo.xy(geo.rrect(w * (1 - t) + 2 * g, h - h * t * 0.5 + 2 * g, 1.5, 3, cx, y), z)

        parts.append(geo.loft("well", [lp(0, 35, 0.45), lp(0, 12.7), lp(1.6, 12.9), lp(1.6, 37, 0.45)], c))
    slots = [(-35.7 + 5.6 * (i - 4), 142.6, 2.9, h) for i, h in enumerate((21, 29, 36, 41, 43, 41, 36, 29, 21))]
    slots += [(-65.5, 142.6, 6, 20), (-6, 142.6, 6, 20), (-35.7, 173, 20, 6)]
    geo.cut(ob, [geo.prism("s", geo.rrect(w, h, min(w, h) / 2 - 0.05, 2, x, y), "z", 5, 20, None) for x, y, w, h in slots], c)
    geo.cut(ob, [geo.box("s", (9, 9, 9), (x, y, 6), None, 0) for x, y in ((173, 24), (176, 186))], m["dark"])
    parts.append(geo.box("speaker", (74, 52, 2), (-35.7, 146, 17), m["dark"], 0))
    parts += [p for x in (-163, 164.6) for y in (39.7, 157) for p in foot(m, x, y)]
    parts.append(mark(m, arts, "setup", 107, (-16.3, 66.8, 12.5), (1, 0, 0), (0, -1, 0)))
    return parts


def keyboard(m, arts):
    """(fixed parts, parts of the lift-off upper half)."""
    c = m["case"]
    top = flank("ktop", upper(10), c)
    geo.bevel(top, 3.2, 3, 40)
    geo.cut(top, [flank("s", inset(upper(4), WALL), None, WALL)], c)
    geo.cut(top, [slab(-5, SEAM + 0.7)], c)
    panel, hole = deck(m, arts)
    geo.cut(top, hole, c)
    low = flank("kbottom", lower(60), c)
    geo.bevel(low, 3.2, 3, 40)
    geo.cut(low, [flank("s", inset(lower(70), WALL), None, WALL)], c)
    geo.cut(low, [slab(SEAM - 0.7, 90)], c)
    out = geo.cylinder("s", 2.7, W / 2 - 9, W / 2 + 9, "x", None, EXIT[1:], 14)
    geo.cut(low, [out], m["dark"])
    geo.cut(top, [geo.cylinder("s", 2.7, W / 2 - 9, W / 2 + 9, "x", None, EXIT[1:], 14)], m["dark"])
    parts = [low, *underside(m, arts, low), *keys(m, arts)]
    h, d = W / 2 - WALL - 0.1, WALL + 0.1
    lip = geo.prism("ktongue", [(-h, d), (h, d), (h, D - d), (-h, D - d)], "z", 27, 36, c)
    geo.cut(lip, [geo.box("s", (2 * h - 3, D - 2 * d - 3, 40), (0, D / 2, 10), None, 0)], c)
    geo.cut(lip, [geo.cylinder("s", 2.7, W / 2 - 9, W / 2 + 9, "x", None, EXIT[1:], 14)], m["dark"])
    board = geo.box("switchplate", (436, 128, 1.2), (0, -44, -8), m["dark"], 0)
    return [*parts, lip, lay(board)], [top, *panel]


def controls(lid):
    """The seven lamps of the placed upper shell: docs/lab/HQ-LIVE-PARTS.md."""
    return {n: lamp("keyboard", [o for o in lid if o.name.split(".")[0] == n], "#ff2414") for n in LAMPS.values()}


def cord(m, start, plug):
    """Coil from the keyboard's flank to the right-angle plug; both ends in the desk frame."""
    k = m["rubber"]
    x, y, z = start
    px, py, pz = plug
    big, wire = 8.4, 2.2
    floor = big + wire + 0.2
    path = [(x + 20, y + 14, 24), (x + 34, y + 60, floor + 2), (x + 40, y + 150, floor), (x + 38, y + 270, floor),
            (x + 34, y + 390, floor), (x + 26, y + 470, floor), (x + 4, y + 520, floor)]  # fmt: skip
    parts = [coil("coil", path, big, wire, 40, k, 6, 15)]
    a, b = (geo.Vector(parts[0].data.vertices[i].co) for i in (0, -6))
    ends = []
    for first in (range(6), range(len(parts[0].data.vertices) - 6, len(parts[0].data.vertices))):
        q = sum((parts[0].data.vertices[i].co for i in first), geo.Vector((0, 0, 0))) / 6
        ends.append(q)
    a, b = ends
    parts.append(geo.tube("lead", [(x - 7, y, z), (x + 3, y, z), (x + 10, y + 3, z - 1), tuple(a)], wire, k, 8, 6))
    # plug: collar into the jack, square shoulder, arm hanging down, sleeve
    parts.append(geo.cylinder("plugshaft", 3.15, py - 12, py + 7, "y", m["steel"], (px, pz), 16))
    parts.append(geo.cylinder("plugbody", 6.4, py + 1.5, py + 24, "y", m["matt"], (px, pz), 24, 0.8))
    # flat back, the inner side running in towards the cord; cut square at the end
    arm = [geo.xy(geo.rrect(12.6, d, 1.6, 3, px, py + 31 - d / 2), pz + h) for d, h in
           ((15, 6.4), (15, -6), (12.4, -20), (11.6, -27.5))]
    parts.append(geo.loft("plugarm", arm, m["matt"]))
    geo.bevel(parts[-1], 0.6, 1, 50)
    end = geo.Vector((px, py + 25, pz - 26))
    parts.append(geo.tube("tail", [tuple(end), (px + 0.5, py + 25.5, pz - 38), (px + 9, py + 27, 5), (px + 26, py + 30, 2.6),
                                   ((px + 26 + b.x) / 2, (py + 30 + b.y) / 2 + 4, 2.6), tuple(b)], wire, k, 8, 8))  # fmt: skip
    for ob in parts:
        if ob.name.split(".")[0] in ("coil", "lead", "tail"):  # round wire from few faces
            geo.shade(ob, math.radians(75))
    return parts
