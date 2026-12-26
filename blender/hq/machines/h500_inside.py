"""What shows through the glass of the H500: the case's own tray, cable bar and shroud, and the builder's parts as fill_ objects.

The build followed is Techtesters' white one (valk-koottu-sisus): NZXT N7 Z370 with its white covers, Kraken cooler with a 240 mm
radiator, four lit memory sticks, a three-fan Asus Strix card, an NZXT E850. P() turns pixels of the squared-up crop c3.jpg of that
photo into the case frame for a plane at depth x.
"""

import math

import geo
from machines import h500_art as art_
from machines import h500_layout as lay
from machines import h500_live as live
from machines import h500_tray as tray
import pipeline as pl
import ultra_ports as up
from machines.h500_case import B, F, SHROUD, TOP, VENT, W, flat, frame, lathe, picture, rect, ring, tint
from machines.h500_rear import GRILLE, R, slot_v


def P(px, py, x=64.0):
    s = 0.309 - (71 - x) / 176 * 0.052
    return geo.Vector((x, 208 - (271.6 + (px - 1080) * s), TOP - (237.1 + (py - 952) * s)))


LEFT = (-1, 0, 0)  # towards the glass; seen from there the viewer's right is -y
FWD = (0, -1, 0)


def side(m, arts, name, a, b, x, mat="print"):
    """A picture facing the glass, from pixel a (top left) to pixel b (bottom right) at depth x."""
    p, q = P(*a, x), P(*b, x)
    return picture(m, arts, name, p.y - q.y, p.z - q.z, (p + q) / 2, FWD, (0, 0, 1), mat)


def glow(ob, arts, name, along):
    """Lay the strip `name` of the glow sheet over an object: along(co) runs 0..1."""
    u0, v0, u1, v1 = arts["g_" + name][0]
    lay = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        t = [along(ob.data.vertices[ob.data.loops[i].vertex_index].co) for i in f.loop_indices]
        if max(t) - min(t) > 0.5:
            t = [q + 1 if q < 0.5 else q for q in t]
        for i, q in zip(f.loop_indices, t, strict=True):
            lay[i].uv = (u0 + (u1 - u0) * min(q, 1), (v0 + v1) / 2)
    return ob


def disc(m, arts, name, r, axis, at, centre, mat, want, right, up_, half):
    """A round picture: the middle of a square one whose half side is `half` mm."""
    ob = flat("disc", ring(r, 40, *centre), axis, at, m[mat], want)
    u0, v0, u1, v1 = arts[name][0]
    a, b = geo.Vector(right), geo.Vector(up_)
    c = {"x": geo.Vector((at, *centre)), "y": geo.Vector((centre[0], at, centre[1])), "z": geo.Vector((*centre, at))}[
        axis
    ]
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        q = ob.data.vertices[lp.vertex_index].co - c
        lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 + q.dot(a) / half / 2), v0 + (v1 - v0) * (0.5 + q.dot(b) / half / 2))
    return ob


# --- the case's own inside -----------------------------------------------------


def chassis(m, arts):
    k = m["black"]
    out = [*tray.tray(m, arts), *tray.bar(m, arts), *tray.sleds(m, arts)]
    out.append(geo.box("floor", (2 * W - 4, B - F - 4, 1.4), (0, 0, 26), k, 0))
    # shroud roof: solid rim, punched field; black and not the frame's grey, as the photos of the open case show it
    y0, y1 = B - 6 - 5 * 52, B - 6
    x0, x1 = -W + 6, -W + 6 + 3 * 56
    sh1 = geo.box("sh1", (x1 - x0 + 14, y0 - F - 4, 1.2), ((x0 + x1) / 2 + 4, (y0 + F + 4) / 2, SHROUD - 1.4), k, 0)
    sh2 = geo.box("sh2", (79 - x1, y1 - y0, 1.2), ((79 + x1) / 2, (y0 + y1) / 2, SHROUD - 1.4), k, 0)
    out += [tint(sh1, m, arts, "black"), tint(sh2, m, arts, "black")]
    for i in range(3):
        for j in range(5):
            out.append(
                picture(
                    m, arts, "shroud", 56, 52, (x0 + 28 + 56 * i, y0 + 26 + 52 * j, SHROUD - 0.3), (1, 0, 0), (0, 1, 0)
                )
            )
    out.append(tint(flat("shd", rect(x0, y0, x1, y1, 0.01, 0), "z", SHROUD - 3, k, (0, 0, 1)), m, arts, "void"))
    # front duct: black wall beside the glass and the bracket the radiator hangs on
    out.append(geo.box("duct", (1.4, 27, TOP - 14 - SHROUD), (-W + 9, F + 27.5, SHROUD), k, 0))
    out.append(geo.box("duct2", (18, 1.4, TOP - 14 - SHROUD), (-W + 17, F + 41, SHROUD), k, 0))
    for z in (150, 425):
        out.append(lathe("dscr", [(4, -W + 8.4), (4, -W + 7), (3, -W + 6.4)], "x", k, (F + 16, z), 12))
    out.append(tray.front_frame(m))
    out.append(geo.box("roofbar", (2 * W - 24, 10, 6), (0, F + 40, TOP - 9), k, 0.5, 1))
    return out


