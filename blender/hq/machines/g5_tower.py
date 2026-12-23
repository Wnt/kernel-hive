"""Front, rear and assembly of the Power Mac G5 tower. Places on the two perforated faces are given as (u, v), half hole
pitches from the middle to the viewer's right and downwards, as they were read from Apple's drawing (g5.sources.md)."""

import math

import geo
import parts as pt
import ports

from machines import g5_ports as gp
from machines import g5_shell as sh

DOOR = (-26.8, 26.4, -62.5, -53.5)
STRIP = (-26.7, -21.5, 13.5, 44.5)
CTRL = -24.1  # column of the front controls
LATCH = (-27.0, -20.9, -43.5, -12.5)
SLOTS = (-7.4, 27.0, -43.5, -12.5)
PORTS = (17.4, 27.0, -9.5, 55.5)
INLET = (-6.9, 6.8, 56.5, 68.5)
FANS = ((0.1, 5.4, 45.2), (0.1, 39.3, 45.2))
PORT_U, ICON_U = 23.3, 19.1
CARD_V = (-38.9, -31.9, -24.9, -18.0)  # middles of the three PCI covers and of the graphics card
FRONT = sh.Lattice(-1, 0, (DOOR, STRIP))
REAR = sh.Lattice(1, 1, (LATCH, SLOTS, PORTS, INLET), FANS)
SCREWS = []  # each takes the place of a hole beside a fan


def _screws():
    for cu, cv, r in FANS:
        for a in (52, 128, 205, 270, 345):
            u, v = cu + (r + 4.2) * math.cos(math.radians(a)) / sh.HU, cv - (r + 4.2) * math.sin(math.radians(a)) / sh.HV
            near = [(math.hypot((q - u) * sh.HU, (w - v) * sh.HV), q, w) for w in range(int(v) - 3, int(v) + 4) for q in REAR.holes(w)]
            spot = min(near)[1:]
            REAR.skip.add(spot)
            SCREWS.append(spot)


_screws()
UP = 0.5  # height of the pads under the feet


def face(lat):
    return lat.side * sh.FACE_Y


def off(lat, u, v, y=0.0):
    return (-lat.side * u * sh.HU, face(lat) + lat.side * y, sh.MID - v * sh.HV)


def mark(m, arts, lat, name, h, u, v, y=0.05):
    return pt.mark(m, arts, name, h, off(lat, u, v, y), (-lat.side, 0, 0))


def zone(lat, z):
    """(w, h, centre x, centre z) of a blank zone in mm."""
    return ((z[1] - z[0]) * sh.HU, (z[3] - z[2]) * sh.HV, -lat.side * (z[0] + z[1]) / 2 * sh.HU, sh.MID - (z[2] + z[3]) / 2 * sh.HV)


