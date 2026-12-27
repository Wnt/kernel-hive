"""The 75-key typewriter keyboard of the IBM 3278.

x from the middle, y from the front edge (0) to the rear (248), z from the desk, millimetres. Keys and fins are
built flat on the deck (origin: middle of the top row) and set on its slope by `lay`.
"""

import math

import geo
import keyboard as kb
from machines import ibm3033_art as ia
from machines.vt100_case import inset, round_off
from parts import mark

W, D, BASE, WALL = 432.0, 248.0, 6.0, 2.5
SLOPE = 0.2
TILT = math.degrees(math.atan(SLOPE))
U = kb.U
CAP, SINK = 16.0, 7.2  # height of a cap, and how much of it is below the deck
SHAPE = {0: (0.9, 5), 1: (0.2, 1), 2: (-0.3, -3), 3: (-0.2, -7), 4: (-2.6, -9), 5: (-6.2, -5)}
EXIT = (-124.0, D, 11.0)  # the cord leaves the rear edge here
FLAP = (140.0, 63.0)  # half width and rear edge of the flap


def ztop(y):
    return 28.4 + SLOPE * y


def lay(ob):
    return geo.move(ob, (0, ia.ROW0, ztop(ia.ROW0)), (TILT, 0, 0))


def outline():
    """Side view, traced from the square-on photos of the left end."""
    return round_off([(5, BASE, 0), (0.3, 26, 5), (72, ztop(72), 40), (172, ztop(172), 1.6), (175.5, 41, 13), (200, 38.5, 30),
                      (243.5, 48.5, 4), (D, BASE, 0)], 6)  # fmt: skip


def sweep(name, pts, mat, less=0.0):
    return geo.prism(name, pts, "x", -W / 2 + less, W / 2 - less, mat)


def hole(x0, x1, y0, y1, r=1.0):
    return geo.prism("s", geo.rrect(x1 - x0, y1 - y0, r, 2, (x0 + x1) / 2, (y0 + y1) / 2), "z", 12, 120, None)


FINS = (-145.3, 144.9)


def shell(m):
    """(cover, flap)."""
    c = m["case"]
    ob = sweep("kcover", outline(), c)
    geo.bevel(ob, 2.2, 3, 40)
    core = inset(outline(), WALL)
    core = [(y, z if z > 12 else -20) for y, z in core]
    geo.cut(ob, [sweep("s", core, None, WALL)], c)
    w, y1 = FLAP
    cover, flap = geo.part(ob, geo.box("s", (2 * w, 80 + y1, 200), (0, (y1 - 80) / 2, -50), None, 0), c)
    geo.cut(cover, [geo.box("s", (2 * w + 1.4, 80 + y1 + 0.7, 200), (0, (y1 + 0.7 - 80) / 2, -50), None, 0)], c)
    # the main block is open right up to the flap; the two side blocks have holes of their own
    geo.cut(cover, [hole(-140.7, 140.7, 62.5, 159.6)], c)
    geo.cut(cover, [hole(-194.0, -153.8, 80.6, 159.6)], c)
    geo.cut(cover, [hole(149.6, 189.4, 80.6, 159.6)], c)
    cover.name, flap.name = "kcover", "kflap"
    geo.cut(flap, [geo.box("s", (13, 9, 40), (-1.5, y1, 25), None, 0)], c)
    return cover, flap


def flap_seams(m):
    """Black slivers in the gaps beside the flap: without them the pale walls shine through."""
    pts = [(5.8, 6), (1.4, 22), (2.4, 25.6), (5.8, 28.4), (62.5, ztop(62.5) - 1.0), (62.5, 6)]
    return [geo.prism("fill_flap", pts, "x", s * 140.35 - 0.28, s * 140.35 + 0.28, m["void"]) for s in (-1, 1)]


def flap_ribs(m):
    """Inside of the flap: the pale ribs that keep the Problem Determination Guide in place."""
    c = m["case"]
    return [geo.box("rib", (2.4, 46, 6), (s * 128, 34, 17), c, 0.5, 1) for s in (-1, 1)]


def caps(m, arts):
    white, dark, fronts = ia.keys()
    out = []
    for tone, ks in (("w", white), ("d", dark)):
        kb.assign(ks, arts["keys"][tone])
        ob = kb.caps("caps", ks, {"a": m["key" if tone == "w" else "keydark"]}, arts["keys"][tone]["white"], ia.TOPCUT, CAP, ia.BACK, SHAPE, 2.4, False, 2)  # not `fine`: that draws a line round the dish
        geo.shade(ob, math.radians(80))  # soft edges round the top, as on the real caps
        out.append(lay(geo.move(ob, (0, 0, -SINK))))
    for i, (k, _, _) in enumerate(fronts):
        dz, tilt = SHAPE[k.row]
        cy, th = -(k.y + k.h / 2), k.h - ia.TOPCUT[1]
        yb, yt = cy - (k.h - 1.1) / 2 + 0.05, cy + ia.BACK - (th + 1) / 2
        zt = CAP + dz - 0.9 + (ia.BACK * 0 - (th + 1) / 2) * math.tan(math.radians(tilt))
        up = geo.Vector((0, yt - yb, zt - 2.0)).normalized()
        p = geo.Vector((k.x + k.w / 2, yt, zt)) - up * 3.7 + geo.Vector((0, -up.z, up.y)) * 0.14
        ob = mark(m, arts, f"front{i}", 6.4, tuple(p), (1, 0, 0), tuple(up))
        out.append(lay(geo.move(ob, (0, 0, -SINK))))
    low = [kb.Key(ia.X0 + a * U, 3.5 * U, w * U, 0.92 * U, [], "a", 5, 0) for a, w in ia.STEPS]
    for k in low:
        k.rect = arts["keys"]["d"]["white"]
    step = kb.caps("caps_low", low, {"a": m["keydark"]}, arts["keys"]["d"]["white"], (1.2, 4.6), CAP, 0.8, SHAPE, 0.7, False, 2)
    out.append(lay(geo.move(step, (0, 0, -SINK))))
    out.append(space(m))
    return out