# --- fans --------------------------------------------------------------------


def fan(m, arts, light, hub, blades=9, frame_only=False):
    """120 mm Aer RGB lying with its lit face up at z=0 and its body down to -26: a round frame, a ring of light and four corner
    blocks (fan-aerrgb-03). Hub print on the lower side if `hub`."""
    k, n = m["black"], 40

    def circ(r, z):
        return [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), z) for i in range(n)]

    out = [
        geo.loft("fr", [circ(55.6, -26), circ(59.6, -26), circ(59.6, -5.4), circ(55.6, -5.4)], k, False, False, True)
    ]
    corner = [(59.8, 25.5), (59.8, 55), (58.2, 58.2), (55, 59.8), (25.5, 59.8)]
    corner += [(59.7 * math.cos(math.radians(d)), 59.7 * math.sin(math.radians(d))) for d in (62, 54, 45, 36, 28)]
    for q in range(4):
        out.append(geo.move(geo.prism("fr", corner, "z", -26, -2, k), rot=(0, 0, 90 * q)))
    if frame_only:
        return out
    if light:
        rows = ((59.8, -5.4), (59.8, -0.8), (58.6, 0), (56.7, 0), (55.6, -5.4))
        g = geo.loft("fg", [circ(*q) for q in rows], m["glow"], False, False)
        glow(g, arts, light, lambda c: (math.atan2(c.y, c.x) / (2 * math.pi)) % 1.0)
        out += live.fan_ring(g, "rearfan" if light == "ring_rear" else "topfan")
    out.append(lathe("fh", [(20.5, -25), (20.5, -5), (18.5, -3.5)], "z", k, (0, 0), 20, True, True))
    if hub:
        out.append(
            disc(m, arts, "fanlabel", 20.0, "z", -25.05, (0, 0), "print", (0, 0, -1), (-1, 0, 0), (0, 1, 0), 20.0)
        )
    for q in range(blades):
        a = 2 * math.pi * q / blades
        rows = []
        for t in (0, 0.5, 1):
            rad = 20 + 34.4 * t
            row_ = []
            for s in (0, 1):
                b = a + (s - 0.5) * (0.62 - 0.1 * t) + 0.42 * t
                row_.append(geo.Vector((rad * math.cos(b), rad * math.sin(b), -20 + 13 * s)))
            rows.append(row_)
        for u, v in zip(rows, rows[1:], strict=False):
            f = geo.face("bl", [u[0], u[1], v[1], v[0]], (0, 0, 1), k)
            out.append(f)
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2 + 0.3
        s = tint(geo.box("strut", (37, 4, 2.4), (38, 0, -25.6), k, 0), m, arts, "void")
        out.append(geo.move(s, rot=(0, 0, math.degrees(a))))
    bl = [o for o in out if o.name.startswith("bl")]
    # blades are seen from both sides
    for o in list(bl):
        c = o.copy()
        c.data = o.data.copy()
        geo.bpy.context.collection.objects.link(c)
        c.data.flip_normals()
        geo.move(c, (0, 0, -0.5))
        out.append(c)
    return out


# --- the builder's parts --------------------------------------------------------


