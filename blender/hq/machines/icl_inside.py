"""Metalwork, drives, disks, fans and power supply inside the ICL TeamServer Hi. Places from ICL's own drawing of the cabinet; how the
parts look is ESTIMATE, so they are plain and carry no print (icl.sources.md, "Inside"). Frame: icl_layout.py."""

import math

import geo

from machines import icl_case as case
from machines import icl_layout as lay
from machines.dl380g9_kit import block, disc, rect, sheet

W2 = lay.W / 2


def tube_box(name, x0, x1, y0, y1, z0, z1, mat, t=1.0, rear=True, front=False):
    """Sheet metal box, open in front unless told otherwise."""
    ob = geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0.8, 1)
    a, b = y0 + (t if front else -5), y1 - (t if rear else -5)
    geo.cut(
        ob,
        [geo.box("c", (x1 - x0 - 2 * t, b - a, z1 - z0 - 2 * t), ((x0 + x1) / 2, (a + b) / 2, z0 + t), None, 0)],
        mat,
    )
    return ob


def chassis(m):
    """Corner posts, top rails, the wall behind the drives, the shelf under the exhaust space, the drive shelf."""
    k, out = m["cage"], []
    for s in (-1, 1):
        x = s * 138
        out.append(block("post", x - 4, x + 4, 14, 26, lay.Z1 + 1, 566, k))
        out.append(block("post", x - 4, x + 4, lay.WALL, lay.WALL + 14, lay.Z1 + 1, 700, k))
        out.append(block("rail", x - 4, x + 4, 14, lay.REAR - 2, lay.Z1 + 1, lay.Z1 + 11, k))
        z = case.foot_z(x)
        out.append(block("rail", x - 4, x + 4, 14, lay.REAR - 2, z - 14, z - 4, k))
    z0, z1 = 126.5, 700.0
    fx, _, fz = lay.FANS[0]
    window = rect(-60, 100, 440, 520, 6, 3)
    duct = disc(fx, fz, 33, 28)
    wall = sheet(
        "wall",
        rect(-133, 133, z0, z1),
        [window, duct, rect(-110, -70, 300, 380, 5, 3)],
        lay.WALL,
        lay.WALL + 1.2,
        k,
        back=True,
    )
    out.append(wall)
    gx, gy, _ = lay.FANS[1]
    out.append(
        sheet(
            "shelf",
            rect(-133, 133, lay.WALL + 2, lay.REAR - 2),
            [disc(gx, gy, 33, 28)],
            lay.SHELF,
            lay.SHELF - 1.2,
            k,
            "z",
            back=True,
        )
    )
    # cage of the three drives: two cheeks and a floor
    for s in (-1, 1):
        x = lay.BX + s * 76.2
        out.append(
            sheet(
                "cheek",
                rect(17, lay.WALL - 1, 580, 712),
                [rect(60, 180, lay.BAYS[i] + 12, lay.BAYS[i] + 28, 3, 2) for i in range(3)],
                x + s * 0.6,
                x - s * 0.6,
                k,
                "x",
                back=True,
            )
        )
    out.append(block("bayfloor", lay.BX - 76, lay.BX + 76, 17, lay.WALL - 1, 579, 580.2, k))
    # rails that carry the floor over the power supply
    for s in (-1, 1):
        out.append(block("ledge", s * 124, s * 133.8, lay.WALL + 15, lay.REAR - 2, lay.HATCH - 4, lay.HATCH - 2.6, k))
    return out


def drive_box(m, i):
    """Body of one half-height drive behind its front."""
    x, z = lay.BX, lay.BAYS[i]
    y0, y1 = lay.RY + 8, (208.0, 196.0, 170.0)[i]
    out = [tube_box("drivebox", x - 73, x + 73, y0, y1, z + 0.8, z + 40.6, m["steel"])]
    out.append(block("driveback", x - 70, x + 70, y1 - 40, y1 - 39, z + 2, z + 39, m["dark"]))
    out.append(block("plugrow", x - 60, x - 4, y1 - 1, y1 + 5, z + 8, z + 18, m["dark"], 0.4))
    out.append(block("plugrow", x + 34, x + 58, y1 - 1, y1 + 7, z + 8, z + 18, m["slotwhite"], 0.4))
    return out


def disks(m):
    """Four 3.5-inch disks on edge in the upper row, each in a plain frame with a handle."""
    w, d, h = lay.DISK
    y, out = lay.CAGE[1], []
    for x in lay.COLS:
        z = lay.ROWS[0]
        out.append(block("disk", x - w / 2, x + w / 2, y + 6, y + d, z - h / 2, z + h / 2, m["steel2"], 1.2, 2))
        out.append(
            block("disklid", x + w / 2 - 0.2, x + w / 2 + 0.5, y + 14, y + d - 20, z - 42, z + 42, m["steel"], 0.3, 1)
        )
        out.append(
            block("diskboard", x - w / 2 - 1.4, x - w / 2 + 0.2, y + 30, y + d - 4, z - 46, z + 46, m["pcbback"])
        )
        out.append(block("diskplug", x - 5, x + 5, y + d - 1, y + d + 0.8, z - 28, z + 28, m["dark"]))
        out.append(block("carrier", x - 20, x + 20, y - 1, y + 4, z - 56, z + 56, m["bezel"], 1.0, 2))
        out.append(block("handle", x - 5, x + 5, y - 9, y, z + 28, z + 46, m["black"], 1.4, 2))
    return out


