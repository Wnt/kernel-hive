"""Rear of the Presario 5000 tower: power supply with its fan, port shield, card slots, vent, thumb latch.
Seen from behind, +X is on the left; the sheet is at y = 0 of the case's frame. Positions are read through the fitted
camera of photo 14 of listing 407218902937, connector sizes from the standards in ports.py.
"""

import math

import geo
import pipeline as pl
import ports

from machines import presario5000_case as case

Y = -1.6  # face of the bare steel sheet, just inside the painted frame
SHIELD = -5.0
FAN = (8.4, 319.2)
VGA = (0.0, 70.8)  # connector of the graphics card
PS2 = {"keyboard": (61.0, 250.2), "mouse": (46.0, 250.2)}
USB = (62.8, 55.2)
SLOTS = (92.0, 72.0, 52.0, 32.0)


def on_side(obs, x, z, y=0.0):
    """A connector built upright at the origin, turned so that its top points to the right, as on this machine."""
    return [geo.move(o, (x, y, z), (0, -90, 0)) for o in obs]


def rivet(m, x, z, y, r=3.2):
    c = ports.circle
    return [ports.turned("rivet", [(c(r, 9), y - 0.2), (c(r * 0.92, 9), y + 0.5), (c(r * 0.5, 9), y + 0.75), (c(r * 0.36, 9), y + 0.2)], m["galv"], x, z),
            ports.plate("rivhole", c(r * 0.38, 8), x, z, y + 0.25, m["dark"])]  # fmt: skip


def phil(m, arts, x, z, y, r=3.4, mat="galv"):
    return ports.screw(m, arts, x, z, y, r, 1.9, mat, 10)


def frame(m):
    """Painted edges of the case folded in round the rear: narrow on the left, wide and notched on the right."""
    outer = [(88.9, 0.2), (88.9, 366.5), (87.5, 367.8), (-87.5, 367.8), (-88.9, 366.5), (-88.9, 331.6)]
    inner = [(-79.0, 331.6), (-79.0, 361.0), (-73.2, 355.4), (-39.0, 355.4), (-39.0, 362.4), (54.3, 362.4), (59.4, 355.7), (76.3, 355.7), (81.2, 358.6),
             (81.2, 281.2), (74.6, 281.2), (74.6, 266.0), (80.6, 266.0), (80.6, 0.2)]  # fmt: skip
    out = [geo.prism("frame", outer + inner, "y", -1.0, 0.0, m["paint"], 0.25, 1)]
    for s in (-1, 1):  # folds of the corners
        x0, x1 = (87.6, 81.4) if s > 0 else (-88.0, -80.0)
        out.append(geo.tube("fold", [(x0, 0.05, 366.2), ((x0 + x1) / 2, 0.05, 363), (x1, 0.05, 359.4)], 0.35, m["dark"], 5, 2))
    return out


def panel_edge(m):
    """Rear flange of the side panel: three broad tabs with the slots between them."""
    pts = [(-88.9, 0.6), (-88.9, 330.4), (-77.8, 330.4), (-77.8, 298.0), (-84.2, 296.8), (-84.2, 232.0), (-79.0, 231.5), (-80.4, 151.6), (-85.0, 150.6), (-85.0, 132.0), (-79.2, 131.6),
           (-79.4, 51.6), (-83.2, 50.6), (-83.2, 34.2), (-78.8, 34.0), (-79.2, 0.6)]  # fmt: skip
    out = [geo.prism("panel_flange", pts, "y", -1.0, 0.0, m["paint"], 0.25, 1)]
    for x, z in ((-84.0, 322.6), (-84.4, 15.0)):
        c = ports.circle
        out.append(ports.turned("eyelet", [(c(3.4, 12), -0.2), (c(3.2, 12), 0.5), (c(1.9, 12), 0.5), (c(1.7, 12), -1)], m["galv"], x, z))
        out.append(ports.plate("eyehole", c(1.8, 12), x, z, -0.9 + 1.0, m["void"]))
    return out


