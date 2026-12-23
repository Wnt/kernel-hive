"""NZXT N7 Z370 main board of the H500 build with its white covers, and what plugs into it: processor, clamp, memory, coin cell.
Built from h500_layout.py in the case's frame. Sources: h500.sources.md, "Inside".
"""

import math
import random
from types import SimpleNamespace

import geo
import pipeline as pl

from machines import h500_layout as lay
from machines.h500_inside import glow
from machines.ibm5160_boards import Kit, sheet

AT = (71.4, 208.0, 129.0)  # rear lower corner of the component side
AXES = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # rows of the frame: a runs to the front, u up, height towards the glass
LOW_H, CORNER_H = 10.8, 23.0  # tops of the two white covers over the board
CA, CB = lay.CPU
SPAN = 78.0 - AT[0]  # the board's back to the tray's stand-offs


def frame(arts):
    return Kit(arts, AT, AXES)


ORDER = 1  # see mixed()


def on(k, a, b, h=0.0, turn=0.0):
    """Stand at a layout place: a from the rear edge, b down from the upper one."""
    return k.at(a, lay.H - b, h, turn)


def spot(a, b, h=0.0):
    """Layout place -> case x, y, z."""
    return (AT[0] - h, AT[1] - a, AT[2] + lay.H - b)


def round_print(k, name, r, z, share=0.5, n=28):
    """The round middle of a square picture, `share` of its width from the centre to the rim."""
    u0, v0, u1, v1 = k.rects[name][0]
    pts = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
    a = k._add([(r * x, r * y, z) for x, y in pts])
    k.poly(
        list(range(a, a + n)),
        [((u0 + u1) / 2 + (u1 - u0) * share * x, (v0 + v1) / 2 + (v1 - v0) * share * y) for x, y in pts],
    )


# --- small parts ----------------------------------------------------------------------------------------


def can(k, a, b, d, h, sleeve):
    on(k, a, b)
    r = d / 2
    k.box(d + 0.4, d + 0.4, 0.7, "ink")
    top = "tin" if sleeve == "steelcan" else "goldcan"
    k.tube([(r, 0.7), (r, h - 0.4), (r * 0.88, h, top)], "tind" if sleeve == "steelcan" else sleeve, "z", 10)
    if sleeve == "steelcan":
        k.box(r * 0.62, r * 1.3, 0.05, "steelcan", x=-r * 0.5, z=h)


def cubes(k):
    for a, b, w, d, h in lay.CUBES:
        on(k, a, b).box(w, d, h, "choke", z=0.1, taper=0.3)
    for a, b, w, d in lay.CHOKES:
        on(k, a, b).box(w, d, 4.4, "ferrite", z=0.1, taper=0.3)


def header(k, a, b, n, rows, kind):
    pitch = 2.0 if kind == "usb3" else 2.54
    w, d = n * pitch, rows * pitch
    on(k, a, b)
    if kind in ("box", "usb3"):
        x, y = w / 2 + 1, d / 2 + 1  # floor between the walls
        i = k._add([(-x, -y, 1.8), (x, -y, 1.8), (x, y, 1.8), (-x, y, 1.8)])
        k.poly([i, i + 1, i + 2, i + 3], "ink")
        for s in (-1, 1):
            k.box(w + 3.4, 0.9, 8.4, "ink", y=s * (d / 2 + 1.25))
            k.box(0.9, d + 3.4, 8.4, "ink", x=s * (w / 2 + 1.25))
    else:
        k.box(w, d, 2.5, "ink")
        if kind != "bare":  # the guide of a fan plug
            k.box(w * 0.62, 0.9, 7.4, "ink", x=-w * 0.12, y=-d / 2 - 0.5)
    for i in range(n):
        for j in range(rows):
            k.box(0.6, 0.6, 7.0, "pin", x=(i - (n - 1) / 2) * pitch, y=(j - (rows - 1) / 2) * pitch, z=1.2)


def slots(k):
    for kind, a0, b, n in lay.SLOTS:
        on(k, a0 + n / 2, b).box(n, 7.4, 11.0, "socket", z=0.2, top="slot:" + kind)
        if kind == "x16":  # latch at the front end
            k.box(8, 3.2, 6, "socket", x=n / 2 + 4, z=0.2)
            k.box(8.4, 8.4, 9.4, "plastic", x=n / 2 + 13.6, z=0.2, taper=0.8)
            k.box(5.0, 13.6, 4.0, "plastic", x=n / 2 + 16.4, z=8.0, taper=0.4)
    for a in lay.DIMMS:
        on(k, a, lay.DIMM_B, 0, -90).box(135, 6.6, 9.4, "socket", z=0.2)
        k.label("dimm", 146, 6.6, z=9.64)
        for s in (-1, 1):  # catches of the memory
            k.box(7.0, 6.2, 9.4, "socket", x=s * 70.6, z=0.2)
            k.box(5.6, 4.4, 9.0, "plastic", x=s * 71.4, z=9.2, taper=0.6)


