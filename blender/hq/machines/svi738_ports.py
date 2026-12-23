"""SVI-738: every connector, switch and moulded sign, the plugs that sit in them, the mains adaptor and the leads.
Machine frame as in svi738_case.py. Seen from behind, +x is on the left."""

import math

import geo
import ports
from machines import svi738_case as case
from machines import tv_fidelity14 as tv

LEFT, UP = (-1, 0, 0), (0, 0, 1)
P = case.PANEL
HWX = case.HW - 1.9  # floor of the side field
JOY, JZ = (72.6, 104.2), 19.7
DIN = (132.0, 22.4)
DB9, DB25, CEN = (149.9, 14.0), (100.1, 13.8), (43.0, 16.0)
RCA = ((-65.3, 18.2), (-84.4, 18.2), (-101.4, 18.2))
DC, SWITCH, SLIDE = (-125.5, 16.4), (-153.4, 15.8), (10.1, 11.0)
CARD = (-27.0, 14.8)


def ring(r, n=24, x=0.0, z=0.0):
    return ports.circle(r, n, x, z)


# --- right flank ------------------------------------------------------------------------------------------


def joy_shape(w=20.0, h=12.2, r=1.6):
    """D opening, the longer edge on top; in (y, z)."""
    return ports.rounded([(w / 2, h / 2), (-w / 2, h / 2), (-w / 2 + 2.6, -h / 2), (w / 2 - 2.6, -h / 2)][::-1], r, 2)


def side_holes(m, body):
    for y in JOY:
        geo.cut(body, [geo.prism("t", [(y + a, JZ + b) for a, b in joy_shape()], "x", HWX - 6, HWX + 6, None)], m["case"])
    geo.cut(body, [geo.cylinder("t", 8.7, HWX - 6, HWX + 6, "x", None, DIN, 32)], m["case"])


def side(m, arts):
    p = []
    for y in JOY:  # nine pins, five above four, in a black block sunk 5 mm
        block = geo.prism("joy", [(y + a, JZ + b) for a, b in joy_shape(19.9, 12.1)], "x", HWX - 9, HWX - 0.6, m["black"])
        geo.cut(block, [geo.prism("t", [(y + a, JZ + b) for a, b in joy_shape(17.0, 8.6, 1.4)], "x", HWX - 6.2, HWX + 3, None)], m["black"])
        p.append(block)
        for px, pz, _ in ports.rows(9):
            p.append(geo.cylinder("pin", 0.45, HWX - 6.4, HWX - 2.6, "x", m["nickel"], (y + px, JZ + pz), 6))
    y, z = DIN
    stations = [(8.6, HWX - 0.4), (7.6, HWX - 0.4), (7.4, HWX - 1.0), (6.7, HWX - 1.2), (6.7, HWX - 2.6)]
    p.append(geo.loft("din", [geo.yz([(y + r * math.cos(2 * math.pi * i / 32), z + r * math.sin(2 * math.pi * i / 32)) for i in range(32)], x) for r, x in stations], m["black"], False, False))
    pts = [(HWX - 2.4, y + 6.75 * math.cos(2 * math.pi * i / 32), z + 6.75 * math.sin(2 * math.pi * i / 32)) for i in range(32)]
    f = geo.face("dinface", pts, (1, 0, 0), m["plate"])
    lay = f.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["din8"][0]
    for lp in f.data.loops:
        c = f.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * ((c.y - y) / 13.4 + 0.5), v0 + (v1 - v0) * ((c.z - z) / 13.4 + 0.5))
    p.append(f)
    for n, yy, zz in (("joysticks", 88.5, 10.6), ("cassette", 132.2, 10.4)):
        p.append(geo.decal("d_" + n, *case.size(arts, n), (HWX + 0.05, yy, zz), (0, 1, 0), UP, m["decal"], arts[n][0]))
    return p


# --- rear ------------------------------------------------------------------------------------------------------


def rear_holes(m, body):
    k = m["case"]

    def cut(tools):
        geo.cut(body, tools, k)

    for (x, z), w, s in ((DB9, 22.6, 12.5), (DB25, 44.6, 23.52)):
        cut([geo.box("t", (w, 14, 12.9), (x, P, z - 6.45), None, 0)])
        cut([geo.box("t", (2 * s, 14.2, 9.4), (x, P, z - 4.7), None, 0)])
        cut([geo.cylinder("t", 4.7, P - 7.2, P + 7.2, "y", None, (x + q * s, z), 20) for q in (-1, 1)])
    x, z = CEN
    cut([geo.box("t", (39.8, 14, 16.4), (x, P, z - 8.2), None, 0)])
    cut([geo.cylinder("t", 5.4, P - 7.4, P + 7.4, "y", None, (x + q * 16.9, z), 24) for q in (-1, 1)])
    cut([geo.cylinder("t", 6.7, P - 7, P + 7, "y", None, q, 28) for q in RCA])
    cut([geo.cylinder("t", 6.7, P - 7, P + 7, "y", None, DC, 28)])
    cut([geo.box("t", (22.6, 14, 6.1), (SWITCH[0], P, SWITCH[1] - 3.05), None, 0)])
    cut([geo.box("t", (10.7, 14, 5.6), (SLIDE[0], P, SLIDE[1] - 2.8), None, 0)])
    cut([geo.box("t", (42.0, 1.2, 16.0), (CARD[0], P, CARD[1] - 8.0), None, 0)])


