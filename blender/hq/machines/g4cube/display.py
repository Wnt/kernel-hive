"""15-inch Apple Studio Display with the Apple Display Connector (flat panel, 2000). Origin: middle of the front edge of its
two feet, desk z = 0, front -Y, millimetres.

MEASURED  outer size 409 x 401 x 170 mm (Apple's specification), panel 304 x 228 mm.
SCALED    front from the drawing in the Cube's user guide, rear from the photos of Apple's service manual.
ESTIMATE  tilt of 12 degrees, thickness of the panel.
It is drawn upright in x, d (depth) and v (up along the panel), then leaned back.
"""

import math

import geo
import pipeline as pl
import ports

from machines.g4cube import glass as gl
from machines.g4cube.live import power_mark


TILT = 12.0
W, L = 409.0, 410.0
CV, BW, BH = 238.5, 391.0, 319.0  # middle, width and height of the bezel
SV = 243.0  # middle of the screen
RAST = (304.0, 228.0)
BACK = 40.0
HINGE_V = 180.0
USB_X, USB_V = 102.0, 180.0
CORD_V = 134.0


def lean(o):
    return geo.move(o, (0, 0, 0), (-TILT, 0, 0))


def point(x, d, v):
    """A point of the panel after leaning back."""
    t = math.radians(TILT)
    return geo.Vector((x, d * math.cos(t) + v * math.sin(t), v * math.cos(t) - d * math.sin(t)))


def _corners(pts, seg=5):
    """Polygon with a radius of its own at every corner: (x, v, r)."""
    out = []
    for i, (x, v, r) in enumerate(pts):
        tri = [pts[i - 1][:2], (x, v), pts[(i + 1) % len(pts)][:2]]
        out += ports.rounded(tri, r, seg)[seg + 1 : 2 * (seg + 1)]
    return out


def outline(seg=5):
    half = [(W / 2, -6, 0.5), (W / 2, L, 24)]
    left = [(-W / 2, L, 24), (-W / 2, -6, 0.5)]
    foot = [(-147, -6, 0.5), (-142.5, 14, 6), (-121, 65, 20), (121, 65, 20), (142.5, 14, 6), (147, -6, 0.5)]
    return _corners([*half, *left, *foot], seg)


def loop(w, h, r, d, cv=CV, seg=5):
    return geo.xz(geo.rrect(w, h, r, seg, 0, cv), d)


def pill(name, m, w, h, x, v, d, mat, rim=2.4):
    """Raised stadium trim on the rear cover."""
    def s(i):
        return geo.rrect(w + 2 * i, h + 2 * i, (h + 2 * i) / 2 - 0.01, 5, x, v)

    return geo.loft(name, [geo.xz(s(i), y) for i, y in ((rim, d - 0.4), (rim * 0.8, d + 1.2), (rim * 0.3, d + 1.4), (0, d + 0.3))], mat, False, False)


def frame(m, uv, seg=5):
    """Clear easel in one piece: a margin round the bezel and two feet in the same plane."""
    o = outline(seg)
    ob = geo.prism("display_frame", o, "y", 0.0, 26.0, m["sclear"], 1.6, 2 if seg > 2 else 1)
    geo.cut(ob, [geo.prism("s", geo.rrect(BW + 1.0, BH + 1.0, 17.5, seg, 0, CV), "y", -5, 40, None)])
    return clear_plate(ob, uv, "frame", lambda c: (0.5 + c.x / gl.FRAME[0], (c.z - gl.FRAME[2]) / gl.FRAME[1]))


def clear_plate(ob, uv, field, at):
    """Drawn acrylic on the two faces of a flat clear part, bright tones on its cut edges."""
    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        flat = abs(p.normal.y) > 0.9
        tone = uv["edge" if p.area < 160 else "soft"]
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = gl.put(uv[field], *at(c)) if flat else tone
    return ob


