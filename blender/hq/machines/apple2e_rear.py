"""Rear of the Apple IIe: numbered panel, ports, power supply, and everything that is plugged in.

The panel follows one photographed machine: opening 2 has the disk card's DB-19, opening 7 is open and lets the drive
cables through, the others keep their covers. The mouse card's DE-9 in opening 6 is my choice (see the source table).
Heights are those of apple2e_case.py; everything looks towards +y.
"""

import commodore
import geo
import ports as pt
from machines.apple2e_case import FLOOR, PANEL
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

DZ = -5.6  # rear photo heights to case heights
# left and right edge, bottom, top of every closed or used opening
COVERS = {1: (129.5, 148.5, 44.4, 89), 3: (82.5, 99, 42.5, 89), 4: (58.5, 75.5, 42.8, 89), 5: (32.8, 48.7, 58, 89), 8: (-15.2, 1, 57.9, 89),
          9: (-16.3, 0, 19, 51.2), 10: (-44.5, -28, 33.9, 88), 11: (-68, -52, 33.3, 87.6), 12: (-138, -86.7, 69.5, 85.5)}  # fmt: skip
SIX = (32.2, 47.6, 18.6, 52.0)
NUMBERS = {1: (151.8, 86), 2: (125.9, 86), 3: (102.8, 86), 4: (79.3, 86), 5: (53, 86), 6: (52.3, 48.5), 7: (25.4, 86), 8: (5.5, 86), 9: (4.5, 48.2),
           10: (-21.4, 86), 11: (-48.3, 86), 12: (-80.7, 86)}  # fmt: skip
RCA, TAPE, JOY = (140.0, 25.5 + DZ), ((126.3, 26 + DZ), (116.0, 26 + DZ)), (94.8, 23.6 + DZ)
DISK = (113.9, 63.8 + DZ)
DB = [(s * a, t * b) for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1)) for a, b in (((3.4, 23.6), (3.4, 19.4), (5.7, 18.2)) if s * t < 0 else ((5.7, 18.2), (3.4, 19.4), (3.4, 23.6)))]  # opening 2
SUPPLY = (-111.3, 35.2 + DZ)  # middle of the gold plate, 65.5 x 40
INLET, SWITCH = (-102.0, 18.5 + 4.6), (-136.5, 35.6 + DZ)


def panel(m, arts):
    """Textured dark plate with its openings, covers and signs."""
    mat, y = m["pan"], PANEL
    ob = geo.prism("rear", [(-178, FLOOR), (178, FLOOR), (178, 83.2), (-178, 83.2)], "y", y - 2.2, y, mat)
    notch = [(11, 90), (21.2, 90), (21.2, 41.5), (18.6, 40.6), (18.6, 36.4), (13.8, 36.4), (13.8, 40.6), (11, 41.5)]
    geo.cut(ob, [geo.prism("s", [(x, min(z + DZ, 86)) for x, z in notch], "y", y - 9, y + 9, None)], mat)
    geo.cut(ob, [geo.prism("s", geo.rrect(71, 14, 4, 4, 111.5, 26 + DZ), "y", y - 9, y + 9, None)], mat)
    geo.cut(ob, [geo.prism("s", geo.rrect(65.5, 40, (0.5, 5, 5, 0.5), 4, *SUPPLY), "y", y - 9, y + 9, None)], mat)
    geo.cut(ob, [geo.prism("s", [(DISK[0] + a, DISK[1] + b) for a, b in DB], "y", y - 9, y + 9, None)], mat)
    x0, x1, z0, z1 = SIX
    geo.cut(ob, [geo.prism("s", geo.rrect(x1 - x0, z1 - z0, 2, 3, (x0 + x1) / 2, (z0 + z1) / 2 + DZ), "y", y - 9, y + 9, None)], mat)
    p = [ob]
    for x0, x1, z0, z1 in COVERS.values():  # each cover: a raised plate with a worn round edge
        z1 = min(z1 + DZ, 82.8)
        z0 += DZ
        w, h, cx, cz = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
        loops = [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 2.6 - i * 0.6, 3, cx, cz), y + d) for i, d in ((0, -0.2), (0, 1.5), (0.5, 2.3), (1.6, 2.7))]
        p.append(geo.loft("cover", loops, mat, False, True))
    for n, (x, z) in NUMBERS.items():
        p.append(mark(m, arts, f"n{n}", 4.0, (x, y + 0.08, z + DZ - 2.6), (-1, 0, 0)))
    for n, x, z, h in (("i_tv", 141, 38.6, 5.0), ("i_in", 127.6, 37.4, 5.2), ("i_out", 116.6, 37.4, 5.2), ("i_joy", 97.4, 38.4, 5.2)):
        p.append(mark(m, arts, n, h, (x, y + 0.08, z + DZ), (-1, 0, 0)))
    p.append(geo.box("fill_rear", (300, 1, 78), (0, y - 11.4, 4.2), m["void"], 0))
    return p


