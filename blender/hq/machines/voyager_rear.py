"""Bottom rear cover of the SPARCstation Voyager with its port panel, and the display on its hinge."""

import geo
import ports as pt
from machines import voyager_layout as L
from machines.voyager_case import T, bx
from parts import mark, wide

PY = 63.6  # the floor of the port panel; its frame is at 68.4
BACK = ((-1, 0, 0), (0, 0, 1))


def flange(m, x, w, h, z=L.PZ):
    return bx(x - w / 2, x + w / 2, PY - 0.3, PY + 0.45, z - h / 2, z + h / 2, m["steel"], 0.2, 1, "flange")


def hd(m, arts, name, w, h, x, y):
    """High-density socket with its two spring latches; `ports.scsi50` stands its latches too high."""
    f, o, q = pt.dshape(w, h, 0.8), pt.dshape(w + 1.8, h + 1.8, 1.2), pt.dshape(w + 3.2, h + 2.8, 1.4)
    out = [
        pt.turned(
            "hdshell",
            [(q, y - 0.4), (q, y + 0.5), (o, y + 0.7), (o, y + 5), (f, y + 5), (f, y + 0.5)],
            m["steel"],
            x,
            L.PZ,
        )
    ]
    out.append(pt.plate("hdface", f, x, L.PZ, y + 4.2, m["print"], arts[name][0], (w + 0.2, h + 0.4)))
    for s in (-1, 1):
        out.append(geo.box("latch", (2.2, 5.0, 8.4), (x + s * (w / 2 + 3.0), y + 2.5, L.PZ - 4.2), m["steel"], 0.5, 1))
        for k in (-3.4, 3.4):
            out.append(
                geo.box("latch", (3.4, 1.2, 1.6), (x + s * (w / 2 + 4.4), y + 0.5, L.PZ + k - 0.8), m["steel"], 0.3, 1)
            )
    return out


