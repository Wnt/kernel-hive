"""Rear of the Onyx rack behind its door. Places in the picture rack-rcc2io2.jpg (957 x 1276 px, 1.73 pixels a millimetre);
the InfiniteReality graphics panel too, its wording from SGI's drawing 2-5. Every connector looks to the rear."""

import geo
import ports

from machines.onyx import art as onyx_art
from machines.onyx.shape import arc, captive, hinge_frame, label, pan, plate, screws, slab, turn

Y = 1126.0  # depth of the face of the cage panels


def X(px):
    return -(px - 470) / 1.73


def Z(py):
    return 747 - (py - 890) / 1.73


def bnc(m, x, z, y):
    c, s = ports.circle, m["steel"]
    out = [ports.turned("bnc", [(c(7.0, 20), y), (c(7.0, 20), y + 1.8), (c(4.8, 20), y + 2.2), (c(4.8, 20), y + 13), (c(4.1, 20), y + 13), (c(4.1, 20), y + 5)], s, x, z)]
    out += [ports.plate("bnc_floor", c(4.2, 14), x, z, y + 5, m["black"]), ports.turned("bnc_core", [(c(2.3, 10), y + 5), (c(2.3, 10), y + 11), (c(0.8, 10), y + 11.4)], m["white"], x, z, False, True)]
    return out + [geo.cylinder("bnc_lug", 1.0, *sorted((x + q * 4.5, x + q * 5.9)), "x", s, (y + 10, z), 8) for q in (-1, 1)]


def socket(m, arts, name, x, z, y, r, size):
    """Round DIN socket: steel rim, printed face set back."""
    c = ports.circle
    return [ports.turned("din_rim", [(c(r + 1.0, 28), y), (c(r + 1.0, 28), y + 0.9), (c(r, 28), y + 0.9), (c(r, 28), y - 0.2)], m["steel"], x, z),
            ports.plate("din_face", c(r + 0.05, 28), x, z, y + 0.25, m["print"], arts[name][0], (size, size))]  # fmt: skip


def scsi68(m, arts, x, z, y):
    f, o = ports.dshape(42.6, 6.4, 1.0), ports.dshape(44.6, 8.4, 1.4)
    out = [ports.turned("scsi_shell", [(ports.dshape(47, 10.2, 1.6), y), (o, y + 0.8), (o, y + 5.2), (f, y + 5.2), (f, y + 1)], m["steel"], x, z),
           ports.plate("scsi_face", f, x, z, y + 4.6, m["print"], arts["scsi68"][0], (42.8, 6.6))]  # fmt: skip
    return out + [ports.standoff(m, x + q * 28.4, z, y, 5.0, 2.6) for q in (-1, 1)]


def digital(m, arts, x, z, y):
    """50-way socket of the Sirius Video digital ports."""
    f, o = ports.dshape(33.4, 5.6, 0.8), ports.dshape(35.4, 7.6, 1.2)
    out = [ports.turned("scsi_shell", [(ports.dshape(37.5, 9.4, 1.5), y), (o, y + 0.8), (o, y + 5), (f, y + 5), (f, y + 1)], m["steel"], x, z),
           ports.plate("scsi_face", f, x, z, y + 4.4, m["print"], arts["hd50"][0], (34, 6))]  # fmt: skip
    return out + [ports.standoff(m, x + q * 22, z, y, 4.0, 2.4) for q in (-1, 1)]


def cover(m, arts, name, z0, z1, y=Y, x0=-228.5, x1=228.5):
    """Hinged cage cover with its captive screws and caution label."""
    out = [pan(name, x0, x1, z0, z1, y, 12, m["zinc_rear"], sign=1, r=1.6)]
    out.append(geo.cylinder(name + "_hinge", 3.2, x0 + 2, x1 - 2, "x", m["steel"], (y - 1, z0 - 2), 10))
    out.append(label(m, arts, "caution", 74, X(467), y + 0.25, z1 - 14.5, True))
    for x in (X(122), X(815)):
        out += captive(m, arts, x, z1 - 18, y, True, 9, 20)
    return out


ROWS = ((247, 425), (453, 630), (660, 838))
COLS = ((187, 243), (308, 365), (378, 433), (498, 553), (568, 622), (688, 742), (760, 813))
BLANK = {(0, 0), (0, 5), (0, 6), (1, 5), (1, 6), (2, 1), (2, 2), (2, 5)}  # (row, column) of the inserts without a connector


