"""Rear of the Xerox 6085 processor: five card plates, power supply, hinged rear cover, cable clamp.

Same frame as xdr6085_unit. Seen from behind, card C1 is at the left, so at +x. Heights come from the rear
photo with its perspective straightened by the known sizes of the connectors. Sources: xdr6085.sources.md.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from commodore import plate

from machines import xdr6085_unit as unit

FACE = 292.0  # plane of the card plates
COVER = 308.0  # outer face of the rear cover
SUPPLY = 256.0  # face of the power supply, behind the cover
Z0, Z1 = 62.0, 505.0  # card plates, bottom and top
CX, PITCH = 101.6, 30.0  # middle of C1, spacing
RIGHT, UP = (-1, 0, 0), (0, 0, 1)
XC = -36.0  # seam between C5 and the rear cover
XE = -unit.W / 2 + 3.4  # outer edge of the rear cover
SCREW = (490.0, 80.0)
SPOT = {"display": 444.0, "enet": 441.5, "floppy": 359.0, "keybd": 294.0, "comm": 187.0, "printer": 126.0, "busext": 137.0}
LABEL_Z = 247.0
OUTLET, INLET, NOTCH = (-98.0, 362.0), (-100.0, 314.0), 147.0


def card_x(i):
    """Middle of card C(i)."""
    return CX - PITCH * (i - 1)


def quad(m, arts, name, w, h, x, z, y):
    return plate(m, arts, name, w, h, (x, y, z), RIGHT, UP)


def print_(m, arts, name, h, x, z, y=FACE + 0.08, left=False):
    """See-through print by its height; `left`: x is the left edge as seen from behind."""
    rect, asp = arts[name]
    w = h * asp
    return geo.decal("d_" + name, w, h, (x - w / 2 if left else x, y, z), RIGHT, UP, m["decal"], rect)


# --- connectors, standing on end -------------------------------------------------------------

SIZES = {9: (16.3, 25.0), 15: (24.6, 33.3), 25: (38.3, 47.04), 37: (54.8, 63.5)}
FACES = {9: "de9", 15: "da15", 25: "db25", 37: "dc37"}


def dee(ln, w, x, z, r=1.8, seg=2):
    """D outline on end, its long side towards -x (to the right, seen from behind)."""
    out = []
    for px, pz in geo.rrect(w, ln, r, seg):
        k = 1 - (w / 2 + px) / w * 2 * 0.176 * w / ln
        out.append((x + px, z + pz * k))
    return out


def printed(m, arts, name, pts, x, z, y, w, ln):
    """Contact face sampling the print whose top row belongs at -x."""
    ob = geo.loft("contacts", [geo.xz(pts, y - 0.3), geo.xz(pts, y)], m["plate"], False, True)
    lay = pl.layer(ob.data, "art").data
    u0, v0, u1, v1 = arts[name][0]
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * ((c.z - z) / ln + 0.5), v0 + (v1 - v0) * ((x - c.x) / w + 0.5))
    return ob


def dsub(m, arts, x, z, n, male=False, y=FACE, posts=True, face=None):
    ln, span = SIZES[n]
    out = [geo.loft("rim", [geo.xz(dee(ln + 2.4, 10.4, x, z, 2.6), y + d) for d in (-0.2, 0.6)], m["zinc"], False, True)]
    if male:
        a, b = dee(ln + 0.9, 8.9, x, z, 2.2), dee(ln, 8.0, x, z, 1.8)
        out.append(geo.loft("shell", [geo.xz(a, y), geo.xz(a, y + 6), geo.xz(b, y + 6), geo.xz(b, y + 0.9)], m["steel"], False, False))
        out.append(geo.loft("dfloor", [geo.xz(b, y + 0.9), geo.xz(b, y + 1.0)], m["socket"], False, True))
        for j, c in enumerate(((n + 1) // 2, n // 2)):
            for i in range(c):
                at = (x - (0.5 - j) * 2.84, z + (i - (c - 1) / 2) * 2.77)
                out.append(geo.cylinder("pin", 0.52, y + 0.9, y + 5.4, "y", m["gold"], at, 5))
    else:
        a, b = dee(ln, 7.9, x, z), dee(ln - 0.9, 7.0, x, z, 1.4)
        out.append(geo.loft("shell", [geo.xz(a, y), geo.xz(a, y + 5.8), geo.xz(b, y + 5.8), geo.xz(b, y + 5.4)], m["steel"], False, False))
        out.append(printed(m, arts, face or FACES[n], b, x, z, y + 5.45, 7.0, ln - 0.9))
    for s in (-1, 1) if posts else ():
        c = (x, z + s * span / 2)
        out.append(geo.cylinder("lug", 4.4, y, y + 0.7, "y", m["zinc"], c, 14))
        out.append(geo.cylinder("jack", 2.7, y + 0.5, y + 5.6, "y", m["brass"], c, 6))
        out.append(geo.cylinder("bore", 1.25, y + 5.5, y + 5.66, "y", m["void"], c, 8))
    return out


def slide_latch(m, x, z):
    """Slide lock of the Ethernet transceiver connector: a sprung plate with two notched ears."""
    y = FACE
    out = [geo.box("latch", (13.4, 0.8, 43.6), (x, y + 0.5, z - 21.8), m["steel"], 0.3, 1)]
    for s in (-1, 1):
        out.append(geo.box("ear", (9.6, 5.4, 0.9), (x, y + 3.2, z + s * 21.3 - 0.45), m["steel"], 0))
        out.append(geo.cylinder("latchscrew", 2.9, y + 0.8, y + 2.2, "y", m["brass"], (x, z + s * 16.9), 14))
        slit = geo.box("slit", (4.8, 0.2, 0.7), (x, y + 2.2, z + s * 16.9 - 0.35), m["void"], 0)
        out.append(geo.move(slit, (0, 0, 0), (0, 35, 0), (x, 0, z + s * 16.9)))
    return out


def thumbscrew(m, arts, x, z, turn, y=FACE, r=7.4):
    """Black screw with a deep slot; the fine knurling round its edge is printed."""
    n = 30
    ring = lambda q, d: [geo.Vector((x + q * math.cos(2 * math.pi * i / n), y + d, z + q * math.sin(2 * math.pi * i / n))) for i in range(n)]  # noqa: E731
    side = geo.loft("knurl", [ring(r, 0), ring(r, 5.6)], m["plate"], False, False)
    geo.shade(side, math.radians(40))
    u0, v0, u1, v1 = arts["knurl"][0]
    lay = pl.layer(side.data, "art").data
    for p in side.data.polygons:
        a = [math.atan2(side.data.vertices[v].co.z - z, side.data.vertices[v].co.x - x) % (2 * math.pi) for v in p.vertices]
        for li, v, t in zip(p.loop_indices, p.vertices, a, strict=True):
            t = 2 * math.pi if t < 1e-3 and max(a) > 5 else t
            lay[li].uv = (u0 + (u1 - u0) * (side.data.vertices[v].co.y - y) / 5.6, v0 + (v1 - v0) * t / (2 * math.pi))
    head = geo.loft("thumb", [ring(r, 5.6), ring(r - 0.9, 6.4), ring(r - 1.6, 6.4), ring(r - 1.9, 5.4)], m["black"], False, True)
    geo.shade(head, math.radians(25))
    slit = geo.box("slit", (2 * r - 4.4, 0.4, 1.7), (x, y + 5.3, z - 0.85), m["zinc"], 0)
    geo.move(slit, (0, 0, 0), (0, turn, 0), (x, 0, z))
    return [side, head, slit]


def cards(m, arts):
    out, k = [], m["plum"]
    names = ("DCM", "MEB", "MPB", "IOP", "PCE")
    turns = (40, -35, 15, 50, -10, 25, 60, -50, 5, 35)
    holes = {1: [("display", 15)], 3: [("busext", 25)], 4: [("enet", 15), ("floppy", 37), ("keybd", 9), ("comm", 25), ("printer", 25)]}
    for i in range(1, 6):
        x = card_x(i)
        # plate with both long edges folded in, as a shallow tray
        w = PITCH - 1.9
        u = [(x - w / 2, FACE - 9), (x - w / 2, FACE - 0.6), (x - w / 2 + 0.6, FACE), (x + w / 2 - 0.6, FACE), (x + w / 2, FACE - 0.6), (x + w / 2, FACE - 9),
             (x + w / 2 - 1, FACE - 9), (x + w / 2 - 1, FACE - 1), (x - w / 2 + 1, FACE - 1), (x - w / 2 + 1, FACE - 9)]  # fmt: skip
        ob = geo.prism("card", u, "z", Z0, Z1, k)
        cutters = [geo.prism("s", dee(SIZES[n][0] - 1.6, 6.4, x, SPOT[c]), "y", FACE - 6, FACE + 6, None) for c, n in holes.get(i, ())]
        if cutters:
            geo.cut(ob, cutters, m["pit"])
        out.append(ob)
        for j, z in enumerate(SCREW):
            out += thumbscrew(m, arts, x, z, turns[2 * i - 2 + j])
        out.append(print_(m, arts, f"slot{i}", 10.3, x, 476.4))
        out.append(quad(m, arts, "card" + names[i - 1], 24.5, 34, x, LABEL_Z, FACE + 0.12))
        if i < 5:
            for s in range(7):
                h = (Z1 - Z0 - 8) / 7
                out.append(quad(m, arts, "fingers", 1.9, h, x - PITCH / 2, Z0 + 4 + h * (s + 0.5), FACE - 1.4))
    x = card_x(1)
    out += dsub(m, arts, x, SPOT["display"], 15, True)
    out.append(print_(m, arts, "display", 4.1, x, SPOT["display"] + 23.6))
    x = card_x(3)
    out += dsub(m, arts, x, SPOT["busext"], 25, face="d25edge")
    out.append(print_(m, arts, "busext", 8.6, x - 1, SPOT["busext"] + 33.4))
    x = card_x(4)
    out += slide_latch(m, x, SPOT["enet"]) + dsub(m, arts, x, SPOT["enet"], 15, y=FACE + 0.9, posts=False)
    out.append(print_(m, arts, "enet", 4.1, x - 4, SPOT["enet"] + 24.6))
    for c, n, h, up in (("floppy", 37, 4.6, 38.6), ("keybd", 9, 4.4, 19.6), ("comm", 25, 8.6, 32.0), ("printer", 25, 4.4, 30.4)):
        out += dsub(m, arts, x, SPOT[c], n)
        if c == "comm":
            out.append(print_(m, arts, c, h, x - 6.5, SPOT[c] + 32.8))
        elif c == "printer":  # beside the post, as the connectors stand almost end to end
            out.append(print_(m, arts, c, h, x + 0.5, SPOT[c] + up))
        else:
            out.append(print_(m, arts, c, h, x, SPOT[c] + up))
    return out


def frame(m):
    """Rear sheet round the cards and the supply, the vent strip on top, bright rails at both sides of the cards."""
    k, y = m["plum"], FACE - 10.0
    hw = unit.W / 2 - 4.0
    ob = geo.prism("rearsheet", geo.rrect(2 * hw, 528 - 58, 1, 1, 0, (528 + 58) / 2), "y", y - 1, y, k)
    geo.cut(ob, [geo.box("s", (149.0, 20, Z1 - Z0 - 4), (CX - 2 * PITCH, y, Z0 + 2), None, 0)], k)
    geo.cut(ob, [geo.box("s", (77, 20, 430), ((XC + XE) / 2 - 0.5, y, Z0 + 10), None, 0)], k)
    out = [ob, geo.box("fill_cards", (150, 1, Z1 - Z0), (CX - 2 * PITCH, y - 6, Z0), m["pit"], 0)]
    out.append(geo.box("fill_foot", (2 * hw, 1, 15), (0, FACE - 9.6, 49), m["pit"], 0))
    for x, top in ((CX + PITCH / 2 + 1.0, 471.0), (XC + 2.4, Z1 + 2)):
        out.append(geo.box("rail", (1.2, 12.5, top - Z0), (x, FACE - 5, Z0), m["steel"], 0))
    # vent strip: a turned-over flange with slanted slots
    x0, x1 = XC + 1.0, unit.W / 2 - 4.4
    v = geo.box("ventstrip", (x1 - x0, 11, 22), ((x0 + x1) / 2, FACE - 5.5, Z1 + 0.8), k, 0.4, 1)
    n, slots = 14, []
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        slots.append(geo.prism("s", [(x - 5.0, 509.5), (x - 1.2, 509.5), (x + 5.0, 523), (x + 1.2, 523)], "y", FACE - 8, FACE + 4, None))
    geo.cut(v, slots, m["pit"])
    return [*out, v]


def pinned(m, x, z, n, body):
    """Upright power socket: housing with n round wells in one column."""
    h = 7.0 * n + 3
    y = SUPPLY
    ob = geo.box("psocket", (10.6, 8, h), (x, y + 3.6, z - h / 2), body, 0.6, 1)
    out = [ob]
    for i in range(n):
        c = (x, z + (i - (n - 1) / 2) * 7.0)
        out.append(geo.cylinder("pwell", 2.5, y + 7.5, y + 7.72, "y", m["void"], c, 8))
        out.append(geo.cylinder("ppin", 1.0, y + 7.6, y + 7.9, "y", m["gold"], c, 6))
    return out


def iec(w, h, c, x, z):
    p = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)]
    return [(x + a, z + b) for a, b in p]


def coupler(m, x, z, female):
    """IEC 60320: C13 outlet (`female`) or C14 inlet on its flange."""
    y = SUPPLY
    fl = geo.prism("flange", geo.rrect(35, 29, 2, 2, x, z), "y", y, y + 2.4, m["socket"], 0.4, 1)
    body = geo.prism("well", iec(31, 24.6, 6, x, z), "y", y - 14, y + 1.6, m["socket"])
    pts = iec(29, 22, 5.6, x, z) if female else iec(24.4, 16.6, 4.4, x, z)
    out = [fl, body]
    for ob in (fl, body):
        geo.cut(ob, [geo.prism("s", pts, "y", y - 12, y + 9, None, 0.8, 1)], m["pit"])
    if female:
        t = geo.prism("tongue", iec(23.6, 15.8, 4.2, x, z), "y", y - 12.5, y + 1.6, m["socket"], 0.6, 1)
        geo.cut(t, [geo.box("s", (2.4, 14, 5.4), (x + a, y, z + b - 2.7), None, 0) for a, b in ((-7, -2), (7, -2), (0, 2))], m["pit"])
        out.append(t)
    else:
        for a, b in ((-7, -2), (7, -2), (0, 2)):
            out.append(geo.box("blade", (2.0, 13, 4.0), (x + a, y - 6, z + b - 2), m["steel"], 0.3, 1))
    return out


def supply(m, arts):
    """What the rear cover hides: type strip beside C5, then the face of the power supply."""
    y = SUPPLY
    out = [geo.box("typeplate", (30.5, 1.2, 440), (XC - 16.0, FACE - 13, Z0), m["plum"], 0),
           quad(m, arts, "type", 30, 118, XC - 16.0, 304, FACE - 12.3),
           geo.box("typerail", (1.2, FACE - 13 - y + 7, 440), (XC - 32.2, (FACE - 13 + y - 7) / 2, Z0), m["steel"], 0)]  # fmt: skip
    x0, x1 = XE + 2.4, XC - 33.0
    xm, w = (x0 + x1) / 2, x1 - x0
    out.append(geo.box("psuface", (w, 1.2, 222), (xm, y - 0.6, 281), m["zinc"], 0))
    out.append(geo.box("psublank", (w, 1.2, 217), (xm, y - 0.6, Z0 + 2), m["plum"], 0))
    out.append(geo.box("fill_supply", (w, 1, 430), (xm, y - 8, Z0 + 4), m["pit"], 0))
    out += pinned(m, x1 - 8, 482, 4, m["white"]) + pinned(m, x1 - 8, 432, 6, m["redrib"])
    vents = [geo.cylinder("s", 2.2, y - 6, y + 6, "y", None, (x0 + 5 + 7.4 * i, 400 + 9.0 * j + 4.5 * (i % 2)), 6) for i in range(4) for j in range(5)]
    face = next(o for o in out if o.name.startswith("psuface"))
    geo.cut(face, vents, m["pit"])
    ox, oz = OUTLET
    ix, iz = INLET
    out += coupler(m, ox + 4, oz, True) + coupler(m, ix + 6, iz, False)
    out += [geo.cylinder("fuse", 5.4, y, y + 4, "y", m["black"], (x1 - 7, 388), 16, 0.5), geo.cylinder("fusecap", 4.0, y + 3.8, y + 4.8, "y", m["zinc"], (x1 - 7, 388), 14, 0.3),
            geo.box("fuseslit", (5, 0.3, 1.1), (x1 - 7, y + 4.8, 387.5), m["void"], 0)]  # fmt: skip
    out += [geo.box("vswitch", (10, 5, 17), (x1 - 5.8, y + 1.5, 285), m["red"], 0.5, 1), print_(m, arts, "v115", 3.0, x1 - 5.8, 296, y + 4.1)]
    out.append(quad(m, arts, "supply", 26, 54, x1 - 14, 246, y + 0.4))
    return out


def rear_cover(m, arts):
    """Hinged cover of the supply. From behind: a closed block of raised ribs over a moulded pocket at the left,
    open louvres with a cross bar at the right, two raised panels below, two tabs on top."""
    k, y0, y1 = m["cover"], FACE - 6.0, COVER
    yb = y1 - 2.4  # the ground that ribs, louvres and panels stand on
    x0, x1 = XE, XC - 0.6  # right and left edge as seen from behind
    z0, z1 = 60.0, 527.0
    lz0, lz1, wz = 370.0, 486.0, 430.0  # louvres; top of the pocket
    xm, w, split = (x0 + x1) / 2, x1 - x0, x1 - 44.0  # inner edge of the pocket
    body = geo.box("rcover", (w, yb - y0, z1 - z0), (xm, (y0 + yb) / 2, z0), k, 1.2, 2)
    geo.cut(body, [geo.box("s", (w - 5, yb - y0, z1 - z0 - 5), (xm, (y0 + yb) / 2 - 2.5, z0 + 2.5), None, 0)], k)
    geo.cut(body, [geo.box("s", (split - x0 - 3, 40, lz1 - lz0), ((x0 + split) / 2 + 0.5, y1, lz0), None, 0)], k)
    geo.cut(body, [geo.box("s", (x1 - split - 3.4, 40, wz - lz0), ((x1 + split) / 2 - 0.2, y1, lz0), None, 0)], k)
    notch = geo.box("s", (30, 60, 26), (x1, y1 - 10, NOTCH - 13), None, 0.8, 1)
    geo.cut(body, [notch], m["pit"])
    out = [body]
    # closed block: six broad ribs with narrow grooves
    p = (x1 - split) / 6
    out += [geo.box("rib", (p - 1.9, 3.4, lz1 - wz + 4), (x1 - p * (i + 0.5), yb + 0.9, wz - 1), k, 0.5, 1) for i in range(6)]
    # louvres: slats as wide as the gaps, the cross bar set back between them
    q = (split - x0 - 1.5) / 4
    out += [geo.box("fin", (q * 0.52, 15.0, lz1 - lz0 + 4), (split - q * (i + 0.5), y1 - 7.5, lz0 - 2), k, 0.5, 1) for i in range(4)]
    out.append(geo.box("crossbar", (split - x0 - 2, 5, 21), ((x0 + split) / 2, y1 - 6.5, wz - 1), k, 0))
    out.append(geo.box("fill_louvre", (split - x0 - 2, 1.0, lz1 - lz0), ((x0 + split) / 2, y0 - 6, lz0), m["pit"], 0))
    # pocket: back wall with an opening left free beside C5, slanted right wall, sloping floor, lintel
    yp = FACE - 11.6  # just clear of the type strip
    out.append(geo.box("pocketback", (x1 - 9 - split - 11, 1.2, wz - lz0 + 4), ((x1 - 9 + split + 11) / 2, yp, lz0), k, 0))
    out.append(geo.prism("pocketwall", [(split + 0.4, yb + 0.2), (split + 2.4, yb + 0.2), (split + 13, yp), (split + 11, yp)], "z", lz0 - 1, wz + 1, k))
    out.append(geo.prism("pocketfloor", [(yb - 0.4, lz0 - 1.4), (yb - 0.4, lz0 + 0.4), (yp, lz0 + 12), (yp, lz0 + 9)], "x", split + 1, x1 - 1.6, k))
    out.append(geo.prism("lintel", [(yb - 1, wz - 0.2), (yb - 1, wz + 1.6), (yp, wz + 1.6), (yp, wz - 0.2)], "x", split + 1, x1 - 1.6, k))
    # two raised panels, a groove 5 mm wide between them
    for a, b in ((split + 2.5, x1 - 2.4), (x0 + 2.4, split - 2.5)):
        pan = geo.box("panel", (b - a, 4.4, lz0 - z0 - 8.5), ((a + b) / 2, y1 - 2.2, z0 + 3.5), k, 1.9, 2)
        if b > split + 3:
            geo.cut(pan, [geo.box("s", (30, 60, 26), (x1, y1 - 10, NOTCH - 13), None, 0.8, 1)], m["pit"])
        out.append(pan)
    # squeeze tabs with their arrows
    for s, name in ((1, "arr_r"), (-1, "arr_l")):
        x = (x0 + x1) / 2 + s * 17.5
        out.append(geo.box("tabgap", (32.6, 1.2, 25.6), (x, y1 - 2.7, 494.2), m["seam"], 0))
        out.append(geo.box("tab", (30.6, 4.4, 23.6), (x, y1 - 0.2, 495.2), k, 1.0, 2))
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, 15, 15 / asp, (x, y1 + 2.08, 507), RIGHT, UP, m["decal"], rect))
    return out


def clamp(m, arts):
    """Cable retaining bar across the foot, and the finned intake retainer under it."""
    k, w = m["brown"], unit.W - 6.0
    bar = geo.box("clamp", (w, 13, 25), (0, COVER - 8.5, 31), k, 1.2, 2)
    geo.cut(bar, [geo.box("s", (w - 34, 3, 1.4), (-12, COVER - 2, z), None, 0) for z in (38, 49)], m["seam"])
    out = [bar, *thumbscrew(m, arts, w / 2 - 12, 43.5, 30, COVER - 2.2, 6.6)]
    out.append(geo.box("intakebar", (w, 9, 16), (0, COVER - 10, 13.2), k, 0.6, 1))
    fins = [geo.box("ifin", (1.6, 3, 11.6), (-w / 2 + 20 + (w - 40) * i / 35, COVER - 4.6, 15.4), k, 0) for i in range(36)]
    out.append(geo.join(fins, "ifins"))
    for s in (-1, 1):
        x = s * (w / 2 - 9)
        out += [geo.cylinder("iscrew", 3.6, COVER - 6, COVER - 3.4, "y", m["black"], (x, 21.2), 14), geo.box("islit", (5, 0.3, 0.9), (x, COVER - 3.4, 20.8), m["void"], 0)]
    return out


# --- plugs of the desk cables --------------------------------------------------------------------


def angled_hood(m, x, z, n, y=FACE):
    """Hood of a data cable: a flat box over the shell, two thumbscrews, the cord leaving downwards.
    Returns the parts and the point where the cord starts."""
    ln, span = SIZES[n]
    a, b = z - span / 2 - 6.0, z + span / 2 + 6.0
    prof = [(y + 6.0, a), (y + 6.0, b), (y + 16, b), (y + 25, b - 14), (y + 25, a - 3), (y + 14, a - 5)]
    out = [geo.prism("hood", prof, "x", x - 7.6, x + 7.6, m["hood"], 1.6, 2)]
    for s in (-1, 1):
        out.append(geo.cylinder("hoodscrew", 2.6, y + 4.6, y + (20 if s > 0 else 28), "y", m["zinc"], (x, z + s * span / 2), 10))
    out.append(geo.move(geo.cylinder("relief", 4.6, a - 17, a + 2, "z", m["cable"], (x, y + 19.4), 12), (0, 0, 0)))
    return out, (x, y + 19.4, a - 16)


def mains_plug(m, x, z, y=SUPPLY + 1.6):
    """Right-angled appliance plug, seated; the cord leaves downwards."""
    out = [geo.prism("mplug", iec(27, 21, 5, x, z), "y", y + 0.6, y + 22, m["cord"], 1.6, 1), geo.box("mneck", (14, 13, 16), (x, y + 14, z - 23), m["cord"], 2.0, 1)]
    return out, (x, y + 14, z - 22)


def far_filling(mat):
    """Far bake only: a dark ground in the pocket and behind the louvres, where the bake's rays would end too early."""
    x0, x1 = XE + 2, XC - 2
    return [geo.box("l", (x1 - x0, 1.0, 116), ((x0 + x1) / 2, FACE - 4.4, 370), mat, 0)]


def far(mat):
    w = XC - XE
    out = [geo.box("f", (w, 20, 466), ((XC + XE) / 2, COVER - 10, 60), mat, 0)]
    out.append(geo.box("f", (unit.W - 6, 13, 25), (0, COVER - 8.5, 31), mat, 0))
    return out


def swatch(parts, arts, m):
    cbm.swatch(parts, arts["swatch"], m["plate"])
