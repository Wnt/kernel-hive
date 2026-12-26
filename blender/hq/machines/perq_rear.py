"""Rear of the PERQ 1A cabinet: moulding with fan and cable openings, fans, backplane connectors, mains plate, plugs.

Same frame as perq_case. `u` is measured from the left edge as seen from behind, so x = 181 - u. Sources: perq.sources.md.
"""

import math

import geo
import pipeline as pl
from commodore import plate
from parts import mark

from machines import perq_art as print_art
from machines import perq_case as case
from machines import perq_live as live

D, H, W = case.D, case.H, case.W
RIGHT, UP = (-1, 0, 0), (0, 0, 1)
BOARD = 588.0  # rear face of the backplane
INLET = 634.0  # face of the mains plate
FANS = ((68.0, 604.0), (-59.0, 604.0))
CABLES = (127.0, -12.0, 50.0, 160.0)  # opening for the cables: x left and right as seen from behind, z low and high
MAINS = (-56.0, -135.0, 68.0, 119.0)
X0, Z0 = 166.0, 188.0  # corner of the printed field of the board, top left as seen from behind
SIZES = {9: (16.3, 25.0), 15: (24.6, 33.3), 25: (38.3, 47.04), 37: (54.8, 63.5), 50: (52.4, 61.1)}
FACES = {9: "de9", 15: "da15", 25: "db25", 37: "dc37", 50: "dd50"}
WIDE = {50: 2.9}  # three rows of contacts: the shell is that much wider


def spot(name):
    x, y = print_art.SPOT[name]
    return X0 - x, Z0 - y


def rear_panel(m, arts):
    b = m["brown"]
    upper, lower, out = case.moulding(m)
    for x, z in FANS:  # drawn for a front at y 0; the whole panel is turned round below
        geo.cut(upper, [geo.cylinder("s", 56, -5, 9, "y", None, (-x, z), 72)], b)
    for a, c, za, zb in (CABLES, MAINS):
        geo.cut(lower, [geo.prism("s", geo.rrect(a - c, zb - za, 2, 2, -(a + c) / 2, (za + zb) / 2), "y", -5, 9, None)], b)
    out += [upper, lower]
    ys, zs = case.T - 3.8, (case.UP + case.LOW) / 2 + 0.4
    for name, h, u, up in (("hint_l", 7.8, 53.0, 0), ("hint_m", 4.4, 127.0, 3.0), ("warning", 14.0, 199.0, 0), ("hint_r", 11.2, 316.0, 0)):
        out.append(mark(m, arts, name, h, (case.fx(u), ys, zs + up), (1, 0, 0), UP))
    for u in (18.0, 344.0):
        out += case.screw(m, case.fx(u), zs, ys + 0.1)
    return [geo.move(ob, (0, D, 0), (0, 0, 180)) for ob in out]