def rear(m, arts):
    y = P - 2.4
    p = [geo.box("fill_rear", (340, 1, 24), (0, P - 7.5, 5), m["void"], 0)]
    for (x, z), n, w, s, name in ((DB9, 9, 21.2, 12.495, "db9"), (DB25, 25, 43.2, 23.52, "db25")):
        # zinc flange: broad in the middle, narrower ears that carry the hexagonal posts
        ear = s + 3.0
        out = [(w / 2, 6.1), (w / 2, 4.0), (ear, 4.0), (ear, -4.0), (w / 2, -4.0), (w / 2, -6.1)]
        pts = ports.rounded([(x + a, z + b) for a, b in [*out, *((-a, b) for a, b in reversed(out))]], 0.9, 2)
        p.append(geo.prism("flange", pts, "y", y - 0.6, y + 1.2, m["zinc"], 0.25, 1))
        p += ports.dsub({**m, "print": m["plate"], "steel": m["zinc"]}, arts, n, x, z, y + 1.2, name, posts=False)
        p += [ports.standoff(m, x + q * s, z, y + 1.2, 3.6, 2.7, "nickel") for q in (-1, 1)]
    p += centronics(m, arts, y)
    for (x, z), mat in zip(RCA, ("pale", "black", "black"), strict=True):
        p += phono(m, x, z, y, mat)
    x, z = DC
    p.append(ports.turned("dc", [(ring(6.5), y), (ring(5.3), y + 0.6), (ring(5.1), y + 0.4), (ring(4.9), y - 9)], m["black"], x, z, False, True))
    p.append(geo.cylinder("dcpin", 1.05, y - 9, y - 0.5, "y", m["nickel"], (x, z), 12, 0.4))
    x, z = SWITCH
    p.append(geo.box("switchbed", (23.4, 1, 7), (x, y - 3, z - 3.5), m["black"], 0))
    p.append(geo.box("slider", (10.4, 4.4, 5.6), (x + 5.8, y - 0.2, z - 2.8), m["soft"], 0.5, 2))
    p.append(geo.cylinder("dot", 0.75, y + 1.9, y + 2.1, "y", m["white"], (x + 1.6, z), 10))
    p.append(geo.box("dotarm", (3.2, 3.6, 5.6), (x + 1.6, y + 0.15, z - 2.8), m["soft"], 0.3, 1))
    x, z = SLIDE
    p.append(geo.box("slidebed", (11.6, 1, 6.4), (x, y - 2, z - 3.2), m["black"], 0))
    p.append(geo.box("slideknob", (4.0, 4, 3.6), (x + 1.8, y - 0.4, z - 1.8), m["soft"], 0.3, 1))
    # name card in its clear holder
    x, z = CARD
    p.append(geo.box("holder", (41.6, 1.0, 15.7), (x, P - 0.4, z - 7.85), m["clear"], 0.2, 1))
    p.append(geo.decal("p_card", 37.6, 14.4, (x + 0.9, P + 0.14, z + 0.1), LEFT, UP, m["plate"], arts["card"][0]))
    p.append(geo.box("cardslit", (0.9, 0.2, 9.4), (x - 20.4, P + 0.06, z - 1.8), m["void"], 0))
    for n, x, z in (("serial", 149.9, 4.7), ("floppy", 100.1, 4.0), ("printer", 43.0, 4.2), ("channel", 10.1, 5.0), ("tv", -65.3, 6.6),
                    ("monitor", -84.4, 6.6), ("note", -101.4, 6.6), ("mains", -125.5, 6.2), ("power", -153.4, 6.6)):  # fmt: skip
        p.append(geo.decal("d_" + n, *case.size(arts, n), (x, P + 0.05, z), LEFT, UP, m["decal"], arts[n][0]))
    return p


