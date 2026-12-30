"""Case and front of the HP Visualize B160L, in the pieces it really comes apart into.

Both files of the machine are made from these lists: `machines/b160l/model.py` joins them all for the closed model,
`inside.py` hands them to the parts that move.  What only hides emptiness is an object called fill_<what>.

  case      outer cover: lid, sides, floor, front bulkhead, grille moulding and drive bezel in one, as it slides off
  knobs     power and mute buttons, lamps, volume wheel and two jacks: they stand on the main board
  cd        front of the CD-ROM drive
"""

import math

import geo
import ports as pt
from hp import B, F, H, W, face, plan, ring24, wheel, wrap
from hp_art import CTRL
from machines.b160l import live as b160l_live
from machines.b160l.layout import JACKS, MUTE, POWER, POWER_LAMP, STATUS, VOLUME
from parts import mark

SPLIT, GL = 32.0, -209.0  # joint of grille and bezel, left end of the grille
WELL = (50.0, 202.0, 30.9, 87.4)  # opening for the drives: x0, x1, z0, z1
WALL, SHEET = 2.6, 1.6
BACK = B - 1.0  # rear edge of the side walls
DX, DT = 51.6, 73.6  # upper left corner of the CD-ROM's front


def slab(m, name, pts, z0, z1, r, seg=2, mat="case"):
    ob = geo.prism(name, pts, "z", z0, z1, m[mat])
    geo.bevel(ob, r, seg, 50)
    return ob


def shell(m):
    """Folded cover, open at the rear; the wider band on the right is part of its side."""
    body = slab(m, "body", [(-W / 2, F + 25), (200, F + 25), (200, BACK), (-W / 2, BACK)], 5, 95.5, 1.2)
    band = slab(m, "band", [(190, F + 28.6), (W / 2, F + 28.6), (W / 2, B - 6), (190, B - 6)], 17, 93, 1.4)
    lid = slab(m, "lid", plan(-W / 2, 203, 13, B), 95, H, 3.2, 4)
    s = SHEET
    # the corner below the band is bent round, not square: the microphone jack passes it when the case slides off
    room = [(-W / 2 + s, 5 + s), (200 - s, 5 + s), (200 - s, 16.5), (200.5, 17 + s), (W / 2 - s, 17 + s), (W / 2 - s, 93 - s)]
    room += [(200 - s, 93 - s), (200 - s, 97), (-W / 2 + s, 97)]
    for ob in (body, band):
        geo.cut(ob, [geo.prism("c", room, "y", F + 25 + s + (3.6 if ob is band else 0), B + 20, None)])
    # windows of the front bulkhead, behind the grille and behind the bezel
    geo.cut(body, [geo.box("c", (233, 20, 81), (-89.5, F + 25, 8), None, 0)])
    geo.cut(body, [geo.box("c", (175, 20, 81), (122.5, F + 25, 8), None, 0)])
    geo.cut(band, [geo.box("c", (40, 20, 70.8), (198.8, F + 28, 18.6), None, 0)])
    geo.cut(lid, [geo.prism("c", plan(-W / 2 + s, 203 - s, 13 + s, B + 20), "z", 80, H - s, None)])
    # folded rim round the open end, so that the tray's rear plate closes it with a thin joint (hBn5U5xAd3Y 12m45s)
    rim = geo.box("rim", (W / 2 + 200, 6, H - s - 111.3), ((201 - s - W / 2) / 2, BACK - 3, 111.4), m["case"], 0)
    return [body, band, lid, rim]


def slat_plan():
    """Bowed front, the left end rounded and drawn in by 7 mm towards the back."""
    pts = plan(GL + 4, SPLIT - 0.5, 0, F + 24)[:-1]
    y = face(GL)
    return [*pts, (GL + 7, F + 24), (GL + 0.4, y + 5.4), (GL, y + 3.4), (GL + 0.7, y + 1.4), (GL + 2.2, y + 0.2)]