def sheet(m):
    """The bare steel rear wall with its openings."""
    ob = geo.box("rear_wall", (170.5, 1.0, 364), (0, Y - 0.5, 1.4), m["zinc"], 0)
    slot = ports.rounded([(76.4, 107), (26.8, 107), (26.8, 104), (26.0, 99.0), (-34.0, 99.0), (-34.0, 19.5), (76.4, 19.5)], 5.0, 3)
    shield = ports.rounded([(76.4, 107.6), (76.4, 261.6), (26.9, 261.6), (26.9, 107.6)], 5.5, 3)
    psu = [(80, 276), (80, 361), (-36, 361), (-36, 276)]
    geo.cut(ob, [geo.prism("s", p, "y", -9, 5, None) for p in (slot, shield, psu)], m["galv"])
    holes = []
    for x, z, r in (*vent(), *[(sx, sz, 3.9) for sx, sz in ((12.2, 246.0), (-70.8, 246.0), (12.2, 163.5), (-70.8, 163.5))],
                    *[(sx, sz, 2.4) for sx, sz in ((6.3, 240.6), (-65.4, 241.0), (6.3, 169.0), (-65.6, 169.2))]):  # fmt: skip
        holes.append(geo.prism("s", ports.circle(r, 12 if r > 3 else 8, x, z), "y", -9, 5, None))
    geo.cut(ob, holes, m["galv"])
    return spangled(case.one_sided(ob, (0, -1, 0)))


def spangled(ob):
    """Lay the spangle picture flat over the rear wall, 200 x 400 mm."""
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (c.x / 200 + 0.5, (c.z + 10) / 400)
    return ob


def vent():
    """87 round holes: eleven rows, 4 7 8 9 10 11 10 9 8 7 4 of them, 7.35 mm apart up and 8.55 mm sideways."""
    out = []
    for i, n in enumerate((4, 7, 8, 9, 10, 11, 10, 9, 8, 7, 4)):
        z = 204.8 + (5 - i) * 7.35
        out += [(-29.2 + (j - (n - 1) / 2) * 8.55, z, 3.15) for j in range(n)]
    return out


