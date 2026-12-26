"""Front of the Indigo2: the door that tips forward, the bezel behind it, badges and brushed name, power light. Places: indigo2_layout."""

import math

import geo
import sgi

from machines import dl380g9_kit as kit
from machines import indigo2_kit as ik
from machines import indigo2_layout as lay
from machines.dim8100_live import tag
from machines.indigo2_case import HEM, ribs
from machines.indigo2_layout import BAY, CORNER, DOOR_BACK, DOOR_Z, LOW, SEAM, STRIP_BACK, TOP, F, R

X0 = SEAM + 0.5  # left edge of the door and the bezel
ACROSS, BACK = (1, 0, 0), (-1, 0, 0)


def badges(m, arts):
    """Cube and name on the fixed left part: raised letters across the ribs."""
    x, z, r = lay.CUBE
    out = sgi.badge(m, x, z, r, F - 1.2)
    x0, x1, z = lay.WORD
    for name, y, dx in (("wordlow", F - 0.35, 0.25), ("word", F - 1.1, 0.0)):
        rect, asp = arts[name]
        w = x1 - x0
        out.append(
            geo.decal("d_" + name, w, w / asp, ((x0 + x1) / 2 + dx, y, z - dx), ACROSS, (0, 0, 1), m["decal"], rect)
        )
    return out


def light(m, arts):
    """End of the light pipe in the ninth slot, left of the door."""
    x, z = lay.POWER
    ob = kit.block("pipe", x - 1.9, x + 1.9, F + 1.4, F + lay.DEEP + 0.2, z - 1.1, z + 1.1, m["print"], 0.3)
    return tag("lamp_power", kit.paint(ob, m, arts, "pipe"))


def graphics(m, arts):
    """Round xZ badge: blue half with a white x, white half with a black Z."""
    x, z, r = lay.XZ
    y = F - 2.4
    out = []
    n = 14
    for s, c in ((-1, "badgeblue"), (1, "badgewhite")):
        half = [(x + s * r * math.sin(t), z - r * math.cos(t)) for t in (math.pi * i / n for i in range(n + 1))]
        rows = [[(a, q, b) for a, b in half] for q in (F + 0.5, y + 0.5)]
        tight = [(x + (a - x) * 0.96, y, z + (b - z) * 0.96) for a, b in half]
        out.append(ik.grid("xzrim", [*rows, tight], m["print"], 60, s > 0))
        out.append(geo.face("xzface", tight, (0, -1, 0), m["print"]))
        for ob in out[-2:]:
            kit.paint(ob, m, arts, c)
    for n_, h, dx in (("bx", 5.6, -r * 0.42), ("bz", 9.6, r * 0.42)):
        out += [kit.ink(m, arts, n_, h, (x + dx, y - 0.06, z), ACROSS)]
    return out


def door(m, arts):
    """Outer skin with nine ribs, hollow behind, two stiffening walls and two catches. Drawn shut."""
    t = m["teal"]
    y1 = DOOR_BACK - 0.45
    way = ik.front(X0, R - CORNER, 24) + ik.corner(1) + ik.right(F + CORNER, y1)
    out = [ik.skin("door", way, DOOR_Z, HEM, t)]
    edge, pts = ik.crown("doorcrown", way, t)
    top = [*pts, (X0, y1)]
    out += [edge, kit.sheet("doortop", top, [], TOP, TOP - 2.0, t, axis="z", back=True)]
    out += ribs(m, range(9), [], (True, False), xa=X0, xb=R - CORNER, ya=F + CORNER, yb=y1)
    out.append(ik.skin("doorin", ik.front(X0 + 1.0, R - 2.0, 40), DOOR_Z + 1.2, TOP - 2.0, t, 3.0, True))
    out.append(ik.cap("doorend", way[0], DOOR_Z, HEM, y1, t, BACK))
    inner = kit.block("doorwall", X0 + 0.05, X0 + 2.0, F + lay.DEEP + 0.5, y1, DOOR_Z + 0.1, TOP - 1.8, t)
    out += [inner, kit.block("doorwall", R - 3.4, R - 1.4, F + 3.0, y1, DOOR_Z + 0.1, TOP - 1.8, t)]
    out.append(ik.cap("doorend", way[-1], DOOR_Z, HEM, R - 3.4, t, (0, 1, 0)))
    out.append(kit.block("doorsill", X0 + 0.1, R - 2.0, F + 0.8, y1 + 2.4, DOOR_Z, DOOR_Z + 1.4, t))
    for x in (-73.0, 183.0):
        out.append(kit.block("doorrib", x - 0.8, x + 0.8, F + lay.DEEP + 1.0, BAY - 2.6, DOOR_Z + 1.0, TOP - 2.2, t))
    for x in (-61.0, 194.5):
        out.append(kit.block("hook", x - 2.2, x + 2.2, F - 1.0, BAY + 1.6, 116.6, 118.0, t, 0.4))
        out.append(kit.block("hook", x - 2.2, x + 2.2, BAY - 0.8, BAY + 1.6, 116.6, 119.4, t, 0.5))
    for a, b in lay.PADS:
        z0, z1 = lay.rib(9)[1] + 0.2, lay.rib(8)[0] + 0.1
        out.append(kit.block("pad", a, b, F + 0.5, F + 7.0, z0, z1, t))
    x0, x1, z0, z1 = lay.INDIGO
    rect, asp = arts["indigo"]
    h = (x1 - x0) / asp

    def at(u, v):
        x, z = (x0 + x1) / 2 + u * (x1 - x0), (z0 + z1) / 2 + v * h
        return geo.Vector((x, F - 0.12 - lay.swell(z - lay.line_front(x)), z))

    out.append(geo.wrap_decal("d_indigo", at, m["decal"], rect, 8, 3))
    return tag("door_front", *out)


