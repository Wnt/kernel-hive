"""Boards of the SGI Fuel as solids: system board, processor board, memory, graphics module.

Frame of `fuel_layout`: seen from the open side, x from the rear to the front, y up, z towards the viewer.
"""

import geo
from machines.indy import boards as ib
import pipeline as pl
from machines.fuel import layout as lay
from machines.o2.boards import picture, pin_sink, plate

Z = lay.MAIN.at[2]
on, rect = lay.on, lay.rect


def materials(a, m):
    m["ink"] = m["print"] = pl.material("ink", "#ffffff", 0.5, tex=f"{a}/fuel_inside.png", shine=f"{a}/fuel_shine.png")
    m["zinc"] = pl.material("zinc", "#c2c8c7", 0.36, 0.62, grain=a, normal=0.05, speck=f"{a}/galv.png")
    m["frame"] = pl.material("frame", "#94a09f", 0.45, 0.25, grain=a, normal=0.04)  # the case: matt grey-green plating
    m["duct"] = pl.material("duct", "#2590dc", 0.3)
    m["pale"] = pl.material("pale", "#cdd2d2", 0.42, 0.3, grain=a, normal=0.04)
    m["bay"] = pl.material("bay", "#1b1d20", 0.55, grain=a, normal=0.5)
    m["alu"] = pl.material("alu", "#a9abab", 0.38, 0.7)
    m["ivory"] = pl.material("ivory", "#cfcbb6", 0.45)
    return m


def _cans(k, f, table, org):
    """Aluminium capacitors: the printed top sits on a turned can."""
    for px, py, r in table:
        x, y = lay.page(px, py, org)
        tall = 10 if r > 4 else 7.6 if r > 3 else 6
        k.at(*f.b.place(x, y), f.z)
        k.tube([(r, 1), (r, tall - 1.6), (r * 0.93, tall - 1.2), (r, tall - 0.8), (r, tall - 0.02)], "silver", n=18)
        k.box(2 * r + 0.6, 2 * r + 0.6, 1.2, "chip")
        k.at()
        e = r * 0.72  # octagon with the picture
        q = r * 0.96
        pts = [(q, 0), (e, -e), (0, -q), (-e, -e), (-q, 0), (-e, e), (0, q), (e, e)]
        f.quad([(x + a, y + b, tall) for a, b in pts], [(x + a, y + b) for a, b in pts])


def _bolts(k, f, table, org):
    for q in table:
        ib.screw(k, *f.b.place(*lay.page(*q, org)), f.z, 3.6)