def board(m, arts):
    k = m["black"]
    out = [tint(geo.box("pcb", (1.6, 244, 305), (72.2, 208 - 122, TOP - 331), k, 0), m, arts, "pcb")]
    x = 63.0
    p, q = P(200, 736, x), P(200 + 245 / 0.309, 736 + 137 / 0.274, x)
    low = geo.box(
        "cov", (71 - x, p.y - q.y - 0.4, p.z - q.z - 0.4), ((71 + x) / 2, (p.y + q.y) / 2, q.z + 0.2), m["white"], 0
    )
    out += [low, side(m, arts, "low", (200, 736), (200 + 245 / 0.309, 736 + 137 / 0.274), x - 0.05)]
    s = side(m, arts, "strip", (200, 1232), (992, 1278), 71.3)
    out.append(s)
    x2 = 61.0
    # corner cover: an L of sheet, the board bare inside it
    for a, b in (((265, 290), (735, 364)), ((265, 364), (383, 715))):
        p, q = P(*a, x2), P(*b, x2)
        out.append(
            geo.box("cov", (71 - x2, p.y - q.y, p.z - q.z), ((71 + x2) / 2, (p.y + q.y) / 2, q.z), m["white"], 0)
        )
    out.append(side(m, arts, "corner", (265, 290), (735, 715), x2 - 0.06))
    p, q = P(750, 298, x2), P(990, 850, x2)
    out.append(geo.box("cov", (71 - x2, p.y - q.y, p.z - q.z), ((71 + x2) / 2, (p.y + q.y) / 2, q.z), m["white"], 0))
    out.append(side(m, arts, "ram", (750, 298), (990, 850), x2 - 0.06))
    mid = TOP - 26 - lay.DIMM_B
    for i, b in enumerate(lay.DIMMS):
        y = 208 - b
        stick = geo.box("dimm", (32, 6.6, 133), (45, y, mid - 66.5), k, 0.4, 1)
        g = geo.box("dimmg", (6.5, 7.4, 122), (26.6, y, mid - 61), m["glow"], 1.0, 1)
        for ob, x, slim in ((stick, 45, 0.45), (g, 26.6, 0.85)):
            # narrower towards the board, unseen in the gaps: straight sides would lie in the sight line of the side views
            for v in ob.data.vertices:
                v.co.y = y + (v.co.y - y) * (slim if v.co.x > x else 1)
        out.append(stick)
        glow(g, arts, f"ram{i}", lambda c: min(1, max(0, (mid + 61 - c.z) / 122)))
        out += live.stick(g, i, mid + 61, 122)
    # 24-pin and processor power leads
    p = P(968, 560, 58)
    out.append(tint(geo.box("atx", (22, 11, 50), (52, p.y, p.z - 25), k, 0.6, 1), m, arts, "black"))
    for i in range(6):
        z = p.z - 21 + 8.4 * i
        out.append(
            geo.tube(
                "atxw",
                [
                    (42, p.y, z),
                    (30, p.y - 6, z),
                    (28, p.y - 20, z),
                    (46, p.y - 27, z),
                    (64, p.y - 26, z),
                    (80, p.y - 25, z),
                ],
                3.4,
                m["cable"],
                6,
                3,
            )
        )
    return out


