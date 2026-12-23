"""Case of the SPARCstation Voyager: base, tower covers, end caps, power supply door. Units and frame: voyager_layout.

Every moulding is hollow, 2.5 mm thick, and an object of its own; `voyager.py` says how each comes off.
"""

import geo
import ports as pt
from machines import voyager_layout as L
from parts import mark, wide

T = 2.5


def bx(x0, x1, y0, y1, z0, z1, mat=None, r=0.0, seg=1, name="b"):
    """Box by its limits."""
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def materials(a):
    import pipeline as pl
    from machines import voyager_art as va

    g = {"grain": a}
    return {
        "cream": pl.material("cream", "#c4beb0", 0.58, **g),
        "lav": pl.material("lavender", "#97949d", 0.58, **g),
        "steel": pl.material("steel", "#cfd0ce", 0.4, 0.8),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/voy_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/voy_print.png"),
        **{n: pl.material(n, c, 0.5) for n, c in va.SWATCH.items()},
        "screen": pl.material("screen", "#20262e", 0.25),
        "edge": pl.material("edge", "#0c0d10", 0.35),
        "key": pl.material("key", "#d2cdc0", 0.5, tex=f"{a}/voy_keys.png"),
        "keymod": pl.material("keymod", "#b1aca0", 0.52, tex=f"{a}/voy_keys.png"),
    }


def base_front(m, arts):
    """Bottom front cover: top, front and right end; it lifts off the power supply's tunnel."""
    ob = bx(-L.XB, L.XB, L.F, L.YF - 0.3, 0.6, L.HB, m["lav"], 1.6, 3, "basefront")
    geo.cut(ob, [bx(-L.XB - 5, L.XB - T, L.F + T, L.YF + 5, -5, L.HB - T)], m["shade"])
    x0, x1 = -126.0, 118.0
    lip = [[(x0, y, -1), (x1, y, -1), (x1 - 3.5, y, 5.4), (x0 + 3.5, y, 5.4)] for y in (L.F - 2, L.F + 5)]
    geo.cut(ob, [geo.hull("c", lip[0], lip[1], None)], m["lav"])
    slots = [
        bx(x - 1.15, x + 1.15, -45.0, -17.0, L.HB - 6, L.HB + 3) for x in (-3.5 + (i - 16.5) * 7.45 for i in range(34))
    ]
    geo.cut(ob, slots, m["shade"])
    # lamp and infrared window: the window runs round the corner
    geo.cut(ob, [bx(139.4, 141.8, L.F - 2, L.F + 4, 8.2, 14.4)], m["dark"])
    win = [
        (147.0, L.F - 1),
        (L.XB + 1, L.F - 1),
        (L.XB + 1, -59.0),
        (L.XB - 4, -59.0),
        (L.XB - 4, L.F + 4),
        (147.0, L.F + 4),
    ]
    geo.cut(ob, [geo.prism("c", win, "z", 10.2, 15.2, None)], m["dark"])
    e = 0.35
    glass = [
        (147.1, L.F + e),
        (L.XB - e, L.F + e),
        (L.XB - e, -59.1),
        (L.XB - 3.4, -59.1),
        (L.XB - 3.4, L.F + 3.4),
        (147.1, L.F + 3.4),
    ]
    out = [ob, geo.prism("irlens", glass, "z", 10.25, 15.15, m["lens"], 0.2, 1)]
    out.append(bx(139.5, 141.7, L.F + 0.3, L.F + 3, 11.3, 14.3, m["led"], 0.2, 1, "led"))
    out.append(bx(139.5, 141.7, L.F + 0.5, L.F + 3, 8.3, 11.3, m["leddim"], 0, 1, "led"))
    sole = [(L.F + 0.3, 5.3), (L.F + 15, 0.9), (L.F + 15, 2.4), (L.F + T + 0.2, 7.2)]
    out.append(geo.prism("sole", sole, "x", x0 + 0.5, x1 - 0.5, m["lav"]))
    f = L.F - 0.06
    out.append(wide(m, arts, "station", 43.5, (-106.0, f, 26.6), (1, 0, 0), (0, 0, 1)))
    out.append(wide(m, arts, "voyager", 26.8, (105.8, f, 26.3), (1, 0, 0), (0, 0, 1)))
    out.append(bx(-133, 126, -47, -15, 35.5, 36.0, m["black"], 0, 1, "fill_vent"))
    return out


def chassis(m):
    """Sheet metal the covers hang on: floor, tunnel wall, and the plate that carries the boards."""
    s = m["steel"]
    out = [bx(-L.XB + 0.6, L.XB - 3, L.F + 4, 46.5, 1.0, 2.0, s, 0, 1, "floor")]
    out.append(bx(-L.XB + 0.6, L.XB - 3, -6.0, -5.0, 2.0, 45.4, s, 0, 1, "tunnel"))
    out.append(bx(-172, 172, 11.6, 12.6, 47.0, 200.0, s, 0, 1, "frame"))
    out.extend(
        [
            bx(-172, 172, 11.0, 46.5, 45.9, 46.9, s, 0, 1, "deck"),
            bx(-172, 172, -6.7, 11.0, 44.6, L.HB, m["lav"], 0, 1, "ledge"),
        ]
    )
    for x in (-105, 105):
        out.append(bx(x - 9, x + 9, L.F + 12, L.F + 26, 0, 1.0, m["dark"], 0.3, 1, "foot"))
        out.append(bx(x - 9, x + 9, 44, 58, 0, 1.0, m["dark"], 0.3, 1, "foot"))
    return out