def system_board(m, arts):
    f, u = ib.Face(arts, lay.MAIN, "main"), ib.Face(arts, lay.MAIN, "pcb", True)
    k, page = f.k, lay.page
    (w, h), (nx, a, b) = lay.MAIN.size, lay.NOTCH
    out = [plate(f, m, u, [(0, 0), (0, h), (w, h), (w, b), (nx, b), (nx, a), (w, a), (w, 0)])]
    f.smalls("fuel_main")
    f.parts(lay.PARTS)
    for q in lay.CHOKES:
        f.block(*page(*q), 12.4, 12.4, 6, 0, 0.5)
        x, y = f.b.place(*page(*q))
        k.box(8, 1.6, 3.4, "copper", x, y - 6.4, Z + 1)
    _cans(k, f, lay.CAPS, lay.MAIN_ORG)
    _bolts(k, f, lay.BOLTS, lay.MAIN_ORG)
    # memory sockets with their latches
    xa, xb = (on(q, 0)[0] for q in lay.DIMM_X)
    cx = (xa + xb) / 2
    ln = lay.DIMM[0] + 5
    for py in lay.DIMMS:
        y = on(0, py)[1]
        for s in (-1, 1):
            k.box(ln, 2.6, 11, "header", cx, y + s * 2.6, Z)
        k.box(ln, 3, 4, "black", cx, y, Z)
        for s in (-1, 1):
            x = cx + s * (ln / 2 + 4)
            k.box(9, 8, 34, "header", x, y, Z, taper=0.5)
            k.box(8, 5, 30, "header", x + s * 4.4, y, Z + 6)
            k.box(3.4, 5.6, 1.6, "clipgreen", x - s * 1, y, Z + 34)
            k.box(4, 5.6, 1.6, "clipgreen", x + s * 6, y, Z + 36)
    # PCI slots, 64 bit
    xa, xb = (on(q, 0)[0] for q in lay.PCI_X)
    for py in lay.PCI:
        y = on(0, py)[1]
        for a, b in ((xa, xa + 81), (xa + 85, xb)):
            for s in (-1, 1):
                k.box(b - a, 2.8, 15.4, "slot", (a + b) / 2, y + s * 2.7, Z)
                n = int((b - a - 5) / 2.54)
                for i in range(n):
                    k.box(0.9, 0.5, 0.05, "tan", (a + b) / 2 + (i - (n - 1) / 2) * 2.54, y + s * 1.6, Z + 15.4)
            k.box(b - a, 2.8, 3, "black", (a + b) / 2, y, Z)
        k.box(4.2, 8.2, 15.4, "slot", xa + 83, y, Z)
        for x in (xa + 1, xb - 1):
            k.box(3, 8.2, 15.4, "slot", x, y, Z)
    # main power: 24 pins in a black shell
    px, py, w, h = lay.POWER
    x, y = on(px, py)
    k.box(w, h, 9, "header", x, y, Z)
    for i in range(12):
        for s in (-1, 1):
            k.box(3.6, 3.6, 0.05, "black", x + s * 2.4, y + (i - 5.5) * 4.2, Z + 9)
    for px, py, w, h in lay.MEZZ:
        x, y = on(px, py)
        for s in (-1, 1):
            k.box(w, 1.6, 6, "header", x, y + s * (h / 2 - 0.8), Z)
        k.box(w - 4, 1.4, 5, "header", x, y, Z)
        n = int((w - 4) / 1.27)
        for i in range(0, n, 2):
            k.box(0.6, 2.4, 0.05, "tan", x + (i - n / 2) * 1.27, y, Z + 5)
    x, y = on(*lay.CELL)
    k.box(26, 15, 3, "header", x, y, Z)
    k.at(x, y, Z + 3)
    k.tube([(6.2, 0), (6.2, 2), (5.8, 2.4)], "silver", n=26)
    k.at()
    for px, py, w, h, nx, ny in lay.SINKS:
        x, y = on(px, py)
        k.box(w - 26, h - 24, 3, "chip", x, y, Z)
        k.box(w, h, 4, "fin", x, y, Z + 3)
        for i in range(nx):
            for j in range(ny):
                k.box(3.4, 3.4, 24, "fin", x + (i - (nx - 1) / 2) * (w - 4) / (nx - 1), y + (j - (ny - 1) / 2) * (h - 4) / (ny - 1), Z + 7, taper=0.3, floor=True)  # fmt: skip
    # sockets behind the rear panel
    for py, w, h, tall in (
        (131, 18, 13, 26),
        (146, 16, 15, 16),
        (164, 16, 14, 14),
        (180, 14, 12, 12),
        (205, 14, 32, 13),
        (228, 14, 32, 13),
        (247, 18, 16, 14),
        (262, 14, 13, 13),
    ):
        k.box(w, h, tall, "tin", w / 2 + 14, on(0, py)[1], Z)
    k.box(12, 54, 13, "header", 20, on(0, 217)[1], Z + 14)
    # small headers that the fans plug into
    for px, py, w, h, c in ((372, 262, 7, 10, "red"), (374, 296, 16, 6, "white"), (356, 288, 12, 5, "header")):
        k.box(w, h, 9, c, *on(px, py), Z)
    # sheet over the lower edge, with the two sockets of the graphics module
    x, y, w, h = rect(*lay.SHIELD)
    out.append(geo.box("shield", (w, h, 1.2), (x, y + h / 2, Z + 11), m["zinc"], 0, 1))
    for i in range(18):
        k.box(9, 1, 7, "silver", x - w / 2 + 7 + i * (w - 14) / 17, y + h - 1, Z + 5, taper=0.8)
    for px in (190, 262, 350):
        k.at(on(px, 0)[0], y + h / 2 + 8, Z + 12.2)
        k.tube([(8, 0), (7, 1.6), (5, 0.4), (3.4, 0.4), (3.4, 1.4), (2.4, 1.8)], "silver", n=20)
    k.at()
    for px, py, ln in lay.GFX_SOCKETS:
        x, y = on(px, py)
        for s in (-1, 1):
            k.box(ln, 3.4, 26, "header", x, y + s * 2.6, Z)
            for i in range(int(ln / 2)):
                k.box(0.9, 0.6, 0.05, "tan", x - ln / 2 + 2 + i * 1.94, y + s * 1.3, Z + 26)
        k.box(ln, 2, 18, "black", x, y, Z)
        for s in (-1, 1):
            k.box(3, 8.6, 26, "header", x + s * (ln / 2 + 1), y, Z)
    return [*out, f.make(m)]


