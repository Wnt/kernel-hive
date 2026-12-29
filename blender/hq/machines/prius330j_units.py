"""Sheet metal, drives, power supply and plugs inside the FLORA Prius 330J, in the frame of the standing unit (prius330j_case.py).
Order and shapes after photos of an opened sister of 2001 in the same case: prius330j.sources.md, "Inside".
"""

import geo

from machines import prius330j_layout as lay
from machines.prius330j_boards import Kit, spot
from machines.prius330j_case import CANOPY, H, b

CD = (-35.4, -19.8, 4.2, 131.0, 160.0, 287.0)  # x, y and z of the body
HDD = (-18.4, 7.4, 34.0, 180.0 - 4.0, 173.0, 274.6)
FDD = (-36.0, -23.4, 6.0, 128.0, 14.0, 116.0)
PSU = (-36.6, 7.4, 200.0, 317.4, 156.6, 291.6)
PLATE = -36.6  # inner face of the steel cover


def chassis(m, arts):
    """Pan along the fixed side with a fold above and below, and the wall behind the front."""
    z = m["zinc"]
    pan = b("pan", 36.2, 37.2, 30.5, 316.0, 1.8, H - 1.8, z)
    geo.cut(pan, [b("c", 30, 40, y - 1.0, y + 1.0, q, q + 12.0, None) for y in CANOPY for q in (29.0, 259.0)], z)
    out = [pan]
    for q in (1.6, H - 2.6):
        out.append(b("fold", -36.8, 37.2, 30.5, 316.0, q, q + 1.0, z))
    wall = b("wall", -36.8, 36.2, 30.0, 31.0, 2.6, H - 2.6, z)
    geo.cut(wall, [b("c", -40, -18.6, 25, 35, 156.0, 291.0, None), b("c", -40, -22.0, 25, 35, 11.0, 119.0, None)], z)
    geo.cut(
        wall,
        [b("c", -10 + 10 * i, -4 + 10 * i, 25, 35, q, q + 6, None) for i in range(4) for q in range(60, 150, 12)],
        z,
    )
    out.append(wall)
    k = Kit(arts)
    for a, h in lay.HOLES:
        x, y, q = spot(a, h)
        k.at(0, y, q).tube([(3.0, x + 1.7), (3.0, 36.2)], "steel", "x", 10)
    return [*out, k.make("bits_chassis", m["inside"])]


def plate(m, arts):
    """Big steel cover over the board: a raised frame with round corners, an oval window, hooks at its upper edge."""
    z = m["zinc"]
    x, t = PLATE, 1.0
    pts = [
        (33, 4.5),
        (280, 4.5),
        (280, 18),
        (289, 24),
        (289, 118),
        (280, 124),
        (280, 148),
        (222, 148),
        (222, 152),
        (33, 152),
    ]
    ob = geo.prism("plate", pts, "x", x - t, x, z)
    window = geo.prism("c", geo.rrect(42, 15, 7.4, 6, 246, 66), "x", x - 6, x + 6, None)
    geo.cut(ob, [window], z)
    out = [ob]
    outer, inner = geo.rrect(226, 66, 9, 4, 160, 66), geo.rrect(221, 61, 7, 4, 160, 66)
    ring = [
        geo.yz(q, d)
        for q, d in (
            (outer, x - t + 0.05),
            (geo.rrect(224.6, 64.6, 8.4, 4, 160, 66), x - t - 0.7),
            (geo.rrect(222.4, 62.4, 7.6, 4, 160, 66), x - t - 0.7),
            (inner, x - t + 0.05),
        )
    ]
    out.append(geo.loft("rib", ring, z, False, False))
    out.append(b("longrib", x - t - 0.6, x - t + 0.05, 140, 250, 134, 137, z))
    out.append(b("lip", x, x + 9, 60, 215, 151, 152, z))
    for y in (232, 262):
        out.append(b("hook", x, x + 11, y, y + 9, 147, 148, z))
    return out


def body(name, q, mat, r=0.6):
    x0, x1, y0, y1, z0, z1 = q
    return b(name, x0, x1, y0, y1, z0, z1, mat, r, 1)


def cdrom(m, arts):
    """Slim drive: flat steel case with its folded corner, blank label, connector on a strip of board at the rear."""
    x0, x1, y0, y1, z0, z1 = CD
    pts = [(y0, z0), (y1, z0), (y1, z1), (y1 - 26, z1), (y1 - 40, z1 - 9), (y0, z1 - 9)]
    out = [
        geo.prism("cdlid", pts, "x", x0, x0 + 3, m["bare"]),
        body("cdbody", (x0 + 2.8, x1, y0, y1 - 1, z0 + 0.6, z1 - 0.6), m["zinc"]),
    ]
    k = Kit(arts)
    k.face("l:cd", x0 - 0.06, 66, 216, 76, 46)
    k.at(-28, y1 + 1.6, z0 + 20).box(6.0, 7.0, 78, "wgreen", floor=True)
    k.at(-28, y1 + 5.0, z0 + 24).box(7.6, 5.0, 58, "wblack", floor=True)
    return [*out, k.make("bits_cd", m["inside"])]