def front(m, arts):
    y = face(FRONT)
    mesh = [FRONT.sheet("mesh_front", m["perf"], m["mplain"])]
    out = FRONT.edge("rim_front", m["alu"])
    # optical drive door: a flat plate, a little sunk, with a sharp-edged opening round it
    w, h, cx, cz = zone(FRONT, DOOR)
    out.append(geo.prism("optical_door", geo.rrect(w - 0.04, h - 0.04, 1.58, 2, cx, cz), "y", y + 0.02, y + 2.4, m["alu"]))
    # its slit is 0.3 mm wide: as a gap it would break into dashes far away, as a print it fades out evenly
    out.append(geo.decal("door_slit", w + 2, h + 2, (cx, y - 0.04, cz), (1, 0, 0), (0, 0, 1), m["decal"], arts["door_slit"][0]))
    out.append(geo.loft("door_edge", [geo.xz(geo.rrect(w, h, 1.6, 2, cx, cz), t) for t in (y, y + 6)], m["alu"], False, False))
    out.append(geo.box("fill_door", (w - 0.2, 1, h - 0.2), (cx, y + 3.4, cz - h / 2 + 0.1), m["well"], 0))
    out += FRONT.corners("door_corner", DOOR, 1.6, m["mplain"], 2)
    plate = FRONT.plate("strip", STRIP, m["alu"])
    x, z = off(FRONT, CTRL, 0)[0], lambda v: off(FRONT, 0, v)[2]
    # status light, power button, headphones, USB, FireWire, one below the other
    geo.cut(plate, [geo.cylinder("c", 0.45, y - 3, y + 5, "y", None, (x, z(14.9)), 12)])
    out.append(geo.cylinder("led", 0.45, y + 0.3, y + 2, "y", m["dark"], (x, z(14.9)), 12))
    geo.cut(plate, [geo.cylinder("c", 6.6, y - 3, y + 5, "y", None, (x, z(18.8)), 32)])
    btn = [(6.45, 2.5), (6.45, 0.0), (6.2, -0.3), (5.9, -0.3), (5.6, -0.12), (3.0, 0.1)]
    out.append(geo.loft("power_button", [geo.xz(ports.circle(r, 32, x, z(18.8)), y + t) for r, t in btn], m["turned"], False, True))
    out.append(geo.decal("d_spin", 11.6, 11.6, (x, y - 0.34, z(18.8)), (1, 0, 0), (0, 0, 1), m["decal"], arts["spin"][0]))
    out += [mark(m, arts, FRONT, n, h, CTRL, v) for n, h, v in (("headphones", 4.0, 23.1), ("usb", 4.9, 28.2), ("firewire", 4.2, 36.5))]
    out += gp.set_in(plate, gp.audio(m), x, z(25.4), y, True)
    out += gp.set_in(plate, gp.usb_a(m), x, z(32.1), y, True, 1)
    out += gp.set_in(plate, gp.fw400(m), x, z(40.1), y, True, 1)
    out.append(plate)
    out.append(geo.box("fill_front", (190, 1, 424), (0, y + 13, sh.MID - 212), m["black"], 0))
    return mesh, out


def lever(m, arts):
    """Latch of the side panel: a long lever in a recess, its end over a finger well."""
    w, h, cx, cz = zone(REAR, LATCH)
    y = face(REAR)
    top = cz + h / 2
    out = [sh.pit(geo.loft("latch_well", [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 4.5, 4, cx, cz), y + t) for t, i in ((0, 0), (-1.0, 0.4), (-7, 1.0), (-9.5, 3.5))], m["alu"], False, True))]
    ln = 22.9 * sh.HV  # down to v = -20.6
    pts = geo.rrect(w - 1.4, ln, (0.6, 4.2, 4.2, 0.6), 4, cx, top - 0.7 - ln / 2)
    arm = geo.prism("latch_lever", pts, "y", y - 3.0, y + 0.3, m["alu"], 0.5, 2)
    zz = off(REAR, 0, -25.6)[2]
    geo.cut(arm, [geo.box("c", (13.4, 12, 6.0), (cx, y, zz - 3.0), None, 0)])  # window for the lock tab
    out += [arm, geo.box("latch_tab", (14.6, 0.8, 7.0), (cx, y - 2.9, zz - 3.5), m["steel"], 0)]
    out.append(pt.mark(m, arts, "lock", 5.0, (cx, y + 0.36, off(REAR, 0, -28.4)[2]), (-1, 0, 0)))
    return out