def phono(m, x, z, y, mat):
    p = [geo.cylinder("rcaplate", 6.7, y - 3.4, y - 2.4, "y", m["nickel"], (x, z), 24)]
    c = [(ring(4.15), y - 2.6), (ring(4.15), y + 5.2), (ring(3.95), y + 5.6), (ring(3.55), y + 5.6), (ring(3.55), y + 0.2)]
    p.append(ports.turned("rca", c, m["steel"], x, z))
    p.append(ports.turned("sleeve", [(ring(3.55), y + 4.9), (ring(1.75), y + 4.9), (ring(1.65), y - 3)], m[mat], x, z, False, True))
    p.append(geo.cylinder("contact", 1.55, y - 3, y - 2.6, "y", m["void"], (x, z), 12))
    return p


def centronics(m, arts, y):
    """14-way Amphenol socket for the printer: plate, shell, two screws, two wire bails folded out."""
    x, z = CEN
    p = [geo.box("cenplate", (39.0, 1.2, 15.4), (x, y - 0.4, z - 7.7), m["nickel"], 0.3, 1)]
    p += [geo.cylinder("cenear", 4.85, y - 0.95, y + 0.15, "y", m["nickel"], (x + q * 16.9, z), 20) for q in (-1, 1)]
    w, h = 21.0, 9.4

    def d(a, b, r):
        return ports.rounded([(a / 2, b / 2), (-a / 2, b / 2), (-a / 2 + 3.0, -b / 2), (a / 2 - 3.0, -b / 2)], r, 2)

    s = [(d(w + 5.4, h + 4.0, 2.8), y), (d(w + 4.6, h + 3.4, 2.6), y + 1.6), (d(w + 2.4, h + 1.8, 2.4), y + 2.0), (d(w + 2.2, h + 1.6, 2.4), y + 7.4), (d(w, h, 2.0), y + 7.4), (d(w, h, 2.0), y + 0.5)]
    p.append(ports.turned("censhell", s, m["steel"], x, z))
    p.append(ports.plate("cenface", d(w, h, 2.0), x, z, y + 4.6, m["plate"], arts["cen"][0], (w, h)))
    for q in (-1, 1):
        sx = x + q * 17.4
        p.append(geo.cylinder("censcrew", 2.9, y + 0.4, y + 2.4, "y", m["nickel"], (sx, z), 14, 0.7))
        p += [geo.box("cross", (a, 0.2, b), (sx, y + 2.42, z - b / 2), m["void"], 0) for a, b in ((3.4, 0.8), (0.8, 3.4))]
        p += [geo.box("clip", (2.0, 4.0, 2.2), (x + q * 15.4, y + 1.8, z + e - 1.1), m["nickel"], 0.3, 1) for e in (5.0, -5.0)]
        # the bail turns on the two clips and hangs out to the side: a pointed pentagon of 0.9 mm wire
        a, b = x + q * 15.4, y + 3.4
        half = [(0, 0, 4.0), (6.4, 1.8, 3.7), (7.4, 2.1, 4.0), (13.0, 3.8, 6.8), (14.2, 4.1, 6.2), (19.3, 5.2, 1.5)]
        pts = [(a + q * u, b + v, z + w) for u, v, w in [*half, *((u, v, -w) for u, v, w in reversed(half))]]
        p.append(geo.tube("bail", pts, 0.5, m["nickel"], 6, 1))
    return p


# --- plugs, adaptor, leads: built with the port's face at y = 0, the plug pointing out along +y -----------------------


def phono_plug(m):
    """Moulded phono plug pushed home on its socket."""
    p = [ports.turned("rcaskirt", [(ring(4.9, 16), 3.4), (ring(5.0, 16), 9.0), (ring(4.6, 16), 9.4)], m["nickel"], cap1=True)]
    p.append(ports.turned("rcagrip", [(ring(5.4, 16), 7.4), (ring(5.6, 16), 9.0), (ring(5.6, 16), 20), (ring(4.4, 16), 23), (ring(2.7, 16), 32)], m["lead"], cap0=True, cap1=True))
    return [*p, *(geo.cylinder("rcarib", 5.95, 10.6 + 2.4 * i, 11.7 + 2.4 * i, "y", m["lead"], (0, 0), 16) for i in range(4))]


PHONO_END, DC_END = 32.0, 30.0


def dc_plug(m):
    p = [geo.cylinder("dcbarrel", 2.75, -8, 3, "y", m["nickel"], (0, 0), 14)]
    p.append(ports.turned("dcgrip", [(ring(4.7, 16), 1.6), (ring(4.9, 16), 2.4), (ring(4.9, 16), 15), (ring(3.8, 16), 18), (ring(2.6, 16), 30)], m["lead"], cap0=True, cap1=True))
    return p


ADAPTOR = (80.0, 114.0, 58.0)


