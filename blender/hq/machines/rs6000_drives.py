"""IBM 7020-40P, inside: sheet metal, drive cages, drives, power supply, fan and cables. Unit frame of rs6000_front."""

import math

import bits
import geo
import ports
from inside import cable, smooth

from machines import rs6000_front as front
from machines import rs6000_layout as lay
from machines import rs6000_rear as rear

ZB = lay.ZB
block = front.block


def hole(x, y, r, z0, z1, n=20):
    return geo.cylinder("c", r, z0, z1, "z", None, (x, y), n)


def dome(m, x, y, z, r=7.0):
    c = ports.circle
    return geo.loft(
        "dome",
        [geo.xy([(x + p, y + q) for p, q in c(a, 24)], z + h) for a, h in ((r, 0), (r * 0.8, 1.1), (r * 0.45, 1.7))],
        m["galv"],
        False,
        True,
    )


def cage(m, shape, sides_to, cuts, domes, shelf):
    """Folded sheet, open at both ends; `shelf` closes it below."""
    x0, x1, y0, y1, z0, z1 = shape
    g = m["galv"]
    top = block(x0, x1, y0, y1, z1 - 1, z1, g, 0, 1, "top")
    geo.cut(top, cuts)
    out = [top]
    for x in (x0, x1 - 1):
        s = block(x, x + 1, y0, y1, sides_to, z1 - 0.9, g, 0, 1, "side")
        slots = [
            block(x - 1, x + 2, y1 - 20, y1 - 8, z1 - 22, z1 - 12),
            block(x - 1, x + 2, y0 + 30, y0 + 36, z1 - 14, z1 - 12.6),
            block(x - 1, x + 2, y0 + 60, y0 + 66, z1 - 14, z1 - 12.6),
        ]
        geo.cut(s, slots)
        out.append(s)
    out.append(block(x0, x1, y0, y1, shelf, shelf + 1, g, 0, 1, "shelf"))
    return [*out, *(dome(m, x, y, z1) for x, y in domes)]


def cage_large(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.CAGE5
    cuts = [
        hole(146, 88, 6, z1 - 3, z1 + 1),
        hole(79, 88, 6, z1 - 3, z1 + 1),
        block(152, 160, 68, 70, z1 - 3, z1 + 1),
        block(81, 89, 68, 70, z1 - 3, z1 + 1),
    ]
    out = cage(m, lay.CAGE5, 4.8, cuts, [(163, 202), (61, 202)], z0)
    g = m["galv"]
    # tab with the push knob that ties the two cages together
    out += [
        block(23.4, x0, 150, 176, 104.0, 105.0, g, 0, 1, "tab"),
        block(x0 - 1.2, x0, 150, 176, 60, 105, g, 0, 1, "tab"),
    ]
    # loudspeaker on its bracket at the right-hand side
    sx, sy, sz = lay.SPEAKER
    out += [
        block(x1, 200.0, 101, 147, 99.0, 100.2, g, 0, 1, "arm"),
        block(199.0, 200.2, 101, 147, 84, 100.2, g, 0, 1, "arm"),
    ]
    k = bits.Kit(uv, rects)
    k.at(29, 162, 105).tube(
        [(3.2, -8), (3.2, 0), (5.0, 0.1), (5.0, 3.2), (3.0, 3.6), (3.0, 8.0), (6.2, 8.4), (6.2, 10.6), (5.4, 11.4)],
        "white",
        "z",
        20,
    )
    k.at(200.0, sy, sz, 0, 78)
    n = 32
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    u0, v0, u1, v1 = rects["cone"][0]
    for r0, z_0, r1, z_1, col in (
        (1.0, 0, 1.0, 2.2, "zinc"),
        (0.62, -9, 1.0, 0, "tin"),
        (0.62, -17, 0.62, -9, "phenol"),
    ):
        a = k._add([(26 * r0 * c, 46 * r0 * s, z_0) for c, s in ring])
        b = k._add([(26 * r1 * c, 46 * r1 * s, z_1) for c, s in ring])
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)
    a = k._add([(26 * c, 46 * s, 2.2) for c, s in ring])
    k.poly(
        [a + i for i in range(n)],
        [((u0 + u1) / 2 + c * (u1 - u0) * 0.49, (v0 + v1) / 2 + s * (v1 - v0) * 0.49) for c, s in ring],
    )
    a = k._add([(16.1 * c, 28.5 * s, -17) for c, s in ring])
    k.poly([a + i for i in reversed(range(n))], "phenol")
    return [*out, k.make("bits_cage5", m["bits"])]