def ports(m, arts):
    y = PANEL - 4.2
    p = [geo.box("bracket", (15.4, 1, 12.6), (RCA[0], y - 0.6, 13.6), m["steel"], 0)]
    x, z = RCA
    p.append(pt.turned("rca", [(pt.circle(r, 18), y + d) for r, d in ((5.4, 0), (5.4, 1.4), (4.2, 1.6), (4.2, 8.6), (3.9, 8.9), (3.3, 8.9), (3.3, 6.8))], m["steel"], x, z))
    p.append(pt.turned("rcacore", [(pt.circle(r, 16), y + d) for r, d in ((3.3, 6.8), (1.7, 6.8), (1.7, 3))], m["pink"], x, z, False, True))
    for x, z in TAPE:
        p.append(geo.box("jackbody", (9.4, 6, 11.6), (x, y - 1.6, 14.2), m["black"], 0.3, 1))
        p += pt.jack(m, x, z, y + 1.2, 4.1, 1.8, 4.6)
    x, z = JOY
    p.append(geo.box("flange", (31.6, 1, 13.0), (x, y - 0.5, z - 6.5), m["gold"], 0))
    p += pt.dsub(m, arts, 9, x, z, y, "d9")
    # DB-19 of the disk card, upright in opening 2
    x, z = DISK
    db = [geo.prism("flange", [(-23, -3.8), (-21.8, -4.6), (-19.4, -6.2), (19.4, -6.2), (21.8, -4.6), (23, -3.8), (23, 3.8), (21.8, 4.6), (19.4, 6.2), (-19.4, 6.2), (-21.8, 4.6), (-23, 3.8)], "y", PANEL - 3.4, PANEL - 2.4, m["steel"]), *pt.dsub(m, arts, 19, 0, 0, PANEL - 2.5, "d19")]
    p += [geo.move(o, (x, 0, z), (0, 90, 0)) for o in db]
    # DE-9 of the mouse card, upright in opening 6
    cx, cz = (SIX[0] + SIX[1]) / 2, (SIX[2] + SIX[3]) / 2 + DZ
    de = [geo.prism("flange", geo.rrect(32.6, 15, 1.2, 2), "y", PANEL - 1.4, PANEL - 0.4, m["steel"]), *pt.dsub(m, arts, 9, 0, 0, PANEL - 0.6, "d9")]
    p += [geo.move(o, (cx, 0, cz), (0, 90, 0)) for o in de]
    return p