def fan(m, x, z, y):
    """Axial fan of the 120 mm class behind the hole of its plate, with a wire guard on the outside, looking to the rear."""
    k = m["black"]
    ring = geo.prism("fanframe", geo.rrect(117, 117, 5, 2, x, z), "y", y - 32, y - 1.7, k)
    geo.cut(ring, [geo.cylinder("s", 54, y - 40, y + 9, "y", None, (x, z), 56)], k)
    out = [ring, geo.cylinder("fanback", 56, y - 31, y - 29, "y", m["void"], (x, z), 12)]

    def on(r, a, d):
        return geo.Vector((x + r * math.cos(a), y + d, z + r * math.sin(a)))

    def circle(r, d, n=48):
        return [on(r, 2 * math.pi * i / n, d) for i in range(n)]

    out.append(geo.loft("fanhub", [circle(r, d) for r, d in ((25.5, -28), (25.5, -8), (24.5, -7), (13.2, -7))], m["fan"], False, False))
    out.append(geo.cylinder("fancap", 13.4, y - 7, y - 5.8, "y", k, (x, z), 32))
    # the rotor's edge: bright flashes round the hub, thin at both ends, swept nearly along the rim, and dark gaps between them on the hub
    for name, mat, r0, r1, sweep, half, d, n in (("flash", "zinc", 24.6, 32.0, -0.36, 0.045, -7.4, 22), ("gap", "iron", 18.6, 25.4, -0.42, 0.03, -6.9, 22)):
        for i in range(n):
            a = 2 * math.pi * i / n
            q = [on(r0, a, d), on((r0 + r1) / 2, a + sweep / 2 - half, d), on(r1, a + sweep, d), on((r0 + r1) / 2, a + sweep / 2 + half, d)]
            out.append(geo.face(name, q, (0, 1, 0), m[mat]))
    for i in range(5):  # blades, pitched
        bl = geo.prism("blade", [(-9.0, 0), (9.0, 0), (13.0, 20), (-13.0, 21)], "y", -0.7, 0.7, m["iron"])
        geo.move(bl, (0, 0, 32), (0, 0, 32))
        geo.move(bl, (0, 0, 0), (0, 72 * i, 0))
        out.append(geo.move(bl, (x, y - 18, z)))
    wires = []
    for r in (20.0, 37.0, 45.0, 54.0):
        n = 40
        loops = []
        for i in range(n):
            c, s = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)
            q = [(r + 1.05 * math.cos(t), 1.05 * math.sin(t)) for t in (0.5, 2.6, 4.7)]
            loops.append([geo.Vector((x + c * a, y + 3.4 + e, z + s * a)) for a, e in q])
        wires.append(geo.loft("wire", loops, m["wire"], False, False, True))
    e = 58.5
    for sx in (-1, 1):
        wires.append(geo.box("wire", (1.9, 1.9, 2 * e), (x + sx * e, y + 1.0, z - e), m["wire"], 0))
        wires.append(geo.box("wire", (2 * e, 1.9, 1.9), (x, y + 1.0, z + sx * e - 0.95), m["wire"], 0))
        for sz in (-1, 1):
            wires.append(geo.tube("wire", [(x + sx * 14, y + 4.4, z + sz * 14), (x + sx * 38, y + 4.4, z + sz * 38), (x + sx * 52.5, y + 1.4, z + sz * 52.5)], 1.05, m["wire"], 4, 1))
            out.append(geo.cylinder("fanscrew", 3.6, y + 0.2, y + 4.0, "y", m["steel"], (x + sx * 52.5, z + sz * 52.5), 14, 0.6))
    out.append(geo.join(wires, "guard"))
    return out


# --- connectors ----------------------------------------------------------------------------------


def dee(ln, w, x, z, r=1.8, seg=2):
    """D outline on end, its long side towards -x (to the right, seen from behind)."""
    out = []
    for px, pz in geo.rrect(w, ln, r, seg):
        k = 1 - (w / 2 + px) / w * 2 * 0.176 * w / ln
        out.append((x + px, z + pz * k))
    return out


def dsub(m, arts, name, n, tone):
    """Female D connector standing on the board: flange, shell, contact face, two threaded posts."""
    x, z = spot(name)
    y = BOARD
    (ln, span), more = SIZES[n], WIDE.get(n, 0.0)
    out = [geo.prism("dblock", geo.rrect(11.6 + more, span + 13, 1.2, 1, x, z), "y", y, y + 6.0, m[tone], 0.3, 1)]
    a, b = dee(ln, 7.9 + more, x, z), dee(ln - 0.9, 7.0 + more, x, z, 1.4)
    t = y + 6
    out.append(geo.loft("shell", [geo.xz(a, t), geo.xz(a, t + 5.8), geo.xz(b, t + 5.8), geo.xz(b, t + 5.4)], m["steel"], False, False))
    face = geo.loft("contacts", [geo.xz(b, t + 5.1), geo.xz(b, t + 5.45)], m["plate"], False, True)
    lay = pl.layer(face.data, "art").data
    u0, v0, u1, v1 = arts[FACES[n]][0]
    for lp in face.data.loops:
        c = face.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * ((c.z - z) / (ln - 0.9) + 0.5), v0 + (v1 - v0) * ((x - c.x) / (7.0 + more) + 0.5))
    out.append(face)
    for s in (-1, 1):
        c = (x, z + s * span / 2)
        out.append(geo.cylinder("jack", 2.7, t, t + 5.0, "y", m["zinc"], c, 6))
        out.append(geo.cylinder("bore", 1.25, t + 4.9, t + 5.06, "y", m["void"], c, 8))
    return out