FINGERS_LEFT = {(0, 0), (0, 1), (0, 3), (0, 5), (1, 1), (1, 3), (1, 4), (1, 5), (2, 0), (2, 1), (2, 3)}  # inserts whose cut-out shows its contact fingers there
FINGERS_RIGHT = {(0, 3), (0, 5), (1, 3), (1, 5), (2, 3), (2, 6)}


def cutout(m, x0, x1, z0, z1, y):
    """Dark gap round an insert, and the bright bent edge along its top."""
    return [slab("cutout", x0 - 0.8, x1 + 0.8, y - 0.5, y + 0.2, z0 - 0.8, z1 + 0.4, m["edge"]), slab("insert_edge", x0, x1, y - 0.5, y + 1.7, z1 - 0.7, z1 + 0.6, m["white"])]


def inserts(m, arts):
    """The 21 inserts of the I/O panel and its four long strips, each in its cut-out."""
    y, out = Y, []

    def fingers(x, z0, z1, n=1):
        h = (z1 - z0) / n
        out.extend(label(m, arts, "fingers", h - 1, x, y + 1.35, z0 + h * (i + 0.5), True, 1, 1.3) for i in range(n))

    for r, (t, b) in enumerate(ROWS):
        for c, (a, e) in enumerate(COLS):
            d = 4 if r == 1 else 6 if r == 2 else 0
            x0, x1, z0, z1 = X(e + d), X(a + d), Z(b), Z(t)
            if (r, c) != (1, 0):
                out += cutout(m, x0, x1, z0, z1, y)
                blank = (r, c) in BLANK
                ob = slab("insert_blank" if blank else "insert", x0, x1, y - 0.5, y + 1.1, z0, z1, m["print" if blank else "plate"])
                if blank:
                    q = arts["rfi"][0]
                    lay = ports.pl.layer(ob.data, "art").data
                    for lp in ob.data.loops:
                        v = ob.data.vertices[lp.vertex_index].co
                        lay[lp.index].uv = (q[0] + (q[2] - q[0]) * (0.02 + 0.96 * (v.x - x0) / (x1 - x0)), q[1] + (q[3] - q[1]) * (0.02 + 0.96 * (v.z - z0) / (z1 - z0)))
                out.append(ob)
                if (r, c) in FINGERS_LEFT:
                    fingers(x1 - 0.2, z0, z1)
                if (r, c) in FINGERS_RIGHT:
                    fingers(x0 + 0.2, z0, z1)
            out += screws(m, [((x0 + x1) / 2, z1 + 4.5), ((x0 + x1) / 2, z0 - 4.5)], y, 3.0, 1.8, True, arts=arts)
    for a, e in ((142, 175), (262, 295), (453, 488), (642, 675)):
        x0, x1 = X(e), X(a)
        out += cutout(m, x0, x1, Z(772), Z(315), y)
        out.append(slab("insert_long", x0, x1, y - 0.5, y + 1.1, Z(772), Z(315), m["plate"]))
        fingers(x0 + 0.2, Z(772), Z(315), 3)
        out += screws(m, [((x0 + x1) / 2, Z(309)), ((x0 + x1) / 2, Z(779))], y, 3.0, 1.8, True, arts=arts)
    spots = [(x, z) for z in (440, 648) for x in (130, 250, 300, 440, 490, 632, 680)] + [(110, 543), (831, 538), (127, 883), (303, 880), (468, 879), (650, 877), (820, 874)]
    out += screws(m, [(X(x), Z(z)) for x, z in spots], y, 2.8, 1.6, True, arts=arts)
    for x in (-229.5, 229.5):  # copper contact fingers at both sides
        for py in (497, 663, 756):
            out.append(slab("contact", x - 3.5, x + 3.5, y - 7, y - 1.5, Z(py + 10), Z(py - 10), m["copper"]))
    return out