def supply(m, arts):
    """Gold power supply plate with mains inlet and rocker switch."""
    x, z = SUPPLY
    y = PANEL - 1.2
    ix, iz = INLET
    hole = [(ix + a, iz + b) for a, b in pt.iec_outline(27, 20, 5)]
    plate = geo.prism("supply", geo.rrect(65.4, 39.9, 1.0, 4, x, z), "y", y - 0.8, y, m["sheet"])
    geo.cut(plate, [geo.prism("s", hole, "y", y - 9, y + 9, None)], m["black"])
    lay, (u0, v0, u1, v1) = (plate.data.uv_layers.get("art") or plate.data.uv_layers.new(name="art")).data, arts["supply"][0]
    for lp in plate.data.loops:
        c = plate.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (0.5 - (c.x - x) / 65.4), v0 + (v1 - v0) * (0.5 + (c.z - z) / 39.9))
    p = [plate]
    # the socket behind the hole: open tube, floor, three contacts
    p.append(geo.loft("socket", [geo.xz(hole, y + 1), geo.xz(hole, y - 9.4)][::-1], m["void"], False, False))
    p.append(geo.face("socketback", [(a, y - 9.3, b) for a, b in hole], (0, 1, 0), m["void"]))
    p += [geo.box("contact", (2.0, 8, 4.0), (ix + a, y - 5.4, iz + b - 2), m["steel"], 0.4, 1) for a, b in ((-7, 2), (7, 2), (0, -2))]
    ear = [(q * 25.5, s * 4.2) for q, s in ((1, -1), (1, 1))] + [(14, 11), (-14, 11)] + [(q * 25.5, s * 4.2) for q, s in ((-1, 1), (-1, -1))] + [(-14, -12.0), (14, -12.0)]
    flange = geo.prism("inlet", [(ix + a, iz + b) for a, b in ear], "y", y, y + 2.6, m["black"])
    geo.bevel(flange, 1.0, 2, 30)
    geo.cut(flange, [geo.prism("s", hole, "y", y - 1, y + 9, None)], m["black"])
    p.append(flange)
    for s in (-1, 1):
        p += pt.screw(m, arts, ix + s * 20.4, iz, y + 2.5, 3.0, 1.4)
    p += pt.screw(m, arts, -81.8, 9.3, y, 2.8, 1.4)
    sx, sz = SWITCH
    frame = geo.prism("bezel", geo.rrect(13.4, 29.6, 0.8, 2, sx, sz), "y", y, y + 2.2, m["black"])
    geo.cut(frame, [geo.box("s", (9.8, 9, 23.4), (sx, y + 2, sz - 11.7), None, 0)], m["black"])
    rock = [(sz - 11.4, y - 1), (sz - 11.4, y + 6.0), (sz - 10.4, y + 6.4), (sz, y + 3.4), (sz + 10.6, y + 3.6), (sz + 11.4, y + 3.0), (sz + 11.4, y - 1)]
    p += [frame, geo.prism("rocker", [(b, a) for a, b in rock], "x", sx - 4.6, sx + 4.6, m["dark"], 0.4, 1)]
    return p


# --- cables --------------------------------------------------------------------