def bnc(m):
    x, z = spot("J6")
    y = BOARD
    out = [geo.cylinder("bncnut", 6.0, y, y + 3, "y", m["steel"], (x, z), 6, 0.3), geo.cylinder("bncbody", 4.7, y + 2, y + 9, "y", m["steel"], (x, z), 16)]
    ring = [geo.xz([(x + r * math.cos(2 * math.pi * i / 16), z + r * math.sin(2 * math.pi * i / 16)) for i in range(16)], y + d) for r, d in ((4.8, 8), (4.8, 19), (4.1, 19), (4.1, 10))]
    out.append(geo.loft("bncbarrel", ring, m["steel"], False, False))
    out.append(geo.cylinder("bncwell", 4.1, y + 10, y + 10.4, "y", m["fan"], (x, z), 16))
    out.append(geo.cylinder("bncpin", 1.1, y + 10, y + 16, "y", m["gold"], (x, z), 8))
    for s in (-1, 1):
        out.append(geo.cylinder("bncear", 1.1, x + s * 4.4, x + s * 6.6, "x", m["steel"], (y + 14.5, z), 6))
    return out


def gpib(m):
    """24-way ribbon connector lying under the others: metal shell, tongue with two contact rows, two standoffs."""
    x, z = spot("GPIB")
    y = BOARD
    out = [geo.box("gflange", (66, 5, 17), (x, y + 2.5, z - 8.5), m["iron"], 0.6, 1)]

    def d(w, h, r):
        p = geo.rrect(w, h, r, 2)
        return [(x + a * (1 - 0.05 * (b / h + 0.5)), z + b) for a, b in p]

    a, b = d(46, 12.4, 3), d(44.8, 11.2, 2.4)
    out.append(geo.loft("gshell", [geo.xz(a, y + 5), geo.xz(a, y + 13), geo.xz(b, y + 13), geo.xz(b, y + 5.2)], m["iron"], False, False))
    out.append(geo.loft("gfloor", [geo.xz(b, y + 5.2), geo.xz(b, y + 5.4)], m["void"], False, True))
    out.append(geo.box("gtongue", (36, 6, 3.6), (x, y + 8.4, z - 1.8), m["socket"], 0.4, 1))
    fingers = [geo.box("gfinger", (1.1, 5.4, 4.0), (x + (i - 5.5) * 2.16 * 1.35, y + 8.4, z - 2.0), m["gold"], 0) for i in range(12)]
    out.append(geo.join(fingers, "gfingers"))
    for s in (-1, 1):
        out.append(geo.cylinder("gpost", 3.4, y + 5, y + 11, "y", m["iron"], (x + s * 28.4, z), 6))
        out.append(geo.cylinder("gbore", 1.8, y + 10.9, y + 11.06, "y", m["void"], (x + s * 28.4, z), 8))
    return out


def backplane(m, arts):
    out = [geo.box("board", (184, 2.0, 420), (X0 - 91.5, BOARD - 1.1, Z0 - print_art.PCB_H), m["pcb"], 0)]
    out.append(plate(m, arts, "board", print_art.PCB_W, print_art.PCB_H, (X0 - print_art.PCB_W / 2, BOARD + 0.05, Z0 - print_art.PCB_H / 2), RIGHT, UP))
    for name, n, tone in (("J1", 50, "olive"), ("J2", 9, "olive"), ("J3", 15, "olive"), ("J4", 25, "pink"), ("J5", 37, "olive")):
        out += dsub(m, arts, name, n, tone)
    return out + bnc(m) + gpib(m)


def iec(w, h, c, x, z):
    p = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)]
    return [(x + a, z + b) for a, b in p]