def cage(m):
    """Open sheet cage with guides for twelve disks, four by three."""
    k = m["cage"]
    x, y0, y1, z0, z1 = lay.CAGE
    out = []
    for s in (-1, 1):
        out.append(
            sheet(
                "cageside",
                rect(y0, y1, z0, z1),
                [rect(y0 + 25, y1 - 25, z - 30, z + 30, 5, 3) for z in lay.ROWS],
                s * x,
                s * (x - 1.2),
                k,
                "x",
                back=True,
            )
        )
    for z in (z0, 272.5, 397.5, z1 - 1.2):
        out.append(
            sheet(
                "cageshelf",
                rect(-x + 1.2, x - 1.2, y0, y1),
                [rect(a - 16, a + 16, y0 + 30, y1 - 30, 4, 2) for a in lay.COLS],
                z + 1.2,
                z,
                k,
                "z",
                back=True,
            )
        )
    for z in lay.ROWS:
        for a in lay.COLS:
            for s in (-1, 1):
                for e in (-1, 1):
                    out.append(
                        block(
                            "guide",
                            a + s * 14.2,
                            a + s * 15.4,
                            y0 + 8,
                            y1 - 6,
                            z + e * 61.2 - 0.1,
                            z + e * 61.2 - e * 7,
                            m["dark"],
                        )
                    )
    return out


def fan(m, i):
    """70 mm axial fan, 23 mm deep: frame, hub, seven blades. The first stands at the wall, the second lies on the shelf."""
    s, t = 69.5, 23.0
    ob = geo.box("fanframe", (s, t, s), (0, t / 2, -s / 2), m["fanblack"], 1.5, 1)
    geo.cut(ob, [geo.prism("c", disc(0, 0, 32.6, 28), "y", -2, t + 2, None)], m["fanblack"])
    out = [ob, geo.cylinder("hub", 14, 3, t - 3, "y", m["black"], (0, 0), 20, 0.8)]
    for a in range(7):
        r0, r1 = 13.0, 31.0
        t0 = 2 * math.pi * a / 7
        rows = []
        for r in (r0, 22.0, r1):
            row = []
            for q, y in ((-0.34, 5.0), (0.0, 10.0), (0.34, t - 5.0)):
                g = t0 + q * 1.1
                row.append(geo.Vector((r * math.cos(g), y, r * math.sin(g))))
            rows.append(row)
        ob = case.grid("blade", rows, m["black"], False, 60)
        both = case.grid("blade", [r[::-1] for r in rows], m["black"], False, 60)
        both.data.flip_normals()
        case.look(ob, (0, -1, 0))
        case.look(both, (0, 1, 0))
        out += [ob, both]
    for e in (-1, 1):  # struts on the outlet side
        out.append(geo.box("strut", (64, 2, 3), (0, t - 1.4, -1.5), m["fanblack"], 0))
        geo.move(out[-1], (0, 0, 0), (0, 45 * e, 0))
    x, y, z = lay.FANS[i]
    for o in out:
        if i:
            geo.move(o, (0, 0, 0), (90, 0, 0))
            geo.move(o, (x, y, z))
        else:
            geo.move(o, (x, y + 2.0, z))
    return out


def hatch(m):
    """Floor of the board space, over the supply: a sheet with a finger hole at each end."""
    return [
        sheet(
            "hatch",
            rect(-132, 132, lay.WALL + 16, lay.REAR - 4, 3, 2),
            [rect(-110, -84, 250, 270, 6, 3), rect(84, 110, 250, 270, 6, 3), rect(-110, -84, 590, 610, 6, 3)],
            lay.HATCH,
            lay.HATCH - 1.4,
            m["cage"],
            "z",
            back=True,
        )
    ]


def supply(m):
    """Closed steel box in the plinth, fan grille in front, vents at the rear end, a row of outlets on top."""
    x0, x1, y0, y1, z0, z1 = lay.SUPPLY
    p = 6.0
    ob = geo.box("supply", (x1 - x0, y1 - y0 - 2, z1 - z0), (0, (y0 + y1) / 2, z0), m["steel"], 1.4, 2)
    out = [ob]
    zm = (z0 + z1) / 2
    holes = [
        rect(a - 2.1, a + 2.1, b - 2.1, b + 2.1)
        for a in (-54 + p * (i + 0.5) for i in range(10))
        for b in (zm + p * (j - 4.5) for j in range(10))
        if math.hypot(a + 24, b - zm) < 30
    ]
    out.append(sheet("supplyface", rect(x0, x1, z0, z1, 1.2, 1), holes, y0, y0 + 1.0, m["steel"], rim=True))
    out.append(geo.prism("supplyfan", disc(-24, zm, 31, 24), "y", y0 + 0.6, y0 + 0.9, m["void"]))
    holes = [rect(a - 2, a + 2, zm - 26, zm + 26) for a in (-84 + 8 * i for i in range(22))]
    out.append(sheet("supplyface", rect(x0, x1, z0, z1, 1.2, 1), holes, y1, y1 - 1.0, m["steel"], rim=True))
    out.append(block("supplydark", x0 + 6, x1 - 6, y1 - 0.98, y1 - 0.6, z0 + 6, z1 - 6, m["void"]))
    for i in range(4):
        out.append(block("outlet", 40, 88, y0 + 40 + 34 * i, y0 + 54 + 34 * i, z1 - 1, z1 + 7, m["slotwhite"], 0.5, 1))
    return out


__all__ = ["cage", "chassis", "disks", "drive_box", "fan", "hatch", "supply", "tube_box"]
