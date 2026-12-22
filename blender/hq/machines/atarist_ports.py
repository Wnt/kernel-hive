"""Connectors, switches, the disk drive's front and the marks of the Atari 1040STF.
Coordinates of atarist_case.py; the drive is built round its own origin."""

import math

import geo
from machines.atarist_case import PORTWALL, REAR, block, eject, notch, quads, soft, strip
from ultra_ports import chamfer, grow, shell, standoff

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None


def mark(m, arts, name, at, right, up, s=1.0, mat="decal"):
    rect, w, h = arts["p"][name]
    return geo.decal("d_" + name, w * s, h * s, at, right, up, m[mat], rect)


def pic(m, arts, name, pts, at, right, up, mat="prints", s=1.0):
    """Flat outline of 3D points that carries the picture centred on `at`."""
    (u0, v0, u1, v1), w, h = arts["p"][name]
    c, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    ob = quads("p_" + name, [pts], m[mat])
    if ob.data.polygons[0].normal.dot(r.cross(u)) < 0:
        ob.data.flip_normals()
    lay = ob.data.uv_layers.new(name="art")
    for lp in ob.data.loops:
        p = ob.data.vertices[lp.vertex_index].co - c
        a = min(max(p.dot(r) / (w * s) + 0.5, 0), 1)
        b = min(max(p.dot(u) / (h * s) + 0.5, 0), 1)
        lay.data[lp.index].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
    return ob


def dee(x, z, w, h=7.9, r=2.2, flip=False):
    """D outline with the wide side up (or down)."""
    k = h * 0.176 * (-1 if flip else 1)
    a, b = w / 2 - max(0, k), w / 2 - max(0, -k)
    return soft([(x - a, z - h / 2), (x + a, z - h / 2), (x + b, z + h / 2), (x - b, z + h / 2)], (r,) * 4, 3)


def dsub(m, arts, name, x, z, w, screw, nuts):
    """Rear D connector: steel flange, shell, face; `screw` is the spacing of its two holes."""
    y = REAR - 2.9
    face = dee(x, z, w)
    out = [block("flange", x - screw / 2 - 4.2, x + screw / 2 + 4.2, y - 1, y, z - 6.2, z + 6.2, m["steel"]),
           shell(m, face, 0.6, y - 0.2, REAR + 2.6, 5.5)]  # fmt: skip
    deep = REAR - 2.6 if name == "db25m" else REAR + 2.2
    out.append(pic(m, arts, name, geo.xz(face, deep), (x, deep, z), (-1, 0, 0), (0, 0, 1), "underprint"))
    for s in (-1, 1):
        if nuts:
            out += standoff({"steel": m["steel"], "dark": m["void"]}, x + s * screw / 2, z, y, 4.8)
        else:
            hole = [(x + s * screw / 2 + 1.65 * math.cos(i * math.tau / 12), z + 1.65 * math.sin(i * math.tau / 12)) for i in range(12)]
            out.append(geo.loft("h", [geo.xz(hole, y + 0.04)], m["void"], True, False))
            if out[-1].data.polygons[0].normal.y < 0:
                out[-1].data.flip_normals()
    return out


def din(m, arts, name, at, out, r_open, r_face, right, n=24):
    """Round socket sunk in its opening. `out` is the way it faces."""
    o, w, r = Vector(at), Vector(out), Vector(right)
    u = Vector((0, 0, 1))

    def ring(q, d):
        return [o + (r * math.cos(math.tau * i / n) + u * math.sin(math.tau * i / n)) * q + w * d for i in range(n)]

    loops = [ring(r_open, -1.6), ring(r_open - 0.5, -1.2), ring(r_face + 1.25, -1.6), ring(r_face + 1.0, -2.0), ring(r_face + 1.0, -6), ring(r_face, -6), ring(r_face, -2.6)]
    body = geo.loft("din", loops, m["socket"], False, False)
    f = body.data.polygons[0]
    if sum(p.normal.dot(w) * p.area for p in body.data.polygons) < 0 or f.normal.dot(w) < -0.5:
        body.data.flip_normals()
    return [body, pic(m, arts, name, ring(r_face, -2.6), o - w * 2.6, right, (0, 0, 1), "underprint")]