def grille(m, arts):
    pitch, gap, top, p = 8.5, 3.5, 87.05, []
    lo = 5.0
    for i in range(11):
        z1 = 93.0 if i == 0 else top - gap / 2 - (i - 1) * pitch
        z0 = lo if i == 10 else top + gap / 2 - i * pitch
        p.append(slab(m, "slat", slat_plan(), z0, z1, 0.8 if i else 1.6))
    p.append(slab(m, "post", plan(GL + 5, GL + 13, 3.5, F + 24, 2), 6, 92, 0.3, 1))
    for a in (-146, -87, -28):  # ribs deep in the slots: c61
        p.append(slab(m, "rib", plan(a, a + 2, 9, F + 24, 1), 6, 92, 0.2, 1))
    p.append(geo.prism("fill_deep", plan(GL + 12.6, SPLIT - 1, 10, F + 24.5), "z", 6, 92, m["dark"]))
    p.append(slab(m, "bfill", plan(GL + 11.6, -124, -0.05, F + 20, 4), 73.0, 84.4, 0.4, 1))
    p.extend(wrap("badge", -193.6, -127.4, 74.6, 83.8, m["print"], arts["bunit"][0], 0.35, 4))
    at = (-211.6, F + 24.9, 86.1)
    p.append(geo.decal("parisc", 17.0, 15.9, at, (1, 0, 0), (0, 0, 1), m["print"], arts["parisc"][0]))
    return p


def _ring(grow, y):
    x0, x1, z0, z1 = WELL
    w, h, r = x1 - x0 + grow, z1 - z0 + grow, 1.0 + grow / 2
    return geo.xz(geo.rrect(w, h, r, 2, (x0 + x1) / 2, (z0 + z1) / 2), y)


def bezel(m, arts):
    """Moulding round the drives: a 2.6 mm wall, the frame of the opening runs back inside."""
    x0, x1, z0, z1 = WELL
    bz = geo.prism("bezel", plan(SPLIT + 0.5, W / 2, 0, F + 27.6), "z", 5, 93, m["case"])
    geo.bevel(bz, 1.8, 3, 50)
    t = WALL
    geo.cut(bz, [geo.prism("c", plan(SPLIT + 0.5 + t, W / 2 - t, t, F + 40), "z", 5 + t, 93 - t, None)])
    mid = ((x0 + x1) / 2, (z0 + z1) / 2)
    tool = geo.loft(
        "c",
        [geo.xz(geo.rrect(x1 - x0 + 5, z1 - z0 + 4, 1.5, 2, *mid), F - 3), _ring(0, F + 11), _ring(0, F + 30)],
        None,
    )
    geo.cut(bz, [tool])
    # the funnel's sheet starts just inside the bowed front wall and goes on as the frame of the drives
    lead = [(x, face(x) + 1.8, z) for x, _, z in _ring(2.6, 0)]
    shell_ = [(x, face(x) + 2.0, z) for x, _, z in _ring(6.0, 0)]
    frame = geo.loft(
        "wellframe",
        [lead, _ring(0, F + 11), _ring(0, F + 20), _ring(3, F + 20), _ring(3.4, F + 12), shell_],
        m["case"],
        False,
        False,
        True,
    )
    holes = [
        geo.cylinder("h", r, F - 3, F + 14, "y", None, (x, z), 20)
        for x, z, r in ((*POWER, 6.2), (*MUTE, 4.6), *((*j, 3.4) for j in JACKS))
    ]
    holes += [geo.box("h", (1.7, 20, 4.8), (x, F + 5, 18.1), None, 0) for x in STATUS.values()]
    holes += [
        geo.box("h", (7.4, 20, 1.6), (POWER_LAMP[0], F + 5, POWER_LAMP[1] - 0.8), None, 0),
        geo.box("h", (26.0, 20, 5.4), (VOLUME[0], F + 5, VOLUME[1] - 2.7), None, 0),
    ]
    geo.cut(bz, holes, m["dark"])
    p = [bz, frame]
    for x, w in ((x0 + 0.6, 24.2), (175.4, 26)):  # blank squares on both sides of the floppy opening
        p.append(geo.box("bl", (w, 6, 11.8), (x + w / 2, F + 11.6, 75.2), m["case"], 0.5, 2))
    # grey blank in the floppy opening: no drive fitted, as in c44 and c75
    p.append(geo.box("bm", (99.4, 6, 12.4), (125.1, F + 13.2, 74.8), m["blank"], 0.8, 2))
    void = geo.box("fill_void", (x1 - x0, 2, z1 - z0), (mid[0], F + 19, z0), m["dark"], 0)
    geo.cut(
        void, [geo.box("c", (137, 6, 23), (124.3, F + 19, 48.6), None, 0)], m["dark"]
    )  # the CD drive's own box goes on here
    p.append(void)
    p.append(geo.box("fill_strip", (180, 1, 21), (125, F + 15, 8.6), m["dark"], 0))
    p.extend(wrap("ctl", CTRL[0], CTRL[0] + CTRL[2], CTRL[1], CTRL[1] + CTRL[3], m["decal"], arts["ctl"][0], 0.2, 10))
    return p