def slots(m, arts):
    w, h, cx, cz = zone(REAR, SLOTS)
    y = face(REAR)
    deep = y - 5.0
    left = off(REAR, SLOTS[0], 0)[0]  # x falls towards the viewer's right
    zs = [off(REAR, 0, v)[2] for v in CARD_V]
    # top and viewer's left edge drop straight to the covers; the right-hand and the lower wall slope in
    x1, x2, z1, z2 = left - w + 9.4, left - 0.9, zs[3] - 8.6, cz + h / 2 - 0.9
    floor = geo.rrect(x2 - x1, z2 - z1, 3.0, 3, (x1 + x2) / 2, (z1 + z2) / 2)
    rings = [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 3.4, 3, cx, cz), t) for t, i in ((y, 0), (y + 0.3, 0.3), (y - 0.3, 0.7))]
    out = [geo.loft("slot_frame", [*rings, geo.xz(floor, deep)], m["alu"], False, False)]

    def bar(name, u0, u1, zc, hh, y0, y1, mat, r=0.3):
        return geo.prism(name, geo.rrect(u1 - u0, hh, r, 4, left - (u0 + u1) / 2, zc), "y", y0, y1, mat)

    back = geo.prism("slot_plate", geo.rrect(w - 4.6, h - 4.6, 3, 2, cx, cz), "y", deep - 1.2, deep, m["alu"])
    geo.cut(back, [geo.box("c", (91.5, 6, 13.6), (left - 48.4, deep, z - 6.8), None, 0) for z in zs])
    out.append(back)
    for i, z in enumerate(zs):
        out.append(bar(f"slot_cover_{i + 1}" if i < 3 else "agp_bracket", 1.6, 93.4, z, 13.0, deep - 2.4, deep - 1.4, m["alu" if i < 3 else "chromate"]))
        if i < 3:
            out.append(geo.bevel(emb := bar(f"slot_cover_{i + 1}_emboss", 4.4, 86, z, 9.4, deep - 1.5, deep - 0.9, m["alu"], 4.6), 0.4, 1) or emb)
        for dz in (8.3, 10.6):  # the two pressed ribs above every slot
            out.append(geo.bevel(rib := bar("slot_rib", 7, 94, z + dz, 1.7, deep - 0.2, deep + 0.7, m["alu"], 0.8), 0.35, 1) or rib)
    a, b = (left - w + 0.7, y - 0.3), (x1, deep)  # the slots' numbers on the sloping wall, 1 for the graphics card
    ln = math.dist(a, b)
    run = ((a[0] - b[0]) / ln, (a[1] - b[1]) / ln, 0)
    for i, z in enumerate(zs):
        at = ((a[0] + b[0]) / 2 - run[1] * -0.08, (a[1] + b[1]) / 2 + abs(run[0]) * 0.08, z)
        out.append(pt.mark(m, arts, f"slot_{4 - i}", 4.4, at, run))
    out.append(geo.box("fill_slots", (w - 5, 1, h - 5), (cx, deep - 6, cz - h / 2 + 2.5), m["black"], 0))
    # graphics card: DVI at the viewer's left, ADC at the right
    z = zs[3]
    f = deep - 1.4
    card = len(out)
    dx, ax = left - 26.1, left - 73.0
    dv, o = geo.rrect(24.4, 8.8, 0.9, 1), geo.rrect(25.8, 10.2, 1.4, 1)
    out.append(ports.turned("dvi", [(o, f), (o, f + 4.6), (dv, f + 4.6), (dv, f + 0.6)], m["steel"], dx, z))
    out.append(ports.plate("dvi_face", dv, dx, z, f + 3.9, m["sheet"], arts["dvi"][0], (24.4, 8.8)))
    out += [ports.standoff(m, dx + s * 15.9, z, f, 4.6, 2.5) for s in (-1, 1)]
    ad = ports.rounded([(12.9, 4.3), (-12.9, 4.3), (-14.5, 0), (-12.9, -4.3), (12.9, -4.3), (14.5, 0)], 1.2, 2)
    ao = [(p * 1.05, q * 1.18) for p, q in ad]
    out.append(ports.turned("adc", [(ao, f), (ao, f + 4.2), (ad, f + 4.2), (ad, f + 0.6)], m["steel"], ax, z))
    out.append(ports.plate("adc_face", ad, ax, z, f + 3.6, m["sheet"], arts["adc"][0], (29.0, 8.8)))
    out += [ports.standoff(m, ax + s * 18.2, z, f, 3.4, 1.8) for s in (-1, 1)]
    out.append(pt.mark(m, arts, "monitor", 6.0, (left - 48.0, f + 0.05, z), (-1, 0, 0)))
    for o in out[card:]:  # they come out with agp_bracket
        o.name = f"agp_{o.name.split('.')[0]}"
    return out


