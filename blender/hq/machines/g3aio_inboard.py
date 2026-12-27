"""Logic board of the Power Macintosh G3 All-in-One with what stands on it: processor module, heat sink, memory, regulator, and the audio and
video card. Places: g3aio_layout.py. Machine's own frame; the board lies flat with its connectors to the rear."""

import geo
from machines import g3aio_layout as lay
from machines.ibm5160_boards import Kit

FLAT = ((-1, 0, 0), (0, -1, 0), (0, 0, 1))  # own x runs from the SCSI side to the slots, own y forward
CARD_X = lay.X - lay.area(*lay.PERCH)[0]  # plane of the card's back
CARD_Z = lay.Z + 9.0


def kit(arts, origin=(0, 0, 0), axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    return Kit(arts["in"], origin, axes)


def on_board(arts):
    return kit(arts, (lay.X, lay.Y, lay.Z), FLAT)


def sheet(k, w, h, name, edge, t=1.6):
    """Printed board: face at z = 0, back at -t."""
    n = k._add([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0), (0, 0, -t), (w, 0, -t), (w, h, -t), (0, h, -t)])
    u0, v0, u1, v1 = k.rects[name][0]
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    u0, v0, u1, v1 = k.rects[name + "_b"][0]
    k.poly([n + 7, n + 6, n + 5, n + 4], [(u1, v1), (u0, v1), (u0, v0), (u1, v0)])
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        k.poly([n + 4 + a, n + 4 + b, n + b, n + a], edge)


def chip(k, c, x, y, w, d):
    h = c[2]
    k.at(x, y).box(w, d, h - 0.35, "body", z=0.35, top="ic:" + c[0], taper=0.2)
    for n, ln, half, turn in ((c[3], d, w / 2, False), (c[4], w, d / 2, True)):
        if not n:
            continue
        p = min(1.27, (ln - 1.4) / max(n - 1, 1)) * n / 2
        u0, v0, u1, v1 = k.rects[f"pins{n}"][0]
        vm = (v0 + v1) / 2
        for s in (-1, 1):
            rows = ((half - 0.15, h * 0.5), (half + 0.6, h * 0.5), (half + 1.0, 0.12), (half + 1.9, 0.05))
            for (r0, z0), (r1, z1) in zip(rows, rows[1:], strict=False):
                a, b = -p * s, p * s
                q = (
                    [(s * r0, a, z0), (s * r1, a, z1), (s * r1, b, z1), (s * r0, b, z0)]
                    if not turn
                    else [(-a, s * r0, z0), (-a, s * r1, z1), (-b, s * r1, z1), (-b, s * r0, z0)]
                )
                m = k._add(q)
                k.poly([m, m + 1, m + 2, m + 3], [(u0, vm), (u0, vm), (u1, vm), (u1, vm)])


def slot(k, box, name, h, col, step=0.0):
    """Long socket along v with its contacts drawn on top."""
    x, y, w, d = lay.area(*box)
    k.at(x, y).box(w, d, h, col, z=0.1)
    k.at(x, y, 0, 90).label(name, d - step, w - 0.4, z=h + 0.14)