def bracket(m, arts):
    """Sheet between the two drives, with two round holes as on the sister."""
    ob = b("bracket", -19.3, -18.7, 33, 130, 154, 293, m["zinc"])
    geo.cut(ob, [geo.cylinder("c", 6, -30, 0, "x", None, q, 20) for q in ((52, 162.5), (76, 162.5))], m["zinc"])
    return [
        ob,
        b("bracketlip", -36.0, -18.7, 33, 126, 154, 154.6, m["zinc"]),
        b("bracketlip", -36.0, -18.7, 33, 130, 292.4, 293, m["zinc"]),
    ]


def disk(m, arts):
    """3.5-inch hard disk of 6.4 GB: cast case, blank label, connectors at the rear."""
    x0, x1, y0, y1, z0, z1 = HDD
    out = [
        body("disk", (x0 + 5, x1 - 1.6, y0, y1, z0, z1), m["bare"], 0.8),
        b("disklid", x0, x0 + 5.2, y0 + 3, y1 - 12, z0 + 3, z1 - 3, m["bare"], 1.2, 1),
    ]
    k = Kit(arts)
    k.face("l:disk", x0 - 0.06, y0 + 68, (z0 + z1) / 2, 78, 92)
    zc = (z0 + z1) / 2
    x = x1 - 1.55
    k.at()
    k.quad([(x, y0, z0 + 0.5), (x, y1, z0 + 0.5), (x, y1, z1 - 0.5), (x, y0, z1 - 0.5)], "diskpcb")
    k.at(0, y1 + 0.6, zc - 34).box(8, 1.6, 57, "wblack", floor=True)
    k.at(0, y1 + 0.6, zc + 27).box(9, 1.6, 20.6, "wblack", floor=True)
    return [*out, k.make("bits_disk", m["inside"])]


def diskette(m, arts):
    x0, x1, y0, y1, z0, z1 = FDD
    out = [body("fdbody", FDD, m["bare"])]
    k = Kit(arts)
    k.at((x0 + x1) / 2, y0 + 0.2, z0 + 5).box(5, 0.8, 92, "shadow", floor=True)
    k.at((x0 + x1) / 2, y1 + 1.4, z0 + 24).box(7.6, 5.0, 46, "wblack", floor=True)
    k.at()
    k.quad([(x1 + 0.06, 60, 58), (x1 + 0.06, 74, 58), (x1 + 0.06, 74, 98), (x1 + 0.06, 60, 98)], "l:fd")
    for q in (40, 92):  # screws that hold it to the steel cover
        k.at(0, q, 114).tube([(2.4, x1), (2.4, x1 + 1.0)], "steel", "x", 12)
    return [*out, k.make("bits_fd", m["inside"])]


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = PSU
    out = [body("psubody", PSU, m["zinc"], 0.5)]
    k = Kit(arts)
    k.face("warning", x0 - 0.06, 259, 275, 32, 108)
    k.face("l:psu", x0 - 0.06, 256, 210, 76, 62)
    k.at(x0 - 0.1, 211, 172).box(0.9, 14, 50, "wblack", floor=True)
    k.at(-12, y0 - 0.5, 157.5).box(18, 1.2, 46, "wblack", floor=True)
    return [*out, k.make("bits_psu", m["inside"])]


def ribbon_plug(m, arts, a, h, n, name):
    """Plug of a flat cable on its header, with the strain clip."""
    k = Kit(arts, ((lay.ORIGIN), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))))
    long = n * 2.54 + 3.6
    k.at(a, h, 0).box(long, 6.2, 10.0, "wblack", z=2.4 + 0.2, floor=True, top=f"crimp{n * 2}")
    return [k.make(name, m["inside"])]


def main_plug(m, arts):
    k = Kit(arts, ((lay.ORIGIN), ((0, 0, -1), (-1, 0, 0), (0, 1, 0))))
    k.at(*lay.POWER, 0).box(41.6, 8.4, 14.0, "white", z=2.0, floor=True)
    k.box(9, 2.0, 9.0, "white", y=5.8, z=6.0, floor=True)
    return [k.make("bits_mainplug", m["inside"])]


HP = (0.0, HDD[3] + 7.4, (HDD[4] + HDD[5]) / 2 + 37.3)
CP = (-28.0, CD[3] + 12.0, CD[4] + 90.0)


def drive_leads(m, arts):
    """Power plugs of the two drives and the leads between them."""
    k = Kit(arts)
    k.at(HP[0], HP[1], HP[2] - 10.3).box(9.6, 12.0, 20.6, "white", floor=True)
    k.at(CP[0], CP[1] - 3.2, CP[2] - 6).box(6.4, 8.0, 12, "white", floor=True)
    for i, c in enumerate(("wred", "wblack")):
        q = (i - 0.5) * 3
        k.at().lead(
            [
                (HP[0], HP[1] + 6, HP[2] + q),
                (-8, HP[1] + 9, HP[2] + q),
                (-22, HP[1] + 7, HP[2] + q),
                (-29, HP[1] - 6, HP[2] - 4 + q),
                (CP[0], CP[1] + 14, CP[2] + 4 + q),
                (CP[0], CP[1], CP[2] + q),
            ],
            0.9,
            c,
            5,
            5,
        )
    return [k.make("bits_leads", m["inside"])]