def socket(k):
    """LGA1151 socket and its back frame. The clamp and the lever are parts of their own."""
    q = math.sqrt(0.5)  # four-sided tubes stand on a corner, so the frame is turned by 45 degrees
    on(k, CA, CB, 0, 45).tube([(42.5 * q, 0.1), (42.5 * q, 3.1), (38.1 * q, 3.1), (38.1 * q, 2.6)], "socket", "z", 4)
    on(k, CA, CB).label("contacts", 38.1, 38.1, z=2.66)
    for a, b in ((-17.6, 29.4), (17.6, 29.4), (0, -34.4)):  # shoulder screws
        on(k, CA + a, CB - b).tube(
            [(4.0, 0.1), (4.0, 2.2), (3.4, 5.4), (3.0, 5.9), (1.4, 5.9), (1.4, 5.0, "hole")], "nickel", "z", 12
        )
    on(k, CA, CB - 34.6)  # hinge plate above the socket, between its shoulder screws
    for s in (-1, 1):
        k.box(16, 5.4, 1.4, "nickel", x=s * 15.0, z=0.2)
        k.box(7, 1.2, 6.6, "nickel", x=s * 19.4, y=2.4, z=0.2)


def rear_blocks(k):
    """Bodies of the rear sockets between their faces and the board, under the black cover; b ranges and heights as on the I/O plate."""
    for b0, b1, h, deep, col in ((4, 20, 16, 17, "tin"), (24, 33, 12, 15, "ink"), (37, 60, 26, 21, "tin"), (64, 79, 16, 14, "tin"), (83, 100, 16, 23, "tin"), (104, 124, 30, 26, "tin"), (128, 155, 34, 20, "ink")):  # fmt: skip
        k.at(deep / 2 - 2.4, lay.H - (b0 + b1) / 2).box(deep, b1 - b0, h, col, z=0.1)