def cage_small(m):
    x0, x1, y0, y1, z0, z1 = lay.CAGE3
    cuts = [hole(-32, 147, 5, z1 - 3, z1 + 1), block(-36, -28, 68, 70, z1 - 3, z1 + 1)]
    out = cage(m, lay.CAGE3, z0, cuts, [(-63, 162)], z0)
    return [*out, block(x1 - 0.2, x1 + 3, 150, 176, 106.4, 107.4, m["galv"], 0, 1, "tab")]


def molex(k, x, y, z):
    """Drive power socket: four pins, mouth to the rear."""
    k.at(x, y, z)
    k.box(22, 9, 1.4, "socket", z=-5.6)
    k.box(22, 9, 1.4, "socket", z=4.2)
    for s in (-1, 1):
        k.box(1.4, 9, 9, "socket", x=s * 10.3, z=-4.5)
    for i in range(4):
        k.at(x + (i - 1.5) * 5.08, y - 4.6, z).tube([(1.0, 0), (1.0, 8.0), (0.6, 8.8)], "tin", "y", 6)


def pins(k, x, y, z, cols, col="socket"):
    """Boxed ribbon socket, mouth to the rear."""
    w = cols * 2.54 + 5
    k.at(x, y, z)
    k.box(w, 7, 1.0, col, z=-4.4)
    k.box(w, 7, 1.0, col, z=3.4)
    k.box(w, 1.2, 6.8, col, y=-2.9, z=-3.4)
    for s in (-1, 1):
        k.box(1.0, 7, 6.8, col, x=s * (w - 1) / 2, z=-3.4)
    for i in range(cols):
        for j in (-1, 1):
            k.box(0.6, 5.0, 0.6, "gold", x=(i - (cols - 1) / 2) * 2.54, y=0, z=j * 1.27 - 0.3)


def floppy(m, uv, rects, parts):
    x0, x1, y0, y1, z0, z1 = lay.FLOPPY
    k = bits.Kit(uv, rects)
    k.at((x0 + x1) / 2, (y0 + 178) / 2, z0).box(x1 - x0, 178 - y0, z1 - z0, "plate", floor=True)
    k.at((x0 + x1) / 2, (178 + y1) / 2, z0).box(x1 - x0, y1 - 178, 1.2, "plate", floor=True)
    k.at((x0 + x1) / 2, (176 + y1) / 2, z0 + 6).box(x1 - x0 - 5, y1 - 176 - 2, 1.4, "tan", floor=True)
    k.at(-8, 177, z0 + 7.4).box(44, 17, 1.0, "capgrey")
    k.at(-10, 181, z0 + 8.4).tube([(13, 0), (13, 6), (11, 7.4)], "tin", "z", 28)
    for x in (x0 + 0.6, x1 - 0.6):
        k.at(x, (178 + y1) / 2, z0 + 1).box(1.2, y1 - 178, 14, "plate")
    pins(k, lay.PLUGS["floppy"][0], y1 - 4, lay.PLUGS["floppy"][2], 17)
    x, _, z = lay.PLUGS["fpower"]
    k.at(x, y1 - 5, z - 5).box(13.4, 8, 8.4, "white", floor=True)
    return [*parts, k.make("bits_floppy", m["bits"])]


