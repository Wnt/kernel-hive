"""The units that sit over the main board or hang in the lids of the open Atari TT030: power supply, VME housing with the
loudspeaker, VME backplane, both disk drives, the shield behind the sockets, and the posts of the case. Places: tt030_layout.py.
ESTIMATE: all heights, sheet thickness 0.8-1 mm, what the housings hide, the feet of the power supply, the underside of the tray."""

import math

import bits
import geo
import pipeline as pl
from machines import tt030_case as case
from machines import tt030_inart as pictures
from machines import tt030_layout as lay
from machines.atarist_board import geo_curve
from machines.atarist_units import slab

try:
    from mathutils import Vector
except ImportError:
    Vector = None

Y, ZT = lay.Y, lay.ZT


def drill(x, y, r, z0, z1, n=8, axis="z"):
    return geo.cylinder("k", r, z0, z1, axis, None, (x, y), n)


def tin(m, *q, name="tin", mat="zinc"):
    return slab(*q, m[mat], name)


# --- power supply ---------------------------------------------------------------------------------


def psu(m, uv, rects, sockets):
    """Phihong PSM-5341: a steel box with its fan at the rear, open at the top corner over the fan; label on the lid."""
    x0, x1, y0, y1, z0, z1 = lay.PSU
    fx, fz, size = lay.FAN
    h = size / 2
    box = tin(m, x0, x1, y0, y1, z0, z1)
    geo.cut(box, [slab(fx - h - 1, fx + h + 1, y1 - 27, y1 + 5, 0, z1 + 5)], m["zinc"])
    geo.cut(box, [slab(-117, -78, y1 - 14, y1 + 5, 29, 71)], m["void"])
    rows = [
        drill(fx + 18 + 6.4 * i + 3.2 * (j % 2), z1 - 16 - 5.6 * j, 1.9, y0 - 3, y0 + 2.4, 8, "y")
        for j in range(5)
        for i in range(6)
    ]
    geo.cut(box, rows, m["void"])
    geo.cut(
        box,
        [slab(x1 - 1.2, x1 + 4, y0 + 8 + 6.0 * i, y0 + 11 + 6.0 * i, z0 + 6, z0 + 20) for i in range(14)],
        m["void"],
    )
    lid = [
        tin(m, x0 - 0.5, x1 + 0.5, y0 - 0.5, y0 + 0.2, z1 - 14, z1 + 0.4),
        tin(m, x1 - 0.2, x1 + 0.5, y0 - 0.5, y1 - 2, z1 - 14, z1 + 0.4),
    ]
    feet = [tin(m, x1 - 1, x1 + 1.6, y0 + 20, y0 + 32, z0 - 0.8, z0 + 0.2)]
    ring = geo.loft("fan", [geo.xz(geo.rrect(2 * h, 2 * h, 4, 3, fx, fz), y) for y in (y1 - 26, y1 - 1.0)], m["black"])
    geo.cut(ring, [geo.cylinder("k", h - 2.2, y1 - 40, y1 + 5, "y", None, (fx, fz), 28)])
    k = bits.Kit(uv, rects)
    k.at(fx, y1 - 13, fz).tube([(12.6, -8), (13.4, -7), (13.4, 7), (12.6, 8)], "black", "y", 18)
    for i in range(7):  # blades
        a, b = math.tau * i / 7, math.tau * i / 7 + 0.75
        q = [
            Vector((r * math.cos(t), s, r * math.sin(t)))
            for t, r, s in ((a, 13, -6), (a - 0.1, h - 3, -7), (b - 0.1, h - 3, 6), (b, 13, 5))
        ]
        n = k._add(q)
        k.poly([n, n + 1, n + 2, n + 3], "socket")
        k.poly([n + 3, n + 2, n + 1, n], "socket")
    for s in (-1, 1):
        k.at(fx + s * 26, y1 - 24, fz + 27).tube([(1.2, 0), (1.2, 22)], "pin", "y", 6)
        k.at(fx + s * 24, y1 - 13, fz).box(2.4, 1.4, 1.4, "black")
        for u in (-1, 1):
            k.at(fx, y1 - 20, fz).wire([(s * 9, 0, u * 9), (s * 24, 0, u * 24)], 1.4, "black", 4)
    k.at((x0 + x1) / 2 - 22, y0 + 37, z1 + 0.06, 90).label("psu", 60, 44)
    k.at(-98, y1 - 6, 30).box(30, 12, 21, "black", taper=0.3)
    # bundle of leads out of the right side: the main board's plug and what goes on to the drives
    px, pd, n = lay.POWER
    cols = (
        "wirered",
        "wirered",
        "wireblack",
        "wireblack",
        "wireyellow",
        "wireblue",
        "wireorange",
        "wirewhite",
        "wirered",
        "wireblack",
        "wireblack",
        "wirered",
    )
    for i in range(n):
        y = Y(pd) + (i - (n - 1) / 2) * 3.96
        c = [
            Vector((x1 - 1, 205 + (i % 4) * 2, 52 + (i // 4) * 2.2)),
            Vector((x1 + 5, 205 + (i % 4) * 2, 53 + (i // 4) * 2)),
            Vector((px + 3.5, (y + 206) / 2, 46 + i % 3)),
            Vector((px + 1, y, 34)),
            Vector((px + 1, y, 23)),
        ]
        k.at().wire(geo_curve(c, 3), 0.85, cols[i], 5)
    k.at(px + 1, Y(pd), 14.6).box(6.4, n * 3.96 + 1, 9.4, "header", taper=0.3, floor=True)
    return [box, *lid, *feet, ring, k.make("bits_psu", m["bits"], 60), *sockets]


# --- VME housing ----------------------------------------------------------------------------------


def vme_cage(m, uv, rects, plate):
    """Sheet housing for one VME card, open underneath; Atari's double serial plate closes its slot. The loudspeaker stands on it."""
    x0, x1, y0, y1, z0, z1 = lay.CAGE
    t = 0.9
    out = [
        tin(m, x0, x1, y0, y1, z1 - t, z1),
        tin(m, x0, x0 + t, y0 + 30, y1, z0, z1),
        tin(m, x1 - t, x1, y0 + 30, y1, z0, z1),
        tin(m, x0 - 8, x1 + 6, y0 - t, y0, z1 - 21, z1),
        tin(m, x0 - 8, x1 + 6, y0 - t, y0 + 9, z1 - 0.3, z1 + 0.6),
    ]
    geo.cut(out[0], [slab(a, a + 13, y0 + 12, y0 + 14.5, 40, 60) for a in (x0 + 12, x1 - 26)])
    for i in (0, 2):  # room for a post of the top cover
        geo.cut(out[i], [slab(70.5, x1 + 2, 205, 217, 20, 60)])
    for s, x in ((1, x0), (-1, x1)):  # card guides
        out += [tin(m, min(x, x + s * 5), max(x, x + s * 5), y0 + 34, y1, z, z + 0.8) for z in (34.4, 37.6)]
        out.append(tin(m, min(x, x + s * 9), max(x, x + s * 9), y1 - 1, y1, z0 + 4, z1))
    a, b, c, d, e, f = lay.SPEAKER
    lid = tin(m, a, b, c, d, e + 0.1, f, name="speakerbox")
    geo.cut(lid, [slab(a + t, b - t, c + t, d - t, e - 1, f - t)])
    cx, cy = (a + b) / 2, (c + d) / 2
    holes = [(0, 0), *lay.ring(7.4, 6), *lay.ring(14.6, 12), *lay.ring(21.6, 14)]
    geo.cut(lid, [drill(cx + u, cy + v, 1.9, f - 5, f + 5) for u, v in holes])
    out.append(lid)
    out += [
        tin(m, a - 9, a + 0.2, c + 6, c + 18, e + 0.1, e + 1.0),
        tin(m, b - 0.2, b + 9, c + 34, c + 46, e + 0.1, e + 1.0),
    ]
    k = bits.Kit(uv, rects)
    k.at(cx, cy, e + 0.4).tube(
        [(24, 4), (25.6, 10), (25.6, 12), (22.5, 12), (9, 8), (8, 9.4), (0.5, 10.4)], "black", "z", 24
    )
    k.at(cx, cy, e + 0.2).tube([(14, 0), (14, 6)], "tin", "z", 18)
    for x, y in ((a - 5, c + 12), (b + 5, c + 40)):
        k.at(x, y, e + 1.0).screw(2.2)
    for x in (-5.4, 31.6):  # back of the serial plate: bodies of the two connectors and their flat leads
        k.at(x, 275.4, 34.4).box(20, 8.6, 12.4, "din", taper=0.3, floor=True)
        for i in range(9):
            q = x + (i - 4) * 1.27
            k.at().wire(
                geo_curve(
                    [Vector((q, 271, 40)), Vector((q, 262, 39)), Vector((q, 254, 33)), Vector((q, 252, 27.5))], 2
                ),
                0.6,
                "ribbon" if i else "wirered",
                4,
            )
        k.at(x, 252, 23.4).box(13, 5, 5, "black", taper=0.3, floor=True)
    out.append(k.make("bits_vme", m["bits"], 60))
    return out + plate


def ribbon(k, way, x0, x1, thick=0.9):
    """Flat ribbon along a way of (y, z), seen from both sides; its wires run along the way."""
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    p = geo_curve([Vector((0, y, z)) for y, z in way], 4)
    k.at()
    for s in (0, 1):
        for a, b in zip(p, p[1:], strict=False):
            n = (b - a).cross(Vector((1, 0, 0))).normalized() * thick / 2 * (1 if s else -1)
            q = [a + n, a + n, b + n, b + n]
            i = k._add([(x, v.y, v.z) for x, v in zip((x0, x1, x1, x0), q, strict=True)])
            t = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            k.poly([i, i + 1, i + 2, i + 3] if s else [i + 3, i + 2, i + 1, i], t if s else t[::-1])


def backplane(m, uv, rects):
    """Upright board with the 96-way VME socket; two 64-wire ribbons bring the bus from the board's front edge."""
    x0, x1, y, z0, z1 = lay.BACKPLANE
    out = [slab(x0, x1, y, y + 1.6, z0 + 14.5, z1, m["darkgreen"], "bits_backplane")]
    k = bits.Kit(uv, rects)
    cx = 16.5
    k.at(cx, y + 1.6, z1 - 14, 0, 0, -90).box(94, 10.4, 4, "din96")
    k.box(85, 9, 9.4, "din96", taper=0.2)
    for i in range(32):
        for j in range(3):
            q = k._add(
                [
                    ((i - 15.5) * 2.54 + a, (j - 1) * 2.54 + b, 9.44)
                    for a, b in ((-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6))
                ]
            )
            k.poly([q, q + 1, q + 2, q + 3], "hole")
    for x, d, ln in lay.FRONT_PLUGS:
        yy = Y(d)
        k.at(x, yy, ZT + 0.1).box(ln, 6.4, 8.6, "black", taper=0.3, floor=True)
        k.box(ln - 4, 7.4, 2.0, "socket", z=6.0)
        w = ln / 2 - 2.5
        ribbon(
            k,
            [
                (yy + 1, 19.6),
                (yy - 1, 23.6),
                (yy + 4, 25.0),
                (yy + 12, 23.2),
                (yy + 30, 20.6),
                (yy + 52, 20.8),
                (yy + 64, 23.6),
                (y - 9.0, 31.0),
                (y - 6.4, 37.0),
            ],
            x - w,
            x + w,
        )
        k.at(x, y - 0.1, z1 - 15, 0, 0, 90).box(ln, 7.0, 9.4, "black", taper=0.2)
    out.append(k.make("bits_backparts", m["bits"], 60))
    return out


# --- disk drives ----------------------------------------------------------------------------------


def floppy_posts(m):
    a, b, c, d, z = lay.FDD_PLATE
    return [
        geo.cylinder("post", 2.3, z + 0.95, 87.0, "z", m["coat"], (x, y), 12)
        for x in (a + 5, b - 2.5)
        for y in (c + 12, d - 16)
    ]


def floppy(m, uv, rects, front):
    """Drive on its mounting plate, hanging in the wide lid with its closed front, flap and button."""
    x0, x1, y0, y1, z0, z1 = lay.FDD
    body = tin(m, x0, x1, y0, y1, z0, z1, name="fdd", mat="drive")
    geo.cut(body, [slab(-40, 53.6, y0 - 5, 100, 70.2, 77.8)], m["void"])
    geo.cut(body, [slab(x0 + 12, x1 - 12, y1 - 9, y1 + 5, z0 + 3, z0 + 11)], m["void"])
    a, b, c, d, z = lay.FDD_PLATE
    lo = z0 - 0.9
    prof = [
        (a, z),
        (a + 14, z),
        (a + 14.8, lo - 0.6),
        (b - 14.8, lo - 0.6),
        (b - 14, z),
        (b, z),
        (b, z + 0.9),
        (b - 13.4, z + 0.9),
        (b - 14.4, lo + 0.3),
        (a + 14.4, lo + 0.3),
        (a + 13.4, z + 0.9),
        (a, z + 0.9),
    ]
    plate = geo.prism("fddplate", prof[::-1], "y", c, d, m["zinc"])
    out = [body, plate]
    k = bits.Kit(uv, rects)
    for x in (a + 5, b - 2.5):
        for y in (c + 12, d - 16):
            k.at(x, y, z, 0, 180).screw(2.8)
    for x in (a + 21, b - 21):
        for y in (c + 26, d - 32):
            k.at(x, y, lo - 0.6, 0, 180).screw(2.4)
    k.at((x0 + x1) / 2 + 8, y1 - 5, z0 + 4).box(46, 8, 6, "black", taper=0.3, floor=True)
    k.at(x0 + 21, y1 - 4, z0 + 4).box(11, 7, 6, "header", taper=0.3, floor=True)
    out.append(k.make("bits_fdd", m["bits"], 60))
    return [*out, *front]


def hard_disk(m, uv, rects):
    """3.5 inch SCSI disk in a steel bracket under the narrow lid, its board downwards; bracket and board as in the photos."""
    x0, x1, y0, y1, z0, z1 = lay.HDD
    cast = geo.box(
        "hddcast",
        (x1 - x0 - 4, y1 - y0 - 2, z1 - z0 - 6.5),
        ((x0 + x1) / 2, (y0 + y1) / 2 - 1, z0 + 5.0),
        m["cast"],
        1.2,
        2,
    )
    rails = [tin(m, x, x + 1.4, y0 + 2, y1 - 8, z0 + 1.6, z1 + 1.2) for x in (x0, x1 - 1.4)]
    lips = [tin(m, x, x + 9, y0 + 6, y1 - 14, z0 + 1.0, z0 + 1.9, mat="gild") for x in (x0, x1 - 9)]
    tabs = [tin(m, x, x + 7, y, y + 9, z1 + 0.4, z1 + 1.2) for x in (x0 - 3.4, x1 - 3.6) for y in (y0 + 12, y1 - 28)]
    bx, by = (
        (x0 + x1) / 2 - 49,
        y1 - 128,
    )  # the board's corner; its rear edge with the connector points to the machine's rear
    ob = geo.prism(
        "bits_hddboard",
        [(bx + 2, by), (bx + 96, by), (bx + 98, by + 4), (bx + 98, by + 126), (bx, by + 126), (bx, by + 4)],
        "z",
        z0 + 2.4,
        z0 + 4.0,
        m["bits"],
    )
    ob.data.materials.append(m["cards"])
    art = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        f.material_index = 1 if abs(f.normal.z) > 0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            art[li].uv = pictures.card_uv("hdd", 98 - (c.x - bx), c.y - by) if f.material_index else uv["pcbedge"]
    k = bits.Kit(uv, rects)
    for a, b, w, h in pictures.HD_CHIPS:
        k.at(bx + 98 - a, by + b, z0 + 2.4, 0, 180).box(w, h, 1.5, "chip" if w * h > 40 else "ceramic", taper=0.2)
    k.at(bx + 52, by + 128, z0 - 1.0).box(70, 9, 7.6, "brown", taper=0.3, floor=True)
    k.at(bx + 11, by + 129, z0 + 1).box(18, 8, 8, "header", taper=0.3, floor=True)
    for a, b in ((6, 14), (92, 14), (6, 60), (92, 60), (6, 104), (92, 104)):
        k.at(bx + a, by + b, z0 + 1.0, 0, 180).screw(2.4)
    k.at().wire(
        geo_curve(
            [
                Vector((bx + 12, by + 4, z0 + 2)),
                Vector((bx + 8, by - 4, z0 + 4)),
                Vector((108, 45.6, 58)),
                Vector((109, 44.4, 63)),
            ],
            3,
        ),
        0.7,
        "wirered",
        5,
    )
    return [cast, *rails, *lips, *tabs, ob, k.make("bits_hdd", m["bits"], 60)]


# --- shield and case ------------------------------------------------------------------------------


def rear_shield(m):
    """Long zinc-plated sheet behind the rear wall, cut out for sockets, slot, inlet, switch and fan."""
    pts = [
        (-228, 9.4),
        (228, 9.4),
        (228, 31),
        (204.6, 31),
        (203.6, 58),
        (203.4, 79.8),
        (-203.4, 79.8),
        (-203.6, 58),
        (-204.6, 31),
        (-228, 31),
    ]
    ob = geo.prism("shield", pts, "y", 279.2, 279.8, m["zinc"])
    fx, fz, size = lay.FAN
    cuts = [slab(a - 1.5, b + 1.5, 270, 290, 5, 28.4) for a, b in case.PLATES.values()]
    cuts += [
        slab(case.VME[0] - 1, case.VME[1] + 1, 270, 290, 29.4, 57),
        slab(-116, -80, 270, 290, 29.0, 71),
        geo.cylinder("k", size / 2 - 0.6, 270, 290, "y", None, (fx, fz), 30),
    ]
    for c in cuts:
        geo.cut(ob, [c])
    geo.cut(
        ob, [drill(101, 24.5, 11.4, 270, 290, 24, "y"), *(drill(x, 19.7, 6.8, 270, 290, 18, "y") for x in (-197, -211))]
    )
    return [ob]


def base_posts(m):
    """Bosses of the base: under the board's screws, the case screws, and the tall one with the narrow lid's screw."""
    out = [geo.cylinder("post", 4.2, 5.5, lay.ZU - 0.1, "z", m["coat"], (x, Y(d)), 12) for x, d in lay.BOARD_SCREWS]
    x, d, r = lay.POST
    out.append(geo.cylinder("post", r - 0.4, 5.5, 24.0, "z", m["coat"], (x, Y(d)), 20))
    return out


def lid_posts(m):
    """Long posts of the top cover that stand on the board or the base, and the fins of its rim."""
    out = []
    for x, y in lay.SCREWS:
        x = -62.4 if x == -65.5 else x  # as the hole of the board
        top = (
            86.0
            if case.LID_Y[0] < y < 262 and (case.LIDS[0][0] + 6 < x < case.LIDS[0][1] - 6)
            else 82.0
            if y > 200
            else case.shelf(y) - 2
        )
        if 69 < x < 84:
            top = 80.0
        out.append(geo.cylinder("post", 3.0, lay.ZT + 0.4 if abs(x) < 226 else 13.0, top, "z", m["coat"], (x, y), 12))
        out.append(
            geo.cylinder(
                "hole",
                1.3,
                (lay.ZT if abs(x) < 226 else 12.6) + 0.35,
                (lay.ZT if abs(x) < 226 else 12.6) + 0.42,
                "z",
                m["void"],
                (x, y),
                10,
            )
        )
    for x in (-160, -60, 60, 160):
        out.append(slab(x - 0.8, x + 0.8, 3.4, 12, 19.6, 25.6, m["coat"], "fin"))
    return out


def vents(m, x0, x1):
    """The slots through the grooves of a lid, as they show on its underside: rows of about 24 mm with 6 mm between them."""
    out, n = [], int((x1 - x0 - 16) // 30)
    left = (x0 + x1 - n * 30 + 6) / 2
    for y in case.GROOVES:
        out.append(slab(x0 + 6, x1 - 6, y - 3.4, y + 3.4, 86.5, 87.7, m["coat"], "rib"))
        out += [
            slab(left + 30 * i, left + 30 * i + 24, y - 1.1, y + 1.1, 86.42, 86.52, m["void"], "slot") for i in range(n)
        ]
    return out


def screws(m, uv, places, z, length, r, name, down=False):
    k = bits.Kit(uv)
    for x, y in places:
        k.at(x, y, z, 0, 180 if down else 0)
        k.tube(
            [
                (r * 0.7, 0),
                (r, 0.5),
                (r, 1.7),
                (1.35, 1.8),
                *((1.35 if i % 2 else 1.05, 2.0 + i * (length - 3) / 10) for i in range(1, 11)),
                (0.2, length),
            ],
            "screwdark",
            "z",
            8,
        )
        k.at(x, y, z, 0, 0 if down else 180)
        for w, d in ((r * 1.3, 0.55), (0.55, r * 1.3)):
            k.box(w, d, 0.02, "void")
    return k.make(name, m["bits"], 65)