def cage2_ports(m, arts):
    """Connectors on the inserts, as photographed."""
    y, out = Y + 1.1, []

    def stand(parts, x, z):
        out.extend(turn(parts, x, y, z))

    def lab(n, px, py, w, turned=1):
        out.append(label(m, arts, n, w, X(px), y + 0.25, Z(py), True, turned))

    for px, n in ((336, "ANALOG 1"), (407, "ANALOG 2")):
        x, z = X(px - 1), Z(336.5)
        f, o = ports.dshape(52, 9.2, 1.2), ports.dshape(54, 11.2, 1.6)
        c = [ports.turned("sirius", [(ports.dshape(56, 12.6, 2), y), (o, y + 1), (o, y + 5.5), (f, y + 5.5), (f, y + 1)], m["steel"], x, z),
             ports.plate("sirius_face", f, x, z, y + 5.0, m["print"], arts["sirius"][0], (53.4, 9.6))]  # fmt: skip
        stand(c + [ports.standoff(m, x + q * 30.3, z, y, 5, 2.6) for q in (-1, 1)], x, z)
        lab(n, px, 271, 24, 0)
        lab("Sirius Video", px, 409, 24, 0)
    for px in (509, 541, 596):
        stand(digital(m, arts, X(px), Z(334), y), X(px), Z(334))
    lab("DIGITAL", 525, 258, 24, 0)
    lab("DIGITAL", 596, 258, 24, 0)
    for n, px, py in (("1", 507, 289), ("2", 540, 289), ("3", 596, 275)):
        lab(n, px, py, 4, 0)
    lab("Sirius Video", 526, 409, 24, 0)
    lab("Sirius Video", 597, 411, 24, 0)
    for dx in (0, 71):
        for px, py in ((352, 482), (320, 542), (352, 605)):
            x, z = X(px + dx), Z(py)
            stand(ports.dsub(m, arts, 9, x, z, y, "d9"), x, z)
    lab("tty_77", 320, 606, 12)
    for px, py, n in ((511, 562, "DF SCSI 7"), (544, 562, "DF SCSI 6"), (597, 562, "DF SCSI 5"), (201, 774, "DF SCSI 91"), (233, 774, "SE SCSI 90"),
                      (514, 769, "DF SCSI 4"), (546, 769, "DF SCSI 3"), (601, 769, None), (788, 766, None)):  # fmt: skip
        stand(scsi68(m, arts, X(px), Z(py), y), X(px), Z(py))
        if n:
            lab(n, px - 1, py - 78 if py < 700 else py - 84, 22)
    # audio box: five phono sockets on a box that stands proud
    out.append(slab("audio_box", X(232), X(178), Y, Y + 34, Z(628), Z(447), m["box"], 1.2))
    for py in (484, 506, 529, 552, 575):
        c, q = ports.circle, Y + 34
        out.append(ports.turned("rca", [(c(6.0, 16), q), (c(6.0, 16), q + 0.8), (c(4.2, 16), q + 1), (c(4.2, 16), q + 9), (c(3.5, 16), q + 9), (c(3.5, 16), q + 8.6), (c(1.6, 16), q + 8.4)], m["steel"], X(199), Z(py)))
        out.append(ports.plate("rca_hole", c(1.7, 10), X(199), Z(py), q + 7, m["black"]))
    # the first I/O board's strip
    x = X(659)
    for pins, py, n in ((25, 376, "d25"), (15, 514, "d15"), (9, 589, "d9"), (9, 656, "d9"), (9, 723, "d9")):
        stand(ports.dsub(m, arts, pins, x, Z(py), y, n), x, Z(py))
    lab("plp9", 658, 325, 13, 0)
    lab("EBus 09", 659, 443, 17)
    for n, py in (("tty_47", 556), ("tty_46", 625), ("tty_45", 691)):
        lab(n, 661, py, 13, 0)
    return out