def hard_disk(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.HDD
    k = bits.Kit(uv, rects)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    k.at(xm, ym, z0 + 7).box(x1 - x0, y1 - y0, z1 - z0 - 7, "hdd", taper=1.0, floor=True)
    k.at(xm, 203, z1 - 0.9).box(x1 - x0 - 6, 21, 1.4, "dimmpcb")  # circuit board seen behind the diskette drive
    k.at(-22, 203, z1 + 0.5).box(14, 14, 2.2, "chip", taper=0.2)
    k.at(6, 207, z1 + 0.5).box(14, 5, 3.4, "white")
    for i in range(30):
        k.at(-62 + i * 2, 212, z1 + 0.5).box(1.0, 2.4, 0.5, "tin")
    k.at(xm, ym, z0 + 6.8, 0, 180).label("hddpcb", x1 - x0 - 1, y1 - y0 - 1)
    pins(k, lay.PLUGS["hdd"][0], y1 - 4, lay.PLUGS["hdd"][2], 25, "white")
    molex(k, lay.PLUGS["hpower"][0], y1 - 4.4, lay.PLUGS["hpower"][2])
    return [k.make("bits_hdd", m["bits"])]


def cd_drive(m, uv, rects, parts):
    x0, x1, y0, y1, z0, z1 = lay.CDROM
    k = bits.Kit(uv, rects)
    k.at((x0 + x1) / 2, (y0 + y1 - 8) / 2, z0).box(x1 - x0, y1 - 8 - y0, z1 - z0, "plate", taper=0.4, floor=True)
    k.at((x0 + x1) / 2, y1 - 8, z0 + 2).box(x1 - x0 - 6, 0.6, z1 - z0 - 5, "socket")
    pins(k, lay.PLUGS["cd"][0], y1 - 4, lay.PLUGS["cd"][2], 25)
    molex(k, lay.PLUGS["cpower"][0], y1 - 4.4, lay.PLUGS["cpower"][2])
    k.at(100, y1 - 4, lay.PLUGS["cd"][2] - 1)
    for i in range(5):
        k.box(2.0, 6.0, 5.0, "socket", x=(i - 2) * 3)
    return [*parts, k.make("bits_cd", m["bits"])]


def supply(m, uv, rects, closed):
    """Painted box with the closed model's rear panel on it; a real hollow and rotor behind the grille."""
    x0, x1, y0, z0, z1 = lay.PSU
    y1 = rear.YP - 1.0
    box = block(x0, x1, y0, y1, z0, z1, m["grey"], 0.8, 1, "psubox")
    x, z = rear.FAN
    ix, iz = rear.IEC
    geo.cut(box, [geo.cylinder("c", 41, y1 - 24, y1 + 2, "y", None, (x, z), 36)], m["void"])
    geo.cut(box, [block(ix - 16, ix + 16, y1 - 11.6, y1 + 2, iz - 13, iz + 12)], m["void"])
    vents = [block(x0 - 1, x0 + 3, 312 + 9 * i, 315 + 9 * i, 26, 74) for i in range(11)]
    vents += [block(74 + 7 * i, 77 + 7 * i, y0 - 1, y0 + 3, 62, 82) for i in range(14)]
    geo.cut(box, vents, m["void"])
    out = [o for o in closed if not o.name.startswith("fill_supply")]
    k = bits.Kit(uv, rects)
    k.at(137, 336, z1 + 0.05).label("rating", 60, 60)
    k.at(137, 393.5, z1 + 0.05).label("danger", 98, 43)
    for px in (72, 200):
        k.at(px, 303, z1).tube([(3.0, 0), (2.6, 1.2), (1.4, 1.6)], "solder", "z", 14)
    k.at(66, y0, 40, 0, 0, 90).tube([(9, 0), (9, 3), (7, 3.4)], "socket", "z", 20)  # grommet of the leads
    return [box, *out, k.make("bits_psu", m["bits"])]


def fan(m, uv, rects):
    x, y, z = lay.FAN
    f = block(x - 46, x + 46, y - 12.5, y + 12.5, z - 46, z + 46, m["void"], 3, 2, "fanframe")
    geo.cut(f, [geo.cylinder("c", 43, y - 14, y + 14, "y", None, (x, z), 40)])
    k = bits.Kit(uv, rects)
    k.at(x, y, z).tube([(19, -10), (19, 10), (18, 11)], "black", "y", 28)
    for s in (-1, 1):
        k.at(x, y + 11, z, 0, 45 * s).box(86, 2, 3, "black", z=-1.5, floor=True)
    for i in range(7):
        a = 2 * math.pi * i / 7
        k.at(x, y, z)
        p = [
            (r * math.cos(a + t), d, r * math.sin(a + t))
            for r, t, d in ((18.6, 0, -8), (41, -0.1, -8), (41, 0.55, 7), (18.6, 0.6, 7))
        ]
        n = k._add(p + [(q[0], q[1] + 1.2, q[2]) for q in p])
        for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            k.poly([n + j for j in q], "rubber")
    return [f, k.make("bits_fan", m["bits"])]


def guides(m, uv, rects):
    """Zinc-plated bracket with three white guides for the front ends of long cards."""
    x0, x1, y = lay.GUIDE
    p = block(x0 - 4, x1 + 6, y - 1.2, y, 52, 113, m["galv"], 0, 1, "guideplate")
    geo.cut(p, [block(x0 + 14, x1 - 2, y - 3, y + 1, z, z + 6) for z in (57, 76, 95)])
    lip = block(x0 - 4, x1 + 6, y - 6, y, 112.4, 113.4, m["galv"], 0, 1, "lip")
    k = bits.Kit(uv, rects)
    for z in lay.ISA_Z:
        for dz in (-3.0, 1.0):
            k.at((x0 + x1) / 2, y + 3.0, z - 0.8 + dz).box(x1 - x0, 6.0, 1.9, "latch", taper=0.4, floor=True)
        k.at((x0 + x1) / 2, y + 1.0, z - 2.2).box(x1 - x0 + 2, 2.0, 3.6, "latch", floor=True)
    return [p, lip, k.make("bits_guides", m["bits"])]


def support(m, uv, rects):
    """Beam over the riser with the rail of the slot covers."""
    g = m["galv"]
    x0, x1, y0, y1 = lay.SUPPORT
    z = 119.6
    top = block(x0, x1, y0, y1 + 6, z, z + 1.0, g, 0, 1, "beam")
    geo.cut(
        top,
        [
            hole(-101, 87, 4.3, z - 2, z + 3),
            hole(-109, 370, 4.3, z - 2, z + 3),
            block(-112.5, -105.5, 397.5, 400.5, z - 2, z + 3),
        ],
    )
    out = [
        top,
        block(x0, x0 + 1, 68, 408, z - 6, z + 0.2, g, 0, 1, "lip"),
        block(x1 - 1, x1, 68, 414, z - 5, z + 0.2, g, 0, 1, "lip"),
    ]
    rib = [(-103, z + 0.9), (-99, z + 0.9), (-99.8, z + 1.3), (-102.2, z + 1.3)]  # low: the cover slides over it
    out.append(geo.prism("rib", rib, "y", 97, 355, g))
    a, b, c, d = lay.SLOTRAIL
    out.append(block(a, b, c, d, z - 1.0, z, g, 0, 1, "slotrail"))
    k = bits.Kit(uv, rects)
    for x in (-18, -81, -150):
        contact(k, x, 428.5, z)
    for x in (-107, -119):
        k.at(x, 425, z + (0.8 if x > x0 else 0)).tube([(2.6, 0), (2.2, 0.3), (1.2, 0.5)], "solder", "z", 12)
    for y in (262, 398):  # tabs that hold the riser
        out.append(block(-87.1, -86.1, y - 7, y + 7, 100, z - 4, g, 0, 1, "tab"))
        k.at(-86.1, y, 106, 0, 90).tube([(2.6, 0), (2.6, 1.2), (1.6, 1.8)], "solder", "z", 12)
    return [*out, k.make("bits_support", m["bits"])]


def contact(k, x, y, z):
    """Spring contact that earths the cover: chrome hexagon with bent petals on a brown pad."""
    k.at(x, y, z).box(13, 13, 0.12, "contactpad")
    k.tube([(6.0, 0.1), (5.6, 0.5), (3.4, 1.0), (1.4, 1.2)], "tin", "z", 6)
    for i in range(6):
        k.at(x, y, z + 0.6, i * 60 + 20).box(4.6, 0.5, 0.45, "zincdark", x=3.0)


def base_extra(m, uv, rects):
    """Contacts on the front rail, the two spring fingers over the supply, posts under the board, lamp lead tie."""
    k = bits.Kit(uv, rects)
    for x in (191, 119, 49, -39, -153, -186):
        contact(k, x, 58.5, 119.6)
    for x in (177, 107):
        for a, b, z0, z1 in (
            (436.6, 430, 119.3, 118.8),
            (430, 422, 118.8, 104),
            (422, 414, 104, 96.2),
            (414, 409, 96.2, 98.4),
        ):
            n = k.at()._add([(x - 4, a, z0), (x + 4, a, z0), (x + 4, b, z1), (x - 4, b, z1)])
            k.poly([n, n + 1, n + 2, n + 3], "tin")
            k.poly([n + 3, n + 2, n + 1, n], "tin")
    for x, y in lay.PADS:
        k.at(x, y, 4.6).tube([(3.2, 0), (3.2, lay.ZB - 1.6 - 4.6)], "zinc", "z", 10)
    k.at(-201, 72, 4.6).box(22, 20, 0.8, "natural")
    k.box(4, 5, 5, "natural", x=-9.4, y=3, z=0.8)
    return k


def flat(k, pic, stations, thick=0.9):
    """Ribbon cable: stations are (middle, half width vector); both run smoothly."""
    mid, half = smooth([p for p, _ in stations], 8), smooth([h for _, h in stations], 8)
    u0, v0, u1, v1 = k.rects[pic][0]
    vm = (v0 + v1) / 2
    rows = []
    for i, (p, h) in enumerate(zip(mid, half, strict=True)):
        d = mid[min(i + 1, len(mid) - 1)] - mid[max(i - 1, 0)]
        n = d.cross(h).normalized() * thick / 2
        rows.append(k._add([p - h + n, p + h + n, p + h - n, p - h - n]))
    e0, e1 = [(u0 + 0.0002, vm)] * 4, [(u1 - 0.0002, vm)] * 4
    for a, b in zip(rows, rows[1:], strict=False):
        k.poly([a, a + 1, b + 1, b], [(u0, vm), (u1, vm), (u1, vm), (u0, vm)])
        k.poly([a + 3, b + 3, b + 2, a + 2], [(u0, vm), (u0, vm), (u1, vm), (u1, vm)])
        k.poly([a, b, b + 3, a + 3], e0)
        k.poly([a + 1, a + 2, b + 2, b + 1], e1)


def ribbon_plug(k, at, n, rz=0.0, rx=0.0):
    """Clamp-on plug of a ribbon; local x is the row, z the way out."""
    k.at(*at, rz, 0, rx)
    k.box(n * 2.54 + 3.4, 6.0, 7.0, "socket", floor=True)
    k.box(n * 2.54 + 1.0, 5.6, 2.6, "socket", z=7.6, floor=True)


def cable_scsi(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at()
    (hx, hy, hz), (cx, cy, cz) = lay.PLUGS["hdd"], lay.PLUGS["cd"]
    x, y = lay.P_SCSI[:2]
    flat(k, "ribbon50", [((x, y, ZB + 11), (0, 31.6, 0)), ((x + 1, y - 1, ZB + 17), (0, 31.6, 0)), ((x + 1, y - 14, 38), (12, 28, 0)), ((-20, 243, 46), (27, 16, 0)),
                         ((hx, 236, 58), (31.6, 2, 0)), ((hx, hy + 8.6, hz), (31.6, 0, 0))])  # fmt: skip
    flat(k, "ribbon50", [((hx, hy + 8.8, hz), (31.6, 0, 0)), ((hx + 4, 242, hz + 6), (31, 5, 0)), ((14, 254, 66), (22, 22, 3)), ((52, 251, 60), (6, 30, 6)), ((94, 249, 64), (10, 29, 8)),
                         ((130, 246, 82), (24, 19, 5)), ((cx, 244, 96), (31.6, 2, 0)), ((cx, cy + 8.6, cz), (31.6, 0, 0))])  # fmt: skip
    ribbon_plug(k, (x, y, ZB + 2.4), 25, 90)
    ribbon_plug(k, (hx, hy, hz), 25, 0, -90)
    ribbon_plug(k, (cx, cy, cz), 25, 0, -90)
    return [k.make("bits_scsi", m["bits"])]


def cable_floppy(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at()
    x, y = lay.P_FLOPPY[:2]
    fx, fy, fz = lay.PLUGS["floppy"]
    flat(k, "ribbon34", [((x, y, ZB + 11), (0, 21.4, 0)), ((x - 2, y - 1, ZB + 20), (0, 21.4, 0)), ((x - 6, y - 4, 52), (8, 19.6, 0)), ((fx + 2, 242, 68), (19, 9, 0)), ((fx, 221, 83), (21.4, 1, 0)), ((fx, 210, 92), (21.4, 0, 0)),
                         ((fx, fy + 8.6, fz), (21.4, 0, 0))])  # fmt: skip
    ribbon_plug(k, (x, y, ZB + 2.4), 17, 90)
    ribbon_plug(k, (fx, fy, fz), 17, 0, -90)
    return [k.make("bits_fdcable", m["bits"])]


def cable_parallel(m, uv, rects):
    """From the printer port on the rear panel to the board; the clamp-on back of the port moves with it."""
    k = bits.Kit(uv, rects)
    k.at()
    px, pz = rear.DB25
    x, y = lay.P_PAR[:2]
    flat(k, "ribbon26", [((px, 419.4, pz), (0, 0, 16.3)), ((px - 6, 411, pz), (0, 2, 16.2)), ((18, 402, 47), (0, 9, 13.6)), ((-12, 397, 37), (0, 15.6, 5)), ((-44, y, 33), (0, 16.3, 0)),
                         ((x + 1, y, 29), (0, 16.3, 0)), ((x, y, ZB + 11), (0, 16.3, 0))])  # fmt: skip
    ribbon_plug(k, (x, y, ZB + 2.4), 13, 90)
    k.at(px, 421.0, pz).box(9, 7, 40, "socket", z=-20, floor=True)
    return [k.make("bits_parcable", m["bits"])]


def plugs_board(m, uv, rects):
    """The two six-way plugs of the supply side by side."""
    x, y, w, ln, _ = lay.P_POWER
    k = bits.Kit(uv, rects)
    for s in (-1, 1):
        k.at(x - 0.6, y + s * ln / 4, ZB + 7.4, -90)
        k.box(ln / 2 - 0.6, 5.4, 12.6, "white", floor=True)
    return [k.make("bits_atplugs", m["bits"])]


def plugs_drives(m, uv, rects):
    k = bits.Kit(uv, rects)
    for n in ("hpower", "cpower"):
        x, y, z = lay.PLUGS[n]
        k.at(x, y, z, 0, 0, -90)
        k.box(19.0, 6.8, 9.0, "natural", floor=True)
        k.box(21.6, 8.0, 7.0, "natural", z=9.0, floor=True, taper=0.4)
    x, y, z = lay.PLUGS["fpower"]
    k.at(x, y, z - 0.6, 0, 0, -90).box(11.4, 5.0, 8.0, "white", floor=True)
    return [k.make("bits_drplugs", m["bits"])]


def plug_fan(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(*lay.P_FAN, ZB + 2.6).box(3.4, 8.0, 11.0, "socket", floor=True)
    return [k.make("bits_fanplug", m["bits"])]


def plug_lamps(m, uv, rects):
    k = bits.Kit(uv, rects)
    x, y = lay.P_LED
    k.at(x, y - 7.6, ZB + 3.4, -90).box(12.6, 6.2, 5.4, "natural", floor=True, taper=0.2)
    return [k.make("bits_smplugs", m["bits"])]


def lamp_lead(k):
    """Yellow lead of the two lamps from the lamp holder down to the tie on the floor."""
    pts = [
        (-127, 51.6, 104.6),
        (-140, 57, 113),
        (-172, 60, 113),
        (-210, 64, 104),
        (-216, 70, 50),
        (-215, 74, 16),
        (-212, 82, 11),
    ]
    for i in range(4):
        cable(k.at(i * 1.1, 0, 0), pts, 0.75, "wyellow", 6, 5)
