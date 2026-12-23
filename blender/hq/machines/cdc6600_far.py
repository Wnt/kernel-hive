"""Far version of the CDC 6600: the cross with its open bay as a hollow, and the console."""

import geo
from machines import cdc6600_console as con
from machines import cdc6600_layout as lay
from machines import place


def cross(mat):
    out = []
    w = lay.WING
    for i in range(4):
        f = lay.Face(i, "A")
        whole = i != lay.OPEN[0]
        part = [f.box("f", (0, lay.END), (0, w), (74, lay.TRIM_Z), mat), f.box("f", (0, lay.BAY), (0, w), (lay.TRIM_Z, lay.H), mat)]
        part.append(f.box("f", (lay.END, lay.BAY), (lay.FRAME, w - lay.FRAME if whole else w - 460), (74, lay.TRIM_Z), mat))
        for s in (lay.NARROW, lay.WIDE):
            part.append(f.box("f", s, (lay.DOOR_D[0], lay.FRAME), lay.DOOR_Z, mat))
            if whole:
                part.append(f.box("f", s, (w - lay.FRAME, w - lay.DOOR_D[0]), lay.DOOR_Z, mat))
        out += f.set(part)
    f = lay.Face(*lay.OPEN)
    d = (lay.FRAME, 120)
    part = [f.box("f", s, d, (74, lay.TRIM_Z), mat) for s in ((lay.END, 78), (554, 655), (1640, lay.BAY))]
    part += [f.box("f", (78, 554), d, z, mat) for z in ((97, 210), (1093, 1148), (1966, lay.TRIM_Z))]
    part += [f.box("f", (655, 1640), d, z, mat) for z in ((75, 135), (1966, lay.TRIM_Z))]
    part += [f.box("f", s, y, z, mat) for s, y, z in (((78, 554), (62, 90), (1148, 1966)), ((28, 1690), (250, 460), (76, 2000)), ((648, 1556), (150, 251), (150, 1930)))]
    out += f.set(part)
    b = lay.SPAN - 2 * lay.PLINTH[1]
    core = [geo.box("f", (w, w, lay.H - 74), (0, 0, 74), mat, 0), *(geo.box("f", (*s, 75), (0, 0, 0), mat, 0) for s in ((b, w - 100), (w - 100, b)))]
    place(core, (0, 0, 0), 45)
    return out + place(core, (0, lay.CROSS_Y, 0))


def console(mat):
    f0, f1, h0, h1 = con.WELL
    x = 762
    plan = [(-x, 0), (-h0, f0), (-h1, f1), (h1, f1), (h0, f0), (x, 0), (x, 961), (586, 961), (586, 1168), (-586, 1168), (-586, 961), (-x, 961)]
    out = [geo.prism("f", plan, "z", con.UNDER, con.TOP, mat)]
    out.append(geo.hull("f", [(-h0, f0, 656), (h0, f0, 656), (h1, f1, 656), (-h1, f1, 656)], [(-h0, f0, 705), (h0, f0, 705), (h1, f1, 727), (-h1, f1, 727)], mat))
    px, w, y0, y1 = con.PEDESTAL
    out += [geo.box("f", (w, 750, con.UNDER - 92), (s * (px - w / 2), y0 + 375, 92), mat, 0) for s in (-1, 1)]
    out.append(geo.box("f", (1172, y1 + 16 - 698, con.UNDER - 92), (0, (y1 + 16 + 698) / 2, 92), mat, 0))
    for s in (-1, 1):
        out += [geo.box("f", (32, 32, 92), (s * (px - 44 if y < 700 else 548), y, 0), mat, 0) for y in (y0 + 32, 640, y1 - 40)]
    h, e, t = con.HALF, con.FACE, 30
    # the sides, back and top of the housing, open toward the front
    b0, b1, r1, r0 = con.lean(4, 40), con.lean(e, 40), (1287, 1066), (1321, 772)
    out += [geo.prism("f", [b0, r0, r1, b1], "x", *sorted((s * (h - 1.5), s * (h - t))), mat) for s in (-1, 1)]
    out.append(geo.prism("f", [b1, (b1[0], b1[1] - t), (r1[0] - t, r1[1] - t), (r0[0] - t, r0[1]), r0, r1], "x", t - h, h - t, mat))
    front = [geo.prism("f", [(s * h, 0), (s * (h - t), 0), (s * (h - t), e - t), (s * h, e)], "y", 0, 78, mat) for s in (-1, 1)]
    front.append(geo.prism("f", [(-h, e), (-h + t, e - t), (h - t, e - t), (h, e)], "y", 0, 46, mat))
    z, d, _ = con.PANEL
    i = h - t
    front.append(geo.hull("f", [(-i, 4, 2), (i, 4, 2), (i, 40, 2), (-i, 40, 2)], [(-i, d, z), (i, d, z), (i, d + 9, z), (-i, d + 9, z)], mat))
    con.on_face(front)
    ww, hh, r, cz = con.HOOD
    pw, ph, pr, pd = con.PLATE
    top = e - t - z

    def ring(b, c, q, y):
        return geo.xz(geo.rrect(b, c, q, 2, 0, cz), y)

    face = [geo.box("f", (i - ww / 2, 8, top), (s * (i + ww / 2) / 2, 4, 0), mat, 0) for s in (-1, 1)]
    face.append(geo.box("f", (ww, 8, top - cz - hh / 2), (0, 4, cz + hh / 2), mat, 0))
    out += front + con.on_panel([*face, geo.loft("f", [ring(ww + 40, hh + 6, 30, 0), ring(ww, hh, r, -3), ring(pw, ph, pr, pd)], mat, False, True)])
    out.append(geo.box("f", (250, 98, 18), (4, 226, 709), mat, 0))
    sy, sz = con.lean(e, 62)
    out.append(geo.box("f", (262, 10, 38), (12, sy, sz), mat, 0))
    return place(out, (0, lay.CONSOLE_Y, 0))


def solids(mat):
    return cross(mat) + console(mat)