def bit(m, name, w, h, x, z, y, mat, bv=0.5, d=6.0):
    """x, z: lower left corner; y: depth of its face behind F."""
    return geo.box(name, (w, d, h), (x + w / 2, F + y + d / 2, z), m[mat], bv, 2)


def cd_front(m, arts):
    """Frame bars round the tray's door, controls below it."""
    dx, dt, y = DX, DT, 10.6
    logo = mark(m, arts, "disc", 5.4, (dx + 23, F + 10.2, dt - 13.4))
    logo.name = "live_tray_cd"
    low = bit(m, "cd", 148.8, 17.8, dx, dt - 42.4, 11.0, "drive")
    geo.cut(
        low, [geo.box("c", (14.6, 10, 6.6), (dx + 119, F + 10, dt - 37.3), None, 0)], m["dark"]
    )  # the eject button's place
    p = [
        bit(m, "cd", 148.8, 4.6, dx, dt - 5.1, 11.0, "drive"),
        bit(m, "cd", 8.2, 19.6, dx, dt - 24.4, 11.4, "drive", 0.3),
        bit(m, "cd", 11.6, 19.6, dx + 137.2, dt - 24.4, 11.4, "drive", 0.3),
        low,
        bit(m, "live_tray_cd", 127.8, 18.6, dx + 8.8, dt - 24.0, 10.4, "drive", 0.7),
        logo,
        geo.cylinder("jk", 0.6, F + y, F + y + 2, "y", m["dark"], (dx + 134, dt - 30.6), 18),
    ]
    jack = pt.jack(m, dx + 17, dt - 30.4, 0, 3.0, 1.8, 1.0, "dark")
    p += [geo.move(ob, (0, F + y, 0), (0, 0, 180), (dx + 17, 0, 0)) for ob in jack]  # made looking to the rear
    p.append(geo.cylinder("jk", 1.9, F + y + 0.2, F + y + 2, "y", m["dark"], (dx + 17, dt - 30.4), 16))
    p.append(mark(m, arts, "phones", 5.2, (dx + 24.4, F + 10.8, dt - 30.6)))
    p.append(mark(m, arts, "wedge", 2.1, (dx + 37.4, F + 10.8, dt - 27.0)))
    p.append(bit(m, "wslot", 14.2, 4.4, dx + 30.6, dt - 33.0, 10.7, "dark", 0.2, 2))
    p.append(wheel(m, dx + 37.7, F + 17.6, dt - 32.6, 8.6, 3.6))
    p.append(bit(m, "live_lamp_cd", 5, 3.0, dx + 97.4, dt - 33.0, 10.6, "cdlens", 0.2, 2))
    p.append(bit(m, "live_button_cd", 14, 6.0, dx + 112, dt - 37, 9.4, "drive", 0.7, 4))
    p.append(mark(m, arts, "eject", 2.8, (dx + 119, F + 10.8, dt - 28.4)))
    return p


def knobs(m):
    """Controls that stand on the main board and reach through the bezel's lip."""
    p = [
        geo.cylinder("pwr", 5.8, face(POWER[0]) - 1.4, F + 18, "y", m["case"], POWER, 28, 0.8),
        geo.cylinder("mute", 4.1, face(MUTE[0]) - 1.6, F + 18, "y", m["blank"], MUTE, 22, 0.7),
        geo.box("live_lamp_power", (7.0, 3, 1.2), (POWER_LAMP[0], face(POWER_LAMP[0]) + 2.2, POWER_LAMP[1] - 0.6), m["pwrlens"], 0.2, 1),
        *b160l_live.status(m),
        wheel(m, VOLUME[0], face(VOLUME[0]) + 16.8, VOLUME[1] - 2.2, 18.4, 4.4),
    ]
    for x, z in JACKS:
        y0 = face(x)
        ring = [geo.xz([(x + r * math.cos(t), z + r * math.sin(t)) for t in ring24()], y0 + dy)
                for r, dy in ((3.3, 3.6), (3.2, -0.3), (2.2, -0.3), (1.9, 0.8), (1.7, 6))]  # fmt: skip
        p.append(geo.loft("jack", ring, m["steel"], False, False))
    return p


def feet(m):
    return [geo.box("foot", (26, 26, 6), (a * 180, b * 175, 0), m["dark"], 1.2, 1) for a in (-1, 1) for b in (-1, 1)]


def front(m, arts):
    return {
        "case": [*shell(m), *grille(m, arts), *bezel(m, arts), *feet(m)],
        "knobs": knobs(m),
        "cd": cd_front(m, arts),
        "fake": b160l_live.cd_box(m),
    }