PLATE = (-98.0, 97.0, 94.0, 64.0)  # middle x, z; width, height
PLUG = (PLATE[0] - 16.0, PLATE[1] - 5.0)


def mains_plate(m, arts):
    x, z, w, h = PLATE
    y = INLET
    sheet = geo.box("mainssheet", (w, 1.4, h), (x, y - 0.8, z - h / 2), m["fan"], 0)
    px, pz = PLUG
    geo.cut(sheet, [geo.prism("s", iec(27.4, 20.4, 5, px, pz), "y", y - 5, y + 5, None)], m["void"])
    out = [sheet, geo.box("mainsbox", (w - 4, 60, h - 4), (x, y - 32, z - h / 2 + 2), m["iron"], 0)]
    # the plate is printed in two pieces round the inlet, so that nothing covers the hole
    u0, v0, u1, v1 = arts["mainsplate"][0]

    def piece(xa, xb, za, zb):
        """Part of the print between two x (xa the left one from behind) and two z."""
        fa, fb = ((x + w / 2 - q) / w for q in (xa, xb))
        ga, gb = ((q - z + h / 2) / h for q in (za, zb))
        rect = (u0 + (u1 - u0) * fa, v0 + (v1 - v0) * ga, u0 + (u1 - u0) * fb, v0 + (v1 - v0) * gb)
        return geo.decal("p_mains", xa - xb, zb - za, ((xa + xb) / 2, y + 0.02, (za + zb) / 2), RIGHT, UP, m["plate"], rect)

    xl, xr, zl, zh = x + w / 2, x - w / 2, z - h / 2, z + h / 2
    hx, hz = 13.8, 10.3
    out += [piece(xl, xr, pz + hz, zh), piece(xl, xr, zl, pz - hz), piece(xl, px + hx, pz - hz, pz + hz), piece(px - hx, xr, pz - hz, pz + hz)]
    for s in (-1, 1):
        out.append(geo.cylinder("inletscrew", 3.2, y, y + 2.0, "y", m["steel"], (px + s * 20, pz), 12, 0.6))
    # breaker button above, orange lamp below, both at the left as seen from behind
    bx = x + w / 2 - 17
    out += [geo.cylinder("breakernut", 7.6, y, y + 3.4, "y", m["gold"], (bx - 1, z + 13), 6, 0.4), geo.cylinder("breakerneck", 5.4, y + 3, y + 8, "y", m["steel"], (bx - 1, z + 13), 16),
            geo.cylinder("breaker", 4.2, y + 7, y + 16, "y", m["black"], (bx - 1, z + 13), 16, 0.8)]  # fmt: skip
    out += [geo.cylinder("lampring", 8.4, y, y + 3.6, "y", m["steel"], (bx + 1, z - 7), 40, 0.8)]
    out += live.tag("lamp_mains", geo.cylinder("lamp", 5.6, y + 3, y + 5.4, "y", m["orange"], (bx + 1, z - 7), 20, 1.4))
    return out


def rear_frame(m, arts):
    """Fan plate behind the upper half of the moulding, with the interlock knob, and a closing bar above the board."""
    b = m["taupe"]
    y = D - case.T - 11
    p = geo.box("fanplate", (278, 1.6, 164), (0, y, 500), b, 0)
    geo.cut(p, [geo.cylinder("s", 57, y - 9, y + 9, "y", None, c, 72) for c in FANS], b)
    out = [p]
    for x, z in FANS:
        out += fan(m, x, z, y + 1.2)
    # safety switch: a slot with a sliding metal strip, its knob and its paper tag
    out.append(geo.box("knobslot", (37, 1.0, 20), (49.5, y + 0.5, 510), m["void"], 0))
    out.append(geo.box("knobstrip", (32, 0.6, 14), (47, y + 1.2, 512), m["zinc"], 0))
    out.append(geo.cylinder("knob", 4.4, y + 1.2, y + 8.6, "y", m["steel"], (57, 519), 14, 1.2))
    out.append(plate(m, arts, "cheat", 25.6, 25.6, (22, y + 1.7, 518), RIGHT, UP))
    out.append(geo.box("fill_rear", (290, 1.0, 440), (0, BOARD - 6, 46), m["pit"], 0))
    return out