def supply(m, arts):
    """Power supply: grey steel face with rolled teeth on its right, 92 mm fan behind a wire guard, mains inlet."""
    teeth = [(-36.2, 362.0)]
    for i in range(8):
        z = 353.0 - i * 9.6
        teeth += [(-37.0, z), (-41.6, z - 0.7), (-42.0, z - 1.6), (-42.0, z - 6.4), (-41.6, z - 7.3), (-37.0, z - 8.0)]
    pts = [(80.4, 272.0), (80.4, 362.0), *teeth, (-36.2, 272.0)]
    face = geo.prism("psu_face", pts, "y", Y - 1.0, Y + 0.7, m["psu"])
    fx, fz = FAN
    oct_ = [(fx + 45.2, fz - 24), (fx + 45.2, fz + 24), (fx + 34, fz + 43), (fx - 25, fz + 43), (fx - 44.2, fz + 24), (fx - 44.2, fz - 27), (fx - 22, fz - 44.6), (fx + 24, fz - 44.6)]
    geo.cut(face, [geo.prism("s", oct_, "y", -9, 5, None)], m["dark"])
    geo.cut(face, [geo.box("s", (19.4, 20, 27.0), (67.0, 0, 312.3), None, 0)], m["dark"])
    f = Y + 0.7
    out = [face, geo.box("fill_supply", (148, 128, 82), (6, -80, 276), m["galv"], 0)]
    for k in range(4):
        out.append(rolled(m, -39.6, 349.0 - 19.2 * k, f))
    # the fan
    out.append(geo.prism("fan_back", geo.rrect(90, 90, 8, 3, fx, fz), "y", -16, -15, m["void"]))
    out.append(geo.loft("fan_duct", [geo.xz(ports.circle(44.0, 40, fx, fz), y) for y in (-4.2, -15.5)], m["black"], False, False))
    ring = ports.circle(44.0, 40, fx, fz)
    edge = []
    for x, z in ring:  # the square body of the fan, as far as its opening shows it
        k = 46.5 / max(abs(x - fx), abs(z - fz))
        edge.append((fx + (x - fx) * k, fz + (z - fz) * k))
    out.append(geo.loft("fan_lip", [geo.xz(ring, -4.2), geo.xz(edge, -4.2)], m["black"], False, False))
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.3
        rows = []
        for r in (17, 26, 35, 43):
            t0, t1 = a + (r - 17) * 0.006, a + (r - 17) * 0.006 + 0.62
            rows.append([geo.Vector((fx + r * math.cos(t), y, fz + r * math.sin(t))) for t, y in ((t0, -6.4), (t1, -13.0), (t1, -13.8), (t0, -7.2))])
        out.append(geo.loft("fan_blade", rows, m["black"]))
    out.append(geo.cylinder("fan_hub", 18.0, -13, -4.6, "y", m["black"], (fx, fz), 28))
    out.append(geo.cylinder("fan_label", 15.6, -4.7, -4.45, "y", m["label"], (fx, fz), 28))
    for sx in (-1, 1):  # stator struts
        out.append(geo.move(geo.box("strut", (4, 1.6, 52), (0, 0, 16), m["black"], 0), (fx, -4.6, fz), (0, 45 * sx + 180, 0)))
    y = f + 2.2
    for r in (41.7, 34.1, 26.4, 18.9, 11.4):
        n = 44 if r > 30 else 30 if r > 15 else 20
        loops = [[geo.Vector((fx + (r + 0.68 * math.cos(q)) * math.cos(t), y + 0.68 * math.sin(q), fz + (r + 0.68 * math.cos(q)) * math.sin(t))) for q in (0.52, 2.62, 4.71)]
                 for t in [2 * math.pi * i / n for i in range(n)]]  # fmt: skip
        out.append(geo.loft("guard", loops, m["bright"], closed=True))
    d = 41.25
    for s in (-1, 1):
        v = [(-d, 0.4, s * d), (-d + 4, 1.4, s * (d - 6)), (-30, 1.6, s * 29.6), (-15, 1.7, s * 14.6), (-5.5, 1.7, s * 6.0), (0, 1.7, s * 4.2)]
        path = [(fx + a, y + b, fz + c) for a, b, c in v] + [(fx - a, y + b, fz + c) for a, b, c in v[-2::-1]]
        out.append(geo.tube("guard_arm", path, 0.7, m["bright"], 5, 2))
        for q in (-1, 1):
            sx, sz = fx + q * d, fz + s * d
            eye = [(sx + 4.3 * math.cos(math.radians(t)), y - 0.6, sz + 4.3 * math.sin(math.radians(t))) for t in range(0, 331, 41)]
            out.append(geo.tube("guard_eye", eye, 0.7, m["bright"], 4, 1))
            out += phil(m, arts, sx, sz, f, 3.7)
    out += on_inlet(m)
    for z in (345.8, 305.8):
        out += phil(m, arts, 67.2, z, f, 3.3)
    for x, z in ((77.0, 362.0), (-41.6, 360.4), (76.9, 273.2), (-41.8, 274.5)):
        out += roundhead(m, arts, x, z, 0.0 if x > 0 or z > 300 else f)
    return out


def rolled(m, x, z, y):
    """Round tooth with its spot weld."""
    return geo.cylinder("weld", 1.5, y - 0.1, y + 0.45, "y", m["steel"], (x, z), 8)


def on_inlet(m):
    """IEC 60320 C14 inlet standing on its side, bevelled corners to the right. Frame 31 x 23.4 mm as in the photo."""
    x, z, f = 67.0, 325.8, Y + 0.7
    rim, well = ports.iec_outline(31.0, 23.2, 5.5, 1.2), ports.iec_outline(24.6, 17.0, 4.6, 1.2)
    ob = ports.turned("iec", [(rim, -1), (rim, 1.6), (ports.iec_outline(30.0, 22.2, 5.3, 1.0), 2.2), (ports.iec_outline(25.4, 17.8, 4.8, 1.2), 2.2), (well, 1.4), (well, -13)], m["black"], 0, 0, False, True)
    return [geo.move(o, (x, f, z), (0, 90, 0)) for o in (ob, *ports.blades(m, 0, 0, -1.0))]