def front(m, arts):
    out = []
    q = [(BW, BH, 17, 24.0), (BW, BH, 17, 2.4), (BW - 0.8, BH - 0.8, 16.6, 1.8), (BW - 3.4, BH - 3.4, 15.4, 1.8)]
    out.append(geo.loft("display_line", [loop(w, h, r, d) for w, h, r, d in q], m["dline"], False, False))
    ow, oh = RAST[0] + 7.0, RAST[1] + 7.0
    a = loop(BW - 3.4, BH - 3.4, 15.4, 1.8)
    b = geo.xz(geo.rrect(ow + 4, oh + 4, 2.4, 5, 0, SV), 1.8)
    bez = geo.loft("display_bezel", [a, b], m["sheet"], False, False)
    if sum(p.normal.y * p.area for p in bez.data.polygons) > 0:
        bez.data.flip_normals()  # it faces the viewer
    lay = pl.layer(bez.data, "art").data
    u0, v0, u1, v1 = arts["bezel"][0]
    for lp in bez.data.loops:
        c = bez.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = ((u0 + u1) / 2, v0 + (v1 - v0) * (0.5 + (c.z - CV) / BH))
    out.append(bez)
    lip = [geo.xz(geo.rrect(ow + 4 - 2 * i, oh + 4 - 2 * i, 2.4 - i * 0.6, 5, 0, SV), d) for i, d in ((0, 1.8), (0.6, 1.2), (1.2, 1.5), (2.2, 6.0))]
    out.append(geo.loft("display_lip", lip, m["lip"], False, False))
    glass, edge = geo.crt_glass(ow + 1, oh + 1, 0, 5.2, SV, RAST, m["screen"], m["mask"])
    out.append(edge)
    d = m["decal"]
    v = CV - BH / 2 + 22.5
    for name, x, h in (("apple_dark", 0, 14.0), ("sun", -152, 7.4)):
        out.append(geo.decal("d_" + name, h, h, (x, 1.7, v), (1, 0, 0), (0, 0, 1), d, arts[name][0]))
    out += power_mark("display_powerlamp", m["dmarkoff"], 152, v, "y", 1.7, 1.9, 0.82)
    return out, glass


def rear(m, arts):
    q = [(BW, BH, 17, 22.0), (BW, BH, 17, 27.0), (BW - 4, BH - 4, 17, 32.5), (BW - 14, BH - 14, 16, 36.6), (BW - 30, BH - 30, 14, BACK - 1.2), (BW - 60, BH - 60, 10, BACK)]
    cover = geo.loft("display_cover", [loop(w, h, r, d) for w, h, r, d in q], m["dcase"], False, True)
    geo.cut(cover, [geo.prism("s", geo.rrect(74, 37, 3, 3, 0, HINGE_V), "y", 25, 60, None)], m["well"])
    out = [cover]
    back = ((-1, 0, 0), (0, 0, 1))
    for name, w, h, x, v in (("dvtop", 290, 16, 0, CV + BH / 2 - 33), ("dvlow", 114, 18, -100, CORD_V), ("dvlow", 114, 18, 100, CORD_V)):
        s = geo.rrect(w, h, h / 2 - 0.01, 6)
        out.append(ports.plate("display_vent", s, x, v, BACK + 0.12, m["sheet"], arts[name][0], (w, h)))
        out.append(pill("display_trim", m, w, h, x, v, BACK, m["lip"], 2.0))
    out.append(geo.decal("d_dapple", 61, 61, (0, BACK + 0.15, CV + BH / 2 - 108), *back, m["decal"], arts["apple_rear"][0]))
    # two USB ports in an oval trim
    out.append(ports.plate("display_usbbed", geo.rrect(48, 18, 8.9, 6), USB_X, USB_V, BACK + 0.6, m["white"]))
    out.append(pill("display_trim", m, 48, 18, USB_X, USB_V, BACK, m["lip"], 1.6))
    for s in (-1, 1):
        x = USB_X + s * 10.0
        a, b = geo.rrect(14.0, 6.6, 0.6, 2), geo.rrect(12.6, 5.3, 0.3, 2)
        out.append(ports.turned("display_usb", [(a, BACK + 0.6), (a, BACK + 1.3), (b, BACK + 1.3), (b, BACK - 5)], m["steel"], x, USB_V))
        out.append(ports.plate("display_usbin", b, x, USB_V, BACK + 0.8, m["black"]))
        out.append(geo.box("display_usbt", (11.0, 1.0, 1.8), (x, BACK + 0.6, USB_V + 0.3), m["white"], 0))
    # grommet of the captive lead
    out.append(geo.prism("display_grommet", geo.rrect(56, 18, 8.9, 6, 0, CORD_V), "y", BACK - 1, BACK + 1.4, m["hinge"], 0.8, 2))
    out.append(geo.cylinder("display_boot", 5.0, BACK, BACK + 12, "y", m["cord"], (0, CORD_V), 12, 1.0))
    c = ports.circle
    for x, v in ((-176, CV + 126), (176, CV + 126), (-176, CORD_V - 2), (176, CORD_V - 2)):  # whole round heads in a shallow ring
        out.append(ports.turned("display_screwring", [(c(6.4, 22), BACK - 3), (c(6.4, 22), BACK - 0.1), (c(5.9, 22), BACK + 0.25), (c(5.2, 22), BACK - 0.05), (c(5.1, 22), BACK - 1.2)], m["lip"], x, v))
        out.append(ports.turned("display_screw", [(c(4.7, 22), BACK - 4), (c(4.7, 22), BACK + 0.2), (c(4.2, 22), BACK + 0.7), (c(1.7, 22), BACK + 0.7), (c(1.6, 22), BACK - 0.6)], m["metal"], x, v))
        out.append(ports.plate("display_screwhex", c(1.75, 6), x, v, BACK - 0.5, m["black"]))
    out.append(geo.decal("d_fineprint", 60, 7, (0, BACK + 0.15, CORD_V - 17.5), *back, m["decal"], arts["fineprint"][0]))
    # hinge
    out.append(geo.cylinder("display_hinge", 13.0, -34, 34, "x", m["hinge"], (BACK - 1.0, HINGE_V), 24, 1.2))
    for s in (-1, 1):
        a, b = sorted((s * 26.0, s * 26.6))
        out.append(geo.cylinder("display_hingeline", 13.06, a, b, "x", m["well"], (BACK - 1.0, HINGE_V), 24))
    return out


