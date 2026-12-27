"""The mouldings of the ImageWriter: top cover, carrier cover, paper cover, clear lid and paper rest, control panel, platen knob, release lever.
All of it stands in the case frame of imagewriter_layout.py."""

import math

import bits
import geo
from machines import imagewriter_layout as lay
from parts import mark

X0, X1 = lay.SEAM_L + 0.45, lay.SEAM_R - 0.45


def slab(m, name, x0, x1, y0, y1, z0, z1, mat="case", r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m[mat] if mat else None, r, seg)


def hole(x0, x1, y0, y1, z0, z1, r=0.0):
    return slab(None, "c", x0, x1, y0, y1, z0, z1, None, r)


def top_cover(m, arts):
    """One moulding: front, both sides with the parts that rise beside the covers, rear with the air slots."""
    c, a, b = m["case"], *lay.CH
    ob = geo.box("top", (lay.W, lay.D, lay.H - 2), (lay.W / 2, lay.D / 2, 2), c, 2.0, 3)
    inner = [(2.5, 0), (282.5, 0), (282.5, 107.5), (15, 107.5), (15, 57), (2.5, 57)]
    geo.cut(ob, [geo.prism("c", inner, "x", 2.5, lay.W - 2.5, None)], c)
    geo.cut(ob, [hole(lay.SEAM_L, lay.SEAM_R, -3, 271, lay.SPLIT - 0.8, 130)], c)
    ledge = [(265, 99), (271, 99), (287, 96.5), (287, 130), (265, 130)]
    geo.cut(ob, [geo.prism("c", ledge, "x", a + 2.5, b, None)], c)
    lip = [(-3, lay.LIP[0]), (0, lay.LIP[0]), (1.4, lay.LIP[0] - 0.5), (lay.BAND, lay.LIP[1]), (lay.BAND, 90), (-3, 90)]
    geo.cut(ob, [geo.prism("c", lip, "x", 31.2, lay.CH[1], None)], c)
    for x in (lay.SEAM_L, lay.SEAM_R):  # the joints drawn down the front
        geo.cut(ob, [hole(x - 0.35, x + 0.35, -1, 1.0, -1, 130)], m["dark"])
    x, y, w, d, *_ = lay.PANEL
    geo.cut(ob, [hole(x, x + w, y, y + d, 90, 130, 0.8)], c)
    x, z, s = lay.BADGE
    geo.cut(ob, [geo.prism("c", geo.rrect(s, s, 0.8, 2, x, z), "y", -2, 1.8, None)], c)
    y, z, r, _ = lay.KNOB
    geo.cut(ob, [geo.cylinder("c", r + 2.6, 390, 402, "x", None, (y, z), 40)], m["dark"])
    geo.cut(ob, [hole(lay.ZONE[0], lay.ZONE[1], 270, 290, 0, lay.ZONE[2])], c)
    x0, x1, n, z0, z1 = lay.VENT
    slots = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        low = z1 - 15 if i in lay.SHORT_VENTS else z0
        slots.append(hole(x - 1.6, x + 1.6, 278, 290, low, z1))
    geo.cut(ob, slots, m["dark"])
    out = [ob, mark(m, arts, "badge", 13.4, (lay.BADGE[0] + 0.1, 1.72, lay.BADGE[1] - 0.2))]
    # the walls that the covers rest on
    out += [slab(m, "topwall", lay.SEAM_L - 2.5, lay.SEAM_L - 0.05, 15.2, 270.8, 50, 107.4), slab(m, "topwall", lay.SEAM_R + 0.05, lay.SEAM_R + 2.5, 15.2, 270.8, 98.6, 107.4)]
    out.append(slab(m, "topwall", lay.SEAM_L, lay.SEAM_R, 271, 273, 62, 97.4))
    out.append(slab(m, "fill_back", 40, 340, 277.6, 278.2, 45, 84, "dark"))
    return out