def base_rear(m, arts):
    p = m["lav"]
    e = L.XB
    pts = [
        (-e, L.YF + 0.3),
        (-e, L.YR),
        (-L.XC, L.YR),
        (-L.XC, L.B),
        (L.XC, L.B),
        (L.XC, L.YR + 0.3),
        (-e + 8, L.YR + 0.3),
        (-e + 8, L.YF + 0.3),
    ]
    ob = geo.prism("baserear", pts, "z", 0.6, L.HB, p)
    geo.bevel(ob, 1.5, 3, 50)
    pts = [
        (-e + T, L.YF - 5),
        (-e + T, L.YR + T),
        (-L.XC + T, L.YR + T),
        (-L.XC + T, L.B - T),
        (L.XC - T, L.B - T),
        (L.XC - T, L.YR - 5),
        (-e + 15, L.YR - 5),
        (-e + 15, L.YF - 5),
    ]
    geo.cut(ob, [geo.prism("c", pts, "z", 3.0, L.HB - T, None)], m["shade"])
    # the port panel is a plate of its own, set in from below
    geo.cut(ob, [geo.prism("c", geo.rrect(333.6, 36.0, 2.0, 3, 0.2, 13.4), "y", L.B - 9, L.B + 5, None)], p)
    # the hole of the cap's lower screw, behind the door
    geo.cut(ob, [geo.cylinder("c", 7.5, -e - 1, -e + 1.6, "x", None, (21.0, 23.0), 24)], p)
    out = [ob]
    w, h, cz = 332.8, 30.0, 16.1
    ww, wh, wx, wz = 313.0, 18.4, -6.4, 19.0
    s = 5
    loops = [
        geo.xz(geo.rrect(w, h, 1.8, s, 0.2, cz), PY - 1.6),
        geo.xz(geo.rrect(w, h, 1.8, s, 0.2, cz), 68.0),
        geo.xz(geo.rrect(w - 0.8, h - 0.8, 1.6, s, 0.2, cz), 68.4),
    ]
    loops += [
        geo.xz(geo.rrect(ww + 0.6, wh + 0.6, 0.8, s, wx, wz), 68.4),
        geo.xz(geo.rrect(ww, wh, 0.6, s, wx, wz), 68.0),
        geo.xz(geo.rrect(ww - 3, wh - 2.6, 0.5, s, wx, wz), PY),
    ]
    panel = geo.loft("portpanel", loops, p)
    out.append(panel)
    P, z = L.PORT, L.PZ
    for n in ("net", "nt", "te"):
        geo.cut(panel, [bx(P[n] - 8.2, P[n] + 8.2, PY - 5, PY + 1, z - 7.2, z + 7.2)], p)
        out += pt.rj45(m, P[n], z, PY + 1.2)
    # ISDN sockets wear black dust plugs
    for n in ("nt", "te"):
        out.append(geo.cylinder("dustplug", 4.3, PY - 6, PY + 0.8, "y", m["black"], (P[n], z + 0.6), 20, 0.6))
        out.append(geo.cylinder("dustplug", 1.5, PY + 0.6, PY + 1.5, "y", m["dark"], (P[n], z + 0.6), 12, 0.3))
    # power switch: a dish with a D-shaped knob
    dish = pt.turned(
        "c",
        [(pt.circle(6.6, 28), 69.5), (pt.circle(6.6, 28), 68.4), (pt.circle(4.6, 28), 65.4)],
        None,
        P["switch"],
        z,
        True,
        True,
    )
    geo.cut(panel, [dish], p)
    knob = [(-2.4, -3.6), (2.4, -3.6), (2.4, 2.0), (1.2, 3.6), (-1.2, 3.6), (-2.4, 2.0)]
    out.append(geo.prism("swknob", pt.at(knob, P["switch"], z + 0.4), "y", 65.0, 68.8, m["lav"], 0.5, 2))
    # SCSI, parallel
    out.append(flange(m, P["scsi"], 54.0, 10.4))
    out += hd(m, arts, "hd50", 32.2, 5.8, P["scsi"], PY + 0.4)
    for s in (-1, 1):
        out += pt.screw(m, arts, P["scsi"] + s * 24.4, z, PY + 0.4, 1.9, 1.2, n=12)
    out.append(flange(m, P["par"], 33.0, 10.4))
    out += hd(m, arts, "hd26", 18.0, 5.4, P["par"], PY + 0.4)
    # video and serial: the same shell
    for n, face in (("video", "13w3"), ("serial", "db25")):
        out.append(flange(m, P[n], 53.0, 11.6))
        out += pt.dsub(m, arts, 25, P[n], z, PY + 0.4, face)
    out += pt.minidin(m, arts, P["kbd"], z + 0.4, PY + 0.8)
    # DC input: chamfered at the top, open at the bottom corners
    x = P["dc"]
    out.append(flange(m, x, 25.4, 8.6))
    d = [(-a, -b) for a, b in pt.dshape(15.6, 7.0, 1.0)]
    o = [(-a, -b) for a, b in pt.dshape(17.4, 8.6, 1.4)]
    out.append(pt.turned("dcshell", [(o, PY), (o, PY + 4.0), (d, PY + 4.0), (d, PY + 0.4)], m["dark"], x, z))
    out.append(pt.plate("dcface", d, x, z, PY + 1.0, m["print"], arts["dc"][0], (15.8, 7.2)))
    for s in (-1, 1):
        out += pt.screw(m, arts, x + s * 10.9, z - 1.2, PY + 0.4, 1.7, 1.1, n=12)
    # moulded marks over the sockets and again on the ledge
    size = {
        "i_power": 5.6,
        "i_scsi": 5.8,
        "i_net": 6.4,
        "i_par": 3.4,
        "i_video": 6.2,
        "i_isdn": 21.0,
        "i_a": 2.9,
        "i_kbd": 7.4,
        "i_dc": 7.0,
    }
    for n, x in L.ICON.items():
        out.append(wide(m, arts, n, size[n], (x, L.B + 0.05, 38.4), *BACK))
        out.append(wide(m, arts, n, size[n] * 0.9, (x, 64.2, L.HB + 0.05), (-1, 0, 0), (0, -1, 0)))
    out.append(wide(m, arts, "service", 69.0, (128.0, 68.46, 5.6), *BACK))
    out[-1].data.materials[0] = m["print"]
    # hooks the rear cover stands behind
    for i in range(18):
        out.append(
            bx(-155.5 + 18.3 * i - 4.2, -155.5 + 18.3 * i + 4.2, 48.4, 52.4, L.HB - 0.5, L.HB + 3.0, p, 0.4, 1, "hook")
        )
    return out


# --- display ---------------------------------------------------------------


def bow(x):
    return L.BULGE * (1 - (2 * x / L.DW) ** 2)