def board(m, arts):
    """The bare board with everything soldered or screwed to it: sockets, heat sinks, black cover of the rear sockets."""
    k = frame(arts)
    sheet(k, SimpleNamespace(name="board", w=lay.W, h=lay.H))
    for q in lay.CANS:
        can(k, *q)
    cubes(k)
    for a, b, w, d, h in lay.CHIPS:
        on(k, a, b).box(w, d, h, "chip", z=0.1, taper=0.1)
    for q in lay.HEADERS:
        header(k, *q)
    slots(k)
    socket(k)
    rear_blocks(k)
    for (a, b), nx, ny, face in ((lay.ATX, 2, 12, "atx"), (lay.ATX12, 4, 2, "atx12")):
        w, d = nx * 4.2 + 1.2, ny * 4.2 + 1.2
        on(k, a, b).box(w, d, 12.6, "ink", z=0.1, top=face)
        k.box(
            1.6 if nx < ny else 5,
            5 if nx < ny else 1.6,
            8,
            "ink",
            x=w / 2 + 0.7 if nx < ny else 0,
            y=0 if nx < ny else -d / 2 - 0.7,
            z=2,
        )
    for a, b in lay.M2:
        on(k, a, b).box(5.8, 22, 4.0, "ink", z=0.1)
        k.at(a, lay.H - b, 4.14, 90).label("m2", 22, 5.8)
    for a, b in lay.NUTS:
        on(k, a, b).tube([(2.9, 0.1), (2.9, 2.6), (1.5, 2.6), (1.4, 1.6, "hole")], "tin", "z", 10)
    a, b = lay.BATTERY
    on(k, a, b).tube([(11.4, 0.1), (11.4, 3.0), (10.4, 3.0), (10.4, 1.4)], "ink", "z", 24)
    k.box(7, 3.0, 4.4, "tin", y=-11.4, z=0.1)
    for a, b in lay.SATA:
        on(k, a, b).box(15.4, 17.0, 13.0, "ink", z=0.1)
        for s in (-1, 1):
            k.at(a + 7.76, lay.H - b, 6.8 + s * 3.2, 0, 90).box(5.4, 14.2, 0.05, "hole")
            k.box(1.3, 10.6, 0.3, "ivory")
    a, b = lay.USB3_2
    on(k, a, b).box(12, 23, 9.4, "ink", z=0.1)
    k.at(a + 6.04, lay.H - b, 4.8, 0, 90).box(6.4, 20, 0.05, "hole")
    a, b = lay.DIGITS
    on(k, a, b).box(15, 12.4, 8.0, "ink", z=0.1)
    k.label("digits", 15, 12.4, z=8.14)
    for a, b, name in lay.BUTTONS:
        on(k, a, b).tube([(5.9, 0.1), (5.9, 7.6), (5.2, 8.4), (4.7, 8.4), (4.7, 7.8, "ink")], "white", "z", 24)
        k.label(name, 6.6, 6.6, z=7.86)
    on(k, 228.6, 299.8).box(5.4, 3.6, 3.4, "tin", z=0.1)
    k.box(1.6, 1.6, 3.0, "ink", x=-1, z=3.4)
    on(k, 236.4, 299.4).box(5.8, 5.8, 3.4, "tin", z=0.1)
    k.tube([(1.8, 3.4), (1.8, 5.0)], "white", "z", 10)
    # heat sinks of the regulator: two finned bars that meet in a mitre
    (a0, a1), (b0, b1) = lay.SINK_A, lay.SINK_B
    ea, eb = lay.SINK_END
    n = 5
    for i in range(n + 1):
        t0, t1 = i / (n + 1), (i + (0.62 if i < n - 1 else 1)) / (n + 1)
        if i == n:
            break
        p, q = (a0 + (a1 - a0) * t0, b0 + (b1 - b0) * t0), (a0 + (a1 - a0) * t1, b0 + (b1 - b0) * t1)
        for pts in ([p, (p[0], eb), (q[0], eb), q], [p, q, (ea, q[1]), (ea, p[1])]):
            slab(k, pts, 5.0, 18.6, "steelblack")
    for pts in ([(a0, b0), (a0, eb), (a1, eb), (a1, b1)], [(a0, b0), (a1, b1), (ea, b1), (ea, b0)]):
        slab(k, pts, 2.6, 7.4, "steelblack")
    a, b, w, d = lay.CHIPSET
    on(k, a, b).box(24, 24, 1.8, "chip", z=0.1)
    k.box(w, d, 3.4, "steelblack", z=1.9, floor=True)
    for i in range(8):
        k.box(w, 3.4, 4.2, "steelblack", y=(i - 3.5) * (d - 4) / 7.4, z=4.0, taper=0.3)
    out = [k.make("bits_n7", m["inside"])]
    # black cover over the rear sockets, open towards the rear and the board
    x0, x1 = AT[0] - 42.4, AT[0] - 0.4
    y0, y1, z0, z1 = 208 - 25.6, 208.6, 434 - 156.8, 434 - 0.9
    hood = geo.box("hood", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["black"], 2.0, 2)
    geo.cut(hood, [geo.box("c", (60, 60, z1 - z0 - 3.2), (x0 + 1.6 + 30, y0 + 1.6 + 30, z0 + 1.6), None, 0)])
    return [*out, hood]


def mixed(obs):
    """One object with its faces in another order, same shape. The packer of the shade map lays a few thin faces of this board over
    others in most orders; `pipeline.ao_unwrap` then stops the build. If a change of the board brings that back, try the next ORDER."""
    import bmesh  # not there when the artwork is drawn

    geo.weigh([o for o in obs if not o.name.startswith("bits")])  # openable.build passes over what is called "bits"
    for o in obs:
        pl.grain_uv(o)
        pl.order_layers(o)
    ob = geo.join(obs, "bits_board")
    dice = random.Random(ORDER)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.sort(key=lambda f: dice.random())
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def slab(k, pts, h0, h1, col, top=None):
    """Upright block on an outline of layout places."""
    p = [(a, lay.H - b) for a, b in pts]
    if sum(p[i - 1][0] * q[1] - q[0] * p[i - 1][1] for i, q in enumerate(p)) < 0:
        p = p[::-1]
    k.at()
    lo, hi = k._add([(*q, h0) for q in p]), k._add([(*q, h1) for q in p])
    n = len(p)
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], col)
    k.poly([hi + i for i in range(n)], top or col)
    k.poly([lo + i for i in reversed(range(n))], col)


# --- white covers ---------------------------------------------------------------------------------------


