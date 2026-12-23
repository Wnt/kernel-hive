"""The closed parts of the main frame: end panels, frame members, doors with their handles, the roof with its aluminium edge, the plinth
and the name plate. Everything is made in the frame of one long face, see cdc6600_layout.Face."""

import geo
from machines import cdc6600_layout as lay
from machines import place


def door(f, m, s0, s1, handle):
    """A flat steel door and its aluminium handle; `handle` = (s0, s1, z0, z1)."""
    ob = f.box("door", (s0, s1), lay.DOOR_D, lay.DOOR_Z, m["grey"], 3.0, 2)
    a, b, z0, z1 = handle
    return [ob, f.box("handle", (a, b), (lay.DOOR_D[0] - 19, lay.DOOR_D[0] + 3), (z0, z1), m["cd_alu"], 1.4, 1)]


def lock(f, m, s, z, d):
    out = [geo.cylinder("lock", 15, d - 3, d + 2, "y", m["cd_dark"], (f.k * s, z), 14)]
    return [*out, geo.cylinder("lock", 9.5, d - 4.4, d - 2.6, "y", m["cd_steel"], (f.k * s, z), 10), f.box("lock", (s - 1, s + 1), (d - 4.8, d - 4), (z - 5, z + 5), m["cd_void"])]


def doors(f, m):
    """(narrow, wide) doors of a face, each a list of parts."""
    s0, s1 = lay.NARROW
    narrow = door(f, m, s0, s1, (28, 52, 1137, 1225))
    w0, w1 = lay.WIDE
    wide = door(f, m, w0, w1, (598, 622, 1166, 1250))
    for part, reach in ((narrow, (50, s0 + 14)), (wide, (621, w0 + 14))):  # the handle's foot passes behind the edge of its door
        z = (1150, 1212) if part is narrow else (1178, 1238)
        part.append(f.box("handle", reach, (lay.DOOR_D[1] - 3, lay.DOOR_D[1] - 0.6), z, m["cd_alu"]))
    return narrow, wide


def frame(f, m, closed=True):
    """Uprights and rails of one face; the open face shows them all."""
    d = (lay.FRAME, lay.FRAME + 40)
    mid = (554, 655)
    out = [f.box("post", s, d, (75, lay.TRIM_Z), m["grey"], 1.5, 1) for s in ((lay.END, 78), mid, (1640, lay.BAY - 0.5))]
    for s in ((78, mid[0]), (mid[1], 1640)):
        out.append(f.box("rail", s, d, (1966, lay.TRIM_Z), m["grey"], 1.2, 1))
    for s, z0, z1 in ((78, mid[0]), 97, 210), ((mid[1], 1640), 75, 135):
        out.append(f.box("rail", s, d, (z0, z1), m["grey"], 1.2, 1))
    if closed:
        out.append(f.box("rail", (78, mid[0]), d, (1093, 1148), m["grey"]))
        out += lock(f, m, 611, 385, lay.FRAME)
    return out


def end(f, m):
    """The refrigeration unit's end of the wing: a cream sheet between two aluminium edges, on the frame of face A."""
    w = lay.WING
    z = (74, lay.TRIM_Z - 1)
    out = [f.box("end", (0.6, lay.END), (48.8, w - 48.8), z, m["cream"], 1.0, 1)]
    for d in ((0, 48), (w - 48, w)):
        out.append(f.box("edge", (0, lay.END), d, z, m["cd_alu"], 2.5, 2))
    out.append(f.box("inner", (4, lay.END + 0.6), (47, w - 47), z, m["grey"]))
    return out


def roof(f, m):
    """Roof sheet and the bright edge round it, in the frame of face A."""
    w, b = lay.WING, lay.BAY
    z = (lay.TRIM_Z + 1, lay.H)
    out = [f.box("trim", (0, 30), (0, w), z, m["cd_alu"], 1.6, 1)]
    for d in ((0, 30), (w - 30, w)):
        out.append(f.box("trim", (30.4, b), d, z, m["cd_alu"], 1.6, 1))
        for i in range(4):
            out.append(geo.cylinder("screw", 4, lay.H - 0.5, lay.H + 1, "z", m["cd_steel"], (f.k * (150 + 460 * i), sum(d) / 2), 6))
    out.append(f.box("roof", (30, b), (30, w - 30), (lay.TRIM_Z + 4, lay.H - 4), m["cd_roof"]))
    out.append(f.box("shade", (6, b), (6, w - 6), (lay.TRIM_Z - 4, lay.TRIM_Z + 2), m["cd_void"]))
    return out


def core(m):
    """Roof of the square between the wings, and the plinth of the whole cross."""
    w, b = lay.WING, lay.SPAN - 2 * lay.PLINTH[1]
    out = [geo.box("roof", (w, w, 14), (0, 0, lay.TRIM_Z + 4), m["cd_roof"], 0)]
    for size in ((b, w - 2 * lay.PLINTH[1]), (w - 2 * lay.PLINTH[1], b)):
        out.append(geo.box("plinth", (*size, lay.PLINTH[0] + 1), (0, 0, 0), m["cd_plinth"], 0))
    place(out, (0, 0, 0), 45)
    return place(out, (0, lay.CROSS_Y, 0))


def name_plate(f, m, arts):
    """Aluminium frame with raised letters over the narrow door, and the number under it."""
    k, s0, top = 1 / 4.177, 93.0, 1957.0
    x = lambda px: s0 + (px - 35) * k  # noqa: E731
    z = lambda py: top - (py - 27) * k  # noqa: E731
    d = lay.DOOR_D[0]
    out = [f.box("plate", (x(35), x(2107)), (d - 9, d + 1), (z(424), z(332)), m["cd_sign"], 0.6, 1)]
    out.append(f.box("plate", (x(35), x(2107)), (d - 9, d + 1), (z(47), z(27)), m["cd_sign"], 0.5, 1))
    for a, b in ((35, 54), (2086, 2107)):
        out.append(f.box("plate", (x(a), x(b)), (d - 9, d + 1), (z(332), z(47)), m["cd_sign"], 0.5, 1))
    mid = z(424) + (z(332) - z(424)) / 2
    for i, (a, b) in enumerate(((0, lay.STRIP), (lay.STRIP, 496))):
        a, b = max(a, 0.8), min(b, 495.2)
        out.append(geo.decal("print", b - a, 20.6, (s0 + (a + b) / 2, d - 9.15, mid), (1, 0, 0), (0, 0, 1), m["print"], arts[f"system{i}"]))
    for path, closed in lay.letters():
        q = [(x(a), z(b)) for a, b in path]
        low = q[0][1] < z(430)
        tail = 0.4 if low and not closed else 0  # not in one plane with the ring of the 6: the baked shade would break up
        out.append(lay.ribbon("letter", q, 6.2, d - (8.5 if low else 6.5) - tail, d + 0.5, m["cd_sign"], closed))
    return out