def door(m, arts):
    """Power supply door: the whole left end up to the bottom rear cover."""
    x = -L.XC
    pts = geo.rrect(L.YR - 0.2 - L.F, L.HB - 0.6, 1.4, 3, (L.YR - 0.2 + L.F) / 2, (L.HB + 0.6) / 2)
    ob = geo.prism("psdoor", pts, "x", x, -L.XB - 0.25, m["lav"], 0.8, 2)
    geo.cut(ob, [bx(x - 1, x + 0.7, L.YF - 0.35, L.YF + 0.35, -2, 60)], m["shade"])
    y, z = -39.0, 22.0
    geo.cut(ob, [geo.prism("c", geo.rrect(18, 12, 1.0, 2, y, z), "x", x - 1, x + 1.2, None)], m["lav"])
    geo.cut(ob, [geo.prism("c", geo.rrect(13.5, 8.6, 4.0, 4, y, z), "x", x - 1, 0 - 150, None)], m["black"])
    n = ((0, -1, 0), (0, 0, 1))
    out = [
        ob,
        mark(m, arts, "i_tri", 6.0, (x - 0.06, 28.0, 23.0), *n),
        mark(m, arts, "i_ac", 3.4, (x - 0.06, y - 14.5, 24.0), *n),
    ]
    return out


def cap(m, side):
    """End cap with its returns to the front and the rear. The right one reaches the desk."""
    s, z0 = side, 0.6 if side > 0 else L.HB + 0.6
    inner = L.GAP1 if s > 0 else -L.SEAM
    c = m["cream"]

    def b(x0, x1, *rest):
        return bx(*sorted((s * x0, s * x1)), *rest)

    ob = b(inner, L.XC, L.YF, L.YR, z0, L.HC, c, 1.6, 3, "cap")
    geo.cut(ob, [b(inner - 5, L.XC - T, L.YF + T, L.YR - 2.2, -5, L.HC - T)], m["shade"])
    geo.cut(ob, [b(inner - 5, L.XR + 0.4, L.RY0 - 0.3, L.YR + 5, -5, L.HC + 5)], c)
    if s > 0:  # below the top of the base only the end plate is left
        geo.cut(ob, [b(inner - 5, L.XB + 0.3, L.YF - 5, L.YR + 5, -5, L.HB + 0.5)], c)
    return ob


def plug(m, ob, side, y, z):
    """Square rubber plug over a cap's screw, a hair below the surface."""
    x = side * L.XC
    lo, hi = sorted((x + side, x - side * 1.6))
    geo.cut(ob, [bx(lo, hi, y - 6.6, y + 6.6, z - 6.6, z + 6.6)], m["shade"])
    lo, hi = sorted((x - side * 0.2, x - side * 1.6))
    return bx(lo, hi, y - 6.3, y + 6.3, z - 6.3, z + 6.3, m["rubber"], 0.5, 2, "rubber")


def right_cap(m, arts):
    ob = cap(m, 1)
    out = [ob, plug(m, ob, 1, 21.5, 179.0), plug(m, ob, 1, 21.5, 28.0)]
    c = m["cream"]
    geo.cut(ob, [bx(L.XB, L.XC + 1, 3.8, 15.0, 57.0, 147.0)], c)
    step = [(28.5, 57.0), (45.0, 57.0), (45.0, 147.0), (38.6, 147.0), (38.6, 131.0), (28.5, 131.0)]
    geo.cut(ob, [geo.prism("c", step, "x", L.XB, L.XC + 1, None)], c)
    n = ((0, 1, 0), (0, 0, 1))
    out.append(mark(m, arts, "i_card", 4.4, (L.XC + 0.06, 33.0, 139.5), *n))
    return out


def slots(m):
    """What shows through the right cap: the diskette drive's face and the two card slots. They stay on the chassis."""
    x = 175.4
    face = bx(x - 3, x, 1.0, 18.0, 52, 152, m["bezel"], 0.3, 1, "floppy")
    geo.cut(face, [bx(x - 2.2, x + 1, 4.6, 7.6, 58.5, 145.5)], m["black"])
    cage = bx(x - 9, x - 3.6, 25.0, 45.0, 52, 152, m["cage"], 0.3, 1, "cardcage")
    out = [face, cage]
    for y in (31.4, 39.6):
        geo.cut(cage, [bx(x - 8.6, x, y - 2.6, y + 2.6, 60, 115)], m["black"])
        out.append(bx(x - 4.2, x - 1.2, y - 1.8, y + 1.8, 118.5, 124.5, m["dark"], 0.5, 1, "eject"))
    return out


