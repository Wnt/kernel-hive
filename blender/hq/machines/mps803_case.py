"""Case of the Commodore MPS-803: base with its rear panel and mains switch, body cover with fins and paper slot, top cover with the badge.

Everything but the base is made in the body frame of mps803_layout.py and tilted into place by `tilted`.
"""

import math

import bits
import geo
from commodore import din
from machines import mps803_layout as lay
from parts import mark


def tilted(obs):
    for o in obs:
        geo.move(o, (0, 0, lay.RISE), (lay.TILT, 0, 0))
    return obs


def slab(name, x, s, t, mat, r=0.6, seg=2):
    """Box between two limits on each axis."""
    size = (x[1] - x[0], s[1] - s[0], t[1] - t[0])
    return geo.box(name, size, ((x[0] + x[1]) / 2, (s[0] + s[1]) / 2, t[0]), mat, r, seg)


def hood(w, drop, wall, r, seg=5):
    """Outline (x, t) of a cover seen from the front: flat top with rounded shoulders and two sides that hang down."""
    out = [(w - r + r * math.cos(math.pi / 2 * i / seg), -r + r * math.sin(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    q = r - wall if r > wall else 0.2
    inn = [(w - wall - q + q * math.cos(math.pi / 2 * i / seg), -wall - q + q * math.sin(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    right = [(w - wall, drop), (w, drop), *out]
    left = [(-x, z) for x, z in reversed(right)]
    under = [(-x, z) for x, z in inn] + [(x, z) for x, z in reversed(inn)]
    return [*right, *left, *under]


# --- base -------------------------------------------------------------------------------------


def base(m, arts):
    """The tub: a wedge on the desk that carries the rim of the tilted body."""

    def ring(w, s0, s1, t, r):
        return [(x, *lay.desk(y, t)) for x, y in geo.rrect(w, s1 - s0, r, 4, 0, (s0 + s1) / 2)]

    low, rim = lay.BAND
    rings = [
        [(x, y, lay.FOOT) for x, y in geo.rrect(314, 176, 4, 4, 0, 6.5)],
        [(x, y, lay.FOOT + 1.5) for x, y in geo.rrect(316.4, 178.6, 5, 4, 0, 6.6)],
        ring(320.4, -90.4, 93.0, low, 5),
        ring(327.6, -92.6, 94.0, low + 0.4, 5),
        ring(331.6, -92.8, 95.6, low + 2.6, 5),
        ring(332.4, -92.8, 96.0, rim - 0.4, 5),
        ring(328.0, -92.0, 93.6, rim - 0.4, 4),
        ring(316.0, -88.0, 90.6, low - 0.5, 4),
        [(x, y, 6.0) for x, y in geo.rrect(311, 173, 3, 4, 0, 6.5)],
    ]
    ob = geo.loft("base", rings, m["case"])
    x0, x1, z1, y0 = lay.PORTS
    slope = 0.7
    geo.cut(ob, [geo.hull("c", [(x0 - 2, y0, -4), (x1 + 2, y0, -4), (x1 + 2, 120, -4), (x0 - 2, 120, -4)],
                          [(x0 + slope, y0, z1), (x1 - slope, y0, z1), (x1 - slope, 120, z1), (x0 + slope, 120, z1)], None)])  # fmt: skip
    floor = geo.box("base_ports", (x1 - x0 + 8, 1.6, z1 - 2), ((x0 + x1) / 2, y0 - 0.8, 6), m["case"], 0)
    y0, y1, z0, z1 = lay.POWER
    geo.cut(ob, [geo.box("c", (24, y1 - y0 - 1.6, z1 - z0 - 4.6), (160, (y0 + y1) / 2, z0 + 0.8), None, 0)])
    cx, cz = lay.CORD
    geo.cut(ob, [geo.box("c", (12.4, 24, 12.4), (cx, 100, cz - 6.2), None, 0.4, 1)])
    out = [ob, floor, *rear(m, arts), *switch(m, arts)]
    k = bits.Kit(arts["flat"], arts)
    for sx in (-1, 1):
        for y in (-70, 76):
            k.at(sx * 146, y).box(11, 7, lay.FOOT + 0.8, "rubber", floor=True)
    k.at()
    for s in (-1, 1):  # air slots under the board and the transformer
        for i in range(9):
            k.box(2.2, 46, 0.1, "void", x=s * 96 + (i - 4) * 5, y=-24, z=lay.FOOT - 0.09, floor=True)
    k.at(0, 40, lay.FOOT - 0.05, 0, 180).label("under", 70, 30)
    out.append(k.make("bits_foot", m["print"]))
    return out


def rear(m, arts):
    y0 = lay.PORTS[3]
    out = []
    for x in lay.DINS[:2]:
        out += din(m, (x, y0 + 6.4, lay.DINS[2]), "y", 6, 9.1)
        out.append(geo.cylinder("base_boss", 9.0, y0 - 0.5, y0 + 2.6, "y", m["case"], (x, lay.DINS[2]), 28))
    k = bits.Kit(arts["flat"], arts)
    right = (-1, 0, 0)
    for x, name in lay.SWITCHES:
        z = lay.DINS[2]
        k.at().box(9.6, 0.3, 8.0, "void", x=x, y=y0 + 0.05, z=z - 4.0)
        k.box(4.6, 5.4, 5.6, "slider", x=x + 1.7, y=y0 + 2.7, z=z - 2.6, taper=0.3)
        out += [geo.box("base_frame", (12.6, 0.9, 0.9), (x, y0 + 0.4, z + d), m["case"], 0.3, 1) for d in (4.4, -5.6)]
        out += [geo.box("base_frame", (0.9, 0.9, 10.8), (x + s * 5.9, y0 + 0.4, z - 5.5), m["case"], 0.3, 1) for s in (-1, 1)]
        out.append(mark(m, arts, name, 2.3, (x, y0 + 0.08, z + 7.3), right))
        out.append(mark(m, arts, "n45" if name == "DEVICE" else "n68", 2.1, (x, y0 + 0.08, z - 7.4), right))
    out.append(mark(m, arts, "SERIAL INTERFACE", 2.2, (sum(lay.DINS[:2]) / 2, y0 + 0.08, 8.0), right))
    x0, x1, z0, _ = lay.LABEL

    def wall(z):  # the wedge's rear face leans a little
        a, b = 95.8, lay.desk(93.0, lay.BAND[0])
        return a + (b[0] - a) * (z - 3.5) / (b[1] - 3.5)

    k.at().quad([(x1 - 1.5, wall(z0) + 0.35, z0), (x1 - 69.5, wall(z0) + 0.35, z0), (x1 - 69.5, wall(z0 + 20) + 0.35, z0 + 20), (x1 - 1.5, wall(z0 + 20) + 0.35, z0 + 20)], "plate")  # fmt: skip
    k.quad([(x0 + 25, wall(z0) + 0.35, z0), (x0 + 2, wall(z0) + 0.35, z0), (x0 + 2, wall(z0 + 20) + 0.35, z0 + 20), (x0 + 25, wall(z0 + 20) + 0.35, z0 + 20)], "plate2")  # fmt: skip
    cx, cz = lay.CORD
    k.at(cx, 0, cz).box(12.2, 1, 12.2, "groove", y=91, z=-6.1)
    k.tube([(5.4, 90), (5.4, 98.4), (4.6, 99.4), (3.7, 99.4)], "cable", "y", 18)
    out.append(k.make("bits_rear", m["print"]))
    return out


def switch(m, arts):
    y0, y1, z0, z1 = lay.POWER
    ym, x = (y0 + y1) / 2, 158.7
    ob = geo.box("base_switch", (4.6, y1 - y0, z1 - z0), (x, ym, z0), m["case"], 0.6, 2)
    geo.cut(ob, [geo.box("c", (12, y1 - y0 - 4.4, z1 - z0 - 6.8), (x, ym, z0 + 1.8), None, 0.3, 1)])
    k = bits.Kit(arts["flat"], arts)
    zm, w = z0 + 1.8 + (z1 - z0 - 6.8) / 2, (z1 - z0 - 7.4) / 2
    a, b = y0 + 2.5, y1 - 2.5
    prof = [(a, 152), (a, 159.4), (a + 1, 160.0), (ym, 159.2), (b - 1, 162.2), (b, 161.4), (b, 152)]  # pressed at the front: off
    n = [k._add([(px, y, zm + s * w) for y, px in prof]) for s in (-1, 1)]
    for i in range(6):
        k.poly([n[0] + i, n[0] + i + 1, n[1] + i + 1, n[1] + i], "black")
    k.poly([n[0] + i for i in reversed(range(7))], "black")
    k.poly([n[1] + i for i in range(7)], "black")
    k.at(160.75, ym + 6.5, zm, 0, 90, 0).box(1.7, 1.7, 0.1, "white")
    out = [ob, k.make("bits_switch", m["print"])]
    px, pz = x + 2.34, z1 - 2.5
    out += [mark(m, arts, n, 2.1, (px, y, pz), (0, 1, 0)) for n, y in (("POWER", ym), ("zero", y0 + 3), ("one", y1 - 3))]
    return out


# --- body cover -------------------------------------------------------------------------------


def body(m, arts):
    """Rear part of the top with fins, slot and shelf, both sides, the rounded front and the deck under the top cover."""
    c, w = m["case"], lay.SIDE
    x0, x1, s0, s1, top, foot = lay.FINS
    low = lay.BAND[1]
    roof = geo.prism("body_roof", hood(w, foot, 2.3, 3.2), "y", lay.EDGE, s0 - 0.6, c)
    cuts = [slab("c", (lay.KNOB[0] - 1.0, lay.KNOB[2] + 0.6), (18, 57.0), (-60, 9), None, 0),
            slab("c", (lay.LEVER[0] - lay.LEVER[1] / 2, lay.LEVER[0] + lay.LEVER[1] / 2), (20, lay.LEVER[3]), (-9, 9), None, 0),
            *(slab("c", x, (20, 55.0), (-9, 9), None, 0) for x in lay.CAPS)]  # fmt: skip
    geo.cut(roof, cuts)
    out = [roof, slab("body_roof2", (-140.6, 140.6), (s0 - 0.8, lay.ROOF), (-2.3, 0), c, 0.5, 1)]
    for sx in (-1, 1):
        side = [(lay.SEAM + 0.2, low + 0.2), (lay.REAR, low + 0.2), (94.3, foot - 0.2), (s0 - 0.8, foot - 0.2), (s0 - 0.8, lay.SKIRT - 0.8), (lay.SEAM + 0.2, lay.SKIRT - 0.8)]
        out.append(geo.prism("body_side", side, "x", sx * (w - 2.6), sx * w, c, 0.4, 1))
        out.append(slab("body_ledge", sorted((sx * 158.4, sx * 163.0)), (-92, 12), (-14, -3.4), c, 0.5, 1))
        out.append(slab("body_floor", sorted((sx * 139, sx * (w - 0.4))), (s0 - 1, s1 - 0.4), (foot - 2, foot), c, 0.3, 1))
        out.append(slab("body_inner", sorted((sx * 134.2, sx * (x0 + 1.2))), (s0 - 0.6, s1), (foot - 1, 0.6), c, 0.8, 2))
        n, pitch, d = 6, (s1 - s0 - 4.2) / 5, 4.2
        for i in range(n):
            y = s0 + i * pitch
            pts = [(sx * x0, y), (sx * (x1 - 7), y), (sx * x1, y + 1.7), (sx * x1, y + d), (sx * x0, y + d)]
            out.append(geo.prism("body_fin", pts, "z", foot - 0.6, top, c, 0.45, 1))
    wall = geo.hull("body_rear", [(-w + 0.3, lay.REAR - 2.4, low + 0.2), (w - 0.3, lay.REAR - 2.4, low + 0.2), (w - 0.3, lay.REAR, low + 0.2), (-w + 0.3, lay.REAR, low + 0.2)],
                    [(-w + 0.3, lay.BACK - 1.7, foot), (w - 0.3, lay.BACK - 1.7, foot), (w - 0.3, lay.BACK + 0.6, foot), (-w + 0.3, lay.BACK + 0.6, foot)], c, 0.4, 1)  # fmt: skip
    hx, hw, ht = lay.HOOKS
    geo.cut(wall, [geo.box("c", (hw + 2, 16, 4.2), (sx * hx, lay.BACK + 1, ht - 2.1), None, 0) for sx in (-1, 1)])
    out += [wall, slab("body_shelf", (-134.4, 134.4), (lay.ROOF - 6, lay.BACK + 0.5), (lay.SHELF - 2, lay.SHELF), c, 0.7, 2),
            slab("body_back", (-134.4, 134.4), (lay.BACK - 2, lay.BACK + 0.6), (foot - 0.2, lay.SHELF - 0.6), c, 0.3, 1)]  # fmt: skip
    for i in range(11):
        out.append(slab("body_rib", (-120.6 + 24 * i, -119.4 + 24 * i), (lay.ROOF - 5, lay.ROOF - 0.8), (lay.SHELF - 0.2, -2), c, 0))
    out.append(mark(m, arts, "OPEN", 2.0, (lay.LEVER[0], 53.0, 0.06), (1, 0, 0), (0, 1, 0)))
    return [*out, front(m), *deck(m, arts)]


def front(m):
    """The front cover, open to the rear, with large rounded edges."""
    a, b = lay.SEAM - 0.7, lay.FRONT
    h, mid = -lay.BAND[0], lay.BAND[0] / 2

    def ring(d, s, r=5.5):
        return geo.xz(geo.rrect(lay.W - 2 * d, h - 2 * d, max(r - d, 0.6), 4, 0, mid), s)

    arcs = [(q, b + e) for q, e in reversed(geo.edge_arc(5.0, 5))]
    return geo.loft("body_front", [ring(1.9, b + 4), ring(1.9, a + 0.1), ring(0.35, a), ring(0, a - 0.4), *(ring(q, s) for q, s in arcs)], m["case"])


def deck(m, arts):
    """What one sees once the top cover is up: the deck with the hollow for the cassette, air slots and the card of lamp and button."""
    c = m["case"]
    x0, x1, s0, s1 = lay.POCKET
    mx0, mx1, ms0, ms1 = lay.MECH
    ob = slab("body_deck", (-160.5, 163.5), (-92.6, 37.6), (lay.DECK - 2.4, lay.DECK), c, 0)
    geo.cut(ob, [slab("c", (mx0, mx1), (ms0, 60), (-40, 0), None, 0)])
    geo.cut(ob, [slab("c", (x0, x1), (s0, ms0 + 0.5), (-40, 0), None, 0)])
    geo.cut(ob, [slab("c", (-170, mx0 + 0.5), (15.5, 60), (-40, 0), None, 0)])  # room for the knob
    geo.cut(ob, [slab("c", (-114, -62), (-72, s0 + 0.5), (-40, 0), None, 0)])
    out = [ob]
    floor = -29.4
    out.append(slab("body_pocket", (x0 - 2, x1 + 2), (s0 - 2, ms0), (floor - 1.6, floor), c, 0))
    out += [slab("body_pocket", (a - 1.6, a), (s0 - 1.6, ms0), (floor, lay.DECK - 0.2), c, 0) for a in (x0, x1 + 1.6)]
    out += [slab("body_pocket", x, (s0 - 1.6, s0), (floor, lay.DECK - 0.2), c, 0) for x in ((x0 - 1.6, -113.9), (-62.1, x1 + 1.6))]
    out += [slab("body_pocket", (-115.5, -60.5), (-73.6, s0 + 0.5), (-23, -21.4), c, 0), slab("body_pocket", (-115.5, -60.5), (-73.6, -72), (-22, lay.DECK - 0.2), c, 0)]
    out += [slab("body_pocket", (a - 1.6, a), (-73, s0), (-22, lay.DECK - 0.2), c, 0) for a in (-114, -60.4)]
    out.append(slab("body_pocket", (-113.9, -62.1), (s0 - 1.6, s0), (floor, -21.5), c, 0))
    k = bits.Kit(arts["flat"], arts)
    k.at()
    for i in range(4):
        out.append(slab("body_slot", (-4, 141), (-31.6 + 6 * i, -28.4 + 6 * i), (lay.DECK - 0.2, lay.DECK + 1.0), c, 0.4, 1))
        k.box(145, 1.5, 0.12, "void", x=68.5, y=-27.0 + 6 * i, z=lay.DECK)
    out.append(slab("body_tray", (82, 152), (-79, -51), (lay.DECK - 0.2, lay.DECK + 1.4), c, 0.8, 2))
    for x, s in ((-154, -84), (155, -84)):  # wells of the two case screws
        k.at(x, s, lay.DECK).tube([(4.6, 0.02), (4.6, 0.1)], "void", "z", 18)
    out.append(k.make("bits_deck", m["print"]))
    return [*out, card(m, arts)]


def card(m, arts):
    """Switch card under the badge: the lamp on its foot and the push switch."""
    k = bits.Kit(arts["flat"], arts)
    k.at()
    lx, ls = lay.LAMP[:2]
    kx, ks = lay.KEY[:2]
    for x, s, w in ((lx + 1, ls, 14), (kx, ks, 18)):  # the brown card shows in two windows of the tray
        k.box(w, 16, 0.3, "card", x=x, y=s, z=lay.DECK + 1.4)
    k.box(3.4, 5, 4.4, "white", x=lx, y=ls - 0.5, z=lay.DECK + 1.6)
    k.box(12, 12, 3.4, "black", x=kx, y=ks, z=lay.DECK + 1.6)
    k.at(kx, ks, lay.DECK).tube([(3.4, 5), (3.4, 6.6), (3, 7)], "white", "z", 16)
    return k.make("bits_card", m["print"])


# --- top cover --------------------------------------------------------------------------------


def lid(m, arts):
    c, w = m["case"], lay.SIDE
    a, b = lay.SEAM + 0.5, lay.EDGE - 0.5
    ob = geo.prism("lid", hood(w - 0.12, lay.SKIRT, 2.2, 3.2), "y", a, b, c)
    for sx in (-1, 1):  # corner taken off, so that it swings clear of the front cover
        geo.cut(ob, [geo.prism("c", [(a - 1, lay.SKIRT + 6), (a - 1, lay.SKIRT - 1), (a + 2.4, lay.SKIRT - 1)], "x", *sorted((sx * 150, sx * 175)), None)])
    i, (p0, p1) = lay.IN, lay.PLATE
    geo.cut(ob, [slab("c", (-i, i), (p0, 60), (-6, 9), None, 0)])
    geo.cut(ob, [slab("c", (lay.KNOB[0] - 0.8, lay.KNOB[2] + 0.6), (18.5, 60), (-20, 9), None, 0),
                 slab("c", (lay.LEVER[0] - lay.LEVER[1] / 2, lay.LEVER[0] + lay.LEVER[1] / 2), (29.0, 60), (-9, 9), None, 0)])  # fmt: skip
    for sx in (-1, 1):
        geo.cut(ob, [slab("c", sorted((sx * 162, sx * 170)), lay.GRIP, (-20, -6.6), None, 0)])
    r0, r1 = lay.RIBS
    s0, s1 = lay.STRIP
    lx, ls, lw, ld = lay.LAMP
    kx, ks, kw, kd = lay.KEY
    plate = slab("lid_plate", (-i - 0.2, i + 0.2), (p0 - 0.4, r0), (-3.0, -0.9), c, 0)
    geo.cut(plate, [slab("c", (kx - kw / 2 - 0.5, kx + kw / 2 + 0.5), (ks - kd / 2 - 0.5, ks + kd / 2 + 0.5), (-9, 9), None, 0),
                    slab("c", (lx - lw / 2 - 0.15, lx + lw / 2 + 0.15), (ls - ld / 2 - 0.15, ls + ld / 2 + 0.15), (-9, 9), None, 0)])  # fmt: skip
    out = [ob, plate, slab("lid_plate", (-i - 0.2, i + 0.2), (r0 - 0.2, p1 + 0.5), (-3.4, -2.4), c, 0)]
    n = 9
    for j in range(n):
        s = r0 + (r1 - r0) * j / n
        out.append(slab("lid_rib", (-i, i), (s + 0.12, s + 0.62), (-2.5, -0.75), c, 0))
    out += badge(m, arts, s0, s1)
    return [*out, *window(m, arts)]


def badge(m, arts, s0, s1):
    """The printed strip, a foil on the plate, cut out round button and lamp."""
    (u0, v0, u1, v1), _ = arts["strip"]
    kx, ks, kw, kd = lay.KEY
    lx, ls, lw, ld = lay.LAMP
    holes = [(lx - lw / 2 - 0.1, lx + lw / 2 + 0.1, ls - ld / 2 - 0.1, ls + ld / 2 + 0.1), (kx - kw / 2 - 0.35, kx + kw / 2 + 0.35, ks - kd / 2 - 0.35, ks + kd / 2 + 0.35)]
    k = bits.Kit(arts["flat"], arts)
    k.at()
    xs = sorted({-lay.IN, lay.IN, *(h[i] for h in holes for i in (0, 1))})
    ss = sorted({s0, s1, *(h[i] for h in holes for i in (2, 3))})
    for a, b in zip(xs, xs[1:], strict=False):
        for c, d in zip(ss, ss[1:], strict=False):
            if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                continue
            f = [u0 + (u1 - u0) * (x / (2 * lay.IN) + 0.5) for x in (a, b)] + [v0 + (v1 - v0) * (y - s0) / (s1 - s0) for y in (c, d)]
            k.quad([(a, c, -0.8), (b, c, -0.8), (b, d, -0.8), (a, d, -0.8)], (f[0], f[2], f[1], f[3]))
    return [k.make("bits_strip", m["print"])]


def window(m, arts):
    """Smoked window, one skin, with cheeks at its ends, the paper cutter's teeth and thirteen marks."""
    k, w = bits.Kit({"smoke": (0.5, 0.5)}), lay.IN - 0.3
    k.at()
    prof = lay.SHADE
    rows = [k._add([(-w, s, t), (w, s, t)]) for s, t in prof]
    for a, b in zip(rows, rows[1:], strict=False):
        k.poly([a, a + 1, b + 1, b], "smoke")
    for sx in (-1, 1):
        n = k._add([(sx * w, s, t) for s, t in prof] + [(sx * w, prof[-1][0], -1.0)])
        idx = list(range(n, n + len(prof) + 1))
        k.poly(idx if sx < 0 else idx[::-1], "smoke")
    s, t = prof[-1]
    teeth = round(2 * w / 2.2)
    for i in range(teeth):
        x = -w + 2 * w * i / teeth
        n = k._add([(x, s, t), (x + 2 * w / teeth, s, t), (x + w / teeth, s + 1.1, t - 0.1)])
        k.poly([n, n + 1, n + 2], "smoke")
    skin = k.make("lid_window", m["smoke"], 25)
    q = bits.Kit(arts["flat"])
    for x in lay.LENS:
        q.at(x, 26.6, 2.9, 0, 0, 14).box(0.7, 8.4, 0.25, "amber")
        q.box(2.0, 1.2, 0.25, "amber", y=-3.6)
    return [skin, q.make("bits_lens", m["print"])]


def key(m, arts):
    """Paper Advance: a cap with rounded shoulders that carries its own print. It stands on the switch, so it stays when the cover lifts."""
    x, s, w, d = lay.KEY
    k = bits.Kit(arts["flat"], arts)
    k.at(x, s, 0)
    rings = [(0, -4.6), (0, 0.3), (0.35, 0.95), (1.0, 1.25)]
    n = [k._add([(px, py, z) for px, py in geo.rrect(w - 2 * q, d - 2 * q, 1.4 - q, 3)]) for q, z in rings]
    for a, b in zip(n, n[1:], strict=False):
        for i in range(16):
            j = (i + 1) % 16
            k.poly([a + i, a + j, b + j, b + i], "key")
    (u0, v0, u1, v1), _ = arts["key"]
    top = geo.rrect(w - 2, d - 2, 0.4, 3)
    k.poly([n[-1] + i for i in range(16)], [(u0 + (u1 - u0) * (px / w + 0.5), v0 + (v1 - v0) * (py / d + 0.5)) for px, py in top])
    return k.make("bits_key", m["print"], 50)


def lamp(m):
    x, s, w, d = lay.LAMP
    return slab("lens", (x - w / 2, x + w / 2), (s - d / 2, s + d / 2), (-6.2, -0.55), m["lens"], 0.2, 1)


__all__ = ["base", "body", "key", "lamp", "lid", "tilted"]
