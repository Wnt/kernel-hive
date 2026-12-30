"""Connectors, switches, the disk drive's front and the marks of the Atari 1040STF.
Coordinates of case.py; the drive is built round its own origin."""

import math

import geo
from machines.atarist.case import BAY_ROOF, block, deck, eject, notch, PORTWALL, quads, REAR, SOCKETS, soft, strip
from machines.ultra20.ports import chamfer, grow, shell, standoff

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
    out = [block("flange", x - screw / 2 - 4.2, x + screw / 2 + 4.2, y - 1, y, z - 6.2, z + 6.2, m["under_galv"]),  # tin: no baked shade, which turned it black in its recess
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
    prof = [(-108.2, y - 9), (-79.8, y - 9), (-79.8, y + 4.6), (-81.4, y + 5.6), (-87, y + 2.7), (-93.6, y + 0.5), (-100, y - 0.6), (-107.2, y - 0.9), (-108.2, y - 1.6)]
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
    # the cartridge bay is open downwards and to the side: metal cheeks, dark roof, the floor's edge below
    y0, y1 = 172.4, 231.0
    cheek = [(-223.6, 27.3), (-223.6, 11), (-207, 11), (-207, 27.3)]
    hem = [(-223.6, 11), (-223.6, 8.6), (-218.2, 3.1), (-207, 3.1), (-207, 11)]
    for y, face in ((y0, 1), (y1, -1)):
        out.append(geo.face("shield", [(p, y, q) for p, q in cheek], (0, face, 0), m["under_galv"]))
        out.append(geo.face("hem", [(p, y, q) for p, q in hem], (0, face, 0), m["base"]))
    out.append(geo.face("bay_top", [(-223.6, y0, 27.2), (-207, y0, 27.2), (-207, y1, 27.2), (-223.6, y1, 27.2)], (0, 0, -1), m["void"]))
    out.append(geo.face("bay_back", [(-207, y0, 8.5), (-207, y1, 8.5), (-207, y1, 27.2), (-207, y0, 27.2)], (-1, 0, 0), m["void"]))
    for a, b in ((y0, 179.2), (224.6, y1)):  # the shield shows on both sides of the connector
        out.append(geo.face("shield", [(-211, a, 11), (-211, b, 11), (-211, b, 27.2), (-211, a, 27.2)], (-1, 0, 0), m["under_galv"]))
    out.append(geo.face("hem", [(-207, y0, 3.1), (-207, y1, 3.1), (-207, y1, 8.5), (-207, y0, 8.5)], (-1, 0, 0), m["base"]))
    out.append(block("edge", -216.5, -206, 180.4, 223.4, 13.6, 23.2, m["black"]))
    out.append(block("shield", -214.8, -206, 179.0, 224.8, 12.2, 13.3, m["galv"]))
    pts = [(-216.58, y, z) for y, z in ((180.4, 13.6), (223.4, 13.6), (223.4, 23.2), (180.4, 23.2))]
    out.append(pic(m, arts, "edge", pts, (-216.58, 201.9, 18.4), r, u))
    return out


MOUTH = -7.0  # the plane behind the bezel, where the dust flap stands
ROOM = (168, 264, 43.4, 52.8)  # y and z of the drive's room behind it


def drive(m):
    """Front of the disk drive, looking along +x from its origin (cheek plane, y and z of the case)."""
    rim = [soft(notch(d), (max(0.3, 1.6 - d),) * 12, 2) for d in (0.75, 1.0, 1.9, 2.1)]
    loops = [geo.yz(rim[0], -4), geo.yz(rim[0], -0.5), geo.yz(rim[1], -0.2), geo.yz(rim[2], -0.2), geo.yz(rim[3], -0.6), geo.yz(rim[3], MOUTH), geo.yz(rim[0], MOUTH)]
    ring = geo.loft("bezel", loops, m["rim"], False, False)
    top = max(ring.data.polygons, key=lambda p: p.center.x)
    if top.normal.x < 0:
        ring.data.flip_normals()
    # both finger notches run in as slopes to the slot
    scoops = [geo.prism("shutter", pts, "y", 197.2, 233.8, m["rim"]) for pts in ([(-1.0, 55.2), (MOUTH, 50.5), (MOUTH, 55.2)], [(-1.0, 34.1), (MOUTH, 34.1), (MOUTH, 44.3)])]
    gap = block("fill_gap", -6, -3.2, 165.6, 266.4, 31, 58.4, m["void"])
    geo.cut(gap, [geo.prism("k", soft(notch(0.9), (0.6,) * 12, 1), "x", -20, 5, None), geo.prism("k", eject(0.6), "x", -20, 5, None)])
    p = eject(0)
    key = geo.loft("eject", [geo.yz(p, -5), geo.yz(p, 1.2), geo.yz(grow(p, -0.5), 1.7)], m["rim"])
    back = block("fill_eject", -9.4, -8.4, 238, 261, 31, 41, m["void"])
    return [ring, *scoops, gap, key, back, *mouth(m)]


def mouth(m):
    """Dust flap across the slot, with its two cut lower corners, and what stands behind it: guides, hub and head arm."""
    y0, y1, z0, z1 = ROOM
    leaf = [(168.6, 45.0), (173.4, 45.0), (173.4, 44.1), (258.6, 44.1), (258.6, 45.0), (263.4, 45.0), (263.4, 51.1), (168.6, 51.1)]
    out = [geo.prism("dustflap", leaf, "x", MOUTH - 1.3, MOUTH - 0.1, m["rim"])]
    room = block("fill_room", MOUTH - 48, MOUTH - 0.1, y0, y1, z0, z1, m["void"])
    bm = geo.bmesh.new()  # its front is open and it is seen from inside
    bm.from_mesh(room.data)
    geo.bmesh.ops.delete(bm, geom=[max(bm.faces, key=lambda f: f.calc_center_median().x)], context="FACES")
    geo.bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
    bm.to_mesh(room.data)
    bm.free()
    out.append(room)
    for a, b in ((y0 + 0.1, y0 + 4), (y1 - 4, y1 - 0.1)):
        out.append(block("driveworks", MOUTH - 46, MOUTH - 9.5, a, b, z0 + 0.1, z0 + 2.6, m["black"]))
    out.append(geo.cylinder("driveworks", 12.5, z0 + 0.1, z0 + 1.6, "z", m["steel"], (MOUTH - 40, 216), 20, 0))
    out.append(block("driveworks", MOUTH - 47, MOUTH - 20, 209, 223, z1 - 2.4, z1 - 0.6, m["galv"]))
    return out


def controls(top, pc, mon):
    """Lamps, dust flap and eject button; desk mm. The upper edge of the flap is its hinge, it swings inwards."""
    from commodore_live import named

    from machines.atarist.model import AT_MON, AT_PC

    def at(p, o=AT_PC):
        return tuple(round(a + b, 2) for a, b in zip(p, o, strict=True))

    y = (ROOM[0] + ROOM[1]) / 2
    return {
        "lamp_power": {"of": "computer", "parts": named(top, "powerlens"), "at": at(deck(-220.5, 13.6, 0)), "on": "#ff2a3c"},
        "lamp_fd0": {"of": "computer", "parts": named(top, "drivelens"), "at": at(strip(197.1, 11.7, 0)), "on": "#ff2a3c"},
        "lamp_monitor": {"of": "monitor", "parts": named(mon, "led"), "at": at((101.2, 0, 52.1), AT_MON), "on": "#5cff3c"},
        "flap_fd0": {"of": "computer", "parts": named(pc, "dustflap"), "at": at((238 + MOUTH - 0.1, y, 51.1)), "name": "Dust flap of the disk drive",
                     "open": {"axis": (0, 1, 0), "deg": 84, "time": 0.2}},
        "button_eject": {"of": "computer", "parts": named(pc, "eject"), "at": at((239.7, 249.4, 36.5)), "press": (-2.5, 0, 0), "works": "flap_fd0", "name": "Eject button"},
    }  # fmt: skip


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


def side_ports(m):
    """The two DB-9 of the bay underneath, sunk in their dark openings; five pins towards the desk."""
    out = []
    for x in SOCKETS:
        z, y0, y1 = 22.0, 103.6, 112.0
        hole = [(x - 11.3, 14.5), (x + 11.3, 14.5), (x + 11.3, BAY_ROOF), (x - 11.3, BAY_ROOF)]
        well = geo.loft("db9", [geo.xz(hole, y0), geo.xz(hole, y1)], m["void"], False, True)
        rear = max(well.data.polygons, key=lambda p: p.center.y)
        if rear.normal.y > 0:
            well.data.flip_normals()
        outer, face = dee(x, z, 18.9, 9.9, 2.8, True), dee(x, z, 16.9, 7.9, 2.2, True)
        sh = geo.loft("db9s", [geo.xz(outer, y1), geo.xz(outer, y0 + 0.8), geo.xz(face, y0 + 0.8), geo.xz(face, y1 - 0.8)], m["socket"], False, False)
        lip = min(sh.data.polygons, key=lambda p: p.center.y)
        if lip.normal.y > 0:
            sh.data.flip_normals()
        out += [well, sh]
        for n, dz in ((5, -1.42), (4, 1.42)):
            out += [geo.box("pin", (1.0, 5.6, 1.0), (x + (i - (n - 1) / 2) * 2.77, y1 - 3.6, z + dz - 0.5), m["pin"], 0, 0) for i in range(n)]
    return out


def under(m, arts):
    out = []
    r, u = (-1, 0, 0), (0, 1, 0)
    pts = [(x, y, 3.96) for x, y in geo.rrect(200, 51, 2.4, 3, 0, 184.4)]
    out.append(pic(m, arts, "rating", pts, (0, 184.4, 3.96), r, u, "underprint"))
    for n, x, y, s in (("i_joystick", 195.3, 117.4, 0.8), ("i_I", 195.3, 109.8, 0.7), ("i_joystick", 166.5, 117.4, 0.8), ("i_mouse", 156.9, 117.2, 0.8), ("i_O", 162.7, 109.8, 0.7)):
        out.append(mark(m, arts, n, (x, y, 2.92), r, u, s))
    for x, y in ((-209, 283), (207.5, 282.5), (-210.5, 47.6), (210.8, 47.6)):
        ring = lambda q, z, x=x, y=y: [Vector((x + q * math.cos(i * math.tau / 28), y + q * math.sin(i * math.tau / 28), z)) for i in range(28)]  # noqa: E731
        out.append(geo.loft("foot", [ring(6.8, 4), ring(6.8, 1.2), ring(6.4, 0.4), ring(5.6, 0)], m["rubber"], False, True))
    for a, y in ((-157, 283), (-49.5, 273), (56, 254.5), (188, 261), (-228, 28), (-45.5, 17.5), (228, 28), (-127.5, 271), (-199, 178), (-128, 178)):
        z = 6.4 if y > 40 else 16.8
        pts = [(-a + 2.8 * math.cos(i * math.tau / 10), y + 2.8 * math.sin(i * math.tau / 10), z) for i in range(10)]
        out.append(pic(m, arts, "cross", pts, (-a, y, z), r, u))
    out.append(geo.loft("bump", [[Vector((-1 + q * math.cos(i * math.tau / 10), 65 + q * math.sin(i * math.tau / 10), z)) for i in range(10)] for q, z in ((2.4, 3.4), (2.2, 2.4), (1.2, 1.8))], m["base"], False, True))
    head = [(177.4 + 2.6 * math.cos(i * math.tau / 10), 80 + 2.6 * math.sin(i * math.tau / 10), BAY_ROOF - 0.5) for i in range(10)]
    out.append(pic(m, arts, "cross", head, (177.4, 80, BAY_ROOF - 0.5), r, u))
    return out


def fills(m):
    v = m["void"]
    return [block("fill_rear", -219, 219, 279.5, 281, 10, 46, v), block("fill_switch", -110, -78, 286.2, 287.2, 27.5, 38, v), block("fill_reset", -199, -188.5, 286.2, 287.2, 11.5, 21, v), block("fill_floor", -203, 141, 27, 278, 13.5, 14.5, v), block("fill_floor", 141, 214, 113, 278, 13.5, 14.5, v), block("fill_grille", -230, 230, 172, 286, 60, 61.5, v)]