def ribbon(m, arts, pts, w=25.4, t=0.9, per=5):
    """Flat 20-way cable through (point, direction of its width); the red wire is on the side the width points to."""
    P = [Vector(p) for p, _ in pts]
    W = [Vector(d).normalized() for _, d in pts]
    P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]
    path = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1 : i + 3]
        for s in range(per + (i == len(P) - 3)):
            u = s / per
            q = 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u**3)
            path.append((q, W[i - 1].lerp(W[i], u).normalized()))
    loops = []
    for i, (q, d) in enumerate(path):
        run = (path[min(i + 1, len(path) - 1)][0] - path[max(i - 1, 0)][0]).normalized()
        d = (d - run * d.dot(run)).normalized()
        n = run.cross(d)
        loops.append([q + d * a * w / 2 + n * b * t / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    ob = geo.loft("ribbon", loops, m["sheet"])
    me = ob.data
    lay = (me.uv_layers.get("art") or me.uv_layers.new(name="art")).data
    u0, v0, u1, v1 = arts["ribbon"][0]
    for f in me.polygons:
        for li in f.loop_indices:
            k = me.loops[li].vertex_index % 4
            lay[li].uv = (u0 + (u1 - u0) * (0.004 if k in (1, 2) else 0.996), (v0 + v1) / 2)
    return ob


def cord(m, pts, r, mat, n=8, per=4):
    return geo.tube("cord", pts, r, m[mat], n, per)


def nema(m, at, turn):
    """Moulded mains plug lying on the desk: two flat blades and an earth pin; the cord comes in at the back."""
    body = [geo.xz(geo.rrect(w, h, r, 3), y) for w, h, r, y in ((9, 9, 4.4, -22), (11, 11, 5, -8), (19, 15, 6, -2), (24, 19, 7, 4), (24, 19, 7, 15), (22.5, 17.5, 6.4, 16))]
    o = [geo.loft("nema", body, m["black"])]
    o += [geo.box("blade", (1.5, 16, 6.3), (s * 6.35, 24, 0.6), m["steel"], 0.3, 1) for s in (-1, 1)]
    o.append(geo.cylinder("earth", 2.4, 15, 34, "y", m["steel"], (0, -5.4), 10, 0.8))
    return [geo.move(q, at, (0, 0, turn)) for q in o]


def rca_plug(m, x, z, y):
    """Moulded phono plug pushed home over the jack; the cord leaves at y + 30."""
    s = [(pt.circle(r, 16), y + d) for r, d in ((5.4, 1.2), (5.4, 8), (5.9, 8.6), (5.9, 20), (4.4, 22), (3.4, 30), (2.6, 30.2))]
    return [pt.turned("rcaplug", s, m["black"], x, z, True, True)]


def cables(m, arts, drives, video, mains):
    """Everything behind the desk. `drives` are the points where the two ribbons leave, `video` and `mains` the monitor's."""
    y, red = PANEL, (1, 0, 0)
    up, dn = (0, 0, 1), (0, 0, -1)
    (ax, ay, az), (bx, by, bz) = drives
    p = [ribbon(m, arts, [((ax, ay, az), red), ((ax, ay + 24, az - 1), red), ((ax + 1, ay + 38, az - 24), red), ((-141, 486, 112), (0.92, 0, 0.35)),
                          ((-84, 494, 64), (0.3, 0, 1)), ((-22, 488, 56), up), ((6, 468, 57), up), ((14.6, y + 2, 58), up), ((14.6, y - 10, 58), up)]),
         ribbon(m, arts, [((bx, by, bz), red), ((bx, by + 24, bz - 1), red), ((bx, by + 38, bz - 24), red), ((bx - 0.6, 493, 108), (1, 0, -0.06)),
                          ((47, 495, 82), (0.9, 0, -0.42)), ((36, 490, 64), (0.5, 0, -0.87)), ((23, 472, 58), dn), ((17.6, y + 2, 58), dn), ((17.6, y - 10, 58), dn)])]  # fmt: skip
    ix, iz = INLET
    plug = pt.iec_plug(m, ix, iz, y + 1.6)
    p += plug if isinstance(plug, list) else [plug]
    f = 3.9
    p.append(cord(m, [(ix, y + 57, iz), (ix, y + 74, iz - 2), (ix - 2, y + 92, f + 5), (ix - 14, y + 118, f), (ix - 50, y + 150, f), (ix - 92, y + 160, f), (ix - 128, y + 158, f + 5.4)], 3.8, "black"))
    p += nema(m, (ix - 146, y + 156, f + 6.0), 95)
    x, z = RCA
    p += rca_plug(m, x, z, y - 4.2 + 1)
    vx, vy, vz = video
    p += rca_plug(m, vx, vz, vy + 1)  # the monitor's end
    p.append(cord(m, [(x, y + 24, z), (x + 1, y + 44, z + 2), (x + 3, y + 64, z + 18), (118, 514, 76), (62, 522, 130), (-4, 520, 186),
                      (vx + 8, vy + 60, vz - 14), (vx + 1, vy + 44, vz - 1), (vx, vy + 30, vz)], 2.5, "black", 8, 5))  # fmt: skip
    mx, my, mz = mains
    p.append(cord(m, [(mx, my - 3, mz), (mx + 2, my + 12, mz - 2), (mx + 16, my + 28, mz - 26), (mx + 62, my + 48, 146), (mx + 100, my + 56, 50),
                      (mx + 124, my + 62, f), (mx + 162, my + 70, f), (mx + 208, my + 66, f + 5.6)], 3.8, "black", 8, 5))  # fmt: skip
    p += nema(m, (mx + 226, my + 64, f + 6.2), -95)
    return p
