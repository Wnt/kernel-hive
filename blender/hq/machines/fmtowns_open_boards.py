"""Circuit boards of the FM TOWNS 2F: main board, second board, midplane, riser card and the board of the power supply.
Places: fmtowns_layout.py. Tower's own frame (fmtowns_tower.py): x right, y to the rear, z up."""

import math

from machines import fmtowns_layout as lay
from machines.ibm5160_boards import Kit

# where the board's own x, y and out-of-the-board directions point
LEFT = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # x to the front, parts to the left
RIGHT = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # x to the rear, parts to the right
REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))  # x to the left, parts to the rear
FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))


def inside(x, y, pts):
    """Is the point inside the outline?"""
    odd = False
    for (x0, y0), (x1, y1) in zip(pts, [*pts[1:], pts[0]], strict=True):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0):
            odd = not odd
    return odd


def sheet(k, w, h, name, edge, pts=None, hole=None):
    """Board 1.6 mm thick, lower left corner at 0, its parts' face at z = 0, printed on both sides; `hole` is a rectangular opening."""
    pts = pts or [(0, 0), (w, 0), (w, h), (0, h)]
    for z, n in ((0.0, name), (-1.6, name + "_b")):
        k.at()
        u0, v0, u1, v1 = k.rects[n][0]
        i = k._add([(x, y, z) for x, y in pts])
        uv = [(u0 + (u1 - u0) * (x / w if z == 0 else 1 - x / w), v0 + (v1 - v0) * y / h) for x, y in pts]
        idx = list(range(i, i + len(pts)))
        if not hole:
            k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
            continue
        xs, ys = (sorted({p[i] for p in pts} | {hole[i], hole[i + 2]}) for i in (0, 1))
        for xa, xb in zip(xs, xs[1:], strict=False):  # in tiles, around the opening and inside the outline
            for ya, yb in zip(ys, ys[1:], strict=False):
                mx, my = (xa + xb) / 2, (ya + yb) / 2
                if (hole[0] < mx < hole[2] and hole[1] < my < hole[3]) or not inside(mx, my, pts):
                    continue
                q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
                t = [(u0 + (u1 - u0) * (x / w if z == 0 else 1 - x / w), v0 + (v1 - v0) * y / h) for x, y in q]
                n = k._add([(x, y, z) for x, y in q])
                f = [n, n + 1, n + 2, n + 3]
                k.poly(f if z == 0 else f[::-1], t if z == 0 else t[::-1])
    if hole:
        x0, y0, x1, y1 = hole
        ring = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
        for i, (x, y) in enumerate(ring):
            xb, yb = ring[(i + 1) % 4]
            n = k._add([(x, y, -1.6), (xb, yb, -1.6), (xb, yb, 0), (x, y, 0)])
            k.poly([n, n + 1, n + 2, n + 3], edge)
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def feet(k, w, d, h, nu, nv, up=False):
    """Pins of a flat chip: one bent strip a side, drawn; nu above and below, nv at the sides."""
    for n, ln, half, flat in ((nu, w, d / 2, True), (nv, d, w / 2, False)):
        if not n:
            continue
        p = min(1.27, (ln - 1.2) / max(n - 1, 1)) * n / 2
        u0, v0, u1, v1 = k.rects[f"pins{n}"][0]
        vm = (v0 + v1) / 2
        rows = ((half - 0.1, h * 0.5), (half + 0.7, h * 0.48), (half + 1.1, 0.12), (half + 1.9, 0.05))
        for s in (-1, 1):
            for (r0, z0), (r1, z1) in zip(rows, rows[1:], strict=False):
                a = p * s
                if flat:
                    q = [(a, s * r0, z0), (a, s * r1, z1), (-a, s * r1, z1), (-a, s * r0, z0)]
                else:
                    q = [(s * r0, -a, z0), (s * r1, -a, z1), (s * r1, a, z1), (s * r0, a, z0)]
                m = k._add(q)
                k.poly([m, m + 1, m + 2, m + 3], [(u0, vm), (u0, vm), (u1, vm), (u1, vm)])