def main_panels(m, arts):
    """Between the cages: graphics panel, main I/O panel, remote control plate."""
    y = Y - 4
    base = [slab("io_sheet", X(858), X(97), y - 1.2, y, 607, 743, m["zinc_rear"])]
    top, z = y + 1.6, Z(1013)
    gx = X(107)
    base += [plate("panel_gap", gx - 302.8, gx + 0.8, z + 0.2, z + 64.8, y - 0.2, y + 0.3, 3, m["edge"]), plate("panel_gap", X(103) - 306.8, X(103) + 0.8, z - 62.8, z - 0.2, y - 0.2, y + 0.3, 3, m["edge"])]
    gfx = [plate("graphics_io", gx - 302, gx, z + 0.6, z + 64, y, top, 3, m["plate"]), label(m, arts, "ir_io", 302, gx - 151, top + 0.2, z + 32.3, True)]
    r, up, dn = onyx_art.IR, z + 64 - onyx_art.IR["rows"][0], z + 64 - onyx_art.IR["rows"][1]
    for s, zz in (*((s, up) for s in r["up"]), *((s, dn) for s in r["low"])):
        gfx += bnc(m, gx - s, zz, top)
    gfx += socket(m, arts, "svideo", gx - r["sv"], up, top, 6.8, 14)
    gfx += ports.dsub(m, arts, 9, gx - r["stereo"], dn, top, "d9")
    for zz in (up, dn):
        gfx += ports.dsub(m, arts, 25, gx - r["w3"], zz, top, "13w3")
    c, x = ports.circle, gx - r["phono"]
    gfx += [ports.turned("rca", [(c(5.4, 16), top), (c(5.4, 16), top + 0.8), (c(4.2, 16), top + 1), (c(4.2, 16), top + 8), (c(3.4, 16), top + 8), (c(3.4, 16), top + 2)], m["steel"], x, dn), ports.plate("rca_red", c(3.5, 16), x, dn, top + 6.5, m["red"]), ports.plate("rca_hole", c(1.5, 10), x, dn, top + 6.8, m["black"])]
    gfx += screws(m, [(X(px), Z(py)) for px, py in ((194, 918), (369, 918), (543, 918), (194, 1005), (369, 1005), (543, 1005), (115, 962), (622, 958))], top, 3.0, 1.8, True, arts=arts)
    gfx += screws(m, [(X(px), Z(py)) for px, py in ((137, 940), (137, 990), (274, 966), (378, 943), (378, 980), (503, 940), (503, 977), (604, 935), (604, 982))], top, 2.2, 0.5, True, 10)  # flat rivets
    x0 = X(103)
    z0 = z - 62
    main = [plate("main_io", x0 - 306, x0, z0, z - 0.6, y, top, 3, m["plate"]), label(m, arts, "main_io", 306, x0 - 153, top + 0.2, z - 31, True)]
    main += ports.dsub(m, arts, 25, X(207), Z(1050), top, "d25")
    for px in (170, 193, 226, 248, 270, 292):
        main += ports.jack(m, X(px), Z(1095.5), top, 4.2, 1.9, 2.6)
    # 15-way network port with its slide lock
    x, q = X(346), Z(1049)
    main += ports.dsub(m, arts, 15, x, q, top, "d15", posts=False)
    main += [slab("aui_lock", x + s * 14.6, x + s * 21.8, top, top + 2.2, q - 6, q + 6, m["steel"], 0.5) for s in (-1, 1)]
    main += [geo.cylinder("aui_lock", 2.6, top + 1.6, top + 4, "y", m["gold"], (x + s * 18, q), 12) for s in (-1, 1)]
    for px, py in ((352, 1087), (421, 1045), (490, 1045), (556, 1043)):
        main += ports.dsub(m, arts, 9, X(px), Z(py), top, "d9")
    for px, py in ((423, 1080), (489, 1079)):
        main += socket(m, arts, "din8", X(px), Z(py), top, 7.2, 15.4)
        main += screws(m, [(X(px - 13), Z(py + 13)), (X(px + 13), Z(py + 13))], top, 1.8, 1.2, True, 8)
    main += socket(m, arts, "minidin", X(556), Z(1082), top, 5.0, 10)
    main += screws(m, [(X(556), Z(1066))], top, 2.4, 1.2, True)
    main += screws(m, [(X(a), Z(b)) for a, b in ((195, 1023), (369, 1025), (543, 1023), (195, 1117), (371, 1112), (545, 1108), (115, 1075), (145, 1083), (623, 1063), (598, 1075))], top, 3.0, 1.8, True, arts=arts)
    # remote control plate
    a, b, c, d = X(812), X(660), Z(1105), Z(947)
    e, t = Z(1100), 11.5  # lower edge between the two corner tabs, and their width
    pts = [(b, c), *arc(b, c + 13, 8.5, -90, -270, 8), *arc(b, d - 13, 8.5, -90, -270, 8), (b, d), (a, d), *arc(a, d - 13, 8.5, 90, -90, 8), *arc(a, c + 13, 8.5, 90, -90, 8), (a, c), (a + t, c), (a + t, e), (b - t, e), (b - t, c)]
    remote = [geo.prism("remote_control", pts, "y", y, top, m["plate"]), label(m, arts, "remote", 46, X(736), top + 0.2, Z(1016), True)]
    for px, s in ((a, 1), (b, -1)):  # bare half-round bites: a dark lip above, sheet below
        for h in (d - 13, c + 13):
            t0, t1 = (90, -90) if s > 0 else (90, 270)
            base += [geo.prism("bite", arc(px, h, 8.5, t0, t1, 10), "y", y - 0.1, y + 0.3, m["edge"]), geo.prism("bite", arc(px, h - 1.1, 6.9, t0, t1, 10), "y", y, y + 0.7, m["plate"])]
    base.append(geo.prism("panel_gap", [(a - 0.6, c + 24), (b + 0.6, c + 24), (b + 0.6, d + 0.6), (a - 0.6, d + 0.6)], "y", y - 0.2, y + 0.2, m["edge"]))
    base.append(slab("panel_gap", a - 0.6, b + 0.6, y - 0.2, y + 0.2, e - 1.2, c + 24, m["edge"]))
    remote += ports.dsub(m, arts, 9, X(737), Z(993), top, "d9")
    remote += captive(m, arts, X(737), Z(962), top, True, 8.8, 20)
    remote += screws(m, [(X(px), Z(py)) for px, py in ((694, 990), (780, 988), (696, 1075), (782, 1073))], top, 3.2, 0.8, True)
    return base, gfx, main, remote


