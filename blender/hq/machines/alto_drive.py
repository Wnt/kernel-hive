"""Diablo model 31 cartridge drive in the top of the Alto II cabinet (cabinet frame, see alto_cabinet)."""

import geo
from machines import alto_live as live
from machines.alto_cabinet import tint, turned
from parts import mark

IN = 195.6  # half the opening between the end castings
Z0, Z1 = 402.0, 542.0
Y = -70.0


def bar(name, pts, mat, half=IN, r=0.7):
    ob = geo.prism(name, pts, "x", -half, half, mat)
    geo.bevel(ob, r, 2, 40)
    return ob


def lamps(m, arts):
    out = []
    row = (("load", "white", 115.1), ("ready", "yellow", 137.2), ("check", "orange", 159.4), ("power", "red", 182.0))
    for word, name, x in row:
        cap = geo.box("lamp", (12.6, 12.5, 14), (x, -70.25, 426), None, 0.9, 2)
        out += live.tag(f"lamp_{word}", *tint(m, arts, name, cap))
    return out


def rocker(m, arts):
    """White rocker, its LOAD end standing out."""
    top = [(-176, -68), (-176, -74), (-170.5, -76.5), (-161.5, -72.5), (-147, -71), (-147, -68)]
    ob = geo.prism("rocker", top, "z", 426.5, 436.5, None)
    geo.bevel(ob, 0.9, 2, 30)
    frame = geo.box("rockerframe", (33, 2, 15), (-161.5, -65.7, 424.0), m["black"], 0.5, 1)
    return [frame, *tint(m, arts, "white", ob)]


def drive(m, arts):
    al, bk, sm = m["alu"], m["black"], m["smoke"]
    parts, door = [], live.cheeks(m, Y)
    for s in (-1, 1):
        cast = geo.box("endcast", (23, 68, Z1 - Z0), (s * 214.6, Y + 34, Z0), None, 1.6, 3)
        geo.cut(cast, [geo.box("s", (4, 57, 129), (s * (214.6 + 11.5 + 0.8), Y + 35, Z0 + 5.5), None, 0)], None)
        parts += tint(m, arts, "cast", cast)
        parts += tint(m, arts, "castside", geo.box("castside", (0.6, 56.6, 128.6), (s * (214.6 + 10.5), Y + 35, Z0 + 5.7), None, 0))
        ear = geo.box("ear", (24, 2, 138), (s * 231, -1.0, 403), al, 0.4, 1)
        parts.append(ear)
        for z in (418, 526):
            parts.append(turned("earhole", [(3.4, 0), (3.4, -0.3)], (s * 236, -2, z), m["void"], 14, "y"))
        side = [(Y - 1.5, 452), (Y - 1.5, 541), (-4, 541), (-4, 452)]
        frame = geo.prism("doorside", side, "x", s * 196, s * 202.4, al)
        geo.bevel(frame, 0.7, 2)
        door.append(frame)
        slide = geo.box("slide", (7, 520, 44), (s * 229, 270, 446), m["chromate"], 0.5, 1)
        parts.append(slide)
    door.append(bar("doorrear", [(-22, 533), (-22, 541), (0, 541), (0, 533)], al))
    door.append(bar("doorfront", [(Y - 1, 529), (Y - 1, 540), (Y, 541), (Y + 17, 541), (Y + 17, 538.6), (Y + 3, 538.6), (Y + 3, 529)], al))
    door.append(bar("doorlow", [(Y - 1, 452), (Y - 1, 468.5), (Y + 5, 468.5), (Y + 5, 452)], al))
    # smoked window: slopes down and forward from the rear bar, behind the front bar, to a bend, then upright to the low bar
    win = [(-18, 537.5), (-23.5, 536.5), (Y + 10.4, 497.6), (Y + 8.6, 495), (Y + 8, 492), (Y + 8, 464),
           (Y + 10.6, 464), (Y + 10.6, 491.5), (Y + 12.4, 496), (-22.4, 533), (-18, 534.5)]  # fmt: skip
    door.append(geo.prism("window", win, "x", -IN, IN, sm))
    parts.append(bar("panel", [(Y + 3.5, 413), (Y + 3.5, 451.8), (Y + 6.5, 451.8), (Y + 6.5, 413)], bk, 202, 0))
    parts.append(bar("lip", [(Y - 3, 402.5), (Y - 3, 406.6), (Y - 2.4, 407.2), (Y + 3.6, 414.2), (Y + 15, 414.4), (Y + 15, 402.5)], al, 202.4))
    parts += [*lamps(m, arts), *rocker(m, arts)]
    parts.append(mark(m, arts, "diablo", 14.4, (-94, Y + 2.8, 433.4)))
    parts += tint(m, arts, "grey", geo.box("badge", (55, 1.2, 15.4), (-94, Y + 3.7, 425.7), None, 0.3, 1))
    # words on the sloping top face of the lip
    n = geo.Vector((0, -7.0, 6.0)).normalized()
    up = geo.Vector((0, 6.0, 7.0)).normalized()
    at = geo.Vector((0, Y + 0.4, 410.47)) + n * 0.15
    for s, x in (("LOAD", -175.6), ("RUN", -151.7), ("LOAD", 114.7), ("READY", 136.8), ("CHECK", 158.1), ("POWER", 181)):
        parts.append(mark(m, arts, "t_" + s, 3.0, (x, at.y, at.z), (1, 0, 0), up))
    body = geo.box("drivebody", (440, 570, 134), (0, 290, 405), al, 1.0, 1)
    dark = geo.box("doorback", (404, 8.5, 126.8), (0, 0.75, 406), bk, 0)
    floor = geo.box("doorfloor", (404, 60, 2), (0, -33.5, 449.7), bk, 0)
    live.mouth(m, body, dark)
    return [*parts, *live.tag("door_disk", *door), body, dark, floor]