def rear_foot(m, uv, far=False):
    """Clear foot on the hinge, with its long opening; built in the frame of the desk."""
    top, end = point(0, BACK + 4, HINGE_V + 6), geo.Vector((0, 161.0, 1.0))
    ln = (end - top).length
    ang = math.degrees(math.atan2(end.y - top.y, top.z - end.z))
    q = _corners([(47, -6, 7), (47, ln, 9), (-47, ln, 9), (-47, -6, 7)], 2 if far else 4)
    ob = geo.prism("display_foot", [(x, -v) for x, v in q], "y", 0, 9.0, m["sclear"], 1.4, 1 if far else 2)
    geo.cut(ob, [geo.prism("s", geo.rrect(30, 112, 14.9, 3 if far else 6, 0, -(ln - 82)), "y", -5, 15, None)])
    clear_plate(ob, uv, "leg", lambda c: (0.5 + c.x / gl.LEG[0], 1 + (c.z - 6) / (ln + 6)))
    parts = [ob]
    c = ports.circle
    for x in () if far else (-17, 0, 17):
        parts.insert(0, ports.turned("display_footscrew", [(c(5.2, 16), 8.6), (c(5.2, 16), 10.0), (c(2.2, 16), 10.0), (c(1.8, 16), 9.0)], m["metal"], x, -8, False, True))
    for o in parts:
        geo.move(o, top, (ang, 0, 0))
        for v in o.data.vertices:
            v.co.z = max(v.co.z, 0.0)
    return parts


def display(m, arts):
    fr, glass = front(m, arts)
    parts = fr + rear(m, arts)
    fram = frame(m, arts["glass"])
    for o in [*parts, fram, glass]:
        lean(o)
    for v in fram.data.vertices:
        v.co.z = max(v.co.z, 0.0)
    return [*parts, *rear_foot(m, arts["glass"]), fram], glass


def usb_at(k):
    """Where a plug sits in the display: 0 is the outer port."""
    return USB_X + (10.0 if k == 0 else -10.0), BACK + 1.4, USB_V


def far(m, k):
    out = [geo.loft("f", [loop(BW, BH, 17, d, CV, 2) for d in (1.8, 27.0)] + [loop(BW - 30, BH - 30, 14, BACK, CV, 2)], k)]
    out = [lean(o) for o in out]
    return out


def far_clear(m, arts):
    """Clear frame and rear foot for the far version."""
    ob = lean(frame(m, arts["glass"], 2))
    for v in ob.data.vertices:
        v.co.z = max(v.co.z, 0.0)
    return [ob, *rear_foot(m, arts["glass"], True)]