def space(m):
    """Space bar: a tall wedge with its narrow ridge towards the rear."""
    x0, x1, cy = ia.X0 + 2.46 * U, ia.X0 + 11.24 * U, -4 * U
    prof = round_off([(-8.4, -7, 0), (-7.4, 0.5, 1.0), (-0.6, 6.4, 2.2), (4.6, 6.6, 1.8), (8.0, -1.5, 0), (8.3, -7, 0)], 4)
    loops = []
    for x, s in ((x0, 1), (x1, -1)):
        loops.append([geo.Vector((x + s * 0.20 * (z + 7), cy + y, z)) for y, z in prof])
    ob = geo.loft("space", loops, m["dark"])
    geo.bevel(ob, 0.8, 2, 40)
    return lay(ob)


def fins(m):
    """Upright dividers between the blocks of keys."""
    out = []
    for x in FINS:
        pts = round_off([(9.5, -3, 0), (9.5, 13.2, 3), (-70.5, 11.8, 4), (-73.5, -3, 0)], 4)
        # moulded with draft: 6.4 thick on the deck, 3.4 along the top, close beside the hole of the main block
        loops = [[geo.Vector((x + s * (3.2 - 0.115 * max(z, 0)), y, z)) for y, z in pts] for s in (-1, 1)]
        ob = geo.loft("fin", loops, m["case"])
        geo.bevel(ob, 1.1, 2, 50)
        out.append(lay(ob))
    return out


def underside(m, arts):
    """Aluminium casting, four round feet, tilt plate, cord channel, hinge rod of the flap."""
    k = m["cast"]
    base = geo.box("kbase", (W - 9, 214, 3), (0, 137, 8), k, 0)
    geo.cut(base, [geo.prism("s", geo.rrect(18, 90, 8.9, 6, EXIT[0], 235), "z", 0, 30, None)], k)
    parts = [base]
    ring = [geo.xy(geo.rrect(18 + 2 * d, 90 + 2 * d, 8.9 + d, 6, EXIT[0], 235), z) for d, z in ((0.2, 8), (-1.5, 15.4), (-4, 17), (-4, 18.5), (0.2, 18.5))]
    chan = geo.loft("channel", [[geo.Vector((p.x, min(p.y, 243.6), p.z)) for p in lp] for lp in ring], k)
    parts.append(chan)
    for x, y in ((-170, 70), (-179, 198), (171, 71), (177, 200)):
        parts.append(geo.cylinder("kfoot", 13.5, 0, 9, "z", m["dark"], (x, y), 16, 1.2))
    tilt = geo.box("tiltplate", (223, 118, 3.4), (41, 184, 3.4), m["dark"], 1, 2)
    geo.cut(tilt, [geo.cylinder("s", 21, -5, 20, "z", None, (41, 205), 32)], m["dark"])
    parts.append(tilt)
    parts += [geo.box("lug", (6, 26, 5), (41 + s * 115, 122, 3.6), k, 1, 1) for s in (-1, 1)]
    parts.append(geo.cylinder("hingerod", 1.8, -138, 138, "x", m["steel"], (8.5, 12), 10))
    latch = geo.box("latch", (11.5, 9, 3), (-1.5, FLAP[1] - 2.5, ztop(FLAP[1]) - 3.4), m["dark"], 0.6, 1)
    parts.append(geo.move(latch, (0, 0, 0), (TILT, 0, 0), (-1.5, FLAP[1], ztop(FLAP[1]))))
    # floor of the room under the flap, and the plate the keys stand on
    parts.append(geo.box("tray", (2 * FLAP[0] - 1, 50, 1.5), (0, 40, 14), m["case"], 0))
    parts.append(geo.box("guide", (244, 48, 5), (0, 36, 15.5), m["white"], 0))
    parts.append(mark(m, arts, "guide", 48, (0, 36, 20.6), (1, 0, 0), (0, 1, 0)))
    board = geo.box("keyboardplate", (398, 100, 1.2), (0, -38, -11), m["void"], 0)
    parts.append(lay(board))
    return parts


def keyboard(m, arts):
    """(fixed parts, parts of the flap)."""
    cover, flap = shell(m)
    return [cover, *fins(m), *caps(m, arts), *underside(m, arts), *flap_seams(m)], [flap, *flap_ribs(m)]