def carrier_cover(m):
    """The front cover: it lifts at its front edge and slides forward. The clear lid is hinged to it."""
    a, b = lay.CH
    y1 = lay.JOINT - 0.25
    ob = slab(m, "cc", X0, X1, 0, y1, lay.SPLIT, lay.H, r=1.5, seg=3)
    ch = [(-5, 80), (lay.BAND, 80), (lay.BAND, 95.0), (lay.BAND + 1.2, 96.2), (72, lay.FLOOR), (200, lay.FLOOR), (200, 130), (-5, 130)]
    geo.cut(ob, [geo.prism("c", ch, "x", a, b, None)], m["case"])
    under = [(15, 80), (15, 92.8), (73, 95), (y1 - 2.5, 95), (y1 - 2.5, 80)]
    geo.cut(ob, [geo.prism("c", under, "x", X0 + 2.5, X1 - 2.5, None)], m["case"])
    geo.cut(ob, [hole(X0 + 2.5, a - 2.5, 3, y1 - 2.5, 80, 107.5), hole(b + 2.5, X1 - 2.5, 3, y1 - 2.5, 80, 107.5)], m["case"])
    x0, x1, w0, w1 = lay.WINDOW
    geo.cut(ob, [hole(x0, x1, w0, w1, 85, 110, 0)], m["case"])
    x0, x1, w0, w1 = lay.LEVER
    geo.cut(ob, [hole(x0, x1, w0, w1, 80, 120)], m["case"])
    out = [ob]
    for x in lay.RIBS:
        foot = [(x + dx, y, z) for dx, y, z in ((-0.9, lay.BAND + 1.5, 96.18), (0.9, lay.BAND + 1.5, 96.18), (0.9, 70.6, lay.FLOOR - 0.04), (-0.9, 70.6, lay.FLOOR - 0.04))]
        ridge = [(x + dx, y, z + 0.65) for dx, y, z in ((-0.3, lay.BAND + 2.1, 96.2), (0.3, lay.BAND + 2.1, 96.2), (0.3, 70.0, lay.FLOOR), (-0.3, 70.0, lay.FLOOR))]
        out.append(geo.loft("cc_rib", [[geo.Vector(p) for p in foot], [geo.Vector(p) for p in ridge]], m["case"], cap0=False))
    # catch for the magnetic switch that notes a missing cover
    out.append(slab(m, "cc_tab", 44, 54, 17, 19, 84, 93))
    return out


def paper_cover(m):
    a, b = lay.CH[0] + 2, lay.CH[1]
    y0, y1 = lay.JOINT + 0.25, lay.REAR
    ob = slab(m, "pc", X0, X1, y0, y1, 88, lay.H, r=1.0, seg=2)
    geo.cut(ob, [geo.prism("c", [(100, lay.FLOOR), (300, lay.FLOOR), (300, 130), (100, 130)], "x", a, b, None)], m["case"])
    geo.cut(ob, [hole(X0 + 2.5, X1 - 2.5, y0 + 2.5, y1 - 2.5, 80, 95.3)], m["case"])
    x0, x1, y = lay.SLOT
    geo.cut(ob, [hole(x0, x1, 180, y, 80, 120)], m["case"])
    geo.cut(ob, [hole(a + 10, b - 8, 236, 280, 80, 97.3)], m["case"])  # thinner there: the fan-fold paper comes in under the rear edge
    geo.cut(ob, [hole(a + 10, b - 8, 262.4, 280, 80, 120)], m["case"])
    return [ob]


def rest(m):
    """Clear ribbed sheet over the rear covers, its front edge drawn down into twelve fingers that turn the paper back."""
    x0, x1, (y0, y1, z0, z1) = lay.CH[0] + 2.9, lay.CH[1] - 0.9, lay.REST
    out = [slab(m, "rest", x0, x1, y0, y1, z0, z1, "clear", 0.5, 1)]
    out += [slab(m, "rest_side", x, x + 1.4, y0, lay.REAR - 1, lay.FLOOR + 0.1, z0, "clear") for x in (x0, x1 - 1.4)]
    for i, x in enumerate(lay.REST_RIBS):
        out.append(slab(m, "rest_rib", x - 0.45, x + 0.45, 186 if i < 2 else y0 + 2, y1 - 1, z1, z1 + 0.8, "clear"))
    outer = [(158, z1 + 0.8), (154, z1 + 0.6), (151, z1 - 0.8), (149.2, z1 - 3.4), (148.6, z1 - 7.5), (148.4, z1 - 14)]
    inner = [(149.8, z1 - 14), (150.4, z1 - 7.8), (151.6, z1 - 4.4), (153.6, z1 - 2.2), (158, z1 - 1.4)]
    for x in lay.FINGERS:
        out.append(geo.prism("rest_finger", outer + inner, "x", x - 0.8, x + 0.8, m["clear"]))
    return out


def lid(m):
    """The clear lid over the carrier, hinged at its front edge."""
    x0, x1, (y0, y1, z0, z1) = lay.CH[0] + 0.7, lay.CH[1] - 0.7, lay.LID
    f = lay.FLOOR + 0.35
    prof = [(y0, f), (y0 + 10, f), (y0 + 10, z0), (y1, z0), (y1, z1), (y0 + 9, z1), (y0 + 8, 104.4), (y0 + 3, 104.4), (y0, 102.6)]
    out = [geo.prism("lid", prof, "x", x0, x1, m["clear"], 0.35, 1)]
    out += [slab(m, "lid_side", x, x + 1.4, y0 + 10, y1, f, z0, "clear") for x in (x0, x1 - 1.4)]
    out += [geo.cylinder("lid_pin", 1.5, p, p + 5, "x", m["ivory"], (y0 + 3.4, 101.4), 12) for p in (x0 + 0.02, x1 - 5.02)]
    return out


def tilt(ob):
    """From the flat frame of the control panel, origin at its left front corner on the surface, to its place."""
    x, y, _, _, z, fall = lay.PANEL
    return geo.move(ob, (x, y, z), (-fall, 0, 0))