def inlet(m, x, z):
    return inlet_at(m, x, REAR, z)


def inlet_at(m, x, y, z):
    """IEC 60320 C14 facing the rear, earth pin uppermost."""
    rim = chamfer(x, z, 31.4, 22.4, 2.4, 2.4)
    mid = chamfer(x, z, 25.8, 18.2, 5.0, 1.6)
    well = chamfer(x, z, 24.6, 17.0, 4.8, 1.4)
    loops = [geo.xz(rim, y - 5), geo.xz(rim, y - 0.6), geo.xz(grow(rim, -0.7), y - 0.1), geo.xz(grow(mid, 0.4), y - 0.1), geo.xz(mid, y - 0.6), geo.xz(well, y - 14)]
    out = [geo.loft("iec", loops, m["black"], False, True)]
    for dx, dz, h in ((-7, -1.6, 4.0), (7, -1.6, 4.0), (0, 2.4, 4.0)):
        out.append(geo.box("pin", (1.9, 12, h), (x + dx, y - 8.2, z + dz - h / 2), m["steel"], 0.3, 1))
    return out


def rocker(m):
    """Mains switch, pressed at I (the viewer's right)."""
    z0, z1, y = 29.1, 36.7, REAR
    prof = [(-107.6, y - 9), (-81.4, y - 9), (-81.4, y + 4.6), (-83.0, y + 5.6), (-88, y + 2.7), (-94, y + 0.5), (-100, y - 0.6), (-106.6, y - 0.9), (-107.6, y - 1.6)]
    ob = geo.loft("rocker", [geo.xy(prof, z0), geo.xy(prof, z1)], m["black"])
    geo.bevel(ob, 0.35, 1, 40)
    dot = [(-104.4 + 0.85 * math.cos(i * math.tau / 10), 32.9 + 0.85 * math.sin(i * math.tau / 10)) for i in range(10)]
    d = geo.loft("dot", [geo.xz(dot, y - 0.72)], m["pad"], True, False)
    if d.data.polygons[0].normal.y < 0:
        d.data.flip_normals()
    return [ob, d]


def rear(m, arts):
    out = [*dsub(m, arts, "db25m", 196.2, 18.8, 38.4, 47.04, True), *dsub(m, arts, "db25f", 127.4, 18.5, 38.4, 47.04, True),
           *dsub(m, arts, "db19f", 72.4, 19.6, 30.1, 38.7, False)]  # fmt: skip
    out += din(m, arts, "din14", (31, REAR, 23.8), (0, 1, 0), 10.6, 7.7, (-1, 0, 0), 28)
    out += din(m, arts, "din13", (-53, REAR, 20.8), (0, 1, 0), 8.9, 6.1, (-1, 0, 0), 28)
    out += [*inlet(m, -158, 33), *rocker(m), geo.box("reset", (5.2, 9, 5.2), (-193.4, REAR - 1.6, 13.8), m["reset"], 0.5, 2)]
    y, r, u = REAR + 0.08, (-1, 0, 0), (0, 0, 1)
    for n, x, z in (("i_phone", 196, 38), ("i_printer", 128, 39.6), ("i_harddisk", 72.8, 39.6), ("i_floppy", 32, 40), ("i_monitor", -53.4, 39.6), ("i_slashes", -191.5, 38.4), ("i_O", -80.8, 24.6), ("i_I", -107, 24.8), ("i_ac", -157.8, 17.2),
                    ("w_Modem", 194.6, 7.2), ("w_Printer", 126.6, 7.2), ("w_Hard Disk", 71.8, 7.2), ("w_Floppy Disk", 32, 7.2), ("w_Monitor", -52.3, 7.2), ("w_Power", -92.8, 7.2), ("w_Power", -157.4, 7.2), ("w_Reset", -193.4, 7.6)):  # fmt: skip
        out.append(mark(m, arts, n, (x, y, z), r, u))
    return out


