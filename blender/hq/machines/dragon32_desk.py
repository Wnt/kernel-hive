"""Dragon 32: power supply, joystick and leads. Sizes were taken from photos of the supply and the joysticks on the table on which the
computer itself was photographed: SCALED, about 5 percent. Table: dragon32.sources.md."""

import math

import geo
from machines import dragon32_ports as ports
from machines import tv_fidelity14 as tv
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

PW, PD, PH, PSEAM = 92.0, 60.0, 48.0, 20.0


def shift(parts, loc, rot=(0, 0, 0)):
    for o in parts:
        geo.move(o, loc, rot)
    return parts


def supply(m, arts):
    """Long side along x; the low-voltage lead leaves at -x, the mains lead at +x."""
    def lp(i, j, z, r=5.0):
        return geo.xy(geo.rrect(PW - 2 * i, PD - 2 * j, r, 3), z)

    top = [lp(0.0, 0.0, PSEAM + 0.3), lp(2.8, 3.0, PH - 5), *(lp(2.8 + 3.6 * (1 - math.cos(a)), 3.0 + 2.8 * (1 - math.cos(a)), PH - 5 + 5 * math.sin(a), 4.4) for a in (0.4, 0.8, 1.2, 1.5708))]
    a = geo.loft("psutop", top, m["psucase"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            geo.cut(a, [geo.cylinder("t", 5.0, PSEAM + 11, PH + 4, "z", None, (sx * (PW / 2 + 0.6), sy * 17.5), 18)], m["psucase"])
    def slab(w, h, r, at=(0, 0)):
        return geo.prism("t", geo.rrect(w, h, r, 3, *at), "z", PH - 0.6, PH + 3, None)

    geo.cut(a, [slab(75, 43, 2)], m["psucase"])
    geo.cut(a, [geo.prism("t", geo.rrect(33, 33, 0.4, 1, 2, 0), "z", PH - 1.1, PH + 3, None)], m["psucase"])
    b = geo.loft("psulow", [lp(3.2, 3.0, 0, 3), lp(2.2, 2.0, 0.9, 4), lp(0.4, 0.4, PSEAM - 2.4), lp(-0.3, -0.3, PSEAM - 1.8), lp(-0.3, -0.3, PSEAM - 0.3)], m["psucase"])
    gap = geo.loft("psugap", [lp(1.2, 1.2, PSEAM - 1), lp(1.2, 1.2, PSEAM + 1)], m["soft"], False, False)
    p = [a, b, gap, mark(m, arts, "psu", 31.0, (2, 0, PH - 1.05), (0, 1, 0), (-1, 0, 0))]
    for s in (-1, 1):
        q = [ports.cone(m["leadwhite"], [(4.6, -1), (4.6, 0.8), (3.4, 1.4), (3.4, 2)], 14)]
        p += shift(q, (s * (PW / 2 - 0.4), 0, 12.0), (0, 0, -90 * s))
    return p


PUSHED = 6.5  # how far the cup of the aerial plug goes into the hole, over the socket
STICK_LEAD = (4.0, 72.6, 17.0)


def joystick(m, arts):
    """Lies on its back; y = 0 is where the grip meets the head, the lead leaves at the far end (+y)."""
    def lp(w, y0, y1, r, z, cx=0.0):
        return geo.xy(geo.rrect(w, y1 - y0, r, 3, cx, (y0 + y1) / 2), z)

    k = m["stickcase"]
    head = geo.loft("head", [lp(60, 5, 69, 3, 0), lp(67.5, 0.2, 73, 3, 6), lp(70, -0.6, 73.4, 3, 11), *(lp(65.6 - 2 * i, 0.6 + i, 71.8 - i, 3, 34 - d) for i, d in reversed(geo.edge_arc(1.4, 3)))], k)
    geo.cut(head, [geo.prism("t", geo.rrect(42.2, 45.2, 2.6, 4, 0, 36.4), "z", 33.1, 36, None)], k)
    geo.cut(head, [geo.prism("t", geo.rrect(22.6, 24.6, 3, 4, 0, 36.0), "z", 21, 36, None)], m["void"])
    ln = [geo.cylinder("joint", 0.35, -30, 30, "x", m["void"], (-0.75, 11), 6)]
    # grip, narrower towards its end, with the raised plate of the mark
    def bar(z, i):
        return [Vector((s * (w - i), y, z)) for s, w, y in ((-1, 16.6, -92.4 + i), (1, 16.6, -92.4 + i), (1, 19.8, 3), (-1, 19.8, 3))]

    grip = geo.loft("grip", [bar(0, 3.0), bar(4, 0.6), bar(10, -0.6), bar(24.4, 0)], k)
    geo.bevel(grip, 1.3, 2, 40)
    end = geo.box("plate", (33.6, 20.6, 17), (0, -82.6, 8.2), k, 1.2, 2)
    geo.cut(end, [geo.box("t", (29.4, 16.9, 2), (0, -82.6, 24.7), None, 0)], k)
    p = [head, grip, end, *ln]
    p.append(mark(m, arts, "stickbadge", 16.5, (0, -82.6, 24.76), (1, 0, 0), (0, 1, 0)))
    # printed plate with the hole for the stick
    pl_ = plate_with_hole(m, arts)
    p.append(pl_)
    f = [geo.rrect(w, h, r, 4, 0, 36.0) for w, h, r in ((23.4, 25.4, 3.2), (20.0, 22.0, 1.6))]
    p.append(geo.loft("well", [geo.xy(f[0], 30), geo.xy(f[0], 34.3), geo.xy(f[1], 34.3), geo.xy(f[1], 30)], m["black"], closed=True))
    p.append(geo.box("cradle", (13.0, 14.5, 3), (0, 36.0, 23), m["soft"], 0.8, 1))
    # the stick stays where it is left: leaning, a thin shaft and a hollow tapered handle
    st = [ports.cone(m["black"], [(1.7, 0), (1.7, 10.5), (3.0, 11.2), (3.1, 13), (4.4, 46), (4.35, 46.6), (3.7, 46.6), (3.5, 40)], 18, "stick"), geo.cylinder("ball", 3.6, -2.4, 1.6, "y", m["soft"], (0, 0), 14, 1.2)]
    st.append(geo.cylinder("bore", 3.6, 41, 41.4, "y", m["void"], (0, 0), 14))
    p += [geo.move(o, (0, 36.0, 26.5), (76, 14, 0)) for o in st]
    # fire button
    p.append(geo.box("bezel", (19.4, 16.6, 2), (0.4, -14.2, 23.4), m["black"], 0.7, 2))
    p.append(geo.box("fillbutton", (13.8, 13.4, 0.3), (0.4, -14.2, 25.2), m["void"], 0))
    p.append(geo.box("fire", (12.6, 12.2, 5), (0.4, -14.2, 22.4), m["red"], 0.6, 2))
    x, y, z = STICK_LEAD
    p.append(geo.cylinder("relief", 3.2, y - 1, y + 1.4, "y", m["black"], (x, z), 14, 0.4))
    return p


def plate_with_hole(m, arts):
    u0, v0, u1, v1 = arts["stick"][0]
    w, h, cx, cy, z = 41.0, 44.0, 0.0, 36.4, 33.22
    o, i = geo.rrect(w, h, 1.6, 4, cx, cy), geo.rrect(22.8, 24.8, 3, 4, 0, 36.0)
    ob = geo.loft("d_stick", [geo.xy(o, z), geo.xy(i, z)], m["plate"], False, False)
    import pipeline as pl

    lay = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = (u0 + (u1 - u0) * ((c.x - cx) / w + 0.5), v0 + (v1 - v0) * ((c.y - cy) / h + 0.5))
    if ob.data.polygons[0].normal.z < 0:
        ob.data.flip_normals()
    return ob


def cables(m, at_pc, at_tv, at_psu, at_stick):
    p = []
    wall = at_pc[0] - 139.3
    # joystick, in the socket marked R J.STK
    y, z = at_pc[1] + ports.DINS[0], at_pc[2] + ports.DIN_Z
    p += shift(ports.din_plug(m), (wall + 3.4 - 5.6, y, z), (0, 0, 90))
    sx, sy, sz = (a + b for a, b in zip(at_stick, STICK_LEAD, strict=True))
    e = wall - 2.2 - ports.DIN_END + 2
    p.append(geo.tube("sticklead", [(e, y, z), (e - 12, y, z - 3), (e - 34, y + 12, 3.0), (e - 48, y + 46, 2.2), (e - 82, y + 62, 2.2), (e - 112, y + 40, 2.2), (e - 104, y + 6, 2.4),
                                    (sx + 8, sy + 44, 3.0), (sx, sy + 20, 9), (sx, sy, sz)], 2.1, m["lead"], 7, 5))  # fmt: skip
    # aerial lead: modulator to the aerial socket of the set, round its left side
    y, z = at_pc[1] + ports.TV[0], at_pc[2] + ports.TV[1]
    p += shift(ports.phono_plug(m), (wall + PUSHED, y, z), (0, 0, 90))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    p += shift(ports.coax_plug(m), (ax, ay, az))
    s, e = wall + PUSHED - ports.PHONO_END + 1, ay + ports.COAX_END - 1
    ty = at_tv[1]
    p.append(geo.tube("aerial", [(s, y, z), (s - 14, y + 2, z - 5), (s - 34, y + 20, 3.2), (s - 44, y + 70, 2.5), (-222, ty + 10, 2.5), (-216, ty + 130, 2.5), (-206, ty + 236, 2.5), (-168, ty + 290, 2.5),
                                 (-104, ty + 298, 2.6), (ax + 30, ty + 288, 16), (ax + 28, ty + 262, 46), (ax + 13, ty + 240, 65), (ax + 2, e + 9, az), (ax, e, az)], 2.4, m["leadgrey"], 7, 5))  # fmt: skip
    # low voltage: into the rear, TRANS. SUPPLY
    x, y, z = at_pc[0] + ports.POWER[0], at_pc[1] + 372.9, at_pc[2] + ports.POWER[1]
    p += shift(ports.d_plug(m), (x, y - 7.6, z))
    lx, ly = x - 8.6, y - 7.6 + 23
    q = at_psu[0] - PW / 2
    p.append(geo.tube("lowvolt", [(lx, ly, z), (lx - 0.5, ly + 10, z - 1), (lx + 12, ly + 24, z - 8), (lx + 50, ly + 24, 3.4), (lx + 110, ly + 6, 3.2), (q - 54, at_psu[1] - 10, 3.2), (q - 20, at_psu[1] - 3, 7.5),
                                  (q - 1, at_psu[1], 12.0)], 2.9, m["leadwhite"], 7, 5))  # fmt: skip
    # mains of the supply and of the set, over the rear edge of the desk
    q, back = at_psu[0] + PW / 2, at_tv[1] + 340
    p.append(geo.tube("psumains", [(q + 1, at_psu[1], 12.0), (q + 16, at_psu[1] + 3, 8), (q + 38, at_psu[1] + 30, 3.6), (q + 34, at_psu[1] + 110, 3.6), (q + 14, at_psu[1] + 230, 3.6), (q + 8, back, 3.6)], 3.4, m["leadwhite"], 7, 5))
    p += shift(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, back - at_tv[1], 3.4)]), at_tv)
    return p