def left_cap(m, arts):
    ob = cap(m, -1)
    out = [ob, plug(m, ob, -1, 29.5, 181.0)]
    x = -L.XC
    geo.cut(ob, [bx(x - 1, x + 1.6, 22.0, 36.5, 57.0, 151.0)], m["shade"])
    for z in (126.0, 110.0, 86.5, 70.5):
        geo.cut(ob, [geo.cylinder("c", 4.0, x + 1, x + 6, "x", None, (29.2, z), 20)], m["black"])
        jack = pt.jack(m, 0, 0, 0, 3.7, 1.8, 2.0, "dark")
        for o in jack:
            geo.move(o, (x + 2.6, 29.2, z), (0, 0, 90))
        out += jack
    return out


def front_cover(m):
    """Front of the tower: the ribbed recess behind the display and the pocket its hinge sits in."""
    a, b, y, c = L.GAP0, L.GAP1, L.GAPY, m["cream"]
    f, h = L.YF, L.YF + T + 0.2  # the wings lie behind the caps, but for a strip on the left
    s = L.SEAM + 0.3
    pts = [
        (-173, h),
        (s, h),
        (s, f),
        (a, f),
        (a, y),
        (b + 0.3, y),
        (b + 0.3, h),
        (173, h),
        (173, h + T),
        (b + T, h + T),
        (b + T, y + T),
    ]
    pts += [(a - T, y + T), (a - T, f + T), (s + 2, f + T), (s + 2, h + T), (-173, h + T)]
    ob = geo.prism("frontcover", pts, "z", L.HB + 1.6, L.HC - 0.2, c)
    geo.cut(ob, [bx(-180, s, f - 5, 20, L.HC - T - 0.4, 220), bx(b + 0.25, 180, f - 5, 20, L.HC - T - 0.4, 220)], c)
    geo.cut(ob, [bx(a, b, f - 5, 20, L.SHELF, 220)], c)
    ribs = [
        bx(q - 1.2, q + 1.2, y - 3, y + T + 1, z0, z1)
        for q in (8.5 + (i - 14.5) * 7.6 for i in range(30))
        for z0, z1 in ((53.0, 160.0),)
    ]
    geo.cut(ob, ribs, m["shade"])
    out = [
        ob,
        bx(a + 1, b - 1, y + 1.4, y + T + 0.8, 64.4, 66.8, c, 0, 1, "crossbar"),
        bx(a - T, b + T, y + T, 11.0, L.SHELF - T, L.SHELF, c, 0, 1, "shelf"),
    ]
    out.append(bx(a - T, b + T, 8.6, 11.0, L.SHELF, L.HC - 0.2, c, 0, 1, "pocket"))
    out.append(bx(s, a - T, f + T, 7.4, L.HC - T, L.HC - 0.2, c, 0, 1, "lid"))
    out += [bx(x, x + T, y + T, 8.6, L.SHELF, L.HC - 0.2, c, 0, 1, "pocket") for x in (a - T, b)]
    out.append(bx(-108, 120, 9.6, 10.2, 49, 163, m["black"], 0, 1, "fill_ribs"))
    return out


def rear_cover(m):
    """Rear cover: slots down its face and over its top edge."""
    w, z0 = L.XR, L.HB + 0.6
    ob = bx(-w, w, L.RY0, L.RY1, z0, L.HT, m["cream"], 1.8, 3, "rearcover")
    geo.cut(
        ob,
        [
            bx(-w + T, w - T, L.RY0 - 5, L.RY1 - T, z0 - 5, L.HC - 0.5),
        ],
        m["shade"],
    )
    geo.cut(ob, [bx(-w + T, w - T, L.RY0 + T, L.RY1 - T, L.HC - 6, L.HT - T)], m["shade"])
    path = [
        (13.0, L.HT + 3),
        (13.0, L.HT - T - 1),
        (L.RY1 - T - 1, L.HT - T - 1),
        (L.RY1 - T - 1, 52.0),
        (L.RY1 + 3, 52.0),
        (L.RY1 + 3, L.HT + 3),
    ]
    geo.cut(
        ob,
        [geo.prism("c", path, "x", x - 1.05, x + 1.05, None) for x in ((i - 29.5) * 5.25 for i in range(60))],
        m["shade"],
    )
    tag = bx(-27, 27, L.RY1 - T, L.RY1 + 0.9, 186, 198.5, m["cream"], 0.5, 2, "tagframe")
    geo.cut(tag, [bx(-25, 25, L.RY1 + 0.1, L.RY1 + 3, 188, 196.5)], m["cream"])
    out = [ob, tag, bx(-160, 160, 13.5, 54.5, 208.6, 209.0, m["black"], 0, 1, "fill_top")]
    out.append(bx(-160, 160, 54.5, 55.0, 48, 209, m["black"], 0, 1, "fill_rear"))
    return out