def left(m, arts):
    """MIDI pair, cartridge port and their moulded names on the sunk wall."""
    out, r, u, x = [], (0, -1, 0), (0, 0, 1), PORTWALL - 0.12
    for y in (268.2, 244.4):
        out += din(m, arts, "din5", (PORTWALL, y, 26.5), (-1, 0, 0), 8.9, 6.1, r)
    for n, y, s in (("w_Out", 279, 1), ("i_note", 268.8, 0.62), ("i_out", 263.4, 0.62), ("w_Midi", 255.6, 1), ("i_note", 247, 0.62), ("i_in", 241.6, 0.62), ("w_In", 233.8, 1)):
        out.append(mark(m, arts, n, (x, y, 11.4), r, u, s))
    y0, y1 = 172.6, 230.8
    a, b = geo.rrect(y1 - y0, 15.4, 0.4, 1, (y0 + y1) / 2, 19.4), geo.rrect(y1 - y0 - 0.6, 14.8, 0.4, 1, (y0 + y1) / 2, 19.4)
    tray = geo.loft("shield", [geo.yz(a, PORTWALL + 1.6), geo.yz(b, -207.5)], m["galv"], False, True)
    tray.data.flip_normals()
    out.append(tray)
    out.append(block("edge", -215.5, -207, 180.4, 223.4, 13.4, 23.0, m["black"]))
    pts = [(-215.56, y, z) for y, z in ((180.4, 13.4), (223.4, 13.4), (223.4, 23), (180.4, 23))]
    out.append(pic(m, arts, "edge", pts, (-215.56, 201.9, 18.2), r, u))
    lip = [(PORTWALL + 1.6, 11.7), (-206.5, 11.7), (-206.5, 3.2), (-205.3, 3.2), (-205.3, 10.7), (PORTWALL + 1.6, 10.7)]
    out.append(geo.loft("shield", [[Vector((p, y, q)) for p, q in lip] for y in (y0, y1)], m["base"]))
    return out


def drive(m):
    """Front of the disk drive, looking along +x from its origin (cheek plane, y and z of the case)."""
    rim = [soft(notch(d), (max(0.3, 1.6 - d),) * 12, 2) for d in (0.75, 1.0, 1.9, 2.1)]
    loops = [geo.yz(rim[0], -4), geo.yz(rim[0], -0.5), geo.yz(rim[1], -0.2), geo.yz(rim[2], -0.2), geo.yz(rim[3], -0.6), geo.yz(rim[3], -3.4)]
    ring = geo.loft("bezel", loops, m["rim"], False, False)
    top = max(ring.data.polygons, key=lambda p: p.center.x)
    if top.normal.x < 0:
        ring.data.flip_normals()
    out = [ring]
    # the dark slot behind the rim, the shutter in its notch
    face = block("fill_slot", -6.4, -3.3, 166.2, 265.8, 31.4, 58, m["void"])
    shutter = geo.loft("shutter", [[Vector((x, y, z)) for x, z in ((-3.4, 45.4), (-1.1, 45.4), (-3.4, 34.2))] for y in (197.7, 233.3)], m["rim"])
    brow = block("shutter", -3.6, -2.2, 197.7, 233.3, 51.0, 54.8, m["rim"])
    gap = block("fill_gap", -6, -3.2, 165.6, 266.4, 31, 58.4, m["void"])
    geo.cut(gap, [geo.prism("k", soft(notch(0.9), (0.6,) * 12, 1), "x", -20, 5, None)])
    p = eject(0)
    key = geo.loft("eject", [geo.yz(p, -5), geo.yz(p, 1.2), geo.yz(grow(p, -0.5), 1.7)], m["rim"])
    back = block("fill_eject", -5.4, -3.4, 238, 261, 31, 41, m["void"])
    return [*out, face, shutter, brow, gap, key, back]


def right(m, arts):
    parts = drive(m)
    for p in parts:
        geo.move(p, (238, 0, 0))
    return [*parts, mark(m, arts, "i_floppy", (238.08, 281, 46), (0, 1, 0), (0, 0, 1))]


def front_marks(m, arts):
    """Badge and disk mark of the strip: they leave with the top moulding."""
    up = strip(0, 1, 0) - strip(0, 0, 0)
    pts = [strip(x, s, -0.62) for x, s in ((121, 20.3), (213, 20.3), (223, 30.3), (131, 30.3))]
    return [pic(m, arts, "badge", pts, strip(172, 25.3, -0.62), (1, 0, 0), up, "badge"), mark(m, arts, "i_floppy", strip(217.6, 14.0, 0.1), (1, 0, 0), up)]