def logic_board(m, arts):
    k = on_board(arts)
    k.at()
    sheet(k, lay.W, lay.H, "board", "edge")
    for c in lay.CHIPS:
        chip(k, c, *lay.area(*c[1]))
    for b in lay.DIMMS:
        slot(k, b, "s_dimm", 9.0, "simmdark")
        x, y, w, d = lay.area(*b)
        for s in (-1, 1):  # white ejectors
            k.at(x, y + s * (d / 2 + 2.6)).box(w + 0.6, 7.0, 17, "wwhite", z=0.2, taper=0.8)
            k.box(2.0, 1.2, 9, "simmdark", 0, -s * 3.4, 8)
    slot(k, lay.ROM, "s_dimm", 9.0, "simmdark")
    slot(k, lay.PERCH, "s_perch", 11.0, "brownslot")
    for b in lay.PCI:
        slot(k, b, "s_pci", 11.0, "ivory")
    x, y, w, d = lay.area(*lay.SODIMM)  # socket of the video memory module: white frame, open towards the slots
    for dx, dy, a, b in ((-w / 2 + 3.4, 0, 6.8, d), (0, d / 2 - 1.6, w, 3.2), (0, -d / 2 + 1.6, w, 3.2)):
        k.at(x + dx, y + dy).box(a, b, 5.2, "wwhite", z=0.1, taper=0.3)
    x, y, w, d = lay.area(*lay.POWER)
    k.at(x, y).box(w, d, 12.6, "molex", z=0.2)
    k.label("s_power", w - 1, d - 1, z=12.86)
    k.box(3, 6, 10, "molex", -w / 2 - 1.2, 0, 1)
    for col, box, h, rows, n in lay.HEADERS:
        x, y, w, d = lay.area(*box)
        k.at(x, y).box(w, d, 1.6, col, z=0.2)
        for s in (-1, 1):
            k.box(1.0, d, h - 1.6, col, s * (w / 2 - 0.5), 0, 1.8)
            k.box(w - 2.0, 1.0, h - 1.6, col, 0, s * (d / 2 - 0.5), 1.8)
        long = max(w, d)
        pitch = min(2.54, (long - 4) / n)
        for i in range(n):
            for r in range(rows):
                a, q = (i - (n - 1) / 2) * pitch, (r - (rows - 1) / 2) * 2.54
                k.box(0.7, 0.7, h - 3.2, "gold", *((a, q) if w > d else (q, a)), 1.8)
    for px, py in lay.CANS:
        k.at(*lay.mm(px, py)).box(6.6, 6.6, 0.8, "simmdark", z=0.1)
        k.tube([(2.9, 0.9), (3.1, 1.4), (3.1, 5.6), (2.8, 6.2, "captop")], "alu", "z", 12)
    for i, b in enumerate(lay.COILS):
        x, y, w, d = lay.area(*b)
        k.at(x, y)
        r = min(w, d) / 2
        k.m = k.m @ __import__("mathutils").Matrix.Translation((0, 0, r + 0.4))
        if i < 2:
            k.tube(
                [(r * 0.8, -w / 2), (r, -w / 2 + 1), (r, w / 2 - 1), (r * 0.8, w / 2)],
                "coil" if i else "resist",
                "x",
                12,
            )
        else:
            k.tube([(r, -r * 0.8), (r, r * 0.8)], "coil", "x", 14)
    x, y, w, d = lay.area(*lay.BATTERY)  # open black holder with the grey lithium cell in it
    k.at(x, y).box(w, d, 4, "simmdark", z=0.2)
    for s in (-1, 1):
        k.box(w, 3, 13, "simmdark", 0, s * (d / 2 - 1.5), 0.2)
        k.box(1.4, d, 9, "simmdark", s * (w / 2 - 0.7), 0, 0.2)
    k.at(x, y, 8.6).tube([(5.6, -12.6), (6.8, -12), (6.8, 12), (5.6, 12.6)], "capgrey", "y", 14)
    x, y, w, d = lay.area(*lay.VRM)  # yellow regulator card, standing
    k.at(x, y).box(w, d, 6, "simmdark", z=0.1)
    k.box(1.6, d - 4, 33, "vrm", 0, 0, 5)
    k.at(x - 4.0, y + 6, 24, 0, 90).tube([(7, -3), (7, 3)], "coil", "z", 14)
    for q in (-20, -10, 16, 23):
        k.at(x - 2, y + q, 18).box(4, 7, 10, "body", taper=0.2)
    for kind, b, h in lay.REAR:
        x, y, w, d = lay.area(*b)
        k.at(x, y).box(w, d, h, kind, z=0.2)
        if kind == "tin":
            k.box(w * 0.5, d * 0.5, 0.1, "wwhite", 0, 0, h + 0.2)
    for p in lay.SCREWS:
        k.at(*lay.mm(*p)).screw(3.6, 0.1, 2.0)
    return [k.make("bits_board", m["inside"])]


def processor(m, arts):
    """Processor module: small green board with the PowerPC 750 under the sink and two cache chips beside it."""
    k = on_board(arts)
    x, y, w, d = lay.area(*lay.MODULE)
    k.at(x, y).box(w - 6, d - 4, 3.0, "wwhite", z=0.2)
    k.box(w, d, 1.6, "module", z=3.4, floor=True)
    for q in (-16, 14):
        k.at(x - w / 2 + 6.4, y + q, 5.0).box(11, 20, 1.6, "body", taper=0.2)
    k.label("l_cpu", 19, 6.4, 0, 0, 1.72)
    k.at(x + 5, y, 5.0).box(25, 25, 1.4, "ceramic")
    k.box(8.4, 8.0, 0.9, "die", 0, 0, 1.4)
    return [k.make("bits_cpu", m["inside"])]


