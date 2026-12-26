"""Front of the HP Compaq dc5800 Microtower: the all-black bezel with its cap, ribbed grille and centre panel; behind it
the DVD writer's and the card reader's faces and the front sockets, which stay in the case when the bezel comes off.
Machine frame: x 0 the middle, y 0 the front of the rails, z 0 the desk; millimetres. Sources: dc5800.sources.md.
"""

import math

import geo
import ports
from parts import mark, wide

from machines import dc5800_live as live

W, D, H = 176.5, 428.0, 377.2
RAIL = 80.6  # inner edge of a silver rail
CAP_Z, BAY_Z, GRILLE_Z = 361.6, 250.2, 249.4
BACK = 25.6  # where the bezel ends and the sheet metal begins
FACE, BAY, RIB = 3.0, 6.0, 1.6  # depths: black frame, drive faces, ribs
PITCH, RIB_W = 6.04, 3.05
LEFT, RIGHT = (-1, 0, 0), (1, 0, 0)


def bare(ob, axis, sign, at):
    """Drop the faces of a pressing that lie against another part (plane `axis` = at, looking along `sign`): never seen."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    away = [f for f in bm.faces if f.normal[axis] * sign > 0.99 and abs(f.calc_center_median()[axis] - at) < 0.05]
    geo.bmesh.ops.delete(bm, geom=away, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def outward(ob, towards):
    """Turn an open skin so that its faces look `towards` a point; loose skins can come out backwards, and then bake black."""
    t = geo.Vector(towards)
    if sum((t - p.center).dot(p.normal) * p.area for p in ob.data.polygons) < 0:
        ob.data.flip_normals()
    return ob


def patches(m, arts, name, w, h, at, boxes, side=1):
    """The signs of a sheet w x h, each on a print of its own: one clear sheet over sockets would hide them in the far version.
    `boxes` are (left, top, right, bottom) in mm from the sheet's top left corner, `at` is the sheet's centre."""
    u0, v0, u1, v1 = arts[name][0]
    out = []
    for x0, y0, x1, y1 in boxes:
        rect = (u0 + (u1 - u0) * x0 / w, v1 + (v0 - v1) * y1 / h, u0 + (u1 - u0) * x1 / w, v1 + (v0 - v1) * y0 / h)
        c = (at[0] + side * ((x0 + x1) / 2 - w / 2), at[1], at[2] + h / 2 - (y0 + y1) / 2)
        out.append(geo.decal("d_" + name, x1 - x0, y1 - y0, c, (side, 0, 0), (0, 0, 1), m["decal"], rect))
    return out


FRONT_SIGNS = ((7.5, 1.6, 11, 6.0), (16.4, 0.7, 22.1, 6.6), (6.2, 20.3, 9.7, 25.0), (18.4, 20.5, 22.9, 25.0), (10.7, 45.4, 17.8, 49.6))
READER_SIGNS = ((3.8, 1.6, 24, 5.4), (52.6, 0.3, 76, 4.0), (82.4, 1.7, 98, 5.4), (3.4, 17.2, 24, 21.0), (51.0, 16.4, 76, 20.2), (84.4, 14.4, 92.3, 18.4))


def arc(cy, cz, r, a0, a1, n=6):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def cap(m):
    """Black top cap that rolls over the front edge."""
    r = 13.0
    out = [(BACK - 0.4, H - 0.6), *arc(FACE - 1.4 + r, H - 0.6 - r, r, 90, 180, 9), (FACE - 1.4, CAP_Z)]
    inn = [(FACE + 2.6, CAP_Z), *arc(FACE + 1.1 + r - 2.5, H - 3.1 - r + 2.5, r - 2.5, 180, 90, 6), (BACK - 0.4, H - 3.1)]
    return geo.prism("cap", [*out, *inn], "x", -RAIL + 0.25, RAIL - 0.25, m["black"], 0.5, 2)


def frame(m):
    """Black frame between the rails with the bay opening, the grille opening and the blank for the second bay."""
    k = m["black"]
    h = CAP_Z - 0.3 - 3
    ob = geo.prism("frame", geo.rrect(2 * RAIL - 0.5, h, 0.3, 1, 0, 3 + h / 2), "y", FACE, FACE + 12, k)
    zb = CAP_Z + 5
    geo.cut(ob, [geo.prism("c", geo.rrect(144.6, zb - BAY_Z, 0.4, 1, 0, (zb + BAY_Z) / 2), "y", -5, 40, None)], k)
    geo.cut(ob, [geo.prism("c", geo.rrect(154.2, GRILLE_Z - 1.0 + 20, 0.4, 1, 0, (GRILLE_Z - 21) / 2), "y", -5, 40, None)], k)
    geo.bevel(ob, 0.45, 2)
    return [ob]


def blank(m, name, x0, x1, z0, z1, y=BAY):
    return geo.prism(name, geo.rrect(x1 - x0, z1 - z0, 0.5, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", y, y + 2.5, m["black"], 0.35, 2)


def ribs(m):
    """Twenty-five upright bars, rolled over at the top and under at the foot, on three cross-bars."""
    k = m["rib"]
    out = []

    def bar(x, top, w=RIB_W, low=True):
        r = 5.0
        back = RIB + 7.6
        if top > 200:
            hi = [(back, top), *arc(RIB + r, top - r, r, 90, 180, 4)]
        else:
            hi = [(back, top), (RIB, top)]
        lo = [*arc(RIB + 11, 12.5, 11, 180, 258, 4), (back + 8, 1.7), (back + 8, 5), *arc(RIB + 13, 12, 6.0, 250, 180, 3)]
        pts = [*hi, *lo] if low else [*hi, (RIB, low), (back, low)]
        return geo.prism("rib", pts, "x", x - w / 2, x + w / 2, k, 0.5, 1)

    for i in range(-12, 13):
        out.append(bar(i * PITCH, GRILLE_Z if abs(i) > 2 else 133.0))
    for z in (191.4, 127.7, 63.9):
        for x0, x1 in ((-77, -14), (14, 77)) if z > 133 else ((-77, 77),):
            out.append(geo.box("tie", (x1 - x0, 3.0, 1.6), ((x0 + x1) / 2, RIB + 5.0, z - 0.8), k, 0.4, 1))
    out.append(geo.box("tie", (154, 3, 4.0), (0, RIB + 7, GRILLE_Z - 6), k, 0.4, 1))
    out.append(geo.box("tie", (160.4, 7, 4.0), (0, RIB + 13, 1.7), k, 0.6, 1))
    return out


def centre(m, arts):
    """Panel with badge, power button, lamps and the holes for the front sockets."""
    w = 28.6
    top, low = GRILLE_Z, 132.7
    y0 = RIB - 0.2
    prof = [(y0 + 9, top), *arc(y0 + 4.0, top - 4.0, 4.0, 90, 180, 5), (y0, 246 - 3.4), (y0 + 0.25, 246 - 3.6), (y0 + 0.25, 218.8), (y0 + 0.75, 218.5), (y0 + 0.75, 218.1), (y0 + 0.25, 217.8), (y0 + 0.25, low), (y0 + 9, low)]
    body = geo.prism("centre", prof, "x", -w / 2, w / 2, m["gloss"])
    cuts = [geo.prism("c", geo.rrect(10.6, 22.2, 1.7, 4, 0, 202.7), "y", -5, y0 + 5, None)]
    cuts += [geo.cylinder("c", 3.3, -5, 40, "y", None, (s * 6.4, 170.5), 20) for s in (-1, 1)]
    cuts += [geo.prism("c", geo.rrect(14.9, 7.3, 0.3, 1, 0, z), "y", -5, 40, None) for z in (155.7, 145.7)]
    cuts += [geo.cylinder("c", 1.3, -5, y0 + 4, "y", None, (s * 5, 186.7), 14) for s in (-1, 1)]
    geo.cut(body, cuts, m["dark"])
    out = [body]
    btn = geo.prism("button", geo.rrect(8.7, 20.2, 1.2, 4, 0, 202.7), "y", y0 + 0.1, y0 + 4, m["gloss"], 0.7, 2)
    out.append(btn)
    f = y0 + 0.25
    for x, name in ((-5, "lamp_hd"), (5, "lamp_power")):
        out += live.tag(name, geo.cylinder("lamp", 1.22, f - 0.25, f + 3, "y", m["lampoff"], (x, 186.7), 16))
    out.append(mark(m, arts, "power", 3.3, (0, y0 + 0.02, 200.3)))
    out.append(wide(m, arts, "name", 21.1, (0.2, f - 0.08, 224.9)))
    out += patches(m, arts, "front", 28.5, 52, (0, f - 0.08, 160.0), FRONT_SIGNS)
    plate = geo.prism("badge", geo.rrect(14.6, 9.4, 0.8, 3, 0.1, 235.8), "y", f - 0.9, f + 0.3, m["steel"], 0.3, 2)
    out.append(plate)
    out.append(geo.decal("p_badge", 13.9, 8.7, (0.1, f - 0.95, 235.8), RIGHT, (0, 0, 1), m["plate"], inset(arts["badge"][0], 0.35 / 14.6, 0.35 / 9.4)))
    return out


def inset(r, a, b):
    u, v = (r[2] - r[0]) * a, (r[3] - r[1]) * b
    return (r[0] + u, r[1] + v, r[2] - u, r[3] - v)


def bezel(m, arts):
    out = [cap(m), *frame(m), *ribs(m), *centre(m, arts)]
    out += [blank(m, "blank", -71.9, 71.9, 278.2, 320.6), blank(m, "blank", -72.0, -28.9, 250.7, 277.5)]
    y = BAY - 0.06
    out.append(wide(m, arts, "intel", 19, (-60.5, y, 262.4)))
    out.append(wide(m, arts, "vista", 18.6, (-38.0, y, 262.6)))
    return out


# --- what stays in the case


def usb(m, x, z, y, deg=0, face=1, tongue="tongue"):
    """USB A socket round (x, z): steel mouth, the tongue in its upper half, four gilt contacts under it. `deg` turns it
    clockwise as seen from outside, `face` is +1 when it looks to the rear."""
    w, h, t = 12.5, 5.1, 0.45
    out = [ports.turned("usbs", [(geo.rrect(w + 2 * t, h + 2 * t, 0.5, 1), -9), (geo.rrect(w + 2 * t, h + 2 * t, 0.5, 1), 0.6), (geo.rrect(w, h, 0.3, 1), 0.6), (geo.rrect(w, h, 0.3, 1), -8.6)], m["steel"])]
    out.append(geo.face("usbb", geo.xz(geo.rrect(w, h, 0.3, 1), -8.4), (0, 1, 0), m["void"]))
    out.append(geo.box("usbt", (11.1, 8.2, 1.9), (0, -4.8, 0.25), m[tongue], 0.2, 1))
    out += [geo.face("usbc", [(q + a, b, 0.14) for a, b in ((-0.5, -7.8), (0.5, -7.8), (0.5, -1.4), (-0.5, -1.4))], (0, 0, -1), m["gold"]) for q in (-3.5, -1.0, 1.0, 3.5)]
    return turn(out, x, z, y, deg, face)


def turn(parts, x, z, y, deg=0, face=1):
    """Take connectors built round the origin, looking to +Y, to their place. Seen from outside `deg` turns clockwise."""
    for p in parts:
        geo.move(p, (0, 0, 0), (0, deg, 0))
        if face < 0:
            geo.move(p, (0, 0, 0), (0, 0, 180))
        geo.move(p, (x, y, z))
    return parts


def jack(m, r, bore, ln, mat="steel", n=24):
    """3.5 mm sound jack with a rounded collar, round the origin."""
    c = ports.circle
    s = [(c(r, n), -1), (c(r, n), ln - 0.7), (c(r - 0.7, n), ln), (c(bore + 0.35, n), ln - 0.1), (c(bore, n), ln - 0.6), (c(bore, n), -1.5)]
    return [ports.turned("ajack", s, m[mat]), ports.plate("ahole", c(bore, n), 0, 0, -1.4, m["black"])]


def dvd_writer(m, arts):
    """Black front of the 5.25 in writer, round its own lower middle."""
    k = m["black"]
    w, z0, z1 = 143.4, 322.0, 363.5
    body = geo.prism("dvd", geo.rrect(w, z1 - z0, 0.6, 2, 0, (z0 + z1) / 2), "y", BAY + 0.6, BAY + 6, k, 0.3, 1)
    geo.cut(body, [geo.prism("c", geo.rrect(14.8, 5.2, 2.0, 4, 52.9, 331.7), "y", 0, BAY + 3, None), geo.cylinder("c", 0.7, 0, BAY + 5, "y", None, (43, 341), 10)], m["void"])
    door = geo.prism("door", geo.rrect(130.6, 361.3 - 343.2, 0.8, 2, 0.75, (343.2 + 361.3) / 2), "y", BAY - 0.3, BAY + 3, k, 0.35, 2)
    out = [body, *live.dvd(m, body, [door, wide(m, arts, "drive", 130.5, (0.75, BAY - 0.36, 352.2))], BAY + 3, BAY + 6)]
    out += live.tag("button_cd", geo.prism("eject", geo.rrect(13.8, 4.2, 1.6, 4, 52.9, 331.7), "y", BAY - 0.5, BAY + 3, k, 0.5, 2))
    out += live.tag("lamp_cd", geo.box("dled", (6.4, 1.2, 1.9), (-23, BAY + 0.6, 330.1), m["ledgrey"], 0.4, 2))
    return out


def card_reader(m, arts):
    """3.5 in card reader; places from the left and top edge of its 100 x 25.5 mm face."""
    x0, z1, y = -28.4, 276.8, BAY
    body = geo.prism("reader", geo.rrect(99.8, 25.7, 0.5, 2, x0 + 50, z1 - 12.75), "y", y, y + 14, m["black"], 0.3, 1)

    def slot(a, b, c, d, deep=12, r=0.3):
        return geo.prism("c", geo.rrect(b - a, d - c, r, 1, x0 + (a + b) / 2, z1 - (c + d) / 2), "y", y - 3, y + deep, None)

    sd = [(51.6, 8.9), (77.4, 8.9), (77.4, 5.9), (75.5, 5.9), (75.5, 3.8), (53.5, 3.8), (53.5, 5.9), (51.6, 5.9)]
    for c in (slot(4.9, 44.1, 5.9, 8.3), slot(4.9, 49.3, 11, 16.3), slot(54.2, 76.6, 10.8, 14.6), slot(81.3, 95.0, 5.9, 13.3, 13)):
        geo.cut(body, [c], m["void"])
    geo.cut(body, [geo.prism("c", [(x0 + a, z1 - b) for a, b in sd], "y", y - 3, y + 12, None)], m["void"])
    geo.cut(body, [geo.cylinder("c", 1.4, y - 3, y + 2, "y", None, (x0 + 47.9, z1 - 7.1), 14)], m["void"])
    out = [body, *live.tag("lamp_card", geo.cylinder("lamp", 1.25, y + 0.1, y + 1.5, "y", m["ledoff"], (x0 + 47.9, z1 - 7.1), 14))]
    out.append(geo.box("lip", (14, 6, 0.9), (x0 + 12, y + 4.4, z1 - 8.2), m["dark"], 0))  # the xD step in the upper slot
    out += usb(m, x0 + 88.15, z1 - 9.6, y + 0.9, 0, -1)
    out += patches(m, arts, "reader", 100, 25.5, (x0 + 50, y - 0.06, z1 - 12.75), READER_SIGNS)
    return out


def sockets(m):
    """Front sound jacks and USB pair on their little board."""
    out = []
    for s in (-1, 1):
        out += turn(jack(m, 3.05, 1.75, 2.0), s * 6.4, 170.5, RIB + 1.0, 0, -1)
    for z in (155.7, 145.7):
        out += usb(m, 0, z, RIB + 1.0, 0, -1)
    # steel bracket that carries them, open at the back, with its screw tab above
    out.append(geo.box("bracket", (22, 0.8, 40), (0, 9.6, 138), m["zinc"], 0))
    out += [geo.box("bracket", (0.8, BACK - 9.6, 40), (q * 10.6, (BACK + 9.6) / 2, 138), m["zinc"], 0) for q in (-1, 1)]
    out.append(geo.box("bracket", (9, 0.8, 9), (0, BACK - 0.6, 177.5), m["zinc"], 0))
    return out


def drives(m, arts):
    return dvd_writer(m, arts) + card_reader(m, arts) + sockets(m)