def bezel(m, arts):
    """What stays when the door is down: strip on the top, the frame of the drives, ribs below it."""
    t = m["teal"]
    y1 = STRIP_BACK - 0.4
    way = ik.front(X0, R - CORNER, 30) + ik.corner(1) + ik.right(F + CORNER, y1)
    out = [ik.skin("bezel", way, LOW, DOOR_Z - 0.1, t)]
    out += ribs(m, range(9, 16), [], (True, False), xa=X0, xb=R - CORNER, ya=F + CORNER, yb=y1)
    ledge = [
        (ik.at(p, 0, 0).x, ik.at(p, 0, 0).y)
        for p in ik.front(X0, R - CORNER, 999) + ik.corner(1) + ik.right(F + CORNER, y1, 999)
    ]
    out.append(
        kit.sheet(
            "ledge",
            [*ledge, (R - 3.0, y1), (R - 3.0, BAY), (X0, BAY)],
            [],
            DOOR_Z - 0.1,
            DOOR_Z - 1.0,
            t,
            axis="z",
            rim=False,
        )
    )
    side = ik.right(DOOR_BACK, y1)
    out.append(ik.skin("bezelside", side, DOOR_Z - 0.1, HEM, t))
    edge, pts = ik.crown("bezelcrown", side, t)
    x = lay.FRAME[1]
    top = [(X0, DOOR_BACK), *pts, (X0 + lay.TILT_X, y1)]
    out += [edge, kit.sheet("beztop", top, [], TOP, lay.FRAME[3], t, axis="z", back=True)]
    out.append(ik.cap("bezend", side[0], DOOR_Z - 0.1, HEM, x, t, (0, -1, 0)))
    out.append(
        kit.sheet(
            "bezwall", kit.rect(DOOR_BACK, BAY, DOOR_Z - 0.1, lay.FRAME[3]), [], x, x + 0.5, t, axis="x", rim=False
        )
    )
    out.append(kit.block("bezwall", X0, X0 + 1.4, DOOR_BACK, BAY + 4.6, DOOR_Z - 0.1, lay.FRAME[3] + 0.5, t))
    return out + frame(m, arts)