def io(m, arts):
    """The board's own I/O plate and sockets, laid out in the plate's frame."""
    out = []
    cx, cz = R(28.75 + art_.IOW / 2, 24.5 + art_.IOH / 2)
    y = B - 2.0
    out.append(
        geo.decal("ioplate", art_.IOH, art_.IOW, (cx, y, cz), (0, 0, -1), (-1, 0, 0), m["print"], arts["ioplate"][0])
    )

    def at(x, v):
        return R(28.75 + x, 24.5 + v)

    def sock(x, v, w, h, name, fw, fh, c=0.4):
        a, b = at(x, v)
        pts = up.chamfer(a, b, w, h, c, c)
        return [
            up.shell(m, pts, 0.55, y - 1, y + 1.5, 1.5),
            picture(m, arts, name, fw, fh, (a, y + 0.06, b), LEFT, (0, 0, 1)),
        ]

    for x, v in art_.USB2:
        out += sock(x, v, 5.1, 12.6, "usb2", 5.1, 12.6)
    for x, v in art_.USB3:
        out += sock(x, v, 5.1, 12.6, "usb3", 5.1, 12.6)
    out += sock(*art_.IO["dp"], 4.9, 16.2, "dp", 4.9, 16.2, 0.6)
    out += sock(*art_.IO["hdmi"], 4.8, 14.2, "hdmi", 4.8, 14.2, 0.9)
    out += sock(*art_.IO["lan"], 12.0, 13.6, "rj", 12.0, 13.6)
    a, b = at(*art_.IO["spdif"])
    out.append(tint(geo.box("spd", (10, 4, 10), (a, y - 1.4, b - 5), m["black"], 0.4, 1), m, arts, "black"))
    out.append(picture(m, arts, "spdif", 9.2, 9.2, (a, y + 0.65, b), LEFT, (0, 0, 1)))
    a, b = at(*art_.IO["cmos"])
    # clear button: a light grey square with a ring arrow, a bright lug above and below it
    out.append(tint(geo.box("cmos", (6.4, 3, 6.4), (a, y - 0.3, b - 3.2), m["black"], 0.4, 1), m, arts, "nickel"))
    out.append(
        tint(
            frame("cmosr", ring(1.9, 16, a, b), ring(1.55, 16, a, b), "y", y + 1.1, y + 1.24, m["black"], 0.01),
            m,
            arts,
            "white",
        )
    )
    for d in (-3.9, 3.9):
        out.append(geo.box("cmosl", (5.8, 1.4, 0.8), (a, y, b + d - 0.4), m["steel"], 0))
    for x, v in art_.JACKS:
        c = at(x, v)
        out.append(
            tint(
                lathe(
                    "jkr",
                    [(3.4, y - 0.3), (3.4, y + 0.6), (3.1, y + 1.0), (2.45, y + 1.0), (2.2, y + 0.6), (2.2, y)],
                    "y",
                    m["black"],
                    c,
                    18,
                    False,
                    False,
                ),
                m,
                arts,
                "gold",
            )
        )
        out.append(tint(flat("jkh", ring(2.3, 12, *c), "y", y + 0.08, m["black"], (0, 1, 0)), m, arts, "void"))
    return out


DP_OUT = (80.0, 214.6)  # rear u, v of the card's output that the monitor is plugged into