def roundhead(m, arts, x, z, y):
    """Black case screw: round head with a cross recess."""
    c = ports.circle
    out = [ports.turned("csw", [(c(4.7, 16), y - 0.2), (c(4.7, 16), y + 1.4), (c(4.1, 16), y + 2.3), (c(2.6, 16), y + 2.7)], m["black"], x, z, False, True)]
    rect = arts["cross"][0]
    out.append(geo.decal("d_cross", 4.4, 4.4, (x, y + 2.76, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out


def shield(m, arts):
    """The motherboard's port shield, 49 x 154 mm in sight, set back 3.4 mm behind the wall."""
    y = SHIELD
    plate = geo.box("shield", (48.8, 0.6, 153.2), (51.6, y - 0.3, 107.9), m["zinc"], 0)
    holes = [geo.cylinder("s", 5.6, -20, 5, "y", None, p, 20) for p in PS2.values()] + [geo.box("s", (5.6, 20, 13.4), (x, y, 116.6), None, 0) for x in USB]
    geo.cut(plate, [*holes, geo.box("s", (13.0, 20, 15.0), (44.0, y, 115.8), None, 0)], m["void"])
    out = [spangled(plate)]
    out += [geo.box("shield_rib", (1.2, 3.2, 150), (x, y + 1.5, 109.5), m["galv"], 0.3, 1) for x in (71.8, 28.6)]
    out.append(geo.box("shield_rib", (44, 3.2, 1.2), (50.2, y + 1.5, 109.2), m["galv"], 0.3, 1))
    for (x, z), art_name in ((PS2["keyboard"], "md_purple"), (PS2["mouse"], "md_green")):
        out += on_side(ports.minidin(m, arts, 0, 0, 0, art_name, 4.75, 1.6), x, z, y)
        out.append(ports.turned("mdseat", [(ports.circle(7.0, 24), y + 0.1), (ports.circle(6.2, 24), y + 0.5)], m["galv"], x, z))
    for x, z in ((62.7, 221.3), (43.5, 149.6)):
        out += _dplate(m, x, z, 12.8, 21.4, 24.99, y)
        parts = ports.dsub({**m, "dark": m["teal"]}, arts, 9, 0, 0, 0, None, True, False)
        for pin in [p for p in parts if p.name.startswith("pin")]:
            parts.remove(pin)
            geo.bpy.data.objects.remove(pin)
        for px, pz, _r in ports.rows(9):
            parts.append(ports.turned("pin", [(ports.circle(0.6, 4), 0.4), (ports.circle(0.55, 4), 4.6), (ports.circle(0.2, 4), 5.2)], m["gold"], px, pz, False, True))
        out += on_side(parts, x, z, y + 0.2)
    x, z = 43.5, 204.7
    out += _dplate(m, x, z, 12.8, 41.6, 47.04, y)
    out += on_side(ports.dsub(m, arts, 25, 0, 0, 0, "db25", False, False), x, z, y + 0.2)
    # audio jacks on their raised tongue
    out.append(geo.prism("tongue", geo.rrect(16.6, 34.6, (0.4, 0.4, 3.0, 3.0), 3, 62.6, 151.8), "y", y - 0.4, y + 0.9, m["galv"], 0.3, 1))
    for z, c in ((164.7, "lime"), (152.4, "blue"), (140.4, "pink")):
        out += jack(m, 61.5, z, y + 0.8, c)
    for x in USB:
        out += usb(m, x, 123.3, y)
    out += on_side(ports.rj45(m, 0, 0, 0, 15.6, 13.6, "steel", True), 44.0, 123.3, y + 1.2)
    for x, z in ((55.0, 255.0), (34.0, 255.4), (49.6, 177.8), (33.0, 178.2), (33.4, 140.2), (50.6, 131.4)):
        out.append(ports.plate("ohole", ports.circle(1.25, 10), x, z, y + 0.06, m["void"]))

    def d(name, h, x, z):
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, h * asp, h, (x, y + 0.08, z), (0, 0, -1), (-1, 0, 0), m["decal"], rect))

    d("p_kbd", 4.0, 53.7, 240.6)
    d("p_mouse", 3.4, 36.3, 241.0)
    d("p_A", 3.8, 52.4, 229.2)
    d("p_ser", 3.8, 52.6, 214.6)
    d("p_printer", 5.2, 33.4, 197.0)
    d("p_B", 3.8, 33.2, 157.0)
    d("p_ser", 3.8, 33.4, 147.4 + 0.6)
    for name, z in (("p_lineout", 164.4), ("p_linein", 152.4), ("p_mic", 140.6)):  # these three stand upright
        rect, asp = arts[name]
        h = 1.9 if name == "p_mic" else 2.7
        out.append(geo.decal("d_" + name, h * asp, h, (52.4, y + 0.08, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    d("p_usb", 2.7, 61.4, 131.9)
    d("p_usb", 2.7, 57.2, 131.9)
    d("p_lan", 5.6, 33.0, 122.6)
    return out


def jack(m, x, z, y, tone):
    """3.5 mm audio jack, collar 7.8 mm across."""
    c = ports.circle
    return [ports.turned("ajack", [(c(3.9, 12), y), (c(3.9, 12), y + 2.2), (c(3.4, 12), y + 2.6), (c(1.9, 12), y + 2.4), (c(1.8, 12), y - 1.5)], m[tone], x, z),
            ports.plate("ahole", c(1.8, 14), x, z, y - 1.4, m["black"])]  # fmt: skip


def _dplate(m, x, z, w, h, screws, y):
    """Notched opening of a D connector: a rectangle with a round ear at each end, the steel flange in it and the two
    round, threaded jack posts. Drawn upright, turned like the connector: `h` runs along the pins."""

    def cut(d):
        r, e, half = 3.9 + d, screws / 2, h / 2 + d
        ear = [(e + r * math.cos(t), r * math.sin(t)) for t in [math.radians(a) for a in range(-90, 91, 30)]]
        right = [(half, -w / 2 - d), (half, -r), *ear, (half, r), (half, w / 2 + d)]
        return [*right, *((-a, -b) for a, b in right)]

    gap = geo.face("dgap", [(a, 0.08, b) for a, b in cut(0.6)], (0, 1, 0), m["void"])
    flange = geo.prism("dflange", cut(-0.5), "y", 0.0, 0.35, m["steel"])
    out = [gap, flange]
    c = ports.circle
    for s in (-1, 1):
        q = s * screws / 2
        out.append(ports.turned("post", [(c(3.0, 8), 0.3), (c(3.0, 8), 3.6), (c(2.6, 8), 4.6), (c(1.8, 8), 5.0), (c(1.5, 8), 3.0)], m["galv"], q, 0))
        out.append(ports.plate("posthole", c(1.55, 10), q, 0, 3.05, m["void"]))
    return on_side(out, x, z, y)


def usb(m, x, z, y):
    """Upright USB A socket: folded shell, black tongue on the left, four contacts."""
    o, i = geo.rrect(6.2, 14.0, 0.5, 1), geo.rrect(5.1, 12.7, 0.3, 1)
    out = [ports.turned("usbs", [(o, y - 0.3), (o, y + 1.4), (i, y + 1.4), (i, y - 8)], m["steel"], x, z), ports.plate("usbb", i, x, z, y - 7.9, m["void"])]
    out.append(geo.box("usbt", (1.9, 8, 10.6), (x + 1.2, y - 3.6, z - 5.3), m["dark"], 0))
    out += [geo.box("usbc", (0.15, 6, 1.1), (x + 0.2, y - 3.4, z + k * 2.3 - 0.55), m["gold"], 0) for k in (-1.5, -0.5, 0.5, 1.5)]
    return out


def slots(m, arts):
    """Four card slots behind their frame; the graphics card is in the second, the others are closed."""
    out = [geo.box("slot_back", (112, 0.8, 91), (21.5, -9.4, 17), m["galv"], 0)]
    for n, z in enumerate(SLOTS):
        out.append(geo.box("bracket", (102, 0.9, 13.6), (16.4, -8.0, z - 6.8), m["cover"], 0.3, 1))
        out += [geo.box("tab_slot", (5.6, 0.3, 10.5), (73.0, -8.9, z - 5.5), m["void"], 0), geo.box("tab_leg", (1.6, 1.0, 7.6), (72.8, -8.7, z - 4.0), m["galv"], 0)]
        if n < 3:
            out.append(geo.prism("slot_rib", geo.rrect(86, 3.0, 1.5, 2, 23.4, z - 10.0), "y", -9.2, -7.2, m["galv"]))
    x, z = VGA
    y = -7.5
    out.append(geo.prism("vgaplate", geo.rrect(30.6, 11.4, 2.0, 3, x, z), "y", y - 0.3, y + 0.5, m["steel"], 0.2, 1))
    out += ports.dsub({**m, "dark": m["blue"]}, arts, 15, x, z, y + 0.4, "vga", False, True, 1, (16.9, 8.3, 24.99))
    # the ledge under the slots
    out.append(geo.box("ledge", (161, 1.0, 13.4), (-1, -0.6, 0.6), m["steel"], 0.3, 1))
    for x, z in ((65.4, 6.2), (19.9, 12.0), (-67.7, 7.4)):
        out += rivet(m, x, z, 0.0, 2.9)
    return out


def latch(m, arts):
    """Ribbed thumb slide that frees the side panel: it stands out 13 mm and moves down 15."""
    prof = [(-2, 292.4), (2, 293.6), (6, 291.6), (9.6, 287.0), (11.8, 280.0), (12.6, 271.0), (12.2, 262.0), (10.4, 254.6), (7.0, 250.4), (2.4, 249.2), (-2, 249.2)]
    out = [geo.prism("latch", prof, "x", -88.4, -75.6, m["latch"], 1.6, 3)]
    for i in range(12):
        z = 290.2 - i * 2.5
        y = next(a[0] + (b[0] - a[0]) * (a[1] - z) / (a[1] - b[1]) for a, b in zip(prof[1:], prof[2:], strict=False) if b[1] <= z <= a[1])
        out.append(geo.cylinder("latch_rib", 0.6, -87.0, -77.0, "x", m["latch"], (y + 0.05, z), 5))
    out.append(geo.loft("latch_mark", [[geo.Vector((-82.0 + a, 12.35 - (260 - z) * 0.21, z)) for a, z in ((-2.1, 259.4), (2.1, 259.4), (0, 256.4))]] * 2, m["shade"], True, False))
    out.append(geo.prism("latch_slot", geo.rrect(9.0, 44.0, 4.0, 3, -73.6, 269.6), "y", Y - 0.2, Y + 0.12, m["dark"]))
    rect, asp = arts["latchmarks"]
    out.append(geo.decal("d_latch", 22, 22 / asp, (-69.0, Y + 0.1, 301.0), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out


def rear(m, arts):
    out = [geo.box("fill_core", (166, 290, 262), (0, -172, 4), m["void"], 0), geo.box("fill_vent", (90, 0.4, 90), (-29.3, -5.4, 160), m["void"], 0),
           *frame(m), sheet(m), *supply(m, arts), *shield(m, arts), *slots(m, arts), *latch(m, arts)]
    for x, z in ((52.3, 265.4), (87.0 - 1.6, 192.7), (21.7, 193.0), (-15.4, 106.2), (-43.1, 60.2), (85.0, 41.7), (-84.2, 345.6)):
        out += rivet(m, x, z, 0.0 if abs(x) > 80 else Y)
    for x, z in ((20.0, 255.2), (19.6, 139.2), (-42.8, 96.4), (-42.8, 27.0)):  # hooks pressed out of the wall
        out.append(geo.box("hook_hole", (6.6, 0.2, 5.0), (x, Y + 0.02, z - 2.5), m["void"], 0))
        out.append(geo.box("hook", (5.8, 1.6, 3.0), (x, Y + 0.3, z - 0.8), m["steel"], 0.4, 1))
    rect, asp = arts["caution"]
    out.append(geo.decal("d_caution", 32, 32 / asp, (8.5, Y + 0.1, 125.2), (-1, 0, 0), (0, 0, 1), m["plate"], rect))
    return out