def processor_board(m, arts):
    f, u = ib.Face(arts, lay.PIMM, "pimm_board"), ib.Face(arts, lay.PIMM, "pimm", True)
    k = f.k
    (w, h), (nx, ny) = lay.PIMM.size, lay.PIMM_NOTCH
    out = [plate(f, m, u, [(nx, 0), (nx, ny), (0.6, ny), (0.6, h), (w, h), (w, 0)])]
    f.smalls("fuel_pimm")
    f.parts(lay.PIMM_PARTS)
    _cans(k, f, lay.PIMM_CAPS, lay.PIMM_ORG)
    _bolts(k, f, lay.PIMM_BOLTS, lay.PIMM_ORG)
    px, py, w, h, nx, ny = lay.PIMM_SINK
    x, y = on(px, py)
    k.box(46, 46, 5, "chip", x, y, Z)
    pin_sink(k, x, y, Z + 5, w, h, nx, ny, 24, "fin", 3.2, 0.3)
    x, y = on(365, 235)  # the connector that joins it to the system board
    k.box(7, 96, 9, "header", x, y, Z)
    k.box(3, 90, 0.05, "black", x, y, Z + 9)
    return [*out, f.make(m)]


def memory(m, arts, i):
    """Module standing in socket `i`, parts on both sides."""
    k = ib.loose(arts)
    y = on(0, lay.DIMMS[i])[1]
    xa, xb = (on(q, 0)[0] for q in lay.DIMM_X)
    w, h = lay.DIMM
    x0, z = (xa + xb) / 2 - w / 2, Z + 4
    k.box(w, 1.3, h, "pcb", x0 + w / 2, y, z, floor=True)
    for s in (-1, 1):
        o, u = ((x0, y - 0.65, z), (w, 0, 0)) if s < 0 else ((x0 + w, y + 0.65, z), (-w, 0, 0))
        picture(k, "dimm", o, u, (0, 0, h), 0.02)
        for c in range(9):
            for v in (9.4, 24):
                t = 14 + c * 18.5
                x = x0 + t if s < 0 else x0 + w - t
                zz = z + h - v - 4.5
                k.box(13, 1.2, 9, "chip", x, y + s * 1.25, zz, floor=True)
                part = ((t - 6.5) / w, (h - v - 4.5) / h, (t + 6.5) / w, (h - v + 4.5) / h)
                o = (x + s * 6.5, y + s * 1.86, zz)
                picture(k, "dimm", o, (-s * 13, 0, 0), (0, 0, 9), 0.02, part)
    return [k.make("bits", m["print"])]


# --- graphics module ------------------------------------------------------------------

GX0, GX1 = on(161, 0)[0], on(410, 0)[0]
GY = on(0, 385)[1]  # the board's own height
GTOP = on(0, 351)[1]