def grille(m, c):
    """Fan opening: moulded grid on the diagonal, 8.75 mm apart, pale flat bars over darker sloping walls."""
    x, y, z = off(REAR, c[0], c[1])
    r = c[2]

    def circ(q, n=56):
        return ports.circle(q, n, x, z)

    out = [geo.loft("fan_rim", [geo.xz(circ(r + 0.15), y + 0.02), geo.xz(circ(r - 0.45), y + 0.06), geo.xz(circ(r - 0.6), y - 2.0)], m["mplain"], False, False)]
    out += [sh.pit(geo.loft("fan_wall", [geo.xz(circ(r - 0.6), y - 0.4), geo.xz(circ(r - 1.0), y - 7.0)], m["slope"], False, False))]
    pitch = 8.75
    k = int(r / pitch)
    s2 = math.sqrt(0.5)
    for s in (-1, 1):
        for i in range(-k, k + 1):
            d = i * pitch
            ln = math.sqrt(max(0.0, (r - 0.6) ** 2 - d * d))
            if ln < 2:
                continue
            px, pz = x - s * s2 * d, z + s2 * d
            t = y - 0.5 - (0.03 if s > 0 else 0.0)

            def quad(w, px=px, pz=pz, ln=ln, s=s):
                return [(px + s2 * a - s * s2 * b, pz + s * s2 * a + s2 * b) for a, b in ((-ln, -w), (ln, -w), (ln, w), (-ln, w))]

            out.append(geo.loft("fan_grid", [geo.xz(quad(0.58), t), geo.xz(quad(0.65), t - 0.35)], m["grid"], True, False))
            out.append(geo.loft("fan_slope", [geo.xz(quad(0.65), t - 0.35), geo.xz(quad(1.3), t - 6.0)], m["slope"], False, False))
    out.append(ports.plate("fill_fan", ports.circle(r + 0.2, 24), x, z, y - 7.2, m["black"]))
    return out


def rear(m, arts):
    y = face(REAR)
    mesh = [REAR.sheet("mesh_rear", m["perf"], m["mplain"])]
    out = REAR.edge("rim_rear", m["alu"]) + lever(m, arts) + slots(m, arts)
    for f in FANS:
        out += grille(m, f)
    for u, v in SCREWS:
        q = off(REAR, u, v)
        out.append(geo.cylinder("fan_screw", 1.9, y - 1, y + 0.4, "y", m["steel"], (q[0], q[2]), 10))
        out.append(ports.plate("fan_screw_x", ports.circle(0.7, 6), q[0], q[2], y + 0.45, m["dark"]))
    out += REAR.corners("latch_corner", LATCH, 4.5, m["mplain"]) + REAR.corners("slot_corner", SLOTS, 3.4, m["mplain"])
    plate = REAR.plate("port_plate", PORTS, m["alu"])
    x = off(REAR, PORT_U, 0)[0]

    def z(v):
        return off(REAR, 0, v)[2]

    col = [(gp.antenna(m), -6.7), (gp.antenna(m), -2.7), (gp.toslink(m), 2.9), (gp.toslink(m), 8.8), (gp.audio(m), 13.9), (gp.audio(m), 18.9),
           (gp.usb_a(m, tongue="tongue_d"), 23.7), (gp.usb_a(m, tongue="tongue_d"), 27.6), (gp.fw400(m), 31.9), (gp.fw800(m), 36.9), (gp.modular(m, 12.0, 11.8, 8, 3.5), 43.3),
           (gp.modular(m, 11.0, 9.8, 4, 3.3), 50.0)]  # fmt: skip
    for made, v in col:
        out += gp.set_in(plate, made, x, z(v), y)
    out.append(plate)
    for n, h, v in (("airport", 4.4, -6.7), ("bluetooth", 4.0, -2.7), ("out", 1.6, 2.9), ("optical", 3.6, 5.9), ("in", 1.8, 8.8), ("speaker", 4.0, 13.9),
                    ("linein", 3.8, 18.9), ("usb", 4.9, 25.6), ("firewire", 4.0, 31.9), ("firewire", 4.0, 36.9), ("ethernet", 4.0, 43.3), ("phone", 3.8, 50.0)):  # fmt: skip
        out.append(mark(m, arts, REAR, n, h, ICON_U, v))
    seat = REAR.plate("inlet_plate", INLET, m["alu"])
    out += gp.set_in(seat, gp.inlet(m), off(REAR, 0, 0)[0], z(62.3), y)
    out.append(seat)
    out.append(geo.box("fill_rear", (190, 1, 424), (0, y - 19, sh.MID - 212), m["black"], 0))
    return mesh, out