def plate(name, pts, h0, h1, mat, r=0.6):
    """White sheet part: an outline of layout places between two heights over the board."""
    return geo.prism(name, [(AT[1] - a, 434 - b) for a, b in pts], "x", AT[0] - h1, AT[0] - h0, mat, r, 2)


def rect(a0, b0, a1, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


def cutter(a0, b0, a1, b1, h0=-4.0, h1=40.0):
    x0, x1 = AT[0] - h1, AT[0] - h0
    return geo.box("c", (x1 - x0, a1 - a0, b1 - b0), ((x0 + x1) / 2, AT[1] - (a0 + a1) / 2, 434 - b1), None, 0)


def overlay(m, arts, name, a0, b0, a1, b1, h):
    k = frame(arts)
    on(k, (a0 + a1) / 2, (b0 + b1) / 2).label(name, a1 - a0, b1 - b0, z=h)
    return k.make("bits_" + name, m["inside"])


def cover_low(m, arts):
    """The big lower cover: a painted sheet with turned-down edges, windows for the slots, the memory and the plugs."""
    w = m["white"]
    top = plate("low", lay.LOW, 3.0, LOW_H, w, 1.0)
    inner = [(2.3, 159.0), (171.8, 159.0), (171.8, 11.0), (241.6, 11.0), (241.6, 295.2), (2.3, 295.2)]
    geo.cut(top, [plate("c", inner, -4.0, LOW_H - 1.4, None, 0)])
    joined = [q for q in lay.OPEN if q[2] - q[0] > 0]
    for q in joined:
        geo.cut(top, [cutter(*q)])
    geo.cut(
        top, [geo.cylinder("c", 3.3, 20, 90, "x", None, (AT[1] - a, 434 - b), 16) for a, b in lay.SCREWS if b > 100]
    )
    # both M.2 places and the coin cell are reached through windows under the lids; the shield over the chipset stands proud
    for a0, b0, a1, b1 in lay.M2PANELS:
        geo.cut(top, [cutter(a0 + 38, b0 + 2.4, a1 - 7, b1 - 2.4)])
    geo.cut(top, [cutter(43, 256.4, 59, 270.6)])
    geo.cut(top, [cutter(241.0, 197.6, 250, 263.0, -4.0, 9.9)])  # sockets that look over the front edge
    a0, b0, a1, b1 = lay.GRILLE
    out = [top]
    lid = plate("shield", rect(a0, b0, a1 - 0.6, b1), LOW_H - 0.6, LOW_H + 3.2, w, 0.9)
    geo.cut(lid, [plate("c", rect(a0 - 5, b0 + 1.4, a1 - 2, b1 - 1.4), -4, LOW_H + 1.8, None, 0)])
    return [*out, lid, overlay(m, arts, "grille", a0 + 0.9, b0 + 0.9, a1 - 1.5, b1 - 0.9, LOW_H + 3.24)]


def cover_corner(m, arts):
    """Pierced cover over the regulator's heat sink, an L with turned-down edges, and the lid with the maker's mark below it."""
    w = m["white"]
    (a0, a1), (b0, b1), ea, eb = lay.CORNER["a"], lay.CORNER["b"], lay.CORNER["end_a"], lay.CORNER["end_b"]
    pts = [(a0, b0), (ea, b0), (ea, b1), (a1, b1), (a1, eb), (a0, eb)]
    t = 1.4
    inner = [(a0 + t, b0 + t), (ea - t, b0 + t), (ea - t, b1 + 9), (a1 + 9, b1 + 9), (a1 + 9, eb - t), (a0 + t, eb - t)]
    ob = plate("corner", pts, 8.0, CORNER_H, w, 0.8)
    geo.cut(ob, [plate("c", inner, -4, CORNER_H - t, None, 0)])
    k = frame(arts)
    # the picture covers the whole square; only the L of it is used
    u0, v0, u1, v1 = arts["xt"]["rects"]["corner"][0]
    e = 0.9

    def uv(a, b):
        return (u0 + (u1 - u0) * (a - a0) / (ea - a0), v1 - (v1 - v0) * (b - b0) / (eb - b0))

    for q in ([(a0 + e, b0 + e), (a0 + e, eb - e), (a1 - e, eb - e), (a1 - e, b1 - e)], [(a0 + e, b0 + e), (a1 - e, b1 - e), (ea - e, b1 - e), (ea - e, b0 + e)]):  # fmt: skip
        n = k.at()._add([(a, lay.H - b, CORNER_H + 0.04) for a, b in q])
        k.poly([n, n + 1, n + 2, n + 3], [uv(*p) for p in q])
    return [ob, k.make("bits_corner", m["inside"])]


def covers_m2(m, arts):
    """The lids that come off without tools: over the first M.2 place, the coin cell, the second M.2 place, and the marked strip."""
    w, out = m["white"], []

    def lid(name, q, h0, h1):
        ob = plate(name, rect(*q), h0, h1, w, 0.8)
        t = 1.2
        geo.cut(ob, [plate("c", rect(q[0] + t, q[1] + t, q[2] - t, q[3] - t), -4, h1 - t, None, 0)])
        return ob

    for q in lay.M2PANELS:
        out.append(lid("lid", q, LOW_H + 0.1, LOW_H + 2.6))
    out.append(lid("lid", lay.TOPPANEL, 6.2, LOW_H + 2.6))
    out.append(lid("lid", lay.TOPPLATE, 6.2, LOW_H - 0.4))
    a0, b0, a1, b1 = lay.TOPPANEL
    out.append(overlay(m, arts, "toppanel", a0 + 0.9, b0 + 0.9, a1 - 0.9, b1 - 0.9, LOW_H + 2.64))
    return out


# --- processor and memory --------------------------------------------------------------------------------


def clamp(m, arts):
    """Load plate of the socket, hinged above it; returns the place of the hinge."""
    k = frame(arts)
    on(k, CA, CB)
    z = 6.3
    for s in (-1, 1):
        k.box(7.2, 47, 1.4, "nickel", x=s * 19.0, z=z, floor=True)
        k.box(1.0, 44, 2.6, "nickel", x=s * 22.2, z=z - 1.4, floor=True)
        k.box(5.6, 5.6, 1.2, "nickel", x=s * 13.4, y=25.6, z=z - 0.2, floor=True)
        k.box(30.9, 7.4, 1.4, "nickel", y=s * 19.8, z=z, floor=True)
    k.box(9, 5.4, 1.2, "nickel", y=-25.8, z=z - 0.4, floor=True)
    return k.make("bits_clamp", m["inmetal"]), spot(CA, CB - 28.4, 6.0)


def lever(m, arts):
    """Bent wire that holds the plate down; it turns in the hinge plate above the socket."""
    k = frame(arts)
    on(k, CA, CB)
    y, z = 33.6, 7.6
    pts = [(-23, y, z), (-7, y, z), (-5.6, y - 3.4, z + 0.6), (5.6, y - 3.4, z + 0.6), (7, y, z), (25.4, y, z), (27.2, y - 1.6, z), (27.4, -10, z), (28.4, -13, z), (32.6, -16.6, z + 0.8), (32.4, -20, z + 0.8), (24.6, -28.6, z + 0.6), (20, -31, z + 0.6)]  # fmt: skip
    k.wire(pts, 1.1, "tin", 6)
    return k.make("bits_lever", m["inmetal"]), spot(CA, CB - y, z)


def processor(m, arts):
    k = frame(arts)
    on(k, CA, CB).box(37.5, 37.5, 1.2, "substrate", z=2.9)
    k.quad([(18.75, -18.75, 2.88), (-18.75, -18.75, 2.88), (-18.75, 18.75, 2.88), (18.75, 18.75, 2.88)], "lands")
    k.box(31.4, 33.4, 1.4, "lid", z=4.1, taper=0.2)
    k.box(29.4, 29.4, 2.6, "lid", z=5.5, taper=0.4)
    k.label("ihs", 28, 28, z=8.13)
    return k.make("bits_cpu", m["inmetal"])


def memory(m, arts, i):
    """One lit module: circuit board in two dark plates, the diffuser along its outer edge. h from the board."""
    k = frame(arts)
    a, u = lay.DIMMS[i], lay.H - lay.DIMM_B
    h0, w = 3.2, 133.0
    for s in (-1, 1):  # the module is 1.3 mm at its contacts, 6.4 mm at its plates
        for z0, z1, t, v0, v1 in ((h0, h0 + 7.4, 0.65, 0.0, 0.2), (h0 + 7.4, h0 + 40.0, 3.2, 0.2, 1.0)):
            r = arts["xt"]["rects"]["module"][0]
            q = [
                (a + s * t, u - w / 2, z0),
                (a + s * t, u + w / 2, z0),
                (a + s * t, u + w / 2, z1),
                (a + s * t, u - w / 2, z1),
            ]
            uv = (r[0], r[1] + (r[3] - r[1]) * v0, r[2], r[1] + (r[3] - r[1]) * v1)
            if s < 0:
                q = [q[1], q[0], q[3], q[2]]
            k.at().quad(q, uv)
    for z0, z1, t, col in ((h0, h0 + 7.4, 0.65, "pcbk"), (h0 + 7.4, h0 + 40, 3.2, "black")):
        for s in (-1, 1):
            y = u + s * w / 2
            q = [(a - t, y, z0), (a + t, y, z0), (a + t, y, z1), (a - t, y, z1)]
            c = k.uv[col]
            k.at().quad(q if s < 0 else q[::-1], (*c, *c))
    for z, t, col, up in ((h0, 0.65, "pcbk", -1), (h0 + 7.4, 3.2, "black", -1), (h0 + 40, 3.2, "black", 1)):
        q = [(a - t, u - w / 2, z), (a + t, u - w / 2, z), (a + t, u + w / 2, z), (a - t, u + w / 2, z)]
        c = k.uv[col]
        k.at().quad(q if up > 0 else q[::-1], (*c, *c))
    x1 = AT[0] - (h0 + 40)
    x0 = 23.35  # outer edge of the closed model's light
    z0 = AT[2] + u
    g = geo.box("bits_ramglow", (x1 - x0, 5.6, 124), ((x0 + x1) / 2, AT[1] - a, z0 - 62), m["glow"], 1.0, 1)
    glow(g, arts, f"ram{i}", lambda c: min(1, max(0, (z0 + 62 - c.z) / 124)))
    return [k.make("bits_ram", m["inside"]), g]


def cell(m, arts):
    k = frame(arts)
    on(k, *lay.BATTERY, 1.5).tube([(9.6, 0), (10, 0.5), (10, 2.7), (9.4, 3.2)], "tin", "z", 28)
    k.label("battery", 13.2, 13.2, z=3.24)
    return k.make("bits_cell", m["inmetal"])


def screws(m, arts):
    """Nine screws of the board; the covers leave their holes free."""
    k = frame(arts)
    for a, b in lay.SCREWS:
        on(k, a, b).tube(
            [(1.6, -4.2), (1.6, 0.05), (3.0, 0.05), (3.0, 1.2), (2.2, 2.2), (1.0, 2.2), (1.0, 1.4, "hole")],
            "tin",
            "z",
            12,
        )
    return k.make("bits_screws", m["inmetal"])


def back_frame(m, arts):
    """Socket's steel plate on the solder side, and the cooler's plastic plate over it with its four posts."""
    k = frame(arts)
    k.at(CA, lay.H - CB, -1.7, 0, 180)
    k.box(40, 58, 1.0, "nickeld", y=2, taper=2.4)  # rolled edge
    k.label("ilm", 35.2, 53.2, y=2, z=1.04)
    out = k.make("bits_ilm", m["inmetal"])
    return out


def back_plate(m, arts):
    k = frame(arts)
    z = -2.0
    pts = [(lay.HOLES[i][0], lay.H - lay.HOLES[i][1]) for i in (0, 1, 3, 2)]
    for i, p in enumerate(pts):
        q = pts[(i + 1) % 4]
        c = geo.Vector((CA, lay.H - CB))
        k.at()
        a, b = geo.Vector(p), geo.Vector(q)
        inw = lambda v, s: v + (c - v).normalized() * s  # noqa: E731
        ring = [a, b, inw(b, 14), inw(a, 14)]
        lo = k._add([(v.x, v.y, z - 3.0) for v in ring])
        hi = k._add([(v.x, v.y, z) for v in ring])
        order = [0, 1, 2, 3] if (b - a).x * (c - a).y - (b - a).y * (c - a).x > 0 else [3, 2, 1, 0]
        k.poly([hi + j for j in order], "plastic")
        k.poly([lo + j for j in reversed(order)], "plastic")
        for j in range(4):
            s, t = order[j], order[(j + 1) % 4]
            k.poly([lo + s, lo + t, hi + t, hi + s], "plastic")
    for p in pts:
        k.at(*p, 0).tube([(5.4, z - 3.4), (5.4, z), (1.9, z), (1.9, 9.6), (1.2, 9.8)], "plastic", "z", 14)
        k.tube([(1.9, 0.2), (1.9, 9.6), (1.2, 9.8)], "tind", "z", 10)
    return k.make("bits_backplate", m["inside"])


__all__ = ["AT", "back_plate", "board", "spot"]