def card(m, arts):
    """Three-fan Asus Strix card: its bracket over two slots, the board edge, fins and shroud as seen from the glass."""
    k = m["black"]
    out = []
    xa, xb, y0, y1, zt, zb = 66.0, -64.0, -91.0, 206.0, 251.5, 207.5
    body = geo.box("gpu", (xa - xb, y1 - y0, 20), ((xa + xb) / 2, (y0 + y1) / 2, zb), k, 2.0, 2)
    out.append(tint(body, m, arts, "dark"))
    out.append(
        tint(
            geo.box(
                "gpucore", (xa - xb - 12, y1 - y0 - 14, zt - zb - 21), ((xa + xb) / 2 + 5, (y0 + y1) / 2, zb + 20), k, 0
            ),
            m,
            arts,
            "void",
        )
    )
    out.append(picture(m, arts, "gpuside", y1 - y0, zt - zb, (xb - 0.08, (y0 + y1) / 2, (zt + zb) / 2), FWD, (0, 0, 1)))
    out.append(picture(m, arts, "gpuback", y1 - y0, xa - xb, ((xa + xb) / 2, (y0 + y1) / 2, zt + 0.02), FWD, (1, 0, 0)))
    for i in range(3):
        c = (1, y1 - 52 - 96 * i)
        out.append(lathe("gf", [(45, zb - 0.1), (45, zb + 3)], "z", k, c, 24, False, True))
        out.append(lathe("gfh", [(15, zb + 2), (15, zb - 0.6)], "z", k, c, 14))
    # bracket over slots 2 and 3
    y = B - 3.4
    va, vb = slot_v(1) - 9.0, slot_v(2) + 9.0
    x0, z0 = R(141, vb)
    x1, z1 = R(26.4, va)
    out.append(geo.box("brk", (x1 - x0, 1.0, z1 - z0), ((x0 + x1) / 2, y - 1, z0), m["steel"], 0))
    out.append(geo.box("brkf", (15, 11, 1.0), (104 - 137, y - 5.5, slot_z(1) + 9), m["steel"], 0))

    def sock(u, v, w, h, name, fw, fh, c):
        a, b = R(u, v)
        return [
            up.shell(m, up.chamfer(a, b, w, h, c, 0.3), 0.6, y - 2, y + 1.3, 1.6),
            picture(m, arts, name, fw, fh, (a, y - 0.44, b), (0, 0, -1), (-1, 0, 0)),
        ]

    # two DisplayPort and two HDMI in one row beside the board, DVI-D and the vent in the second slot (gpu-strix1080-03)
    v0 = DP_OUT[1]
    for u in (59.5, 80.0):
        out += sock(u, v0, 16.2, 4.9, "dp", 4.9, 16.2, 1.6)
    for u in (101.0, 122.6):
        out += sock(u, v0, 14.2, 4.8, "hdmi", 4.8, 14.2, 1.4)
    a, b = R(68.5, v0 + 21)
    out += up.dvi(m, arts, a, b, y)
    holes = [(u, 7.0, 1.1, 2.4) for u in (53, 65.4, 69.4, 73.3, 85.6, 89.7, 93.8, 107, 111.2, 115.3, 128.9)]
    holes += [(91.8 + 4.24 * i, 22.4, 1.55, 6.6) for i in range(9)]
    for u, d, w, h in holes:
        a, b = R(u, v0 + d)
        o = flat("bv", rect(a - w, b - h, a + w, b + h, w * 0.98, 2), "y", y + 0.04, k, (0, 1, 0))
        out.append(tint(o, m, arts, "void"))
    for u, d in ((59.2, 7.5), (79.5, 7.5), (101, 7.5), (122.3, 7.5), (135.1, 6.4), (135.1, 19.8)):
        out += up.phillips(m, arts, *R(u, v0 + d), y, 2.6, 1.1)
    # its two power leads come out at the glass side and drop past the shroud into the opening beside the tray
    for i in (0, 1):
        d = 9 * i
        pts = [
            (-60, -58 - d, 243),
            (-71, -60 - d, 243),
            (-77, -62 - d, 226),
            (-73, -64 - d, 198),
            (-40, -60 - d * 0.9, 172),
            (20, -53 - d * 0.6, 146),
            (50, -46 - d * 0.6, SHROUD + 3),
            (56, -44 - d * 0.6, SHROUD - 8),
        ]
        out.append(geo.tube("pcie", pts, 4.4, m["cable"], 8, 4))
    return out


def slot_z(k):
    return TOP - slot_v(k)