def upper(m, arts):
    """Chromated sheet over cage 2 with the rear blower door and the numbered strip."""
    c = m["chromate"]
    out = [pan("rear_blower_panel", -218, 218, 1158, 1484, Y - 6, 8, c, sign=1), pan("rear_blower_door", -176, 177, 1206, 1466, Y, 6, c, sign=1, r=3, corner=4, t=0.8)]
    return [*out, label(m, arts, "slots", 414, X(465), Y - 5.7, Z(167), True)]


def inlet(m, arts):
    """Mains inlet: 30 A twist-lock in a sheet box on a zinc angle, under card cage 3."""
    x, z, y = 120.0, 130.0, 1118.0
    c = ports.circle
    out = [pan("inlet_box", x - 60, x + 60, z - 56, z + 58, y, 300, m["black"], sign=1, r=0.8, corner=1), plate("inlet_plate", x - 57, x + 57, z - 54, z + 55, y, y + 0.8, 1, m["plate"])]
    q = y + 0.8
    out.append(ports.turned("inlet_ring", [(c(39.5, 40), q), (c(39.5, 40), q + 3), (c(38.5, 40), q + 4), (c(29, 40), q + 4), (c(27, 40), q + 2.6), (c(25.5, 40), q - 0.0)], m["ivory"], x, z))
    out.append(ports.turned("inlet_core", [(c(25.6, 40), q + 0.3), (c(22.6, 40), q + 0.4), (c(22.6, 40), q + 9), (c(22, 40), q + 9.6)], m["white"], x, z, False, True))
    from math import cos, radians, sin

    for a in (45, 135, 270):  # three curved blades on a 30 A circle
        pts = [(x + r * cos(radians(a + d)), z + r * sin(radians(a + d))) for r, ds in ((16.6, (-17, -6, 6, 17)), (14.8, (17, 6, -6, -17))) for d in ds]
        out.append(geo.prism("inlet_blade", pts, "y", q + 9, q + 24, m["gold"]))
    for a in (90, 210, 330):
        out += screws(m, [(x + 34 * cos(radians(a)), z + 34 * sin(radians(a)))], q + 4, 3, 1.6, True, 14, arts)
    out.append(label(m, arts, "rating", 41, x - 2, q + 0.25, z - 46.5, True))
    out += [slab("inlet_bracket", x - 70, x + 70, 830, y + 6, z - 60, z - 58.4, m["zinc_rear"]), slab("inlet_bracket", x - 70, x - 68.4, 830, y + 6, z - 58.4, z - 40, m["zinc_rear"]), slab("inlet_bracket", x + 68.4, x + 70, 830, y + 6, z - 58.4, z - 34, m["zinc_rear"])]
    return out


def hinges(m):
    """Frame halves of the rear door's two cast hinges, at the viewer's left."""
    return [ob for z in (560, 1290) for ob in hinge_frame(m, 1, z)]