def frame(m, arts):
    """Plate behind the door with its openings, the power button, the reset hole, the catches."""
    t, d = m["teal"], m["dark"]
    x0, x1, z0, z1 = lay.FRAME
    b = lay.BUTTON
    grown = (b[0] - 0.6, b[1] + 0.6, b[2] - 0.6, b[3] + 0.6)
    lock, pads = lay.LOCK, (lay.BLANK[0] - 0.4, lay.NARROW[1] + 0.4, lay.BLANK[2] - 0.4, lay.BLANK[3] + 0.6)
    holes = [
        kit.rect(*lay.CD_HOLE),
        kit.rect(*grown, 4.4, 4),
        kit.rect(*lay.RESET, 0.5, 1),
        kit.rect(*lock, 0.8, 1),
        kit.rect(*pads),
    ]
    holes += [kit.rect(*q) for q in lay.LATCHES]
    out = [kit.sheet("frame", kit.rect(x0 - 0.2, x1, z0 - 0.6, z1), holes, BAY, BAY + 4.6, t, rim=False)]
    button = [
        geo.xz(kit.rect(b[0] + i, b[1] - i, b[2] + i, b[3] - i, 3.8, 4), BAY + q)
        for i, q in ((0, 3.0), (0, -0.2), (0.7, -0.7))
    ]
    out += tag("button_power", geo.loft("power", button, t, False, True))
    rect, asp = arts["m_onoff"]
    face = geo.decal(
        "d_onoff", 4.6 * asp, 4.6, (sum(b[:2]) / 2, BAY - 0.76, sum(b[2:]) / 2), ACROSS, (0, 0, 1), m["decal"], rect
    )
    out += tag("button_power", face)
    out.append(kit.ink(m, arts, "m_reset", 1.8, (-92.6, BAY - 0.06, 72.4), ACROSS))
    out.append(
        kit.sheet(
            "lockwell",
            kit.rect(*lock),
            [kit.rect(lock[0] + 0.5, lock[0] + 4.6, lock[2] + 0.8, lock[3] - 0.8)],
            BAY + 2.6,
            BAY + 8.0,
            t,
            rim=False,
        )
    )
    out.append(kit.ink(m, arts, "m_padlock", 6.0, (93.6, BAY + 2.5, 103.4), ACROSS))
    for x, z in ((-86.2, 104.0), (214.4, 107.2)):
        out.append(kit.ink(m, arts, "m_tri", 2.0, (x, BAY - 0.06, z), ACROSS))
    for a, c, e, f in lay.LATCHES:  # sprung tongue in its well
        y = BAY + 6.0
        out.append(kit.block("tongue", a + 1.8, c - 1.6, BAY - 1.2, y + 3, f - 6.4, f - 3.6, t, 0.7, 2))
        out.append(kit.block("tongue", a + 5.0, c - 5.0, BAY + 1.0, y + 3, f - 3.8, f - 0.6, t, 0.4))
        out.append(kit.block("fill_well", a - 0.6, c + 0.6, BAY + 4.7, BAY + 5.1, e - 0.6, f + 0.6, d))
    for x in (-86.0, 210.5):  # hinge of the door
        out.append(kit.block("clip", x - 4.4, x - 2.6, BAY - 4.4, BAY + 0.4, DOOR_Z, DOOR_Z + 5.0, t, 0.6))
        out.append(kit.block("clip", x + 2.6, x + 4.4, BAY - 4.4, BAY + 0.4, DOOR_Z, DOOR_Z + 5.0, t, 0.6))
        out.append(geo.cylinder("clippin", 1.0, x - 3, x + 3, "x", t, (BAY - 2.6, DOOR_Z + 2.6), 8))
    out.append(
        kit.block(
            "fill_hole",
            lay.RESET[0] - 0.8,
            lay.RESET[1] + 0.8,
            BAY + 4.8,
            BAY + 5.2,
            lay.RESET[2] - 0.8,
            lay.RESET[3] + 0.8,
            d,
        )
    )
    out.append(
        kit.block("fill_hole", lock[0] - 0.8, lock[1] + 0.8, BAY + 11.0, BAY + 11.4, lock[2] - 0.8, lock[3] + 0.8, d)
    )
    out.append(kit.block("fill_hole", b[0] - 2, b[1] + 2, BAY + 4.8, BAY + 5.2, b[2] - 2, b[3] + 2, d))
    return out + blanks(m, arts)


def blanks(m, arts):
    """Black covers of the disk bays: the wide one with five square holes, the narrow one with a notch at the top."""
    k = m["print"]
    a, b, c, d = lay.BLANK
    holes = [kit.rect(x - 2.7, x + 2.7, z - 2.7, z + 2.7, 0.5, 1) for x, z in lay.SQUARES]
    out = [kit.sheet("blank", kit.rect(a, b, c, d, 0.6, 1), holes, BAY + 1.0, BAY + 5.0, k)]
    e, f, g, h = lay.NARROW
    notch = [(e, g), (f, g), (f, h), (198.0, h), (198.0, h - 3.4), (191.0, h - 3.4), (191.0, h), (e, h)]
    out.append(kit.sheet("blank", notch, [], BAY + 1.0, BAY + 5.0, k))
    for ob in out:
        kit.paint(ob, m, arts, "blank")
    out += [kit.block("fill_blank", a - 1, f + 1, BAY + 5.6, BAY + 6.0, c - 1, d + 1, m["dark"])]
    return out


__all__ = ["badges", "bezel", "door", "graphics", "light"]