def cooler(m, arts):
    k = m["black"]
    c = (83.0, TOP - 125.6)
    out = [lathe("pump", [(37, 62), (40, 60), (40, 26), (38.6, 23), (35, 22.4)], "x", k, c, 40, False, False)]
    x = 22.6
    cap = disc(m, arts, "g_pump", 38.2, "x", x, c, "glow", LEFT, FWD, (0, 0, 1), 39.0)
    out.append(cap)
    out += live.pump(x - 0.06, c, lambda o: tint(o, m, arts, "pump"), lambda o: tint(o, m, arts, "pumpmark"))
    out.append(
        tint(
            lathe(
                "pumpr",
                [(40.1, 30), (40.4, 29), (40.4, 25.5), (39, 23.2), (37.4, 22.3), (36.6, 22.4)],
                "x",
                k,
                c,
                40,
                False,
                False,
            ),
            m,
            arts,
            "mid",
        )
    )
    for a in (45, 135, 225, 315):
        d = (c[0] + 49 * math.cos(math.radians(a)), c[1] + 49 * math.sin(math.radians(a)))
        out.append(lathe("pscr", [(4.6, 62), (4.6, 42), (3.8, 40)], "x", m["steel"], d, 12))
    # radiator with its two fans, hung in the front duct
    ra, rb = 208 - 365, 208 - 338
    rad = geo.box("rad", (122, rb - ra, 276), (-6, (ra + rb) / 2, 127), k, 1.2, 2)
    bm = geo.bmesh.new()
    bm.from_mesh(rad.data)
    geo.bmesh.ops.delete(
        bm, geom=[f for f in bm.faces if f.normal.y < -0.95], context="FACES"
    )  # open towards its fans: never seen
    bm.to_mesh(rad.data)
    bm.free()
    out.append(rad)
    out.append(picture(m, arts, "radside", 275, 27, (-67.06, (ra + rb) / 2, 265), (0, 0, -1), FWD))
    out.append(tint(flat("core", rect(-60, 152, 48, 382, 1, 1), "y", rb + 0.05, k, (0, 1, 0)), m, arts, "slot"))
    for z in (205, 325):
        # only their frames can be seen, from the side; struts and hubs would lie edge-on close behind the white front
        for o in fan(m, arts, None, False, frame_only=True):
            o.name = "radfan"
            out.append(geo.move(o, (-6, ra - 0.2, z), (-90, 0, 0)))
    out.append(geo.box("pumpb", (17, 11.4, 39), (51.5, 50.3, 300), k, 0.6, 1))
    for (ex, ey, ez), pts in zip(lay.ELBOWS, lay.HOSES, strict=True):
        out.append(
            lathe(
                "elbow",
                [(4.6, 51.5), (4.6, 44), (7, 43.8), (8.2, 42.4), (8.2, ex), (6.6, ex - 0.8)],
                "x",
                k,
                (ey, ez),
                14,
            )
        )
        out.append(geo.tube("hose", pts, 6.0, m["cable"], 10, 4))
        hx, hz = pts[-1][0], pts[-1][2]
        out.append(tint(lathe("elbow", [(8, rb), (8, rb + 13), (7, rb + 15)], "y", k, (hx, hz), 12), m, arts, "slot"))
    return out


def psu(m, arts):
    k = m["black"]
    y = B - 2.4
    x0, x1 = 104 - 179.6, 104 - 29.6
    out = [geo.box("psu", (150, 150, 86), ((x0 + x1) / 2, y - 75.1, 28.6), k, 1.0, 1)]
    out.append(picture(m, arts, "psuface", 150, 86, ((x0 + x1) / 2, y, 71.6), LEFT, (0, 0, 1)))
    out.append(picture(m, arts, "psuside", 150, 86, (x1 + 0.05, y - 75.1, 71.6), (0, 1, 0), (0, 0, 1)))
    # the fan looks down: the inlet is then beside the tray and the upright switch next to it, O up (psu-e850-11)
    ix = x1 - 24.2
    out += up.inlet(m, ix, INLET_Z, y)
    for o in up.mains_switch(m, arts, x1 - 48.3, INLET_Z, y):
        out.append(geo.move(o, rot=(0, 90, 0), about=(x1 - 48.3, y, INLET_Z)))
    for i in range(5):
        out.append(
            geo.tube(
                "lead",
                [
                    (62 - 12 * i, y - 150, 60 + 6 * (i % 2)),
                    (60 - 10 * i, y - 190, 58),
                    (72, y - 205 - 6 * i, 60),
                    (87, y - 190 - 9 * i, 90),
                    (87, y - 186 - 9 * i, 240),
                    (87, y - 200 - 6 * i, 380),
                ],
                3.8,
                m["cable"],
                6,
                3,
            )
        )
    return out


INLET_Z = 67.0


def fans(m, arts):
    out = []
    gx, gz = R(*GRILLE)
    for o in fan(m, arts, "ring_rear", True):
        # its lit face looks into the case, the hub print out through the grille
        out.append(geo.move(geo.move(o, rot=(90, 0, 0)), (gx, B - 31, gz)))
    for o in fan(m, arts, "ring_top", False):
        if o.name.startswith("bl"):
            geo.move(o, rot=(0, 0, 14))  # so that no blade lies in the sight line of the side views
        out.append(geo.move(geo.move(o, rot=(180, 0, 0)), (*VENT, TOP - 29)))
    return out


def fill(m, arts):
    parts = [*board(m, arts), *io(m, arts), *card(m, arts), *cooler(m, arts), *psu(m, arts), *fans(m, arts)]
    for o in parts:
        o.name = "fill_" + o.name
    return parts


BAYS = {"system": ((-95, -165, 132), (39, 178, 404)), "power": ((-76, 40, 30), (76, 208, 116))}