def side_ports(m, arts):
    """The two DB-9 of the bay underneath, facing the user; five pins towards the desk."""
    out = []
    for x in (197, 165):
        y, z = 103.6, 19.5
        body = [(x - 10, z - 6.2), (x + 10, z - 6.2), (x + 10, z + 7), (x - 10, z + 7)]
        outer, face = dee(x, z, 18.9, 9.9, 2.8, True), dee(x, z, 16.9, 7.9, 2.2, True)
        out.append(geo.prism("db9", body, "y", y - 1.0, y + 6, m["black"]))
        sh = geo.loft("db9s", [geo.xz(outer, y + 0.5), geo.xz(outer, y - 4.0), geo.xz(face, y - 4.0), geo.xz(face, y - 0.6)], m["black"], False, False)
        lip = max(sh.data.polygons, key=lambda p: -p.center.y)
        if lip.normal.y > 0:
            sh.data.flip_normals()
        out += [sh, pic(m, arts, "db9m", geo.xz(face, y - 0.6), (x, y - 0.6, z), (-1, 0, 0), (0, 0, -1))]
    return out


def under(m, arts):
    out = []
    r, u = (-1, 0, 0), (0, 1, 0)
    pts = [(x, y, 3.96) for x, y in geo.rrect(200, 51, 2.4, 3, 0, 184.4)]
    out.append(pic(m, arts, "rating", pts, (0, 184.4, 3.96), r, u, "underprint"))
    for n, x, y, s in (("i_joystick", 200, 117.4, 0.8), ("i_I", 200, 109.8, 0.7), ("i_joystick", 171.2, 117.4, 0.8), ("i_mouse", 161.6, 117.2, 0.8), ("i_O", 167.4, 109.8, 0.7)):
        out.append(mark(m, arts, n, (x, y, 2.92), r, u, s))
    for x, y in ((-209, 283), (207.5, 282.5), (-210.5, 46.5), (210.5, 46.5)):
        ring = lambda q, z, x=x, y=y: [Vector((x + q * math.cos(i * math.tau / 16), y + q * math.sin(i * math.tau / 16), z)) for i in range(16)]  # noqa: E731
        out.append(geo.loft("foot", [ring(6.8, 4), ring(6.8, 1.0), ring(6.0, 0)], m["rubber"], False, True))
    for a, y in ((-157, 283), (-49.5, 273), (56, 254.5), (188, 261), (-228, 28), (-45.5, 17.5), (228, 28), (-127.5, 271), (-199, 178), (-128, 178)):
        z = 6.4 if y > 40 else 16.8
        pts = [(-a + 2.8 * math.cos(i * math.tau / 10), y + 2.8 * math.sin(i * math.tau / 10), z) for i in range(10)]
        out.append(pic(m, arts, "cross", pts, (-a, y, z), r, u))
    out.append(geo.loft("bump", [[Vector((-1 + q * math.cos(i * math.tau / 10), 65 + q * math.sin(i * math.tau / 10), z)) for i in range(10)] for q, z in ((2.4, 3.4), (2.2, 2.4), (1.2, 1.8))], m["base"], False, True))
    head = [(182 + 2.6 * math.cos(i * math.tau / 10), 80 + 2.6 * math.sin(i * math.tau / 10), 25.7) for i in range(10)]
    out.append(pic(m, arts, "cross", head, (182, 80, 25.7), r, u))
    return out


def fills(m):
    v = m["void"]
    return [block("fill_rear", -219, 219, 279.5, 281, 10, 46, v), block("fill_switch", -110, -78, 286.2, 287.2, 27.5, 38, v), block("fill_reset", -199, -188.5, 286.2, 287.2, 11.5, 21, v), block("fill_floor", -203, 146, 27, 278, 13.5, 14.5, v), block("fill_floor", 146, 214, 107.5, 278, 13.5, 14.5, v), block("fill_grille", -230, 230, 172, 286, 60, 61.5, v)]