def underside(m, arts):
    out = []
    z = sh.MID - sh.HALF
    dn = ((0, 1, 0), (1, 0, 0))  # read with the access side up
    for sx in (-1, 1):
        for y in (-150, 150):
            out.append(geo.cylinder("disc", 5.6, z - 0.8, z + 0.1, "z", m["steel"], (sx * 48, y), 24))
            out.append(geo.decal("d_cross", 4.6, 4.6, (sx * 48, y, z - 0.85), (-1, 0, 0), (0, 1, 0), m["decal"], arts["cross"][0]))
    out.append(geo.prism("rating_plate", geo.rrect(28, 54, 2.5, 3, 0, -94), "z", z - 0.25, z + 0.1, m["plate"]))
    out.append(pt.wide(m, arts, "rating", 46, (0, -94, z - 0.32), *dn))
    out.append(pt.wide(m, arts, "fcc", 176, (5, 34, z - 0.06), *dn))
    out.append(pt.wide(m, arts, "approvals", 87, (-11, -10.5, z - 0.06), *dn))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(geo.prism("pad", geo.rrect(8.6, 40, 1.8, 2, sx * 68, sy * 209), "z", -UP, 0.4, m["pad"], 0.2, 1))
    return out


def tower(m, arts):
    """(perforated sheets, parts that stay, parts of the access panel), standing on z = 0."""
    mesh, body = front(m, arts)
    more, back = rear(m, arts)
    mesh += more
    body += back
    body += [sh.skin("skin", m["alu"]), sh.deck(m, True), sh.deck(m, False), *sh.frame(m), *underside(m, arts)]
    door = sh.side_panel(m)
    body.append(pt.mark(m, arts, "apple_side", 139.0, (-(sh.X + 0.05), 0, 269), (0, -1, 0)))
    door.append(pt.mark(m, arts, "apple_side", 139.0, (sh.X + 0.05, 0, 269), (0, 1, 0)))
    for o in [*mesh, *body, *door]:
        geo.move(o, (0, 0, UP))
    return mesh, body, door


def far(m):
    """Few-sided tower for the far version."""
    k = m["alu"]
    ob = [sh.skin("f", k, 4, sh.quarter(3), 0, False)]
    hh, fy = sh.HALF, sh.FACE_Y
    b = sh.BEND
    q = [(-fy + b, sh.MID - hh), (fy - b, sh.MID - hh), (fy, sh.MID - hh + b), (fy, sh.MID + hh - b), (fy - b, sh.MID + hh), (-fy + b, sh.MID + hh), (-fy, sh.MID + hh - b), (-fy, sh.MID - hh + b)]
    ob.append(geo.prism("f", q, "x", -98.6, 98.6, k))
    ob.append(geo.box("f", (sh.X - 98.6, sh.D, sh.H - 2 * sh.SEAM), ((sh.X + 98.6) / 2, 0, sh.SEAM), k, 0))
    return [geo.move(o, (0, 0, UP)) for o in ob]


def far_mesh(m):
    """The hole pattern of the far version: whole rectangles with the same repeating picture, a little proud of the box."""
    f = sh.flat_perf("perf_far", FRONT, [DOOR, STRIP], m["perffar"], -0.8)
    rz, n = [LATCH, SLOTS, PORTS, INLET], 9
    for c, v, r in FANS:  # the round openings as steps
        for i in range(n):
            w = math.sqrt(1 - ((2 * i + 1) / n - 1) ** 2) * r / sh.HU
            rz.append((c - w, c + w, v + (2 * i / n - 1) * r / sh.HV, v + (2 * i / n + 2 / n - 1) * r / sh.HV))
    r = sh.flat_perf("perf_far", REAR, rz, m["perffar"], -0.8)
    return geo.move(geo.join([f, r], "perf_far"), (0, 0, UP))