def graphics(m, arts):
    """VPro board lying on its carrier: it plugs into the two sockets at the foot of the system board."""
    k = ib.loose(arts)
    out = []
    w, d = lay.GFX.size
    x0, z0 = GX0 + 2, Z + 8
    k.box(w, 1.6, d, "gfxgreen", x0 + w / 2, GY, z0, floor=True)
    # seen from above the page's y runs towards the open side
    picture(k, "graphics", (x0, GY + 0.8, z0 + d), (w, 0, 0), (0, 0, -d), 0.02)
    picture(k, "graphics", (x0 + w, GY - 0.8, z0 + d), (-w, 0, 0), (0, 0, -d), 0.02, (0, 0.2, 1, 1))
    for x in (20, 262, 284):
        for z in (36, 66, 96, 126):
            a, b = x0 + x, z0 + z
            k.box(12, 1.5, 20, "chip", a, GY + 1.6, b - 10, floor=True)
            picture(k, "graphics", (a - 6, GY + 2.35, b + 10), (12, 0, 0), (0, 0, -20), 0.02, ((x - 6) / w, 1 - (z + 10) / d, (x + 6) / w, 1 - (z - 10) / d))  # fmt: skip
    # heat spreader over the chips, with fins along the air stream
    sx, sw, sz, sd = x0 + 40, 206, z0 + 32, 124
    out.append(geo.box("sink", (sw, 5, sd), (sx + sw / 2, GY + 6, sz), m["alu"], 0.6, 1))
    for i in range(24):
        k.box(sw - 4, 20, 1.6, "fin", sx + sw / 2, GY + 18.5, sz + 3 + i * (sd - 7.6) / 23, floor=True)
    for x in (sx + 6, sx + sw - 6):
        for z in (sz - 3, sz + sd + 3):
            k.box(9, 1.2, 9, "alloy", x, GY + 4, z - 4.5, floor=True)
    # floor of the module, a finger's breadth under the board, and its rear plate
    f = m["frame"]
    out.append(geo.box("tray", (GX1 - GX0, 1, d - 2), ((GX0 + GX1) / 2, GY - 7, z0 + 4), f, 0, 1))
    out.append(geo.box("tray", (1, 26, 140), (GX0 + 1, GY + 4, z0 + 30), m["zinc"], 0, 1))
    for z, ln, c in ((z0 + 52, 40, "cream"), (z0 + 118, 14, "header")):  # behind DVI and stereo
        k.box(14, 11, ln, c, GX0 + 9, GY + 6.4, z - ln / 2, floor=True)
    for z in (z0 + 92, z0 + 146):
        k.at(GX0 + 2, GY + 8, z, ry=90)
        k.tube([(6, 0), (6, 8), (4, 8), (4, 16)], "alloy", n=16)
    k.at()
    return [*out, k.make("bits", m["print"])]


def graphics_cover(m, arts):
    """Sheet over the module: its top and the side that looks out of the open case."""
    f = m["frame"]
    k = ib.loose(arts)
    y0, z0, z1 = on(0, 391)[1], Z + 16, 187.0
    cx, w = (GX0 + GX1) / 2, GX1 - GX0
    out = [
        geo.box("cover", (w, 1, z1 - z0), (cx, GTOP, z0), f, 0, 1),
        geo.box("cover", (w, GTOP - y0, 1), (cx, (GTOP + y0) / 2, z1), f, 0, 1),
        geo.box("cover", (18, 10, 1.2), (GX0 + 9, GTOP + 4, z1 - 0.2), f, 0, 1),
    ]
    out.append(geo.box("cover", (w - 26, 1, z1 - z0 - 22), (cx + 4, GTOP + 1, z0 + 10), f, 0.4, 1))
    for x in (GX0 + 96, GX0 + 214):
        for i in range(2):
            out.append(geo.box("rib", (50, 3, 1.4), (x, y0 + 13 + i * 9, z1 + 0.4), f, 0.6, 2))
        for i in range(3):
            out.append(geo.box("rib", (72, 1.4, 3), (x + 4, GTOP + 1.8, z0 + 70 + i * 12), f, 0.6, 2))
    for i in range(6):
        k.box(5.4, 5.4, 0.05, "black", GX0 + 44 + i * 8.6, y0 + 6, z1 + 1)
    picture(k, "slots", (GX0 + 12, GTOP + 1.7, z1 - 18), (24, 0, 0), (0, 0, -32), 0.03)
    for x, y in ((GX0 + 10, y0 + 20), (GX0 + 7, y0 + 44), (GX1 - 10, y0 + 8), (GX1 - 10, y0 + 19), (GX1 - 10, y0 + 30)):
        ib.screw(k, x, y, z1 + 1, 2.8, 1)
    k.box(14, 6, 0.4, "alloy", GX1 - 24, y0 + 19, z1 + 1)
    return [*out, k.make("bits", m["print"])]