def rear(m, arts):
    return rear_frame(m, arts) + backplane(m, arts) + mains_plate(m, arts)


# --- plugs -----------------------------------------------------------------------------------------


def hood(m, name, n):
    """Black hood of a data cable seated on its connector, the cord leaving at the lower end. Returns parts and cord start."""
    x, z = spot(name)
    y = BOARD + 6
    ln, span = SIZES[n]
    a, b = z - span / 2 - 6.5, z + span / 2 + 6.5
    prof = [(y + 5.9, a), (y + 5.9, b), (y + 14, b), (y + 24, b - 9), (y + 24, a + 5), (y + 17, a - 4), (y + 9, a - 4)]
    out = [geo.prism("hood", prof, "x", x - 7.8 - WIDE.get(n, 0) / 2, x + 7.8 + WIDE.get(n, 0) / 2, m["hood"], 1.2, 2)]
    for s in (-1, 1):
        out.append(geo.box("hoodclip", (16.4, 1.3, 7.0), (x, y + 10.4, z + s * span / 2 - 3.5), m["steel"], 0.3, 1))
        out.append(geo.cylinder("hoodscrew", 2.7, y + 13, y + 21 - 2.0 * s, "y", m["steel"], (x, z + s * span / 2), 10, 0.5))
    out.append(geo.box("cordclamp", (13.4, 9.0, 4.6), (x, y + 13, a - 8.4), m["steel"], 0.7, 1))
    return out, (x, y + 13, a - 7)


def printer_joint(m):
    """25-way socket at the end of the printer's lead, lying flat: its face at y 0 looks to -y, the cord leaves at y 50."""
    out = [geo.loft("joint", [geo.xz(geo.rrect(w, h, r, 3), y) for y, w, h, r in ((5.4, 53, 15, 3), (30, 53, 15, 3), (36, 34, 14, 4))], m["hood"])]
    out.append(geo.loft("jointneck", [geo.xz(geo.rrect(w, w, w / 2 - 0.2, 3), y) for y, w in ((35, 13), (50, 10))], m["hood"]))
    out.append(geo.box("jointflange", (53.0, 0.9, 12.5), (0, 4.8, -6.25), m["steel"], 0.3, 1))
    out.append(geo.box("jointshell", (38.3, 4.4, 7.9), (0, 2.4, -3.95), m["steel"], 0.6, 1))
    return out


def mains_plug(m):
    """Appliance plug in the inlet; the cord leaves straight out and droops."""
    x, z = PLUG
    y = INLET
    out = [geo.prism("mplug", iec(26, 19, 4.6, x, z), "y", y - 1.0, y + 17, m["cord"], 1.6, 2)]
    neck = [geo.xz(geo.rrect(w, h, r, 3, x, z - s), y + d) for w, h, r, d, s in ((22, 15, 4, 16, 0), (17, 13, 4, 23, 3), (11, 10, 4, 32, 9), (8.6, 8.6, 4, 39, 16))]
    out.append(geo.loft("mneck", neck, m["cord"]))
    return out, (x, y + 37, z - 15)


def wall_plug(m, x, y, z, turn):
    """Moulded plug of a 120 V cord (the plate says 120 VAC), lying on the floor; its cord enters at x, y. No photo shows it."""
    body = [geo.xz(geo.rrect(w, h, r, 3), d) for d, w, h, r in ((0, 8.4, 8.4, 4), (9, 10, 10, 4.5), (16, 21, 17, 6), (36, 26, 21, 5), (38, 24, 19, 4))]
    out = [geo.loft("wplug", body, m["cord"])]
    out += [geo.box("wblade", (1.5, 17, 6.4), (s * 6.35, 46, 0.4), m["gold"], 0) for s in (-1, 1)]
    out.append(geo.cylinder("wpin", 2.4, 37, 57, "y", m["gold"], (0, -5.6), 12, 0.8))
    return [geo.move(ob, (x, y, z), (0, 0, turn)) for ob in out]