def panel_print(m, arts, w, long):
    """The print as one sheet with openings where the buttons and lamps come through."""
    gaps = [(u - (bw + 1.3) / 2 / w, u + (bw + 1.3) / 2 / w, v - (bd + 1.5) / 2 / long, v + (bd + 1.5) / 2 / long) for u, v, bw, bd, _ in lay.BUTTONS.values()]
    gaps += [(u - (lay.LENS[0] + 0.8) / 2 / w, u + (lay.LENS[0] + 0.8) / 2 / w, v - (lay.LENS[1] + 0.8) / 2 / long, v + (lay.LENS[1] + 0.8) / 2 / long) for u, v in lay.LAMPS.values()]
    us, vs = sorted({0.01, 0.99, *(q for g in gaps for q in g[:2])}), sorted({0.0, 1.0, *(q for g in gaps for q in g[2:])})
    (a, b, c, d), _ = arts["panel"]
    k = bits.Kit({})
    for v0, v1 in zip(vs, vs[1:], strict=False):
        for u0, u1 in zip(us, us[1:], strict=False):
            u, v = (u0 + u1) / 2, (v0 + v1) / 2
            if any(g[0] < u < g[1] and g[2] < v < g[3] for g in gaps):
                continue
            pts = [(u0 * w, v0 * long, 0.06), (u1 * w, v0 * long, 0.06), (u1 * w, v1 * long, 0.06), (u0 * w, v1 * long, 0.06)]
            k.quad(pts, (a + (c - a) * u0, b + (d - b) * v0, a + (c - a) * u1, b + (d - b) * v1))
    return k.make("d_panel", m["decal"])


def control_panel(m, arts):
    """The sunken plate; the buttons and lamps are returned by name."""
    w, d = lay.PANEL[2], lay.PANEL[3]
    x, y = lay.PANEL[:2]
    long = d / math.cos(math.radians(lay.PANEL[5]))
    plate = geo.box("pan", (w - 0.3, long - 0.4, 2), (w / 2, long / 2, -2), m["case"], 0)
    holes, buttons, lamps = [], {}, {}
    for n, (u, v, bw, bd, bh) in lay.BUTTONS.items():
        holes.append(geo.box("c", (bw + 1.3, bd + 1.5, 6), (u * w, v * long, -4), None, 0))
        b = geo.hull("btn_" + n, *[[(u * w + sx * (bw / 2 - q), v * long + sy * (bd / 2 - q), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                                   for z, q in ((-1.6, 0), (bh, 0.35))], m["case"], 0.5, 2)  # fmt: skip
        buttons[n] = [b]
    lens = lay.LENS
    for n, (u, v) in lay.LAMPS.items():
        holes.append(geo.box("c", (lens[0] + 0.8, lens[1] + 0.8, 6), (u * w, v * long, -4), None, 0))
        lamps[n] = [geo.box("lens_" + n, (*lens, 1.9), (u * w, v * long, -1.4), m["lens_" + n], 0.3, 1)]
    geo.cut(plate, holes, m["dark"])
    out = [plate, geo.box("pan_back", (w - 1, long - 1, 0.8), (w / 2, long / 2, -6.4), m["dark"], 0)]
    out.append(panel_print(m, arts, w, long))
    for o in [*out, *(b for bs in (*buttons.values(), *lamps.values()) for b in bs)]:
        tilt(o)
    t = 0.9  # side walls of the well
    out += [slab(m, "pan_wall", x - 0.9, x + t - 0.9, y, y + d, 96.5, 107.7), slab(m, "pan_wall", x + w, x + w + t, y, y + d, 96.5, 107.7),
            slab(m, "pan_wall", x, x + w, y + d, y + d + t, 94, 107.7)]  # fmt: skip
    return out, buttons, lamps


def spot(u, v, h=0.0):
    """Where a point (u, v) of the control panel lies in the case frame, h above it."""
    x, y, w, d, z, fall = lay.PANEL
    f = math.radians(fall)
    return (x + u * w, y + v * d + h * math.sin(f), z - v * d * math.tan(f) + h * math.cos(f))


def knob(m):
    y, z, r, out = lay.KNOB
    ob = geo.cylinder("knob", r, lay.W - 1.0, lay.W + out, "x", m["case"], (y, z), 56)
    geo.bevel(ob, 1.6, 3, 40)
    return [ob, geo.cylinder("knob_hub", 8, lay.W - 2.6, lay.W - 0.9, "x", m["dark"], (y, z), 20)]


def lever(m):
    """Release lever, back for pin feed, forward for friction. Modelled at the back: fan-fold paper is loaded."""
    x0, x1, _, y1 = lay.LEVER
    x = (x0 + x1) / 2
    ob = slab(m, "lever", x - 2.3, x + 2.3, y1 - 11, y1 - 2.2, 92, 114.6, r=0.7)
    y, z = lay.LEVER_PIVOT
    arm = [(y - 4, z - 4), (y + 4, z - 4), (y1 - 4, 92.5), (y1 - 9.5, 92.5)]
    return [ob, geo.prism("lever_arm", arm, "x", x - 0.9, x + 0.9, m["steel"])]