def display(m, arts):
    """(parts, glass) in the unit's frame, tilted. Built upright: front y = 0, bottom z = 0."""
    c, w, h, cz = m["cream"], L.DW, L.DH, L.DH / 2
    rw, rh = L.RASTER

    def ring(gw, gh, r, y, z=cz, n=8):
        pts = geo.rrect_n(gw, gh, r, 4, n, 0, z)
        return geo.xz(pts, y) if not callable(y) else [geo.Vector((x, y(x), q)) for x, q in pts]

    # bezel: rounded front edge, bevelled walls down to the panel, and a black mask round the picture
    s = 6
    f = [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 3.2 - i * 0.6, s, 0, cz), a) for i, a in reversed(geo.edge_arc(1.6, 3))]
    loops = [geo.xz(geo.rrect(w, h, 3.2, s, 0, cz), 5.0), *f]
    loops += [
        geo.xz(geo.rrect(rw + a, rh + a, r, s, 0, L.RZ), y)
        for a, r, y in ((18.4, 2.0, 0), (17.6, 1.8, 0.25), (6.4, 0.8, 6.6), (6.4, 0.8, 9.0))
    ]
    parts = [geo.loft("bezel", loops, c, False, False)]
    # rear shell: its edge follows the bow of the back
    d = L.DD
    loops = [
        ring(w, h, 3.2, 5.15),
        ring(w, h, 3.2, lambda x: d + bow(x) - 1.2),
        ring(w - 1.6, h - 1.6, 2.6, lambda x: d + bow(x)),
    ]
    loops += [ring(w - 9, h - 9, 2.0, lambda x: d + bow(x)), ring(w - 9, h - 9, 2.0, lambda x: d + bow(x) - 2.2)]
    parts.append(geo.loft("dshell", loops, c, False, False))
    arc = [(-(w - 9.2) / 2 + (w - 9.2) * i / 24, 0) for i in range(25)]
    back = [(x, d + bow(x) - 1.6) for x, _ in arc] + [(x, d + bow(x) - 4.0) for x, _ in reversed(arc)]
    parts.append(geo.prism("dback", back, "z", 4.6, h - 4.6, c))
    seam = [geo.xz(geo.rrect(w - a, h - a, 2.6, 4, 0, cz), y) for a, y in ((1.2, 4.6), (1.2, 5.8), (5, 5.8), (5, 4.6))]
    parts.append(geo.loft("fill_seam", seam, m["shade"], closed=True))
    for x in (-150, 150):
        for z in (17.0, h - 17.0):
            y = d + bow(x) - 1.6
            parts.append(
                pt.turned(
                    "dscrew",
                    [
                        (pt.circle(3.4, 16), y),
                        (pt.circle(3.4, 16), y + 0.4),
                        (pt.circle(2.2, 16), y + 0.5),
                        (pt.circle(2.0, 16), y - 0.6),
                    ],
                    m["cage"],
                    x,
                    z,
                    False,
                    True,
                )
            )
    parts.append(mark(m, arts, "sun", 15.2, (-w / 2 + 62.5, -0.06, 21.0), (1, 0, 0), (0, 0, 1)))
    glass = geo.crt_glass(rw + 6.2, rh + 6.2, 0, 6.8, L.RZ, L.RASTER, m["screen"], m["edge"])
    for ob in [*parts, *glass]:
        geo.move(ob, L.DAT, (L.TILT, 0, 0))
    return parts + hinge(m), glass


def hinge(m):
    """Barrel in four lengths with a small insert, and the bracket that drops into the pocket."""
    y, z, r, c = -3.4, 209.0, 11.0, m["cream"]
    out = []
    for a, b, q, mat in (
        (-105.0, -75.0, r, c),
        (-74.4, -9.0, r, c),
        (-8.6, 7.6, r - 0.5, c),
        (8.0, 87.4, r, c),
        (88.0, 117.0, r, c),
    ):
        out.append(geo.cylinder("hinge", q, a, b, "x", mat, (y, z), 28, 1.0 if q == r else 0.4))
    out.append(bx(-4.0, 3.0, y + 2, y + 9.6, z + 7.4, z + 9.4, m["shade"], 0.4, 1, "hinge"))
    out.append(bx(-99, 111, 3.2, 8.0, L.SHELF + 0.4, z, c, 0.8, 2, "bracket"))
    return out