def heat_sink(m, arts):
    """Square aluminium sink with 12 x 12 pins and its copper-coloured spring clip."""
    k = on_board(arts)
    x, y, w, d = lay.area(*lay.SINK)
    z = 7.4
    k.at(x, y, z).box(w, d, 3.0, "alu", floor=True)
    for i in range(12):
        for j in range(12):
            if i in (5, 6) and 2 < j < 9:
                continue
            k.box(2.8, 1.5, 24, "alu", (i - 5.5) * w / 12.2, (j - 5.5) * d / 12.2, 3.0, taper=0.15)
    k.box(9.0, 34, 0.8, "copper", 0, 0, 4.4)
    k.box(9.0, 0.8, 22, "copper", 0, 17, 4.4)
    k.box(9.0, 9.0, 0.8, "copper", 0, 21, 25.6)
    (gx, gy), (sx, sy) = lay.mm(204, 226), lay.mm(*lay.SCREWS[0])  # ground wire to the screw in the corner
    k.at().lead(
        [(gx, gy, 9.6), (gx - 4, gy + 1, 13), (gx - 16, gy - 2, 9), (sx + 5, sy - 2, 4), (sx + 1, sy, 2.6)],
        1.3,
        "wgrey",
        6,
        4,
    )
    return [k.make("bits_sink", m["inside"])]


def memory(m, arts):
    """Two memory modules and the ROM module, upright in their sockets."""
    k = on_board(arts)
    for b, name in ((lay.DIMMS[1], "l_ram"), (lay.DIMMS[2], "l_ram"), (lay.ROM, "l_rom")):
        x, y, _w, _d = lay.area(*b)
        for s in (-1, 1):
            k.at(x + s * 0.65, y, 6.0 + 12.7, 90 * s, 0, 90).label(name, 133.4, 25.4)
        k.at(x, y, 6.0).box(1.28, 133.4, 25.4, "module", floor=True)
        for s in (-1, 1):
            for i in range(8 if name == "l_ram" else 4):
                q = (-66.7 + 13.2 + i * 15.4) if name == "l_ram" else (-66.7 + 25.2 + i * 28)
                k.at(x + s * 0.7, y - s * q, 6.0 + 13.0, 0, 90 * s).box(15, 10.4, 1.1, "body")
    return [k.make("bits_memory", m["inside"])]


def av_card(m, arts):
    """Upright card: parts to the processor's side, solder side to the slots, white sockets along the upper edge."""
    y1, ln, h = lay.Y - 3.0, 145.0, 96.0
    k = kit(
        arts, (CARD_X, y1 - ln, CARD_Z), ((0, 0, 1), (1, 0, 0), (0, 1, 0))
    )  # own x to the rear, own y up, own z to the processor
    k.at()
    sheet(k, ln, h, "card", "edge")
    for x, w in ((26, 44), (88, 66)):
        k.at(ln - x, h - 5.4).box(w, 8.6, 9.0, "ivory", z=0.1)
        for i in range(int(w / 2.6) - 1):
            for j in (-1.4, 1.4):
                k.box(1.0, 1.0, 0.1, "pin", (i - (w / 2.6 - 2) / 2) * 2.54, j, 9.12)
    for x, y, w, d, t in (
        (104, 62, 27, 27, "body"),
        (58, 64, 14, 14, "body"),
        (34, 72, 12, 12, "body"),
        (70, 38, 18, 8, "body"),
        (118, 32, 20, 9, "body"),
        (90, 34, 12, 9, "body"),
    ):
        k.at(ln - x, y).box(w, d, 2.2, t, z=0.3, taper=0.2)
        for s in (-1, 1):
            k.box(w - 1, 1.6, 0.4, "pin", 0, s * (d / 2 + 0.8), 0.1)
    for x, y in ((40, 40), (46, 40), (52, 42), (30, 56), (78, 62), (82, 74), (124, 66), (130, 80), (24, 34), (60, 30)):
        k.at(ln - x, y).box(3.4, 6, 2.6, "tant", z=0.1)
    for x, y in ((20, 24), (110, 20)):
        k.at(ln - x, y).box(3.2, 3.2, 2.0, "wred", z=0.1)
    # bodies of the sockets behind the plate
    for v, w, d, t in (
        (88 - 1.6, 34, 10, "simmdark"),
        (73.6, 34, 10, "simmdark"),
        (59, 34, 10, "simmdark"),
        (43, 32, 13, "simmdark"),
        (4, 26, 9, "simmdark"),
    ):
        k.at(ln - 7, v).box(13, d + 2, w - 4, t, z=0.2)
    k.at(ln / 2 - 6, -3).box(124, 6, 1.4, "gold", z=-1.5)
    return [k.make("bits_card", m["inside"])]


__all__ = ["av_card", "geo", "heat_sink", "kit", "logic_board", "memory", "processor"]