def adaptor(m, arts):
    """TP-259 mains adaptor. Its plan follows the photos, 1 to 1.42; the absolute size and the height are estimates."""
    w, d, h = ADAPTOR

    def lp(i, z):
        return geo.xy(geo.rrect(w - 2 * i, d - 2 * i, max(4.5 - i * 0.4, 1), 4), z)

    loops = [lp(1.6, 1.6), lp(0.4, 2.6), lp(0, 4), lp(0, h / 2 - 0.4), lp(0.5, h / 2), lp(0, h / 2 + 0.4)]
    loops += [lp(i, h - a) for i, a in reversed(geo.edge_arc(3.0, 4))]
    p = [geo.loft("adaptor", loops, m["psu"])]
    p.append(geo.decal("p_psulabel", *case.size(arts, "psulabel"), (0, 4, h + 0.06), (1, 0, 0), (0, 1, 0), m["under"], arts["psulabel"][0]))
    p += [geo.cylinder("pad", 5, 0, 1.8, "z", m["rubber"], (x, y), 14) for x in (-31, 31) for y in (-46, 46)]
    # round mains cord at the head of the label, flat twin low-voltage lead at its foot
    p += [geo.cylinder("relief", 4.6 - 0.25 * i, d / 2 + 3 * i, d / 2 + 2 + 3 * i, "y", m["lead"], (0, 16), 12) for i in range(5)]
    p.append(geo.cylinder("relief", 2.9, d / 2 - 1, d / 2 + 15.4, "y", m["lead"], (0, 16), 10))
    p += [geo.box("relief", (11 - 0.7 * i, 2.0, 7 - 0.5 * i), (0, -d / 2 - 1 - 3 * i, 12.5 + 0.25 * i), m["lead"], 0.4, 1) for i in range(5)]
    p.append(geo.box("relief", (6.4, 16, 3.6), (0, -d / 2 - 7, 14.2), m["lead"], 0.4, 1))
    return p


def leads(m, pose, at_tv, at_psu):
    """`pose(v)` takes a point of the machine to the desk, `pose.parts(list)` a list of objects."""
    p = []
    # aerial lead: the modulator's phono socket to the aerial socket of the set
    x, z = RCA[0]
    p += pose.parts([geo.move(o, (x, P - 2.4, z)) for o in phono_plug(m)])
    s, t = pose((x, P - 2.4 + PHONO_END - 2, z)), pose((x, P + PHONO_END + 16, z - 2))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    p += [geo.move(o, (ax, ay, az)) for o in tv.coax_plug(m)]
    e, ty = ay + tv.PLUG_END - 2, at_tv[1]
    pts = [s, t, (x - 28, t[1] + 14, 18), (x - 74, t[1] + 12, 2.6), (-190, ty + 20, 2.4), (-206, ty + 120, 2.4), (-200, ty + 226, 2.4), (-168, ty + 286, 2.4), (-104, ty + 298, 2.6),
           (ax + 30, ty + 288, 16), (ax + 28, ty + 262, 46), (ax + 13, ty + 238, 65), (ax + 2, e + 9, az), (ax, e, az)]  # fmt: skip
    p.append(geo.tube("aerial", pts, 2.3, m["lead"], 8, 7))
    # 16 V lead of the adaptor
    x, z = DC
    p += pose.parts([geo.move(o, (x, P - 2.4, z)) for o in dc_plug(m)])
    s, t = pose((x, P - 2.4 + DC_END - 2, z)), pose((x, P + DC_END + 12, z - 3))
    _, d, _ = ADAPTOR
    qx, qy = at_psu[0], at_psu[1] + d / 2
    ey = at_psu[1] - d / 2 - 14
    pts = [s, t, (x - 18, t[1] + 4, 22), (x - 48, t[1] - 6, 3), (x - 82, t[1] - 9, 1.8), (-238, t[1] - 14, 1.8), (qx + 14, ey - 34, 1.8), (qx + 1, ey - 20, 8), (qx, ey - 6, 15), (qx, ey + 2, 16)]
    for q in (-1, 1):  # flat twin lead: two wires side by side
        side = []
        for i, v in enumerate(pts):
            f, g = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            ux, uy = g[0] - f[0], g[1] - f[1]
            ln = math.hypot(ux, uy) or 1.0
            side.append((v[0] - q * 1.35 * uy / ln, v[1] + q * 1.35 * ux / ln, v[2]))
        p.append(geo.tube("lowvolt", side, 1.5, m["lead"], 6, 4))
    # both mains cords over the rear of the desk
    p.append(geo.tube("mainslead", [(qx, qy + 14, 16), (qx - 1, qy + 34, 9), (qx - 6, qy + 70, 3.2), (qx + 4, qy + 190, 3.2), (qx + 8, 330, 3.2)], 3.0, m["lead"], 8, 8))
    c = tv.CORD
    p += [geo.move(o, at_tv) for o in tv.mains(m, [(c[0] + 3, c[1] + 26, 10), (c[0] + 14, c[1] + 60, 3.4), (c[0] + 12, 330 - at_tv[1], 3.4)])]
    return p