def small_chip(k, x, y, n, up, name):
    w = n / 2 * 1.27 + 0.6
    k.at(x, y, 0, 90 if up else 0)
    k.box(w, 5.3, 1.8, "body", z=0.25, top=name, taper=0.25)
    feet(k, w, 5.3, 1.9, n // 2, 0)


def flat_chip(k, x, y, w, d, nu, nv, name):
    k.at(x, y).box(w, d, 2.9, "body", z=0.35, top=name, taper=0.3)
    feet(k, w, d, 3.0, nu, nv)


def pack(k, x, y, up, ln):
    """Resistor pack: a thin blue comb standing on its row of pins."""
    k.at(x, y, 0, 90 if up else 0)
    k.box(ln, 2.0, 5.2, "resistor_dark", z=0.8, top="resistor_pack", taper=0.25)


def can(k, x, y, dia, h, col="can", z=0.0):
    k.at(x, y, z)
    r = dia / 2
    k.tube(
        [(r * 0.92, 0.3), (r, 0.8), (r, h - 0.6), (r * 0.9, h, "cantop"), (r * 0.8, h - 0.25, "cantop")], col, "z", 16
    )
    if dia > 6:
        k.box(dia * 0.62, 0.35, 0.05, "wgrey", z=h - 0.25)
        k.box(0.35, dia * 0.62, 0.05, "wgrey", z=h - 0.25)


def zips(k, places):
    for x, y in places:
        k.at(x, y).box(26, 2.9, 8.4, "body", z=1.4, taper=0.25)
        k.box(24.4, 1.4, 1.4, "pin")


# --- main board ---------------------------------------------------------------------------------


def frame(arts):
    return Kit(arts["in"], (lay.X, lay.REAR, lay.Z), LEFT)


def at(px, py):
    return lay.u(px), lay.H - lay.v(py)


def main_board(m, arts):
    k = frame(arts)
    sheet(k, lay.W, lay.H, "main", "edge")
    for i, (_r, px, py, n, up, _s) in enumerate(lay.SO):
        small_chip(k, *at(px, py), n, up, f"ic:so{i}")
    for i, (_r, px, py, w, h, nu, nv, _s, _t) in enumerate(lay.QFP):
        flat_chip(k, *at(px, py), w, h, nu, nv, f"ic:q{i}")
    for r, px, py, _s in lay.ROMS:
        k.at(*at(px, py), 0, -90).dip(40, 15.24)
        k.at(*at(px, py)).label("ic:" + r, 51, 13.2, z=4.24)
    k.at(*at(lay.MCU[1], lay.MCU[2])).dip(40, 15.24, "ic:mcu")
    for i, (_r, px, py, n, _s) in enumerate(lay.DIP):
        k.at(*at(px, py), 0, -90).dip(n, 7.62)
        k.at(*at(px, py)).label(f"ic:dip{i}", n * 1.27 + 0.4, 5.6, z=4.24)
    zips(k, [at(*p) for p in lay.ZIPS])
    for _r, px, py, up, ln in lay.RM:
        pack(k, *at(px, py), up, ln)
    for px, _n in lay.SIMMS:
        x, y0 = at(px, lay.SIMM_V[1])
        y1 = at(px, lay.SIMM_V[0])[1]
        ln = y1 - y0
        k.at(x, (y0 + y1) / 2, 0, 90).box(ln - 3, 8.4, 8.8, "simm", z=0.3)
        k.label("simmtop", ln - 3, 8.4, z=9.14)
        for s in (-1, 1):  # posts and the tongues that hold a module
            k.box(5.4, 8.8, 13.0, "simm", s * (ln / 2 - 2.6), 0, 0.3, taper=0.3)
            k.box(1.4, 6.4, 12.0, "simmdark", s * (ln / 2 - 6.2), 1.2, 6.0)
            k.box(6.5, 1.6, 4.6, "simm", s * (ln / 2 - 2.0), -3.4, 13.2)
    x, y = at(*lay.CPU[:2])
    k.at(x, y).box(40, 40, 4.0, "sock", z=0.3)
    k.label("pga", 39, 39, z=4.34)
    px, py, n, rows = lay.CN12
    k.at(*at(px, py)).box(n * 2.54 + 2, 8.6, 1.6, "sock", z=0.2)
    k.label("field", n * 2.54 + 2, 8.6, z=1.84)
    for px, y0, y1, _n, _r in lay.EDGE:
        a, b = at(px, y0)[1], at(px, y1)[1]
        x0 = lay.u(px) + 1
        k.at((x0 + lay.W + 3.4) / 2, (a + b) / 2, 0, 90).box(a - b, lay.W + 3.4 - x0, 11.6, "sock", z=0.3, taper=0.3)
        u0, v0, u1, v1 = k.rects["combs"][0]
        w2 = (lay.W + 3.4 - x0) / 2 - 0.4
        ln = (a - b) / 2 - 0.4
        k.quad([(-ln, -w2, 11.94), (ln, -w2, 11.94), (ln, w2, 11.94), (-ln, w2, 11.94)], (u0, v0, u1, v1))
    px, py, ln, wide = lay.CN7
    k.at(*at(px, py)).box(ln, wide, 9.6, "sock", z=0.3, taper=0.2)
    for y in (-2.0, 2.0):
        k.box(ln - 8, 2.2, 0.1, "black", 0, y, 9.92)
    for s in (-1, 1):
        k.box(5, wide + 1.6, 12.6, "sock2", s * (ln / 2 - 2.0), 0, 0.3, taper=0.4)
    px, py, ln, wide = lay.CN5
    k.at(*at(px, py)).box(ln, wide, 2.4, "sock", z=0.3)
    k.label("header24", ln - 2, wide - 2, z=2.74)
    for s in (-1, 1):
        k.box(ln, 1.2, 7.2, "sock", 0, s * (wide / 2 - 0.6), 2.6)
        k.box(5.0, 6.0, 12.4, "sock2", s * (ln / 2 + 1.4), 0, 0.3, taper=0.8)
    for i in range(24):
        for y in (-1.27, 1.27):
            k.box(0.6, 0.6, 5.0, "gold", (i - 11.5) * (ln - 6) / 24, y, 2.7)
    for (px, py, _s), n in zip(lay.OSC, ("l_osc", "l_osc2"), strict=True):
        k.at(*at(px, py), 0, 90).box(20.4, 12.6, 5.4, "osc", z=0.5, taper=0.4)
        k.label(n, 19.2, 11, z=5.94)
    x, y = at(*lay.CRYSTAL)
    k.at(x, y, 0, 90)
    rings = []
    for z, r in ((0.5, 2.4), (12.6, 2.4), (13.4, 1.7)):  # tall can with round ends
        half = [(3.1 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-90, 91, 30)]
        rings.append(k._add([(p, q, z) for p, q in [*half, *[(-p, -q) for p, q in half]]]))
    for a, b in zip(rings, rings[1:], strict=False):
        for i in range(14):
            j = (i + 1) % 14
            k.poly([a + i, a + j, b + j, b + i], "crystal2")
    k.poly([rings[-1] + i for i in range(14)], "crystal2")
    for px, py in lay.SCREWS:
        k.at(*at(px, py)).tube([(2.6, 0), (2.6, 3.4), (3.0, 3.5), (3.0, 5.0), (2.2, 5.6)], "brasspost", "z", 14)
        k.box(3.2, 0.7, 0.06, "black", z=5.6)
        k.box(0.7, 3.2, 0.06, "black", z=5.6)
    x, y = at(*lay.SPACER)
    k.at(x, y).tube([(2.9, 0), (2.9, 15.0), (1.7, 15.0), (1.7, 12.0, "black")], "brasspost", "z", 6)
    for px, py, dia, ln in lay.CANS:  # lying cans
        x, y = at(px, py)
        k.at(x, y, dia / 2 + 0.3, -36)
        k.tube(
            [(dia * 0.46, -ln / 2), (dia / 2, -ln / 2 + 0.6), (dia / 2, ln / 2 - 0.6), (dia * 0.46, ln / 2, "cantop")],
            "can",
            "x",
            14,
        )
    for px, py, up in lay.BEADS:
        k.at(*at(px, py), 0, 90 if up else 0).box(5.6, 2.6, 2.6, "sock2", z=0.6, taper=0.3)
        k.box(1.0, 2.7, 2.7, "coral", 1.2, 0, 0.58, taper=0.3)
    for _s, py in lay.TAGS:
        k.at(*at(1525, py))
        for s in (-1, 1):
            k.box(2.4, 1.6, 4.4, "tag", s * 1.5, s * 0.6, 0.3, taper=0.3)
    for z, ln, h, n in lay.SOCKETS:  # bodies of the sockets behind the steel plate
        k.at(8.6, z - lay.Z).box(15.0, ln, h - 1.5, "sock", z=0.3)
        k.box(3.0, ln + 6, h, "sock2", -6.4, 0, 0.3)
        if n != "SCSI":
            for i in range(12):
                k.box(3.6, 0.8, 0.8, "pin", 9.0, (i - 5.5) * (ln - 12) / 12, 3.4)
    return k.make("bits_mainboard", m["inside"])


def processor(m, arts):
    k = frame(arts)
    x, y = at(*lay.CPU[:2])
    w = lay.CPU[2]
    k.at(x, y).box(w, w, 3.0, "ceramic", z=5.6, top="cpu", taper=0.2)
    k.quad([(w / 2, -w / 2, 5.58), (-w / 2, -w / 2, 5.58), (-w / 2, w / 2, 5.58), (w / 2, w / 2, 5.58)], "cpu_b")
    for i in range(14):
        for j in range(14):
            if min(i, j, 13 - i, 13 - j) < 3:
                k.box(0.5, 0.5, 2.8, "gold", (i - 6.5) * 2.54, (j - 6.5) * 2.54, 2.8 + 0.02)
    return k.make("bits_cpu", m["inside"])


# --- second board --------------------------------------------------------------------------------------


def second_board(m, arts):
    k = Kit(arts["in"], (lay.X2, lay.REAR - lay.W2, lay.Z2), RIGHT)
    sheet(k, lay.W2, lay.H2, "second", "edge")
    y = lambda v: lay.H2 - v  # noqa: E731
    for x, v, n, up in lay.SO2:
        small_chip(k, x, y(v), n, up, f"ic:plain{n}")
    for x, v, w, h, n in lay.QFP2:
        flat_chip(k, x, y(v), w, h, n, n, f"ic:r{w}{h}")
    for x, v in lay.DIP2:
        k.at(x, y(v), 0, -90).dip(20, 7.62)
    zips(k, [(x, y(v)) for x, v in lay.ZIP2])
    for x, v, up in lay.RM2:
        pack(k, x, y(v), up, 23)
    for x, v, dia, h in lay.CANS2:
        can(k, x, y(v), dia, h)
    # socket for the riser card: a grey block at the front edge, open to the front, its contacts bent down behind it
    x, v0, v1 = lay.RISER_AT
    k.at(x + 5, y((v0 + v1) / 2)).box(10, v1 - v0, 11.5, "dinbeige", z=0.4)
    for i in range(32):
        a = (i - 15.5) * 2.54
        for h, r in ((9.4, 7.6), (6.2, 5.0)):
            k.wire([(5.0, a, h), (5.0 + r * 0.6, a, h), (5.0 + r, a, h * 0.6), (5.0 + r, a, -0.2)], 0.36, "pin", 3)
    for u in (25.5,):  # the RGB socket and the four sound sockets
        k.at(210, 241.2 - lay.Z2).box(14, 36, 13, "sock", z=0.3)
        k.box(3, 44, 14, "sock2", 6.0, 0, 0.3)
        for i in range(8):
            k.box(3.6, 0.8, 0.8, "pin", -8.6, (i - 3.5) * 2.77, 3.4)
        for z in (57.9, 42.2, 27.2):
            k.at(209.5, z - lay.Z2).box(14, 12.6, 12, "sock", z=0.3)
    # block that joins the two boards, seen between them
    k.at(120, 150, -1.6)
    return k.make("bits_second", m["inside"])


# --- midplane and riser ------------------------------------------------------------------------------------


def midplane(m, arts):
    k = Kit(arts["in"], (lay.MX, lay.MY, lay.MZ), REAR)
    sheet(k, lay.MW, lay.MH, "middle", "edge2", lay.MIDPLANE, lay.MIDHOLE)
    top = lay.Z + lay.H - lay.MZ
    for px, y0, y1, _n, _r in lay.EDGE:  # plugs for the main board's three sockets
        a, b = top - lay.v(y0), top - lay.v(y1)
        del px
        k.at(lay.MX - lay.X + 6.0, (a + b) / 2, 0, 90).box(a - b - 5, 7.4, 1.5, "sock2", z=0.05)
    k.at(*lay.POWER, 0, 90).box(72, 10.5, 3.6, "din", z=0.05)  # power
    k.label("idc17", 66, 6, z=3.7)
    k.at(27, 199).box(8, 5, 4.5, "din", z=0.05)  # small white plug, the only part seen on the upper half
    can(k, 70, 122, 8, 5.0)
    for z, h in ((26, 192), (110, 34), (176, 30)):  # cream strip along the edge beside the main board, with its lugs
        k.at(lay.MW + (0.8 if h > 99 else 2.6), z + h / 2, -8.6).box(2.0, h, 18, "ivory", taper=0)
    rear = k.make("bits_midplane", m["inside"])
    k = Kit(arts["in"], (lay.MX - lay.MW, lay.MY - 1.6, lay.MZ), FRONT)
    # front face: headers for the drives, the CD unit and the front panel, two cans, the small interface card
    for z in (277.7, 247.1):  # the two diskette drives plug straight in
        k.at(48, z - lay.MZ).box(50, 8.6, 8.4, "sock", z=0.05)
        k.label("idc17", 45, 6, z=8.5)
    k.at(24, 40, 0, 90).box(56, 9, 8.0, "sock", z=0.05)
    k.label("idc17", 45, 6, z=8.1)
    for x, y, n in ((92, 150, 6), (92, 118, 4), (40, 172, 5)):
        k.at(x, y).box(n * 2.5 + 3, 6, 8.0, "wwhite", z=0.05)
        for i in range(n):
            k.box(1.2, 2.6, 0.06, "black", (i - (n - 1) / 2) * 2.5, 0, 8.06)
    for x, y in ((80, 60), (94, 60)):
        can(k, x, y, 10, 14)
    return [rear, k.make("bits_midplane", m["inside"])]


def riser(m, arts):
    """Card with the sockets of the expansion slots, plugged into the second board at its left edge."""
    k = Kit(arts["in"], (lay.RX, lay.RY, lay.RZ), REAR)
    sheet(k, lay.RW, lay.RH, "riser", "edge2", lay.RISER)
    for x in (35, 59):
        k.at(x, lay.RH / 2, 0, 90).box(94, 8.8, 8.6, "din", z=0.1)
        k.label("din96", 94, 8.8, z=8.74)
    for y in (28.6, 93.4):  # white catches in the notch
        k.at(22, y).box(6, 4, 6, "din", z=-3.0)
    return k.make("bits_riser", m["inside"])


# --- power supply board ------------------------------------------------------------------------------------------


def supply_board(m, arts):
    k = Kit(arts["in"], (lay.PX, lay.PREAR, lay.PZ), LEFT)
    sheet(k, lay.PW, lay.PH, "supply", "paper")
    p = lambda px, py: (lay.pu(px, py), lay.PH - lay.pv(py))  # noqa: E731
    for px, py, dia, h, col in lay.PCAN:
        if col == "brown":
            k.at(*p(px, py)).tube(
                [(15.2, 0.3), (16, 1.0), (16, h - 1.4), (15.0, h), (12.4, h), (12.0, h - 0.7)], "brown", "z", 28
            )
            k.box(7, 3.4, 0.1, "wblue", 0, -10, h - 0.68)
        else:
            can(k, *p(px, py), dia, h, "brown" if dia > 11 else "can")
    for px, py, n in lay.PDIP:
        k.at(*p(px, py)).dip(n, 7.62)
    for i, (what, px, py, w, d, h, s) in enumerate(lay.PBLOCK):
        x, y = p(px, py)
        k.at(x, y)
        if what == "tr":  # ferrite core with a paper label over it, winding between two flanges
            k.box(w, d * 0.5, h * 0.72, "coreblack", z=1.0)
            k.box(w * 0.86, d * 0.96, h * 0.55, "coreblack", z=2.0, taper=0.6)
            for sx in (-1, 1):
                k.box(w * 0.24, d * 0.6, h * 0.5, "copper", sx * w * 0.36, 0, 4.0)
            k.box(w * 0.42, d, h - 1.0, "tape", z=1.0)
            k.label(f"t{i}", w * 0.42, d, z=h + 0.03)
        elif what == "tr2":
            k.box(w, d * 0.5, h - 1, "aludark", z=1.0)
            k.label(f"t{i}", w, d * 0.5, z=h + 0.03)
            for sx in (-1, 0, 1):
                k.box(w * 0.2, d, h * 0.8, "bobbin" if h > 15 else "coreblack", sx * w * 0.3, 0, 0.6, taper=0.6)
        elif what == "coil":
            k.box(w + 2, d * 0.24, h * 0.9, "coreblack", 0, d * 0.42, 0.4)
            k.box(w + 2, d * 0.24, h * 0.9, "coreblack", 0, -d * 0.42, 0.4)
            k.at(x, y, h * 0.55).tube([(h * 0.4, -d * 0.36), (h * 0.4, d * 0.36)], "copper", "y", 14)
        elif what == "rod":
            k.tube([(3.0, 0.4), (3.0, h), (2.0, h + 0.4)], "coreblack", "z", 12)
            k.tube([(4.6, 2.0), (4.6, h - 5)], "copper", "z", 14, "winding")
        elif what == "relay":
            k.box(w, d, h, "relay", z=0.5, taper=0.4)
        else:
            k.box(w, d, h, "relay", z=1.4, taper=0.3)
    for px, py, w, d, h, fins in lay.PSINK:
        x, y = p(px, py)
        k.at(x, y + 4).box(w, 2.6 if fins else 1.8, h, "alu", z=2.0)
        if fins:
            for i in range(6):
                k.box(w, 0.9, h - 4 - i * 0.5, "alu", 0, -2.4 - 2.0 * i, 2.0)
        else:
            k.box(w, d, 1.8, "alu", 0, d / 2 - 1, h + 0.2)
            k.at(x - 1, y + 2.2).box(11, 4, 15, "coreblack", 0, -1.4, 3.0)
            k.at(x - 1, y - 1.4, 12.5, 0, 0, 90).screw(2.6, 0, 1.6)
        k.at(x + (6 if fins else 14), y - (10 if fins else 0)).box(10, 4, 14, "coreblack", 0, 0, 3.0)
    for px, py, w, d, h, col in lay.PFILM:
        k.at(*p(px, py)).box(w, d, h, col, z=0.6, taper=min(w, d) * 0.28)
    for px, py in lay.PDISC:
        k.at(*p(px, py)).tube([(2.4, -1.6), (4.4, -0.8), (4.4, 0.8), (2.4, 1.6)], "orangedisc", "y", 12)
        k.at(*p(px, py), 4.6).tube([(2.6, -1.6), (4.8, -0.8), (4.8, 0.8), (2.6, 1.6)], "orangedisc", "y", 12)
    for px, py, up, ln, dia, col in lay.PRES:
        k.at(*p(px, py), 0, 90 if up else 0).axial(ln * 0.8, dia / 2, ln + 3.2, col, n=6)
    for px, py, up, ln in lay.PLINK:
        k.at(*p(px, py), 0, 90 if up else 0).wire(
            [(-ln / 2, 0, 0), (-ln / 2, 0, 0.9), (ln / 2, 0, 0.9), (ln / 2, 0, 0)], 0.35, "link", 3
        )
    x, y = p(403, 1045)  # fuse in its clips
    k.at(x, y, 4.4).tube([(2.7, -10, "pin"), (2.7, -6), (2.7, 6, "pin"), (2.7, 10, "pin")], "fuse", "y", 10)
    for s in (-1, 1):
        k.at(x, y + s * 8).box(5, 3.4, 3.4, "pin", z=0.1)
    x, y = p(1720, 1245)
    k.at(x - 4, y).tube([(4.6, 0.3), (4.6, 7), (2.0, 7.1), (2.0, 6.6)], "trimmer", "z", 18)
    # connector for the midplane: white housing at the front edge, its contacts bent to the board
    px, y0, y1 = lay.PCONN
    a, b = lay.PH - lay.pv(y0), lay.PH - lay.pv(y1)
    k.at(lay.PW - 4.0, (a + b) / 2, 0, 90).box(a - b + 6, 9.0, 11.0, "din", z=0.3, taper=0.3)
    for i in range(18):
        q = (a + b) / 2 + (i - 8.5) * (a - b - 6) / 17
        k.at(lay.PW - 10.0, q).box(4.0, 1.2, 0.8, "pin", z=6.0)
        k.box(0.8, 1.2, 6.4, "pin", -2.0, 0, 0)
    k.at(lay.PW - 16, lay.PH - lay.pv(790)).box(16, 9, 9, "wwhite", z=0.4, taper=0.6)
    k.at(lay.PW - 5, lay.PH - lay.pv(1055)).box(6, 5, 6, "wwhite", z=0.3)
    return k.make("bits_psuboard", m["inside"])
